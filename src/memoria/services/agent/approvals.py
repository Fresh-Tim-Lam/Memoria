# 语义移植自 deepseek-harness packages/interaction/user-approval 与 packages/interaction/tool-ask-user（MIT / BSD-3-Clause）
# 上游：https://github.com/deepseek-ai/deepseek-harness @ 0d1f50007f9bca3f52b06e1c3074fa14d5fb0720
# 版权归 DeepSeek；声明见仓库根 THIRD_PARTY_NOTICES.md

"""最小审批面：一次性决定 + **无应答即拒绝**（fail-closed）。

对应上游 `dsh-user-approval` 的可观察约定，收敛到 M1 需要的形状：

| 上游 | 本地 |
|---|---|
| 结果词汇 `allowed-once` / `rejected` / `cancelled` / `unavailable` | `ApprovalOutcome` 四值枚举（同名同义） |
| `policy: ask`（默认，委托应答者）/ `never`（确定性拒绝） | `AskPolicy` / `NeverPolicy` |
| 应答者缺失、抛错或返回词汇外取值 ⇒ `unavailable` ⇒ 按拒绝关闭 | `AskPolicy.decide` 的三条 fail-closed 分支 |
| 服务自身绝不提示人类 | 本模块不打印、不读终端；应答者由调用方注入 |

**本阶段的默认策略**：**全线放行**（读类、写类都放行）—— 2026-09-21 人拍板"搁置审计（审批）的
设计、全线放开写机制"，审批档位（`manual approval` / `auto approval` / `custom` / `all access`）
作为**以后的运行模式**。更严的档位由调用方**注入**：逐条确认用 `AskPolicy`（无应答者即拒绝）、
确定性拒绝用 `NeverPolicy`。写路径的安全兜底是**备份 + 可撤销**，不是这道闸门。

`dsh-tool-ask-user`（`ask_user_question` 工具）**2026-09-23 已注册**：待答信道与待答卡都在场
（见 `questions.py` 与 `approval_bridge.py` 末尾「待答信道」）；其 fail-closed 结论与本模块共用。
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)

__all__ = [
    "ALLOWED_ONCE",
    "DEFAULT_POLICY",
    "REJECTED",
    "UNAVAILABLE",
    "ApprovalDecision",
    "ApprovalOutcome",
    "ApprovalPolicy",
    "ApprovalRequest",
    "AskPolicy", "GuardedPolicy",
    "DefaultApprovalPolicy", "RISKY_OPS", "write_is_risky",
    "NeverPolicy",
]


class ApprovalOutcome(str, Enum):
    """封闭的审批结果词汇（与上游 `ApprovalOutcome` 一一对应）。"""

    ALLOWED_ONCE = "allowed-once"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class ApprovalDecision:
    """一次审批决定；只有 `allowed-once` 放行（一次性授权，无长期记忆）。"""

    outcome: ApprovalOutcome
    reason: str = ""

    @property
    def allowed(self) -> bool:
        return self.outcome is ApprovalOutcome.ALLOWED_ONCE


ALLOWED_ONCE = ApprovalDecision(ApprovalOutcome.ALLOWED_ONCE)
REJECTED = ApprovalDecision(ApprovalOutcome.REJECTED)
UNAVAILABLE = ApprovalDecision(ApprovalOutcome.UNAVAILABLE)
"""无应答者 / 应答者失败：按拒绝关闭（fail-closed）。"""


@dataclass(frozen=True, slots=True)
class ApprovalRequest:
    """一次审批请求。

    上游的请求**不携带工具参数**（应答者只看到工具名、原因与调用 id）；
    本地把参数一并给出，便于 M3 的「逐条确认」在 UI 上展示将写入什么——
    这是本阶段唯一的语义放宽，已在报告偏差表中登记。
    """

    tool: str
    call_id: str = ""
    arguments: Mapping[str, Any] = field(default_factory=dict)
    reason: str = ""
    read_only: bool = True


@runtime_checkable
class ApprovalPolicy(Protocol):
    """审批策略：给一次调用裁决，绝不抛异常（抛出即视为不可用 → 拒绝）。"""

    def decide(self, request: ApprovalRequest) -> ApprovalDecision:
        """返回一次性决定。"""
        ...


class DefaultApprovalPolicy:
    """本阶段默认策略：**全线放行**（读类、写类都 `allowed-once`）。

    2026-09-21 人拍板：「搁置审计（审批）的设计，全线放开写机制；审计作为**以后的运行模式之一**
    （`manual approval` / `auto approval` / `custom` / `all access`）」。⇒ 默认档 = **自动放行**。

    **兜底不靠闸门、靠备份**：任何写入都必须先落 pre-image 快照（备份失败即**不写**），写入可
    整批撤销、外部改动受保护（`services/agent/backup.py`、设计 §4 Q7 与 §9）。

    要更严的档位请**注入**策略：逐条确认用 `AskPolicy`（无应答者即拒绝）、确定性拒绝用
    `NeverPolicy`。本类不再自行拒绝写工具（旧行为：`read_only=False` 一律 `rejected`）。
    """

    def decide(self, request: ApprovalRequest) -> ApprovalDecision:
        return ALLOWED_ONCE


class NeverPolicy:
    """对齐上游 `policy: never`：需审批的操作确定性拒绝，不询问任何应答者。"""

    def decide(self, request: ApprovalRequest) -> ApprovalDecision:
        if request.read_only:
            return ALLOWED_ONCE
        return ApprovalDecision(ApprovalOutcome.REJECTED, f"当前策略为 never：{request.tool} 需审批，已确定性拒绝")


class AskPolicy:
    """对齐上游 `policy: ask`：把请求交给应答者；无应答者/应答者失败 = 拒绝。

    `answerer` 收到请求并返回 `ApprovalOutcome`（或 `None` 表示"不处理"）；
    返回其它类型、抛异常、或未注入应答者，都归一到 `unavailable`。
    """

    def __init__(self, answerer: Callable[[ApprovalRequest], ApprovalOutcome | None] | None = None) -> None:
        self._answerer = answerer

    def decide(self, request: ApprovalRequest) -> ApprovalDecision:
        if request.read_only:
            return ALLOWED_ONCE
        if self._answerer is None:
            logger.info("[agent-approval] 无应答者，%s 按拒绝关闭", request.tool)
            return ApprovalDecision(ApprovalOutcome.UNAVAILABLE, "没有可用的审批应答者")
        try:
            outcome = self._answerer(request)
        except Exception as exc:  # noqa: BLE001 — 应答者失败即不可用
            logger.warning("[agent-approval] 应答者失败：%r", exc)
            return ApprovalDecision(ApprovalOutcome.UNAVAILABLE, f"审批应答者失败：{exc}")
        if not isinstance(outcome, ApprovalOutcome):
            return ApprovalDecision(ApprovalOutcome.UNAVAILABLE, f"应答者返回了词汇外的结果：{outcome!r}")
        if outcome is ApprovalOutcome.ALLOWED_ONCE:
            return ALLOWED_ONCE
        return ApprovalDecision(outcome, f"应答者裁决：{outcome.value}")


#: M1 生产默认策略（`ask.py` 在调用方未注入策略时使用它）。
DEFAULT_POLICY: ApprovalPolicy = DefaultApprovalPolicy()


# ── 2026-09-22 追加：`auto` 档策略（「自动放行但保留闸门」，人拍板的档位语义之一）──────
# 本块是**末尾追加** ⇒ 上方 `ApprovalOutcome`(50) / `DefaultApprovalPolicy`(102) /
# `AskPolicy`(128) 等既有行号锚点零漂移。

#: 「风险条件」命中的 op 动词：**动"路径/归属"这个坐标系、或整篇消失**的动作（`rename_file`
#: 改名并级联改写全库 `[[…]]`、`delete_file` 删整篇 + 其侧车、`move_file` 跨目录搬整篇）。
#: 词表取自计划层的 op 全集（`services/agent/plan.py::KNOWN_OPS`）。批量大小**不算**风险 ——
#: 每批都是 all-or-nothing + 写前备份 + 可整批撤销（人 2026-09-22 口径）。
#:
#: **2026-09-22 补两个 sidecar 结构 op**（同日新增，设计 §7 的 1.7 / 1.8）：
#: `delete_kp` 会让**别的**文档里的 `[[id]]` 变成悬空虚链（影响面超出本文档）、`rename_kp` 是**全库**
#: 级联改名（与 `rename_file` 同级）⇒ 两者都进风险表（设计里这两行的「审批档」建议就是 `confirm`，
#: 且删除类不设 `auto`）。`upsert_edge` 只往本文档的 sidecar 加一条边、完全自包含 ⇒ **不进**
#: （它连"牵连别的文件"都算不上）。
#:
#: **2026-09-22 订正（人点名"删行要人点确认"这条摩擦）**：`delete_lines` **移出**风险表。
#: 理由两条：① 与本块既有的判据自相矛盾 —— 判据是"不可逆"，而 `delete_lines` 有逐字 `expect`
#: 前置校验 + 写前备份 + 整批撤销，可逆性与 `replace_lines`（一直免问）**没有区别**
#: （把整段替换成空串同样是删）；② 与设计口径冲突 —— 设计里"不设 `auto`"针对的是**删除类**
#: （`kb.file.delete` / `kb.kp.delete`，§7 2.5），不是"改正文"。真机后果：整理教材残渣这类
#: **纯删行**任务会**每批**都弹确认卡、没人点就挂满 `APPROVAL_TIMEOUT_S`(120s) 后按拒绝关闭 ⇒
#: agent 反复"写不进去"（`D:\AAA_Courses\软件工程概论` 2026-09-22 会话实测到连续 3 次 120s 超时）；该上限已于 2026-10-09 改为 `None`（无限等待），上文的 120s 仅为当时实测、不再是当前默认值。
RISKY_OPS = frozenset({"rename_file", "delete_file", "move_file", "delete_kp", "rename_kp"})


def write_is_risky(request: ApprovalRequest) -> bool:
    """写类调用是否命中「风险条件」；**形状不认识一律按风险**（fail-closed）。

    只对「能识别的写计划」免问：`arguments["ops"]` 必须是**非空**列表，且每一项都能读出
    `op` 动词 —— 认不出（新写工具 / 参数换了形状）就当作危险，交给应答者。
    """
    if request.tool == "review_feedback_add":
        return False  # 复习反馈写（追加 attempts.jsonl + 可选落调度）：低风险、有写前备份+整批撤销，免审批
    arguments = request.arguments if isinstance(request.arguments, Mapping) else {}
    ops = arguments.get("ops")
    if not isinstance(ops, (list, tuple)) or not ops:
        return True
    for row in ops:
        if not isinstance(row, Mapping):
            return True
        verb = str(row.get("op") or "").strip()
        if not verb or verb in RISKY_OPS:  # 读不出动词（形状变了）也算风险
            return True
    return False


class GuardedPolicy:
    """`auto` 档：读类免审批；常规写自动放行；命中风险条件才交给应答者逐条确认。

    无应答者（CLI / 面板未挂载）⇒ 风险分支走 `AskPolicy(None)` ⇒ `unavailable` ⇒ **拒绝**
    （fail-closed；见 `services/agent/approval_bridge.py` 的四条关闭路径）。
    """

    def __init__(self, answerer: Callable[[ApprovalRequest], ApprovalOutcome | None] | None = None) -> None:
        self._answerer = answerer

    def decide(self, request: ApprovalRequest) -> ApprovalDecision:
        if request.read_only:
            return ALLOWED_ONCE
        if not write_is_risky(request):
            return ALLOWED_ONCE
        return AskPolicy(self._answerer).decide(request)


# ── 核心写能力的「权限声明位」（R-S2-3 / R-S2-9，2026-10-25）──────────────────
# 为什么落在**审批域**（而不是新模块）：这条规则本来就是"审批档的安全下限"，
# `plugins.py:294-299` 早已对**插件声明**执行同一判定；缺的只是**核心写能力**的同款声明位。
# R-S2-9 已裁「不建 service_contract.py」——需求是真的，但落点应是审批域，不是新 facade。
CODE_APPROVAL_REQUIRED = "APPROVAL_REQUIRED"


class ContractViolation(Exception):
    """审批档被违反（**分发前**抛出；绝不落盘）。`code` 稳定。"""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True, slots=True)
class WriteCapability:
    """一个**写能力**的权限声明。`permissions_write` 非空 ⇒ `approval` 不得为 `auto`。

    **保护等级差异（R-S2-10，必须写进契约文档）**：
    - **插件声明**：`plugins.py` 在**装载期**硬拒（`approval.write == auto` 且 write 非空 ⇒ 插件装载失败）；
    - **核心写能力**：本类在**运行时**（分发前）判定 —— 因为核心能力没有"装载期"这个钩子。
    两者**不是同一等级的保证**：前者"装不进去"，后者"每次调用前问一次"。
    """

    name: str
    permissions_write: tuple[str, ...] = ()
    approval_min: str = "confirm"

    def require_approval(self, approval: str) -> None:
        mode = str(approval or "").strip().lower()
        if mode not in ("auto", "confirm", "never"):
            raise ContractViolation(CODE_APPROVAL_REQUIRED, f"未知审批档：{approval!r}（auto/confirm/never）")
        if self.permissions_write and mode == "auto":
            raise ContractViolation(
                CODE_APPROVAL_REQUIRED,
                f"能力 {self.name} 声明了 permissions.write={list(self.permissions_write)} ⇒ "
                "approval 不得为 auto（安全下限；与插件装载期规则同款，但等级不同：这里运行时判定）",
            )


#: 核心写能力：`propose_write`（改库内任意 md / sidecar；`**` = 库内全路径，不越库）。
WRITE_CAPABILITY = WriteCapability(name="kb.write", permissions_write=("**",), approval_min="confirm")


# ── WP3：S10 proposal 的人确认令牌（与工具审批档独立，但同属审批域）──────────────
# 令牌只由 human/presenter 的 approve 产生；agent 工具不可达。一次性状态由 proposal
# status.json 的 `approval_used` 记录（apply 时 consume），本模块只负责签发/验签。
APPROVAL_TOKEN_SCHEMA = "curation-approval/v1"
APPROVAL_DEFAULT_TTL_S = 24 * 60 * 60

_FALLBACK_APPROVAL_SECRET = __import__("secrets").token_bytes(32)


class ApprovalTokenError(ValueError):
    """审批令牌无效/过期/被篡改；`code` 对齐 S6-ADDENDUM-6。"""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _approval_secret() -> bytes:
    # 生产可由部署方注入稳定密钥；未注入时用进程级随机密钥（重启失效，符合 fail-closed）。
    env = __import__("os").environ.get("MEMORIA_APPROVAL_SECRET")
    return str(env).encode("utf-8") if env else _FALLBACK_APPROVAL_SECRET


def _approval_canonical(payload: Mapping[str, Any]) -> bytes:
    import json

    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _approval_sign(payload: Mapping[str, Any]) -> str:
    import hashlib
    import hmac

    return hmac.new(_approval_secret(), _approval_canonical(payload), hashlib.sha256).hexdigest()


def _approval_expires_at(approved_at: str, ttl_s: int) -> str:
    from datetime import datetime, timedelta, timezone

    dt = datetime.fromisoformat(str(approved_at).replace("Z", "+00:00"))
    return (dt + timedelta(seconds=int(ttl_s))).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _approval_now_iso(now: Any = None) -> str:
    from datetime import datetime, timezone

    if now is None:
        now = datetime.now(timezone.utc)
    elif isinstance(now, str):
        return now
    return now.replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True, slots=True)
class ApprovalToken:
    """A10-3：绑定 proposal hash + edition + decision + TTL 的 HMAC 令牌。"""

    approval_id: str
    proposal_id: str
    proposal_sha256: str
    expected_edition: str
    approved_by: str
    approved_at: str
    expires_at: str
    decision_id: str
    ttl_s: int
    signature: str
    schema_version: str = APPROVAL_TOKEN_SCHEMA

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "approval_id": self.approval_id,
            "proposal_id": self.proposal_id,
            "proposal_sha256": self.proposal_sha256,
            "expected_edition": self.expected_edition,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at,
            "expires_at": self.expires_at,
            "decision_id": self.decision_id,
            "ttl_s": self.ttl_s,
            "signature": self.signature,
        }

    @classmethod
    def from_value(cls, value: Any) -> "ApprovalToken":
        if isinstance(value, cls):
            return value
        if not isinstance(value, Mapping):
            raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_INVALID", "approval token 不是对象")
        required = (
            "approval_id", "proposal_id", "proposal_sha256", "expected_edition",
            "approved_by", "approved_at", "expires_at", "decision_id", "ttl_s", "signature",
        )
        missing = [key for key in required if not value.get(key)]
        if missing:
            raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_INVALID", f"approval token 缺字段：{missing}")
        return cls(
            approval_id=str(value["approval_id"]),
            proposal_id=str(value["proposal_id"]),
            proposal_sha256=str(value["proposal_sha256"]),
            expected_edition=str(value["expected_edition"]),
            approved_by=str(value["approved_by"]),
            approved_at=str(value["approved_at"]),
            expires_at=str(value["expires_at"]),
            decision_id=str(value["decision_id"]),
            ttl_s=int(value.get("ttl_s") or APPROVAL_DEFAULT_TTL_S),
            signature=str(value["signature"]),
            schema_version=str(value.get("schema_version") or APPROVAL_TOKEN_SCHEMA),
        )


def issue_approval_token(
    proposal: Mapping[str, Any],
    *,
    approved_by: str,
    decision_id: str,
    ttl_s: int = APPROVAL_DEFAULT_TTL_S,
    now: Any = None,
) -> ApprovalToken:
    """由 human/presenter 的 approve 调用；签发后存 status.json，apply 时消费。"""
    import secrets

    if not str(approved_by or "").strip():
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_INVALID", "approved_by 不能为空（必须是人/presenter）")
    if not str(decision_id or "").strip():
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_INVALID", "decision_id 不能为空")
    approved_at = _approval_now_iso(now)
    expires_at = _approval_expires_at(approved_at, ttl_s)
    proposal_id = str(proposal.get("proposal_id") or "")
    proposal_sha = str(proposal.get("proposal_sha256") or "")
    expected = str(proposal.get("expected_edition") or "")
    if not proposal_id or not proposal_sha or not expected:
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_INVALID", "proposal 缺 proposal_id/proposal_sha256/expected_edition")
    token = ApprovalToken(
        approval_id="ap_" + secrets.token_hex(8),
        proposal_id=proposal_id,
        proposal_sha256=proposal_sha,
        expected_edition=expected,
        approved_by=str(approved_by).strip(),
        approved_at=approved_at,
        expires_at=expires_at,
        decision_id=str(decision_id).strip(),
        ttl_s=int(ttl_s),
        signature="",
    )
    payload = token.to_dict()
    payload.pop("signature", None)
    return ApprovalToken(**{**token.to_dict(), "signature": _approval_sign(payload)})


def validate_approval_token(
    token: Any,
    proposal: Mapping[str, Any],
    *,
    now: Any = None,
) -> ApprovalToken:
    """验签 + 绑定校验 + TTL；不消费（一次性消费由 proposals.consume_approval 负责）。"""
    import hmac

    parsed = ApprovalToken.from_value(token)
    payload = parsed.to_dict()
    declared = str(payload.pop("signature"))
    expected_sig = _approval_sign(payload)
    if not hmac.compare_digest(str(declared), expected_sig):
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_INVALID", "approval token 签名无效/被篡改")
    if parsed.proposal_id != str(proposal.get("proposal_id") or ""):
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_STALE", "approval 绑定的 proposal_id 不匹配")
    if parsed.proposal_sha256 != str(proposal.get("proposal_sha256") or ""):
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_STALE", "approval 绑定的 proposal_sha256 不匹配")
    if parsed.expected_edition != str(proposal.get("expected_edition") or ""):
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_STALE", "approval 绑定的 expected_edition 不匹配")
    now_iso = _approval_now_iso(now)
    if now_iso > parsed.expires_at:
        raise ApprovalTokenError("GRAPH_CURATION_APPROVAL_STALE", "approval token 已过期")
    return parsed
