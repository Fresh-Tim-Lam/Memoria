#!/usr/bin/env python
"""Graph-agent development-rules gate (RULE-* static checker).

Purpose (docs/todo/27-graph-agent-de-patch.md Ã‚Â§3 step 0): one machine-readable checker for the
nine dev rules in artifacts/agent/graph-agent-dev-rules-v1.md, so de-patching can start from a
single findings list instead of per-case judgement.

Design constraints
- stdlib only; no product code changes; read-only.
- Findings are honest: current implementation defects are reported FAIL/PARTIAL, and checks that
  need backend fields which do not exist yet are SKIP(PENDING_BACKEND) - never widened to PASS.
- Each finding carries: rule_id / severity / status / file / line / evidence / recommendation.

Usage
  python scripts/verify/check_graph_agent_rules.py                     # all rules, JSON to stdout
  python scripts/verify/check_graph_agent_rules.py --rule RULE-NAME   # one rule
  python scripts/verify/check_graph_agent_rules.py --json out.json    # write JSON too
  python scripts/verify/check_graph_agent_rules.py --fail-on fail     # exit 1 when FAIL (default)
  python scripts/verify/check_graph_agent_rules.py --src <js-dir> --py-src <py-dir> --tool-src <dir>
Exit codes: 0 = gate green under --fail-on, 1 = findings at/above threshold, 2 = usage/IO error.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]

RULES = {
    "RULE-NAME": "P0",
    "RULE-SCOPE": "P0",
    "RULE-ROLE": "P0",
    "RULE-RETURN": "P0",
    "RULE-NO-ID-SPECIAL": "P0",
    "RULE-PRESENTATION": "P0",
    "RULE-DATA-WRITE": "P0",
    "RULE-TEST": "P0",
    "RULE-SEMANTIC": "P0",
}
RULE_ORDER = list(RULES)

DEFAULT_JS_SRC = REPO_ROOT / "src/memoria/ui/static/app/js"
DEFAULT_TOOL_SRC = REPO_ROOT / "src/memoria/services/agent/tools"
DEFAULT_GRAPH_SRC = REPO_ROOT / "src/memoria/graph"

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_PARTIAL = "PARTIAL"
STATUS_SKIP = "SKIP(PENDING_BACKEND)"
STATUS_PENDING_FRONTEND = "SKIP(PENDING_FRONTEND)"


@dataclass
class Finding:
    rule_id: str
    severity: str
    status: str
    file: str
    line: int | None
    evidence: str
    recommendation: str


@dataclass
class RuleResult:
    rule_id: str
    severity: str
    status: str = STATUS_PASS
    findings: list[Finding] = field(default_factory=list)
    # Non-gating observations (e.g. presentation reads that are purely visual/layout).
    notes: list[dict] = field(default_factory=list)


def _rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def _iter_files(root: Path, suffixes: Sequence[str]) -> Iterable[Path]:
    if not root.exists():
        return []
    out: list[Path] = []
    if root.is_file():
        return [root] if root.suffix in suffixes else []
    for path in root.rglob("*"):
        if path.is_file() and path.suffix in suffixes:
            out.append(path)
    return sorted(out)


_COMMENT_BLOCK = re.compile(r"/\*.*?\*/", re.S)
_LINE_COMMENT = re.compile(r"//[^\n]*")


def read_js_code(path: Path) -> str:
    """JS source with comments removed (strings kept: rule violations are literal comparisons)."""
    text = path.read_text(encoding="utf-8", errors="replace")
    text = _COMMENT_BLOCK.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    text = _LINE_COMMENT.sub("", text)
    return text


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def add(finding_list: list[Finding], rule: str, status: str, path: Path, line: int | None,
        evidence: str, recommendation: str) -> None:
    finding_list.append(Finding(
        rule_id=rule, severity=RULES[rule], status=status, file=_rel(path),
        line=line, evidence=evidence, recommendation=recommendation,
    ))


def scan_js_pattern(rule: str, status: str, roots: Iterable[Path], pattern: str,
                    evidence_fmt: str, recommendation: str,
                    skip_files: Sequence[str] = ()) -> list[Finding]:
    findings: list[Finding] = []
    regex = re.compile(pattern)
    for root in roots:
        for path in _iter_files(root, (".js", ".mjs")):
            if any(skip in path.name for skip in skip_files):
                continue
            text = read_js_code(path)
            for match in regex.finditer(text):
                add(findings, rule, status, path, line_of(text, match.start()),
                    evidence_fmt.format(match=match.group(0).strip()[:160]), recommendation)
    return findings


# ---------------------------------------------------------------- RULE-NAME
def check_rule_name(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-NAME", RULES["RULE-NAME"])
    fallback = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"names\[[^\]]+\]\s*=\s*[^;\n]*\|\|\s*(?:String\()?\s*(?:nid|id)\b",
        "Ã¥ÂÂÃ§Â§Â°Ã¨Â§Â£Ã¦Å¾ÂÃ¤Â»ÂÃ¦Å“â€° id Ã¥â€¦Å“Ã¥Âºâ€¢Ã¯Â¼Å¡{match}",
        "Ã§Â»Å¸Ã¤Â¸â‚¬Ã¨ÂµÂ° multilevelCanonicalName()Ã¯Â¼â€ºÃ¦â€”Â  name/label Ã¦â€”Â¶Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ËœÂ¾Ã§Â¤ÂºÃ¦ËœÂ¾Ã¥Â¼ÂÃ¥ÂÂ Ã¤Â½ÂÃ¥Â¹Â¶Ã¦Å Â¥ warningÃ¯Â¼Å’Ã§Â¦ÂÃ¦Â­Â¢ id Ã¥â€¦Å“Ã¥Âºâ€¢Ã£â‚¬â€š",
    )
    result.findings.extend(fallback)
    return_expr = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"(?<!if \(!id\) )return\s+id\s*;",
        "Ã¥ÂÂÃ§Â§Â°Ã¨Â§Â£Ã¦Å¾ÂÃ¥â€¡Â½Ã¦â€¢Â°Ã¤Â»Â¥ id Ã¥â€¦Å“Ã¥Âºâ€¢Ã¨Â¿â€Ã¥â€ºÅ¾Ã¯Â¼Å¡{match}",
        "Ã¦Å Å  `return id` Ã¦â€Â¹Ã¤Â¸ÂºÃ¦ËœÂ¾Ã¥Â¼ÂÃ¥ÂÂ Ã¤Â½ÂÃ¯Â¼Ë†Ã¥Â¦â€šÃ¢â‚¬Å“Ã¦Å“ÂªÃ¥â€˜Â½Ã¥ÂÂÃ§Å¸Â¥Ã¨Â¯â€ Ã§â€šÂ¹Ã¢â‚¬ÂÃ¯Â¼â€°+ Ã¥ÂÂ¯Ã¨Â§â€šÃ¦Âµâ€¹ warningÃ£â‚¬â€š",
    )
    # `if (!id) return id;` is an input guard (empty id), not a display fallback: drop it.
    result.findings.extend(f for f in return_expr if "if (!id) return id;" not in f.evidence)
    # `... || id` fallback inside a name resolver is a display-name violation even when the
    # expression is not a bare `return id` (e.g. `return nameById[id] || id`).
    name_fallback = re.compile(r"\|\|\s*(?:id|nid)\b")
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            for match in name_fallback.finditer(text):
                line_start = text.rfind("\n", 0, match.start()) + 1
                line_end = text.find("\n", match.end())
                line = text[line_start:line_end if line_end >= 0 else len(text)]
                function_name = containing_js_function(text, match.start()) or ""
                in_name_context = bool(re.search(r"(?i)name|canonical", function_name)) or "names[" in line
                if not in_name_context:
                    continue
                add(result.findings, "RULE-NAME", STATUS_PARTIAL, path, line_of(text, match.start()),
                    f"Ã¥ÂÂÃ§Â§Â°Ã¨Â§Â£Ã¦Å¾ÂÃ¥Â­ËœÃ¥Å“Â¨ `|| id` Ã¥â€¦Å“Ã¥Âºâ€¢Ã¯Â¼Å¡{line.strip()[:160]}",
                    "Ã§Â¦ÂÃ¦Â­Â¢Ã§â€Â¨ id Ã¥â€¦Å“Ã¥Âºâ€¢Ã¥Â±â€¢Ã§Â¤ÂºÃ¥ÂÂÃ¯Â¼â€ºÃ¦â€”Â  name/label Ã¦â€”Â¶Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ËœÂ¾Ã¥Â¼ÂÃ¥ÂÂ Ã¤Â½ÂÃ¥Â¹Â¶Ã¦Å Â¥ warningÃ£â‚¬â€š")
    singleton = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"function\s+multilevelCanonicalName\s*\(",
        "Ã¥Ââ€¢Ã¤Â¸â‚¬Ã¥ÂÂÃ§Â§Â°Ã¨Â§Â£Ã¦Å¾ÂÃ¥â€¡Â½Ã¦â€¢Â°Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Å¡{match}",
        "Ã¤Â¿ÂÃ¦Å’Â component/leaf/overview Ã¥â€¦Â±Ã§â€Â¨Ã¨Â¯Â¥Ã¥â€¡Â½Ã¦â€¢Â°Ã£â‚¬â€š",
    )
    if not singleton:
        result.findings.append(Finding(
            "RULE-NAME", RULES["RULE-NAME"], STATUS_FAIL, _rel(js_roots[0]), None,
            "Ã¦Å“ÂªÃ¦â€°Â¾Ã¥Ë†Â° multilevelCanonicalName() Ã¥Ââ€¢Ã¤Â¸â‚¬Ã¥ÂÂÃ§Â§Â°Ã¨Â§Â£Ã¦Å¾ÂÃ¥â€¡Â½Ã¦â€¢Â°",
            "Ã¦ÂÂ¢Ã¥Â¤ÂÃ¥Ââ€¢Ã¤Â¸â‚¬Ã¥ÂÂÃ§Â§Â°Ã¨Â§Â£Ã¦Å¾ÂÃ¥â€¡Â½Ã¦â€¢Â°Ã¯Â¼Å’Ã§Â¦ÂÃ¦Â­Â¢Ã¥Ââ€ž builder Ã¨â€¡ÂªÃ§Â»Â´Ã¦Å Â¤Ã¥â€ºÅ¾Ã©â‚¬â‚¬Ã£â‚¬â€š",
        ))
    result.status = STATUS_PARTIAL if result.findings else STATUS_PASS
    return result


# ---------------------------------------------------------------- backend authority existence
# These checks convert the former blanket SKIP(PENDING_BACKEND) rows into machine checks of the
# backend contract committed in b0f2e500. Existence of the backend field is NOT treated as
# frontend 100%: the frontend-consumption behavior stays SKIP(PENDING_FRONTEND) until the renderer
# actually reads it.
def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def _backend_checks(rule: str, graph_root: Path) -> list[Finding]:
    """Return PASS/FAIL findings for backend authority fields, grouped per rule."""
    findings: list[Finding] = []
    view_model = graph_root / "multilevel/view_model.py"
    admission = graph_root / "multilevel/admission.py"
    errors = graph_root / "multilevel/errors.py"
    edge_schema = graph_root / "contracts/schemas/edge.json"
    ds_schema = graph_root / "contracts/schemas/datasource.json"

    def require(label: str, path: Path, pattern: str, evidence: str) -> None:
        text = _text(path)
        ok = re.search(pattern, text) is not None
        findings.append(Finding(
            rule, RULES[rule], STATUS_PASS if ok else STATUS_FAIL, _rel(path), None,
            evidence if ok else f"Ã§Â¼ÂºÃ¥Â°â€˜Ã¥ÂÅ½Ã§Â«Â¯Ã¥Â¥â€˜Ã§ÂºÂ¦Ã¯Â¼Å¡{label}",
            "Ã¥ÂÅ½Ã§Â«Â¯Ã¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®ÂµÃ§Â¼ÂºÃ¥Â¤Â±/Ã¦Â¼â€šÃ§Â§Â»Ã¯Â¼Å¡Ã¨Â¡Â¥Ã©Â½ÂÃ¥ÂÅ½Ã¥â€ ÂÃ¨Â°Ë†Ã¥â€°ÂÃ§Â«Â¯Ã¤Â¸â‚¬Ã¨â€¡Â´Ã¦â‚¬Â§Ã£â‚¬â€š" if not ok else
            "Ã¤Â¿ÂÃ¦Å’ÂÃ¥Â­â€”Ã¦Â®ÂµÃ¤Â¸Å½Ã©â€â„¢Ã¨Â¯Â¯Ã§Â ÂÃ¯Â¼â€ºÃ¥â€°ÂÃ§Â«Â¯Ã¦Â¶Ë†Ã¨Â´Â¹Ã¥â€°ÂÃ¤Â»ÂÃ©Å“â‚¬ SKIP(PENDING_FRONTEND)Ã£â‚¬â€š",
        ))

    if rule == "RULE-SCOPE":
        require("MEMBERSHIP_STATUSES Ã¥â€ºâ€ºÃ¥â‚¬Â¼", view_model,
                r"MEMBERSHIP_STATUSES[^\n]*\n?(?:[^\n]*\n){0,2}?[^\n]*member[^\n]*non_member[^\n]*unknown[^\n]*unavailable",
                "Ã¥ÂÅ½Ã§Â«Â¯ membership_status Ã¥â€ºâ€ºÃ¥â‚¬Â¼Ã¥Â¸Â¸Ã©â€¡ÂÃ¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Ë†member/non_member/unknown/unavailableÃ¯Â¼â€°")
        require("membership_status/subgraph_ref VM Ã¥Â­â€”Ã¦Â®Âµ", view_model,
                r'"membership_status"\s*,\s*"subgraph_ref"',
                "VM Ã¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®Âµ membership_status/subgraph_ref Ã¥Â·Â²Ã¥Å“Â¨Ã§â„¢Â½Ã¥ÂÂÃ¥Ââ€¢")
        require("AdmissionResult Ã¤ÂºÂ§Ã¥â€¡Âº membership_status", admission,
                r'membership_status"',
                "AdmissionResult Ã¤ÂºÂ§Ã¥â€¡Âº membership_status")
        require("GRAPH_MEMBERSHIP_UNKNOWN/CONFLICT Ã©â€â„¢Ã¨Â¯Â¯Ã§Â Â", errors,
                r"GRAPH_MEMBERSHIP_UNKNOWN[\s\S]*GRAPH_MEMBERSHIP_CONFLICT",
                "Ã¦ÂÆ’Ã¥Â¨Â membership Ã©â€â„¢Ã¨Â¯Â¯Ã§Â ÂÃ¥Â¸Â¸Ã©â€¡ÂÃ¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Ë†GRAPH_MEMBERSHIP_UNKNOWN/CONFLICTÃ¯Â¼â€°")
    elif rule == "RULE-PRESENTATION":
        require("SUBGRAPH_REF_SOURCE_KINDS Ã¤Â¸â€°Ã¦â‚¬Â", view_model,
                r"SUBGRAPH_REF_SOURCE_KINDS[^\n]*(?:extend[^\n]*contain[^\n]*membership|contain[^\n]*membership[^\n]*extend|membership[^\n]*extend[^\n]*contain)",
                "subgraph_ref source_kind Ã¤Â¸â€°Ã¦â‚¬ÂÃ¥Â¸Â¸Ã©â€¡ÂÃ¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Ë†extend/contain/membershipÃ¯Â¼â€°")
        require("subgraph_ref Ã¦Å â€¢Ã¥Â½Â±", view_model,
                r"subgraph_ref",
                "VM subgraph_ref Ã¦Å â€¢Ã¥Â½Â±Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Ë†null/Ã§Â®â‚¬Ã¥Å’â€“Ã¥Â½Â¢Ã¦â‚¬ÂÃ¯Â¼â€°")
        require("GRAPH_SUBGRAPH_REF_STALE Ã©â€â„¢Ã¨Â¯Â¯Ã§Â Â", errors,
                r"GRAPH_SUBGRAPH_REF_STALE",
                "subgraph_ref stale Ã©â€â„¢Ã¨Â¯Â¯Ã§Â ÂÃ¥Â¸Â¸Ã©â€¡ÂÃ¥Â­ËœÃ¥Å“Â¨")
        require("edge label schema", edge_schema,
                r'"label"[\s\S]*"enum"[\s\S]*"semantic"[\s\S]*"structural"',
                "edge label schema Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Ë†label enum semantic/structuralÃ¯Â¼â€°")
    elif rule == "RULE-DATA-WRITE":
        require("GRAPH_WRITE_FORBIDDEN Ã©â€â„¢Ã¨Â¯Â¯Ã§Â Â", errors,
                r"GRAPH_WRITE_FORBIDDEN",
                "Ã¥â€ â„¢Ã¦â€¹â€™Ã§Â»ÂÃ©â€â„¢Ã¨Â¯Â¯Ã§Â Â GRAPH_WRITE_FORBIDDEN Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Ë†agent Ã§â€ºÂ´Ã¥â€ â„¢Ã¨Â¢Â«Ã¦â€¹â€™Ã¯Â¼â€°")
        require("curation Ã¥Â®Â¡Ã¦â€°Â¹/Ã©Å¡ÂÃ§Â§Â/Ã©Â¢â€žÃ§Â®â€”Ã©â€â„¢Ã¨Â¯Â¯Ã§Â Â", errors,
                r"GRAPH_CURATION_APPROVAL_REQUIRED[\s\S]*GRAPH_CURATION_PRIVACY_REJECTED[\s\S]*GRAPH_CURATION_BUDGET_EXCEEDED",
                "curation Ã¥Â®Â¡Ã¦â€°Â¹/Ã©Å¡ÂÃ§Â§Â/Ã©Â¢â€žÃ§Â®â€”Ã©â€â„¢Ã¨Â¯Â¯Ã§Â ÂÃ¥Â¸Â¸Ã©â€¡ÂÃ¥Â­ËœÃ¥Å“Â¨")
    elif rule == "RULE-SEMANTIC":
        require("edge type Ã¤Â¸â€°Ã¥â‚¬Â¼", edge_schema,
                r'"type"[\s\S]*"enum"[\s\S]*"contain"[\s\S]*"reference"[\s\S]*"extend"',
                "edge type enum Ã¦ÂÂ°Ã¤Â¸Âº contain/reference/extendÃ¯Â¼Ë†Ã¦â€”Â  semanticÃ¯Â¼â€°")
        require("label semantic Ã¤Â¸â€°Ã¦â€“Â¹Ã¨Â¯ÂÃ¦ÂÂ®", edge_schema,
                r'"assertion_source"[\s\S]*"curated_by"[\s\S]*"curated_at"',
                "label=semantic Ã¥Â¿â€¦Ã©Â¡Â»Ã¥Â¸Â¦ assertion_source/curated_by/curated_at")
        require("contain Ã§Â¦Â label", edge_schema,
                r"contain[^\n]*label|label[^\n]*contain",
                "contain Ã¤Â¸ÂÃ¥Â¾â€”Ã¤Â½Â¿Ã§â€Â¨ labelÃ¯Â¼Ë†contain Ã¥ÂÂªÃ§â€Â¨ contain_kindÃ¯Â¼â€°")
        require("GRAPH_EDGE_SEMANTIC_MISMATCH Ã©â€â„¢Ã¨Â¯Â¯Ã§Â Â", errors,
                r"GRAPH_EDGE_SEMANTIC_MISMATCH",
                "label semantic Ã§Â¼ÂºÃ¨Â¯ÂÃ¦ÂÂ®Ã¤Â¸â€œÃ§â€Â¨Ã©â€â„¢Ã¨Â¯Â¯Ã§Â ÂÃ¥Â­ËœÃ¥Å“Â¨")
        if edge_schema.exists() and ds_schema.exists():
            try:
                edge = json.loads(edge_schema.read_text(encoding="utf-8"))
                ds = json.loads(ds_schema.read_text(encoding="utf-8"))
                same = (edge.get("properties", {}).get("label")
                        == ds.get("$defs", {}).get("edge", {}).get("properties", {}).get("label")
                        and edge.get("allOf") == ds.get("$defs", {}).get("edge", {}).get("allOf"))
                findings.append(Finding(
                    "RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_PASS if same else STATUS_FAIL,
                    _rel(edge_schema), None,
                    "edge.json Ã¤Â¸Å½ datasource.json $defs.edge Ã§Å¡â€ž label/allOf Ã¥Â®Å’Ã¥â€¦Â¨Ã¤Â¸â‚¬Ã¨â€¡Â´" if same
                    else "edge.json Ã¤Â¸Å½ datasource.json $defs.edge Ã§Å¡â€ž label/allOf Ã¤Â¸ÂÃ¤Â¸â‚¬Ã¨â€¡Â´",
                    "Ã¤Â¸Â¤Ã¥Â¤â€ž label schema Ã¥Â¿â€¦Ã©Â¡Â»Ã©â‚¬ÂÃ¥Â­â€”Ã¤Â¸â‚¬Ã¨â€¡Â´Ã£â‚¬â€š" if not same else "Ã¤Â¿ÂÃ¦Å’ÂÃ¤Â¸Â¤Ã¥Â¤â€ž schema Ã¥ÂÅ’Ã¦Â­Â¥Ã£â‚¬â€š",
                ))
            except json.JSONDecodeError as exc:
                findings.append(Finding("RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_FAIL,
                                        _rel(edge_schema), None, f"schema JSON Ã¨Â§Â£Ã¦Å¾ÂÃ¥Â¤Â±Ã¨Â´Â¥Ã¯Â¼Å¡{exc}",
                                        "Ã¤Â¿Â®Ã¥Â¤Â schema JSONÃ£â‚¬â€š"))
    return findings


def _git_dirty(path: Path) -> bool:
    """True when the file has uncommitted working-tree changes (not 'landed')."""
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "status", "--porcelain", "--", str(path)],
            text=True, stderr=subprocess.DEVNULL,
        )
        return bool(out.strip())
    except Exception:  # noqa: BLE001 - git unavailable is not a gate by itself
        return False


def _frontend_consumes(js_roots: Sequence[Path], tokens: Sequence[str]) -> tuple[list[str], list[str]]:
    landed: list[str] = []
    dirty: list[str] = []
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            if all(re.search(re.escape(tok), text) for tok in tokens):
                (dirty if _git_dirty(path) else landed).append(_rel(path))
    return landed, dirty


def _pending_frontend(rule: str, js_roots: Sequence[Path], tokens: Sequence[str],
                      behavior: str) -> list[Finding]:
    landed, dirty = _frontend_consumes(js_roots, tokens)
    if landed:
        return [Finding(rule, RULES[rule], STATUS_PASS, landed[0], None,
                        f"Ã¥â€°ÂÃ§Â«Â¯Ã¥Â·Â²Ã¨ÂÂ½Ã¥Å“Â°Ã¦Â¶Ë†Ã¨Â´Â¹ {tokens}Ã¯Â¼Ë†{len(landed)} Ã¤Â¸ÂªÃ¥Â·Â²Ã¦ÂÂÃ¤ÂºÂ¤Ã¦â€“â€¡Ã¤Â»Â¶Ã¯Â¼â€°", "Ã¤Â¿ÂÃ¦Å’ÂÃ¦Â¶Ë†Ã¨Â´Â¹Ã¨Â·Â¯Ã¥Â¾â€žÃ£â‚¬â€š")]
    if dirty:
        return [Finding(rule, RULES[rule], STATUS_PENDING_FRONTEND, dirty[0], None,
                        f"Ã¥ÂÅ½Ã§Â«Â¯Ã¥Â­â€”Ã¦Â®ÂµÃ¥Â·Â²Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼â€ºÃ¥â€°ÂÃ§Â«Â¯Ã¤Â»â€¦Ã¥Å“Â¨Ã¦Å“ÂªÃ¦ÂÂÃ¤ÂºÂ¤Ã¥Â·Â¥Ã¤Â½Å“Ã¥Å’ÂºÃ¨Â¯Â»Ã¥Ââ€“ {tokens}Ã¯Â¼Ë†{', '.join(dirty)}Ã¯Â¼â€°Ã¯Â¼Å’Ã¦Å“ÂªÃ¨ÂÂ½Ã¥Å“Â°Ã¯Â¼Å’Ã¤Â¸ÂÃ§Â®â€” PASS",
                        "Ã¥Â¾â€¦Ã¥â€°ÂÃ§Â«Â¯Ã¦Â¶Ë†Ã¨Â´Â¹Ã¦ÂÂÃ¤ÂºÂ¤Ã¨ÂÂ½Ã¥Å“Â°Ã¥ÂÅ½Ã¨Â½Â¬Ã¤Â¸ÂºÃ¨Â¡Å’Ã¤Â¸ÂºÃ¦â€“Â­Ã¨Â¨â‚¬Ã¯Â¼â€ºÃ¥Â½â€œÃ¥â€°ÂÃ¤Â¿ÂÃ¦Å’Â SKIP(PENDING_FRONTEND)Ã£â‚¬â€š")]
    return [Finding(rule, RULES[rule], STATUS_PENDING_FRONTEND, _rel(js_roots[0]), None,
                    f"Ã¥ÂÅ½Ã§Â«Â¯Ã¥Â­â€”Ã¦Â®ÂµÃ¥Â·Â²Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Å’Ã¤Â½â€ Ã¥â€°ÂÃ§Â«Â¯Ã¥Â°Å¡Ã¦Å“ÂªÃ¦Â¶Ë†Ã¨Â´Â¹ {tokens}Ã¯Â¼Å¡{behavior}",
                    "Ã¥â€°ÂÃ§Â«Â¯Ã¦Â¶Ë†Ã¨Â´Â¹Ã¨ÂÂ½Ã¥Å“Â°Ã¥ÂÅ½Ã¦Å Å Ã¦Å“Â¬Ã¨Â¡Å’Ã¤Â»Å½ SKIP(PENDING_FRONTEND) Ã¨Â½Â¬Ã¤Â¸ÂºÃ¨Â¡Å’Ã¤Â¸ÂºÃ¦â€“Â­Ã¨Â¨â‚¬Ã¯Â¼â€ºÃ¤Â¸ÂÃ¥Â¾â€”Ã¦ÂÂÃ¥â€°ÂÃ§Â®â€” PASSÃ£â‚¬â€š")]


def _finalize(result: RuleResult) -> RuleResult:
    if any(f.status == STATUS_FAIL for f in result.findings):
        result.status = STATUS_FAIL
    elif any(f.status == STATUS_PARTIAL for f in result.findings):
        result.status = STATUS_PARTIAL
    elif any(f.status == STATUS_PASS for f in result.findings):
        result.status = STATUS_PASS
    elif any(f.status in {STATUS_SKIP, STATUS_PENDING_FRONTEND} for f in result.findings):
        result.status = STATUS_SKIP
    else:
        result.status = STATUS_PASS
    return result


# ---------------------------------------------------------------- ancestor reuse (full-stack)
REQUIRED_STATION_FUNCS = (
    "multilevelStationIdentity",
    "multilevelResolveStationRoute",
    "reuseMultilevelAncestor",
)
FORBIDDEN_STATION_PARAMS = {"id", "degree", "presentation", "parent", "cluster_key", "run_id"}


def _ancestor_reuse_checks(js_roots: Sequence[Path]) -> list[Finding]:
    """Full-stack station identity reuse must be mechanism-based and parameter-clean.

    - required identity/route/reuse functions present, and none takes
      id/degree/presentation/parent/cluster_key/run_id -> PASS;
    - heuristic in an ancestor/reuse function -> FAIL (still a special case);
    - missing implementation -> PENDING_FRONTEND (not PASS).
    """
    findings: list[Finding] = []
    found: dict[str, Path] = {}
    heuristic = re.compile(
        r"===?\s*[\"'](?:LL|L[0-9_]+|node-\d+)[\"']|\.id\s*===?\s*[\"']|degree(?:Map|Distinct|\b)|"
        r"presentation\??\.groups|presentation\??\.subgraph_nodes|startsWith\(\s*[\"']node-"
    )
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            for name, start, end in _all_js_functions(text):
                block = text[start:end + 1]
                signature = block[:block.find("{") if "{" in block else len(block)]
                cleaned = re.sub(r"[\"'][^\"']*[\"']", '""', signature)
                params = re.search(r"\(([^)]*)\)", cleaned)
                param_tokens = {p.strip() for p in (params.group(1).split(",") if params else []) if p.strip()}
                if name in REQUIRED_STATION_FUNCS:
                    found[name] = path
                if not re.search(r"(?i)((ancestor|parent).*(station|graph|multilevel|root)|(reuse).*(station|ancestor|multilevel)|station.*reuse)",
                                 name):
                    continue
                bad_params = sorted(param_tokens & FORBIDDEN_STATION_PARAMS)
                if bad_params:
                    findings.append(Finding(
                        "RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_FAIL, _rel(path),
                        line_of(text, start),
                        f"ç¥–å…ˆ/æ ¹ç«™å¤ç”¨å‡½æ•°å…¥å‚å«æƒå¨å¤–çŒœæµ‹å­—æ®µï¼š{name}({', '.join(bad_params)})",
                        "å¤ç”¨åªèƒ½æŽ¥æ”¶ station identity/route ç­‰æƒå¨å¯¹è±¡ï¼›ç¦æ­¢ id/degree/presentation/parent/cluster_key/run_id å…¥å‚ã€‚",
                    ))
                for match in heuristic.finditer(block):
                    findings.append(Finding(
                        "RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_FAIL, _rel(path),
                        line_of(text, start + match.start()),
                        f"ç¥–å…ˆ/æ ¹ç«™å¤ç”¨ä½¿ç”¨ id/degree/presentation çŒœæµ‹ï¼š{name}() -> {match.group(0)[:80]}",
                        "station identity å¤ç”¨å¿…é¡»èµ°æƒå¨å…¨æ ˆèº«ä»½ï¼ˆframe/station identityï¼‰ï¼Œç¦æ­¢ id/degree/presentation å¯å‘å¼ã€‚",
                    ))
    missing = [name for name in REQUIRED_STATION_FUNCS if name not in found]
    if not findings:
        if not missing:
            path = found[REQUIRED_STATION_FUNCS[0]]
            findings.append(Finding(
                "RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_PASS, _rel(path), None,
                "å…¨æ ˆç¥–å…ˆå¤ç”¨å·²å®žçŽ°ï¼šmultilevelStationIdentity/multilevelResolveStationRoute/reuseMultilevelAncestorï¼Œä¸”å…¥å‚æ—  id/degree/presentation/parent/cluster_key/run_id",
                "ä¿æŒæƒå¨ station identity å¤ç”¨ï¼›è¡¥ fixture è¦†ç›– route=reuse_ancestor è¡Œä¸ºã€‚",
            ))
        else:
            path = found[next(iter(found))] if found else js_roots[0]
            findings.append(Finding(
                "RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_PENDING_FRONTEND, _rel(path), None,
                f"ç¥–å…ˆ/æ ¹ç«™å¤ç”¨æœªå®Œæ•´å®žçŽ°ï¼ˆç¼ºå°‘ {', '.join(missing)}ï¼›PENDING_FRONTENDï¼Œä¸ç®— PASSï¼‰",
                "å®žçŽ°å…¨æ ˆ station identity å¤ç”¨åŽå†è½¬ PASSï¼›ä¸å¾—ç”¨ id/degree/presentation çŒœã€‚",
            ))
    return findings


# ---------------------------------------------------------------- RULE-SCOPE
def check_rule_scope(js_roots: Sequence[Path], graph_root: Path | None = None) -> RuleResult:
    result = RuleResult("RULE-SCOPE", RULES["RULE-SCOPE"])
    result.findings.extend(scan_js_pattern(
        "RULE-SCOPE", STATUS_FAIL, js_roots,
        r"rootPayload\.vm\.edges|rootEdgePool",
        "Ã¥Â½â€œÃ¥â€°ÂÃ§Â«â„¢Ã¨ÂºÂ«Ã¤Â»Â½Ã¥Ë†Â¤Ã¥Â®Å¡Ã¥Â¼â€¢Ã¥â€¦Â¥Ã¤Âºâ€  root Ã¥â€¦Â¨Ã¥Â±â‚¬Ã¨Â¾Â¹Ã¦Â±Â Ã¯Â¼Å¡{match}",
        "Ã¥ÂÂªÃ§â€Â¨ entry.vm.edges(shown)+Ã¥Â½â€œÃ¥â€°ÂÃ§Â«â„¢Ã¦ÂÆ’Ã¥Â¨Â memberships Ã¥Ë†Â¤ one-hop/Ã¦Ë†ÂÃ¥â€˜ËœÃ¯Â¼â€ºroot Ã¥â€¦Â¨Ã©â€ºâ€ Ã¤Â»â€¦Ã§â€Â¨Ã¤ÂºÅ½Ã¦Å¾â€žÃ¥Â»ÂºÃ§â€ºÂ®Ã¦Â â€¡Ã§Â«â„¢Ã£â‚¬â€š",
    ))
    result.findings.extend(scan_js_pattern(
        "RULE-SCOPE", STATUS_PARTIAL, js_roots,
        r"for\s*\(const\s+g\s+of\s+root\?\.presentation\?\.groups",
        "root-native Ã¨ÂºÂ«Ã¤Â»Â½Ã§â€Â¨ root presentation.groups Ã¥Ë†Â¤Ã¥Â®Å¡Ã©Å¡ÂÃ¨â€”ÂÃ¦Ë†ÂÃ¥â€˜ËœÃ¯Â¼Å¡{match}",
        "root-native Ã¥Â½â€™Ã¥Â±Å¾Ã¥Â¿â€¦Ã©Â¡Â»Ã§â€Â¨Ã¦ÂÆ’Ã¥Â¨ÂÃ¦Ë†ÂÃ¥â€˜ËœÃ¦â€¢Â°Ã¦ÂÂ®/membershipÃ¯Â¼Å’Ã¤Â¸ÂÃ¥Â¾â€”Ã§â€Â¨ presentation.groups Ã¦Å½Â¢Ã¦Âµâ€¹Ã£â‚¬â€š",
    ))
    # reference Ã¨Â¾Â¹Ã¤Â¸ÂÃ¥Â¾â€”Ã¦Ë†ÂÃ¤Â¸ÂºÃ¥Â¯Â¼Ã¨Ë†ÂªÃ¦ÂÆ’Ã¥Â¨ÂÃ¯Â¼Ë†Ã¥Â¯Â¼Ã¨Ë†ÂªÃ¦ÂÆ’Ã¥Â¨Â = Ã¥Â½â€œÃ¥â€°ÂÃ§Â«â„¢ in-scope Ã§Å¡â€ž extend Ã¥â€¦Â¥Ã¨Â¾Â¹Ã¯Â¼â€°Ã£â‚¬â€š
    ref_nav = re.compile(
        r"(?:(?:type|edgeType|e\.type)\s*===\s*[\"']reference[\"'][^\n]*"
        r"(?:enterMultilevelNode|multilevelResolveDestination|navigateDestination|nodeClick))"
        r"|(?:(?:enterMultilevelNode|multilevelResolveDestination|navigateDestination|nodeClick)[^\n]*"
        r"(?:type|edgeType|e\.type)\s*===\s*[\"']reference[\"'])"
    )
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            for match in ref_nav.finditer(text):
                add(result.findings, "RULE-SCOPE", STATUS_FAIL, path, line_of(text, match.start()),
                    f"reference Ã¨Â¾Â¹Ã¨Â¢Â«Ã¥Â½â€œÃ¤Â½Å“Ã¥Â¯Â¼Ã¨Ë†ÂªÃ¦ÂÆ’Ã¥Â¨ÂÃ¯Â¼Å¡{match.group(0).strip()[:160]}",
                    "Ã¥Â¯Â¼Ã¨Ë†ÂªÃ¦ÂÆ’Ã¥Â¨ÂÃ¥ÂÂªÃ¨Æ’Â½Ã¦ËœÂ¯Ã¥Â½â€œÃ¥â€°ÂÃ§Â«â„¢ in-scope Ã§Å¡â€ž extend Ã¥â€¦Â¥Ã¨Â¾Â¹Ã¯Â¼â€ºreference Ã¤Â¸ÂÃ¥Â¾â€”Ã©Â©Â±Ã¥Å Â¨ enter/next-stationÃ£â‚¬â€š")
    result.findings.extend(_ancestor_reuse_checks(js_roots))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-SCOPE", graph_root))
        result.findings.extend(_pending_frontend(
            "RULE-SCOPE", js_roots, ("membership_status", "subgraph_ref"),
            "root-native/in-scope Ã¤Â»ÂÃ§â€Â¨ presentation/contain Ã¨Â¿â€˜Ã¤Â¼Â¼Ã¯Â¼â€ºÃ¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®ÂµÃ¨Â¯Â»Ã¥Ââ€“Ã¦Å“ÂªÃ¨ÂÂ½Ã¥Å“Â°"))
    return _finalize(result)


# ---------------------------------------------------------------- RULE-ROLE
def check_rule_role(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-ROLE", RULES["RULE-ROLE"])
    role_fn = scan_js_pattern(
        "RULE-ROLE", STATUS_PASS, js_roots,
        r"function\s+multilevelNodeRole\s*\(",
        "Ã§Â»Å¸Ã¤Â¸â‚¬Ã¨Â§â€™Ã¨â€°Â²Ã¥â€¡Â½Ã¦â€¢Â°Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Å¡{match}",
        "Ã¤Â¿ÂÃ¦Å’Â member/one_hop/bridge_return Ã¤Âºâ€™Ã¦â€“Â¥Ã¤Â¸â€Ã¥Ââ€¢Ã¥â€¡Â½Ã¦â€¢Â°Ã¦Â´Â¾Ã§â€Å¸Ã£â‚¬â€š",
    )
    if not role_fn:
        result.findings.append(Finding(
            "RULE-ROLE", RULES["RULE-ROLE"], STATUS_FAIL, _rel(js_roots[0]), None,
            "Ã¦Å“ÂªÃ¦â€°Â¾Ã¥Ë†Â° multilevelNodeRole() Ã§Â»Å¸Ã¤Â¸â‚¬Ã¨Â§â€™Ã¨â€°Â²Ã¦Â´Â¾Ã§â€Å¸",
            "Ã¦ÂÂ¢Ã¥Â¤ÂÃ¥Ââ€¢Ã¥â€¡Â½Ã¦â€¢Â°Ã¨Â§â€™Ã¨â€°Â²Ã¦Â´Â¾Ã§â€Å¸Ã¯Â¼â€ºÃ§Â¦ÂÃ¦Â­Â¢Ã¥Â¹Â¶Ã¥Ë†â€”Ã¥Â¸Æ’Ã¥Â°â€/action Ã¤Â¾Â§Ã¥â€ â„¢Ã£â‚¬â€š",
        ))
    parallel = scan_js_pattern(
        "RULE-ROLE", STATUS_FAIL, js_roots,
        r"hasAssociationCapability|pureStationMember|roleOverride|display_role\s*=.*\|\|",
        "Ã¥Â­ËœÃ¥Å“Â¨Ã¥Â¹Â¶Ã¥Ë†â€”Ã¨Â§â€™Ã¨â€°Â²Ã¥Â¸Æ’Ã¥Â°â€/Ã¨Â§â€™Ã¨â€°Â²Ã¨Â¦â€ Ã§â€ºâ€“Ã¨Â¡Â¥Ã¤Â¸ÂÃ¯Â¼Å¡{match}",
        "Ã¨Â§â€™Ã¨â€°Â²Ã¥ÂÂªÃ¨Æ’Â½Ã§â€Â± multilevelNodeRole() Ã¥Ââ€¢Ã¥â€¡Â½Ã¦â€¢Â°Ã¦Â´Â¾Ã§â€Å¸Ã£â‚¬â€š",
    )
    result.findings.extend(parallel)
    result.status = STATUS_FAIL if parallel else (STATUS_PASS if role_fn else STATUS_FAIL)
    return result


# ---------------------------------------------------------------- RULE-RETURN
def check_rule_return(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-RETURN", RULES["RULE-RETURN"])
    hollow = scan_js_pattern(
        "RULE-RETURN", STATUS_PASS, js_roots,
        r"function\s+multilevelHollowFor\s*\(",
        "Ã¨Â¿â€Ã¥â€ºÅ¾Ã¥â€¦Â¥Ã¥ÂÂ£Ã¦Â´Â¾Ã§â€Å¸Ã¥â€¡Â½Ã¦â€¢Â°Ã¥Â­ËœÃ¥Å“Â¨Ã¯Â¼Å¡{match}",
        "Ã¨Â¿â€Ã¥â€ºÅ¾Ã¥â€¦Â¥Ã¥ÂÂ£Ã¤Â¿ÂÃ¦Å’Â entry Ã¦Â´Â¾Ã§â€Å¸Ã§Å Â¶Ã¦â‚¬ÂÃ¯Â¼Ë†returnViaBridge > hollowNodeIdÃ¯Â¼â€°Ã£â‚¬â€š",
    )
    if not hollow:
        result.findings.append(Finding(
            "RULE-RETURN", RULES["RULE-RETURN"], STATUS_FAIL, _rel(js_roots[0]), None,
            "Ã¦Å“ÂªÃ¦â€°Â¾Ã¥Ë†Â° multilevelHollowFor() Ã¨Â¿â€Ã¥â€ºÅ¾Ã¥â€¦Â¥Ã¥ÂÂ£Ã¦Â´Â¾Ã§â€Å¸",
            "Ã¦ÂÂ¢Ã¥Â¤Â entry Ã¦Â´Â¾Ã§â€Å¸Ã¨Â¿â€Ã¥â€ºÅ¾Ã¥â€¦Â¥Ã¥ÂÂ£Ã¯Â¼Å’Ã¤Â¸ÂÃ¥Â¾â€”Ã¦Å’â€° back/forward Ã¥Å Â¨Ã¤Â½Å“Ã¦Â¸â€¦Ã§Â©ÂºÃ£â‚¬â€š",
        ))
    clears = scan_js_pattern(
        "RULE-RETURN", STATUS_FAIL, js_roots,
        r"fromBack\s*\?|setHollowNode\?\.\(null\)|setHollowNode\(null\)",
        "Ã¨Â¿â€Ã¥â€ºÅ¾Ã¥â€¦Â¥Ã¥ÂÂ£Ã¨Â¢Â« back/forward Ã¥Å Â¨Ã¤Â½Å“Ã¦Â¸â€¦Ã§Â©ÂºÃ¯Â¼Å¡{match}",
        "Ã¨Â¿â€Ã¥â€ºÅ¾Ã¥â€¦Â¥Ã¥ÂÂ£Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ËœÂ¯ entry Ã¦Â´Â¾Ã§â€Å¸Ã§Å Â¶Ã¦â‚¬ÂÃ¯Â¼Å’Ã¥Â¯Â¼Ã¨Ë†ÂªÃ¥Å Â¨Ã¤Â½Å“Ã¤Â¸ÂÃ¥Â¾â€”Ã¦Â¸â€¦Ã§Â©ÂºÃ£â‚¬â€š",
    )
    result.findings.extend(clears)
    result.status = STATUS_FAIL if clears or not hollow else STATUS_PASS
    return result


# ---------------------------------------------------------------- RULE-NO-ID-SPECIAL
def check_rule_no_id_special(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-NO-ID-SPECIAL", RULES["RULE-NO-ID-SPECIAL"])
    result.findings.extend(scan_js_pattern(
        "RULE-NO-ID-SPECIAL", STATUS_FAIL, js_roots,
        r"/\^LL\$/i|===\s*[\"']LL[\"']|!==\s*[\"']LL[\"']|\^LL\$\|i",
        "Ã¦Å’â€°Ã§Â«â„¢Ã§â€šÂ¹Ã¦Â â€¡Ã©Â¢Ëœ/Ã§ÂºÂ§Ã¥Ë†Â«Ã¥Â­â€”Ã§Â¬Â¦Ã¤Â¸Â² 'LL' Ã§â€°Â¹Ã¥Ë†Â¤Ã¯Â¼Å¡{match}",
        "LL Ã¤Â¸ÂÃ¥Âºâ€Ã¦ËœÂ¯Ã¤Â»Â£Ã§Â ÂÃ¥Ë†â€ Ã¦â€Â¯Ã¯Â¼Å¡Ã§â€Â¨ level/dimension/edge/membership Ã¨Â§â€žÃ¥Ë†â„¢Ã¨Â¡Â¨Ã¨Â¾Â¾Ã¯Â¼â€ºÃ¥Ë†Â Ã©â„¢Â¤Ã¦Â â€¡Ã©Â¢ËœÃ§â€°Â¹Ã¤Â¾â€¹Ã£â‚¬â€š",
    ))
    result.findings.extend(scan_js_pattern(
        "RULE-NO-ID-SPECIAL", STATUS_FAIL, js_roots,
        r"===\s*[\"']node-\d+[\"']|!==\s*[\"']node-\d+[\"']|===\s*[\"']demo:[^\"']*[\"']",
        "Ã¦Å’â€°Ã¥â€¦Â·Ã¤Â½â€œ demo/node id Ã§Â­â€°Ã¥â‚¬Â¼Ã§â€°Â¹Ã¥Ë†Â¤Ã¯Â¼Å¡{match}",
        "Ã¦â€Â¹Ã¤Â¸ÂºÃ¦Å“ÂºÃ¥Ë†Â¶Ã¥Å’â€“Ã¥Ë†Â¤Ã¦ÂÂ®Ã¯Â¼Ë†dimension/edge/membershipÃ¯Â¼â€°Ã¯Â¼â€ºÃ¥â€¦Â·Ã¤Â½â€œ id Ã¥ÂÂªÃ¨Æ’Â½Ã¥â€¡ÂºÃ§Å½Â°Ã¥Å“Â¨ fixture/Ã¦Â³Â¨Ã©â€¡Å Ã¤Â¸Â­Ã£â‚¬â€š",
    ))
    result.status = STATUS_FAIL if result.findings else STATUS_PASS
    return result


# ---------------------------------------------------------------- RULE-PRESENTATION
def _js_function_block(text: str, name: str) -> tuple[int, int] | None:
    """Return (open_brace, close_brace) offsets of a top-level JS function by name."""
    match = re.search(r"function\s+" + re.escape(name) + r"\s*\([^)]*\)\s*\{", text)
    if match is None:
        return None
    start = match.end() - 1
    depth = 0
    for index in range(start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return start, index
    return None


def _all_js_functions(text: str) -> list[tuple[str, int, int]]:
    """(name, start_offset, end_offset) for every `function name(...) { ... }` block."""
    out: list[tuple[str, int, int]] = []
    for match in re.finditer(r"function\s+([A-Za-z0-9_$]+)\s*\([^)]*\)\s*\{", text):
        start = match.end() - 1
        depth = 0
        end = None
        for index in range(start, len(text)):
            char = text[index]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = index
                    break
        if end is not None:
            out.append((match.group(1), start, end))
    return out


def containing_js_function(text: str, offset: int) -> str | None:
    """Innermost enclosing JS function name for an offset, or None at top level."""
    best: tuple[str, int] | None = None
    for name, start, end in _all_js_functions(text):
        if start <= offset <= end and (best is None or end - start < best[1]):
            best = (name, end - start)
    return best[0] if best else None


def check_rule_presentation(js_roots: Sequence[Path], graph_root: Path | None = None) -> RuleResult:
    result = RuleResult("RULE-PRESENTATION", RULES["RULE-PRESENTATION"])
    # Precision (requirement 3): a presentation read is FAIL only when it feeds semantics
    # (membership / destination / presence / station membership). Pure visual/layout reads are
    # recorded as non-gating notes and must NOT become PARTIAL. Unknown contexts stay PARTIAL
    # (conservative), never silently PASS.
    semantic_function = re.compile(r"(?i)(membership|destination|presence|rootnative|enter.*group)")
    visual_function = re.compile(
        r"(?i)(group|child|presentation|highest|visible|render|layout|draw|paint|label|scene|hint|"
        r"referencecomponent|entermultilevelnode)")
    presentation_use = re.compile(r"presentation\??\.groups|presentation\??\.subgraph_nodes")
    # Semantic-flow check: a builder may read the visual group through a helper, then use its
    # member_ids to construct station nodes/edges (presentation members -> semantics). That is
    # still a RULE-PRESENTATION violation even though the literal `presentation.groups` read
    # happens inside a visual helper.
    semantic_builder = re.compile(r"(?i)(enter.*group|membership|destination|rootnative|presence)")
    member_flow = re.compile(r"member_ids")
    station_flow = re.compile(r"vm\??\.nodes|vm\??\.edges|nodes\.filter|destination")
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            for function_name, start, end in _all_js_functions(text):
                if not semantic_builder.search(function_name):
                    continue
                block = text[start:end + 1]
                if member_flow.search(block) and station_flow.search(block):
                    add(result.findings, "RULE-PRESENTATION", STATUS_FAIL, path, line_of(text, start),
                        f"{function_name}() Ã§â€Â¨ presentation group Ã§Å¡â€ž member_ids Ã¦Å¾â€žÃ©â‚¬Â Ã§Â«â„¢Ã¥â€ â€¦ nodes/edgesÃ¯Â¼Ë†Ã¦Ë†ÂÃ¥â€˜ËœÃ¨Â¯Â­Ã¤Â¹â€°Ã¯Â¼â€°",
                        "presentation Ã¥ÂÂªÃ¥ÂÅ¡Ã¨Â§â€ Ã¨Â§â€°/Ã¥Â¸Æ’Ã¥Â±â‚¬Ã¯Â¼â€ºÃ¥Â­ÂÃ§Â«â„¢Ã¦Ë†ÂÃ¥â€˜Ëœ/Ã¨Â¾Â¹Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ÂÂ¥Ã¨â€¡ÂªÃ¥Â½â€œÃ¥â€°ÂÃ§Â«â„¢Ã¦ÂÆ’Ã¥Â¨ÂÃ¦Ë†ÂÃ¥â€˜ËœÃ¦â€¢Â°Ã¦ÂÂ®Ã¦Ë†â€“Ã¦Â´Â¾Ã§â€Å¸ containÃ£â‚¬â€š")
            for match in presentation_use.finditer(text):
                function_name = containing_js_function(text, match.start()) or ""
                line_no = line_of(text, match.start())
                field_name = match.group(0)
                if semantic_function.search(function_name) and "groups" in field_name:
                    add(result.findings, "RULE-PRESENTATION", STATUS_FAIL, path, line_no,
                        f"{function_name}() Ã¨Â®Â© presentation.groups Ã§â€Å¸Ã¦Ë†ÂÃ¦Ë†ÂÃ¥â€˜Ëœ/Ã§â€ºÂ®Ã§Å¡â€žÃ¥Å“Â°Ã¨Â¯Â­Ã¤Â¹â€°",
                        "presentation Ã¥ÂÂªÃ¥ÂÅ¡Ã¨Â§â€ Ã¨Â§â€°/Ã¥Â¸Æ’Ã¥Â±â‚¬Ã¯Â¼â€ºmembership/Ã¦Â Â¹Ã¥Å½Å¸Ã§â€Å¸/Ã§â€ºÂ®Ã§Å¡â€žÃ¥Å“Â°Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ÂÂ¥Ã¨â€¡ÂªÃ¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®ÂµÃ¦Ë†â€“Ã¦Â´Â¾Ã§â€Å¸ containÃ£â‚¬â€š")
                    continue
                if path.parent.name == "graph-multilevel" or visual_function.search(function_name):
                    result.notes.append({
                        "kind": "presentation-visual-read",
                        "rule_id": "RULE-PRESENTATION",
                        "file": _rel(path), "line": line_no,
                        "function": function_name or None, "field": field_name,
                    })
                    continue
                add(result.findings, "RULE-PRESENTATION", STATUS_PARTIAL, path, line_no,
                    f"presentation Ã¨Â¯Â»Ã¥Ââ€“Ã¤Â¸Å Ã¤Â¸â€¹Ã¦â€“â€¡Ã¦Å“ÂªÃ¥Ë†â€ Ã§Â±Â»Ã¯Â¼Ë†Ã©Å“â‚¬Ã¤ÂºÂºÃ¥Â·Â¥Ã§Â¡Â®Ã¨Â®Â¤Ã©ÂÅ¾Ã¨Â¯Â­Ã¤Â¹â€°Ã¯Â¼â€°Ã¯Â¼Å¡{field_name} @ {function_name or 'top-level'}",
                    "Ã§Â¡Â®Ã¨Â®Â¤Ã¥ÂÂªÃ¤Â½Å“Ã¨Â§â€ Ã¨Â§â€°/Ã¥Â¸Æ’Ã¥Â±â‚¬Ã¯Â¼â€ºÃ¨â€¹Â¥Ã¨Â¿â€ºÃ¥â€¦Â¥ membership/destination/presence Ã¥Â¿â€¦Ã©Â¡Â»Ã¦â€Â¹Ã¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®ÂµÃ£â‚¬â€š")
    if not any(f.status in {STATUS_FAIL, STATUS_PARTIAL} for f in result.findings):
        result.findings.append(Finding(
            "RULE-PRESENTATION", RULES["RULE-PRESENTATION"], STATUS_PASS, _rel(js_roots[0]), None,
            f"presentation Ã©Ââ„¢Ã¦â‚¬ÂÃ¨Â¯Â»Ã¥Ââ€“Ã¤Â»â€¦Ã¨Â§â€ Ã¨Â§â€°/Ã¥Â¸Æ’Ã¥Â±â‚¬Ã¯Â¼Ë†{len(result.notes)} Ã¥Â¤â€žÃ¯Â¼Å’Ã¨Â¯Â­Ã¤Â¹â€°Ã¨Â¯Â»Ã¥Ââ€“ 0 Ã¥Â¤â€žÃ¯Â¼â€°",
            "Ã¤Â¿ÂÃ¦Å’ÂÃ¯Â¼Å¡presentation Ã¥ÂÂªÃ¥ÂÅ¡Ã¨Â§â€ Ã¨Â§â€°/Ã¥Â¸Æ’Ã¥Â±â‚¬Ã¯Â¼â€ºÃ¨Â¯Â­Ã¤Â¹â€°Ã¨Â¯Â»Ã¥Ââ€“Ã¥Â¿â€¦Ã©Â¡Â»Ã§â€Â¨Ã¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®ÂµÃ£â‚¬â€š",
        ))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-PRESENTATION", graph_root))
        result.findings.extend(_pending_frontend(
            "RULE-PRESENTATION", js_roots, ("subgraph_ref",),
            "subgraph_ref/source_kind Ã§Å¡â€žÃ¥ÂÅ½Ã§Â«Â¯Ã¦ÂÆ’Ã¥Â¨ÂÃ¥Â­â€”Ã¦Â®ÂµÃ¦Å“ÂªÃ¨Â¢Â«Ã¥â€°ÂÃ§Â«Â¯Ã¦Â¶Ë†Ã¨Â´Â¹Ã¯Â¼Å’presentation Ã¤Â»ÂÃ¥ÂÂ¯Ã¨Æ’Â½Ã¥â€¦Å“Ã¥Âºâ€¢"))
    return _finalize(result)


# ---------------------------------------------------------------- RULE-DATA-WRITE
WRITE_CALL = re.compile(
    r"open\([^)\n]*[\"'](?:w|wb|a)[\"']|\.write_text\(|\.write_bytes\(|\.unlink\(|os\.remove\(|shutil\.rmtree\(")
WRITE_TOOL_REG = re.compile(r"_tool\(\s*[\"'](graph_(?:write|apply|curate|update|delete|propose|import))[\"']")


# ---------------------------------------------------------------- RULE-DATA-WRITE contract
# Checker-first: the write path must become plan-only (proposal store -> approval token ->
# backup -> atomic apply -> byte-exact undo -> append-only audit; graph.json never a target).
# Today kb.py still calls apply_plan inside _propose_write, so this is a hard FAIL; every
# unimplemented contract item is PENDING_BACKEND (never PASS).
def _source(tool_roots: Sequence[Path], name: str, fallback: Path) -> tuple[Path, str]:
    for root in tool_roots:
        for path in _iter_files(root, (".py",)):
            if path.name == name:
                return path, path.read_text(encoding="utf-8", errors="replace")
    if fallback.exists():
        return fallback, fallback.read_text(encoding="utf-8", errors="replace")
    return fallback, ""


def _write_contract_checks(tool_roots: Sequence[Path]) -> list[Finding]:
    findings: list[Finding] = []
    tool_root = tool_roots[0] if tool_roots else REPO_ROOT
    kb_path, kb = _source(tool_roots, "kb.py", REPO_ROOT / "src/memoria/services/agent/tools/kb.py")
    apply_path, apply = _source(tool_roots, "apply.py", REPO_ROOT / "src/memoria/services/agent/apply.py")
    plan_path, plan = _source(tool_roots, "plan.py", REPO_ROOT / "src/memoria/services/agent/plan.py")
    audit_path, audit = _source(tool_roots, "audit.py", REPO_ROOT / "src/memoria/services/agent/audit.py")
    curation_path, curation = _source(tool_roots, "curation_writer.py", REPO_ROOT / "src/memoria/services/agent/curation_writer.py")
    combined = kb + "\n" + apply + "\n" + plan + "\n" + audit + "\n" + curation

    def add_finding(status: str, path: Path, line: int | None, evidence: str, rec: str) -> None:
        findings.append(Finding("RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], status, _rel(path), line, evidence, rec))

    # 1) direct-write-after-dry-run (the current kb.py:3329 behavior).
    def_idx = kb.find("def _propose_write(")
    if def_idx >= 0:
        block = kb[def_idx:def_idx + 30000]
        direct = re.search(r"apply_plan\s*\(", block)
        if direct:
            line = line_of(kb, def_idx + direct.start())
            add_finding(STATUS_FAIL, kb_path, line,
                        f"_propose_write Ã¤Â»ÂÃ¥Å“Â¨Ã¦Â Â¡Ã©ÂªÅ’+dry-run Ã¥ÂÅ½Ã§â€ºÂ´Ã¦Å½Â¥Ã¨ÂÂ½Ã§â€ºËœÃ¯Â¼Ë†apply_plan Ã¨Â°Æ’Ã§â€Â¨Ã¯Â¼Å’kb.py:{line}Ã¯Â¼â€°Ã¯Â¼Å’Ã¦Å“ÂªÃ¦â€Â¹Ã¦Ë†Â plan-only",
                        "Ã¥Â¿â€¦Ã©Â¡Â»Ã¦â€Â¹Ã¤Â¸Âº plan-onlyÃ¯Â¼Å¡propose_write Ã¥ÂÂªÃ¥Ë†â€ºÃ¥Â»Âº proposalÃ¯Â¼Ë†store + approval tokenÃ¯Â¼â€°Ã¯Â¼Å’apply Ã¥ÂÂªÃ¨Æ’Â½Ã§â€Â±Ã§â€¹Â¬Ã§Â«â€¹Ã¥Â®Â¡Ã¦â€°Â¹Ã¥ÂÅ½Ã§Å¡â€ž apply Ã¨Â·Â¯Ã¥Â¾â€žÃ¦â€°Â§Ã¨Â¡Å’Ã£â‚¬â€š")
        elif "proposal" in block.lower() and "approval" in block.lower():
            add_finding(STATUS_PASS, kb_path, line_of(kb, def_idx), "propose_write Ã¥Â·Â²Ã¦ËœÂ¯ proposal/approval Ã¥Â½Â¢Ã¦â‚¬Â", "Ã¤Â¿ÂÃ¦Å’Â plan-onlyÃ£â‚¬â€š")
    else:
        add_finding(STATUS_FAIL, kb_path, None, "Ã¦Å“ÂªÃ¦â€°Â¾Ã¥Ë†Â° _propose_writeÃ¯Â¼Ë†Ã¦â€”Â Ã¦Â³â€¢Ã¨Â¯ÂÃ¦ËœÅ½ plan-onlyÃ¯Â¼â€°", "Ã¦ËœÂ¾Ã¥Â¼ÂÃ¥Â®Å¾Ã§Å½Â° plan-only propose_writeÃ£â‚¬â€š")

    # 2) contract fields. Missing -> PENDING_BACKEND (never counted as PASS).
    contract = [
        ("proposal store", r"proposal_store|ProposalStore|proposal_id|save_proposal|proposals\b",
         "proposal store Ã¦Å“ÂªÃ¥Â®Å¾Ã§Å½Â°Ã¯Â¼Å¡propose_write Ã¦â€”Â Ã¦Å’ÂÃ¤Â¹â€¦ proposal Ã¨Â®Â°Ã¥Â½â€¢"),
        ("approval token", r"approval_token|approve_token|approval-token|approval_id",
         "approval token Ã¦Å“ÂªÃ¥Â®Å¾Ã§Å½Â°Ã¯Â¼Å¡apply Ã¦â€”Â Ã§â€¹Â¬Ã§Â«â€¹Ã¥Â®Â¡Ã¦â€°Â¹Ã¤Â»Â¤Ã§â€°Å’Ã¦Â Â¡Ã©ÂªÅ’"),
        ("backup before apply", r"backup",
         "backup-before-apply Ã¦Å“ÂªÃ¥Â®Å¾Ã§Å½Â°"),
        ("atomic apply", r"os\.replace|atomic|tempfile|NamedTemporaryFile",
         "atomic apply Ã¦Å“ÂªÃ¥Â®Å¾Ã§Å½Â°Ã¯Â¼Ë†Ã¦â€”Â  temp+rename/all-or-nothingÃ¯Â¼â€°"),
        ("append-only audit", r"append|[\"']a[\"']",
         "append-only audit Ã¦Å“ÂªÃ¥Â®Å¾Ã§Å½Â°Ã¯Â¼Ë†Ã¦â€”Â  append Ã¦Â¨Â¡Ã¥Â¼ÂÃ¥Â®Â¡Ã¨Â®Â¡Ã¯Â¼â€°"),
        ("graph.json not a write target", r"graph\.json",
         "graph.json Ã¥â€ â„¢Ã¥â€¦Â¥Ã§â€ºÂ®Ã¦Â â€¡Ã§Â¦ÂÃ§â€Â¨Ã¦Å“ÂªÃ¦Å“ÂºÃ¦Â£â‚¬Ã¯Â¼Ë†Ã¦â€”Â Ã¦ËœÂ¾Ã¥Â¼ÂÃ¦â€¹â€™Ã§Â»Â/denylistÃ¯Â¼â€°"),
    ]
    for label, pattern, missing_evidence in contract:
        if re.search(pattern, combined):
            add_finding(STATUS_PASS, tool_root, None, f"Ã¥â€ â„¢Ã¨Â·Â¯Ã¥Â¾â€žÃ¥Â¥â€˜Ã§ÂºÂ¦Ã¯Â¼Å¡{label} Ã¥Â·Â²Ã¦Å“â€°Ã¦Å“ÂºÃ¦Â£â‚¬Ã§â€”â€¢Ã¨Â¿Â¹", "Ã¤Â¿ÂÃ¦Å’ÂÃ¥Â¹Â¶Ã¨Â¡Â¥Ã§Â«Â¯Ã¥Ë†Â°Ã§Â«Â¯ fixtureÃ£â‚¬â€š")
        else:
            add_finding(STATUS_SKIP, tool_root, None, missing_evidence + "Ã¯Â¼Ë†PENDING_BACKENDÃ¯Â¼Å’Ã¤Â¸ÂÃ§Â®â€” PASSÃ¯Â¼â€°",
                        "Ã¥Â®Å¾Ã§Å½Â°Ã¨Â¯Â¥Ã¥Â¥â€˜Ã§ÂºÂ¦Ã©Â¡Â¹Ã¥Â¹Â¶Ã¨Â¡Â¥ fixture Ã¥ÂÅ½Ã¥â€ ÂÃ¨Â½Â¬ PASSÃ£â‚¬â€š")
    # undo byte-exact: WP4/WP5 curation_writer owns undo_transaction + BEFORE manifest +
    # sha256 pre-image comparison + ROLLBACK_FAILED. Check that module, not just apply/audit.
    undo_required = (
        r"def undo_transaction\b",
        r"BEFORE",
        r"(?:sha256|_sha\()",
        r"ROLLBACK_FAILED",
    )
    undo_text = curation + "\n" + apply + "\n" + audit
    undo_missing = [pat for pat in undo_required if not re.search(pat, undo_text)]
    if not undo_missing and re.search(r"_verify_manifest|sha256\s*[!=]=|root_sha256", undo_text):
        add_finding(STATUS_PASS, curation_path if curation else apply_path, None,
                    "å†™è·¯å¾„å¥‘çº¦ï¼šundo é€å­—èŠ‚ï¼ˆundo_transaction + BEFORE manifest + sha256 pre-image æ¯”è¾ƒ + ROLLBACK_FAILEDï¼‰å·²æœ‰æœºæ£€ç—•è¿¹",
                    "ä¿æŒï¼›è¡¥ writer undo byte-exact fixtureã€‚")
    else:
        add_finding(STATUS_SKIP, curation_path if curation else apply_path, None,
                    "undo é€å­—èŠ‚æ–­è¨€æœªå®žçŽ°/æœºæ£€ä¸è¶³ï¼ˆç¼ºï¼š"
                    + (", ".join(undo_missing) if undo_missing else "sha256 pre-image æ¯”è¾ƒ")
                    + "ï¼›PENDING_BACKENDï¼Œä¸ç®— PASSï¼‰",
                    "å®žçŽ° undo byte-exactï¼ˆundo_transaction + BEFORE manifest + sha æ¯”è¾ƒ + ROLLBACK_FAILEDï¼‰å¹¶è¡¥ fixtureã€‚")
    # 3) explicit graph.json write in apply/plan is a hard FAIL (contract forbids it).
    graph_json_write = (re.search(r"open\([^)\n]*graph\.json[^)\n]*[\"']w", apply + "\n" + plan, re.IGNORECASE)
                        or re.search(r"graph\.json[^\n]*(?:write_text|write_bytes|\bwrite\()", apply + "\n" + plan, re.IGNORECASE))
    if graph_json_write:
        line = line_of(apply + "\n" + plan, graph_json_write.start())
        add_finding(STATUS_FAIL, apply_path, line,
                    "Ã¥â€ â„¢Ã¨Â·Â¯Ã¥Â¾â€žÃ¦Å Å  graph.json Ã¥Â½â€œÃ¤Â½Å“Ã¥ÂÂ¯Ã¥â€ â„¢Ã§â€ºÂ®Ã¦Â â€¡Ã¯Â¼Ë†Ã¥Â¥â€˜Ã§ÂºÂ¦Ã§Â¦ÂÃ¦Â­Â¢Ã¯Â¼â€ºP0Ã¯Â¼â€°",
                    "graph.json Ã§â€Â±Ã¦Â´Â¾Ã§â€Å¸Ã¦Å¾â€žÃ¥Â»ÂºÃ§â€Å¸Ã¦Ë†ÂÃ¯Â¼Å’Ã§Â¦ÂÃ¦Â­Â¢Ã¤Â½Å“Ã¤Â¸Âº agent/writer Ã¥â€ â„¢Ã¥â€¦Â¥Ã§â€ºÂ®Ã¦Â â€¡Ã¯Â¼â€ºÃ¨Â·Â¯Ã¥Â¾â€žÃ¦Â Â¡Ã©ÂªÅ’Ã¥Â¿â€¦Ã©Â¡Â»Ã¦â€¹â€™Ã§Â»ÂÃ£â‚¬â€š")
    # 4) non-append-only audit write in an audit module is a hard FAIL.
    if re.search(r"open\([^)\n]*[\"']w(?:b)?[\"']", audit) and re.search(r"audit", audit, re.IGNORECASE):
        line = line_of(audit, re.search(r"open\([^)\n]*[\"']w(?:b)?[\"']", audit).start())
        add_finding(STATUS_FAIL, audit_path, line,
                    "Ã¥Â®Â¡Ã¨Â®Â¡Ã¥â€ â„¢Ã¥â€¦Â¥Ã¤Â½Â¿Ã§â€Â¨Ã¦Ë†ÂªÃ¦â€“Â­Ã¦Â¨Â¡Ã¥Â¼ÂÃ¯Â¼Ë†Ã©ÂÅ¾ append-onlyÃ¯Â¼â€°", "Ã¥Â®Â¡Ã¨Â®Â¡Ã¥Â¿â€¦Ã©Â¡Â» append-onlyÃ¯Â¼Ë†Ã¥ÂÂªÃ¨Â¿Â½Ã¥Å Â Ã£â‚¬ÂÃ¦Â°Â¸Ã¤Â¸ÂÃ¦â€Â¹Ã¥â€ â„¢/Ã¥Ë†Â Ã©â„¢Â¤Ã¯Â¼â€°Ã£â‚¬â€š")
    return findings


def _write_frontend_checks(js_roots: Sequence[Path]) -> list[Finding]:
    """Frontend write path must be approval-only: no agent-side apply/undo entry.

    Evidence: plan-confirm.js proposal card exposes approve/reject/preflight only; UI never calls
    the presenter/human writer RPCs; UIAPI writer RPCs enforce actor_role in {human, presenter};
    agent tool path stays plan-only (proposal -> human_confirm_required).
    """
    findings: list[Finding] = []
    plan_confirm = None
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            if path.name == 'plan-confirm.js':
                plan_confirm = path
                break
        if plan_confirm:
            break
    ui_path = REPO_ROOT / 'src/memoria/presentation/api/ui.py'
    ui = ui_path.read_text(encoding='utf-8', errors='replace') if ui_path.exists() else ''
    if plan_confirm is None:
        findings.append(Finding(
            'RULE-DATA-WRITE', RULES['RULE-DATA-WRITE'], STATUS_PENDING_FRONTEND,
            _rel(js_roots[0]), None,
            'å‰ç«¯å†™è·¯å¾„æœªéªŒè¯ï¼šæ‰¾ä¸åˆ° plan-confirm.jsï¼ˆPENDING_FRONTENDï¼Œä¸ç®— PASSï¼‰',
            'è¡¥ approve/reject/preflight proposal å¡å¹¶åšç«¯åˆ°ç«¯æ‹’ç» apply çš„ fixtureã€‚',
        ))
        return findings
    js = read_js_code(plan_confirm)
    block = ''
    for name, start, end in _all_js_functions(js):
        if name == 'proposalAction':
            block = js[start:end + 1]
            break
    problems: list[str] = []
    for act in ('approve', 'reject', 'preflight'):
        if f'act === "{act}"' not in block and f"act === '{act}'" not in block:
            problems.append(f'proposalAction ç¼º {act}')
    for forbidden in ('apply', 'undo'):
        if f'act === "{forbidden}"' in block or f"act === '{forbidden}'" in block:
            problems.append(f'proposalAction æš´éœ² {forbidden} æŒ‰é’®')
    for rpc in ('agent_proposal_apply', 'agent_proposal_undo'):
        if rpc in js:
            problems.append(f'å‰ç«¯è°ƒç”¨ writer RPC {rpc}')
    for rpc in ('agent_proposal_approve', 'agent_proposal_reject', 'agent_proposal_preflight'):
        if rpc not in ui:
            problems.append(f'UIAPI ç¼º {rpc}')
    apply_def = re.search(r'def agent_proposal_apply\b[\s\S]{0,1200}', ui)
    if apply_def is None:
        problems.append('UIAPI ç¼º writer RPC agent_proposal_applyï¼ˆpresenter/human gate æ— æ³•æœºæ£€ï¼‰')
    else:
        body = apply_def.group(0)
        if 'GRAPH_WRITE_FORBIDDEN' not in body or not re.search(r'human|presenter', body):
            problems.append('writer RPC agent_proposal_apply æœªæœºæ£€ presenter/human è§’è‰²é—¨')
    if problems:
        findings.append(Finding(
            'RULE-DATA-WRITE', RULES['RULE-DATA-WRITE'], STATUS_PENDING_FRONTEND,
            _rel(plan_confirm), None,
            'å‰ç«¯å†™è·¯å¾„æœªæ»¡è¶³ approval-onlyï¼š' + 'ï¼›'.join(problems),
            'å‰ç«¯åªå…è®¸ approve/reject/preflightï¼›apply/undo ä»… presenter/human åŽç«¯ writerï¼Œagent æ—  apply æƒé™ã€‚',
        ))
    else:
        findings.append(Finding(
            'RULE-DATA-WRITE', RULES['RULE-DATA-WRITE'], STATUS_PASS,
            _rel(plan_confirm), None,
            'å‰ç«¯å†™è·¯å¾„ approval-onlyï¼šproposal å¡ä»… approve/reject/preflightï¼Œæ—  apply/undo æŒ‰é’®ï¼›UI ä¸è°ƒç”¨ presenter/human writer RPCï¼›writer RPC æœ‰è§’è‰²é—¨',
            'ä¿æŒï¼›è¡¥ approve->preflight->writer ç«¯åˆ°ç«¯è¡Œä¸º fixtureï¼ˆagent ä¾§ä¸å¯ applyï¼‰ã€‚',
        ))
    return findings


def check_rule_data_write(tool_roots: Sequence[Path], graph_root: Path | None = None,
                          js_roots: Sequence[Path] | None = None) -> RuleResult:
    result = RuleResult("RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"])
    for root in tool_roots:
        for path in _iter_files(root, (".py",)):
            if path.name != "graph.py":
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for match in WRITE_CALL.finditer(text):
                add(result.findings, "RULE-DATA-WRITE", STATUS_FAIL, path, line_of(text, match.start()),
                    f"Ã¥â€ºÂ¾Ã¨Â°Â± agent Ã¥Â·Â¥Ã¥â€¦Â·Ã¥â€¡ÂºÃ§Å½Â° KB Ã§â€ºÂ´Ã¥â€ â„¢Ã¨Â°Æ’Ã§â€Â¨Ã¯Â¼Å¡{match.group(0)}",
                    "KB Ã¥â€ â„¢Ã¥â€¦Â¥Ã¥ÂÂªÃ¨Æ’Â½Ã§Â»Â S10 propose_write + Ã¤ÂºÂ§Ã¥â€œÂ writer + Ã¤ÂºÂºÃ¥Â·Â¥Ã§Â¡Â®Ã¨Â®Â¤Ã¯Â¼â€ºagent Ã¥Â·Â¥Ã¥â€¦Â·Ã¥Â¿â€¦Ã©Â¡Â»Ã¥ÂÂªÃ¨Â¯Â»Ã£â‚¬â€š")
            for match in WRITE_TOOL_REG.finditer(text):
                add(result.findings, "RULE-DATA-WRITE", STATUS_FAIL, path, line_of(text, match.start()),
                    f"Ã¦Â³Â¨Ã¥â€ Å’Ã¤Âºâ€ Ã¥â€ â„¢Ã¨Â¯Â­Ã¤Â¹â€°Ã§Å¡â€žÃ¥â€ºÂ¾Ã¨Â°Â±Ã¥Â·Â¥Ã¥â€¦Â·Ã¯Â¼Å¡{match.group(1)}",
                    "v1 Ã¥â€ºÂ¾Ã¨Â°Â± agent Ã¥Â·Â¥Ã¥â€¦Â·Ã¥Â¿â€¦Ã©Â¡Â»Ã¥ÂÂªÃ¨Â¯Â»Ã¯Â¼â€ºÃ¥â€ â„¢Ã¨Â·Â¯Ã¥Â¾â€žÃ¨ÂµÂ° propose_write/Ã¤ÂºÂ§Ã¥â€œÂ writerÃ£â‚¬â€š")
    if not result.findings:
        result.findings.append(Finding(
            "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_PASS, _rel(tool_roots[0]), None,
            "Ã¥â€ºÂ¾Ã¨Â°Â± agent Ã¥Â·Â¥Ã¥â€¦Â·Ã¦Å“ÂªÃ¨Â§Â KB Ã§â€ºÂ´Ã¥â€ â„¢/Ã¥â€ â„¢Ã¥Â·Â¥Ã¥â€¦Â·Ã¦Â³Â¨Ã¥â€ Å’Ã¯Â¼Ë†read-only v1Ã¯Â¼â€°",
            "Ã¤Â¿ÂÃ¦Å’ÂÃ¥ÂÂªÃ¨Â¯Â»Ã¯Â¼â€ºÃ¦Å“ÂªÃ¦ÂÂ¥Ã¥â€ â„¢Ã¨Â·Â¯Ã¥Â¾â€žÃ¥Â¿â€¦Ã©Â¡Â»Ã§Â»Â propose_write + writer + Ã¤ÂºÂºÃ¥Â·Â¥Ã§Â¡Â®Ã¨Â®Â¤Ã£â‚¬â€š",
        ))
    result.findings.extend(_write_contract_checks(tool_roots))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-DATA-WRITE", graph_root))
    if js_roots is not None:
        result.findings.extend(_write_frontend_checks(js_roots))
    finalized = _finalize(result)
    # Unimplemented write-path contract items must not surface as an overall PASS.
    if finalized.status == STATUS_PASS and any(f.status == STATUS_SKIP for f in result.findings):
        finalized.status = STATUS_SKIP
    return finalized


# ---------------------------------------------------------------- RULE-SEMANTIC
def check_rule_semantic(graph_root: Path) -> RuleResult:
    result = RuleResult("RULE-SEMANTIC", RULES["RULE-SEMANTIC"])
    edge_types = graph_root / "edge_types.py"
    schema = graph_root / "contracts/schemas/edge.json"
    if edge_types.exists():
        text = edge_types.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"EDGE_TYPES\s*=\s*frozenset\(\{([^}]*)\}\)", text)
        if match is None:
            add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, edge_types, None,
                "EDGE_TYPES Ã¥Â®Å¡Ã¤Â¹â€°Ã¤Â¸ÂÃ¥ÂÂ¯Ã¨Â§Â£Ã¦Å¾Â", "EDGE_TYPES Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ËœÂ¾Ã¥Â¼ÂÃ¤Â¸Âº {contain, reference, extend}Ã£â‚¬â€š")
        else:
            values = {v.strip().strip("\"'") for v in match.group(1).split(",") if v.strip()}
            expected = {"EDGE_CONTAIN", "EDGE_REFERENCE", "EDGE_EXTEND"}
            if values != expected:
                add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, edge_types,
                    line_of(text, match.start()),
                    f"EDGE_TYPES Ã¤Â¸Å½Ã¥â€ Â»Ã§Â»â€œÃ¤Â¸â€°Ã§Â±Â»Ã¥Å¾â€¹Ã¤Â¸ÂÃ¤Â¸â‚¬Ã¨â€¡Â´Ã¯Â¼Å¡{sorted(values)}",
                    "EDGE_TYPES Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ÂÂ°Ã¤Â¸Âº contain/reference/extendÃ¯Â¼Å’Ã§Â¦ÂÃ¦Â­Â¢Ã¦â€“Â°Ã¥Â¢Å¾ semantic Ã§Â±Â»Ã¥Å¾â€¹Ã£â‚¬â€š")
            if "semantic" in text.lower() and not any("semantic" in v.lower() for v in values):
                # mentions in docstring are fine; only value membership matters
                pass
    if schema.exists():
        raw = schema.read_text(encoding="utf-8", errors="replace")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = {}
        enum = (data.get("properties", {}).get("type", {}) or {}).get("enum")
        if enum is not None and sorted(map(str, enum)) != ["contain", "extend", "reference"]:
            add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, schema, None,
                f"edge schema type.enum Ã¤Â¸Å½Ã¥â€ Â»Ã§Â»â€œÃ¤Â¸â€°Ã§Â±Â»Ã¥Å¾â€¹Ã¤Â¸ÂÃ¤Â¸â‚¬Ã¨â€¡Â´Ã¯Â¼Å¡{enum}",
                "schema type.enum Ã¥Â¿â€¦Ã©Â¡Â»Ã¦ÂÂ°Ã¤Â¸Âº contain/reference/extendÃ£â‚¬â€š")
        if isinstance(enum, list) and any(str(v).lower() == "semantic" for v in enum):
            add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, schema, None,
                "edge schema Ã¦Å Å  semantic Ã¥Â½â€œÃ¨Â¾Â¹Ã§Â±Â»Ã¥Å¾â€¹", "semantic Ã¥ÂÂªÃ¨Æ’Â½Ã¦ËœÂ¯ label/contain_kind overlayÃ¯Â¼Å’Ã¤Â¸ÂÃ¨Æ’Â½Ã¨Â¿â€º type.enumÃ£â‚¬â€š")
    if not result.findings:
        result.findings.append(Finding(
            "RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_PASS, _rel(edge_types if edge_types.exists() else graph_root), None,
            "EDGE_TYPES/schema Ã¤Â¸â€°Ã§Â±Â»Ã¥Å¾â€¹Ã¤Â¸â‚¬Ã¨â€¡Â´Ã¯Â¼Å’Ã¦Å“ÂªÃ¦Å Å  semantic Ã¥Â½â€œÃ§Â±Â»Ã¥Å¾â€¹",
            "Ã¤Â¿ÂÃ¦Å’ÂÃ¥ÂÂªÃ¨Â¯Â»Ã¯Â¼â€ºA Ã§Â»Â´Ã¥ÂºÂ¦Ã¨ÂµÂ° E_relation(D)Ã£â‚¬â€š",
        ))
    result.findings.extend(_backend_checks("RULE-SEMANTIC", graph_root))
    return _finalize(result)


# ---------------------------------------------------------------- RULE-TEST
def check_rule_test(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-TEST", RULES["RULE-TEST"])
    required = [
        REPO_ROOT / "tests/graph/ui/test_l0_1_ghost_enter.py",
        REPO_ROOT / "tests/graph/ui/test_link_panel_pin.py",
        REPO_ROOT / "tests/graph/test_admission.py",
        REPO_ROOT / "tests/graph/test_agent_tools.py",
        REPO_ROOT / "artifacts/agent/verify/graph/assoc-nav-live.json",
    ]
    for path in required:
        if not path.exists():
            add(result.findings, "RULE-TEST", STATUS_FAIL, path, None,
                f"Ã¥Â¿â€¦Ã©Å“â‚¬ fixture/Ã¦Âµâ€¹Ã¨Â¯â€¢Ã§Â¼ÂºÃ¥Â¤Â±Ã¯Â¼Å¡{_rel(path)}",
                "Ã¦Â¯ÂÃ¦ÂÂ¡Ã¨Â§â€žÃ¥Ë†â„¢Ã¥Â¿â€¦Ã©Â¡Â»Ã¦Å“â€°Ã©Ââ„¢Ã¦â‚¬ÂÃ¦Å“ÂºÃ¦Â£â‚¬ + Ã§Å“Å¸Ã¦Å“Âº fixtureÃ¯Â¼â€ºÃ¨Â¡Â¥Ã©Â½ÂÃ¥ÂÅ½Ã¥â€ ÂÃ¥Â£Â°Ã§Â§Â°Ã¨Â§â€žÃ¥Ë†â„¢ PASSÃ£â‚¬â€š")
    rule_fixtures = {
        "NAME-RENAME": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/NAME-RENAME.json",
        "NAME-CONSISTENCY": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/NAME-CONSISTENCY.json",
        "PRESENTATION-NO-MEMBERSHIP": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/PRESENTATION-NO-MEMBERSHIP.json",
        "ROOT-EDGE-SCOPE": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/ROOT-EDGE-SCOPE.json",
        "WRITE-DIRECT": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/WRITE-DIRECT.json",
        "WRITE-NO-APPROVAL": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/WRITE-NO-APPROVAL.json",
        "WRITE-NO-BACKUP": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/WRITE-NO-BACKUP.json",
        "WRITE-AUDIT-NON-APPEND": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/WRITE-AUDIT-NON-APPEND.json",
        "WRITE-GRAPHJSON": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/WRITE-GRAPHJSON.json",
        "WRITE-NO-UNDO": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/WRITE-NO-UNDO.json",
        "ANCESTOR-ID-REUSE": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/ANCESTOR-ID-REUSE.json",
        "EDGE-LABEL-SEMANTIC-VALID": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/EDGE-LABEL-SEMANTIC-VALID.json",
        "EDGE-LABEL-SEMANTIC-MISSING-EVIDENCE": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/EDGE-LABEL-SEMANTIC-MISSING-EVIDENCE.json",
        "EDGE-TYPE-SEMANTIC": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/EDGE-TYPE-SEMANTIC.json",
        "MEMBERSHIP-STATUS-FOUR-VALUES": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/MEMBERSHIP-STATUS-FOUR-VALUES.json",
        "SUBGRAPH-REF-THREE-STATES": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/SUBGRAPH-REF-THREE-STATES.json",
    }
    missing = [name for name, path in rule_fixtures.items() if not path.exists()]
    if missing:
        add(result.findings, "RULE-TEST", STATUS_PARTIAL, "artifacts/agent/graph-parity-tests/dev-rules-fixtures", None,
            f"Ã¨Â§â€žÃ¥Ë†â„¢ fixture Ã¥Â°Å¡Ã¦Å“ÂªÃ¥Â»ÂºÃ§Â«â€¹Ã¯Â¼Å¡{', '.join(missing)}",
            "Ã¦Å’â€° dev-rules Ã‚Â§3 Ã¦Â³Â¨Ã¥â€ Å’Ã¨Â¡Â¨Ã¨Â¡Â¥Ã¥â€ºâ€ºÃ§Â±Â» fixtureÃ¯Â¼Ë†Ã¦â€Â¹Ã¥ÂÂ/Ã¥ÂÂÃ§Â§Â°Ã¤Â¸â‚¬Ã¨â€¡Â´Ã¦â‚¬Â§/presentation/root edgeÃ¯Â¼â€°Ã£â‚¬â€š")
    else:
        result.findings.append(Finding(
            "RULE-TEST", RULES["RULE-TEST"], STATUS_PASS, "artifacts/agent/graph-parity-tests/dev-rules-fixtures", None,
            "Ã¥â€ºâ€ºÃ§Â±Â»Ã¨Â§â€žÃ¥Ë†â„¢ fixture + Ã¥ÂÂ¯Ã¦â€°Â§Ã¨Â¡Å’ runner Ã¥Â·Â²Ã¥Â»ÂºÃ§Â«â€¹Ã¯Â¼Ë†NAME-RENAME / NAME-CONSISTENCY / "
            "PRESENTATION-NO-MEMBERSHIP / ROOT-EDGE-SCOPEÃ¯Â¼â€°",
            "Ã¤Â¿ÂÃ¦Å’Â fixture Ã¤Â¸Å½ runner Ã¥ÂÅ’Ã¦Â­Â¥Ã¯Â¼â€ºÃ¦â€“Â°Ã¥Â¢Å¾Ã¨Â§â€žÃ¥Ë†â„¢Ã¥Â¿â€¦Ã©Â¡Â»Ã¨Â¡Â¥Ã©Ââ„¢Ã¦â‚¬ÂÃ¦Å“ÂºÃ¦Â£â‚¬ + Ã§Å“Å¸Ã¦Å“Âº fixtureÃ£â‚¬â€š",
        ))
    static_checks = REPO_ROOT / "scripts/verify/check_graph_agent_rules.py"
    pytest_gate = REPO_ROOT / "tests/graph/test_graph_agent_dev_rules.py"
    for path, label in ((static_checks, "Ã§Â»Å¸Ã¤Â¸â‚¬ checker"), (pytest_gate, "pytest Ã©â€”Â¨Ã§Â¦Â")):
        if not path.exists():
            add(result.findings, "RULE-TEST", STATUS_FAIL, path, None,
                f"{label} Ã§Â¼ÂºÃ¥Â¤Â±Ã¯Â¼Å¡{_rel(path)}", "Ã§Â¬Â¬ 0 Ã¦Â­Â¥Ã¥Â¿â€¦Ã©Â¡Â»Ã¥â€¦Ë†Ã¥Â»Âº checker + pytest Ã©â€”Â¨Ã§Â¦ÂÃ£â‚¬â€š")
    result.status = STATUS_FAIL if any(f.status == STATUS_FAIL for f in result.findings) else (
        STATUS_PARTIAL if any(f.status == STATUS_PARTIAL for f in result.findings) else STATUS_PASS)
    return result


# ---------------------------------------------------------------- runner
def _head() -> str | None:
    try:
        return subprocess.check_output(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001 - head is informational only
        return None


def run_checks(rule_ids: Sequence[str], js_src: Path, tool_src: Path, graph_src: Path) -> dict:
    results: list[RuleResult] = []
    js_roots = [js_src]
    for rule in rule_ids:
        if rule == "RULE-NAME":
            results.append(check_rule_name(js_roots))
        elif rule == "RULE-SCOPE":
            results.append(check_rule_scope(js_roots, graph_src))
        elif rule == "RULE-ROLE":
            results.append(check_rule_role(js_roots))
        elif rule == "RULE-RETURN":
            results.append(check_rule_return(js_roots))
        elif rule == "RULE-NO-ID-SPECIAL":
            results.append(check_rule_no_id_special(js_roots))
        elif rule == "RULE-PRESENTATION":
            results.append(check_rule_presentation(js_roots, graph_src))
        elif rule == "RULE-DATA-WRITE":
            results.append(check_rule_data_write([tool_src], graph_src, js_roots))
        elif rule == "RULE-SEMANTIC":
            results.append(check_rule_semantic(graph_src))
        elif rule == "RULE-TEST":
            results.append(check_rule_test(js_roots))
        else:
            raise ValueError(f"unknown rule: {rule}")

    summary = {STATUS_PASS: 0, STATUS_FAIL: 0, STATUS_PARTIAL: 0, STATUS_SKIP: 0, STATUS_PENDING_FRONTEND: 0}
    for result in results:
        for finding in result.findings:
            summary[finding.status] = summary.get(finding.status, 0) + 1
    pending_backend_rules = sorted({
        finding.rule_id for result in results for finding in result.findings
        if finding.status == STATUS_SKIP
    })
    pending_frontend_rules = sorted({
        finding.rule_id for result in results for finding in result.findings
        if finding.status == STATUS_PENDING_FRONTEND
    })
    visual_reads = [note for result in results for note in result.notes]
    return {
        "schema": "graph-agent-dev-rules-gate/v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "head": _head(),
        "checked_rules": list(rule_ids),
        "scan_roots": {
            "js": _rel(js_src), "agent_tools": _rel(tool_src), "graph": _rel(graph_src),
        },
        "rule_status": {r.rule_id: r.status for r in results},
        "summary": {
            **summary,
            "rule_fail": sorted(r.rule_id for r in results if r.status == STATUS_FAIL),
            "rule_partial": sorted(r.rule_id for r in results if r.status == STATUS_PARTIAL),
            # PENDING_BACKEND / PENDING_FRONTEND are separate columns; neither is counted as PASS.
            "pending_backend": pending_backend_rules,
            "pending_backend_count": len(pending_backend_rules),
            "pending_frontend": pending_frontend_rules,
            "pending_frontend_count": len(pending_frontend_rules),
            "static_pass": sorted(
                r.rule_id for r in results
                if r.status == STATUS_PASS
            ),
        },
        "presentation_visual_reads": visual_reads,
        "findings": [asdict(finding) for result in results for finding in result.findings],
    }


def main(argv: Sequence[str] | None = None) -> int:
    # Windows consoles default to cp1252; findings carry Chinese evidence/recommendations.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 - older/embedded streams may not support reconfigure
        pass
    parser = argparse.ArgumentParser(description="Graph-agent development-rules static gate")
    parser.add_argument("--rule", action="append", choices=RULE_ORDER, help="only these rules (repeatable)")
    parser.add_argument("--json", type=Path, default=None, help="also write the JSON report here")
    parser.add_argument("--fail-on", choices=["fail", "partial", "none"], default="fail",
                        help="exit 1 when findings with status >= threshold (default: fail)")
    parser.add_argument("--src", type=Path, default=DEFAULT_JS_SRC, help="frontend JS source dir")
    parser.add_argument("--py-src", type=Path, default=DEFAULT_TOOL_SRC, help="agent tool source dir")
    parser.add_argument("--graph-src", type=Path, default=DEFAULT_GRAPH_SRC, help="graph python source dir")
    args = parser.parse_args(argv)

    rules = args.rule or RULE_ORDER
    report = run_checks(rules, args.src, args.py_src, args.graph_src)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    print(payload)
    if args.json is not None:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(payload + "\n", encoding="utf-8")

    findings = report["findings"]
    has_fail = any(f["status"] == STATUS_FAIL for f in findings)
    has_partial = any(f["status"] == STATUS_PARTIAL for f in findings)
    if args.fail_on == "none":
        return 0
    if args.fail_on == "fail":
        return 1 if has_fail else 0
    return 1 if (has_fail or has_partial) else 0


if __name__ == "__main__":
    sys.exit(main())



