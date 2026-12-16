// English language pack —— Memoria i18n.
// Managed by docs/conventions/i18n.md. Fallback to "zh-CN" for any missing key.
(function (g) {
  "use strict";
  g.MEMORIA_LOCALES = g.MEMORIA_LOCALES || {};
  g.MEMORIA_LOCALES["en"] = {
    common: {
      open: "Open",
      close: "Close",
      cancel: "Cancel",
      ok: "OK",
      save: "Save",
      reset: "Reset to defaults",
      unknownError: "Unknown error",
      delete: "Delete",
    },
    cfg: {
      tab: {
        kp: "Knowledge points",
        links: "Links",
        pending: "Pending",
      },
      kpRange: { unset: "Not set" },
      kpTab: {
        newKp: "New knowledge point",
        newKpHint: "Create from scratch, or configure heading proposals in the Pending tab",
        empty: "No approved knowledge points · configure and confirm proposals in the Pending tab",
        config: "Configure",
        deleteTitle: "Remove this knowledge point from the configuration",
      },
      audit: {
        missingLabel: "Missing body entry",
        missingTitle: "Configured, but no [[]] entry in the body",
        staleLabel: "Instances stale",
        staleTitle: "instance line numbers do not match the body",
        partialLabel: "Partly attached",
        partialTitle: "some instances are not attached",
        unresolvedLabel: "Target unresolved",
        unresolvedTitle: "Jump target cannot be resolved",
        openFirst: "Open first issue",
        bannerTitle: "Link consistency",
        bannerBody: "{n} jump entries have consistency issues · in the list click “Match”, select positions, then click “Confirm & wrap selected” in the panel (saving the route alone will not rewrite the body)",
      },
      m4: {
        mergeTitle: "Fuzzy match · create / merge knowledge points (M4)",
        linkTitle: "Fuzzy match · suggested link routes (M4)",
        mergeHint: "After M4 integrates SearchKernel: rank by name, tags and description via Lexical; near-duplicate merges appear here.",
        linkHint: "After M4: scans the body [[…]] against config; lists unbound links and multi-targets together.",
        sameFileNote: "This file · can merge",
        crossFileNote: "{file} · cross-file",
        bodyUnboundNote: "Body L{line} unbound",
        mergeBtn: "Merge",
        citeBtn: "Create reference",
        routeBtn: "Create route",
      },
      search: {
        ignoreSpace: "Ignore spaces",
        ignoreSpaceTitle: "e.g. “深度RL” can match “深度 RL” in the body",
        suggest: "Fuzzy suggest",
        suggestTitle: "Suggests existing link texts, titles or body matches while typing",
        case: "Ignore case",
        caseTitle: "Reserved · search engine later",
      },
      match: {
        needInput: "Enter match text to scan the body",
        scanning: "Scanning…",
        summary: "{total} matches · {attached} attached · {excluded} excluded · {selected} selected",
        blockedReason: "overlaps another jump-occupied region",
        locateBlocked: "{reason} · click to locate the line",
        locateSubstring: "Substring match, cannot attach · click to locate the line",
        locateExcluded: "Excluded · click to locate the line",
        locateRow: "Click the whole row to toggle selection and locate the line",
        collapse: "Collapse",
        confirmWrap: "Confirm & wrap selected",
        selectAll: "Select all",
        clearAll: "Clear selection",
        panelTitle: "Matching \u201c{anchor}\u201d",
        onlyUnwrapped: "Select unwrapped only",
        noMatch: "No matches found",
        scanFail: "Scan failed",
        badgeConflict: "conflict",
        badgeExcluded: "excluded",
        badgeSubstring: "substring",
        badgeFuzzy: "fuzzy",
        badgeWrapped: "wrapped",
        badgeAttached: "attached",
        scanMatching: "Scanning matches\u2026",
        matched: "Matching \"{anchor}\"",
        applyFail: "Apply failed",
        noTask: "No match task",
        substringNote: "Substring matches cannot be attached; check the rows with checkboxes",
        selectNote: "First check the body positions to wrap",
        needText: "Match text cannot be empty",
        applying: "Applying matches\u2026",
        attached: "Link attached",
        attachDetail: "{anchor} \u00b7 {n} position(s)",
        located: "Located at L{ln}",
        substringBlocked: "Substring match, cannot attach",
        checkboxHint: "Click the checkbox to attach",
      },
      kpErr: {
        startSnippet: "Start snippet not found",
        endSnippet: "End snippet not found",
        endBeforeStart: "End is before start",
        missingSnippet: "Missing snippet",
      },
      linktab: {
        newLink: "New link",
        newLinkHint: "Right-click a body selection also creates one \u00b7 drag-select in source or preview \u00b7 the match text must match the [[\u2026]]",
        empty: "No links configured \u00b7 [[text]] resolves by knowledge-point id or file name",
        poolNote: " \u00b7 {n} alternates",
        attachedNote: " \u00b7 {n} attached",
        bodyWrappedNote: " \u00b7 {n} in body [[]]",
        unbound: "(unbound)",
        matchBtn: "Match",
        matchBtnTitle: "Select body attachment positions below",
        locateTitle: "Click to match body positions below",
        editBtn: "Edit",
        deleteTitle: "Delete the jump entry and body [[]]",
      },
      pending: {
        confirmAll: "Confirm all",
        refreshBtn: "Refresh pending",
        kbTotal: "KB total: {n} items",
        empty: "No pending proposals \u00b7 appear after scanning headings, paragraph mentions or definition sentences (\u201cX is \u2026\u201d)",
        grpHeading: "Heading proposals ({n})",
        grpMention: "Paragraph proposals ({n})",
        grpDefinition: "Definition proposals ({n})",
        tagHeading: "heading",
        tagMention: "paragraph",
        tagDefinition: "definition",
        confirmDirect: "Confirm directly",
        confirmConfig: "Configure & confirm",
        dismiss: "Dismiss",
        ignored: "Pending item dismissed",
        ignoreFail: "Dismiss failed",
        refreshing: "Refreshing pending\u2026",
        refreshFail: "Refresh failed",
        refreshed: "Pending refreshed",
        items: "{n} items",
      },
      config: {
        title: "File configuration \u2014 {name}",
        summary: "Metadata {sidecar} \u00b7 {kp} knowledge points \u00b7 {links} links",
        metaDone: "configured",
        metaNone: "not created",
        errors: "Errors: {msg}",
        warnings: "Warnings: {msg}",
        linkWarn: "Link consistency: {n} entries are not clickable [[\u2026]] in the body",
      },
      panel: {
        tabs: {
          range: "Range",
          identity: "Identity",
          tags: "Tags",
          edges: "Edges",
        },
      },
      range: {
        start: "Start line",
        end: "End line",
        wheelNote: "Scroll to fine-tune the line number",
        totalNote: " \u00b7 {total} lines in total",
        startCand: "Start candidates",
        endCand: "End candidates",
        updateNote: "Adjusting line numbers updates the highlight; the preview can switch between source and Markdown.",
      },
      kpModal: {
        createTitlePlain: "New knowledge point",
        createTitleNamed: "New knowledge point \u2014 {name}",
        editTitle: "Knowledge point \u2014 {name}",
      },
      kpIdent: {
        nameLabel: "Name",
        createHint: "For a new knowledge point, first fill in the id and name here, then set line numbers in the Range tab.",
        editHint: "Changing the id will sync link configs and body [[\u2026]] across the whole KB (display text stays unchanged).",
        descLabel: "Description",
        descPlaceholder: "Optional; used for search and graph hints",
        syncAux: "Sync search aux",
        suggestDesc: "Suggest description",
        descCreateHint: "Description is optional and will be saved with creation. Tags/aliases/description candidates may be pre-configured.",
        descEditHint: "Selected tags/aliases participate in search after saving; click a candidate to apply it; \u201cSync search aux\u201d merges implicit index proposals.",
      },
      chip: {
        moveToCand: "Click to move to candidates",
        applyToSel: "Click to apply to selected",
        fillDesc: "Click to fill in the description",
        remove: "Remove",
      },
      kpTag: {
        aliasSelEmpty: "No selected aliases",
        aliasCandEmpty: "Sync aux or create below",
        descCandEmpty: "Description candidates appear after syncing aux",
        zoneAliasSel: "Selected aliases",
        partSearchNote: "in search",
        zoneAliasCand: "Alias candidates",
        zoneDescCand: "Description candidates",
        fillDescNote: "Click to fill the description box above",
        aliasNewPlaceholder: "New alias",
        tagNewPlaceholder: "New tag",
        addCandBtn: "Add to candidates",
        zoneTagsSel: "Selected",
        tagsSelNote: "Click a chip to move it to candidates",
        zoneTagsCand: "Candidates",
        tagsCandNote: "Click a chip to apply it to selected \u00b7 \u00d7 to remove",
        sysSuggestBtn: "System suggestions",
        tagSelEmpty: "No selected tags",
        tagCandEmpty: "Click \u201cSystem suggestions\u201d or create below",
      },
      edge: {
        typeContain: "Structural contain",
        containNote: "Derived from note ranges; semantic containment is NOT verified",
        typeContainSemantic: "Contain (author-confirmed)",
        containSemanticNote: "Whole-part relation asserted by the author/curation",
        typeReference: "Reference",
        typeExtend: "Extend",
        originLink: "Link",
        originRange: "Nested",
        originManual: "Manual",
        outTitle: "Outgoing",
        inTitle: "Incoming",
        suppressed: "Suppressed",
        restoreBtn: "Restore",
        suppressBtn: "Suppress",
        configLinkBtn: "Configure link",
        noOut: "No outgoing edges",
        inScopeNote: "Incoming edges need a whole-KB scan; only in-file incoming edges are shown",
        createTitle: "New edge",
        targetKp: "Target KP",
        targetPlaceholder: "Enter a KP id",
        typeLabel: "Edge type",
        optReference: "Reference",
        optExtend: "Extend",
        relevanceLabel: "Relevance",
        createBtn: "Create",
        suppressInProg: "Suppressing contain edge\u2026",
        opFailed: "Operation failed",
        suppressedContain: "Contain edge suppressed",
        restoreInProg: "Restoring contain edge\u2026",
        restoredContain: "Contain edge restored",
        curateTitle: "Confirm whole-part relation",
        curateBtn: "Confirm whole-part",
        curateInProg: "Writing semantic confirmation...",
        curateConfirm: "Confirm that \"{parent}\" contains \"{child}\" as a whole-part relation? Evidence anchor: {file} line {line} (child knowledge point text).",
        curated: "Confirmed as whole-part (author-confirmed)",
        curateNoAnchor: "No usable evidence line (child KP has no resolved line range)",
        curateRemoveBtn: "Remove semantic confirmation",
        curateRemoveTitle: "Remove semantic confirmation",
        curateRemoveConfirm: "Remove the whole-part confirmation of \"{child}\" by \"{parent}\"?",
        curateRemoved: "Semantic confirmation removed (back to structural containment)",
        curateFailed: "Semantic confirmation failed",
        confirmDelete: "Delete edge {src} \u2192 {tgt} ({type})?",
        deleteInProg: "Deleting edge\u2026",
        deleted: "Edge deleted",
        needTargetId: "Enter a target KP id",
        createInProg: "Creating edge\u2026",
        createFail: "Failed to create edge",
        created: "Edge created",
      },
      aux: {
        syncFail: "Sync failed",
        merged: "Merged {n} candidates from aux",
        none: "aux synced, no new candidates",
        noTagSuggest: "No tag suggestions",
        tagAdded: "Added {n} system candidates",
        mergeHint: "Knowledge points with similar names (for reference only; merging is manual):",
      },
      confirm: {
        cannot: "Cannot confirm",
        endOutOfRange: "End line {end} exceeds the body ({total} lines total)",
        missingId: "Proposal lacks an id",
        missingName: "Proposal lacks a name",
        idTaken: "Target id already exists",
        validateFail: "Validation failed",
        inProg: "Confirming knowledge point\u2026",
        writeFail: "Write failed",
        done: "Knowledge point confirmed",
        doneDetail: "{kpId} L{start}\u2013{end}",
        nonePending: "No pending items to confirm",
        confirmAll: "This will directly confirm {n} pending proposals (using each proposal's default id and name).\nItems with id conflicts or invalid ranges are skipped and listed at the end.",
        working: "Confirming\u2026 {cur}/{total}: {name}",
        skNoId: "{name}: lacks id/name",
        skRange: "{name}: range exceeds the body",
        skIdTaken: "{name}: id already exists",
        skValidate: "{name}: validation failed {msg}",
        skWrite: "{name}: {msg}",
        result: "Confirmed {ok} \u00b7 skipped {skip}",
        alert: "The following {n} items could not be auto-confirmed:\n\n{list}\n\nHandle them manually via \u201cConfigure & confirm\u201d.",
        allDone: "All {n} confirmed",
      },
      jump: {
        done: "Jumped \u00b7 {label}",
        confirmBtn: "Confirm jump",
      },
      linkEdge: {
        recommendFail: "Recommendation failed",
        applied: "Applied {tid} recommendation",
        notIntegrated: "Smart recommendation not integrated yet",
        defaultDetail: "{tid} default {rel}",
        typeLabel: "Type",
        strengthLabel: "Strength",
        relTitle: "Edge strength relevance",
        suggestBtn: "Suggest",
        sectionTitle: "Graph edges",
        empty: "Select jump targets first, then configure semantic edge properties here",
        panelHint: "Set semantic relations separately for each of the selected targets below.",
      },
      linkSave: {
        hintNoTarget: "Add at least one jump target",
        hintNeedAnchor: "Enter match text and add a jump target below",
        statusCreate: "New link \u00b7 {n} targets",
        statusMulti: "{n} jump targets selected",
        statusSingle: "1 jump target selected",
        targetExists: "Target already exists",
        addFail: "Add failed",
        titleCreate: "Create link",
        titleCreateNamed: "Create link \u2014 {text}",
        titleEdit: "Edit link \u2014 {text}",
        titleMulti: "Multi-target link \u2014 {title}",
        foundRoute: "Existing route found",
        fail: "Save failed",
        needTarget: "Select at least one target",
        needAnchor: "Enter the match text",
        needPositions: "Check the body match positions in the panel",
        saving: "Saving\u2026",
        attachFail: "Attach failed",
        saved: "Link saved",
        savedDetail: "{saveAnchor} \u2192 {targets}",
      },
      linkMeta: {
        anchorLabel: "Match text",
        anchorPlaceholder: "Text visible in the body and preview, i.e. the jump key",
        metaHint: "Corresponds to the body <code>[[match text]]</code>. The input is a search term; on save the canonical body text of the selected match is used.",
        openTitle: "Opens when clicked",
        targetsHint: "Check targets to take part in the jump.",
        legendSel: "Selected (takes part in the jump)",
        legendUnsel: "Not selected (kept as an alternate)",
        legendPrimary: "First in queue (jump)",
        legendQueued: "Selected, queued",
        legendPlain: "Not selected",
        noTarget: "No targets yet \u00b7 add a KP id or file stem below",
        pickAria: "Select",
        addPlaceholder: "id or tag:rl policy \u2026",
        addBtn: "Add",
        m4Summary: "Smart match (M4 \u00b7 tag / Lexical)",
        m4Hint: "Typing a tag: prefix searches knowledge points by tag; if nothing matches you can create an unbound link or a new knowledge point.",
        pickBtn: "Use",
        queuePrimary: "Queue leader: {name}",
        queueMore: " \u00b7 {n} more will join the tag list",
        queueHint: "Click a dot to multi-select; click the queue leader again to cancel",
      },
      linkOps: {
        detachConfirm: "Remove this occurrence from the jump entry?\n\nL{line} \u00b7 {label}\n\nOnly this link mark is removed; the jump configuration is kept.",
        noLine: "Cannot locate the line",
        noLineDetail: "Right-click the link in the preview",
        removing: "Removing\u2026",
        removeFail: "Remove failed",
        detached: "Removed this occurrence from the jump entry",
        deleteConfirm: "Delete the jump entry \u201c{anchor}\u201d?\n\nThe link configuration will be removed and all [[{anchor}]] wrappers in the body will be unwrapped (keeping the visible text).",
        deleting: "Deleting\u2026",
        deleteFail: "Delete failed",
        deleted: "Jump entry deleted",
        unwrapConfirm: "Remove the link mark and keep the display text?\n\n{text}",
        unwrapped: "[[]] mark removed",
      },
      linkClick: {
        unresolvable: "Multi-target link cannot be resolved",
        notFound: "Not found: [[{target}]]",
        failed: "Link failed: {target}",
        unboundTitle: "Unbound target: {target}",
        unbound: "Unbound",
        graphLinkWord: "Link",
        notInGraph: "(target not in the graph)",
      },
      style: {
        notEditable: "This content is not editable",
        applyFailed: "Failed to apply style",
        rangeBoundary: "The selection boundary contains unsplittable elements or spans paragraphs",
        invalidBlock: "The selection contains an invalid block",
        uneditableContent: "The selection contains uneditable content (table/code/formula etc.)",
        crossList: "Applying styles across list selections is not supported yet",
        crossQuote: "Applying styles across blockquote boundaries is not supported yet",
        boundaryUnsplit: "The selection boundary cannot be split",
        unsupportedType: "Unsupported style type",
        singleLineOnly: "Formatting only supports a selection within a single line",
        applied: "Style applied",
        needPreviewSel: "Select text in the preview first, then use “Remove color”",
        needSourceSel: "Select text in the source first",
        formatFail: "Formatting failed",
        readonly: "Read-only mode: cannot apply styles (turn on “Edit” first)",
      },
      clip: {
        empty: "Clipboard is empty or unreadable",
        needCursor: "Place the cursor in the source editor first",
        editorNotReady: "Editor not ready",
        pasteFail: "Paste failed (current position is not editable)",
        pasted: "Pasted",
        delSelFail: "Cannot delete this selection: it contains content that cannot be removed with a selection",
        cutSelFail: "Copied to clipboard, but cannot delete this selection: it contains content that cannot be removed with a selection",
        selFailDetail: "The document was not changed. The leading frontmatter (document header) cannot be removed with a selection; otherwise try a smaller selection.",
        blockNameParagraph: "paragraph",
        blockNameHeading: "heading",
        blockNameList: "list",
        blockNameQuote: "quote",
        blockNameTable: "table",
        blockNameCode: "code block",
        blockNameMath: "formula block",
        blockNameMermaid: "diagram block",
        blockCount: "{name} x{n}",
        deletedSummary: "Deleted: {parts}",
        pasteReplaceFail: "Cannot paste over this selection: it contains content that cannot be removed with a selection",
        pasteReplaced: "Selection replaced",
      },
      assist: {
        ellipsisTop: "\u2026 above lines 1\u2013{to}",
        ellipsisBottom: "\u2026 below lines {from}\u2013{total}",
        rangeLabel: "Range preview",
        previewModeAria: "Preview mode",
        viewSource: "Source",
        viewMarkdown: "Markdown",
        rangeError: "Invalid range: end cannot be before start",
        defaultName: "New knowledge point",
      },
      kpSave: {
        fail: "Save failed",
        nameEmpty: "Name cannot be empty",
        idEmpty: "Id cannot be empty",
        renameConfirm: "Rename knowledge-point id “{oldId}” to “{newId}”?\nLink configs across the KB and body [[…]] will sync; display text is unchanged.",
        migrating: "Migrating id…",
        migrateFail: "Id migration failed",
        migrateStats: "{n} file configs · {m} body positions",
        migrated: "Id migrated {old} → {new}",
        savingCfg: "Saving configuration…",
        updated: "Updated {kpId}",
        updatedTags: "Updated tags · {kpId}",
        deleteConfirm: "Delete knowledge point “{label}”?\nThe configuration entry is removed; the body is not rewritten.",
        deleting: "Deleting…",
        deleteFail: "Delete failed",
        deleted: "Knowledge point deleted",
        invalidRange: "Invalid range",
        endBeforeStart: "End cannot be before start",
        endBeyond: "End line {end} exceeds the body ({total} lines total); use the editor line numbers, not the file line numbers including frontmatter",
        cannotSave: "Cannot save",
        startEmpty: "Start line {start} is empty; choose a line with content",
        endEmpty: "End line {end} is empty; choose a line with content",
        created: "Knowledge point created",
        updatedRange: "Range updated",
      },
    },
    langs: { "zh-CN": "中文（简体）", en: "English" },
    win: {
      controlsAria: "Window controls",
      minimize: "Minimize",
      maximize: "Maximize",
      restore: "Restore",
      close: "Close",
    },
    assist: {
      rangeTag: "Range",
    },
    dlg: {
      kpTitle: "Knowledge Point Config",
      configTitle: "File Config",
      assistTitle: "Locate Assistant",
      kpDelete: "Delete knowledge point",
    },
    color: {
      yellow: "Yellow", yellowShort: "Y",
      green: "Green", greenShort: "G",
      red: "Red", redShort: "R",
      blue: "Blue", blueShort: "B",
      orange: "Orange", orangeShort: "O",
      purple: "Purple", purpleShort: "P",
      gray: "Gray", grayShort: "Gy",
      noneShort: "None",
      addShort: "Add",
      addTitle: "Pick a color and add it to the palette",
      hlNoneTitle: "Remove highlight",
      fcNoneTitle: "Remove font color",
      customTitle: "Add custom color",
      ctxHead: "Custom color {hex}",
      ctxDelete: "Delete this color",
      swatchTitle: "Custom color {hex} (right-click to delete)",
      inPalette: "Color {hex} is already in the palette",
      added: "Added custom color {hex}",
      deleted: "Deleted custom color {hex}",
    },
    brush: {
      style: { bold: "Bold", italic: "Italic", highlight: "Highlight", fontcolor: "Font color" },
      ready: "Brush ready: pick more styles if needed, or left-drag to paint them all at once; right-click a selected style to drop just that one",
      cancelled: "Brush cancelled",
      cancelPart: "Dropped {x}; other styles kept",
      standby: "Brush ready: left-drag to paint {x}; right-click a selected style to cancel it",
      applied: "Applied {x}; keep dragging to paint, or press Esc to exit",
      noStyle: "No style selected. Click a style button or a color swatch first",
      applyFail: "Failed to apply the style",
    },
    srcEdit: {
      cutClipboardFailed: "Cut failed: could not write to the clipboard — nothing was deleted (you can retry).",
    },
    app: {
      loadingStage: {
        startup: "Starting\u2026",
        restoring: "Restoring window\u2026",
        files: "{n} files",
        knowledgePoints: "{n} knowledge points",
        subgraphs: "{n} subgraphs",
      },
      status: {
        ready: "Ready",
        kbLoaded: "Knowledge base loaded",
        kbOpened: "Knowledge base opened",
        kbEmpty: "No knowledge base open",
        kbEmptyDetail: "Click \u201cOpen Knowledge Base\u201d to pick a folder",
        waitingBackend: "Waiting for backend\u2026",
      },
      scope: { aria: "Search scope" },
      openKbFirst: "Open a knowledge base first",
      openFileFirst: "Open a file first",
      listFailed: "Failed to list files",
      loading: "Loading\u2026",
      loadFailed: "Failed to load",
      apiUnavailable: "API unavailable: {fn}",
      stat: {
        kpLines: "{kp} KP \u00b7 {lines} lines",
        errors: "{n} errors",
        warnings: "{n} warnings",
        sidecar: " \u00b7 config {parts}",
      },
      kpListSelectFile: "Select a file",
      kpListNoKp: "No knowledge points \u00b7 right-click an entry or open \u201cConfiguration\u201d",
      jump: {
        kpDegraded: "Knowledge point range could not be resolved; jumped to line {line}",
        kpUnresolved: "Knowledge point range could not be resolved and no line is available; cannot position",
        kpNotFound: "Jump failed: knowledge point not found",
        kpResolveFailed: "Knowledge point range could not be resolved",
        kpReason: "Reason: {reason}",
      },
      kpListOnlyProposals: "No approved KP \u00b7 {n} heading proposals",
      kpListOnlyProposalsHint: "Open \u201cConfiguration\u201d \u2192 Pending",
    },
    toolbar: {
      back: { title: "Back (Alt+Left)" },
      forward: { title: "Forward (Alt+Right)" },
      open: "Open",
      openTitle: "Open knowledge base",
      file: "File",
      fileTitle: "File actions: Open / Import / New Window / Open Recent / Close Knowledge Base / Quit; Export reserved",
      newWindow: "New Window",
      newWindowTitle: "Create a new window with no knowledge base opened",
      openRecent: "Open Recent",
      openRecentTitle: "List recently opened knowledge bases (opens in this window; opens a new window when another KB is already open)",
      recentEmpty: "No recently opened knowledge bases",
      recentLoadFailed: "Failed to load the recent list",
      newWindowFailed: "Failed to open a new window",
      export: "Export",
      exportTitle: "Export knowledge base (reserved for a future release)",
      import: "Import",
      importTitle: "Import (agent flat file / Markdown folder / KB bundle)",
      kbAgent: "Create Trae Agent",
      kbAgentTitle: "Generate a Trae agent kit for this knowledge base and copy the instructions",
      refresh: "Reload",
      refreshTitle: "Reload files from disk (does not rebuild links or graph)",
      build: "Rebuild graph",
      buildTitle: "Rebuild links and graph (slower; syncs link config first, then regenerates the graph)",
      check: "Check",
      checkTitle: "Knowledge base integrity check",
      settings: "Settings",
      settingsTitle: "Settings",
      closeKb: "Close Knowledge Base",
      closeKbTitle: "Close the knowledge base and return to the welcome page (same as the old toolbar \u201cExit\u201d button)",
    },
    search: {
      scopeKb: "All",
      scopeKbTitle: "Search whole knowledge base",
      scopeFile: "File",
      scopeFileTitle: "Current file only",
      ph: "Search knowledge points, tags…",
      title: "Global search (Ctrl+K · Shift+Enter current file)",
      statusSearching: "Searching\u2026",
      statusSearchFailed: "Search failed",
      statusDone: "Search complete",
      scopeFileSuffix: " \u00b7 {file}",
      scopeFileNamed: "Search only {file}",
      scopeKbSwitchTitle: "Search whole KB (click to switch to current file)",
      scopeFileSwitchTitle: "Current file only (click to switch to whole KB)",
      noMatch: "No match \u00b7 {q}",
      semReasonNotEnabled: "Semantic search is off (Settings \u2192 Search)",
      semReasonNotInstalled: "Semantic search dependencies not installed (torch / transformers)",
      semReasonIndexEmpty: "Semantic index is empty",
      bodyLocateTip: " \u00b7 enable \u201cLocate matches in body\u201d in Settings \u2192 Search",
      bodySection: "Body matches",
      bodyLineTitle: "Body line match",
      resultCount: "{total} result(s) \u00b7 {q}{suffix}",
      scoreSem: "Semantic {n}%",
      scoreLex: "Lexical {n}",
      tier: { high: "High", medium: "Medium", low: "Low" },
      settings: {
        heading: "Search kernel",
        noteMain: "The Lexical layer (inverted index + jieba) is always on. Semantic search uses a <strong>local</strong> sentence-transformers model (default cache <code>~/.cache/huggingface</code>); it runs fully offline after the first download. Vector indexes persist in the knowledge base\u2019s <code>.memoria/cache/embeddings/</code> and are re-encoded incrementally for changed KPs only.",
        enableEmbedding: "Enable semantic search (Embedding)",
        noteEmbedding: "When enabled, the toolbar search merges Lexical + semantic paths; when off, literal matching only.",
        bodyLocate: "Locate matches in document body",
        noteBodyLocate: "Besides KP results, substring-match inside Markdown body lines and locate them (non-KP hits, shown in tiers).",
      },
    },
    side: {
      tabs: { aria: "Explorer" },
      tab: { files: "Files" },
      split: { title: "Drag to adjust graph / knowledge-point list ratio" },
      collapseTitle: "Collapse sidebar",
      expandTitle: "Expand file tree",
      // 0.4.7 task-136：auto-collapsed (responsive) tooltip. Must mention the dock trade-off,
      // otherwise expanding the sidebar makes the dock disappear with no explanation.
      autoCollapsedTitle: "Auto-collapsed for space; click to expand (the agent dock will be hidden to make room)",
      kp: {
        label: "Knowledge Points",
        config: "Config",
        configTitle: "Configure current file (knowledge points & links)",
        "new": "New",
        newTitle: "New knowledge point (current file)",
      },
    },
    agent: {
      loading: { ready: "Preparing chat\u2026" },
      loadEarlier: "Load {n} earlier messages",
      btnTitle: "Chat panel: show / collapse the right-side dock",
      dockAria: "Chat",
      dockResizeTitle: "Drag to resize the chat dock",
      dockNoSpace: "Not enough space — the chat dock stays hidden; collapse or narrow the left sidebar first",
      net: {
        label: "Network",
        title: "Allow this panel to call the remote model; when off, sending is disabled (config key enabled)",
      },
      model: { none: "No model configured", netOff: "network off" },
      settings: {
        toggle: "Settings",
        baseUrl: "Model endpoint",
        baseUrlPh: "https://…/v1",
        model: "Model",
        modelPh: "defaults to deepseek-chat",
        apiKey: "API key",
        apiKeyPh: "Leave blank to keep the stored key",
        apiKeySet: "Stored: {masked} (enter a new value to overwrite)",
        timeout: "Timeout (s)",
        timeoutPh: "defaults to 60",
        path: "Config: {path}",
        save: "Save",
        saved: "Settings saved",
        saveFailed: "Failed to save settings",
      },
      input: {
        ph: "Ask a question about this knowledge base (Enter to send, Shift+Enter for a new line)",
        aria: "Chat input",
      },
      send: "Send",
      stop: "Stop",
      stopTitle: "Stop this generation: the backend really cancels (closes the model stream, no more tokens); the partial text is kept",
      stopped: "(stopped)",
      history: {
        none: "(New chat)",
        capped: " (truncated)",
        delete: "Delete",
      },
      messagesAria: "Chat messages",
      empty: "No messages yet. `file:line` references in answers are clickable.",
      role: { user: "Me", assistant: "Agent" },
      sources: "Sources {n}",
      sourcesExpandTitle: "Show sources",
      sourcesCollapseTitle: "Hide sources",
      sourcesToggleTitle: "Click to show/hide sources",
      // Tooltip for the `@relative/path` reference chips (dropped from the file tree;
      // directories reveal in the tree, files open directly)
      mention: {
        openTitle: "Open {path}",
        revealTitle: "Reveal {path} in the file tree",
      },
      status: {
        thinking: "Generating…",
        elapsed: "{n}s",
        usage: "Usage {prompt}+{completion}={total} tokens{estimated}",
        usageEstimated: " (estimated)",
        session: "Session {id}",
        stopped: "Stopped (the partial text was kept; you can ask again right away)",
        dropped: "Knowledge base changed, this result was dropped",
        timeout: "Polling timed out (the backend may still be generating)",
      },
      // Agent usage cell in the bottom status bar (index.html `#status-agent`, updated by js/agent-panel.js)
      statusBar: {
        span: "↑{prompt} ↓{completion}",
        spanCache: " · {rate} cached",
        line: "This turn: input {prompt} / output {completion} / total {total} tokens",
        cache: "Cache: hit {hit} / miss {miss} / hit rate {rate}",
        cacheUnknown: "Cache: unknown (not reported by the endpoint, or an older session)",
        estimated: "(this turn's usage is estimated — the endpoint returned no usage)",
        session: "Session total ({turns} turns): input {prompt} / output {completion} / total {total} tokens",
        sessionCache: "Session cache total: hit {hit} / miss {miss} / hit rate {rate}",
        hint: "Click to open the chat panel",
      },
      err: {
        unknown: "Unknown error",
        no_kb: "Open a knowledge base first",
        empty_question: "Enter a question",
        net_disabled: "Network access is off; turn it on in Settings → Chat before asking",
        no_base_url: "No model endpoint configured; fill in base_url under Settings above",
        busy: "The previous question is still generating; stop it or wait for it to finish",
        unknown_job: "Job expired (the app may have restarted); ask again",
        unknown_session: "Session not found or deleted",
        sessionFailed: "Failed to read the session",
        cancelFailed: "Failed to stop (polling stopped locally)",
        config: "Model configuration unavailable",
        askFailed: "Generation failed",
        auth: "Endpoint authentication failed",
        credential: "API key missing or invalid",
        rateLimit: "Rate limited by the endpoint; retry later",
        quota: "Account quota or balance exhausted",
        timeout: "Model request timed out",
        context: "Request exceeds the model context window",
        transport: "Network transport failed",
        server: "Endpoint server error",
        emptyResponse: "The model returned an empty response",
        protocol: "Endpoint response violated the protocol",
        invalidRequest: "The endpoint rejected the request",
      },
    },
    view: {
      source: "Source",
      sourceTitle: "Source",
      preview: "Preview",
      previewTitle: "Markdown preview",
      split: "Split",
      splitTitle: "Split view",
      toggleAria: "View mode",
    },
    edit: {
      mode: {
        aria: "Edit mode",
        title: "Edit mode: click to place cursor (click again to exit)",
        browseTitle: "Browse mode: click links to jump (click again to edit)",
        btn: "Edit",
      },
      fmt: {
        aria: "Format tools",
        boldTitle: "Bold (Ctrl+B): paint with left-drag, right-click to clear",
        italicTitle: "Italic (Ctrl+I): paint with left-drag, right-click to clear",
        highlightTitle: "Highlighter: pick color, paint with left-drag, right-click to clear",
        fontcolorTitle: "Font color: pick color, paint with left-drag, right-click to clear",
        image: "Image",
        imageTitle: "Insert image (copied into .memoria/images; place the text cursor in preview first)",
      },
      block: {
        aria: "Block edit tools",
        lang: "Language",
        none: "None",
        editCodeBlock: "Edit code block",
        editMermaid: "Edit Mermaid diagram",
        type: "Type",
        flow: "Flowchart",
        sequence: "Sequence diagram",
        class: "Class diagram",
        state: "State diagram",
        er: "ER diagram",
        gantt: "Gantt chart",
        editMathBlock: "Edit math block",
        symbols: "Symbols",
        editTable: "Edit table",
        addRow: "Add row",
        addRowShort: "+row",
        addCol: "Add column",
        addColShort: "+col",
        editImage: "Edit image",
        align: "Align",
        alignLeft: "Align left",
        alignLeftShort: "L",
        alignCenter: "Center",
        alignCenterShort: "C",
        alignRight: "Align right",
        alignRightShort: "R",
        size: "Size",
        imgWidth: "Image display width",
        name: "Name",
        nameSize: "Name font size",
        nameToggle: "Show/hide image name",
        nameOn: "Name:on",
        nameOff: "Name:off",
        editInlineMath: "Edit inline math",
      },
    },
    welcome: { open: "Open knowledge base", tagline: "snippet range · link jump · navigation stack" },
    dialog: { closeTitle: "Close" },
    modal: { settings: "Settings" },
    settings: {
      tab: {
        graph2d: "2D Graph",
        graph3d: "3D Graph",
        groups: "Node Groups",
        search: "Search",
        check: "Check",
        view: "View",
      },
      reset: "Reset to defaults",
      configPath: "Settings are saved in: {path}",
      display: {
        themeGroup: "Theme",
        themeLabel: "Appearance",
        themeSystem: "Follow system",
        themeDark: "Dark",
        themeLight: "Light",
        themeNote: "Applies immediately and is saved; \"Follow system\" tracks the OS appearance.",
        langGroup: "Language",
        langLabel: "UI language",
        langNote: "UI text switches instantly and is saved automatically.",
        text: "Typography",
        fontNote: "Applies to source, split and preview body text; headings/code/blockquotes scale proportionally.",
        fontSize: "Font size",
        fontDefault: "Default {def}px, range {min}–{max}px.",
        uiScaleGroup: "UI scaling",
        uiScaleNote: "Scales the whole app UI (equivalent to browser Ctrl+±).",
        contentMinGroup: "Document width",
        contentMinLabel: "Minimum document width (px)",
        contentMinNote: "Minimum width kept for the document area. Larger values hide the agent dock earlier when the window gets narrow.",
        contentMinHint: "Range 180–560, default {def}. Applies and saves immediately.",
        uiScale: "Zoom",
        uiScaleHint: "Shortcuts: Ctrl+= zoom in / Ctrl+- zoom out / Ctrl+0 reset to 100%.",
        resetScale: "Reset to 100%",
      },
    },
    check: {
      modalTitle: "Knowledge Base Check",
      rerun: "Re-run",
      copy: "Copy Report",
      copyDone: "Check report copied to clipboard",
      copyFailed: "Copy failed — please select and copy manually",
      report: {
        title: "Knowledge Base Check Report",
        time: "Checked at",
        statLine: "Files {files} · Errors {errors} · Warnings {warnings}",
        noItems: "(none)",
      },
      kbName: "Knowledge base",
      pending: "pending",
      badge: {
        error: "Error",
        warning: "Warning",
        tooltipMixed: "Errors: {err} · Warnings: {warn}",
        tooltipErrors: "Errors: {n}",
        tooltipWarnings: "Warnings: {n}",
      },
      open: "Open",
      openFile: "Open file",
      openFileNamed: "Open {file}",
      empty: "No check results yet.",
      noProblems: "No config or graph issues found.",
      summaryChecked: "Checked {files} Markdown files",
      word: {
        error: "error",
        errors: "errors",
        warning: "warning",
        warnings: "warnings",
      },
      stat: {
        head: "Check",
        pass: "Check passed",
        errors: { one: "{n} error", many: "{n} errors" },
        warnings: { one: "{n} warning", many: "{n} warnings" },
        graphTodo: "Graph: {n} pending",
        graphIssuesFile: "Graph edges: {n} · {file} · click to locate",
        graphIssuesKb: "Graph edges: {n} · {file}{more} · click to open",
        moreFiles: " ({n} files)",
      },
      section: {
        kb: "Whole KB",
        pathMoves: "Path changes",
        manifest: "File manifest",
        graphEdges: "Graph edges",
      },
      repairBtn: "Repair paths",
      syncManifestBtn: "Update file manifest",
      note: {
        pathMovesRepair: "Detected moved/renamed files. Repair paths first (this syncs metadata, pending confirmations and the file manifest); do not \u201cUpdate file manifest\u201d before that.",
        manifestBaseline: "First open: file manifest created ({docs} docs)",
        manifestConsistent: "File manifest matches disk ({docs} docs)",
      },
      pathmove: {
        match: "content hash matched",
        drift: "sidecar path drift",
      },
      confirm: {
        repair: "Repair detected path changes?\nThis updates metadata paths, pending confirmations and the file manifest.",
      },
      status: {
        syncStart: "Updating file manifest\u2026",
        manifestUpdated: "File manifest updated",
        syncFailed: "Sync failed",
        repairing: "Repairing paths\u2026",
        pathRepaired: "Paths repaired",
        repairFailed: "Repair failed",
        checkFailed: "Check failed",
        graphEdgeAt: "Graph edges \u00b7 {file}",
        repairedStats: "{done}/{total} fixed",
      },
      countDocs: "{n} docs",
      hint: {
        file: "{label}: {message}",
        kb: "KB-wide {n} issues \u00b7 {file}{more}: {message}",
      },
      settings: {
        heading: "Silent check",
        noteMain: "Periodically validates the knowledge base in the background; the Check button shows a red badge on errors and a yellow badge on warnings. Status-bar stats are colored accordingly.",
        interval: "Check interval",
        enabled: "Enable silent check",
        noteOff: "When the interval is Off no background check runs; opening a knowledge base still performs one check.",
        off: "Off",
        seconds: "{n} s",
        minutes: "{n} min",
      },
      issue: {
        /* kb_integrity */
        duplicate_kp_id_global: "Knowledge point id “{kp_id}” appears in {count} files.",
        orphan_md: "Document is missing metadata config: {rel}",
        orphan_sidecar: "Config file has no matching document: {rel}{fileSuffix}",
        /* path repair / manifest sync RPC errors */
        path_move_invalid: "Invalid path for repair.",
        path_target_missing: "Target document does not exist: {rel}",
        kb_dir_missing: "Directory does not exist: {kb}",
        manifest_blocked_by_path_moves: "Path changes detected. Use “Repair paths” first; updating the file manifest directly would leave the metadata paths unrecoverable.",
        /* manifest_diff */
        manifest_added: "New document found (not yet in the file manifest): {path}",
        manifest_removed: "Document in the file manifest was deleted: {path}",
        manifest_md_changed: "Document content was modified externally: {path}",
        manifest_sidecar_added: "Metadata config added: {path}",
        manifest_sidecar_removed: "Metadata config removed: {path}",
        manifest_sidecar_changed: "Config content was modified externally: {path}",
        /* link_audit (graph edges) */
        virtual_link: "Link “{anchor}” is not bound to a target; no graph edge is built.",
        no_instances: "Link “{anchor}” has configured targets but no instances; no graph edge is built.",
        instance_outside_kp: "Link “{anchor}” (L{line}) lies outside any KP range; no graph edge is built.",
        unresolved_graph_target: "None of the targets of link “{anchor}” (L{line}) can be resolved to a KP id ({targets}).",
        partial_targets: "Some targets of link “{anchor}” (L{line}) are not in the graph: {targets}",
        missing_sidecar_link: "Wikilink [[{anchor}]] inside KP “{src}” (L{line}) has no sidecar links[] entry; no graph edge is built.",
        missing_instances_row: "Wikilink [[{anchor}]] inside KP “{src}” (L{line}) has no matching instances row; no graph edge is built.",
        /* sidecar_validate — file level */
        file_conf_invalid: "Invalid sidecar config format.",
        schema_version_missing: "Missing schema_version; will be treated as 1.",
        schema_version_unsupported: "Unsupported schema_version: {ver}",
        file_field_mismatch: "Config file field ({file_field}) does not match its location ({rel}).",
        kps_missing: "Missing knowledge_points.",
        kps_not_list: "knowledge_points must be a list.",
        /* sidecar_validate — knowledge point level */
        kp_item_invalid: "knowledge_points[{idx}] is not an object.",
        kp_missing_id: "knowledge_points[{idx}] is missing id.",
        kp_dup_id: "Duplicate knowledge point id: {kp_id}",
        kp_missing_name: "KP {kp} is missing name.",
        tags_not_list: "KP {kp} tags must be a list.",
        tag_item_invalid: "KP {kp} tags[{idx}] is invalid.",
        aliases_not_list: "KP {kp} aliases must be a list.",
        alias_item_invalid: "KP {kp} aliases[{idx}] is invalid.",
        tc_not_list: "KP {kp} tag_candidates must be a list.",
        tc_item_invalid: "KP {kp} tag_candidates[{idx}] is not an object.",
        tc_missing_tag: "KP {kp} tag_candidates[{idx}] is missing tag.",
        tc_source_invalid: "KP {kp} tag_candidates[{idx}] has an invalid source.",
        cand_field_not_list: "KP {kp} {field} must be a list.",
        cand_item_invalid: "KP {kp} {field}[{idx}] is not an object.",
        cand_item_missing_key: "KP {kp} {field}[{idx}] is missing {key}.",
        cand_source_invalid: "KP {kp} {field}[{idx}] has an invalid source.",
        cand_status_invalid: "KP {kp} {field}[{idx}] has an invalid status.",
        kp_range_missing_snippet: "KP {kp} range is missing {snippets} snippet.",
        kp_range_relocate_failed: "KP {kp_id}: range cannot be relocated ({error}).",
        kp_range_start_after_end: "KP {kp_id}: start line is after end line.",
        /* sidecar_validate — edges */
        edges_not_list: "edges must be a list.",
        edge_item_invalid: "edges[{idx}] is not an object.",
        edge_type_invalid: "edges[{idx}] has an invalid type: {type} (allowed: {allowed}).",
        edge_type_normalized: "edges[{idx}] type {type} will be normalized to {normalized}.",
        edge_missing_source: "edges[{idx}] is missing source_id.",
        edge_source_not_in_file: "edges[{idx}] source_id {sid} is not in this file's KP list.",
        edge_source_not_found: "edges[{idx}] source_id does not exist: {sid}",
        edge_targets_empty: "edges[{idx}] ({type}) has empty targets.",
        edge_target_not_found: "edges[{idx}] target does not exist: {tid}",
        edge_relevance_range: "edges[{idx}] relevance must be between 0 and 1.",
        edge_relevance_invalid: "edges[{idx}] relevance is invalid.",
        /* sidecar_validate — links */
        links_not_list: "links must be a list.",
        link_item_invalid: "links[{idx}] is not an object.",
        link_missing_anchor: "links[{idx}] is missing anchor_text.",
        link_edge_type_invalid: "links[{idx}] has an invalid edge_type: {type} (allowed: {allowed}).",
        link_no_targets: "links[{idx}] is not bound to a jump target (no graph edge is built).",
        link_target_not_found: "links[{idx}] target does not exist: {tid}",
        link_instances_not_list: "links[{idx}] instances must be a list.",
        link_relevance_range: "links[{idx}] relevance must be between 0 and 1.",
        link_relevance_invalid: "links[{idx}] relevance is invalid.",
        link_relevance_deprecated: "links[{idx}] relevance is deprecated; use target_edges instead.",
        link_te_not_object: "links[{idx}] target_edges must be an object.",
        link_te_empty_target: "links[{idx}] target_edges contains an empty target id.",
        link_te_item_invalid: "links[{idx}] target_edges[{tid}] must be an object.",
        link_te_edge_type_invalid: "links[{idx}] target_edges[{tid}] has an invalid edge_type.",
        link_te_relevance_range: "links[{idx}] target_edges[{tid}] relevance must be between 0 and 1.",
        link_te_relevance_invalid: "links[{idx}] target_edges[{tid}] relevance is invalid.",
      },
    },
    menu: {
      cursorPos: "Cursor position",
      paste: "Paste",
      pasteHint: "Insert clipboard content at the cursor",
      insertImage: "Insert image",
      insertImageHint: "Pick an image and copy it into .memoria/images",
      copy: "Copy",
      copyHint: "Copy the selected text",
      copyDone: "Copied: {text}",
      copyFailed: "Copy failed",
      copyMarkdown: "Copy Markdown",
      copyMarkdownHint: "Copy the source of the selected fragment",
      bold: "Bold",
      italic: "Italic",
      highlight: "Highlight",
      fontColor: "Font color",
      createLink: "Create link\u2026",
      makeKp: "Make knowledge point\u2026",
      linkUnbound: "unbound target",
      linkMulti: "multi-target link",
      linkResolved: "resolved",
      linkEdit: "Edit link\u2026",
      copyTargetKey: "Copy target key",
      copyDisplayText: "Copy display text",
      linkDetach: "Remove this entry from the jump",
      linkDetachHint: "Only removes this [[\u2026]] occurrence; the link config is kept",
      linkRemoveRoute: "Remove [[]] and delete the route",
    },
    link: {
      selectTarget: "Select jump target",
      viewAll: "View all links",
      saveJump: "Save and jump",
      confirmJump: "Confirm jump",
    },
    import: {
      conflictTitle: "Import Conflicts",
      resultTitle: "Import Result",
      copyReport: "Copy report",
      confirmImport: "Confirm import",
      preScanning: "Pre-scanning import\u2026",
      preScanFailed: "Pre-scan failed",
      failed: "Import failed",
      running: "Importing\u2026",
      doneTitle: "Import finished",
      doneStats: "{files} file(s) \u00b7 {kp} KP",
      chooseTitle: "Choose import source",
      kindFlat: "Agent-organized flat file",
      kindFlatDesc: "TXT sections separated by --- (from an external agent)",
      kindMdDir: "Markdown folder",
      kindMdDirDesc: "Pick a folder; migrate its .md recursively (plain files go in as-is, frontmatter builds KPs)",
      kindBundle: "Knowledge-base bundle",
      kindBundleDesc: "Merge a complete package (.md + sidecar)",
      picking: "Opening file picker\u2026",
      copyAgentPrompt: "Agent organizing prompt",
      copyAgentPromptDesc: "Open & copy the prompt you send to an external agent",
      promptTitle: "Agent organizing prompt",
      promptLoading: "Loading prompt\u2026",
      copyPrompt: "Copy prompt",
      viewFormatDoc: "View format guide (Markdown support)",
      formatDocTitle: "Format guide: Markdown support",
      formatDocSource: "Source: docs/reference/preview-formats.md (authoritative render/style/interaction spec)",
      copyDoc: "Copy format guide",
      backToPrompt: "Back to prompt",
      promptUsage1: "Copy the prompt below and send it to an AI agent together with your raw knowledge text.",
      promptUsage2: "The agent returns files organized in Memoria flat format (--- separated .txt).",
      promptUsage3: "Then use Import \u2192 \u201cAgent-organized flat file\u201d in this app to receive and preview it.",
      promptUsage4: "Single source of truth: resources/agent-prompts/organize.zh-CN.md",
      previewTitle: "Import preview",
      pvSummary: "New files {filesNew} \u00b7 overwrite {filesOverwrite} \u00b7 rename {filesRename} \u00b7 skip {filesSkip} \u00b7 unchanged {filesUnchanged} \u00b7 new KP {kpNew} \u00b7 conflicts {conflicts}",
      copyJson: "Copy feedback (JSON)",
      copyMarkdown: "Copy feedback (Markdown)",
      applyAll: "Apply to all",
      applyAllPh: "Action for all conflicts (skip / overwrite / rename):",
      applyAllInvalid: "Invalid action; type skip / overwrite / rename",
      secConflicts: "Conflicts",
      confKindFile: "File",
      confKindKp: "KP",
      newRelPh: "New relative path",
      secFiles: "Files",
      secKp: "Knowledge points",
      rangePending: "(range to configure)",
      noKp: "No knowledge points (plain-file import)",
      act_new: "new",
      act_overwrite: "overwrite",
      act_rename: "rename",
      act_skip: "skip",
      act_unchanged: "unchanged",
      resultPartial: "Partially done \u2014 see errors below",
      resultStats2: "Files {files} \u00b7 unchanged {unchanged} \u00b7 overwritten {overwritten} \u00b7 renamed {renamed} \u00b7 skipped {skipped} \u00b7 sidecars {sidecars} \u00b7 KPs imported {imported}",
      resultStatsKp: "KPs: {imported} new \u00b7 {overwritten} overwritten \u00b7 {renamed} renamed \u00b7 {skipped} skipped",
      scanSummary: "Total <strong>{files}</strong> file(s), <strong>{sections}</strong> section(s), <strong>{kps}</strong> KP declaration(s).",
      conflictCount: "<strong>{n}</strong> KP id conflict(s) detected:",
      sourceLine: "Source: {source}:{line} \u2192 exists: {file} ({name})",
      skip: "Skip",
      overwrite: "Overwrite",
      rename: "Rename",
      newIdPh: "New KP id",
      copyDone: "Conflict report copied",
      resultOk: "Import succeeded",
      resultStats: "Wrote <strong>{files}</strong> file(s), imported <strong>{imported}</strong> KP(s), overwritten <strong>{overwritten}</strong>, renamed <strong>{renamed}</strong>, skipped <strong>{skipped}</strong>.",
      errorsLabel: "{n} error(s):",
    },
    kbAgent: {
      title: "Create a Trae Agent for the Knowledge Base",
      copyPrompt: "Copy instructions",
      copied: "Instructions copied",
      copyFailed: "Copy failed; please select and copy manually",
      failed: "Failed to create the Trae agent",
      running: "Generating the agent kit\u2026",
      done: "Agent kit generated",
      usageTitle: "How to use",
      dir: "Agent directory: {dir}",
      written: "Wrote {n} file(s):",
      skipped: "Skipped {n} existing identical file(s):",
      step1: "Open this knowledge base folder in Trae",
      step2: "Create a custom agent",
      step3: "Paste the instructions below into \u201cInstructions\u201d",
      step4: "Then start chatting: explain / write / review",
      autoUpdated: "Trae agent kit written for this knowledge base ({n} file(s))",
    },
    preview: {
      math: {
        timeout: "MathJax load timed out",
        texError: "TeX error",
        noRendered: "No rendered formula detected",
        texErrors: "{n} TeX error(s)",
        rawDelims: "{n} unprocessed delimiter(s)",
        notReady: "MathJax not ready",
      },
      mermaidFail: "Mermaid render failed: {msg}",
      markedMissing: "marked not loaded",
      lightboxHint: "Wheel to zoom \u00b7 Drag with left button to pan \u00b7 Esc or right-click to exit", mermaidZoom: "Zoom in (click)", mermaidZoomIn: "Zoom in", mermaidZoomOut: "Zoom out", mermaidFit: "Fit", mermaidFullscreen: "Fullscreen", mermaidZoomLevel: "Zoom {p}%",
      link: {
        unresolved: "Unbound target \u00b7 {key} (none of {total} targets can be resolved)",
        multi: "Multi-target link \u00b7 {resolved}/{total} resolvable",
        routed: "Routed link \u00b7 jump to {target}",
        jump: "Jump to {key}",
        title: "Link jump",
      },
      loadNotReady: "Preview module not loaded",
      rendering: "Rendering\u2026",
      renderFail: "Preview failed: {e}",
      okDetail: "Preview OK \u00b7 math {rendered}/{expected}",
      failDetail: "math {rendered}/{expected} \u00b7 issues",
      brief: "Preview",
      incomplete: "Preview did not fully succeed",
      selfcheck: "Preview self-check: {parts}",
      linkAuditHint: "Link consistency: {n} configured entries are not clickable [[\u2026]] in the body \u00b7 open \u201cConfiguration \u2192 Links\u201d and click \u201cAttach\u2026\u201d",
    },
    graph: {
      hint: {
        idle3d: "Left-drag to rotate \u00b7 scroll to zoom \u00b7 click to jump \u00b7 hover a body link to highlight",
        idle2d: "Scroll to zoom \u00b7 drag empty space to pan \u00b7 click to jump \u00b7 hover a body link to highlight",
        preview3d: "Left-drag to rotate \u00b7 scroll to zoom \u00b7 hover a node for details",
        preview2d: "Hover a node to see full info",
      },
      // KGViz D-KGV-03: continuous percentile size is relative ⇒ tooltip MUST show absolute degree
      hover: {
        degree: "Connections: {n}",
      },
      group: {
        allLabel: "All",
        allTitle: "All node clusters (horizontal strip)",
        tabTitle: "{name} \u00b7 {size} nodes \u00b7 {edges} edges",
      },
      build: {
        building: "Building\u2026",
        buildingDetail: "Syncing link configs and generating the graph",
        failed: "Build failed",
        done: "Build complete",
        doneDetail: "{msg} \u00b7 {n} items need manual setup",
        doneKinds: "{stats} ({kinds})",
      },
      loadFailed: "Failed to load graph",
      overlay2d: "Scroll to zoom \u00b7 drag empty space to pan \u00b7 click to jump",
      overlay3d: "Left-drag to rotate \u00b7 scroll to zoom \u00b7 click to jump",
      // 0.5 multilevel graph (B4.1): feature flag + legacy fallback copy
      multilevel: {
        beta: "Multilevel graph (Beta)",
        rendererLabel: "2D graph renderer",
        rendererMultilevel: "Multilevel (0.5)",
        rendererLegacy: "Legacy KGviz",
        rendererNote: "“Multilevel” uses 0.5 selective rendering (one hop by default, only what admission selected); “Legacy KGviz” keeps 0.4.10 behavior and can be switched back at any time.",
        fallbackLegacy: "Multilevel graph is unavailable; fell back to the legacy view",
        unavailable: "Multilevel graph backend is not ready (waiting for the read-only RPC)",
        loading: "Loading multilevel graph\u2026",
        empty: "No nodes to display in the current view",
        filterLabel: "Dimension",
        dimensionA: "Association A",
        dimensionH: "Hierarchy H",
        expandFull: "Expand all",
        expandDefault: "Default (1 hop)",
        legendTitle: "Legend",
        legendKp: "Knowledge point",
        legendCluster: "Cluster",
        legendGroup: "Group / subgraph",
        legendCollapsed: "Collapsed members",
        drillCrossEdges: "Cross-group edges {n}",
        drillRootCourse: "Course",
        legendEdgeSemantic: "Semantic edge",
        legendEdgeStructural: "Structural edge",
        legendEdgeReference: "Reference edge",
        legendEdgeExtend: "Association (extend) edge",
        suppressed: "{n} hidden (S4 budget)",
        levelFailed: "That level is unavailable: {msg}",
      },
      labelModes: {
        name_short: "Name (short)",
        id: "Knowledge point ID",
        name: "Name (full)",
        smart: "Smart summary (M4 search engine)",
      },
      sample: {
        rlOverview: { name: "RL Overview", desc: "Sub-folder example \u2014 learning path overview" },
        mdp: { name: "Markov Decision Process", desc: "Mathematical foundation of reinforcement learning" },
        bellman: { name: "Bellman Equation" },
        policyGradient: { name: "Policy Gradient" },
      },
      settings: {
        nodeLabel: {
          heading: "Node labels",
          note: "Canvas shows <strong>short labels</strong>; hovering the sidebar/preview shows id, file and description. Smart summaries are deferred to the M4 search engine.",
          display: "Display mode",
          maxLen: "Max label length",
        },
        layout: {
          t2d: "2D Layout",
          t3d: "3D Layout",
          note: "Force-directed parameters; 2D/3D each keep their own layout but share parameter names.",
          linkDistance: "Link length",
          repulsion: "Repulsion",
          linkStrength: "Link force",
          centerStrength: "Centering force",
          spreadFactor: "Initial spread",
          nodeRadius: "Node radius",
          arrowSize: "Arrow size",
          zoomNote2d: "Zoom: wheel sensitivity and range.",
          zoomNote3d: "Zoom: camera distance range and sensitivity.",
          zoomSensitivity: "Zoom sensitivity",
          zoomMin2d: "Min zoom",
          zoomMax2d: "Max zoom",
          zoomMinDist3d: "Min distance",
          zoomMaxDist3d: "Max distance",
          alphaNote: "Simulation alpha: residual heat, decay and drag reheat.",
          alphaMin: "Min alpha",
          alphaDecay: "Decay rate",
          alphaTarget: "Initial residual heat",
          dragReheat: "Drag reheat",
          dragReleaseReheat: "Release reheat",
        },
        style: {
          heading: "Graph style",
          note: "Standard is the classic rendering; Galaxy renders nodes as stars (brightness grows with degree, important nodes brighter and larger). Layout stays force-directed and interaction highlighting is unchanged. Glow strength is tuned separately for 2D/3D.",
          label: "Visual style",
          standard: "Standard",
          galaxy: "Galaxy",
          glow: "Glow strength",
        },
        groups: {
          heading: "Node groups",
          note: "Union-find connected components; the second row of sidebar tabs works for both 2D/3D. M4 may add smart naming and ordering.",
          distLabel: "Distribution",
          distGrid: "Cluster grid",
          distScatter: "Scattered",
          distNote: "Initial placement for the “All” tab. <strong>Cluster grid</strong>: each cluster takes a grid slot (spacing = cell pitch) and clusters do not repel each other, so many clusters tend to pile into one blob. <strong>Scattered</strong>: cluster centers are sprinkled inside a disc with no per-cluster anchor, letting “centering force toward the origin + inter-cluster repulsion” spread them out — isolated nodes with no edges drift to the outer area instead of being pinned to grid cells.",
          label: "Tab naming",
          hubName: "Hub name",
          hubId: "Hub ID",
          smart: "Smart naming (M4 placeholder)",
          maxLen: "Max tab characters",
          spacing: "“All” group spacing",
          sort: "Tab ordering",
          bySize: "By size (default)",
          hideSingle: "Hide single-node group tabs",
          placeholder: "M4 placeholder",
          futureTitle: "Later version",
        },
        preview: {
          heading: "Sample preview",
          resize: "Drag to adjust the preview height",
        },
      },
      view3d: {
        notLoaded: "THREE.js not loaded",
      },
    },
    img: {
      title: "Image Manager",
      openTitle: "Open image manager",
      menuLabel: "Image Manager\u2026",
      missing: "[missing image]",
      loading: "Loading\u2026",
      refresh: "Refresh",
      diagnose: "Check broken references",
      cleanup: "Clean up unused images",
      statSummary: "Images: {total} \u00b7 used {used} \u00b7 unused {unused}",
      emptyKb: "No images in this knowledge base yet",
      tagUsed: "used {n}",
      tagUnused: "unused",
      listSep: ", ",
      refsUsed: "Referenced by {files}",
      refsUnused: "Not referenced by any document",
      insert: "Insert",
      delete: "Delete",
      atLine: "({doc}, line {line})",
      edit: {
        replace: "Replace image",
        deleteRef: "Delete image (reference only)",
        replaceFailed: "Replace failed",
        notImageLine: "This line is not standard image syntax",
        replaced: "Image replaced",
      },
      diag: {
        title: "Check for broken image references",
        failed: "Check failed",
        clean: "No broken references found",
        unregTitle: "Referenced but not registered ({n}) \u2014 {reason}",
        unregReason: "filenames containing spaces or non-ASCII characters and not wrapped in angle brackets can be mistaken as unused and deleted on save",
        fix: "Fix to angle-bracket format",
        missingTitle: "Reference format OK but file missing ({n})",
        fileMissing: " \u26a0 file missing \u2014 re-add it under images",
        fileNotExists: " file missing",
      },
      status: {
        fixDone: "Fix applied",
        rewritten: "Rewrote {n} references",
        fixFailed: "Fix failed",
      },
      insert: {
        openDocFirst: "Open a document first to insert an image",
        importFailed: "Image import failed",
        stored: "Image imported",
        done: "Image inserted",
        failed: "Insert failed",
        noEditor: "Could not write to the source editor",
      },
      del: {
        blockedTitle: "Cannot delete",
        blockedBody: "This image is referenced by other documents, but not by the current one.\nRemove those references first, or use \u201cClean up unused images\u201d.",
        gotIt: "Got it",
        refTitle: "Remove references",
        refBody: "This image is referenced {n} times in the current document.\nRemove these references from this document (the file stays on disk).",
        onlyRefs: "Remove refs only",
        refsDone: "References removed (file kept on disk)",
        fileTitle: "Delete image file",
        fileBody: "\u201c{name}\u201d is not referenced by any document.\nDelete it from .memoria/images/? This cannot be undone.",
        fileBtn: "Delete with file",
        fileDone: "Image file deleted",
        failed: "Delete failed",
        fileGone: "File does not exist",
      },
      cleanup: {
        none: "No unused images",
        title: "Clean up unused images",
        body: "Found {n} images not referenced by any document: {names}{more}\n\nDelete these files? This cannot be undone.",
        more: " , {n} more",
        btn: "Clean up",
        done: "Cleaned up {n} unused images",
        doneList: "Cleaned up {n} unused images: {files}",
        failed: "Clean-up failed",
      },
    },
    tree: {
      empty: "No Markdown files",
      newFile: "New File",
      newFolder: "New Folder",
      rename: "Rename",
      delete: "Delete",
      renameTitle: "Rename File",
      renameDirTitle: "Rename Folder",
      renamePh: "Enter a new file name (.md appended automatically)",
      renameDirPh: "Enter a new folder name",
      dirRenamed: "Folder renamed",
      dirRenamedSynced: "Synced {files} documents, {sidecars} sidecars, {pending} pending items",
      newFilePh: "Enter a file name (.md appended automatically)",
      newFolderPh: "Enter a folder name",
      createBtn: "Create",
      deleteTitle: "Delete File",
      deleteBody: "Delete \u201c{name}\u201d? This cannot be undone.",
      renameFail: "Rename failed",
      renamed: "Renamed",
      renamedSynced: "Renamed and synced {n} link references ({m} file bodies, {s} sidecars)",
      deleteFail: "Delete failed",
      deleted: "Deleted",
      createFail: "Create failed",
      created: "Created",
      createdFolder: "Folder created",
    },
  };
  // ===== 2026-09-19 appended: status bar **balance slot cost tooltip** (hover shows hit/miss tokens + money) =====
  // Same key path (`agent.statusBar.*`); the definition just lives at end-of-file so that inserting into the
  // literal above would not shift every following line (docs anchor `zh-CN.js:<line>` in 01/02/04/06/07/08/09).
  Object.assign(g.MEMORIA_LOCALES["en"].agent.statusBar, {
    costLine: "cache hit:{hitTokens}tokens({hitCost} CNY), cache miss:{missTokens}tokens({missCost} CNY)",
    costNote: "This session (input only, output excluded). {model} list price ({date}), priced per turn by peak/off-peak; peak hours cost 2x.",
    costEmpty: "No priceable usage in this session (no records / legacy records lack cache detail / model not in the price list). {model} list price ({date}).",
  });
  // ===== 2026-09-19 appended: 4th sidebar tab "History" = **session picker** (moved off the dock <select>) =====
  // Same discipline as above: define at end-of-file (Object.assign / new object) so no `zh-CN.js`/`en.js`
  // line-number anchor documented elsewhere shifts.
  // Each row is two lines: title (single line, ellipsised) + meta (turns · relative time · capped), actions on the right.
  Object.assign(g.MEMORIA_LOCALES["en"].side.tab, {
    history: "History",
    historyTitle: "Chat history: list this knowledge base's past sessions; click one to load it into the chat panel",
  });
  Object.assign(g.MEMORIA_LOCALES["en"].agent.history, {
    currentLabel: "Current",
    open: "History",
    openTitle: "Open the History tab in the left sidebar (all sessions of this knowledge base)",
  });
  g.MEMORIA_LOCALES["en"].agent.historyList = {
    newChat: "+ New chat",
    newChatTitle: "Start a new conversation (the current one stays in the list)",
    filterPh: "Filter titles…",
    empty: "No sessions yet — one is saved after your first question",
    filtered: "No session matches “{q}”",
    turns: "{n} turns",
    current: "current",
    deleteTitle: "Delete this session (click twice to confirm)",
    deleteArm: "Confirm",
    justNow: "just now",
    minutesAgo: "{n} min ago",
    hoursAgo: "{n} h ago",
    daysAgo: "{n} d ago",
  };

  // ===== appended 2026-09-19: new "Chat" tab in the settings dialog; 2026-09-23 the tab is renamed "Agent" =====
  // Same "Object.assign at the very end of the file" trick as above, so that every
  // `en.js:<line>` anchor in the docs keeps pointing at the same declaration.
  // All other strings inside the tab reuse existing keys (`agent.settings.*`, `agent.net.*`);
  // the two collapsible sub-section titles are `settings.section.*` (see the file tail).
  Object.assign(g.MEMORIA_LOCALES["en"].settings.tab, {
    agent: "Agent",
  });

  // ===== appended 2026-09-19: 4th slot of the status bar = session cache hit rate =====
  Object.assign(g.MEMORIA_LOCALES["en"].agent.statusBar, {
    hitRate: "Cache hit {rate}",
  });

  // ===== appended 2026-09-19: cross-session references (M2 wrap-up, `session-reference`) =====
  // Same "Object.assign at the very end of the file" trick as above, so that every
  // `en.js:<line>` anchor in the docs keeps pointing at the same declaration.
  Object.assign(g.MEMORIA_LOCALES["en"].agent.mention, {
    sessionTitle: "Session reference “{id}”: click to open the History tab and highlight it",
  });
  Object.assign(g.MEMORIA_LOCALES["en"].agent.historyList, {
    quote: "Quote",
    quoteTitle: "Insert a reference to this session (does not switch sessions)",
  });

  // ===== appended 2026-09-19: title of the collapsible "thinking" block (AG08) =====
  // Same "Object.assign at the very end of the file" trick as above, so that every
  // `en.js:<line>` anchor in the docs keeps pointing at the same declaration.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    think: "Thinking",
  });

  // ===== appended 2026-09-19 (AG11): hints of the streaming "waiting area" =====
  // Same "Object.assign at the very end of the file" trick as above, so that every
  // `en.js:<line>` anchor in the docs keeps pointing at the same declaration.
  // `fence` / `math` / `frontmatter` cover an open code fence / `$$` block / leading
  // frontmatter; a plain partial line gets no spinner and needs no key.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    stream: {
      fence: "Completing code block…",
      math: "Completing formula block…",
      frontmatter: "Reading document header…",
    },
  });

  // ===== appended 2026-09-19: per-turn usage line under the last assistant bubble (`agent.usage.line`) =====
  // Same "Object.assign at the very end of the file" trick as above, so that every `en.js:<line>` anchor
  // in the docs keeps pointing at the same declaration.
  // `{hit}` / `{miss}` are the per-turn cached / uncached prompt tokens; `{total}` is their sum. When the
  // endpoint reports no cache fields the frontend writes "—" for both and `{total}` falls back to the
  // endpoint-reported `total_tokens` (never fabricating a 0).
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    usage: { line: "Usage {hit} cached + {miss} uncached = {total} tokens", rate: "cache hit {rate}" },
  });

  // ===== appended 2026-09-19: status-bar refresh interval (settings → Chat tab, `#agent-refresh`) =====
  // Same "Object.assign at the very end of the file" trick as above, so that every `en.js:<line>` anchor
  // in the docs keeps pointing at the same declaration.
  // The seven choices mirror `agent-panel.js::STATUS_REFRESH_CHOICES` (values are milliseconds).
  Object.assign(g.MEMORIA_LOCALES["en"].agent.settings, {
    refreshLabel: "Refresh interval",
    refresh5s: "5s",
    refresh15s: "15s",
    refresh30s: "30s",
    refresh1m: "1 min",
    refresh5m: "5 min",
    refresh10m: "10 min",
    refresh1h: "1 h",
  });
  // ===== appended 2026-09-20: "generating… Ns" indicator at the tail of the last assistant bubble =====
  // Same "Object.assign at the very end of the file" trick as above, so that every `en.js:<line>` anchor
  // in the docs keeps pointing at the same declaration.
  // Shown while the turn is running, one second tick; the bare `agent.status.thinking` word used to sit
  // on `#agent-status` below, but that row was retired on 2026-09-21 — this indicator is now the only place.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    generating: "Generating… {n}s",
  });
  // ===== appended 2026-09-20: floating "Add to chat" bubble on text selection =====
  // (`#-agent-sel-add`, logic in the tail block of js/agent-panel.js; styles at the end of app.css.)
  // Shown only for a non-empty selection inside the preview / source area with a file open; clicking it
  // inserts the **current file** as an `@path` token at the remembered caret. The selected text itself
  // is not sent (fragment-level quoting is still a design item — see dsh-agent-port.md §6.13 A).
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    selAddAction: "Add to chat",
    selAddTitle: "Insert the current file as an @path token into the chat input (at the last caret; the selected text itself is not sent)",
  });

  // ===== appended 2026-09-20: the *position* of a selection (overrides the two `selAdd*` keys above,
  // plus two new keys for chat-bubble selections) =====
  // Same "Object.assign at the very end of the file" trick as above, so that every `en.js:<line>` anchor
  // in the docs keeps pointing at the same declaration.
  // Behaviour change (user: "what actually lands in the chat is still just `@filename` with no position"):
  // the inserted token now carries the position — source / preview selection ⇒ `@path#L12-L30`
  // (preview maps at block granularity, see the tail block of `agent-panel.js`); a selection inside a
  // chat bubble ⇒ a session-fragment reference `@[label](dsh-session:…#seq:<n>)`. The selected text
  // itself is still not sent (the model reads it with `read_document`).
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    selAddAction: "Add to chat",
    selAddTitle: "Insert the selected position as a reference (`@path#L12-L30` line range; the selected text itself is not sent)",
    selAddActionSeq: "Quote this message",
    selAddTitleSeq: "Insert the selected part of this conversation as a session-fragment reference (`…#seq:<n>`; does not switch sessions)",
  });
  // ===== appended 2026-09-20: start/end of a range reference (columns + in-chat chips) =====
  // Same "Object.assign at the very end of the file" trick as above, so that every `en.js:<line>`
  // anchor in the docs keeps pointing at the same declaration.
  // Selection tokens may now carry **columns** (`@path#L3C2-L5C7`); user / assistant bubbles render
  // them as chips whose text shows `path start–end`, with this key spelling out "from / to" on hover
  // (when a column is omitted only the line number is shown).
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    rangeChipTitle: "Reference: {path}, from {from} to {to} (columns are 1-based character positions; click to open the file at the start line)",
    sessionChipTitleSeq: "Session fragment reference: message {seq} of {id} (click to highlight that session in History; does not switch sessions)",
  });
  // ===== appended 2026-09-20: history-row **context menu** (rename / delete) + hover hint =====
  // Same "Object.assign at the very end of the file" trick as above, so that every `en.js:<line>`
  // anchor in the docs keeps pointing at the same declaration.
  // The inline delete button is retired, so the context menu is the *only* way in; the hover hint
  // (`rightClickMore`) is therefore always shown. Delete now asks in a modal instead of "click twice".
  Object.assign(g.MEMORIA_LOCALES["en"].agent.historyList, {
    rightClickMore: "Right-click for more actions (rename / delete)",
  });
  Object.assign(g.MEMORIA_LOCALES["en"].agent.history, {
    rename: "Rename",
    renameTitle: "Rename session",
    renamePh: "New session title (up to 120 bytes)",
    renameFail: "Rename failed",
    deleteTitle: "Delete session",
    deleteBody: "Delete session “{name}”? Its record on disk is removed and cannot be restored.",
    busyLock: "Generating: stop or wait for this turn before changing this session",
  });
  // ===== 2026-09-20 appended: write-conflict protection (§9) — stale_write 3-way dialog =====
  // Policy: docs/design/agent-plugin-design.md §9 — disk version wins, the human's current action
  // has priority, and conflicts are resolved **explicitly by the human** (reload / force / later).
  Object.assign(g.MEMORIA_LOCALES["en"], {
    writeConflict: {
      title: "File changed",
      body: "{path} was modified on disk by another window or the agent; your edit is based on an older version and was not written.",
      reload: "Reload (discard my edit)",
      force: "Keep mine (backup, then overwrite)",
      later: "Later",
      reloaded: "Reloaded the version on disk",
      forced: "Overwrote with your version; the previous on-disk version was backed up (undoable)",
      forceFail: "Overwrite failed",
    },
  });
  // ===== 2026-09-20 appended: plan confirmation card (M3a ④, `js/plan-confirm.js`) =====
  // Policy: docs/design/agent-plugin-design.md §9 — look first (dry-run line diff), write after the
  // human ticks the items; any disk change since the preview rejects the whole batch; human saves are
  // deferred while writing; the batch stays undoable. The card lives **in the chat pane**
  // (`#agent-messages` item) and falls back to a modal when the pane is unavailable.
  Object.assign(g.MEMORIA_LOCALES["en"], {
    plan: {
      role: "Plan confirmation",
      title: "Confirm plan",
      summary: "{ops} operation(s) across {files} file(s)",
      apply: "Apply {n} selected",
      applying: "Writing…",
      needSelect: "Select at least one",
      discard: "Discard",
      dirty: "The current file has unsaved edits; write refused — wait for the save to finish and retry",
      doneTitle: "Applied",
      done: "Applied {n} operation(s) (txid {txid})",
      failedTitle: "Write failed",
      failed: "Write failed",
      undo: "Undo one step",
      undoTitle: "Undo the last write (cursor −1; the current revision is saved as a backup batch first)",
      undoFail: "Undo failed",
      rollback: "Whole batch rolled back (disk restored to its pre-write state)",
      rejected: "The plan failed validation; nothing was written",
      rePreview: "Preview again",
      rePreviewTitle: "Re-validate and re-simulate against what is on disk now (no write)",
      close: "Close",
      errorsTitle: "Errors",
      warningsTitle: "Warnings",
      noDiff: "(no body line changed)",
      empty: "The plan contains no executable operation",
      badJson: "Not valid JSON",
      entry: "Plan",
      entryTitle: "Write from a plan JSON: preview first, tick the items, undoable afterwards (once the agent can emit plans itself, cards appear right in the conversation)",
      pasteTitle: "Paste plan JSON",
      pasteHint: "Temporary entry until the tool surface lands: paste the plan JSON the model produced; it is only previewed (dry-run) and written after you confirm.",
      preview: "Preview",
      op: {
        upsert_kp: "Create / update knowledge point",
        attach_links: "Attach links (wrap text)",
        detach_links: "Detach links (unwrap text)",
        replace_lines: "Rewrite prose (replace lines)",
        insert_lines: "Insert prose",
        delete_lines: "Delete prose lines",
        upsert_block: "Rebuild a code / diagram / math block",
        insert_image_ref: "Insert an image reference",
        create_file: "Create a file",
        rename_file: "Rename a file (library-wide cascade)",
        delete_file: "Delete a whole file",
        move_file: "Move to another folder",
        upsert_edge: "Create an edge between knowledge points",
        delete_kp: "Delete a knowledge point",
        rename_kp: "Rename a knowledge point id (library-wide cascade)",
        rebuild_manifest: "Rebuild the file manifest",
      },
    },
  });

  // Buttons on the action row **below** each message + the write status bar (2026-09-21): copy the
  // answer's source (Markdown) and undo / redo **one step** (stack semantics; to get back to the start
  // of the conversation, undo the whole stack). Appended at the end of file
  // (not inserted into the `agent` literal) ⇒ existing `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    // Hover text for the copy icon button (human: "hover shows Copy")
    copy: "Copy",
    copyDone: "Copied",
    copyFail: "Copy failed",
    // Stack semantics (2026-09-21): both undo and redo move exactly **one step**
    undo: "Undo step",
    undoTitle: "Undo the last write (cursor −1; the current revision is saved as a backup batch first)",
    undoing: "Undoing…",
    undoDone: "Undid one step",
    undoFail: "Undo failed",
    redo: "Redo step",
    redoTitle: "Redo the next write (restored from that step's after-image)",
    redoing: "Redoing…",
    redoDone: "Redid one step",
    redoFail: "Redo failed",
    // Stack position and trace (bar shows "stack p/t"; expanded lists each step)
    stackPos: "stack {p}/{t}",
    stackStep: "step {i} · {n} file(s)",
    stackHere: "here",
    // Write status bar on the top subhead row (`.-agent-subhead`): two states (nothing is rendered when
    // there are no changes; a failure reads "Write failed"). The old "Undone" flash state was removed on
    // 2026-09-21 because it took the redo entry away with it.
    writeIdle: "No changes",
    writeSummary: "{n} file(s) changed",
    writeLines: "{n} line(s)",
    writeFailed: "Write failed",
  });
  // ===== appended 2026-09-21: honest note when the turn produced no final answer (`agent.stop.*`) =====
  // Trigger: when the backend's `loop/end.stop_reason` is not a normal finish, the turn has **no final
  // answer at all** — previously the frontend ignored `stop_reason`, so the bubble stayed empty and it
  // looked like the agent "got stuck thinking" (third issue reported 2026-09-21; evidence = AAA_Vocab
  // session `session-20260921T111525Z-ab1ac72c`, two consecutive `max-iterations` with an empty
  // `assistant/message.content`).
  // Shape: one sentence saying **what happened** + one saying **what the user can do now**.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    stop: {
      maxIterations: "(Tool calls hit this turn's cap ({n} rounds) with no final answer — reply \"continue\" and I'll carry on.)",
      maxTokens: "(This answer was cut off by the length limit — reply \"continue\" and I'll go on.)",
      filtered: "(The model stopped this turn due to content policy; try rephrasing.)",
      emptyAnswer: "(This turn produced no answer text — reply \"continue\" and I'll give it another go.)",
    },
  });
  // ===== appended 2026-09-22: one turn's "process content" (`agent.process.*` / `agent.tool.*`) =====
  // Mirrors upstream dsh's Turn Process Folding: the thinking row is **always collapsed by default**
  // (its summary follows the last line while streaming, the first line once finalized); tool rows
  // **appear as they run** (one line = state dot + `tool name · argument summary`; `running`→"Running…",
  // `error`→"Failed (code)", `ok` adds nothing); on `compact` a finished turn folds its process into one
  // container with a count summary at the top of the bubble. The old `agent.tools.*` strip was removed.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    process: {
      tools: "{n} tool call(s)",
      messages: "{n} process message(s)",
      failed: "{n} failed",
      thought: "Thought for a while",
      toggleTitle: "Expand / collapse this turn's process",
    },
    tool: {
      running: "Running…",
      failed: "Failed",
      output: "Output",
      inspectTitle: "Expand this tool call's output",
    },
  });
  // ===== appended 2026-09-22: the "Conversation display" setting (`#agent-transcript`) =====
  // The two options map 1:1 to `agent-panel.js::TRANSCRIPT_CHOICES` (value = `config/agent.json: transcript_mode`).
  Object.assign(g.MEMORIA_LOCALES["en"].agent.settings, {
    transcriptLabel: "Conversation display",
    transcriptNormal: "Normal",
    transcriptCompact: "Compact",
  });
  // ===== appended 2026-09-22: permission presets (upstream `dsh-permission-presets`) + per-call approval =====
  // The machine keys are stable English (`manual-approval` / `auto-approval` / `all-access`, plus the
  // derived read-only `custom`) and go into session events (replayable); only the labels live here.
  // Keys map 1:1 to `agent-panel.js::PERMISSION_KEYS` / `permText()`.
  Object.assign(g.MEMORIA_LOCALES["en"].agent.settings, {
    permissionLabel: "Approval for new sessions",
  });
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    permission: {
      sessionTitle: "Approval tier for this session (whether writes ask you first)",
      needSession: "No session yet — ask something first, then switch the tier",
      failed: "Could not change the approval tier",
      switched: "This session's approval tier is now “{name}”",
      defaultSaved: "New sessions will use the approval tier “{name}”",
      manual: { name: "Manual approval", desc: "Every write waits for your confirmation before it lands." },
      auto: { name: "Auto approval", desc: "Routine writes go through; destructive edits still ask once." },
      all: { name: "All access", desc: "No tool call ever asks (writes are still backed up and undoable)." },
      custom: { name: "Custom", desc: "The approval knob matches no presets (cannot be picked)." },
    },
    approve: {
      title: "Wants to write: {tool}",
      ops: "{n} change(s) in this batch",
      noIntent: "(the model gave no summary for this batch)",
      allow: "Allow once",
      deny: "Reject",
      sending: "Submitting…",
      done: "Handled",
      allowed: "Allowed once",
      denied: "Rejected",
      failed: "Could not submit the decision",
    },
  });

  // Slash commands (2026-09-22; minimal port of upstream `interaction/commands`, see
  // `services/agent/commands.py`). Command **names and descriptions are not in this table** — their
  // source of truth is the backend (`agent_command_list`), so only the "no match" line lives here;
  // the hint text therefore shows up in the backend language for now (registered deviation, §6.23).
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    command: {
      none: "No matching command (Enter still sends it to the model as an ordinary question)",
    },
  });

  // ===== appended 2026-09-22: the three words for the reworked thinking row =====
  // The summary line sits **outside** the bubble and the bubble can grow taller
  // (`agent.thinkMore` / `agent.thinkLess`, capped at 20rem); `agent.thinkLive` fills the bubble first.
  // `agent.think` itself is a **string**, so these are flat keys rather than a `think.*` sub-object.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    thinkMore: "Expand",
    thinkLess: "Collapse",
    thinkLive: "Thinking…",
  });
  // ===== appended 2026-09-22: plugin panel (2026-09-23 it moved into the "Agent" tab's "Plugins" sub-section) =====
  // The panel is `plugins-settings.js`; it only calls the backend gateway
  // `agent_plugins` / `agent_plugin_set` (see `plugins.py`'s trailing "contract wiring" note).
  // The copy says three things on purpose: the switch is **per-KB**, turning it off makes those
  // action classes unavailable in this KB, and the declaration list itself is read-only.
  // The tab key `settings.tab.plugins` is retired with the merge; the two lines below are an
  // equal-length placeholder so that every `en.js:<line>` anchor below keeps its number.
  //
  Object.assign(g.MEMORIA_LOCALES["en"].settings, {
    plugins: {
      hint: "These are this knowledge base's plugins (declarations ship with the build and are read-only). The switches are stored in `<kb>/.memoria/agent/capabilities.json` and travel with the KB; once off, those capabilities are unavailable here — the agent's write proposals of that kind are refused (code capability_disabled).",
      loading: "Loading…",
      empty: "No plugin declarations are available for this knowledge base (the capability gate is inert).",
      failed: "Failed to load",
      noKb: "Open a knowledge base first",
      toolsLabel: "Actions",
      readLabel: "Read",
      writeLabel: "Write",
      approvalLabel: "Approval",
      enforced: "Capability gate",
      enforcedOn: "active (action classes limited by this KB's enablement)",
      enforcedOff: "inactive (no declarations were loaded)",
      registry: "KB registry",
      warnTitle: "Load warnings",
      errTitle: "Load errors",
      saving: "Saving…",
      savedOn: "Enabled",
      savedOff: "Disabled",
      saved: "Saved",
      configLabel: "Per-KB parameters",
      configHint: "Applies to this knowledge base only, and can only be stricter than the machine-wide default (allow = intersection, deny = union). Empty = inherit the default.",
      param: {
        allow: "Allowed domains",
        deny: "Blocked domains",
      },
      source: {
        builtin: "Built-in",
        user: "User import",
        kb: "In-KB declaration",
      },
    },
  });

  // User questions (`ask_user_question` cards; 2026-09-23, upstream `interaction/tool-ask-user`).
  // Appended at the tail -> existing keys and line numbers do not shift.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    question: {
      role: "Waiting for you",
      title: "The model asks {n} question(s) before continuing",
      single: "single",
      multi: "multiple",
      custom: "Other (type your own)",
      submit: "Submit",
      sending: "Submitting…",
      failed: "Failed to submit the answer",
      needAnswer: "Answer every question: pick an option or type your own",
      answered: "Answered",
      done: "Question closed",
    },
  });

  // 2026-09-23: titles of the two collapsible sub-sections inside the "Agent" tab
  // (assembled by `ensureAgentSections()` at the tail of `graph-settings.js`).
  // Appended at the tail -> existing keys and line numbers do not shift.
  Object.assign(g.MEMORIA_LOCALES["en"].settings, {
    section: {
      chat: "Chat",
      caps: "Plugins",
    },
  });

  // 2026-09-23: the font fields under Settings -> "View" -> "Text" (one slot per language + a top-bar slot).
  // Both are **dropdowns** (the empty first entry = follow the default); appended at the tail ->
  // existing keys and line numbers do not shift.
  Object.assign(g.MEMORIA_LOCALES["en"].settings.display, {
    fontLangNote: "One font per language: body text (the Markdown preview and the agent transcript) is picked by glyph — Chinese from the Chinese slot, Latin from the English slot. \"Default font\" follows the built-in font.",
    fontSlotDefault: "Default font",
    fontBrandLabel: "Top bar MEMORIA",
    fontBrandDefault: "Follow the body font",
    fontBrandNote: "Changes only the top-bar wordmark; \"Follow the body font\" keeps it in step with the body option above.",
  });

  // 2026-09-23: strings for **image attachments** in the chat dock (OS drag & drop / clipboard paste ->
  // sent to the model as image input). Wired by the "image attachments" block at the tail of
  // `agent-panel.js`. Appended at the tail -> existing keys and line numbers do not shift.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    attach: {
      failed: "Failed to upload the image",
      badType: "Only JPEG / PNG / GIF / WebP images are supported: {name}",
      tooLarge: "Each image must be at most {max} MiB: {name}",
      tooMany: "At most {max} images per message",
      remove: "Remove this image",
      dropHint: "Drop or paste an image to attach it to this message",
      uploading: "Uploading…",
    },
  });

  // 2026-09-23: the "Performance" sub-section under Settings -> "View" (the **background preload**
  // toggle). Assembled by `preloadSection()` at the tail of `display-settings.js`; the behaviour lives in
  // the "preview DOM cache + background pre-render" block at the tail of `app.js`.
  // Appended at the tail -> existing keys and line numbers do not shift.
  Object.assign(g.MEMORIA_LOCALES["en"].settings.display, {
    perfGroup: "Performance",
    preloadLabel: "Background preload",
    preloadNote: "Once the current document is rendered, idle time is used to pre-render the preview of the other open tabs (one tab per idle callback, skipping documents over 1200 lines, up to 4 per session), so tab switching feels instant. The cost is higher memory and CPU: every cached tab keeps a whole preview DOM alive (a few MB per tab for long documents — an estimate; up to 8 tabs are cached), i.e. smoother switching paid for in hardware. Recommended for large knowledge bases; the gain is small on small ones.",
    preloadFootprint: " {n} tab(s) cached right now, estimated at about {mb} MB.",
  });

  // 2026-09-23: the pending-question card is dismissed once answered; the Q&A record moves to the tool row.
  Object.assign(g.MEMORIA_LOCALES["en"].agent.question, {
    recordAsk: "Q: ",
    recordAnswer: "A: ",
    recordNth: "Question {n}",
  });

  // 2026-09-24: web **domain rules** settings (`js/net-settings.js`; the gate lives in
  // `services/agent/web.py::WebClient._assert_domain()`, checked on every hop -> `WEB_BLOCKED_DOMAIN`).
  // Appended at the tail -> existing keys and line numbers do not shift.
  Object.assign(g.MEMORIA_LOCALES["en"].settings, {
    net: {
      title: "Fetch domain rules",
      allowLabel: "Allowed domains (empty = any)",
      allowPh: "e.g. example.com, docs.python.org",
      denyLabel: "Blocked domains (take precedence)",
      denyPh: "e.g. ads.example.com",
      hint:
        "Comma separated. Writing example.com also covers all of its subdomains; *.example.com, " +
        "https://example.com/x and example.com:8443 are all normalised to the bare domain, and entries that " +
        "cannot be parsed are ignored (the count shows up below). The rule is re-checked on every redirect hop; " +
        "a blocked fetch returns WEB_BLOCKED_DOMAIN.",
      empty: "No domain restriction right now (loopback / private / link-local addresses are still refused).",
      parsedAllow: "Allowed: {list}",
      parsedDeny: "Blocked: {list}",
      merged: "This KB, merged -> allowed: {allow} / blocked: {deny}",
      capabilityOff: "⚠ This KB has the “web fetch” capability turned off (enable it under Plugins)",
      scopeNote: "The lines above are the machine-wide default (shared by every knowledge base). For a stricter rule in one KB, set the web-fetch “Per-KB parameters” above — a KB can only tighten, never loosen.",
      any: "any",
      none: "none",
      ignored: "{n} unparsable entry(ies) ignored",
      saved: "Domain rules saved",
      failed: "Could not save the domain rules",
    },
  });
  Object.assign(g.MEMORIA_LOCALES["en"].settings.display, {
    perfPolicyLabel: "Smart replacement for the preview pool (weights & formula)",
    perfField: {
      previewCacheMax: "Pool size (max cached tabs)",
      previewCacheMaxLines: "Cache line limit (no caching above this)",
      preloadMaxLines: "Preload line limit (no prerendering above this)",
      preloadMaxTabs: "Preload quota (per session)",
      perfTimeWeight: "Load-time weight",
      perfFreqWeight: "Open-count weight",
      perfRecencyWeight: "Freshness weight",
      perfSizeWeight: "Footprint-penalty weight",
      perfAgingWeight: "Aging weight",
      perfHalfLifeH: "Freshness half-life (hours)",
      perfAdmission: "Background preload must pass the admission gate",
      navPredictor: "What to prerender next (predictor)",
      navHalfLifeDays: "Navigation-habit half-life (days)",
    },
    perfAdmissionNote:
      "On: a newly prerendered tab only replaces the lowest-scoring entry when it scores higher — that is the gate " +
      "that stops a folder scan from flushing every hot tab. Off: the pool is filled first-come-first-served. " +
      "The tab you are looking at always enters the pool regardless.",
    perfFormulaTitle: "Ranking score (higher = keep; the lowest score is replaced first)",
    perfFormula: "S = {wt}×load + {wf}×opens + {wr}×freshness − {ws}×footprint − {wa}×aging",
    perfFormulaTerms:
      "where load = ln(1 + ms/{ref}) / ln2 (0–1); opens = lg(1 + count) (log-damped so a past hotspot cannot live forever); " +
      "freshness = 2^(−idle hours/{tau}); footprint = estimated bytes / {mb} MiB (0–1); " +
      "aging = evictions inside the pool since that tab was last used (capped at {cap}). " +
      "A newly inserted entry re-initialises to opens 0 / idle 0 / aging 0 / load = the latest measurement. " +
      "Model sources: GDSF aging + TinyLFU admission + hyperbolic footprint weighting (see the module header).",
    perfReset: "Restore defaults",
    perfLiveTitle: "Live readings (only meaningful while the toggle above is on)",
    perfLiveNone: "No readings available (app.js not loaded, or version mismatch).",
    perfLiveLast: "Last tab switch: script {js} ms · frame {paint} ms ({how})",
    perfLiveHit: "served from the cache",
    perfLiveMiss: "cold render (no hit)",
    perfLiveLimits:
      "Effective thresholds: pool {pool} · cache line limit {cacheLines} · preload line limit {preloadLines} · preload quota {done}/{tabs} · evictions so far {evicts}",
    perfLiveEmpty: "The pool is empty (switch away from a tab and an entry appears).",
    perfLiveRow: "{path} — score {score} (opens {hits} · idle {idle} h · load term {load})",
    perfRefresh: "Refresh readings",
    perfNavMode: {
      off: "Off (tab order only)",
      markov: "Markov chain (follows your navigation habits)",
    },
    perfNavNote:
      "On: learn a file-level transition graph from **the jumps you make yourself** (nodes carry their knowledge points), then use a " +
      "**random walk with restart** to guess which files you are most likely to open within the next few hops, and multiply by how long " +
      "each one takes to render — slow files deserve the head start, fast ones are not worth the CPU. Automatic reopens after a refresh " +
      "or a write, and prerendering itself, are never recorded (otherwise the model would learn its own tail). Below 50 samples it falls " +
      "back to \"neighbouring chapters first\". The model lives in the knowledge base at `.memoria/cache/nav/` (regenerable cache) and can be cleared at any time.",
    perfLiveNav: "Navigation model: {nodes} nodes / {edges} edges / {samples} samples (prediction starts at {min}) · prerender hit rate {rate}% ({hits} hit / {misses} missed)",
    perfLiveStale: "Stale speculative prerenders dropped: {n} (reconciled against the new candidate set after each file switch; anything you actually opened is kept)",
    perfLivePool: "Pool footprint (measured node count): {entries} entries / {nodes} nodes / {chars} chars ⇒ estimated {est} (at 120 B/node) · live-DOM band {live} · serialized HTML ≈ {html}; plus {ast} resident AST blocks",
    perfLiveParts: "Tab-switch breakdown (the cached-hit one, incremental ms): {list}",
    perfLivePhases: "Tab-switch phases (**whole pipeline**, incremental ms): {list}",
    perfLiveAsync: "Tab-switch async marks (ms since the click): {list}",
    perfLiveNav: "Nav predictor: {nodes} nodes / {edges} edges / {samples} samples (min {min}) · hit rate {rate}% ({hits} hit / {misses} miss)",
    perfNavReset: "Clear navigation model",
    perfNavResetDone: "Navigation model cleared",
  });

  // ===== 2026-10-06 appended: "run" button on message code blocks (phase 2, Appendix Z.4.2 / Z.11) =====
  // Clicking a ```powershell / ```pwsh / ```cmd fence in an agent message runs it **after approval**.
  // Appended at file end ⇒ all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    exec: {
      run: "Run",
      running: "Running…",
      description: "Run code block from message",
      failed: "Run failed",
      approveCommand: "Command to run",
      approveWorkdir: "cwd: {path}",
      approveTimeout: "timeout {s}s",
    },
  });

  // ===== 2026-10-11 appended: R3a review modal (`js/review-modal.js`) =====
  // Toolbar "Review" opens a modal; grading goes through the UI RPC only (no per-call approval).
  // Appended at file end (new `review.*` namespace) ⇒ all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"], {
    review: {
      button: "Review",
      buttonTitle: "Review (due today)",
      title: "Review",
      dueCount: "{n} due today",
      progress: "Due {total} / Done {done}",
      flipHint: "Space / Enter to flip",
      grade: {
        again: "Again",
        hard: "Hard",
        good: "Good",
        easy: "Easy",
      },
      empty: "Nothing due today 🎉",
      doneAll: "Review complete ✓",
      donePartial: "Reviewed {done}, {left} left (unreviewed stay due tomorrow)",
      unreviewedTitle: "Unreviewed ({n}):",
      unavailable: "Review not available in this app version",
      loadFailed: "Failed to load review data: {msg}",
      gradeFailed: "Grade failed: {card}",
      retry: "Grade not confirmed, retrying at queue end: {card}",
      blankAria: "blank",
      answerHint: "Answer, then submit",
      submit: "Submit",
      inputPlaceholder: "Type your answer",
      verdictCorrect: "Correct",
      verdictWrong: "Wrong",
      verdictUnjudged: "Awaiting review",
      revealAnswer: "Answer",
      explainLabel: "Explanation",
      submitFailed: "Submit failed: {msg}",
    },
  });

  // ===== 2026-10-11 appended: R4.3 tail "reveal on demand" (`js/review-modal.js` `revealForFlip`) =====
  // If fetching the full card face fails when flipping a cloze card, say so honestly (never fake an answer).
  // Appended via end-of-file `Object.assign` (extends `review.*`) ⇒ all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].review, {
    revealFailed: "Reveal failed: {card}",
  });

  // ===== 2026-10-12 appended: R4 P1 attempt log (`js/review-modal.js`; `review_submit_one` writes `attempts.jsonl`) =====
  // Submitting `short`/`produce` (`judge:agent`) records one attempt (`unjudged`); if writing fails, say so honestly.
  // Appended via end-of-file `Object.assign` (extends `review.*`) ⇒ all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].review, {
    recordedPending: "Recorded — awaiting agent grading",
    recordFailed: "Failed to record attempt: {msg}",
  });

  // ===== 2026-10-12 appended: R4 P2 feedback write-back (`js/review-modal.js` `feedbackHtml`; feedback is
  // written back by the agent tool `review_feedback_add` into `attempts.jsonl` and returned with the card face
  // via `review_due_start`) =====
  // Shows the latest feedback under the card face; cards without feedback render nothing.
  // Appended via end-of-file `Object.assign` ⇒ all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].review, {
    feedbackLabel: "Previous feedback",
    feedbackScore: "Score {score}",
  });

  // ===== 2026-10-12 appended: R4-3 v1 floating card (`js/review-summon.js`) =====
  // Appended via end-of-file `Object.assign` ⇒ all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].review, {
    summonTitle: "Review",
    summonAria: "Review card",
    summonIgnore: "Dismiss",
    summonFlip: "Flip",
    next: "Next",
    openSource: "Open source",
  });

  // ===== 2026-10-19 appended: file-tree "Delete folder" (`js/file-tree.js` `deleteTreeDir`, RPC `dir_delete`) =====
  // Same family as `tree.delete` (delete file); the confirm body must warn that the folder and all its files go, irreversibly.
  // Appended via end-of-file `Object.assign` (extends `tree.*`) => all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].tree, {
    deleteDir: "Delete Folder",
    deleteDirTitle: "Delete Folder",
    deleteDirBody: "Delete folder \u201c{name}\u201d?\n\nThis deletes the folder and every file inside it, and cannot be undone.",
    deleteDirFail: "Failed to delete folder",
    deletedDir: "Folder deleted",
  });
  // ===== 2026-10-25 appended: **character-budget usage + compaction observability** (0.4.7-task-91) =====
  // Same source of truth as the backend (`history.session_context_usage()`): numerator and denominator are
  // both CHARACTERS (`history_chars(build_history())` over `MAX_HISTORY_CHARS`); the threshold is x0.8.
  // Kept deliberately separate from the token line (`agent.statusBar.line` / `span`): the copy always says
  // "character budget" and never "context 62%", which would read as token usage.
  // End-of-file Object.assign => all earlier `en.js:<line>` anchors stay put.
  Object.assign(g.MEMORIA_LOCALES["en"].agent.statusBar, {
    compactShort: "Compact budget {percent}%",
    compactBudget: "Compact budget {percent}% ({chars} / {max} chars)",
    compactThreshold: "Threshold {percent}% of the character budget (older turns get compacted at that point)",
    compactOverdue: "Compact budget {percent}% · compaction overdue",
    compactOverdueHint: "Usage is past the compaction threshold. Normally older turns are compacted before the next question; staying here means that summarization call failed or was cancelled (fail-open: asking still works).",
    compactTimes: "Compacted {n} time(s)",
    compactTimesHint: "Compactions that happened in this session (usage dropping right after one is a real event, not a display bug)",
    compactRingTitle: "Character budget: {chars} / {max} chars ({percent}%)",
    compactRingUnknown: "Context usage unknown (old session or not loaded yet)",
  });
  Object.assign(g.MEMORIA_LOCALES["en"].agent.role, { system: "System" });
  Object.assign(g.MEMORIA_LOCALES["en"].agent.status, {
    compactSystem: "Compacted {covered} older messages (summary: {chars} chars) · later turns continue from the summary",
  });
  // task-161: link panel v2 (draggable/collapsible, single document area)
  Object.assign(g.MEMORIA_LOCALES["en"].cfg, {
    linkPanel: {
      ariaLabel: "Link target: {title}",
      preview: "Preview",
      source: "Source",
      modeLabel: "Display mode",
      prev: "Previous target",
      next: "Next target",
      openAll: "Open all ({n})",
      collapse: "Collapse",
      expand: "Expand",
      close: "Close",
      locate: "↩ Go to link",
      locateTitle: "Close the panel and jump to this link's position in the document (closing alone never scrolls)",
      pull: "Pull to editor",
      loading: "Loading…",
      noRegion: "(No region text)",
      unresolvedFile: "(Unresolved file)",
      truncated: "Truncated: showing first {shown} of {total} lines",
      unknownName: "Unnamed target",
      pin: "Pin",
      linkCount: "{n} links",
      typeKp: "Knowledge point",
      typeReference: "File reference",
      typeRangeMissing: "Range missing",
      typeUnresolved: "Unresolved",
      listAria: "Link candidates",
      noDesc: "No description",
      wholeFile: "Whole file",
      meta: "{file} · {range}",
      unpin: "Unpin",
      dragHint: "Drag title bar to move; double-click to reset; arrow keys to nudge",
    },
  });
  // task-169: explicit composer height handle (native resize removed)
  Object.assign(g.MEMORIA_LOCALES["en"].agent.input, {
    resizeHint: "Drag to resize the input height (height only, width is responsive; ArrowUp/Down to nudge)",
  });
  // task-180: version update tab (check / download / manual replacement guide).
  // Wording rule: never "tamper-proof / secure / signed"; only
  // "package structure and integrity verified (no digital signature)".
  Object.assign(g.MEMORIA_LOCALES["en"].settings.tab, { update: "Updates" });
  Object.assign(g.MEMORIA_LOCALES["en"], {
    update: {
      loading: "Loading…",
      loadError: "Failed to load the update panel",
      apiUnavailable: "Update API unavailable ({fn})",
      title: "Version update",
      current: "Current version",
      latest: "Latest version",
      published: "Published",
      notes: "Release notes",
      assets: "Installers",
      available: "A new version is available: {latest}",
      upToDate: "You are on the latest version.",
      notChecked: "No update check has run yet.",
      check: "Check for updates",
      checking: "Checking…",
      checkFailed: "Check failed, please try again later",
      offlineTitle: "Network access is disabled",
      offlineNote: "No update check or download request is sent while network access is off. Enable it in the Chat tab first.",
      autoCheck: "Silently check after startup (at most once per 24 hours)",
      autoCheckNote: "The check is delayed and never blocks window startup; it does nothing while network access is off.",
      privacyNote: "Checks and downloads send only standard HTTP GET requests (User-Agent); no local data is sent.",
      assetLite: "lite (recommended, no models)",
      assetFull: "full (with models, about 1.2 GB)",
      recommended: "Recommended",
      fullChoice: "choose explicitly",
      fullWarn: "The full package is about 1.2 GB; lite is recommended by default. Confirm free disk space before downloading.",
      download: "Download installer",
      startFailed: "Could not start the download",
      downloading: "Downloading…",
      cancel: "Cancel download",
      cancelled: "Download cancelled; the partial file was deleted.",
      downloadFailed: "Download failed",
      unknownReason: "Unknown reason",
      downloadRetry: "You can download again; partial/corrupt files have been removed.",
      downloaded: "Download complete",
      savedTo: "Saved to",
      integrity: "Verification",
      verifiedManifest: "Package structure and integrity verified (no digital signature)",
      verifiedZipOnly: "Only the zip structure and size were checked; the package has no integrity manifest, so file integrity was not verified.",
      unverifiedWarn: "File integrity was not verified (no manifest provided by the release).",
      verifyNote: "After download, the package structure and integrity are checked (no digital signature).",
      openFolder: "Open containing folder",
      autoUpdate: "Update and restart automatically",
      autoConfirm: "Apply {to} now?\n\nMemoria will close, replace only the application folder, keep your knowledge bases and configuration, and restart.\n\nBackup: {backup}\n\nOnly the downloaded package digest/structure was verified (no digital signature).",
      autoStarting: "Closing Memoria and applying the update…",
      autoUnsupported: "Automatic update is unavailable here; use the manual steps below.",
      autoSuccess: "Updated to {version}",
      autoFailed: "Automatic update failed",
      autoRolledBack: "The previous version was restored.",
      autoBackupKept: "Backup kept at {backup}",
      autoResultTitle: "Last automatic update",
      manualTitle: "Manual update steps (fallback / rollback path)",
      step1: "Close the Memoria process (replacement fails while the exe is in use).",
      step2: "Replace only the application folder; do not touch the knowledge-base folder (your notes and agent sessions live there).",
      step3: "Configuration lives in {configDir}; replacing the application folder does not affect it.",
      stepLite: "You downloaded the lite package: do not delete the old hf/ folder (lite has no models; deleting it breaks offline use).",
      noAuto: "Automatic replacement only runs after you confirm the button above; the manual steps remain as fallback.",
      badgeTitle: "Update available (Settings → Updates)",
    },
  });
  // ═════ appended 2026-10-27 task-186: startup overlay (starfield) + ethereal sound copy ═════
  // Same "Object.assign at the very end of the file" convention ⇒ every `en.js:<line>` anchor stays put.
  Object.assign(g.MEMORIA_LOCALES["en"], {
    splash: {
      loading: "Waking the starfield…",
      subtle: "Fades out as soon as Memoria is ready",
      a11y: "Memoria is starting",
      settings: {
        title: "Startup animation",
        sound: "Ethereal sound",
        volume: "Volume",
        note: "Muted by default. When enabled, a synthesized ~2.4s chord plays on the next cold start (no audio file, zero network requests); with reduced motion only the static overlay is shown.",
      },
    },
  });
  // ═════ appended 2026-10-27 task-186 v2: usage-trace starfield copy ═════
  Object.assign(g.MEMORIA_LOCALES["en"].splash, {
    traces: "{n} stars lit · notes you've visited",
    tracesEmpty: "Your star map lights up as you use it",
  });
  // ═════ appended 2026-11-10: turn rail + pending queue (ported from DSH TurnNavigator / QueueDock) ═════
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    turnRail: {
      label: "Conversation turn navigation",
      jump: "Jump to turn {turn}",
      prompt: "You",
      response: "Assistant",
    },
    queue: {
      count: "{n} pending",
      one: "1 pending",
      sending: "Sending…",
      edit: "Edit",
      retry: "Retry send",
      save: "Save",
      cancelEdit: "Cancel",
      remove: "Remove",
      steer: "Interrupt the current answer and send this",
      queued: "Added to the pending queue ({n})",
      attachments: "{n} attachments",
      attachWait: "Attachments cannot be queued while an answer is running; wait for it to finish",
      editPlaceholder: "Edit pending message",
      editEmpty: "Message cannot be empty",
      collapsed: "Collapse pending queue",
      expanded: "Expand pending queue",
    },
  });
  // ═════ appended 2026-11-10: DSH ContextMeter-style structured context panel ═════
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    stats: {
      title: "Context and usage",
      context: "Context",
      thresholdLabel: "Compact threshold",
      compactedLabel: "Compacted",
      turnLabel: "This turn",
      cacheLabel: "Cache",
      sessionLabel: "This session",
      used: "{percent}% of context used",
      chars: "{chars} / {max} chars",
      threshold: "Compact threshold {percent}%",
      compacted: "Compacted {n} times",
      turnUsage: "This turn ↑{prompt} ↓{completion}",
      session: "This session {turns} turns · ↑{prompt} ↓{completion}",
      cache: "Cache hit {hit} / miss {miss} ({rate})",
      noUsage: "No usage reported for this turn yet",
      segmentSystem: "System prompt",
      segmentTools: "Tool schemas",
      segmentMessages: "Message history",
      segmentTotal: "Total",
      estimate: "tokens estimated as chars / 4",
      close: "Close",
    },
  });
  // ═════ appended 2026-12-16, 0.4.19 PATCH: startup "model endpoint not configured" prompt (agent.modelSetup.*)
  // Reuses the existing `agent.` namespace (no new prefix); appended at EOF so earlier line anchors do not drift.
  Object.assign(g.MEMORIA_LOCALES["en"].agent, {
    modelSetup: {
      title: "Set up model endpoint",
      desc: "No model endpoint is configured yet. Fill it in to start chatting, or configure it later in Settings → Agent.",
      baseUrl: "Model endpoint (base_url)",
      baseUrlPh: "e.g. https://api.deepseek.com or http://127.0.0.1:11434/v1",
      baseUrlHint: "Required. For a local model, use its local address. Takes effect as soon as you save.",
      apiKey: "API Key",
      apiKeyPh: "Leave empty for local models",
      apiKeyHint: "Optional. Sent once when you click Save; it will never be shown in the UI or logs afterwards.",
      later: "Later",
      settings: "Open settings",
      save: "Save",
      saving: "Saving…",
      close: "Close",
      saveFailed: "Could not save. Check the endpoint address and try again.",
    },
  });
})(typeof window !== "undefined" ? window : globalThis);
