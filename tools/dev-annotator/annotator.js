// Dev-only click annotation board for Memoria.
// Injected through WebView2 CDP; not part of the product build.
// Multi-annotation: every saved annotation gets a numbered marker and an editable row.

// 2026-11-24：pywebview 的 JS bridge 只能同步序列化 JSON。
// pending/points 里的 `el: DOM Element` 会导致 dev_annotation_write 抛错；
// 写后端/localStorage 前必须递归剥掉所有 `el`（含 trajectory.points[].el）。
function stripAnnotatorEls(value, seen) {
  if (value == null || typeof value !== "object") return value;
  if (typeof Element !== "undefined" && value instanceof Element) return undefined;
  const visited = seen || new WeakSet();
  if (visited.has(value)) return undefined;
  visited.add(value);
  if (Array.isArray(value)) {
    return value
      .map((item) => stripAnnotatorEls(item, visited))
      .filter((item) => item !== undefined);
  }
  const out = {};
  for (const [key, child] of Object.entries(value)) {
    if (key === "el") continue;
    const clean = stripAnnotatorEls(child, visited);
    if (clean !== undefined) out[key] = clean;
  }
  return out;
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = { stripAnnotatorEls };
}

(() => {
  if (typeof document === "undefined") return;
  if (window.__MEMORIA_ANNOTATOR__ && !window.__MEMORIA_ANNOTATOR_FORCE__) {
    window.__MEMORIA_ANNOTATOR__.ensureMounted?.();
    return;
  }
  const KEY = 'memoria.dev.annotations.v1';
  const state = {
    active: false,
    mode: 'off',            // off | point | trajectory
    trajectory: null,       // 轨迹点数组；与点选批注共用同一个 items 列表
    pending: null,
    editingId: null,
    items: (() => {
      try {
        const raw = JSON.parse(localStorage.getItem(KEY) || '[]');
        return Array.isArray(raw) ? raw.map((x) => ({ ...x, type: x.type || 'point' })) : [];
      } catch { return []; }
    })(),
  };
  const host = document.createElement('div');
  host.id = '__memoria_annotator_host__';
  host.dataset.annotatorBuild = 'strip-el-list-v1';
  host.style.all = 'initial';
  // 不能留在普通文档流里：否则 html 末尾会多一个行盒，点选面板一开整个应用会下移。
  host.style.position = 'fixed';
  host.style.top = '0';
  host.style.left = '0';
  host.style.width = '0';
  host.style.height = '0';
  host.style.zIndex = '2147483000';
  host.style.pointerEvents = 'none';
  const root = host.attachShadow({ mode: 'open' });
  root.innerHTML = `
    <style>
      :host, * { box-sizing: border-box; }
      .wrap { position: fixed; right: 18px; bottom: 18px; z-index: 2147483000; pointer-events: auto; font: 13px/1.45 system-ui, -apple-system, Segoe UI, sans-serif; color: #e6edf3; }
      .bar { display: flex; gap: 8px; align-items: center; background: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 8px 10px; box-shadow: 0 8px 28px rgba(0,0,0,.45); cursor: grab; touch-action: none; user-select: none; }
      .wrap.is-dragging .bar { cursor: grabbing; }
      .wrap.is-dragging { user-select: none; }
      .bar b { font-weight: 650; font-size: 12px; color: #adbac7; }
      .bar #count { color: #58a6ff; }
      button { all: unset; cursor: pointer; padding: 5px 9px; border-radius: 7px; background: #21262d; border: 1px solid #30363d; color: #e6edf3; font: inherit; }
      button:hover { background: #30363d; }
      button.primary { background: #1f6feb; border-color: #1f6feb; color: #fff; }
      button.danger { color: #ff7b72; }
      button.tiny { padding: 2px 6px; font-size: 11px; }
      .panel { margin-top: 8px; width: 380px; max-width: calc(100vw - 36px); background: #0d1117; border: 1px solid #30363d; border-radius: 10px; padding: 12px; box-shadow: 0 8px 28px rgba(0,0,0,.45); display: none; }
      .exportbox { margin-top: 8px; width: 420px; max-width: calc(100vw - 36px); background: #0d1117; border: 1px solid #30363d; border-radius: 10px; padding: 12px; box-shadow: 0 8px 28px rgba(0,0,0,.45); display: none; }
      .exportbox.open { display: block; }
      .exportbox textarea { min-height: 140px; font-family: ui-monospace, Consolas, monospace; font-size: 11px; }
      .panel.open { display: block; }
      .meta { font-size: 11px; color: #8b949e; word-break: break-all; margin-bottom: 8px; }
      label { display: block; font-size: 12px; color: #adbac7; margin: 8px 0 4px; }
      textarea, input { width: 100%; background: #161b22; border: 1px solid #30363d; border-radius: 6px; color: #e6edf3; padding: 7px; font: inherit; resize: vertical; }
      textarea { min-height: 64px; }
      .row { display: flex; gap: 8px; justify-content: flex-end; margin-top: 10px; }
      .hint { font-size: 11px; color: #8b949e; margin-top: 8px; }
      .list { max-height: 220px; overflow: auto; margin-top: 8px; border-top: 1px solid #21262d; }
      .item { padding: 6px 0; border-bottom: 1px solid #21262d; font-size: 12px; }
      .item .k { color: #d2a8ff; word-break: break-all; }
      .item .n { color: #adbac7; margin-top: 2px; }
      .item .ops { display: flex; gap: 6px; margin-top: 4px; }
      .item .ops button { padding: 1px 6px; font-size: 11px; }
      .outline { position: fixed; pointer-events: none; z-index: 2147482999; border: 2px solid #58a6ff; background: rgba(88,166,255,.12); border-radius: 3px; }
      .markers { position: fixed; inset: 0; pointer-events: none; z-index: 2147482998; }
      .marker { position: fixed; pointer-events: auto; min-width: 18px; height: 18px; padding: 0 4px; border-radius: 9px; background: #1f6feb; color: #fff; border: 1px solid #fff; font: 11px/16px system-ui, sans-serif; text-align: center; cursor: pointer; box-shadow: 0 1px 4px rgba(0,0,0,.5); }
      .marker:hover { background: #388bfd; }
      .marker.traj { background: #8250df; }
      .marker.traj:hover { background: #9e6ade; }
      .item .type { font-size: 10px; padding: 1px 5px; border-radius: 5px; background: #21262d; color: #79c0ff; margin-right: 6px; }
      .item .type.traj { background: #2b1d4a; color: #d2a8ff; }
    </style>
    <div class="wrap">
      <div class="bar">
        <b>批注板 <span id="count">0</span></b>
        <button id="toggle" class="primary">开始点选</button>
        <button id="traj">轨迹记录</button>
        <button id="listbtn">列表</button>
        <button id="close" title="关闭">×</button>
      </div>
      <div class="exportbox" id="exportbox">
        <div class="meta">导出内容（可全选复制；若下载无反应就用复制）</div>
        <textarea id="exporttext" readonly></textarea>
        <div class="row">
          <button id="copyexport" class="primary">复制到剪贴板</button>
          <button id="downloadexport">下载</button>
          <button id="closeexport">关闭</button>
        </div>
      </div>
      <div class="panel" id="panel">
        <div class="meta" id="meta"></div>
        <label>定位（自动生成，可改）</label>
        <input id="selector" />
        <label>原文（可改）</label>
        <textarea id="text"></textarea>
        <label>批注 / 问题 / 期望</label>
        <textarea id="note" placeholder="例如：这里应该拆成两个知识点；引用错了；文字应为…"></textarea>
        <div class="row">
          <button id="cancel">取消</button>
          <button id="delete" class="danger">删除</button>
          <button id="save" class="primary">保存</button>
        </div>
        <div class="hint">Alt+Shift+A 点选；Alt+Shift+T 轨迹。批注自动写入后端 .memoria/dev-annotations.jsonl；「列表」查看所有批注。</div>
        <div class="list" id="list"></div>
      </div>
    </div>
    <div class="markers" id="markers"></div>
  `;
  (document.body || document.documentElement).appendChild(host);
  const $ = (s) => root.querySelector(s);
  const panel = $('#panel');
  const wrapEl = $('.wrap');
  const barEl = $('.bar');

  // 2026-11-10：批注板可拖动，便于查看/操作被它遮住的 UI。位置存 localStorage；
  // 双击标题栏复位到右下角。只从标题栏起拖，按钮点击不触发。
  const POS_KEY = 'memoria.dev.annotator.pos.v1';
  function clampPos(left, top) {
    const w = wrapEl.offsetWidth || 380;
    const h = wrapEl.offsetHeight || 48;
    return {
      left: Math.max(4, Math.min(Math.max(4, window.innerWidth - w - 4), left)),
      top: Math.max(4, Math.min(Math.max(4, window.innerHeight - h - 4), top)),
    };
  }
  function applyPos(pos) {
    if (!pos) {
      wrapEl.style.left = '';
      wrapEl.style.top = '';
      wrapEl.style.right = '18px';
      wrapEl.style.bottom = '18px';
      return;
    }
    const p = clampPos(Number(pos.left) || 0, Number(pos.top) || 0);
    wrapEl.style.right = 'auto';
    wrapEl.style.bottom = 'auto';
    wrapEl.style.left = p.left + 'px';
    wrapEl.style.top = p.top + 'px';
  }
  try { applyPos(JSON.parse(localStorage.getItem(POS_KEY) || 'null')); } catch (_) { /* ignore */ }
  let boardDrag = null;
  barEl.addEventListener('pointerdown', (e) => {
    if (e.button !== undefined && e.button !== 0) return;
    if (e.target.closest('button')) return;
    const r = wrapEl.getBoundingClientRect();
    boardDrag = { dx: e.clientX - r.left, dy: e.clientY - r.top };
    wrapEl.classList.add('is-dragging');
    try { barEl.setPointerCapture(e.pointerId); } catch (_) { /* noop */ }
    e.preventDefault();
  });
  barEl.addEventListener('pointermove', (e) => {
    if (!boardDrag) return;
    const p = clampPos(e.clientX - boardDrag.dx, e.clientY - boardDrag.dy);
    wrapEl.style.right = 'auto';
    wrapEl.style.bottom = 'auto';
    wrapEl.style.left = p.left + 'px';
    wrapEl.style.top = p.top + 'px';
  });
  function endBoardDrag(e) {
    if (!boardDrag) return;
    boardDrag = null;
    wrapEl.classList.remove('is-dragging');
    try { barEl.releasePointerCapture(e.pointerId); } catch (_) { /* noop */ }
    try {
      localStorage.setItem(POS_KEY, JSON.stringify({
        left: parseInt(wrapEl.style.left, 10) || 0,
        top: parseInt(wrapEl.style.top, 10) || 0,
      }));
    } catch (_) { /* ignore */ }
  }
  barEl.addEventListener('pointerup', endBoardDrag);
  barEl.addEventListener('pointercancel', endBoardDrag);
  barEl.addEventListener('dblclick', (e) => {
    if (e.target.closest('button')) return;
    try { localStorage.removeItem(POS_KEY); } catch (_) { /* ignore */ }
    applyPos(null);
  });
  window.addEventListener('resize', () => {
    if (wrapEl.style.left || wrapEl.style.top) {
      applyPos({ left: parseInt(wrapEl.style.left, 10), top: parseInt(wrapEl.style.top, 10) });
    }
  });
  barEl.title = '拖动标题栏移动批注板；双击复位到右下角';

  const outline = document.createElement('div');
  outline.className = 'outline';
  outline.style.display = 'none';
  // 必须放在 shadow root 内：`.outline` 的 CSS 只定义在 shadow 的 <style> 里。
  // 之前 append 到 document.body ⇒ 样式不生效，outline 变成普通块级元素，
  // 每次 hover 都把页面撑高/下移，严重时整窗黑屏。
  root.appendChild(outline);

  // 自愈：若页面框架重写 body/documentElement 把宿主摘掉，自动挂回。
  function ensureMounted() {
    if (!host.isConnected) (document.body || document.documentElement).appendChild(host);
    if (!outline.isConnected) root.appendChild(outline);
  }
  try {
    new MutationObserver(ensureMounted).observe(document.documentElement, { childList: true, subtree: true });
  } catch (_) { /* noop */ }
  setInterval(ensureMounted, 1500);
  // 图谱会平移/缩放到力收敛；批注标记按 world_point 跟随重算。
  setInterval(scheduleMarkers, 300);

  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // 2026-11-15（人）：批注板必须能定位画布里的图谱节点。
  // canvas 不是 DOM 节点树，只能借助 MemoriaApp 的 renderer 做 screen → world → hitTest，
  // 并把 node_id / world_point / camera 一起写进批注，后续才能精确复现。
  function graphCaptureAt(e) {
    const el = e && e.target;
    if (!el || String(el.tagName || "").toLowerCase() !== "canvas") return null;
    const app = window.MemoriaApp;
    const renderer = app && app.state && app.state.graphMultilevel
      && app.state.graphMultilevel.mounted && app.state.graphMultilevel.mounted.renderer;
    if (!renderer || !renderer._scene || typeof renderer._screenToWorld !== "function") return null;
    const rect = el.getBoundingClientRect();
    const canvasPoint = {
      x: Number(e.clientX) - rect.left,
      y: Number(e.clientY) - rect.top,
    };
    const world = renderer._screenToWorld(canvasPoint.x, canvasPoint.y);
    const hit = typeof renderer._scene.pick === "function" ? renderer._scene.pick(world.x, world.y) : null;
    const drill = app.state.graphMultilevel.drill;
    const stack = drill && Array.isArray(drill.stack) ? drill.stack : [];
    return {
      node_id: hit ? String(hit.id) : null,
      node_kind: hit ? String(hit.kind || hit.drawKind || "") : null,
      node_label: hit ? String(hit.label || "") : null,
      station: stack.map((entry) => String(entry && entry.title || "")),
      canvas_point: canvasPoint,
      world_point: { x: world.x, y: world.y },
      camera: renderer._camera ? { ...renderer._camera } : null,
      canvas_rect: { left: rect.left, top: rect.top, width: rect.width, height: rect.height },
    };
  }
  function selectorOf(el) {    if (!(el instanceof Element)) return '';
    if (el.id) return '#' + CSS.escape(el.id);
    const parts = [];
    let cur = el;
    while (cur && cur.nodeType === 1 && parts.length < 6) {
      let part = cur.tagName.toLowerCase();
      if (cur.classList.length) part += '.' + [...cur.classList].slice(0, 3).map((c) => CSS.escape(c)).join('.');
      const parent = cur.parentElement;
      if (parent) {
        const same = [...parent.children].filter((x) => x.tagName === cur.tagName);
        if (same.length > 1) part += ':nth-of-type(' + (same.indexOf(cur) + 1) + ')';
      }
      parts.unshift(part);
      cur = parent;
    }
    return parts.join(' > ');
  }
  function showOutline(el) {
    if (!el || !(el instanceof Element)) { outline.style.display = 'none'; return; }
    const r = el.getBoundingClientRect();
    Object.assign(outline.style, { display: 'block', left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px' });
  }
  // 批注写入后端（KB/.memoria/dev-annotations.jsonl），不再依赖手动导出。
  function backendApi() {
    return (globalThis.MemoriaBridge && globalThis.MemoriaBridge.api && globalThis.MemoriaBridge.api())
      || (globalThis.pywebview && globalThis.pywebview.api)
      || null;
  }
  function persist() {
    // 先做本地保存：只写可 JSON 序列化字段，避免 DOM Element 进入 localStorage。
    let clean = [];
    try {
      clean = stripAnnotatorEls(state.items);
      localStorage.setItem(KEY, JSON.stringify(clean));
    } catch (err) {
      console.warn('[annotator] local persist failed', err);
    }
    // 再写后端：任何 bridge/RPC 同步抛错或 Promise reject 都不得阻断保存 UI。
    const a = backendApi();
    if (a && typeof a.dev_annotation_write === 'function') {
      try {
        Promise.resolve(a.dev_annotation_write(clean)).catch((err) => {
          console.warn('[annotator] backend annotation write rejected', err);
        });
      } catch (err) {
        console.warn('[annotator] backend annotation write failed', err);
      }
    }
  }
  async function loadBackendAnnotations() {
    const a = backendApi();
    if (!a || typeof a.dev_annotation_load !== 'function') return;
    try {
      const rows = await a.dev_annotation_load();
      if (Array.isArray(rows) && rows.length) {
        state.items = rows.map((x) => ({ ...x, type: x.type || 'point' }));
        renderList();
      }
    } catch (_) { /* 后端不可用时继续用 localStorage */ }
  }
  function renderCount() { $('#count').textContent = String(state.items.length); }
  function renderList() {
    $('#list').innerHTML = state.items.map((a, i) => {
      const traj = a.type === 'trajectory';
      const label = traj ? `轨迹（${(a.points || []).length} 点）` : String(a.selector || '');
      return `
      <div class="item" data-id="${esc(a.id)}">
        <div class="k">#${i + 1} <span class="type${traj ? ' traj' : ''}">${traj ? '轨迹' : '点选'}</span>${esc(label).slice(0, 90)}</div>
        <div class="n">${esc(a.note || a.text || '').slice(0, 160)}</div>
        <div class="ops"><button data-act="edit" data-id="${esc(a.id)}">编辑</button><button data-act="del" data-id="${esc(a.id)}" class="danger">删除</button></div>
      </div>
    `; }).join('') || '<div class="hint">还没有批注。</div>';
    renderCount();
    renderMarkers();
  }
  function targetOf(item) {
    try { return item.selector ? document.querySelector(item.selector) : null; } catch (_) { return null; }
  }
  let markerRaf = 0;
  function graphMarkerPos(item) {
    const g = item && item.graph;
    if (!g || !g.world_point) return null;
    const el = targetOf(item);
    const app = window.MemoriaApp;
    const renderer = app && app.state && app.state.graphMultilevel
      && app.state.graphMultilevel.mounted && app.state.graphMultilevel.mounted.renderer;
    if (!el || !renderer || typeof renderer._worldToScreen !== "function") return null;
    const rect = el.getBoundingClientRect();
    const screen = renderer._worldToScreen(Number(g.world_point.x), Number(g.world_point.y));
    return {
      left: Math.max(0, Math.min(window.innerWidth - 20, rect.left + screen.x)),
      top: Math.max(0, Math.min(window.innerHeight - 20, rect.top + screen.y)),
    };
  }
  function renderMarkers() {
    markerRaf = 0;
    const layer = $('#markers');
    layer.innerHTML = '';
    const addMarker = (anchor, label, cls, title, itemId) => {
      const el = targetOf(anchor);
      if (!el) return;
      const r = el.getBoundingClientRect();
      if (!r.width && !r.height) return;
      const m = document.createElement('button');
      m.className = `marker ${cls}`;
      m.textContent = label;
      m.title = title;
      const graphPos = graphMarkerPos(anchor);
      m.style.left = (graphPos ? graphPos.left : Math.max(0, Math.min(window.innerWidth - 20, r.right - 9))) + 'px';
      m.style.top = (graphPos ? graphPos.top : Math.max(0, Math.min(window.innerHeight - 20, r.top - 9))) + 'px';
      m.addEventListener('click', (e) => { e.preventDefault(); e.stopPropagation(); editItem(itemId); });
      layer.appendChild(m);
    };
    state.items.forEach((item, i) => {
      const title = item.graph
        ? `${item.graph.node_id || 'canvas'}${item.graph.node_label ? ' · ' + item.graph.node_label : ''}\n${item.note || item.text || ''}`
        : (item.note || item.text || item.selector || '');
      if (item.type === 'trajectory') {
        (item.points || []).forEach((p, j) => {
          const pt = p.graph
            ? `${p.graph.node_id || 'canvas'}${p.graph.node_label ? ' · ' + p.graph.node_label : ''}`
            : String(p.selector || '');
          addMarker(p, `${i + 1}.${j + 1}`, 'traj', `轨迹 #${i + 1} · ${j + 1}\n${pt}\n${item.note || ''}`, item.id);
        });
        return;
      }
      addMarker(item, String(i + 1), '', title, item.id);
    });
  }
  function scheduleMarkers() {
    if (markerRaf) return;
    markerRaf = requestAnimationFrame(renderMarkers);
  }
  function openEditor(pending) {
    const g = pending.graph;
    const graphMeta = g
      ? `\nnode: ${g.node_id || '(canvas)'}${g.node_label ? ' · ' + g.node_label : ''}`
        + (g.station && g.station.length ? `\nstation: ${g.station.join(' / ')}` : '')
      : '';
    $('#meta').textContent = `${pending.selector}${graphMeta}\n${pending.url || ''}`;
    $('#selector').value = pending.selector || '';
    $('#text').value = pending.text || '';
    $('#note').value = pending.note || '';
    panel.classList.add('open');
    showOutline(pending.el || targetOf(pending));
  }
  function editItem(id) {
    const item = state.items.find((x) => String(x.id) === String(id));
    if (!item) return;
    state.editingId = item.id;
    state.pending = {
      el: targetOf(item), type: item.type || 'point', points: item.points || null,
      selector: item.selector, text: item.text, note: item.note,
      rect: item.rect, url: item.url, graph: item.graph || null,
    };
    openEditor(state.pending);
    setActive(false);
  }
  function closeEditor() {
    state.pending = null;
    state.editingId = null;
    panel.classList.remove('open');
    showOutline(null);
  }
  // 2026-11-24：listbtn 此前只有 DOM 没有 click 监听，点击无反应。
  // 只切换 shadow 内 panel；按钮在 host 内，不会被 beginCapture 的点选 capture 拦住。
  function toggleListPanel() {
    if (panel.classList.contains('open')) {
      closeEditor();
      return;
    }
    if (!state.pending) {
      $('#meta').textContent = '全部批注';
      $('#selector').value = '';
      $('#text').value = '';
      $('#note').value = '';
    }
    panel.classList.add('open');
    renderList();
    const list = $('#list');
    // WebView2/Chromium 正常支持；不支持时退化为 panel 内滚动，绝不阻断展开。
    try {
      list.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    } catch (_) {
      try { panel.scrollTop = panel.scrollHeight; } catch (_) { /* noop */ }
    }
  }
  function updateModeButtons() {
    const trajCount = (state.trajectory || []).length;
    $('#toggle').textContent = state.mode === 'point' ? '点选中…（Esc 退出）' : '开始点选';
    $('#toggle').classList.toggle('primary', state.mode !== 'point');
    $('#traj').textContent = state.mode === 'trajectory' ? `完成轨迹（${trajCount}）` : '轨迹记录';
    $('#traj').classList.toggle('primary', state.mode === 'trajectory');
  }
  function setMode(mode) {
    state.mode = mode;
    state.active = mode !== 'off';
    if (mode !== 'trajectory') state.trajectory = null;
    updateModeButtons();
    if (!state.active) showOutline(null);
  }
  function setActive(on) { setMode(on ? 'point' : 'off'); }
  function startTrajectory() {
    state.trajectory = [];
    setMode('trajectory');
  }
  function finishTrajectory() {
    const points = state.trajectory || [];
    if (!points.length) { setMode('off'); return; }
    const first = points[0];
    state.editingId = null;
    setMode('off');
    state.pending = {
      type: 'trajectory',
      points,
      el: targetOf(first),
      selector: `轨迹（${points.length} 点）`,
      text: '',
      note: '',
      rect: first.rect || null,
      url: first.url || location.href,
      graph: first.graph || null,
    };
    openEditor(state.pending);
  }
  function beginCapture(e) {
    if (state.mode === 'off') return;
    const el = e.target;
    if (!el || e.composedPath().includes(host)) return;
    state.editingId = null;
    const point = {
      el, selector: selectorOf(el), text: (el.innerText || el.textContent || '').trim().slice(0, 500),
      rect: el.getBoundingClientRect().toJSON(), url: location.href, graph: graphCaptureAt(e),
      tag: String(el.tagName || '').toLowerCase(),
    };
    if (state.mode === 'trajectory') {
      // 轨迹模式只“旁路记录”，不吞掉事件：图谱点击/导航/小窗等交互照常发生。
      if (!state.trajectory) state.trajectory = [];
      state.trajectory.push(point);
      updateModeButtons();
      showOutline(el);
      return;
    }
    // 点选模式是模态拾取：吞掉事件，避免触发底层交互。
    e.preventDefault();
    e.stopPropagation();
    state.pending = { type: 'point', points: null, ...point };
    openEditor(state.pending);
    setMode('off');
  }
  function save() {
    if (!state.pending) return;
    const rec = {
      id: state.editingId || ('ann-' + Date.now().toString(36)),
      ts: new Date().toISOString(),
      url: state.pending.url || location.href,
      type: state.pending.type === 'trajectory' ? 'trajectory' : 'point',
      points: state.pending.type === 'trajectory' ? (state.pending.points || []) : null,
      selector: ($('#selector').value || state.pending.selector).trim(),
      tag: (state.pending.el || targetOf(state.pending))?.tagName?.toLowerCase() || '',
      text: ($('#text').value || '').trim(),
      note: ($('#note').value || '').trim(),
      rect: state.pending.rect || null,
      graph: state.pending.graph || null,
    };
    const idx = state.items.findIndex((x) => String(x.id) === String(rec.id));
    if (idx >= 0) state.items[idx] = rec; else state.items.push(rec);
    try {
      persist();
    } catch (err) {
      // 后端/序列化异常绝不能阻断 editor 关闭与列表刷新。
      console.warn('[annotator] persist failed; keep local save path', err);
    }
    closeEditor();
    renderList();
  }
  function removeItem(id) {
    const idx = state.items.findIndex((x) => String(x.id) === String(id));
    if (idx < 0) return;
    state.items.splice(idx, 1);
    persist();
    if (state.editingId === id) closeEditor();
    renderList();
  }
  function exportBody() {
    return state.items.map((x) => JSON.stringify(x)).join('\n') + (state.items.length ? '\n' : '');
  }
  function showExport() {
    $('#exporttext').value = exportBody() || '# no annotations yet\n';
    $('#exportbox').classList.add('open');
    $('#exporttext').focus();
    $('#exporttext').select();
  }
  function downloadExport() {
    const body = exportBody();
    const blob = new Blob([body], { type: 'application/x-ndjson' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'memoria-annotations.jsonl';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  async function copyExport() {
    const text = $('#exporttext').value;
    try {
      await navigator.clipboard.writeText(text);
      $('#copyexport').textContent = '已复制 ✓';
      setTimeout(() => { $('#copyexport').textContent = '复制到剪贴板'; }, 1500);
    } catch (e) {
      $('#exporttext').focus();
      $('#exporttext').select();
      document.execCommand('copy');
      $('#copyexport').textContent = '已复制 ✓';
      setTimeout(() => { $('#copyexport').textContent = '复制到剪贴板'; }, 1500);
    }
  }
  document.addEventListener('click', beginCapture, true);
  document.addEventListener('mousemove', (e) => { if (state.active) showOutline(e.target); }, true);
  document.addEventListener('keydown', (e) => {
    if (e.altKey && e.shiftKey && e.code === 'KeyA') { e.preventDefault(); setMode(state.mode === 'point' ? 'off' : 'point'); }
    if (e.altKey && e.shiftKey && e.code === 'KeyT') {
      e.preventDefault();
      if (state.mode === 'trajectory') finishTrajectory(); else startTrajectory();
    }
    if (e.key === 'Escape') { setMode('off'); closeEditor(); }
  }, true);
  document.addEventListener('scroll', scheduleMarkers, true);
  window.addEventListener('resize', scheduleMarkers);
  $('#toggle').addEventListener('click', () => setMode(state.mode === 'point' ? 'off' : 'point'));
  $('#traj').addEventListener('click', () => { if (state.mode === 'trajectory') finishTrajectory(); else startTrajectory(); });
  $('#listbtn').addEventListener('click', (e) => {
    e.preventDefault();
    e.stopPropagation();
    toggleListPanel();
  });
  $('#export')?.addEventListener('click', showExport);
  $('#copyexport').addEventListener('click', copyExport);
  $('#downloadexport').addEventListener('click', downloadExport);
  $('#closeexport').addEventListener('click', () => $('#exportbox').classList.remove('open'));
  $('#close').addEventListener('click', () => host.remove());
  $('#cancel').addEventListener('click', closeEditor);
  $('#delete').addEventListener('click', () => { if (state.editingId) removeItem(state.editingId); });
  $('#save').addEventListener('click', save);
  $('#list').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-act]');
    if (!btn) return;
    e.preventDefault();
    e.stopPropagation();
    if (btn.dataset.act === 'edit') editItem(btn.dataset.id);
    else if (btn.dataset.act === 'del') removeItem(btn.dataset.id);
  });
  renderList();
  updateModeButtons();
  loadBackendAnnotations();
  window.__MEMORIA_ANNOTATOR__ = {
    toggle: () => setMode(state.mode === 'point' ? 'off' : 'point'),
    toggleTrajectory: () => { if (state.mode === 'trajectory') finishTrajectory(); else startTrajectory(); },
    items: () => state.items.slice(),
    graphAt: graphCaptureAt,
    ensureMounted,
  };
})();
