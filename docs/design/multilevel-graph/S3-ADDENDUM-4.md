# S3 增补 4（S3-ADDENDUM-4）：`VM_NODE.membership_status?` / `subgraph_ref?`（只读权威标记）

> **性质**：S3 白名单字段追加（与 `S3-ADDENDUM-1`（节点 `presence?/rule_id?`）、`S3-ADDENDUM-2`（边 `rule_id?`）同型：**只加字段，不改语义/枚举/结构契约**）。
> **依据**：`BACKGROUND-STACK.md` §13 R13-1..R13-4（2026-11-24 人裁决）；§13.4（呈现层修订需求）；`FRONTEND-EXPERIENCE-STANDARD.md` FE-N-9 / FE-E-3；S3-12（VM 白名单）；S6-ADDENDUM-4（字段语义与完整性门禁）；人裁 `dec-20261126-authority-s6s7`（"membership_status / membership_ref / subgraph_ref 进入 schema 与 VM contract"）。
> **状态**：S3 身份仍为 `0ca4ea0e…` + ADDENDUM-1/2/3/4；**不重开 S3**。

## 1. 变更

`VM_NODE` 白名单追加两个**只读**字段：

```
membership_status?: "member" | "non_member" | "unknown" | "unavailable"
subgraph_ref?: { subgraph_id: string, source_kind: "extend" | "contain" | "membership" } | null
```

- 二者均为 **S4 取景/派生结果的可解释标记**，**不是事实**（不写 sidecar、不写 manifest、不写正文，D-3 不变）；
- 与 `S3-ADDENDUM-1` 的 `presence?/rule_id?` 同性质：**只表达"为什么/是什么状态"，不改变节点事实**（`id/kind/label` 不变）。

### 1.1 `membership_status?` 取值语义

| 值 | 含义 | 前端/Resolver |
|---|---|---|
| `member` | 有**权威 station 级归属证据**（`contain(structural)` 派生 / 同站 level 归属 / 未来 S10 权威记录）覆盖当前 `(level, view_family, dimension)` | 可作成员依据（计数、簇归属、统计） |
| `non_member` | **确定不是**当前站成员（典型：仅由 `extend` 关联挂接出现的 one-hop 节点，R13-1） | **不计入**成员/簇/覆盖/引用统计；点击走 R13-2 路径 |
| `unknown` | **无可判定权威源**（含 `partial` refs，`degraded_reason=partial_refs`） | fail-closed：不计入成员统计；resolver 只能 `preview_only/blocked` |
| `unavailable` | 数据源/edition 不可用、解析失败 | fail-visible（`GRAPH_EDITION_STALE` 等），不得降级为"无成员" |

> **`unknown ≠ non_member`**：前者是"判不了"，后者是"判定了不是"。S7-11「unknown ≠ 无关系」同义。

### 1.2 `subgraph_ref?` 三态（必须区分）

| 形态 | 含义 | 前端 |
|---|---|---|
| 省略（无键） | **字段未计算**（旧后端 / `PENDING_BACKEND`） | `SKIP(PENDING_BACKEND)` 或禁用；**不得**导航 |
| `null` | **已计算且无权威入口** | 禁用 + 原因（`no_authoritative_subgraph_entry`）；**不造空 leaf**、不硬压栈 |
| `{subgraph_id, source_kind}` | 有权威入口 | 可导航（具体动作归 S5）；`subgraph_id` 为**稳定可复算身份** |

- `subgraph_id = sha256(canonical(level_id, view_family_id, dimension_id, source_kind, source_id))`（复算式见 S6-ADDENDUM-4 §2.3）；
- **只含身份与类别**：不含 destination/route/entry/action、不含 evidence 结构、不含 edition（edition 在响应顶层）；
- `source_kind ∈ {extend, contain, membership}`；**`reference` 永不产生 `subgraph_ref`**（C-08 / 记录 18 / FE-N-9 rule 3）。

## 2. 明确不做（防止越界）

1. **不新增 `display_role`**：展示角色（`member/one_hop/association/bridge_return`）属 **Presentation 派生**（§13.4），不进 VM。
2. **不扩 `role` 枚举**：`VM_NODE.role` 仍恒为 `"member"`（S3-1 / S3-2）。把 `one_hop` 写进 `role` = 改 S3-1 语义 ⇒ 必须重开 S3，本条拒绝该路径。
3. **不新增 `kind`**：仍 `{kp, cluster}`（S3-1）。
4. **不放导航状态**：hover、station 栈、多归属选择项、click destination 一律不得进 VM（S0-9 / S3-12 / S5-12）。
5. **不放度量**：不进 `metrics`；成员计数仍用既有 `member_count`（S3-12）。
6. **不改变白名单其余字段**：`data_edge_ids` 仍仅审计、**Renderer 禁读**（R-S3-9，不变）。

## 3. 取值来源（唯一合法路径）

- 只允许来自 **AdmissionResult / ViewResponse 的同一份派生结果**（S6-ADDENDUM-4），即 `Admission → VM` 单向投影；
- **禁止**从 `presentation.groups` / `demo-groups.json` / `presentation.subgraph_nodes` / 节点 `id` / 度数 / "是否出现在画布上" 推导（FE-E-3 / FE-N-9 rule 4 / RULE-NO-ID-SPECIAL / S0-11 #10/#13）；
- 无权威 ⇒ `unknown` 或 `null`，**不得补默认值**。

## 4. 机检

1. 白名单：`VM_NODE` 只多出 `membership_status` / `subgraph_ref`；
2. 枚举：`membership_status ∈ {member, non_member, unknown, unavailable}`；`subgraph_ref` 三态合法（省略 / null / `{subgraph_id, source_kind}`）；
3. 不变项：`role == "member"`、`kind ∈ {kp, cluster}`、无 `display_role`/`destination`/`hover`/`metrics`；
4. 取值纪律：`unknown`/`null` 时若响应称"可成员/可导航" ⇒ FAIL；出现 presentation 来源 ⇒ FAIL；
5. Renderer：不得读取 `subgraph_ref` 做导航（导航归 S5），不得读 `data_edge_ids`。

## 5. 与 R13 的对照

| 条款 | 本增补如何满足 |
|---|---|
| **R13-1**（关联挂接节点非成员） | `membership_status=non_member` 使其**可区分**且不计入统计（替代"按出现与否猜"） |
| **R13-2**（点击→所在知识子图；无子图禁用） | `subgraph_ref=null` ⇒ 禁用 + 原因，**不造空 leaf** |
| **R13-3**（纯成员不自下钻） | `membership_status=member` 且 `subgraph_ref=null` ⇒ 走既有成员点击（编辑器/drill），不借自身压栈 |
| **R13-4**（目的地由边类别/维度判定，不按 id 猜） | `subgraph_ref.source_kind` 携带**类别**；`subgraph_id` 可复算；无 id/度数兜底 |

## 6. 变更控制

- 本增补**只加字段**；若未来要改 `membership_status` 枚举范围、改变三态语义、或把这些字段用于导航权威，须**重开 S3/S5**（按 S3 主规则与 S0-9/S5-12）；
- 与 `S6-ADDENDUM-4`（字段语义/门禁）**必须同批生效**；`S6-5` 镜像需同步（见 S6-ADDENDUM-4 §3）；
- S3 身份 = 原 sha `0ca4ea0e…` + ADDENDUM-1/2/3/4。
