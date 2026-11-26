"""WP5：curation audit hash chain + E2E + audit failure fail-closed。"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from memoria.services.agent import audit as audit_mod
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


def _preflight(kb: Path) -> str:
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
    proposals.approve_proposal(
        str(kb), pid, approved_by="human-owner", decision_id="dec-wp5", actor_role="presenter"
    )
    proposals.preflight_proposal(str(kb), pid, actor_role="presenter", service=_ValidationService(str(kb)))
    return pid


def _names(events):
    return [str(row.get("event")) for row in events]


def test_e2e_audit_chain_apply_verify_undo(kb: Path, tmp_path: Path) -> None:
    before = _facts(kb)
    protected = _protected(kb)
    pid = _preflight(kb)
    applied = curation_writer.apply_approved_proposal(
        str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert applied["status"] == "ok", applied
    events = audit_mod.read_curation_events(str(kb))
    names = _names(events)
    expected_prefix = [
        "PROPOSAL_CREATED", "APPROVED", "PREFLIGHT_OK",
        "BACKUP_OK", "APPLY_STARTED", "APPLIED", "VERIFIED",
    ]
    assert names[: len(expected_prefix)] == expected_prefix, names
    assert len(events) == len(expected_prefix)
    assert audit_mod.verify_curation_chain(str(kb))["event_count"] == len(events)
    applied_event = next(row for row in events if row["event"] == "APPLIED")
    assert applied_event["txid"] == applied["txid"]
    assert applied_event["proposal_id"] == pid
    assert applied_event["approval_id"]
    assert applied_event["decision_id"] == "dec-wp5"
    assert applied_event["edition_before"] and applied_event["edition_after"]
    assert applied_event["files"] and applied_event["prev_event_sha"]

    undone = curation_writer.undo_transaction(
        str(kb), applied["txid"], backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert undone["status"] == "ok"
    events2 = audit_mod.read_curation_events(str(kb))
    assert _names(events2)[-2:] == ["UNDO", "UNDONE"]
    assert _facts(kb) == before
    assert _protected(kb) == protected
    assert audit_mod.verify_curation_chain(str(kb))["status"] == "ok"


def test_audit_tamper_fails_closed(kb: Path, tmp_path: Path) -> None:
    pid = _preflight(kb)
    applied = curation_writer.apply_approved_proposal(
        str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
    )
    path = audit_mod.curation_audit_path(str(kb))
    lines = path.read_text(encoding="utf-8").splitlines()
    row = json.loads(lines[0])
    row["event"] = "TAMPERED"
    lines[0] = json.dumps(row, ensure_ascii=False, sort_keys=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(audit_mod.CurationAuditError):
        audit_mod.read_curation_events(str(kb))
    with pytest.raises(audit_mod.CurationAuditError):
        audit_mod.verify_curation_chain(str(kb))
    assert applied["status"] == "ok"


def test_audit_write_failure_aborts_and_rolls_back(
    kb: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pid = _preflight(kb)
    before = _facts(kb)

    def _fail(*_a, **_k):
        raise audit_mod.CurationAuditError("注入 audit 写失败")

    monkeypatch.setattr(audit_mod, "append_curation_event", _fail)
    with pytest.raises(curation_writer.CurationWriterError) as exc:
        curation_writer.apply_approved_proposal(
            str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
        )
    assert exc.value.code == "GRAPH_CURATION_AUDIT_FAILED"
    assert _facts(kb) == before
    assert proposals.load_status(str(kb), pid)["status"] == proposals.STATUS_PREFLIGHT_OK


def test_writer_preserves_existing_graph_cache_presentation(kb: Path, tmp_path: Path) -> None:
    (kb / ".memoria" / "build").mkdir(parents=True, exist_ok=True)
    (kb / ".memoria" / "cache").mkdir(parents=True, exist_ok=True)
    (kb / ".memoria" / "build" / "graph.json").write_text('{"nodes":[]}\n', encoding="utf-8")
    (kb / ".memoria" / "cache" / "keep.json").write_text('{"cache":true}\n', encoding="utf-8")
    (kb / "presentation.json").write_text('{"visual":"keep"}\n', encoding="utf-8")
    before = _facts(kb)
    protected = _protected(kb)
    pid = _preflight(kb)
    applied = curation_writer.apply_approved_proposal(
        str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert applied["status"] == "ok", applied
    assert _protected(kb) == protected
    assert (kb / ".memoria" / "build" / "graph.json").is_file()
    curation_writer.undo_transaction(
        str(kb), applied["txid"], backup_root=tmp_path / "backups", actor_role="writer"
    )
    assert _protected(kb) == protected
    assert _facts(kb) == before


def test_failure_injection_writes_rollback_and_failed_events(
    kb: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pid = _preflight(kb)
    before = _facts(kb)

    def _fail(*_a, **_k):
        raise curation_writer.CurationWriterError("GRAPH_CURATION_APPLY_FAILED", "注入 swap 后失败")

    monkeypatch.setattr(curation_writer, "_verify_live_facts", _fail)
    with pytest.raises(curation_writer.CurationWriterError):
        curation_writer.apply_approved_proposal(
            str(kb), pid, backup_root=tmp_path / "backups", actor_role="writer"
        )
    names = _names(audit_mod.read_curation_events(str(kb)))
    assert "BACKUP_OK" in names and "APPLY_STARTED" in names
    assert "ROLLBACK" in names and "FAILED" in names
    assert _facts(kb) == before


def test_audit_rpc_is_read_only(kb: Path, tmp_path: Path) -> None:
    from memoria.presentation.api.ui import UIAPI

    api = UIAPI(kb_path=str(kb))
    pid = _preflight(kb)
    assert api.agent_curation_audit()["status"] == "ok"
    applied = api.agent_proposal_apply(pid, backup_root=str(tmp_path / "backups"))
    assert applied["status"] == "ok", applied
    audit1 = api.agent_curation_audit()
    audit2 = api.agent_curation_audit()
    assert audit1["status"] == "ok" and audit1["verified"] is True
    assert _names(audit1["events"]) == _names(audit2["events"])
    assert not hasattr(api, "agent_curation_audit_write")
    assert not hasattr(api, "agent_curation_audit_delete")