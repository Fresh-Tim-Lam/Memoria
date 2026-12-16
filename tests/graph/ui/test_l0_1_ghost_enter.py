# -*- coding: utf-8 -*-
"""L0_1 折叠容器 → 子图 backgroundGhost 回归（task-391 rev12，真机 CDP）。

动机（Lead 真机复核发现的回归）：父视图把 container 组折叠成簇节点后，成员是 hidden、
不在 `captureViewState().positions` 里；`enterMultigroup` 旧逻辑只用成员质心算幽灵位置
⇒ `backgroundGhost=null`，进入子图后画布只剩子图 KP，没有 A/跨层线/可拖簇节点。

本测试跑真实应用页面（项目标准 harness + 真实 Edge + CDP 受信任输入）：
  1) 父视图断言只有折叠簇节点、无成员 node-001；
  2) 真实点击簇节点进入子图；
  3) 断言 child view `getPositions()` 同时有 `node-001` 与 `ghost:A`；
  4) 拖 KP → ghost 位移 &gt; 0；拖 ghost → KP 位移 &gt; 0；全程单画布。

依赖：node + msedge（无则 skip，不阻塞 `pytest tests/graph`）。
证据：`artifacts/agent/verify/graph/l0-1-ghost-realapp.json`。
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SURFACE = ROOT / "scripts" / "benchmark" / "surface"
DEMO_KB = HERE / "fixtures" / "demo-kb-l0x"
SCENARIO = HERE / "l0_1_ghost_enter.test.mjs"
EVIDENCE_OUT = ROOT / "artifacts" / "agent" / "verify" / "graph" / "l0-1-ghost-realapp.json"
EVIDENCE_SHOT = ROOT / "artifacts" / "agent" / "verify" / "graph" / "l0-1-drillbar-no-back.png"
EVIDENCE_SHOT_DEMO = ROOT / "artifacts" / "agent" / "verify" / "graph" / "l0-x-clusters-demo.png"
EVIDENCE_SHOT_CHILD = ROOT / "artifacts" / "agent" / "verify" / "graph" / "l0-1-child-bg-ghosts.png"
EVIDENCE_SHOT_NODE_SUB = ROOT / "artifacts" / "agent" / "verify" / "graph" / "l0-1-node-subgraph.png"
EDGE_CANDIDATES = [
    os.environ.get("MEMORIA_EDGE"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def _find_edge() -> str | None:
    for p in EDGE_CANDIDATES:
        if p and Path(p).is_file():
            return p
    return None


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _load_run_probe():
    spec = importlib.util.spec_from_file_location("memoria_run_probe_l01", str(SURFACE / "run_probe.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.skipif(_find_edge() is None, reason="无 msedge，跳过 L0_1 真机回归")
@pytest.mark.skipif(os.environ.get("MEMORIA_SKIP_L0_1_REALAPP") == "1", reason="显式跳过 L0_1 真机回归")
def test_l0_1_enter_group_keeps_background_ghost() -> None:
    assert DEMO_KB.is_dir(), f"缺少 demo KB：{DEMO_KB}"
    tag = "l0_1_probe_%d" % os.getpid()
    work_kb = ROOT / "artifacts" / "_l0_1_probe_kb_" / tag
    cfg_dir = ROOT / "artifacts" / "_l0_1_probe_config_" / tag
    raw_out = ROOT / "artifacts" / "_l0_1_probe_" / (tag + ".json")
    shutil.rmtree(work_kb, ignore_errors=True)
    shutil.rmtree(cfg_dir, ignore_errors=True)
    work_kb.parent.mkdir(parents=True, exist_ok=True)
    cfg_dir.mkdir(parents=True, exist_ok=True)
    # 2026-12-16（0.4.19）：本测试只验折叠簇→子图 backgroundGhost，不是"首次启动引导"。
    # 应用现在会在「base_url 为空」时于首屏 ready 后弹原生 <dialog>（model-setup）；它作为 modal 把背景置为
    # inert，真实 CDP 点击会被弹窗/遮罩吞掉（本测试开头"侧栏折叠则点按钮展开"的点击会被吞 ⇒ 侧栏宽度 0
    # ⇒ 图谱宿主 0 宽 ⇒ renderer 永远没有 positions）。
    # 按「base_url 存在但无 key（本地模型）」预置 agent.json ⇒ 按产品规则不弹窗（不关/不改产品逻辑）。
    (cfg_dir / "agent.json").write_text(
        json.dumps({"base_url": "http://127.0.0.1:9/v1"}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    raw_out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(DEMO_KB, work_kb)
    os.environ["MEMORIA_CONFIG_DIR"] = str(cfg_dir)
    port = _free_port()
    bottle = None
    try:
        rp = _load_run_probe()
        harness = rp.load_harness(work_kb, port)
        import bottle as bottle_mod  # noqa: PLC0415  (延迟导入：无 bottle 时由门禁环境保证)
        bottle = bottle_mod
        threading.Thread(
            target=bottle.run,
            kwargs=dict(app=harness.app, host="127.0.0.1", port=port, quiet=True),
            daemon=True,
        ).start()
        assert rp.wait_port(port), "harness 未在 20s 内就绪"
        raw_shot = raw_out.with_suffix(".png")
        raw_shot_parent = raw_out.with_name(raw_out.stem + "-demo.png")
        raw_shot_child = raw_out.with_name(raw_out.stem + "-child-bg.png")
        raw_shot_node_sub = raw_out.with_name(raw_out.stem + "-node-sub.png")
        cmd = [
            "node", str(SCENARIO), "--url", "http://127.0.0.1:%d/" % port,
            "--out", str(raw_out), "--shot", str(raw_shot),
            "--shot-parent", str(raw_shot_parent),
            "--shot-child-bg", str(raw_shot_child),
            "--shot-node-subgraph", str(raw_shot_node_sub),
        ]
        cp = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, timeout=240)
        assert raw_out.is_file(), f"探针未产出 JSON。stdout={cp.stdout[-2000:]}\nstderr={cp.stderr[-3000:]}"
        payload = json.loads(raw_out.read_text(encoding="utf-8"))
        EVIDENCE_OUT.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(raw_out, EVIDENCE_OUT)
        if raw_shot.is_file():
            shutil.copyfile(raw_shot, EVIDENCE_SHOT)
        if raw_shot_parent.is_file():
            shutil.copyfile(raw_shot_parent, EVIDENCE_SHOT_DEMO)
        if raw_shot_child.is_file():
            shutil.copyfile(raw_shot_child, EVIDENCE_SHOT_CHILD)
        if raw_shot_node_sub.is_file():
            shutil.copyfile(raw_shot_node_sub, EVIDENCE_SHOT_NODE_SUB)
        assert payload.get("verdict") == "PASS", (
            "L0_1 demo/子图回归失败：\n%s" % json.dumps(payload, ensure_ascii=False, indent=2)[-4000:]
        )
        checks = payload.get("checks") or {}
        for key in (
            "demoFourClusters",
            "demoClusterLabelsClean",
            "demoKp002Visible",
            "demoHubKpsVisible",
            "demoPresentationLinks",
            "expandAllSingleL01",
            "childBackgroundGhosts",
            "childBackgroundNoLabels",
            "childBackgroundWhiteGlow",
            "childBackgroundDepthDecay",
            "childBackgroundEdges",
            "childHubStation",
            "parentL01Members5",
            "bgNodesParticipateInForce",
            "backClearsBackground",
            "parentOnlyCollapsedCluster",
            "childHasNode001AndGhost",
            "ghostConnectorDrawn",
            "drillbarOnlyCrumbsNoBack",
            "textNotSelectable",
            "dragKpMovedGhost",
            "dragGhostMovedKp",
            "nodeSubgraphScene",
            "nodeSubgraphNoBackground",
            "nodeSubgraphLinkPanel",
            "nodeSubgraphReturn",
            "singleCanvas",
        ):
            assert checks.get(key) is True, f"L0_1 幽灵回归 check 失败：{key}"
    finally:
        shutil.rmtree(work_kb, ignore_errors=True)
        shutil.rmtree(cfg_dir, ignore_errors=True)
        shutil.rmtree(raw_out.parent, ignore_errors=True)


RENDERER = ROOT / "src" / "memoria" / "ui" / "static" / "app" / "js" / "graph-multilevel" / "renderer-adapter.js"


def _presentation_link_body() -> str:
    src = RENDERER.read_text(encoding="utf-8")
    start = src.index("_drawPresentationLinks(ctx)")
    end = src.index("_draw() {", start)
    return src[start:end]


def test_presentation_links_are_layout_hints_not_semantic_edges() -> None:
    """graph-agent-intent2：presentation links 只作布局提示，不能画语义裸线。

    VM 数据边是类型/方向唯一权威；匹配到 VM 边 ⇒ 只由 drawDirectedEdge 画；
    未匹配且 kind=structure/container 的 group↔KP 才允许画中性蓝实线结构提示；
    结构提示无箭头、不进 _edgeList，kind 不得覆盖 VM edge type。
    """
    body = _presentation_link_body()
    assert "vmPairs.has(key)" in body and "continue;" in body
    assert 'kind !== "structure"' in body and 'kind !== "container"' in body
    assert "isGroupNode" in body and "isKpNode" in body
    assert "groupRelation" in body
    assert "rgba(88,166,255,0.55)" in body
    assert "ctx.setLineDash([])" in body
    assert "ctx.moveTo" in body and "ctx.lineTo" in body and "ctx.stroke()" in body
    assert "EDGE_COLORS" not in body
    assert "const type = kind" not in body
    assert "EDGE_DASH" not in body
    assert "presentationLinkBareDraws" in body
    assert "presentationHintDraws" in body
    assert "presentationLinkMatchedVm" in body
    assert "_edgeList" in body
    assert "vmPairs.set" in body


def test_vm_data_edges_remain_the_only_directed_semantic_edges() -> None:
    src = RENDERER.read_text(encoding="utf-8")
    assert "drawDirectedEdge(" in src
    assert "EDGE_COLORS[edge.type] || EDGE_COLORS.reference" in src
    assert "EDGE_DASH[edge.type] || []" in src
    start = src.index("_hoverNeighbors() {")
    end = src.index("_paintGalaxyNode", start)
    body = src[start:end]
    assert "this._edgeList" in body
    assert "this._presentation" not in body


def test_empty_presentation_group_does_not_materialize_as_clickable_cluster() -> None:
    """2026-11-26：空 demo 容器（如 L_ASSOC）只能按通用 materialize 规则消失/降级，
    不得按具体 group id 写特例，也不得进入 pick/statistics。
    """
    renderer = RENDERER.read_text(encoding="utf-8")
    scene_path = ROOT / "src/memoria/ui/static/app/js/graph-multilevel/render-scene.js"
    scene = scene_path.read_text(encoding="utf-8")
    assert "L_ASSOC" not in renderer
    assert "L_ASSOC" not in scene
    assert "demo:L_ASSOC" not in renderer
    assert "_presentationGroupLinks" in renderer
    assert "groupMaterializeSkipped" in renderer
    assert 'render_kind: scaffold ? "group-scaffold" : "group"' in renderer
    assert 'node.renderKind === "group-scaffold"' in renderer
    assert "group.materialize === false" in scene
    assert "this.materialize = spec.materialize !== false" in scene
    assert 'hitPolicy: group.render_kind === "group-scaffold" ? "none" : "drill"' in scene
    assert "renderKind: group.render_kind" in scene


def test_hover_highlight_is_separate_overlay_and_has_exit_logic() -> None:
    """2026-11-26：边高亮只由 hover 驱动；click 不驱动；hover 退出逻辑完整。"""
    src = RENDERER.read_text(encoding="utf-8")
    assert 'hoverHighlight: "rgba(88,166,255,0.22)"' in src
    assert "hoverHighlightWidth: 6" in src
    assert "this._hoverEdgeId = null" in src
    assert "const hoverNodeIncident = !!hoverNodeId" in src
    assert "const hoverEdge = !!hoverEdgeId && edge.id === hoverEdgeId;" in src
    assert "this._hoverHighlightDraws += 1" in src
    assert "hoverHighlightDraws: this._hoverHighlightDraws || 0" in src
    # click/selection 不得参与边高亮
    assert "const highlightIncident = incident || selectionIncident || groupIncident;" not in src
    assert "selectionHighlightDraws" not in src
    # hover 退出：pointerleave / render / update / reset / resize 都清除
    assert "pointerleave" in src
    assert "clearHover()" in src
    assert "this.clearHover();\n      this._camera = { x: 0, y: 0, scale: 1 };" in src
    assert "render(container, vm, opts = {}) {\n      if (this._disposed) fail(\"GRAPH_INTERNAL\", \"Renderer 已 dispose\");\n      this.clearHover();" in src
    assert "update(vm, opts) {\n      opts = opts || {};\n      if (this._disposed) fail(\"GRAPH_INTERNAL\", \"Renderer 已 dispose\");\n      this.clearHover();" in src
    assert "_onContainerResize() {\n      this.clearHover();" in src
    # FE-F-7：hover 只能叠加 overlay；不得 dim 非相邻数据边或改 base alpha/width
    assert "const hoverActive = !!(hoverNodeId || hoverEdgeId);" not in src
    assert "const dim = edge.type === \"extend\" ? false : (hoverActive && !highlighted);" not in src
    assert "const alpha = dim ? VISUAL.edgeAlphaDim" not in src
    assert "const alpha = edge.type === \"extend\" ? 0.95 : VISUAL.edgeAlpha;" in src
    assert "const lineWidth = edge.type === \"extend\" ? 2.4 : VISUAL.edgeWidth;" in src


def test_group_render_kind_and_materialize_hint_are_generic() -> None:
    """rev66：renderer 只消费 app 提供的通用 group 元数据，不硬编码 group 类型/id。"""
    src = RENDERER.read_text(encoding="utf-8")
    assert 'render_kind: g.render_kind == null ? "" : String(g.render_kind)' in src
    assert 'materialize_hint: typeof g.materialize_hint === "boolean" ? g.materialize_hint : null' in src
    assert "g.materialize_hint !== false" in src
    assert "hasProjectionAuthority" in src
    assert "materialize_hint === false" in src
    assert "scaffoldCandidate" in src
    assert "group-scaffold" in src
    assert "L_ASSOC" not in src
    assert 'render_kind: "group",' not in src



