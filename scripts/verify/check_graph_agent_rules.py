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


# ---------------------------------------------------------------- RULE-SCOPE
def check_rule_scope(js_roots: Sequence[Path]) -> RuleResult:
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
    result.findings.append(Finding(
        "RULE-SCOPE", RULES["RULE-SCOPE"], STATUS_SKIP, _rel(js_roots[0]), None,
        "权威 memberships 字段（membership/authority）后端未交付：当前只能借 presentation/contain 近似",
        "后端交付 membership 后，把 root-native/in-scope 判定切到权威字段并启用严格断言。",
    ))
    result.status = STATUS_FAIL if any(f.status == STATUS_FAIL for f in result.findings) else (
        STATUS_PARTIAL if any(f.status == STATUS_PARTIAL for f in result.findings) else STATUS_PASS)
    return result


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


def check_rule_presentation(js_roots: Sequence[Path]) -> RuleResult:
    result = RuleResult("RULE-PRESENTATION", RULES["RULE-PRESENTATION"])
    # FAIL only where presentation actually creates semantics: the membership/root-native/
    # destination builders. Other presentation.groups reads are visual/layout candidates and
    # are reported PARTIAL for manual confirmation (must not be widened to PASS).
    semantic_functions = ("multilevelStationMemberships", "multilevelRootNativeMember",
                          "multilevelResolveDestination")
    presentation_use = re.compile(r"presentation\??\.groups|presentation\??\.subgraph_nodes")
    for root in js_roots:
        for path in _iter_files(root, (".js", ".mjs")):
            text = read_js_code(path)
            covered_spans: list[tuple[int, int]] = []
            for function_name in semantic_functions:
                span = _js_function_block(text, function_name)
                if span is None:
                    continue
                covered_spans.append(span)
                block = text[span[0]:span[1] + 1]
                for match in presentation_use.finditer(block):
                    offset = span[0] + match.start()
                    add(result.findings, "RULE-PRESENTATION", STATUS_FAIL, path, line_of(text, offset),
                        f"{function_name}() 让 presentation 生成语义（{match.group(0)}）",
                        "presentation 只做视觉/布局；membership/根原生/目的地必须来自权威字段或派生 contain。")
            for match in presentation_use.finditer(text):
                if any(span[0] <= match.start() <= span[1] for span in covered_spans):
                    continue
                add(result.findings, "RULE-PRESENTATION", STATUS_PARTIAL, path, line_of(text, match.start()),
                    f"presentation 字段被读取（需确认只作视觉/布局）：{match.group(0)}",
                    "逐一确认该读取不参与 memberships/导航；需要语义时改用权威字段。")
    result.findings.append(Finding(
        "RULE-PRESENTATION", RULES["RULE-PRESENTATION"], STATUS_SKIP, _rel(js_roots[0]), None,
        "权威 memberships/subgraph_ref 后端未交付：presentation->语义的负向断言只能部分启用",
        "后端交付权威字段后，启用 'presentation 不得生成 memberships/导航' 的严格断言。",
    ))
    result.status = STATUS_FAIL if any(f.status == STATUS_FAIL for f in result.findings) else STATUS_PARTIAL
    return result


# ---------------------------------------------------------------- RULE-DATA-WRITE
WRITE_CALL = re.compile(
    r"open\([^)\n]*[\"'](?:w|wb|a)[\"']|\.write_text\(|\.write_bytes\(|\.unlink\(|os\.remove\(|shutil\.rmtree\(")
WRITE_TOOL_REG = re.compile(r"_tool\(\s*[\"'](graph_(?:write|apply|curate|update|delete|propose|import))[\"']")


def check_rule_data_write(tool_roots: Sequence[Path]) -> RuleResult:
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
        "RULE-DATA-WRITE", RULES["RULE-DATA-WRITE"], STATUS_SKIP, _rel(tool_roots[0]), None,
        "S10 propose_write/writer 写路径尚未交付：无法对真实写链路做端到端负向 fixture",
        "写链路交付后补 'agent 直写必须被拒绝' 的端到端 fixture。",
    ))
    result.status = STATUS_FAIL if any(f.status == STATUS_FAIL for f in result.findings) else STATUS_PASS
    return result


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
    result.status = STATUS_FAIL if any(f.status == STATUS_FAIL for f in result.findings) else STATUS_PASS
    return result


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
        "RULE-NO-ID-SPECIAL": REPO_ROOT / "artifacts/agent/verify/graph/dev-rules-rename-fixture.json",
        "RULE-PRESENTATION": REPO_ROOT / "artifacts/agent/verify/graph/dev-rules-presentation-fixture.json",
        "RULE-SCOPE": REPO_ROOT / "artifacts/agent/verify/graph/dev-rules-root-edge-fixture.json",
        "RULE-NAME": REPO_ROOT / "artifacts/agent/verify/graph/dev-rules-name-consistency.json",
    }
    missing = [name for name, path in rule_fixtures.items() if not path.exists()]
    if missing:
        add(result.findings, "RULE-TEST", STATUS_PARTIAL, Path("artifacts/agent/verify/graph"), None,
            f"新增规则真机 fixture 尚未建立：{', '.join(missing)}",
            "按 dev-rules §3 注册表补 4 类 fixture（改名/名称一致性/presentation/root edge）。")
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
            results.append(check_rule_scope(js_roots))
        elif rule == "RULE-ROLE":
            results.append(check_rule_role(js_roots))
        elif rule == "RULE-RETURN":
            results.append(check_rule_return(js_roots))
        elif rule == "RULE-NO-ID-SPECIAL":
            results.append(check_rule_no_id_special(js_roots))
        elif rule == "RULE-PRESENTATION":
            results.append(check_rule_presentation(js_roots))
        elif rule == "RULE-DATA-WRITE":
            results.append(check_rule_data_write([tool_src]))
        elif rule == "RULE-SEMANTIC":
            results.append(check_rule_semantic(graph_src))
        elif rule == "RULE-TEST":
            results.append(check_rule_test(js_roots))
        else:
            raise ValueError(f"unknown rule: {rule}")

    summary = {STATUS_PASS: 0, STATUS_FAIL: 0, STATUS_PARTIAL: 0, STATUS_SKIP: 0}
    for result in results:
        for finding in result.findings:
            summary[finding.status] = summary.get(finding.status, 0) + 1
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
        },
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
