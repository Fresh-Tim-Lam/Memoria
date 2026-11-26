# S7 增补 1（S7-ADDENDUM-1）：`ViewResponse.nodes[]` 权威字段（`membership_status` / `membership_ref` / `subgraph_ref`）与 cluster 级命名分离

> **性质**：S7 变更控制允许的「**加字段**」修订（`S7-agent-v1.md` §6：加工具/字段/错误码 ⇒ S7 修订 + 决策）；**不重开 S7**（不改只读边界 S7-1、不改引用契约 S7-7、不改写权限 S7-6）。
> **依据**：`BACKGROUND-STACK.md` §13 R13-1..R13-4（人裁决）+ **§13.4 Agent 层**（"agent 面必须能看到 membership=false/association/子图引用，避免把关联节点当成员引用或计数"）+ §13.7（须引用条款 ID）；`FRONTEND-EXPERIENCE-STANDARD.md` FE-N-9 / FE-E-3；S7-2 / S7-10 / S7-11；**`S6-ADDENDUM-4`**（字段语义与门禁）；人裁 **`dec-20261126-authority-s6s7`**。
> **状态**：S7 身份仍为 `70dd8748…` + ADDENDUM-1；**不重开 S7**。

## 1. 变更：`ViewResponse.nodes[]` 追加三个只读字段

```text
ViewResponse.nodes[] = {
  ...S7-2 原字段（id/kind/label/...）...,
  membership_status: "member" | "non_member" | "unknown" | "unavailable",   // 必填
  membership_ref: MEMBERSHIP_REF[],                                        // 0..N，可空数组
  subgraph_ref: SUBGRAPH_REF | null                                        // 必填键；无权威入口为 null
}
```

- 字段语义、枚举、`MEMBERSHIP_REF` / `SUBGRAPH_REF` 结构、完整性门禁 **全部以 `S6-ADDENDUM-4` §2 为准**（本增补不重复定义，避免双事实源）；
- `nodes[]` 仍只含**当前响应可见**的节点；`edges[]` **仍只含 `presence=shown`**（S7-2 不变）；
- `subgraph_ref` 在 agent 面为**完整结构**（含 `source_kind`/`reason_code`/`edition_sha`），供 agent 判断"有没有权威入口"；**不含自由文本 destination**。

### 1.1 顶层 `meta` 增补（可选但建议同批）

```text
ViewResponse.meta = {
  ...,
  backend_fields_edition?: sha256,                 // 字段由哪个 edition 计算
  backend_fields_state?: "complete" | "partial" | "PENDING_BACKEND",
  membership_histogram?: { [status]: count }        // 计数；不进 VM、不进渲染
}
```

- `PENDING_BACKEND` = 权威字段**未落地**（旧后端）；此时 `nodes[]` 可能缺三字段，agent 必须按缺失处理，**不得**当"无成员"或"可导航"。

## 2. cluster 级命名分离（**本节为 C14 的落地条款**）

| 载体 | 层级 / 语义 | 本增补的态度 |
|---|---|---|
| `ViewResponse.clusters[]` = `{cluster_id, run_id, cluster_key, label, member_count, coverage}` | **cluster 级**摘要（S7-2 原定义） | **完全不变**；不得承载 station 成员 |
| `ViewResponse.memberships[]`（S7-10 既有） | **cluster membership**（`cluster_id/cluster_key/run_id`） | **完全不变**；**仅**表簇归属，**不得**混入 station 级语义 |
| `ViewResponse.nodes[].membership_ref[]`（本增补） | **station 级**归属引用 | 新增；与上面两者**命名与语义均分离** |

**硬规则**：
1. 三类载体**不得同名字段交叉填充**（例：不得把 station ref 放进 `clusters[]`/`memberships[]`；不得把 `cluster_id` 塞进 `membership_ref` 并标 `member`）；
2. `membership_ref.source_kind="cluster_run"` 时**只**表簇归属，`membership_status` **不得**为 `member`（最多 `unknown` + `degraded_reason=cluster_only`）；
3. `clusters[]`/`memberships[]` **不得**用于 station 成员计数（R13-1：关联挂接节点不参与成员/簇/覆盖/引用统计）。

## 3. agent 可见性与只读边界（不变项的显式重申）

- `subgraph_ref` 是**只读导航引用**：agent **不得**据此写 KB、不得自行 push 导航、不得把它当写授权；`membership_status=member` 且 `subgraph_ref=null` 时（**R13-3 纯成员**），agent 也不得"借该节点自身再下钻"；
- agent 写仍 **`GRAPH_WRITE_FORBIDDEN`**（S7-1/S7-6 不变）；
- 不返回原始文件正文/quote 全文（既有 `graph_resolve_ref` 的 bounded excerpt 除外，S7-7 不变）；
- **不把 presentation 字段交给 agent**：`presentation.groups/links/subgraph_nodes`、`demo-groups.json` 一律不出现在响应中，也不得作为任何字段的来源（FE-E-3 / RULE-PRESENTATION）。

## 4. 缺失 / 未知 / 冲突的响应语义（与 S7-11 对齐）

| 状态 | 响应表现 | agent 侧处置 |
|---|---|---|
| 三字段缺失（旧后端） | `meta.backend_fields_state="PENDING_BACKEND"` | 按缺失处理；不得判成员、不得导航；`SKIP(PENDING_BACKEND)` |
| `membership_status="unknown"` | 可带 `degraded_reason`（`cluster_only` / `partial_refs`） | **不计入**成员统计；不得推断为 member |
| `membership_status="unavailable"` | 配 `GRAPH_EDITION_STALE`/`GRAPH_MEMBERSHIP_INCOMPLETE` | fail-visible；不得降级成"无成员"静默通过 |
| `subgraph_ref=null` | 键存在、值为 `null` | 无权威入口：禁用/仅预览；**不造 empty leaf**（R13-2） |
| 多 ref 冲突 | `membership_status="unknown"` + `GRAPH_MEMBERSHIP_CONFLICT` | 显式多归属/禁用；**禁止静默挑一个**（R13-4） |

> `unknown ≠ 无关系`（S7-11 原文精神）；缺失不得被当作 `non_member` 或 `member` 的默认值。

## 5. 机检

1. `nodes[]` 三字段存在（`PENDING_BACKEND` 下允许整体缺失并置 `meta.backend_fields_state`）；
2. `edges[]` 仍**只** `presence=shown`；
3. `clusters[]` / `memberships[]` 结构与语义**未被改写**，且不含 station 级字段；
4. `membership_ref.kp_id` 与承载节点一致；`stable_key` 唯一；`edition_sha` 与响应一致；
5. `source_kind ∉ {presentation, demo, group, subgraph_nodes, root_global}`；
6. `subgraph_ref.source_kind ∈ {extend, contain, membership}`；`reference` 不产生入口；
7. agent 无写工具；`GRAPH_WRITE_FORBIDDEN` 可达；响应用例不得把 presentation 字段交给 agent。

## 6. 变更控制

- 本增补只"加字段 + 明确命名分离"；若改 **S7-1 只读边界**、**S7-7 引用契约**、**S7-6 写权限**，或把 `memberships[]` 重定义为 station 级 ⇒ **重开 S7**；
- 与 `S6-ADDENDUM-4` 同批生效；与 `S3-ADDENDUM-4`（VM 只读标记）互不替代（VM 精简形态 vs agent 完整结构）；
- S7 身份 = 原 sha `70dd8748…` + ADDENDUM-1。

## 7. 与 R13-1..R13-4 的对应

| 条款 | agent 面的落地 |
|---|---|
| **R13-1**（关联挂接一跳不是本图谱成员） | `nodes[].membership_status=non_member` 使 agent **不可**把该节点计入成员/簇/覆盖/引用统计（§2 硬规则 3、§4） |
| **R13-2**（点击→所在知识子图；无可判定子图 ⇒ 禁用） | `subgraph_ref=null` ⇒ agent 必须按"无权威入口"处理，**不得**自行构造 leaf 或压栈（§3、§4） |
| **R13-3**（本站纯成员不自下钻） | `member` + `subgraph_ref=null` ⇒ agent 不得借该节点自身再下钻（§3） |
| **R13-4**（目的地由边类别/维度判定，不按 id 猜） | 冲突时 `membership_status=unknown` + `GRAPH_MEMBERSHIP_CONFLICT`；`source_kind` 携带类别；**禁止**用 id/度数/出现与否推断（§4、§5-4/5） |

