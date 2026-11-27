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
    assert "referenceComponent.size > 1" not in src
    assert "curEntry.originNodeId != null" in src


def test_resolve_destination_is_single_source_of_truth() -> None:
    """rev53：目的地判定单一函数，nodeClick 与 enterMultilevelNode 共用。

    - 唯一权威：当前站 in-scope extend target（incomingEdge）⇒ association_leaf / one_hop；
    - presentation.subgraph_nodes 不是导航权威；reference 边不产生导航；
    - extend source 不改变成员身份 ⇒ native_member blocked；
    - 多归属 ⇒ multi_membership blocked（显式选择，零禁用）；
    - 无权威入口 ⇒ blocked:no_authoritative_entry（只预览/选中）。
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
    assert "explicit_subgraph" not in src
    assert "subgraphIds" not in src
    assert "destination: \"association_leaf\"" in src
    assert "destination: \"reference_component\"" not in src
    assert 'reason: "no_authoritative_entry"' in src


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

def test_canonical_names_and_station_scoped_destination() -> None:
    """rev57（系统性错误）：同 id 全站同名 + station-scoped extend 入边 + LL 原生成员。

    - 名称：单一 `multilevelCanonicalName`，KP 以根 payload node.name/label 为权威，
      presentation.names 只补充；component/leaf builder 都不得退化成 id；
    - 边：`multilevelStationEdgePool(entry)` 只取当前站 VM 边，根 payload 深层边不得
      给当前站节点判 one-hop（LL root 的 node-002 不因 012→002 被判 association）；
    - 根 LL 原生成员：`multilevelRootNativeMember`；LL root 点击不导航，深层点击
      destination=ll_subgraph 并复用已有 LL（enterMultilevelRootLL）；
    - 禁止 id 特例。
    """
    src = _src()
    assert "function multilevelCanonicalName(nodeId)" in src
    assert "node.name/label" in src or "node?.name || node?.label" in src
    # component / leaf builder 都使用同一 canonical 名称函数
    assert src.count("multilevelCanonicalName(") >= 3  # 定义 + component builder + leaf builder
    assert "names[nid] = multilevelCanonicalName(nid)" in src
    assert "names[id] = multilevelCanonicalName(id);" in src
    # station-scoped 权威边池
    assert "function multilevelStationEdgePool(entry)" in src
    assert "multilevelIncomingExtendEdge(targetId, stationEdgePool)" in src
    assert "multilevelIncomingExtendEdge(node_id, stationEdgePool)" in src
    # 根 LL 原生成员判定 + LL 复用
    assert "function multilevelRootNativeMember(nodeId)" in src
    assert "root_native: multilevelRootNativeMember(targetId)" in src
    assert "root_native: multilevelRootNativeMember(node_id)" in src
    assert '"ll_subgraph"' in src
    assert "function enterMultilevelRootLL(nodeId)" in src
    # LL root 原生成员点击 blocked（可保留预览），不是 association leaf
    assert 'reason: "native_member"' in src
    # 禁止 id 特例
    assert '=== "node-002"' not in src

def test_reference_edge_and_presentation_subgraph_do_not_navigate() -> None:
    """rev58（node-013 bug）：presentation.subgraph_nodes 只是视觉/布局提示，不是导航权威。

    真机 bug：node-013 与 011 是 reference 数据边，却被 subgraph_nodes 判成 association leaf
    并压栈进入“子图”。修复后：
    - destination 判据不再读取 presentation.subgraph_nodes（无 explicit_subgraph/subgraphIds）；
    - 唯一可导航权威 = 当前站 in-scope 的 extend target 入边；
    - reference 边 / 无 extend 入边 ⇒ blocked:no_authoritative_entry，只预览/选中；
    - 根 LL 原生成员只认根站可见 scene（renderer.getVisibleNodes 缓存），不读 presentation.groups。
    """
    src = _src()
    # destination 判据不再有 presentation-only 子图权威
    assert "explicit_subgraph" not in src
    assert "subgraphIds" not in src
    assert "current.presentation?.subgraph_nodes || []).map(String).includes(targetId)" not in src
    root_native = src[src.index("function multilevelRootNativeMember("):]
    root_native = root_native[:root_native.index("function enterMultilevelRootLL(")]
    assert 'String(node.presence) !== "shown"' in root_native
    assert "presentation" not in root_native
    assert "rootVisibleIds" in root_native
    assert "getVisibleNodes" in src
    assert "function multilevelCaptureRootVisibleIds()" in src
    # 唯一导航入口：station-scoped extend target
    assert "multilevelIncomingExtendEdge(targetId, stationEdgePool)" in src
    assert "multilevelIncomingExtendEdge(node_id, stationEdgePool)" in src
    # reference 不再导航；无权威入口 blocked，且 blocked 不进栈
    assert 'destination: "reference_component"' not in src
    assert 'reason: "no_authoritative_entry"' in src
    assert 'if (destination.route === "blocked") return false;' in src

def test_structural_root_identity_and_authoritative_memberships() -> None:
    """rev59（checker-first）：LL/root 与 memberships 必须用结构事实，不用字符串/ presentation。

    - LL root = drill.stack[0] 的结构事实；UI level 值来自 select options 白名单；
    - 禁止 "LL" 字符串/标题正则特判；
    - 权威 membership 后端未交付 ⇒ multilevelStationMemberships() 固定 []，
      函数内不得读取 presentation.groups；调用点不再传 presentation。
    """
    src = _src()
    assert '=== "LL"' not in src
    assert '!== "LL"' not in src
    assert "/^LL$/i" not in src
    # level selector 合法性来自 option 值，而非硬编码 level id/name
    assert "allowed.includes(lv)" in src
    # root LL 结构事实
    assert "const idx = 0;" in src
    # memberships: presentation 只视觉，不生成语义
    memb = src[src.index("function multilevelStationMemberships("):]
    memb = memb[:memb.index("function multilevelIncomingExtendEdge(")]
    assert "presentation" not in memb
    assert "membership_status" in memb
    assert '=== "member" ? ["member"] : []' in memb
    assert "multilevelStationMemberships(targetId)" in src
    assert "multilevelStationMemberships(node_id)" in src

def test_canonical_name_no_id_fallback_placeholder_and_single_source() -> None:
    """rev60（RULE-NAME）：单一 resolver；无权威名用占位，不把 id 当显示名。

    - 顺序：root payload 权威 node.name/label（含 root presentation.names）→ 当前站 node.name/label
      → 明确占位 `MULTILEVEL_UNNAMED_NAME` + 一次性 console.warn({debugId})；
    - 禁止 `|| id` / `return id`；id 只进 debugId/evidence，不进 title/label/name；
    - component/group/node/leaf/root builder 与 title/crumb/hint/小窗共用 resolver；
    - apply 时按 entry.vm.nodes 归一化 names，保证同 id 全站同名。
    """
    import re
    src = _src()
    assert 'const MULTILEVEL_UNNAMED_NAME = "未命名知识点";' in src
    assert "let multilevelUnnamedWarned = false;" in src
    assert "console.warn(\"[graph-multilevel] unnamed node lacks authoritative name\", { debugId: id });" in src
    resolver = src[src.index("function multilevelCanonicalName("):]
    resolver = resolver[:resolver.index("function multilevelStationEdgePool(")]
    assert "return id;" not in resolver
    assert "MULTILEVEL_UNNAMED_NAME" in resolver
    assert "rootPayload.presentation?.names" in resolver
    assert "state.graphMultilevel?.presentation?.names" in resolver
    # 单一来源接入所有显示面
    assert "names[nid] = multilevelCanonicalName(nid);" in src
    assert "names[id] = multilevelCanonicalName(id);" in src
    assert "title: multilevelCanonicalName(id)" in src
    assert "const title = multilevelCanonicalName(targetId);" in src
    assert "const name = multilevelCanonicalName(id);" in src
    assert "function multilevelNodeName(nodeId) {" in src and "return multilevelCanonicalName(nodeId);" in src
    assert "name: multilevelCanonicalName(nodeId)," in src
    # apply 归一化：同一 id 在所有 station 用同一 canonical name
    assert "for (const n of entry.vm.nodes)" in src
    assert "names[nid] = multilevelCanonicalName(nid);" in src
    # 全仓（app.js）不再有名称 id 兜底
    assert not re.search(r"names\[[^\]]+\]\s*=\s*[^;\n]*\|\|\s*(?:String\()?\s*(?:nid|id)\b", src)
    assert re.search(r"(?<!if \(!id\) )return\s+id\s*;", src) is None
    # debugId 只在 warning/evidence，不进入显示字段
    assert 'debugId: id' in src
    assert 'return id' not in resolver

def test_enter_group_uses_vm_authority_not_presentation_member_ids() -> None:
    """rev61：enterMultilevelGroup 的成员/边来自 VM 权威，presentation 仅视觉候选。

    - enterMultilevelGroup 函数体内不得出现 `member_ids`（presentation member -> 成员语义）；
    - 候选成员必须经 `multilevelVmScopedGroupMembers()` 用当前站 vm.nodes/contain 边过滤；
    - 子组投影走视觉 helper，不参与成员权威；
    - 无权威 VM 成员时 preview/blocked，不压空 leaf（无 emptyGroup 特判）。
    """
    src = _src()
    enter_start = src.index("function enterMultilevelGroup(")
    enter = src[enter_start:]
    enter = enter[:enter.index("\n  function ", 10)]
    assert "member_ids" not in enter
    assert "multilevelGroupAuthority(current, groupId)" in enter
    assert "groupAuthority.hasVmMembers" in enter
    assert "multilevelVisualChildGroupsForStation(" in enter
    assert "lastBlockedReason = \"group_station_no_authoritative_members\"" in enter
    assert "emptyGroup" not in src
    vm_scope = src[src.index("function multilevelVmScopedGroupMembers("):]
    vm_scope = vm_scope[:vm_scope.index("function multilevelVisualChildGroupsForStation(")]
    assert "entry?.vm?.nodes" in vm_scope
    assert 'String(edge?.type || "") !== "contain"' in vm_scope
    assert "vmIds.has(id)" in vm_scope
    visual = src[src.index("function multilevelVisualChildGroupsForStation("):]
    visual = visual[:visual.index("function multilevelCollapsedMemberGroupMap(")]
    assert "member_ids" in visual  # 仅视觉子组投影

def test_backend_authority_fields_priority_and_conflict() -> None:
    """rev62（b0f2e500）：消费后端权威 membership_status + tri-state subgraph_ref。

    - membership_status=member 才进 station memberships；non_member/unknown/unavailable 不进；
    - subgraph_ref omitted（未计算）可退回 in-scope extend 过渡权威；
    - subgraph_ref=null（已算无入口）不按 subgraph_ref 导航；无 extend 目标 ⇒ subgraph_ref_none blocked；
      in-scope extend 目标仍可作过渡权威（保留 011 行为）；
    - subgraph_ref=object 与非 extend 来源冲突（source_kind!=extend 却有 extend 目标）⇒ authority_conflict；
    - subgraph_ref=object{subgraph_id,source_kind} ⇒ 权威入口可导航，优先于 presentation/空数组；
    - 当前站 VM 的权威字段优先于根 payload（byId 根先写、当前站后写）。
    """
    src = _src()
    assert "function multilevelNodeAuthority(node)" in src
    auth = src[src.index("function multilevelNodeAuthority(node)"):]
    auth = auth[:auth.index("function multilevelResolveDestinationBase(")]
    assert 'Object.prototype.hasOwnProperty.call(node, "subgraph_ref")' in auth
    assert "hasAuthoritativeEntry" in auth
    assert '"member"' in src[src.index("function multilevelStationMemberships("):][:600]
    resolver = src[src.index("function multilevelResolveDestinationBase("):]
    resolver = resolver[:resolver.index("\n  /** 单一 resolver")]
    # 权威优先于 extend/presentation；null/object 分支齐全
    assert "authority.hasSubgraphField && authority.rawRef === null && !incomingEdge" in resolver
    assert 'reason: "subgraph_ref_none"' in resolver
    assert 'reason: "authority_conflict"' in resolver
    assert 'refKind !== "extend"' in resolver
    assert "authority.hasAuthoritativeEntry" in resolver
    assert 'authority: "subgraph_ref"' in resolver
    assert 'authority: "extend_transition"' in resolver
    assert "presentation" not in resolver
    # 当前站权威字段优先于根 payload
    root_idx = src.index("for (const n of rootPayload.vm?.nodes || [])")
    cur_idx = src.index("for (const n of current.vm?.nodes || [])", root_idx)
    assert root_idx < cur_idx
    # 不扩 VM role/kind；不把 display_role 塞进 VM（仅供 role 推导的注释/表，不得写回节点/VM）
    assert "node.display_role" not in src
    assert "display_role" not in resolver
    assert "membership_status" in src and "subgraph_ref" in src

def test_group_child_focus_canonical_tiebreak_and_one_hop() -> None:
    """rule-proof-kb：组站 child focus 不得按 VM 数组顺序/demo id，必须 degree+canonical tie-break。

    - `multilevelHighestDegreeNode` 同 degree 取 canonical 最小 id（与后端 default focus 一致）；
    - `multilevelVmScopedGroupMembers` 的 contain 派生只允许候选成员向下，不拉全库 contain 分量；
    - 组站 child focus 由成员子图计算，再纳入 child focus 的 in-scope extend target（008/009 等一跳）；
    - 组站成员/边仍来自权威 VM；presentation 只作视觉候选。
    """
    src = _src()
    degree = src[src.index("function multilevelHighestDegreeNode("):]
    degree = degree[:degree.index("function multilevelEdgeEnds(")]
    assert "score === bestScore" in degree
    assert "id.localeCompare(best) < 0" in degree
    scoped = src[src.index("function multilevelVmScopedGroupMembers("):]
    scoped = scoped[:scoped.index("function multilevelOneHopExtendTargetIds(")]
    assert "candidates.has(src)" in scoped
    assert "vmIds.has(tgt)" in scoped
    assert "multilevelOneHopExtendTargetIds(current, childFocusId)" in src
    enter = src[src.index("function enterMultilevelGroup("):]
    enter = enter[:enter.index("\n  function ", 10)]
    assert enter.index("const memberNodes") < enter.index("multilevelOneHopExtendTargetIds(current, childFocusId)")
    assert 'String(edge?.type || "") !== "extend"' in src

def test_bridge_return_is_not_data_edge_endpoint() -> None:
    """rev63（用户批注②）：hollow/bridge_return 只承担返回，不是真实数据节点。

    - association leaf 的 visibleEdges 必须排除 bridge 端点（不做 extend source/target）；
    - bridge degree 置 0（不参与统计/邻接），presentation link 也不得挂 bridge；
    - association leaf 允许 {target, bridge} 且无数据边，不因 edges 为空拒绝建站；
    - 返回入口只由 entry.returnViaBridge/hollowNodeId 提供，不靠数据边。
    """
    src = _src()
    enter = src[src.index("function enterMultilevelNode("):]
    enter = enter[:enter.index("\n  function backMultilevelView(", 10)]
    assert "returnBridgeId" in enter
    assert "src === returnBridgeId || tgt === returnBridgeId" in enter
    assert "(returnBridgeId && String(id) === returnBridgeId)" in enter
    assert "if (!nodes.length) return false;" in enter
    assert "if (!isAssociationLeaf && !visibleEdges.length && !presentationLinks.length) return false;" in enter
    assert "if ((returnBridgeId && s === returnBridgeId) || (returnBridgeId && t === returnBridgeId)) return;" in enter
    # 无 id/demo 特例
    assert 'returnBridgeId === "node-' not in src


def test_cluster_requires_authoritative_vm_members() -> None:
    """rev63（用户批注①）：cluster 可导航性来自权威 VM/contain，presentation group 只是视觉候选。

    - `multilevelGroupAuthority()` 用当前站 VM 过滤候选成员，给出 hasVmMembers/containSupport；
    - enterMultilevelGroup 以 hasVmMembers 作为准入，而不是 presentation group 直接生成可进入站；
    - contain 权威边可支撑 cluster（rule-proof core：root→004 + 004→005/006/007），
      折叠隐藏导致视觉上“无边”，不是缺权威。
    """
    src = _src()
    assert "function multilevelGroupAuthority(entry, groupId)" in src
    auth = src[src.index("function multilevelGroupAuthority("):]
    auth = auth[:auth.index("function multilevelVisualChildGroupsForStation(")]
    assert "multilevelGroupMembers(entry?.presentation, groupId)" in auth
    assert "multilevelVmScopedGroupMembers(entry, candidates)" in auth
    assert "hasVmMembers" in auth and "hasContainSupport" in auth
    assert 'String(edge?.type || "") !== "contain"' in auth
    enter = src[src.index("function enterMultilevelGroup("):]
    enter = enter[:enter.index("\n  function ", 10)]
    assert "multilevelGroupAuthority(current, groupId)" in enter
    assert "!groupAuthority.hasVmMembers" in enter
    assert "group_station_no_authoritative_members" in enter

# ---------------------------------------------------------------- station identity ancestor reuse
def _route_src(src: str) -> str:
    start = src.index("function multilevelResolveStationRoute(")
    block = src[start:]
    return block[:block.index("\n  /**", 10)]


def test_ancestor_reuse_no_duplicate_station() -> None:
    """I1：命中祖先 station_identity ⇒ 截断到祖先并 focus，不 push 第二份同标识站。"""
    src = _src()
    route = _route_src(src)
    assert "reuse_ancestor" in route and "push" in route and "blocked" in route
    reuse = src[src.index("function reuseMultilevelAncestor("):]
    reuse = reuse[:reuse.index("\n  function enterMultilevelNode(", 10)]
    assert "while (drill.stack.length - 1 > idx) drill.stack.pop();" in reuse
    assert "drill.stack.push" not in reuse
    assert "entry.focusNodeId = String(targetId);" in reuse
    assert "if (destination.route === \"reuse_ancestor\")" in src
    assert "return reuseMultilevelAncestor(targetId, destination.reuse_index);" in src


def test_ancestor_reuse_still_navigates() -> None:
    """I2：复用仍是导航动作：focus + 跳转小窗 + 返回入口保留。"""
    src = _src()
    reuse = src[src.index("function reuseMultilevelAncestor("):]
    reuse = reuse[:reuse.index("\n  function enterMultilevelNode(", 10)]
    assert "applyMultilevelView(entry);" in reuse
    assert "mounted.renderer.setFocusNode?.(String(targetId));" in reuse
    assert "mounted.renderer.selectNode?.(String(targetId));" in reuse
    assert "openGraphEditorJumpPreview(String(targetId));" in reuse


def test_ancestor_reuse_reason_code_not_blocked() -> None:
    """I3：合法复用 reason_code=ancestor_reuse，不得报 blocked；blocked 只用于无权威。"""
    src = _src()
    route = _route_src(src)
    assert 'reason_code: "ancestor_reuse"' in route
    assert 'route: "blocked"' in route
    assert 'reason_code: "no_authoritative_subgraph_entry"' in route


def test_no_authority_blocked_with_reason() -> None:
    """无 subgraph_ref/membership_ref 且无 extend ⇒ blocked + reason，不造空 leaf。"""
    src = _src()
    route = _route_src(src)
    assert 'return { route: "blocked", reason_code: "no_authoritative_subgraph_entry" };' in route
    assert "if (destination.route === \"blocked\") return false;" in src


def test_identity_recompute_stable_and_parent_independent() -> None:
    """I4：station_identity 只读四个权威字段，可复算，且不含 parent/节点 id/度数/presentation。"""
    src = _src()
    ident = src[src.index("function multilevelStationIdentity("):]
    ident = ident[:ident.index("\n  /** 当前 frame")]
    assert "levelId" in ident and "viewFamilyId" in ident and "dimensionId" in ident and "focusRef" in ident
    assert "JSON.stringify" in ident and "_multilevelSha256Hex(canonical)" in ident
    for forbidden in ("parent", "station_id", "degree", "presentation", "cluster_key", "run_id", "nodeId", "node.id"):
        assert forbidden not in ident, forbidden
    # 身份不持久化：不写 localStorage/sessionStorage/VM
    assert "stationIdentity" in src
    assert "localStorage.setItem" not in src[src.index("stationIdentity"):][:8000]
    # 不同 parent 达同一逻辑站：identity 入参没有 parent，结果只由四元组决定
    assert "parts.level_id" in src and "parts.view_family_id" in src
    assert "parts.dimension_id" in src
    assert "multilevelStationIdentity(" in src and "_multilevelSha256Hex" in src


def test_reference_edge_never_produces_route() -> None:
    """C-08/FE-N-9：reference 边永不产生 push/reuse 路由。"""
    src = _src()
    route = _route_src(src)
    assert 'String(edge?.type || "") !== "extend"' not in route  # route 不按 reference 分支
    assert "reference" not in route
    assert 'destination: "reference_component"' not in src

# ---------------------------------------------------------------- ABCDE station projection (rev65)
def _projection_src(src: str) -> str:
    return src


def test_fx_projection_basic_and_direction() -> None:
    """fx-projection-basic/direction：D→B 折叠为 D→A；B→D 投影为 A→D，不反转。"""
    src = _src()
    assert "function multilevelBuildStationProjection(entry)" in src
    assert "sourceEdgeIds" in src
    assert 'projection: tgt.startsWith("group:") ? "member_to_cluster"' in src
    assert 'src.startsWith("group:") ? "cluster_to_member"' in src
    # 方向由原边 owner(s)->owner(t) 决定，不做反转
    assert "const src = owners.ownerOf(ends.source);" in src
    assert "const tgt = owners.ownerOf(ends.target);" in src


def test_fx_projection_aggregate() -> None:
    """fx-projection-aggregate：同一 owner 对聚合，sourceEdgeIds 保留多条，展开逐条还原。"""
    src = _src()
    assert "prev.sourceEdgeIds.push(String(edge.id));" in src
    assert "for (const eid of pe.sourceEdgeIds || [])" in src
    assert "multilevelExpandProjectedEdges(" in src


def test_fx_projection_return_channel() -> None:
    """fx-return-channel：E→A 进入后只到唯一 returnChannel，不是 B/C，不是数据边。"""
    src = _src()
    assert "function multilevelReturnChannelFor(" in src
    assert 'kind: "return"' in src
    assert "semantic: false" in src
    assert "isDataEndpoint: false" in src
    assert 'kind: "return", projection: "return_channel"' in src
    assert "returnChannel" in src
    # 每站唯一：只创建/覆盖一个对象
    assert "childEntry.returnChannel = multilevelReturnChannelFor(" in src


def test_fx_projection_no_authority_diagnostic() -> None:
    """fx-no-authority：无可见 VM contain 祖先 cluster ⇒ 不投影 + 明确诊断，不读 groups 兜底。"""
    src = _src()
    assert 'code: "PROJECTION_NO_AUTHORITATIVE_ANCESTOR"' in src
    assert "if (!owners.clusters.length)" in src
    # owner 只沿 contain parents 走；presentation group 只在 visual map 中映射绘制 id
    owners = src[src.index("function multilevelProjectionOwners("):]
    owners = owners[:owners.index("function multilevelProjectedEdgeId(")]
    assert "const ps = parents.get(cur)" in owners
    structural = src[src.index("function multilevelStructuralParents("):]
    structural = structural[:structural.index("function multilevelVisualGroupClusterMap(")]
    assert 'String(edge?.type || "") !== "contain"' in structural
    assert "presentation?.groups" not in owners


def test_fx_projection_groups_invariance() -> None:
    """fx-groups-invariance：presentation member_ids 只做“VM cluster→绘制 id”视觉映射，不是祖先权威。"""
    src = _src()
    visual = src[src.index("function multilevelVisualGroupClusterMap("):]
    visual = visual[:visual.index("function multilevelProjectionOwners(")]
    assert "presentation?.groups" in visual
    assert "member_ids" in visual
    owners = src[src.index("function multilevelProjectionOwners("):]
    owners = owners[:owners.index("function multilevelProjectedEdgeId(")]
    assert "presentation" not in owners
    assert "member_ids" not in owners
    # 投影不写 VM/_edgeList：只在 apply 时合并 renderer presentation links
    assert "g.stationProjection = stationProjection;" in src
    assert "renderPresentation" in src
    # 记录30：不直接过滤 groups；用 render_kind/materialize_hint 让 renderer 准入
    render = src[src.index("function multilevelRenderPresentationFor("):]
    render = render[:render.index("function multilevelRefreshStationProjection(")]
    assert "groups: admitted" not in render
    assert 'render_kind: "group", materialize_hint: true' in render
    assert 'render_kind: "group-scaffold", materialize_hint: false' in render
    assert "materialize_hint: false" in render
    assert "!visible.has(`group:${String(g?.group_id)}`)" in render
    assert "projection_hidden_clusters" in render


def test_fx_projection_no_id_demo_special() -> None:
    """ABCDE 投影路径无 id/demo 特例；只由 type/contain/当前站字段驱动。"""
    src = _src()
    proj = src[src.index("function multilevelBuildStationProjection("):]
    proj = proj[:proj.index("function multilevelReturnChannelFor(")]
    for bad in ('kp-aur', 'grp:aur', 'group:demo', 'L_ASSOC', "=== \"kp-", "=== \"group:"):
        assert bad not in proj, bad
    assert "edge?.type" in proj and "contain" in proj

def test_bootstrap_cluster_candidates_not_scene_gated() -> None:
    """记录30 bootstrap：候选 cluster 发现不得以 renderer 已有 group visual node 为先决。

    - 候选来自 presentation.container groups + VM 中存在成员/contain 源；
    - ownerOf 对隐藏成员沿 contain/成员映射到候选 visualId，不要求 scene 先有 group；
    - 有投影边后才 materialize_hint=true；无投影非空 cluster 得到 NO_VISIBLE_EDGE 且 false。
    """
    src = _src()
    visual = src[src.index("function multilevelVisualGroupClusterMap("):]
    visual = visual[:visual.index("function multilevelProjectionOwners(")]
    assert "sceneIds.has(visual)" not in visual  # 候选发现不以 scene 为先决
    assert "const vmIds" in visual and "memberIds.filter" in visual
    assert "clusterRoots" in visual
    owners = src[src.index("function multilevelProjectionOwners("):]
    owners = owners[:owners.index("function multilevelProjectedEdgeId(")]
    assert "vmShown" in owners and "const visible =" in owners
    assert "if (visualMap.has(cur)) return visualMap.get(cur);" in owners
    assert "clusterRoots.has(cur)" in owners
    proj = src[src.index("function multilevelBuildStationProjection("):]
    proj = proj[:proj.index("function multilevelRefreshStationProjection(")]
    assert 'code: "PROJECTION_CLUSTER_NO_VISIBLE_EDGE"' in proj
    assert "hasAuthorityProjection" in proj and "visibleGroupIds" in proj
    render = src[src.index("function multilevelRenderPresentationFor("):]
    render = render[:render.index("function multilevelRefreshStationProjection(")]
    assert 'render_kind: "group", materialize_hint: true' in render
    assert 'render_kind: "group-scaffold", materialize_hint: false' in render
    assert "groups: admitted" not in render

def test_cluster_jump_preview_type_triggered_not_leaf() -> None:
    """记录30：cluster 预览按 SCENE 节点 kind=cluster/group 触发，不是 leaf 判断、无 id 特例。"""
    src = _src()
    assert "function openGraphClusterJumpPreview(groupId)" in src
    fn = src[src.index("function openGraphClusterJumpPreview("):]
    fn = fn[:fn.index("// ── task-389")]
    assert 'kind === "cluster"' in fn
    assert 'drawKind === "group"' in fn or 'renderKind === "group"' in fn
    for bad in ("isLeaf", "leaf", "kp-aur", "grp:aur", "node-001"):
        assert bad not in fn, bad
    # groupClick：站内点击先返回，站外先 preview 再 enter
    click = src[src.index('renderer.on("groupClick"'):]
    click = click[:click.index('renderer.on("backgroundGhostClick"')]
    back_idx = click.index("backMultilevelView")
    preview_idx = click.index("openGraphClusterJumpPreview(group_id)")
    enter_idx = click.index("setTimeout(() => enterMultilevelGroup(group_id)")
    assert back_idx < preview_idx < enter_idx


def test_cluster_jump_preview_authoritative_members_and_empty() -> None:
    """小窗候选来自 VM/contain 权威；空成员显示“无可展开成员”而不是空白。"""
    src = _src()
    fn = src[src.index("function openGraphClusterJumpPreview("):]
    fn = fn[:fn.index("// ── task-389")]
    assert "multilevelGroupAuthority(entry, gid)" in fn
    assert "authority.members" in fn
    assert "multilevelCanonicalName(id)" in fn
    assert "presentation.files?.[id]" in fn
    assert "无可展开成员" in fn
    assert "showLinkPanel(anchor, title, candidates)" in fn
    # 不把 presentation group.member_ids 当权威
    assert "member_ids" not in fn
