"""WP4：writer backup-before-apply / staging / atomic verify / undo。"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from memoria.services.agent import curation_writer, proposals
from memoria.services.agent.tools.kb import (
    PROPOSE_TOOL_NAME,
    _ValidationService,
    build_kb_tools,
    take_proposals,
)
from memoria.services.agent.tools.registry import ToolCall, ToolRegistry


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _facts(kb: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in sorted(kb.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(kb).as_posix()
        if rel.startswith(".memoria/agent/") or rel.startswith(".memoria/cache/"):
            continue
        out[rel] = _sha(path)
    return out


def _protected(kb: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in sorted(kb.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(kb).as_posix()
        if rel.startswith((".memoria/cache/", ".memoria/build/")) or rel.endswith("graph.json"):
            out[rel] = _sha(path)
    return out


@pytest.fixture()
def kb(tmp_path: Path) -> Path:
    root = tmp_path / "kb"
    (root / "notes").mkdir(parents=True)
    (root / ".memoria").mkdir()
    (root / "notes" / "a.md").write_text(
        "# A 文档\n\n注意力机制是核心。\n\n末尾一行。\n", encoding="utf-8"
    )
    return root


def _args() -> dict:
    return {
        "intent": "给「注意力机制」建档",
        "ops": [
            {
                "op": "upsert_kp",
                "file": "notes/a.md",
                "kp_id": "attention",
                "name": "注意力机制",
                "range": {"start": {"line": 1}, "end": {"line": 3}},
            }
        ],
    }


def _make_preflight(kb: Path) -> tuple[str, dict]:
    take_proposals(str(kb))
    registry = ToolRegistry(build_kb_tools(str(kb)))
    read = registry.invoke(
        ToolCall(id="r", name="read_document", arguments=json.dumps({"path": "notes/a.md"}))
    )
    assert not read.is_error, read.content
    result = registry.invoke(
        ToolCall(id="p", name=PROPOSE_TOOL_NAME, arguments=json.dumps(_args()))
    )
    assert not result.is_error, result.content
    pid = str((result.output.meta or {})["proposal_id"])
    proposal = proposals.load_proposal(str(kb), pid)
    proposals.approve_proposal(
        str(kb), pid, approved_by="human-owner", decision_id="dec-wp4", actor_role="presenter"
    )
    proposals.preflight_proposal(
        str(kb), pid, actor_role="presenter", service=_ValidationService(str(kb))
    )
    return pid, proposal


def test_apply_full_chain_backup_staging_verified(kb: Path, tmp_path: Path) -> None:
    facts_before = _facts(kb)
    protected_before = _protected(kb)
    pid, proposal = _make_preflight(kb)
    result = curation_writer.apply_approved_proposal(
        str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert result["status"] == "ok", result
    assert result["verified"] is True
    txdir = Path(result["backup_dir"])
    assert txdir.is_dir() and (txdir / "BEFORE").is_dir()
    manifest = json.loads((txdir / "BEFORE-manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema"] == "curation-backup/v1"
    assert manifest["proposal_id"] == pid and manifest["root_sha256"]
    journal = json.loads((txdir / "journal.json").read_text(encoding="utf-8"))
    assert journal["schema"] == "curation-journal/v1" and journal["files"]
    status = proposals.load_status(str(kb), pid)
    assert status["status"] == proposals.STATUS_VERIFIED
    assert status["approval_used"] is True
    assert _facts(kb) != facts_before
    assert _protected(kb) == protected_before
    # backup 的 BEFORE 与 apply 前事实一致
    for row in manifest["files"]:
        assert _sha(txdir / "BEFORE" / row["path"]) == row["sha256"]
    assert (txdir / "audit.jsonl").is_file()


def test_backup_failure_never_applies(kb: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pid, _ = _make_preflight(kb)
    before = _facts(kb)

    def _fail(*_a, **_k):
        raise curation_writer.CurationWriterError("GRAPH_CURATION_BACKUP_FAILED", "注入备份失败")

    monkeypatch.setattr(curation_writer, "_create_backup", _fail)
    with pytest.raises(curation_writer.CurationWriterError) as exc:
        curation_writer.apply_approved_proposal(str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer")
    assert exc.value.code == "GRAPH_CURATION_BACKUP_FAILED"
    assert _facts(kb) == before
    assert proposals.load_status(str(kb), pid)["status"] == proposals.STATUS_PREFLIGHT_OK


def test_staging_failure_zero_write(kb: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pid, _ = _make_preflight(kb)
    before = _facts(kb)

    def _fail(*_a, **_k):
        raise curation_writer.CurationWriterError("GRAPH_CURATION_APPLY_FAILED", "注入 staging 失败")

    monkeypatch.setattr(curation_writer, "_stage_apply", _fail)
    with pytest.raises(curation_writer.CurationWriterError) as exc:
        curation_writer.apply_approved_proposal(str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer")
    assert exc.value.code == "GRAPH_CURATION_APPLY_FAILED"
    assert _facts(kb) == before


def test_post_swap_verify_failure_rolls_back_to_before(
    kb: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pid, _ = _make_preflight(kb)
    before = _facts(kb)

    def _fail(*_a, **_k):
        raise curation_writer.CurationWriterError("GRAPH_CURATION_APPLY_FAILED", "注入 swap 后校验失败")

    monkeypatch.setattr(curation_writer, "_verify_live_facts", _fail)
    with pytest.raises(curation_writer.CurationWriterError) as exc:
        curation_writer.apply_approved_proposal(str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer")
    assert exc.value.code == "GRAPH_CURATION_APPLY_FAILED"
    assert _facts(kb) == before
    assert proposals.load_status(str(kb), pid)["status"] == proposals.STATUS_PREFLIGHT_OK


def test_undo_restores_before_bytes_and_is_sha_checked(kb: Path, tmp_path: Path) -> None:
    pid, _ = _make_preflight(kb)
    before = _facts(kb)
    applied = curation_writer.apply_approved_proposal(
        str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert applied["status"] == "ok"
    undone = curation_writer.undo_transaction(
        str(kb), applied["txid"], backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert undone["status"] == "ok" and undone["verified"] is True
    assert _facts(kb) == before
    assert proposals.load_status(str(kb), pid)["status"] == proposals.STATUS_UNDONE


def test_writer_role_required_and_approval_one_time(kb: Path, tmp_path: Path) -> None:
    pid, _ = _make_preflight(kb)
    with pytest.raises(curation_writer.CurationWriterError) as exc:
        curation_writer.apply_approved_proposal(str(kb), pid, backup_root=tmp_path / "backups", actor_role="agent")
    assert exc.value.code == "GRAPH_WRITE_FORBIDDEN"
    result = curation_writer.apply_approved_proposal(
        str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert result["status"] == "ok"
    with pytest.raises(curation_writer.CurationWriterError):
        curation_writer.apply_approved_proposal(str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer")


def test_writer_rpc_only_presenter_human_callable(kb: Path, tmp_path: Path) -> None:
    from memoria.presentation.api.ui import UIAPI

    api = UIAPI(kb_path=str(kb))  # 先构造，避免 UIAPI 引导写事实改 edition
    pid, _ = _make_preflight(kb)
    denied = api.agent_proposal_apply(pid, backup_root=str(tmp_path / "backups"), actor_role="agent")
    assert denied["status"] == "error" and denied["code"] == "GRAPH_WRITE_FORBIDDEN"
    applied = api.agent_proposal_apply(pid, backup_root=str(tmp_path / "backups"))
    assert applied["status"] == "ok", applied
    undone = api.agent_proposal_undo(applied["txid"], backup_root=str(tmp_path / "backups"))
    assert undone["status"] == "ok", undone