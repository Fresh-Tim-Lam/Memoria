# 26. 图谱-agent §13 裁决落地（R13-1..R13-4 五层修订；2026-11-24，待排期）

> 📅 首次登记: 2026-11-24｜**状态：待排期（依赖 SE 定稿；未实现）**。
> **性质**：登记 2026-11-24 人裁决（`BACKGROUND-STACK.md §13`）中 §13.4 要求的**五层修订**为正式待办；**不改产品代码 / 不改 KB / 不改正式设计正文**。
> **来源**：
> - 人裁决与修订需求：`docs/design/multilevel-graph/BACKGROUND-STACK.md` **§13.4（L402–L410）**，条款 R13-1..R13-4（§13.2）、验收 §13.5、未决 §13.6；文件 sha256 `904ddf78…`；
> - 首条意图记录：`artifacts/agent/graph-agent-intent-log.md` **记录 1（`ann-mwuc1h4c`，2026-11-24）**（sha256 `b4dda679…`），其中 §5 为实现对齐基线（只读观察，非验收结论）；
> - 批注原文：`artifacts/demo-kb/l0x-assoc-live/.memoria/dev-annotations.jsonl` 第 3 行（sha256 `41b86e99…`）。
> **关联**：§13 规定实现落地时须在 S5/S3/S6/S7 各自修订/增补中引用 R13-1..R13-4 条款 ID，不得只在代码里"顺手改"（§13.7）。

## 1. 待办台账（五层修订，均未实现）

| # | 层 | 现状/冲突（§13.4 摘要） | 需要的修订 | 依赖/状态 |
|---|---|---|---|---|
| L1 | **S5 点击语义** | `S5-nav-v1.md#S5-3` 只有 `kp→编辑器` / `cluster→drill`，无 association 一跳节点的导航路径 | 增加点击分支/事件（如 `CLICK_ASSOC_NODE → ASSOC_NAV`），事务化 push 子图站；**保持纯成员 KP→编辑器不变**；属 S5 修订/增补，**不静默改冻结稿** | 待 SE 定稿（事件名/编号 §13.6-4 仍开放）；**未实现** |
| L2 | **S3/S6 呈现字段** | VM 白名单现仅 `role:"member"`；association 一跳节点是 Admission/Presentation 的展示角色 | Admission/Presentation 明确 `one_hop`/`association` 标记与 `membership=false`（或等价字段）；不得把 association 节点伪装成 member；涉及字段需 **S3/S6 增补**（含 `display_role`、`subgraph_ref`） | 待 SE 定稿；**未实现** |
| L3 | **S7/S9 agent 可见字段** | `ViewResponse`/候选可能把展示节点当成员交给 agent | agent 面必须能看到 `membership=false`/`association`/子图引用，避免把关联节点当本图谱成员引用或计数（S7-2/S7-10 字段扩展；S9 candidate 同步） | 待 SE 定稿；**未实现** |
| L4 | **UI 禁用态判据** | 当前 dev 用 `subgraph_nodes`/reference 分量等混合判据（§12.4 末） | 以 R13-1..R13-4 统一：成员点击 vs association 点击分开；**无子图→禁用+原因**；多归属→显式选择；不得用 `extend` 边本身代替"成员/子图"判定 | 待 UI 设计（禁用态视觉/文案见 §13.6-1）+ SE 定稿；**未实现** |
| L5 | **数据 `memberships[]` 权威源** | `memberships[]` 不一定完整 | 先补 `memberships[]`/`subgraph_ref` 数据（**S10 范畴**），再实现 R13-4；缺数据时**禁用而非猜**；明确权威源（sidecar/索引/呈现派生）与完整性门禁 | 归 S10/S9 讨论（§13.6-2）；**未实现** |

## 2. 硬边界（本轮登记不改）

- **不改产品代码**（`src/**`、`app.js` 等）；**不改 KB**（`artifacts/demo-kb/**`、`.memoria/**`）；
- **不改正式设计正文**（`S3/S4/S5/S6/S7` 冻结稿及 ADDENDUM 均不动；实现前走对应修订/增补）；
- **不静默改冻结稿**；S5 修订编号/事件名（`ASSOC_NAV` 等）与 S3/S6/S7 字段增补**须 SE 定稿后再实现**（§13.6-4）；
- 本文只登记需求与依赖，**不新建实现任务**（按 Lead 指示）。

## 3. 验收映射（实现后按 §13.5 机检；当前未实现）

§13.5 的 6 条验收全部待实现方补齐（意图记录 §5 仅有只读基线，不是验收）：

1. `node-011` 在 `L0_1` 层显示时 `membership=false`（或等价），不进簇成员/成员计数/本图谱统计；进统计即 FAIL；
2. 点击 `node-011`：push 它自己的知识子图站；不在当前站原地 drill；无子图显示禁用原因，不压栈、不造空 leaf；
3. 点击当前站纯成员（如 `node-002`/簇）：走既有成员点击语义，stack 不变（除既有 cluster drill 规则）；
4. 多归属 fixture：同一节点经 association 与 hierarchy/reference 两条路径/维度到达，目的地按边类别+dimension 唯一确定；仍不唯一时显式选择，不静默挑一个；
5. 重复点击同一节点不叠层；bridge/ghost/Back 仍可逐层返回；
6. 任何情况下不得按节点 id/度数猜目的地（代码审查 + 负例 fixture 各一条）。

## 4. 未决/待确认（保留 §13.6 全部开放项）

1. association 一跳节点"无知识子图"时禁用态的具体视觉/文案（需 UI 设计）；是否允许"仅预览"仍待裁决；
2. `memberships[]` 的权威来源（sidecar/索引/呈现派生）与完整性门禁归 S10/S9；
3. §11.3 "多条关联入边保留全部端点还是仅本次路径"仍开放；R13-4 只解决目的地判定；
4. S5 修订编号/事件名（`ASSOC_NAV` 等）与 S3/S6 字段增补需 **SE 定稿**后再实现。

## 5. 排期建议（待 Lead/人裁）

```
依赖：SE 定稿（S5 修订编号/事件名 + S3/S6/S7 字段增补）
  → 设计修订（S5/S3/S6/S7 各自修订/增补，引用 R13-1..R13-4）
  → 实现 + §13.5 机检 fixture
  → 与 0.5 图谱/agent 排期协调（本项是 §13 裁决落地，不等于 0.5 全量）
状态：待排期；未实现；不新建任务
```

## 6. 证据身份

```
docs/design/multilevel-graph/BACKGROUND-STACK.md            sha256 904ddf7896ed6cd805f9ca68406f06a5bec0e9acd793d26e945b5f933fe2644e
artifacts/agent/graph-agent-intent-log.md                   sha256 b4dda679fbfd2fab9339a8539006ca41781bc5b23f6d59887c9c12112cfff1bd
artifacts/demo-kb/l0x-assoc-live/.memoria/dev-annotations.jsonl  sha256 41b86e999e44c3a20bc78a8e502cd06ea3faa8aec53226b7f540e0e18f22c3a4
```

> 注：意图日志记录的 BACKGROUND-STACK sha256（`904ddf78…`）与当前文件一致；批注 jsonl 的整文件 sha（`41b86e99…`）与日志一致。
