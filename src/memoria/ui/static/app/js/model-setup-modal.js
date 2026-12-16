/**
 * 0.4.19 PATCH：冷启动「模型端点未配置」提醒小窗（原生 `<dialog>` + showModal）。
 *
 * 人的口径（2026-12-16）：
 *   · 启动时检测模型设置：`base_url` 为空才弹小窗让人填；
 *   · `base_url` 存在但无 key（本地模型）**不弹**；
 *   · 「稍后」本次进程不再弹（sessionStorage 标记；保存成功 / 去设置 / Esc 同样不再骚扰）；
 *   · 不阻塞 KB / 编辑器：首屏 ready（`html.-booting` 撤掉 = 首个文档已打开/8s 兜底）之后才检测；
 *     本模块由 app.js 在 ready 后**动态注入**，不占首屏关键路径；
 *   · 不取明文 key：`agent_get_config` 只回 `base_url` / `has_key` / `key_masked`（后端原本就只出掩码）；
 *     这里只把白名单字段存进状态，**从不**把 key 放进 state / DOM 文本 / 日志 / 审计；
 *   · zh/en：文案键 `agent.modelSetup.*`（沿用既有 `agent.` 前缀，不新增区域前缀）。
 *
 * 平台口径（Modern Web Guidance，人已查询）：
 *   · 原生 `<dialog>` + `showModal()`（不写 `role="dialog"` / `aria-modal` / 手写焦点陷阱）；
 *   · `aria-labelledby` 指向标题、`aria-describedby` 指向说明；`autofocus` 落在 base_url；
 *   · `Esc` 由浏览器默认关闭（`cancel`/`close` 事件），保存中则拦一下避免关到一半；
 *   · CSS：`dialog:modal` 与 `::backdrop` 都 `overscroll-behavior: contain`；
 *   · 表单：`<label for>` + `required` + `:user-invalid` 原生校验（不写 `novalidate`）。
 *
 * 隐私红线（测试会钉）：
 *   · 明文 key 只在用户点「保存」的那一次 `agent_save_config` 调用的参数里出现；
 *   · 提交后立刻清空输入框；失败文案里把 key 字样替换成 `•••`（`redact()`）；
 *   · 状态快照 `getState()` / `window.__memoriaModelSetupState` 只含 `base_url/has_key/model`，永不含 key。
 *
 * 可测性：配置判定 / 保存 patch / 脱敏 / 重试编排都是纯函数（`_internals` 暴露；app.js 不引用它们）。
 */
(function (global) {
  "use strict";

  var SESSION_KEY = "memoria.modelSetup.skipped";
  var CFG_READ_RETRY_DELAY_MS = 700;
  var API_WAIT_TIMEOUT_MS = 6000;
  var API_WAIT_STEP_MS = 120;

  var state = {
    initialized: false,
    dialog: null,
    form: null,
    baseInput: null,
    keyInput: null,
    errorEl: null,
    saveBtn: null,
    saveTextEl: null,
    busy: false,
    prompted: false,
    skipped: false,
    opened: false,
    openedReason: "",
    openedAt: 0,
    closedAt: 0,
    outcome: "",
    configReads: 0,
    retries: 0,
    lastError: "",
    config: null, // 白名单副本：{ base_url, has_key, model } —— 永不含 api_key
    renderError: "",
  };

  // ── 小工具 ────────────────────────────────────────────────────────────────

  function T(key, params) {
    try {
      var i18n = global.MemoriaI18n;
      if (i18n && typeof i18n.t === "function") {
        var v = i18n.t(key, params);
        if (v !== null && v !== undefined && v !== key) return String(v);
      }
    } catch (_e) { /* 缺 i18n 时退回键名，不抛错 */ }
    return key;
  }

  function escHtml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function sleep(ms) {
    return new Promise(function (resolve) { global.setTimeout(resolve, ms); });
  }

  function sessionGet() {
    try { return global.sessionStorage ? global.sessionStorage.getItem(SESSION_KEY) : null; } catch (_e) { return null; }
  }

  function sessionSet(value) {
    try {
      if (!global.sessionStorage) return false;
      if (value === null) global.sessionStorage.removeItem(SESSION_KEY);
      else global.sessionStorage.setItem(SESSION_KEY, value);
      return true;
    } catch (_e) { return false; }
  }

  // ── 纯逻辑（_internals 暴露，node 单测直接跑；不依赖 DOM）─────────────────

  /** 归一化 `agent_get_config` 结果：只留白名单字段，绝不把 api_key 带进状态。 */
  function classifyConfigResult(res) {
    if (!res || typeof res !== "object" || res.status !== "ok") {
      return { ok: false, emptyBaseUrl: false, reason: "bad-status", config: null };
    }
    var base = res.base_url == null ? "" : String(res.base_url);
    var cfg = {
      base_url: base.trim(),
      has_key: !!res.has_key,
      model: typeof res.model === "string" ? res.model : "",
    };
    return { ok: true, emptyBaseUrl: cfg.base_url === "", reason: "", config: cfg };
  }

  /** 是否该提示：**仅当 base_url 为空**。base_url 存在但 has_key=false（本地模型）⇒ 不弹。 */
  function shouldPrompt(config) {
    return !String((config && config.base_url) || "").trim();
  }

  /** 保存 patch：base_url 必带；api_key 仅非空时提交（空 = 不修改；本地模型不需 key）。 */
  function buildSavePatch(baseUrl, apiKey) {
    var patch = { base_url: String(baseUrl == null ? "" : baseUrl).trim() };
    var key = String(apiKey == null ? "" : apiKey).trim();
    if (key) patch.api_key = key;
    return patch;
  }

  /** 失败文案脱敏：任何地方都不回显用户刚输入的 key；空 secret 原样返回。 */
  function redact(text, secret) {
    var s = String(text == null ? "" : text);
    var k = String(secret == null ? "" : secret).trim();
    if (!k) return s;
    return s.split(k).join("•••");
  }

  function isSkipped(storage) {
    try {
      return !!storage && storage.getItem(SESSION_KEY) === "1";
    } catch (_e) { return false; }
  }

  function markSkipped(storage) {
    try {
      if (!storage) return false;
      storage.setItem(SESSION_KEY, "1");
      return true;
    } catch (_e) { return false; }
  }

  /**
   * 检测编排（纯异步，可注入依赖）：
   *   · 已「稍后」⇒ 不读配置直接 skipped；
   *   · 读配置失败/异常 ⇒ **重试一次**（最多 2 次尝试），仍失败 ⇒ `unavailable`（**绝不误报弹窗**）；
   *   · 读到 ok 且 base_url 空 ⇒ 调 `open(config)`（只调一次）⇒ `opened`；
   *   · 读到 ok 且 base_url 非空 ⇒ `ok`（不弹）。
   * `deps`: { read, isSkipped, open, delay, onRead, onError }
   */
  async function checkConfigAndPrompt(deps) {
    var d = deps || {};
    if (typeof d.isSkipped === "function" && d.isSkipped()) {
      return { action: "skipped", attempts: 0 };
    }
    var attempts = 0;
    var maxAttempts = 2; // 首次 + 重试一次
    var lastError = "";
    for (var i = 0; i < maxAttempts; i++) {
      attempts += 1;
      try {
        var res = await d.read();
        var cls = classifyConfigResult(res);
        if (cls.ok) {
          if (typeof d.onRead === "function") d.onRead(cls, attempts);
          if (cls.emptyBaseUrl) {
            if (typeof d.open === "function") d.open(cls.config);
            return { action: "opened", attempts: attempts, config: cls.config };
          }
          return { action: "ok", attempts: attempts, config: cls.config };
        }
        lastError = "bad-status";
        if (typeof d.onError === "function") d.onError("bad-status", res);
      } catch (e) {
        lastError = String((e && e.message) || e || "error");
        if (typeof d.onError === "function") d.onError("throw", e);
      }
      if (i + 1 < maxAttempts && typeof d.delay === "function") {
        try { await d.delay(); } catch (_e) { /* 重试间隔失败也继续下一次尝试 */ }
      }
    }
    return { action: "unavailable", attempts: attempts, error: lastError };
  }

  // ── RPC（复用 app.js 的 call；失败抛错由调用方处理；不把参数打进日志）──────

  async function rpc(fn, arg) {
    var app = global.MemoriaApp;
    if (app && typeof app.call === "function") {
      return arg === undefined ? await app.call(fn) : await app.call(fn, arg);
    }
    var api = global.MemoriaBridge && typeof global.MemoriaBridge.api === "function" ? global.MemoriaBridge.api() : null;
    if (api && typeof api[fn] === "function") {
      return arg === undefined ? await api[fn]() : await api[fn](arg);
    }
    throw new Error("api unavailable: " + fn);
  }

  function apiAvailable() {
    var app = global.MemoriaApp;
    if (app && typeof app.call === "function") return true;
    var api = global.MemoriaBridge && typeof global.MemoriaBridge.api === "function" ? global.MemoriaBridge.api() : null;
    return !!(api && typeof api.agent_get_config === "function");
  }

  async function whenApiReady(timeoutMs) {
    var deadline = Date.now() + (timeoutMs || API_WAIT_TIMEOUT_MS);
    while (Date.now() < deadline) {
      if (apiAvailable()) return true;
      await sleep(API_WAIT_STEP_MS);
    }
    return apiAvailable();
  }

  // ── 状态快照（仅白名单；无明文 key）────────────────────────────────────────

  function snapshot() {
    return {
      initialized: state.initialized,
      prompted: state.prompted,
      skipped: state.skipped,
      opened: state.opened,
      openedReason: state.openedReason,
      openedAt: state.openedAt,
      closedAt: state.closedAt,
      outcome: state.outcome,
      configReads: state.configReads,
      retries: state.retries,
      lastError: state.lastError,
      busy: state.busy,
      config: state.config
        ? { base_url: state.config.base_url, has_key: !!state.config.has_key, model: state.config.model || "" }
        : null,
    };
  }

  function recordState() {
    try { global.__memoriaModelSetupState = snapshot(); } catch (_e) { /* noop */ }
  }

  // ── 弹窗 DOM（原生 <dialog>；只建一次；文案可随语言切换重刷）───────────────

  function buildDialog() {
    var doc = global.document;
    var dlg = doc.createElement("dialog");
    dlg.id = "memoria-model-setup";
    dlg.className = "-model-setup-dialog";
    dlg.setAttribute("aria-labelledby", "memoria-model-setup-title");
    dlg.setAttribute("aria-describedby", "memoria-model-setup-desc");
    dlg.innerHTML =
      '<div class="-model-setup-card">' +
        '<div class="-model-setup-head">' +
          '<h2 class="-model-setup-title" id="memoria-model-setup-title"></h2>' +
          '<button type="button" class="-icon-btn -model-setup-close" id="memoria-model-setup-close" aria-label="">×</button>' +
        '</div>' +
        '<p class="-model-setup-desc" id="memoria-model-setup-desc"></p>' +
        '<form class="-model-setup-form" id="memoria-model-setup-form">' +
          '<div class="-model-setup-field">' +
            '<label class="-model-setup-label" for="memoria-model-setup-base-url" id="memoria-model-setup-base-label"></label>' +
            '<input type="text" id="memoria-model-setup-base-url" name="base_url" class="-model-setup-input" ' +
              'inputmode="url" autocomplete="url" spellcheck="false" autocapitalize="off" required autofocus ' +
              'aria-describedby="memoria-model-setup-base-hint memoria-model-setup-error">' +
            '<div class="-model-setup-hint" id="memoria-model-setup-base-hint"></div>' +
          '</div>' +
          '<div class="-model-setup-field">' +
            '<label class="-model-setup-label" for="memoria-model-setup-api-key" id="memoria-model-setup-key-label"></label>' +
            '<input type="password" id="memoria-model-setup-api-key" name="api_key" class="-model-setup-input" ' +
              'autocomplete="off" spellcheck="false" autocapitalize="off" ' +
              'aria-describedby="memoria-model-setup-key-hint memoria-model-setup-error">' +
            '<div class="-model-setup-hint" id="memoria-model-setup-key-hint"></div>' +
          '</div>' +
          '<div class="-model-setup-error" id="memoria-model-setup-error" role="alert" aria-live="assertive" hidden></div>' +
          '<div class="-model-setup-actions">' +
            '<button type="button" class="-btn secondary" id="memoria-model-setup-later"></button>' +
            '<button type="button" class="-btn secondary" id="memoria-model-setup-settings"></button>' +
            '<button type="submit" class="-btn primary" id="memoria-model-setup-save"><span id="memoria-model-setup-save-text"></span></button>' +
          '</div>' +
        '</form>' +
      '</div>';

    state.dialog = dlg;
    state.form = dlg.querySelector("#memoria-model-setup-form");
    state.baseInput = dlg.querySelector("#memoria-model-setup-base-url");
    state.keyInput = dlg.querySelector("#memoria-model-setup-api-key");
    state.errorEl = dlg.querySelector("#memoria-model-setup-error");
    state.saveBtn = dlg.querySelector("#memoria-model-setup-save");
    state.saveTextEl = dlg.querySelector("#memoria-model-setup-save-text");

    // 文案（初始 + 语言切换时重刷）
    applyTexts();

    // 事件（不写焦点陷阱：焦点/惰性由 showModal 原生管理）
    state.form.addEventListener("submit", onSubmit);
    dlg.querySelector("#memoria-model-setup-later").addEventListener("click", function () { dismiss("later"); });
    dlg.querySelector("#memoria-model-setup-settings").addEventListener("click", goSettings);
    dlg.querySelector("#memoria-model-setup-close").addEventListener("click", function () { dismiss("close"); });
    // 点遮罩（dialog 自身空白区）＝ 稍后；卡片内容在 .-model-setup-card 内，不会命中 dlg
    dlg.addEventListener("click", function (ev) {
      if (ev.target !== dlg) return;
      if (state.busy) return;
      dismiss("backdrop");
    });
    // Esc：浏览器默认关闭；保存中则拦一下，避免关到一半
    dlg.addEventListener("cancel", function (ev) {
      if (state.busy) ev.preventDefault();
    });
    // 关闭（Esc / close() / 原生）：统一收尾；除保存成功外都记「本次进程不再弹」
    dlg.addEventListener("close", function () {
      finishClose(state.outcome || "escape");
    });

    doc.body.appendChild(dlg);
    return dlg;
  }

  function applyTexts() {
    var dlg = state.dialog;
    if (!dlg) return;
    var $ = function (id) { return dlg.querySelector("#" + id); };
    var title = $("memoria-model-setup-title");
    var desc = $("memoria-model-setup-desc");
    var baseLabel = $("memoria-model-setup-base-label");
    var keyLabel = $("memoria-model-setup-key-label");
    var baseHint = $("memoria-model-setup-base-hint");
    var keyHint = $("memoria-model-setup-key-hint");
    var later = $("memoria-model-setup-later");
    var settings = $("memoria-model-setup-settings");
    var close = $("memoria-model-setup-close");
    if (title) title.textContent = T("agent.modelSetup.title");
    if (desc) desc.textContent = T("agent.modelSetup.desc");
    if (baseLabel) baseLabel.textContent = T("agent.modelSetup.baseUrl");
    if (keyLabel) keyLabel.textContent = T("agent.modelSetup.apiKey");
    if (baseHint) baseHint.textContent = T("agent.modelSetup.baseUrlHint");
    if (keyHint) keyHint.textContent = T("agent.modelSetup.apiKeyHint");
    if (later) later.textContent = T("agent.modelSetup.later");
    if (settings) settings.textContent = T("agent.modelSetup.settings");
    if (close) close.setAttribute("aria-label", T("agent.modelSetup.close"));
    if (state.baseInput) state.baseInput.placeholder = T("agent.modelSetup.baseUrlPh");
    if (state.keyInput) state.keyInput.placeholder = T("agent.modelSetup.apiKeyPh");
    if (state.saveTextEl) state.saveTextEl.textContent = T(state.busy ? "agent.modelSetup.saving" : "agent.modelSetup.save");
    if (state.renderError) setError(state.renderError);
  }

  function setError(text) {
    state.renderError = text || "";
    var el = state.errorEl;
    if (!el) return;
    if (!text) {
      el.textContent = "";
      el.hidden = true;
      return;
    }
    el.textContent = text;
    el.hidden = false;
  }

  function syncBusy() {
    var busy = !!state.busy;
    var dlg = state.dialog;
    if (!dlg) return;
    dlg.setAttribute("aria-busy", busy ? "true" : "false");
    var btns = dlg.querySelectorAll("button");
    for (var i = 0; i < btns.length; i++) btns[i].disabled = busy;
    if (state.saveTextEl) state.saveTextEl.textContent = T(busy ? "agent.modelSetup.saving" : "agent.modelSetup.save");
    if (state.form) {
      if (busy) state.form.setAttribute("aria-busy", "true");
      else state.form.removeAttribute("aria-busy");
    }
  }

  // ── 打开 / 关闭 ────────────────────────────────────────────────────────────

  function openDialog(reason, config) {
    var doc = global.document;
    if (!doc || !doc.body) return false;
    var dlg = state.dialog || buildDialog();
    if (!dlg || typeof dlg.showModal !== "function") return false; // 无原生 dialog：静默不弹（不手写假弹窗）
    state.openedReason = reason || "";
    state.outcome = "";
    state.lastError = "";
    state.config = config || null;
    setError("");
    if (state.baseInput) state.baseInput.value = "";
    if (state.keyInput) state.keyInput.value = "";
    if (dlg.open) return true;
    try {
      dlg.showModal();
    } catch (_e) {
      return false;
    }
    state.opened = true;
    state.openedAt = Date.now();
    // showModal 默认聚焦 [autofocus]；这里只做兜底（不接管 Tab 顺序、不做焦点陷阱）
    try {
      if (doc.activeElement !== state.baseInput && state.baseInput) state.baseInput.focus();
    } catch (_e2) { /* noop */ }
    recordState();
    return true;
  }

  function markSessionSkip() {
    sessionSet("1");
    state.skipped = true;
  }

  /** 统一收尾（幂等）：清明文 key、复位忙态、记录状态。 */
  function finishClose(outcome) {
    state.outcome = outcome || state.outcome || "close";
    if (state.outcome !== "saved") markSessionSkip(); // 保存成功也已在保存处标记
    state.busy = false;
    state.closedAt = Date.now();
    try { if (state.keyInput) state.keyInput.value = ""; } catch (_e) { /* noop */ }
    syncBusy();
    recordState();
  }

  function dismiss(outcome) {
    var dlg = state.dialog;
    var o = outcome || "close";
    state.outcome = o;
    markSessionSkip();
    if (!dlg || !dlg.open) {
      finishClose(o);
      return;
    }
    try {
      dlg.close(o);
    } catch (_e) {
      finishClose(o);
    }
  }

  // ── 保存 ────────────────────────────────────────────────────────────────────

  async function onSubmit(ev) {
    if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
    if (state.busy) return;
    var form = state.form;
    if (form && typeof form.reportValidity === "function" && !form.reportValidity()) {
      // 原生校验（required + :user-invalid）失败：浏览器已给出提示，这里不再抢焦点/不弹自定义错
      return;
    }
    var base = state.baseInput ? String(state.baseInput.value || "").trim() : "";
    if (!base) {
      if (state.baseInput) state.baseInput.focus();
      return;
    }
    var key = state.keyInput ? String(state.keyInput.value || "") : "";
    var patch = buildSavePatch(base, key);

    state.busy = true;
    setError("");
    syncBusy();
    recordState();

    var res = null;
    var err = null;
    try {
      res = await rpc("agent_save_config", patch);
    } catch (e) {
      err = e;
    }
    state.busy = false;
    // 立刻清空密钥输入：成功/失败都不在 DOM 里留明文
    try { if (state.keyInput) state.keyInput.value = ""; } catch (_e) { /* noop */ }

    if (err || !res || res.status !== "ok") {
      var detail = err ? String((err && err.message) || err) : String((res && res.message) || "");
      state.lastError = redact(detail || "save-failed", key);
      syncBusy();
      setError(T("agent.modelSetup.saveFailed") + (detail ? " · " + redact(detail, key) : ""));
      recordState();
      return;
    }

    var cls = classifyConfigResult(res);
    state.config = cls.config;
    state.lastError = "";
    // 同步既有 Agent 设置表单（只填 base_url/model + 掩码占位；key 框清空）
    syncAgentForm(cls.config, typeof res.key_masked === "string" ? res.key_masked : "");
    state.outcome = "saved";
    markSessionSkip();
    syncBusy();
    recordState();
    var dlg = state.dialog;
    if (dlg && dlg.open) {
      try { dlg.close("saved"); } catch (_e2) { finishClose("saved"); }
    } else {
      finishClose("saved");
    }
  }

  /**
   * 保存成功后同步既有 Agent 设置表单（`#agent-base-url` / `#agent-model` / `#agent-api-key`）——
   * 设置页的字段由 agent-panel.js 在启动时填过一次，不刷新会显示旧值；这里只填白名单值，
   * key 框始终清空、placeholder 用**掩码**（与 agent-panel 同一 i18n 键，绝不回显明文）。
   */
  function syncAgentForm(cfg, masked) {
    var doc = global.document;
    if (!doc || !cfg) return;
    try {
      var base = doc.getElementById("agent-base-url");
      if (base && typeof base.value === "string") base.value = cfg.base_url || "";
      var model = doc.getElementById("agent-model");
      if (model && typeof model.value === "string" && cfg.model) model.value = cfg.model;
      var key = doc.getElementById("agent-api-key");
      if (key) {
        key.value = "";
        if (masked) key.placeholder = T("agent.settings.apiKeySet", { masked: masked });
      }
    } catch (_e) { /* 表单不存在/结构变了都不影响保存成功 */ }
  }

  // ── 「去设置」：打开既有 #settings-modal 的 Agent 页签，并关闭本 dialog ────

  function goSettings() {
    dismiss("settings");
    var gs = global.MemoriaGraphSettings;
    try {
      if (gs && typeof gs.openModal === "function") gs.openModal();
      else {
        var btn = global.document && global.document.getElementById("btn-settings");
        if (btn) btn.click();
      }
      var doc = global.document;
      var tab = doc ? doc.querySelector('#settings-tabs [data-settings-tab="agent"]') : null;
      if (tab) tab.click();
      // 等设置面板渲染后，把焦点放到既有 base_url 输入（若可见），方便直接填写
      global.setTimeout(function () {
        try {
          var bu = global.document && global.document.getElementById("agent-base-url");
          if (bu && typeof bu.focus === "function" && bu.offsetParent !== null) bu.focus();
        } catch (_e) { /* noop */ }
      }, 0);
    } catch (_e) { /* 设置打不开也不让异常外泄（不阻塞主流程） */ }
    recordState();
  }

  // ── 启动检测入口 ────────────────────────────────────────────────────────────

  async function maybePrompt() {
    if (state.prompted) return { action: "already" };
    state.prompted = true;
    state.skipped = sessionGet() === "1";
    if (state.skipped) {
      recordState();
      return { action: "skipped", attempts: 0 };
    }
    var ready = await whenApiReady(API_WAIT_TIMEOUT_MS);
    if (!ready) {
      state.lastError = "api-unavailable";
      recordState();
      return { action: "unavailable", attempts: 0, error: "api-unavailable" };
    }
    var result = await checkConfigAndPrompt({
      read: function () {
        state.configReads += 1;
        recordState();
        return rpc("agent_get_config");
      },
      isSkipped: function () { return sessionGet() === "1"; },
      open: function (config) {
        if (openDialog("missing-base-url", config)) state.opened = true;
      },
      delay: function () {
        state.retries += 1;
        recordState();
        return sleep(CFG_READ_RETRY_DELAY_MS);
      },
      onRead: function (cls) {
        state.config = cls.config;
        recordState();
      },
      onError: function (kind, err) {
        state.lastError = kind + ":" + String((err && err.message) || err || "").slice(0, 160);
        recordState();
      },
    });
    if (result.action === "opened") state.opened = true;
    recordState();
    return result;
  }

  function init() {
    if (state.initialized) return api;
    state.initialized = true;
    try {
      if (global.MemoriaI18n && typeof global.MemoriaI18n.addRefresh === "function") {
        global.MemoriaI18n.addRefresh(function () {
          if (state.dialog && state.dialog.open) applyTexts();
        });
      }
    } catch (_e) { /* noop */ }
    recordState();
    return api;
  }

  // ── 对外 API ────────────────────────────────────────────────────────────────

  var api = {
    init: init,
    maybePrompt: maybePrompt,
    open: function (reason, config) { return openDialog(reason || "manual", config || null); },
    dismiss: dismiss,
    getState: snapshot,
    /** 供探针/测试重置本页状态（不动 sessionStorage 的「稍后」标记）。 */
    _resetForTests: function () {
      state.prompted = false;
      state.opened = false;
      state.outcome = "";
      state.lastError = "";
      recordState();
    },
    _internals: {
      SESSION_KEY: SESSION_KEY,
      CFG_READ_RETRY_DELAY_MS: CFG_READ_RETRY_DELAY_MS,
      classifyConfigResult: classifyConfigResult,
      shouldPrompt: shouldPrompt,
      buildSavePatch: buildSavePatch,
      redact: redact,
      isSkipped: isSkipped,
      markSkipped: markSkipped,
      checkConfigAndPrompt: checkConfigAndPrompt,
    },
  };

  global.MemoriaModelSetup = api;
  state.initialized = true;
  recordState();
})(typeof window !== "undefined" ? window : globalThis);
