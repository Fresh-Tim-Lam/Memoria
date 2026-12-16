// 中文（简体）语言包 —— Memoria i18n 源语言（完整事实源，键不得缺失）
// 由 docs/conventions/i18n.md 管理；界面文案必须走 MemoriaI18n.t('key')。
(function (g) {
  "use strict";
  g.MEMORIA_LOCALES = g.MEMORIA_LOCALES || {};
  g.MEMORIA_LOCALES["zh-CN"] = {
    common: {
      open: "打开",
      close: "关闭",
      cancel: "取消",
      ok: "确定",
      save: "保存",
      reset: "恢复默认",
      unknownError: "未知错误",
      delete: "删除",
    },
    cfg: {
      tab: {
        kp: "知识点",
        links: "链接",
        pending: "待确认",
      },
      kpRange: { unset: "未配置" },
      kpTab: {
        newKp: "新建知识点",
        newKpHint: "空白新建，或在「待确认」Tab 配置标题提议",
        empty: "暂无正式知识点 · 在「待确认」Tab 配置并确认提议",
        config: "配置",
        deleteTitle: "从配置中删除该知识点",
      },
      audit: {
        missingLabel: "缺正文入口",
        missingTitle: "配置已有，正文无 [[]] 入口",
        staleLabel: "实例失效",
        staleTitle: "instances 行号与正文不一致",
        partialLabel: "部分挂接",
        partialTitle: "部分实例未挂接",
        unresolvedLabel: "目标未解析",
        unresolvedTitle: "跳转目标无法解析",
        openFirst: "打开首个问题",
        bannerTitle: "链接一致性",
        bannerBody: "{n} 个跳转入口存在一致性问题 · 在列表中点「匹配」勾选位置后，再点面板内「确认并包裹所选」（仅保存路由不会改写正文）",
      },
      m4: {
        mergeTitle: "模糊匹配 · 创建 / 合并知识点（M4）",
        linkTitle: "模糊匹配 · 推荐链接路由（M4）",
        mergeHint: "M4 接入 SearchKernel 后：按 name、tags、description Lexical 精排；近重复合并在此展示。",
        linkHint: "M4 接入后：扫描正文 [[…]] 与配置差异；未绑定链接与多目标一并列出。",
        sameFileNote: "本文件 · 可合并",
        crossFileNote: "{file} · 跨文件",
        bodyUnboundNote: "正文 L{line} 未绑定",
        mergeBtn: "合并",
        citeBtn: "创建引用",
        routeBtn: "创建路由",
      },
      search: {
        ignoreSpace: "忽略空格",
        ignoreSpaceTitle: "如「深度RL」可匹配正文「深度 RL」",
        suggest: "模糊推荐",
        suggestTitle: "输入时可推荐已有链接文本、标题或正文匹配",
        case: "忽略大小写",
        caseTitle: "预留 · 后续接搜索引擎",
      },
      match: {
        needInput: "填写匹配文本后扫描正文",
        scanning: "扫描中…",
        summary: "共 {total} 处 · 已挂接 {attached} 处 · 排除 {excluded} 处 · 已选 {selected} 处",
        blockedReason: "与其它跳转占用区域重叠",
        locateBlocked: "{reason} · 点击定位到该行",
        locateSubstring: "子串匹配，不可挂接 · 点击定位到该行",
        locateExcluded: "已排除 · 点击定位到该行",
        locateRow: "点击整行切换勾选并定位到该行",
        collapse: "收起",
        confirmWrap: "确认并包裹所选",
        selectAll: "全选",
        clearAll: "取消全选",
        panelTitle: "匹配「{anchor}」",
        onlyUnwrapped: "仅选未包裹",
        noMatch: "未找到匹配",
        scanFail: "扫描失败",
        badgeConflict: "冲突",
        badgeExcluded: "已排除",
        badgeSubstring: "子串",
        badgeFuzzy: "模糊",
        badgeWrapped: "已包裹",
        badgeAttached: "已挂接",
        scanMatching: "扫描匹配…",
        matched: "匹配「{anchor}」",
        applyFail: "应用失败",
        noTask: "无匹配任务",
        substringNote: "子串匹配不可挂接，请勾选带复选框的行",
        selectNote: "请先勾选要包裹的正文位置",
        needText: "匹配文本不能为空",
        applying: "应用匹配…",
        attached: "链接已挂接",
        attachDetail: "{anchor} · {n} 处",
        located: "已定位 L{ln}",
        substringBlocked: "子串匹配，不可挂接",
        checkboxHint: "点击复选框可挂接",
      },
      kpErr: {
        startSnippet: "起点未找到",
        endSnippet: "终点未找到",
        endBeforeStart: "终点在起点前",
        missingSnippet: "缺少 snippet",
      },
      linktab: {
        newLink: "新建链接",
        newLinkHint: "正文选区右键也可创建 · 源码/预览均可拖选 · 匹配文本须与 [[…]] 一致",
        empty: "尚未配置链接 · [[文本]] 按知识点 id 或文件名解析",
        poolNote: " · 备选 {n}",
        attachedNote: " · 已挂接 {n} 处",
        bodyWrappedNote: " · 正文 {n} 处 [[]]",
        unbound: "（未绑定）",
        matchBtn: "匹配",
        matchBtnTitle: "在下方选择正文挂接位置",
        locateTitle: "点击在下方匹配正文位置",
        editBtn: "编辑",
        deleteTitle: "删除跳转入口及正文 [[]]",
      },
      pending: {
        confirmAll: "全部确认",
        refreshBtn: "刷新待确认",
        kbTotal: "全库 {n} 项",
        empty: "无待确认提议 · 扫描标题、段落 mention 或定义句（「X 是…」）后出现在此",
        grpHeading: "标题提议 ({n})",
        grpMention: "段落提议 ({n})",
        grpDefinition: "定义句提议 ({n})",
        tagHeading: "标题",
        tagMention: "段落",
        tagDefinition: "定义",
        confirmDirect: "直接确认",
        confirmConfig: "配置并确认",
        dismiss: "忽略",
        ignored: "已忽略待确认项",
        ignoreFail: "忽略失败",
        refreshing: "刷新待确认…",
        refreshFail: "刷新失败",
        refreshed: "待确认已刷新",
        items: "{n} 项",
      },
      config: {
        title: "文件配置 — {name}",
        summary: "元数据 {sidecar} · 知识点 {kp} · 链接 {links}",
        metaDone: "已配置",
        metaNone: "未创建",
        errors: "错误：{msg}",
        warnings: "警告：{msg}",
        linkWarn: "链接一致性：{n} 个入口未在正文中挂接为可点击 [[…]]",
      },
      panel: {
        tabs: {
          range: "范围",
          identity: "标识",
          tags: "标签",
          edges: "边",
        },
      },
      range: {
        start: "起点行",
        end: "终点行",
        wheelNote: "滚轮可微调行号",
        totalNote: " · 正文共 {total} 行",
        startCand: "起点候选",
        endCand: "终点候选",
        updateNote: "调整行号即更新高亮；预览区可切换源码 / Markdown。",
      },
      kpModal: {
        createTitlePlain: "新建知识点",
        createTitleNamed: "新建知识点 — {name}",
        editTitle: "知识点 — {name}",
      },
      kpIdent: {
        nameLabel: "名称",
        createHint: "新建知识点请先在此填写 id 与名称，再到「范围」调整行号。",
        editHint: "修改 id 将全库同步链接配置与正文 [[…]]（显示文字保持不变）。",
        descLabel: "描述",
        descPlaceholder: "可选；用于检索与图谱提示",
        syncAux: "同步检索 aux",
        suggestDesc: "建议描述",
        descCreateHint: "描述可选；确认创建时会一并保存。tag/别名/描述候选可提前配置。",
        descEditHint: "已选 tag/别名保存后参与检索；候选区点击应用；「同步检索 aux」合并隐式索引提议。",
      },
      chip: {
        moveToCand: "点击移到候选",
        applyToSel: "点击应用到已选",
        fillDesc: "点击填入描述",
        remove: "移除",
      },
      kpTag: {
        aliasSelEmpty: "暂无已选别名",
        aliasCandEmpty: "同步 aux 或下方新建",
        descCandEmpty: "同步 aux 后显示描述候选",
        zoneAliasSel: "已选别名",
        partSearchNote: "参与检索",
        zoneAliasCand: "别名候选",
        zoneDescCand: "描述候选",
        fillDescNote: "点击填入上方描述框",
        aliasNewPlaceholder: "新建别名",
        tagNewPlaceholder: "新建 tag",
        addCandBtn: "加入候选",
        zoneTagsSel: "已选",
        tagsSelNote: "点击 chip 移到候选",
        zoneTagsCand: "候选",
        tagsCandNote: "点击 chip 应用到已选 · × 移除",
        sysSuggestBtn: "系统建议",
        tagSelEmpty: "暂无已选 tag",
        tagCandEmpty: "点击「系统建议」或下方新建",
      },
      edge: {
        typeContain: "结构包含",
        containNote: "由知识点区间推导，语义未验证",
        typeContainSemantic: "包含（作者确认）",
        containSemanticNote: "作者/人工确认的整体-部分关系",
        typeReference: "引用",
        typeExtend: "扩展",
        originLink: "链接",
        originRange: "嵌套",
        originManual: "手动",
        outTitle: "出边",
        inTitle: "入边",
        suppressed: "已抑制",
        restoreBtn: "恢复",
        suppressBtn: "抑制",
        configLinkBtn: "配置链接",
        noOut: "无出边",
        inScopeNote: "入边需全库扫描，当前仅显示本文件内入边",
        createTitle: "新建边",
        targetKp: "目标 KP",
        targetPlaceholder: "输入 KP id",
        typeLabel: "边类型",
        optReference: "引用 (reference)",
        optExtend: "扩展 (extend)",
        relevanceLabel: "关联度",
        createBtn: "新建",
        suppressInProg: "抑制 contain 边…",
        opFailed: "操作失败",
        suppressedContain: "已抑制 contain 边",
        restoreInProg: "恢复 contain 边…",
        restoredContain: "已恢复 contain 边",
        curateTitle: "确认整体-部分关系",
        curateBtn: "确认为整体-部分",
        curateInProg: "正在写入语义确认…",
        curateConfirm: "确认「{parent}」整体包含「{child}」？证据锚点：{file} 第 {line} 行（子知识点正文）。",
        curated: "已确认为整体-部分（含作者确认）",
        curateNoAnchor: "找不到可用的证据行（子知识点没有解析出行号）",
        curateRemoveBtn: "撤销语义确认",
        curateRemoveTitle: "撤销语义确认",
        curateRemoveConfirm: "撤销「{parent}」对「{child}」的整体-部分确认？",
        curateRemoved: "已撤销语义确认（回到结构包含）",
        curateFailed: "语义确认失败",
        confirmDelete: "删除边 {src} → {tgt} ({type})？",
        deleteInProg: "删除边…",
        deleted: "已删除边",
        needTargetId: "请输入目标 KP id",
        createInProg: "新建边…",
        createFail: "新建边失败",
        created: "已新建边",
      },
      aux: {
        syncFail: "同步失败",
        merged: "已从 aux 合并 {n} 条候选",
        none: "aux 已同步，无新候选",
        noTagSuggest: "暂无 tag 建议",
        tagAdded: "已加入 {n} 个系统候选",
        mergeHint: "名称相近的知识点（仅供参考，合并需手动处理）：",
      },
      confirm: {
        cannot: "无法确认",
        endOutOfRange: "终点第 {end} 行超出正文（共 {total} 行）",
        missingId: "提议缺少 id",
        missingName: "提议缺少名称",
        idTaken: "目标 id 已存在",
        validateFail: "校验失败",
        inProg: "确认知识点…",
        writeFail: "写入失败",
        done: "已确认知识点",
        doneDetail: "{kpId} L{start}–{end}",
        nonePending: "没有可确认的待确认项",
        confirmAll: "将直接确认 {n} 个待确认提议（使用提议默认 id 与名称）。\nid 冲突或范围异常的项目会跳过，并在最后列出。",
        working: "确认中… {cur}/{total}：{name}",
        skNoId: "{name}：缺少 id/名称",
        skRange: "{name}：范围超出正文",
        skIdTaken: "{name}：id 已存在",
        skValidate: "{name}：校验失败 {msg}",
        skWrite: "{name}：{msg}",
        result: "已确认 {ok} 项 · 跳过 {skip} 项",
        alert: "以下 {n} 项未能自动确认：\n\n{list}\n\n可对具体项使用「配置并确认」手动处理。",
        allDone: "已全部确认 {n} 项",
      },
      jump: {
        done: "已跳转 · {label}",
        confirmBtn: "确认跳转",
      },
      linkEdge: {
        recommendFail: "推荐失败",
        applied: "已应用 {tid} 推荐",
        notIntegrated: "智能推荐尚未接入",
        defaultDetail: "{tid} 默认 {rel}",
        typeLabel: "类型",
        strengthLabel: "强度",
        relTitle: "边强度 relevance",
        suggestBtn: "推荐",
        sectionTitle: "图谱边",
        empty: "请先勾选跳转目标，再在此配置语义边属性",
        panelHint: "为下方每个已选目标单独设置语义关系。",
      },
      linkSave: {
        hintNoTarget: "请添加至少一个跳转目标",
        hintNeedAnchor: "请填写匹配文本，并在下方添加跳转目标",
        statusCreate: "新建链接 · {n} 个目标",
        statusMulti: "已选 {n} 个跳转目标",
        statusSingle: "已选 1 个跳转目标",
        targetExists: "目标已存在",
        addFail: "添加失败",
        titleCreate: "创建链接",
        titleCreateNamed: "创建链接 — {text}",
        titleEdit: "编辑链接 — {text}",
        titleMulti: "多目标链接 — {title}",
        foundRoute: "发现已有路由",
        fail: "保存失败",
        needTarget: "至少选择一个目标",
        needAnchor: "请填写匹配文本",
        needPositions: "请在弹窗中勾选正文匹配位置",
        saving: "保存中…",
        attachFail: "挂接失败",
        saved: "链接已保存",
        savedDetail: "{saveAnchor} → {targets}",
      },
      linkMeta: {
        anchorLabel: "匹配文本",
        anchorPlaceholder: "正文与预览中可见的文字，即跳转键",
        metaHint: "对应正文 <code>[[匹配文本]]</code>。输入框为搜索词；保存时按所选匹配项采用正文 canonical 文本。",
        openTitle: "点击后打开",
        targetsHint: "勾选目标参与跳转。",
        legendSel: "已选（参与跳转）",
        legendUnsel: "未选（保留备选）",
        legendPrimary: "队首跳转",
        legendQueued: "已选入队",
        legendPlain: "未选",
        noTarget: "暂无目标 · 在下方添加 KP id 或文件 stem",
        pickAria: "选择",
        addPlaceholder: "id 或 tag:rl policy …",
        addBtn: "添加",
        m4Summary: "智能匹配（M4 · tag / Lexical）",
        m4Hint: "输入 tag: 前缀按标签检索知识点；无匹配时可创建未绑定链接或新建知识点。",
        pickBtn: "选用",
        queuePrimary: "队首：{name}",
        queueMore: " · 另有 {n} 个将加入标签栏",
        queueHint: "点击圆圈多选；再次点击队首可取消",
      },
      linkOps: {
        detachConfirm: "从跳转入口移除此处？\n\nL{line} · {label}\n\n仅解除本处链接标记，保留跳转配置。",
        noLine: "无法定位行号",
        noLineDetail: "请在预览中右键链接",
        removing: "移除中…",
        removeFail: "移除失败",
        detached: "已从跳转入口移除此处",
        deleteConfirm: "删除跳转入口「{anchor}」？\n\n将移除链接配置，并解除正文中所有 [[{anchor}]] 包裹（保留可见文字）。",
        deleting: "删除中…",
        deleteFail: "删除失败",
        deleted: "已删除跳转入口",
        unwrapConfirm: "移除链接标记并保留显示文字？\n\n{text}",
        unwrapped: "已移除 [[]] 标记",
      },
      linkClick: {
        unresolvable: "多目标链接无法解析",
        notFound: "未找到 [[{target}]]",
        failed: "链接失败: {target}",
        unboundTitle: "未绑定目标: {target}",
        unbound: "未绑定",
        graphLinkWord: "链接",
        notInGraph: "（目标未入图谱）",
      },
      style: {
        notEditable: "该内容不可编辑",
        applyFailed: "样式应用失败",
        rangeBoundary: "选区边界包含不可拆分元素或跨段落",
        invalidBlock: "选区包含无效块",
        uneditableContent: "选区包含不可编辑内容（表格/代码/公式等）",
        crossList: "暂不支持跨列表选区的样式应用",
        crossQuote: "暂不支持跨引用块边界的样式应用",
        boundaryUnsplit: "选区边界不可拆分",
        unsupportedType: "不支持的样式类型",
        singleLineOnly: "格式化仅支持单行内选择",
        applied: "已应用样式",
        needPreviewSel: "请先在预览区选中文字，再使用「无色」",
        needSourceSel: "请先在源码中选中文字",
        formatFail: "格式化失败",
        readonly: "当前为只读模式，无法应用样式（请先开启「编辑」）",
      },
      clip: {
        empty: "剪贴板为空或无法读取",
        needCursor: "请先将光标置于源码编辑区",
        editorNotReady: "编辑器未就绪",
        pasteFail: "粘贴失败（当前位置不可编辑）",
        pasted: "已粘贴",
        delSelFail: "无法删除该选区：选区包含不能随选区删除的内容",
        cutSelFail: "已复制到剪贴板，但无法删除该选区：选区包含不能随选区删除的内容",
        selFailDetail: "文档未做修改。文首 frontmatter（文档头）不能随选区删除；其它情况请缩小选区后重试。",
        blockNameParagraph: "段落",
        blockNameHeading: "标题",
        blockNameList: "列表",
        blockNameQuote: "引用",
        blockNameTable: "表格",
        blockNameCode: "代码块",
        blockNameMath: "公式块",
        blockNameMermaid: "图示块",
        blockCount: "{name}×{n}",
        deletedSummary: "已删除：{parts}",
        pasteReplaceFail: "无法粘贴替换该选区：选区包含不能随选区删除的内容",
        pasteReplaced: "已替换选区",
      },
      assist: {
        ellipsisTop: "… 上文第 1–{to} 行",
        ellipsisBottom: "… 下文第 {from}–{total} 行",
        rangeLabel: "范围预览",
        previewModeAria: "预览模式",
        viewSource: "源码",
        viewMarkdown: "Markdown",
        rangeError: "行号无效：终点不能早于起点",
        defaultName: "新知识点",
      },
      kpSave: {
        fail: "保存失败",
        nameEmpty: "名称不能为空",
        idEmpty: "id 不能为空",
        renameConfirm: "将知识点 id「{oldId}」重命名为「{newId}」？\n全库链接配置与正文 [[…]] 将同步更新，显示文字不变。",
        migrating: "迁移 id…",
        migrateFail: "id 迁移失败",
        migrateStats: "{n} 个文件配置 · {m} 处正文",
        migrated: "id 已迁移 {old} → {new}",
        savingCfg: "保存配置…",
        updated: "已更新 {kpId}",
        updatedTags: "已更新标签 · {kpId}",
        deleteConfirm: "删除知识点「{label}」？\n配置中的条目将移除；正文不会被改写。",
        deleting: "删除中…",
        deleteFail: "删除失败",
        deleted: "已删除知识点",
        invalidRange: "行号无效",
        endBeforeStart: "终点不能早于起点",
        endBeyond: "终点第 {end} 行超出正文（共 {total} 行）；请使用编辑器行号，不是含 frontmatter 的文件行号",
        cannotSave: "无法保存",
        startEmpty: "起点第 {start} 行为空，请选择有内容的行",
        endEmpty: "终点第 {end} 行为空，请选择有内容的行",
        created: "已创建知识点",
        updatedRange: "已更新 range",
      },
    },
    langs: { "zh-CN": "中文（简体）", en: "English" },
    win: {
      controlsAria: "窗口控制",
      minimize: "最小化",
      maximize: "最大化",
      restore: "还原",
      close: "关闭",
    },
    assist: {
      rangeTag: "选中 range",
    },
    dlg: {
      kpTitle: "知识点配置",
      configTitle: "文件配置",
      assistTitle: "定位辅助",
      kpDelete: "删除知识点",
    },
    color: {
      yellow: "黄色", yellowShort: "黄",
      green: "绿色", greenShort: "绿",
      red: "红色", redShort: "红",
      blue: "蓝色", blueShort: "蓝",
      orange: "橙色", orangeShort: "橙",
      purple: "紫色", purpleShort: "紫",
      gray: "灰色", grayShort: "灰",
      noneShort: "无色",
      addShort: "添加颜色",
      addTitle: "选择颜色并添加到色板",
      hlNoneTitle: "移除高亮",
      fcNoneTitle: "移除字体色",
      customTitle: "添加自定义颜色",
      ctxHead: "自定义颜色 {hex}",
      ctxDelete: "删除该颜色",
      swatchTitle: "自定义颜色 {hex}（右键菜单可删除）",
      inPalette: "颜色 {hex} 已在色板中",
      added: "已添加自定义颜色 {hex}",
      deleted: "已删除自定义颜色 {hex}",
    },
    brush: {
      style: { bold: "加粗", italic: "斜体", highlight: "高亮", fontcolor: "字体颜色" },
      ready: "画笔已就绪：可继续点选其他样式，左键拖动涂抹一并应用；右键点击已选样式单独取消",
      cancelled: "已取消画笔",
      cancelPart: "已取消{x}，其余样式保留",
      standby: "画笔就绪：左键拖动涂抹应用{x}，右键点击已选样式取消",
      applied: "已应用{x}，继续拖动涂抹或按 Esc 退出",
      noStyle: "未选择任何样式，请先点击样式按钮或色块",
      applyFail: "样式应用失败",
    },
    srcEdit: {
      cutClipboardFailed: "剪切失败：未能写入剪贴板，内容未删除（可重试）",
    },
    app: {
      loadingStage: {
        startup: "正在启动…",
        restoring: "正在恢复窗口…",
        files: "{n} 个文件",
        knowledgePoints: "{n} 个知识点",
        subgraphs: "{n} 个子图",
      },
      status: {
        ready: "就绪",
        kbLoaded: "已加载知识库",
        kbOpened: "已打开知识库",
        kbEmpty: "未打开知识库",
        kbEmptyDetail: "点「打开知识库」选择目录",
        waitingBackend: "等待后端…",
      },
      scope: { aria: "搜索范围" },
      openKbFirst: "请先打开知识库",
      openFileFirst: "请先打开文件",
      listFailed: "列表失败",
      loading: "加载中…",
      loadFailed: "加载失败",
      apiUnavailable: "API 不可用: {fn}",
      stat: {
        kpLines: "{kp} KP · {lines} 行",
        errors: "{n} 错误",
        warnings: "{n} 警告",
        sidecar: " · 配置 {parts}",
      },
      kpListSelectFile: "请选择文件",
      kpListNoKp: "无知识点 · 右键条目或点「配置」",
      jump: {
        kpDegraded: "知识点范围解析失败，已跳到第 {line} 行",
        kpUnresolved: "知识点范围解析失败，且无可用行号，无法定位",
        kpNotFound: "跳转失败：未找到该知识点",
        kpResolveFailed: "知识点范围未能解析",        kpReason: "原因：{reason}",
      },
      kpListOnlyProposals: "无正式 KP · {n} 个标题提议",
      kpListOnlyProposalsHint: "点「配置」→ 待确认",
    },
    toolbar: {
      back: { title: "后退 (Alt+←)" },
      forward: { title: "前进 (Alt+→)" },
      open: "打开",
      openTitle: "打开知识库",
      file: "文件",
      fileTitle: "文件操作：打开 / 导入 / 新窗口 / 打开最近 / 关闭知识库 / 退出程序；导出预留",
      newWindow: "新窗口",
      newWindowTitle: "创建一个未打开知识库的新窗口",
      openRecent: "打开最近",
      openRecentTitle: "列出最近打开的知识库（点击即在当前窗口打开；当前窗口已开着其他库时另开窗口）",
      recentEmpty: "暂无最近打开的知识库",
      recentLoadFailed: "读取最近打开列表失败",
      newWindowFailed: "打开新窗口失败",
      export: "导出",
      exportTitle: "导出知识库（预留，待后续版本）",
      import: "导入",
      importTitle: "导入（AI 整理 / Markdown 目录 / 知识库包）",
      kbAgent: "创建 Trae 智能体",
      kbAgentTitle: "为本知识库生成 Trae 智能体工具包，并复制指令",
      refresh: "重新读取",
      refreshTitle: "重新读取磁盘上的文件（不重建链接与图谱）",
      build: "重建图谱",
      buildTitle: "重建链接与图谱（较慢；先同步链接配置，再重新生成图谱）",
      check: "检查",
      checkTitle: "知识库完整性检查",
      settings: "设置",
      settingsTitle: "设置",
      closeKb: "关闭知识库",
      closeKbTitle: "关闭知识库，返回欢迎页（等价于旧顶栏「退出」按钮）",
    },
    search: {
      scopeKb: "全库",
      scopeKbTitle: "搜索全库",
      scopeFile: "文件",
      scopeFileTitle: "仅当前文件",
      ph: "搜索知识点、标签…",
      title: "全局搜索（Ctrl+K · Shift+Enter 仅当前文件）",
      statusSearching: "搜索…",
      statusSearchFailed: "搜索失败",
      statusDone: "搜索完成",
      scopeFileSuffix: " · {file}",
      scopeFileNamed: "仅搜索 {file}",
      scopeKbSwitchTitle: "搜索全库（点击切换文件）",
      scopeFileSwitchTitle: "仅当前文件（点击切换全库）",
      noMatch: "无匹配 · {q}",
      semReasonNotEnabled: "语义搜索未开启（设置 → 检索）",
      semReasonNotInstalled: "未安装语义检索依赖（torch / transformers）",
      semReasonIndexEmpty: "语义索引为空",
      bodyLocateTip: " · 可在设置→检索开启「搜索正文定位」",
      bodySection: "正文定位",
      bodyLineTitle: "正文行匹配",
      resultCount: "{total} 条 · {q}{suffix}",
      scoreSem: "语义 {n}%",
      scoreLex: "字 {n}",
      tier: { high: "高", medium: "中", low: "低" },
      settings: {
        heading: "检索内核",
        noteMain: "Lexical 层（倒排 + jieba）始终开启。语义搜索使用<strong>本地</strong> sentence-transformers 模型（默认缓存于 <code>~/.cache/huggingface</code>）；首次下载后离线运行。向量索引持久化在知识库 <code>.memoria/cache/embeddings/</code>，仅对变更 KP 增量编码。",
        enableEmbedding: "启用语义搜索（Embedding）",
        noteEmbedding: "开启后工具栏搜索使用 Lexical + 语义双路合并；关闭则仅字面匹配。",
        bodyLocate: "搜索正文定位内容",
        noteBodyLocate: "KP 结果之外，在 md 正文行内 substring 匹配并定位（非 KP 命中，分级展示）。",
      },
    },
    side: {
      tabs: { aria: "资源管理器" },
      tab: { files: "文件" },
      split: { title: "拖拽调整上方面板与知识点列表占比" },
      collapseTitle: "收起侧栏",
      expandTitle: "展开文件树",
      // 0.4.7 task-136：**自动折叠态**（空间不足被响应式收起，用户本人没折叠过）专用提示。
      // 必须说清"点击展开会在空间不足时收起对话栏"——否则用户点开左栏后发现 dock 消失，
      // 会经历第二次"面板莫名不见"。只做 tooltip（稳定状态不是事件，不加 toast）。
      autoCollapsedTitle: "空间不足，已自动收起；点击展开（空间不足时会收起对话栏）",
      kp: {
        label: "知识点",
        config: "配置",
        configTitle: "文件总配置（知识点与链接）",
        "new": "新建",
        newTitle: "新建知识点（当前文件）",
      },
    },
    agent: {
      loading: { ready: "正在准备对话…" },
      loadEarlier: "加载更早的 {n} 条",
      btnTitle: "对话面板：显示 / 收起右侧对话栏",
      dockAria: "对话",
      dockResizeTitle: "拖拽调整对话栏宽度",
      dockNoSpace: "空间不足：对话栏保持隐藏，请先折叠左栏或把左栏调窄",
      net: {
        label: "网络",
        title: "允许本面板调用远端模型；关闭后禁用发送（配置项 enabled）",
      },
      model: { none: "未配置模型", netOff: "断网" },
      settings: {
        toggle: "设置",
        baseUrl: "模型端点",
        baseUrlPh: "https://…/v1",
        model: "模型",
        modelPh: "默认 deepseek-chat",
        apiKey: "密钥",
        apiKeyPh: "留空则不修改已保存的密钥",
        apiKeySet: "已保存：{masked}（输入新值才覆盖）",
        timeout: "超时（秒）",
        timeoutPh: "默认 60",
        path: "配置：{path}",
        save: "保存",
        saved: "配置已保存",
        saveFailed: "配置保存失败",
      },
      input: {
        ph: "问一个关于本知识库的问题（Enter 发送，Shift+Enter 换行）",
        aria: "对话输入",
      },
      send: "发送",
      stop: "停止",
      stopTitle: "停止本次生成：后端真取消（关闭模型流，不再消耗 token），已生成的部分文本保留",
      stopped: "（已停止）",
      history: {
        none: "（新会话）",
        capped: "（已截断）",
        delete: "删除",
      },
      messagesAria: "对话消息",
      empty: "还没有对话。回答里的「文件:行号」可点击跳转。",
      role: { user: "我", assistant: "智能体" },
      sources: "来源 {n}",
      sourcesExpandTitle: "展开引用",
      sourcesCollapseTitle: "收起引用",
      sourcesToggleTitle: "点此展开/收起引用",
      // 消息里 `@相对路径` 引用 chip 的悬停文案（文件树拖入；目录在左栏定位，文件直接打开）
      mention: {
        openTitle: "打开 {path}",
        revealTitle: "在左侧文件树中定位 {path}",
      },
      status: {
        thinking: "生成中…",
        elapsed: "{n}s",
        usage: "用量 {prompt}+{completion}={total} tokens{estimated}",
        usageEstimated: "（估算）",
        session: "会话 {id}",
        stopped: "已停止（已生成的部分文本已保留，可立刻再提问）",
        dropped: "知识库已切换，本次结果已丢弃",
        timeout: "轮询超时（后端可能仍在生成）",
      },
      // 底部状态栏的用量格（index.html `#status-agent`，js/agent-panel.js 更新）
      statusBar: {
        span: "↑{prompt} ↓{completion}",
        spanCache: " · 命中 {rate}",
        line: "本轮：输入 {prompt} / 输出 {completion} / 合计 {total} tokens",
        cache: "缓存：命中 {hit} / 未命中 {miss} / 命中率 {rate}",
        cacheUnknown: "缓存：未知（端点未上报，或为本次改动之前的旧会话）",
        estimated: "（本轮用量为估算值，端点未返回 usage）",
        session: "本会话累计 {turns} 轮：输入 {prompt} / 输出 {completion} / 合计 {total} tokens",
        sessionCache: "本会话累计缓存：命中 {hit} / 未命中 {miss} / 命中率 {rate}",
        hint: "点击打开对话面板",
      },
      err: {
        unknown: "未知错误",
        no_kb: "请先打开知识库",
        empty_question: "请输入问题",
        net_disabled: "已关闭「网络」，请在设置 → 对话里开启后再提问",
        no_base_url: "未配置模型端点，请在上方「设置」里填写 base_url",
        busy: "上一个问题仍在生成，请先「停止」或等它结束后再试",
        unknown_job: "任务已失效（可能已重启），请重新提问",
        unknown_session: "会话不存在或已删除",
        sessionFailed: "会话读取失败",
        cancelFailed: "停止失败（本地已停止轮询）",
        config: "模型配置不可用",
        askFailed: "生成失败",
        auth: "端点认证失败",
        credential: "密钥缺失或非法",
        rateLimit: "被端点限流，请稍后重试",
        quota: "账户配额或余额不足",
        timeout: "模型请求超时",
        context: "请求超出模型上下文窗口",
        transport: "网络传输失败",
        server: "端点服务端错误",
        emptyResponse: "模型返回空响应",
        protocol: "端点响应不符合协议",
        invalidRequest: "请求被端点拒绝",
      },
    },
    view: {
      source: "源码",
      sourceTitle: "源码",
      preview: "预览",
      previewTitle: "Markdown 预览",
      split: "分栏",
      splitTitle: "分栏",
      toggleAria: "视图模式",
    },
    edit: {
      mode: {
        aria: "编辑模式",
        title: "编辑模式：点击定位光标（再次点击关闭）",
        browseTitle: "浏览模式：点击链接（再次点击开启编辑）",
        btn: "编辑",
      },
      fmt: {
        aria: "格式工具",
        boldTitle: "加粗 (Ctrl+B)：左键涂抹/切换，右键取消",
        italicTitle: "斜体 (Ctrl+I)：左键涂抹/切换，右键取消",
        highlightTitle: "荧光笔：选色后左键涂抹，右键取消",
        fontcolorTitle: "字体颜色：选色后左键涂抹，右键取消",
        image: "图片",
        imageTitle: "插入图片（复制入库 .memoria/images；需先将文本光标置于预览区域）",
      },
      block: {
        aria: "块编辑工具",
        lang: "语言",
        none: "无",
        editCodeBlock: "编辑代码块",
        editMermaid: "编辑思维导图",
        type: "类型",
        flow: "流程图",
        sequence: "序列图",
        class: "类图",
        state: "状态图",
        er: "ER图",
        gantt: "甘特图",
        editMathBlock: "编辑数学公式",
        symbols: "符号",
        editTable: "编辑表格",
        addRow: "添加行",
        addRowShort: "+行",
        addCol: "添加列",
        addColShort: "+列",
        editImage: "编辑图片",
        align: "对齐",
        alignLeft: "左对齐",
        alignLeftShort: "左",
        alignCenter: "居中",
        alignCenterShort: "中",
        alignRight: "右对齐",
        alignRightShort: "右",
        size: "大小",
        imgWidth: "图片显示宽度",
        name: "名称",
        nameSize: "名称字号",
        nameToggle: "显示/隐藏图片名称",
        nameOn: "名称:开",
        nameOff: "名称:关",
        editInlineMath: "编辑行内公式",
      },
    },
    welcome: { open: "打开知识库", tagline: "snippet range · 链接跳转 · 导航栈" },
    dialog: { closeTitle: "关闭" },
    modal: { settings: "设置" },
    settings: {
      tab: {
        graph2d: "2D 图谱",
        graph3d: "3D 图谱",
        groups: "节点群",
        search: "检索",
        check: "检查",
        view: "显示",
      },
      reset: "恢复默认",
      configPath: "设置保存在程序目录：{path}",
      display: {
        themeGroup: "主题",
        themeLabel: "界面主题",
        themeSystem: "跟随系统",
        themeDark: "深色",
        themeLight: "浅色",
        themeNote: "切换即时生效并自动保存；“跟随系统”会随系统外观自动改变。",
        langGroup: "语言",
        langLabel: "界面语言",
        langNote: "选择后界面文案即时切换并自动保存。",
        text: "文字",
        fontNote: "作用于源码、分栏与预览区正文；标题/代码块/引用随比例缩放。",
        fontSize: "字号",
        fontDefault: "默认 {def}px，范围 {min}–{max}px。",
        uiScaleGroup: "界面整体缩放",
        uiScaleNote: "对整个应用界面按比例缩放（等价于浏览器 Ctrl+±）。",
        contentMinGroup: "文档区宽度",
        contentMinLabel: "文档区保底宽度（px）",
        contentMinNote: "文档区最小保留宽度。调大后，窗口变窄时对话栏会更早自动隐藏，把空间让给文档。",
        contentMinHint: "范围 180–560，默认 {def}；改完立即生效并保存。",
        uiScale: "缩放比例",
        uiScaleHint: "快捷键：Ctrl+= 放大 / Ctrl+- 缩小 / Ctrl+0 复位 100%。",
        resetScale: "复位为 100%",
      },
    },
    check: {
      modalTitle: "知识库检查",
      rerun: "重新检查",
      copy: "复制报告",
      copyDone: "检查报告已复制到剪贴板",
      copyFailed: "复制失败，请手动选择文本复制",
      report: {
        title: "知识库检查报告",
        time: "检查时间",
        statLine: "文件 {files} · 错误 {errors} · 警告 {warnings}",
        noItems: "（无）",
      },
      kbName: "知识库",
      pending: "待配置",
      badge: {
        error: "错误",
        warning: "警告",
        tooltipMixed: "{err} 错误 · {warn} 警告",
        tooltipErrors: "{n} 错误",
        tooltipWarnings: "{n} 警告",
      },
      open: "打开",
      openFile: "打开文件",
      openFileNamed: "打开 {file}",
      empty: "暂无检查结果",
      noProblems: "未发现配置或图谱问题。",
      summaryChecked: "已检查 {files} 个 Markdown 文件",
      word: {
        error: "错误",
        errors: "错误",
        warning: "警告",
        warnings: "警告",
      },
      stat: {
        head: "检查",
        pass: "检查通过",
        errors: { one: "{n} 错误", many: "{n} 错误" },
        warnings: { one: "{n} 警告", many: "{n} 警告" },
        graphTodo: "图谱 {n} 处待配置",
        graphIssuesFile: "图谱建边 {n} 处 · {file} · 点击定位",
        graphIssuesKb: "图谱建边 {n} 处 · {file}{more} · 点击打开",
        moreFiles: " 等 {n} 文件",
      },
      section: {
        kb: "全库",
        pathMoves: "路径变更",
        manifest: "文件清单",
        graphEdges: "图谱建边",
      },
      repairBtn: "修复路径",
      syncManifestBtn: "更新文件清单",
      note: {
        pathMovesRepair: "检测到文件移动/重命名。请先修复路径（会同步更新元数据、待确认项与文件清单）；在此完成前请勿「更新文件清单」。",
        manifestBaseline: "首次打开：已建立文件清单（{docs} 个文档）",
        manifestConsistent: "文件清单与磁盘一致（{docs} 个文档）",
      },
      pathmove: {
        match: "内容 hash 匹配",
        drift: "配置路径漂移",
      },
      confirm: {
        repair: "修复检测到的路径变更？\n将更新元数据路径、待确认项与文件清单。",
      },
      status: {
        syncStart: "更新文件清单…",
        manifestUpdated: "文件清单已更新",
        syncFailed: "同步失败",
        repairing: "修复路径…",
        pathRepaired: "路径已修复",
        repairFailed: "修复失败",
        checkFailed: "检查失败",
        graphEdgeAt: "图谱建边 · {file}",
        repairedStats: "{done}/{total} 处",
      },
      countDocs: "{n} 个文档",
      hint: {
        file: "{label}：{message}",
        kb: "全库 {n} 处 · {file}{more}：{message}",
      },
      settings: {
        heading: "静默检查",
        noteMain: "在后台定期校验知识库；发现错误时「检查」按钮显示红色角标，仅警告时显示黄色角标。底栏统计同步着色。",
        interval: "检查间隔",
        enabled: "启用静默检查",
        noteOff: "间隔设为「关闭」时不进行后台检查；打开知识库时仍会执行一次检查。",
        off: "关闭",
        seconds: "{n} 秒",
        minutes: "{n} 分钟",
      },
    },
    menu: {
      cursorPos: "光标位置",
      paste: "粘贴",
      pasteHint: "将剪贴板内容插入到光标位置",
      insertImage: "插入图片",
      insertImageHint: "选择图片并复制入库 .memoria/images",
      copy: "复制",
      copyHint: "复制选中文本",
      copyDone: "已复制：{text}",
      copyFailed: "复制失败",
      copyMarkdown: "复制 Markdown",
      copyMarkdownHint: "复制选中片段对应的源码",
      bold: "加粗",
      italic: "斜体",
      highlight: "高亮",
      fontColor: "字体颜色",
      createLink: "创建链接…",
      makeKp: "设为知识点…",
      linkUnbound: "未绑定目标",
      linkMulti: "多目标链接",
      linkResolved: "已解析",
      linkEdit: "编辑链接…",
      copyTargetKey: "复制目标键",
      copyDisplayText: "复制显示文字",
      linkDetach: "从跳转入口移除此处",
      linkDetachHint: "仅解除本处 [[…]]，保留链接配置",
      linkRemoveRoute: "移除 [[]] 并删除路由",
    },
    link: {
      selectTarget: "选择跳转目标",
      viewAll: "查看全部链接",
      saveJump: "保存并跳转",
      confirmJump: "确认跳转",
    },
    import: {
      conflictTitle: "导入冲突",
      resultTitle: "导入结果",
      copyReport: "复制报告",
      confirmImport: "确认导入",
      preScanning: "导入预扫描中…",
      preScanFailed: "预扫描失败",
      failed: "导入失败",
      running: "导入中…",
      doneTitle: "导入完成",
      doneStats: "{files} 文件 · {kp} KP",
      chooseTitle: "选择导入源",
      kindFlat: "AI 整理（平面文件）",
      kindFlatDesc: "外部 Agent 产出的 --- 分段 .txt",
      kindMdDir: "Markdown 目录",
      kindMdDirDesc: "选择目录递归迁移 .md（纯文件直接入库，frontmatter 建 KP）",
      kindBundle: "知识库包",
      kindBundleDesc: "合并完整包（.md + sidecar）",
      picking: "正在打开文件选择…",
      copyAgentPrompt: "Agent 整理提示词",
      copyAgentPromptDesc: "打开并复制发给外部 Agent 的整理提示词",
      promptTitle: "Agent 整理提示词",
      promptLoading: "正在加载提示词…",
      copyPrompt: "复制提示词",
      viewFormatDoc: "查看格式说明（Markdown 支持）",
      formatDocTitle: "格式说明：Markdown 支持",
      formatDocSource: "来源：docs/reference/preview-formats.md（渲染/样式/交互的权威规格）",
      copyDoc: "复制格式说明",
      backToPrompt: "返回提示词",
      promptUsage1: "复制下方提示词，连同你的原始知识文本一起发送给 AI Agent。",
      promptUsage2: "Agent 会返回按 Memoria 平面格式整理的文件（--- 分段 .txt）。",
      promptUsage3: "回到本程序使用「导入」→「AI 整理（平面文件）」接收并预览。",
      promptUsage4: "提示词单一事实源：resources/agent-prompts/organize.zh-CN.md",
      previewTitle: "导入预览",
      pvSummary: "新建 {filesNew} · 覆盖 {filesOverwrite} · 重命名 {filesRename} · 跳过 {filesSkip} · 无变更 {filesUnchanged} · 新增 KP {kpNew} · 冲突 {conflicts}",
      copyJson: "复制反馈(JSON)",
      copyMarkdown: "复制反馈(Markdown)",
      applyAll: "应用到全部",
      applyAllPh: "应用到全部冲突的操作（skip / overwrite / rename）：",
      applyAllInvalid: "无效操作，请输入 skip / overwrite / rename",
      secConflicts: "冲突",
      confKindFile: "文件",
      confKindKp: "KP",
      newRelPh: "新文件相对路径",
      secFiles: "文件清单",
      secKp: "知识点清单",
      rangePending: "（待配置范围）",
      noKp: "无知识点（纯文件入库）",
      act_new: "新建",
      act_overwrite: "覆盖",
      act_rename: "重命名",
      act_skip: "跳过",
      act_unchanged: "无变更",
      resultPartial: "部分完成，详见下方错误",
      resultStats2: "新建文件 {files} · 无变更 {unchanged} · 覆盖 {overwritten} · 重命名 {renamed} · 跳过 {skipped} · sidecar {sidecars} · 导入 KP {imported}",
      resultStatsKp: "KP：新增 {imported} · 覆盖 {overwritten} · 重命名 {renamed} · 跳过 {skipped}",
      scanSummary: "共 <strong>{files}</strong> 个文件，<strong>{sections}</strong> 个段落，<strong>{kps}</strong> 个 KP 声明。",
      conflictCount: "检测到 <strong>{n}</strong> 处 KP id 冲突：",
      sourceLine: "来源: {source}:{line} → 已存在: {file} ({name})",
      skip: "跳过",
      overwrite: "覆盖",
      rename: "重命名",
      newIdPh: "新 KP id",
      copyDone: "冲突报告已复制",
      resultOk: "导入成功",
      resultStats: "写入 <strong>{files}</strong> 个文件，导入 <strong>{imported}</strong> 个 KP，覆盖 <strong>{overwritten}</strong> 个，重命名 <strong>{renamed}</strong> 个，跳过 <strong>{skipped}</strong> 个。",
      errorsLabel: "{n} 个错误：",
    },
    kbAgent: {
      title: "为知识库创建 Trae 智能体",
      copyPrompt: "复制指令",
      copied: "指令已复制",
      copyFailed: "复制失败，请手动选择并复制",
      failed: "创建 Trae 智能体失败",
      running: "正在生成智能体工具包…",
      done: "智能体工具包已生成",
      usageTitle: "使用步骤",
      dir: "智能体目录：{dir}",
      written: "写入 {n} 个文件：",
      skipped: "跳过 {n} 个已存在且一致的文件：",
      step1: "在 Trae 中打开本知识库目录",
      step2: "新建自定义智能体",
      step3: "把下面的指令粘贴为「指令」",
      step4: "之后即可对话：讲解 / 撰写 / 复习",
      autoUpdated: "已为知识库补写 Trae 智能体工具包（{n} 个文件）",
    },
    preview: {
      math: {
        timeout: "MathJax 加载超时",
        texError: "TeX 错误",
        noRendered: "未检测到已渲染公式",
        texErrors: "{n} 处 TeX 错误",
        rawDelims: "{n} 处未处理定界符",
        notReady: "MathJax 未就绪",
      },
      mermaidFail: "Mermaid 渲染失败: {msg}",
      markedMissing: "marked 未加载",
      lightboxHint: "滚轮缩放 · 左键拖拽平移 · Esc 或右键退出", mermaidZoom: "放大查看（点击）", mermaidZoomIn: "放大", mermaidZoomOut: "缩小", mermaidFit: "适配", mermaidFullscreen: "全屏", mermaidZoomLevel: "缩放 {p}%",
      link: {
        unresolved: "未绑定目标 · {key}（{total} 个目标均无法解析）",
        multi: "多目标链接 · {resolved}/{total} 可跳转",
        routed: "路由链接 · 跳转到 {target}",
        jump: "跳转到 {key}",
        title: "链接跳转",
      },
      loadNotReady: "预览模块未加载",
      rendering: "渲染中…",
      renderFail: "预览失败: {e}",
      okDetail: "预览 OK · 公式 {rendered}/{expected}",
      failDetail: "公式 {rendered}/{expected} · 有问题",
      brief: "预览",
      incomplete: "预览未完全成功",
      selfcheck: "预览自检：{parts}",
      linkAuditHint: "链接一致性：{n} 个配置入口未在正文中挂接为可点击 [[…]] · 请打开「配置 → 链接」点击「挂接…」",
    },
    graph: {
      hint: {
        idle3d: "左键旋转 · 滚轮缩放 · 点击跳转 · 悬停正文链接可高亮",
        idle2d: "滚轮缩放 · 拖空白平移 · 点击跳转 · 悬停正文链接可高亮",
        preview3d: "左键旋转 · 滚轮缩放 · 悬停节点查看详情",
        preview2d: "悬停节点查看完整信息",
      },
      // KGViz D-KGV-03：连续分位大小是相对量 ⇒ tooltip 必须显示 degree 绝对原值
      hover: {
        degree: "连接数 {n}",
      },
      group: {
        allLabel: "全部",
        allTitle: "全部节点群（横向瀑布流）",
        tabTitle: "{name} · {size} 节点 · {edges} 边",
      },
      build: {
        building: "构建中…",
        buildingDetail: "同步链接配置并生成图谱",
        failed: "构建失败",
        done: "构建完成",
        doneDetail: "{msg} · {n} 处待人工配置",
        doneKinds: "{stats}（{kinds}）",
      },
      loadFailed: "图谱加载失败",
      overlay2d: "滚轮缩放 · 拖空白平移 · 点击跳转",
      overlay3d: "左键旋转 · 滚轮缩放 · 点击跳转",
      // 0.5 多层次图谱（B4.1）：feature flag + legacy 回退的可见文案
      multilevel: {
        beta: "多层次图谱（Beta）",
        rendererLabel: "2D 图谱引擎",
        rendererMultilevel: "多层次（0.5）",
        rendererLegacy: "旧版 KGviz",
        rendererNote: "「多层次」使用 0.5 选择性渲染（默认一跳、只画取景结果）；「旧版 KGviz」保留 0.4.10 行为，可随时切回。",
        fallbackLegacy: "多层次图谱暂不可用，已回退旧版视图",
        unavailable: "多层次图谱后端未就绪（等待只读 RPC）",
        loading: "多层次图谱加载中…",
        empty: "当前视图没有可显示的节点",
        filterLabel: "维度",
        dimensionA: "关联扩展 A",
        dimensionH: "层级包含 H",
        expandFull: "全展开",
        expandDefault: "默认（一跳）",
        legendTitle: "图例",
        legendKp: "知识点",
        legendCluster: "簇",
        legendGroup: "组 / 子图",
        legendCollapsed: "未展开成员",
        drillCrossEdges: "跨组边 {n}",
        drillRootCourse: "课程",
        legendEdgeSemantic: "语义边",
        legendEdgeStructural: "结构边",
        legendEdgeReference: "引用边",
        legendEdgeExtend: "关联/联想边",
        suppressed: "已隐藏 {n}（S4 预算）",
        levelFailed: "该层级不可用：{msg}",
      },
      labelModes: {
        name_short: "名称（缩短）",
        id: "知识点 ID",
        name: "名称（完整）",
        smart: "智能摘要（M4 检索引擎）",
      },
      sample: {
        rlOverview: { name: "RL 概览", desc: "子目录示例 — 学习路径概览" },
        mdp: { name: "马尔可夫决策过程", desc: "强化学习的数学基础框架" },
        bellman: { name: "贝尔曼方程" },
        policyGradient: { name: "策略梯度" },
      },
      settings: {
        nodeLabel: {
          heading: "节点标签",
          note: "画布上为<strong>短标签</strong>；悬停侧栏/预览区显示 ID、文件与说明。智能摘要留待 M4 检索引擎。",
          display: "显示策略",
          maxLen: "缩短字数",
        },
        layout: {
          t2d: "2D 布局",
          t3d: "3D 布局",
          note: "力导向参数；2D/3D 各自独立布局，参数名共用。",
          linkDistance: "边长",
          repulsion: "斥力",
          linkStrength: "边拉力",
          centerStrength: "向心力",
          spreadFactor: "初始散布",
          nodeRadius: "节点半径",
          arrowSize: "箭头大小",
          zoomNote2d: "缩放：滚轮灵敏度与范围。",
          zoomNote3d: "缩放：相机距离范围与灵敏度。",
          zoomSensitivity: "缩放灵敏度",
          zoomMin2d: "最小缩放",
          zoomMax2d: "最大缩放",
          zoomMinDist3d: "最近距离",
          zoomMaxDist3d: "最远距离",
          alphaNote: "模拟 Alpha：余温、衰减与拖拽加热。",
          alphaMin: "最低 alpha",
          alphaDecay: "衰减率",
          alphaTarget: "初始余温",
          dragReheat: "拖拽加热",
          dragReleaseReheat: "松手加热",
        },
        style: {
          heading: "图谱样式",
          note: "标准为经典渲染；银河样式把节点呈现为星空星点（亮度随连接度变化，重要节点更亮更大），布局仍为力导向，交互高亮保持不变。光晕强度 2D/3D 各自独立调节。",
          label: "视觉样式",
          standard: "标准",
          galaxy: "银河 Galaxy",
          glow: "光晕强度",
        },
        groups: {
          heading: "节点群",
          note: "并查集闭包分量；侧栏第二行页签对 2D/3D 通用。M4 可接入智能命名与排序。",
          distLabel: "分布模式",
          distGrid: "群组网格",
          distScatter: "散落",
          distNote: "「全部」页签的初始摆位。<strong>群组网格</strong>：每个群摆到网格格位（群间距 = 格距），群之间互不排斥，群一多就容易叠成一团。<strong>散落</strong>：群心随机撒在圆盘内、不给群锚点，改由「向原点中心力 + 群间排斥」自然铺开 —— 没有连边的孤立节点会被挤到外围散落，不会被钉在格子上。",
          label: "页签命名",
          hubName: "Hub 名称",
          hubId: "Hub ID",
          smart: "智能命名（M4 占位）",
          maxLen: "页签最大字数",
          spacing: "「全部」群间距",
          sort: "群页签排序",
          bySize: "按规模（默认）",
          hideSingle: "隐藏单节点群页签",
          placeholder: "M4 占位",
          futureTitle: "后续版本",
        },
        preview: {
          heading: "示例预览",
          resize: "拖拽调整预览高度",
        },
      },
      view3d: {
        notLoaded: "THREE.js 未加载",
      },
    },
    img: {
      title: "图片管理",
      openTitle: "打开图片管理",
      menuLabel: "图片管理…",
      missing: "[图片缺失]",
      loading: "加载中…",
      refresh: "刷新",
      diagnose: "检查异常引用",
      cleanup: "清理未使用图片",
      statSummary: "共 {total} 张图片 · 已引用 {used} · 未使用 {unused}",
      emptyKb: "知识库暂无图片资产",
      tagUsed: "已引用 {n}",
      tagUnused: "未使用",
      listSep: "、",
      refsUsed: "被 {files} 引用",
      refsUnused: "未被任何文档引用",
      insert: "插入",
      delete: "删除",
      atLine: "（{doc} 第 {line} 行）",
      edit: {
        replace: "替换图片",
        deleteRef: "删除图片（仅删引用）",
        replaceFailed: "替换失败",
        notImageLine: "该行不是标准图片语法",
        replaced: "图片已替换",
      },
      diag: {
        title: "检查异常图片引用",
        failed: "检查失败",
        clean: "未发现异常引用",
        unregTitle: "已引用但未注册（{n}）—— {reason}",
        unregReason: "文件名含空格/中文且未用尖括号包裹，保存时会被误判为未使用而删除",
        fix: "一键修复为尖括号格式",
        missingTitle: "引用格式正常但文件缺失（{n}）",
        fileMissing: " ⚠ 文件已缺失，需重新放入 images",
        fileNotExists: "文件不存在",
      },
      status: {
        fixDone: "修复完成",
        rewritten: "已改写 {n} 处引用",
        fixFailed: "修复失败",
      },
      insert: {
        openDocFirst: "请先打开一个文档再插入图片",
        importFailed: "图片入库失败",
        stored: "图片已入库",
        done: "已插入图片",
        failed: "插入失败",
        noEditor: "无法写入源码编辑器",
      },
      del: {
        blockedTitle: "无法删除",
        blockedBody: "该图片被其他文档引用，当前文档未引用它。\n需先在引用它的文档中移除引用，或使用“清理未使用图片”。",
        gotIt: "知道了",
        refTitle: "删除引用",
        refBody: "该图片在当前文档有 {n} 处引用。\n将从当前文档移除这些引用（磁盘文件保留）。",
        onlyRefs: "仅删引用",
        refsDone: "已删除图片引用（磁盘文件保留）",
        fileTitle: "删除图片文件",
        fileBody: "“{name}”未被任何文档引用。\n确定从 .memoria/images/ 删除该文件吗？此操作不可恢复。",
        fileBtn: "连文件删",
        fileDone: "已删除图片文件",
        failed: "删除失败",
        fileGone: "文件不存在",
      },
      cleanup: {
        none: "没有未使用的图片",
        title: "清理未使用图片",
        body: "发现 {n} 张未被任何文档引用的图片：{names}{more}\n\n确定删除这些文件吗？此操作不可恢复。",
        more: " 等 {n} 张",
        btn: "清理",
        done: "已清理 {n} 张未使用图片",
        doneList: "已清理 {n} 张未使用图片：{files}",
        failed: "清理失败",
      },
    },
    tree: {
      empty: "无 Markdown 文件",
      newFile: "新建文件",
      newFolder: "新建文件夹",
      rename: "重命名",
      delete: "删除",
      renameTitle: "重命名文件",
      renameDirTitle: "重命名文件夹",
      renamePh: "输入新文件名（自动补 .md）",
      renameDirPh: "输入新的文件夹名",
      dirRenamed: "已重命名文件夹",
      dirRenamedSynced: "并已同步 {files} 个文档、{sidecars} 个侧车、{pending} 条待确认",
      newFilePh: "输入文件名（自动补 .md）",
      newFolderPh: "输入文件夹名",
      createBtn: "创建",
      deleteTitle: "删除文件",
      deleteBody: "确定删除「{name}」？此操作不可恢复。",
      renameFail: "重命名失败",
      renamed: "已重命名",
      renamedSynced: "已重命名并同步 {n} 处链接引用（{m} 个文件正文、{s} 个侧车）",
      deleteFail: "删除失败",
      deleted: "已删除",
      createFail: "创建失败",
      created: "已创建",
      createdFolder: "已创建文件夹",
    },
  };
  // ===== 2026-09-19 追加：状态 bar **余额槽的成本浮层**（悬停显示命中/未命中的 tokens 与金额）=====
  // 键路径不变（仍是 `agent.statusBar.*`），只是定义点挪到文件末尾 —— 往上面的 `statusBar` 字面量里插键会把
  // 其后所有行推位、牵动 01/02/04/06/07/08/09 篇里十余处 `zh-CN.js:<行号>` 锚点，故按"追加"纪律落在这里。
  // 金额的单位写作「元」（与用户指定格式一致）；数值由 `agent-panel.js::moneyText()` 格式化，不含货币符号。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.statusBar, {
    costLine: "命中:{hitTokens}tokens({hitCost}元)，未命中:{missTokens}tokens({missCost}元)",
    costNote: "本会话累计（仅输入，不含输出）。按 {model} 官方价目表（{date}）逐轮定峰谷价；高峰时段单价翻倍。",
    costEmpty: "本会话暂无可计价的用量（无记录 / 旧记录缺缓存明细 / 该模型未收录定价）。按 {model} 官方价目表（{date}）。",
  });
  // ===== 2026-09-19 追加：左栏第 4 页签「历史」= **会话选择**（从右侧 dock 那个原生 `<select>` 迁来）=====
  // 与上面两条同样走"文件末尾 Object.assign / 直接挂新对象"，避免推位文件上半部所有 `zh-CN.js:<行号>` 锚点。
  // 列表行 = 两行式：标题（一行省略）+ 元信息（轮数 · 相对时间 · 截断标记），行内动作在右侧（删除需点两次）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].side.tab, {
    history: "历史",
    historyTitle: "对话历史：列出本库的历史会话，点一条载入右侧对话栏",
  });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.history, {
    currentLabel: "当前会话",
    open: "历史",
    openTitle: "打开左栏「历史」页签（列出本库全部会话）",
  });
  g.MEMORIA_LOCALES["zh-CN"].agent.historyList = {
    newChat: "＋ 新会话",
    newChatTitle: "开一段新对话（当前会话仍留在列表里）",
    filterPh: "过滤标题…",
    empty: "本库还没有历史会话 · 首次提问后自动保存",
    filtered: "没有匹配「{q}」的会话",
    turns: "{n} 轮",
    current: "当前",
    deleteTitle: "删除这条会话（点两次确认）",
    deleteArm: "确认删除",
    justNow: "刚刚",
    minutesAgo: "{n} 分钟前",
    hoursAgo: "{n} 小时前",
    daysAgo: "{n} 天前",
  };

  // ===== 2026-09-19 追加：设置弹窗新增「对话」页签（原 dock 头部那个「设置」内嵌面板搬来）；2026-09-23 **页签改名「Agent」** =====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 页签内其余文案**复用既有键**（`agent.settings.baseUrl|model|apiKey|timeout|save|path|apiKeySet`、
  // `agent.net.label|title`）—— 尤其 `agent.net.title` 已写明"关闭后禁用发送"，故不再新造说明文案；页内两个可折叠子版块的标题键见文件末尾 `settings.section.*`。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings.tab, {
    agent: "Agent",
  });

  // ===== 2026-09-19 追加：状态 bar 第四槽由「历史（N 轮）」改为**本会话缓存命中率** =====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // `{rate}` 由前端填（未知时是「—」）；命中率口径与底部 `#status-agent` 的「命中 xx%」同源。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.statusBar, {
    hitRate: "缓存命中率 {rate}",
  });

  // ===== 2026-09-19 追加：跨会话引用（M2 收尾，`session-reference`）=====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // `agent.mention.*` 是文件引用 chip 的既有段，这里只补会话 chip 的 tooltip。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.mention, {
    sessionTitle: "会话引用「{id}」：点击切到左栏「历史」页签并高亮该会话",
  });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.historyList, {
    quote: "引用",
    quoteTitle: "在输入框引用这条会话（不切换当前会话）",
  });

  // ===== 2026-09-19 追加：助手气泡内「思考过程」折叠块标题（AG08）=====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    think: "思考过程",
  });

  // ===== 2026-09-19 追加（AG11）：流式中间缓冲「等待区」的提示语 =====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // `fence` / `math` / `frontmatter` 分别对应未闭合的代码块 / `$$` 公式块 / 文首 frontmatter；
  // 普通半行（未完成的一行）不给进度条、只显示原文，故无对应键。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    stream: {
      fence: "正在补全代码块…",
      math: "正在补全公式块…",
      frontmatter: "正在读取文档头…",
    },
  });

  // ===== 2026-09-19 追加：助手气泡下的**本轮用量行**（`agent.usage.line`）=====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 口径：`{hit}`=本轮缓存命中 token、`{miss}`=本轮未命中 token、`{total}`=两者之和；端点未上报
  // 缓存字段时前端把前两项写成「—」，`{total}` 回落为端点上报的 `total_tokens`（绝不臆造 0）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    usage: { line: "用量 {hit}(命中)+{miss}(未命中)={total} tokens", rate: "命中率 {rate}" },
  });

  // ===== 2026-09-19 追加：状态 bar 的刷新间隔（设置弹窗「对话」页签，`#agent-refresh`）=====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 七档一一对应 `agent-panel.js::STATUS_REFRESH_CHOICES`（值 = 毫秒）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.settings, {
    refreshLabel: "刷新间隔",
    refresh5s: "5 秒",
    refresh15s: "15 秒",
    refresh30s: "30 秒",
    refresh1m: "1 分钟",
    refresh5m: "5 分钟",
    refresh10m: "10 分钟",
    refresh1h: "1 小时",
  });
  // ===== 2026-09-20 追加：助手气泡尾的「生成中… Ns」指示器（`.-agent-generating`）=====
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 口径（用户："把『生成中』放在 agent 最后一次对话进行时的末尾"）：本轮生成期间挂在**末条助手气泡**
  // 末尾、每秒刷新秒数。原下方状态行 `#agent-status` 的基词「生成中…」已于 2026-09-21 随该行撤除 ⇒ 只剩这一处。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    generating: "生成中… {n}s",
  });
  // ===== 2026-09-20 追加：选区悬浮「加入对话」（`#-agent-sel-add`，逻辑见 js/agent-panel.js 末尾块）=====
  // 同走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 口径：按钮只在**非空选区**落在预览区 / 源码区且已打开文件时出现；点它把**当前文件**的
  // `@相对路径` 插到输入框上次光标处（`insertMention()` 同一条路径）。选中的**文字本身不进请求**。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    selAddAction: "加入对话",
    selAddTitle: "把当前文件的 @路径 插入对话输入框（插在上次光标处；选中的文字本身不会进入请求）",
  });

  // ===== 2026-09-20 追加：选区引用的「位置」（覆写上面两条 `selAdd*` + 气泡片段两条新键）=====
  // 同走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 口径变化（用户："实际写入对话的仍然只是 `@文件名`，根本没有标出对应内容的源码位置"）：
  // 现在写入的是**带位置的引用 token** —— 源码区/预览区选区 ⇒ `@路径#L<起>-L<止>`（预览区按**块级**
  // 源码行映射，见 `agent-panel.js` 末尾块）；消息气泡选区 ⇒ 会话片段引用
  // `@[标题](dsh-session:…#seq:<n>)`。选中的**文字本身仍不进请求**（正文由模型自己 `read_document` 取）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    selAddAction: "加入对话",
    selAddTitle: "把选中的位置作为引用插入输入框（写 `@路径#L12-L30` 行区间；选中的文字本身不会进入请求）",
    selAddActionSeq: "引用本段",
    selAddTitleSeq: "把选中的这段对话作为会话片段引用插入输入框（`…#seq:<n>`；不会切换当前会话）",
  });
  // ===== 2026-09-20 追加：区间引用的「起止」（列号 + 对话内 chip）=====
  // 同走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 口径（用户："显示区域引用定位得有开始行号字符号和结束行号字符号…对话内的引用没有渲染，也没有开始结束的标记"）：
  // 选区 token 现在可带**列号**（`@路径#L3C2-L5C7`）；user / assistant 气泡把它渲染成 chip，
  // 正文显示 `路径 起–止`，悬停用本键把「起 / 止」写全（列缺省时只给行号）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    rangeChipTitle: "引用：{path} 起 {from} → 止 {to}（列号按 1 起字符位置；点击打开该文件并定位起始行）",
    sessionChipTitleSeq: "会话片段引用：{id} 的第 {seq} 段对话（点击在「历史」里高亮该会话，不切换当前会话）",
  });
  // ===== 2026-09-20 追加：历史行的**右键菜单**（重命名 / 删除）+ 悬浮提示 =====
  // 同走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  // 口径（用户："每一行的「删除」做到右键下拉菜单，菜单还要添加「重命名」，悬浮提示右键更多操作"）：
  // 行内按钮退役 ⇒ 行动作只能从右键菜单进入，故 `rightClickMore` 是**唯一的发现有入口**，必须常显；
  // 删除由"行内点两次"改为**确认弹窗**（`deleteTitle` / `deleteBody`）；重命名追加一条 `session/title`。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.historyList, {
    rightClickMore: "右键查看更多操作（重命名 / 删除）",
  });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.history, {
    rename: "重命名",
    renameTitle: "重命名会话",
    renamePh: "输入新的会话标题（最长 120 字节）",
    renameFail: "重命名失败",
    deleteTitle: "删除会话",
    deleteBody: "删除会话「{name}」？该会话在磁盘上的记录会被移除，不可恢复。",
    busyLock: "生成中：请先停止或等本轮结束，再改这段会话",
  });
  // ===== 2026-09-20 追加：写冲突保护（§9）—— stale_write 三选一弹窗文案 =====
  // 口径见 docs/design/agent-plugin-design.md §9（人已拍板）：盘上版本权威、人的当下操作最高、
  // 冲突由人**明示**决定（重载 / 以我为准 / 稍后）；`force` 覆盖前会先备份，故文案里点明"可撤销"。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"], {
    writeConflict: {
      title: "文件已被改动",
      body: "{path} 在磁盘上已被其它窗口或智能体修改；你的这次编辑基于旧版本，尚未写入。",
      reload: "重载（丢弃我的编辑）",
      force: "以我为准（先备份再覆盖）",
      later: "稍后",
      reloaded: "已重新载入磁盘上的版本",
      forced: "已按你的版本覆盖；原磁盘版本已备份，可撤销",
      forceFail: "覆盖失败",
    },
  });

  // ===== 2026-09-20 追加：计划确认卡（M3a ④，`js/plan-confirm.js`）=====
  // 口径见 docs/design/agent-plugin-design.md §9：先看（dry-run 逐行 diff）后写、逐条勾选、
  // 盘上版本一变即整批拒、写期间人机保存让路、写完可撤销。
  // 卡片挂在**对话栏**里（`#agent-messages` 一条聊天项），对话栏不可用时回落弹窗。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"], {
    plan: {
      role: "计划确认",
      title: "计划确认",
      summary: "共 {ops} 项操作、影响 {files} 个文件",
      apply: "应用选中的 {n} 项",
      applying: "正在写入…",
      needSelect: "至少勾选一项",
      discard: "放弃",
      dirty: "当前文件有未保存的修改，已拒绝写入；请等保存完成后再试",
      doneTitle: "已写入",
      done: "已完成 {n} 项操作（txid {txid}）",
      failedTitle: "写入失败",
      failed: "写入失败",
      undo: "撤销一步",
      undoTitle: "撤销上一步写入（栈指针 −1；会先把当前版本另存为一个备份批次，覆盖不等于丢数据）",
      undoFail: "撤销失败",
      rollback: "已整批回滚（磁盘回到写入前状态）",
      rejected: "计划未通过校验，未写盘",
      rePreview: "重新预览",
      rePreviewTitle: "按磁盘当前内容重新校验并试算（不写盘）",
      close: "关闭",
      errorsTitle: "错误",
      warningsTitle: "提示",
      noDiff: "（无正文行变化）",
      empty: "计划里没有可执行的操作",
      badJson: "不是合法的 JSON",
      entry: "计划",
      entryTitle: "从计划 JSON 写入知识库：先预览、逐条勾选、可撤销（智能体能自己出计划后会直接出现在对话里）",
      pasteTitle: "粘贴计划 JSON",
      pasteHint: "工具面接入前的临时入口：把模型给出的计划 JSON 贴进来，先 dry-run 预览，确认后才会写盘。",
      preview: "预览",
      op: {
        upsert_kp: "新建 / 更新知识点",
        attach_links: "挂接跳转（包裹正文）",
        detach_links: "拆除跳转（还原正文）",
        replace_lines: "改写正文（替换若干行）",
        insert_lines: "插入正文",
        delete_lines: "删除正文若干行",
        upsert_block: "整块重建代码块 / 图表 / 公式",
        insert_image_ref: "插入图片引用",
        create_file: "新建文件",
        rename_file: "重命名文件（全库级联）",
        delete_file: "删除整篇文件",
        move_file: "移动到另一目录",
        upsert_edge: "新建知识点之间的边",
        delete_kp: "删除知识点",
        rename_kp: "改知识点 id（全库级联）",
        rebuild_manifest: "重建文件清单（manifest）",
      },
    },
  });

  // 消息**下方**操作行的按钮 + 写入状态条（2026-09-21）：复制该条回话的**原文**（Markdown）、
  // 撤销 / 重做**一步**（栈语义；想回对话开始前就把栈撤空）。追加在文件末尾（不插进 `agent` 字面量）⇒ 上方锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    // 「复制」图标按钮的悬停提示（人：「鼠标悬浮显示复制」）；成功 / 失败时临时改成下面两条
    copy: "复制",
    copyDone: "已复制",
    copyFail: "复制失败",
    // 栈语义（2026-09-21 第四版，人定稿）：「撤销 / 重做」都是**一步**；想回对话开始前就把栈撤空
    undo: "撤销一步",
    undoTitle: "撤销上一步写入（栈指针 −1；会先把当前版本另存为一个备份批次，覆盖不等于丢数据）",
    undoing: "撤销中…",
    undoDone: "已撤销一步",
    undoFail: "撤销失败",
    redo: "重做一步",
    redoTitle: "重做下一步写入（用该步的写后镜像还原）",
    redoing: "重做中…",
    redoDone: "已重做一步",
    redoFail: "重做失败",
    // 栈位置与轨迹（状态栏 bar 态显示"栈 p/t"，展开态逐行列出每一步）
    stackPos: "栈 {p}/{t}",
    stackStep: "第 {i} 步 · {n} 个文件",
    stackHere: "在这里",
    // 顶部副标题行（`.-agent-subhead`）的写入状态栏：文案两态（无改动不渲染「已修改 N 个文件」
    // 写成功；失败写「写入失败」）。原「已撤销」短显态已于 2026-09-21 删除：它会把重做入口一起收掉。
    writeIdle: "无改动",
    writeSummary: "已修改 {n} 个文件",
    writeLines: "{n} 行",
    writeFailed: "写入失败",
  });
  // ===== 2026-09-21 追加：「没有最终答复」的如实说明（`agent.stop.*`）=====
  // 触发点：后端 `loop/end.stop_reason` 不是正常收尾时，这一轮**根本没有最终答复** —— 原先前端
  // 完全不看 `stop_reason`，气泡是空的，看着就像"卡在思考没有后文"（人 2026-09-21 报的第三条；
  // 真机取证 = AAA_Vocab 会话 `session-20260921T111525Z-ab1ac72c` 连续两次 `max-iterations`，
  // 最后一轮 `assistant/message.content` 是空串、只有 tool_calls）。
  // 口径：一句话说明**发生了什么** + 一句**人现在能做什么**（回复「继续」即可接着做）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    stop: {
      maxIterations: "（本轮连续调用工具 {n} 轮已达上限，尚未给出最终答复 —— 回复「继续」我可以接着做。）",
      maxTokens: "（本轮回答被长度上限截断 —— 回复「继续」我接着说。）",
      filtered: "（模型因内容策略中止了本轮回答，换个说法再问一次即可。）",
      emptyAnswer: "（本轮没有正文回答 —— 回复「继续」我可以重新给一次。）",
    },
  });
  // ===== 2026-09-22 追加：一次回合的「过程内容」（`agent.process.*` / `agent.tool.*`）=====
  // 对齐上游 dsh 的 Turn Process Folding：思考行**始终默认折叠**（摘要流式跟末行、定稿取首行）；
  // 工具行**边跑边出现**（一行 = 状态点 + `工具名 · 参数摘要`；`running`→「运行中…」、`error`→「失败（code）」、
  // `ok` 不加字）；回合结束在 compact 档把过程折进一个容器，气泡顶部给一行计数摘要（`agent.process.*`）。
  // 旧的 `agent.tools.*`（气泡末尾的工具摘要条）已随 `toolsStrip()` 一并删除，失败可见性改由本组键承担。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    process: {
      tools: "工具调用 {n} 次",
      messages: "过程消息 {n} 条",
      failed: "{n} 次失败",
      thought: "思考了一会儿",
      toggleTitle: "展开 / 收起这一轮的过程",
    },
    tool: {
      running: "运行中…",
      failed: "失败",
      output: "输出",
      inspectTitle: "展开这一次工具调用的输出",
    },
  });
  // ===== 2026-09-22 追加：设置弹窗「对话」页签的「对话显示」（`#agent-transcript`）=====
  // 两项与 `agent-panel.js::TRANSCRIPT_CHOICES` 一一对应（值即 `config/agent.json: transcript_mode`）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.settings, {
    transcriptLabel: "对话显示",
    transcriptNormal: "完整（不折叠）",
    transcriptCompact: "紧凑（回合结束折叠过程）",
  });
  // ===== 2026-09-22 追加：审批档位（上游 `dsh-permission-presets`）+ 逐条确认 =========
  // 档位**机器键**是稳定英文（`manual-approval` / `auto-approval` / `all-access`，外加派生只读的
  // `custom`），进会话事件 ⇒ 可回放；显示名在本表里翻译（后端中文名只作回退事实源）。
  // 键名与 `agent-panel.js` 的 `PERMISSION_KEYS` / `permText()` 一一对应。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.settings, {
    permissionLabel: "新会话审批档",
  });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    permission: {
      sessionTitle: "本次会话的审批档（写库前要不要问你）",
      needSession: "还没有会话，先提一个问题再改档",
      failed: "改审批档失败",
      switched: "本次会话的审批档已切到「{name}」",
      defaultSaved: "新会话的默认审批档已设为「{name}」",
      manual: { name: "手动审批", desc: "每次写入都等你确认后才落盘。" },
      auto: { name: "自动审批", desc: "常规写入自动放行；含删除类改动时仍会问你一次。" },
      all: { name: "完全访问", desc: "任何工具调用都不再询问（仍写前备份、可整批撤销）。" },
      custom: { name: "自定义", desc: "当前审批旋钮不匹配任何档位（不可直接选中）。" },
    },
    approve: {
      title: "要写库：{tool}",
      ops: "这一批共 {n} 个改动",
      noIntent: "（模型没给这一批的说明）",
      allow: "允许一次",
      deny: "拒绝",
      sending: "提交中…",
      done: "已处理",
      allowed: "已允许一次",
      denied: "已拒绝",
      failed: "提交裁决失败",
    },
  });

  // 斜杠命令（2026-09-22；上游 `interaction/commands` 的最小面，见 `services/agent/commands.py`）。
  // **名字与描述不在此表**：它们的事实源在后端（`agent_command_list` 返回的命令表），这里只加
  // "没有匹配" 这一句 —— 命令提示暂以后端语言显示（登记为本地偏差，见 design §6.23）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    command: {
      none: "没有匹配的命令（回车会照常当普通提问发给模型）",
    },
  });

  // ===== 2026-09-22 追加：思考行改版的三个词（AG32 后续）=====
  // 人：「思考和三角符号应该不在圆角气泡内，而点击思考之后才展开在下方出现圆角气泡显示思考或者正在
  // 思考的内容，而且这个圆角气泡可以进一步展开直接显示全部」⇒ `.-agent-think-bubble` 的截断开关
  // （`agent.thinkMore` / `agent.thinkLess`；**展开态有上限 20rem**，不是"展开全部"）与占位（`agent.thinkLive`）。
  // `agent.think` 本身是**字符串**（"思考过程"）⇒ 这三个走扁平键，不做成 `think.*` 子对象。
  // 同样走"文件末尾 Object.assign"，避免推位上半部所有 `zh-CN.js:<行号>` 锚点。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    thinkMore: "展开",
    thinkLess: "收起",
    thinkLive: "正在思考…",
  });
  // ===== 2026-09-22 追加：插件面板（2026-09-23 起并入「Agent」页签的「插件」子版块）=====
  // 面板 = `plugins-settings.js`，只调后端网关 `agent_plugins` / `agent_plugin_set`（`plugins.py` 末尾
  // 「契约接线」）。文案里刻意讲清三件事：**库级**开关、关掉即"该动作类在本库不可用"、清单只读。
  // 页签名 `settings.tab.plugins`（原「能力」）**随合并退役** ⇒ 不再声明；下面两行是等量占位，
  // 只为让下方 `settings.plugins.*`（及其后 `<文件>:<行号>` 锚点）保持零漂移（同 app.css 折角那轮写法）。
  //
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings, {
    plugins: {
      hint: "这是本库的插件清单（声明随版本分发、只读）。开关写在 `<库>/.memoria/agent/capabilities.json` 里、随库走；关掉后对应能力在本库不可用 —— 智能体提这类写入会被拒（错误码 capability_disabled）。",
      loading: "加载中…",
      empty: "本库没有可用的插件声明（此时能力闸不生效）。",
      failed: "读取失败",
      noKb: "请先打开一个知识库",
      toolsLabel: "动作类",
      readLabel: "可读",
      writeLabel: "可写",
      approvalLabel: "审批",
      enforced: "能力闸",
      enforcedOn: "生效（按本库启用位限定动作类）",
      enforcedOff: "未生效（没装载到任何声明）",
      registry: "库级注册表",
      warnTitle: "装载告警",
      errTitle: "装载错误",
      saving: "保存中…",
      savedOn: "已启用",
      savedOff: "已停用",
      saved: "已保存",
      configLabel: "本库参数",
      configHint: "只对本库生效，且只能比机器级默认更严（允许取交集、禁止取并集）；留空 = 沿用默认。",
      param: {
        allow: "允许抓取的域",
        deny: "禁止抓取的域",
      },
      source: {
        builtin: "内置",
        user: "用户导入",
        kb: "库内声明",
      },
    },
  });

  // 向用户提问（`ask_user_question` 的待答卡；2026-09-23，上游 `interaction/tool-ask-user`）。
  // 末尾追加 ⇒ 上方既有键与行号零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    question: {
      role: "待你作答",
      title: "模型在继续之前想问你 {n} 个问题",
      single: "单选",
      multi: "多选",
      custom: "其他（自己写一句）",
      submit: "提交",
      sending: "提交中…",
      failed: "提交作答失败",
      needAnswer: "每个问题都要选一项，或自己写一句",
      answered: "已作答",
      done: "问题已收起",
    },
  });

  // 2026-09-23 追加：「Agent」页内**两个可折叠子版块**的标题（装配见 `graph-settings.js` 末尾
  // `ensureAgentSections()`；人授权"子版块名字你来定"）⇒ 取「对话」（原 Chat 页内容）与
  // 「插件」（原独立页签，本轮并进来）。末尾追加 ⇒ 上方既有键与行号零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings, {
    section: {
      chat: "对话",
      caps: "插件",
    },
  });

  // 2026-09-23 追加：设置 →「显示」→「文字」里的**字体**字段（按语言分档 + 顶栏单独一档）。
  // 两处都是**下拉**（首项空值 = 跟随默认）；末尾追加 ⇒ 上方既有键与行号零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings.display, {
    fontLangNote: "按语言各设一种字体：正文（Markdown 预览与对话栏里渲染的文字）会按字形自动选用 —— 中文用中文那档、英文用英文那档；选「默认」= 跟随默认字体。",
    fontSlotDefault: "默认字体",
    fontBrandLabel: "顶栏 MEMORIA",
    fontBrandDefault: "跟随正文字体",
    fontBrandNote: "只改顶栏那个字标的字体；选「跟随正文字体」即与上面的正文一致。",
  });

  // 2026-09-23 追加：对话栏**图片附件**（OS 拖入 / 剪贴板粘贴 → 随消息作为图像输入发给模型）的文案。
  // 装配见 `agent-panel.js` 末尾「图片附件」块。末尾追加 ⇒ 上方既有键与行号零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    attach: {
      failed: "图片上传失败",
      badType: "只支持 JPEG / PNG / GIF / WebP 图片：{name}",
      tooLarge: "单张图片不能超过 {max} MiB：{name}",
      tooMany: "一条消息最多 {max} 张图片",
      remove: "移除这张图片",
      dropHint: "拖入或粘贴图片即可附到这条消息",
      uploading: "上传中…",
    },
  });

  // 2026-09-23 追加：设置 →「显示」→「性能」子版块（**后台预加载**开关；装配见 `display-settings.js`
  // 末尾 `preloadSection()`，生效逻辑见 `app.js` 末尾「预览 DOM 缓存 + 后台预渲染」块）。
  // 末尾追加 ⇒ 上方既有键与行号零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings.display, {
    perfGroup: "性能",
    preloadLabel: "后台预加载",
    preloadNote: "当前文档渲染完后，用空闲时间把其它已打开的页签提前渲染好（一次一个页签，跳过超过 1200 行的文档，每次会话最多 4 个）⇒ 切页签几乎瞬开。代价是更大的内存与 CPU 占用：每个被缓存的页签都要留住一整棵预览 DOM（长文档量级为数 MB/页签，此为估算值；最多缓存 8 个页签）—— 属「以硬件换流畅」。推荐大型知识库开启；小库收益有限。",
    preloadFootprint: " 当前已缓存 {n} 个页签，估算占用约 {mb} MB。",
  });

  // 2026-09-23：待答卡答完即收起，问答改由工具行显示 ⇒ 那三行人话文案（末尾追加，上方零漂移）。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.question, {
    recordAsk: "问：",
    recordAnswer: "答：",
    recordNth: "第 {n} 题",
  });

  // 2026-09-24 追加：联网「**域名名单**」设置（`js/net-settings.js`；闸在
  // `services/agent/web.py::WebClient._assert_domain()`，**逐跳**校验，被拒返回 `WEB_BLOCKED_DOMAIN`）。
  // 末尾追加 ⇒ 上方既有键与行号零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings, {
    net: {
      title: "联网域名名单",
      allowLabel: "允许抓取的域（留空 = 不限）",
      allowPh: "例如 example.com, docs.python.org",
      denyLabel: "禁止抓取的域（优先于允许）",
      denyPh: "例如 ads.example.com",
      hint:
        "逗号分隔。写 example.com 即含其全部子域；*.example.com、https://example.com/x、example.com:8443 " +
        "这些写法都会被归一成裸域，写错的项会被忽略（下面会告诉你忽略了几处）。抓取时逐跳校验，" +
        "被拒时工具返回 WEB_BLOCKED_DOMAIN。",
      empty: "当前不限域名（仍拒绝回环 / 私网 / 链路本地等地址）。",
      parsedAllow: "允许：{list}",
      parsedDeny: "禁止：{list}",
      merged: "本库合并后 允许：{allow} / 禁止：{deny}",
      capabilityOff: "⚠ 本库没启用「网页抓取」能力（去「插件」里打开才有用）",
      scopeNote: "以上是「机器级默认」（所有库共用）。某个库想更严，去上面的「插件」里给 web-fetch 填「本库参数」—— 库级只能收紧、不能放宽。",
      any: "不限",
      none: "无",
      ignored: "已忽略 {n} 处无法识别的写法",
      saved: "域名名单已保存",
      failed: "域名名单保存失败",
    },
  });
  // 2026-09-24 追加：设置 →「显示」→「性能」里**预览池智能替换**的权重与公式（算法见
  // `js/preview-cache-policy.js`，接线见 `app.js` 末尾「预览池智能替换」块；说明见
  // `docs/reference/agent-guide/09-settings-i18n-and-shortcuts.md` §2.24）。末尾追加 ⇒ 上方零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings.display, {
    perfPolicyLabel: "预览池的智能替换（权重与公式）",
    perfField: {
      previewCacheMax: "池容量（最多缓存几个页签）",
      previewCacheMaxLines: "缓存行数上限（超过就不建缓存）",
      preloadMaxLines: "预渲染行数上限（超过就不预渲染）",
      preloadMaxTabs: "预渲染次数上限（每次会话）",
      perfTimeWeight: "加载耗时权重",
      perfFreqWeight: "打开次数权重",
      perfRecencyWeight: "新鲜度权重",
      perfSizeWeight: "占用惩罚权重",
      perfAgingWeight: "老化权重",
      perfHalfLifeH: "新鲜度半衰期（小时）",
      perfAdmission: "后台预加载要过「入场闸」",
      navPredictor: "下一个预渲染谁（预测器）",
      navHalfLifeDays: "跳转习惯半衰期（天）",
    },
    perfAdmissionNote:
      "开：后台预加载的新页签先与「当前分最低的那条」比分，赢了才换入 —— 这是防「扫一遍目录把热页签全冲掉」的那道闸。" +
      "关：只看池满不满。**你正在看的页签永远直接入池**，不受这道闸影响。",
    perfFormulaTitle: "排名分（越大越该留；**分最低的先被替换**）",
    perfFormula: "S = {wt}×加载 + {wf}×打开次数 + {wr}×新鲜度 − {ws}×占用 − {wa}×老化",
    perfFormulaTerms:
      "其中：加载 = ln(1 + 毫秒/{ref}) / ln2（0–1）；打开次数 = lg(1 + 次数)（对数压 ⇒ 历史热点不会永生）；" +
      "新鲜度 = 2^(−闲置小时/{tau})；占用 = 估算字节 / {mb} MiB（0–1）；老化 = 距它上次被使用、池内发生过的淘汰次数（夹 {cap}）。" +
      "新入池的条目按「次数 0 / 闲置 0 / 老化 0 / 加载 = 本次实测」重新初始化。" +
      "模型来处：GDSF 的老化 + TinyLFU 的入场闸 + Hyperbolic 的按占用折算（详见该模块文件头）。",
    perfReset: "恢复默认",
    perfLiveTitle: "现场读数（下面的开关打开后才会有数）",
    perfLiveNone: "拿不到读数（app.js 未加载或版本不匹配）。",
    perfLiveLast: "最近一次切页签：脚本 {js} ms · 画面 {paint} ms（{how}）",
    perfLiveHit: "走了缓存搬回",
    perfLiveMiss: "冷渲染（没命中）",
    perfLiveLimits:
      "生效门槛：池 {pool} 条 · 缓存行数上限 {cacheLines} · 预渲染行数上限 {preloadLines} · 预渲染配额 {done}/{tabs} · 累计淘汰 {evicts} 次",
    perfLiveEmpty: "池是空的（切走一个页签后就会有条目）。",
    perfLiveRow: "{path} — 分 {score}（次数 {hits} · 闲置 {idle} h · 加载项 {load}）",
    perfRefresh: "刷新读数",
    perfNavMode: {
      off: "关（只按页签顺序）",
      markov: "马尔可夫链（按你的跳转习惯）",
    },
    perfNavNote:
      "开：从**你主动的跳转**里学一张文件级转移图（节点自带知识点），用**带重启的随机游走**猜「接下来几跳最可能打开谁」，" +
      "再乘「打开它要花多久」决定预渲染的顺序 —— 慢文件更要提前做，快文件不值得抢 CPU。" +
      "刷新/写盘后的自动重开、预渲染自身都**不记**（否则模型学的是自己的尾巴）；样本不足 50 次时自动退化为「目录相邻优先」；" +
      "模型落在库内 `.memoria/cache/nav/`（可再生缓存），可随时清空。",
    perfLiveNav: "导航模型：{nodes} 个节点 / {edges} 条边 / 样本 {samples}（≥{min} 才启用预测）· 预渲染命中率 {rate}%（{hits} 中 / {misses} 未中）",
    perfLiveStale: "已清掉的过期投机预渲染：{n} 条（切换文件后按新候选集比对删除；你真正打开过的一律保留）",
    perfLivePool: "池占用（实测节点数）：{entries} 条 / {nodes} 节点 / 文本 {chars} 字符 ⇒ 估值 {est}（按 120 B/节点）· 活 DOM 区间 {live} · 若改存序列化 HTML 约 {html}；另含常驻 AST {ast} 块",
    perfLiveParts: "切页签分段（命中那次，各段增量 ms）：{list}",
    perfLivePhases: "切页签阶段（**全程**，各段增量 ms）：{list}",
    perfLiveAsync: "切页签异步（相对点击起点 ms）：{list}",
    perfLiveNav: "导航预测：{nodes} 节点 / {edges} 边 / 样本 {samples}（门槛 {min}）· 命中率 {rate}%（{hits} 中 / {misses} 未中）",
    perfNavReset: "清空导航模型",
    perfNavResetDone: "已清空导航模型",
  });

  // ===== 2026-10-06 追加：消息代码块「运行」（第二期，附录 Z.4.2 / Z.11）=====
  // 人点 agent 消息里的 ```powershell / ```pwsh / ```cmd 代码块 → 「运行」按钮 → 过审批后执行。
  // 走"文件末尾 Object.assign"⇒ 上方所有 `zh-CN.js:<行号>` 锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    exec: {
      run: "运行",
      running: "执行中…",
      description: "运行消息代码块",
      failed: "运行失败",
      approveCommand: "将执行的命令",
      approveWorkdir: "cwd：{path}",
      approveTimeout: "超时 {s} 秒",
    },
  });

  // ===== 2026-10-11 追加：R3a 复习界面（模态弹窗，`js/review-modal.js`）=====
  // 人点顶栏「复习」→ 模态逐张翻面评分（写评分只经 UI RPC，免审批）。
  // 走"文件末尾 Object.assign（新命名空间 review.*）"⇒ 上方所有 `zh-CN.js:<行号>` 锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"], {
    review: {
      button: "复习",
      buttonTitle: "复习（今日到期）",
      title: "复习",
      dueCount: "今日到期 {n} 张",
      progress: "今日到期 {total} / 已完成 {done}",
      flipHint: "空格 / 回车 翻面",
      grade: {
        again: "重来",
        hard: "困难",
        good: "良好",
        easy: "简单",
      },
      empty: "今日无到期卡片 🎉",
      doneAll: "今日复习完成 ✓",
      donePartial: "今日已评 {done} 张，还剩 {left} 张未评（未评的明天照样到期）",
      unreviewedTitle: "未评（{n}）：",
      unavailable: "当前应用版本不支持复习，请升级",
      loadFailed: "复习数据加载失败：{msg}",
      gradeFailed: "评分失败：{card}",
      retry: "评分未确认，已排到队尾重试：{card}",
      blankAria: "挖空",
      answerHint: "作答后提交",
      submit: "提交",
      inputPlaceholder: "在此输入答案",
      verdictCorrect: "正确",
      verdictWrong: "错误",
      verdictUnjudged: "待判",
      revealAnswer: "参考答案",
      explainLabel: "解析",
      submitFailed: "判分失败：{msg}",
    },
  });

  // ===== 2026-10-11 追加：R4.3 收尾「按需揭晓」（`js/review-modal.js` 的 `revealForFlip`）=====
  // cloze 卡翻面时按需取完整卡面失败 ⇒ 如实提示，不假装有答案。
  // 走"文件末尾 `Object.assign`（补 `review.*`）"⇒ 上方所有 `zh-CN.js:<行号>` 锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].review, {
    revealFailed: "揭晓失败：{card}",
  });

  // ===== 2026-10-12 追加：R4 P1 作答记录（`js/review-modal.js`，`review_submit_one` 落 `attempts.jsonl`）=====
  // 提交 `short`/`produce`（`judge:agent`）⇒ 后端记录一条（`unjudged`）；记录落盘失败 ⇒ 如实提示（不假装已记录）。
  // 走"文件末尾 `Object.assign`（补 `review.*`）"⇒ 上方所有 `zh-CN.js:<行号>` 锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].review, {
    recordedPending: "已记录，待智能体判分",
    recordFailed: "作答记录失败：{msg}",
  });

  // ===== 2026-10-12 追加：R4 P2 反馈写回（`js/review-modal.js` 的 `feedbackHtml`；反馈由 agent 工具
  // `review_feedback_add` 写回 `attempts.jsonl`，经 `review_due_start` 随卡面带回）=====
  // 卡面下方显示「最近一条反馈」；无反馈的卡不显示该块。走"文件末尾 `Object.assign`"⇒ 上方锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].review, {
    feedbackLabel: "上次反馈",
    feedbackScore: "得分 {score}",
  });

  // ===== 2026-10-12 追加：R4-3 v1 悬浮卡（`js/review-summon.js`）=====
  // 走"文件末尾 `Object.assign`"⇒ 上方锚点零漂移；卡片标题/收起/翻面等文案。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].review, {
    summonTitle: "复习提醒",
    summonAria: "复习卡片",
    summonIgnore: "收起/忽略",
    summonFlip: "翻面",
    next: "下一张",
    openSource: "打开来源",
  });

  // ===== 2026-10-19 追加：文件树「删除文件夹」（`js/file-tree.js` 的 `deleteTreeDir`，RPC `dir_delete`）=====
  // 与 `tree.delete`（删文件）同族；弹窗正文必须明确「删除该文件夹及其中的全部文件，不可撤销」。
  // 走"文件末尾 `Object.assign`"⇒ 上方所有 `zh-CN.js:<行号>` 锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].tree, {
    deleteDir: "删除文件夹",
    deleteDirTitle: "删除文件夹",
    deleteDirBody: "确定删除文件夹「{name}」？\n\n将删除该文件夹及其中的全部文件，不可撤销。",
    deleteDirFail: "删除文件夹失败",
    deletedDir: "已删除文件夹",
  });
  // ===== 2026-10-25 追加：**字符预算占用 + 压缩可观测**（0.4.7-task-91）=====
  // 口径（后端唯一事实源）：`history.session_context_usage()` = `history_chars(build_history())` /
  // `MAX_HISTORY_CHARS(32k 字符)`，阈值 = ×0.8（=80% 时压缩）。**分子分母都是字符**，与 token 用量
  // （`agent.statusBar.line` / `span`，provider 侧 token）**刻意分开**：
  // 文案一律写「字符」，绝不写「上下文 62%」——那会被读成 token 占用。
  // 走"文件末尾 `Object.assign`"⇒ 上方所有 `zh-CN.js:<行号>` 锚点零漂移。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.statusBar, {
    compactShort: "压缩预算 {percent}%",
    compactBudget: "压缩预算 {percent}%（{chars} / {max} 字符）",
    compactThreshold: "阈值 {percent}%（占字符预算；到点自动压缩早前对话）",
    compactOverdue: "压缩预算 {percent}% · 该压缩还没压缩",
    compactOverdueHint: "占用已超过压缩阈值。正常会在下一次提问前先压缩；若一直停在这里，说明那次摘要调用失败或被取消（fail-open：提问本身不受影响）。",
    compactTimes: "已压缩 {n} 次",
    compactTimesHint: "本会话已发生的压缩次数（压缩后占用会骤降，那是真实事件，不是显示错误）",
    compactRingTitle: "字符预算：{chars} / {max} 字符（{percent}%）",
    compactRingUnknown: "上下文用量未知（旧会话或尚未载入）",
  });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.role, { system: "系统" });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.status, {
    compactSystem: "已压缩 {covered} 条旧消息（摘要 {chars} 字符）· 其后对话按摘要继续",
  });
  // task-161：链接面板 v2（可拖动/折叠/单文档区）
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].cfg, {
    linkPanel: {
      ariaLabel: "链接目标：{title}",
      preview: "预览",
      source: "源码",
      modeLabel: "显示模式",
      prev: "上一个目标",
      next: "下一个目标",
      openAll: "全部打开（{n}）",
      collapse: "折叠",
      expand: "展开",
      close: "关闭",
      locate: "↩ 定位入口",
      locateTitle: "关闭小窗并跳到该链接在原文中的位置（关闭本身不会滚动）",
      pull: "拉到编辑区",
      loading: "加载中…",
      noRegion: "（无区域正文）",
      unresolvedFile: "（未解析到文件）",
      truncated: "已截断：显示前 {shown} 行 / 共 {total} 行",
      unknownName: "未命名目标",
      pin: "钉住",
      linkCount: "{n} 个链接",
      typeKp: "知识点",
      typeReference: "纯文件引用",
      typeRangeMissing: "区域缺失",
      typeUnresolved: "未解析",
      listAria: "链接候选列表",
      noDesc: "无描述",
      wholeFile: "整文件",
      meta: "{file} · {range}",
      unpin: "取消钉住",
      dragHint: "拖动标题栏移动；双击标题栏复位；方向键可微调",
    },
  });
  // task-169：会话输入框显式高度把手（去掉原生 resize）
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent.input, {
    resizeHint: "拖动调整输入框高度（只调高，宽度自适应；↑/↓ 键可微调）",
  });
  // task-180：版本更新页签（检查更新 / 下载 / 手动替换说明）。
  // 文案纪律（人 2026-10-26 裁决）：不写「防篡改 / 安全 / 已签名」；
  // 只写「已校验包结构与完整性（不含数字签名）」。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].settings.tab, { update: "更新" });
  Object.assign(g.MEMORIA_LOCALES["zh-CN"], {
    update: {
      loading: "加载中…",
      loadError: "更新页加载失败",
      apiUnavailable: "更新接口不可用（{fn}）",
      title: "版本更新",
      current: "当前版本",
      latest: "最新版本",
      published: "发布日期",
      notes: "更新说明",
      assets: "安装包",
      available: "有新版本可用：{latest}",
      upToDate: "已是最新版本。",
      notChecked: "还没有检查过更新。",
      check: "检查更新",
      checking: "正在检查…",
      checkFailed: "检查失败，稍后再试",
      offlineTitle: "「出网」已关闭",
      offlineNote: "出网关闭时不会发起任何检查或下载请求。需要更新时，请先在「对话」页签打开「出网」。",
      autoCheck: "启动后静默检查（每 24 小时最多一次）",
      autoCheckNote: "检查会延迟执行，不阻塞窗口显示；「出网」关闭时不检查。",
      privacyNote: "检查与下载只发送标准 HTTP GET（User-Agent），不发送任何本地数据。",
      assetLite: "lite（推荐，不含模型）",
      assetFull: "full（含模型，体积约 1.2 GB）",
      recommended: "推荐",
      fullChoice: "需显式选择",
      fullWarn: "full 包约 1.2 GB；默认推荐 lite，请确认磁盘空间后再下载。",
      download: "下载安装包",
      startFailed: "无法开始下载",
      downloading: "正在下载…",
      cancel: "取消下载",
      cancelled: "已取消下载，临时文件已删除。",
      downloadFailed: "下载失败",
      unknownReason: "未知原因",
      downloadRetry: "可以重新点击下载；损坏/中断的临时文件已删除。",
      downloaded: "下载完成",
      savedTo: "保存到",
      integrity: "校验结果",
      verifiedManifest: "已校验包结构与完整性（不含数字签名）",
      verifiedZipOnly: "只校验了 zip 结构与体积；发布包内没有完整性清单，文件完整性未被校验。",
      unverifiedWarn: "未校验文件完整性（发布侧未提供清单）。",
      verifyNote: "下载完成后会校验包结构与完整性（不含数字签名）。",
      openFolder: "打开所在文件夹",
      autoUpdate: "自动更新并重启",
      autoConfirm: "现在应用 {to}？\n\nMemoria 会关闭，只替换应用文件夹，保留知识库与配置，然后自动重启。\n\n备份目录：{backup}\n\n只校验了下载包摘要/结构（不含数字签名）。",
      autoStarting: "正在关闭 Memoria 并应用更新…",
      autoUnsupported: "当前环境不支持自动更新，请使用下方手动步骤。",
      autoSuccess: "已更新到 {version}",
      autoFailed: "自动更新失败",
      autoRolledBack: "已恢复旧版本。",
      autoBackupKept: "备份保留在 {backup}",
      autoResultTitle: "上次自动更新",
      manualTitle: "手动更新步骤（回退/兜底路径）",
      step1: "关闭 Memoria 进程（exe 被占用时替换会失败）。",
      step2: "只替换应用文件夹；不要动知识库文件夹（你的笔记与 agent 会话都在知识库里）。",
      step3: "配置在 {configDir}，替换应用文件夹不影响配置。",
      stepLite: "你下载的是 lite 包：不要把旧的 hf/ 文件夹删掉（lite 不含模型，删了就无法离线使用）。",
      noAuto: "自动替换只会在你点击上方按钮并确认后执行；手动步骤仍作为兜底保留。",
      badgeTitle: "有可用更新（设置 → 更新）",
    },
  });
  // ═════ 2026-10-27 task-186 追加：启动蒙层（星河）+ 空灵音效文案 ═════
  // 走"文件末尾 Object.assign"惯例 ⇒ 不推位上方任何 `zh-CN.js:<行号>` 文档锚点。
  Object.assign(g.MEMORIA_LOCALES["zh-CN"], {
    splash: {
      loading: "正在唤醒星海…",
      subtle: "准备就绪即自动淡出",
      a11y: "Memoria 正在启动",
      settings: {
        title: "启动动画",
        sound: "空灵音效",
        volume: "音量",
        note: "默认静音。开启后下次冷启动会播放一段约 2.4 秒的合成和声（无音频文件、零网络请求）；开启「减少动态效果」时只显示静态蒙层。",
      },
    },
  });
  // ═════ 2026-10-27 task-186 v2：使用痕迹星图文案 ═════
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].splash, {
    traces: "已点亮 {n} 颗星 · 你走过的笔记",
    tracesEmpty: "你的星图会随使用点亮",
  });
  // ═════ 2026-11-10 追加：对话轮次导航 + 待发送队列（移植 DSH TurnNavigator / QueueDock）═════
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    turnRail: {
      label: "对话轮次导航",
      jump: "跳到第 {turn} 轮",
      prompt: "你",
      response: "助手",
    },
    queue: {
      count: "{n} 条待发送",
      one: "1 条待发送",
      sending: "发送中…",
      edit: "编辑",
      retry: "重试发送",
      save: "保存",
      cancelEdit: "取消",
      remove: "删除",
      steer: "打断当前回答并发送这条",
      queued: "已加入待发送队列（{n} 条）",
      attachments: "{n} 个附件",
      attachWait: "当前回答结束前不能排队附件；请等回答结束后再发送图片",
      editPlaceholder: "编辑待发送消息",
      editEmpty: "消息不能为空",
      collapsed: "折叠待发送队列",
      expanded: "展开待发送队列",
    },
  });
  // ═════ 2026-11-10：DSH ContextMeter 式结构化上下文面板 ═════
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    stats: {
      title: "上下文与用量",
      context: "上下文",
      thresholdLabel: "压缩阈值",
      compactedLabel: "已压缩",
      turnLabel: "本轮用量",
      cacheLabel: "缓存",
      sessionLabel: "本会话",
      used: "上下文已用 {percent}%",
      chars: "{chars} / {max} 字符",
      threshold: "压缩阈值 {percent}%",
      compacted: "已压缩 {n} 次",
      turnUsage: "本轮 ↑{prompt} ↓{completion}",
      session: "本会话 {turns} 轮 · ↑{prompt} ↓{completion}",
      cache: "缓存命中 {hit} / 未命中 {miss}（{rate}）",
      noUsage: "本轮用量尚未上报",
      segmentSystem: "系统提示",
      segmentTools: "工具定义",
      segmentMessages: "消息历史",
      segmentTotal: "合计",
      estimate: "token 为字符 / 4 估算",
      close: "关闭",
    },
  });
  // ═════ 2026-12-16 0.4.19 PATCH：冷启动「模型端点未配置」提醒（agent.modelSetup.*）═════
  // 沿用既有 `agent.` 区域前缀（不新增前缀/不改登记表）；末尾追加 ⇒ 上方行号锚点零漂移
  Object.assign(g.MEMORIA_LOCALES["zh-CN"].agent, {
    modelSetup: {
      title: "配置模型端点",
      desc: "还没有配置模型端点。填好后就能使用对话；也可以稍后去「设置 → Agent」里配置。",
      baseUrl: "模型端点（base_url）",
      baseUrlPh: "例如 https://api.deepseek.com 或 http://127.0.0.1:11434/v1",
      baseUrlHint: "必填。本地模型请填本机地址；保存后立即生效。",
      apiKey: "API Key",
      apiKeyPh: "本地模型可留空",
      apiKeyHint: "可选。只在你点「保存」时提交一次，之后不会在界面或日志里回显。",
      later: "稍后",
      settings: "去设置",
      save: "保存",
      saving: "保存中…",
      close: "关闭",
      saveFailed: "保存失败，请检查端点地址后重试",
    },
  });
})(typeof window !== "undefined" ? window : globalThis);
