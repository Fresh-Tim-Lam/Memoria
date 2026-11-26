# 设计来源：`docs/design/multilevel-graph/S10-ADDENDUM-1.md` A10-1/A10-2；
# `docs/reference/agent-guide/10-data-layout-and-host-embedding.md` §2.22；
# `artifacts/agent/graph-agent-write-path-mvp-design.md` §2。
"""Proposal store（过程数据，不是事实源）。

`propose_write` 只把“将要改什么”写成不可变 proposal；**绝不调用 apply、绝不写正文/sidecar/
manifest/graph/cache**。本模块只负责：

1. 为一次 plan 生成稳定的 `proposal_id`（同内容重复提交幂等）；
2. 生成 canonical JSON / canonical diff / proposal hash；
3. 原子写入 `<kb>/.memoria/agent/proposals/graph/<proposal_id>/proposal.json` 与 `status.json`；
4. 读取既有 proposal。

**硬边界**：
- 目录 `.memoria/agent/proposals/graph/**` 是产品过程数据（可删、可重建），不是事实源；
- proposal 一经写入不可修改；修订只能新 proposal（`supersedes`）；
- 不产生 md/sidecar/manifest/graph.json/cache 写入；
- 同 `proposal_id` 重复提交返回既有 proposal，不产生第二份副作用；
- proposal 不包含审批结果；审批由人后续产生，writer 才能 apply。
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROPOSAL_SCHEMA_VERSION = "curation-proposal/v1"
STATUS_SCHEMA_VERSION = "curation-proposal-status/v1"
PROPOSAL_STORE_REL = Path(".memoria") / "agent" / "proposals" / "graph"
PROPOSAL_TTL_SECONDS = 24 * 60 * 60
MAX_OBJECTS = 100
MAX_PROPOSAL_BYTES = 1024 * 1024

#: 过程目录（不算 edition / 不参与事实 hash）
_PROCESS_DIR_PARTS = frozenset({".git", ".memoria/agent", ".memoria/cache", ".memoria/build"})

STATUS_PROPOSED = "PROPOSED"
STATUS_APPROVED = "APPROVED"
STATUS_PREFLIGHT_OK = "PREFLIGHT_OK"
STATUS_REJECTED = "REJECTED"
STATUS_VERIFIED = "VERIFIED"
STATUS_UNDONE = "UNDONE"
NEXT_STEP_HUMAN_CONFIRM = "human_confirm_required"
NEXT_STEP_PREFLIGHT = "preflight_ready"
APPROVER_ROLES = frozenset({"human", "presenter"})
WRITER_ROLE = "writer"


class ProposalStoreError(RuntimeError):
    """proposal store / approval / preflight 失败（调用方转成结构化错误，不得假装成功）。"""

    def __init__(self, message: str, code: str = "GRAPH_CURATION_INPUT_INVALID") -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def canonical_json(value: Any) -> str:
    """稳定 canonical JSON：键排序、紧凑、UTF-8、不转义非 ASCII。"""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_canonical(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _kb_root(kb_path: str) -> Path:
    return Path(os.path.abspath(kb_path or ""))


def _fact_files(root: Path) -> list[Path]:
    """收集 edition 事实文件：正文 md + sidecar + manifest。

    排除过程数据/缓存/构建（`.memoria/agent`、`.memoria/cache`、`.memoria/build`）。
    """
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root).replace("\\", "/")
        rel_dir = "" if rel_dir == "." else rel_dir
        if rel_dir in _PROCESS_DIR_PARTS or any(
            rel_dir == part or rel_dir.startswith(part + "/") for part in _PROCESS_DIR_PARTS
        ):
            dirnames[:] = []
            continue
        for name in filenames:
            full = Path(dirpath) / name
            rel = f"{rel_dir}/{name}" if rel_dir else name
            if rel.endswith(".md"):
                out.append(full)
            elif rel == ".memoria/manifest.yaml":
                out.append(full)
            elif rel.startswith(".memoria/sidecars/"):
                out.append(full)
    return sorted(out, key=lambda p: p.relative_to(root).as_posix())


def compute_expected_edition(kb_path: str) -> str:
    """对事实文件做确定性 SHA-256（**只读**，不含过程数据/缓存）。

    这不是 S6 的 canonical edition（S6 由 DataSource 派生）；proposal 阶段没有 DataSource，
    用它作为 CAS 基准即可：事实文件任一变化都会改变它，proposal store 自身变化不会。
    """
    root = _kb_root(kb_path)
    digest = hashlib.sha256()
    for path in _fact_files(root):
        rel = path.relative_to(root).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        try:
            digest.update(path.read_bytes())
        except OSError as exc:  # 文件在读期间被删/不可读 ⇒ CAS 基准不可信，拒绝提案
            raise ProposalStoreError(f"无法读取事实文件 {rel}: {exc}") from exc
        digest.update(b"\0")
    return digest.hexdigest()


def _ops_without_txid(plan: Mapping[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for item in plan.get("ops") or []:
        if isinstance(item, Mapping):
            row = {str(k): v for k, v in item.items()}
            out.append(row)
    return out


def proposal_id_for(kb_path: str, plan: Mapping[str, Any], expected_edition: str) -> str:
    """稳定 id：同 kb + 同 edition + 同 intent + 同 ops ⇒ 同 proposal_id。

    显式排除 `txid`/时间戳：重复提交不能因“这一秒的 txid 不同”产生第二份副作用。
    """
    seed = {
        "schema_version": PROPOSAL_SCHEMA_VERSION,
        "kb_id": _kb_root(kb_path).name,
        "origin": "agent",
        "expected_edition": expected_edition,
        "intent": str(plan.get("intent") or ""),
        "ops": _ops_without_txid(plan),
    }
    return "pw_" + sha256_canonical(seed)[:32]


def _canonical_diff(preview: Mapping[str, Any]) -> dict[str, Any]:
    files: list[dict[str, Any]] = []
    for row in preview.get("files") or []:
        if not isinstance(row, Mapping):
            continue
        ops: list[dict[str, Any]] = []
        for item in row.get("ops") or []:
            if not isinstance(item, Mapping):
                continue
            ops.append(
                {
                    "op_id": item.get("op_id"),
                    "op": item.get("op"),
                    "action": item.get("action"),
                    "lines_changed": list(item.get("lines_changed") or []),
                    "diff": list(item.get("diff") or []),
                }
            )
        files.append(
            {
                "file": row.get("file"),
                "lines_changed": list(row.get("lines_changed") or []),
                "ops": ops,
            }
        )
    diff = {
        "schema": "curation-diff/v1",
        "files": files,
        "base_versions": dict(preview.get("base_versions") or {}),
    }
    diff["sha256"] = sha256_canonical({k: v for k, v in diff.items() if k != "sha256"})
    return diff


def _objects_from_ops(ops: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    object_kind = {
        "upsert_kp": "kp",
        "delete_kp": "kp",
        "rename_kp": "kp",
        "attach_links": "edge",
        "detach_links": "edge",
        "upsert_edge": "edge",
        "curate_contain": "curation",
    }
    out: list[dict[str, Any]] = []
    for op in ops:
        name = str(op.get("op") or "")
        out.append(
            {
                "kind": object_kind.get(name, "file"),
                "op": name,
                "op_id": op.get("op_id"),
                "file": op.get("file"),
                "payload": dict(op),
            }
        )
    return out


def _evidence_from_ops(ops: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    evidence: list[dict[str, Any]] = []
    for op in ops:
        op_id = str(op.get("op_id") or "")
        file = op.get("file")
        quote = op.get("expect") or op.get("anchor_text")
        line_start = line_end = None
        rng = op.get("range")
        if isinstance(rng, Mapping):
            start = rng.get("start")
            end = rng.get("end")
            if isinstance(start, Mapping) and isinstance(start.get("line"), int):
                line_start = int(start["line"])
            if isinstance(end, Mapping) and isinstance(end.get("line"), int):
                line_end = int(end["line"])
        row: dict[str, Any] = {"kind": "plan_op", "ref": op_id, "file": file}
        if line_start is not None:
            row["line_start"] = line_start
        if line_end is not None:
            row["line_end"] = line_end
        if isinstance(quote, str) and quote:
            row["quote"] = quote[:500]
            row["quote_sha256"] = hashlib.sha256(quote.encode("utf-8")).hexdigest()
        evidence.append(row)
    if not evidence:
        evidence.append({"kind": "intent", "ref": "intent"})
    return evidence


def _risk_from_ops(ops: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    names = {str(op.get("op") or "") for op in ops}
    high = {"delete_file", "rename_file", "move_file"}
    medium = {"replace_lines", "insert_lines", "delete_lines", "upsert_block", "rename_kp"}
    if names & high:
        level = "high"
    elif names & medium:
        level = "medium"
    else:
        level = "low"
    files = sorted({str(op.get("file") or "") for op in ops if op.get("file")})
    return {
        "level": level,
        "reversible": True,
        "backup_required": True,
        "blast_radius": {
            "object_count": len(ops),
            "files": files,
            "station_identity_touched": False,
            "cache_rebuild": True,
        },
        "notes": [
            "proposal-only；尚未 apply；由人确认后由产品 writer 执行",
            "备份必须先于 apply；失败零写入",
        ],
    }


def _rollback_plan(ops: Sequence[Mapping[str, Any]], diff: Mapping[str, Any]) -> dict[str, Any]:
    files = [str(row.get("file") or "") for row in (diff.get("files") or []) if isinstance(row, Mapping)]
    return {
        "strategy": "undo_step",
        "backup_required": True,
        "backup_scope": ["md", "sidecar", "manifest", "graph", "cache", "pending"],
        "files": files,
        "notes": [
            "apply 前必须生成 KB 外 BEFORE 全量快照 + BEFORE-manifest.json",
            "失败/中断 ⇒ 恢复 BEFORE，零写入；undo 需人请求",
        ],
    }


def _postconditions(ops: Sequence[Mapping[str, Any]], diff: Mapping[str, Any]) -> list[dict[str, Any]]:
    files = [str(row.get("file") or "") for row in (diff.get("files") or []) if isinstance(row, Mapping)]
    return [
        {"assert": "target_files_match_canonical_diff", "expect": files or []},
        {"assert": "no_station_nav_presentation_persisted", "expect": True},
        {"assert": "expected_edition_changes_after_apply", "expect": True},
        {"assert": "validate_kb_and_graph_audit_ok", "expect": True},
        {"assert": "object_count", "expect": len(ops)},
    ]


def build_proposal(
    kb_path: str,
    plan: Mapping[str, Any],
    preview: Mapping[str, Any],
    *,
    session_id: str | None = None,
    created_at: str | None = None,
    expected_edition: str | None = None,
) -> dict[str, Any]:
    """由已验证/试算通过的 plan 生成不可变 proposal 对象（不落盘）。"""
    ops = [op for op in (plan.get("ops") or []) if isinstance(op, Mapping)]
    if len(ops) > MAX_OBJECTS:
        raise ProposalStoreError(f"proposal 对象数 {len(ops)} 超过上限 {MAX_OBJECTS}")
    edition = expected_edition or compute_expected_edition(kb_path)
    kb_id = _kb_root(kb_path).name
    diff = _canonical_diff(preview)
    proposal_id = proposal_id_for(kb_path, plan, edition)
    now = created_at or utc_now_iso()
    proposal: dict[str, Any] = {
        "schema_version": PROPOSAL_SCHEMA_VERSION,
        "proposal_id": proposal_id,
        "origin": "agent",
        "kb_id": kb_id,
        "expected_edition": edition,
        "created_at": now,
        "session_id": session_id or "agent-auto",
        "target": {
            "kind": "batch",
            "kb_id": kb_id,
            "expected_edition": edition,
        },
        "objects": _objects_from_ops(ops),
        "kp": [obj for obj in _objects_from_ops(ops) if obj.get("kind") == "kp"],
        "range": [
            op.get("range")
            for op in ops
            if isinstance(op.get("range"), Mapping)
        ],
        "edge": [obj for obj in _objects_from_ops(ops) if obj.get("kind") == "edge"],
        "patch": [
            {
                "op": op.get("op"),
                "op_id": op.get("op_id"),
                "file": op.get("file"),
                "before_sha256": (preview.get("base_versions") or {}).get(str(op.get("file") or "")),
                "after_sha256": None,
            }
            for op in ops
        ],
        "plan": dict(plan),
        "preview": {
            "previewed": bool(preview.get("previewed")),
            "files": list(preview.get("files") or []),
            "base_versions": dict(preview.get("base_versions") or {}),
        },
        "diff": diff,
        "canonical_diff_sha256": diff["sha256"],
        "rationale": str(plan.get("intent") or "").strip() or "（未提供 intent）",
        "evidence": _evidence_from_ops(ops),
        "risk": _risk_from_ops(ops),
        "rollback_plan": _rollback_plan(ops, diff),
        "postconditions": _postconditions(ops, diff),
        "approval_requirements": {
            "required_roles": ["human"],
            "must_review": ["diff", "risk", "rollback_plan", "evidence"],
            "ttl_s": PROPOSAL_TTL_SECONDS,
            "one_time": True,
            "decision_id_required": True,
            # 审批由人后续产生；proposal 阶段没有 approval_id，显式置空（不是可复用令牌）。
            "approval_id": None,
        },
        "limits": {"max_objects": MAX_OBJECTS, "max_bytes": MAX_PROPOSAL_BYTES},
        "next_step": NEXT_STEP_HUMAN_CONFIRM,
    }
    # 顶层预算：canonical diff/preview 可能较大；超限拒绝（A10-1 limits）
    if len(canonical_json(proposal).encode("utf-8")) > MAX_PROPOSAL_BYTES:
        raise ProposalStoreError("proposal 超过 max_bytes 限制")
    proposal["proposal_sha256"] = sha256_canonical(
        {k: v for k, v in proposal.items() if k != "proposal_sha256"}
    )
    return proposal


def _proposal_dir(kb_path: str, proposal_id: str) -> Path:
    root = _kb_root(kb_path).resolve()
    if not proposal_id or "/" in proposal_id or "\\" in proposal_id or proposal_id in {".", ".."}:
        raise ProposalStoreError(f"非法 proposal_id: {proposal_id!r}")
    target = (root / PROPOSAL_STORE_REL / proposal_id).resolve()
    if os.path.commonpath([str(root), str(target)]) != str(root):
        raise ProposalStoreError("proposal 路径越界")
    return target


def proposal_file(kb_path: str, proposal_id: str) -> Path:
    return _proposal_dir(kb_path, proposal_id) / "proposal.json"


def status_file(kb_path: str, proposal_id: str) -> Path:
    return _proposal_dir(kb_path, proposal_id) / "status.json"


def _atomic_write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _status_payload(proposal: Mapping[str, Any]) -> dict[str, Any]:
    created_at = str(proposal.get("created_at") or utc_now_iso())
    return {
        "schema_version": STATUS_SCHEMA_VERSION,
        "proposal_id": proposal.get("proposal_id"),
        "proposal_sha256": proposal.get("proposal_sha256"),
        "status": STATUS_PROPOSED,
        "created_at": created_at,
        "expires_at": _expires_at(created_at),
        "next_step": NEXT_STEP_HUMAN_CONFIRM,
        "applied": False,
        "approval_id": None,
    }


def _expires_at(created_at: str) -> str:
    try:
        dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    except ValueError:
        dt = datetime.now(timezone.utc)
    return (
        datetime.fromtimestamp(dt.timestamp() + PROPOSAL_TTL_SECONDS, tz=timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _same_proposal_intent(existing: Mapping[str, Any], incoming: Mapping[str, Any]) -> bool:
    """同 proposal_id 的语义核心是否一致；忽略时间/txid 等提交元数据。"""
    def core(row: Mapping[str, Any]) -> Any:
        plan = row.get("plan") if isinstance(row.get("plan"), Mapping) else {}
        return {
            "proposal_id": row.get("proposal_id"),
            "expected_edition": row.get("expected_edition"),
            "intent": plan.get("intent"),
            "ops": plan.get("ops") or [],
        }

    return canonical_json(core(existing)) == canonical_json(core(incoming))


def _curation_audit(
    kb_path: str,
    event: str,
    *,
    actor: str,
    proposal: Mapping[str, Any],
    status: Mapping[str, Any] | None = None,
    edition_after: str | None = None,
    details: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """append-only audit; 失败转结构化错误（调用方按 fail-closed 处理）。"""
    from memoria.services.agent.audit import CurationAuditError, append_curation_event

    approval = (status or {}).get("approval") if isinstance((status or {}).get("approval"), Mapping) else {}
    try:
        return append_curation_event(
            kb_path,
            event,
            actor=actor,
            txid=str((status or {}).get("txid") or ""),
            proposal_id=str(proposal.get("proposal_id") or ""),
            proposal_sha256=str(proposal.get("proposal_sha256") or ""),
            approval_id=str((approval or {}).get("approval_id") or ""),
            decision_id=str((approval or {}).get("decision_id") or (status or {}).get("decision_id") or ""),
            edition_before=str(proposal.get("expected_edition") or ""),
            edition_after=str(edition_after or ""),
            files=[
                {"path": str(row.get("file") or "")}
                for row in ((proposal.get("diff") or {}).get("files") or [])
                if isinstance(row, Mapping)
            ],
            details=details,
        )
    except CurationAuditError as exc:
        raise ProposalStoreError(exc.message, exc.code) from exc


def save_proposal(
    kb_path: str,
    proposal: Mapping[str, Any],
    *,
    session_id: str | None = None,
) -> dict[str, Any]:
    """幂等持久化 proposal；返回 ``{proposal_id,path,proposal_sha256,created}``。

    重复提交同一 `proposal_id`：
    - 已有 `proposal.json` 且语义核心（edition/intent/ops）相同 ⇒ 返回 ``created=False``，
      不覆盖既有 proposal（`created_at`/`txid` 等提交元数据可以不同）；
    - 核心不同 ⇒ 抛 `ProposalStoreError`（不可变，禁止覆盖）。
    """
    proposal_id = str(proposal.get("proposal_id") or "")
    if not proposal_id:
        raise ProposalStoreError("proposal 缺少 proposal_id")
    folder = _proposal_dir(kb_path, proposal_id)
    path = folder / "proposal.json"
    status_path = folder / "status.json"
    payload = dict(proposal)
    if path.exists():
        existing = load_proposal(kb_path, proposal_id)
        if not _same_proposal_intent(existing, payload):
            raise ProposalStoreError(f"proposal 不可变：{proposal_id} 已存在且语义内容不同")
        if not status_path.exists():
            _atomic_write_json(status_path, _status_payload(existing))
        return {
            "proposal_id": proposal_id,
            "path": str(path),
            "proposal_sha256": existing.get("proposal_sha256"),
            "created": False,
        }
    if len(canonical_json(payload).encode("utf-8")) > MAX_PROPOSAL_BYTES:
        raise ProposalStoreError("proposal 超过 max_bytes 限制")
    _atomic_write_json(path, payload)
    _atomic_write_json(status_path, _status_payload(payload))
    _curation_audit(
        kb_path,
        "PROPOSAL_CREATED",
        actor=str(payload.get("origin") or "agent"),
        proposal=payload,
        status=_status_payload(payload),
        details={"source": "propose_write"},
    )
    return {
        "proposal_id": proposal_id,
        "path": str(path),
        "proposal_sha256": payload.get("proposal_sha256"),
        "created": True,
    }


def load_proposal(kb_path: str, proposal_id: str) -> dict[str, Any]:
    path = proposal_file(kb_path, proposal_id)
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ProposalStoreError(f"读取 proposal 失败 {proposal_id}: {exc}") from exc
    if not isinstance(data, dict):
        raise ProposalStoreError(f"proposal 不是对象: {proposal_id}")
    declared = data.get("proposal_sha256")
    actual = sha256_canonical({k: v for k, v in data.items() if k != "proposal_sha256"})
    if declared != actual:
        raise ProposalStoreError(f"proposal hash 不匹配: {proposal_id}")
    return data


# ── WP3：approve / reject / preflight（人确认）────────────────────────────────

def _require_actor(actor_role: str, *, allowed: frozenset[str]) -> str:
    role = str(actor_role or "").strip().lower()
    if role not in allowed:
        raise ProposalStoreError(
            f"角色 {role or '(empty)'} 不允许此操作；只允许 {sorted(allowed)}（agent 工具不可达）",
            "GRAPH_WRITE_FORBIDDEN",
        )
    return role


def load_status(kb_path: str, proposal_id: str) -> dict[str, Any]:
    path = status_file(kb_path, proposal_id)
    if not path.is_file():
        return _status_payload(load_proposal(kb_path, proposal_id))
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ProposalStoreError(f"读取 proposal status 失败 {proposal_id}: {exc}") from exc
    if not isinstance(data, dict):
        raise ProposalStoreError(f"proposal status 不是对象: {proposal_id}")
    return data


def _write_status(kb_path: str, proposal_id: str, status: Mapping[str, Any]) -> dict[str, Any]:
    payload = dict(status)
    payload.setdefault("schema_version", STATUS_SCHEMA_VERSION)
    payload["proposal_id"] = proposal_id
    _atomic_write_json(status_file(kb_path, proposal_id), payload)
    return payload


def _history_append(status: Mapping[str, Any], event: str, actor: str, extra: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
    history = [dict(row) for row in (status.get("history") or []) if isinstance(row, Mapping)]
    row = {"event": event, "at": utc_now_iso(), "actor": actor}
    if extra:
        row.update({str(k): v for k, v in extra.items()})
    history.append(row)
    return history


def _approval_from_status(status: Mapping[str, Any]) -> dict[str, Any]:
    approval = status.get("approval")
    if not isinstance(approval, Mapping):
        raise ProposalStoreError("proposal 尚未 approval", "GRAPH_CURATION_APPROVAL_REQUIRED")
    return dict(approval)


def approve_proposal(
    kb_path: str,
    proposal_id: str,
    *,
    approved_by: str,
    decision_id: str,
    actor_role: str = "presenter",
    ttl_s: int | None = None,
) -> dict[str, Any]:
    """PROPOSED → APPROVED；只有 human/presenter；agent 调用一律拒绝。"""
    _require_actor(actor_role, allowed=APPROVER_ROLES)
    proposal = load_proposal(kb_path, proposal_id)
    status = load_status(kb_path, proposal_id)
    current = str(status.get("status") or STATUS_PROPOSED)
    if current in {STATUS_APPROVED, STATUS_PREFLIGHT_OK}:
        raise ProposalStoreError("proposal 已批准，不能重复 approve", "GRAPH_CURATION_APPROVAL_INVALID")
    if current != STATUS_PROPOSED:
        raise ProposalStoreError(f"proposal 状态 {current} 不能 approve", "GRAPH_CURATION_APPROVAL_INVALID")
    from memoria.services.agent.approvals import issue_approval_token

    ttl = int(ttl_s or PROPOSAL_TTL_SECONDS)
    try:
        token = issue_approval_token(
            proposal, approved_by=approved_by, decision_id=decision_id, ttl_s=ttl
        )
    except Exception as exc:  # ApprovalTokenError / 兼容调用方
        code = getattr(exc, "code", "GRAPH_CURATION_APPROVAL_INVALID")
        raise ProposalStoreError(str(exc), code) from exc
    updated = dict(status)
    updated.update(
        {
            "status": STATUS_APPROVED,
            "approved_by": token.approved_by,
            "approved_at": token.approved_at,
            "approval_id": token.approval_id,
            "decision_id": token.decision_id,
            "approval": token.to_dict(),
            "approval_used": False,
            "next_step": NEXT_STEP_PREFLIGHT,
        }
    )
    updated["history"] = _history_append(updated, "approve", token.approved_by, {"approval_id": token.approval_id})
    _write_status(kb_path, proposal_id, updated)
    _curation_audit(
        kb_path,
        "APPROVED",
        actor=str(actor_role),
        proposal=proposal,
        status=updated,
        details={"approved_by": token.approved_by, "decision_id": token.decision_id},
    )
    return {
        "status": "ok",
        "proposal_id": proposal_id,
        "proposal_sha256": proposal.get("proposal_sha256"),
        "approval": token.to_dict(),
        "approval_id": token.approval_id,
        "next_step": "preflight_required",
    }


def reject_proposal(
    kb_path: str,
    proposal_id: str,
    *,
    rejected_by: str,
    reason: str,
    actor_role: str = "presenter",
    decision_id: str | None = None,
) -> dict[str, Any]:
    """PROPOSED → REJECTED；只有 human/presenter。拒绝后不产生 token、不能 preflight。"""
    _require_actor(actor_role, allowed=APPROVER_ROLES)
    proposal = load_proposal(kb_path, proposal_id)
    status = load_status(kb_path, proposal_id)
    if str(status.get("status") or STATUS_PROPOSED) != STATUS_PROPOSED:
        raise ProposalStoreError("只有 PROPOSED 可 reject", "GRAPH_CURATION_APPROVAL_INVALID")
    if not str(reason or "").strip():
        raise ProposalStoreError("reject 必须给 reason", "GRAPH_CURATION_INPUT_INVALID")
    updated = dict(status)
    updated.update(
        {
            "status": STATUS_REJECTED,
            "rejected_by": str(rejected_by or "presenter"),
            "rejected_at": utc_now_iso(),
            "reject_reason": str(reason),
            "decision_id": str(decision_id or ""),
            "next_step": None,
        }
    )
    updated["history"] = _history_append(updated, "reject", str(rejected_by or "presenter"), {"reason": str(reason)})
    _write_status(kb_path, proposal_id, updated)
    _curation_audit(
        kb_path,
        "REJECTED",
        actor=str(actor_role),
        proposal=proposal,
        status=updated,
        details={"rejected_by": str(rejected_by or "presenter"), "reason": str(reason)},
    )
    return {
        "status": "ok",
        "proposal_id": proposal_id,
        "proposal_sha256": proposal.get("proposal_sha256"),
        "proposal_status": STATUS_REJECTED,
    }


def _policy_check(proposal: Mapping[str, Any], plan: Mapping[str, Any]) -> tuple[bool, str]:
    """G8：禁止 graph.json / station/nav/presentation 作为 proposal 目标。"""
    raw = canonical_json({"target": proposal.get("target"), "ops": plan.get("ops") or []}).lower()
    if "graph.json" in raw:
        return False, "proposal 目标包含 graph.json（禁止）"
    if "presentation/" in raw or "presentation\\" in raw:
        return False, "proposal 目标包含 presentation（禁止）"
    for op in plan.get("ops") or []:
        if not isinstance(op, Mapping):
            continue
        verb = str(op.get("op") or "")
        if verb.startswith("graph_") or verb in {"apply", "preflight", "approve"}:
            return False, f"proposal 含禁止 op：{verb}"
    return True, "no graph.json/station-nav/presentation target"


def preflight_proposal(
    kb_path: str,
    proposal_id: str,
    *,
    actor_role: str = "presenter",
    service: Any = None,
) -> dict[str, Any]:
    """APPROVED → PREFLIGHT_OK：重跑 validate/preview + 可读 G1–G10；不 backup/apply。"""
    _require_actor(actor_role, allowed=APPROVER_ROLES)
    proposal = load_proposal(kb_path, proposal_id)
    status = load_status(kb_path, proposal_id)
    if str(status.get("status") or "") not in {STATUS_APPROVED, STATUS_PREFLIGHT_OK}:
        raise ProposalStoreError("proposal 未 APPROVED，不能 preflight", "GRAPH_CURATION_APPROVAL_REQUIRED")
    approval = _approval_from_status(status)
    from memoria.services.agent.approvals import ApprovalTokenError, validate_approval_token

    try:
        validate_approval_token(approval, proposal)
    except ApprovalTokenError as exc:
        raise ProposalStoreError(exc.message, exc.code) from exc
    if status.get("approval_used"):
        raise ProposalStoreError("approval 已被使用（一次性 token）", "GRAPH_CURATION_APPROVAL_INVALID")
    expected = str(proposal.get("expected_edition") or "")
    current = compute_expected_edition(kb_path)
    if expected != current:
        raise ProposalStoreError("expected_edition 与当前事实 edition 不一致", "GRAPH_EDITION_STALE")

    plan = proposal.get("plan")
    if not isinstance(plan, Mapping):
        raise ProposalStoreError("proposal 缺 plan", "GRAPH_CURATION_INPUT_INVALID")
    # G8 先做静态策略检查（不读盘）。
    policy_ok, policy_detail = _policy_check(proposal, plan)
    if not policy_ok:
        raise ProposalStoreError(policy_detail, "GRAPH_CURATION_TARGET_INVALID")

    from memoria.services.agent.plan import preflight_plan
    from memoria.services.agent.tools.kb import kb_read_only

    with kb_read_only(kb_path):
        recomputed = preflight_plan(kb_path, plan, service=service)
    if recomputed.get("status") != "ok":
        checked = recomputed.get("checked") or {}
        raise ProposalStoreError(
            "preflight validate/preview 失败: "
            + "; ".join(str(row.get("message") or row.get("code")) for row in (checked.get("errors") or [])),
            "GRAPH_CURATION_INPUT_INVALID",
        )
    new_diff = _canonical_diff(recomputed["preview"])
    if new_diff.get("sha256") != proposal.get("canonical_diff_sha256"):
        raise ProposalStoreError("preflight canonical diff 与 proposal 不一致（proposal/事实已变）", "GRAPH_CURATION_CONFLICT")
    if (recomputed["preview"].get("base_versions") or {}) != ((proposal.get("preview") or {}).get("base_versions") or {}):
        raise ProposalStoreError("preflight base_versions 与 proposal 不一致", "GRAPH_EDITION_STALE")

    gates = [
        {"gate": "G1", "result": "ok", "detail": "proposal hash/immutable"},
        {"gate": "G2", "result": "ok", "detail": f"approval_id={approval.get('approval_id')}"},
        {"gate": "G3", "result": "ok", "detail": "expected_edition == current; base_versions match"},
        {"gate": "G4", "result": "reserved", "detail": "writer role preflight gate reserved (WP4)"},
        {"gate": "G5", "result": "reserved", "detail": "writer lock reserved (WP4)"},
        {"gate": "G6", "result": "reserved", "detail": "backup not performed in preflight"},
        {"gate": "G7", "result": "ok", "detail": "validate/preview/canonical diff match"},
        {"gate": "G8", "result": "ok", "detail": policy_detail},
        {"gate": "G9", "result": "reserved", "detail": "audit sink reserved (WP4)"},
        {"gate": "G10", "result": "reserved", "detail": "recovery check reserved (WP4)"},
    ]
    report = {
        "status": "ok",
        "proposal_id": proposal_id,
        "proposal_sha256": proposal.get("proposal_sha256"),
        "approval_id": approval.get("approval_id"),
        "expected_edition": expected,
        "checked_at": utc_now_iso(),
        "gates": gates,
        "diff_sha256": new_diff.get("sha256"),
        "preview_files": [row.get("file") for row in (recomputed["preview"].get("files") or [])],
        "backup_performed": False,
        "apply_performed": False,
    }
    updated = dict(status)
    updated.update(
        {
            "status": STATUS_PREFLIGHT_OK,
            "preflight": report,
            "preflight_at": report["checked_at"],
            "next_step": "writer_apply_required",
        }
    )
    updated["history"] = _history_append(updated, "preflight", str(actor_role), {"approval_id": approval.get("approval_id")})
    _write_status(kb_path, proposal_id, updated)
    _curation_audit(
        kb_path,
        "PREFLIGHT_OK",
        actor=str(actor_role),
        proposal=proposal,
        status=updated,
        edition_after=expected,
        details={"gates": gates, "diff_sha256": new_diff.get("sha256")},
    )
    return report


def consume_approval(kb_path: str, proposal_id: str, *, actor_role: str = WRITER_ROLE) -> dict[str, Any]:
    """一次性消费 approval；WP3 只提供接口，WP4 apply 前调用。重复消费拒绝。"""
    if str(actor_role or "").strip().lower() != WRITER_ROLE:
        raise ProposalStoreError("只有 writer 可消费 approval", "GRAPH_WRITE_FORBIDDEN")
    proposal = load_proposal(kb_path, proposal_id)
    status = load_status(kb_path, proposal_id)
    if str(status.get("status") or "") != STATUS_PREFLIGHT_OK:
        raise ProposalStoreError("proposal 未 PREFLIGHT_OK，不能消费 approval", "GRAPH_CURATION_APPROVAL_REQUIRED")
    if status.get("approval_used"):
        raise ProposalStoreError("approval 已被使用（一次性 token）", "GRAPH_CURATION_APPROVAL_INVALID")
    approval = _approval_from_status(status)
    from memoria.services.agent.approvals import ApprovalTokenError, validate_approval_token

    try:
        validate_approval_token(approval, proposal)
    except ApprovalTokenError as exc:
        raise ProposalStoreError(exc.message, exc.code) from exc
    updated = dict(status)
    updated["approval_used"] = True
    updated["approval_used_at"] = utc_now_iso()
    updated["history"] = _history_append(updated, "consume_approval", WRITER_ROLE, {"approval_id": approval.get("approval_id")})
    _write_status(kb_path, proposal_id, updated)
    return {"status": "ok", "proposal_id": proposal_id, "approval_id": approval.get("approval_id"), "used": True}


def list_proposals(kb_path: str, *, status_filter: str | None = None) -> list[dict[str, Any]]:
    """列出 proposal 摘要（不返回 token signature）；可选状态过滤。"""
    root = _kb_root(kb_path) / PROPOSAL_STORE_REL
    if not root.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for folder in sorted(root.iterdir(), key=lambda p: p.name):
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        try:
            proposal = load_proposal(kb_path, folder.name)
            status = load_status(kb_path, folder.name)
        except ProposalStoreError as exc:
            out.append({"proposal_id": folder.name, "status": "ERROR", "error": exc.message})
            continue
        current = str(status.get("status") or STATUS_PROPOSED)
        if status_filter and current != status_filter:
            continue
        approval = status.get("approval") if isinstance(status.get("approval"), Mapping) else {}
        out.append(
            {
                "proposal_id": folder.name,
                "status": current,
                "proposal_sha256": proposal.get("proposal_sha256"),
                "expected_edition": proposal.get("expected_edition"),
                "created_at": proposal.get("created_at"),
                "session_id": proposal.get("session_id"),
                "rationale": proposal.get("rationale"),
                "risk": proposal.get("risk"),
                "diff_sha256": proposal.get("canonical_diff_sha256"),
                "approval_id": approval.get("approval_id") if isinstance(approval, Mapping) else None,
                "approved_by": status.get("approved_by"),
                "approval_used": bool(status.get("approval_used")),
                "preflight_ok": current == STATUS_PREFLIGHT_OK,
                "next_step": status.get("next_step"),
            }
        )
    return out


def mark_applied(
    kb_path: str,
    proposal_id: str,
    *,
    txid: str,
    backup_dir: str,
    edition_after: str,
    verified: bool = True,
) -> dict[str, Any]:
    """writer 成功后写 status：PREFLIGHT_OK → VERIFIED（含 txid/backup）。"""
    status = load_status(kb_path, proposal_id)
    if str(status.get("status") or "") != STATUS_PREFLIGHT_OK:
        raise ProposalStoreError("只有 PREFLIGHT_OK 可标记 APPLIED/VERIFIED", "GRAPH_CURATION_APPLY_FAILED")
    updated = dict(status)
    updated.update(
        {
            "status": STATUS_VERIFIED if verified else STATUS_PREFLIGHT_OK,
            "txid": str(txid),
            "backup_dir": str(backup_dir),
            "applied_at": utc_now_iso(),
            "edition_after": str(edition_after),
            "verified": bool(verified),
            "next_step": "undo_available" if verified else "writer_apply_required",
        }
    )
    updated["history"] = _history_append(updated, "apply", WRITER_ROLE, {"txid": str(txid)})
    _write_status(kb_path, proposal_id, updated)
    return {"status": "ok", "proposal_id": proposal_id, "status_value": updated["status"], "txid": str(txid)}


def mark_undone(
    kb_path: str,
    proposal_id: str,
    *,
    txid: str,
    edition_after: str,
) -> dict[str, Any]:
    """undo 成功后写 status，保留 txid 供审计。"""
    status = load_status(kb_path, proposal_id)
    updated = dict(status)
    updated.update(
        {
            "status": STATUS_UNDONE,
            "undone_at": utc_now_iso(),
            "edition_after_undo": str(edition_after),
            "next_step": "human_confirm_required",
        }
    )
    updated["history"] = _history_append(updated, "undo", WRITER_ROLE, {"txid": str(txid)})
    _write_status(kb_path, proposal_id, updated)
    return {"status": "ok", "proposal_id": proposal_id, "status_value": STATUS_UNDONE, "txid": str(txid)}
