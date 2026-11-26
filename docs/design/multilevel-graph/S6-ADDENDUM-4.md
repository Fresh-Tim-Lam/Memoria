# S6 增补 4（S6-ADDENDUM-4）：station 级 `membership_status` / `membership_ref` / `subgraph_ref` 权威字段（含 `VM_EDGE.rule_id?` 镜像补正与新错误码）

> **性质**：S6 变更控制允许的「**加 schema 字段 + 加失败码**」修订（`S6-contract-v1.md` §6：加 schema 字段/失败码 ⇒ S6 修订 + 决策）；**不重开 S6**（不改单一真源 S6-1、不改迁移 S6-10、不改 0.5 边界 S6-12）。
> **依据**：`BACKGROUND-STACK.md` §13 R13-1..R13-4（人裁决）+ §13.4（S3/S6 呈现字段修订需求）+ §13.7（修订须引用条款 ID）；`FRONTEND-EXPERIENCE-STANDARD.md` FE-N-9 rule 2/4、FE-E-3；`AGENT-BACKEND-DESIGN-v1.md` C-08 / C14；S6-1 / S6-4 / S6-5 / S6-9；S3-ADDENDUM-2（边 `rule_id?`）；S3-ADDENDUM-4（VM 投影）；人裁 **`dec-20261126-authority-s6s7`**。
> **状态**：S6 身份仍为 `40f12e5f…` + ADDENDUM-1/2/3/4/5；**不重开 S6**。

## 0. 本增补解决什么

1. 给出 **station 级**成员/子图权威字段（`membership_status` / `membership_ref` / `subgraph_ref`）的 schema 与完整性门禁；
2. **明确与 cluster 级 membership 命名分离**（消除 C14 碰撞：`CLUSTER_MEMBERSHIP` / S7-10 `memberships[]` 是 run-scoped cluster 语义，**不是** station 成员）；
3. **补正 `S6-5` 的镜像漂移**：`VM_EDGE` 漏 `rule_id?`（`S3-ADDENDUM-2` 早已追加）；
4. 登记 **4 个新错误码**（其余复用既有码）。

## 1. 命名分离条款（**本节优先级最高，违反即视为改语义**）

| 概念 | 字段 | 归属 / 作用域 | 本增补的态度 |
|---|---|---|---|
| **cluster membership** | `CLUSTER_MEMBERSHIP{cluster_id, run_id, cluster_key, kp_id, role:"member", weight}`（S6-4）、`S7-10 memberships[]` | **run-scoped**，只表"该 KP 属于哪个 S2 簇" | **完全不变**；**禁止**把它当 station 成员 |
| **station membership** | `membership_status` + `membership_ref[]`（本增补） | **station/level/view_family 级**，表"该节点在当前站是否本图谱成员" | **新增**；只表达 station 语义 |
| **subgraph 入口** | `subgraph_ref`（本增补） | station 级，只表"有无权威子图入口 + 类别" | **新增**；不含 destination |

**硬规则**：
- `membership_ref.source_kind = "cluster_run"` 时，**只**表示簇归属，`membership_status` **不得**因此为 `member`（最多 `unknown` + `degraded_reason=cluster_only`）；
- 不得新增/复用名为 `memberships[]` 的 station 级字段（避免与 S7-10 同名异义）；station 级一律用 `membership_ref[]` 命名；
- 反例（判 FAIL）：把 `cluster_id`/`run_id` 填进 station 级 `membership_ref` 并称 `member`。

## 2. Schema

### 2.1 `membership_status`

```text
membership_status ∈ { "member", "non_member", "unknown", "unavailable" }
```

| 值 | 条件 |
|---|---|
| `member` | ≥1 个**可解析**的 station 级 ref（`source_kind ∈ {contain, authority_record}`）覆盖当前 `(level_id, view_family_id[, dimension_id])` |
| `non_member` | 确定不属于当前站（如仅经 `extend` 关联挂接出现；R13-1） |
| `unknown` | 0 个可解析 ref，或仅 `cluster_run` ref（`degraded_reason=cluster_only`），或 refs 部分不可解析（`degraded_reason=partial_refs`） |
| `unavailable` | 数据源/edition 不可用、解析失败（配合 `GRAPH_EDITION_STALE` / `GRAPH_MEMBERSHIP_INCOMPLETE`） |

> **与草案（`000fb76b…`）的取舍说明**：草案原用 `{authoritative, partial, unknown, unavailable}` 表达**权威强度**。本增补改为表达**归属判定**（`member/non_member/unknown/unavailable`），原因：R13-1 与 §13.5-1 的机检要求是"**能不能区分成员与非成员**"（`membership=false` 等价物），而权威强度已由 `membership_ref[].source_kind` + `degraded_reason` 承载，无需两个轴挤在一个枚举里。映射：草案 `authoritative→member`（覆盖时）/`partial→unknown+degraded_reason=partial_refs`/`unknown→unknown`/`unavailable→unavailable`；另补 `non_member` 以表达 R13-1 的**确定非成员**。**这是本增补唯一对草案的口径偏离，已单列待确认。**

### 2.2 `membership_ref[]`（0..N）

```text
MEMBERSHIP_REF {
  source_kind: "contain" | "cluster_run" | "authority_record" | "pending_s9_s10",
  source_id: string,            // contain_edge_id / run_id / authority_record_id
  stable_key: string,           // contain: edge_id；cluster_run: run_id + ":" + cluster_key；authority: record_id
  kp_id: string,                // 必须等于承载它的 nodes[].id
  level_id: string,
  view_family_id: string,
  dimension_id?: "H" | "A",
  cluster_key?: string,         // 仅 source_kind=cluster_run
  edition_sha: string,          // 必须 == 响应 edition_sha
  derivation: "derived",        // 显式声明：派生，非持久事实
  evidence: { kind: "contain_range"|"cluster_run"|"authority_record", ref: string, sha256?: string }
}
```

- `kp_id` 必须等于承载节点 id；`stable_key` 在响应内唯一；
- `source_kind=contain` ⇒ 必须在当前 edition 的 `contain(structural)` 派生集中可解析（S0-7/S1-4）；
- `source_kind=cluster_run` ⇒ 必须给 `run_id` + `cluster_key`，**只表簇语义**（§1）；
- `source_kind=pending_s9_s10` ⇒ **仅** `unknown` 状态可用，**不得**配 `member`；
- **禁用值**：`presentation` / `demo` / `group` / `subgraph_nodes` / `root_global`（FE-E-3 / RULE-PRESENTATION / C-08）。

### 2.3 `subgraph_ref`

```text
SUBGRAPH_REF {
  subgraph_id: string,          // sha256(canonical(level_id, view_family_id, dimension_id, source_kind, source_id))
  source_kind: "extend" | "contain" | "membership",
  source_edge_id?: string,      // source_kind=extend|contain
  membership_ref?: MEMBERSHIP_REF,   // source_kind=membership
  level_id: string, view_family_id: string, dimension_id: "H"|"A",
  authority: "backend",
  edition_sha: string,
  reason_code: string,          // extend.one_hop / contain.hierarchy / membership.authoritative
  evidence: { kind: "extend_edge"|"contain"|"membership", ref: string, sha256?: string }
} | null
```

- `source_kind=extend` ⇒ `source_edge_id` 必须是**当前站 scope** 内 `presence=shown` 的 `extend` 边，且其 target 为该节点；
- `source_kind=membership` ⇒ 必须引用 `membership_status ∈ {member}` 时的有效 ref；`unknown` ref **不得**造入口；
- **`reference` 边永不产生 `subgraph_ref`**（C-08 / 记录 18 / FE-N-9 rule 3）；
- `subgraph_id` 可复算（上式）；`reason_code` 必填；`authority` 恒 `backend`（禁止 presentation 构造）。

## 3. VM 投影（与 S3-ADDENDUM-4 对齐；本条同时补正镜像漂移）

### 3.1 `VM_NODE`（S6-5 镜像）

```text
VM_NODE{id, kind:"kp"|"cluster", label, role:"member",
        member_count?, aggregate_count?, representative?, root_exempt?, range_ok?,
        layout_group?{semantic:false},
        presence?, rule_id?,                    // S3-ADDENDUM-1
        membership_status?, subgraph_ref?}      // 本增补（S3-ADDENDUM-4）
```

- `role` 仍恒 `"member"`；**不含** `display_role`（Presentation 派生）；
- VM 中 `subgraph_ref` 为**精简形态** `{subgraph_id, source_kind} | null`（省略 = 未计算），**不含** evidence/edition/source_edge_id/destination。

### 3.2 `VM_EDGE`（**镜像补正**，非新语义）

```text
VM_EDGE{id, type, state, presence?, rule_id?, data_edge_ids?}
```

- `S3-ADDENDUM-2` 已给 `EDGE_VIEW` 追加 `rule_id?`（仅非 shown 边必填），但 `S6-5` 文本**未同步**（漏字段）；
- 本增补为**文本镜像补正**：补回 `rule_id?`，语义完全沿用 ADDENDUM-2（同 11 类 `rule_id` 枚举，仅解释/审计，不入布局；`data_edge_ids` 仍 Renderer 禁读）；
- 机检同步更新为：`presence/rule_id`（S3-ADDENDUM-1 **与** ADDENDUM-2）。

### 3.3 不允许的投影

`membership_ref[]` 的完整结构、`subgraph_ref` 的 evidence/destination、`display_role`、导航状态、`metrics` —— **均不进 VM**（S3-12 / S0-9 / S5-12）。

## 4. 完整性门禁（机检 G1–G7）

| # | 门禁 | 判据 |
|---|---|---|
| G1 | schema | 字段/枚举/类型合法；`unknown`/`unavailable` **不得**携带 `member` 依据的 refs |
| G2 | provenance | 每个 `member` 级 ref 可解析到当前 edition 的 contain/authority record；`stable_key` 唯一；`kp_id` 与承载节点一致 |
| G3 | edition | 所有 `ref.edition_sha == 响应 edition_sha`；否则 `GRAPH_EDITION_STALE` |
| G4 | authority | `source_kind ∉ {presentation, demo, group, subgraph_nodes, root_global}`；`subgraph_ref.source_kind ∈ {extend, contain, membership}`；`reference` 不可作入口 |
| G5 | 一致性 | `unknown`/`unavailable` ⇒ refs 为空或仅 `cluster_run`/`pending_s9_s10`；`member` ⇒ ≥1 可解析 ref；`subgraph_ref` 非空 ⇒ source 可解析 |
| G6 | scope | `subgraph_ref=extend` 必须来自**当前站 scope**（不得取 root 深层池） |
| G7 | 冲突 | 同节点多 ref 指向不同权威源/多归属且不能唯一判定 ⇒ `unknown` + `GRAPH_MEMBERSHIP_CONFLICT`；**禁止静默挑一个**（R13-4） |

### 4.1 与 R13-1..R13-4 的逐条对应

| 条款 | 本增补如何满足 |
|---|---|
| **R13-1**（关联挂接一跳不是本图谱成员） | `membership_status=non_member` 使"展示≠成员"**可机检**（G5/G7）；`cluster_run` ref 不得判 `member`（§1） |
| **R13-2**（点击→所在知识子图；无可判定子图 ⇒ 禁用原因） | `subgraph_ref=null` 是**显式合法值**（G5/G6），表示"已算且无权威入口"⇒ 前端禁用 + 原因，**不造空 leaf** |
| **R13-3**（本站纯成员不自下钻） | `membership_status=member` 且 `subgraph_ref=null` ⇒ 走既有成员点击语义（编辑器/drill），**不借自身压栈** |
| **R13-4**（多归属目的地由边类别/维度判定，不按 id 猜） | G7 禁止静默取一；`SUBGRAPH_REF.source_kind` 携带**边类别**；`subgraph_id` 可复算；全程无 id/度数兜底（G4） |

## 5. 新增错误码（append-only；`S6-9` 命名空间）

| code | 触发 | legacy 映射 | severity | i18n |
|---|---|---|---|---|
| `GRAPH_MEMBERSHIP_INCOMPLETE` | `member` 所需 ref 缺失/不可解析（含 `unavailable` 的数据源失败） | `GRAPH_INTERNAL` | warn | `graph.membership.incomplete` |
| `GRAPH_MEMBERSHIP_CONFLICT` | 多 ref 权威冲突 / 多归属不可唯一判定 | `GRAPH_INTERNAL` | warn | `graph.membership.conflict` |
| `GRAPH_SUBGRAPH_REF_INVALID` | `subgraph_ref` 的 `source_kind` 非法，或 presentation/reference/root 冒充入口 | `GRAPH_INTERNAL` | error | `graph.subgraph.ref_invalid` |
| `GRAPH_BACKEND_FIELDS_PENDING` | 权威字段**未落地**（旧后端）：显式 `PENDING_BACKEND` 状态，**不是 PASS**、**不是 error 跳过** | `GRAPH_INTERNAL` | warn | `graph.backend.fields_pending` |

- **复用既有码**：`GRAPH_EDITION_STALE`（edition 不一致，已在 S6-ADDENDUM-1 作为 legacy 目标存在，本增补只引用不新增）；
- 已有 S6/S7/S10 码一律不变；未知错误仍 `GRAPH_INTERNAL`；所有码必须带 `audit_id`；
- `PENDING_BACKEND` 语义：字段未落地时 checker/fixture 只能记 `SKIP`/`PENDING_BACKEND`，**整体 gate 保持 RED**，不得显示全绿（见 §7）。

## 6. 变更控制

- 本增补只"加字段/加码"；若改 `CLUSTER_MEMBERSHIP` / S6-1 单一真源 / 迁移 / 0.5 边界 ⇒ **重开 S6**；
- 与 `S3-ADDENDUM-4`（VM 白名单）、`S7-ADDENDUM-1`（ViewResponse）**同批生效**；
- `S6-5` 的 `rule_id?` 补正是**镜像对齐**（对齐 `S3-ADDENDUM-2`），不构成新语义；若两者再次不一致，以 S3 为法源、S6 必须同步；
- S6 身份 = 原 sha `40f12e5f…` + ADDENDUM-1/2/3/4/5。

## 7. 与 checker 的衔接（`PENDING_BACKEND` 不得算 PASS）

```text
finding.status ∈ { PASS, FAIL, PENDING_BACKEND, SKIP }
```

- **仅 `PASS` 计入通过**；`PENDING_BACKEND`/`SKIP` 必须带 `reason` / `decision_id`（如 `dec-20261126-authority-s6s7`）/ `owner` / `expiry`，且**整体 gate 保持 RED**；
- 不得用 `xfail` 代替；字段落地后必须移除 skip 并转 PASS；
- `PENDING_BACKEND` 不得作为"字段已完成"或"C-08 已关闭"的证据。
