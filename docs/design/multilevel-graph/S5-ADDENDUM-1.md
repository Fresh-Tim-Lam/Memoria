# S5 增补 1（S5-ADDENDUM-1）：全栈 station identity 祖先复用（`reuse_ancestor`）

> **性质**：S5 变更控制允许的「**加状态/事件/动作**」修订（`S5-nav-v1.md` §6：加状态/事件/动作 ⇒ S5 修订 + 决策）；**不重开 S5**——不改 S5-3 既有四分支的语义、不改状态机语义、不改 `frame` 字段、不改 `new_hop`。
> **依据**：人裁 **`dec-20261126-ancestor-reuse-mvp`**（2026-11-26，R2：按权威身份复用 + focus，不 push 第二份；身份必须可复算；禁 id/度数/presentation 猜测；复用仍是导航）；`dec-20261126-authority-s6s7`（`subgraph_ref`/`membership_ref` 字段）；`BACKGROUND-STACK §13` R13-2/R13-3/R13-4；`FRONTEND-EXPERIENCE-STANDARD` FE-N-1/FE-N-9；S5-3 / S5-4 / S5-12；`AGENT-BACKEND-DESIGN-v1.md` §1.1（`StationRef`）；intent-log 记录 28 与记录 6（祖先站重复 push 的现场反例）；`artifacts/agent/graph-agent-write-path-mvp-design.md`（`840258f4…`）§1.3。
> **状态**：S5 身份仍为 `7f4c4515…` + 本增补；**不重开 S5**。

## 0. 问题与结论

**现场缺陷**（intent-log 记录 6）：去重只比**栈顶** `curEntry`（`sameAsCurrentOrigin`/`sameComponent`），**不检查访问栈中的祖先站**；`LL` 已在 `station[]` 链首仍被再 push 一份 ⇒ `LL → … → node-002 → LL` 环路。

**结论**：新增动作 **`reuse_ancestor`**（S5-3 点击矩阵的**第五个合法结果**）：目的地解析后，用**可复算的 station identity** 与**全栈**比对；命中 ⇒ 折叠/切换到已有站并 **focus**，**不 push 第二份**；未命中 ⇒ 正常 push；**无权威 ⇒ `blocked` + reason**。

## 1. 新增动作 `reuse_ancestor`（不改既有四分支）

S5-3 既有：`kp→编辑器`、`cluster→drill`、`edgeClick→selection`、`backgroundClick→清 selection`、`hover/focus→不改导航`。本增补**只增加** association/权威入口路径上的**目的地处置分支**：

```text
resolve_destination(target) → route ∈ { reuse_ancestor, push, blocked }
```

| route | 条件 | 行为 |
|---|---|---|
| **`reuse_ancestor`** | 目标 `station_identity` **命中访问栈**中某祖先站 | 折叠/切换到该站 + **focus 目标节点**；**不新增栈项**；**仍显示跳转小窗**、返回入口照旧 |
| **`push`** | 有权威入口且**未**命中祖先 | 正常 push 新站（事务化，S5-12 持久化白名单不变） |
| **`blocked`** | **无权威入口**（无 `subgraph_ref` 且无有效 `membership_ref`） | 禁用 + `reason_code`（如 `no_authoritative_subgraph_entry`）；**不造空 leaf**、不压栈、不借它下钻（R13-2/FE-N-9 rule 4） |

## 2. `station_identity`：复用比对键（**与 `station_id` 不同**）

### 2.1 定义（含"为什么不能复用 `station_id`"）

```text
station_identity = sha256(canonical(level_id, view_family_id, dimension_id, focus_ref))
```

- `focus_ref` 由**权威字段解析**得到：`subgraph_ref.subgraph_id` 或 `membership_ref.stable_key` 对应的焦点对象；
- ⚠️ **不得使用后端 `StationRef.station_id` 做复用比对**：按 `AGENT-BACKEND-DESIGN-v1.md` §1.1，`station_id = sha256(canonical(parent_station_id, frame_id, entry_kind, entry_edge_or_cluster_id))` **包含 `parent_station_id`** ⇒ 同一逻辑站经不同父站到达会产生**不同 `station_id`**，全栈比对将**永不命中**（这会静默退化为"永远 push"，即记录 6 的缺陷）。
  - `station_id` 继续用于**栈内实例唯一标识**；`station_identity` **专用于复用判定**，二者并存、不得互相替代。
- `station_identity` 是 S5-4 既有去重键 `(focus, level, dimension, mode)` 的**规范化 sha**（`mode ↔ view_family_id`），因此**不引入新语义**，只把去重范围从"栈顶/相邻"扩到"全栈"。

### 2.2 身份来源约束（硬性）

1. **只允许**来自权威字段：`subgraph_ref`（S6-ADDENDUM-4 定义）或 `membership_ref`（同）；
2. **必须可复算**：任一前端/后端给定相同输入必须得到相同 `station_identity`；
3. **禁止**：节点 id 字符串、度数、`presentation.groups/links/subgraph_nodes`、`demo-groups`、root 曾出现、画布可见性（R13-4 / FE-N-9 rule 4 / C-08 / RULE-NO-ID-SPECIAL）；
4. **禁止**：`cluster_key` / `run_id` 充当 station identity（run-scoped，跨 edition 必漂移；S2 语义不参与导航身份）。

## 3. 不变量（I1–I5）

| # | 不变量 |
|---|---|
| **I1** | 访问栈中**同 `station_identity` 至多一份**；命中即复用，**不得**出现第二份同标识站 |
| **I2** | **复用仍是导航动作**：必须 focus 目标、**仍显示跳转小窗**、返回入口可用；**不是** no-op、不是隐藏（决策 alternatives 明确拒绝 "复用=no-op"） |
| **I3** | `reason_code` **不得**把合法复用报成 `blocked`；`blocked` 只用于"无权威入口"，二者互斥且都必须可见 |
| **I4** | 身份必须**可复算**且来自 §2.2 白名单；命中判定**不得**含 id/度数/presentation 兜底分支 |
| **I5** | `MAX_STACK=50`、back 精确弹栈与"同 `(focus,level,dimension,mode)` 去重"**不变**；复用不得破坏 back 可逆性 |

## 4. 与既有条款的关系

| 条款 | 关系 |
|---|---|
| **S5-3 点击语义** | **扩展**：新增 association/权威入口路径的目的地三分支（`reuse_ancestor`/`push`/`blocked`）；既有 `kp→编辑器`、`cluster→drill`、`edgeClick→selection`、`backgroundClick` 语义**不变** |
| **S5-4 drill/back/面包屑** | **扩展**：去重键 `(focus,level,dimension,mode)` 的比较范围从"栈顶/相邻"扩到**全栈**；`MAX_STACK`/`BREADCRUMB_TO`/back 弹栈不变 |
| **S5-12 持久化** | **不变**：仍只持久化 `mode/dimension/level0 frame`；`station_identity`/`history` **不落盘**（不存深栈/focus） |
| **R13-2 / R13-3 / R13-4** | R13-2（点击→所在知识子图；无子图禁用）、R13-3（纯成员不自下钻）、R13-4（目的地由边类别+维度判定，不按 id 猜）——本增补是它们的**导航落地**，不放宽任何一条 |
| **FE-N-9** | 导航仍只接受三类来源：in-scope `presence=shown` 的 `extend` target / 权威 `subgraph_ref` / 权威 `membership_ref`；`reference` 边**永不**产生入口 |
| **S5-12 / C-08** | presentation/demo/`subgraph_nodes` **绝不**作入口或身份来源 |

## 5. 机检与 fixture

**静态断言**
1. 复用路径存在且**唯一**（单一 resolver 函数返回 `reuse_ancestor|push|blocked`）；
2. `station_identity` 计算函数**只读** `(level_id, view_family_id, dimension_id, focus_ref)`，无 id/度数/presentation 入参；
3. **禁止**用 `StationRef.station_id`（含 parent）做复用比对；
4. 命中祖先时**不得** push（栈长不变）。

**真机 fixture**
| 名称 | 断言 |
|---|---|
| `ancestorReuseNoDuplicateStation` | 点击关联节点命中已在栈的 LL ⇒ 栈长**不变**、无第二份 LL、focus 正确 |
| `ancestorReuseStillNavigates` | 复用同时**显示跳转小窗**、返回入口可用（I2） |
| `ancestorReuseReasonCodeNotBlocked` | `reason_code` 非 `blocked`；`blocked` 仅出现在无权威场景（I3） |
| `noAuthorityBlockedWithReason` | 无 `subgraph_ref`/`membership_ref` ⇒ `blocked` + reason，**不造空 leaf**、不压栈 |
| `referenceEdgeDoesNotNavigate` | `reference` 边不产生路由（C-08） |
| `identityRecomputeStable` | 同输入两次计算 `station_identity` 相等；不同 parent 到达同一逻辑站 ⇒ 身份相等（回归 §2.1 陷阱） |

## 6. 变更控制

- 本增补为**加动作/加判定**（S5 §6 允许）：S5 修订 + 决策 ✓（`dec-20261126-ancestor-reuse-mvp`）；
- 若**删/改** S5-3 点击语义、状态机语义、`new_hop`、`frame` 字段 ⇒ **重开 S5**；
- 若要把 `station_identity` **持久化**（进事实源/VM/ViewResponse）⇒ 违反 S5-12 持久化白名单，须重开 S5 + S3/S6 增补，本增补**不批准**；
- **MVP 边界**：这是**阶段性默认**（决策 `reversibility: R2`）；未来细分"同标识不同上下文"的复用规则 ⇒ 走 **U-23**/新裁决，不在代码里加分支；
- S5 身份 = 原 sha `7f4c4515…` + 本增补。
