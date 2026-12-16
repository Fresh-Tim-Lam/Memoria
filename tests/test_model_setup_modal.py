"""0.4.19 PATCH：冷启动「模型端点未配置」提醒小窗（model-setup-modal）的契约与行为回归。

人的口径（2026-12-16）：
  · 启动时检测模型设置：`base_url` 为空才弹小窗；`base_url` 存在但无 key（本地模型）**不弹**；
  · 「稍后」本次进程不再弹；保存成功 / 去设置 / Esc 同样不再骚扰；
  · 不阻塞 KB / 编辑器（首屏 ready 之后才检测）；不取明文 key（get 只回掩码；key 只在提交那一次传）；
  · zh/en；原生 `<dialog>` + showModal，不写 role=dialog / aria-modal / 手写焦点陷阱。

证据（真机 CDP）：`artifacts/agent/verify/release-0.4.19/model-setup/verify.json` + 截图。
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "src" / "memoria" / "ui" / "static" / "app"
JS = APP / "js"
CSS = APP / "css" / "app.css"
INDEX = APP / "index.html"
APPJS = JS / "app.js"
MODAL = JS / "model-setup-modal.js"
ZH = APP / "i18n" / "zh-CN.js"
EN = APP / "i18n" / "en.js"
ART = ROOT / "artifacts" / "agent" / "verify" / "release-0.4.19" / "model-setup"
#: 探针用的**假**密钥（仅用来验证"不回显/不落审计"；不是真实凭据，也不保存在任何配置里）
PROBE_FAKE_KEY = "sk-probe-DO-NOT-LEAK-7f3a9c"


def modal_src() -> str:
    return MODAL.read_text(encoding="utf-8")


def node_eval(script: str) -> object:
    node = shutil.which("node")
    if not node:
        pytest.skip("node 不在 PATH —— 前端纯函数单测跳过")
    proc = subprocess.run([node, "-e", script], capture_output=True, text=True, encoding="utf-8")
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def extract_function(src: str, name: str) -> str:
    """按花括号配平抽 `function name(...) {...}`（含 async function）。"""
    match = re.search(r"\n  (?:async )?function " + re.escape(name) + r"\(", src)
    assert match is not None, f"未在 model-setup-modal.js 找到函数 {name}"
    start = src.index("{", match.end() - 1)
    depth = 0
    for index in range(start, len(src)):
        if src[index] == "{":
            depth += 1
        elif src[index] == "}":
            depth -= 1
            if depth == 0:
                return src[match.start() + 1: index + 1]
    raise AssertionError(f"函数 {name} 花括号不平衡")


# ── 接线：app.js 首屏 ready 后动态引入 + 调用；不改 index.html ──────────────────


def test_module_wiring_is_ready_gated_and_leaves_index_html_alone():
    app = APPJS.read_text(encoding="utf-8")
    html = INDEX.read_text(encoding="utf-8")
    assert "/app/js/model-setup-modal.js" in app, "app.js 必须动态引入新模块（写域不含 index.html）"
    assert "MemoriaModelSetup" in app and "maybePrompt" in app
    assert "model-setup-modal.js" not in html, "index.html 一行不改（模块由 app.js ready 后注入，不占首屏）"
    # 首屏 ready 门：等既有 bootUX 撤掉 html.-booting 后才注入/检测
    boot = app[app.index("function memoriaModelSetupBoot()"):]
    assert 'classList.contains("-booting")' in boot
    assert "MutationObserver" in boot
    # 动态脚本 async，且加载失败静默（不阻塞主流程）
    assert 's.src = "/app/js/model-setup-modal.js"' in boot
    assert "s.async = true" in boot
    assert "onerror" in boot
    # app.js 的启动检测只调用，不内联业务逻辑（RPC/重试/保存都在模块里）
    assert "agent_get_config" not in boot and "agent_save_config" not in boot
    assert "maybePrompt()" in boot


# ── 原生 <dialog> / Modern Web Guidance 口径 ───────────────────────────────────


def test_native_dialog_semantics_follow_modern_web_guidance():
    src = modal_src()
    css = CSS.read_text(encoding="utf-8")
    # 原生 dialog + showModal（不手写假弹窗、不写 role=dialog / aria-modal / 焦点陷阱）
    code = re.sub(r"/\*.*?\*/", "", src, flags=re.S)  # 注释里会提反例，只查代码
    assert 'doc.createElement("dialog")' in code
    assert "showModal()" in code
    assert 'role="dialog"' not in code, "原生 <dialog> 自带角色，不写 role=dialog"
    assert "aria-modal" not in code, "showModal 隐含 modal，不写 aria-modal"
    assert "keydown" not in code, "不得手写 Tab 焦点陷阱（焦点/惰性归 showModal 原生管理）"
    # 无障碍属性：aria-labelledby 指向标题、aria-describedby 指向说明；autofocus 落在 base_url
    assert 'setAttribute("aria-labelledby", "memoria-model-setup-title")' in src
    assert 'setAttribute("aria-describedby", "memoria-model-setup-desc")' in src
    assert 'id="memoria-model-setup-title"' in src
    assert 'id="memoria-model-setup-desc"' in src
    base_input = src[src.index('id="memoria-model-setup-base-url"'):]
    base_input = base_input[: base_input.index(">")]
    assert "autofocus" in base_input and "required" in base_input
    assert "novalidate" not in code, "用原生校验（required/:user-invalid），不写 novalidate"
    # Esc 走浏览器默认（cancel/close 事件），保存中 preventDefault 避免关到一半
    assert 'addEventListener("cancel"' in src and "ev.preventDefault()" in src
    assert 'addEventListener("close"' in src
    # 表单：label for + type=password + 错误区 role=alert
    assert 'for="memoria-model-setup-base-url"' in src
    assert 'for="memoria-model-setup-api-key"' in src
    assert 'type="password"' in src
    assert 'id="memoria-model-setup-error" role="alert"' in src
    # CSS：dialog:modal + ::backdrop overscroll-behavior、:user-invalid、无 !important
    assert "dialog.-model-setup-dialog:modal" in css
    assert "overscroll-behavior: contain" in css
    assert "dialog.-model-setup-dialog::backdrop" in css
    assert ".-model-setup-input:user-invalid" in css
    block = css[css.index("0.4.19 PATCH：冷启动「模型端点未配置」提醒"):]
    block = block[block.index("*/") + 2:]  # 从块头注释之后开始，避免把注释里的反例算进来
    assert "!important" not in re.sub(r"/\*.*?\*/", "", block, flags=re.S), "样式不用 !important"
    # 居中：全局 reset 会盖掉 UA dialog 的 margin:auto ⇒ 必须显式写回（真机截图发现过左上角 bug）
    dialog_rule = block[block.index("dialog.-model-setup-dialog {"):]
    dialog_rule = dialog_rule[: dialog_rule.index("}")]
    assert "position: fixed" in dialog_rule and "inset: 0" in dialog_rule and "margin: auto" in dialog_rule


# ── 纯逻辑 / 编排行为（node 实跑）────────────────────────────────────────────


def test_classify_and_should_prompt_only_when_base_url_is_empty():
    src = modal_src()
    script = (
        extract_function(src, "classifyConfigResult")
        + "\n" + extract_function(src, "shouldPrompt")
        + """
const out = {
  empty: shouldPrompt(classifyConfigResult({status:'ok', base_url:''}).config),
  spaces: shouldPrompt(classifyConfigResult({status:'ok', base_url:'   '}).config),
  setNoKey: shouldPrompt(classifyConfigResult({status:'ok', base_url:'http://127.0.0.1:11434/v1', has_key:false}).config),
  setWithKey: shouldPrompt(classifyConfigResult({status:'ok', base_url:'https://api.deepseek.com', has_key:true}).config),
  badStatus: classifyConfigResult({status:'error', message:'x'}),
  keepWhitelist: classifyConfigResult({status:'ok', base_url:' http://x/v1 ', has_key:false, key_masked:'sk-***', api_key:'LEAK', model:'m'}),
};
console.log(JSON.stringify(out));
"""
    )
    out = node_eval(script)
    assert out["empty"] is True, "base_url 为空 ⇒ 弹"
    assert out["spaces"] is True, "纯空白等于空 ⇒ 弹"
    assert out["setNoKey"] is False, "★ base_url 存在但 has_key=false（本地模型）⇒ 不弹"
    assert out["setWithKey"] is False
    assert out["badStatus"]["ok"] is False, "读不到配置（error status）⇒ 不算 ok"
    cfg = out["keepWhitelist"]["config"]
    assert cfg == {"base_url": "http://x/v1", "has_key": False, "model": "m"}, "只保留白名单字段"
    assert "LEAK" not in json.dumps(out["keepWhitelist"]), "★ api_key 绝不进状态"


def test_save_patch_and_redaction():
    src = modal_src()
    script = (
        extract_function(src, "buildSavePatch")
        + "\n" + extract_function(src, "redact")
        + """
const out = {
  urlOnly: buildSavePatch(' http://127.0.0.1:11434/v1 ', ''),
  urlAndKey: buildSavePatch('https://api.deepseek.com', '  sk-real-123  '),
  emptyKeyOmitted: Object.prototype.hasOwnProperty.call(buildSavePatch('http://x', '   '), 'api_key'),
  redactHit: redact('bad key sk-real-123 rejected', 'sk-real-123'),
  redactNone: redact('bad base_url', 'sk-real-123'),
  redactEmptySecret: redact('bad', ''),
};
console.log(JSON.stringify(out));
"""
    )
    out = node_eval(script)
    assert out["urlOnly"] == {"base_url": "http://127.0.0.1:11434/v1"}, "本地模型：不传 api_key"
    assert out["emptyKeyOmitted"] is False, "空白 key 不提交（后端语义：空 = 不修改）"
    assert out["urlAndKey"] == {"base_url": "https://api.deepseek.com", "api_key": "sk-real-123"}
    assert "sk-real-123" not in out["redactHit"] and "•••" in out["redactHit"], "失败文案脱敏"
    assert out["redactNone"] == "bad base_url" and out["redactEmptySecret"] == "bad"


def test_check_flow_retry_once_and_never_false_alarm():
    src = modal_src()
    script = (
        extract_function(src, "classifyConfigResult")
        + "\n" + extract_function(src, "checkConfigAndPrompt")
        + """
(async () => {
  const out = {};
  const mk = (res, fails) => { let n = 0; return { read: async () => { n++; if (fails && n <= fails) throw new Error('boom'); return res; } }; };
  // 1) base_url 空 ⇒ 弹一次
  let opened = 0, opens = [];
  let r = await checkConfigAndPrompt({ read: mk({status:'ok', base_url:'', has_key:false}).read, open: (c) => { opened++; opens.push(c); } });
  out.emptyOpened = (r.action === 'opened' && opened === 1 && r.attempts === 1);
  // 2) base_url 有、无 key ⇒ 不弹
  opened = 0;
  r = await checkConfigAndPrompt({ read: mk({status:'ok', base_url:'http://127.0.0.1:11434/v1', has_key:false}).read, open: () => opened++ });
  out.baseUrlNoKeyOk = (r.action === 'ok' && opened === 0);
  // 3) 第一次读失败 → 重试一次成功 → 不误报
  opened = 0; let delays = 0;
  r = await checkConfigAndPrompt({ read: mk({status:'ok', base_url:'', has_key:false}, 1).read, delay: async () => { delays++; }, open: () => opened++ });
  out.retryOnceOpens = (r.action === 'opened' && r.attempts === 2 && delays === 1 && opened === 1);
  // 4) 两次都失败（异常 / error status）⇒ unavailable、不弹、最多重试一次
  opened = 0; delays = 0;
  r = await checkConfigAndPrompt({ read: mk({status:'error'}, 0).read, delay: async () => { delays++; }, open: () => opened++ });
  out.failTwiceNoAlarm = (r.action === 'unavailable' && opened === 0 && r.attempts === 2 && delays === 1);
  opened = 0;
  r = await checkConfigAndPrompt({ read: async () => { throw new Error('rpc down'); }, delay: async () => {}, open: () => opened++ });
  out.throwNoAlarm = (r.action === 'unavailable' && opened === 0 && r.attempts === 2);
  // 5) 稍后标记 ⇒ 连 RPC 都不发、不弹
  let reads = 0; opened = 0;
  r = await checkConfigAndPrompt({ read: async () => { reads++; return {status:'ok', base_url:''}; }, isSkipped: () => true, open: () => opened++ });
  out.skippedNoRpc = (r.action === 'skipped' && reads === 0 && opened === 0);
  console.log(JSON.stringify(out));
})();
"""
    )
    out = node_eval(script)
    assert out == {
        "emptyOpened": True,
        "baseUrlNoKeyOk": True,
        "retryOnceOpens": True,
        "failTwiceNoAlarm": True,
        "throwNoAlarm": True,
        "skippedNoRpc": True,
    }, out


def test_session_skip_flag_is_stored_in_session_storage():
    src = modal_src()
    script = (
        'var SESSION_KEY = "memoria.modelSetup.skipped";\n'
        + extract_function(src, "isSkipped")
        + "\n" + extract_function(src, "markSkipped")
        + """
const m = new Map();
const storage = { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)) };
const out = { before: isSkipped(storage), marked: markSkipped(storage), after: isSkipped(storage), key: [...m.keys()][0] };
console.log(JSON.stringify(out));
"""
    )
    out = node_eval(script)
    assert out["before"] is False and out["marked"] is True and out["after"] is True
    assert out["key"] == "memoria.modelSetup.skipped", "本次进程标记走 sessionStorage（新进程自然失效）"
    assert 'sessionSet("1")' in src and "markSessionSkip" in src


# ── 隐私：key 只传给 agent_save_config 一次；不回显、不进日志/状态/审计 ─────────


def test_plaintext_key_is_submit_only_and_never_echoed_state_or_logged():
    src = modal_src()
    # 只在「保存 patch」一处带 api_key 出站；get 结果只取白名单
    assert 'rpc("agent_save_config", patch)' in src
    assert "agent_get_config" in src
    assert "key_masked" not in src or "api_key" not in src.split("function classifyConfigResult")[1].split("function shouldPrompt")[0], (
        "classifyConfigResult 不得把 api_key/key_masked 写进状态"
    )
    # 无任何日志量（console.*）——key 不可能进日志
    assert "console." not in re.sub(r"/\*.*?\*/", "", src, flags=re.S), "模块内不得有 console.*（含 debug 日志）"
    # 状态快照只含白名单字段
    snap = src[src.index("function snapshot()"):]
    snap = snap[: snap.index("function recordState()")]
    assert "api_key" not in snap and "key_masked" not in snap
    assert "has_key" in snap and "base_url" in snap
    # 提交后立刻清空密码框（无论成功/失败：在 await 之后、任何分支之前就清）
    save = src[src.index("async function onSubmit("):]
    assert 'state.keyInput.value = ""' in save
    clear_at = save.index('state.keyInput.value = ""')
    assert clear_at > save.index("await rpc("), "清空必须发生在拿到响应之后（成功/失败都走同一处）"
    assert clear_at < save.index('if (err || !res || res.status !== "ok")')
    # 失败文案走 redact
    assert "redact(detail, key)" in save and "redact(state.lastError" not in save
    # 保存成功后同步既有 Agent 设置表单（base_url/model + 掩码占位；key 框清空）
    assert "function syncAgentForm(" in src and "syncAgentForm(cls.config" in src
    assert 'T("agent.settings.apiKeySet"' in src, "key 占位复用 agent-panel 同一掩码文案键"
    assert "key.value = \"\"" in src
    # 去设置：打开既有 #settings-modal 的 Agent 页签，然后关本 dialog（不自己造设置页）
    gs = src[src.index("function goSettings()"):]
    assert 'data-settings-tab="agent"' in gs
    assert "MemoriaGraphSettings" in gs and "openModal" in gs
    assert 'dismiss("settings")' in gs
    # Esc / 稍后 / 关闭 / 保存成功都进「本次进程不再弹」
    assert 'dismiss("later")' in src
    close = src[src.index('addEventListener("close"'):]
    assert 'finishClose(state.outcome || "escape")' in close
    assert "state.outcome !== \"saved\"" in src


# ── i18n：zh/en 成对（沿用既有 agent. 前缀）──────────────────────────────────


def test_i18n_keys_exist_in_both_languages():
    keys = ("title", "desc", "baseUrl", "baseUrlPh", "baseUrlHint", "apiKey", "apiKeyPh",
            "apiKeyHint", "later", "settings", "save", "saving", "close", "saveFailed")
    for path in (ZH, EN):
        text = path.read_text(encoding="utf-8")
        assert "modelSetup: {" in text, f"{path.name} 缺 agent.modelSetup 段"
        block = text[text.index("modelSetup: {"):]
        block = block[: block.index("});")]
        for key in keys:
            assert re.search(r"\b" + key + r":\s*\"", block), f"{path.name} 缺 agent.modelSetup.{key}"


# ── 后端配置语义（只读断言，配合 UI 的「本地模型不弹」）────────────────────────


def test_backend_config_semantics_used_by_the_modal(tmp_path, monkeypatch):
    from memoria.services.agent.llm import config as cfgmod

    monkeypatch.setenv("MEMORIA_CONFIG_DIR", str(tmp_path))
    for k in ("MEMORIA_AGENT_BASE_URL", "MEMORIA_AGENT_API_KEY", "MEMORIA_AGENT_MODEL", "MEMORIA_AGENT_CONFIG"):
        monkeypatch.delenv(k, raising=False)
    # 1) 仅 base_url（本地模型）：无 key ⇒ has_key=false（UI 不弹）
    cfgmod.save_config({"base_url": "http://127.0.0.1:11434/v1"})
    loaded = cfgmod.load_config()
    assert loaded.base_url == "http://127.0.0.1:11434/v1" and loaded.has_api_key is False
    # 2) 再保存 key：has_key=true；掩码里没有明文；再只改 base_url 不会丢 key
    cfgmod.save_config({"base_url": "http://127.0.0.1:11434/v1", "api_key": PROBE_FAKE_KEY})
    loaded = cfgmod.load_config()
    assert loaded.has_api_key is True
    assert cfgmod.mask_secret(loaded.api_key) != PROBE_FAKE_KEY and PROBE_FAKE_KEY not in cfgmod.mask_secret(loaded.api_key)
    cfgmod.save_config({"base_url": "http://127.0.0.1:11435/v1"})
    loaded = cfgmod.load_config()
    assert loaded.base_url == "http://127.0.0.1:11435/v1" and loaded.has_api_key is True, "空 api_key = 不修改（浅合并）"


# ── 真机证据（CDP）：存在、全绿、无明文 key 落审计 ───────────────────────────


def test_real_app_evidence_exists_and_contains_no_plaintext_key():
    verify = ART / "verify.json"
    assert verify.is_file(), f"缺真机证据：{verify}"
    raw = verify.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert data.get("failed") == 0, f"真机探针有失败项：{data.get('failed')}"
    ids = " ".join(str(c.get("id", "")) for c in data.get("checks", []))
    for tag in ("MS-1", "MS-2", "MS-3", "MS-4", "MS-5", "MS-6", "MS-7", "MS-8"):
        assert tag in ids, f"真机证据缺 {tag}"
    # ★ 审计产物里不得出现探针的明文 key
    assert PROBE_FAKE_KEY not in raw, "★ verify.json 泄漏了明文 key"
    report = ART / "REPORT.md"
    if report.is_file():
        assert PROBE_FAKE_KEY not in report.read_text(encoding="utf-8"), "★ 报告里不得回显明文 key"
    # 截图存在
    for shot in ("shot-modal-zh.png", "shot-settings-agent.png"):
        assert (ART / shot).is_file(), f"缺截图 {shot}"
