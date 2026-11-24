# 背景栈视图设计（Background Stack）

> 状态：**待多人研讨**（人提出，2026-11-06）；0.5 HOLD；未实现、未发布。
> **最新**：2026-11-24 人裁决「关联挂接节点的归属与点击导航」已记入 §13（R13-1..R13-4）。
> 替代：点击子图节点后“硬切换视图 + 返回按钮”的交互（task-389）。
> 目标：消除视图割裂感，把导航栈直接画成同一画布上的背景层。
> **本文 §1 之后是 Lead 的初步整理，不是定稿；不得当成人意图的最终解释。所有语义以 §0 原话为准，经多人独立解读后由 Lead 汇总。**

## 0. 人原话草稿（逐字，不得改写）

> 我有一个绝妙的样式设计，之前我不是说：”本图谱视图点击子图谱节点进入该子图谱视图“吗，  我觉得直接切换视图，可能会造成割裂感，不妨这样，  上层的对应节点， 连接本层的对应节点（如果没有对应节点，两种视觉方案：1连接本视图最大的节点；2连接本视图图谱最外的虚线包围框， 这是连接的效果，  然后，上一层（不一定是上一层吧，更准确应该讲跳转关系，也就是我们的上一站，用户可能点击各种各样的关系跳转到新的图谱视图）的图谱视图是以一种背景的表示形式显示在当前图谱的，（以下效果的程度我称之为背景程度）可以调低透明度、节点大小整体调小亮度调低、不显示文字除了节点A(后面讲到节点A是什么），然后我们在上一站点击的那个节点，称之为 节点A,   这个节点A在本图谱视图正常样式，但是要换一个颜色，表示点击它可以返回上一站； 假设用户的层次深入链路是   X->Y->Z,  现在显示Z的视图，  X  和 Y都是正常作为“背景”显示， 而且每次步进，上一级的背景程度在下一次累加（log(原来+增量)），上一级背景的”节点A"就不再特殊处理（颜色，文字显示）；补充，背景节点和当前视图节点一样是有相互作用力而不重叠的，只不过作用力也会因为“背景程度”按照那个log机制削弱；补充：每次点击进入到子视图，窗口都要进行一次居中定位（设置带开关），定位到当前显示的图谱视图的中心；为了防止背景节点太多干扰主视图，限制到达一定数量，就裁切过去的链路最早的视图所属的节点，假如步进一次导致节点数量超出，但是裁切到”上一站“仍然超，不裁，保留“上一站”作为背景

## 1. 视图栈（Lead 初步整理，待研讨）

导航栈按访问顺序保存每一站：

```text
stack = [X, Y, Z]
Z = 当前（foreground）
Y = 上一站（immediate previous）
X = 更早
```

每站保存：

- `view_id` / `title` / `breadcrumb`
- `focus`、当前节点集、边集、布局种子/坐标、相机（pan/zoom）
- `clicked_node_id`：用户在该站点击进入下一站的节点
- `selection`

点击 group 进入子图 = `push(view)`；点击节点 A 或 Back = `pop()`。
返回后恢复上一站的节点集、坐标、相机、选中与 focus，不重新随机布局。

## 2. 背景层

当前站正常渲染；更早站作为背景渲染：

- 不显示文字（节点 A 例外）；
- 降低整体透明度、节点尺寸与亮度；
- 保留边，但更淡；
- 背景节点仍参与同一力导向模拟，和当前节点一样不重叠；作用力按背景程度削弱。

背景程度（示例参数，原型可调）：

```text
age(i) = stack.length - 1 - i        # 0 = 当前
level  = log(1 + age)                # 人要求的 log 累加
opacity = 0.55 / (1 + level)
size    = 1.0 / (1 + 0.35 * level)
force   = 1.0 / (1 + 0.75 * level)
```

当前层 `age=0, level=0`，完整样式；越早越淡、越小、力越弱。
“背景程度”逐层累加，但按 log 衰减，避免第二层突然消失。

## 3. 节点 A 与返回

- 只有**上一站**被点击的节点称为 **节点 A**；
- 节点 A 在当前视图以正常尺寸/正常样式显示，但使用 accent 色（区别于普通节点与选中态）；
- 节点 A 显示文字；点击它 = 返回上一站；
- 更早层的 A 不再特殊处理（无 accent、无文字），仅作为普通背景节点；
- 每个非根站同时保留 Back 按钮与面包屑作为无障碍/显式入口。

## 4. 连接线

从上一站的节点 A 连到当前站的“对应节点”：

- 优先按同一 id / `parent_id` / `mapped_from` 映射；
- 无映射时两种方案（原型先实现方案 1，方案 2 留开关）：
  1. 连到当前视图度数最高/最中心的节点；
  2. 连到当前视图最外的虚线包围框（表示“从子图边界进入”）；
- 连接线样式独立于普通边（更粗/带箭头/低饱和），不遮挡主图；
- 更早层的连接线可选保留，但随背景程度变淡。

## 5. 居中

每次进入子视图，对当前视图做一次 `fit/center`（带 `autoCenter` 开关）。
返回上一站时恢复保存的相机，不重新居中。

## 6. 裁切

背景节点过多会干扰主视图：

- 上限 `maxBackgroundNodes`（默认建议 120，可配置）；
- 超限时从**最早**的站开始整站裁掉；
- **上一站永不裁**；若裁到上一站仍超限，保留上一站，允许超限；
- 显示背景节点计数/裁切 badge，日志记录裁掉了哪些 view。

## 7. 交互与可访问性

- 点击背景非 A 节点：不触发跳转（避免误触）；可 hover 显示提示“背景视图：X”；
- 点击 A / Back / 面包屑：逐层返回；
- 键盘：Back 按钮可 Tab/Enter；Esc 可返回上一层（可选）；
- 过渡：进/出栈用 150–250ms 透明度/尺寸过渡，不要瞬移。

## 8. 验收

1. X→Y→Z 三层截图：Z 前景、Y 背景、X 更淡；节点 A 特殊且可点击返回；
2. 连接线：有映射 / 无映射（最大节点/包围框）两种；
3. 背景参与力且不重叠；前景不被背景抖动/瞬移；
4. 裁切：超限从最早站裁，上一站保留；
5. 居中开关生效；
6. 根视图无背景、无返回按钮；返回恢复原坐标/相机/选中；
7. 0.5 HOLD，不改冻结 S0–S10/C0。

## 9. 未决

- 背景站是否响应 hover/点击（默认仅 A 可点）；
- 包围框连接方案是否与“组包络”冲突；
- 背景节点上限与力导向性能（候选 451 节点时需实测）；
- log 公式的具体参数需原型截图调定。

## 10. 人的裁决（2026-11-06，逐条记录）

> 以下为人在研讨后给出的明确裁决，优先于 §1–§9 中与它们冲突的 Lead 初步整理。

1. **不是两层画布**：背景准确说也在本层画布上，只是背景节点**参与相互作用、但不能点击**。
2. **节点 A 要画第二个实例**：即使当前视图已有同 id 的真实节点，也要另画一个 A；这是为了**区分“点击 A 返回”与“点击真实节点”**的语义。
3. **上一站 = 访问顺序**：不按层次定义，因为点击节点“进入到”的新视图不一定是层次关系，也可能是别的关系；所有访问都按站序入栈。
4. **允许背景力推动前景**：力作用之后会慢慢稳定；不要求前景在背景力下零位移。
5. **不是切换画布，而是同一画布上的不同视图**：进入子图时不清空画布；父层的 A 以背景幽灵节点留在同一画布上，并以跨层连接线连到子图的入口节点（入口锚点可命名为 L0_1）。返回时移除前景层，A 恢复前台。

仍待裁决/原型确认：A 第二个实例的落点与偏移、A 与真实同 id 节点的命中优先级、无映射时连接线连最大节点还是子图整体、裁切口径与上限、返回是否恢复选中、UI 过渡与物理 settle 的时限。

## 11. 人的裁决（2026-11-15，联系型知识点跳转的背景清理）

> **原话（逐字，Annotation `ann-mwhas61b`）：**
> 「点击联系型知识点之后，原来背景化的内容都可以丢掉除了“上一站中以关联关系连着他”的那个节点，这是因为联系型和上一站的知识图谱没有关系」

### 11.1 语义

- 点击的是**联系型/关联型知识点**（不是层级子图/容器）时：
  - **丢弃**上一站整张背景图（不保留 Y/X 的普通背景节点、边、力）；
  - **仅保留**上一站中通过**关联关系边**直接连到该联系型知识点的那个节点；
  - 该节点作为本层唯一的“上一站桥/节点 A”显示，保留返回上一站的语义。
- 理由：联系型知识点与上一站的知识图谱**没有层级/结构关系**；把整站背景带过来会错误暗示两者同属一个知识图谱，污染语义。

### 11.2 实现含义（待原型）

- 背景栈裁剪不能只按“站序/数量”裁；必须按**跳转边类型**决定：
  - `hierarchy` / `structure` / 容器下钻 ⇒ 维持 §1–§10（上一站整站背景 + A）；
  - `association` / 联系型 / 联想边 ⇒ **只保留关联边端点**（若上一站有多个关联入边，先记录候选，原型阶段再定“全部保留还是仅当前点击边”）；
- 只有被保留的关联端点算作 A；其余上一站节点严禁以 ghost/background 形式出现；
- 跨层连接线：从被保留的上一站关联端点连到当前层的联系型节点（或当前层入口锚点）；
- 焦点/居中/返回：仍按既有栈语义；返回上一站时恢复上一站完整视图。

### 11.3 待确认

1. 一个联系型知识点在上一站有**多条关联入边**时，保留全部端点，还是只保留用户本次点击路径对应的那一条？——需人裁决。
2. 该保留节点是否仍画“第二个实例 A”，还是直接复用上一站真实节点（与 §10.2 的 A 规则可能冲突）？——需人裁决。
3. 联系型节点若同时有层级/结构边，是否仍按“联系型”清理背景？——建议以**进入时点击的边类型**为准。

## 12. 人的补充（2026-11-15，联想知识点自身图谱不显示 L0_1 背景 ghost）

> **原话（逐字，Annotation `ann-mwhbit9z`）：**
> 「现在是联想知识点的图谱，不需要显示这个节点」

### 12.1 人的澄清（2026-11-15）

> 「“指背景里的某个 L0_1 ghost”上一站桥节点需要，用于点击返回」

因此 §12 的“这个节点”= **背景里的 `L0_1` ghost**，不是上一站桥节点。

规则修正为：

- 点击**联想知识点**进入它自身的图谱时：
  - **保留**上一站中通过关联边连到它的**桥节点**（如 `示例知识点`）；这个桥节点**本身就是返回入口**，点击它返回上一站；
  - **删除**其余所有背景 ghost（如上一站的 `L0_1` 容器）；
  - 当前图谱 = 联想知识点 + 关联桥节点；不再显示上一站任何其他背景节点/边；不另造一个额外的“返回入口节点”（Back 按钮/面包屑是 UI 控件，不是图谱节点）。

与 §11 的关系：§11 的“只保留关联边端点”仍然成立；§12 进一步明确——**保留的只有那个桥节点，`L0_1` 这类上一站容器/背景 ghost 必须去掉**。

### 12.2 当前 dev 复现

- KB：`tests/graph/ui/fixtures/demo-kb-l0x`
- 点击 `node-010 联想知识点` 后，VM 节点集为 `node-010` + `node-001 示例知识点`；桥节点保留正确，但画面仍带 `L0_1` 等背景 ghost。
- 人要求：只去掉 `L0_1` 等背景 ghost；`示例知识点` 桥节点保留（返回用）。

### 12.3 待确认

1. 桥节点是否只保留“本次点击关联边”的那一个？若联想知识点在上一站有多条关联入边，是否全部保留？（建议只保留当前进入路径的那一个）
2. leaf 联想图谱的背景 ghost 是否**完全清空**（推荐：是；只留联想知识点 + 桥节点）？
3. 桥节点是否仍画“第二个实例 A”（§10.2），还是直接复用上一站真实节点供返回？（需与 §10.2 统一）

### 12.4 实现（2026-11-15，dev）

- `app.js::enterMultilevelNode()`：
  - 进入由 `extend`/association 边到达的节点子图谱时标记 `isAssociationLeaf`；
  - `backgroundLayers = []`、`backgroundGhost = null`（不再带上一站 `L0_1` ghost）；
  - 从 `extend` 邻居中选当前站 focus 节点作为 `returnViaBridge`（如 `node-001 示例知识点`）。
- `app.js` 的 `nodeClick`：先判 `returnViaBridge`，命中则 `backMultilevelView()` **并打开该桥节点的知识点窗口**（人 2026-11-15 补充：点击桥节点不仅可以返回，还可以显示知识点窗口），然后 return，不再走普通节点预览分支。
- 普通节点仍走原预览/句柄。
- dev CDP 验证（`demo-kb-l0x`）：
  - 进入 `联想知识点` 后 stack=3，`returnViaBridge=node-001`，`backgroundGhost=null`，`backgroundLayers=0`，renderer `_bgLayers=0`；
  - 点击 `node-001` 返回 `L0_1`（stack=2），并打开该桥节点的知识点窗口。
- `tests/graph/ui/test_l0_1_ghost_enter.py` 已更新为新口径（`nodeSubgraphNoBackground` + 桥节点返回），**1 passed**。
- 2026-11-15 追加：
  - 桥节点点击后 **先返回上一站，再打开该桥节点的知识点窗口**（人要求）。
  - 联想 leaf 除了关联桥节点，还支持从当前站 `presentation.links` 带入**直连 KP / 簇节点**，并从直连 KP 再带**一跳**；`presentation.groups` 中对应簇组会进入 VM 以便渲染簇节点。
  - 可视化沙盒：`artifacts/demo-kb/l0x-assoc-live`（fixture 的副本，不污染测试 fixture）：
    - `node-010` 直连 `node-006`、`node-007`、新簇 `demo:L0_1_C2`；
    - 一跳 `node-006 → node-005`、`node-007 → node-005`；
    - 桥节点仍是 `node-001`。
  - dev CDP 结果：leaf VM = `node-010/node-001/node-006/node-007/node-008/node-005`，presentation groups = `[demo:L0_1_C2]`，可见节点含簇 `group:demo:L0_1_C2`。
- 2026-11-15 第二个联想知识点（沙盒）：
  - 新建 `node-011` 第二个联想知识点、`node-012..015` 新建知识点 A–D，以及新簇 `demo:L0_NEW`；`node-011` 走 `extend` 到 `node-012`（新桥节点）。
  - 进入 `node-011` 的 leaf 后：VM = `node-011..015`，全部为新建节点；可见节点 = 新建 A–D + 簇 `L0_NEW`，**没有上一站旧节点**；桥节点 `node-012` 为新建节点，点击返回 + 打开知识点窗口。
  - 根站默认 hop=1 闭包只显示 focus 及其一跳邻居（本次恰好 10 个 KP），与 focus 无跳数关系的新建节点会被标 suppressed；这不是 10 节点预算上限（S8 上限是 200）。demo 验证路径：先点「Expand all」再点 `第二个联想知识点`，或把新联想节点接到当前 focus 的一跳内。
- 2026-11-15 UI 简化：
  - 人：「这个不要了，大道至简」——移除多层次工具栏的维度选择器（Association A / Hierarchy H），只保留「Expand all」。
  - `ensureMultilevelChrome` 不再渲染 `.graph-multilevel-dimension`，`syncMultilevelChrome` 不再同步其值；`SELECT_DIMENSION` 的底层导航能力保留但不再有该 UI 入口。
- 2026-11-15 新联想节点位置修正：
  - 人先要求“单独的关联关系联想节点”，放在 root 并连 `node-001` 被判定“位置不对”；随后在人选中 `node-006 第六个知识点` 时要求“给这个连一个联想节点，关联关系”。
  - 最终：`node-011 新联想知识点` 只通过一条 `extend` 关联边连到 `node-006`，并加入 `demo:L0_1` 组；进入 `L0_1` 子站可见，不再出现在 root。
  - 为了让 demo 组内被 root 预算 suppressed 的新成员可见：`_mlvm_demo_groups` 不再按 root `shown_ids` 过滤 demo 容器成员；`enterMultilevelGroup` 对子站成员强制 `presence=shown`。这是 demo 容器语义，不影响普通 S4 admission 规则。
  - `node-012..015`/`L0_NEW` 的上一版“全新建 leaf”数据已撤回，不保留在沙盒里。
- 2026-11-15 新联想知识点自身子图（沙盒）：
  - 需求：点击 `node-011 新联想知识点` 进入它自己的知识子图；它连接 2 个新知识点 + 1 个新簇节点。
  - 数据：`node-012 联想子图知识点 A`（extend，同时作为返回桥）、`node-013 联想子图知识点 B`（reference）、新簇 `demo:L_ASSOC`。
  - 实现：`enterMultilevelNode` 对 association leaf 只保留 target + bridge + target 直连/一跳节点；旧站其它 extend 邻居不再带入；bridge 优先取 target 的 outgoing extend 邻居，使 leaf 全为新建节点。
  - `enterMultilevelGroup` 保留空容器子组（`container/empty_container`），否则空簇节点在 leaf 中消失。
  - dev CDP：`node-011` leaf VM = `node-011/node-012/node-013`，groups=`demo:L_ASSOC`，可见 = 2 个新 KP + 簇 `L_ASSOC`；bridge=`node-012`。
  - 截图：`artifacts/agent/verify/graph-prototype/new-association-leaf-2kp-cluster.png`。
- 2026-11-15 新联想知识点：本站只显示节点本身：
  - 人：L0_1 这一站只可以显示 `新联想知识点`，不要显示它连的 2 个 KP/簇；那些属于它自己的子图。
  - 数据：`node-012/013` 从 `demo:L0_1` 成员中移出，`demo:L_ASSOC` 不再作为 L0_1 子组；它们只存在于根 payload。
  - 实现：`enterMultilevelNode` 构建 leaf 时合并**根 payload 的全量节点/组/连线**，因此 L0_1 本地 VM 不显示这些深层内容，点进 node-011 后仍能拿到。
  - dev CDP：L0_1 可见 = 旧节点 + `node-011`（无 012/013/L_ASSOC）；leaf = `node-011/node-012/node-013` + `L_ASSOC`。
- 2026-11-15 新联想 leaf 连线修复：
  - 症状：leaf 显示 2 个新 KP + 簇，但看起来没有连线。
  - 原因：`extend|node-011|node-012` 从 root payload 继承 `presence=suppressed`，renderer `_edgeList` 过滤掉。
  - 修复：association leaf 的 `visibleEdges` 强制 `presence=shown`；`presentation.links` 的 reference/structure 线继续绘制。
  - 结果：`node-011→node-012` 橙色 Association (extend)、`→node-013` 灰色 reference、`→L_ASSOC` 灰色 structure。
- 2026-11-15 hover 与桥节点规则：
  - hover 节点：直连 KP/簇节点保持亮，其余节点与标签变暗；悬停节点改空心（深色内填充 + 外环）。
  - `extend`/association 边在任何情况下都不调暗；reference/structure 边仍按 focus/selection 变暗。
  - 上一站桥接节点是设计的一部分，必须保留：association leaf 的 bridge 优先取 incoming extend 邻居（如 `node-006`），不是本节点 outgoing 的新节点。
  - leaf 仍保留本节点 outgoing 直连（`node-012/013` + `L_ASSOC`），所以最终 VM = target + 上一站桥 + 本子图直连内容。
- 2026-11-15 通用规则：关联边连接的节点点击必进自己的子图：
  - 人：只要是 association/extend 边连接的节点，点击就应进入它的子图；哪怕子图什么都没有，只有它自己。必须是代码封装规则，不能靠 demo 的 `subgraph_nodes` 名单。
  - 实现：`multilevelHasAssociationEdge(nodeId, entry)` 扫描当前/根 payload 的 extend 边；`nodeClick` 在 legacy `subgraph_nodes` 之外，对所有 association 连接节点调用 `enterMultilevelNode`。
  - 空子图仍按既有设计保留上一站 bridge：target + bridge；bridge 点击返回 + 打开知识点窗口。
  - dev CDP：leaf 中点击 `node-012` → stack 增加 `联想子图知识点 A`，VM=`node-012/node-011`，bridge=`node-011`；点击 bridge 返回 `新联想知识点`。
- 2026-11-15 空簇也必须可进入：
  - 人：簇节点也是，哪怕里面什么都没有，也得进入；这是封装好的行为，不是按涂改指引打补丁。
  - 实现：`enterMultilevelGroup` 去掉 `nodes.length === 0` 的早退；空簇不造伪节点，而是把簇自身加入 childPresentation.groups（member_ids=[]），并清空上一站背景/幽灵。进入后只渲染簇节点本身。
  - dev CDP：从 `新联想知识点` leaf 点击 `L_ASSOC` → stack 增加 `L_ASSOC`，VM=[]，visible=`group:demo:L_ASSOC`（kind=cluster，label=L_ASSOC）。
- 2026-11-15 返回阶段的早期尝试（已被下方“力作用返回”裁决取代）：
  - 早期曾用 snapshot 恢复坐标 + `viewState` 渲染，验证过 position diff=0；但人明确否决“保存现场再还原”。
  - 保留的有效子规则：已在某簇自己的站内时，再点该簇 → `backMultilevelView()`，不再压入同一个簇。
- 2026-11-15 返回改为“修改显示节点 + 力作用”（最终裁决）：
  - 人：返回上一站不在于把图谱变成不同“站”现场，也不在于保存节点位置再还原；应修改显示的节点，然后交给封装好的图谱节点作用力自己作用，用背景化的有无/强弱让“看起来像”。
  - 实现：返回不再读取 `entry.snapshot` 坐标、不 restoreViewState；取当前背景层节点的实际画布位置 `getBackgroundPositions()` 作为 update 初值，`update(parentVm, {positions, relayout:true})` 移除子站节点/加回父站节点并启动力模拟，`forceFrames` 持续增加直至稳定。
  - 视觉：旧的当前站画布用 `captureFrame`/`fadeOutFrame(180ms)` 作为背景化层退场；新父站节点在下方由力重新分布。
  - dev CDP：L0_2 返回后 50ms `forceFrames=7`，550ms `forceFrames=45`，位置随力变化（不再固定 snapshot 坐标）；fade 180ms 后清空，stack 正确。
- 2026-11-15 簇节点也纳入 hover 亮/暗规则：
  - “节点”定义包含 KP 与簇节点；hover 时只亮直连节点/簇（含 presentation links），其他 KP/簇及标签统一变暗。
  - 簇节点 hover 样式与 KP 一致：空心六边形（深色内填充 + 亮外环）；非直连簇用 muted fill/globalAlpha 变暗。
  - 实现：`_paintGroupCluster` 读取 `_hoverId` / `_hoverNeighbors()`，不再无条件画实心白色六边形。
- 2026-11-15 空心簇点击返回不闪：
  - 原因 1：`groupClick` 先 `selectGroup` 并等 160ms 才进入 `enterMultilevelGroup`，自点击返回时先闪成蓝色选中态。
  - 原因 2：`update(viewState)` 的 `computeLayout` 仍把 focus 放回画布中心，覆盖了 snapshot 中父站节点位置。
  - 修复：`groupClick` 命中当前站 groupId 时同步 `backMultilevelView()`；`update` 在 `_syncScene` 前用 snapshot 坐标覆盖 layout positions。
  - dev CDP：L_ASSOC 自点击 50ms 内返回；leaf 返回前后位置 diff count=0/max=0。
- 2026-11-15 簇节点样式收敛为两种：
  - 常态：白色实心六边形。
  - hover 或 selected：统一的白色实线空心六边形（深色内填充 + 白色实线外环 + 中性外圈），不再有蓝色虚线双环。
  - 徽标在空心态用白底；非直连簇仍按 hover 规则变暗。
- 2026-11-15 站间过渡改为“背景强弱”而不是硬切现场：
  - 人：点击簇展开子图谱、返回上一站，不应真的换成不同“站”现场；应通过背景化的有无/强弱让“看起来像”。
  - 实现：进入簇与返回时先 `renderer.captureFrame()` 捕获旧画布；新目标场景画好后用 `fadeOutFrame(frame,180)` 把旧画布作为渐隐背景层覆盖，180ms 内 alpha 1→0；旧层退场、目标层浮现，不再瞬时切换。
  - 背景层仍表达上一站；返回不再用 snapshot 保位，而是用背景层当前位置 update + 力作用（见“力作用返回”段）。
  - dev CDP：返回后 50ms `_fadeFrame=true`，450ms 已清空；stack 正确；位置 diff 仍为 0。
- 2026-11-15 全类型节点只有三种样式（人裁决）：
  - “节点”= KP + 簇节点；三种样式：① 正常亮（背景化只是在其上叠 opacity/尺寸/力的参数）② 悬停其他节点时，未参与 hover 高亮的节点变暗 ③ 鼠标悬停自身，或点击自身产生导航进入下一站时，该节点为空心。
  - 没有第四种 selected/highlight 填充色；KP 的 selected/target 实心样式已移除。
  - 导航来源通过 `entry.hollowNodeId` → `renderer.setHollowNode()` 带入下一站：联想 leaf 的 target、空簇 station 的簇自身保持空心；返回桥点击后清除。
  - hover 与导航空心的优先级：hovered → 空心；hover 其他时，参与高亮的导航节点仍空心，不参与的变暗。
- 2026-11-15 拖拽簇后返回的实际验证（节点多的层）：
  - 场景：L0_1 站（8 个可见节点）拖动 `L0_1_C2` 到 (219,369) → 点击进入 C2 子站 → 返回。
  - 修复前：返回 C2 从布局环位置 (333,229) 开始，丢了拖动位置。
  - 修复后：进入时记录被点击簇的 `returnSeed`；返回时把它并入背景层位置，`update` 在 `_syncGroups/_syncScene` 后对 group 节点应用该位置，再让力作用。返回 20ms 位于 (219,369)，320ms 力收敛到 (222,372)，forceFrames 3→39。
  - 根站拖动 `L0_1` 同类验证：seed (371,250) → 力后 (369,248)，forceFrames 4→46。
- 2026-11-15 复现并修正“簇节点虚线/悬停消失”：
  - 复现路径：进入 L0_1 站，存在 `ghost:A`；悬停 `node-001` 时观察各 group 节点。
  - 代码检查：虚线六边形来自 `_paintGhost()`（背景入口幽灵，label L0_1），不是 `_paintGroupCluster`；簇节点本身只有实心/空心。
  - 消失原因：`_paintGroupCluster` 对非直连簇使用 `globalAlpha=0.22`，在深色背景上几乎不可见。
  - 修复：ghost 改成白色实线空心（去掉 `setLineDash([4,2])`），并按 hover 直连规则调暗；非直连簇 dim alpha 提到 0.48，ghost dim 用 0.38。
- 2026-11-15 关联导航的空心归属：
  - 人：关联情况的空心样式应该给“上一站”关联他的节点。
  - 实现：`enterMultilevelNode` 的 `hollowNodeId = isAssociationLeaf ? returnViaBridge : targetId`；联想 leaf 中桥节点（如 node-006）空心，target（如 node-011）正常亮。
- 2026-11-15 返回后清除导航空心：
  - 现象：从关联 leaf 点桥返回后，父站节点仍保持空心；原因是 `navHollow` 把 selected/selectedGroup 也算成空心，`backMultilevelView` 返回后又会 select 最高度节点。
  - 修复：空心只来自 hovered 或 `_hollowNodeId`；selected/selectedGroup 不再触发行空；`applyMultilevelView({fromBack:true})` 将 hollowNodeId 清为 null。
  - dev CDP：leaf hollow=node-006 → 点桥返回 L0_1：hollow=None、selected=node-001；悬停 node-001 仍空心。
- 2026-11-15 节点导航能力必须显式声明（修正“反复点击叠层”）：
  - 现象：返回后继续点桥节点/普通 hub，只因它有 extend 边就再次进入子图，栈无限加深；点击“空心”返回要点很多下。
  - 根因：`multilevelHasAssociationEdge()` 把“有 extend 边”误当成“有子图导航能力”，且返回后的 selected 又被误当成空心。
  - 修复：删除该宽泛判据；只有 `presentation.subgraph_nodes` 显式声明入口的节点才导航。extend 边只表达语义关系，不等于可下钻。桥/普通 hub 点击只预览。
  - dev CDP：leaf hollow=node-001 → 点击回 L0_1（hollow 清空）；连续点 node-001 5 次 stack 保持 LL/L0_1；node-006 不导航；node-010 仍进入其声明子图。
- 2026-11-15 背景化节点的连线全部透明：
  - 人：背景化的节点的连线全部改成透明。
  - 实现：`_drawBackgroundEdges` 使用 `alpha=0`（背景快照数据边/presentation 边均不显影）；`_paintGhost` 不再画 ghost→target 的跨层虚线。
  - 背景节点本身仍按背景化样式显示（白色发光 + 深度衰减），只是连线不可见。
  - 回归测试改为 `ghostConnectorTransparent`（count=0 且 edge 数不变），L0_1 UI 回归 1 passed。
- 2026-11-15 导航锚点：被点击节点保位，其他节点自由排布：
  - 人：保持被点击发生导航行为的节点在视图中的位置不变，其他节点自由排布。
  - 实现：`renderer.setNavigationAnchor()` 对单个 RenderNode 执行 `pin()`，同一时间只保留一个导航锚点；`render`/`update` 接 `opts.anchor`，在 `_syncScene` 后钉住锚点，力循环仍自由推动其他节点。
  - 进入节点子图：锚点 = 被点击节点当前位置；进入簇：锚点 = 子图 focus（空簇则簇自身）在点击簇的位置；返回：锚点 = 被点击桥/簇当前位置。
  - dev CDP：点 node-010 进入 leaf：node-010 位移 0.0、fixed=true，其他可见节点位移 2.4–114.8；点 L0_1_C2：子图 focus node-008 精确落在点击簇位置 (62.2455,312.8685)；点桥 node-001 返回前后坐标完全一致。
- 2026-11-15 连线透明的范围收窄：
  - 人：背景化的节点之间的连线改成无色透明。
  - 实现：仅 `_drawBackgroundEdges`（两端都是背景层节点）alpha=0；`ghost:A → 前景 target` 的跨层虚线恢复显示，因为它是背景节点到前景入口、不属于“背景节点之间”。
  - 回归测试恢复 `ghostConnectorDrawn`；背景边仍按 alpha=0 绘制（不可见）。
- 2026-11-15 连线透明的精确规则：
  - 仅当一条边的两端节点 `layer=background` 时，alpha=0（无色透明）。
  - 任一端是前景节点：保留颜色（alpha=0.5），包括 ghost:A → 前景 target 的跨层虚线。
  - 实现：`_drawBackgroundEdges` 解析两端 scene node 并检查 `node.layer`，不再无条件 alpha=0。
- 2026-11-15 关联导航能力恢复（按“已显示的关联边”判定）：
  - 人：点击关联节点必须进入它的子图视图；这是关联关系。
  - 判定：显式 `presentation.subgraph_nodes` **或** 当前图谱已显示的 `extend` 边且节点是**目标端**。源端/桥节点不导航，避免反复叠层。
  - 实现：`multilevelVisibleAssociationTarget(nodeId)` 读取 `renderer._edgeList`，用 `multilevelEdgeEnds()` 解析 `extend|source|target`，仅当 `target === nodeId` 且 `presence === shown` 时返回 true。
  - dev CDP：`新联想知识点` leaf 中点击 `node-012`（不在 subgraph_nodes，但边 `extend|node-011|node-012` 已显示）→ 进入 `联想子图知识点 A`。
- 2026-11-15 导航能力最终收口（含无子图/重复点击）：
  - 人：不用关联边；点击 node-002 后导航目标并不是它的知识子图；无知识子图的关联节点不能导航，更不能反复点进更深层。
  - 定义：**有知识子图** = `presentation.subgraph_nodes` 显式声明；有关联边本身不构成子图。
  - 实现：删除 displayed-extend-target 判据；只有 `subgraph_nodes` 且 `node_id !== curEntry.originNodeId` 才导航；同一节点重复点击只预览，不压栈。
  - 沙箱清理：删除临时边 `extend|node-012|node-002`，重建 graph（12 边）；`node-012/node-013` 补入 sandbox `subgraph_nodes`，保留真实关联子图节点的导航。
  - dev CDP：root 点 node-002 → stack 仍 LL；011 leaf → node-012 → 联想子图知识点 A；在 012 leaf 连点 node-012 三次 stack 不变。
- 2026-11-15 展示 links 的 ref→extend（人）：
  - sandbox `demo-groups.json` 中 5 条展示 link 的 `kind` 由 `reference` 改为 `extend`（node-010→006/007、006→005、007→005、011→013）。
  - 代码机制不再把 presentation link 固定画成灰色虚线；`_drawPresentationLinks` 按 `link.kind` 取类型：structure 蓝实线、reference 蓝虚线、extend 金虚线，与数据边图例一致。
  - 背景边构造仍原样透传 `link.kind`，因此 extend 会进入背景类型/着色链路。
  - L0_1 UI 回归改为读取 `_presentationLinkDraws`，不再匹配旧灰色虚线样式；1 passed。
- 2026-11-15 修正：橙色 extend 保留 + node-002 进入 LL reference 子图：
  - 人确认展示 links 改为 extend 后的橙色线就是想要的；恢复 `demo-groups.json` 的 5 条 extend link 与 `_drawPresentationLinks` 按 kind 着色（已重放被误撤回的提交）。
  - 子图归属按 **reference 连通分量**：`multilevelReferenceComponent()` 只沿 reference 边 BFS，extend 不参与归属。
  - 节点点击：reference 分量 > 1 时调用 `enterMultilevelReferenceComponent()`，显示该分量的节点/边/组；node-002 因此进入 LL 子图，而不是伪 leaf。
  - 返回：进入分量站时创建 ghost A（label=上一站标题，targetId=被点击节点），点击 ghost 返回上一站；`返回上一站` 节点不再丢失。
  - 同 origin / 同 componentKey 的重入被阻止；`hollowNodeId` 给被点击节点。
  - dev CDP：root LL 点 node-002 → stack `LL / 第二个知识点`，ghost:A=true；点击 ghost → 回 LL，ghost 清除。
- 2026-11-15 修正 reference 子图导航与返回桥：
  - 问题：从关联 leaf 点击 node-002/003 不进入 LL；返回桥节点被其所在折叠组吞掉。
  - 修复 1：`multilevelReferenceComponent()` 使用当前 VM + 根 payload 的 reference 边求分量，避免当前站隐藏节点导致分量只剩自己。
  - 修复 2：`enterMultilevelReferenceComponent()` 使用当前+根 payload 构建完整分量节点/边；分量站不折叠 groups，直接显示全部分量 KP。
  - 修复 3：有 outgoing extend 的关联节点仍走 association leaf（保留 extend 子节点）；否则 reference 分量 >1 进入分量站。
  - 修复 4：association leaf 过滤包含 `returnViaBridge` 的 presentation group，保证桥节点可见、可点击返回。
  - dev CDP：root 点 node-002 → LL 分量 node-001..009 + ghost；011 leaf → node-012 leaf 可见 bridge node-011；点击 ghost 回 LL。

## 13. 人的裁决（2026-11-24，关联挂接节点的归属与点击导航）——「知识图谱-agent」交互设计补充

> **来源（逐字，Annotation `ann-mwuc1h4c`，2026-11-24T06:47:34.380Z，`artifacts/demo-kb/l0x-assoc-live/.memoria/dev-annotations.jsonl` 末行）**：
>
> 「这个不是本图谱的知识点，点击应该得到导航去到对应的知识子图，而且我发现你们好像都不清楚自己在干什么，我不是要你给我写知识库的知识图谱，我是希望在我调整知识图谱应该有什么交互，这个过程中，你们来完善“知识图谱-agent"板块的设计，我实在面向交互指导33」
>
> **现场对象**：`node-011`（`新联想知识点`，`station=["LL","L0_1"]`）出现在 `L0_1` 当前层展示中；它由关联/联想边挂接，不是 `L0_1` 知识图谱的成员。
> **性质**：**交互设计裁决**（设计层；本文不改业务代码、不改 KB 数据）。本节优先于 §11/§12 中与下面四条冲突的原型记录；**不修改冻结 S3/S4/S5/S6/S7 正文**，实现前按 §13.4 走对应修订/增补。

### 13.1 术语与成员判定（先定义再裁决）

- **本图谱成员（member）**：当前 `GraphView`/当前站显示范围内、由 contain/hierarchy/reference 等**结构/层级/引用关系**构成的知识节点（及簇归属内的节点）。成员参与节点计数、簇归属、focus/邻居判定、引用与统计。
- **关联挂接一跳节点（association one-hop）**：通过 `extend`/association（联系型/联想）边挂接到当前站焦点、为**展示与导航入口**而出现的节点。它可以在当前层画布上被显示，但**不是当前 GraphView 的成员**；表现为 `edge_class=association` + 展示角色 `one_hop`（或等价 presentation 标记），不进入成员集合、簇成员集合与"本图谱"统计。
- **判定原则**：**展示 ≠ 成员**；成员身份由"当前 GraphView/簇归属 + 边类别"决定，不由"节点是否出现在画布上"决定，也不由节点 id 猜测。

### 13.2 四条裁决（R13-1..R13-4，规范性）

**R13-1（归属）**：关联挂接一跳节点即使出现在当前层展示里，也**不是本图谱成员**。
- 不得计入"本图谱成员/簇成员/覆盖统计/引用统计"；hollow/背景/bridge 语义也不得把它当成员。
- 它必须与成员在数据/呈现上可区分（例如 `membership=false`、`display_role=one_hop`/`association`、边类别 `extend`）；仅"出现在画布"不构成成员身份。

**R13-2（点击→所在知识子图）**：点击这类关联挂接节点，应**导航到它所在的知识子图**（进入该节点自己的知识子图站），而不是停留在当前图谱、不是打开当前图谱的簇、也不按"普通成员 KP"处理。
- 导航目标 = 该节点**所属知识子图**（按 R13-4 由边/维度判定）；进入后按 §11/§12 的桥/返回语义保留返回入口；
- 若该节点**没有可判定的知识子图**：显示不可导航/禁用态并给出原因（"无知识子图"），**不得伪造空 leaf、不得硬压栈、不得借它再下钻**；
- 该点击属于**导航动作**（进入子图站），不是编辑器跳转；与 S5-3 的"纯成员 KP→编辑器"是两条不同路径（见 §13.4）。

**R13-3（本站纯成员不自下钻）**：点击**当前站纯成员**（member）时，不应"借自己再下钻"。
- 纯成员点击沿用既有语义：KP 按既有预览/编辑器跳转处理；簇按既有 drill 处理；**不得因为该成员有边、或有邻接关联节点，就把成员自身当作子图入口再压一层**；
- 同一节点重复点击不得反复压栈（既有去重/ `originNodeId` 规则继续适用）；
- "成员"与"关联挂接节点"同时出现时，以该节点在**当前层的展示角色**为第一判据（R13-1），再按 R13-4 定目的地；不得用"有 extend 边"替代成员/非成员判定。

**R13-4（多归属目的地由边/维度判定，不按节点猜）**：一个节点可能属于多个知识子图/层次/维度（vision U-21）；点击时的目的地必须由**进入/挂接的边类别 + 当前活跃维度（必要时含 view_family）**判定，**不得按节点 id、度数、默认子图等"猜"一个目的地**。
- 目的地候选 = 该节点自身记录/可判定的 `memberships[]`（子图/层次/维度归属）；
- 用**本次挂接/点击路径的边类别**（association vs hierarchy/reference/structure）与**当前 dimension**过滤候选；例如 association 挂接 → 进入该节点自己的知识子图；层级/结构路径 → 进入对应父级/连通分量；
- 过滤后唯一 → 导航；多个仍不唯一 → 显式让用户选（或保持不导航并展示候选），**不静默挑一个**；零个 → 按 R13-2 的"无知识子图"禁用态处理；
- 禁止用"节点 id 在哪个子图出现过"当唯一真相源；`memberships[]` 若缺失，应先补数据/标记，不得退化为按节点猜。

### 13.3 判定顺序（实现应遵循的确定性流程）

```text
1) 取当前站节点的展示角色：member / association one-hop（由 GraphView/簇归属 + 边类别判定；非按 id）
2) member  → 走 S5-3 既有成员点击语义（R13-3），不 push 自身子图
3) one_hop → 取该节点 memberships[]，用本次边类别 + 当前 dimension（+ view_family）过滤（R13-4）
4) 唯一目的地 → push 该知识子图站（R13-2）；多个 → 显式选择；零个 → 禁用+原因
5) 任何情况：不接受"把当前站再压一次"、不接受按 id 猜目的地、不接受空 leaf
```

与 §11/§12 的关系：
- §11「联系型知识点只保留关联边端点 + 桥、丢弃上一站背景」仍成立；
- §12「联想 leaf 只保留 target + bridge，去掉 L0_1 ghost」仍成立；
- 本节新增的是**当前层里 association 一跳节点的成员判定与点击目的地**：它在当前层可显示，但不是成员；点击进入的是它**自己的**子图（R13-2），不是"当前站再 drill 自己"（R13-3 的反例）。

### 13.4 对既有设计/实现的修订需求（本次只记录，不改代码）

| 层 | 现状/冲突 | 需要的修订（待排期） |
|---|---|---|
| S5 点击语义 | `S5-nav-v1.md#S5-3` 只有 `kp→编辑器` / `cluster→drill`；没有 association 一跳节点的导航路径 | 增加点击分支/事件（如 `CLICK_ASSOC_NODE → ASSOC_NAV`），事务化 push 子图站；保持纯成员 KP→编辑器不变；属 S5 修订/增补，不静默改冻结稿 |
| S4/S3 呈现 | VM 白名单现仅 `role:"member"`；association 一跳节点是 Admission/Presentation 的展示角色 | 在 Admission/Presentation 明确 `one_hop/association` 标记与 `membership=false`（或等价字段）；不得把 association 节点伪装成 member；涉及字段需 S3/S6 增补 |
| Agent（S7/S9） | `ViewResponse`/候选可能把展示节点当成员交给 agent | agent 面必须能看到 `membership=false`/`association`/子图引用，避免把关联节点当本图谱成员引用或计数（S7-2/S7-10 的字段扩展） |
| UI | 当前 dev 用 `subgraph_nodes`/reference 分量等混合判据（§12.4 末） | 以 R13-1..R13-4 统一：成员点击 vs association 点击分开；无子图禁用；多归属选择；不得用 `extend` 边本身代替"成员/子图"判定 |
| 数据 | `memberships[]` 不一定完整 | 先补 `memberships[]`/`subgraph_ref` 数据（S10 范畴），再实现 R13-4；缺数据时禁用而非猜 |

### 13.5 设计验收（实现后应可机检）

1. `node-011` 在 `L0_1` 层显示时：`membership=false`（或等价），不进入簇成员/成员计数/本图谱统计；出现在成员统计即 FAIL；
2. 点击 `node-011`：push 它自己的知识子图站；不得在当前站原地 drill；无子图时显示禁用原因，不压栈、不造空 leaf；
3. 点击当前站纯成员（例如 `node-002`/簇）：走既有成员点击语义，**stack 不变**（除非既有 cluster drill 规则）；
4. 多归属 fixture：同一节点经 association 与 hierarchy/reference 两条不同路径/维度到达，目的地按边类别+dimension 唯一确定；构造"仍不唯一"时出现显式选择，不得静默挑一个；
5. 重复点击同一节点不叠层；返回入口（bridge/ghost/Back）按 §11/§12 仍可逐层返回；
6. 任何情况下不得按节点 id/度数"猜"目的地（代码审查 + 负例 fixture 各一条）。

### 13.6 未决/待确认

1. association 一跳节点在"无知识子图"时，禁用态的具体视觉/文案（需 UI 设计）；是否允许"仅预览"仍待裁决。
2. `memberships[]` 的权威来源（sidecar/索引/呈现派生）与完整性门禁归 S10/S9；本节的判定顺序在数据缺失时只能禁用。
3. §11.3 的"多条关联入边保留全部端点还是仅本次路径"仍开放；R13-4 只解决目的地判定，不替该问题裁决。
4. S5 修订编号/事件名（`ASSOC_NAV` 等）与 S3/S6 字段增补需 SE 定稿后再实现。

### 13.7 变更控制

- 本节是**人裁决的设计记录**，append-only；后续人批注优先于本节；
- 实现落地时应在 S5/S3/S6/S7 各自修订/增补中引用本节条款 ID（R13-1..R13-4），不得只在代码里"顺手改"。

