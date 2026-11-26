"""WP3：proposal 人确认 + preflight（不 apply、不 backup、不写事实源）。

对应：`S10-ADDENDUM-1` A10-1/A10-2/A10-3/A10-4；`agent-guide/10 §2.22`。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from memoria.services.agent import proposals as proposal_store
from memoria.services.agent.approvals import validate_approval_token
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
    for path in sorted(kb.rglob("*.md")):
        out[path.relative_to(kb).as_posix()] = _sha(path)
    for path in sorted((kb / ".memoria").rglob("*")):
        rel = path.relative_to(kb).as_posix()
        if not path.is_file():
            continue
        if rel.startswith(".memoria/agent/") or rel.startswith(".memoria/cache/"):
            continue
        if rel == ".memoria/manifest.yaml" or rel.startswith(".memoria/sidecars/"):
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


def _make_proposal(kb: Path) -> tuple[str, dict]:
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
    meta = result.output.meta or {}
    proposal_id = str(meta["proposal_id"])
    return proposal_id, proposal_store.load_proposal(str(kb), proposal_id)


def _service(kb: Path) -> _ValidationService:
    return _ValidationService(str(kb))


def _approve(kb: Path, proposal_id: str, **over):
    actor_role = over.pop("actor_role", "presenter")
    return proposal_store.approve_proposal(
        str(kb),
        proposal_id,
        approved_by="human-owner",
        decision_id="dec-test-approval",
        actor_role=actor_role,
        **over,
    )


def test_approve_then_preflight_ok_and_no_fact_write(kb: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    before = _facts(kb)
    pid, proposal = _make_proposal(kb)
    approval = _approve(kb, pid)
    assert approval["status"] == "ok"
    assert approval["approval"]["proposal_sha256"] == proposal["proposal_sha256"]
    status = proposal_store.load_status(str(kb), pid)
    assert status["status"] == proposal_store.STATUS_APPROVED
    assert status["approval_used"] is False

    # 之后不得调用 apply；WP3 只到 PREFLIGHT_OK。
    from memoria.services.agent import apply as apply_mod

    monkeypatch.setattr(apply_mod, "apply_plan", lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("preflight 不得 apply")))
    report = proposal_store.preflight_proposal(
        str(kb), pid, actor_role="presenter", service=_service(kb)
    )
    assert report["status"] == "ok"
    assert report["apply_performed"] is False
    assert report["backup_performed"] is False
    assert [g["gate"] for g in report["gates"]] == [f"G{i}" for i in range(1, 11)]
    assert report["gates"][0]["result"] == "ok"
    assert report["gates"][6]["result"] == "ok"  # G7
    assert any(g["result"] == "reserved" for g in report["gates"])
    status = proposal_store.load_status(str(kb), pid)
    assert status["status"] == proposal_store.STATUS_PREFLIGHT_OK
    assert _facts(kb) == before


def test_preflight_without_approval_is_rejected(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))
    assert exc.value.code == "GRAPH_CURATION_APPROVAL_REQUIRED"


def test_agent_cannot_approve_or_preflight(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        _approve(kb, pid, actor_role="agent")
    assert exc.value.code == "GRAPH_WRITE_FORBIDDEN"
    with pytest.raises(proposal_store.ProposalStoreError):
        proposal_store.preflight_proposal(str(kb), pid, actor_role="agent", service=_service(kb))


def test_reject_has_no_token_and_cannot_preflight(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    result = proposal_store.reject_proposal(
        str(kb), pid, rejected_by="human-owner", reason="不批准", actor_role="human"
    )
    assert result["proposal_status"] == proposal_store.STATUS_REJECTED
    status = proposal_store.load_status(str(kb), pid)
    assert status["status"] == proposal_store.STATUS_REJECTED
    assert not status.get("approval")
    with pytest.raises(proposal_store.ProposalStoreError):
        proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))


def test_duplicate_approve_is_rejected(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    _approve(kb, pid)
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        _approve(kb, pid)
    assert exc.value.code == "GRAPH_CURATION_APPROVAL_INVALID"


def test_expired_token_is_rejected(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    _approve(kb, pid, ttl_s=-1)
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))
    assert exc.value.code in {"GRAPH_CURATION_APPROVAL_STALE", "GRAPH_CURATION_PROPOSAL_EXPIRED"}


def test_tampered_token_is_rejected(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    _approve(kb, pid)
    status = proposal_store.load_status(str(kb), pid)
    token = dict(status["approval"])
    token["decision_id"] = "tampered"
    status["approval"] = token
    proposal_store._write_status(str(kb), pid, status)
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))
    assert exc.value.code == "GRAPH_CURATION_APPROVAL_INVALID"


def test_tampered_proposal_is_rejected(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    _approve(kb, pid)
    path = proposal_store.proposal_file(str(kb), pid)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["rationale"] = "篡改后"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(proposal_store.ProposalStoreError):
        proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))


def test_edition_stale_is_rejected(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    _approve(kb, pid)
    (kb / "notes" / "a.md").write_text("# A 文档\n\n已被别人改过。\n", encoding="utf-8")
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))
    assert exc.value.code == "GRAPH_EDITION_STALE"


def test_approval_is_one_time_at_consume(kb: Path) -> None:
    pid, _ = _make_proposal(kb)
    approval = _approve(kb, pid)
    proposal = proposal_store.load_proposal(str(kb), pid)
    validate_approval_token(approval["approval"], proposal)  # 可重复验证
    proposal_store.preflight_proposal(str(kb), pid, actor_role="presenter", service=_service(kb))
    first = proposal_store.consume_approval(str(kb), pid, actor_role="writer")
    assert first["used"] is True
    with pytest.raises(proposal_store.ProposalStoreError) as exc:
        proposal_store.consume_approval(str(kb), pid, actor_role="writer")
    assert exc.value.code == "GRAPH_CURATION_APPROVAL_INVALID"


def test_ui_rpc_lists_approves_preflights_and_has_no_apply(kb: Path) -> None:
    from memoria.presentation.api.ui import UIAPI

    # UIAPI 构造会做一次库引导（manifest/pending 基线）；必须先构造，再提案，
    # 否则 proposal 的 expected_edition 会被引导写入改掉（真实 UI 也是先打开库再提案）。
    api = UIAPI(kb_path=str(kb))
    pid, _ = _make_proposal(kb)
    listed = api.agent_proposal_list()
    assert listed["status"] == "ok" and any(row["proposal_id"] == pid for row in listed["proposals"])
    got = api.agent_proposal_get(pid)
    assert got["status"] == "ok" and got["proposal"]["proposal_id"] == pid
    assert "signature" not in (got["proposal_status"].get("approval") or {})
    # WP4 已提供 writer apply 入口，但未 APPROVED/PREFLIGHT_OK 前必须拒绝；WP3 本身无 apply。
    early = api.agent_proposal_apply(pid)
    assert early["status"] == "error" and early["code"] == "GRAPH_CURATION_APPROVAL_REQUIRED"
    approved = api.agent_proposal_approve(pid, decision_id="dec-ui")
    assert approved["status"] == "ok", approved
    pre = api.agent_proposal_preflight(pid)
    assert pre["status"] == "ok", pre
    assert pre["apply_performed"] is False
    assert api.agent_proposal_list(status=proposal_store.STATUS_PREFLIGHT_OK)["status"] == "ok"
    denied = api.agent_proposal_approve(pid, decision_id="dec-ui", actor_role="agent")
    assert denied["status"] == "error" and denied["code"] == "GRAPH_WRITE_FORBIDDEN"
