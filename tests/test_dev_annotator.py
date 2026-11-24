"""dev-annotator 回归：outline 必须挂在 shadow root 内。

历史 bug（2026-11-13）：`.outline` 的样式只定义在 shadow `<style>` 里，却把
outline append 到 `document.body` ⇒ 样式不生效，hover 时变成普通块级元素，
每次点选都让页面高度 +30px、内容下移，严重时整窗黑屏。
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANNOTATOR = ROOT / "tools" / "dev-annotator" / "annotator.js"


def test_outline_lives_in_shadow_root_not_body() -> None:
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "root.appendChild(outline)" in src
    assert "document.body || document.documentElement).appendChild(outline)" not in src


def test_ensure_mounted_restores_outline_into_shadow_root() -> None:
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "if (!outline.isConnected) root.appendChild(outline);" in src


def test_graph_annotations_capture_node_id_and_world_point() -> None:
    """2026-11-15：批注板必须能把 canvas 点选映射到图谱节点。"""
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "function graphCaptureAt(e)" in src
    assert "renderer._screenToWorld(canvasPoint.x, canvasPoint.y)" in src
    assert "renderer._scene.pick(world.x, world.y)" in src
    assert "node_id: hit ? String(hit.id) : null" in src
    assert "world_point: { x: world.x, y: world.y }" in src
    assert "graph: state.pending.graph || null" in src


def test_graph_annotation_markers_follow_world_point() -> None:
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "function graphMarkerPos(item)" in src
    assert "renderer._worldToScreen(Number(g.world_point.x), Number(g.world_point.y))" in src
    assert "const graphPos = graphMarkerPos(anchor);" in src


def test_trajectory_mode_does_not_swallow_graph_interaction() -> None:
    """2026-11-24：轨迹模式只旁路记录，不吞掉图谱点击/导航事件。"""
    src = ANNOTATOR.read_text(encoding="utf-8")
    traj = src.index("if (state.mode === 'trajectory') {")
    prevent = src.index("e.preventDefault();", traj)
    assert "return;" in src[traj:prevent]
    assert "只“旁路记录”，不吞掉事件" in src


def test_trajectory_annotations_share_the_point_list() -> None:
    """2026-11-24：轨迹类型与点选类型共用同一个批注列表。"""
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "type: x.type || 'point'" in src
    assert "mode: 'off'" in src
    assert "function startTrajectory()" in src
    assert "function finishTrajectory()" in src
    assert "state.pending.type === 'trajectory' ? 'trajectory' : 'point'" in src
    assert "points: state.pending.type === 'trajectory' ? (state.pending.points || []) : null" in src
    assert "Alt+Shift+T" in src
    assert "轨迹（${points.length} 点）" in src
    assert "marker.traj" in src


def test_save_strips_el_before_bridge_and_never_aborts_ui() -> None:
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "function stripAnnotatorEls(" in src
    assert "if (key === \"el\") continue;" in src
    assert "dev_annotation_write(clean)" in src
    assert "dev_annotation_write(state.items)" not in src
    # 同步 bridge 抛错 / Promise reject 都必须被吞掉（仅 warn）
    assert "backend annotation write failed" in src
    assert "backend annotation write rejected" in src
    # persist 失败也必须执行 closeEditor + renderList
    save = src.index("function save()")
    save_end = src.index("function removeItem", save)
    body = src[save:save_end]
    assert "try {" in body and "persist();" in body
    assert "closeEditor();" in body and "renderList();" in body


def test_strip_annotator_els_runtime_removes_dom_and_trajectory_points() -> None:
    """行为验证：直接 require annotator.js 的纯函数，确认 el 被递归剥离。"""
    script = """
const { stripAnnotatorEls } = require(%s);
function El() {}
if (typeof Element === 'undefined') global.Element = El;
const el = new El();
const items = [
  { id: 'p', selector: '#a', el, rect: { left: 1 }, graph: { node_id: 'kp-1' } },
  { id: 't', type: 'trajectory', points: [
      { selector: '#b', el, graph: { node_id: 'kp-2' } },
      { selector: '#c', graph: null }
  ] }
];
const clean = stripAnnotatorEls(items);
const text = JSON.stringify(clean);
process.stdout.write(text);
if (text.includes('"el"')) process.exit(2);
""" % json.dumps(str(ANNOTATOR))
    proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data[0]["selector"] == "#a" and data[0]["graph"]["node_id"] == "kp-1"
    assert "el" not in data[0]
    assert data[1]["points"][0]["selector"] == "#b"
    assert data[1]["points"][0]["graph"]["node_id"] == "kp-2"
    assert "el" not in data[1]["points"][0]
    assert data[1]["points"][1]["selector"] == "#c"


def test_list_button_toggles_panel_and_scrolls_list_safely() -> None:
    """2026-11-24：列表按钮必须真的绑定、切换 panel.open，并安全滚动到列表。"""
    src = ANNOTATOR.read_text(encoding="utf-8")
    assert "function toggleListPanel()" in src
    assert "panel.classList.contains('open')" in src
    assert "panel.classList.add('open')" in src
    assert "renderList();" in src
    assert "list.scrollIntoView({ block: 'nearest', inline: 'nearest' })" in src
    assert "panel.scrollTop = panel.scrollHeight" in src
    assert "$('#listbtn').addEventListener('click'" in src
    assert "e.preventDefault();" in src and "e.stopPropagation();" in src
    # 列表按钮在 host 内，beginCapture 必须排除 host 路径
    assert "e.composedPath().includes(host)" in src
    # 列表展开不触碰保存路径；保存仍先剥离 el 再写后端
    assert "dev_annotation_write(clean)" in src
    assert "dev_annotation_write(state.items)" not in src
