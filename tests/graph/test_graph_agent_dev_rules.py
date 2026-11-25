"""Pytest gate for the graph-agent development rules static checker (step 0).

This file owns no product logic: it feeds the checker synthetic fixtures and asserts that each
known class of patch (id special-case / presentation-derived memberships / id-label fallback /
reference-as-navigation / KB direct write) is actually caught with FAIL/PARTIAL - i.e. the gate
can fail. It also asserts the checker's honest baseline on the current repo (does not widen a
red rule to green) and the JSON finding schema.

Run: python -m pytest tests/graph/test_graph_agent_dev_rules.py -q
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CHECKER_PATH = REPO / "scripts/verify/check_graph_agent_rules.py"
STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_PARTIAL = "PARTIAL"
STATUS_SKIP = "SKIP(PENDING_BACKEND)"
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


# ------------------------------------------------------------------ checker schema / honesty
def test_finding_schema_is_complete(tmp_path):
    js = _write(tmp_path / "js" / "app.js", 'if (title === "node-002") return true;\n')
    report = _run("RULE-NO-ID-SPECIAL", js_dir=js.parent)
    assert report["schema"] == "graph-agent-dev-rules-gate/v1"
    assert isinstance(report["findings"], list) and report["findings"]
    for finding in report["findings"]:
        assert REQUIRED_FIELDS <= set(finding), f"missing fields in {finding}"
        assert finding["status"] in {STATUS_PASS, STATUS_FAIL, STATUS_PARTIAL, STATUS_SKIP}


def test_clean_fixture_passes_and_never_widens_pending(tmp_path):
    # A clean JS tree must not manufacture FAIL for the id rules ...
    clean = _write(tmp_path / "js" / "app.js", "function noop() { return 0; }\n")
    id_report = _run("RULE-NO-ID-SPECIAL", js_dir=clean.parent)
    assert id_report["rule_status"]["RULE-NO-ID-SPECIAL"] == STATUS_PASS
    assert not _findings(id_report, {STATUS_FAIL})

    # ... but a check that needs a missing backend field must stay SKIP, never PASS.
    presentation = _run("RULE-PRESENTATION", js_dir=clean.parent)
    assert presentation["rule_status"]["RULE-PRESENTATION"] in {STATUS_PARTIAL, STATUS_FAIL}
    assert any(f["status"] == STATUS_SKIP for f in presentation["findings"])


def test_current_repo_baseline_is_honest():
    """De-patch baseline: no FAIL may remain; PARTIAL/SKIP stay honest (never widened to PASS)."""
    report = checker.run_checks(checker.RULE_ORDER, checker.DEFAULT_JS_SRC,
                                checker.DEFAULT_TOOL_SRC, checker.DEFAULT_GRAPH_SRC)
    statuses = report["rule_status"]
    # 本轮 de-patch 目标：FAIL=0（id special / presentation 语义污染已消除）
    assert all(status != STATUS_FAIL for status in statuses.values()), statuses
    assert statuses["RULE-NO-ID-SPECIAL"] == STATUS_PASS
    assert statuses["RULE-PRESENTATION"] in {STATUS_PASS, STATUS_PARTIAL}
    assert statuses["RULE-NAME"] in {STATUS_PASS, STATUS_PARTIAL}
    assert statuses["RULE-SCOPE"] in {STATUS_PASS, STATUS_PARTIAL}
    assert statuses["RULE-ROLE"] == STATUS_PASS
    assert statuses["RULE-RETURN"] == STATUS_PASS
    assert statuses["RULE-SEMANTIC"] == STATUS_PASS
    assert statuses["RULE-DATA-WRITE"] == STATUS_PASS
    # RULE-TEST 是元规则：fixture 未补齐时保持 PARTIAL，绝不 PASS
    assert statuses["RULE-TEST"] == STATUS_PARTIAL
    # RULE-PRESENTATION 仍保留 PENDING_BACKEND SKIP（权威 memberships 未交付）
    assert any(f["status"] == STATUS_SKIP for f in report["findings"]
               if f["rule_id"] == "RULE-PRESENTATION")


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
    assert payload["findings"], "current HEAD must yield findings (honest red baseline)"


def test_cli_fail_on_fail_exits_nonzero(tmp_path):
    """规则本身不能放宽：合成一个仍含 id 特判的 JS 树，CLI 必须 exit 1。"""
    js = _write(tmp_path / "js" / "app.js", 'if (title === "node-002") return true;\n')
    proc = subprocess.run(
        [sys.executable, str(CHECKER_PATH), "--rule", "RULE-NO-ID-SPECIAL",
         "--fail-on", "fail", "--src", str(js.parent)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(REPO),
    )
    assert proc.returncode == 1, "synthetic id-special fixture must make the gate exit 1"
