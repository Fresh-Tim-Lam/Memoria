"""dev-annotator 回归：outline 必须挂在 shadow root 内。

历史 bug（2026-11-13）：`.outline` 的样式只定义在 shadow `<style>` 里，却把
outline append 到 `document.body` ⇒ 样式不生效，hover 时变成普通块级元素，
每次点选都让页面高度 +30px、内容下移，严重时整窗黑屏。
"""

from __future__ import annotations

from pathlib import Path

ANNOTATOR = Path(__file__).resolve().parents[1] / "tools" / "dev-annotator" / "annotator.js"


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
