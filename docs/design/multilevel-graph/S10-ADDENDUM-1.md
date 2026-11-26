# S10 增补 1（S10-ADDENDUM-1）：写路径契约（proposal / 审批 / preflight / backup / apply / verify / undo / audit）

> **性质**：S10 变更控制允许的「**加字段**」修订（`S10-kp-v1.md` §6：加字段/指标/阈值 ⇒ S10 修订 + 决策）；**不重开 S10**——不改 S10-1/2（KP 定义）与 S10-4（语义边语义），也不改 S10-6 的**写边界**语义（agent 只 propose、产品 writer apply、人确认、失败零写入）；本增补只把已裁决的写路径**细化到可实现、可机检**。
> **依据**：人裁 **`dec-20261126-write-path-core`**（2026-11-26，R1：链路顺序、backup 先于 apply、live KB 仍 HOLD、writer 唯一 apply/undo、三件套齐全前不解除 HOLD）；`dec-20261126-kb-write-s10`（追认 S10 propose-only 为写路径权威；旧 `dec-20261102-5f71d1da` 在该通路 superseded）；S10-6 / S10-8 / S10-11 / R-S10-3；S6-1（事实源）、S6-8（审计/缓存）、S6-9（`GRAPH_*`）；`artifacts/agent/graph-agent-write-path-todo-audit.md`（`adb309d5…`）；`artifacts/agent/graph-agent-write-path-mvp-design.md`（`840258f4…`）；`artifacts/agent/graph-agent-write-path-contract-review.md`（`c308b489…`）；intent-log **记录 28**。
> **状态**：S10 身份仍为 `a5db0f1c…` + 本增补；**不重开 S10**。

## 0. 与既有条款的边界（先说清"没变什么"）

| 不变项 | 说明 |
|---|---|
| **agent 只 propose** | agent **无**写 API、无 apply/undo 权限（S10-1/R-S10-3/S7-1/S7-6 不变）；agent 尝试 apply ⇒ `GRAPH_WRITE_FORBIDDEN` |
| **writer 唯一执行者** | 只有产品 curation writer 可 `preflight/backup/apply/verify/undo`（`dec-20261126-write-path-core`） |
| **人确认是硬前置** | 无 `approval_id` 不得 apply（S10-6/S10-11 不变） |
| **失败零写入** | 任一门禁失败 ⇒ KB 不变（S10-6 不变） |
| **写边界不变** | 不写 sidecar 簇/run、不写 membership 事实（D-3/S0-7）、不写正文以外的新事实源（S6-1） |
| **live KB 仍 HOLD** | 先隔离 KB 验收；backup/undo/audit 三件套齐全前不解除（决策原文） |

## 1. 写路径链（**顺序是规范性的**）

```text
propose_write → 人确认(approval) → preflight → backup → atomic apply → verify → audit
                                                                    ↘ undo/redo（事后，人请求）
```

- **audit 贯穿全程**（proposal/approval/preflight/apply/verify/undo/refused/failed 每一阶段都有事件）；
- **backup 必须先于 apply**：`dec-20261126-write-path-core` 明确"用户原始顺序 `apply→backup` 经安全复核后本人批准修正为 **backup 先于 apply**"。先 apply 后 backup 会使 undo 无可复原的 BEFORE 状态，**直接破坏"失败零写入/可回滚"**；
- `preflight` 与 `verify` 为**独立阶段**（不得并入 apply）：
  - `preflight` = 只读检查（G1–G10，见 §5），**零写入**；
  - `verify` = apply 后断言（postconditions/`validate_kb`/edition/graph/cache），失败 ⇒ `ROLLED_BACK`。

## 2. 状态（append-only 增补，不改既有状态语义）

```text
IDLE → PROPOSED → APPROVED → PREFLIGHT_OK → BACKUP_OK → STAGING_APPLYING → APPLIED → VERIFIED
         │            │            │             │              └→ APPLY_FAILED（零写入/复原）
         │            │            └────────────→ EXPIRED        APPLIED/VERIFIED → UNDOING → UNDONE
         │            └────────────────────────→ EXPIRED/CANCELLED
         └→ REJECTED / CANCELLED / SUPERSEDED
```

- **不可变**：proposal 一经 `PROPOSED` 不可改写；修改 = 新 `proposal_id` + `supersedes`，旧 proposal 标 `SUPERSEDED`；
- **一次 approval**：`approval_id` 使用后失效；**不可跨 edition 复用**；
- **状态只追加审计**，不得回退（唯一例外：`UNDO` 到上一个 committed edition）；
- `EXPIRED` 触发：approval TTL 到期 **或** live edition 在批准后变化。

## 3. 七项规范（A10-1..A10-7）

### A10-1 `propose_write` 载荷（plan-only，零写入）

```text
PROPOSE_WRITE {
  proposal_id: string,            // 由 writer 分配或 agent 提供后由 writer 规范化
  schema_version: "curation-proposal/v1",
  origin: "agent",
  kb_id: string,
  expected_edition: sha256,       // CAS 基准（S10-8）
  objects: [ KP_PROPOSAL | EDGE_PROPOSAL | CURATION_PROPOSAL ],
  rationale: string,
  evidence: [ { kind, ref, sha256?, quote? } ],
  risk: { level: "low"|"medium"|"high", notes: string[] },
  rollback_plan: { strategy: "undo_step", backup_required: true, notes: string[] },
  postconditions: [ { assert: string, expect: string } ],
  target?: { station_identity?: object },   // 仅祖先复用验收输入，**绝不进 KB**
  limits: { max_objects, max_bytes }
}
```

- **plan-only**：proposal 阶段**磁盘零写入**（M1/M2；验收断言 mtime/sha 不变）；
- `objects[]` 元素字段按 S10-2（KP：`kp_id/title/alias/summary/file/range/section_ref/tags/evidence/confidence/status`）与 S10-4（边：`type ∈ {contain,reference,extend}`，**禁 `type=semantic`**）；
- 大小/安全限制见 `limits`；超限 ⇒ `GRAPH_CURATION_BUDGET_EXCEEDED`（既有码）。

### A10-2 proposal store（**过程数据，不是事实源**）

```text
<kb>/.memoria/agent/proposals/graph/<proposal_id>/
  proposal.json      # 不可变；与 approval 绑定的 sha 基准
  status.json        # 状态机当前态（只追加历史到 audit）
```

- **定位**：`.memoria/agent/**` 属产品管理的**过程数据**（可删、可重建、**不登记为事实源**，AGENTS.md §1）；**不得**写入 sidecar/正文；
- **不可变**：`proposal.json` 写入后不得修改；修订只能新 proposal（`supersedes`）；
- **幂等**：同 `proposal_id` 重复提交 ⇒ 返回既有 proposal（不产生第二份副作用）；
- **生命周期**：`PROPOSED` 起算 TTL（默认 24h，可配）；`APPROVED` 后 TTL 内且 edition 未变才可进 preflight；超期 ⇒ `EXPIRED` + `GRAPH_CURATION_PROPOSAL_EXPIRED`；
- **清理**：已终态 proposal 可 GC（保守 30 天），但**其 audit 事件永不删除**。

### A10-3 人确认（approval）

```text
APPROVAL {
  approval_id: string,
  proposal_id: string,
  proposal_sha256: sha256,        // 绑定：任一字节变化即失效
  expected_edition: sha256,       // 绑定：edition 变即失效
  approved_by: string,            // 人类操作者身份
  approved_at: ISO-8601,
  ttl_s: integer,
  decision_id?: string            // 若由决策驱动的批量批准（可选）
}
```

- 人必须在**查看 diff/risk/rollback 后**批准（UI/CLI 约束）；`REJECT` 必填 reason；
- 无 approval / approval 已用 / 签名失效 ⇒ `GRAPH_CURATION_APPROVAL_INVALID`；
- hash/edition/TTL 不匹配 ⇒ `GRAPH_CURATION_APPROVAL_STALE`；
- **拒绝/超时/过期 ⇒ 零写入**（S10-11；M3 验收）。

### A10-4 `WritePlan`（writer 内部计划，apply 的唯一输入）

```text
APPLY-PLAN {
  txid: string,
  proposal_id, proposal_sha256, approval_id,
  edition_before: sha256, edition_expected_after: sha256,
  ops: [ { rel_path, op: "create"|"update"|"delete", before_sha256|null, after_sha256,
           patch_kind: "full_file"|"byte_range", patch_ref } ],
  preconditions: [ { gate: "G1".."G10", result: "ok" } ],
  backup_ref: string,             // 必须先于 apply 存在
  verify: { postconditions, commands: [ "validate_kb", "graph_audit" ] },
  writer: { id, tool_version }
}
```

- `ops` 必须与 proposal 的 diff **逐字节一致**；不一致 ⇒ 拒绝（G7）；
- **apply 只按 `APPLY-PLAN` 执行**；不允许 apply 期再生成新 op。

### A10-5 backup 清单（**先于 apply**；物理隔离）

**位置（canonical）**：KB **之外**的产品配置目录（与写入目标物理隔离，避免同一文件系统故障同时毁掉事实与备份）：

```text
<backup_root>/<txid>/
  BEFORE/                    # 逐字节复制的事实层快照（*.md + .memoria/sidecars/** + manifest.yaml）
  BEFORE-manifest.json
  proposal.json  approval.json  APPLY-PLAN.json
  journal.json               # 每文件 pre-image（见下）
  AFTER-manifest.json        # apply 成功后写
  APPLY-OUTPUT.json
  audit.jsonl                # 本事务事件副本（真正 sink 仍 append-only 主链）
  RECOVERY.json              # 中断/失败时的恢复指引
```

```jsonc
// BEFORE-manifest.json（最小必查字段）
{ "schema": "curation-backup/v1", "transaction_id": "tx_…", "kb_id": "…",
  "edition_before": "<sha>", "proposal_id": "…", "proposal_sha256": "<sha>", "approval_id": "…",
  "created_at": "…", "writer": {"id":"…","tool_version":"…"}, "root_sha256": "<sha>",
  "files": [ {"path":"one-node.md","size":1234,"sha256":"<pre>","backup_path":"BEFORE/one-node.md"} ],
  "file_count": 37, "total_bytes": 123456 }

// journal.json（逐文件 pre-image，供 undo 断言）
{ "v":1, "txid":"…", "files":[ {"rel_path":"docs/a.md","existed":true,"sha256":"<pre>","bytes":1234} ] }
```

- **原子落位**：批次目录 tmp→rename；
- **失败即不写**：备份/manifest 任一失败 ⇒ `GRAPH_CURATION_BACKUP_FAILED`，**不进入 apply**；
- `files[].sha256` 必须与 live pre-image **逐字节一致**（否则 G6 失败）。

### A10-6 undo / redo 断言（fail-closed）

- 前置：**必须有 `AFTER-manifest.json`（post-image）**才允许 undo；缺失 ⇒ `GRAPH_CURATION_ROLLBACK_FAILED`（不得"尽力猜"）；
- **undo 断言**：受影响文件 sha **`==` `journal.json` 的 pre-image sha（逐字节）**；不满足 ⇒ `GRAPH_CURATION_ROLLBACK_FAILED` 并**停止**（不得继续后续写）；
- **redo 断言**：`==` `AFTER-manifest.json` 的 post-image sha；
- 前置：无后续已提交事务、backup 完整、锁可用；
- undo/redo 各产生审计事件；**审计只追加**，不以删除/改写表达回滚。

### A10-7 audit schema（append-only，贯穿全链）

**事件类型**：`graph/write_proposed`、`graph/write_approved`、`graph/write_rejected`、`graph/write_expired`、`graph/write_preflight_failed`、`graph/write_backup_failed`、`graph/write_applied`、`graph/write_verified`、`graph/write_verify_failed`、`graph/write_failed`、`graph/write_undone`、`graph/write_redo`、`graph/write_refused`。

```jsonc
{ "event": "graph/write_applied", "ts": "<ISO-8601>", "seq": 123, "txid": "…",
  "proposal_id": "…", "approval_id": "…", "decision_id": "…", "actor": "writer",
  "edition_before": "<sha>", "edition_after": "<sha>",
  "files": [ {"rel_path":"docs/a.md","sha_before":"<sha>","sha_after":"<sha>","op":"update"} ],
  "audit_id": "aud-…", "result": "ok" }
```

- **存储**：`.memoria/agent/audit/graph/curation/`（S6-8：append-only、不 GC）；`seq` 单调；
- **禁止**：写入正文/PII/密钥；删除或改写历史事件；
- **audit 是 apply 的必要条件**：sink 初始化失败 ⇒ 不 apply（G9）；apply 后写失败 ⇒ 整个事务判失败（`GRAPH_CURATION_AUDIT_FAILED`）；
- **可回放**：`txid`/`approval_id`/`proposal_id` 全链可关联；每个 refused/failed 也有事件。

## 4. 前置门禁（G1–G10，apply 前按序检查；任一失败 ⇒ 零写入）

| # | Gate | 检查 |
|---|---|---|
| G1 | proposal | 存在、`status=PROPOSED→APPROVED`、`proposal_sha256` 未被篡改、schema 版本受支持 |
| G2 | approval | 未使用、未过期、签名有效、绑定 proposal hash + expected edition |
| G3 | edition/CAS | `expected_edition == live edition`；所有 `before_sha256` 匹配（否则 `GRAPH_EDITION_STALE`/`GRAPH_CURATION_CONFLICT`） |
| G4 | role | 调用者是产品 curation writer（非 agent/UI 进程/临时脚本）；`curated_by` 可追溯 |
| G5 | lock | 同 KB 无活跃事务；独占锁 + PID/心跳 |
| G6 | backup | 备份目录可写/空间足够；BEFORE 全量清单校验通过（sha/字节）；manifest 可复算 |
| G7 | staging/dry-run | staging 副本应用 patch 并重建；`validate_kb`/graph audit/pending/line_hint 通过；diff 与 proposal 一致 |
| G8 | policy | 无 `station_identity_touched`、无 `type=semantic`、无 presentation 入口、无 `label` 违规、无未授权的 KB 外路径 |
| G9 | audit | audit sink 可写；初始化 tx 事件；失败 ⇒ 不 apply |
| G10 | recovery | 无未完成事务/未清理 lock；存在则先恢复/报告，不得继续 |

- 失败语义：**KB 原样不变** + 结构化 `GRAPH_*` + audit `APPLY_ABORTED`；
- **不允许**"先写一部分再看"；**不允许**把 staging 当 live。

## 5. 范围外（MVP 明确不做）

1. **membership 写入**（S0-7/D-3：不可写 sidecar；需 S10/S0-7 重开）；
2. `type=semantic` 永久禁止；`label=semantic` 在裁决/实现前不写（S6-ADDENDUM-5）；
3. 自动确认 / 批量自动 apply / 无人值守写；
4. sidecar 写入；`demo-groups`/`subgraph_nodes` 当成员权威写入；
5. 多库/跨库写、远端写（GitHub）；
6. 0.5 新功能（S10-12：S10 不在 0.5）；
7. 前端批量编辑 UI（只做最小计划确认卡接线）；
8. **live KB 写入**（仍 HOLD；先隔离 KB 验收）。

## 6. 机检

1. `propose_write` 阶段**零写入**（mtime/sha 断言）；
2. agent 直调 apply/undo API ⇒ `GRAPH_WRITE_FORBIDDEN`；
3. 无 `approval_id` 或 approval 已用/过期 ⇒ 零写入；
4. **`backup` 完成前不存在任何 `ops` 写入**（顺序断言：backup 时间戳 < apply 时间戳）；
5. `journal.json`/`BEFORE-manifest.json` 的 `sha256` 与 live pre-image 逐字节一致；
6. 失败/中断后 KB 与 pre-image **逐字节一致**（零写入断言）；
7. undo 后 `sha == pre-image`；redo 后 `sha == post-image`；
8. audit：事件类型齐、`seq` 单调、append-only、无正文/PII、`txid` 可回放；
9. edition 变 ⇒ S9 失效 / S2 新 run 的断言通过（S10-8）；
10. 全部事件带 `audit_id`；未知错误 `GRAPH_INTERNAL`。

## 7. 变更控制

- 本增补为**加法**（字段/状态/事件/门禁细化）：加字段/指标/阈值 ⇒ S10 修订 + 决策；
- 若**删/改** S10-1/2（KP 定义）、S10-4（语义边语义）、S10-6（写边界：propose-only/人确认/失败零写入）⇒ **重开 S10**；
- 新错误码见 `S6-ADDENDUM-6`；不得使用 `S10_*` 命名空间（R-S10-2）；
- S10 身份 = 原 sha `a5db0f1c…` + 本增补。
