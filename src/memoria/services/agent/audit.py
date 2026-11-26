# 设计来源（权威）：`docs/design/agent-capabilities.md` §2.3.2 第 8 步「审计 append」；
# 口径：`docs/design/agent-plugin-design.md` §9（写冲突）与 §5（实现记录）。

"""写模块的**审计事件**（第二片 ③ 的一半）：把写动作与会话记录同源落盘（**log-only**）。

**为什么写成会话事件**：本产品"会话即审计" —— `SessionStore` 的 JSONL 是对话自身的权威记录，
回放（`history._replay`）对未知 `type` **直接跳过**、`compaction.event_chars()` 计 0、语义抽取也不含它
⇒ 追加新事件类型**不改请求体、不动 KV 前缀、不影响回放**（同 `session/title` 的既有性质）。

**事件类型（只增不改）**：

| type | 何时 | 关键字段 |
|---|---|---|
| `capability/apply` | 一次 plan 的**落地尝试**（成功 / 被拒 / 失败回滚都记） | `status`、`code?`、`txid`、`dir`、`backup{txid,files,bytes}`、`files[]`、`applied[]`、`rolled_back?`、`intent?` |
| `capability/undo` | 撤销一个批次成功 | `txid`、`files[]`、`verified` |
| `capability/force_save` | 用户明示「以我为准」覆盖（人机 UI） | `rel_path`、`txid`、`backup_dir` |

**fail-open 但如实**：审计发生在**写已完成之后**（§2.3.2 第 8 步在四原语之后）⇒ 审计失败
**绝不能回滚已落盘的写入**，但也**不许静默** —— 一律返回结构化结果，由调用方放进返回值里。
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

EVENT_APPLY = "capability/apply"
EVENT_UNDO = "capability/undo"
EVENT_FORCE_SAVE = "capability/force_save"


def append(kb_path: str | None, session_id: str | None, event_type: str, payload: Mapping[str, Any]) -> dict:
    """向会话追加一条审计事件；**不抛**，任何失败都返回结构化结果。

    `{status:"ok", seq, type}` = 已落盘；`{status:"skipped", reason}` = 没有会话可写
    （如测试或人机手动路径未带会话）—— **skipped 不算错误**，但要如实带出来；
    `{status:"error", message}` = 写失败（调用方仍应继续，不该回滚已完成的写入）。
    """
    if not kb_path or not session_id:
        return {"status": "skipped", "reason": "no_session"}
    try:
        from memoria.services.agent import trace_index
        from memoria.services.agent.session.store import SessionStore

        data = dict(payload)
        # S5（task-124）：若当前作用域有 OTel 上下文（MCP server 分发工具时置入），把
        # `traceparent/tracestate/baggage` 一并写进审计事件 ⇒ 跨进程侧（trace/call）与进程内
        # 写路径（capability/apply）可凭同一 trace_id 串起来（"两侧"不是口头承诺）。
        otel = trace_index.current_otel()
        if otel is not None:
            fields = otel.as_dict()
            if fields:
                data.setdefault("otel", fields)
                trace_id = trace_index.otel_trace_id(otel)
                if trace_id:
                    data.setdefault("trace_id", trace_id)
        store = SessionStore(str(kb_path), str(session_id))
        record = store.append(event_type, data)
        store.flush()  # 审计的即时性靠它（append 已尽力 flush，这里再上一道屏障）
    except (OSError, ValueError) as e:
        return {"status": "error", "message": str(e)}
    return {"status": "ok", "seq": record.get("seq"), "type": event_type}


#: 「重做一步」（栈语义，2026-09-21）：与 `capability/undo` 并列的审计事件 —— 撤销/重做**都要留痕**
#: （沿用 §2.6 的"审计 fail-open 但如实"口径）。
#: **追加在文件末尾**（不插进上面的常量区）⇒ 上方 `<文件>:<行号>` 锚点零漂移。
EVENT_REDO = "capability/redo"

#: **出网审计**（N 线，2026-09-23；实现记录见 `docs/design/dsh-agent-port.md` §6.28）：
#: 每次联网工具调用（`web_search` / `fetch_url`）追加一条，载荷只有可公开的事实
#: `{tool, host, url, status, bytes}` —— **不含密钥、不含正文**。写入口仍是本模块的 `append()`
#: （同一套 fail-open 语义）；回放 / 压缩 / 语义抽取对未知 type 一律跳过 ⇒ 同 `session/title` 的既有性质。
#: 与上一条同因**追加在文件末尾**（不插进上面的常量区与事件表）⇒ 零锚点漂移。
EVENT_NET_REQUEST = "net/request"

#: **脚本执行审计**（脚本工作区，2026-09-24；设计见 `docs/design/agent-capabilities.md §3.4`）：
#: 每次**人在面板点「运行」**追加一条，载荷只有 `{script, interpreter, source, exit_code, timed_out,
#: duration_ms, bytes, digest}` —— **不含 stdout 全文、不含密钥**（脚本能读到的环境变量走白名单，
#: 见 `services/agent/scratch.py::_child_env`；脚本自身的输出可能含敏感信息 ⇒ 只记字节数，正文只回面板）。
#: 事件类型只增不改；回放 / 压缩 / 语义抽取对未知 type 一律跳过（同 `session/title`）。
EVENT_SCRATCH_RUN = "scratch/run"

#: **库内命令执行审计**（第一期：`pwsh` / `cmd` 两把执行工具，2026-10-06；设计见
#: `docs/design/agent-capabilities.md` 附录 Z）。每次**工具被调用**追加一条（含边界拒绝：workdir
#: 越界 / 解释器缺失等 ⇒ 工具体执行到但未启动进程），载荷 `{command, description, workdir, shell,
#: interpreter(实际解释器+版本), interpreterPath, interpreterVersion, exitCode, timedOut, durationMs,
#: bytes, truncated, digest, source}` —— **不含 stdout/stderr 全文**（只记 `bytes` 与 `digest`）。
#: 审批**被拒**的那次工具体不被调用 ⇒ 无此事件（由 `approval/asked`/`approval/decided` 留痕，
#: 与 Z.6-④「拒绝审批 ⇒ 无 exec/run 审计」一致）。事件类型只增不改；回放 / 压缩 / 语义抽取对
#: 未知 type 一律跳过（同 `session/title`）。与上几条同因**追加在文件末尾** ⇒ 零锚点漂移。
EVENT_EXEC_RUN = "exec/run"

#: **复习事实源写入审计**（R2：`review/**` 领域工具，2026-10-10；需求单 `memoria_feature_requests.md` §3）。
#: 每次 `review_cards_upsert` / `review_card_disable` / `review_error_add` **成功落盘后**追加一条，载荷只有
#: `{tool, txid, session_id, rel_path, added, updated, total}` —— **不含卡面 / 错题正文**（同 `exec/run` 的"只记事实"口径）。
#: 事件类型只增不改；回放 / 压缩 / 语义抽取对未知 type 一律跳过（同 `session/title`）。
#: 与上几条同因**追加在文件末尾** ⇒ 零锚点漂移。
EVENT_REVIEW_WRITE = "review/write"


# ── WP5：S10 curation 写路径的 append-only hash-chain audit（与上面的会话审计分开）────
# 位置：<kb>/.memoria/agent/audit/graph/curation/events.jsonl（过程数据，非事实源）。
# 主链只追加；每条绑定 prev_event_sha/event_sha；断链/篡改 fail-closed。
CURATION_AUDIT_SCHEMA = "curation-audit/v1"
CURATION_AUDIT_SUBDIR = "curation"
CURATION_AUDIT_EVENTS = (
    "PROPOSAL_CREATED",
    "APPROVED",
    "REJECTED",
    "PREFLIGHT_OK",
    "BACKUP_OK",
    "APPLY_STARTED",
    "APPLIED",
    "VERIFIED",
    "FAILED",
    "UNDO",
    "ROLLBACK",
    "UNDONE",
)

_CURATION_AUDIT_LOCK = __import__("threading").Lock()


class CurationAuditError(RuntimeError):
    """audit 写入/链校验失败；调用方必须 fail-closed（apply 失败并回滚）。"""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.code = "GRAPH_CURATION_AUDIT_FAILED"
        self.message = message


def _curation_canonical(payload: Mapping[str, Any]) -> bytes:
    import json

    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _curation_sha(payload: Mapping[str, Any]) -> str:
    import hashlib

    return hashlib.sha256(_curation_canonical(payload)).hexdigest()


def curation_audit_path(kb_path: str) -> Any:
    from pathlib import Path

    return Path(kb_path) / ".memoria" / "agent" / "audit" / "graph" / CURATION_AUDIT_SUBDIR / "events.jsonl"


def _curation_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def read_curation_events(kb_path: str) -> list[dict[str, Any]]:
    """只读读取并校验 hash chain；断链/篡改抛 CurationAuditError（不修复）。"""
    import json

    path = curation_audit_path(kb_path)
    if not path.is_file():
        return []
    rows: list[dict[str, Any]] = []
    prev = ""
    try:
        with path.open("r", encoding="utf-8") as handle:
            for lineno, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise CurationAuditError(f"audit 第 {lineno} 行不是对象")
                declared = str(row.get("event_sha") or "")
                body = {k: v for k, v in row.items() if k != "event_sha"}
                actual = _curation_sha(body)
                if declared != actual:
                    raise CurationAuditError(f"audit 第 {lineno} 行 hash 不匹配（篡改/半包）")
                if int(row.get("seq") or 0) != len(rows) + 1:
                    raise CurationAuditError(f"audit 第 {lineno} 行 seq 不连续")
                if str(row.get("prev_event_sha") or "") != prev:
                    raise CurationAuditError(f"audit 第 {lineno} 行 prev 断链")
                rows.append(row)
                prev = declared
    except CurationAuditError:
        raise
    except (OSError, ValueError, TypeError) as exc:
        raise CurationAuditError(f"读取 audit 失败：{exc}") from exc
    return rows


def verify_curation_chain(kb_path: str) -> dict[str, Any]:
    rows = read_curation_events(kb_path)
    return {"status": "ok", "event_count": len(rows), "head_event_sha": (rows[-1]["event_sha"] if rows else None)}


def append_curation_event(
    kb_path: str,
    event_type: str,
    *,
    actor: str,
    txid: str | None = None,
    proposal_id: str | None = None,
    proposal_sha256: str | None = None,
    approval_id: str | None = None,
    decision_id: str | None = None,
    edition_before: str | None = None,
    edition_after: str | None = None,
    files: Any = None,
    details: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """追加一条 curation 审计；任何失败抛 `CurationAuditError`（fail-closed）。

    `files` 只存路径 + before/after sha，不存正文/PII。调用方在 apply 过程中必须把
    audit 失败当成 apply 失败并回滚（不得“写成功但审计失败”）。
    """
    import json
    import os

    name = str(event_type or "").strip()
    if name not in CURATION_AUDIT_EVENTS:
        raise CurationAuditError(f"未知 curation 事件类型：{name}")
    path = curation_audit_path(kb_path)
    with _CURATION_AUDIT_LOCK:
        rows = read_curation_events(kb_path)
        prev = rows[-1]["event_sha"] if rows else ""
        row: dict[str, Any] = {
            "schema": CURATION_AUDIT_SCHEMA,
            "seq": len(rows) + 1,
            "event": name,
            "at": _curation_now(),
            "actor": str(actor or ""),
            "txid": str(txid or ""),
            "proposal_id": str(proposal_id or ""),
            "proposal_sha256": str(proposal_sha256 or ""),
            "approval_id": str(approval_id or ""),
            "decision_id": str(decision_id or ""),
            "edition_before": str(edition_before or ""),
            "edition_after": str(edition_after or ""),
            "files": [dict(item) for item in (files or []) if isinstance(item, Mapping)],
            "details": dict(details or {}),
            "prev_event_sha": prev,
        }
        row["event_sha"] = _curation_sha(row)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        except OSError as exc:
            raise CurationAuditError(f"写 audit 失败：{exc}") from exc
        # 写后立刻自检：半包/并发异常时 fail-closed，让 writer 回滚。
        verify_curation_chain(kb_path)
        return row


