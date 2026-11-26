"""Pytest gate for the graph-agent development rules checker (step 0).

The file is a *negative* gate: it feeds the checker synthetic fixtures and asserts that each known
class of patch is caught (id special-case / presentation-derived members / id-label fallback /
reference-as-navigation / KB direct write). It also checks the checker's honest baseline on the
current repo and the four RULE-TEST fixtures (rename / name consistency / presentation-no-membership
/ root-edge-scope).

Run: python -m pytest tests/graph/test_graph_agent_dev_rules.py -q
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from memoria.graph.multilevel.admission import AdmissionResult, make_frame_spec
from memoria.graph.multilevel.errors import ERROR_SPECS
from memoria.graph.multilevel.schema import validate as validate_edge_schema
from memoria.graph.multilevel.view_model import (
    MEMBERSHIP_STATUSES,
    SUBGRAPH_REF_SOURCE_KINDS,
    ViewModelBuilder,
    validate_vm,
)

REPO = Path(__file__).resolve().parents[2]
CHECKER_PATH = REPO / "scripts/verify/check_graph_agent_rules.py"
FIXTURES_RUNNER = REPO / "artifacts/agent/graph-parity-tests/run-dev-rules-fixtures.py"
BACKEND_FIXTURES = REPO / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend"
MATRIX_PATH = REPO / "artifacts/agent/graph-parity-tests/test-case-matrix.json"
STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_PARTIAL = "PARTIAL"
STATUS_SKIP = "SKIP(PENDING_BACKEND)"
STATUS_PENDING_FRONTEND = "SKIP(PENDING_FRONTEND)"
REQUIRED_FIELDS = {"rule_id", "severity", "status", "file", "line", "evidence", "recommendation"}


def _load_checker():
    spec = importlib.util.spec_from_file_location("graph_agent_rule_checker", CHECKER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses need the module registered before exec
    spec.loader.exec_module(module)
    return module


checker = _load_checker()


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _run(rule: str, js_dir: Path | None = None, tool_dir: Path | None = None,
         graph_dir: Path | None = None) -> dict:
    return checker.run_checks(
        [rule],
        js_dir or REPO / "src/memoria/ui/static/app/js",
        tool_dir or REPO / "src/memoria/services/agent/tools",
        graph_dir or REPO / "src/memoria/graph",
    )


def _findings(report: dict, statuses: set[str] | None = None) -> list[dict]:
    return [f for f in report["findings"] if statuses is None or f["status"] in statuses]


# ------------------------------------------------------------------ synthetic catches
def test_catches_id_special_case(tmp_path):
    js = _write(tmp_path / "js" / "app.js", """
// demo: node-002 was a historical special case; runtime equality on ids is forbidden
function enterMultilevelRootLL(title) {
  if (/^LL$/i.test(title)) return true;
  if (title === "node-002") return true;
  return false;
}
""")
    report = _run("RULE-NO-ID-SPECIAL", js_dir=js.parent)
    findings = _findings(report, {STATUS_FAIL})
    assert report["rule_status"]["RULE-NO-ID-SPECIAL"] == STATUS_FAIL
    assert len(findings) >= 2, "expected both the LL-regex and node-002 equality to be caught"
    assert any("node-002" in f["evidence"] for f in findings)
    assert any("LL" in f["evidence"] for f in findings)


def test_catches_id_label_fallback(tmp_path):
    js = _write(tmp_path / "js" / "app.js", """
function multilevelCanonicalName(id) {
  return id;
}
function buildNames(curNames) {
  const names = {};
  names[nid] = multilevelCanonicalName(nid) || String(curNames[nid] || nid);
  return names;
}
""")
    report = _run("RULE-NAME", js_dir=js.parent)
    partial = _findings(report, {STATUS_PARTIAL, STATUS_FAIL})
    assert report["rule_status"]["RULE-NAME"] in {STATUS_PARTIAL, STATUS_FAIL}
    assert len(partial) >= 2, "expected both the `return id` fallback and `names[...] || id`"
    assert all("app.js" in f["file"] for f in partial)


def test_catches_double_pipe_id_name_fallback(tmp_path):
    """Requirement: `return namesById[id] || id` must be caught even without `names[...]` assignment."""
    js = _write(tmp_path / "js" / "app.js", """
function multilevelCanonicalName(id) {
  return namesById[id] || id;
}
""")
    report = _run("RULE-NAME", js_dir=js.parent)
    assert report["rule_status"]["RULE-NAME"] == STATUS_PARTIAL
    findings = _findings(report, {STATUS_PARTIAL})
    assert any("|| id" in f["evidence"] for f in findings), findings


def test_catches_presentation_memberships(tmp_path):
    js = _write(tmp_path / "js" / "app.js", """
function multilevelStationMemberships(nodeId, entry, presentation) {
  const groups = [...(entry?.presentation?.groups || []), ...(presentation?.groups || [])];
  return groups.filter((g) => (g.member_ids || []).includes(nodeId));
}
""")
    report = _run("RULE-PRESENTATION", js_dir=js.parent)
    failures = _findings(report, {STATUS_FAIL})
    assert report["rule_status"]["RULE-PRESENTATION"] == STATUS_FAIL
    assert any("presentation" in f["evidence"] for f in failures)


def test_presentation_visual_reads_are_not_partial(tmp_path):
    """Visual/layout-only presentation reads must not be reported as PARTIAL (precision)."""
    _write(tmp_path / "js" / "graph-multilevel" / "renderer-adapter.js", """
function normalizeGroups(presentation) {
  const groups = Array.isArray(presentation?.groups) ? presentation.groups : [];
  return groups.map((g) => ({ id: g.group_id }));
}
""")
    _write(tmp_path / "js" / "app.js", """
function multilevelGroupMembers(presentation, groupId) {
  const groups = Array.isArray(presentation?.groups) ? presentation.groups : [];
  return groups.find((g) => g.group_id === groupId)?.member_ids || [];
}
""")
    report = _run("RULE-PRESENTATION", js_dir=tmp_path / "js")
    assert report["rule_status"]["RULE-PRESENTATION"] == STATUS_PASS
    assert not _findings(report, {STATUS_FAIL, STATUS_PARTIAL})
    assert report["presentation_visual_reads"], "visual reads must be recorded as notes, not findings"


def test_presentation_semantic_enter_group_fails(tmp_path):
    """presentation.groups entering a navigation/membership builder must FAIL."""
    _write(tmp_path / "js" / "app.js", """
function enterMultilevelGroup(groupId, current) {
  const groups = Array.isArray(current.presentation?.groups) ? current.presentation.groups : [];
  const group = groups.find((g) => String(g.group_id) === String(groupId));
  const nodes = current.vm.nodes.filter((n) => (group.member_ids || []).includes(n.id));
  return { nodes };
}
""")
    report = _run("RULE-PRESENTATION", js_dir=tmp_path / "js")
    assert report["rule_status"]["RULE-PRESENTATION"] == STATUS_FAIL
    failures = _findings(report, {STATUS_FAIL})
    assert any("enterMultilevelGroup" in f["evidence"] for f in failures)


def test_catches_reference_navigation(tmp_path):
    js = _write(tmp_path / "js" / "app.js", """
function multilevelResolveDestination(edge, current) {
  if (edge.type === "reference") return enterMultilevelNode(edge.target);
  return null;
}
""")
    report = _run("RULE-SCOPE", js_dir=js.parent)
    failures = _findings(report, {STATUS_FAIL})
    assert report["rule_status"]["RULE-SCOPE"] == STATUS_FAIL
    assert any("reference" in f["evidence"] for f in failures)


def test_catches_kb_direct_write(tmp_path):
    tool = _write(tmp_path / "tools" / "graph.py", '''
def graph_write(kb_path, payload):
    with open(kb_path / "manifest.yaml", "w", encoding="utf-8") as handle:
        handle.write(payload)
''')
    report = _run("RULE-DATA-WRITE", tool_dir=tool.parent)
    failures = _findings(report, {STATUS_FAIL})
    assert report["rule_status"]["RULE-DATA-WRITE"] == STATUS_FAIL
    assert any("open(" in f["evidence"] or "write" in f["evidence"] for f in failures)


def _vm_with_authority(nodes):
    frame = make_frame_spec(
        level="L1", view_family="fam-a", dimension_id="A", focus="a",
        hop=1, new_hop=False, mode="default", max_nodes=20, max_edges=20,
    )
    admission = AdmissionResult(frame_spec=frame, nodes=tuple(nodes), edges=())
    return ViewModelBuilder().build(admission, level_label="L1")


def _build_vm_or_error(nodes):
    try:
        return _vm_with_authority(nodes), None
    except Exception as exc:  # GraphError from the VM builder is a valid rejection
        return None, exc


def test_backend_authority_fixtures():
    """Backend contract fixtures from b0f2e500: label semantic / membership_status / subgraph_ref."""
    edge_valid = json.loads((BACKEND_FIXTURES / "EDGE-LABEL-SEMANTIC-VALID.json").read_text(encoding="utf-8"))
    assert validate_edge_schema(edge_valid["payload"], "edge").ok is edge_valid["expect"]["ok"]

    edge_missing = json.loads((BACKEND_FIXTURES / "EDGE-LABEL-SEMANTIC-MISSING-EVIDENCE.json").read_text(encoding="utf-8"))
    missing_result = validate_edge_schema(edge_missing["payload"], "edge")
    assert missing_result.ok is edge_missing["expect"]["ok"]
    assert edge_missing["expect"]["code"] in missing_result.codes

    edge_type_semantic = json.loads((BACKEND_FIXTURES / "EDGE-TYPE-SEMANTIC.json").read_text(encoding="utf-8"))
    assert validate_edge_schema(edge_type_semantic["payload"], "edge").ok is edge_type_semantic["expect"]["ok"]

    membership = json.loads((BACKEND_FIXTURES / "MEMBERSHIP-STATUS-FOUR-VALUES.json").read_text(encoding="utf-8"))
    assert set(MEMBERSHIP_STATUSES) == set(membership["values"])
    for value in membership["values"]:
        vm, error = _build_vm_or_error([{
            "id": "a", "kind": "kp", "role": "member", "presence": "shown",
            "membership_status": value, "subgraph_ref": None,
        }])
        assert error is None, f"membership_status={value} should be valid VM: {error}"
        assert validate_vm(vm) == []
    bad_vm, bad_error = _build_vm_or_error([{
        "id": "a", "kind": "kp", "role": "member", "presence": "shown",
        "membership_status": membership["invalid_value"], "subgraph_ref": None,
    }])
    assert bad_error is not None or validate_vm(bad_vm), "invalid membership_status must be rejected"

    subgraph = json.loads((BACKEND_FIXTURES / "SUBGRAPH-REF-THREE-STATES.json").read_text(encoding="utf-8"))
    assert set(SUBGRAPH_REF_SOURCE_KINDS) == {"extend", "contain", "membership"}
    for state in subgraph["states"]:
        vm, error = _build_vm_or_error([{
            "id": "a", "kind": "kp", "role": "member", "presence": "shown",
            "subgraph_ref": state["subgraph_ref"],
        }])
        if state["expect_valid"]:
            assert error is None, f"subgraph_ref state {state['state']} should be valid: {error}"
            assert validate_vm(vm) == [], f"subgraph_ref state {state['state']}: {validate_vm(vm)}"
        else:
            problems = validate_vm(vm) if vm else []
            assert error is not None or problems, f"subgraph_ref state {state['state']} must be rejected"
    assert subgraph["stale_error_code"] in ERROR_SPECS


# ------------------------------------------------------------------ fixture runner
def test_all_rule_test_fixtures_pass():
    proc = subprocess.run(
        [sys.executable, str(FIXTURES_RUNNER)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(REPO),
    )
    assert proc.returncode == 0, proc.stdout[-1500:] + proc.stderr[-1500:]
    assert '"mismatched": 0' in proc.stdout
    for fixture in ("NAME-RENAME", "NAME-CONSISTENCY", "PRESENTATION-NO-MEMBERSHIP", "ROOT-EDGE-SCOPE"):
        assert fixture in proc.stdout


# ------------------------------------------------------------------ checker schema / honesty
def test_finding_schema_and_pending_columns(tmp_path):
    js = _write(tmp_path / "js" / "app.js", 'if (title === "node-002") return true;\n')
    report = _run("RULE-NO-ID-SPECIAL", js_dir=js.parent)
    assert report["schema"] == "graph-agent-dev-rules-gate/v1"
    for finding in report["findings"]:
        assert REQUIRED_FIELDS <= set(finding), f"missing fields in {finding}"
        assert finding["status"] in {STATUS_PASS, STATUS_FAIL, STATUS_PARTIAL, STATUS_SKIP, STATUS_PENDING_FRONTEND}
    summary = report["summary"]
    assert "pending_backend" in summary and isinstance(summary["pending_backend"], list)
    assert "pending_frontend" in summary and isinstance(summary["pending_frontend"], list)
    assert "static_pass" in summary
    # SKIP/PENDING is a separate column, never folded into PASS.
    assert summary[STATUS_SKIP] == len([f for f in report["findings"] if f["status"] == STATUS_SKIP])
    assert summary[STATUS_PENDING_FRONTEND] == len(
        [f for f in report["findings"] if f["status"] == STATUS_PENDING_FRONTEND])
    assert summary["PASS"] == len([f for f in report["findings"] if f["status"] == STATUS_PASS])


def test_clean_fixture_passes_and_never_widens_pending(tmp_path):
    clean = _write(tmp_path / "js" / "app.js", "function noop() { return 0; }\n")
    id_report = _run("RULE-NO-ID-SPECIAL", js_dir=clean.parent)
    assert id_report["rule_status"]["RULE-NO-ID-SPECIAL"] == STATUS_PASS
    assert not _findings(id_report, {STATUS_FAIL})

    # Backend fields now exist (machine-checked PASS), but frontend consumption is not landed, so
    # the behavior stays SKIP(PENDING_FRONTEND) - never counted as PASS.
    presentation = _run("RULE-PRESENTATION", js_dir=clean.parent)
    assert presentation["rule_status"]["RULE-PRESENTATION"] == STATUS_PASS
    assert any(f["status"] == STATUS_PENDING_FRONTEND for f in presentation["findings"])
    assert "RULE-PRESENTATION" in presentation["summary"]["pending_frontend"]
    assert "RULE-PRESENTATION" not in presentation["summary"]["pending_backend"]


def test_current_repo_baseline_is_honest():
    """Current HEAD is accepted only if every status is backed by evidence; never widened."""
    report = checker.run_checks(checker.RULE_ORDER, checker.DEFAULT_JS_SRC,
                                checker.DEFAULT_TOOL_SRC, checker.DEFAULT_GRAPH_SRC)
    statuses = report["rule_status"]
    findings = report["findings"]

    # Renamed-name rule: graph-refactor-owner's fix has landed (PASS); before the fix it may be
    # PARTIAL. Either way a PARTIAL must carry the `|| id` / `return id` finding.
    assert statuses["RULE-NAME"] in {STATUS_PASS, STATUS_PARTIAL}
    if statuses["RULE-NAME"] == STATUS_PARTIAL:
        assert any(f["rule_id"] == "RULE-NAME" and f["status"] == STATUS_PARTIAL for f in findings)

    # No-id-special / role / return / semantic are green on the current HEAD.
    assert statuses["RULE-NO-ID-SPECIAL"] == STATUS_PASS
    assert statuses["RULE-ROLE"] == STATUS_PASS
    assert statuses["RULE-RETURN"] == STATUS_PASS
    assert statuses["RULE-SEMANTIC"] == STATUS_PASS

    # Write path: WP2 plan-only + WP4/WP5 writer undo byte-exact have landed — direct-write FAIL
    # finding must be 0 and no backend PENDING remains.
    write_fails = [f for f in findings if f["rule_id"] == "RULE-DATA-WRITE" and f["status"] == STATUS_FAIL]
    assert not [f for f in write_fails if "apply_plan" in f["evidence"] or "直接落盘" in f["evidence"]], \
        "plan-only propose_write must not carry a direct-write FAIL finding"
    assert statuses["RULE-DATA-WRITE"] == STATUS_PASS
    assert report["summary"]["pending_backend"] == []
    assert any(
        f["rule_id"] == "RULE-DATA-WRITE" and f["status"] == STATUS_PASS
        and "undo_transaction" in f["evidence"] and "ROLLBACK_FAILED" in f["evidence"]
        for f in findings
    )
    # Full-stack ancestor/root station reuse has landed: no PENDING_FRONTEND remains, and the
    # checker verifies the three required functions plus parameter cleanliness.
    assert statuses["RULE-SCOPE"] == STATUS_PASS
    assert report["summary"]["pending_frontend"] == []
    assert any(
        f["rule_id"] == "RULE-SCOPE" and f["status"] == STATUS_PASS
        and "multilevelResolveStationRoute" in f["evidence"]
        for f in findings
    )
    # Frontend write path is approval-only (approve/reject/preflight, no apply/undo button) and
    # must not be reported as PENDING_FRONTEND anymore.
    assert any(
        f["rule_id"] == "RULE-DATA-WRITE" and f["status"] == STATUS_PASS
        and "approval-only" in f["evidence"]
        for f in findings
    )

    # RULE-TEST is green once the four fixtures exist (static checker + pytest gate are present).
    assert statuses["RULE-TEST"] in {STATUS_PASS, STATUS_PARTIAL}
    if statuses["RULE-TEST"] == STATUS_PARTIAL:
        assert any("fixture" in f["evidence"] for f in findings if f["rule_id"] == "RULE-TEST")

    # Presentation precision: a FAIL must come from a semantic (membership/destination) read,
    # never from a visual/layout-only read. If fixed later, PASS with zero semantic findings.
    assert statuses["RULE-PRESENTATION"] in {STATUS_PASS, STATUS_FAIL, STATUS_PARTIAL}
    if statuses["RULE-PRESENTATION"] == STATUS_FAIL:
        semantic_fails = [
            f for f in findings
            if f["rule_id"] == "RULE-PRESENTATION" and f["status"] == STATUS_FAIL
        ]
        assert semantic_fails
        assert any("presentation" in f["evidence"] for f in semantic_fails)
    if statuses["RULE-PRESENTATION"] == STATUS_PASS:
        assert not [f for f in findings
                    if f["rule_id"] == "RULE-PRESENTATION" and f["status"] in {STATUS_FAIL, STATUS_PARTIAL}]


def test_gate_thresholds_preserved():
    """Frontend parity threshold stays 100% / P0=0 / no FLAKY (matrix algorithm)."""
    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
    algorithm = matrix["algorithm"]
    gate = algorithm["compare"]["deliveryGate"]
    assert "100.00" in gate and "P0" in gate
    assert "FLAKY" in algorithm["failureClasses"]
    assert matrix["whitelist"], "semantic-equivalence whitelist must stay explicit"


def test_cli_json_output(tmp_path):
    out = tmp_path / "gate.json"
    proc = subprocess.run(
        [sys.executable, str(CHECKER_PATH), "--fail-on", "none", "--json", str(out)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(REPO),
    )
    assert proc.returncode == 0, proc.stderr[-800:]
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["schema"] == "graph-agent-dev-rules-gate/v1"
    assert payload["checked_rules"] == checker.RULE_ORDER
    assert set(payload["rule_status"]) == set(checker.RULE_ORDER)
    assert payload["findings"], "current HEAD must yield findings (honest baseline)"
    assert "pending_backend" in payload["summary"]
    assert "pending_frontend" in payload["summary"]
    assert payload["presentation_visual_reads"], "visual presentation reads must be recorded separately"


def test_write_path_contract_fixtures_catch_violations(tmp_path):
    """Synthetic fixtures prove the checker catches every write-path/ancestor violation class.

    RED-by-design fixtures: direct write, missing approval, missing backup, non-append-only
    audit, graph.json as a write target, and id-special-cased ancestor reuse.
    """
    fixture_runner = REPO / "artifacts/agent/graph-parity-tests/run-dev-rules-fixtures.py"
    assert fixture_runner.exists(), "fixture gate runner missing"
    out = tmp_path / "fixtures.json"
    proc = subprocess.run(
        [sys.executable, str(fixture_runner), "--json", str(out)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(REPO),
    )
    assert proc.returncode == 0, proc.stdout[-1200:] + proc.stderr[-800:]
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["fixtures"] >= 10
    assert payload["mismatched"] == 0
    names = {row["fixture"] for row in payload["results"]}
    for expected in (
        "WRITE-DIRECT", "WRITE-NO-APPROVAL", "WRITE-NO-BACKUP",
        "WRITE-AUDIT-NON-APPEND", "WRITE-GRAPHJSON", "WRITE-NO-UNDO", "ANCESTOR-ID-REUSE",
    ):
        assert expected in names, expected
