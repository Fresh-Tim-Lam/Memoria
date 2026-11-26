# S6 增补 6（S6-ADDENDUM-6）：写路径 `GRAPH_CURATION_*` 错误码扩展（proposal 生命周期 / 审批 / 备份 / apply / 审计）

> **性质**：S6 变更控制允许的「**加失败码**」修订（`S6-contract-v1.md` §6：加 schema 字段/失败码 ⇒ S6 修订 + 决策）；**不重开 S6**——不改 S6-1（单一真源）、S6-8（存储/审计）、S6-9（命名空间）、S6-10（迁移）、S6-12（0.5 边界）。
> **依据**：S6-9（`GRAPH_*` canonical + legacy 映射）；`S6-ADDENDUM-2`（`GRAPH_CURATION_*` 既有 5 码）；`S10-ADDENDUM-1`（写路径门禁 G1–G10 与状态机）；人裁 `dec-20261126-write-path-core`；`artifacts/agent/graph-agent-write-path-mvp-design.md`（`840258f4…`）§9；`artifacts/agent/graph-agent-write-path-todo-audit.md`（`adb309d5…`）§5。
> **状态**：S6 身份仍为 `40f12e5f…` + ADDENDUM-1/2/3/4/5/6；**不重开 S6**。

## 1. 新增错误码（append-only，8 个）

| code | 触发 | legacy 映射 | severity | i18n |
|---|---|---|---|---|
| `GRAPH_CURATION_INPUT_INVALID` | proposal schema/字段/取值非法（含 `objects` 结构、`type` 非三值、超 `limits`） | `GRAPH_INTERNAL` | error | `graph.curation.input_invalid` |
| `GRAPH_CURATION_PROPOSAL_EXPIRED` | proposal/approval 超 TTL，或批准后 live edition 变化导致失效（`EXPIRED`） | `GRAPH_EDITION_STALE` | warn | `graph.curation.proposal_expired` |
| `GRAPH_CURATION_APPROVAL_INVALID` | approval 缺失/已被使用/签名或绑定失效 | `GRAPH_CURATION_APPROVAL_REQUIRED` | error | `graph.curation.approval_invalid` |
| `GRAPH_CURATION_APPROVAL_STALE` | approval 绑定的 `proposal_sha256`/`expected_edition`/TTL 与当前不匹配 | `GRAPH_EDITION_STALE` | warn | `graph.curation.approval_stale` |
| `GRAPH_CURATION_BACKUP_FAILED` | BEFORE 备份/manifest 生成或校验失败（含空间不足、原子落位失败） | `GRAPH_INTERNAL` | error | `graph.curation.backup_failed` |
| `GRAPH_CURATION_APPLY_FAILED` | staging/atomic apply 失败（**零写入**） | `GRAPH_INTERNAL` | error | `graph.curation.apply_failed` |
| `GRAPH_CURATION_AUDIT_FAILED` | audit sink 不可写 / 事件链初始化或追加失败（**fail-closed**：不得继续或宣称成功） | `GRAPH_INTERNAL` | error | `graph.curation.audit_failed` |
| `GRAPH_CURATION_TARGET_INVALID` | 目标路径/对象/`station_identity` 非法（含试图持久化 station/nav、KB 外路径、写 presentation） | `GRAPH_WRITE_FORBIDDEN` | error | `graph.curation.target_invalid` |

## 2. 复用既有码（**不重复定义**）

| code | 本增补中的用途 |
|---|---|
| `GRAPH_WRITE_FORBIDDEN` | agent/未授权角色尝试 apply/undo/approve（S6-ADDENDUM-2 既有） |
| `GRAPH_CURATION_APPROVAL_REQUIRED` | 无批准即 apply（既有） |
| `GRAPH_EDITION_STALE` | `expected_edition != live edition`（S6-ADDENDUM-1 已作为 legacy 目标存在） |
| `GRAPH_CURATION_CONFLICT` | `before_sha256` 与当前对象冲突（既有） |
| `GRAPH_CURATION_ROLLBACK_FAILED` | undo 复原断言失败（既有） |
| `GRAPH_CURATION_BUDGET_EXCEEDED` / `GRAPH_CURATION_PRIVACY_REJECTED` | proposal 超预算 / 含 PII 或正文越界（既有） |

## 3. 命名与契约约束

- 全部使用 **S6 `GRAPH_*` canonical**；**禁止** `S10_*` 新命名空间（R-S10-2）；
- 未知错误仍 `GRAPH_INTERNAL`；每个响应必须带 `audit_id`；
- **不得**用本表以外的新码表达写路径失败（需新增码时按 S6 §6 再走增补）；
- `severity` 语义：`error` = 事务失败/不可继续；`warn` = 可重取（如过期/CAS 失配后重新提案）。

## 4. 机检

1. 8 个新码可用且与既有 27 码**无重名**；
2. 每码有 legacy 映射、`severity`、i18n key；
3. 写路径失败路径（G1–G10）逐门禁可映射到本表码，**无静默 no-op**；
4. `GRAPH_CURATION_AUDIT_FAILED` 出现时，不得同时返回成功结果；
5. append-only：本增补只加码，不删/不改既有码语义。

## 5. 变更控制

- 本增补只扩错误码表；**删码/改码语义**（如把 `GRAPH_EDITION_STALE` 含义改写）⇒ **重开 S6**；
- S6 身份 = 原 sha `40f12e5f…` + ADDENDUM-1/2/3/4/5/6。
