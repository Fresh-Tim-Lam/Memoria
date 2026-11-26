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
NEXT_STEP_HUMAN_CONFIRM = "human_confirm_required"


class ProposalStoreError(RuntimeError):
    """proposal store 写入/读取失败（调用方应转成工具错误，不得假装成功）。"""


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


def save_proposal(
    kb_path: str,
    proposal: Mapping[str, Any],
    *,
    session_id: str | None = None,
) -> dict[str, Any]:
    """幂等持久化 proposal；返回 ``{proposal_id,path,proposal_sha256,created}``。

    重复提交同一 `proposal_id`：
    - 已有 `proposal.json` 且 sha 相同 ⇒ 返回 ``created=False``，不改 proposal；
    - sha 不同 ⇒ 抛 `ProposalStoreError`（不可变，禁止覆盖）。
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
        if existing.get("proposal_sha256") != payload.get("proposal_sha256"):
            raise ProposalStoreError(f"proposal 不可变：{proposal_id} 已存在且内容不同")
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
