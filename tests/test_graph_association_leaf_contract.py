"""联想/联系型知识点 leaf 图谱：返回入口/空心是站点级状态（rev53）。

2026-11-15 人的裁决（BACKGROUND-STACK §12）：
- 点击联想知识点进入它自身图谱时，只保留关联桥节点用于返回；
- 不保留上一站整张背景图 / L0_1 ghost；
- 点击桥节点 = 返回上一站，并打开该桥节点的知识点窗口。

2026-11-24 rev53（ann-mwuelm43/ann-mwueqqkx 监督结论）：
- 返回入口/空心是**站点级导航来源状态**，不是一次性动作开关（hollowFor(entry)）；
- 每站至多一个返回入口；bridge 与 ghost/background 互斥；
- 一站一节点一个 display_role（member / one_hop / bridge_return）；
- 目的地判定单一函数 resolveDestination（nodeClick 与 enterMultilevelNode 共用）。

本测试钉住 app.js 的接线；真实多级图行为由 dev CDP 验证。
"""

from __future__ import annotations

from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "src" / "memoria" / "ui" / "static" / "app" / "js" / "app.js"


def _src() -> str:
    return APP.read_text(encoding="utf-8")


def test_association_leaf_drops_background_ghost() -> None:
    src = _src()
    # rev53：association leaf 由 incoming extend（target）或从 leaf 链式深入成立
    assert "const isAssociationLeaf = incomingIds.length > 0 || forceBridgeReturn;" in src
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
    assert "referenceComponent.size > 1" in src
    assert "curEntry.originNodeId != null" in src


def test_resolve_destination_is_single_source_of_truth() -> None:
    """rev53：目的地判定单一函数，nodeClick 与 enterMultilevelNode 共用。

    - extend target（incomingEdge）或显式 subgraph ⇒ association_leaf / one_hop；
    - extend source 不改变成员身份 ⇒ native_member blocked；
    - 多归属 ⇒ multi_membership blocked（显式选择，零禁用）；
    - 无 group 归属 ⇒ reference_component。
    """
    src = _src()
    assert "function multilevelResolveDestination(node, incomingEdge, dimension, memberships)" in src
    # nodeClick 与 enterMultilevelNode 都调用同一函数
    node_click = src.index('renderer.on("nodeClick"')
    click_end = src.index('renderer.on("groupClick"', node_click)
    assert "multilevelResolveDestination(" in src[node_click:click_end]
    enter_node = src.index("function enterMultilevelNode(")
    enter_end = src.index("function backMultilevelView(", enter_node)
    assert "multilevelResolveDestination(" in src[enter_node:enter_end]
    assert "reason: \"native_member\"" in src
    assert "reason: \"multi_membership\"" in src
    assert "explicit_subgraph" in src
    assert "destination: \"association_leaf\"" in src
    assert "destination: \"reference_component\"" in src


def test_member_nodes_do_not_navigate_again() -> None:
    """2026-11-24：本站原生成员（node-006/node-007）不导航；node-011（extend target）可导航。"""
    src = _src()
    # nodeClick 不再维护独立 hasAssociationCapability/pureStationMember 分支
    assert "pureStationMember" not in src
    assert "hasAssociationCapability" not in src
    assert "multilevelIncomingExtendEdge" in src
    assert "multilevelStationMemberships" in src
    # 重复点击同一节点不叠层
    assert "!sameAsCurrentOrigin" in src
    assert "!sameComponent" in src


def test_hollow_is_station_level_state_not_one_shot() -> None:
    """rev53：空心按 entry 恢复（前进/后退/恢复），不再 fromBack 清空。"""
    src = _src()
    assert "function multilevelHollowFor(entry)" in src
    # bridge 优先于普通 hollowNodeId
    assert "if (entry.returnViaBridge) return String(entry.returnViaBridge);" in src
    assert "if (entry.hollowNodeId) return String(entry.hollowNodeId);" in src
    # 前进/后退/恢复统一按 entry 恢复空心
    assert "mounted.renderer.setHollowNode?.(multilevelHollowFor(entry));" in src
    assert "opts.fromBack ? null" not in src


def test_single_return_entry_roles_and_bridge_exclusivity() -> None:
    """rev53：每站至多一个返回入口；bridge 与 ghost/background 互斥；一站一角色。"""
    src = _src()
    # 互斥：有 bridge 返回入口时不挂 ghost/background
    assert "if (entry.returnViaBridge) {" in src
    assert "entry.backgroundGhost = null;" in src
    assert "entry.backgroundLayers = [];" in src
    # 角色单一函数
    assert "function multilevelNodeRole(nodeId, entry)" in src
    assert "function multilevelRolesForEntry(entry, ids)" in src
    assert '"bridge_return"' in src
    assert '"one_hop"' in src
    assert '"member"' in src
    # 每站把 roles 写进 presentation（只读展示元数据）
    assert "roles: multilevelRolesForEntry(entry, roleIds)" in src
    # bridge 只出现一次：fgIds 去重
    assert "fgIds = [...new Set(fgIds.map(String))];" in src

def test_leaf_foreground_admission_rejects_presentation_group_targets() -> None:
    """rev54（ann-mwuflzxq）：013 站不得再出现 L_ASSOC 补丁叠加。

    - 前景准入单一规则：{target} ∪ {唯一 bridge_return} ∪ {权威边+dimension+memberships 准入的一跳}；
    - presentation link / demo-groups.links 只对已准入节点做布局/视觉，不得新增 fgIds/presentationGroups；
    - association_leaf 一律拒绝 group: 目标（L_ASSOC 是 presentation-only 上一站结构容器）；
    - 步骤②一跳扩展前从 directIds 剔除 bridge（bridge 只承担返回入口，不作种子）。
    """
    src = _src()
    # 单一前景准入 + 权威边一跳
    assert "const admitted = new Set([targetId]);" in src
    assert "const admitOneHop = (otherRaw, edge) => {" in src
    assert "admitOneHop(s === targetId ? t : s, e);" in src
    assert "if (other.startsWith(\"group:\")) return false;" in src
    # presentation link 只做视觉：不新增成员/分组
    assert "const addVisualLink = (ln) => {" in src
    assert "presentationGroups.push" not in src
    assert "fgIds.push(other)" not in src
    # 步骤②：bridge 必须先从种子剔除
    assert 'directIds.delete(String(bridgeId || ""));' in src
    delete_pos = src.index('directIds.delete(String(bridgeId || ""));')
    step2_pos = src.index("for (const ln of curLinks)", delete_pos)
    assert delete_pos < step2_pos, "directIds.delete(bridge) 必须在步骤②一跳扩展之前"

def test_ll_destination_and_self_leaf_navigation() -> None:
    """rev55（KB curation 后对齐）：node-002 归 LL、node-010 自身承载 leaf。

    - node-002 有权威 extend 入边，但人裁决其归属/目标是 LL ⇒ 显式 ll_subgraph 目的地，
      不按普通 association leaf 处理；复用已有 LL 祖先（reuse_ancestor），不新增第二份 LL；
    - 回到 LL 后仍必须显示跳转小窗（站切换会关闭旧小窗，需重新打开）；
    - node-010 无数据边也可进入自身 leaf（显式 subgraph 单节点 leaf），返回入口不得悬空
      指向已删除的 node-001（ghost 目标不可达时回退/清空）。
    """
    src = _src()
    # 显式 LL 目的地与 resolveDestination 共用
    assert 'destination: "ll_subgraph"' in src
    assert "function enterMultilevelRootLL(nodeId)" in src
    assert "destination.destination === \"ll_subgraph\"" in src
    assert "multilevelRootLLContains(targetId, memberships, isExplicitSubgraph)" in src
    # reuse ancestor：不新增第二份 LL + 聚焦 node-002
    assert "while (drill.stack.length - 1 > idx) drill.stack.pop();" in src
    assert "entry.focusNodeId = targetId;" in src
    # LL 回来后仍要显示小窗
    assert "openGraphEditorJumpPreview(targetId);" in src
    # 单节点显式 leaf 允许成立
    assert "const explicitSelfLeaf = destination.destination === \"association_leaf\";" in src
    # 返回入口不得悬空到已删节点
    assert "if (backgroundGhost && backgroundGhost.targetId != null) {" in src
    assert "const reachable = byId.has(tid)" in src

def test_leaf_entry_ensures_link_panel_visible() -> None:
    """rev56（L0_1 真机回归）：进入节点自身 leaf 后小窗必须真实创建。

    根因：`openGraphEditorJumpPreview` 依赖 `showLinkPanel` 的异步 prefs
    （`get_ui_settings`）；首次打开时该 await 可能未返回，站切换后 #link-panel 始终未创建。
    修法：入口先给默认 prefs 保证面板同步落地，并在进入 leaf 成功后按目标节点重新打开。
    """
    src = _src()
    assert "if (!state.linkPanelPrefs) {" in src
    assert 'state.linkPanelPrefs = { x: null, y: null, w: null, h: null, mode: "preview", pinned: false };' in src
    assert 'if (destination.destination === "association_leaf") {' in src
    assert "openGraphEditorJumpPreview(targetId);" in src
