# 多层次图谱 · 前端体验标准 v1（草案）

> **状态：DRAFT v1 / P0 未清 / 未验收（2026-11-25，锚定 HEAD `d763a3de`；C-08 的工作区 rev58 修复未提交）**；0.5 HOLD；未提交、未改索引。
> **2026-11-26 增补（用户裁决）**：新增 **§8 FE-F-7..FE-F-11「高亮语义」**（高亮 = hover 临时视觉层；点击/选中不得自动产生边高亮；hover 退出全集；highlighter 不进数据/统计/邻居通道；未来 click highlight 需先有退出逻辑 + 产品裁决）——**只追加条款，不改既有条款语义、不改本规范状态**；不新增 U 项（见 §12.2 说明）。
> **总体验收状态：未通过。** 本文是**可验收标准草案**，不是“当前验收通过”的结论；所有实现观察（含 `assoc-nav-live`/`l0-1-ghost-realapp`）都是**历史证据**，不等于当前 HEAD 验收。
> **证据时间线（必须如实保留）**：`assoc-nav-live.json` 25 PASS 的证据时间是 **2026-11-24 19:22**，早于 rev57；`rev57-names-scope.json` 于 **2026-11-25 15:48** 为 `verdict=ERROR`（等待 `scene-nodes` 超时）。因此旧 PASS 不得当当前 PASS；RULE-NAME/SCOPE 不得因旧 PASS 关闭。
> **C-08 现状**：`node-013` 真机反例（**intent-log 记录 18**，`artifacts/agent/graph-agent-intent-log.md:1080-1130`）在工作区 rev58 已移除 `presentation.subgraph_nodes` 导航路径（`app.js` sha `60d0d71f…`，**未提交**；`multilevelResolveDestination` 已删除 `explicit_subgraph`，`subgraph_nodes` 仅视觉）；但 checker/fixture/当前 HEAD 真机尚未完成，仍按 **P0 未清、未验收**。
> **性质**：把**历史实现观察**与可验收标准分开写；不是新设计，不修改冻结稿。正式 `docs/**` 文档，索引交 doc-consistency。
> **目标读者**：图谱前端实现者、渲染 owner、交互评审、Lead 验收。
> **关联**：
> - `docs/design/multilevel-graph-vision.md`（U-1..U-35，`919696ee…`，不可改写）
> - `BACKGROUND-STACK.md` §10–§13（尤其 §13 R13-1..R13-4；文件 `904ddf78…`）
> - `docs/design/multilevel-graph/S3-visual-v1.md` + `S3-ADDENDUM-3.md`（视觉 token / 旧 KGviz 基线）
> - `docs/design/multilevel-graph/S5-nav-v1.md`（导航状态机；点击语义待修订项见 §13.4）
> - `artifacts/agent/graph-agent-dev-rules-v1.md`（RULE-*，`14202fa5…`）
> - `artifacts/agent/graph-patch-audit.md`（44 项补丁审计，`935eee6a…`）
> - `artifacts/agent/verify/graph/assoc-nav-live.json`（25 checks，`af6641c8…`，**2026-11-24 旧 PASS**，不作当前验收）
> - `artifacts/agent/verify/graph/l0-1-ghost-realapp.json`（真机历史证据，`e14a3aed…`，不改写为当前 PASS）
> - `artifacts/agent/verify/graph/rev57-names-scope.json`（`954498a8…`，`verdict=ERROR`，2026-11-25 15:48；必须如实保留）
> - `artifacts/agent/graph-agent-meeting-verifier.md`（gm-seminar-verifier 复核，`5793e3a` 报告）
> - `artifacts/agent/graph-agent-intent-log.md` 记录 18（`1080-1130` 行，node-013 真机证据）
> - `artifacts/agent/verify/graph/render-scene-refactor.md`（RenderScene 重构）
> - `artifacts/agent/graph-edge-visibility-analysis.md`（边可见性分析）
> **基线文件 sha**：`app.js` HEAD `7258ce28…`；工作区 rev58 `60d0d71f…`（未提交，C-08 修复）；`renderer-adapter.js` `5d5277fd…`；`render-scene.js` `03d36fbc…`。

---

## 0. 一句话标准

> **图谱首先表达语义，其次才是画布。** 用户看到的每一个节点/边都必须回答“它属于哪个站、是什么角色、由什么权威数据支持”；同一 id 全站同名；成员不装一跳；一跳不装成员；返回入口来自 entry 而不是动作；presentation 只做视觉；名称不退化 id；小窗与相机不因导航乱跳。

三条不可违反的原则：

1. **语义优先于视觉**（U-1/U-2/U-27）：视觉不能制造数据模型没有的语义；不能把 presentation link/group/名称当数据。
2. **当前站优先于全局池**（U-3/U-16/U-17）：当前站身份只由当前站 in-scope 数据决定；root 只用于构建目标站。
3. **可返回、可解释、可验收**（U-21/U-22/U-23）：任何导航/角色/边都要有 reason/rule；无权威数据时禁用/显式降级，不猜、不伪造。

每个条款末尾的 **【状态】** 统一为 **【DRAFT / P0 未清，未验收】**（历史实现观察，不等于当前 HEAD 验收）；**【部分实现】** 表示存在路径/已知缺口；**【后续可完善】** 表示标准要求但尚未完成。**任何历史 PASS/截图/单测都不构成当前交付验收。**

---

## 1. 站点语义（Station Semantics）

### FE-S-1 站点定义
**标准**：当前可见图谱永远对应导航栈顶的一个 **station**；station 有 `station_id/depth/frame_id/scope(nodes,edges,groups,links,dimension)/parent`。根站为 LL（root，depth=0），下钻/关联进入的站 depth 递增。
- station 身份由**导航 frame + 栈路径**派生；不是 DOM、不是画布、不是 presentation group。
- 当前站之外的数据不得作为本站成员/角色/目的地判据（FE-E）。

**【状态】** **【DRAFT / P0 未清，未验收】**：`drill.stack` + `applyMultilevelView` 为唯一站切换入口；`assoc-nav-live` 覆盖 `stack=["LL"]`、`LL / L0_1`、association leaf 等站；`render-scene-refactor.md` 的 RenderScene 单场景接入。
**【后续可完善】**：`StationState` 尚未成为不可变对象（见 FE-S-5 / patch audit S1），当前仍有 `applyMultilevelView` 写 entry 的路径。

### FE-S-2 成员 vs 显示（R13-1）
**标准**：**展示 ≠ 成员**。当前站显示的一跳关联节点可以是 `one_hop`，但不得计入当前站成员统计/簇成员/覆盖/引用；成员关系必须有权威数据（contain/派生 membership）或明确的 `unknown`/`unavailable` 状态。
- 不允许用“它出现在画面里”“它在 root 出现过”“它在 demo-groups 里”来判定成员。
- 关联一跳节点在任何统计/图例/agent 可见计数中必须显示为非成员（`membership=false` 或 `unknown`）。

**【状态】** **【部分实现】**：前端已区分 `one_hop` 与 member 的视觉/角色（`assoc-nav-live`: `node011Navigated`、`node006NotNavigated`）；但 `membership` 权威尚未建立（当前 `multilevelStationMemberships` 仍从 presentation groups 取，见 FE-E-3）。**后续必须由后端权威 membership 替换。**

### FE-S-3 背景层（§10/§11/§12/§13）
**标准**：进入子站时上一站可作为**背景化层**存在；背景节点/边只表达“从哪里来”，不可点击导航（返回入口 A 例外）；背景节点不参与当前站成员/角色/目的地；背景边不能替代数据边。
- 上一站整站背景 vs association leaf 只保留 bridge：按 §11/§12 裁决执行；当前已按 §12 联想 leaf 去 L0_1 ghost。
- 背景节点不显示标签（A/返回入口例外），log 深度衰减；背景层位置不是当前站快照。

**【状态】** **【DRAFT / P0 未清，未验收】**：`l0-1-ghost-realapp`: `childBackgroundGhosts`、`childBackgroundNoLabels`、`childBackgroundWhiteGlow`、`childBackgroundDepthDecay`、`childBackgroundEdges`、`backClearsBackground`；`assoc-nav-live`: `station013NoBackgroundDuplicate`、`station013NoGhost`。
**【后续可完善】**：多级背景的 owner/depth 统一模型（patch audit G11/G12）；背景数据只能通过 `backgroundLayers` 携带 owner 标记。

### FE-S-4 站切换事务
**标准**：进入/返回一次站切换必须**原子**：先构造目标站（scope/roles/returnSource），成功才 push/pop；失败保持原站，diff=0，不出现半态/空画布/重复站。
- 同一 `(focus, level, dimension, mode)` 去重；祖先站命中时 `reuse_ancestor`（回到已有 LL，不 push 第二份）；`MAX_STACK=50`（S5-4）保留。
- 同节点重复点击不叠层（`sameAsCurrentOrigin`/`sameComponent`）。

**【状态】** **【DRAFT / P0 未清，未验收】**：`assoc-nav-live`: `llReuseAncestor`、`llFocusNode002`、`repeatDoesNotStack`、`station013NoLassocNo012`；`nodeClick`/`enterMultilevelNode` 共用 `multilevelResolveDestination`。
**【后续可完善】**：destination 输入仍有 `root_native/is_root_station` 即时布尔，且 `multilevelReferenceComponent` 仍用 root 全局池（patch audit G1/S8/S16）——属 FE-E-3 缺口，标准不允许继续扩张；`explicit_subgraph` 已由工作区 rev58 删除（未提交/未验收）。

### FE-S-5 站点状态只读
**标准**：station entry 的 `roles/returnSource/backgroundGhost/backgroundLayers` 必须在 **station builder** 一次构造；`applyMultilevelView`/`update`/`back`/`render` 只能读，不得在视图应用阶段改写 entry。
- 同一 entry 连续 apply 两次结果必须幂等（除力/位置动画）。
- 禁止 `fromBack ? null : ...` 这类“动作式”改写；返回 = 恢复一个 station 状态，不是重写状态。

**【状态】** **【部分实现】**：`multilevelHollowFor`/`roles` 已集中（FE-R/FE-RET 通过）；但 `applyMultilevelView` 内仍写 `entry.presentation.roles` 并清 `backgroundGhost/...`（patch audit S1），**后续必须拆出 `StationState` 构造**。

---

## 2. 点击 / 导航 / 返回

### FE-N-1 点击矩阵（唯一分流）
**标准**：`nodeClick(kind)` 只有一个分流语义表；所有入口（单击、双击入口、bridge、group、background）都走同一张表，不得各自拼条件。

| 用户点击对象 | 当前站语义 | 结果 | 状态 |
|---|---|---|---|
| 纯成员 KP（member，非一跳） | 本站内容 | **不导航**；打开小窗预览/选中 | 【历史观察，未验收】`node006NotNavigated`/`node007NotNavigated` |
| association 一跳（one_hop，extend target） | 挂接节点 | **导航到其所在子图** + 小窗；无子图禁用+原因 | 【部分实现】角色/导航有；LL 目的地/多归属缺权威 membership |
| bridge_return | 返回入口 | 先返回上一站，再打开该桥节点小窗 | 【历史观察，未验收】§12/`bridgeReturned` |
| 簇节点/组 | 聚合节点 | drill 进入簇子图（groupClick） | 【历史观察，未验收】§11/§12 |
| 背景节点（非 A） | 上一站 | 不导航；hover 可提示 | 【历史观察，未验收】§10.1/§12 |
| 画布空白 | 背景 | 清 selection；不导航 | 【历史观察，未验收】S3-7 |
| 双击节点 | —— | 当前为 no-op（避免与单击小窗重复）；未来统一到小窗入口 | 【后续可完善】`JUMP-PREVIEW` 的 `requestJump` 尚未实现 |

**反例/禁止**：按具体 id 决定“哪个可导航”；把 bridge 也当普通成员重复出现；member 点击借自己 drill；one_hop 点击原地 drill 当前站。

**【状态】** **【部分实现】**：单击分流 + 角色历史观察（未验收）；双击/JUMP-PREVIEW 与小窗统一未完成；成员/一跳的权威判定仍受 FE-E-3 制约。

### FE-N-2 纯成员不自下钻（R13-3）
**标准**：当前站**纯成员**点击只走成员语义（打开小窗/编辑器预览；簇按簇规则），**不得因为该成员有 extend/邻接节点/在 root 出现过，就把成员自身当子图入口再压一层**。
- 同一成员重复点击不叠层；成员不能作为 association leaf/bridge 的“第二入口”。

**【状态】** **【DRAFT / P0 未清，未验收】**：`assoc-nav-live`: `node006NotNavigated`、`node006RootNotNavigated`、`node007NotNavigated`；`test_graph_association_leaf_contract.py::test_member_nodes_do_not_navigate_again`。

### FE-N-3 一跳导航（R13-2）
**标准**：association 一跳（当前站 in-scope extend target）点击 → **进入该节点所在知识子图**；不是当前站原地 drill，不是编辑器跳转；进入后按 §11/§12 保留唯一返回入口。
- **入口权威见 FE-N-9**：只有 in-scope extend target 或后端权威 `subgraph_ref`/membership 才可导航；`presentation.subgraph_nodes`/reference 边不得作为入口。
- 无权威子图/无 membership：显示禁用态+原因，**不造空 leaf、不硬压栈、不按 id 猜**。
- 目的地按 FE-E/FE-N-5 的 edge/dimension/membership 规则判定。

**【状态】** **【部分实现】**：跳转角色/单函数历史观察（未验收）；`ll_subgraph`/membership 目的地依赖后端权威（FE-E-3）；当前 `assoc-nav-live` 的 `llReuseAncestor` 是演示行为，不是所有权威。

### FE-N-4 返回入口唯一（R13 / §13.4）
**标准**：每站**至多一个**返回入口，由 entry 派生：`returnSource = bridge | ghost | ancestor`，bridge 与 ghost 互斥；bridge 节点既是返回入口，也可打开其小窗（§12）。
- 不允许 ghost + bridge 同时作为返回入口；不允许“Back 按钮/返回节点”双入口（drillbar 只保留面包屑，返回由 A/ghost 承担，§10.2/rev17）。

**【状态】** **【DRAFT / P0 未清，未验收】**：`l0-1-ghost-realapp`: `ghostConnectorDrawn`、`drillbarOnlyCrumbsNoBack`、`nodeSubgraphReturn`；`assoc-nav-live`: `leafReturnEntryExclusive`、`leafHollowIsBridge`、`bridgeReturned`。

### FE-N-5 目的地判定（R13-4）
**标准**：多归属/一跳目的地只由 **当前站 in-scope 边类别 + dimension（+view_family）+ 权威 memberships** 判定；不得按节点 id、度数、默认子图、root 曾出现猜。
- 多个目的地仍不唯一 ⇒ 显式让用户选；零 ⇒ 禁用；唯一 ⇒ 导航。
- 同一节点在不同 station 的结果可以不同（因为输入不同），但必须可复算、可解释，不得依赖 id/名称。

**【状态】** **【部分实现】**：`multilevelResolveDestination` 单一函数、输入 hashable 化未完成；当前 `root_native/is_root_station` 为即时布尔，`memberships` 来自 presentation（FE-E-3）；`explicit_subgraph` 工作区 rev58 已删除但未验收。**后续必须改为后端权威输入。**

### FE-N-6 小窗与编辑器跳转
**标准**：节点点击/双击产生的“编辑器落点”跳转，统一先出现**小窗预览**，用户确认后再跳编辑器；关闭小窗=不跳，保留视图；图谱内单击选中/下钻/返回/拖拽不弹编辑器跳转。
- 小窗不自动跳；不另起图谱专用跳转窗；目标 KP 给精确 quote/上下文，章节给标题/范围（JUMP-PREVIEW §1–§4）。

**【状态】** **【部分实现】**：当前单击 KP 会 `openGraphEditorJumpPreview`（小窗预览）；双击为 no-op；JUMP-PREVIEW 的统一 `requestJump` 未实现。**后续按 JUMP-PREVIEW 收敛，不新增第二套跳转。**

### FE-N-7 摄影/相机稳定
**标准**：站切换、打开小窗、hover、力循环不得无理由重置相机/缩放/拖动锚点；进入子站允许一次显式 fit/center（可配置 `autoCenter`），返回不得随机重排；被点击导航节点以 `navigationAnchor` 保持原位，其他节点由力自由排布（§10/§13）。
- 小窗打开/关闭不改变相机；pin 状态不持久化（每次新面板 `pinned=false`）。
- 返回时不允许“先弹回随机布局再闪回”；位置以当前背景层位置为初值交给力（§10.4/“力作用返回”）。

**【状态】** **【部分实现】**：`setNavigationAnchor`/`applyPositions`/`anchor` 历史观察（未验收）；`l0-1-ghost-realapp`: `dragKpMovedGhost`、`bgNodesParticipateInForce`、`singleCanvas`；返回相机恢复策略未统一（当前 back 用 update+force，未显式 restore camera；render 默认 resetCamera 路径仍在）。**后续需单独定义 camera policy 并加真机 fixture。**

### FE-N-8 失败可见
**标准**：任何导航/取景失败必须显式（禁用态/原因/`GRAPH_*` 错误/回退 legacy），不得静默 no-op、不得把失败当成功、不得卡在 Loading。
- `FOCUS_LOST`/`DATA_REFRESHED`（S5-6）恢复路径保留；失败 diff=0。

**【状态】** **【DRAFT / P0 未清，未验收】**：失败可见机制有历史观察；但 `rev57-names-scope.json` 当前 `verdict=ERROR`（等待 `scene-nodes` 超时，2026-11-25 15:48），**能力未通过，不得把 ERROR 当“能力通过”证据**；必须先转 PASS 并补 fixture。

### FE-N-9 子图入口权威（会议冲突 C-08 / R13-2 / §13.4）

**标准（四条，适用于所有节点，不是 node-013 特例）**：

1. **`presentation.subgraph_nodes` 绝不能作为子图入口权威。** 它只允许作为 demo 的视觉提示（且必须 `presentation_only=true`），不得进入 `resolveDestination`、不得决定 `association_leaf/ll_subgraph`、不得被当作后端事实。
2. **导航只接受两类入口**：① 当前站 **in-scope、`presence=shown` 的 `extend` target**；或 ② 后端权威的 **`subgraph_ref` / 权威 `memberships`**（须有来源/版本/可复算；当前契约尚未定义，见后端设计 §4/§11-C4/C-08）。除此之外一律不得导航。
3. **`reference` 边不产生导航。** 参考边只表达引用，可打开小窗/编辑器预览；即使 reference 连通分量 >1，也不得把“reference 分量”直接升级为关联子图导航（当前 `reference_component` 行为属 S5 修订项，不得借 demo 标记绕过）。
4. **无权威入口 ⇒ 禁用或仅预览，不造 leaf。** 不得用 `subgraph_nodes`、`demo-groups`、`root` 曾出现、度数、id 来伪造入口；不得造空 association leaf、不得硬压栈。

**真机反例（C-08 证据 = intent-log 记录 18）**：`node-013`「联想子图知识点 B」仅有 `reference|node-011|node-013` 数据边（annotation `ann-mwueqqkx`：边无类型/无箭头、点击却产生导航），但 `demo-groups.json` 的 presentation link 写 `kind=extend`、`subgraph_nodes` 含 `node-013`；旧代码把 `presentation.subgraph_nodes` 当 `explicit_subgraph`，点击被误判为 association leaf。**这是入口权威被 presentation 污染，不是 node-013 需要特例。** 记录 18（`artifacts/agent/graph-agent-intent-log.md:1080-1130`）为用户真机报告 + sidecar/demo 逐行对照，明确把它定为 **C-08 真机复现证据、P0**。

**当前工作区修复（未验收）**：rev58 工作区 `app.js`（sha `60d0d71f…`，**未提交**）的 `multilevelResolveDestination` 已删除 `explicit_subgraph`，`presentation.subgraph_nodes` 注释明确“只视觉、不导航”；但这是**工作区修复**，不是当前 HEAD 验收；checker/fixture/当前 HEAD 真机未完成，旧 `assoc-nav-live` 25 PASS（2026-11-24）不能替代。

**正例/目标**：只有 in-scope extend target（如 `extend|node-006|node-011` 的 `node-011`）或后端权威 `subgraph_ref`/membership 才可导航；`node-013` 因只有 reference 边 ⇒ `preview_only`/`blocked`，并给出 `reason_code=no_authoritative_subgraph_entry`；`node-010` 等 demo `subgraph_nodes` 仅保留为 demo 视觉。

**【状态】** **【DRAFT / P0 未清，未验收】**：历史 P0；工作区 rev58 已删除 `subgraph_nodes`→destination 路径（未提交），但当前 HEAD/真机/checker 未验收；`assoc-nav-live` 的 node013 场景需新增 `referenceEdgeDoesNotNavigate=true`、`presentationSubgraphNodesNotAuthority=true`，并与记录 18 fixture 一起门禁。

---

## 3. 名称权威（Name Authority）

### FE-NM-1 同 id 同名
**标准**：同一 `node_id` 在 LL/深层/leaf/背景所有 station 显示**同一个 authoritative name**；同一屏内不得出现两个名字。
- 名称来源顺序：KP `name` → `label`；`presentation.names` 只能作为**同名补充**，不得 per-station 改名。
- 节点身份比较一律用 id，不用 label/name 做 map/set key（防同名互删）。

**【状态】** **【部分实现】**：`multilevelCanonicalName` 已统一；`assoc-nav-live` 未显式跑 `sameNameAcrossStations`，需补 check；patch audit N2/N3 指出 renderer `_containerLabels` 仍用 label 字符串做身份，必须删除。

### FE-NM-2 禁止 id 兜底
**标准**：有 name/label 的 KP **永远不得显示裸 id**；无 name 的节点显示显式占位（如“未命名知识点”/`unknown:<id>`）并计入诊断；不得 `name || id`/`label || id` 正常路径。
- 站标题/面包屑/小窗标题同规则；`presentation.names` 缺失不能导致显示 id。

**【状态】** **【部分实现】**：`multilevelCanonicalName` 末尾仍有 `return id`（FE-NM-1 的 patch audit N1/N4/N7/N8/N9/N10/N11/N12）；renderer 仍有 label/id 兜底。**后续删除 id 兜底并加占位/诊断。**

### FE-NM-3 名称不是身份/语义
**标准**：名称只用于显示；不得用名称判断容器/成员/角色/目的地；同名不同 id 的节点必须同时存在，不得互删。
- 结构提示线/图例/搜索的名称不能替代 id/边 identity。

**【状态】** **【部分实现】**：canonical 名称已集中；`_containerLabels` 等字符串身份仍存在（patch audit N2/N3）。

---

## 4. 角色唯一（Display Role）

### FE-R-1 三值互斥
**标准**：每站每节点**恰好一个** `display_role ∈ {member, one_hop, bridge_return}`；同节点不得同时以两个角色出现（包括 hollow bridge + solid member 双份）。
- `bridge_return` 只来自 `returnSource.bridge`；`one_hop` 只来自当前站 in-scope extend target / 权威 subgraph entry；其余 `member`。

**【状态】** **【DRAFT / P0 未清，未验收】**：`multilevelNodeRole`/`multilevelRolesForEntry`；`assoc-nav-live`: `station013BridgeUnique`、`leafHollowIsBridge`、`station013HollowBridge`、`station013NoGhost`。

### FE-R-2 单一角色函数
**标准**：角色由单一纯函数从 entry 派生，`nodeClick`/`enterMultilevelNode`/render 共用；禁止并行布尔 `hasAssociationCapability`/`pureStationMember`。

**【状态】** **【DRAFT / P0 未清，未验收】**：`test_graph_association_leaf_contract.py::test_single_return_entry_roles_and_bridge_exclusivity`。

### FE-R-3 角色不是“视觉开关”
**标准**：role 是语义状态，不是临时 class/动画 flag；hover/selected/hollow 只能**叠加**视觉，不得改写 role；selected/hover 不得触发 nav 或空洞；背景/ghost 不占 member 角色。

**【状态】** **【DRAFT / P0 未清，未验收】**：hover/selected 与 hollow 分离（BACKGROUND-STACK 2026-11-15）；`l0-1-ghost-realapp` 相关 checks。

---

## 5. 边作用域（Edge Scope）

### FE-E-1 只用当前站 in-scope 边
**标准**：判定当前站节点的一跳/成员/目的地时，只用 `entry.vm.edges` 中 `presence=shown` 的边；**不得**使用 root payload 的边集。
- root 全集只允许用于：①进入目标站时构建目标站所需全量身份/分量/名称；②根 LL 站自身就是当前站时，根边集=当前站边集（不是“全局池”）。
- 组件/参考子图/leaf 构建也不得把 root 边混入当前站身份；root 仅可作为目标站的构建输入，必须显式标记来源。

**【状态】** **【部分实现】**：`multilevelStationEdgePool` + one-hop 已 station-scoped；`multilevelReferenceComponent` 和 `enterMultilevelNode` 的 leaf `edgePool` 仍拼接 root payload（patch audit G1/G6）；**后续删除 root 混池**。

### FE-E-2 边类型唯一权威
**标准**：可见数据边的 type/direction 只由 VM 数据边决定；presentation `kind` 不得覆盖/伪造 type；**不允许第二套可视线伪装成数据边**。
- 结构提示若必须可见，必须有显式身份/统计/可审计载体（见 FE-H），不能“看起来像边但没有数据模型”。

**【状态】** **【部分实现】**：presentation link 已不进入 `_edgeList`/统计；但 renderer 仍有 `_drawPresentationLinks` 中性蓝线（第二套可见线，patch audit S17），需要 FE-H 的显式结构提示规则。

### FE-E-3 边端点/成员不得由 presentation 决定
**标准**：`group:`/demo 组/`demo-groups.links`/`presentation.groups` 只是视觉；不得作为数据边端点、membership、角色、目的地。
- 需要容器归属：只用派生 `contain(structural)` 或权威 membership（见后端设计 §4/§11）；没有则显式 `unknown/blocked`，不猜。
- `subgraph_nodes` **绝不能作为子图入口/导航权威**；它只能是 demo 视觉提示（`presentation_only`），不得进入 `resolveDestination`；见 FE-N-9。

**【状态】** **【DRAFT / P0 未清，未验收】**：历史 P0；工作区 rev58（未提交/未验收）已删除 `subgraph_nodes` 的 destination 输入，但 `multilevelStationMemberships` 仍从 presentation groups 取 membership（patch audit G10/G7）；不得把 rev58 当当前 HEAD 验收。

### FE-E-4 边/节点 presence
**标准**：只渲染 `presence=shown` 的边/节点；`suppressed/unknown` 不画幽灵边；边/节点 reason/rule_id 必须可解释（S3-5/S4-6）。当前站边数/成员数不得把 suppressed/unknown 计入“已显示”。

**【状态】** **【DRAFT / P0 未清，未验收】**：S4 admission + renderer presence 过滤；`graph-edge-visibility-analysis` 数据（折叠组隐藏边导致 0 条）是**正确行为**，不是丢失。

### FE-E-5 semantic 的永久边界（类型 vs label）

**标准**：
1. **`type=semantic` 永久禁止**：边类型只能 `contain/reference/extend`（S0-3；`edge.json` 三值）。任何把 `semantic` 放进 `type` 的实现 = P0，必须拒绝。
2. **`label=semantic` 是待裁决/待增补，不是已合规**：S10-4 文本写 `(reference|extend ∧ label=semantic)`，但当前 `edge.json` `additionalProperties:false` 且**没有 label 字段**；两者是契约缺口（C7），必须由 S6/S10 增补/裁决（方案 A：加可选 `label`；方案 B：删 S10-4 label 子句）。**裁决前不得写 label，也不得把现状写成“已合规”或“label 可用”。**
3. `contain_kind=semantic` 只能作为已有派生 contain 的 curation overlay，带 `assertion_source/curated_by/at`；不能凭它造新类型/新边。
4. 视觉图例里的 `semantic` 只是**标签/token 名**，不是第四种边类型；不得据此产生第四种点击/导航语义。

**【状态】** **【DRAFT / P0 未清，未验收】**：type 禁令已由 S0/schema 支持；label 现状是**未裁决契约缺口**（C7），不得当 PASS；前端只允许展示 label 名（若未来 schema 支持），当前不写 label。

---

## 6. 显示样式（Visual Tokens）

> 基线：`S3-ADDENDUM-3`（旧 KGviz 2D 视觉值，人裁 2026-11-05）；节点/边/标签/背景统一。以下**DRAFT / P0 未清，未验收**，改动需 S3 修订+决策。

### FE-V-1 KP
- 屏幕空间固定半径 **8px**（2D/3D 同直径；不按 degree 缩放）；hover +3px、target +2px。
- `range_ok=false` 用失效样式；hover/focus 提示“打开知识点”；点击只发事件，导航归 S5（S3-3/S3-7）。
**【状态】**【DRAFT / P0 未清，未验收】。

### FE-V-2 簇/容器
- 簇六边形；正常实心白色；hover/selected/导航空心白色实线外环；空容器/簇同形；不做第三节点形状（S3-2；BACKGROUND-STACK rev53）。
- 簇徽标/标签确定性；禁用 degree 伪造（S3-1）。
**【状态】**【DRAFT / P0 未清，未验收】。

### FE-V-3 边
- 只画 `presence=shown`；颜色：`contain structural #3fb950`、`reference #58a6ff`、`extend #d29922`、`semantic #e06c75`（S3-ADDENDUM-3）。
- 线宽/透明度按旧值；方向箭头只由数据边 type/direction 决定；presentation link 无箭头且不是数据边。**注意：图例里的 `semantic` 只是标签/token 名，不是第四种 `type`；`type=semantic` 永久禁止，`label=semantic` 见 FE-E-5 的待裁决边界。**
**【状态】**【DRAFT / P0 未清，未验收】；[后续] `_drawPresentationLinks` 的裸线需按 FE-H 显式化。

### FE-V-4 标签
- `10px system-ui, sans-serif`，填充 `#adbac7`（invalid `#6e7681`），halo `rgba(13,17,23,0.92)` lineWidth 3；背景节点不画标签（A 例外）。
**【状态】**【DRAFT / P0 未清，未验收】。

### FE-V-5 背景/幽灵
- 背景节点正常白色发光但不画标签、log 深度衰减（scale/alpha/radius/blur 同步）；上一站连边可画但更淡、不进数据边统计；背景节点参与力、不可 pick/拖。
**【状态】** 【DRAFT / P0 未清，未验收】：`l0-1-ghost-realapp`: `childBackgroundWhiteGlow`、`childBackgroundDepthDecay`、`childBackgroundEdges`、`bgNodesParticipateInForce`。

### FE-V-6 结构提示线
- presentation-only 结构提示：固定中性蓝 `rgba(88,166,255,0.55)`、1.2px 实线、**无箭头**；只在 kind=structure/container 且至少一端 group 的未匹配 link；不进 `_edgeList`/edge stats/图例数据。
**【状态】** 【DRAFT / P0 未清，未验收（视觉）】；【后续】按 FE-H-3 显式化。

### FE-V-7 交互态
- hover：当前节点空心（深色内填充+外环）；直连 KP/簇保持亮，其余节点/标签统一变暗；selected 不做第四种填充色（人裁：只有正常亮/变暗/空心三种）。
- 文本不可选：graph host 内 `user-select:none`、canvas `touch-action:none`、`draggable=false`；编辑器/预览区仍可选。
**【状态】** 【DRAFT / P0 未清，未验收】。

### FE-V-8 布局/力
- 单一 RenderScene/单力池；节点位置唯一来源；导航 anchor 固定被点击节点，其他节点力自由；返回以背景层实际位置为初值交给力，不使用固定快照“摆回去”（§10.4）。
**【状态】** 【DRAFT / P0 未清，未验收】：`render-scene-refactor.md`（380 passed）、`l0-1-ghost-realapp` 力/拖拽 checks。

---

## 7. 结构提示非语义（Structure Hint ≠ Semantic Edge）

### FE-H-1 结构提示不产生数据边
**标准**：presentation link/group/`subgraph_nodes` 不得进入 VM、`_edgeList`、edge stats、hover 邻居、G6 边计数；结构提示不是语义边，也不是 `contain`/`reference`/`extend` 的任何数据实例。
- 结构提示只回答“哪个容器接哪个容器/可见 KP”的**布局可读性**，不回答归属/语义/方向。

**【状态】** **【DRAFT / P0 未清，未验收】**：`graph-edge-visibility-analysis` 明确 `presentationHintDraws=6` 不是 node-001 的 9 条边；`renderer.lastRender.edges` 不计提示线。

### FE-H-2 结构提示没有方向语义
**标准**：结构提示线固定无箭头、无 type 图例；不得按 `kind` 自造边类型（`structure/container/extend` 等）当数据语义；用户不能从提示线推断“语义方向”。

**【状态】** **【部分实现】**：当前固定蓝线无箭头符合；但 `kind` 仍由 demo link 决定/绘制，需 FE-H-3 统一为显式结构提示。

### FE-H-3 结构提示必须显式、可审计
**标准**：若产品决定保留结构提示，必须作为 `presentation.structureHints[]` 显式输出（含 `hint_id/source/target/kind/reason`），进入 UI 图例/统计/可访问性名称，且**永远不能**被 agent/后端当数据边；未显式化前只能作为临时视觉，不得新增第二套线。
- 首选方案：**不画**未匹配结构提示；只在用户可开启的“结构提示”开关中出现。

**【状态】** **【后续可完善】**：`renderer-adapter._drawPresentationLinks` 当前是隐式第二套线（patch audit S17）；需按本条款改造，未改前不得扩展其语义。

### FE-H-4 结构提示不得改变身份/成员/导航
**标准**：结构提示的节点/组不因提示线而进入 `fgIds/presentationGroups`，不改变 role/membership/destination；L_ASSOC 等上一站容器不得通过提示线进入当前站。

**【状态】** **【DRAFT / P0 未清，未验收】**：`9de2f45b` + `assoc-nav-live`: `leafNoPresentationGroupLeak`、`station013NoLassocNo012`；但 membership 的 presentation 来源仍是独立缺口（FE-E-3）。

---

## 8. Hover / 背景 / Force

### FE-F-1 Hover 不改变导航
**标准**：hover 只是瞬时视觉；不改 frame/stack/focus/selection；hover 不打开小窗、不触发导航；hover 后移出恢复。
- hover 目标：直连节点/簇（含 presentation 已准入的视觉 links）亮，其他变暗；hover 节点空心。

**【状态】** **【DRAFT / P0 未清，未验收】**：S3-7/S5-3；`nav-controller` hover 不改变导航。

### FE-F-2 背景节点参与力但不可交互
**标准**：背景节点与前景同一力池（不重叠），按背景程度削弱；不可 pick/drag/click（A 例外）；背景边可画但更淡、不进数据统计。

**【状态】** **【DRAFT / P0 未清，未验收】**：`bgNodesParticipateInForce`、`childBackgroundEdges`。

### FE-F-3 力/位置唯一来源
**标准**：节点位置/速度/pin 只在 `RenderScene`/`RenderNode`；不得有第二份位置表或外挂力环；布局/拖拽/快照/首屏网格统一走 `moveTo/applyPositions`；返回/进入力循环唯一。

**【状态】** **【DRAFT / P0 未清，未验收】**：`render-scene-refactor.md` 已完成；grep `_positions` =0（报告）。

### FE-F-4 背景程度
**标准**：背景按 depth log 衰减：`lg=log2(depth+1)`、`scale=max(0.55,1-0.18*lg)`、`alpha=max(0.28,0.62-0.14*lg)`；半径/发光同步；更早层更小更淡；不因背景数量超限静默裁掉上一站（上限/裁切按 §10.6）。

**【状态】** **【DRAFT / P0 未清，未验收】**：`childBackgroundDepthDecay`；裁切上限仍待性能/原型确认（BACKGROUND-STACK §10.6/§13.6）。

### FE-F-5 Hover/背景不得制造边
**标准**：background edges / hover 邻居只来自**已存在的 VM 数据边或显式 presentation hints**；不得为“看起来有连接”动态生成边；hover 邻居不得用 root 全局池计算。

**【状态】** **【部分实现】**：hover 已用 scene/edge list；需删除 root 全局池参与（FE-E-1）；presentation hints 不得进入 hover 邻居（当前未进 `_edgeList`，保持）。

### FE-F-6 性能预算
**标准**：S3-10 默认 `max_nodes=200/max_edges=400/60fps/动画≤180ms`；超预算由 S4 显式 suppressed，不在 Renderer 静默裁；背景层节点上限/裁切有 badge/日志（P2 性能）。

**【状态】** **【DRAFT / P0 未清，未验收】**：S4 budget；【后续】背景上限与 451 节点性能实测（BACKGROUND-STACK §10.9/§13.6）。

### FE-F-7 高亮是临时视觉层（hover-only 驱动）

**标准**（**来源：用户裁决 2026-11-26**）：图谱中的"高亮"只有**一种**语义 = **悬停高亮（hover highlight）**。它是**临时视觉层**，不是数据状态、不是选中状态、不是导航状态。

- **唯一驱动源**：指向设备的悬停事件（`pointerenter`/`pointerleave`，或等价 `pointerover`/`pointerout` 事件对；触摸设备以其"临时指向"等价物实现）。**禁止**由 click/selection/导航/数据变更/定时器/入场动画等非悬停事件驱动。
- 高亮**只影响呈现**（亮/暗/空心/线强调），**不得**改写节点/边身份、`role`、`membership`、`presence`、数据边集合（FE-R-3、FE-H-1）。
- 同一时刻**至多一个** hover 焦点；不得同时维持多个高亮集合，也不得"累积高亮"。
- 基线不变式：无 hover 时与有 hover 时的**非高亮部分**必须逐像素语义一致（只允许高亮目标/非目标的亮暗差，不允许布局/位置/身份变化）。

**【状态】** **【DRAFT / P0 未清，未验收】**：既有 FE-F-1 只约束"hover 不改变导航"，本条补齐"**高亮只能由 hover 驱动**"；实现侧需真机 fixture（见 §11.3）。

### FE-F-8 点击/选中不得自动产生边高亮

**标准**（**来源：用户裁决 2026-11-26**）：`click`/`selection` **不得自动产生边高亮**——包括"点击节点后把它的直连边点亮且不退出"这类路径。

- `selection` 的**合法用途仅限**：① 预览（小窗）；② 选中态（**仅节点**，且不新增第四种填充色——见 FE-V-7 人裁"只有正常亮/变暗/空心三种"）；③ 作为导航动作的输入（FE-N-1）。
- 点击产生的视觉变化必须**可退出、可解释**；**没有退出逻辑的点击高亮一律不得实现**（用户裁决原文）。
- 导航类点击的视觉反馈由**站切换/相机/背景层**承担，**不得**借用"边高亮"表达（否则等于把导航伪装成高亮状态，混淆"状态"与"动作"）。
- 引用：**FE-N-9**（导航只接受当前站 in-scope `presence=shown` 的 `extend` target 或后端权威 `subgraph_ref`/membership；无权威 ⇒ 禁用/仅预览，不造 leaf）；**R13-2**（点击关联挂接节点 = **导航到其知识子图**；无可判定子图 ⇒ 禁用+原因，**不是**"点亮边"）；**RULE-PRESENTATION**（presentation 只做视觉，不生成语义边/成员/导航权威）。

**【状态】** **【DRAFT / P0 未清，未验收】**：新增约束；需静态断言（禁止 click handler 写高亮集合）+ 真机 fixture。

### FE-F-9 Hover 退出全集（必须全部覆盖）

**标准**（**来源：用户裁决 2026-11-26**）：hover 高亮必须在下列**任一**事件发生时**立即清除**，并回到"无 hover 焦点"基线（与无 hover 时视觉 **diff=0**）：

1. **`pointerleave` 画布**（canvas/host 边界移出）；
2. **hover 到空白/背景**（无节点/无边的画布区域，含背景层与结构提示线所在的空白命中区）；
3. **hover 到另一个对象**（节点→节点、节点→边、边→节点；切换即清旧焦点，不得叠加）；
4. **导航/返回/视图切换**（进入子站、返回上一站、切换 level/dimension/view_family、切换全展开、开关 2D/3D、打开/关闭小窗）；
5. **`resize`**（窗口/面板尺寸变化，含侧栏拖拽）；
6. **`camera-reset` / `force-reset`**（重置相机、重跑力、布局重排、`applyPositions` 批量位移）。

**补充必覆盖**：页面失焦（`blur`/`visibilitychange`）、hover 目标被移除或替换（数据刷新、`presence` 由 `shown` 变 `suppressed`/`unknown`）、`Escape`（若同时存在选中态则一并清除）。

- **判据**：**不存在"高亮残留"路径**；上述任一事件后若仍可观测到高亮 ⇒ **FAIL**。

**【状态】** **【DRAFT / P0 未清，未验收】**：需真机 fixture 逐项覆盖（建议命名 `hoverClearedOn<Event>`，共 6+3 项）。

### FE-F-10 Highlighter 不得进入数据/统计/邻居通道

**标准**（**来源：用户裁决 2026-11-26**）：highlighter 是**纯渲染层**；其产物（高亮集合、邻接缓存、着色标记）**不得**进入：

- **`_edgeList`**（渲染数据边清单）——不得因高亮而增删边；
- **边/节点统计**（度、成员计数、覆盖、引用统计、G6 边计数）；
- **hover 邻居（hover adjacency）**计算——邻接必须来自既有 VM 数据边或显式 presentation hints（FE-F-5），**不得由 highlighter 反向供给**；
- **数据边身份**（边 id / canonical key / `data_edge_ids`）——highlighter 不得合成、改写或"临时替代"边身份；
- **VM / ViewResponse / G6 快照**——高亮是瞬时 UI 状态，不进任何契约载荷。

- 引用：**RULE-PRESENTATION**（presentation 只做视觉，不生成语义边/成员/导航权威）；**FE-H-1**（presentation 结构提示不进 `_edgeList`/edge stats/hover 邻居/G6 边计数）；**FE-E-3**（边端点/成员不得由 presentation 决定）。

**【状态】** **【DRAFT / P0 未清，未验收】**：与 FE-F-5 同向；需静态断言（highlighter 不得写 `_edgeList`/stats/adjacency）。

### FE-F-11 未来 click highlight 的前置门禁（不得由实现私自恢复）

**标准**（**来源：用户裁决 2026-11-26**）：如未来产品确需"点击高亮"，必须先满足**全部**前置条件，方可进入实现：

1. **先有退出逻辑**：FE-F-9 的退出全集逐项覆盖点击高亮（含"再次点击同一对象取消"、点击空白取消、导航/返回/视图切换取消）；
2. **产品裁决**：由人/Lead 显式裁决并落盘 decision（记录交互语义、退出语义、与 selection/预览的关系），**不得**由实现者自行认定"用户想要点击高亮"；
3. **契约增补**：若需新的状态载体（如 `selected_*` 字段），按对应冻结稿变更控制走修订/增补（S3/S5/S6），**不得**在未增补前私自加入 VM/ViewResponse；
4. **机检 + fixture**：至少覆盖"点击高亮可退出""点击不改变数据边身份/统计""高亮不触发导航"三类断言。

- **禁止**：以"临时实验/内测/就这一次"为由在实现里恢复**无退出逻辑**的点击高亮（用户裁决：**若无退出逻辑不得实现**）。
- 引用：**R13-2**（点击语义是导航/禁用，不是高亮）；**FE-N-9**（无权威入口 ⇒ 禁用/仅预览，不造 leaf）；**RULE-PRESENTATION**。

**【状态】** **【DRAFT / P0 未清，未验收】**：本条为**门禁条款**，**不批准**任何 click highlight 实现；实现侧不得以本条为"已授权"依据。

---

## 9. 小窗与摄影稳定

### FE-W-1 小窗是编辑器跳转前置
**标准**：图谱→编辑器的跳转必须经小窗预览；关闭小窗不跳、不改变编辑器位置；打开小窗不触发导航/不改变相机；小窗关闭后保留图谱选中/聚焦。
- 小窗内容：KP 精确 quote/上下文；章节标题+范围；同名/歧义列候选；唯一“打开编辑器”动作。

**【状态】** **【部分实现】**：当前单击 KP 打开 `openGraphEditorJumpPreview`；JUMP-PREVIEW 的统一 `requestJump`/双击入口未完成；小窗 pin 不持久化（`l0-1-ghost-realapp`: `nodeSubgraphLinkPanel`）。

### FE-W-2 小窗锚点与相机稳定
**标准**：小窗使用节点虚拟锚点，开/关不平移/缩放画布；`pinned=false` 默认，不持久化 pin；点击画布 outside 关闭；键盘 Esc 关闭；不因小窗关闭而改变图/相机。

**【状态】** **【DRAFT / P0 未清，未验收】**：虚拟锚点/outside pointerdown；`pin` 不持久化（render-scene-refactor §4.7）；`l0-1-ghost-realapp` jump panel checks。

### FE-W-3 双击/单击语义
**标准**：单击选中/预览，双击也应统一进小窗（JUMP-PREVIEW），**不得**双击直接 jump 编辑器、也不得与单击重复弹两次；同一节点/同一意图去重（300ms/pending）。

**【状态】** **【后续可完善】**：当前 `nodeDblClick` 为 no-op；单击已走小窗。后续按 JUMP-PREVIEW 收敛，不新增第二套跳转。

### FE-W-4 导航锚点
**标准**：进入节点/簇子图时被点击节点保持原位（`setNavigationAnchor`/pin）；返回时被点击 bridge/簇保持原位；其他节点力自由；同一时间最多一个 anchor。

**【状态】** **【DRAFT / P0 未清，未验收】**：`setNavigationAnchor`、`anchor` opts；`l0-1-ghost-realapp` 拖拽/位置 checks。

### FE-W-5 摄影/相机策略
**标准**：站切换允许一次显式 fit/center（`autoCenter` 开关）；返回不得随机复位或跳变；小窗/拖拽/力不重置相机；相机 reset 只由显式用户动作/`resetCamera` 触发；每次进入子站后相机状态可解释。
- 相机状态属于 Presentation，不进 VM；不持久化深栈相机（S5-12 只持久化 `mode/dimension/level0 frame`）。

**【状态】** **【部分实现】**：`fitView`/`camera`/`resetCamera` 存在；返回路径用 update+force 未显式恢复相机；`render` 默认 `resetCamera` 需按本条款统一。**后续加真机 camera fixture。**

### FE-W-6 禁止第二套“返回”
**标准**：不允许 drillbar 返回按钮 + 节点 A/ghost + Back 键三套并存；返回入口唯一（节点 A/ghost/面包屑导航；面包屑是导航控件不是图谱节点）。drillbar 只保留面包屑（rev17）。

**【状态】** **【DRAFT / P0 未清，未验收】**：`drillbarOnlyCrumbsNoBack`；`nodeSubgraphReturn`。

---

## 10. 当前状态矩阵（总体验收：未通过，P0 未清）

> 本表是**历史观察**，不是验收 PASS；旧 `assoc-nav-live` 25 PASS（2026-11-24）早于 rev57 ERROR，不能当当前 HEAD 验收。任何“历史观察”都不代表当前 HEAD 通过。

| 条款组 | 当前结论 | 证据 |
|---|---|---|
| FE-S-1/2/3/4 | 历史观察（未验收）；成员权威部分实现 | `assoc-nav-live`、`l0-1-ghost-realapp` |
| FE-S-5 状态只读 | **部分**（apply 写 entry） | patch audit S1 |
| FE-N-1/2/4/6 | 历史观察（未验收）；双击统一/JUMP 部分 | 契约测试、§12、JUMP-PREVIEW |
| FE-N-3/5 一跳/多归属 | **部分**（membership 未权威；C-08 入口权威缺口） | FE-E-3/FE-N-9；`llReuseAncestor` 是演示 |
| FE-N-9 子图入口权威 | **DRAFT / P0 未清，未验收**：历史 C-08；工作区 rev58 已删 `subgraph_nodes`→destination（未提交），但当前 HEAD/真机/checker 未验收 | C-08；记录 18；`ann-mwueqqkx` node-013 反例 |
| FE-E-5 semantic 边界 | **DRAFT / P0 未清，未验收**：type=semantic 永久禁止；label 是 C7 待裁决/待增补 | S10-4 vs edge.json 无 label |
| FE-N-7/8 相机/失败 | 部分；失败可见历史观察（未验收） | `ERROR` 证据；camera 待统一 |
| FE-NM-1/2/3 名称 | **部分**（id 兜底/标签身份） | patch audit N1–N13 |
| FE-R-1/2/3 角色 | **DRAFT / P0 未清，未验收** | `station013BridgeUnique` 等 |
| FE-E-1/2/3/4 边作用域 | **部分**（root 混池、presentation membership） | patch audit G1/G6/G10 |
| FE-V-1..8 样式/力 | **DRAFT / P0 未清，未验收** | S3-ADDENDUM-3、`l0-1-ghost-realapp`、render-scene |
| FE-H-1/2/4 结构提示 | 历史观察（未验收）视觉；H-3 显式化后续 | `graph-edge-visibility-analysis`、patch audit S17 |
| FE-F-1..6 hover/force | 大部分历史观察（未验收）；根池/hover 边缘后续 | patch audit、render-scene |
| FE-W-1/2/4/6 小窗/锚点 | 历史观察（未验收）；W-3/W-5 后续 | `linkPanel`/anchor；JUMP-PREVIEW |

---

## 11. 验收命令与证据

### 11.1 静态/单测（当前可跑）

```bash
node --check src/memoria/ui/static/app/js/app.js
node --check src/memoria/ui/static/app/js/graph-multilevel/renderer-adapter.js
python -m pytest tests/test_graph_association_leaf_contract.py -q
python -m pytest tests/graph/ui/test_l0_1_ghost_enter.py -q
python -m pytest tests/graph -q
```

- `test_graph_association_leaf_contract.py` 钉住 role/return/scope/presentation 的**源码契约**（不是行为替代）；
- `test_l0_1_ghost_enter.py` 是**真机 CDP**（pytest wrapper，真实页面/Edge/CDP）；
- `tests/graph -q` 当前历史基线 317+，新改动必须全绿（以 Lead 当次门禁数为准）。

### 11.2 真机证据

| 证据 | 检查（示例） | 用途 |
|---|---|---|
| `artifacts/agent/verify/graph/assoc-nav-live.json` | `node006NotNavigated`、`node006RootNotNavigated`、`llReuseAncestor`、`station013BridgeUnique`、`leafNoPresentationGroupLeak`、`backFrom013Restores006`、`repeatDoesNotStack`（共 25 checks；**历史 PASS 2026-11-24，不作当前验收**） | 角色/返回/作用域/多跳历史回归 |
| `artifacts/agent/verify/graph/rev57-names-scope.json` | `verdict=ERROR`（2026-11-25 15:48，等待 `scene-nodes` 超时；**当前失败，必须转 PASS 后才能称 RULE-NAME/SCOPE 通过**） | 当前失败证据，不作 PASS |
| `artifacts/agent/verify/graph/l0-1-ghost-realapp.json` | `childBackgroundGhosts`、`childBackgroundNoLabels`、`childBackgroundWhiteGlow`、`childBackgroundDepthDecay`、`bgNodesParticipateInForce`、`drillbarOnlyCrumbsNoBack`、`nodeSubgraphLinkPanel` | 背景/力/小窗/样式 |
| `artifacts/agent/verify/graph/l0-1-ghost-realapp.json` / `assoc-nav-live.json` | 任何 `verdict:ERROR` 必须当作失败，不允许当 PASS | 失败可见 |

### 11.3 目标新增（本规范要求，落地时补）

- `sameNameAcrossStations`、`noIdFallbackForNamedKp`（FE-NM）；
- `rootEdgeDoesNotMarkOneHopInRoot`（FE-E-1）；
- `presentationDoesNotCreateMembership`、`presentationDoesNotSetDestination`（FE-E-3/FE-H）；
- `referenceEdgeDoesNotNavigate`、`presentationSubgraphNodesNotAuthority`（**C-08/FE-N-9**；node-013 回归）；
- `returnEntryNotClearedByBackForward`（FE-N-4）；
- `renamedIdsNoSpecialCase`（改名 fixture，FE-N-1/FE-N-5）；
- camera fixture：进入/返回/小窗打开前后 camera 值断言（FE-W-2/5）。

---

## 12. U / R13 / RULE 覆盖

### 12.1 R13

| 条款 | 本规范落点 |
|---|---|
| R13-1 展示≠成员 | FE-S-2、FE-E-3 |
| R13-2 一跳→所在子图 | FE-N-3、FE-N-5、FE-N-9 |
| R13-3 纯成员不自下钻 | FE-N-2 |
| R13-4 多归属由边/维度 | FE-N-5、FE-E-1 |

### 12.2 U-1..U-35（全部覆盖，缺一不得评审）

> **2026-11-26 说明（hover 高亮裁决）**：该裁决**不新增 U 项**，也**不改变**本表任何既有 U 的落点——它是对既有 FE-F-1 / FE-V-7 / FE-H-1 的**收紧与机检化**，落点为 **FE-F-7..FE-F-11**。若未来要新增"点击高亮"，因其属于**现有 U 未覆盖的交互思想**，必须先按 **U-23** 重开研讨/议程（见 FE-F-11 与 §13-7），**不得**在实现里直接恢复。

| U | 本规范落点 |
|---|---|
| U-1 | §0 原则/FE-V |
| U-2 | FE-S、FE-N-1 |
| U-3 | FE-E-1、FE-F-6 |
| U-4 | FE-S-1、FE-S-4 |
| U-5 | FE-S-1（当前站默认） |
| U-6 | FE-V-2/FE-S-3 |
| U-7 | FE-N-4（下钻） |
| U-8 | FE-S-1/FE-N-5（dimension） |
| U-9 | FE-N-5（dimension 显式） |
| U-10 | FE-E-1/FE-E-2（E_relation 全类型） |
| U-11 | FE-F-6/FE-N-5（hop） |
| U-12 | FE-N-5 |
| U-13 | FE-V-2/FE-S-2（簇） |
| U-14 | FE-S-2/FE-V-2 |
| U-15 | FE-N-3/FE-S-3 |
| U-16 | FE-E-1/FE-E-2 |
| U-17 | FE-S-3/FE-E-1/FE-N-9 |
| U-18 | FE-N-3/FE-F-6 |
| U-19 | FE-N-1 |
| U-20 | FE-N-6 |
| U-21 | FE-N-5/FE-N-9/FE-S-1 |
| U-22 | FE-N-3/FE-N-5 |
| U-23 | §14 变更控制（未覆盖即重开） |
| U-24 | 本文引用 vision，不改写 |
| U-25 | FE-N-5（reserved dimension fail-closed） |
| U-26 | FE-S-1（默认/全展开开关） |
| U-27 | FE-E-2/FE-E-4/FE-N-9（presence/type） |
| U-28 | FE-V-1（KP 最小粒度） |
| U-29 | 后端设计 §2（agent 设计 KP） |
| U-30 | FE-E-2（A 维度 E_relation） |
| U-31 | FE-N-5（多归属） |
| U-32 | FE-F-6/FE-W-5（性能/取景） |
| U-33 | FE-V/FE-W（2D/3D 同渲染接口） |
| U-34 | §14 评审流程 |
| U-35 | 后端设计 §1/§10（DFD/ER/状态图） |

### 12.3 RULE-* 对照

| RULE | 本规范落点 |
|---|---|
| RULE-NAME | FE-NM-1..3 |
| RULE-SCOPE | FE-S-1/FE-E-1 |
| RULE-ROLE | FE-R-1..3 |
| RULE-RETURN | FE-N-4/FE-S-5 |
| RULE-NO-ID-SPECIAL | FE-N-1/FE-N-5 |
| RULE-PRESENTATION | FE-E-3/FE-N-9/FE-H-1..4/**FE-F-7..11（高亮只做视觉，不进数据/统计/邻居/边身份）** |
| RULE-DATA-WRITE | FE-N-6/后端 §8；**写路径 HOLD（旧 human dec `dec-20261102-5f71d1da` 未 superseded）** |
| RULE-TEST | §11 验收（**FE-F-9 退出全集需逐事件真机 fixture；FE-F-10 需静态断言**） |
| RULE-SEMANTIC | FE-E-5/FE-E-2/FE-H-1 |

---

## 13. 不做/变更控制

> **KB 写入路径：HOLD（会议 Q4 裁决前不执行）。** `team/decisions.jsonl` 的旧 **human** 决策 `dec-20261102-5f71d1da`（“agent 全权接管 semantic contain”）没有被正式标 `superseded`；更晚的 Lead 冻结 S10 **不能仅凭“更晚”自动覆盖 human 决策**。必须由人显式确认“以 S10 为准”并写新 human decision / `superseded_by`，或显式重开 S10 写路径。在裁决前：agent 只读；产品 curation writer 也保持 HOLD；任何 KB/删除/加边都不执行。

1. **不新增第二套可视线/第二套返回/第二套跳转窗**；presentation 不能变数据权威。
2. **不按 id/名称/demo 常量做交互分支**；特例必须上升为 dimension/edge/membership 规则（RULE-NO-ID-SPECIAL）。
3. **不在前端猜测 membership**：membership 不存在时显示“归属未确定/禁用”，不拿 demo-groups 顶替。
4. **不改冻结稿**：涉及 S3/S5/S6/S7/S10 字段/点击语义/membership/semantic 的改动，按后端设计 §11 走修订/增补/重开；本规范不批准任何绕过。
5. **UI 视觉/交互值变更**：按 S3-ADDENDUM-3 变更控制（S3 修订+决策），并同步本规范 + 真机 fixture。
6. **U-23**：若本规范未覆盖某个用户交互思想，先重开研讨/议程，不在代码里加 if。
7. **点击高亮（click highlight）不得实现**（用户裁决 2026-11-26）：除非同时具备 FE-F-11 的四项前置（退出全集覆盖 + 产品裁决落盘 + 必要契约增补 + 机检/fixture）；**不得**由实现以"临时/内测"为由恢复无退出逻辑的点击高亮。高亮语义只有 **hover 临时视觉层**（FE-F-7）。
