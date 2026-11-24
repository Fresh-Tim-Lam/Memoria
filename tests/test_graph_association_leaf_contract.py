"""联想/联系型知识点 leaf 图谱：不继承上一站背景 ghost。

2026-11-15 人的裁决（BACKGROUND-STACK §12）：
- 点击联想知识点进入它自身图谱时，只保留关联桥节点用于返回；
- 不保留上一站整张背景图 / L0_1 ghost；
- 点击桥节点 = 返回上一站，并打开该桥节点的知识点窗口。

本测试钉住 app.js 的接线；真实多级图行为由 dev CDP 验证。
"""

from __future__ import annotations

from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "src" / "memoria" / "ui" / "static" / "app" / "js" / "app.js"


def _src() -> str:
    return APP.read_text(encoding="utf-8")


def test_association_leaf_drops_background_ghost() -> None:
    src = _src()
    # rev52：association leaf 只由 incoming extend（本节点是 target）成立
    assert "const isAssociationLeaf = incomingIds.length > 0;" in src
    assert "returnViaBridge" in src
    assert "backgroundGhost = null; // 不保留上一站 L0_1 ghost" in src


def test_bridge_node_click_returns_before_file_preview() -> None:
    src = _src()
    # 顺序必须是：先判断桥节点返回，再打开知识点窗口
    bridge_pos = src.index("curEntry.returnViaBridge")
    preview_pos = src.index("openGraphEditorJumpPreview(node_id);", bridge_pos)
    assert bridge_pos < preview_pos
    assert "backMultilevelView({" in src[bridge_pos:preview_pos]
    assert "anchorNodeId: node_id" in src[bridge_pos:preview_pos]


def test_dimension_selector_removed_from_multilevel_toolbar() -> None:
    """人 2026-11-15：维度选择器不要了，大道至简；只留 Expand all。"""
    src = _src()
    assert 'class="graph-multilevel-dimension"' not in src
    assert 'class="graph-multilevel-expand' in src


def test_navigation_requires_real_subgraph_and_blocks_reentry() -> None:
    """2026-11-15：reference 连通分量决定子图；extend 只做跨图关联。"""
    src = _src()
    assert "multilevelVisibleAssociationTarget" not in src
    assert "function multilevelReferenceComponent" in src
    assert "sameAsCurrentOrigin" in src
    assert "sameComponent" in src
    assert "component.size > 1" in src
    assert "curEntry.originNodeId != null" in src


def test_current_station_members_do_not_navigate_again() -> None:
    """2026-11-24：本站“原生成员”节点不能借自己再跳一个子图。

    - node-007 这类纯 L0_1 成员：无 association/subgraph 能力 ⇒ 阻断；
    - node-006 是原生成员、其 extend 边是 outgoing source（006→011）⇒ 不算
      association one-hop，点击同样不导航（人 2026-11-24 批注 ann-mwue3mo6 的纠正）；
    - node-011 作为 extend **target**（被挂接进来的一跳）或显式 subgraph 入口 ⇒ 允许导航；
    - 根站 LL 没有 groupId，也必须能识别原生成员（node-006 在 LL 站同样不导航）；
    - 重复点同一节点仍不能叠层：sameAsCurrentOrigin / sameComponent 仍是前置条件。
    """
    src = _src()
    assert "memberOfCurrentStation" in src
    # 守卫从“成员即阻断”细化为“纯成员且无 association/subgraph 能力才阻断”
    assert "hasAssociationCapability" in src
    assert "pureStationMember" in src
    assert "!pureStationMember" in src
    assert "!memberOfCurrentStation" not in src
    # association 能力判据：显式子图入口 或 **作为 extend target**（不是 outgoing source）
    assert "subgraphIds.includes(String(node_id))" in src
    assert "multilevelIsAssociationOneHop" in src
    # 成员身份不再只靠 groupId（根站 LL 无 groupId 也要识别原生成员）
    assert "multilevelIsNativeStationMember" in src
    assert "if (!groupId) return true;" in src
    # 重复点击同一节点不叠层
    assert "!sameAsCurrentOrigin" in src
    assert "!sameComponent" in src


def test_association_direction_is_single_source_of_truth() -> None:
    """rev52：extend 方向性判据单一化，nodeClick 与 enterMultilevelNode 共用。

    - 只有 extend target 是 association one-hop；source 只是原生节点向外挂接；
    - enterMultilevelNode 对原生成员有防御性守卫，且 isAssociationLeaf 仅由
      incoming extend（incomingIds）成立，避免 006 从其它路径被组装成 association leaf。
    """
    src = _src()
    assert "function multilevelIsAssociationOneHop" in src
    assert "String(ends.target) === id" in src
    assert "String(ends.source) === String(node_id)" not in src
    # enterMultilevelNode：原生成员 + 非 association target + 非显式 subgraph ⇒ 不进入
    assert "isAssociationTarget = multilevelIsAssociationOneHop(targetId, rootEdgePool)" in src
    assert "isExplicitSubgraph" in src
    assert "isNativeMember && !isAssociationTarget && !isExplicitSubgraph" in src
    # 只有 incoming extend 才构成 association leaf
    assert "const isAssociationLeaf = incomingIds.length > 0;" in src

