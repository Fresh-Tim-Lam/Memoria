# 27. 图谱-agent 去补丁化与规则门禁（2026-11-25，待排期）

> 📅 首次登记: 2026-11-25｜**状态：待排期**｜人要求「先审计再排期重构」；**只登记，不改 src/KB/正式设计正文，不 commit，不动 `docs/example/AAA_Vocab`**。
> **结论先行**：多级图谱当前有 **44 项可执行补丁式问题（P0 9 / P1 22 / P2 13，artifact 口径）** + 18 处 demo id 仅注释；**首要动作不是改代码，而是先建统一规则 checker**（`scripts/verify/check_graph_agent_rules.py` + `tests/graph/test_graph_agent_dev_rules.py`），再按 P0→P1→P2 逐项去补丁；**禁止边审边改**。
> **来源/证据（sha256 已核）**：
> - `artifacts/agent/graph-patch-audit.md` → `935eee6a0cbb70e636dc4fff56d9c7a10f3e4bb7e53ae94b9595c1e447923b53`
> - `artifacts/agent/graph-agent-dev-rules-v1.md` → `14202fa56954368bf731e9a8e4b8c8426974eb8bd5a51d51c9803b434a9f4152`
> - 当前基线：`pytest -q tests/graph/ui tests/graph/render` → **19 passed**（`artifacts/agent/verify/graph/visual-parity/REPORT.md:47`）；真机 `assoc-nav-live.json` PASS 25 checks。

## 1. 审计结论（artifact 摘要，只读）

- 范围：`app.js`、`graph-multilevel/{renderer-adapter,nav-controller,mount,canonical,render-scene}.js`。
- **没有可执行的"具体节点 id/组 id 等值特判"残留**（A 类 18 处全部是注释/demo 说明；历史 `=== "node-002"`、`group:demo:L0_1` 已在 rev57 移除）。
- 真正"打补丁"集中在 5 个机制原因（最危险 5 项）：
  1. **P0** `multilevelReferenceComponent` 用 **root 全局 nodes/edges**（跨站污染）；
  2. **P0** `enterMultilevelNode` 仍用 **root payload edge/node 组装 leaf**（leaf 内容可被深层站注入）；
  3. **P0** `_containerLabels` 用 **label 字符串当身份**去重；
  4. **P0** presentation 结构提示线**绕过 `_edgeList`**（第二套视觉权威）；
  5. **P0** destination 政策在 **nodeClick / enterMultilevelNode 两个入口各自拼装**。

## 2. 44 项台账（按优先级分批）

> 完整逐项 file:line 见 `graph-patch-audit.md §2–§5`（本台账不重抄 44 行，避免双事实源）；此处登记**批次与门禁**。

| 批次 | 优先级 | 数量（artifact 口径） | 说明 | 处理顺序 |
|---|---|---|---|---|
| 第 1 批 | **P0** | **9** | 见 artifact §2–§5 逐项 file:line；含最危险 5 项中全部 P0（行级标签实测为 10，见 §2.2 差异） | **先 checker 基线 → 逐项修 → 每项配静态+真机 fixture** |
| 第 2 批 | **P1** | **22** | 同 artifact；行级标签实测为 22 | P0 全绿后 |
| 第 3 批 | **P2** | **13**（另 18 处 demo id 注释） | 同 artifact；行级标签实测为 12（+18 注释） | 随手清理，勿单独开大改 |
| 合计 | — | **44** | 审计分类 G 12 / N 13 / S 19（§6 表） | — |

### 2.1 P0 必做（9 项，artifact 口径）

- **G 类（全局池/站作用域）**：root 全局池参与当前站身份/leaf 组装（`multilevelReferenceComponent`、leaf 组装等）；
- **N 类（字符串身份）**：label/name 当身份（`_containerLabels`、名称兜底等）；
- **S 类（patch 式开关）**：destination 两处拼装、presentation link 绕过 `_edgeList`、entry 状态动作式改写等。

### 2.2 计数口径差异（必须校准，登记为 P1 审计缺陷）

artifact 内部三处数字不一致：

| 口径 | P0 | P1 | P2 | 合计 |
|---|---|---|---|---|
| 摘要（文首） | **9** | **22** | **13** | 44 |
| §6 分类表 | 10 | 19 | 15 | 44 |
| 行级标签实测（本轮统计） | 10 | 22 | 12 | 44 |

> **处置**：台账**按 artifact 摘要 / Lead 口径 9/22/13 登记**；同时把「计数口径统一」列为 **P1 审计后置项**（审计方重算并回写 artifact，不改本表数字直到 artifact 更新）。**不得**用未校准计数作为"已完成 44 项"的验收依据。

## 3. 规则门禁（先建 checker）

来源：`graph-agent-dev-rules-v1.md`（9 条规则，当前状态为**只读观察，不是验收结论**）：

| Rule | 当前状态 | 关键缺口 |
|---|---|---|
| RULE-NAME | **PARTIAL** | canonical 已有，仍有 `return id` 兜底 |
| RULE-SCOPE | **PARTIAL** | 边池已 station-scoped；`root_native` 仍借 root presentation |
| RULE-ROLE | **PASS** | `multilevelNodeRole`/roles |
| RULE-RETURN | **PASS** | `multilevelHollowFor` |
| **RULE-NO-ID-SPECIAL** | **FAIL** | `/^LL$/` 标题特例仍在（历史 node-002 特例） |
| **RULE-PRESENTATION** | **FAIL** | `multilevelStationMemberships` 仍从 presentation groups 取 |
| RULE-DATA-WRITE | **PASS** | B6 只读；curation 由 writer 执行 |
| RULE-TEST | **PARTIAL** | 静态测试已有；统一 checker/注册表未建 |
| RULE-SEMANTIC | **PASS** | 三类型/contain_kind；A 走 `E_relation(D)` |

**门禁动作（第 0 步，先于任何去补丁）**：

1. 新建 `scripts/verify/check_graph_agent_rules.py`：对 9 条规则做统一静态机检（RULE-TEST：静态 + 真机 fixture 双轨；`--json` 输出 finding 清单）；
2. 新建 `tests/graph/test_graph_agent_dev_rules.py`：把 checker 作为 pytest 门禁（当前 19 passed 基线之上只增不减）；
3. 以 checker 输出为**唯一 finding 清单**，逐项 P0→P1→P2 去补丁；**禁止"边审边改"**：先审计定稿 + checker 基线，再按批次改实现；
4. 每个补丁必须带：Rule ID + U/R13 条款引用 + 静态断言 + 真机 fixture（`assoc-nav-live` 增 check）+ 19 passed 基线不回归；
5. DoD：checker **0 finding**（或明确豁免）、规则矩阵全 PASS、`pytest -q tests/graph/ui tests/graph/render` ≥19 passed、`assoc-nav-live` 全 PASS。

## 4. 排期与边界

```
第 0 步（先做）：统一 checker + pytest 门禁（不修业务逻辑）
第 1 批：P0 9 项（逐项修，每项过 checker + live fixture）
第 2 批：P1 22 项（含"计数口径统一"审计后置项）
第 3 批：P2 13 项 + 18 处注释清理
状态：待排期；未实现；任务板满，不新建任务
```

**硬边界**：
- 不改 `src/**`、不改 KB、不改正式设计正文（S0–S10/vision/BACKGROUND-STACK 冻结稿）；
- 不动 `docs/example/AAA_Vocab`；
- 不 commit；本次只登记台账。

## 5. 验收引用（实现后）

- 两份 artifact sha（见文首）为审计事实源；checker 输出 + pytest + `assoc-nav-live.json` 为门禁证据；
- 当前基线：`pytest -q tests/graph/ui tests/graph/render` → **19 passed**（visual-parity REPORT:47）；`assoc-nav-live.json` PASS 25 checks；
- "44 项全清"的验收必须以**校准后的 checker 0 finding** 为准，不以本台账数字为准。

## 6. 证据身份

```
artifacts/agent/graph-patch-audit.md            sha256 935eee6a0cbb70e636dc4fff56d9c7a10f3e4bb7e53ae94b9595c1e447923b53
artifacts/agent/graph-agent-dev-rules-v1.md     sha256 14202fa56954368bf731e9a8e4b8c8426974eb8bd5a51d51c9803b434a9f4152
artifacts/agent/verify/graph/visual-parity/REPORT.md  （19 passed 基线来源，L47）
artifacts/agent/verify/graph/assoc-nav-live.json      （真机 25 checks PASS）
```
