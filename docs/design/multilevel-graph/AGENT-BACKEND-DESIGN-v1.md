# 多层次图谱 · Agent 后端设计 v1（草案）

> **状态：DRAFT v1 / P0 未清 / 未验收（2026-11-25，锚定 HEAD `d763a3de`；C-08 工作区 rev58 改动未提交、未验收）**；0.5 HOLD；**仅设计草案**，未改产品代码/KB/docs 正文，未提交。
> **总体验收状态：未通过（P0 未清）。** 本设计不是实现许可，也不是当前 HEAD 的验收结论；旧 PASS/截图/单测为历史证据，不得当当前验收。
> **证据时间线**：`assoc-nav-live.json` 25 PASS 为 **2026-11-24 19:22**（早于 rev57）；`rev57-names-scope.json` 于 **2026-11-25 15:48** 为 `verdict=ERROR`（等待 `scene-nodes` 超时）；旧 PASS 不作当前 PASS。
> **目标读者**：图谱后端/契约实现者、S3–S10 owner、agent 工具实现者、Lead 评审。
> **性质**：给前端体验标准（`FRONTEND-EXPERIENCE-STANDARD.md`）提供后端实体/契约/接口草案；**不修改冻结 S0/S1/S2/S10**。与冻结稿冲突处集中在 §11，逐项标“增补 / 修订 / 重开 / 禁止绕过”。
> **关联**：
> - `multilevel-graph-vision.md`（U-1..U-35，`919696ee…`，不可改写）
> - `BACKGROUND-STACK.md` §13（R13-1..R13-4，`904ddf78…`）
> - `S0-terms-v1.md`（`241b1e1e…`）、`S1-dimensions-v1.md`（`6676c71d…`）、`S2-clustering-v1.md`（`92bb0041…`）
> - `S3-visual-v1.md` + ADDENDUM-1/3、`S4-render-v1.md`、`S5-nav-v1.md`、`S6-contract-v1.md`、`S7-agent-v1.md`、`S10-kp-v1.md`（`a5db0f1c…`）
> - `artifacts/agent/graph-agent-dev-rules-v1.md`（RULE-*，`14202fa5…`）
> - `artifacts/agent/graph-patch-audit.md`（44 项，`935eee6a…`）
> - `artifacts/agent/verify/graph/assoc-nav-live.json`（`af6641c8…`，2026-11-24 旧 PASS）、`l0-1-ghost-realapp.json`（`e14a3aed…`）
> - `artifacts/agent/verify/graph/rev57-names-scope.json`（`954498a8…`，`verdict=ERROR`，2026-11-25 15:48）
> - `artifacts/agent/graph-agent-meeting-verifier.md`（gm-seminar-verifier 复核，`5793e3a` 报告）
> - `artifacts/agent/graph-agent-intent-log.md` 记录 18（`1080-1130` 行，node-013 真机证据）
> **基线文件 sha**：`app.js` HEAD `7258ce28…`；工作区 rev58 `60d0d71f…`（未提交，C-08 修复）；`renderer-adapter.js` `5d5277fd…`；`ui.py` RPC `get_multilevel_graph_vm`（`src/memoria/presentation/api/ui.py:3584-3617`）。

---

## 0. 一句话口径

后端只做三件事：**从只读事实派生视图**（DataSource → GraphView/run → S4 → VM/Presentation）、**给前端/agent 一个带作用域与权威标记的只读契约**、**把写留给 S10 `propose_write` + 产品 curation writer**。前端体验标准中的每条规则，后端都必须能给出对应的字段/来源/拒绝理由；给不出就显式 `unknown/blocked`，不得让前端用 presentation/id/名称猜。

三条硬边界：
1. **事实只来自 `.md` + `.memoria/sidecars/**` + `manifest.yaml`（只读）**（S6-1）；presentation/demo 不是事实；
2. **S3–S7 是冻结契约**：本设计只做**加字段的增补**或**显式重开**，不静默改语义；
3. **agent 永远只读**；KB 写入**设计目标**是 S10 `propose_write` + 人工确认 + 产品 writer，但**写路径当前 HOLD**（旧 human decision `dec-20261102-5f71d1da` 未正式 superseded；见 §8/§11-C12）。在人工裁决前，agent/产品 writer 都不执行 KB 写。

---

## 1. 实体与身份（Entities & Identity）

| 实体 | 身份/字段 | 来源/权威 | 备注 |
|---|---|---|---|
| `KB` | `kb_id` | 用户打开的知识库 | 不含路径展示到 agent |
| `Edition` | `edition_sha`（manifest/文件哈希派生） | `.memoria/manifest.yaml` + 文件事实 | 写后变化 ⇒ S9 失效/S2 新 run（S10-8）；前端/agent 必须回带；stale 必须可见 |
| `ViewFamily` | `{family_id, basis, dimension_id, level_chain}` | S0-3 R-2；S1 | partition 作用域 `(level, view_family)` |
| `Level` | `level_id`/`level_label` | S0-2/S6-2；GraphView 派生 | `L0…LL`；不是持久事实 |
| `Dimension` | `dimension_id ∈ {H,A}` | S1；registry | 同视图只激活一个（D-5）；H 无 hop；A `E_relation(D)` |
| `Frame` | `S4_FRAME_SPEC` + `frame_id/edition_sha` | S4/S5 | `frame_id` 由 S5 派生；不进 VM；不持久化深栈（S5-12） |
| `Station` | `station_id`（派生）、`depth`、`root`、`parent_station_id`、`frame_id` | 导航栈（S5）派生 | **只存在于 Presentation/Nav**；不写事实源；`station_id` 可复算 |
| `KP` | `kp_id`（全局唯一） | sidecar/DataSource | 名称 `name`/`label` 权威；id 只作身份，不作显示 |
| `Cluster` | `{run_id, cluster_local_seq}` + `cluster_key` | S2 run | run-scoped；`cluster_key=sha256(members+algo/version/params)`；不是持久成员 |
| `Edge` | canonical `type|source|target`（含 targets 多值规范化） | DataSource | 三类型+contain_kind；见 §2 |
| `MembershipRef` | `{source_kind, level_id, view_family_id, dimension_id?, contain_edge_id?, run_id?, cluster_key?}` | 派生（见 §4） | **不是** sidecar 字段；可复算；无权威源时 `unknown` |
| `DisplayRole` | `member`/`one_hop`/`bridge_return` | Presentation 派生（见 §5/§6） | **不是 VM `role`**（S3 只有 member） |
| `ReturnSource` | `{kind: bridge|ghost|ancestor, node_id?, from_station_id, reason_code}` | Station entry 派生（见 §6） | bridge/ghost 互斥；不按 back/forward 改写 |
| `HoverState` | `{node_id?, edge_id?}` | 前端瞬时状态 | **不进 VM/API/审计/持久化** |
| `AuditEvent` | `audit_id`、tool/edition/counts | `.memoria/agent/audit/graph/` append-only | S6-8/S7-12；不存正文/PII |

### 1.1 站点身份与作用域

```text
StationRef {
  station_id: sha256(canonical(parent_station_id, frame_id, entry_kind, entry_edge_or_cluster_id)),
  depth: int,                       # root=0
  root: bool,
  frame_id: str,
  parent_station_id: str|null,
  entry: {kind: "root"|"cluster"|"association"|"reference"|"ancestor",
          edge_id?: str, cluster_id?: str},
  dimension_id: "H"|"A",
  view_family_id: str
}
StationScope {
  nodes: VMNode[] (presence=shown only for display),
  edges: VMEdge[] (presence=shown only for display),
  groups: PresentationGroup[] (presentation-only),
  links: PresentationLink[] (presentation-only; layout hints),
  dimension_id, view_family_id,
  memberships: MembershipRef[] (only for visible nodes)
}
```

- **站点的唯一视图 = StationScope + frame**；当前站的身份/角色/目的地只读 StationScope；root 只作为构建目标站的输入（FE-S/FE-E）。
- `station_id` **不是**持久事实；S5 只持久化 `mode/dimension/level0 frame`（S5-12）；不把深栈/returnSource 写盘。
- root 站 (LL) 也是 StationScope（depth=0）；root 的边集只有在“当前站就是 root”时才是当前站边集，不能作为任意站的全局池。

---

## 2. 边类型与 semantic 标签

### 2.1 三类型（冻结）

`type ∈ {contain, reference, extend}`（S0-3 R-1；`edge_types.py`；`edge.json` enum）；`contain` 是 **derive-only**（`DERIVE_ONLY_EDGE_TYPES`，由 KP range/标题层级派生），不能手写；`reference/extend` 可由 sidecar `links[]`/`edges[]` 表达。

- `contain.contain_kind ∈ {structural, semantic}`（缺省 structural）；系统派生固定 structural；semantic 仅作者/curation overlay。
- **`type=semantic` 永久禁止**：`type` 只有 `contain/reference/extend` 三值（S0-3；`edge.json` enum）；新增独立语义类型必须重开 S0/S1/S6/S10，不属本设计。
- `E_sem` 的 **S10-4 文本**写 `(reference|extend ∧ label=semantic)`；但当前 `edge.json` `additionalProperties:false` 且**没有 `label` 字段**：这是 **待裁决/待增补的契约缺口（C7）**，**不是已合规、不是可写**。在 S6/S10 增补或修订裁决前，**不得写 `label`**；若最终保留 label，必须由 S6/S10 增补定义 schema；若最终删除 S10-4 子句，则只保留 `contain_kind=semantic` overlay。
- **A 维度使用 `E_relation(D)` 全部关系**（contain structural/semantic、reference、extend），semantic/structural 只是标签（S0-RULINGS P0-1；S1-5）；不得把 A 改成 `E_sem` 过滤。
- `semantic` **不是 type、不是 dimension**；`contain_kind=semantic` 只能叠加在已有派生 contain 上（带 `assertion_source/curated_by/at`），不能凭空造边。

### 2.2 边方向/多目标

- 规范方向 `source_id → targets[]`；`direction=both` 物化为两条有向边（共享证据），不是第三种语义。
- edge identity = `type|source|target`（dedupe canonical id）；多 target 在 sidecar link 中可一条记录，DataSource 展开为独立边。
- `presence ∈ {shown,suppressed,unknown}` + `rule_id` 由 S4 唯一裁剪；后端不得自造 presence。

### 2.3 边对 agent/前端的可见约束

- 前端只画 `presence=shown`；suppressed/unknown 不画幽灵边（S3-5）。
- agent 的 `ViewResponse.edges[]` 只含 shown；suppressed/unknown 只给 `suppressed_count/unknown_count/suppressed_summary/rule_histogram`；逐条解释由 `graph_explain_edge`（S7-2）。
- `data_edge_ids` 仅在 VM 派生/聚合边出现，供审计/`expand_data_edges`；Renderer 禁读（S3-12/R-S3-9）；agent 也只在明确 `expand`/审计语义下使用，不作为事实/计数替代。

---

## 3. VM / Agent 可见 Contract（现状 + 增补草案）

### 3.1 冻结现状（不得静默改）

**VM（S3-12/S6-5）**：
```text
VM { view_model_id, level_id, level_label, dimension_id, view_family_id, nodes[], edges[] }
VM_NODE { id, kind:"kp"|"cluster", label, role:"member", member_count?, aggregate_count?,
          representative?, root_exempt?, range_ok?, layout_*, presence?, rule_id? }
VM_EDGE { id, type, state, presence?, rule_id?, data_edge_ids? }
```
- `role` 只有 `"member"`（R-S6-3/S3-2）；**没有** `display_role/membership` 字段。
- `presence/rule_id` 由 `S3-ADDENDUM-1` 加；`data_edge_ids` 只审计/expand；Renderer 禁读。
- 预算 `max_nodes=200/max_edges=400`（S3-10/S4-2/S8），超限由 S4 suppressed + rule_id，不静默截。

**RPC（`get_multilevel_graph_vm`，B4.1）现状**：
```json
{ "status":"ok",
  "vm": {...S3 白名单...},
  "presentation": {"degrees": {...}, "files": {...}, "names": {...}},
  "edition_sha": "...", "frame_id": "...",
  "rule_histogram": {...}, "suppressed_summary": {...} }
```
- 请求键：`level/view_family/dimension_id/focus/hop/new_hop/mode/budget`（`MULTILEVEL_PARAM_KEYS`）；多余键拒绝；
- 失败：`{status:"error", error:{code:"GRAPH_*", legacy_code, severity, i18n_key, message, audit_id, detail}}`；
- 只读、每次现算、不落盘；`presentation` 来自同一只读 DataSource，不塞进 VM（S3-12）。

**S7 ViewResponse 现状**（S7-2）：
```text
ViewResponse { kb_id, view_model_id, frame_id?, level_id, view_family_id, dimension_id,
               data_state, edition_sha, nodes[], edges[], clusters[],
               suppressed_count, unknown_count, suppressed_summary{rule_id:count},
               rule_histogram, truncated, audit_id }
```
- `edges[]` only shown；`clusters[]` = `{cluster_id,run_id,cluster_key,label,member_count,coverage}`；无 `display_role/membership/station_scope`（见 §11-C2/C15）。

### 3.2 建议的**加字段增补**（设计草案，未冻结）

原则：**VM 不动**；把“站/角色/返回/成员来源”放进 `PresentationEnvelope`；agent 的 `ViewResponse` 只做**加法**并保留旧字段。

```text
PresentationEnvelope (additive; RPC response "presentation" 扩展) {
  degrees, files, names,                     // 现有
  station: StationRef,                       // §1.1
  roles: { [node_id]: "member"|"one_hop"|"bridge_return" },
  return_source: ReturnSource|null,
  memberships: { [node_id]: MembershipStatus[] },   // §4
  subgraph_ref?: { [node_id]: SubgraphRef },        // §4.4 权威入口；demo subgraph_nodes 不可替代
  structure_hints?: StructureHint[],         // §9/FE-H；仅显式、可审计
  names_authority?: { [node_id]: "kp.name"|"kp.label"|"explicit_unknown" }
}

ViewResponse additive fields (S7):
  station_scope: StationRef,
  nodes[]: { ...S7 node..., display_role, membership: MembershipStatus,
             subgraph_ref?: SubgraphRef, name_authority },
  edges[]: { ...S7 edge..., data_edge_ids? }  // 仅审计/expand；不默认返回
```

**约束**：
- `roles` / `return_source` / `memberships` / `subgraph_ref` **不是 VM 字段**；不得让 Renderer 把 Presentation 当数据事实（S3-12）。
- `display_role` 与 VM `role` 分离：VM `role` 仍为 `"member"`；`display_role` 是 Presentation 派生，用于 UI/agent 解释；若产品要求进 VM，**必须按 §11-C1 增补/重开**。
- `membership` 与 `subgraph_ref` 必须带 `status/authority/degraded_reason`（§4）；无权威 = `unknown`，不得用 presentation 填充。
- `presentation.subgraph_nodes` 不是 `subgraph_ref`：它只能作为 demo 视觉提示（`presentation_only`），**绝不能**直接驱动导航（C-08/FE-N-9）。
- `ViewResponse.edges[]` 的 `data_edge_ids` 默认**不返回**给 agent（避免把审计字段当事实）；只在 `graph_expand_cluster`/审计响应中可出现并标 `purpose: audit`。
- `clusters[]` 保持 S7 定义（cluster membership），与 station membership 区分；见 §4。

---

## 4. 站点作用域与 Membership 权威

### 4.1 四种“归属”必须区分

| 概念 | 含义 | 权威来源 | 可否持久化/写入 |
|---|---|---|---|
| **Station membership** | 当前 station 的知识图谱成员（FE-S-2） | `contain(structural)` 派生（H 层级/父 range）或明确的 view-family partition | 只能派生；**不写 sidecar**（D-3） |
| **Cluster membership** | S2 run 的簇成员（run-scoped） | `ClusterRun.memberships`（S2） | 派生；run/ key 引用，不写 sidecar |
| **Association one-hop** | 当前站展示的挂接节点（非成员） | in-scope `extend` target + dimension/admission；`membership=false` | 派生，不是持久成员 |
| **Presentation group** | demo 视觉容器 | `demo-groups.json` / `presentation.groups` | **只读视觉；绝不作为以上三者** |

### 4.2 MembershipStatus（草案）

```text
MembershipStatus {
  status: "authoritative"|"partial"|"unknown"|"unavailable",
  authority: "contain_structural"|"cluster_run"|"none",
  refs: MembershipRef[],        # contain_edge_id 或 run_id+cluster_key
  degraded_reason?: string     # "no_parent_range"|"no_semantic_edges"|"presentation_not_authoritative"...
}
```

**规则**：
1. **authoritative** 只允许 `contain_structural`（H 层级派生，S0-7/S1-4）或**经契约定义的** membership 源（当前不存在，需 §11-C4 重开）。
2. `cluster_run` 只回答“属于哪个 S2 簇”，**不回答**“属于 LL/L0_x 站”；不能拿 cluster 冒充 station membership（§11-C6）。
3. 无父 range / 无 semantic / 无权威源 ⇒ `unknown/unavailable`；前端显示“归属未确定”，**禁止**用 demo-groups/presentation 填充。
4. 不允许写 sidecar membership/新段（S0-7/D-3）；`membership` 只在派生层/响应层，可删可重建。
5. **当前 demo**：`node-002` 在 LL 的归属没有可派生的父 range（13 KP 全单行、L0_4 是空 presentation 容器、S10-2 嵌套 KP future）；因此 `membership.status=unknown`，`extend` 只是关联关系。**这是 §11-C4 的重开/后续项，不是后端可自行补的字段。**

### 4.3 MembershipRef 与真实来源

```text
MembershipRef =
  { source_kind:"contain", level_id, view_family_id, contain_edge_id, parent_kp_id }
| { source_kind:"cluster_run", level_id, view_family_id, run_id, cluster_key }
```

- 稳定身份用 `contain_edge_id` / `run_id+cluster_key`；不得用 label/name 作 key。
- 同一节点多归属合法（S0-7/U-21）；输出**全部** refs + status；前端按 R13-4 显式选择/禁用，不默认挑一个。

### 4.4 Subgraph 入口权威（会议冲突 C-08；FE-N-9）

```text
SubgraphRef {
  source_kind: "extend" | "membership" | "contain",
  subgraph_id: str,                 # 稳定身份（由源派生）
  level_id, view_family_id, dimension_id,
  edge_id?: str,                    # source_kind=extend/contain 时的权威边
  membership_ref?: MembershipRef,   # source_kind=membership
  authority: "backend",             # 只能是后端权威；presentation 不能构造
  edition_sha, reason_code
}
```

**四条硬规则（适用于所有节点，不是 node-013 特例）**：

1. **`presentation.subgraph_nodes` 绝不能作为子图入口权威。** 它是 demo 视觉提示（`presentation_only`），不得进入 `resolveDestination`、不得生成 `subgraph_ref`、不得决定 `association_leaf/ll_subgraph`。
2. **导航只接受两类入口**：① 当前站 `scope.edges` 中 `presence=shown` 的 **`extend` target**；或 ② 后端权威 `SubgraphRef`（`source_kind=extend/membership/contain`，带 edition/来源）。其余（含 `reference`、presentation、root 曾出现、度数、id）一律不得作为入口。
3. **`reference` 边不产生导航。** reference 只表达引用，可 `preview_only`（小窗/编辑器预览）；即使 reference 连通分量 >1，也不得把“分量”直接升级为导航（当前 `reference_component` 行为属 S5 修订项，不得借 demo 标记绕过）。
4. **无权威入口 ⇒ `blocked`/`preview_only`，不造 leaf。** 不得用 `subgraph_nodes`/demo-groups/root/度数/id 伪造；不得造空 association leaf、不得硬压栈；`reason_code=no_authoritative_subgraph_entry` 必须可见。

**证据（C-08 真机反例 = intent-log 记录 18）**：`node-013`「联想子图知识点 B」只有 `reference|node-011|node-013` 数据边（annotation `ann-mwueqqkx`：边无类型/无箭头、点击却产生导航），但 `demo-groups.json` 的 presentation link 写 `kind=extend`、`subgraph_nodes` 含 `node-013`；旧实现把 `presentation.subgraph_nodes` 当 `explicit_subgraph`，点击被误判 association leaf。**记录 18（`artifacts/agent/graph-agent-intent-log.md:1080-1130`）是用户真机报告 + sidecar/demo 逐行对照，明确为 C-08 真机复现证据、P0；不是 node-013 特例。**

**当前工作区修复（未验收）**：rev58 工作区 `app.js`（sha `60d0d71f…`，未提交）的 `multilevelResolveDestination` 已删除 `explicit_subgraph`，`presentation.subgraph_nodes` 注释明确“只视觉、不导航”。这是**未提交的工作区修复**，不等于当前 HEAD 验收；旧 `assoc-nav-live` 25 PASS（2026-11-24）早于 `rev57-names-scope.json` ERROR（2026-11-25），不能当当前 PASS。

**与冻结契约的关系**：
- 当前 **不存在** 冻结的 `SubgraphRef`/`subgraph_ref` 字段；S7 `ViewResponse` 也没有。**新增该字段属 S6/S7 增补**（加字段+决策）；若要把 membership/contain 升级为“子图入口”语义，还需 §11-C4（S10/S0-7）重开。
- 在字段落地前，生产行为只能是：in-scope extend target 可导航；其余 `preview_only/blocked`。**不得**用 demo `subgraph_nodes` 顶替。

---

## 5. Destination Resolver 接口（草案）

### 5.1 纯函数契约

```text
resolveDestination(input: DestinationInput) -> DestinationResult   # 确定性；无 IO；无全局状态

DestinationInput {
  station: StationRef,
  node: { id, kind:"kp"|"cluster" },
  incoming_edge?: { id, type:"contain"|"reference"|"extend", source_id, target_id,
                    presence:"shown", semantic_marker?: bool, dimension_id?: str },
  memberships: MembershipStatus[],
  subgraph_ref?: SubgraphRef,        // §4.4；后端权威入口；无则不导航
  dimension_id: "H"|"A",
  history: StationRef[],           # 用于 reuse_ancestor / cycle guard
  budget: { max_depth, max_stack }
}

DestinationResult {
  kind: "blocked" | "preview_only" | "cluster_drill" | "association_leaf"
      | "reference_component" | "ll_subgraph" | "multi_membership",
  target?: { focus_id, station_kind, frame_spec_hint?: object, reuse_station_id?: str },
  display_role: "member"|"one_hop"|"bridge_return",
  reason_code: str,                 # 枚举、可审计
  evidence: { edge_id?, membership_refs?, subgraph_ref?, rule_id? },
  requires_membership: bool,
  requires_subgraph_ref: bool,      # true 表示缺少权威入口，只能预览/禁用
  requires_s5: bool                 # true 表示当前 S5 冻结稿无此路径
}
```

**输入约束**：
- `incoming_edge` 必须属于 `station.scope.edges` 且 `presence=shown`；root 深层的边不得传入；
- `memberships` 必须来自 §4 的 `MembershipStatus`；不得从 presentation/group 生成；
- `subgraph_ref` 必须来自 §4.4 的后端权威；**`presentation.subgraph_nodes` 绝不能作为 `subgraph_ref`/explicit_subgraph 输入**；
- `history` 只用于 reuse/guard，不参与语义；
- 不含任何 name/display-label/degree/demo id。

**决策顺序（与 R13-1..R13-4 对齐）**：
1. `blocked` if no node / illegal input / no station scope；
2. `cluster_drill` if `kind=cluster`（drill 簇，不改 member）；
3. `bridge_return` 由 §6 return source 决定，不在此重复（host 先处理 bridge）；
4. `member`（当前站成员，`display_role=member`）⇒ `preview_only`（成员不自下钻，R13-3）；
5. `one_hop`（当前站 in-scope extend target 且 `membership=false`）⇒ 若 `subgraph_ref` 权威且唯一 ⇒ `association_leaf`/`ll_subgraph`；否则 `preview_only`/`blocked`（`requires_subgraph_ref=true`）；
6. 多归属 ⇒ `multi_membership`（显式选择），不猜；
7. **`reference` 边本身不产生导航**；若只有 reference，返回 `preview_only`（`reason_code=reference_not_navigation`）。`reference_component` 只能由权威 `subgraph_ref.source_kind=contain/membership` 或 S5 修订后的显式规则产生；当前 raw reference 分量行为属待修订，不得默认导航；
8. 任何无法解释 ⇒ `blocked` + reason；
9. `reuse_station_id` 由 history 判祖先，host 只做栈操作，不重复 push。

**禁止**：按 id/name/degree/默认子图/root 出现猜；用 presentation group/subgraph_nodes 作成员/入口；用 root 全局边；`forceBridgeReturn` 式父 entry 布尔拼装；用 raw reference 直接导航。

### 5.2 与冻结 S5 的关系

- 当前 S5-3 只有 `kp→编辑器`/`cluster→drill`；没有 association one-hop → 子图、`ll_subgraph`、`reuse_ancestor` 的点击路径。本接口的 `association_leaf/ll_subgraph` **需要 S5 修订/增补**（§11-C3），不是后端可静默实现的语义。
- `DestinationResult.requires_s5=true` 时必须显式进入 S5 修订队列；当前原型中的 `ll_subgraph/root_native` 是**演示实现**，不能当作冻结契约。

### 5.3 现有实现映射（当前→目标）

| 当前（HEAD） | 目标契约 |
|---|---|
| `multilevelResolveDestination(node,incomingEdge,dimension,memberships)` | `resolveDestination(DestinationInput)`，输入全部显式 |
| `explicit_subgraph/root_native/is_root_station` 即时布尔 | 来自 `station.scope/return_source/membership`，不以布尔塞入；**无 `subgraph_ref` 时不得导航** |
| `multilevelStationEdgePool` | 继续；root 仅 build target |
| `memberships` 来自 presentation groups | 替换为 `MembershipStatus[]`（§4）；无权威 ⇒ unknown |
| `subgraph_nodes` 来自 presentation | **旧实现已删除该输入（rev58 工作区未提交）**；目标只用 §4.4 的 `subgraph_ref`（无则 preview/blocked）；不得回归 |
| `reference` 分量直接导航 | 改为 `preview_only`，仅权威规则可升级（§5.1 第 7 条；C-08） |
| `ll_subgraph`/`reuse_ancestor` 演示 | 等 S5 修订；标注 `requires_s5` |

---

## 6. Return Source（返回入口）

### 6.1 模型

```text
ReturnSource {
  kind: "bridge" | "ghost" | "ancestor",
  node_id?: str,              # bridge/ghost 的目标节点
  from_station_id: str,       # 上一站
  reason_code: "association_edge"|"container_drill"|"root_reuse"|"reference_component",
  evidence: {edge_id?, cluster_id?}
}
```

- 每站**至多一个** ReturnSource；bridge/ghost 互斥；`ancestor` 只用于 reuse_ancestor。
- `display_role=bridge_return` 仅当 `node.id == return_source.node_id`；`one_hop` 由 current-station extend target 决定；其余 member。
- 派生时机：**station entry 构造时一次**；`apply/update/back/forward` 只读。
- `bridge`：进入 association leaf 时，parent station 中通过关联边连到 target 的节点；该节点既返回又打开小窗（§12）。
- `ghost`：容器 drill/参考子图进入时，上一站容器/入口的幽灵；点击返回。
- `ancestor`：目标站是已有祖先（LL）时，reuse 该站、不新建栈；返回入口由已有站状态决定。
- 悬空/失效：target 不在 scope/已删除 ⇒ `sanitize` 为当前 focus 或清空并写 warning；不得静默保留坏入口。

### 6.2 禁止

- 按 `back/forward` 动作清空/改写；`opts.fromBack ? null`；bridge 与 ghost 同时存在；ReturnSource 由 selected/degree 猜测；把 `returnSource` 写入 sidecar/VM（它是 Presentation 状态）。
- `ReturnSource` 持久化：**禁止**；S5-12 只持久化 `mode/dimension/level0 frame`。

---

## 7. Hover / Nav 状态

| 状态 | 归属 | 是否进 VM/API | 是否持久化 | 说明 |
|---|---|---|---|---|
| `HoverState` | 前端 Renderer/Presentation | ❌ | ❌ | 瞬时；hover 不改导航（S5-3/S5-10）；不审计 |
| `Selection` | 前端 Presentation | ❌ | ❌（S5-12 白名单外） | 瞬态；drill/back/breadcrumb 后清 |
| `Frame/Station` | S5 Nav（Presentation） | 只读响应 `frame_id` | 仅 `mode/dimension/level0 frame` | 深栈不持久化 |
| `StationState` | 前端 station builder | Presentation envelope | ❌ | 不可变；apply 只读 |
| `ReturnSource` | Station entry | Presentation envelope | ❌ | §6 |
| `Presentation groups/links` | UI 布局/视觉 | presentation 响应 | 不写 KB | 只视觉；不生成数据/成员 |

- `hover` 不进入后端 API；不写 audit；不改 destination/role；不得用于推导成员/边。
- `nav` 状态机归 S5；后端只提供 frame/scope/return 输入；不做导航副作用。
- 任何“后端持久化 hover/selection/深栈”的设计 = 违反 S5-12/S3-7。

---

## 8. KB 写入：S10 propose_write + 产品 writer（**当前 HOLD**）

### 8.1 唯一写路径（目标；当前 HOLD）

```text
WritePathStatus = HOLD（旧 human decision 未正式 superseded；会议 Q4 裁决前不执行）
agent read-only tools (S7) → propose_write(plan) → human approval → product curation writer apply
  → plan/approval/backup/atomic/undo/audit (S10-5/S10-6)
```
- agent **不得**直接写 sidecar/正文/`.memoria` 事实源；不得调用 `delete_kp/delete_edge/update_kp`；写请求返回 `GRAPH_WRITE_FORBIDDEN`（S7-6）。
- `propose_write` 至少包含：`objects(kp/edge/curation)`、`evidence`、`expected_edition`、`decision_id`、dry-run/影响面；apply 前 `curated_by/curated_at` 必填；写后 edition 变化 ⇒ S9 失效/S2 新 run（S10-8）。
- 破坏性删除（KP/边/源文）：BEFORE 备份 + 原子批次 + 回滚演练 + 人工确认；demo 改动写隔离副本 + 执行日志（`artifacts/agent/kb-curation-execution-log.md` 为历史执行证据，不代表当前 HOLD 解除）。
- **旧 human decision `dec-20261102-5f71d1da` 不能被更晚的 Lead S10 冻结自动覆盖**：该 decision 仍是 human 且 `team/decisions.jsonl` 无 `superseded` 字段；更晚冻结的 S10 **不是**自动 supersede。必须由人显式追认“以 S10 为准”并写新 human decision / `superseded_by`，或显式重开 S10 写路径；裁决前写路径 **HOLD**，不得宣称“已合规”。

### 8.2 Membership/semantic 的写限制

- `membership` 不可写 sidecar（S0-7/D-3）；需要权威 membership ⇒ 重开 S10/S0-7（§11-C4）。
- **`type=semantic` 永久禁止**；`label=semantic` 是 S10-4 文本与当前 edge schema 的**待裁决/待增补缺口（C7）**，不是可写/已合规；裁决前不写 label。
- `contain_kind=semantic` 只在已有派生 contain 上 overlay 且需证据；不得凭空造边。
- `subgraph_nodes`/demo-groups 不是事实，不得写入 KB 充当成员/导航权威。

---

## 9. CDP / API 契约

### 9.1 现有只读 RPC（不变）

`UIAPI.get_multilevel_graph_vm(params)`（`src/memoria/presentation/api/ui.py:3584-3617`）：

```text
request: { level, view_family, dimension_id, focus, hop, new_hop, mode, budget }
response: { status:"ok", vm, presentation:{degrees,files,names},
            edition_sha, frame_id, rule_histogram, suppressed_summary }
error:    { status:"error", error:{code:"GRAPH_*", legacy_code, severity, i18n_key,
            message, audit_id, detail} }
```

- 只读；无 sidecar/cache 写；`vm` 严格 S3 白名单；budget 缺省 200/400/180ms；超限结构化失败；
- `presentation` 只从同一只读 DataSource 派生；不塞进 VM。

### 9.2 建议的增补（草案，未实现；**需 S3/S6/S7 增补**）

```text
presentation += {
  station: StationRef,
  roles: {node_id: display_role},
  return_source: ReturnSource|null,
  memberships: {node_id: MembershipStatus[]},
  structure_hints?: StructureHint[],
  names_authority?: {node_id: string}
}
```
- 旧客户端忽略未知字段（向后兼容）；新前端按 `station/roles/return_source/memberships` 渲染；
- **VM 不变**；若未来要将 display_role/membership 放进 VM，按 §11-C1 重开/增补，不得静默加。

### 9.3 CDP 测试契约

- 真机测试只读 `window.MemoriaApp.state.graphMultilevel`（vm/presentation/drill/stack）与 renderer 只读 getters；**不得调用写 API**；
- 稳定检查：`stack`、`positions`、`roles`、`returnSource`、`lastRender.edges/presentationHintDraws`、`verdict`；具体 checks 见 `assoc-nav-live.json`/`l0-1-ghost-realapp.json`；
- 任何 CDP 运行失败必须 `verdict=ERROR` 可见，不能吞成 PASS；记录 `startedAt/finishedAt` 与文件 sha。

---

## 10. 与前端标准的逐条映射

> 本表是 **DRAFT / P0 未清，未验收** 的映射草案，不是实现验收；“状态”列只表示需走哪条契约/重开路径。

| 前端标准 | 后端契约/字段 | 状态 |
|---|---|---|
| FE-S-1 站点定义 | `StationRef/StationScope`；RPC `presentation.station` | **需 S3/S6 增补**（presentation envelope） |
| FE-S-2 展示≠成员 | `display_role`、`MembershipStatus`；VM `role` 仍 member | **需 S3/S6/S7 增补；membership 权威需 §11-C4** |
| FE-S-3 背景层 | `presentation`/`return_source`；不写 VM | 前端实现；后端只提供 scope |
| FE-S-4 站切换事务 | `frame_id/station_id`；S5 事务化 | S5 已有；`station` 增补 |
| FE-S-5 状态只读 | `StationState`（前端）+ `station/roles` 响应 | 后端提供只读 envelope；前端改 |
| FE-N-1 点击矩阵 | `DestinationResult.kind` + `display_role` | 需 S5 修订（C3） |
| FE-N-2 纯成员 | `display_role=member` + `resolveDestination=preview_only` | 逻辑已近似；契约增补 |
| FE-N-3 一跳导航 | `resolveDestination=association_leaf/ll_subgraph` + membership | 需 S5/S7/S10（C3/C4） |
| **FE-N-9 子图入口权威** | **`subgraph_ref`（§4.4）；presentation.subgraph_nodes 禁止；reference 不导航；无入口 preview/blocked** | **需 S6/S7 增补（加 `subgraph_ref`）；无权威前只 preview/blocked；C-08** |
| FE-N-4 返回唯一 | `ReturnSource`（bridge/ghost/ancestor） | **需 S3/S6/S7 增补（presentation）** |
| FE-N-5 多归属 | `MembershipStatus[]` + `multi_membership` | 需 §11-C4 |
| FE-N-6 小窗 | 现有 link panel；统一 `requestJump` 前端 | 后端无新增写 |
| FE-N-7 相机 | 前端 camera；后端不持久化 | S5-12 白名单；无字段新增 |
| FE-NM-1..3 名称 | `names`/`names_authority`；id 只身份 | presentation names 补充；权威 name 来源 DataSource |
| FE-R-1..3 角色 | `roles`（Presentation） | 需 S3/S6 增补；VM role 不变 |
| FE-E-1 作用域 | StationScope + `frame_spec` | 已有；需删除 root 混池（前端） |
| FE-E-2/4 边权威/presence | VM edge `type/presence/rule_id`；`data_edge_ids` 审计 | 已有；Renderer 禁读 data_edge_ids |
| **FE-E-5 semantic** | `type` 固定三值；`label=semantic` 是 C7 待裁决/待增补 | **不可写 label；S6/S10 裁决；type=semantic 永久禁止** |
| FE-H-1..4 结构提示 | `presentation.structure_hints[]`（拟） | **需 S3/S6 增补**；当前隐式线需改造 || FE-F-1..6 hover/force | 前端状态；后端不存 | 无新增 |
| FE-W-1..6 小窗/相机 | 前端 panel/camera；无后端写 | 无新增 |

---

## 11. 与冻结 S0/S1/S2/S10 的冲突与需重开项（**不得绕过**）

> 以下每项都给出 **处理方式**：`增补`（加字段/接口，Sx 修订+决策）、`修订`（改条款）、`重开`（改语义/需研讨会）、`待裁决`（不可先写）。**本设计不批准任何静默绕过**；未列出的冲突按 U-23 处理。

| # | 冻结依据 | 冲突/缺口 | 处理（不可绕过） |
|---|---|---|---|
| **C1** | S3-2/S6-5/R-S6-3：VM `role` 只有 `"member"` | 前端需要 `display_role`（member/one_hop/bridge_return）；若放进 VM 违反白名单 | **方案：`display_role` 只放 PresentationEnvelope**（S3/S6 增补，加字段+决策）；**VM 不动**。若产品要求进 VM ⇒ 重开 S3/S6（改 role 语义） |
| **C2** | S7-2 ViewResponse 字段白名单 | 需要 `station_scope/display_role/membership/return_source` | **S7 增补**（加字段+决策；S7 变更控制允许“加字段”）；若改 memberships 语义/写边界 ⇒ 重开 S7 |
| **C3** | S5-3 点击语义只有 kp→编辑器/cluster→drill | association one-hop → 子图、ll_subgraph、reuse_ancestor 无路径 | **S5 修订/增补**（新增 click 分支/事件，事务化；§13.4 L1）；若改状态机/点击语义 ⇒ 重开 S5 |
| **C4** | S0-7/D-3：membership 不可写 sidecar；S10 无 membership 权威；S9 无 station membership | 需要 node-002 归属 LL 的权威表达 | **重开 S10（并涉及 S0-7/S9）**；未重开前 membership 只能 `unknown`，**禁止用 presentation/edge+membership 伪造**。**禁止 agent 执行；需人/产品 writer** |
| **C5** | S1-5/S0-3：A 维度用 `E_relation(D)`，semantic 仅标签 | 若把 A 改成 `E_sem` 或把 semantic 当类型/取景开关 | **P0 冲突**；不允许；要改必须**重开 S0/S1 + U-23 研讨**。当前设计坚持 E_relation |
| **C6** | S2-1/S2-12：cluster 只由 `E_sem` 诱导，run-scoped | 用 cluster membership 冒充 station membership（LL/L0_x） | **不允许**；station membership 必须独立权威（C4）；若要把 cluster 提升为 station 事实 ⇒ 重开 S2/S0-7 |
| **C7** | S10-4 文本 `reference|extend ∧ label=semantic`；`edge.json` `additionalProperties:false` 且无 `label` | 文本与 wire schema 不一致；**type=semantic 永久禁止**；`label=semantic` 是**待裁决/待增补**，不是已合规，也不能凭空 semantic | **契约缺口（未闭合）**：**S6/S10 增补/裁决**（方案 A：加可选 `label`；方案 B：删 S10-4 label 子句）；**裁决前禁止写 label**；`type=semantic` 永久拒绝；新增独立类型须重开 S0/S1/S6/S10 |
| **C-08** | S6-1/S6-2（事实只来自 md/sidecar/manifest；DataSource 只读）；S7-2（ViewResponse 白名单）；S4/S5 取景/点击 | `presentation.subgraph_nodes` 被当 `explicit_subgraph`，`node-013` 仅 reference 边却导航；demo 标记替代权威入口 | **不绕过**：① 立即从 destination 删除 presentation `subgraph_nodes`（工作区 rev58 已做但未提交/未验收）；② `subgraph_ref` 作为后端权威字段需 **S6/S7 增补 + 决策**；③ 无权威入口 ⇒ `preview_only/blocked`（`reason_code=no_authoritative_subgraph_entry`）；④ reference 边本身不导航。**证据 = intent-log 记录 18**（`1080-1130`：用户真机 + sidecar reference + demo kind=extend + subgraph_nodes 含 node-013）；**不是 node-013 特例**；不新增 id 分支 |
| **C8** | S6-1/S6-2：事实只来自 md/sidecar/manifest；DataSource 只读 | demo-groups/presentation groups/links/`subgraph_nodes` 被当成员/导航权威 | **不是冻结稿的授权**；实现修正（presentation 只视觉），**不需要重开**；若产品要新的权威成员源 ⇒ C4 |
| **C9** | S3-12/S6-5：VM 白名单；data_edge_ids 仅审计 | 把 membership/display_role/data_edge_ids 直接塞 VM 或 Renderer 消费 | **不允许**；display_role/membership 进 Presentation；data_edge_ids Renderer 禁读；改白名单 ⇒ S3/S6 增补 |
| **C10** | S5-12：只持久化 `mode/dimension/level0 frame` | 想持久化 station/returnSource/membership/hover | **不允许**；这些是 Presentation 派生；要持久化 ⇒ 重开 S5 |
| **C11** | S0-11：禁止“视图出现=成员关系”、禁止新 semantic 类型、禁止 membership 写 sidecar | 前端/后端便捷实现可能违反 | **P0 禁止**；发现即回退；要变必须 U-23/重开 S0。 |
| **C12** | S10-1/6/R-S10-3：agent 只 propose_write；apply 由产品 writer + 人工确认；旧 human `dec-20261102-5f71d1da` 未正式 superseded | 任何 agent 直接写 KB/删除/加边；或把“更晚 Lead S10”当自动覆盖 human decision | **写路径 HOLD（未合规）**：不能自动用 S10 覆盖旧 human decision；须人显式追认并写新 human decision/`superseded_by`，或显式重开 S10；裁决前 agent/产品 writer 都不执行。agent 直写一律 `GRAPH_WRITE_FORBIDDEN`/回退 |
| **C13** | S4-2/S3-10/S8：budget 200/400/180ms、超限 suppressed | 为了“完整显示”绕 S4 截断/静默截断 | **不允许**；失败可见/降级；改阈值 ⇒ S4/S8 修订+决策 |
| **C14** | S7-10 memberships[] 是 cluster membership（cluster_id/key/run_id） | 直接当作 station membership 的 `memberships[]` | **S7 增补/重开** 明确两类 memberships 命名/语义；未定前分开字段（`cluster_memberships` vs `station_membership`） |
| **C15** | S10 不在 0.5；0.5 无写工具 | 设计若暗示 0.5 可写/自动 semantic | **明确 0.5 只读**；写路径 future；不得以设计绕过 S10-12 |
| **C16** | S6-8 审计路径/graph agent 无 sidecar 写 | 设计新增写 API/直写 | **不允许**；审计 append-only；写只走 S10 writer |
| **C17** | S0-2/S1-4：H 用 contain 派生 | 用 reference/extend 冒充 H 归属 | **不允许**；归属必须 contain 派生或 C4 权威；edge 只关系 |
| **C18** | S1-11/R-S1-11：H `data_edge_ids` 允许空集；不得伪造 | 把 `data_edge_ids` 空集当缺失/伪造 id | **不允许**；空集合法；仅审计/expand |

### 11.1 需重开/修订汇总（供 Lead 排期）

| 项 | 类型 | 谁可执行 | 备注 |
|---|---|---|---|
| C3 S5 点击语义（association click/ll_subgraph） | S5 修订/增补 | SE/Lead 定稿 | 前端当前 `ll_subgraph` 是演示；不当作已冻结 |
| C1/C2/C9/C14 Presentation/Agent 字段 | S3/S6/S7 增补 | SE/Lead + 决策 | 加字段，不改 VM role 语义 |
| C4 membership 权威 | **S10 + S0-7 + S9 重开** | **禁止 agent；人/产品 writer** | 在重开前 node-002 归属 = unknown |
| C5 semantic 类型/label 语义 | **S0/S1/S6/S10 重开 + U-23 研讨** | **禁止 agent；人/产品 writer** | 当前只能按标签/overlay；不得新增类型 |
| C6 cluster→station membership | **S2/S0-7 重开** | 人/SE | 默认不复用 cluster 当站归属 |
| C7 S10-4 label 与 schema 不一致 | S6/S10 增补/裁决 | SE/Lead | **未裁决/未增补前不写 label；type=semantic 永久禁止** |
| **C-08 subgraph_nodes→导航** | **立即删前端输入（工作区 rev58 未提交）；`subgraph_ref` 需 S6/S7 增补；无权威则 preview/blocked** | 开发者/SE/Lead | **记录 18 真机证据；不得用 node-013 特例；reference 不导航** |
| **C12 写路径 HOLD** | **旧 human `dec-20261102-5f71d1da` 未正式 superseded；不能自动被 S10 覆盖** | **人/Lead 显式裁决；禁止 agent** | **裁决前 KB 写入 HOLD；agent/产品 writer 都不执行** |
| C10 持久化 station/return | **S5 重开** | 人/SE | 默认不持久化 |
| C8/C11/C12/C13/C15/C16/C17/C18 | 合规/实现修正 | 开发者 | 不需要重开；违反即回退 |

> **U-23**：以上任一项未裁决/设计未覆盖，**不得**用前端 if、demo 特例、新增边类型、presentation 权威等方式绕过；必须重开研讨/章程/议程。

---

## 12. 开放问题（待 Lead/人裁）

1. **C4 membership**：接受“当前无权威 membership，node-002 归属 unknown”，还是重开 S10/S0-7/S9？重开后的权威源是 sidecar 新段、contain overlay、还是外部 membership 表？
2. **C3 S5**：association 点击是否作为 S5 新事件 `CLICK_ASSOC_NODE → ASSOC_NAV`，还是扩展 `nodeClick(kind)` 的 kind？需 SE 给编号/状态机表。
3. **C2/C14**：agent `ViewResponse` 是否新增 `display_role/membership`（加法）还是放到独立 `PresentationEnvelope` 由 UI 消费、agent 只拿 station_scope？需对比 S7 冻结字段成本。
4. **C7 semantic**：确认 S10-4 `label=semantic` 的意图；若要保留，S6 edge schema 必须增补 label；若不保留，S10-4 需修订删除该子句（均需裁决）。
5. **C8 presentation hints**：结构提示线是否产品化？若产品化，建 `presentation.structure_hints[]`（S3/S6 增补）还是保持“仅 dev 视觉”？未定前 `_drawPresentationLinks` 不得扩张语义。
6. **C1**：`display_role` 是否永远留在 Presentation（推荐），还是未来进入 VM（重开 S3/S6）？
7. **name authority**：无 `name/label` 的 KP 的占位/诊断策略（前端标准 FE-NM-2），后端是否提供 `name_authority=explicit_unknown`。
8. **camera**：进入/返回的 `autoCenter/fit` 开关归哪一层（Presentation 设置 vs 后端 frame），是否需要 S5 持久化扩展（默认不要）。
9. **C-08 subgraph_ref 来源**：权威入口应由 `extend`、`contain` 还是“显式 subgraph 模型”产生？在 S6/S7 增补前，所有非 in-scope extend 入口只能 `preview_only/blocked`，不得用 `presentation.subgraph_nodes`。

---

## 13. 证据与验收（本设计不改代码；总体验收未通过）

- **总体验收状态：未通过（P0 未清）。** 旧 `assoc-nav-live` 25 PASS 是 **2026-11-24 19:22** 历史证据，早于 **2026-11-25 15:48** 的 `rev57-names-scope.json` `verdict=ERROR`（等待 `scene-nodes` 超时）；旧 PASS 不得当当前 HEAD 验收。C-08 的工作区 rev58 修复（`app.js` `60d0d71f…`）未提交、未验收。
- 设计证据：本文件 + `FRONTEND-EXPERIENCE-STANDARD.md` + `artifacts/agent/graph-agent-dev-rules-v1.md`（RULE-*）+ `graph-patch-audit.md`（44 项）+ `assoc-nav-live.json`/`l0-1-ghost-realapp.json`（历史证据）+ `graph-agent-meeting-verifier.md`（复核）+ `graph-agent-intent-log.md` 记录 18。
- 后端当前事实：`ui.py:3584-3617` RPC；`S6-contract-v1.md:38-41` VM；`S7-agent-v1.md:20-26` ViewResponse；`S0/S1/S2/S10` 冻结条款；旧 human `dec-20261102-5f71d1da` 未正式 superseded（写路径 HOLD）。
- 若要进入实现，必须先按 §11 走增补/修订/重开；本文件**不是**实现许可，也不是 agent 写 KB 的许可。

---

## 14. 不做 / 变更控制

- 不在本设计里改冻结 S0/S1/S2/S10 正文；不改 `src/**`、KB、team、索引；
- 不把 presentation/demo 升格为事实；不把 semantic 当类型；不让 agent 直写；
- 任何“未覆盖”的交互/成员/语义需求按 U-23 重开，不加 if/不加 demo 特例；
- 字段/接口增补：按对应冻结稿的变更控制（S3/S6/S7 加字段需修订+决策；改语义需重开）；本文件版本号随 Lead 批准更新。
