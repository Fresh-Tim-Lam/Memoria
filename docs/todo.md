# Memoria 待办清单（整理版）

> 整理日期：2026-08-20（由原 `to-dolist.md` 与 `dicussion.md` 合并去重后按功能域归类）。
> 维护规范：[conventions/ledger-maintenance.md](conventions/ledger-maintenance.md) —— K1 真开放 / K2 代码完成·验收未闭环 / K3 待评审 / K4 已收口；证据锚必填；规则 8：体积 ≤36 KB，已收口条目按批次出表入 §10。
> 状态标记：✅ 已收口 / 🔄 进行中 / ⏳ 待做 / 💡 方向性（需再规格化）/ 🔴 Bug / ⬇️ 最低优先级。
> 2026-09-16 按规则 8 压缩至预算内：开发流水账出表（i18n 迁移明细见 [conventions/i18n.md](conventions/i18n.md) 修订记录；拆分与文档登记见 [docs-management.md](conventions/docs-management.md)；版本级变更见 [version.md §7](conventions/version.md)）；旧文末两段用户粘贴的 bug 记录按规则 8.3 归位（E22 补复现记录、新增 E23）。
> 2026-09-19 按规则 8.2 再清理（表头逐日追述与 §10.4 流水账出表；新增 §13 AG12–AG16）。
> **日期标签（2026-11-11 人指令，硬规范）**：**新建/状态变更**的 TODO 索引行状态列必须带 `📅 YYYY-MM-DD`（首次登记/首次观测日；历史证据标 `（回溯）`，不知道写 `📅 待考`，**禁止编日期**）；详情在 `docs/todo/` 附件头部「台账日期标签」块登记。规则见 [ledger-maintenance.md 规则 9](conventions/ledger-maintenance.md)。
> **索引化（2026-10-26，人批准）**：本文件是**索引**——只允许 标题 / 状态 / 一行摘要 / 详情链接；详细内容只在 `docs/todo/` 附件（活跃详情）或 `docs/design/` 归档（已收口）。**引用本文件必须用 §-锚点或任务 ID，禁止用行号**。
> **维护约定（2026-10-22，裁决 #9 固化）**：§10 归档区（§10.3 明细 / §10.4 作废存档 / **§10.5 索引表**）中的 ID **允许与正文重复**；做「编号唯一」自检时**必须排除 `## 10.` 段**（否则 §10.5 的 27 条 ✅ 索引会被误报为重复）。**活动区（§0–§9、§11–§13）内编号仍必须唯一**；**索引表不是证据** —— 证据锚与「未取证 / 下一步」一律以原条目行为准。

***

## 0. 当前进行中（焦点）

> **索引（2026-10-26）**：本表 7 项（详情 → [todo/00-focus.md](todo/00-focus.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| F1 | — | [详](todo/00-focus.md#f1) |
| F2 | — | [详](todo/00-focus.md#f2) |
| F3 | — | [详](todo/00-focus.md#f3) |
| F4 | — | [详](todo/00-focus.md#f4) |
| F5 | — | [详](todo/00-focus.md#f5) |
| F6 | — | [详](todo/00-focus.md#f6) |
| F7 | — | [详](todo/00-focus.md#f7) |

## 1. 配置窗口（合并「知识点解析」+「审核」）— 核心大项

> **索引（2026-10-26）**：本表 6 项（详情 → [todo/01-config-window.md](todo/01-config-window.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| C02 | 🔄 K1 | [详](todo/01-config-window.md#c02) |
| C03 | 🔄 K1 | [详](todo/01-config-window.md#c03) |
| C04 | 🔄 K1 | [详](todo/01-config-window.md#c04) |
| C06 | ⏳ K1 | [详](todo/01-config-window.md#c06) |
| C08 | 🔄 K1 | [详](todo/01-config-window.md#c08) |
| C10 | ✅ 已收口（2026-11-13，`63278126`） | [详](todo/01-config-window.md#c10) |

## 2. 链接系统

> **索引（2026-10-26）**：本表 4 项（详情 → [todo/02-links.md](todo/02-links.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| L01 | 🔄 K1 | [详](todo/02-links.md#l01) |
| L03 | ⏳ K1 | [详](todo/02-links.md#l03) |
| L04 | 🔴 | [详](todo/02-links.md#l04) |
| L05 | ⏳ K1 | [详](todo/02-links.md#l05) |

## 3. 检索引擎

> **索引（2026-10-26）**：本表 5 项（详情 → [todo/03-search.md](todo/03-search.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| S02 | 💡 K1 | [详](todo/03-search.md#s02) |
| S03 | ⏳ K1 | [详](todo/03-search.md#s03) |
| S04 | 🔄 K1 | [详](todo/03-search.md#s04) |
| S05 | 🔄 K1 | [详](todo/03-search.md#s05) |
| S06 | ⏳ 延后·0.7.x · 📅 2026-09-16（回溯） | [详](todo/03-search.md#s06) |

## 4. 图谱

> **索引（2026-10-26）**：本表 3 项（详情 → [todo/04-graph.md](todo/04-graph.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| G01 | 🔄 K1 | [详](todo/04-graph.md#g01) |
| G02 | 🔴 | [详](todo/04-graph.md#g02) |
| G05 | 🔄 K1 | [详](todo/04-graph.md#g05) |

## 5. 编辑器 / 富文本

> **索引（2026-10-26）**：本表 24 项（详情 → [todo/05-editor.md](todo/05-editor.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| E01 | 🔄 K1 | [详](todo/05-editor.md#e01) |
| E02 | ⏳ K1 | [详](todo/05-editor.md#e02) |
| E03 | ⏳ | [详](todo/05-editor.md#e03) |
| E06 | ⏳ | [详](todo/05-editor.md#e06) |
| E07 | ⛔ | [详](todo/05-editor.md#e07) |
| E08 | 🔴 | [详](todo/05-editor.md#e08) |
| E09 | 🔄 K1 | [详](todo/05-editor.md#e09) |
| E10 | ⏳ K1 | [详](todo/05-editor.md#e10) |
| E11 | ⏳ K1 | [详](todo/05-editor.md#e11) |
| E13 | 🔴 | [详](todo/05-editor.md#e13) |
| E14 | 🔄 K1 | [详](todo/05-editor.md#e14) |
| E18 | 🔴 K1 | [详](todo/05-editor.md#e18) |
| E20 | 🔴 K1 | [详](todo/05-editor.md#e20) |
| E22 | 🔴 K1 | [详](todo/05-editor.md#e22) |
| E23 | 🔴 K1 | [详](todo/05-editor.md#e23) |
| E24 | 🔴 K1 | [详](todo/05-editor.md#e24) |
| E31 | 🔴 K1 | [详](todo/05-editor.md#e31) |
| E33 | 🔴 K1 | [详](todo/05-editor.md#e33) |
| E34 | 🔴 K1 | [详](todo/05-editor.md#e34) |
| E35 | ✅ 已收口 · 📅 2026-11-07 | [详](todo/05-editor.md#e35) |
| E36 | ✅ 已收口 | [详](todo/05-editor.md#e36) |
| E37 | ✅ 已收口 · 📅 2026-11-09 | [详](todo/05-editor.md#e37) |
| DOC02 | — | [详](todo/05-editor.md#doc02) |
| DOC03 | — | [详](todo/05-editor.md#doc03) |

## 6. 文件树管理

> **索引（2026-10-26）**：本表 1 项（详情 → [todo/06-file-tree.md](todo/06-file-tree.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| T04 | ✅ 已收口 | [详](todo/06-file-tree.md#t04) |

## 7. 导入与媒体

> **索引（2026-10-26）**：本表 5 项（详情 → [todo/07-import-media.md](todo/07-import-media.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| I03 | 💡 K1 | [详](todo/07-import-media.md#i03) |
| I04 | 💡 K1 | [详](todo/07-import-media.md#i04) |
| I05 | ⬇️ | [详](todo/07-import-media.md#i05) |
| I06 | ⏳ 延后·0.6.x · 📅 2026-09-16（回溯） | [详](todo/07-import-media.md#i06) |
| I07 | 🔴 K1（待复现/待重新取证） · 📅 2026-09-16（回溯） | [详](todo/07-import-media.md#i07) |

## 8. 壳与发布

> **索引（2026-10-26；2026-11-11 增 P08 = 8 项）**：本表 8 项（详情 → [todo/08-shell-release.md](todo/08-shell-release.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| P01 | 🔄 K1 | [详](todo/08-shell-release.md#p01) |
| P02 | ⏳ | [详](todo/08-shell-release.md#p02) |
| P03 | 🔄 K1 | [详](todo/08-shell-release.md#p03) |
| P04 | ⏳ | [详](todo/08-shell-release.md#p04) |
| P05 | ⏳ K1 | [详](todo/08-shell-release.md#p05) |
| P06 | 🔄 K2 | [详](todo/08-shell-release.md#p06) |
| P07 | 🔄 K2 | [详](todo/08-shell-release.md#p07) |
| P08 | ⏳ K1 待实现·待 Worker 端点 · 📅 2026-11-11 | [详](todo/08-shell-release.md#p08) |

## 9. 学习产品（V2+）

> **索引（2026-10-26）**：本表 6 项（详情 → [todo/09-learning-products.md](todo/09-learning-products.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| V01 | ⏳ | [详](todo/09-learning-products.md#v01) |
| V02 | 🔄 K2 | [详](todo/09-learning-products.md#v02) |
| V03 | 💡 | [详](todo/09-learning-products.md#v03) |
| V04 | 💡 | [详](todo/09-learning-products.md#v04) |
| V05 | 💡 | [详](todo/09-learning-products.md#v05) |
| V06 | ✅ 已收口 | [详](todo/09-learning-products.md#v06) |

## 10. 已完成归档

> **格式**：本节是归档索引，按规则 8.4 从活动分区出表；一行一批次 = `| 日期 | ID 列表 | 一行汇总 | 证据锚 |`。**未收口条目不在本节**（原 §10.1 末尾的「样式笔刷·同行公式涂抹」属 K2 未收口项，已归位 §0）。

> **2026-08 ~ 2026-09-05 的 7 条早期归档索引已移出** → [design/ledger-archive-2026.md §10.7](design/ledger-archive-2026.md)（task-135 腾体积，**原文逐字**；其余批次仍见下表）。

> **2026-09-09/10 ~ 2026-09-14 的 5 条归档索引已移出** → [design/ledger-archive-2026.md §10.8](design/ledger-archive-2026.md)（2026-10-25 腾体积，**原文逐字**；其余仍见下表）。

| 日期 | ID 列表 | 一行汇总 | 证据锚 |
| --- | --- | --- | --- |
| 历史 | T01, T02, T03 | 文件树右键菜单：文件重命名/删除、空白区或文件夹右键新建文件/文件夹；重命名同步全库引用（正文 wikilink 改写、侧车 links/edges 与 pool 迁移，KP id 不随文件名变，新名冲突拒绝） | `file-tree.js`；`document.py:697-780` + `storage/path_cascade.py` |
| 历史 | E15, E16, E17 | 源码编辑器多行粘贴换行丢失修复；快照式撤销/重做（输入/Enter/合并删除/粘贴，Ctrl+Z/Y）；新建文件缺 `.md` 后缀自动补齐 | `git log -S E16` |
| 历史 | B01, B02, B03, B04, B05, B06, B07, B08, U01, U02, U03, U06, U07, U10, U11, U12 | Bug 批次全部修复；UI/UX 批次修复 | `git log -S U12` |
| 历史 | R02, R09, R18 | KB 根目录安全标记；Lexical 强化模糊搜索；SearchKernel v1.5（aux + 多模型 + 统一建议） | `services/search_kernel.py` |
| 历史 | — | 边模型升级（强/弱边 + 实线/虚线）、图谱面板拖拽宽度、3D 图谱（Three.js）、布局模式（Radial/Top-down/Free-force）、节点点击跳转 + anchor 定位 | `graph-engine.js` |
| 历史 | — | 检索量化基准：BEIR SciFact → Memoria KB（gold/minimal/skeleton 三档 profile）+ qrels；知识文件整理导入提示词 + 平面文件导入格式规范（已收编进 [import-spec.md](reference/import-spec.md) §4A/§12） | `scripts/benchmark/`；[import-spec.md](reference/import-spec.md) |
| 2026-09-15 | E19, E21, A8 | 修复批次：Mermaid 块替换后复制 `data--src-line`/`data--src-line-end`（预览范围带与源码定位恢复）；Mermaid 失败不再展示原生错误图（`suppressErrorRendering` + 空源码跳过 + 重入保护）；`locate_snippet` 终点锚 `forward_only` 漏洞（hint 未校验是否在起点之后） | `markdown-preview.js`；`vendor/mermaid.min.js`；`range/locator.py:45` |
| 2026-09-19 | G0–G5、附录指针 | §12「施工计划 · 阶段门禁」**整段收口出表**（G0 基线 / G1 验收收尾 / G2 一致性补强 / G3 调度内核 / G4 作业化 / G5 维护面收敛，结论与实测数字见证据锚）；同批删除文末「附录：已交付规范」三行指针（其事实早已在别处：A → `resources/agent-prompts/organize.zh-CN.md`、B → [import-spec.md](reference/import-spec.md) §4A、C → [import-plan.md](reference/import-plan.md) M5.3） | tag `maint-g3` / `maint-g4` / `maint-g5`；`results/g4-gate-summary-2026-09-09.json`、`results/g5-gate-summary-2026-09-10.json`；`git log -S maint-g4` |

### 10.3–10.5 明细已出表（2026-10-22 P2）

> **10.3 首轮台账对账明细** / **10.4 已废弃条目存档（AG97、AG75 原文 + 作废理由；10.4.2 = 窗口化家族 24 条，task-90）** / **10.5 §13 中 27 条 ✅ 批量出表索引** / **10.7 §10 早期归档索引（2026-08~09-05，task-135）**，均已**逐字**迁入 [design/ledger-archive-2026.md](design/ledger-archive-2026.md)；本区只保留上方批索引，原文可按标题 `grep -n` 反查。
> **10.4.1 已闭环归档（E25–E30 / E32 / DOC01，2026-10-22）**：用户复报批次 6 条（Ctrl+V 图片 / 换行滚动跟随 / 样式尾随空格 / `>` 后空格 / 英文词后空格 / Ctrl+X 重现）、E32（转化丢 `srcLine/srcLineEnd` 修复）、DOC01（台账治理）均已移出 §5.1 活动表，原文 + 证据见 [design/ledger-archive-2026.md §10.4.1](design/ledger-archive-2026.md)。**E24/E31（阻塞/待裁决）与 DOC02（残余）不在归档区。**
***

## 11. 备注 / 散记（待讨论）

> **索引（2026-10-26）**：本表 9 项（详情 → [todo/11-notes.md](todo/11-notes.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| F1 | — | [详](todo/11-notes.md#f1) |
| F2 | — | [详](todo/11-notes.md#f2) |
| F3 | — | [详](todo/11-notes.md#f3) |
| F4 | — | [详](todo/11-notes.md#f4) |
| F5 | — | [详](todo/11-notes.md#f5) |
| F6 | — | [详](todo/11-notes.md#f6) |
| F7 | — | [详](todo/11-notes.md#f7) |
| F8 | — | [详](todo/11-notes.md#f8) |
| F9 | — | [详](todo/11-notes.md#f9) |

## 12. 知识库与维护机制 · 施工总表（2026-09-09 建立）

> **索引（2026-10-26 索引化）**：本表只留索引；**详情（施工总表原文/节区注记）**→ [todo/12-build-table.md](todo/12-build-table.md)。状态事实源 = 本表；A/D/F 收口与 G 认领表归档 = [design/ledger-archive-2026.md](design/ledger-archive-2026.md) §10.6；验证方法论 = [design/maintenance-benchmark.md §9](design/maintenance-benchmark.md)。
> 统计：活跃行 **7**（B2/B3/B6/B7/B8/C4/E3）+ 门禁 **1**（GATE-1）；A/D/F 已收口出表；G 已归档；H 待裁决建议条款（见附件 #h）；遗留两处（见附件 #residual）。

| # | 任务 | 状态 | 详情 |
| --- | --- | --- | --- |
| B2 | 文件夹重命名 `dir_rename`（整树移动 + 逐文件级联） | 🔄 K2 | [详](todo/12-build-table.md#b2) |
| B3 | F2 快捷键（文件/文件夹，捕获阶段 + 仅拦可见弹窗） | 🔄 K2 | [详](todo/12-build-table.md#b3) |
| B6 | md 相对路径链接在目录重命名时自动改写 | ❌ 已知边界 | [详](todo/12-build-table.md#b6) |
| B7 | 导出知识库包（bundle） | ⏳ K3 | [详](todo/12-build-table.md#b7) |
| B8 | 构建 `build_kb` 末尾 `openFile(同路径, {skipNav:true})` 跳过 `flushDurableBar… | 🔴 K1 | [详](todo/12-build-table.md#b8) |
| GATE-1 | UI 契约门禁 `scripts/check_ui_contract.py`（新增违规红，基线 210F/60W） | ✅ 已落地 | [详](todo/12-build-table.md#ui-gate) |
| C4 | 图谱**增量更新**（增量在布局与数据层，非帧绘制；原「局部刷… | ⏳ K1 | [详](todo/12-build-table.md#c4) |
| E3 | design：export-plan / maintenance-jobs / durable-flush（草稿，2026-09-09 复核… | ⏳ K3 | [详](todo/12-build-table.md#e3) |

> 节区注记：引言/触发点约束 `#intro`｜A 一致性内核（已收口出表）`#a`｜D 渲染（已收口）`#d`｜F §2.5 开放发现 `#f`｜G 团队任务板（已归档）`#g`｜H 待裁决建议条款 `#h`｜验证机制分配 `#verify`｜§12 遗留 `#residual`

## 13. 应用内对话（Agent 面板）

> **索引（2026-10-26 索引化）**：本表只留索引（ID/主题/状态/详情）；**详情（AG 行原文 + 注记）**→ [todo/13-agent-panel.md](todo/13-agent-panel.md)。状态事实源 = 本表；历史批次叙述 = [design/agent-panel-batches.md](design/agent-panel-batches.md)。
> 统计：108 行 = 活跃索引 **54**（✅**11** / 🔄·K2 30 / 🔄 3 / ⏳**7** / 💡1 / ⚠️1 / 🔴1）+ 已归档 ✅→§10.5 **27** + 已作废 ⛔ **27**。

| ID | 主题 | 状态 | 详情 |
| --- | --- | --- | --- |
| AG01 | 引用 agent 回复内容再追问（选中某条… | 💡 | [详](todo/13-agent-panel.md#ag01) |
| AG03 | dsh M2 session-refere… | 🔄·K2 | [详](todo/13-agent-panel.md#ag03) |
| AG04 | 工具与能力包路线图（写/联网/skill/… | ⏳ | [详](todo/13-agent-panel.md#ag04) |
| AG05 | 状态栏/状态 bar（点绿/红 + 模型/… | 🔄 | [详](todo/13-agent-panel.md#ag05) |
| AG06 | UI 视觉语言对照（借 dsh 观感）：A… | 🔄 | [详](todo/13-agent-panel.md#ag06) |
| AG07 | 引用/锚点合法性（空格路径/非 md/全角… | ⏳ | [详](todo/13-agent-panel.md#ag07) |
| AG08 | 面板看不到模型 thinking ＋其展开… | 🔄·K2 | [详](todo/13-agent-panel.md#ag08) |
| AG09 | 设置里的「字号」同时控制对话面板字号 | 🔄·K2 | [详](todo/13-agent-panel.md#ag09) |
| AG10 | dock 整理：会话选择迁到左栏「历史」页… | 🔄·K2 | [详](todo/13-agent-panel.md#ag10) |
| AG11 | 流式逐行渲染（面板侧中间缓冲；代码块/公式… | 🔄·K2 | [详](todo/13-agent-panel.md#ag11) |
| AG12 | 图片渲染支持：在流式管线里渲染模型输出的图… | ⏳ | [详](todo/13-agent-panel.md#ag12) |
| AG13 | 思考不落盘 ⇒ 重载旧会话/刷新看不到历史… | ⏳ | [详](todo/13-agent-panel.md#ag13) |
| AG14 | 会话重命名（title.py 补 user… | ⏳ | [详](todo/13-agent-panel.md#ag14) |
| AG15 | 每轮 token 用量行：最后一轮助手气泡… | 🔄·K2 | [详](todo/13-agent-panel.md#ag15) |
| AG16 | 状态 bar 刷新间隔可配：设置 → 对话… | 🔄·K2 | [详](todo/13-agent-panel.md#ag16) |
| AG17 | 「生成中…Ns」下沉末条助手气泡尾 + 状… | 🔄·K2 | [详](todo/13-agent-panel.md#ag17) |
| AG18 | 「读后写守卫」+ 审批审计事件 + nev… | 🔄·K2 | [详](todo/13-agent-panel.md#ag18) |
| AG19 | delete\_file op（写面 §7 … | 🔄·K2 | [详](todo/13-agent-panel.md#ag19) |
| AG20 | 修（真机反馈）：同批「先 create\_f… | 🔄·K2 | [详](todo/13-agent-panel.md#ag20) |
| AG21 | 技能（skill）规则面落地：吃上游 pa… | 🔄·K2 | [详](todo/13-agent-panel.md#ag21) |
| AG22 | 补 move\_file op（跨目录搬整篇… | 🔄·K2 | [详](todo/13-agent-panel.md#ag22) |
| AG23 | 斜杠命令最小面（上游 interactio… | 🔄·K2 | [详](todo/13-agent-panel.md#ag23) |
| AG24 | 能力插件「声明面」落地（S1 开篇）：se… | 🔄·K2 | [详](todo/13-agent-panel.md#ag24) |
| AG25 | tool/call 落盘位次对齐上游（"先… | 🔄·K2 | [详](todo/13-agent-panel.md#ag25) |
| AG26 | skill 的 /name 用户手势补齐（… | 🔄·K2 | [详](todo/13-agent-panel.md#ag26) |
| AG27 | sidecar 结构 op 三件套 | 🔄·K2 | [详](todo/13-agent-panel.md#ag27) |
| AG28 | 修「字样式命令被当成 wikilink」（… | 🔄·K2 | [详](todo/13-agent-panel.md#ag28) |
| AG29 | 库级 op rebuild\_manifes… | 🔄·K2 | [详](todo/13-agent-panel.md#ag29) |
| AG39 | 文件树连接线第三版：折角退役、仿 Trae… | 🔄 | [详](todo/13-agent-panel.md#ag39) |
| AG56 | 回话二级折叠（只剩最后一段摘要）+ 发送区… | ⏳ | [详](todo/13-agent-panel.md#ag56) |
| AG58 | 末轮用量行"又没了"的修复（重载/重启后仍在）+ 「思考过程」小… | 🔄·K2 | [详](todo/13-agent-panel.md#ag58) |
| AG61 | **N 线插件化·第二片：样板声明 + 工具级能力闸（= 库级启停）+ … | 🔄·K2 | [详](todo/13-agent-panel.md#ag61) |
| AG62 | **N 线技能包：skill 的「内置只读根」+ 首个随包技能** **`web-researc… | 🔄·K2 | [详](todo/13-agent-panel.md#ag62) |
| AG64 | **预览池的智能替换**（评分 + 老化 + 后台预渲染的入场闸）+ 设… | 🔄·K2 | [详](todo/13-agent-panel.md#ag64) |
| AG65 | **预览池门槛可配 + 现场读数**（真机反馈跟进，AG64 的修正） | 🔄·K2 | [详](todo/13-agent-panel.md#ag65) |
| AG66 | **板块：预览渲染管线**（刷新分档 / 缓存形态 / 增量渲染 / 预测… | ⏳ | [详](todo/13-agent-panel.md#ag66) |
| AG67 | **K1'a + K1'b 落地：双重预渲染的**第二层\*\*（基于知识点的智能预… | 🔄·K2 | [详](todo/13-agent-panel.md#ag67) |
| AG68 | **真机读数判定（"静态化能否提速"）+ 命中恢复分段计时** | 🔄·K2 | [详](todo/13-agent-panel.md#ag68) |
| AG69 | **第四次～第六次真机读数归因定形 +** **`static`** **两处修正 + K2… | 🔄·K2 | [详](todo/13-agent-panel.md#ag69) |
| AG70 | **第七次真机读数：④ 没打中靶子 + 读数头条口径修正 + 预渲染… | 🔄·K2 | [详](todo/13-agent-panel.md#ag70) |
| AG89 | **读数证明"33 s 不在渲染流水线里"**（全程仅 100 ms）⇒ 把 `renderPr… | 🔄·K2 | [详](todo/13-agent-panel.md#ag89) |
| AG100 | **修「行首退格合并后预览只剩前半段」（我 AG98 引入的 AST↔DOM … | ✅ | [详](todo/13-agent-panel.md#ag100) |
| AG105 | **切模式锚点回归修复 + 输入不再"先源码后预览"**（人：「从预… | ✅ | [详](todo/13-agent-panel.md#ag105) |
| AG103 | **原生优先：预览区打字不再"每键重渲那一块"**（人指出"南辕北… | ✅ | [详](todo/13-agent-panel.md#ag103) |
| AG104 | **跳转落点二次校准**（人：「知识点跳转定位位置又不准了」） | ✅ | [详](todo/13-agent-panel.md#ag104) |
| AG102 | **按键热路径再瘦身：跳过 O(文档) 重算 + 诊断埋点默认关**（人… | ✅ | [详](todo/13-agent-panel.md#ag102) |
| AG101 | **编辑热路径瘦身：源码面板/后处理都只动改动的那几行·那一块** | ✅ | [详](todo/13-agent-panel.md#ag101) |
| AG99 | **清掉窗口化残留 + MathJax 排队回旧口径**（收尾） | ✅ | [详](todo/13-agent-panel.md#ag99) |
| AG98 | **预览区编辑一律块级提交：结构性编辑不再整篇重渲**（人指出… | ✅ | [详](todo/13-agent-panel.md#ag98) |
| AG106 | 文档资源附件（拖 PDF/Word/TXT/MD 进对话栏） | ✅ | [详](todo/13-agent-panel.md#ag106) |
| AG107 | Release 标题/双语/造价段违反已文档化规范（v0.4.7/v0.4.8 两版 + 0.5.0… | ✅ | [详](todo/13-agent-panel.md#ag107) |
| AG108 | 资产命名漂移：`-lite.zip`（v0.4.7/v0.4.8；0.5.0 撤回前用的是 canonical… | ⚠️ 留档 | [详](todo/13-agent-panel.md#ag108) |
| AG109 | JS/CSS 常量双源：contentMinPx.def（display-settings.js:25 vs agent-panel.js:224） | 🔴 K1 | [详](todo/13-agent-panel.md#ag109) |
| AG110 | agent 引用板块小 bug（人 2026-11-10 口述；2026-11-12 已复现并修复） | ✅ 已收口 · 📅 2026-11-10 | [详](todo/13-agent-panel.md#ag110) |
| — | 27 条已完成归档（§10.5） | ✅→§10.5 | [全部](todo/13-agent-panel.md#archived) |
| — | 27 条已作废/已并入（AG59/60/63/71–96 等） | ⛔ | [全部](todo/13-agent-panel.md#voided) |

> 注记（2026-10-25 task-94 K2 判定 / AG106/AG107/AG108 补录 / 2026-10-25 台账补录）→ [附件#notes](todo/13-agent-panel.md#notes)

## 14. 0.4.7 收摊计划（2026-10-25 刷新，todo-owner；交人审）

> **索引（2026-10-26）**：本表 6 项（详情 → [todo/14-plan-047.md](todo/14-plan-047.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| 1 | — | [详](todo/14-plan-047.md#1) |
| 2 | — | [详](todo/14-plan-047.md#2) |
| 3 | — | [详](todo/14-plan-047.md#3) |
| 4 | — | [详](todo/14-plan-047.md#4) |
| 5 | — | [详](todo/14-plan-047.md#5) |
| 6 | — | [详](todo/14-plan-047.md#6) |

## 15. 0.4.8 范围（2026-10-25，人已定）

> **索引（2026-10-26）**：本表 9 项（详情 → [todo/15-plan-048.md](todo/15-plan-048.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| 1 | — | [详](todo/15-plan-048.md#1) |
| 2 | — | [详](todo/15-plan-048.md#2) |
| F3 | — | [详](todo/15-plan-048.md#f3) |
| F4 | — | [详](todo/15-plan-048.md#f4) |
| F5 | — | [详](todo/15-plan-048.md#f5) |
| F6 | — | [详](todo/15-plan-048.md#f6) |
| F7 | — | [详](todo/15-plan-048.md#f7) |
| F8 | — | [详](todo/15-plan-048.md#f8) |
| F9 | — | [详](todo/15-plan-048.md#f9) |

## 16. 架构重构 S1–S5（原定 0.5.0，**已撤回** → 内容归入 0.4.7）

> **索引（2026-10-26）**：详情 → [todo/16-arch-refactor.md](todo/16-arch-refactor.md)（原文逐字）；状态事实源 = 本表。

## 17. 团队插件完善项（team-plugin / Agent Teams；2026-10-25 登记，todo-owner）

> **索引（2026-10-26）**：本表 5 项（详情 → [todo/17-team-plugin.md](todo/17-team-plugin.md)）；状态事实源 = 本表。

| 项 | 状态 | 详情 |
| --- | --- | --- |
| P0 | ⏳ 待做 | [详](todo/17-team-plugin.md#p0) |
| P1 | ⏳ 待做 | [详](todo/17-team-plugin.md#p1) |
| P2 | 🔄 | [详](todo/17-team-plugin.md#p2) |
| P3 | ⏳ 待做 | [详](todo/17-team-plugin.md#p3) |
| P4 | ⏳ 待做 | [详](todo/17-team-plugin.md#p4) |

## 18. 0.6.x 导出/导入板块（2026-10-26 人定方向；Q1/Q2/Q3 已裁决；人 2026-10-27 版本路线：导出/导入归 0.6）

> 计划全文（P0 12 项 / 4 批 / 四组矩阵验收 / 人裁决）见 [design/export-import-0.5.md](design/export-import-0.5.md) §7–§12。**Q1 都要**：两皮肤（a Memoria 只读=默认 / b 纯文本）× 两形态（单 html / 文件夹）= **四组组合都做**，正交不设限；**Q2 省电=待测**（未测不得作卖点）；**Q3 v1 只导出**、导入延后。批次：B1 内核+文件夹+a → B2 单html+多选全选 → B3 纯文本皮肤 → B4 矩阵回归；v1.1 只延后高级体验，不延后组合。

***

## 19. 人提出的想法/需求台账（2026-10-27 建档）

> 人 2026-10-26 明确要求「不要停留在记忆，要交给 todo agent 记下来」⇒ 本会话 28 条需求/想法 + 1 条补充裁决已落盘 → [todo/ideas.md](todo/ideas.md)。状态严格取值（已落地/已派发/待排期/已否决或已缩范围/待澄清），commit sha 经 `git log` 核对；新需求由 todo-owner 24h 内追加。

***

## 20. 0.5 图谱板块实现计划（2D 多层次图谱；2026-11-04 冻结后）

> **范围**：2D 多层次图谱 = S6a **I-01..I-13**，分 **B1–B6 六批**（每批独立可验收）；**DoD**：S8 的 I-05/06/07/08 **P0**（I-07 只验 2D）+ G6/G7 + S9 `GATE-RET`；**明确不做**：3D 实现（`capability=false`）、S10 agent 写、自动 semantic、跨库、时间维、图编辑器、破坏性迁移；**先 2D、3D capability=false、S10 不在 0.5**。详情（批次/写域/预估/门禁命令/风险/需人裁决/task id）→ [todo/20-multilevel-graph-0.5.md](todo/20-multilevel-graph-0.5.md)。人 2026-10-27 版本路线：0.5 = 图谱驱动的 agent 检索优化；0.6 = 导出/导入。
**任务板**：B1..B6 = task-348/349/350/351/352/353（逐批 blocked_by 串行，B6 依赖 B4+B5）。

***

## 21. 0.4.13 发布前范围与顺序（2026-11-12，todo-owner）

> 📅 2026-11-12｜**结论：0.4.13 无新增“必须开发”项**；`v0.4.12` 之后 main 已有 **20 个未发布 commit**（计划时点 17；后 +3：`e1294a11` E37/AG110 修复、`606764b1` 排队消息附件、`0b28b29a` 本计划），0.4.13 剩余工作 = **验证这些改动 + 走发版门禁**。
> **分级摘要**：必须做（发布前）= 未发布改动回归验证（targeted 已 16 passed，需全量 pytest + 真机/CDP 探针）+ 版本/notes/打包/门禁；建议修（可带）= C10（小）；**E37 已于 2026-11-12 收口（`e1294a11`，dev CDP 复测通过）**；**E35 同日收口（dev CDP 矩阵验证；代码修复 `a1810ce9` 已随 0.4.12 发布）**；**不阻塞** = C10、I07（待复现）、P08（待 Worker 端点，禁带半成品）；可延后 = I06（0.6）/ S06（0.7）/ I-35·I-36 剩余 / E35 / AG110 / §20 0.5 图谱。
> **顺序**：M1 回归（targeted+全量）→ M2 真机探针 →（可选 S1/S2）→ 版本号/notes/打包 → preflight/发布。
> 详情（分级表 / 阻塞判断 / 门禁与开发分离 / 需人裁决）→ [todo/21-plan-0413.md](todo/21-plan-0413.md)。

***

## 22. pre-0.5 规划：会话内划词追问 + 选区加到对话 + 缓存/记忆层（2026-11-15，待排期）

> 📅 2026-11-15｜**状态：待排期 / 依赖 0.5 图谱-agent 设计收口**｜人明确「这个得进 todo，得开专门的团队研讨」；**先不实现**。
> **范围**：① agent 会话内划词「追问」（旁路，不干扰主会话）；② 文本编辑器内拖拽选区「加到对话」（现有行+列 token 基础）；③ 缓存策略（复用父会话前缀 + `prefix_digest`，compaction 后允许 miss）；④ 记忆层分阶段（session DAG/父指针/内容寻址摘要 → RAG 记忆后置，RAG 结果只能在缓存前缀之后）。
> **可移植参考**（MIT；只移植概念/逻辑，不搬 client.js；Memoria 不是 DSH 插件宿主）：**首选 [dsh-treechat](https://github.com/OOOHS/dsh-treechat)**（真实分支 `session/fork` + 多级树 + 提升主会话 + 树图；其 `treechat/graph.json` 父子 session 模型可映射我们的 `session/branch` 父指针）；另 [dsh-ask-from-text](https://github.com/gbn0219/dsh-ask-from-text)（浮窗分支交互）、[dsh-selection-toolbar](https://github.com/flyhye/dsh-selection-toolbar)（引用芯片+侧边讨论分叉）、[dsh-question-tree](https://github.com/YearnCy/dsh-question-tree)（**不分支**，仅问题树索引/图视图，作反例/轻量方案）。
> **依赖事实（2026-11-15 核对）**：0.5 图谱 B1–B6（task-348..353）**已全部 completed**；**task-203（GUE）仍 in_progress** ⇒ 依赖未满足。
> **待人裁决**：侧分支默认 ephemeral 浮层 vs 持久 session；记忆层放 0.5 之前 vs 0.5 图谱/agent 设计收口之后。
> 详情（现有代码证据 / 缓存与记忆约束 / 开放决策 / 研讨最小产出）→ [todo/22-selection-followup-memory.md](todo/22-selection-followup-memory.md)。**不改 §20 图谱计划**。
***

## 23. 加载蒙版白主题首屏 bug（2026-11-15，待修）

> 📅 2026-11-15｜**状态：待修（仅登记，未改代码）**｜人报告原文：
> “bug:加载蒙版，在是白色主题的时候，加载会一闪而过黑色然后变白色但是啥都不显示，然后最小化再点开才正常显示白色样式加载蒙版”
> **现象**：白色主题下启动加载，先闪一下黑色，再变白色但什么都不显示；最小化再点开后才正常显示白色样式的加载蒙版。
> **范围**：UI 启动/加载蒙版；当前未复现、未定位，不阻塞图谱工作。
***

## 24. 跳转小窗预览渲染 / Markdown 原生引用兜底（2026-11-18，待修 + 待设计）

> 📅 2026-11-18｜**状态：待修（bug）+ 待设计（交互）｜仅登记，未改代码**｜人报告原文：
> “bug: 跳转小窗的预览使用的渲染好像和编辑区域的不完全一样，公式显示有问题；设计：markdown的原生引用格式的跳转没有用跳转小窗兜住”

> **Bug**：跳转小窗的预览渲染与编辑区域不完全一致，公式显示有问题。
> 待复现：同一段含公式的 Markdown，在编辑区与跳转小窗分别渲染，记录 DOM/公式排版差异；定位是否走了不同渲染管线。
> 验收方向：跳转小窗与编辑区共用同一 Markdown/公式渲染管线，同一文档同一公式显示一致。

> **设计**：Markdown 原生引用格式（如 `[text](https://example.com)` / `[[...]]` 等正文引用）的跳转没有被跳转小窗兜住。
> 待确认：哪些原生引用语法需要走小窗；是否覆盖内部文档链接、外部 URL、知识库锚点；点击后小窗与编辑器跳转的优先级。
> 验收方向：正文原生引用点击统一进入跳转小窗（或按明确规则分流），不再绕过兜底逻辑。

> **范围**：跳转小窗预览渲染、公式渲染、正文链接点击分流。当前未定位、未复现，不阻塞图谱工作。
***

## 25. 引用定位列 / 引用载荷未带原文（2026-11-18，待修 + 待设计）

> 📅 2026-11-18｜**状态：待修（bug）+ 待设计（载荷）｜仅登记，未改代码**｜人报告原文：
> “引用有时候有一些bug，无法定位列；引用有一些设计问题，只封装了行列号给agent，而没有把引用原内容（源码）额外发给agent，这导致agent又得重新读一下”

> **Bug**：引用有时候无法正确定位列（列号定位失败/偏移）。
> 待复现：记录失败用例的文本、引用锚点、期望列与实际列；确认是编码、换行、行内元素还是 canonical span 计算问题。
> 验收方向：引用定位稳定命中正确行列；失败时返回可诊断原因，不静默错位。

> **设计**：引用目前只把行列号封装给 agent，没有同时发送引用原内容（源码），导致 agent 需要重新读取原文。
> 待确认：载荷是否应包含引用片段原文、前后文窗口、文件/版本/锚点身份；如何控制 token 与隐私；与 canonical span 的关系。
> 验收方向：引用载荷同时携带可定位身份 + 原文片段，agent 无需二次读取即可理解引用。

> **范围**：引用定位/列号计算、引用 payload、agent 上下文。当前未定位，不阻塞图谱工作。

***

## 26. 图谱-agent §13 裁决落地（R13-1..R13-4 五层修订；2026-11-24，待排期）

> 📅 2026-11-24｜**状态：待排期（依赖 SE 定稿；未实现）**｜**只登记，不改产品代码/KB/正式设计正文**。
> **来源**：人 2026-11-24 裁决 `docs/design/multilevel-graph/BACKGROUND-STACK.md §13.4`（R13-1..R13-4；sha256 `904ddf78…`）+ `artifacts/agent/graph-agent-intent-log.md` 记录 1（`ann-mwuc1h4c`；sha256 `b4dda679…`）。
> **五层修订（均未实现，待 SE 定稿后走 S5/S3/S6/S7 修订/增补，不得静默改冻结稿）**：
> ① **S5 点击语义**：增加 `CLICK_ASSOC_NODE → ASSOC_NAV`（事务化 push 子图站；纯成员 KP→编辑器不变）；
> ② **S3/S6 呈现字段**：`membership=false` / `display_role=one_hop|association` / `subgraph_ref`；
> ③ **S7/S9 agent 可见字段**：agent 面看到 `membership/association/子图引用`，不得把关联节点当成员；
> ④ **UI 禁用态判据**：成员点击 vs association 点击分开；无子图→禁用+原因；多归属→显式选择；
> ⑤ **数据 `memberships[]` 权威源**：先补数据/门禁（S10 范畴），缺数据禁用而非猜。
> **开放项**：§13.6（禁用态视觉/文案、memberships 权威源、多关联入边、S5 修订编号/事件名）全部保留，交 SE/人裁。
> 详情（五层台账 / 硬边界 / §13.5 验收映射 / 排期建议 / 证据 sha256）→ [todo/26-graph-agent-r13-landing.md](todo/26-graph-agent-r13-landing.md)。
> **不新建实现任务**（按 Lead 指示）。

***

## 27. 图谱-agent 去补丁化与规则门禁（2026-11-25，待排期）

> 📅 2026-11-25｜**状态：待排期**｜人要求「先审计再排期重构」；**只登记，不改 src/KB/正式设计正文，不 commit，不动 `docs/example/AAA_Vocab`**。
> **审计结论**：多级图谱有 **44 项可执行补丁式问题（P0 9 / P1 22 / P2 13，artifact 口径）** + 18 处 demo id 仅注释；最危险 5 项 = root 全局边池 / leaf 用 root payload / label 当身份 / presentation 提示线绕过 `_edgeList` / destination 政策两处拼装。
> **首要动作不是改代码，而是先建统一规则 checker**：新建 `scripts/verify/check_graph_agent_rules.py` + `tests/graph/test_graph_agent_dev_rules.py`（9 条规则：RULE-NAME/SCOPE/ROLE/RETURN/NO-ID-SPECIAL/PRESENTATION/DATA-WRITE/TEST/SEMANTIC；当前 NO-ID-SPECIAL=FAIL、PRESENTATION=FAIL、NAME/SCOPE/TEST=PARTIAL），以 checker 为唯一 finding 清单，再按 **P0→P1→P2** 逐项去补丁；**禁止边审边改**。
> **验收引用**：`artifacts/agent/graph-patch-audit.md` sha256 `935eee6a…`；`artifacts/agent/graph-agent-dev-rules-v1.md` sha256 `14202fa5…`；当前基线 `pytest -q tests/graph/ui tests/graph/render` → **19 passed**（`artifacts/agent/verify/graph/visual-parity/REPORT.md:47`）+ `assoc-nav-live.json` PASS 25 checks。
> **计数口径差异（已登记待校准）**：artifact 摘要 9/22/13、§6 分类表 10/19/15、行级标签实测 10/22/12；台账按摘要 9/22/13 登记，P1 后置"计数口径统一"，不以未校准计数作验收。
> 详情（44 项分批台账 / 9 条规则门禁 / 排期边界 / 证据）→ [todo/27-graph-agent-de-patch.md](todo/27-graph-agent-de-patch.md)。**不新建任务**（任务板满）。

***

## 28. 图谱-agent 写路径实现计划（WP0–WP5；2026-11-26）

> 📅 2026-11-26｜**状态：WP0/WP1 已完成；WP2–WP5 待实现**｜依据 `dec-20261126-ancestor-reuse-mvp`、`dec-20261126-write-path-core` + `S10-ADDENDUM-1` / `S5-ADDENDUM-1` / `S6-ADDENDUM-6` + MVP 设计 `840258f4…` / 契约复核 `c308b489…`；**live KB 写仍 HOLD，先在隔离 KB 验收**；本文不写具体版本号。
> **定稿链路**：agent `propose_write`（plan-only）→ 人确认（`approval_id`，一次性/TTL/hash+edition 绑定）→ writer preflight（G1–G10）→ **backup BEFORE（先于 apply）** → staging atomic apply → verify → undo/audit；**agent 不得直写**，writer 唯一 apply/undo；失败零写入。
> **禁止**：先实现后补 checker（§27 checker-first）；无 approval/无 backup 就 apply；把 staging 当 live；写 live KB（HOLD）；改冻结稿；把"核心模块"当"解除门禁"。

| WP | 名称 / 状态 | 写域（建议；最终由 Lead 按独占写域确认） | 证据 | 依赖 | 验收 |
|---|---|---|---|---|---|
| **WP0** | decision/contract — **已完成** | `team/decisions.jsonl`；`docs/design/multilevel-graph/{S10-ADDENDUM-1,S5-ADDENDUM-1,S6-ADDENDUM-6}.md`；`artifacts/agent/graph-agent-write-path-{mvp-design,contract-review}.md` | 人裁 2 条 + 三增补；设计 `840258f4…`；复核 `c308b489…`（pass-with-conditions） | 无 | 决策可查、增补 sha 固定、复核五问结论与 R1–R8 清单在案 |
| **WP1** | checker-first RED — **已完成（checker RED 为预期；待收口）** | `scripts/verify/check_graph_agent_rules.py`；`tests/graph/test_graph_agent_dev_rules.py`；`artifacts/agent/graph-parity-tests/**` | `WRITE-PATH-CHECKER-REPORT.md` `9ccc0b29…`；`RULE-DATA-WRITE=FAIL`（`_propose_write` 仍直接落盘）；6 类 fixture / 14 variants / 14 passed；pytest 16 passed；旧 19 passed 不回归 | WP0 | checker 能抓违规（0 mismatch）；RED 真实不放宽；JSON 可复核 |
| **WP2** | propose-only — **待实现** | `src/memoria/services/agent/tools/kb.py`（提案入口）、`plan.py`、新增 proposal store、`tests/graph/curation/**` | proposal schema/不可变/REVISE 单测；dry-run **磁盘零写入**（mtime/sha）；agent apply ⇒ `GRAPH_WRITE_FORBIDDEN`；checker direct-write finding 消失 | WP1；WP0 的 `S10-ADDENDUM-1`；proposal store 契约（R1） | U-STATE/U-PATCH/U-ANCESTOR 全 PASS；proposal_id/幂等键可复算；无 apply 路径 |
| **WP3** | 人确认 / preflight — **待实现** | `src/memoria/presentation/api/ui.py`（pending/approve/preflight）、`services/agent/approvals.py`、`ui/static/app/js/plan-confirm.js`、`tests/graph/curation/**` | 确认卡（diff/risk/rollback/edition）；approval 一次性/TTL/hash+edition 绑定；G1–G10 负例矩阵；UI/CDP 证据 | WP2 | 未确认/拒绝/过期/篡改/agent 直调 approve ⇒ 零写入；G1–G10 逐项 PASS |
| **WP4** | backup-before-apply / atomic apply / undo — **待实现** | `src/memoria/services/agent/apply.py`、`backup.py`、`plan.py`、可能新增 `curation_writer.py`、`tests/graph/curation/**` | BEFORE 全量 manifest（files/root_sha）；`BACKUP_CREATED` 必先于 apply；staging 失败 live 不变；undo 逐字节 sha==BEFORE；`GRAPH_CURATION_*` 负例；隔离 KB 集成 | WP3 | 备份失败/apply 失败 ⇒ 零写入；undo 一次事务回退 PASS；edition→S9 失效断言 |
| **WP5** | audit / E2E / HOLD 解除评估 — **待实现** | `src/memoria/services/agent/audit.py`、`.memoria/agent/audit/graph/curation/` 写入器、`tests/graph/curation/**`、`artifacts/agent/verify/**` | 七类 audit 事件 + hash chain + `AUDIT-MANIFEST`；propose→approve→preflight→backup→apply→verify→undo E2E；checker 转 GREEN；HOLD 评估报告 | WP4 | audit append-only/断链 fail-closed；DoD 8 条；**live KB 写不自动放开**，HOLD 解除交 Lead/人裁 |

> **顺序/并行**：WP2 → WP3 → WP4 → WP5 **串行**（写域重叠，禁止并行）；§27 读路径可与写路径并行，但**不同文件/不同写域**；同一文件（如 `tools/kb.py`）不可两边同时改。
> **验收基线**：每包必须跑同一 checker + 定向 pytest + 隔离 KB fixture；旧 19 passed 与旧 `assoc-nav-live` 不得当当前验收；`PENDING_BACKEND/PENDING_FIELDS` 必须带 decision/owner/expiry，gate 不得宣 PASS。
> 详情（逐包范围/证据/风险/门禁命令/证据 sha）→ [artifacts/agent/graph-agent-write-path-plan-report.md](../artifacts/agent/graph-agent-write-path-plan-report.md)。**不新建任务**（任务板满）；**不改 §13/§26/§27**。

***

## 29. 0.4.19 发布前范围与顺序（PATCH，含远端发布；2026-12-16）

> 📅 2026-12-16｜**状态：规划中（未发版；版本文件仍 0.4.18）**｜人已确认 **0.4.19 为 PATCH、不进 0.5、含远端发布**；新增要求：**启动检测模型设置（未设置弹小窗）** + **API key / push / 打包泄漏审计与 `.gitignore` 补强**。
> **范围事实**：`v0.4.18..HEAD` 已有 **117 个未发布 commit**（图谱-agent 写路径 WP2–WP5、checker、权威字段/标签/导航、dev-annotator、docs）；0.4.19 若发当前 main 即包含它们（**是否携带须 Lead/人确认，见 D1**）；0.4.19 不是 0.5，0.5 图谱仍不交付。
> **新增开发**：A1 启动模型设置检测小窗（`agent_get_config` 的 `base_url`/`has_key`，首屏后每进程一次、不阻塞、不泄密钥）；A2 密钥审计与 `.gitignore` 补强（当前 `config/agent.json` 已忽略且不在 git 历史；0.4.18 lite zip 过 FORMAT-GATE E 项；补 `config/*.json`、`.env`、`*.key/*.pem` 等兜底 + push 前 staged/tracked 扫描 + 13 个已知 `sk-` 误报白名单）。
> **§12/§13 核对**：§13 活跃 54（✅11 / K2 30 / 🔄3 / ⏳7 / 💡1 / ⚠️1 / 🔴1）+ 归档 27 + 作废 27；§13 无未索引化（守卫 WARN 仅 §23/§25）；**§13 无 0.4.19 阻塞项**。§12 活跃 7（B2/B3/B6/B7/B8/C4/E3）+ **GATE-1** `scripts/check_ui_contract.py`；§12 不是发版门禁清单（门禁以 `release_preflight.py` + 0.4.11 checklist/历次 record 为准），不把 §12 开放项当 0.4.19 开发。
> **0.4.18 已带走（勿重排）**：splash 单一可见蒙层（`app.css` + `tests/test_splash_animation.py` 18 passed）；0.4.17/16 rail、0.4.15 自动更新、0.4.14 C10、0.4.13 蒙层/长会话/E37/AG110 均已发布；**P08 与 0.5 图谱仍未交付**；0.4.18 **缺 release-record**（流程缺口，0.4.19 必写 record）。
> **远端实测（2026-12-16）**：`git ls-remote --tags origin v0.4.19` 空、本地 `v0.4.19` 空、`0.4.19-notes.md` 不存在、版本文件 0.4.18 ⇒ pre 条件当前满足（发版前重查）。
> **详情（117 commits 组成 / 密钥审计细项 / 启动小窗设计 / 全部门禁命令 / 回滚表 / D1–D5）** → [artifacts/agent/release-0.4.19-plan.md](../artifacts/agent/release-0.4.19-plan.md)。

| 阶段 | 项 | 状态/动作 | 验收/门禁 |
|---|---|---|---|
| 0 | 范围冻结（D1） | Lead/人确认 0.4.19 是否携带 117 commits + 写路径；确认 A1/A2 | 决策记录；§29 更新 |
| 1 | A1 启动模型设置小窗 | 待实现（agent-arch + UI + i18n） | 未配置→弹一次；已配置/环境变量→不弹；不阻塞/不泄 key；CDP + 定向测试；`check_ui_contract.py` 不新增违规 |
| 1 | A2 密钥审计/.gitignore | 待补强（Lead + release-manager + verifier） | `.gitignore` 兜底；push 前扫描（白名单 13 误报）；full+lite zip FORMAT-GATE E 项 PASS；红/绿自证；不打印 key |
| 1 | A3 未发布内容验证 | 待验证（各 Owner + verifier） | **全量 pytest** + 写路径隔离 KB E2E + `check_graph_agent_rules.py --all` GREEN（当前写路径 RED 不得带进发布）+ 旧 19 passed 不回归 + `assoc-nav-live` 当前 HEAD |
| 1 | A4 notes/record | 待写（release-manager/Lead） | 标题严格 `Memoria v0.4.19`；EN→ZH；双语造价段；known debts（P08/0.5）；record 含资产 sha/门禁/回滚 |
| 2 | 版本三查 | Lead（L4） | `__version__.py`/`version.md §1`/`Package/VERSION` = 0.4.19 |
| 2 | preflight + 打包 | Lead | `--phase pre --offline`/联网 pre → `build_release.cmd --no-clean` → full/lite zip → manifest/format gate（E 项）→ 资产 sha 记录 |
| 3 | 远端发布 | github-ops（唯一远程写） | 仅显式路径提交（禁 `git add -A`/不卷 AAA_Vocab）；tag `v0.4.19`；上传窗口规则；Release 非 draft；`--phase post` + `--verify-published` **9/9**；旧 tag 不移动 |
| 4 | 回滚/收尾 | Lead/release-manager/todo-owner | 发版前写回滚预案（未 push：删本地 tag+reset；已 push：删远端 tag/Release+恢复 0.4.18+notes 标撤回）；record 落盘；§29 收口 |

**需人/Lead 裁决**：D1 0.4.19 是否携带 117 commits/写路径；D2 小窗未设置判据（`base_url`/`has_key`；无 key 本地端点如 Ollama 是否支持、`稍后` 是否仅本次）；D3 `.gitignore` 范围与 push 前扫描脚本是否本版落地；D4 是否补 0.4.18 追溯 record；D5 live KB 写 HOLD 本版不解除。

***

## 30. 0.4.20 发布前范围与顺序（PATCH：仅修 frameless 启动死锁；2026-12-16）

> 📅 2026-12-16｜**状态：规划中（未发版；版本文件仍 0.4.19）**｜用户已确认 **0.4.20（PATCH，含远端发布）**，修复 0.4.19 黑屏；**只修 frameless 启动死锁，不夹带图谱革命/写路径新变更**。
> **范围**：`v0.4.19..HEAD` 仅 `85e25fbb`（`fix(shell): dispatch frameless setup to UI thread`，`pywebview.py` + `tests/test_pywebview_shell.py`）+ `abd61d71`/`baa678b3`（0.4.19 release docs）。0.4.20 代码 = `85e25fbb`；其余为版本/notes/record 文档。**不做**图谱革命、写路径新变更/live KB 写入、模型小窗/密钥新功能、0.5/P08、其他修复（不夹带）。
> **黑屏根因**：`pywebview.start(func)` 后台线程 `_post_launch` 直接调 `_apply_frameless_native`，跨线程操作 WinForms 原生窗口（MinMaxBox/subclass/SetWindowLongW/SetWindowPos）⇒ 主 UI 线程死锁（`Responding=False`、`IsHungAppWindow=True`）；`base_url=""`/模型配置/前端 dialog 均非根因（`backend-diagnosis.md` `0e9c5966…`）。
> **修复**：后台不再直接改原生窗口；`_dispatch_frameless_to_ui` 用 `BeginInvoke` 投递到 UI 线程；超时 5s/投递或回调/步骤异常 ⇒ fail-open 恢复原生标题栏、不阻塞启动；`frameless-ok.txt` 留痕；`tests/test_pywebview_shell.py` 6 条（`FINAL-BLACK-SCREEN-FIX.md` `184ca591…`）。真机隔离：`Responding=True`、非黑屏、小窗可见、稍后/重启正常（保存/去设置未重复点击，由 0.4.19 model-setup 27 PASS 覆盖）。
> **验证**：`full-pytest-after-fix.log` → **2397 passed / 8 skipped / 1 warning**（250.86s；0.4.19 为 2391/8，+6 shell 回归）；`test_pywebview_shell.py` 6 passed；相关 49 passed。
> **当前时点**：版本 0.4.19；本地 `v0.4.20` 空；`0.4.20-notes.md` 不存在；**远端 tag 本次 `ls-remote` 失败（exit 128，连接重置）⇒ 未确认，发版前必须重查**；若远端已存在 ⇒ 停止不覆盖。
> **0.4.19 已带走（勿重复/不夹带）**：启动模型设置小窗、密钥/`.gitignore` 审计补强、图谱-agent 写路径（隔离 KB）、图谱权威/导航/展示修复（119 commits）；known debts：live KB HOLD、0.5 未交付、P08 未实现；0.4.20 不解决这些，notes 保留披露。
> **详情（根因/修复/门禁命令/回滚表/0.4.19 已带走项/证据 sha）** → [artifacts/agent/release-0.4.20-plan.md](../artifacts/agent/release-0.4.20-plan.md)。

| 阶段 | 项 | 状态/动作 | 验收/门禁 |
|---|---|---|---|
| 0 | 范围冻结 | 确认 0.4.20 = `85e25fbb` + release docs；无其他 src/test 变更 | `v0.4.19..HEAD` 清单；显式路径提交（禁 `git add -A`/不卷 AAA_Vocab） |
| 1 | 黑屏修复验证 | 待复跑：`test_pywebview_shell.py` 6 passed；全量 `pytest -q` 2397/8；`py_compile` | 全绿证据日志；无新增失败；修复不改 JS/交互 |
| 1 | 真机隔离复验 | 待做：`base_url=""` + `MEMORIA_FRAMELESS=1` + 非真实 key；0.4.20 构建 | `Responding=True`；非黑屏；小窗可见；稍后/重启正常；`frameless-ok.txt`；截图 |
| 2 | 版本三查/notes | Lead（L4）+ release-manager | `__version__.py`/`version.md §1`/`Package/VERSION` = 0.4.20；`0.4.20-notes.md` 标题严格 `Memoria v0.4.20`、EN→ZH、双语造价段、黑屏事故/范围/known debts |
| 2 | 打包/门禁 | Lead | `build_release.cmd --no-clean` → full/lite zip → manifest → format gate（E 项）→ `check_release_secrets.py --mode all` → 资产 sha 记录 |
| 2 | preflight + 远端 tag | Lead + github-ops | `--phase pre --offline`/联网 pre；**重跑 `git ls-remote --tags origin v0.4.20` 必须为空**；`v0.4.19`/`v0.4.18` 不移动 |
| 3 | 远端发布 | github-ops（唯一远程写） | tag `v0.4.20`；full+lite 上传（Asia/Shanghai 窗口规则）；Release 非 draft 标题/正文=notes；`--phase post` + `--verify-published` **9/9** |
| 4 | 回滚/收尾 | Lead/release-manager/todo-owner | 发版前写回滚（未 push：删本地 tag/恢复 0.4.19/revert；已 push：删远端 tag/Release/资产+revert+恢复 0.4.19+notes 标撤回）；写 `0.4.20-release-record.md`；§30 收口 |

> **远端 tag 预检备注**：本次审计（2026-12-16 19:07 左右）`git ls-remote --tags origin v0.4.20` 因网络 `curl 28` 失败（exit 128），**不等于"远端不存在"**；发版前必须联网重查；存在则停。
> **回滚原则**：0.4.20 无 schema/数据迁移，KB 不变；回滚仅回退应用与版本；live KB 写 HOLD 不受影响；0.4.19 资产保留可回退；任何撤回先人授权、由 github-ops 执行远程删除、普通 `git revert` 不强推。
