# S6 增补 5（S6-ADDENDUM-5）：edge 可选 `label ∈ {semantic, structural}`（S10-4 `label=semantic` 的承载字段）

> **性质**：S6 变更控制允许的「**加 schema 字段**」修订（`S6-contract-v1.md` §6）；**不重开 S6、不改 S10 语义**。
> **关键前提**：`label=semantic` 的**语义早已冻结在 S10-4 文本中**（`E_sem = (contain ∧ contain_kind=semantic) ∪ (reference|extend ∧ label=semantic)`），当前缺的**只是承载字段**。故本增补是"让已冻结语义可实现"的**加字段**，不是"改语义边语义"，**不触发 S10 §6 的重开条件**。
> **依据**：`S10-kp-v1.md` S10-4（E_sem）/ S10-5（provenance）/ S10-6（写路径）；`S0-terms-v1.md` S0-3（三类型）、S0-11 #6（禁止新增语义边类型）；S6 §6、S6-9；`R-B2-5` / `R-B3-2`（语义证据不全 ⇒ 可见失败）；人裁 **`dec-20261126-semantic-label`**；C7（`AGENT-BACKEND-DESIGN-v1.md` §2）。
> **状态**：S6 身份仍为 `40f12e5f…` + ADDENDUM-1/2/3/4/5；**不重开 S6/S10**。

## 1. 变更

`edge`（及 `datasource.json $defs.edge` 镜像）追加**一个可选字段**：

```text
label?: "semantic" | "structural"
```

**限定**：
- 仅允许 `type ∈ {reference, extend}`；
- `type = contain` **不得**使用 `label`（continue 只用 `contain_kind ∈ {structural, semantic}`，S10-4）；
- `type` 仍**三值** `{contain, reference, extend}`（S0-3 / `edge.json` enum）；**`type=semantic` 永久禁止**——它不是"新增取值"，而是"新增类型"，须 U-23 + S0/S1/S6/S10 重开，本增补**明确拒绝**。

### 1.1 `label=semantic` 的必备证据（否则可见失败）

`label=semantic` 时必须同时具备：

```text
assertion_source: { file: string, line_start: int>=1, line_end: int>=line_start, quote_sha256: sha256 }
curated_by: string
curated_at: ISO-8601
```

- 缺失任一 ⇒ **`GRAPH_EDGE_SEMANTIC_MISMATCH`**（与 `R-B2-5` / `R-B3-2` **同码同语义**：可见失败，不得静默降级为结构边）；
- 本增补**不改变** `quote_sha256` 的校验时机（读路径仍不重算，归 B5/G6 范围）。

### 1.2 `label=structural`

- 允许带证据，但**不进入 `E_sem`**、语义贡献为 0；
- 若 `label=structural` 被计入 `E_sem` ⇒ `GRAPH_EDGE_SEMANTIC_MISMATCH`。

### 1.3 不改变的东西

- `label` **不改变** `type` / `contain_kind` / `direction` / `presence`；
- `label` **不是** dimension、**不是**成员关系、**不是**新节点/边类型（S0-3 / S0-11 #6）；
- A 维度仍走 **`E_relation(D)`**（含全部关系类型），**不得**改成 `E_sem(D)`（`S0-RULINGS` P0-1；S1-5）；
- `E_sem` 定义保持 S10-4 原文不变（本增补只补 wire schema）。

## 2. 副作用声明（**必须与 schema 同批记录**）

`label` 一旦在数据中生效，会使 **`reference`/`extend` 边可成为语义边** ⇒ **`E_sem` 集合变大**，由此触发：

| 影响面 | 后果 | 依据 |
|---|---|---|
| **S2 簇重算** | "semantic 边集变化" 是 run 重算触发条件 ⇒ 簇结果变、`run_id` 变 | S2-5 |
| **edition** | 边集内容变 ⇒ edition 变化 | S6 / S10-8 |
| **S9 检索** | 写后/edition 变 ⇒ S9 索引失效、需重建 | S10-8 |
| **G6 快照** | 需按新 edition 复跑，旧快照不得当当前 PASS | S6-11 |

> 这不是"语义变更"（语义未改），而是**数据可用性变化**。增补文本必须写明"**label 生效即触发 S2 全量重算 + S9 失效 + G6 复跑**"，不得作为"无害加字段"上线。

## 3. 实现前不写 label（决策原文约束）

- `dec-20261126-semantic-label` 明确"**裁决前/实现前不写 label**"；
- **schema 增补 ≠ 启用写入**：本增补只定义字段与校验，产线在写入门禁放行前**不得产出 `label`**；
- 写入路径仍受 **S10 propose_write + 产品 writer + 人工确认 + 备份/回滚** 约束；**KB 写当前 HOLD**（`dec-20261126-kb-write-s10` 追认 S10 为写路径权威，但 HOLD 未解除）；
- 旧 human `dec-20261102-5f71d1da` 在 semantic contain 直接落库通路上已被 `dec-20261126-kb-write-s10` supersede（旧条目按 append-only 方式处理，不物理改写）。

## 4. 双文件同步（防 drift）

- `src/memoria/graph/contracts/schemas/edge.json` 与 `datasource.json` 的 `$defs.edge` **必须同批同步**（当前两者 props 完全一致；只改一处会被既有 drift-guard 测试判红）；
- 两处均需保持 `additionalProperties: false`，并把 `label` 加入 `properties` + 枚举限定。

## 5. 机检

| # | 判据 | 期望 |
|---|---|---|
| 1 | `type` 三值 | `type=semantic`/未知值 ⇒ `GRAPH_EDGE_INVALID`（永久拒绝） |
| 2 | `label` 位置 | `contain` 带 `label` ⇒ `GRAPH_EDGE_SEMANTIC_MISMATCH` |
| 3 | `label` 取值 | 非 `{semantic, structural}` ⇒ `GRAPH_EDGE_INVALID` |
| 4 | semantic 证据 | `label=semantic` 缺 `assertion_source`/`curated_by`/`curated_at` ⇒ `GRAPH_EDGE_SEMANTIC_MISMATCH` |
| 5 | `E_sem` 纯净 | `label=structural` 或结构/引用边被计入 `E_sem` ⇒ `GRAPH_EDGE_SEMANTIC_MISMATCH` |
| 6 | A 维度 | `E_relation(D)` 含全类型，不是 `E_sem(D)`（S0-RULINGS P0-1） |
| 7 | 双 schema | `edge.json` props == `datasource.json $defs.edge` props |
| 8 | 写入未启用 | 未放行前任何 `label` 落盘 ⇒ `GRAPH_WRITE_FORBIDDEN` / `GRAPH_CURATION_APPROVAL_REQUIRED` |

## 6. 变更控制

- 本增补只"加字段 + 明确既有 S10-4 语义的承载"；若**删改** S10-4 的 label 子句、或把 `label` 提升为 `type`、或允许 `contain` 用 label ⇒ **重开 S6/S10**（S10 §6「删/改语义边语义 ⇒ 重开」）；
- 阈值/权重类调整（若未来引入）走 S10 修订（不重开）；
- S6 身份 = 原 sha `40f12e5f…` + ADDENDUM-1/2/3/4/5；S10 身份不变（本增补不修改 S10 正文，语义以 S10-4 原文为准）。

## 7. 与 R13-1..R13-4 的关系（"label 不越界"的边界声明）

`label` 只影响 **`E_sem` 集合**（簇/语义度量），**不改变任何导航/成员判定**；四条 R13 均不受影响，且本增补以正向条款固化这一边界：

| 条款 | 本增补的边界声明 |
|---|---|
| **R13-1**（关联挂接一跳不是本图谱成员） | `label=semantic` **不使**节点成为成员：成员由 station 级 `membership_status`（S6-ADDENDUM-4）决定，`label` 只影响 `E_sem` 与簇划分；`reference/extend` 即使标 semantic 仍是**关联/引用类边**，不产生成员身份 |
| **R13-2**（点击→所在知识子图；无子图禁用） | `label` **不产生**子图入口：入口只来自当前站 in-scope `extend` 或权威 membership（S6-ADDENDUM-4 §2.3），`label` 不在其列 |
| **R13-3**（本站纯成员不自下钻） | `label` **不改变**纯成员点击语义：成员点击仍走编辑器/drill，不因边带 semantic 而"借自身下钻" |
| **R13-4**（多归属目的地由边类别/维度判定，不按 id 猜） | `label` **不改变边类别与维度**（`type`/`direction`/`dimension` 均不变，§1.3）⇒ 目的地判定输入不受 `label` 影响；`label` 不得作为目的地判据 |

> 一句话：**`label` 是语义断言的元数据，不是成员/入口/目的地的判据。** 任何用 `label` 反推成员或导航的实现都违反 R13-1/R13-2 与 FE-E-3。

