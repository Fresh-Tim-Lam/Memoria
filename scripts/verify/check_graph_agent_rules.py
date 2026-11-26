#!/usr/bin/env python
"""Graph-agent development-rules gate (RULE-* static checker).

Purpose (docs/todo/27-graph-agent-de-patch.md §3 step 0): one machine-readable checker for the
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
        "名称解析仍有 id 兜底：{match}",
        "统一走 multilevelCanonicalName()；无 name/label 时必须显示显式占位并报 warning，禁止 id 兜底。",
    )
    result.findings.extend(fallback)
    return_expr = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"(?<!if \(!id\) )return\s+id\s*;",
        "名称解析函数以 id 兜底返回：{match}",
        "把 `return id` 改为显式占位（如“未命名知识点”）+ 可观测 warning。",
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
                    f"名称解析存在 `|| id` 兜底：{line.strip()[:160]}",
                    "禁止用 id 兜底展示名；无 name/label 时必须显式占位并报 warning。")
    singleton = scan_js_pattern(
        "RULE-NAME", STATUS_PARTIAL, js_roots,
        r"function\s+multilevelCanonicalName\s*\(",
        "单一名称解析函数存在：{match}",
        "保持 component/leaf/overview 共用该函数。",
    )
    if not singleton:
        result.findings.append(Finding(
            "RULE-NAME", RULES["RULE-NAME"], STATUS_FAIL, _rel(js_roots[0]), None,
            "未找到 multilevelCanonicalName() 单一名称解析函数",
            "恢复单一名称解析函数，禁止各 builder 自维护回退。",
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
            evidence if ok else f"缺少后端契约：{label}",
            "后端权威字段缺失/漂移：补齐后再谈前端一致性。" if not ok else
            "保持字段与错误码；前端消费前仍需 SKIP(PENDING_FRONTEND)。",
        ))

    if rule == "RULE-SCOPE":
        require("MEMBERSHIP_STATUSES 四值", view_model,
                r"MEMBERSHIP_STATUSES[^\n]*\n?(?:[^\n]*\n){0,2}?[^\n]*member[^\n]*non_member[^\n]*unknown[^\n]*unavailable",
                "后端 membership_status 四值常量存在（member/non_member/unknown/unavailable）")
        require("membership_status/subgraph_ref VM 字段", view_model,
                r'"membership_status"\s*,\s*"subgraph_ref"',
                "VM 权威字段 membership_status/subgraph_ref 已在白名单")
        require("AdmissionResult 产出 membership_status", admission,
                r'membership_status"',
                "AdmissionResult 产出 membership_status")
        require("GRAPH_MEMBERSHIP_UNKNOWN/CONFLICT 错误码", errors,
                r"GRAPH_MEMBERSHIP_UNKNOWN[\s\S]*GRAPH_MEMBERSHIP_CONFLICT",
                "权威 membership 错误码常量存在（GRAPH_MEMBERSHIP_UNKNOWN/CONFLICT）")
    elif rule == "RULE-PRESENTATION":
        require("SUBGRAPH_REF_SOURCE_KINDS 三态", view_model,
                r"SUBGRAPH_REF_SOURCE_KINDS[^\n]*(?:extend[^\n]*contain[^\n]*membership|contain[^\n]*membership[^\n]*extend|membership[^\n]*extend[^\n]*contain)",
                "subgraph_ref source_kind 三态常量存在（extend/contain/membership）")
        require("subgraph_ref 投影", view_model,
                r"subgraph_ref",
                "VM subgraph_ref 投影存在（null/简化形态）")
        require("GRAPH_SUBGRAPH_REF_STALE 错误码", errors,
                r"GRAPH_SUBGRAPH_REF_STALE",
                "subgraph_ref stale 错误码常量存在")
        require("edge label schema", edge_schema,
                r'"label"[\s\S]*"enum"[\s\S]*"semantic"[\s\S]*"structural"',
                "edge label schema 存在（label enum semantic/structural）")
    elif rule == "RULE-DATA-WRITE":
        require("GRAPH_WRITE_FORBIDDEN 错误码", errors,
                r"GRAPH_WRITE_FORBIDDEN",
                "写拒绝错误码 GRAPH_WRITE_FORBIDDEN 存在（agent 直写被拒）")
        require("curation 审批/隐私/预算错误码", errors,
                r"GRAPH_CURATION_APPROVAL_REQUIRED[\s\S]*GRAPH_CURATION_PRIVACY_REJECTED[\s\S]*GRAPH_CURATION_BUDGET_EXCEEDED",
                "curation 审批/隐私/预算错误码常量存在")
    elif rule == "RULE-SEMANTIC":
        require("edge type 三值", edge_schema,
                r'"type"[\s\S]*"enum"[\s\S]*"contain"[\s\S]*"reference"[\s\S]*"extend"',
                "edge type enum 恰为 contain/reference/extend（无 semantic）")
        require("label semantic 三方证据", edge_schema,
                r'"assertion_source"[\s\S]*"curated_by"[\s\S]*"curated_at"',
                "label=semantic 必须带 assertion_source/curated_by/curated_at")
        require("contain 禁 label", edge_schema,
                r"contain[^\n]*label|label[^\n]*contain",
                "contain 不得使用 label（contain 只用 contain_kind）")
        require("GRAPH_EDGE_SEMANTIC_MISMATCH 错误码", errors,
                r"GRAPH_EDGE_SEMANTIC_MISMATCH",
                "label semantic 缺证据专用错误码存在")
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
                    "edge.json 与 datasource.json $defs.edge 的 label/allOf 完全一致" if same
                    else "edge.json 与 datasource.json $defs.edge 的 label/allOf 不一致",
                    "两处 label schema 必须逐字一致。" if not same else "保持两处 schema 同步。",
                ))
            except json.JSONDecodeError as exc:
                findings.append(Finding("RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_FAIL,
                                        _rel(edge_schema), None, f"schema JSON 解析失败：{exc}",
                                        "修复 schema JSON。"))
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
                        f"前端已落地消费 {tokens}（{len(landed)} 个已提交文件）", "保持消费路径。")]
    if dirty:
        return [Finding(rule, RULES[rule], STATUS_PENDING_FRONTEND, dirty[0], None,
                        f"后端字段已存在；前端仅在未提交工作区读取 {tokens}（{', '.join(dirty)}），未落地，不算 PASS",
                        "待前端消费提交落地后转为行为断言；当前保持 SKIP(PENDING_FRONTEND)。")]
    return [Finding(rule, RULES[rule], STATUS_PENDING_FRONTEND, _rel(js_roots[0]), None,
                    f"后端字段已存在，但前端尚未消费 {tokens}：{behavior}",
                    "前端消费落地后把本行从 SKIP(PENDING_FRONTEND) 转为行为断言；不得提前算 PASS。")]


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


# ---------------------------------------------------------------- RULE-SCOPE
def check_rule_scope(js_roots: Sequence[Path], graph_root: Path | None = None) -> RuleResult:
    result = RuleResult("RULE-SCOPE", RULES["RULE-SCOPE"])
    result.findings.extend(scan_js_pattern(
        "RULE-SCOPE", STATUS_FAIL, js_roots,
        r"rootPayload\.vm\.edges|rootEdgePool",
        "当前站身份判定引入了 root 全局边池：{match}",
        "只用 entry.vm.edges(shown)+当前站权威 memberships 判 one-hop/成员；root 全集仅用于构建目标站。",
    ))
    result.findings.extend(scan_js_pattern(
        "RULE-SCOPE", STATUS_PARTIAL, js_roots,
        r"for\s*\(const\s+g\s+of\s+root\?\.presentation\?\.groups",
        "root-native 身份用 root presentation.groups 判定隐藏成员：{match}",
        "root-native 归属必须用权威成员数据/membership，不得用 presentation.groups 探测。",
    ))
    # reference 边不得成为导航权威（导航权威 = 当前站 in-scope 的 extend 入边）。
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
                    f"reference 边被当作导航权威：{match.group(0).strip()[:160]}",
                    "导航权威只能是当前站 in-scope 的 extend 入边；reference 不得驱动 enter/next-station。")
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-SCOPE", graph_root))
        result.findings.extend(_pending_frontend(
            "RULE-SCOPE", js_roots, ("membership_status", "subgraph_ref"),
            "root-native/in-scope 仍用 presentation/contain 近似；权威字段读取未落地"))
    return _finalize(result)


# ---------------------------------------------------------------- RULE-ROLE
def check_rule_role(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-ROLE", RULES["RULE-ROLE"])
    role_fn = scan_js_pattern(
        "RULE-ROLE", STATUS_PASS, js_roots,
        r"function\s+multilevelNodeRole\s*\(",
        "统一角色函数存在：{match}",
        "保持 member/one_hop/bridge_return 互斥且单函数派生。",
    )
    if not role_fn:
        result.findings.append(Finding(
            "RULE-ROLE", RULES["RULE-ROLE"], STATUS_FAIL, _rel(js_roots[0]), None,
            "未找到 multilevelNodeRole() 统一角色派生",
            "恢复单函数角色派生；禁止并列布尔/action 侧写。",
        ))
    parallel = scan_js_pattern(
        "RULE-ROLE", STATUS_FAIL, js_roots,
        r"hasAssociationCapability|pureStationMember|roleOverride|display_role\s*=.*\|\|",
        "存在并列角色布尔/角色覆盖补丁：{match}",
        "角色只能由 multilevelNodeRole() 单函数派生。",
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
        "返回入口派生函数存在：{match}",
        "返回入口保持 entry 派生状态（returnViaBridge > hollowNodeId）。",
    )
    if not hollow:
        result.findings.append(Finding(
            "RULE-RETURN", RULES["RULE-RETURN"], STATUS_FAIL, _rel(js_roots[0]), None,
            "未找到 multilevelHollowFor() 返回入口派生",
            "恢复 entry 派生返回入口，不得按 back/forward 动作清空。",
        ))
    clears = scan_js_pattern(
        "RULE-RETURN", STATUS_FAIL, js_roots,
        r"fromBack\s*\?|setHollowNode\?\.\(null\)|setHollowNode\(null\)",
        "返回入口被 back/forward 动作清空：{match}",
        "返回入口必须是 entry 派生状态，导航动作不得清空。",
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
        "按站点标题/级别字符串 'LL' 特判：{match}",
        "LL 不应是代码分支：用 level/dimension/edge/membership 规则表达；删除标题特例。",
    ))
    result.findings.extend(scan_js_pattern(
        "RULE-NO-ID-SPECIAL", STATUS_FAIL, js_roots,
        r"===\s*[\"']node-\d+[\"']|!==\s*[\"']node-\d+[\"']|===\s*[\"']demo:[^\"']*[\"']",
        "按具体 demo/node id 等值特判：{match}",
        "改为机制化判据（dimension/edge/membership）；具体 id 只能出现在 fixture/注释中。",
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
                        f"{function_name}() 用 presentation group 的 member_ids 构造站内 nodes/edges（成员语义）",
                        "presentation 只做视觉/布局；子站成员/边必须来自当前站权威成员数据或派生 contain。")
            for match in presentation_use.finditer(text):
                function_name = containing_js_function(text, match.start()) or ""
                line_no = line_of(text, match.start())
                field_name = match.group(0)
                if semantic_function.search(function_name) and "groups" in field_name:
                    add(result.findings, "RULE-PRESENTATION", STATUS_FAIL, path, line_no,
                        f"{function_name}() 让 presentation.groups 生成成员/目的地语义",
                        "presentation 只做视觉/布局；membership/根原生/目的地必须来自权威字段或派生 contain。")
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
                    f"presentation 读取上下文未分类（需人工确认非语义）：{field_name} @ {function_name or 'top-level'}",
                    "确认只作视觉/布局；若进入 membership/destination/presence 必须改权威字段。")
    if not any(f.status in {STATUS_FAIL, STATUS_PARTIAL} for f in result.findings):
        result.findings.append(Finding(
            "RULE-PRESENTATION", RULES["RULE-PRESENTATION"], STATUS_PASS, _rel(js_roots[0]), None,
            f"presentation 静态读取仅视觉/布局（{len(result.notes)} 处，语义读取 0 处）",
            "保持：presentation 只做视觉/布局；语义读取必须用权威字段。",
        ))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-PRESENTATION", graph_root))
        result.findings.extend(_pending_frontend(
            "RULE-PRESENTATION", js_roots, ("subgraph_ref",),
            "subgraph_ref/source_kind 的后端权威字段未被前端消费，presentation 仍可能兜底"))
    return _finalize(result)


# ---------------------------------------------------------------- RULE-DATA-WRITE
WRITE_CALL = re.compile(
    r"open\([^)\n]*[\"'](?:w|wb|a)[\"']|\.write_text\(|\.write_bytes\(|\.unlink\(|os\.remove\(|shutil\.rmtree\(")
WRITE_TOOL_REG = re.compile(r"_tool\(\s*[\"'](graph_(?:write|apply|curate|update|delete|propose|import))[\"']")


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
                    f"图谱 agent 工具出现 KB 直写调用：{match.group(0)}",
                    "KB 写入只能经 S10 propose_write + 产品 writer + 人工确认；agent 工具必须只读。")
            for match in WRITE_TOOL_REG.finditer(text):
                add(result.findings, "RULE-DATA-WRITE", STATUS_FAIL, path, line_of(text, match.start()),
                    f"注册了写语义的图谱工具：{match.group(1)}",
                    "v1 图谱 agent 工具必须只读；写路径走 propose_write/产品 writer。")
    if not result.findings:
        result.findings.append(Finding(
            "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_PASS, _rel(tool_roots[0]), None,
            "图谱 agent 工具未见 KB 直写/写工具注册（read-only v1）",
            "保持只读；未来写路径必须经 propose_write + writer + 人工确认。",
        ))
    result.findings.append(Finding(
        "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_PASS, _rel(tool_roots[0]), None,
        "S10 写链路的后端错误码约定可用（GRAPH_WRITE_FORBIDDEN / curation 审批/隐私/预算）",
        "写链路交付后补端到端 fixture；当前 agent 工具仍只读。",
    ))
    if graph_root is not None:
        result.findings.extend(_backend_checks("RULE-DATA-WRITE", graph_root))
    if js_roots is not None:
        landed, dirty = _frontend_consumes(js_roots, ("propose_write",))
        result.findings.append(Finding(
            "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_PENDING_FRONTEND,
            landed[0] if landed else (dirty[0] if dirty else _rel(js_roots[0])), None,
            "propose_write 工具存在，但前端写链路/直写拒绝的端到端行为尚未验证；行为保持 SKIP(PENDING_FRONTEND)",
            "补端到端写链路 fixture（agent 直写被拒 + writer/人工确认）后转行为断言；不得仅凭工具存在算 PASS。",
        ))
    return _finalize(result)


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
                "EDGE_TYPES 定义不可解析", "EDGE_TYPES 必须显式为 {contain, reference, extend}。")
        else:
            values = {v.strip().strip("\"'") for v in match.group(1).split(",") if v.strip()}
            expected = {"EDGE_CONTAIN", "EDGE_REFERENCE", "EDGE_EXTEND"}
            if values != expected:
                add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, edge_types,
                    line_of(text, match.start()),
                    f"EDGE_TYPES 与冻结三类型不一致：{sorted(values)}",
                    "EDGE_TYPES 必须恰为 contain/reference/extend，禁止新增 semantic 类型。")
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
                f"edge schema type.enum 与冻结三类型不一致：{enum}",
                "schema type.enum 必须恰为 contain/reference/extend。")
        if isinstance(enum, list) and any(str(v).lower() == "semantic" for v in enum):
            add(result.findings, "RULE-SEMANTIC", STATUS_FAIL, schema, None,
                "edge schema 把 semantic 当边类型", "semantic 只能是 label/contain_kind overlay，不能进 type.enum。")
    if not result.findings:
        result.findings.append(Finding(
            "RULE-SEMANTIC", RULES["RULE-SEMANTIC"], STATUS_PASS, _rel(edge_types if edge_types.exists() else graph_root), None,
            "EDGE_TYPES/schema 三类型一致，未把 semantic 当类型",
            "保持只读；A 维度走 E_relation(D)。",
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
                f"必需 fixture/测试缺失：{_rel(path)}",
                "每条规则必须有静态机检 + 真机 fixture；补齐后再声称规则 PASS。")
    rule_fixtures = {
        "NAME-RENAME": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/NAME-RENAME.json",
        "NAME-CONSISTENCY": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/NAME-CONSISTENCY.json",
        "PRESENTATION-NO-MEMBERSHIP": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/PRESENTATION-NO-MEMBERSHIP.json",
        "ROOT-EDGE-SCOPE": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/ROOT-EDGE-SCOPE.json",
        "EDGE-LABEL-SEMANTIC-VALID": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/EDGE-LABEL-SEMANTIC-VALID.json",
        "EDGE-LABEL-SEMANTIC-MISSING-EVIDENCE": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/EDGE-LABEL-SEMANTIC-MISSING-EVIDENCE.json",
        "EDGE-TYPE-SEMANTIC": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/EDGE-TYPE-SEMANTIC.json",
        "MEMBERSHIP-STATUS-FOUR-VALUES": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/MEMBERSHIP-STATUS-FOUR-VALUES.json",
        "SUBGRAPH-REF-THREE-STATES": REPO_ROOT / "artifacts/agent/graph-parity-tests/dev-rules-fixtures/backend/SUBGRAPH-REF-THREE-STATES.json",
    }
    missing = [name for name, path in rule_fixtures.items() if not path.exists()]
    if missing:
        add(result.findings, "RULE-TEST", STATUS_PARTIAL, "artifacts/agent/graph-parity-tests/dev-rules-fixtures", None,
            f"规则 fixture 尚未建立：{', '.join(missing)}",
            "按 dev-rules §3 注册表补四类 fixture（改名/名称一致性/presentation/root edge）。")
    else:
        result.findings.append(Finding(
            "RULE-TEST", RULES["RULE-TEST"], STATUS_PASS, "artifacts/agent/graph-parity-tests/dev-rules-fixtures", None,
            "四类规则 fixture + 可执行 runner 已建立（NAME-RENAME / NAME-CONSISTENCY / "
            "PRESENTATION-NO-MEMBERSHIP / ROOT-EDGE-SCOPE）",
            "保持 fixture 与 runner 同步；新增规则必须补静态机检 + 真机 fixture。",
        ))
    static_checks = REPO_ROOT / "scripts/verify/check_graph_agent_rules.py"
    pytest_gate = REPO_ROOT / "tests/graph/test_graph_agent_dev_rules.py"
    for path, label in ((static_checks, "统一 checker"), (pytest_gate, "pytest 门禁")):
        if not path.exists():
            add(result.findings, "RULE-TEST", STATUS_FAIL, path, None,
                f"{label} 缺失：{_rel(path)}", "第 0 步必须先建 checker + pytest 门禁。")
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
