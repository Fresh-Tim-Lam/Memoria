# Memoria 版本规范

> **用途**：定义版本号格式、唯一事实源、一致性约束与升级流程，使源码、构建产物、UI 显示三处版本统一且可追踪。
> **目标读者**：项目负责人（用户）与 AI Agent（凡涉及版本变更或打包必读）。
> **关联文档**：[meta-rules.md](./meta-rules.md)（规范书写元规则）；[directory-organization.md](./directory-organization.md)（目录组织）。

## 1. 当前版本

| 项 | 值 |
|----|----|
| 当前版本 | **0.4.20** |
| 说明 | 当前发布候选 = **0.4.20**（2026-12-16；tag v0.4.20 待发布）；最近已发布 = **0.4.19**（2026-12-16，tag v0.4.19，存在 frameless 启动死锁，已由 0.4.20 修复）；**版本路线（人 2026-10-27 裁）：0.5.x = 图谱驱动的 agent 检索优化（大知识库上下文 / 缓存命中）；0.6.x = 导出 / 导入板块**；0.5.0 曾发布后撤回，见 §2 0.x 约定 |
| 版本阶段 | 0.x（未稳定，接口可变更） |
| 版本类型 | SemVer：`MAJOR.MINOR.PATCH` |

## 2. 版本号格式与递增规则

格式：`MAJOR.MINOR.PATCH`（必要时 `-prerelease`）。

| 位 | 何时递增 | 示例 |
|----|---------|------|
| MAJOR | 破坏性重构（不兼容） | 1.0.0 → 2.0.0 |
| MINOR | **架构级 / 范式级变更**（见下方 0.x 约定） | 0.3.0 → 0.4.0 |
| PATCH | 其余一切：新增能力、功能批次、缺陷修复、文档/治理 | 0.4.7 → 0.4.8 → 0.4.9 |

### 0.x 阶段约定（**人 2026-10-25 裁决，硬规则**）

> **MINOR 位只给「架构级 / 范式级」变更，其余全部走 PATCH。**

判据（必须满足，不是"感觉重要"）：
```
MINOR = 执行载体 / 架构范式 / 外部契约形态发生根本变化
        例：0.3.0 → 0.4.0 = 引入 DSH 作为执行载体
        （人 2026-10-25 原话：「上一次从 0.3-0.4 是我加入了 dsh」）
PATCH = 其余全部
        例：0.4.7 收摊六项 / 0.4.8 修 P1 + KG 调研 /
            agent 能力架构 S1–S5（粒度读、写安全、MCP 薄绑定、扩展点、trace）
            —— 都是能力增量，不是范式变更 ⇒ 归 0.4.x
```
**反面实例（写在这里防止重犯）**：`0.5.0` 曾把 S1–S5「agent 能力架构重构」当成 MINOR 发布，
**经人裁决撤回**（S1–S5 是能力增量，不是范式变更）⇒ 内容归档进 **0.4.7**（代码实际随该版发布）。
**教训**：容易把「工作量大」误当成「版本大」——**版本的量级看变更性质，不看工作量**。

**判断不准时**：宁可 PATCH（后续随时可再用 MINOR），不要膨胀 MINOR（撤回成本远高于重发）。

## 3. 唯一事实源（Single Source of Truth）

版本号**只定义在一处**：

```
src/memoria/__version__.py
    __version__ = "0.2.0"
```

升级版本 = 只改这一个文件。

## 4. 版本一致性约束

| 文件 | 要求 | 强制方式 |
|------|------|---------|
| `src/memoria/__version__.py` | 唯一事实源 | — |
| `pyproject.toml` `[project].dynamic = ["version"]` | 通过 `[tool.setuptools.dynamic] version = {attr = "memoria.__version__.__version__"}` 从 `__version__.py` **动态读取**，无需人工同步 | setuptools 打包时自动解析 |

> 早期版本曾硬编码 `pyproject.toml [project].version` 并由 `packaging/build.py` 校验一致性（不一致拒绝构建）。2026-08-29 起改为 dynamic version，**升级版本只需改 `__version__.py` 一处**。

手动校验（读取当前版本）：

```powershell
python -c "import sys; sys.path.insert(0,'packaging'); import build; print(build._read_version())"
```

## 4.1 测量证据约束：三元组（硬规则，2026-10-26 起）

> **依据**：`docs/design/kg-ontology-v0.md` §5.1（裁决 **D-KG-01**，最高优先）。
> **适用范围**：任何**边/节点/图谱规模的量化断言**（`edges=…`、`N 条边`、`N 个节点`、
> 类型占比等），出现在设计文档、验收报告、release body、提交信息里都算。

### 规则

```
强制格式   (语料 sha, 测量源, 时间) 三元组 —— 缺一即 E1 无效
```

| 成分 | 说明 |
|---|---|
| **语料 sha** | 被测量的语料必须有可复算的哈希。仓库语料用 `git archive HEAD docs/example` 的 sha256；live worktree 必须附带 `manifest sha` |
| **测量源** | 明确的函数/脚本（如 `collect_graph_data()` / `build_knowledge_base()`）。**不得**引用 `.memoria/build/**` 等可再生缓存 |
| **时间** | ISO 时间戳（`YYYY-MM-DDTHH:MM:SS`） |

### 为什么这是硬规则（不是形式主义）

v0.5.0 的 KG 辩论里，四家对**同一个库**报出 479 / 454 / 408 / 404 / 429 五个数字：

- `479` 是 **links 数**却被当成边数；
- `408` 来自 **2026-10-23 的 `.memoria/build/graph.json` 旧缓存**（未被 git 跟踪）；
- `454` 是 `build_knowledge_base()` 路径；`404` 是 `collect_graph_data()` 路径（**前端实际用的那条**）。

没有三元组，这些数字**无法复核、无法相减、无法裁决**。
`PROTOCOL.md` E4.3 已裁「跨口径不可相减」—— 而口径要先能标识，才谈得上"是否相同"。

### 机检

```powershell
# 生成冻结语料的三元组 + 各库测量值
python scripts/benchmark/maintenance/kg_corpus_freeze.py --json out/kg-freeze.json

# 校验某个文档里的量化断言是否都带三元组（exit 1 = 有缺项）
python scripts/benchmark/maintenance/kg_evidence_check.py docs/design/xxx.md

# 自证检查器有判别力（带三元组⇒过 / 缺三元组⇒判红）
python scripts/benchmark/maintenance/kg_evidence_check.py --self-test
```

> `kg_evidence_check.py` 用**邻近窗口**（默认前后 12 行）寻找三元组成分，
> 因为三元组通常写成小节说明/表格头；要求同行会把规范写法也判红（那是尺子坏了，不是证据坏了）。

## 5. 版本消费链路

### 运行时（UI 显示）

```
__version__.py
  ├─ UIAPI.get_window_chrome() → {version}
  │    └─ 前端 window-chrome.js：document.title / 欢迎页 h1 / 顶栏 badge（v0.2.0）
  └─ 壳窗口标题：pywebview.py / pyqt6.py（"Memoria v0.2.0"）
```

### 构建产物

```
__version__.py
  └─ packaging/build.py _read_version()
       ├─ Package/VERSION
       ├─ Package/manifest.json → "version"
       └─ Package/config/README.txt（{version} 模板替换）
```

### 安装元数据

```
__version__.py
  └─ pyproject.toml [project].dynamic + [tool.setuptools.dynamic] attr 读取
       └─ pip 安装 / 打包元数据（同一来源，天然一致）
```

## 6. 升级版本步骤

### 第 0 步：发版门禁（必须；任何 release 先跑，**exit 1 不得继续**）

> 机器检查：`scripts/agent/release_preflight.py`（规则见本文「GitHub Release 规范」章；
> 宣传模板/术语表见 [release-copy.md](./release-copy.md)）。三步缺一不可：
> **0a tag push 前 / 0b tag push 后建 Release 前 / 0c 建 Release 后复核实际状态**。

**0a. tag push 之前（防覆盖已发布版本）**

```powershell
python scripts/agent/release_preflight.py --tag vx.y.z --phase pre `
    --title "Memoria vx.y.z" --body-file artifacts/release-body-vx.y.z.md
```
目的：远端 tag 必须**不存在**。已存在 ⇒ exit 1（覆盖已发布版本，禁止）。

**0b. tag push 之后、创建 Release 之前**

```powershell
python scripts/agent/release_preflight.py --tag vx.y.z --phase post `
    --title "Memoria vx.y.z" --body-file artifacts/release-body-vx.y.z.md
```
目的：远端 tag 已存在 + 标题严格相等 + 双语顺序 + 造价段 + 版本三查。exit 1 不得建 Release。

**0c. 创建 Release 并上传资产之后（必须，不可省）**

```powershell
python scripts/agent/release_preflight.py --tag vx.y.z --verify-published
```
目的：用 GitHub 上**实际** `name` / `body` / `assets` 复核，防「本地改好了但线上没变」的假绿。
历史教训：v0.4.7 / v0.4.8 两次发布都是「建完没有核对实际 name」（第三次即 `0.5.0`，已因 MINOR 门槛裁决整体撤回，见 §2）。

> **supervisor review 检查当前为 WARN 级**（检查项 `SUPERVISOR-REVIEW`）：supervisor 角色目前
> 只有设计（`docs/design/team-plugin-roadmap.md` P2）未投入运行，`artifacts/agent/verify/supervisor/`
> 为 0 份。**目标状态是硬 FAIL**；翻转条件 = supervisor 角色投入运行 + 至少产出 1 份合格 review
> artifact；翻转后默认 FAIL，`--allow-missing-review` 才降级（与现在相反）。翻转前以 WARN 输出
> 为提示、不阻断。注意：旧 `--version` legacy 模式下 review 缺失仍为 FAIL（① 语义不变）。

### 第 1–5 步

1. 修改 `src/memoria/__version__.py` 为 `"x.y.z"`（唯一一处）
2. 更新本文件「当前版本」「变更记录」表，**以及 §1 的「说明」行**
   （`说明` 行须写 `最近已发布 = 新版本号`。`--verify-published` 的 `VERSION-NOTE-PUBLISHED`
   会校验它与本次 tag **严格相等** ⇒ 漏更新会在 0c 直接 FAIL。该检查 2026-10-26 新增：
   此前这一行**无任何机检**，且已真实误导过一次排期）
3. 构建发布：`packaging\build_release.cmd --no-clean`
4. 验证：
   - `Package\VERSION` 内容 = `x.y.z`
   - 启动发布包后顶栏 badge / 欢迎页 / 窗口标题显示 `vx.y.z`
5. 打 tag 与发布：tag 用 `vx.y.z`；GitHub Release 资产按 [operations.md §5.1](../guides/operations.md) 命名（`Memoria-vx.y.z-win64.zip` 完整包 + `Memoria-vx.y.z-win64-lite.zip` 轻量包，**两者同时上传**）

> **资产命名（canonical）**：`Memoria-vX.Y.Z-win64.zip` + `Memoria-vX.Y.Z-win64-lite.zip`。
> v0.4.7 / v0.4.8 两个 Release 实际用了 `Memoria-vX.Y.Z-lite.zip`（缺 `win64-` 段）（`0.5.0` 已撤回，其资产已随 Release 删除；但撤回前那次 0.5.0 用的是 canonical `-win64-lite.zip`），
> 属**历史漂移**（根因：v0.4.7 只看最近自己的命名习惯照抄，未对照 operations.md §5.1）；
> **已发布资产不改名**（外部链接可能已存），**新发布一律用 canonical `-win64-lite.zip`**。
> 机检 `ASSETS-COUNT` 两种都接受，`-lite.zip` 只 WARN。

## 7. 变更记录（CHANGELOG）

> 约定：每次升级在此追加一行。格式：`版本号（日期）｜ 变更要点`。

| 版本 | 日期 | 变更 |
|------|------|------|
| 0.4.20 | 2026-12-16 | **主题：修复 0.4.19 安装后偶发启动黑屏/无响应**。根因不是模型设置弹窗或空 `base_url`，而是 pywebview 无边框初始化在后台线程跨线程操作 WinForms 原生窗口，导致 UI 线程死锁；改为 `BeginInvoke` 投递 UI 线程，并对投递失败/超时/异常 fail-open 到标准标题栏窗口、写诊断日志。模型设置弹窗及用户配置行为不变；无数据迁移，`schema_version` 不变。 |
| 0.4.19 | 2026-12-16 | **主题：启动模型设置提醒 + 发布期密钥安全补强**。首屏 ready 后仅当 `agent_get_config.base_url` 为空弹原生 `<dialog>`；本地模型有端点无 key 不弹；稍后/Esc/去设置/保存成功按本次进程节流；key 仅保存时提交，不回显、不入 DOM/日志/审计。补强 `.gitignore` 与 `check_release_secrets.py`（精确 allowlist、红/绿自证、push/包前扫描）。当前 main 还包含 graph-agent 权威字段、写路径 WP2–WP5、导航/投影/checker 等已提交内容；live KB 写仍 HOLD，0.5 未交付。 |
| 0.4.18 | 2026-11-14 | **主题：冷启动蒙层与最小化恢复蒙层同步**。splash 根层透明、隐藏自身 sky/inner/meteor，可见视觉统一交由 `#memoria-loading`（同 logo/Memoria/状态/Astral Veil 星场）；splash 音效/设置/计时保留，无 JS 行为变化。dev CDP 两侧均显示同一 loading 层。无数据迁移。 |
| 0.4.17 | 2026-11-13 | **主题：轮次定位条最大间隔再收紧**。`RAIL_MAX_GAP_PX` 36→**24**；6 轮 dev CDP 从 `[121,145,181,217,253,289]`（36px）变为 `[145,169,193,217,241,265]`（全 24px），簇仍垂直居中，rail 420 不变；密集历史回退不变。无数据迁移。 |
| 0.4.16 | 2026-11-13 | **主题：轮次定位条短历史间距 PATCH**。历史很短（如 6 轮）时，横条簇不再按比例拉满整条 rail；新增 `RAIL_MAX_GAP_PX=36` 与 10px 最小点击间距，簇不足 rail 高度时垂直居中，密集历史仍保留铺满+最小间距回退。dev CDP：修复前 6 轮最大间隔 133px、tops 0..410；修复后最大 36px、簇居中。另含 dev 批注板 outline 的 shadow-root 修复（dev-only，不随产品包）。 |
| 0.4.15 | 2026-11-13 | **主题：一键自动更新（opt-in）**。更新页下载完成后新增「自动更新并重启」：用户确认后写 job、启动独立 PowerShell helper、Memoria 退出、helper 校验 sha256/VERSION、解压到同盘 staging、旧目录改名 backup、lite 保留 hf/、替换后重启；失败自动回滚并写 update-result.json。不静默替换；无数字签名。 |
| 0.4.14 | 2026-11-13 | **主题：更新页与弹窗层级 PATCH**。① 更新页 Release notes 由 textContent 原样文本改为 marked + 标签/属性白名单渲染（标题/列表/引用/行内代码可读，丢弃 script/style/iframe/img 等）。② C10：.-modal z-index 从 1000 提到 21000，并新增层级 token（search 9000 / context 10050 / flash 12000 / color-picker 20000 / modal 21000 / lightbox 99999）；弹窗不再被搜索面板/右键菜单/取色器/闪报遮挡。C10 已按“先复现再修”完成，证据 artifacts/agent/verify/c10/。③ 无数据迁移、无 schema 变化；P08 与 0.5 图谱仍未交付。门禁：C10 定向 3 passed、update 18 passed、node --check/i18n PASS。 |
| 0.4.13 | 2026-11-12 | **主题：PATCH 稳定性与本地 update 验证**。① 加载蒙层重做：中心 Memoria 图标+艺术字+心跳，保留程序化星穹帷幕，并按知识库文件/知识点/子图形态生成不同星云（本地缓存）。② 轮次定位条：新近轮次间距更大，滚轮翻页找旧历史，点击旧轮次扩展渲染。③ 长会话窗口化：首屏最近 60 条、顶部加载更早 60 条、折叠过程行惰性渲染。④ 断线重连：遗留 busy 作业自动取消一次后重试。⑤ 待发送队列：图片/文档附件随消息快照排队，失败保留队首并可重试。⑥ E37 源码选区切分栏保持、AG110 会话引用 token 完整识别；E35 完成 dev CDP 矩阵收口。⑦ P08 使用频次统计仍未实现；0.5 多层级图谱仍未完成。门禁：pytest 52 passed（相关套件）/node --check PASS。 |
| 0.4.12 | 2026-11-11 | **主题：DSH 对话交互移植 + 上下文结构化 + 断网重试**。① **对话面板对齐 DSH**：右侧轮次导航（逐轮 mark、当前轮高亮、悬停预览、点击跳转）、待发送队列（生成中再发送入队；编辑/删除/打断；结束后自动 drain）、气泡输入框（圆形箭头发送 / 暂停停止）、会话栏内底栏（模型/网络/余额/token/上下文/缓存）。② **上下文结构化**：圆环点击打开面板，显示字符预算、压缩阈值/次数、本轮/会话 token、缓存命中，并新增只读 RPC `agent_context_breakdown` 拆分 system/tools/messages（字符真实、token 标注 `chars/4` 估算）。③ **断网重试**：`NETWORK_RETRY_POLICY`（6 次 / 0.8s 起 / 15s 上限 / 240s 总时限），仅重试 TRANSPORT/TIMEOUT/429/5xx；已投递分片不重放，确定性连接失败不重试。④ **工具与参考**：批注板可拖动（位置持久化、双击复位）；仓库 `dsh-src` 从 0.1.6-alpha.1 同步到 0.2.1-alpha.2（只读参考，不进货）。⑤ **披露**：E36 已收口；E35 仅部分修复、E37 仍开放；0.5 多层级图谱未完成，本版只有前置工作。门禁：targeted pytest 11 + 67 passed、`node --check` / `i18n_selftest` PASS。 |
| 0.4.9 | 2026-10-25 | **主题：数据完整性（R0）+ 两个滚动定位缺陷 + UI 四项**。① **R0 数据损坏修复**（`task-147`）：**文档以空行结尾（尾部 ≥2 换行）时，保存会永久丢失一个尾换行并写进磁盘**（实测 219740→219739 bytes，尾 `\r\n\r\n`→`\r\n`）—— 正文内容从不丢失，但这是**唯一会静默修改用户文件**的路径，故按 R0 处理。**根因一行**：`_restoreDocTailNL` 用 `!b.endsWith("\n")` 判"缺尾换行"，但 `collectEditorBody()` 从编辑器 DOM 逐行 join 得 `R = B[:-1]`（B 以 `\n` 结尾时）⇒ `R.endsWith("\n") ⟺ B.endsWith("\n\n")` ⇒ 以空行结尾的文件被误判"已有尾换行"。**为什么藏了两周**：净长度不变（插入 +1 与丢字节 −1 抵消）⇒ 长度判据看不见它。修法：`collectEditorBody` 单点改 `_docEndsWithNL() ? body + "\n" : body`（唯一 hunk `@@ -129 +129,7 @@`），**快照两处 7703/11831 未动**（那两处输入是完整 body，改了会多一个换行）。**证据**：改前白盒 6 红/6 绿（尾 无/`\n` 全绿 ⇒ 证明只有该边界坏）、真机 14 处失败；改后白盒 12/12、真机 4 文档 × 3 编辑 + 重开 = **12/12 磁盘字节相等**；**判别力自证**（回退→红、恢复→绿，Lead 亲验）。台账：`risk-management.md` R-01 由"已修"改"部分修（残余：尾 ≥2 换行）"。② **跳转滚动定位三处行为不符**（`task-140`，人反馈）：删 `block:"start"`（首次 + 二次校准两处）⇒ **目标任意部分已可见即一像素不动**、完全不可见才居中且方向跟随目标；二次校准改为**只补漂移不重设落点**（保留 AG104 修 MathJax 排版的原目标）。**真机**：跳转后 28→2004 ms 共 11 次采样 `scrollTop` 全程未变；DRIFT 注入（+400px 占位）只补 400px 且还原居中；OLD-SIM 对照证明探针能判红。**关键元发现**：`tests/test_preview_block_commit.py:167` 原断言 `block:"start"` **必须存在** ⇒ **测试把 bug 写成了契约**，已改为断言新不变量。③ **长文档预览编辑后跳回文件开头**（`task-141`）：根因**不是"文档长"，是惰性物化路径** —— `_buildLazyPreview` 为量真实 CSS 度量，在「已清空、占位块未建」的空态上强制布局 ⇒ `scrollHeight≈clientHeight` ⇒ 浏览器把 `scrollTop` 夹到 0，重建后无恢复。短文档同同步任务完成、浏览器从未见空态 ⇒ 只长文档出问题。修法：根因处保住 `scrollTop` + 按**元素/行号锚点**恢复（不用像素值）+ 260ms 漂移收敛；**2×2 对照矩阵**证明因果变量是惰性路径而非文档长度，5 编辑类型 × 长/普通 = 15/15。④ **UI 四项**（`task-144`）：侧栏展缩每周期掉帧 5.0→4.0（左）/5.0→3.6（右）、单帧最长 66.7→58.4ms（`width` 是布局属性 ⇒ **改善非消除**，未选 transform 因拖拽柄在边缘外 3px 有语义风险）；**文档区最小宽度可配**（设置→显示，320–560px 默认 360，带人话解释、非法值夹紧、落盘重开生效）；**上下文用量改状态栏 SVG 圆环**（零依赖，<80% 中性 / ≥80% 警示 / 缺失灰环，tooltip 完整数字，task-91 四条语义全保留）；**窗口恢复**加过渡抑制防御 + 按主题设窗口底色 + 启动加载感（logo 脉冲 + 顶部进度条）—— **如实说明：黑屏与"收缩→伸展"在测量环境未复现，属防御性改动非已确认修复**。⑤ **设计文档两项**（不在版本行为内）：KG 本体辩论四阶段完成 → 冻结 `docs/design/kg-ontology-v0.md`（13 条裁决，**推翻 task-86 的 D1**，四份提案全部主动自我推翻）；团队插件完善项登记进 `docs/todo.md §17` 并**新增 P1-8「研讨会/辩论编排 team_debate」**（本轮 14 次手工调用/13 条裁决为实证）。门禁：`pytest` **1475 passed / 0 failed**、`node --check` 59/59、`i18n_selftest` PASS、`team_audit` FAIL=0、12 剧本 12/12。 |
| 0.4.8 | 2026-10-25 | **主题：补 0.4.7 披露的已知缺陷 + 知识图谱调研**。① **修复 P1「预览区折叠光标多行粘贴只保留首行」**（`task-138`，0.4.7 已披露的产品缺陷）：**根因是竞态** —— `splitParagraph()` 的光标恢复在 `repaintPreview().then(...)` **异步**里执行，而 `pasteTextAtCursor` 的循环**同步**继续插下一行 ⇒ 在旧 `cursorAST` 下 `insertText` 返回 `false`，且**返回值被丢弃**、最后仍提示「已粘贴」⇒ **用户以为成功了**（实测 trace：`insertText(line1) ret=False` 连续三次）。修法：拆段 promise 存为 `_pendingStructural` + 暴露 `whenStructuralIdle()`，多行粘贴**每拆一段 `await` 再插下一行**、**逐步检查返回值**、任一失败 ⇒ `console.error` + `setStatusError`（**L6 失败可见，不再静默吞掉**）。**真机 OS 级注入验证**：修复前 **10/10 只留首行** → 修复后 **10/10 三行全保留**、caret 像素 **Δx=Δy=0 ×10**；源码区对照 10/10 行为不变。矩阵恢复断言：`knownIssues` 标 `resolved: true`（**保留用例不删**），全量 **159/159 PASS、跳过 0**。**如实保留**：同类竞态仍在「快速连续回车后立刻打字」（Enter 路径未 await 同一信号），未扩范围。② **知识图谱三阶段调研**（`task-86`，纯调研不改代码）：**推翻「无关系类型/无权重」的机制层判断** —— `EDGE_TYPES={contain,reference,extend}` + `_DEFAULT_RELEVANCE={0.9,0.7,0.6}` **代码里早就有**，但真实库 479 条 link 的 `edge_type` **100% 是 `reference`**、`relevance` **100% 是 `None`** ⇒ **解法不是"加类型"，是"让已有类型真的被用上"**。**三段语义塌缩链**（全 file:line）：`normalize_link_edge_type()` 对未知值**一律静默回落 reference**；`WIKILINK_HINT_ALIASES` 把 `prerequisite`/`analogy` **全 alias 成 reference**（本已区分的语义永久丢失；源文件仅 `kb-spec.zh-CN.md` 残留 6 处提示，**真实内容无可恢复信息**）；给 agent 的选项只有 2 个且默认 reference、`contain` 禁手标。**毛球根因须分两条路径**：多库实测确认「100% reference」只是 **AAA_Vocab（1 文件 1 KP）特例**（行政法 contain 21 / examples contain 28 / 叶子 35%）⇒ 多 KP 库缺**渲染**、词典型库是**数据平级**；且 link 本身是**树状**（5 库 100% 单目标）⇒ 毛球是「树被画成了网」。**高价值副发现**：现有「分组」用 Union-Find 连通分量（`graph-groups.js:83-101`），AAA_Vocab 实测**连通分量 2 个、最大分量 132/133** ⇒ **分组产出 1 个巨型组、等于没分**（解释「分组存在但用户感受不到」）。**已裁方案**：D1 本体 4 类（contain 自动 / reference 兜底降权 / prerequisite / exemplify，新增 2 类必须有**推导机制**否则没人填）；D2 跨域边**允许但默认过滤**、不删现有边、域代理 v0=路径首段（标启发式）；D3 回落+**可机读留痕**；D4 **0.5 只做域概览 + ego network**（树/矩阵推 v1 —— 数据不支持：多 KP 库本健康、词典型库 contain=0 无骨架）；D5 默认 force 不变 + **毛球态提示**兜底发现性；验收指标**预先登记分库**（核心：最大分组占比 99.2% → <40%）以**防"达不到就改指标"**；**零数据迁移**（纯读侧，不写 sidecar/不改 schema）。 |
| 0.4.7 | 2026-10-25 | **主题：收摊 —— 把「声称做了」变成「真机上确实做了」+ agent 能力架构 S1–S5**。① **上下文压缩首次可观测**（`task-91`）：根因**不是压缩坏了**，而是 `conversation_messages()` 只认 4 类事件（user/assistant/loop-end/tool-result），**`compaction` 事件静默落空** ⇒ 压缩摘要只进 `build_history()`（喂 LLM），渲染回放拿不到 ⇒ UI 永远看不到压缩。修法：默认关闭的可选参数 + 末尾薄包装（**默认路径逐字节不变**、既有文档锚点零漂移）、`compaction` 投影成 `role:"system"` 系统行按 seq 原位置插入、状态区显示**字符预算占用**（`history_chars(build_history()) / MAX_HISTORY_CHARS`，分子分母同域，**不做 token 换算**）+ 已压缩次数，>80% 转红提示。**真机证据**：真压缩 `compaction seq=61`、覆盖 50 条事件/26,154 字符、摘要 221 字符；`99% → 19%`、`已压缩 0 → 1 次`、重载后系统行仍在（只读回放投影）。② **文档资源附件「出生即死」修复**（`task-134`）：拖 PDF/Word/TXT/MD 自 10-19 起**从未工作**（用户拖入一律红框「只支持图片」）——后端 `agent_attach_resource` / `read_resource` / `resources.py::extract_text` 早已交付，但前端接线块被追加在 IIFE**门面 `return {` 之后** ⇒ `const`/赋值是语句、永不执行（只有 `function` 声明 hoist，恰好把问题掩盖成"看起来在"）；且 6 条 helper 引用了死区的 `const` ⇒ **TDZ 潜伏崩溃**。修法：整块前移到 `return` 之前（纯搬运）+ 修正错误的落点约定注释（附**约定腐化史**：`2f9a88f9` 起 11 commit/19 块均遵守正确写法 → `1fe97fa7`(10-19) 首次写成「`})();` 之前」变体 → 该块出生即死 → 后续 3 commit 原样保留）。真机 before/after：红框 → 无报错/后端落盘/chip/请求体含 `read_resource` 提示/发送后清空/移除按钮生效。③ **排版响应式（三条联动）**（`task-93`）：文档区 `<720px` 时按「最近展开者优先」自动折叠文件树或隐藏对话栏、已折叠且分屏则切预览；**全部为派生状态、不落盘、不覆盖用户手调**（`CONTENT_MIN_PX=360` 保持不动——抬高会让 dock 先被自动隐藏、规则①失效）。**防振荡**：判据用「两者都展开」的**假想几何**（用期望宽而非折叠动画中的 DOM 现宽，否则会跨阈值自我否定）+ 迟滞 720/760；真机 700↔780 小步往返 15 步**总切换仅 2 次**。另补三态 tooltip 与视觉弱强调（`task-136`），说明「点击展开会在空间不足时收起对话栏」。④ **选区矩阵 8 类 → 9 类（补 image）**（`task-112`）：图片为原子块，覆盖 span1/span2same/span3mix × copy/cut/delete/pasteReplace 共 12 例；`run_selection.py` 仅末尾追加语料、前 8 类逻辑一行未动 ⇒ 历史 146 口径可比。**量具修正**：产品剪贴板已改走后端 RPC（WebView2 权限弹窗根因，见 0.4.5 真机失败），旧驱动 spy `navigator.writeText` 抓不到 ⇒ HEAD 基线 35 个 cut 全误报；改后端回读 + 唯一哨兵 + 异步轮询 + `clipboard.source` 逐条标注 ⇒ **headless 9 类 158/158，其中 8 类仍 146/146**。⑤ **多行粘贴光标像素核验**：**源码区 PASS**（真实 Ctrl+V，光标落末行末字，Δx=0.0/Δy=0px）；**预览区发现真缺陷**（见下「已知问题」）。⑥ **台账校准**（`task-90` + `task-94` + `task-135`）：§13 24 条窗口化家族窗口化作废归档（`✅·K2` 矛盾 18 → 0）、`AG59`/`AG63` 修正为「已被 `ed5964c9`(10-09) 拆除」（UI 已拆 16 天而台账仍写"已落地"）、§13 剩余 K2 逐条判定 **A 0 / B 1 / C 30 / D 0**（**没有一条拿到条目级真机证据就不升 ✅**）。⑦ **三层术语统一**（`task-92`）：**能力 capability / 技能 skill / 插件 plugin**；UI 文案「能力插件 → 插件」，`capabilities.json` 与「能力闸」等磁盘契约不动；3 份设计文档**行号零漂移**（918/477/63，仅行末追加）。 ⑦ **agent 能力架构 S1–S5（代码随本版发布，曾被误当作 0.5.0 —— 已裁决撤回，MINOR 门槛见 §2）**：**主题：agent 能力架构重构 —— 有封装、有接口、可扩展、可追踪**（S1–S5 五阶段，每阶段均经**独立验收**且带**必红夹具**证明守卫真会拒绝）。① **S1 三级粒度读** —— `outline`（标题树）/ `section`（单节正文）/ `snippet`（命中窗口）+ 新增 `replace_section` 写 op（复用唯一写者链，不新增写者）；真实语料 229 篇/2.59 MB 实测 **91.70% 可寻址**、2.62% 围栏误判、2.93% 重名；C1–C5 硬条件（剔围栏+frontmatter / 双锚消歧 / 无法唯一必须 `AMBIGUOUS_SECTION` **不取首个** / `#L行号` 一等回退 / 级别范围写死）；R-D2 正则统一（h1 提案 0 → 279）。**读写混合实测省 77.81% token**（纯读 92.43%，混合口径更诚实），**代价轮数 +50%**（12→18 次）。② **S2 写安全四道闸** —— W1 入口唯一（`origin` 必填，签名级 fail-closed，漏传 = TypeError）/ W2 读后写守卫（粒度读已喂观察表，修复前读写混合下粒度化**反而贵 17.09%**）/ W3 写前备份（失败零写入，逐字节撤销）/ W4 分发前审批（核心写能力也有声明位）；契约文档重写（§4 如实写「**不幂等**」而非承诺幂等）。③ **S3 MCP 薄绑定** —— 手写**零新依赖**无状态 server（703 行），对齐官方 2026-07-28 schema（`server/discover` MUST + `tools/list` + `tools/call`，`-32022`/`-32601`/`-32700`），最小工具集 schema **544 tok**（预算 1450）；跨进程 W2 用 spec 标准答案 SEP-2567 `read_handle` 绑 `(文件, sha256)`；**未与真实 MCP 客户端对拍**，登记为限制。④ **S4 扩展点** —— 第三方**不改核心**即可加工具（声明式 `provides.tools[].impl` + 唯一通用 `SubprocessTool` 适配器，核心零具体工具名；超时真杀进程 30s/1s 实测 1.02s、输出真截断 512KiB→262198B、无插件时 39 把工具逐项不变）；`gate`/`constrain` 移出 v1（实测覆盖率 **0%**：15 处声明全写恒真 `always`）；**扩展工具不是沙箱**，在 W1 写者链之外。⑤ **S5 trace** —— 调用级成本字段（`est_tokens`/`truncated`/`approval`/`write{txid,±lines,undo}`），**隐私硬边界**正文只存 digest+长度+首 256 字符（用第 256 字符后的秘密标记做**可证伪断言**），容量 6000→5000 且**错误/写路径条目 100% 保留**，`trace_cost_summary` 聚合误差 0，MCP `_meta` OTel 三键 ⇒ 跨进程 `trace_id` 与进程内写路径共享同一 trace。**R1 级重验收**（旧验收在旧 commit 上做，而 0.4.7/0.4.8 改过共享文件 ⇒ 必须在当前 HEAD 重新证明）：五份旧验收逐条复核、全部夹具重跑、**必红夹具重证明**（W1 origin 加默认值→红 / S5 隐私 PREVIEW_CHARS 256→10000→「秘密标记真的漏进 trace」→红 / S1 去掉歧义拒绝→红；改坏后均还原且 `git diff -- src/` 为空）、12 交互剧本 **12/12**、全量 `pytest` **1474 passed / 0 failed**。 **已知债务（登记不假关）**：S1「**完成率未证**」（token 侧已证检索充分性，完成率需真机任务集 = 下一阶段）；`section_headings_census` 基线快照过期（229→238 docs，与内容无关字段仍 PASS 证明算法未坏）；`context_usage` 未登记进 `dsh-agent-port.md` §6（本版同批补）；S4 四条已知限制；12 剧本只覆盖选区/编辑、不覆盖 agent 面板交互。**过程**：抓到 8 个「声明≠事实」实例（多为自纠），Lead 3 处疏忽被下属实测纠正。 |
| 0.4.6 | 2026-10-24 | **主题：编辑正确性 + 冷启动 + 团队治理** ① **跨块选区四种操作全部可用**（复制/剪切/删除/粘贴替换）—— 此前选区跨到引用块/表格/代码/公式/mermaid 时整段操作被**静默放弃**（DOM 已 preventDefault、剪贴板已写 ⇒ 粘贴后原位残留）；现支持 blockquote 按内部段落粒度、表格/代码/公式/mermaid 按**原子块整体删除**（含删除摘要提示、单次 Ctrl+Z 逐字节复原、frontmatter 继续拒绝并给可见提示）；粘贴替换改为**单次 commitRange**（单撤销，无"删了没粘上"半成品态）。矩阵 146/146 PASS（8 类块 × 3 跨度 × 4 操作 × 5 类断言）。② **冷启动 15.4s → 2.4s（−84%）** —— 根因不是打开文件，而是打开之前的图谱分组标签：293 个分组逐组调 `ensure_lexical_index`，**无进程内缓存**，每次重新 json.load 4.4MB ⇒ 11.4s；加 (mtime,size) 双失效缓存后 **279× 加速（13259ms → 47ms）**；再把图谱数据与全库校验移出关键路径（复用既有 `validate_kb_async` + P3 调度），端到端 4443 → 2430ms。③ **openFile 启动期静默失效**修复 —— 早期调用先"宣称用户已导航"再去做会失败的 RPC ⇒ 污染并作废启动自动打开，整轮一篇文档都不开且无任何报错；改为**副作用之前先判可用性**，失败返回明确 `failed` + 原因。④ **多级列表** —— 栈式建树/递归回写/嵌套渲染/Tab·Shift+Tab 真正升降级（含 srcLine 失真保护）。⑤ **惰性块物化收口 W3.x** —— 块级排版缓存、工作集淘汰与回滚复用、占位高度逐类型校准（+3.41%→+1.04%）、淘汰饥饿修复（maxMaterialized 3228→146）、MathJax MathItem 释放（堆 −75.3%）。⑥ **测量工具可信化** —— 归一化规则加 canary 自检（`ruleNeverMatched`）、wrap 三态化（`"unsupported"` 不是 0）、修 `p5perf_workload` 从未 `W.reset()` 导致 M1/M2 结构性恒 0 的假零工作量；"修死文件不算修"补到 v2 生产路径。⑦ **团队治理体系** —— 机检 6→9 类（修 3 处假绿/假红：检查输入被裁剪、同一数据两工具判定相反、检查器世界模型过窄）、DSH 插件改进 R1–R8（`team_snapshot` 机器生成快照、审计日志、强制 owner、complete 绑产物、preset/tool_filter）、打包=单向门协议（预验/整目录备份/回滚/完整性校验）。 |
| 0.4.5 | 2026-10-22 | **主题：底层重构 + 优化（合并发布）**  **发布级 bug 修复 + 两处性能修复**：① **修复「预览视图下打开文档时公式全部不渲染」** —— vendor 缺 `boldsymbol` 等 4 个 MathJax 扩展，而真实教材大量用 `\boldsymbol`（语料 1,101 次/15 篇）⇒ autoload 404 ⇒ 整个 `typesetPromise` 被 reject ⇒ 2,850 公式一个都不排（仅一行 console 日志，`queuePreviewMathTypeset` 的 `.catch` 吞掉，无重试）。修法：`[+]` 只留真实存在的 6 个扩展 + `macros: { boldsymbol: ["\\mathbf{#1}",1] }`；实测 mjx **0 → 2,850**，打包版端到端验证通过。② **B1 修 O(n²)** —— `stampBlockLines` 每块 `body.split("\n")`（4,001 块 × 5,879 行），Node 实测 **721ms → 0.8ms**；打开 08 章 **−22%**、最大冻结 **−30%**。③ **A** `renderDocument` 改 DocumentFragment 一次挂载（实测无显著增益，仅整洁化）。**诚实披露**：打开 2,850 公式章节仍需 ~2.9s（浏览器 style 1.85s + layout 1.03s，由「一次性建 4,001 块 DOM」造成）；数量级改善（惰性块物化）立项 0.4.6 |
| 0.4.4 | 2026-10-22 | **显示子系统内核重构「鸠占鹊巢」（P6 四段）**：① **单一渲染内核** —— 删除 legacy 渲染器 `renderer.js`（514 行）与 `legacy-surface.js`（298 行），`render-core` 成为唯一渲染实现（整篇 `renderDocument` + 块级 `renderBlock`/`renderRange`）；② **插头机制移除** —— boot 只 `switchTo('new')`，未注册插头走 `onDegraded('unknown-surface')` + 保持当前 + 明确 reject（不静默回退）；③ **3 个临时开窗改依赖注入** —— `createRenderCore({ host })` 取代 `window.MemoriaApp.surface.*` 全局门面；④ **29 个 `renderPreview` 调用点一字未动**（换实现不换签名）。**实测**：渲染等价 13/13（块级签名 + A 级 11 项 + astCount/domCount）、12 交互剧本 12/12、代码块高亮 435 块/2189 span/0 mismatch。**如实披露**：P1 首开 / P2 打字 / P3 切页签三项工作量计数与重构前**逐字节相同**（无性能改善），本次价值在架构与可维护性 |
| 0.4.3 | 2026-09-28 | **预览渲染：窗口化整体回退 + 编辑热路径块级化与「原生优先」（AG93–AG105）；同期并入 0.4.2 之后累积的两批（联网 N 线 / K4a 窗口化，后者已在本版内回退）**。① **知识库 Agent**：**联网 N 线**（`web_search` / `fetch_url`，工具面 18 → 24；按 `Content-Encoding` 解压 + 二进制判据重写 + 域名名单**逐跳**校验 `WEB_BLOCKED_DOMAIN`）+ **能力插件契约**（`NET_CATALOG` 出网族目录、工具级能力闸 `_outbound_guard()` 顺带得到逐库启停、库级参数 schema 首例、域名名单两层：机器级 ∪ deny / ∩ allow）+ **脚本工作区**（`services/agent/scratch.py`：路径双校验把写面锁在 `<kb>/.memoria/agent/scratch/`、单文件 1 MiB / 总量 20 MiB / ≤200 文件 / 超时 5–300s / stdout 各 64 KiB / 环境变量白名单；模型面只有 `scratch_list/read/write/delete` 四把，**执行权留在人手上的面板「运行」**）。② **预览性能（K4a 一线，**已整体回退**）** —— 曾落地"加载过渡窗口化"（占位块 + 按屏定窗 + 双向扩张 + 高度回填补偿 + 分帧物化 + 逃生门开关），真机读数一度把切页签从 1.3–3.4 s 压到 **311/352 ms**、池占用 35.7 MB → 3.4 MB；但它是一整套虚拟滚动引擎，**定位错 / 编辑卡死 / 滚不动 / 卡在一窗里出不去**反复出现 ⇒ 人拍板「**回退到落地窗口化之前，我们回到全量渲染**」，代码侧删净（`memoriaPreviewWindow` 模块 790 行 / 全部挂钩点 / `.-pv-spacer` / 设置开关 / 策略键 / 23 例测试），预览回到**整篇渲染 + 原生滚动**。**保留下来的**：缓存池智能替换（GDSF 老化 + TinyLFU 入场闸 + Hyperbolic 按占用）、**导航预测器**（`js/nav-model.js` 截断 PPR + 全局 PageRank 先验 + `js/nav-predictor.js` 包装导航五出口，落 `<kb>/.memoria/cache/nav/transitions.jsonl`）、脚本工作区设置页与随包技能包。③ **预览编辑热路径** —— 结构性提交（回车拆段 / 退格合并 / 跨块删除 / 边界插空行 / 图片块 / 撤销重做）全部改走新 `paintPreviewAfterSourceEdit()`：**全量解析 + 公共前后缀差分 ⇒ 只重建真正变化的块**（不再"整篇重解析 + 重建 30 万节点 + 整篇 MathJax/mermaid + 先插『渲染中』占位把高度塌掉"），任一不变量不成立即退回整篇；差分基准改为 `_domBlockSig`（修我引入的 AST↔DOM 错位：「`ada⏎啊SD…` 行首退格后预览只剩 `ada`」）。按键热路径继续瘦身：源码面板增量更新 `patchEditorLines()`（原来每键整篇重建 5888 行元素）、后处理只对单块、跳过 O(文档) 的 `stampBlockLines()`、常驻诊断埋点 `keys-debug.js` 改按需开启（`localStorage["-keys-debug"]="1"` 或 `?kdbg=1`）、新增 `[EDIT] 按键提交 Xms` 读数（>20 ms 才打）。④ **原生优先与落点** —— 预览区打字不再"每键重渲那一块"：IME 路径（`compositionend`）DOM 由浏览器原生写好，只把"渲染态归一"推迟到停手 ~180 ms；**切模式位置漂移修复**（锚点与滚动位置改为在重渲染**之前**采集 —— 修 AG82 `keepPosition()` 随窗口化回退被删掉所导致的**回归**）；**跳转落点二次校准**（`scrollIntoView` 时排版未落 ⇒ ~350 ms / ~1.4 s 各再对准一次，用户一动即放弃）。⑤ **文档与台账** —— 新增 `docs/design/preview-render-refactor.md`（**K5 实现方案**：输入所有权反转 / 高度账本 / 视口化三期 + 验收与回滚）与 `design/preview-render-pipeline.md §3.9`（CodeMirror 6 / ProseMirror / Lexical / Monaco / Ace 调研：**窗口化七件配套件 ↔ K4a 逐条对照**、明确不抄清单、我们热路径还剩下的 7 笔成本带行号）；AG01–AG57 归档 `docs/design/agent-panel-batches.md`、`docs/todo.md` 402 KB → 46 KB 之后继续按 AG 编号登记。`pytest -q` **1399 passed** |
| 0.4.2 | 2026-09-22 | **知识库 Agent「写面」打通（dsh 移植 M3）+ 权限 / 守卫 / 插件 + 交互与视觉收口**：① **写模块主链** —— `propose_write` 提议（工具面第一次能写）→ 计划确认卡（一份计划一张卡、状态原地推进、长文本悬浮看全）→ apply（编译器 + 原语白名单 + **整批回滚**）；配套**写前备份 / 撤销一步 / 重做一步**、**审计事件层**、**写冲突保护**（版本令牌 + 「以我为准」先备份再覆盖）。落盘一律走既有原语，不新造写实现。② **写能力覆盖** —— 文件级 `create_file` / `rename_file` / `move_file` / `delete_file`；正文级 `replace_lines` / `insert_lines` / `delete_lines`（**移出**风险表：判据是"不可逆"，而它有逐字 `expect` + 备份 + 整批撤销）、块级重建 `upsert_block`（代码块 / mermaid / 公式）、图片引用 `insert_image_ref`；sidecar 结构三件套 `upsert_edge` / `delete_kp` / `rename_kp`（全库级联）；库级 `rebuild_manifest`（等价界面「构建」，「清单陈旧」那类账 agent 自己就能收）。③ **两道闸** —— **读后写守卫**（语义移植上游 `fs/fs-observation-policy`：未读即写 `FS_NOT_OBSERVED`、读到过但当时不存在 `FS_NOT_FOUND`、版本变了 `FS_STALE_VERSION`；`create_file` 免读、写后刷新观察版本）与**审批档位**（手动 / 自动 / 完全访问 + **逐条确认卡** + `approval/asked`·`approval/decided` 审计事件；上游 `never` 改名 `allow-all` —— 同名反义易误判）。④ **能力插件声明面**（`services/agent/plugins.py`，守「插件目录内不含可执行代码」铁律；`kb.*` ↔ 落盘原语的**命名桥**单列一处）+ 技能面（`/name` 用户手势、只扫用户原文）。⑤ **读面**：`read_document` 可读**非 markdown 文本**（`.txt` / `.csv` / 源码；UTF-8 BOM 吃掉 + GB18030 回退；含 NUL 的二进制明确拒并指路 `read_image`），写面仍只认 `.md`。⑥ **交互 / 视觉** —— 思考改**按步多段**（与工具行天然交错；摘要行移出圆角气泡；气泡内可滚轮翻看；「展开」只**变高一点** 20rem）、**回合过程折叠**（对齐上游 compact 档 + 可按轮展开）、生成中**可上翻**（粘底语义，不再被每帧拽回底部）、回复底部「**用量 + 复制**」同一行、文件树图标两态**颜色轴**（已配置着主题色 / 未配置灰且浅）+ 缩进**折角紧贴图标**、空输入框 ↑/↓ 翻「发过的内容」、Ctrl+Enter 框内换行（修镜像层与光标错位）、每轮结束自动刷新工作区。⑦ **上游对齐**：移除「连续调用工具 8 轮上限」（上游明写**没有内置轮次预算**）。⑧ **修复** —— 写路径 `WinError 5` 全仓收口（写路径统一 `replace_with_retry`）、`move_file` 的 `to_dir` 口径（`""` / `.` / `./` = 库根；计划期与落地期收口到同一个 `normalize_target_dir()`）、`propose_write` 三条"读不出怎么改"的错误信息改成可照做、**字样式命令** `[[\h\|…]]` 不再被当 wikilink、`mapping-debug.log` / `undo-debug.log` 不再写进知识库根（改落 `.memoria/cache/**`）、设置「显示」页签滚不动、写路径全废（`body_edit.py` 缩进）与「分批写入断在半路」。`pytest -q` **1103 passed** |
| 0.4.1 | 2026-09-20 | **知识库 Agent 面板（dsh 移植 M1–M2 收尾 + 引用板块 + 跳转高亮修复）**：① **上游读面** —— `read_document` 分页续读（`offset`/`limit`，默认且上限 2000 行）+ 新增只读 `glob` / `grep` / `read_image`（校验层；缺多媒体「眼睛」插件即明确报 `UNSUPPORTED_IMAGE_INPUT`，不伪造成功），工具面由「知识库根」改为**工作区允许根列表**（`.memoria/**` 默认可见，为将来越出根目录留位）；② **会话查询五工具补全** —— `session_event_search` / `session_trace` / `session_event_trace` / `session_event_read`（只读、限本库、`session_id` 必填）；③ **引用板块** —— 只读 `resolve_reference` / `audit_references`（五类引用逐条回「指向什么 / 歧义候选 / 建议下一步」，不猜）。④ **引用机制** —— 选区引用带**源码位置**（`@路径#L3C2-L5C7`，预览区已到字符级）、会话片段引用（`@[标题](dsh-session:s1#seq:3c12-3c48)`，输入框用短别名、发送前展开成完整 URI）、对话内引用渲染成 chip 并标出「起 / 止」、打字框镜像层把 token 渲染成引用块（可拖文件树 / 拖顶栏页签入对话栏）。⑤ **跳转高亮** —— 块↔源码行映射收敛到 parser **单一事实源**（修「预览高亮位置错、行号偏小」：274 份 md 中 223 份存在错位的根因）、高亮带跟随 Mermaid/MathJax 布局、预览「源坐标」改**按需现算**（不写 DOM，编辑态与只读态同一路径）。⑥ **历史行右键菜单**（重命名 / 删除 + 悬浮提示），删除改应用内确认弹窗；新增 RPC `agent_session_rename`（**追加**一条 `session/title`，最新者胜，回放零改动）。⑦ 上游引用类收尾：时间上下文（`context/time-context`）与模型切换告知（`core/agent` `model-selection`）。⑧ **文档** —— 新增多 Agent 协作契约 [`AGENTS.md`](../../AGENTS.md)、能力插件与写模块总设计 [`agent-plugin-design.md`](../design/agent-plugin-design.md)（活文档）、发布与「连不上先试本地代理」运维规范。`pytest -q` **356 passed** |
| 0.4.0 | 2026-09-20 | **知识库 Agent 面板（dsh 移植 M1–M2）**：① **M1** —— 代码级移植 LLM 能力（纯标准库）+ Agent 主体只读竖切打通、多轮续聊与会话历史、真取消 / 恢复上次会话 / 删除会话；② **M2** —— `@路径` 上下文引用、跨会话引用（`context/session-reference`）、长会话自动压缩成 checkpoint、历史会话检索工具 `search_sessions`、会话标题（`session/title`）与免模型旧工具结果裁剪；③ **用量可视化** —— 状态栏余额槽 + 成本浮层（官方价目表 / 逐轮峰谷价）、每轮 token 用量行、状态栏刷新间隔可配。**UI 视觉收敛**：A/B 档 token 落地（圆角 4/6/8/12/999、描边 0.5px、三档阴影）、统一 `--bar-h` 栏高与 `--border-sep` 分隔线、滚动条变细并按需显形、状态 bar 四槽语义色、设置弹窗新增「对话」页签。**文件树 / 图标 / 流式渲染**：目录可折叠（记忆 + 重渲守卫）、借用 dsh 自有图标替换 emoji、文件树拖拽引用入对话栏、助手气泡渲染 Markdown（净化 + 锚点保留）+ 流式中间缓冲逐行渲染（AG11）。**打包分发修复**：P06 双击闪退根因 = Mark-of-the-Web（pythonnet / `Assembly.LoadFrom`），随包 `Memoria.exe.config`（`loadFromRemoteSources`）修复并重建 Release 资产（已在 0.3.4 行同名重构建登记）。**示例**：公开 IELTS 词汇库 `docs/example/AAA_Vocab/` 与上手 / 部署指引（`site/`） |
| 0.3.4 | 2026-09-16 | **图谱性能（G05 主体，目标档 5000 节点）**：① **D1 帧预算化** —— `sim-core.runTicksWithBudget`（2D/3D/worker 共用，默认 8ms、至少 1 tick），帧时间从此有上界（目标档整帧 p95 9252→710ms）；② **D2 Barnes-Hut 近似排斥**（新 `graph-bh-tree.js`，2D 四叉树 / 3D 八叉树，θ=0.9，分组语义与 `skipPairRepulsion` 严格对齐；`bh:false` 保留精确 O(N²) 路径供同 build A/B）；③ **X3 数值稳健**（`distanceMin` 距离下限取代 `Math.random()` 抖动 + 每 tick 位移上限 ⇒ 消掉边长 2.13e9 的数值爆炸，布局确定性可复现）；④ **X4 装载卡死根治**（warmup 工作量上限 + worker 就绪超时 3s→15s）。合计：5000 节点整帧 **9108ms → 41.5ms（212×，≈23fps）**、装载 **136s → 0.35s**。新增图谱性能基准 L1 采集器 `scripts/benchmark/graph/`（结构 / 分项剖面 / θ / 同 build A/B / 对照判定）与设计稿 [docs/design/graph-benchmark.md](../design/graph-benchmark.md) |
| 0.3.4 | 2026-09-16 | 图谱「分布模式」新增**「散落」**：孤立节点不再被固定在群组网格上，而是随机散落在圆盘/球内、只受"向原点中心力 + 节点间排斥"支配（连通群仍靠连边抱团、互相推开），避免节点多时聚成一个球；分布模式可持久化 |
| 0.3.4 | 2026-09-16 | 修复「构建」按钮**连点导致重复构建**（多条构建指令排队，表现为"构建完又构建"）：改为幂等 —— 在飞标志独立于按钮 `disabled`，重复请求直接忽略 |
| 0.3.4 | 2026-09-18 | **同名重新构建并替换 Release 资产（未改版本号）**：修复部分机器上「解压后双击即崩」。根因 = Mark-of-the-Web —— zip 解压出的文件被 Windows 写入 `Zone.Identifier`（ZoneId=3），.NET Framework 的 `Assembly.LoadFrom` 拒绝加载来源为「Internet 区域」的程序集（HRESULT `0x80131515`），pywebview 的 WinForms 后端正是这样加载随包 pythonnet 的 `Python.Runtime.dll`，失败后只报 `Failed to resolve Python.Runtime.Loader.Initialize`。**修法**：随包 `Memoria.exe.config`（`<loadFromRemoteSources enabled="true"/>`，.NET 官方开关；`packaging/templates/` 新增模板、`build.py` 拷贝并校验、两份 zip 清单同步加入），另在启动失败时弹可读提示（`packaging/app_release.py::_show_fatal_dialog()`）。**顺带**：两份 zip 不再打 `Package\config\`（避免把维护者本机的 `ui-settings.json` 发出去）。无数据格式变更，直接覆盖升级即可（详见 `docs/todo.md` §8 P06） |
| 0.3.3 | 2026-09-16 | **浅色主题**（深色/浅色/跟随系统，含知识图谱 2D/3D、代码块高亮、Mermaid 全套颜色 token）+ 顶栏灰底/底栏告警配色；**图标系统**：`scripts/icons/` 流水线（源图 → 多尺寸 ico + 运行时同步，命名约定与忽略规则见 docs/reference/icon-system.md）+ 手绘稿清理/配色对调工具 `recolor_icon.py`；代码块语法高亮（python/cpp/c/js/ts/json/bash，零依赖）；Mermaid 主题化（连线/节点/子图，走 themeVariables）+ 分栏模式滚动反弹修复；键盘选区与跨块删除修正（预览/源码双区 Shift 逐字符、Ctrl+Shift 按词、撤销后重锚、终点可落空行；跨块删除改用真实源码行表 `__blockLineMap`）；围栏代码块内 `=` 不再被误判为公式；侧栏宽度持久化（WebView2 私有模式不保留 localStorage，改落盘 `ui-settings.json`）；打包仅同步应用图标本体（草稿/备份/候选图不再进入发布包） |
| 0.3.2 | 2026-09-10 | 检查面板新增「复制报告」（结构化 Markdown 文本，便于粘贴给他人 / Agent 排查）；新增通用轻提示组件 `js/toast.js`（复制类反馈在弹窗内可见，落地 i18n 规范中已登记的 `toast.` 规划）；顶栏右侧拖拽区修正（知识库路径框底部空白不再触发文本选择 / 拖拽复制）；补发布资产命名规范（operations.md §5.1：完整包 `Memoria-v<版本>-win64.zip` + 轻量包 `-win64-lite.zip` 双形态） |
| 0.3.1 | 2026-09-10 | 维护机制迭代（G3–G5）：前端作业调度内核、持久化 flush 屏障、词法索引后台化、KP 行号范围实时同步、F01–F03 维护面收敛（含 CLI `diagnose-images`）。**知识库 Agent**：`.memoria/agent/` 工具包（智能体指令 + 编撰/维护规范 + 支持格式说明 + FSRS 确定性调度脚本），应用内「文件 → 创建 Trae 智能体」一键生成、打开知识库自动补写/刷新、规则可独立升级无需重建智能体。新增多 Agent 协作契约 `AGENTS.md`（builder/verifier/registrar + 可插拔扩展） |
| 0.3.0 | 2026-09-04 | 导入模块：由 0.2.x 单一「平面文件导入」扩展为面向三类场景的完整导入体系（三种导入源、统一内容模型、增量与冲突策略），新增导入前清单预览与面向 Agent harness 的结构化反馈接口（字段名冻结）；版本 0.3.0 同步 `__version__.py` + README 徽标 |
| 0.2.0 | 2026-08-20 | 换壳 pywebview（WebView2）根治首帧冻结；窗口原生动画/顶栏原生拖拽/Aero Snap/Win11 圆角/最大化铺满工作区；打包机制整理（scripts↔packaging 职责划分、构建脚本修复）；m0→app 目录与命名重构；版本统一机制（单一事实源 + 构建校验）；样式笔刷公式映射修复与选区高亮 |
| 0.1.0 | 2026-08 之前 | 早期版本（前置功能基线：知识库浏览、检索、图谱、链接、导入等） |

## GitHub Release 规范（三条硬规则，亘古不变）

> **Owner**：`release-manager`（文案/双语/造价/宣传口径）+ `github-ops`（远程写、tag/Release/资产上传与发布后审计）。任何 release 必须按本规范核对后才能发布。
> **机器检查**：`scripts/agent/release_preflight.py`（缺一条即 exit 1，不得靠"记得住"）。

### 规则 1：标题只允许 `Memoria vX.Y.Z`

**Release 的最开头标题只允许 `Memoria vX.X.X`**，不得带破折号 + 一段话。
```
✅ 允许：Memoria v0.4.7
❌ 禁止：Memoria v0.4.7 —— 惰性块物化（打开大文档 2.9s → 0.38s）
```
版本亮点写在 **Release 正文**（body）里，不写在标题上。

**背景（2026-10-25 人再次强调）**：本规则早已写入本文档，但 `v0.4.7` / `v0.4.8` / `v0.5.0`（已撤回）
**连续三版违反**（都写了副标题）—— 说明"写在文档里靠记住"不可靠，故配套机器检查 + 常驻 owner。

### 规则 2：正文必须**双语，英语在前、中文在后**

```
# Memoria vX.Y.Z

## English
<English content — full, not a stub>

---

## 中文
<中文内容 —— 完整，不是英文的摘要>

---

## Cost (Agent compute)
<English cost section>

## 造价（Agent 算力）
<中文造价段>
```
**要求**：
- 英文段在**前**，中文段在**后**（顺序不可反）
- 两段都要**完整**（不是"英文摘要 + 中文全文"）
- 语言切换用 `---` 分隔线
- 代码、文件名、`file:line`、commit sha 在两种语言里保持原样

### 规则 3：必须包含「造价」段，含量级与统计口径

**每个新版本的 Release 正文必须包含一节 `## 造价（Agent 算力）`**，写明：

1. **量级**（如"约数百元人民币"）—— 不要求精确到分，但不得省略
2. **统计口径**：
   - 能精确到单版本 ⇒ 写该版本
   - 无法切分 ⇒ 明确写"X.Y.Z ~ X.Y.W 合并统计"，并说明为何合并
     （例：v0.4.6 的惰性物化是给 v0.4.5 擦屁股 ⇒ 并入 v0.4.5 统计）
3. **成本结构**（一句话）：主要花在哪（写代码 / 建门禁 / 逐轮真机测量归因 / 被推翻的假设）

**禁止**：只写"优化了多少"而不写"花了多少"。造价与收益必须成对出现。

**双语**：英文段标题 `## Cost (Agent compute)`，中文段标题 `## 造价（Agent 算力）`，内容对应。

### 发布前检查清单（release-manager 逐条核对）

```
□ 标题【完全等于】"Memoria v" + tag 版本号（字符串相等，不是包含）
□ 正文含 "## English" 段，且出现在 "## 中文" 段【之前】
□ 英文段与中文段都存在且非空（≤200 字符视为 stub，判不合格）
□ 含 "## 造价（Agent 算力）"（中文）与 "## Cost (Agent compute)"（英文）
□ 造价段含：量级（"元/人民币/USD/花费"等）+ 统计口径 + 成本结构一句话
□ tag 已推送且 `git ls-remote` 可见（由 `github-ops` 执行）
□ 资产数量正确（win64 + lite）
□ **大文件上传窗口已检查并记录**（由 `github-ops` 填写：Asia/Shanghai 日期时间、weekday/weekend/holiday、allowed/blocked；普通工作日 00:00–08:00 禁止）
□ 版本三查一致（__version__.py / version.md §1 / Package/VERSION）
```
