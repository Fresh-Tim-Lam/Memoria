#!/usr/bin/env python
"""Graph-agent development-rules gate (RULE-* static checker).

Purpose (docs/todo/27-graph-agent-de-patch.md Â§3 step 0): one machine-readable checker for the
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
        "åç§°è§£æžä»æœ‰ id å…œåº•ï¼š{match}",
        "ç»Ÿä¸€èµ° multilevelCanonicalName()ï¼›æ—  name/label æ—¶å¿…é¡»æ˜¾ç¤ºæ˜¾å¼å ä½å¹¶æŠ¥ warningï¼Œç¦æ­¢ id å…œåº•ã€‚",
    )
    result.findings.extend(fallback)
    return_expr = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"(?<!if \(!id\) )return\s+id\s*;",
        "åç§°è§£æžå‡½æ•°ä»¥ id å…œåº•è¿”å›žï¼š{match}",
        "æŠŠ `return id` æ”¹ä¸ºæ˜¾å¼å ä½ï¼ˆå¦‚â€œæœªå‘½åçŸ¥è¯†ç‚¹â€ï¼‰+ å¯è§‚æµ‹ warningã€‚",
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
                    f"åç§°è§£æžå­˜åœ¨ `|| id` å…œåº•ï¼š{line.strip()[:160]}",
                    "ç¦æ­¢ç”¨ id å…œåº•å±•ç¤ºåï¼›æ—  name/label æ—¶å¿…é¡»æ˜¾å¼å ä½å¹¶æŠ¥ warningã€‚")
    singleton = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"function\s+multilevelCanonicalName\s*\(",
        "å•ä¸€åç§°è§£æžå‡½æ•°å­˜åœ¨ï¼š{match}",
        "ä¿æŒ component/leaf/overview å…±ç”¨è¯¥å‡½æ•°ã€‚",
    )
    if not singleton:
        result.findings.append(Finding(
            "RULE-NAME", RULES["RULE-NAME"], STATUS_FAIL, _rel(js_roots[0]), None,
            "æœªæ‰¾åˆ° multilevelCanonicalName() å•ä¸€åç§°è§£æžå‡½æ•°",
            "æ¢å¤å•ä¸€åç§°è§£æžå‡½æ•°ï¼Œç¦æ­¢å„ builder è‡ªç»´æŠ¤å›žé€€ã€‚",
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
            evidence if ok else f"ç¼ºå°‘åŽç«¯å¥‘çº¦ï¼š{label}",
            "åŽç«¯æƒå¨å­—æ®µç¼ºå¤±/æ¼‚ç§»ï¼šè¡¥é½åŽå†è°ˆå‰ç«¯ä¸€è‡´æ€§ã€‚" if not ok else
            "ä¿æŒå­—æ®µä¸Žé”™è¯¯ç ï¼›å‰ç«¯æ¶ˆè´¹å‰ä»éœ€ SKIP(PENDING_FRONTEND)ã€‚",
        ))

    if rule == "RULE-SCOPE":
        require("MEMBERSHIP_STATUSES å››å€¼", view_model,
                r"MEMBERSHIP_STATUSES[^\n]*\n?(?:[^\n]*\n){0,2}?[^\n]*member[^\n]*non_member[^\n]*unknown[^\n]*unavailable",
                "åŽç«¯ membership_status å››å€¼å¸¸é‡å­˜åœ¨ï¼ˆmember/non_member/unknown/unavailableï¼‰")
        require("membership_status/subgraph_ref VM å­—æ®µ", view_model,
                r'"membership_status"\s*,\s*"subgraph_ref"',
                "VM æƒå¨å­—æ®µ membership_status/subgraph_ref å·²åœ¨ç™½åå•")
        require("AdmissionResult äº§å‡º membership_status", admission,
                r'membership_status"',
                "AdmissionResult äº§å‡º membership_status")
        require("GRAPH_MEMBERSHIP_UNKNOWN/CONFLICT é”™è¯¯ç ", errors,
                r"GRAPH_MEMBERSHIP_UNKNOWN[\s\S]*GRAPH_MEMBERSHIP_CONFLICT",
                "æƒå¨ membership é”™è¯¯ç å¸¸é‡å­˜åœ¨ï¼ˆGRAPH_MEMBERSHIP_UNKNOWN/CONFLICTï¼‰")
    elif rule == "RULE-PRESENTATION":
        require("SUBGRAPH_REF_SOURCE_KINDS ä¸‰æ€", view_model,
                r"SUBGRAPH_REF_SOURCE_KINDS[^\n]*(?:extend[^\n]*contain[^\n]*membership|contain[^\n]*membership[^\n]*extend|membership[^\n]*extend[^\n]*contain)",
                "subgraph_ref source_kind ä¸‰æ€å¸¸é‡å­˜åœ¨ï¼ˆextend/contain/membershipï¼‰")
        require("subgraph_ref æŠ•å½±", view_model,
                r"subgraph_ref",
                "VM subgraph_ref æŠ•å½±å­˜åœ¨ï¼ˆnull/ç®€åŒ–å½¢æ€ï¼‰")
        require("GRAPH_SUBGRAPH_REF_STALE é”™è¯¯ç ", errors,
                r"GRAPH_SUBGRAPH_REF_STALE",
                "subgraph_ref stale é”™è¯¯ç å¸¸é‡å­˜åœ¨")
        require("edge label schema", edge_schema,
                r'"label"[\s\S]*"enum"[\s\S]*"semantic"[\s\S]*"structural"',
                "edge label schema å­˜åœ¨ï¼ˆlabel enum semantic/structuralï¼‰")
    elif rule == "RULE-DATA-WRITE":
        require("GRAPH_WRITE_FORBIDDEN é”™è¯¯ç ", errors,
                r"GRAPH_WRITE_FORBIDDEN",
                "å†™æ‹’ç»é”™è¯¯ç  GRAPH_WRITE_FORBIDDEN å­˜åœ¨ï¼ˆagent ç›´å†™è¢«æ‹’ï¼‰")
        require("curation å®¡æ‰¹/éšç§/é¢„ç®—é”™è¯¯ç ", errors,
                r"GRAPH_CURATION_APPROVAL_REQUIRED[\s\S]*GRAPH_CURATION_PRIVACY_REJECTED[\s\S]*GRAPH_CURATION_BUDGET_EXCEEDED",
                "curation å®¡æ‰¹/éšç§/é¢„ç®—é”™è¯¯ç å¸¸é‡å­˜åœ¨")
    elif rule == "RULE-SEMANTIC":
        require("edge type ä¸‰å€¼", edge_schema,
                r'"type"[\s\S]*"enum"[\s\S]*"contain"[\s\S]*"reference"[\s\S]*"extend"',
                "edge type enum æ°ä¸º contain/reference/extendï¼ˆæ—  semanticï¼‰")
        require("label semantic ä¸‰æ–¹è¯æ®", edge_schema,
                r'"assertion_source"[\s\S]*"curated_by"[\s\S]*"curated_at"',
                "label=semantic å¿…é¡»å¸¦ assertion_source/curated_by/curated_at")
        require("contain ç¦ label", edge_schema,
                r"contain[^\n]*label|label[^\n]*contain",
                "contain ä¸å¾—ä½¿ç”¨ labelï¼ˆcontain åªç”¨ contain_kindï¼‰")
        require("GRAPH_EDGE_SEMANTIC_MISMATCH é”™è¯¯ç ", errors,
                r"GRAPH_EDGE_SEMANTIC_MISMATCH",
                "label semantic ç¼ºè¯æ®ä¸“ç”¨é”™è¯¯ç å­˜åœ¨")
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
                    "edge.json ä¸Ž datasource.json $defs.edge çš„ label/allOf å®Œå…¨ä¸€è‡´" if same
                    else "edge.json ä¸Ž datasource.json $defs.edge çš„ label/allOf ä¸ä¸€è‡´",
                    "ä¸¤å¤„ label schema å¿…é¡»é€å­—ä¸€è‡´ã€‚" if not same else "ä¿æŒä¸¤å¤„ schema åŒæ­¥ã€‚",
                ))
            except json.JSONDecodeError as exc:
                findings.append(Finding("RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_FAIL,
                                        _rel(edge_schema), None, f"schema JSON è§£æžå¤±è´¥ï¼š{exc}",
                                        "ä¿®å¤ schema JSONã€‚"))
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
                        f"å‰ç«¯å·²è½åœ°æ¶ˆè´¹ {tokens}ï¼ˆ{len(landed)} ä¸ªå·²æäº¤æ–‡ä»¶ï¼‰", "ä¿æŒæ¶ˆè´¹è·¯å¾„ã€‚")]
    if dirty:
        return [Finding(rule, RULES[rule], STATUS_PENDING_FRONTEND, dirty[0], None,
                        f"åŽç«¯å­—æ®µå·²å­˜åœ¨ï¼›å‰ç«¯ä»…åœ¨æœªæäº¤å·¥ä½œåŒºè¯»å– {tokens}ï¼ˆ{', '.join(dirty)}ï¼‰ï¼Œæœªè½åœ°ï¼Œä¸ç®— PASS",
                        "å¾…å‰ç«¯æ¶ˆè´¹æäº¤è½åœ°åŽè½¬ä¸ºè¡Œä¸ºæ–­è¨€ï¼›å½“å‰ä¿æŒ SKIP(PENDING_FRONTEND)ã€‚")]
    return [Finding(rule, RULES[rule], STATUS_PENDING_FRONTEND, _rel(js_roots[0]), None,
                    f"åŽç«¯å­—æ®µå·²å­˜åœ¨ï¼Œä½†å‰ç«¯å°šæœªæ¶ˆè´¹ {tokens}ï¼š{behavior}",
                    "å‰ç«¯æ¶ˆè´¹è½åœ°åŽæŠŠæœ¬è¡Œä»Ž SKIP(PENDING_FRONTEND) è½¬ä¸ºè¡Œä¸ºæ–­è¨€ï¼›ä¸å¾—æå‰ç®— PASSã€‚")]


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
def _ancestor_reuse_checks(js_roots: Sequence[Path]) -> list[Finding]:
    """Station identity reuse must be mechanism-based (full stack), never id/degree/presentation.

    - heuristic in an ancestor/reuse function -> FAIL (still a special case);
    - an explicit reuse function without heuristics -> PASS;
    - no reuse implementation at all -> PENDING_FRONTEND (not PASS).
    """
    findings: list[Finding] = []
    reuse_found = False
    heuristic = re.compile(
        r"===?\s*[\"'](?:LL|L[0-9_]+|node-\d+)[\"']|\.id\s*===?\s*[\"']|degree(?:Map|Distinct|\b)|"
        r"presentation\??\.groups|presentation\??\.subgraph_nodes|startsWith\(\s*[\"']node-"
    )
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            for name, start, end in _all_js_functions(text):
                if not re.search(r"(?i)((ancestor|parent).*(station|graph|multilevel|root)|(reuse).*(station)|station.*reuse)", name):
                    continue
                reuse_found = True
                block = text[start:end + 1]
                for match in heuristic.finditer(block):
                    findings.append(Finding(
                        "RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_FAIL, _rel(path),
                        line_of(text, start + match.start()),
                        f"ç¥–å…ˆ/æ ¹ç«™å¤ç”¨ä½¿ç”¨ id/degree/presentation çŒœæµ‹ï¼š{name}() -> {match.group(0)[:80]}",
                        "station identity å¤ç”¨å¿…é¡»èµ°æƒå¨å…¨æ ˆèº«ä»½ï¼ˆframe/station identityï¼‰ï¼Œç¦æ­¢ id/degree/presentation å¯å‘å¼ã€‚",
                    ))
    if not findings:
        if reuse_found:
            findings.append(Finding("RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_PASS, _rel(js_roots[0]), None,
                                    "å­˜åœ¨æ—  id/degree/presentation çŒœæµ‹çš„ç¥–å…ˆ/æ ¹ç«™å¤ç”¨å‡½æ•°", "è¡¥å…¨æ ˆå¤ç”¨æ–­è¨€çš„ fixtureã€‚"))
        else:
            findings.append(Finding("RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_PENDING_FRONTEND, _rel(js_roots[0]), None,
                                    "ç¥–å…ˆ/æ ¹ç«™å¤ç”¨æœªå®žçŽ°ï¼ˆæ—  station identity reuse å‡½æ•°ï¼›PENDING_FRONTENDï¼Œä¸ç®— PASSï¼‰",
                                    "å®žçŽ°å…¨æ ˆ station identity å¤ç”¨åŽå†è½¬ PASSï¼›ä¸å¾—ç”¨ id/degree/presentation çŒœã€‚"))
    return findings


# ---------------------------------------------------------------- RULE-SCOPE
def check_rule_scope(js_roots: Sequence[Path], graph_root: Path | None = None) -> RuleResult:
    result = RuleResult("RULE-SCOPE", RULES["RULE-SCOPE"])
    result.findings.extend(scan_js_pattern(
        "RULE-SCOPE", STATUS_FAIL, js_roots,
        r"rootPayload\.vm\.edges|rootEdgePool",
        "å½“å‰ç«™èº«ä»½åˆ¤å®šå¼•å…¥äº† root å…¨å±€è¾¹æ± ï¼š{match}",
        "åªç”¨ entry.vm.edges(shown)+å½“å‰ç«™æƒå¨ memberships åˆ¤ one-hop/æˆå‘˜ï¼›root å…¨é›†ä»…ç”¨äºŽæž„å»ºç›®æ ‡ç«™ã€‚",
    ))
    result.findings.extend(scan_js_pattern(
        "RULE-SCOPE", STATUS_PARTIAL, js_roots,
        r"for\s*\(const\s+g\s+of\s+root\?\.presentation\?\.groups",
        "root-native èº«ä»½ç”¨ root presentation.groups åˆ¤å®šéšè—æˆå‘˜ï¼š{match}",
        "root-native å½’å±žå¿…é¡»ç”¨æƒå¨æˆå‘˜æ•°æ®/membershipï¼Œä¸å¾—ç”¨ presentation.groups æŽ¢æµ‹ã€‚",
    ))
    # reference è¾¹ä¸å¾—æˆä¸ºå¯¼èˆªæƒå¨ï¼ˆå¯¼èˆªæƒå¨ = å½“å‰ç«™ in-scope çš„ extend å…¥è¾¹ï¼‰ã€‚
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
                    f"reference è¾¹è¢«å½“ä½œå¯¼èˆªæƒå¨ï¼š{match.group(0).strip()[:160]}",
                    "å¯¼èˆªæƒå¨åªèƒ½æ˜¯å½“å‰ç«™ in-scope çš„ extend å…¥è¾¹ï¼›reference ä¸å¾—é©±åŠ¨ enter/next-stationã€‚")
    result.findings.extend(_ancestor_reuse_checks(js_roots))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-SCOPE", graph_root))
        result.findings.extend(_pending_frontend(
            "RULE-SCOPE", js_roots, ("membership_status", "subgraph_ref"),
            "root-native/in-scope ä»ç”¨ presentation/contain è¿‘ä¼¼ï¼›æƒå¨å­—æ®µè¯»å–æœªè½åœ°"))
    return _finalize(result)


# ---------------------------------------------------------------- RULE-ROLE
def check_rule_role(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-ROLE", RULES["RULE-ROLE"])
    role_fn = scan_js_pattern(
        "RULE-ROLE", STATUS_PASS, js_roots,
        r"function\s+multilevelNodeRole\s*\(",
        "ç»Ÿä¸€è§’è‰²å‡½æ•°å­˜åœ¨ï¼š{match}",
        "ä¿æŒ member/one_hop/bridge_return äº’æ–¥ä¸”å•å‡½æ•°æ´¾ç”Ÿã€‚",
    )
    if not role_fn:
        result.findings.append(Finding(
            "RULE-ROLE", RULES["RULE-ROLE"], STATUS_FAIL, _rel(js_roots[0]), None,
            "æœªæ‰¾åˆ° multilevelNodeRole() ç»Ÿä¸€è§’è‰²æ´¾ç”Ÿ",
            "æ¢å¤å•å‡½æ•°è§’è‰²æ´¾ç”Ÿï¼›ç¦æ­¢å¹¶åˆ—å¸ƒå°”/action ä¾§å†™ã€‚",
        ))
    parallel = scan_js_pattern(
        "RULE-ROLE", STATUS_FAIL, js_roots,
        r"hasAssociationCapability|pureStationMember|roleOverride|display_role\s*=.*\|\|",
        "å­˜åœ¨å¹¶åˆ—è§’è‰²å¸ƒå°”/è§’è‰²è¦†ç›–è¡¥ä¸ï¼š{match}",
        "è§’è‰²åªèƒ½ç”± multilevelNodeRole() å•å‡½æ•°æ´¾ç”Ÿã€‚",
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
        "è¿”å›žå…¥å£æ´¾ç”Ÿå‡½æ•°å­˜åœ¨ï¼š{match}",
        "è¿”å›žå…¥å£ä¿æŒ entry æ´¾ç”ŸçŠ¶æ€ï¼ˆreturnViaBridge > hollowNodeIdï¼‰ã€‚",
    )
    if not hollow:
        result.findings.append(Finding(
            "RULE-RETURN", RULES["RULE-RETURN"], STATUS_FAIL, _rel(js_roots[0]), None,
            "æœªæ‰¾åˆ° multilevelHollowFor() è¿”å›žå…¥å£æ´¾ç”Ÿ",
            "æ¢å¤ entry æ´¾ç”Ÿè¿”å›žå…¥å£ï¼Œä¸å¾—æŒ‰ back/forward åŠ¨ä½œæ¸…ç©ºã€‚",
        ))
    clears = scan_js_pattern(
        "RULE-RETURN", STATUS_FAIL, js_roots,
        r"fromBack\s*\?|setHollowNode\?\.\(null\)|setHollowNode\(null\)",
        "è¿”å›žå…¥å£è¢« back/forward åŠ¨ä½œæ¸…ç©ºï¼š{match}",
        "è¿”å›žå…¥å£å¿…é¡»æ˜¯ entry æ´¾ç”ŸçŠ¶æ€ï¼Œå¯¼èˆªåŠ¨ä½œä¸å¾—æ¸…ç©ºã€‚",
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
        "æŒ‰ç«™ç‚¹æ ‡é¢˜/çº§åˆ«å­—ç¬¦ä¸² 'LL' ç‰¹åˆ¤ï¼š{match}",
        "LL ä¸åº”æ˜¯ä»£ç åˆ†æ”¯ï¼šç”¨ level/dimension/edge/membership è§„åˆ™è¡¨è¾¾ï¼›åˆ é™¤æ ‡é¢˜ç‰¹ä¾‹ã€‚",
    ))
    result.findings.extend(scan_js_pattern(
        "RULE-NO-ID-SPECIAL", STATUS_FAIL, js_roots,
        r"===\s*[\"']node-\d+[\"']|!==\s*[\"']node-\d+[\"']|===\s*[\"']demo:[^\"']*[\"']",
        "æŒ‰å…·ä½“ demo/node id ç­‰å€¼ç‰¹åˆ¤ï¼š{match}",
        "æ”¹ä¸ºæœºåˆ¶åŒ–åˆ¤æ®ï¼ˆdimension/edge/membershipï¼‰ï¼›å…·ä½“ id åªèƒ½å‡ºçŽ°åœ¨ fixture/æ³¨é‡Šä¸­ã€‚",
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
                        f"{function_name}() ç”¨ presentation group çš„ member_ids æž„é€ ç«™å†… nodes/edgesï¼ˆæˆå‘˜è¯­ä¹‰ï¼‰",
                        "presentation åªåšè§†è§‰/å¸ƒå±€ï¼›å­ç«™æˆå‘˜/è¾¹å¿…é¡»æ¥è‡ªå½“å‰ç«™æƒå¨æˆå‘˜æ•°æ®æˆ–æ´¾ç”Ÿ containã€‚")
            for match in presentation_use.finditer(text):
                function_name = containing_js_function(text, match.start()) or ""
                line_no = line_of(text, match.start())
                field_name = match.group(0)
                if semantic_function.search(function_name) and "groups" in field_name:
                    add(result.findings, "RULE-PRESENTATION", STATUS_FAIL, path, line_no,
                        f"{function_name}() è®© presentation.groups ç”Ÿæˆæˆå‘˜/ç›®çš„åœ°è¯­ä¹‰",
                        "presentation åªåšè§†è§‰/å¸ƒå±€ï¼›membership/æ ¹åŽŸç”Ÿ/ç›®çš„åœ°å¿…é¡»æ¥è‡ªæƒå¨å­—æ®µæˆ–æ´¾ç”Ÿ containã€‚")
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
                    f"presentation è¯»å–ä¸Šä¸‹æ–‡æœªåˆ†ç±»ï¼ˆéœ€äººå·¥ç¡®è®¤éžè¯­ä¹‰ï¼‰ï¼š{field_name} @ {function_name or 'top-level'}",
                    "ç¡®è®¤åªä½œè§†è§‰/å¸ƒå±€ï¼›è‹¥è¿›å…¥ membership/destination/presence å¿…é¡»æ”¹æƒå¨å­—æ®µã€‚")
    if not any(f.status in {STATUS_FAIL, STATUS_PARTIAL} for f in result.findings):
        result.findings.append(Finding(
            "RULE-PRESENTATION", RULES["RULE-PRESENTATION"], STATUS_PASS, _rel(js_roots[0]), None,
            f"presentation é™æ€è¯»å–ä»…è§†è§‰/å¸ƒå±€ï¼ˆ{len(result.notes)} å¤„ï¼Œè¯­ä¹‰è¯»å– 0 å¤„ï¼‰",
            "ä¿æŒï¼špresentation åªåšè§†è§‰/å¸ƒå±€ï¼›è¯­ä¹‰è¯»å–å¿…é¡»ç”¨æƒå¨å­—æ®µã€‚",
        ))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-PRESENTATION", graph_root))
        result.findings.extend(_pending_frontend(
            "RULE-PRESENTATION", js_roots, ("subgraph_ref",),
            "subgraph_ref/source_kind çš„åŽç«¯æƒå¨å­—æ®µæœªè¢«å‰ç«¯æ¶ˆè´¹ï¼Œpresentation ä»å¯èƒ½å…œåº•"))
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
    combined = kb + "\n" + apply + "\n" + plan + "\n" + audit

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
                        f"_propose_write ä»åœ¨æ ¡éªŒ+dry-run åŽç›´æŽ¥è½ç›˜ï¼ˆapply_plan è°ƒç”¨ï¼Œkb.py:{line}ï¼‰ï¼Œæœªæ”¹æˆ plan-only",
                        "å¿…é¡»æ”¹ä¸º plan-onlyï¼špropose_write åªåˆ›å»º proposalï¼ˆstore + approval tokenï¼‰ï¼Œapply åªèƒ½ç”±ç‹¬ç«‹å®¡æ‰¹åŽçš„ apply è·¯å¾„æ‰§è¡Œã€‚")
        elif "proposal" in block.lower() and "approval" in block.lower():
            add_finding(STATUS_PASS, kb_path, line_of(kb, def_idx), "propose_write å·²æ˜¯ proposal/approval å½¢æ€", "ä¿æŒ plan-onlyã€‚")
    else:
        add_finding(STATUS_FAIL, kb_path, None, "æœªæ‰¾åˆ° _propose_writeï¼ˆæ— æ³•è¯æ˜Ž plan-onlyï¼‰", "æ˜¾å¼å®žçŽ° plan-only propose_writeã€‚")

    # 2) contract fields. Missing -> PENDING_BACKEND (never counted as PASS).
    contract = [
        ("proposal store", r"proposal_store|ProposalStore|proposal_id|save_proposal|proposals\b",
         "proposal store æœªå®žçŽ°ï¼špropose_write æ— æŒä¹… proposal è®°å½•"),
        ("approval token", r"approval_token|approve_token|approval-token|approval_id",
         "approval token æœªå®žçŽ°ï¼šapply æ— ç‹¬ç«‹å®¡æ‰¹ä»¤ç‰Œæ ¡éªŒ"),
        ("backup before apply", r"backup",
         "backup-before-apply æœªå®žçŽ°"),
        ("atomic apply", r"os\.replace|atomic|tempfile|NamedTemporaryFile",
         "atomic apply æœªå®žçŽ°ï¼ˆæ—  temp+rename/all-or-nothingï¼‰"),
        ("append-only audit", r"append|[\"']a[\"']",
         "append-only audit æœªå®žçŽ°ï¼ˆæ—  append æ¨¡å¼å®¡è®¡ï¼‰"),
        ("graph.json not a write target", r"graph\.json",
         "graph.json å†™å…¥ç›®æ ‡ç¦ç”¨æœªæœºæ£€ï¼ˆæ— æ˜¾å¼æ‹’ç»/denylistï¼‰"),
    ]
    for label, pattern, missing_evidence in contract:
        if re.search(pattern, combined):
            add_finding(STATUS_PASS, tool_root, None, f"å†™è·¯å¾„å¥‘çº¦ï¼š{label} å·²æœ‰æœºæ£€ç—•è¿¹", "ä¿æŒå¹¶è¡¥ç«¯åˆ°ç«¯ fixtureã€‚")
        else:
            add_finding(STATUS_SKIP, tool_root, None, missing_evidence + "ï¼ˆPENDING_BACKENDï¼Œä¸ç®— PASSï¼‰",
                        "å®žçŽ°è¯¥å¥‘çº¦é¡¹å¹¶è¡¥ fixture åŽå†è½¬ PASSã€‚")
    # undo byte-exact: needs undo + sha comparison of pre-image.
    if re.search(r"def undo", apply + audit) and re.search(r"sha256", apply + audit):
        add_finding(STATUS_PASS, apply_path, None, "å†™è·¯å¾„å¥‘çº¦ï¼šundo é€å­—èŠ‚ï¼ˆsha256 ç»‘å®šï¼‰æœ‰æœºæ£€ç—•è¿¹", "è¡¥ byte-exact fixtureã€‚")
    else:
        add_finding(STATUS_SKIP, apply_path, None,
                    "undo é€å­—èŠ‚æ–­è¨€æœªå®žçŽ°ï¼ˆæ—  undo+sha256 pre-image æ ¡éªŒï¼›PENDING_BACKENDï¼Œä¸ç®— PASSï¼‰",
                    "å®žçŽ° undo byte-exact å¹¶è¡¥ fixtureã€‚")
    # 3) explicit graph.json write in apply/plan is a hard FAIL (contract forbids it).
    graph_json_write = (re.search(r"open\([^)\n]*graph\.json[^)\n]*[\"']w", apply + "\n" + plan, re.IGNORECASE)
                        or re.search(r"graph\.json[^\n]*(?:write_text|write_bytes|\bwrite\()", apply + "\n" + plan, re.IGNORECASE))
    if graph_json_write:
        line = line_of(apply + "\n" + plan, graph_json_write.start())
        add_finding(STATUS_FAIL, apply_path, line,
                    "å†™è·¯å¾„æŠŠ graph.json å½“ä½œå¯å†™ç›®æ ‡ï¼ˆå¥‘çº¦ç¦æ­¢ï¼›P0ï¼‰",
                    "graph.json ç”±æ´¾ç”Ÿæž„å»ºç”Ÿæˆï¼Œç¦æ­¢ä½œä¸º agent/writer å†™å…¥ç›®æ ‡ï¼›è·¯å¾„æ ¡éªŒå¿…é¡»æ‹’ç»ã€‚")
    # 4) non-append-only audit write in an audit module is a hard FAIL.
    if re.search(r"open\([^)\n]*[\"']w(?:b)?[\"']", audit) and re.search(r"audit", audit, re.IGNORECASE):
        line = line_of(audit, re.search(r"open\([^)\n]*[\"']w(?:b)?[\"']", audit).start())
        add_finding(STATUS_FAIL, audit_path, line,
                    "å®¡è®¡å†™å…¥ä½¿ç”¨æˆªæ–­æ¨¡å¼ï¼ˆéž append-onlyï¼‰", "å®¡è®¡å¿…é¡» append-onlyï¼ˆåªè¿½åŠ ã€æ°¸ä¸æ”¹å†™/åˆ é™¤ï¼‰ã€‚")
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
                    f"å›¾è°± agent å·¥å…·å‡ºçŽ° KB ç›´å†™è°ƒç”¨ï¼š{match.group(0)}",
                    "KB å†™å…¥åªèƒ½ç» S10 propose_write + äº§å“ writer + äººå·¥ç¡®è®¤ï¼›agent å·¥å…·å¿…é¡»åªè¯»ã€‚")
            for match in WRITE_TOOL_REG.finditer(text):
                add(result.findings, "RULE-DATA-WRITE", STATUS_FAIL, path, line_of(text, match.start()),
                    f"æ³¨å†Œäº†å†™è¯­ä¹‰çš„å›¾è°±å·¥å…·ï¼š{match.group(1)}",
                    "v1 å›¾è°± agent å·¥å…·å¿…é¡»åªè¯»ï¼›å†™è·¯å¾„èµ° propose_write/äº§å“ writerã€‚")
    if not result.findings:
        result.findings.append(Finding(
            "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_PASS, _rel(tool_roots[0]), None,
            "å›¾è°± agent å·¥å…·æœªè§ KB ç›´å†™/å†™å·¥å…·æ³¨å†Œï¼ˆread-only v1ï¼‰",
            "ä¿æŒåªè¯»ï¼›æœªæ¥å†™è·¯å¾„å¿…é¡»ç» propose_write + writer + äººå·¥ç¡®è®¤ã€‚",
        ))
    result.findings.extend(_write_contract_checks(tool_roots))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-DATA-WRITE", graph_root))
    if js_roots is not None:
        landed, dirty = _frontend_consumes(js_roots, ("propose_write",))
        result.findings.append(Finding(
            "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_PENDING_FRONTEND,
            landed[0] if landed else (dirty[0] if dirty else _rel(js_roots[0])), None,
            "propose_write å·¥å…·å­˜åœ¨ï¼Œä½†å‰ç«¯å†™é“¾è·¯/ç›´å†™æ‹’ç»çš„ç«¯åˆ°ç«¯è¡Œä¸ºå°šæœªéªŒè¯ï¼›è¡Œä¸ºä¿æŒ SKIP(PENDING_FRONTEND)",
            "è¡¥ç«¯åˆ°ç«¯å†™é“¾è·¯ fixtureï¼ˆagent ç›´å†™è¢«æ‹’ + writer/äººå·¥ç¡®è®¤ï¼‰åŽè½¬è¡Œä¸ºæ–­è¨€ï¼›ä¸å¾—ä»…å‡­å·¥å…·å­˜åœ¨ç®— PASSã€‚",
        ))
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
                "EDGE_TYPES å®šä¹‰ä¸å¯è§£æž", "EDGE_TYPES å¿…é¡»æ˜¾å¼ä¸º {contain, reference, extend}ã€‚")
        else:
            values = {v.strip().strip("\"'") for v in match.group(1).split(",") if v.strip()}
            expected = {"EDGE_CONTAIN", "EDGE_REFERENCE", "EDGE_EXTEND"}
            if values != expected:
                add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, edge_types,
                    line_of(text, match.start()),
                    f"EDGE_TYPES ä¸Žå†»ç»“ä¸‰ç±»åž‹ä¸ä¸€è‡´ï¼š{sorted(values)}",
                    "EDGE_TYPES å¿…é¡»æ°ä¸º contain/reference/extendï¼Œç¦æ­¢æ–°å¢ž semantic ç±»åž‹ã€‚")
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
                f"edge schema type.enum ä¸Žå†»ç»“ä¸‰ç±»åž‹ä¸ä¸€è‡´ï¼š{enum}",
                "schema type.enum å¿…é¡»æ°ä¸º contain/reference/extendã€‚")
        if isinstance(enum, list) and any(str(v).lower() == "semantic" for v in enum):
            add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, schema, None,
                "edge schema æŠŠ semantic å½“è¾¹ç±»åž‹", "semantic åªèƒ½æ˜¯ label/contain_kind overlayï¼Œä¸èƒ½è¿› type.enumã€‚")
    if not result.findings:
        result.findings.append(Finding(
            "RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_PASS, _rel(edge_types if edge_types.exists() else graph_root), None,
            "EDGE_TYPES/schema ä¸‰ç±»åž‹ä¸€è‡´ï¼ŒæœªæŠŠ semantic å½“ç±»åž‹",
            "ä¿æŒåªè¯»ï¼›A ç»´åº¦èµ° E_relation(D)ã€‚",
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
                f"å¿…éœ€ fixture/æµ‹è¯•ç¼ºå¤±ï¼š{_rel(path)}",
                "æ¯æ¡è§„åˆ™å¿…é¡»æœ‰é™æ€æœºæ£€ + çœŸæœº fixtureï¼›è¡¥é½åŽå†å£°ç§°è§„åˆ™ PASSã€‚")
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
            f"è§„åˆ™ fixture å°šæœªå»ºç«‹ï¼š{', '.join(missing)}",
            "æŒ‰ dev-rules Â§3 æ³¨å†Œè¡¨è¡¥å››ç±» fixtureï¼ˆæ”¹å/åç§°ä¸€è‡´æ€§/presentation/root edgeï¼‰ã€‚")
    else:
        result.findings.append(Finding(
            "RULE-TEST", RULES["RULE-TEST"], STATUS_PASS, "artifacts/agent/graph-parity-tests/dev-rules-fixtures", None,
            "å››ç±»è§„åˆ™ fixture + å¯æ‰§è¡Œ runner å·²å»ºç«‹ï¼ˆNAME-RENAME / NAME-CONSISTENCY / "
            "PRESENTATION-NO-MEMBERSHIP / ROOT-EDGE-SCOPEï¼‰",
            "ä¿æŒ fixture ä¸Ž runner åŒæ­¥ï¼›æ–°å¢žè§„åˆ™å¿…é¡»è¡¥é™æ€æœºæ£€ + çœŸæœº fixtureã€‚",
        ))
    static_checks = REPO_ROOT / "scripts/verify/check_graph_agent_rules.py"
    pytest_gate = REPO_ROOT / "tests/graph/test_graph_agent_dev_rules.py"
    for path, label in ((static_checks, "ç»Ÿä¸€ checker"), (pytest_gate, "pytest é—¨ç¦")):
        if not path.exists():
            add(result.findings, "RULE-TEST", STATUS_FAIL, path, None,
                f"{label} ç¼ºå¤±ï¼š{_rel(path)}", "ç¬¬ 0 æ­¥å¿…é¡»å…ˆå»º checker + pytest é—¨ç¦ã€‚")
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


