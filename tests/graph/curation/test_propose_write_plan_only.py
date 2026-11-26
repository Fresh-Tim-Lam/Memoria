"""WP2：`propose_write` 必须是 plan-only（proposal store），不写事实源。

对应：`S10-ADDENDUM-1` A10-1/A10-2/A10-4；`agent-guide/10 §2.22`；
`artifacts/agent/graph-agent-write-path-mvp-design.md` §2/§3。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from memoria.services.agent import proposals as proposal_store
from memoria.services.agent.tools.kb import PROPOSE_TOOL_NAME, build_kb_tools, take_proposals
from memoria.services.agent.tools.registry import ToolCall, ToolRegistry


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _facts(kb: Path) -> dict[str, str]:
    """事实源快照：md + sidecar + manifest + graph.json；不含过程数据/缓存。"""
    out: dict[str, str] = {}
    for path in sorted(kb.rglob("*.md")):
        out[path.relative_to(kb).as_posix()] = _sha(path)
    for path in sorted((kb / ".memoria").rglob("*")):
        rel = path.relative_to(kb).as_posix()
        if not path.is_file():
            continue
        if rel.startswith(".memoria/agent/") or rel.startswith(".memoria/cache/"):
            continue
        if rel.endswith((".yaml", ".yml", ".json")) and (
            rel == ".memoria/manifest.yaml" or rel.startswith(".memoria/sidecars/")
        ):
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


def _registry(kb: Path) -> ToolRegistry:
    return ToolRegistry(build_kb_tools(str(kb)))


def _read_target(kb: Path, registry: ToolRegistry) -> None:
    result = registry.invoke(
        ToolCall(id="r", name="read_document", arguments=json.dumps({"path": "notes/a.md"}))
    )
    assert not result.is_error, result.content


def _propose(registry: ToolRegistry) -> object:
    return registry.invoke(
        ToolCall(id="p", name=PROPOSE_TOOL_NAME, arguments=json.dumps(_args()))
    )


def test_propose_is_plan_only_and_persists_complete_proposal(
    kb: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # 若代码仍调用 apply_plan，这里会立即炸；plan-only 不应 import/调用它。
    from memoria.services.agent import apply as apply_mod

    def _boom(*_a, **_k):
        raise AssertionError("propose_write 不得调用 apply_plan")

    monkeypatch.setattr(apply_mod, "apply_plan", _boom)
    before = _facts(kb)
    take_proposals(str(kb))  # 清掉其他测试遗留的进程内回执
    registry = _registry(kb)
    _read_target(kb, registry)
    result = _propose(registry)
    assert not result.is_error, result.content
    assert "已生成待确认提案" in result.content
    assert "human_confirm_required" in result.content
    meta = result.output.meta or {}
    assert meta["next_step"] == "human_confirm_required"
    assert meta["kb_write"] is False
    proposal_id = str(meta["proposal_id"])
    path = Path(str(meta["proposal_path"]))
    assert path.is_file()
    assert path.parent.name == proposal_id
    assert path.parent.parent.parts[-4:] == (".memoria", "agent", "proposals", "graph")

    proposal = proposal_store.load_proposal(str(kb), proposal_id)
    required = {
        "schema_version",
        "proposal_id",
        "origin",
        "kb_id",
        "expected_edition",
        "objects",
        "kp",
        "range",
        "edge",
        "patch",
        "rationale",
        "evidence",
        "risk",
        "rollback_plan",
        "postconditions",
        "approval_requirements",
        "diff",
        "canonical_diff_sha256",
        "proposal_sha256",
        "next_step",
    }
    assert required <= set(proposal)
    assert proposal["proposal_id"] == proposal_id
    assert proposal["schema_version"] == "curation-proposal/v1"
    assert proposal["expected_edition"] == meta["expected_edition"]
    assert proposal["diff"]["sha256"] == proposal["canonical_diff_sha256"]
    assert proposal["risk"]["backup_required"] is True
    assert proposal["rollback_plan"]["backup_required"] is True
    assert proposal["postconditions"]
    assert proposal["approval_requirements"]["required_roles"] == ["human"]
    assert proposal["next_step"] == "human_confirm_required"
    assert (path.parent / "status.json").is_file()
    status = json.loads((path.parent / "status.json").read_text(encoding="utf-8"))
    assert status["status"] == "PROPOSED"
    assert status["proposal_sha256"] == proposal["proposal_sha256"]

    # 事实源逐字节不变；只新增过程数据 proposal store。
    assert _facts(kb) == before
    assert proposal_store.proposal_file(str(kb), proposal_id).is_file()
    take_proposals(str(kb))


def test_repeated_same_proposal_is_idempotent(kb: Path) -> None:
    take_proposals(str(kb))
    registry = _registry(kb)
    _read_target(kb, registry)
    first = _propose(registry)
    assert not first.is_error, first.content
    take_proposals(str(kb))
    second = _propose(registry)
    assert not second.is_error, second.content
    first_meta = first.output.meta or {}
    second_meta = second.output.meta or {}
    assert first_meta["proposal_id"] == second_meta["proposal_id"]
    assert first_meta["created"] is True
    assert second_meta["created"] is False
    store = kb / ".memoria" / "agent" / "proposals" / "graph"
    assert len([p for p in store.iterdir() if p.is_dir()]) == 1
    take_proposals(str(kb))


def test_invalid_plan_writes_no_proposal(kb: Path) -> None:
    before = _facts(kb)
    registry = _registry(kb)
    _read_target(kb, registry)
    bad = _args()
    bad["ops"][0]["range"] = {"start": {"line": 100}, "end": {"line": 101}}
    result = registry.invoke(
        ToolCall(id="p", name=PROPOSE_TOOL_NAME, arguments=json.dumps(bad))
    )
    assert result.is_error is True
    assert result.output.code == "INVALID_PLAN"
    store = kb / ".memoria" / "agent" / "proposals" / "graph"
    assert not store.exists() or not any(store.iterdir())
    assert _facts(kb) == before


def test_existing_read_tools_still_callable(kb: Path) -> None:
    registry = _registry(kb)
    _read_target(kb, registry)
    overview = registry.invoke(
        ToolCall(id="o", name="kb_overview", arguments=json.dumps({}))
    )
    assert not overview.is_error, overview.content
    assert "notes/a.md" in overview.content
