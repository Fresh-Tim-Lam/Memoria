# 设计来源：`docs/design/multilevel-graph/S10-ADDENDUM-1.md` A10-4..A10-7；
# `docs/reference/agent-guide/10-data-layout-and-host-embedding.md` §2.22；
# `artifacts/agent/graph-agent-write-path-mvp-design.md` §4–§6。
"""WP4 产品 curation writer：backup-before-apply / staging / atomic swap / verify / undo。

**唯一允许对 live KB 事实层执行 apply 的代码路径**。agent 没有本模块入口；RPC 只由
presenter/human 调起，内部 actor_role 必须是 writer。流程（A10-4，顺序规范性）：

    preflight（已由 proposals 完成）→ backup（KB 外）→ staging apply → verify → swap → staged audit

- backup 失败 / staging 失败 / verify 失败 / swap 失败 ⇒ live 事实层不变；
- backup 是 KB **之外**的 `artifacts/agent/curation-backup/<tx>/BEFORE` 全量快照 + manifest；
- staging 在 KB 外，apply 用既有 `apply_plan` 只作用于 staging；
- swap 后只做**只读**事实校验，不调用会写 cache/graph 的 live 校验；
- undo 从 BEFORE 全量恢复并逐文件 sha 校验；失败 `GRAPH_CURATION_ROLLBACK_FAILED`；
- 本模块不写 VM/presentation/graph.json/cache（staging 的受保护路径在 swap 前从 BEFORE 恢复）。
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from memoria.services.agent import proposals

DEFAULT_BACKUP_ROOT = Path("artifacts") / "agent" / "curation-backup"
BACKUP_SCHEMA = "curation-backup/v1"
JOURNAL_SCHEMA = "curation-journal/v1"
AUDIT_SCHEMA = "curation-audit/v1"
WRITER_ROLE = "writer"
#: writer 不得改写的路径（staging 中 apply 后从 BEFORE 恢复；live 中校验未变）
_PROTECTED_PREFIXES = (".memoria/agent", ".memoria/cache", ".memoria/build")
_PROTECTED_NAMES = ("graph.json",)


class CurationWriterError(RuntimeError):
    """writer 结构化失败；代码对齐 S6-ADDENDUM-6。"""

    def __init__(self, code: str, message: str, *, detail: Mapping[str, Any] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.detail = dict(detail or {})


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _chain_audit(
    kb_path: str,
    event: str,
    proposal: Mapping[str, Any],
    status: Mapping[str, Any],
    *,
    txid: str,
    edition_after: str | None = None,
    files: Any = None,
    details: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """写主 audit hash chain；失败必须让 writer fail-closed/回滚。"""
    from memoria.services.agent.audit import CurationAuditError, append_curation_event

    approval = status.get("approval") if isinstance(status.get("approval"), Mapping) else {}
    try:
        return append_curation_event(
            kb_path,
            event,
            actor=WRITER_ROLE,
            txid=txid,
            proposal_id=str(proposal.get("proposal_id") or ""),
            proposal_sha256=str(proposal.get("proposal_sha256") or ""),
            approval_id=str((approval or {}).get("approval_id") or ""),
            decision_id=str((approval or {}).get("decision_id") or status.get("decision_id") or ""),
            edition_before=str(proposal.get("expected_edition") or ""),
            edition_after=str(edition_after or ""),
            files=files,
            details=details,
        )
    except CurationAuditError as exc:
        raise CurationWriterError(exc.code, exc.message) from exc


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _audit(txdir: Path, event: str, payload: Mapping[str, Any]) -> None:
    txdir.mkdir(parents=True, exist_ok=True)
    row = {"schema": AUDIT_SCHEMA, "event": event, "at": _now(), **dict(payload)}
    with (txdir / "audit.jsonl").open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _file_rows(root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root).as_posix()
        rows.append({"path": rel, "size": path.stat().st_size, "sha256": _sha(path)})
    return rows


def _root_sha(rows: list[dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for row in sorted(rows, key=lambda r: str(r["path"])):
        digest.update(str(row["path"]).encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(row["sha256"]).encode("ascii"))
        digest.update(b"\0")
        digest.update(str(row["size"]).encode("ascii"))
        digest.update(b"\0")
    return digest.hexdigest()


def _ensure_outside_kb(kb_path: str, backup_root: Path) -> Path:
    kb = Path(os.path.abspath(kb_path)).resolve()
    root = backup_root.resolve()
    try:
        root.relative_to(kb)
        inside = True
    except ValueError:
        inside = False
    if inside:
        raise CurationWriterError("GRAPH_CURATION_TARGET_INVALID", "backup_root 必须在 KB 之外")
    return root


def _copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True)


def _create_backup(
    kb_path: str,
    proposal: Mapping[str, Any],
    status: Mapping[str, Any],
    backup_root: Path,
    *,
    txid: str,
) -> dict[str, Any]:
    kb = Path(os.path.abspath(kb_path))
    root = _ensure_outside_kb(kb_path, backup_root)
    txdir = root / txid
    if txdir.exists():
        raise CurationWriterError("GRAPH_CURATION_BACKUP_FAILED", f"备份事务已存在：{txdir}")
    try:
        txdir.mkdir(parents=True, exist_ok=False)
        before = txdir / "BEFORE"
        _copy_tree(kb, before)
        rows = _file_rows(before)
        manifest = {
            "schema": BACKUP_SCHEMA,
            "transaction_id": txid,
            "kb_id": str(proposal.get("kb_id") or kb.name),
            "edition_before": str(proposal.get("expected_edition") or ""),
            "proposal_id": str(proposal.get("proposal_id") or ""),
            "proposal_sha256": str(proposal.get("proposal_sha256") or ""),
            "approval_id": str((status.get("approval") or {}).get("approval_id") or ""),
            "created_at": _now(),
            "writer": {"id": "product-curation-writer", "tool_version": "wp4"},
            "root_sha256": _root_sha(rows),
            "file_count": len(rows),
            "files": [
                {
                    **row,
                    "backup_path": f"BEFORE/{row['path']}",
                }
                for row in rows
            ],
        }
        _write_json(txdir / "BEFORE-manifest.json", manifest)
        _write_json(
            txdir / "journal.json",
            {
                "schema": JOURNAL_SCHEMA,
                "transaction_id": txid,
                "created_at": manifest["created_at"],
                "files": [{"path": row["path"], "before_sha256": row["sha256"], "size": row["size"]} for row in rows],
            },
        )
        _write_json(txdir / "proposal.json", dict(proposal))
        _write_json(txdir / "approval.json", dict(status.get("approval") or {}))
        _audit(txdir, "BACKUP_CREATED", {"txid": txid, "file_count": len(rows), "root_sha256": manifest["root_sha256"]})
        return {"txid": txid, "dir": txdir, "manifest": manifest, "before": before}
    except CurationWriterError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise CurationWriterError("GRAPH_CURATION_BACKUP_FAILED", f"BEFORE 备份失败：{exc}") from exc


def _restore_protected(staging: Path, before: Path) -> None:
    """staging apply 后把 writer 不得触碰的路径恢复为 BEFORE。"""
    for prefix in _PROTECTED_PREFIXES:
        src = before / prefix
        dst = staging / prefix
        if src.exists():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst, symlinks=True)
        elif dst.exists():
            shutil.rmtree(dst)
    for name in _PROTECTED_NAMES:
        # graph.json 可以位于 build/ 之外；BEFORE 有的必须原样放回，BEFORE 没有的才删。
        for src in before.rglob(name):
            dst = staging / src.relative_to(before)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        for dst in list(staging.rglob(name)):
            if not (before / dst.relative_to(staging)).is_file():
                dst.unlink()


def _audit_dir(kb: Path) -> Path:
    return kb / ".memoria" / "agent" / "audit"


def _sync_audit(staging: Path, live: Path) -> None:
    """audit 是本次事务的**追加**记录，不能因 staging restore 丢掉已写的 BACKUP_OK/APPLY_STARTED。"""
    src = _audit_dir(live)
    dst = _audit_dir(staging)
    if not src.exists():
        return
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True)


def _prepare_staging(kb_path: str, txid: str) -> tuple[Path, Path]:
    kb = Path(os.path.abspath(kb_path))
    parent = kb.parent
    tmp = Path(tempfile.mkdtemp(prefix=f".curation-{txid}-", dir=str(parent)))
    staging = tmp / "kb"
    _copy_tree(kb, staging)
    return tmp, staging


def _verify_staging(staging: Path, before: Path) -> dict[str, Any]:
    from memoria.services.document import DocumentService

    try:
        svc = DocumentService(kb_path=str(staging))
        report = svc.validate_kb()
    except Exception as exc:  # noqa: BLE001
        raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"staging 校验异常：{exc}") from exc
    errors = int(report.get("errors") or 0)
    if errors:
        raise CurationWriterError(
            "GRAPH_CURATION_APPLY_FAILED", f"staging validate_kb 有 {errors} 个错误", detail={"validate": report}
        )
    # DocumentService 引导/校验会在 staging 写 cache/build/manifest；受保护路径必须恢复为 BEFORE。
    _restore_protected(staging, before)
    return report


def _stage_apply(
    kb_path: str,
    plan: Mapping[str, Any],
    proposal: Mapping[str, Any],
    backup: Mapping[str, Any],
    txid: str,
) -> tuple[Path, Path, dict[str, Any]]:
    tmp, staging = _prepare_staging(kb_path, txid)
    try:
        # 不调用 apply_plan：它会在 staging 里再建一层 backup/txid 路径，Windows 长路径
        # （pytest 临时目录 + 嵌套 txid）会触发 WinError 206；writer 这里只需在 staging
        # 执行同一套 compiled primitives，live 的替换由本模块负责。
        from memoria.services.agent.apply import PRIMITIVES, compile_plan
        from memoria.services.document import DocumentService

        stage_service = DocumentService(kb_path=str(staging))
        compiled = compile_plan(str(staging), dict(plan), service=stage_service)
        if compiled.get("status") != "ok":
            raise CurationWriterError(
                "GRAPH_CURATION_APPLY_FAILED",
                f"staging compile 失败：{compiled.get('code') or 'error'} {compiled.get('message') or ''}",
                detail={"compile": compiled},
            )
        applied: list[dict[str, Any]] = []
        for call in compiled.get("calls") or []:
            primitive = str(call.get("primitive") or "")
            handler = PRIMITIVES.get(primitive)
            if handler is None:
                raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"未登记原语：{primitive}")
            try:
                result = handler(stage_service, call.get("args") or {})
            except (ValueError, RuntimeError) as exc:
                raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"staging 原语失败：{exc}") from exc
            if not isinstance(result, Mapping) or result.get("status") != "ok":
                raise CurationWriterError(
                    "GRAPH_CURATION_APPLY_FAILED",
                    f"staging 原语被拒：{primitive} {result if isinstance(result, Mapping) else result}",
                )
            applied.append({"op_id": call.get("op_id"), "primitive": primitive, "status": "ok"})
        result = {
            "status": "ok",
            "txid": txid,
            "files": compiled.get("files") or [],
            "applied": applied,
        }
        validate_report = _verify_staging(staging, backup["before"])
        _sync_audit(staging, Path(os.path.abspath(kb_path)))
        _audit(Path(backup["dir"]), "STAGING_APPLIED", {"txid": txid, "files": result.get("files") or []})
        return staging, tmp, {"apply": result, "validate": validate_report}
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def _swap_live(live: Path, staging: Path, txid: str) -> Path:
    old = live.with_name(live.name + f".pre-writer-{txid}")
    if old.exists():
        raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"swap 临时路径已存在：{old}")
    try:
        os.rename(live, old)
    except OSError as exc:
        raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"live 目录切换失败：{exc}") from exc
    try:
        os.rename(staging, live)
    except OSError as exc:
        try:
            os.rename(old, live)
        except OSError:
            pass
        raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"staging 切换失败：{exc}") from exc
    return old


def _verify_live_facts(live: Path, txid: str) -> dict[str, Any]:
    """只做只读事实校验；不创建 DocumentService（避免写 live cache/build）。"""
    facts: list[str] = []
    for path in live.rglob("*.md"):
        facts.append(path.relative_to(live).as_posix())
    manifest = live / ".memoria" / "manifest.yaml"
    if not manifest.is_file():
        raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", "apply 后 manifest.yaml 缺失")
    for row in _file_rows(live):
        if row["path"].endswith(".md") and row["sha256"] is None:
            raise CurationWriterError("GRAPH_CURATION_APPLY_FAILED", f"事实文件不可读：{row['path']}")
    return {"fact_files": sorted(facts), "manifest_sha256": _sha(manifest), "txid": txid}


def _restore_backup_to_live(live: Path, backup: Mapping[str, Any], txid: str) -> None:
    tmp = Path(tempfile.mkdtemp(prefix=f".curation-undo-{txid}-", dir=str(live.parent)))
    try:
        restore = tmp / "kb"
        _copy_tree(Path(backup["before"]), restore)
        _swap_live(live, restore, f"undo-{txid}")
        shutil.rmtree(tmp, ignore_errors=True)
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def _verify_manifest(live: Path, manifest: Mapping[str, Any]) -> None:
    rows = _file_rows(live)
    expected = {str(row["path"]): row for row in manifest.get("files") or []}
    actual = {str(row["path"]): row for row in rows}
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    mismatched = sorted(
        path for path in set(expected) & set(actual)
        if expected[path].get("sha256") != actual[path].get("sha256")
    )
    if missing or extra or mismatched:
        raise CurationWriterError(
            "GRAPH_CURATION_ROLLBACK_FAILED",
            "undo 后与 BEFORE manifest 不一致",
            detail={"missing": missing, "extra": extra, "mismatched": mismatched},
        )


def apply_approved_proposal(
    kb_path: str,
    proposal_id: str,
    *,
    backup_root: str | Path | None = None,
    actor_role: str = WRITER_ROLE,
    session_id: str | None = None,
) -> dict[str, Any]:
    """PREFLIGHT_OK + approval → backup → staging apply → swap → verify。"""
    if str(actor_role or "").strip().lower() != WRITER_ROLE:
        raise CurationWriterError("GRAPH_WRITE_FORBIDDEN", "只有产品 curation writer 可 apply")
    proposal = proposals.load_proposal(kb_path, proposal_id)
    status = proposals.load_status(kb_path, proposal_id)
    if str(status.get("status") or "") != proposals.STATUS_PREFLIGHT_OK:
        raise CurationWriterError("GRAPH_CURATION_APPROVAL_REQUIRED", "proposal 未 PREFLIGHT_OK")
    if status.get("approval_used"):
        raise CurationWriterError("GRAPH_CURATION_APPROVAL_INVALID", "approval 已被使用")
    expected = str(proposal.get("expected_edition") or "")
    if not expected or expected != proposals.compute_expected_edition(kb_path):
        raise CurationWriterError("GRAPH_EDITION_STALE", "expected_edition 与当前事实 edition 不一致")
    approval = status.get("approval")
    if not isinstance(approval, Mapping):
        raise CurationWriterError("GRAPH_CURATION_APPROVAL_REQUIRED", "缺 approval token")
    from memoria.services.agent.approvals import ApprovalTokenError, validate_approval_token

    try:
        validate_approval_token(approval, proposal)
    except ApprovalTokenError as exc:
        raise CurationWriterError(exc.code, exc.message) from exc
    plan = proposal.get("plan")
    if not isinstance(plan, Mapping):
        raise CurationWriterError("GRAPH_CURATION_INPUT_INVALID", "proposal 缺 plan")
    root = Path(backup_root) if backup_root is not None else DEFAULT_BACKUP_ROOT
    # apply_plan/backup 共用 TXID_RE：YYYYMMDDTHHMMSSZ-NN；不要带 tx_ 前缀。
    txid = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + str(secrets.randbelow(1000000)).zfill(6)
    backup = _create_backup(kb_path, proposal, status, root, txid=txid)
    _audit(Path(backup["dir"]), "APPLY_STARTED", {"txid": txid, "proposal_id": proposal_id})
    _chain_audit(
        kb_path,
        "BACKUP_OK",
        proposal,
        status,
        txid=txid,
        files=[
            {"path": row.get("path"), "before_sha256": row.get("sha256")}
            for row in (backup.get("manifest") or {}).get("files") or []
        ],
        details={"backup_dir": str(backup["dir"]), "file_count": len((backup.get("manifest") or {}).get("files") or [])},
    )
    staging: Path | None = None
    tmp: Path | None = None
    old: Path | None = None
    try:
        _chain_audit(kb_path, "APPLY_STARTED", proposal, status, txid=txid)
        staging, tmp, staging_result = _stage_apply(kb_path, plan, proposal, backup, txid)
        # 切换前最后 CAS：期间 live 被改过 ⇒ 不 swap。
        if expected != proposals.compute_expected_edition(kb_path):
            raise CurationWriterError("GRAPH_EDITION_STALE", "staging 期间 live edition 变化")
        live = Path(os.path.abspath(kb_path))
        old = _swap_live(live, staging, txid)
        staging = None
        facts = _verify_live_facts(live, txid)
        _audit(Path(backup["dir"]), "APPLIED", {"txid": txid, "files": facts["fact_files"]})
        after_rows = {row["path"]: row["sha256"] for row in _file_rows(live)}
        _chain_audit(
            kb_path,
            "APPLIED",
            proposal,
            status,
            txid=txid,
            edition_after=proposals.compute_expected_edition(kb_path),
            files=[
                {
                    "path": row.get("path"),
                    "before_sha256": row.get("sha256"),
                    "after_sha256": after_rows.get(str(row.get("path"))),
                }
                for row in (backup.get("manifest") or {}).get("files") or []
            ],
            details={"fact_files": facts["fact_files"]},
        )
        # 一次性 approval 消费：只在成功后标记；失败则仍保留 PREFLIGHT_OK 可重新走。
        proposals.consume_approval(kb_path, proposal_id, actor_role=WRITER_ROLE)
        edition_after = proposals.compute_expected_edition(kb_path)
        proposals.mark_applied(
            kb_path, proposal_id, txid=txid, backup_dir=str(backup["dir"]), edition_after=edition_after
        )
        _audit(Path(backup["dir"]), "VERIFIED", {"txid": txid, "edition_after": edition_after})
        _chain_audit(
            kb_path,
            "VERIFIED",
            proposal,
            status,
            txid=txid,
            edition_after=edition_after,
            files=[{"path": path} for path in facts["fact_files"]],
            details={"validated": True},
        )
        if old is not None:
            shutil.rmtree(old, ignore_errors=True)
            old = None
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)
            tmp = None
        return {
            "status": "ok",
            "proposal_id": proposal_id,
            "txid": txid,
            "backup_dir": str(backup["dir"]),
            "edition_before": expected,
            "edition_after": edition_after,
            "files": facts["fact_files"],
            "staged_apply": staging_result,
            "verified": True,
            "audit_pending": False,
        }
    except Exception as exc:
        if staging is not None or tmp is not None:
            shutil.rmtree(str(tmp or staging), ignore_errors=True)
        # 若已经 swap，恢复 BEFORE；保证零半态。
        live = Path(os.path.abspath(kb_path))
        try:
            if old is not None and old.exists():
                # swap 后失败：把旧 live 放回。
                if live.exists():
                    failed = live.with_name(live.name + f".failed-{txid}")
                    os.rename(live, failed)
                    os.rename(old, live)
                    shutil.rmtree(failed, ignore_errors=True)
                else:
                    os.rename(old, live)
            elif old is not None:
                # old 已被清理（不应发生）；用 backup 恢复。
                _restore_backup_to_live(live, backup, txid)
        except Exception as restore_exc:  # noqa: BLE001
            _audit(Path(backup["dir"]), "ROLLBACK_FAILED", {"txid": txid, "error": str(restore_exc)})
            try:
                _chain_audit(
                    kb_path, "ROLLBACK", proposal, status, txid=txid,
                    details={"restored": False, "error": str(restore_exc)},
                )
            except Exception:  # noqa: BLE001 —— audit 本身失败时仍按 rollback 失败返回
                pass
            raise CurationWriterError(
                "GRAPH_CURATION_ROLLBACK_FAILED", f"apply 失败且回滚失败：{restore_exc}"
            ) from exc
        code = exc.code if isinstance(exc, CurationWriterError) else "GRAPH_CURATION_APPLY_FAILED"
        _audit(Path(backup["dir"]), "APPLY_FAILED", {"txid": txid, "code": code, "error": str(exc)})
        try:
            _chain_audit(kb_path, "ROLLBACK", proposal, status, txid=txid, details={"restored": True, "reason": str(exc)})
            _chain_audit(kb_path, "FAILED", proposal, status, txid=txid, details={"code": code, "error": str(exc)})
        except Exception:  # noqa: BLE001 —— audit 失败不得掩盖原始失败
            pass
        raise CurationWriterError(code, str(exc), detail={"backup_dir": str(backup["dir"])}) from exc


def undo_transaction(
    kb_path: str,
    txid: str,
    *,
    backup_root: str | Path | None = None,
    actor_role: str = WRITER_ROLE,
) -> dict[str, Any]:
    """用外部 BEFORE 快照逐文件恢复；失败 `GRAPH_CURATION_ROLLBACK_FAILED`。"""
    if str(actor_role or "").strip().lower() != WRITER_ROLE:
        raise CurationWriterError("GRAPH_WRITE_FORBIDDEN", "只有产品 curation writer 可 undo")
    root = Path(backup_root) if backup_root is not None else DEFAULT_BACKUP_ROOT
    txdir = _ensure_outside_kb(kb_path, root) / txid
    manifest_path = txdir / "BEFORE-manifest.json"
    proposal_path = txdir / "proposal.json"
    if not manifest_path.is_file() or not proposal_path.is_file():
        raise CurationWriterError("GRAPH_CURATION_ROLLBACK_FAILED", f"找不到 undo 备份：{txdir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    proposal = json.loads(proposal_path.read_text(encoding="utf-8"))
    approval_path = txdir / "approval.json"
    approval = json.loads(approval_path.read_text(encoding="utf-8")) if approval_path.is_file() else {}
    status_for_audit = {"approval": approval if isinstance(approval, Mapping) else {}, "txid": txid}
    live = Path(os.path.abspath(kb_path))
    # undo 会整体恢复 BEFORE（含 apply 前的审计目录），先把当前含 APPLIED/VERIFIED 的
    # audit 目录暂存；恢复成功且 manifest 校验后再放回，保证事件链不因 undo 丢事件。
    audit_stash = Path(tempfile.mkdtemp(prefix=f".curation-audit-undo-{txid}-", dir=str(live.parent))) / "audit"
    try:
        if _audit_dir(live).exists():
            _copy_tree(_audit_dir(live), audit_stash)
        _audit(txdir, "UNDO_STARTED", {"txid": txid})
        _restore_backup_to_live(live, {"before": txdir / "BEFORE"}, txid)
        _verify_manifest(live, manifest)
        if audit_stash.exists():
            if _audit_dir(live).exists():
                shutil.rmtree(_audit_dir(live))
            _copy_tree(audit_stash, _audit_dir(live))
        _chain_audit(
            kb_path,
            "UNDO",
            proposal,
            status_for_audit,
            txid=txid,
            details={"backup_dir": str(txdir)},
        )
    except CurationWriterError as exc:
        _audit(txdir, "ROLLBACK_FAILED", {"txid": txid, "error": exc.message})
        raise
    except Exception as exc:  # noqa: BLE001
        _audit(txdir, "ROLLBACK_FAILED", {"txid": txid, "error": str(exc)})
        raise CurationWriterError("GRAPH_CURATION_ROLLBACK_FAILED", f"undo 失败：{exc}") from exc
    finally:
        shutil.rmtree(audit_stash.parent, ignore_errors=True)
    edition_after = proposals.compute_expected_edition(kb_path)
    proposals.mark_undone(kb_path, str(proposal.get("proposal_id") or ""), txid=txid, edition_after=edition_after)
    _audit(txdir, "UNDONE", {"txid": txid, "edition_after": edition_after})
    _chain_audit(
        kb_path,
        "UNDONE",
        proposal,
        status_for_audit,
        txid=txid,
        edition_after=edition_after,
        details={"backup_dir": str(txdir), "verified": True},
    )
    return {
        "status": "ok",
        "txid": txid,
        "proposal_id": proposal.get("proposal_id"),
        "backup_dir": str(txdir),
        "edition_after": edition_after,
        "verified": True,
        "restored_file_count": len(manifest.get("files") or []),
    }
