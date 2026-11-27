/**
 * task-391 机检：RenderScene / RenderNode（Node，无 DOM）。
 *
 * 覆盖人的验收：
 *   1. 唯一节点与位置事实源（一个 Map；sync 保位；不再有 _positions/_auxPositions 双源）；
 *   2. 所有节点同一命中入口 pick()（KP / 折叠簇 / 背景幽灵）；
 *   3. 同一拖拽入口 beginDrag/dragTo/endDrag（三种 kind 走同一条路）；
 *   4. 同一力循环 stepForce（拖 KP 簇动、拖簇 KP 动，双向真实响应）；
 *   5. 单绘制入口 draw()（按 drawKind 分派策略）；
 *   6. Renderer2D 真实接线：折叠组/幽灵命中、拖拽、单 canvas。
 *
 * 运行：node tests/graph/render/render_scene.test.js
 */
"use strict";
const fs = require("fs");
const path = require("path");
const assert = require("assert");

const ROOT = path.resolve(__dirname, "../../..");
const JS = path.join(ROOT, "src/memoria/ui/static/app/js/graph-multilevel");
const Adapter = require(path.join(JS, "renderer-adapter.js"));
const SceneModule = require(path.join(JS, "render-scene.js"));
const DEMO = JSON.parse(fs.readFileSync(path.join(ROOT, "tests/graph/ui/fixtures/demo-p0-vm.json"), "utf8"));

const results = [];
function check(name, fn) {
  try {
    fn();
    results.push({ name, ok: true });
  } catch (err) {
    results.push({ name, ok: false, error: String((err && err.stack) || err) });
    throw err;
  }
}

function makeCtx() {
  const ctx = {
    calls: 0,
    fillStyles: [],
    strokeStyles: [],
    fonts: [],
    strokeAlphas: [],
    lines: [],
    strokes: [],
    _alpha: 1,
    _dash: [],
    _mx: 0,
    _my: 0,
    font: "10px sans-serif",
    globalAlpha: 1,
    clearRect() { this.calls += 1; },
    fillRect() { this.calls += 1; this.fillStyles.push(this.fillStyle); },
    beginPath() { this.calls += 1; this._lx = null; this._ly = null; },
    closePath() {},
    moveTo(x, y) { this._mx = x; this._my = y; },
    lineTo(x, y) {
      this._lx = x;
      this._ly = y;
      this.lines.push({
        from: { x: this._mx, y: this._my },
        to: { x, y },
        dash: this._dash.slice(),
        strokeStyle: this.strokeStyle,
        lineWidth: this.lineWidth,
      });
    },
    arc() {},
    rect() {},
    roundRect() {},
    save() {},
    restore() {},
    translate() {},
    scale() {},
    setLineDash(arr) { this._dash = Array.isArray(arr) ? arr.slice() : []; },
    stroke() {
      this.calls += 1;
      this.strokeStyles.push(this.strokeStyle);
      this.strokes.push({
        dash: this._dash.slice(),
        strokeStyle: this.strokeStyle,
        lineWidth: this.lineWidth,
        alpha: this.globalAlpha,
        from: { x: this._mx, y: this._my },
        to: this._lx == null ? null : { x: this._lx, y: this._ly },
      });
    },
    fill() { this.calls += 1; this.fillStyles.push(this.fillStyle); },
    fillText() { this.calls += 1; this.fonts.push(this.font); },
    strokeText() { this.calls += 1; },
    measureText(t) { return { width: String(t).length * 6 }; },
    createRadialGradient() { return { addColorStop() {} }; },
  };
  return ctx;
}

function makeHost() {
  const host = {
    createCount: 0,
    createCanvas(w, h) {
      this.createCount += 1;
      const canvas = {
        width: w | 0,
        height: h | 0,
        getBoundingClientRect: () => ({ left: 0, top: 0, width: w, height: h }),
        style: {},
        setAttribute() {},
      };
      return { canvas, ctx: makeCtx() };
    },
    append() {},
    remove() {},
    on() {},
    off() {},
    rect: () => ({ left: 0, top: 0, width: 325, height: 520 }),
    dpr: () => 1,
  };
  return host;
}

function container() {
  return { clientWidth: 325, clientHeight: 520, getBoundingClientRect: () => ({ left: 0, top: 0, width: 325, height: 520 }) };
}

function vmOf(nodes) {
  return { view_model_id: "vm_scene", nodes, edges: [] };
}

function kp(id, extra) {
  return { id, kind: "kp", label: id, role: "member", presence: "shown", ...(extra || {}) };
}

const LAYOUT = {
  positions: new Map([['a', { x: 100, y: 100 }], ['b', { x: 240, y: 100 }]]),
  radiusById: new Map(),
};

function makeScene(extra) {
  const scene = new Adapter.RenderScene();
  scene.setPainters({
    kp: extra && extra.paintKp,
    cluster: extra && extra.paintCluster,
    group: extra && extra.paintCluster,
    ghost: extra && extra.paintGhost,
  });
  return scene;
}

function run() {
  // ── 1. RenderNode 几何 / pin / 命中 ─────────────────────────────────
  check("render_node_geometry_pin_hit", () => {
    const node = new Adapter.RenderNode({ id: "a", kind: "kp", x: 10, y: 20, radius: 8, label: "A" });
    assert.strictEqual(node.id, "a");
    assert.strictEqual(node.shape, "circle");
    assert.deepStrictEqual(node.position, { x: 10, y: 20 });
    node.moveTo(30, 40);
    assert.deepStrictEqual(node.position, { x: 30, y: 40 });
    assert.strictEqual(node.hitTest(30, 40), true);
    assert.strictEqual(node.hitTest(30 + 8 + 6, 40), true, "边界含 6px slack 应命中");
    assert.strictEqual(node.hitTest(30 + 8 + 7, 40), false, "超出 slack 不应命中");
    node.pin();
    assert.strictEqual(node.fixed, true);
    assert.deepStrictEqual(node.anchor, { x: 30, y: 40 });
    node.moveTo(1, 2); // 拖拽期间允许移动，但仍是 fixed
    assert.deepStrictEqual(node.anchor, { x: 30, y: 40 }, "pin 锚点不应随拖拽变化");
    node.release();
    assert.strictEqual(node.fixed, false);
    assert.strictEqual(node.anchor, null);
    // 六边形 shape 由 spec 决定（簇/幽灵）
    assert.strictEqual(new Adapter.RenderNode({ id: "g", kind: "ghost" }).shape, "hexagon");
  });

  // ── 2. 同一受力/积分入口：fixed 不动，自由节点按力移动 ──────────────
  check("render_node_force_integrate", () => {
    const free = new Adapter.RenderNode({ id: "a", kind: "kp", x: 100, y: 100, radius: 6 });
    free.applyForce(12, 0);
    const step = free.integrate({ force: undefined, alpha: 1, pad: 10, width: 400, height: 400 });
    assert.ok(step > 0, "受力后应有位移");
    assert.ok(free.x > 100, "正向力应向右移动");
    const fixed = new Adapter.RenderNode({ id: "b", kind: "kp", x: 50, y: 50, radius: 6 });
    fixed.pin();
    fixed.applyForce(999, 999);
    const s2 = fixed.integrate({ alpha: 1, pad: 10, width: 400, height: 400 });
    assert.strictEqual(s2, 0);
    assert.deepStrictEqual(fixed.position, { x: 50, y: 50 }, "fixed 节点不应被积分移动");
  });

  // ── 3. sync：唯一节点 Map、KP/簇/幽灵同池、重同步保位 ───────────────
  check("scene_sync_single_node_store_and_keeps_positions", () => {
    const scene = makeScene();
    const vm = vmOf([kp("a"), kp("b")]);
    const groups = [{ group_id: "g1", member_ids: ["a"], file: "ch1.md", presentation_only: true }];
    const stats = scene.sync({ layout: LAYOUT,
      vm,
      groups,
      collapsedGroups: new Set(["g1"]),
      hiddenIds: new Set([]),
      background: { targetId: "b", x: 40, y: 60, radius: 20, label: "上一站" },
    });
    assert.ok(stats.created >= 4, `应建立 kp a/b + 折叠簇 + 幽灵：${JSON.stringify(stats)}`);
    assert.ok(scene.has("a") && scene.has("b"));
    assert.ok(scene.has("group:g1"), "折叠组应投影成 cluster 节点");
    assert.ok(scene.has("ghost:A"), "背景幽灵应进入同一 nodes Map");
    assert.strictEqual(scene.get("group:g1").kind, "cluster");
    assert.strictEqual(scene.get("group:g1").hitPolicy, "drill");
    assert.strictEqual(scene.get("ghost:A").layer, "background");
    assert.strictEqual(scene.get("a").hitPolicy, "select");
    // 会话内保位：重同步不重置已有节点位置
    scene.get("a").moveTo(123, 45);
    scene.sync({ layout: LAYOUT, vm, groups, collapsedGroups: new Set(["g1"]), background: null });
    assert.deepStrictEqual(scene.get("a").position, { x: 123, y: 45 }, "sync 不应重置已有位置");
    assert.ok(!scene.has("ghost:A"), "清除 background 后幽灵节点应被移除");
  });

  // ── 4. 同一命中入口 pick()：三种 kind 均可命中 ───────────────────────
  check("scene_pick_all_node_kinds", () => {
    const scene = makeScene();
    scene.sync({ layout: LAYOUT,
      vm: vmOf([kp("a"), kp("b")]),
      groups: [{ group_id: "g1", member_ids: ["a"] }],
      collapsedGroups: new Set(["g1"]),
      background: { targetId: "b", x: 300, y: 400, radius: 20, label: "A" },
    });
    scene.get("a").moveTo(100, 100);
    scene.get("b").moveTo(200, 200);
    scene.get("group:g1").moveTo(150, 150);
    scene.get("ghost:A").moveTo(300, 400);
    assert.strictEqual(scene.pick(100, 100).id, "a", "KP 命中");
    assert.strictEqual(scene.pick(200, 200).id, "b", "KP 命中");
    assert.strictEqual(scene.pick(150, 150).id, "group:g1", "折叠簇命中");
    assert.strictEqual(scene.pick(300, 400).id, "ghost:A", "幽灵命中");
    assert.strictEqual(scene.pick(5, 5), null, "空白不应命中");
  });

  // ── 5. 同一拖拽入口：beginDrag/dragTo/endDrag 对三种 kind 一致 ───────
  check("scene_unified_drag_entry_for_all_kinds", () => {
    const scene = makeScene();
    scene.sync({ layout: LAYOUT,
      vm: vmOf([kp("a"), kp("b")]),
      groups: [{ group_id: "g1", member_ids: ["a"] }],
      collapsedGroups: new Set(["g1"]),
      background: { targetId: "b", x: 300, y: 400, radius: 20, label: "A" },
    });
    for (const id of ["a", "group:g1", "ghost:A"]) {
      const node = scene.beginDrag(id);
      assert.ok(node, `${id} beginDrag 应返回节点`);
      assert.strictEqual(node.fixed, true, `${id} 拖拽应 pin`);
      scene.dragTo(id, 77, 88);
      assert.deepStrictEqual(scene.get(id).position, { x: 77, y: 88 }, `${id} 拖拽应走同一位置 store`);
      scene.endDrag(id);
      assert.strictEqual(scene.get(id).fixed, false, `${id} 松手应 release`);
    }
  });

  // ── 6. 同一力循环：拖 KP 簇动、拖簇 KP 动（真实双向）─────────────────
  check("force_is_bilateral_kp_and_cluster", () => {
    const scene = makeScene();
    scene.sync({ layout: LAYOUT,
      vm: vmOf([kp("a"), kp("b")]),
      groups: [{ group_id: "g1", member_ids: ["a"] }],
      collapsedGroups: new Set(["g1"]),
    });
    scene.get("a").moveTo(100, 100);
    scene.get("b").moveTo(240, 100);
    scene.get("group:g1").moveTo(170, 100);
    const state = scene.buildForceState({ width: 325, height: 520 });

    // ① 拖 KP（pin a）⇒ 簇 b 与 group 应受力移动
    scene.beginDrag("a");
    const bBefore = { ...scene.get("b").position };
    const clusterBefore = { ...scene.get("group:g1").position };
    for (let i = 0; i < 8; i += 1) scene.stepForce(state);
    assert.deepStrictEqual(scene.get("a").position, { x: 100, y: 100 }, "pin 的 KP 不应移动");
    const bMoved = Math.hypot(scene.get("b").x - bBefore.x, scene.get("b").y - bBefore.y);
    const clusterMoved = Math.hypot(scene.get("group:g1").x - clusterBefore.x, scene.get("group:g1").y - clusterBefore.y);
    assert.ok(bMoved > 0.01, "拖 KP 时其他 KP 应受力移动");
    assert.ok(clusterMoved > 0.01, "拖 KP 时折叠簇应受力移动（同一力循环）");
    scene.endDrag("a");

    // ② 拖簇（pin group）⇒ KP 应受力移动
    scene.beginDrag("group:g1");
    const kpBefore = { ...scene.get("b").position };
    for (let i = 0; i < 8; i += 1) scene.stepForce(state);
    const kpMoved = Math.hypot(scene.get("b").x - kpBefore.x, scene.get("b").y - kpBefore.y);
    assert.ok(kpMoved > 0.01, "拖折叠簇时 KP 应受力移动（同一力循环）");
    scene.endDrag("group:g1");

    // ③ 幽灵也在同一循环里受力
    scene.sync({ layout: LAYOUT,
      vm: vmOf([kp("a"), kp("b")]),
      groups: [{ group_id: "g1", member_ids: ["a"] }],
      collapsedGroups: new Set(["g1"]),
      background: { targetId: "b", x: 40, y: 460, radius: 20, label: "A" },
    });
    scene.get("ghost:A").moveTo(40, 460);
    const ghostBefore = { ...scene.get("ghost:A").position };
    for (let i = 0; i < 8; i += 1) scene.stepForce(state);
    const ghostMoved = Math.hypot(scene.get("ghost:A").x - ghostBefore.x, scene.get("ghost:A").y - ghostBefore.y);
    assert.ok(ghostMoved > 0.01, "背景幽灵应参与同一力循环");
  });

  // ── 7. 单绘制入口：三种 kind 全部经 scene.draw → RenderNode.draw ─────
  check("single_draw_entry_covers_all_kinds", () => {
    const painted = [];
    const painters = {
      kp: (ctx, node) => { painted.push(node.id); },
      cluster: (ctx, node) => { painted.push(node.id); },
      group: (ctx, node) => { painted.push(node.id); },
      ghost: (ctx, node) => { painted.push(node.id); },
    };
    const scene = new Adapter.RenderScene({ painters });
    scene.sync({ layout: LAYOUT,
      vm: vmOf([kp("a"), kp("b")]),
      groups: [{ group_id: "g1", member_ids: ["a"] }],
      collapsedGroups: new Set(["g1"]),
      background: { targetId: "b", x: 300, y: 400, radius: 20, label: "A" },
    });
    const view = { painters, calls: { nodes: 0 } };
    const count = scene.draw(makeCtx(), view);
    assert.strictEqual(count, scene.size(), "每个节点都应经同一 draw 入口绘制");
    for (const id of ["a", "b", "group:g1", "ghost:A"]) assert.ok(painted.includes(id), `${id} 未经 scene.draw 绘制`);
    // layer 过滤：背景层只画幽灵
    painted.length = 0;
    scene.draw(makeCtx(), view, "background");
    assert.deepStrictEqual(painted, ["ghost:A"]);
    // 未注册策略不画（但节点仍在场，失败可诊断）
    const bare = new Adapter.RenderScene();
    bare.sync({ vm: vmOf([kp("x")]) });
    assert.strictEqual(bare.draw(makeCtx(), { painters: {}, calls: {} }), 0);
  });

  // ── 8. 源码静态：双位置源 / 外挂力 / 旧命中分支已删除 ────────────────
  check("source_has_no_legacy_position_or_branch_duplicates", () => {
    const src = fs.readFileSync(path.join(JS, "renderer-adapter.js"), "utf8")
      .split("\n")
      .filter((line) => !/^\s*(\*|\/\/)/.test(line))
      .join("\n");
    assert.ok(!src.includes("this._positions"), "renderer-adapter 仍持有 _positions 第二位置源");
    assert.ok(!src.includes("this._auxPositions"), "renderer-adapter 仍持有 _auxPositions 第二位置源");
    assert.ok(!src.includes("extraBodies"), "renderer-adapter 仍有 extraBodies 外挂力环");
    assert.ok(!/\._pickNode\s*\(/.test(src), "旧 _pickNode 命中分支未删除");
    assert.ok(!/\._pickRenderNode\s*\(/.test(src), "旧 _pickRenderNode 命中分支未删除");
    assert.ok(!/\._composeRenderNodes\s*\(/.test(src), "旧 _composeRenderNodes 临时模型未删除");
    const sceneSrc = fs.readFileSync(path.join(JS, "render-scene.js"), "utf8");
    assert.ok(sceneSrc.includes("class RenderNode"), "缺少 RenderNode 类");
    assert.ok(sceneSrc.includes("class RenderScene"), "缺少 RenderScene 类");
    assert.ok(sceneSrc.includes("stepForce("), "缺少唯一力循环 stepForce");
    assert.ok(sceneSrc.includes("beginDrag("), "缺少统一拖拽入口 beginDrag");
    assert.ok(sceneSrc.includes("pick("), "缺少统一命中入口 pick");
    assert.ok(sceneSrc.includes("draw("), "缺少统一绘制入口 draw");
  });

  // ── 9. Renderer2D 真实接线：折叠簇 / 幽灵命中（同一 scene.pick）──────
  check("renderer_wires_cluster_and_ghost_through_scene", () => {
    const host = makeHost();
    const r = new Adapter.Renderer2D(container(), { host, presentation: DEMO.presentation, animateForce: false });
    r.render(container(), DEMO.vm);
    assert.strictEqual(host.createCount, 1, "必须只有一张画布");
    const group = r.getGroups()[0];
    r.toggleGroup(group.group_id);
    const cluster = r.getNode(`group:${group.group_id}`);
    assert.ok(cluster, "折叠组未进入 RenderScene");
    let clicked = null;
    r.on("groupClick", (p) => { clicked = p; });
    const res = r.handlePointClick(cluster.x, cluster.y);
    assert.strictEqual(res.type, "groupClick", `折叠簇命中走同一 scene.pick（实际 ${res.type}）`);
    assert.strictEqual(clicked.group_id, group.group_id);
    // 幽灵
    const hub = [...r.getPositions().keys()].find((id) => r.getNode(id).kind === "kp");
    const hubNode = r.getNode(hub);
    let ghostClicked = null;
    r.on("backgroundGhostClick", (p) => { ghostClicked = p; });
    r.setBackgroundGhost({ targetId: hub, x: hubNode.x - 120, y: hubNode.y - 100, radius: 20, label: "上一站 A" });
    const ghost = r.getNode("ghost:A");
    assert.ok(ghost, "背景幽灵未进入 RenderScene");
    assert.ok(ghost.layer === "background");
    const gres = r.handlePointClick(ghost.x, ghost.y);
    assert.strictEqual(gres.type, "backgroundGhostClick", "幽灵命中走同一 scene.pick");
    assert.strictEqual(ghostClicked.kind, "background-ghost");
    r.dispose();
  });

  // ── 10. Renderer2D 真实拖拽：拖 KP 簇动 / 拖簇 KP 动 ────────────────
  check("renderer_drag_kp_moves_cluster_and_drag_cluster_moves_kp", () => {
    const host = makeHost();
    const r = new Adapter.Renderer2D(container(), { host, presentation: DEMO.presentation, animateForce: false });
    r.render(container(), DEMO.vm);
    const group = r.getGroups()[0];
    r.toggleGroup(group.group_id);
    const clusterId = `group:${group.group_id}`;
    const cluster = r.getNode(clusterId);
    assert.ok(cluster, "折叠簇节点缺失");
    const kpId = DEMO.vm.nodes
      .filter((n) => n.presence === "shown" && n.kind === "kp")
      .map((n) => n.id)
      .find((id) => !group.member_ids.includes(id));
    assert.ok(kpId, "缺少可拖动 KP");
    const kp = r.getNode(kpId);

    // ① 拖 KP ⇒ 簇位置响应
    const clusterBefore = { ...cluster.position };
    r._onPointerDown({ clientX: kp.x, clientY: kp.y, button: 0, pointerId: 31, preventDefault() {} });
    r._onPointerMove({ clientX: kp.x + 40, clientY: kp.y + 22, button: 0, pointerId: 31, preventDefault() {} });
    r._onPointerUp({ clientX: kp.x + 40, clientY: kp.y + 22, button: 0, pointerId: 31, preventDefault() {} });
    const clusterAfter = r.getNode(clusterId).position;
    const movedByKp = Math.hypot(clusterAfter.x - clusterBefore.x, clusterAfter.y - clusterBefore.y);
    assert.ok(movedByKp > 0.01, `拖 KP 后折叠簇未响应（位移 ${movedByKp}）`);

    // ② 拖簇 ⇒ KP 位置响应
    const kpBefore = { ...r.getNode(kpId).position };
    const c2 = r.getNode(clusterId).position;
    r._onPointerDown({ clientX: c2.x, clientY: c2.y, button: 0, pointerId: 32, preventDefault() {} });
    r._onPointerMove({ clientX: c2.x + 36, clientY: c2.y - 24, button: 0, pointerId: 32, preventDefault() {} });
    r._onPointerUp({ clientX: c2.x + 36, clientY: c2.y - 24, button: 0, pointerId: 32, preventDefault() {} });
    const kpAfter = r.getNode(kpId).position;
    const movedByCluster = Math.hypot(kpAfter.x - kpBefore.x, kpAfter.y - kpBefore.y);
    assert.ok(movedByCluster > 0.01, `拖簇后 KP 未响应（位移 ${movedByCluster}）`);
    assert.strictEqual(host.createCount, 1, "全程必须只有一张画布");
    r.dispose();
  });

  // ── 11. task-391 收口：app.js 走 applyOverviewLayout；旧位置表别名彻底删除 ──
  check("app_js_uses_apply_overview_layout_and_no_positions_alias", () => {
    const adapterSrc = fs.readFileSync(path.join(JS, "renderer-adapter.js"), "utf8");
    const sceneSrc = fs.readFileSync(path.join(JS, "render-scene.js"), "utf8");
    const appSrc = fs.readFileSync(path.join(ROOT, "src/memoria/ui/static/app/js/app.js"), "utf8");
    for (const [name, src] of [
      ["renderer-adapter.js", adapterSrc],
      ["render-scene.js", sceneSrc],
      ["app.js", appSrc],
    ]) {
      assert.ok(!src.includes("_positions"), `${name} 仍出现旧位置表标识符（应归零）`);
    }
    assert.ok(appSrc.includes("renderer.applyOverviewLayout(positions)"), "app.js H 首屏未改调 applyOverviewLayout");
    assert.ok(adapterSrc.includes("applyOverviewLayout(positions, opts = {})"), "renderer 缺 applyOverviewLayout 入口");
  });

  check("renderer_apply_overview_layout_writes_grid_positions", () => {
    const host = makeHost();
    const box = container();
    const r = new Adapter.Renderer2D(box, { host, presentation: DEMO.presentation, animateForce: false });
    r.render(box, DEMO.vm);
    // H 首屏语义：先折叠顶层组（app.js multilevelCollapseTopGroups），再网格布局
    const groups = r.getGroups().filter((g) => !g.parent_id);
    assert.ok(groups.length >= 2, "fixture 顶层组不足");
    for (const g of groups) if (!r.isGroupCollapsed(g.group_id)) r.toggleGroup(g.group_id);
    const width = r._measureWidth();
    const height = r._measureHeight();
    const cols = width >= 240 ? 2 : 1;
    const rows = Math.ceil(groups.length / cols);
    const cw = width / cols;
    const ch = Math.min(100, (height - 100) / rows);
    const positions = new Map();
    const expected = new Map();
    groups.forEach((g, gi) => {
      const cx = cw * (gi % cols + 0.5);
      const cy = 90 + ch * (Math.floor(gi / cols) + 0.5);
      const members = g.member_ids || [];
      const rr = Math.max(14, Math.min(34, 8 + members.length * 0.7));
      members.forEach((id, i) => {
        const angle = (Math.PI * 2 * i) / Math.max(1, members.length) - Math.PI / 2;
        const p = { x: cx + Math.cos(angle) * rr, y: cy + Math.sin(angle) * rr };
        positions.set(String(id), p);
        expected.set(String(id), p);
      });
      positions.set(`group:${g.group_id}`, { x: cx, y: cy });
      expected.set(`group:${g.group_id}`, { x: cx, y: cy });
    });
    const existing = r.getPositions();
    for (const id of existing.keys()) {
      if (!positions.has(String(id))) positions.set(String(id), { x: width / 2, y: height - 50 });
    }
    r.applyOverviewLayout(positions);
    const got = r.getPositions();
    const hidden = r._hiddenMemberIds();
    let maxErr = 0;
    for (const [id, p] of expected) {
      const q = got.get(id);
      if (!q) {
        // 折叠组成员暂无节点：位置作为「待建位置」留给展开时消费（与原 app.js 语义一致）
        assert.ok(hidden.has(id), `applyOverviewLayout 后缺节点 ${id}`);
        continue;
      }
      maxErr = Math.max(maxErr, Math.hypot(q.x - p.x, q.y - p.y));
    }
    assert.ok(maxErr < 1e-9, `网格位置写入误差 ${maxErr}（应精确写入 RenderNode）`);
    assert.deepStrictEqual(r._camera, { x: 0, y: 0, scale: 1 }, "applyOverviewLayout 应重置相机");
    assert.strictEqual(r._userAdjusted, false);
    assert.strictEqual(host.createCount, 1, "applyOverviewLayout 不得新建第二张画布");
    assert.strictEqual(r._positions, undefined, "兼容别名必须已删除");
    r.dispose();
  });

  // ── 13. task-391 回归：ghost→target 跨层虚线（旧 _drawBackgroundGhost 样式）──────
  check("ghost_draws_cross_layer_connector_to_target", () => {
    const host = makeHost();
    const box = container();
    const r = new Adapter.Renderer2D(box, { host, presentation: DEMO.presentation, animateForce: false });
    r.render(box, DEMO.vm);
    const ids = [...r.getPositions().keys()];
    const targetId = ids.find((id) => r.getNode(id).kind === "kp");
    assert.ok(targetId, "fixture 缺 KP");
    const edgesBefore = r.lastRender.edges;
    const edgeListBefore = r._edgeList.length;
    r.setBackgroundGhost({ targetId, x: 40, y: 60, radius: 20, label: "A" });
    const ctx = r._ctx;
    ctx.lines.length = 0;
    ctx.strokes.length = 0;
    r._draw();
    const ghost = r.getNode("ghost:A");
    const target = r.getNode(targetId);
    assert.ok(ghost && target, "ghost/target 应同时存在");
    const connectors = ctx.strokes.filter(
      (s) => s.dash.length === 2 && s.dash[0] === 5 && s.dash[1] === 4
        && s.strokeStyle === "rgba(88,166,255,0.55)" && Math.abs(s.lineWidth - 1.4) < 1e-9
        && s.to
    );
    assert.strictEqual(connectors.length, 1, `应有且只有 1 条 ghost→target 虚线，实际 ${connectors.length}`);
    const c = connectors[0];
    assert.ok(Math.hypot(c.from.x - ghost.x, c.from.y - ghost.y) < 1e-6, "虚线起点应为 ghost 位置");
    assert.ok(Math.hypot(c.to.x - target.x, c.to.y - target.y) < 1e-6, "虚线终点应为 target 位置");
    // 不是数据边：不进 edge 统计、不新增边
    assert.strictEqual(r.lastRender.edges, edgesBefore, "跨层虚线不得改变 edge 统计");
    assert.strictEqual(r._edgeList.length, edgeListBefore, "跨层虚线不得写入 _edgeList");
    r.dispose();
  });


  // ── 14. task-391 rev26：presentation-only 空容器簇 / 组标签 / demo 连线 ─────────
  check("presentation_empty_containers_labels_and_links_are_not_data_edges", () => {
    const host = makeHost();
    const box = container();
    const hub = "kp-022";
    const presentation = {
      degrees: DEMO.presentation.degrees,
      names: DEMO.presentation.names,
      groups: [
        { group_id: "demo:L0_1", label: "L0_1", section: "L0_1", file: "demo.md", member_ids: [hub], container: true, x: 60, y: 120 },
        { group_id: "demo:L0_2", label: "L0_2", section: "L0_2", file: "demo.md", member_ids: [], container: true, empty_container: true, x: 220, y: 150 },
        { group_id: "demo:L0_3", label: "L0_3", section: "L0_3", file: "demo.md", member_ids: [], container: true, empty_container: true, x: 50, y: 400 },
      ],
      links: [
        { source: "group:demo:L0_1", target: "group:demo:L0_2" },
        { source: "group:demo:L0_2", target: "group:demo:L0_3" },
        { source: "group:demo:L0_3", target: hub },
      ],
    };
    const r = new Adapter.Renderer2D(box, { host, presentation, animateForce: false });
    r.render(box, DEMO.vm);
    const groups = r.getGroups();
    assert.strictEqual(groups.length, 3, "空容器也必须保留为 presentation 组");
    for (const gid of ["group:demo:L0_1", "group:demo:L0_2", "group:demo:L0_3"]) {
      const node = r.getNode(gid);
      assert.ok(node, `容器簇节点必须存在：${gid}`);
      assert.ok(!/\(\d+\)/.test(String(node.label)), `容器标签不得带 (n) 后缀：${node.label}`);
    }
    // 容器 L0_1 折叠后其成员 KP 隐藏；第 3 条连线改指一个仍可见的 KP（模拟 demo 的 node-002）
    const visibleKp = [...r.getPositions().keys()]
      .map((id) => r.getNode(id))
      .find((n) => n && n.kind === "kp");
    assert.ok(visibleKp, "缺少可见 KP 作为连线端点");
    r.setPresentation({
      ...presentation,
      links: [...presentation.links, { source: "group:demo:L0_3", target: visibleKp.id }],
    });
    assert.strictEqual(r.lastRender.edges, 0, "presentation 连线不得改变 edge 统计");
    const edgesBefore = r.lastRender.edges;
    const edgeListBefore = r._edgeList.length;
    const ctx = r._ctx;
    ctx.strokes.length = 0;
    r._draw();
    // graph-agent-intent2 新口径：presentation links 只是布局提示，不是第二套绘制权威。
    // - 能匹配 VM 数据边 ⇒ 不画 presentation 线（交数据边）；
    // - 未匹配且 kind=structure 的 group↔KP / KP↔group ⇒ 画中性蓝实线结构提示（无箭头、不进 _edgeList）；
    // - 其它未匹配（如 group↔group）不画；语义裸线 bareDraws 恒为 0。
    // 3 条可解析 hints = L0_1↔L0_2、L0_2↔L0_3、L0_3↔visibleKp；第 4 条 group→hub 隐藏跳过。
    assert.strictEqual(r.lastRender.presentationLinkHints, 3,
      `presentation hints 数量应为 3（第 4 条端点被折叠隐藏），实际 ${r.lastRender.presentationLinkHints}`);
    assert.strictEqual(r.lastRender.presentationLinkMatchedVm, 0,
      "无对应 VM 数据边时 matchedVm 应为 0");
    assert.strictEqual(r.lastRender.presentationLinkUnmatched, 3,
      "未匹配 VM 数据边的 presentation hints 应计为 unmatched");
    assert.strictEqual(r.lastRender.presentationLinkBareDraws, 0,
      "presentation 语义裸线绘制数必须恒为 0（唯一语义绘制表达是 VM 数据边）");
    assert.strictEqual(r.lastRender.presentationHintDraws, 3,
      `group/container 结构提示线应画 3 条（2 条 group↔group + 1 条 group↔KP），实际 ${r.lastRender.presentationHintDraws}`);
    const structureHints = ctx.strokes.filter((s) => s.dash.length === 0
      && String(s.strokeStyle).replace(/\s+/g, "") === "rgba(88,166,255,0.55)"
      && Math.abs(s.lineWidth - 1.2) < 0.01 && s.to);
    assert.strictEqual(structureHints.length, 3,
      `结构提示线应画 3 条蓝色实线，实际 ${structureHints.length}`);
    assert.strictEqual(r.lastRender.presentationLinkBareDraws, 0, "语义裸线仍必须为 0");
    assert.strictEqual(r.lastRender.edges, edgesBefore, "presentation 连线不得改变 edge 统计");
    assert.strictEqual(r._edgeList.length, edgeListBefore, "presentation 连线不得写入 _edgeList");
    r.dispose();
  });


  // ── 15. task-391 rev29：上一站全视图背景化（presentation-only background layer）─────────
  check("background_snapshot_layer_is_not_pickable_or_forced", () => {
    const host = makeHost();
    const box = container();
    const r = new Adapter.Renderer2D(box, { host, animateForce: false });
    r.render(box, DEMO.vm);
    const edgesBefore = r.lastRender.edges;
    const edgeListBefore = r._edgeList.length;
    r.setBackgroundSnapshot([
      { id: "node-bg-1", x: 40, y: 40, radius: 8, kind: "kp", shape: "circle", label: "上一站KP" },
      { id: "group:demo:L0_9", x: 70, y: 90, radius: 14, kind: "cluster", shape: "hexagon", label: "L0_9" },
    ]);
    const kp = r.getNode("bg:node-bg-1");
    const cluster = r.getNode("bg:group:demo:L0_9");
    assert.ok(kp && cluster, "背景快照节点必须进入 RenderScene");
    assert.strictEqual(kp.layer, "background");
    assert.strictEqual(kp.hitPolicy, "none");
    assert.strictEqual(cluster.shape, "hexagon");
    // 不可命中（点其圆心不应返回背景节点）
    assert.strictEqual(r._scene.pick(40, 40), null, "背景快照节点不得参与 pick");
    // rev32：正常白色发光但不画任何标签
    {
      const ctx = r._ctx;
      const texts = [];
      let gradCalls = 0;
      const origFT = ctx.fillText;
      const origGrad = ctx.createRadialGradient;
      ctx.fillText = function (s, ...a) { texts.push(String(s)); return origFT.call(this, s, ...a); };
      ctx.createRadialGradient = function (...a) { gradCalls += 1; return origGrad.apply(this, a); };
      ctx.fillStyles.length = 0;
      r._draw();
      ctx.fillText = origFT;
      ctx.createRadialGradient = origGrad;
      assert.ok(!texts.includes("上一站KP") && !texts.includes("L0_9"), "背景化节点不得绘制任何标签");
      assert.ok(gradCalls >= 1, "知识点背景节点应使用正常发光（radial gradient）");
      assert.ok(ctx.fillStyles.includes("#f0f6fc"), "背景节点应使用正常白色发光填充 #f0f6fc");
      assert.ok(!ctx.fillStyles.some((c) => /rgba\(139,\s*148,\s*158/.test(String(c))), "背景节点不得再使用 dim 灰填充");
    }
    // rev38：背景节点与前景同池参与力（互相推挤/响应拖拽），但仍不可 pick
    const before = { x: kp.x, y: kp.y };
    for (let i = 0; i < 10; i += 1) r._scene.stepForce({ width: 800, height: 600, alpha: 0.5 });
    assert.ok(Math.hypot(kp.x - before.x, kp.y - before.y) > 1e-3, "背景快照节点必须参与力并发生位移");
    assert.strictEqual(r.lastRender.edges, edgesBefore, "背景快照不得改变数据边统计");
    assert.strictEqual(r._edgeList.length, edgeListBefore, "背景快照不得写入 _edgeList");
    // 清除后节点消失
    r.clearBackgroundSnapshot();
    assert.strictEqual(r.getNode("bg:node-bg-1"), null);
    r.dispose();
  });

  // ── 16. task-391 rev29：全展开时容器只保留一个表达（不再出现两个 L0_1）─────────
  check("expand_all_keeps_single_container_representation", () => {
    const host = makeHost();
    const box = container();
    const presentation = {
      degrees: DEMO.presentation.degrees,
      names: DEMO.presentation.names,
      groups: [
        { group_id: "demo:L0_1", label: "L0_1", section: "L0_1", file: "demo.md", member_ids: ["kp-022"], container: true, x: 60, y: 120 },
        { group_id: "demo:L0_2", label: "L0_2", section: "L0_2", file: "demo.md", member_ids: [], container: true, empty_container: true, x: 200, y: 160 },
      ],
      links: [],
    };
    // 构造一个与容器同名的 VM cluster（模拟全展开 payload），必须被去重
    const vm = {
      ...DEMO.vm,
      nodes: [...DEMO.vm.nodes, { id: "vm-cluster-L0_1", kind: "cluster", label: "L0_1", role: "member", presence: "shown" }],
    };
    const r = new Adapter.Renderer2D(box, { host, presentation, animateForce: false });
    r.render(box, vm);
    assert.strictEqual(r.getNode("vm-cluster-L0_1"), null, "与容器同名的 VM cluster 必须去重");
    assert.ok(r.getNode("group:demo:L0_1"), "折叠态应有 L0_1 簇节点");
    const labelsOf = () => {
      const out = [];
      const ctx = r._ctx;
      const o = ctx.fillText;
      ctx.fillText = function (t) { out.push(String(t)); return o.call(this, t); };
      r._draw();
      ctx.fillText = o;
      return out.filter((t) => /^L0_1(\s|$)/.test(t)).length;
    };
    assert.strictEqual(labelsOf(), 1, "折叠态 L0_1 标签只能出现一次");
    r.setExpandAll(true);
    assert.strictEqual(r.getNode("group:demo:L0_1"), null, "展开态不再画 L0_1 簇节点");
    assert.ok(r.getNode("kp-022"), "展开态应显示成员 KP");
    assert.strictEqual(r.getNode("group:demo:L0_2"), null, "无 VM 成员且无 group 链依据的空容器不得物化");
    assert.strictEqual(labelsOf(), 1, "展开态 L0_1 标签只能出现一次");
    r.setExpandAll(false);
    assert.ok(r.getNode("group:demo:L0_1"), "切回折叠态恢复 L0_1 簇节点");
    assert.strictEqual(labelsOf(), 1);
    r.dispose();
  });


  // ── 17. task-391 rev35：背景化节点的 log 深度衰减 ─────────────────────────────
  check("background_snapshot_depth_decay_is_log", () => {
    const host = makeHost();
    const box = container();
    const r = new Adapter.Renderer2D(box, { host, animateForce: false });
    r.render(box, DEMO.vm);
    r.setBackgroundSnapshot([
      { id: "bg-d2", x: 40, y: 40, radius: 10, kind: "kp", shape: "circle", label: "d2", depth: 2 },
      { id: "bg-d4", x: 90, y: 40, radius: 10, kind: "kp", shape: "circle", label: "d4", depth: 4 },
    ]);
    const r2 = r.getNode("bg:bg-d2");
    const r4 = r.getNode("bg:bg-d4");
    const s2 = Math.max(0.55, 1 - 0.18 * Math.log2(3));
    const s4 = Math.max(0.55, 1 - 0.18 * Math.log2(5));
    assert.ok(Math.abs(r2.radius - 10 * s2) < 1e-6, `depth2 半径应为 10*${s2}`);
    assert.ok(Math.abs(r4.radius - 10 * s4) < 1e-6, `depth4 半径应为 10*${s4}`);
    assert.ok(r4.radius < r2.radius && r2.radius < 10, "更深层应更小");
    // 绘制期 globalAlpha 按 depth 变小、且 < 1
    const ctx = r._ctx;
    const alphas = [];
    const oFill = ctx.fill;
    ctx.fill = function () {
      if (String(this.fillStyle) === "#f0f6fc") alphas.push(this.globalAlpha);
      return oFill.call(this);
    };
    r._draw();
    ctx.fill = oFill;
    const a2 = Math.max(0.28, 0.62 - 0.14 * Math.log2(3));
    const a4 = Math.max(0.28, 0.62 - 0.14 * Math.log2(5));
    assert.ok(alphas.some((a) => Math.abs(a - a2) < 0.02), `depth2 绘制 alpha 应≈${a2.toFixed(3)}，实际 ${JSON.stringify(alphas)}`);
    assert.ok(alphas.some((a) => Math.abs(a - a4) < 0.02), `depth4 绘制 alpha 应≈${a4.toFixed(3)}，实际 ${JSON.stringify(alphas)}`);
    assert.ok(alphas.every((a) => a < 1), "背景化节点 alpha 必须 < 1");
    assert.ok(a4 < a2, "更深层 alpha 应更小");
    r.dispose();
  });


  // ── 18. task-391 rev38：上一站背景边（presentation-only）与同一力场 ─────────────
  check("background_edges_are_drawn_and_joined_to_force", () => {
    const host = makeHost();
    const box = container();
    const r = new Adapter.Renderer2D(box, { host, animateForce: false });
    r.render(box, DEMO.vm);
    // ghost A 是上一站入口在子站的表达（边端点 ghost:A 映射到它）
    r.setBackgroundGhost({ x: 30, y: 30, radius: 16, label: "L0_1", targetId: "kp-022" });
    r.setBackgroundSnapshot(
      [
        { id: "g1", x: 60, y: 90, radius: 10, kind: "cluster", shape: "hexagon", label: "", depth: 1 },
        { id: "g2", x: 200, y: 90, radius: 10, kind: "cluster", shape: "hexagon", label: "", depth: 1 },
        { id: "g3", x: 200, y: 220, radius: 8, kind: "kp", shape: "circle", label: "", depth: 1 },
      ],
      [
        { source: "ghost:A", target: "g1", type: "structural", depth: 1 },
        { source: "g1", target: "g2", type: "structural", depth: 1 },
        { source: "g2", target: "g3", type: "reference", depth: 1 },
      ]
    );
    assert.strictEqual(r._bgSnapshotEdges.length, 3, "背景边应随快照保存");
    const edgeListBefore = r._edgeList.length;
    assert.strictEqual(r._backgroundForceLinks().length, 3, "背景边应映射成同池力 links");
    // 绘制：背景边更细（lineWidth<1.2）且 alpha<1，且数量≥背景边数
    const ctx = r._ctx;
    const strokes = [];
    const oStroke = ctx.stroke;
    ctx.stroke = function () {
      strokes.push({ alpha: this.globalAlpha, style: String(this.strokeStyle), width: this.lineWidth, dash: this._dash.slice() });
      return oStroke.call(this);
    };
    const drawn = r._drawBackgroundEdges(ctx);
    ctx.stroke = oStroke;
    assert.strictEqual(drawn, 3, "背景边应全部绘制");
    const bgStrokes = strokes.filter((s) => s.width < 1.2 && s.alpha < 1);
    assert.ok(bgStrokes.length >= 3, `背景边绘制票数应≥3，实际 ${bgStrokes.length}`);
    // 力场：拖 g2 → g1/g3 响应（同一 stepForce，links 生效）
    r._scene.beginDrag("bg:g2");
    const g1Before = { x: r.getNode("bg:g1").x, y: r.getNode("bg:g1").y };
    r._scene.dragTo("bg:g2", r.getNode("bg:g2").x + 80, r.getNode("bg:g2").y);
    for (let i = 0; i < 30; i += 1) r._scene.stepForce({ width: 800, height: 600, alpha: 0.5, links: r._backgroundForceLinks() });
    r._scene.endDrag();
    const moved = Math.hypot(r.getNode("bg:g1").x - g1Before.x, r.getNode("bg:g1").y - g1Before.y);
    assert.ok(moved > 1e-3, "背景边应把力传给相邻背景节点");
    // 背景边不得进入数据边统计
    assert.strictEqual(r._edgeList.length, edgeListBefore, "背景边不得写入 _edgeList");
    r.clearBackgroundSnapshot();
    assert.strictEqual(r._bgSnapshotEdges.length, 0);
    assert.strictEqual(r.getNode("bg:g1"), null);
    r.dispose();
  });

  // ── 16. 2026-11-26：presentation-only 空容器不得物化为可点击 cluster ───────────
  check("empty_presentation_group_requires_vm_or_group_chain_authority", () => {
    const host = makeHost();
    const box = container();
    const vm = {
      nodes: [
        { id: "kp-1", kind: "kp", role: "member", presence: "shown", label: "kp-1" },
        { id: "kp-2", kind: "kp", role: "member", presence: "shown", label: "kp-2" },
      ],
      edges: [],
    };
    const presentation = {
      degrees: { "kp-1": 0, "kp-2": 0 },
      names: { "kp-1": "kp-1", "kp-2": "kp-2" },
      groups: [
        { group_id: "demo:L0_1", label: "L0_1", member_ids: ["kp-1"], container: true, x: 90, y: 100 },
        { group_id: "demo:DANGLING", label: "DANGLING", member_ids: [], container: true, empty_container: true, x: 220, y: 160 },
        { group_id: "demo:SCAFFOLD", label: "SCAFFOLD", member_ids: [], container: true, empty_container: true, x: 340, y: 220 },
      ],
      links: [{ source: "group:demo:L0_1", target: "group:demo:SCAFFOLD", kind: "structure" }],
    };
    const r = new Adapter.Renderer2D(box, { host, presentation, animateForce: false });
    r.render(box, vm);

    assert.strictEqual(r.getNode("group:demo:DANGLING"), null, "孤立空 presentation 容器不得生成 RenderNode");
    assert.strictEqual(r._scene.pick(220, 160), null, "孤立空 presentation 容器不得成为 pick target");
    assert.ok(!r.getGroups().some((g) => g.group_id === "demo:DANGLING"), "孤立空容器不得进入 group statistics");

    const l01 = r.getNode("group:demo:L0_1");
    assert.ok(l01, "有 VM 成员的 group 必须 materialize");
    assert.strictEqual(l01.hitPolicy, "drill", "权威 group 必须保持可下钻");
    assert.strictEqual(l01.materialize, true);

    const scaffold = r.getNode("group:demo:SCAFFOLD");
    assert.ok(scaffold, "group chain 上的空容器可保留视觉脚手架");
    assert.strictEqual(scaffold.renderKind, "group-scaffold");
    assert.strictEqual(scaffold.hitPolicy, "none", "空容器 scaffold 不得命中/下钻");
    assert.strictEqual(r.lastRender.groupScaffolds, 1);
    assert.strictEqual(r.lastRender.groupMaterializeSkipped, 1);
    assert.strictEqual(r.lastRender.edges, 0, "presentation-only 空容器不得改变语义边统计");
    assert.strictEqual(r.lastRender.presentationLinkBareDraws, 0);
    r.dispose();
  });

  // ── 17. 2026-11-26：边高亮由 hover 驱动；click 不得产生边高亮 ────────────────
  check("hover_highlight_and_exit_cases_do_not_change_data_edges", () => {
    const host = makeHost();
    const box = container();
    const vm = {
      nodes: [
        { id: "kp-aur-005", kind: "kp", role: "member", presence: "shown", label: "极光枢纽" },
        { id: "kp-aur-010", kind: "kp", role: "member", presence: "shown", label: "回声北支" },
        { id: "kp-aur-011", kind: "kp", role: "member", presence: "shown", label: "回声南支" },
      ],
      edges: [
        { id: "reference|kp-aur-005|kp-aur-010", type: "reference" },
        { id: "reference|kp-aur-005|kp-aur-011", type: "reference" },
        { id: "extend|kp-aur-005|kp-aur-010", type: "extend" },
        { id: "contain|kp-aur-005|kp-aur-011", type: "contain" },
      ],
    };
    const presentation = {
      degrees: { "kp-aur-005": 4, "kp-aur-010": 2, "kp-aur-011": 2 },
      names: {},
      groups: [],
      links: [],
    };
    const r = new Adapter.Renderer2D(box, { host, presentation, animateForce: false });
    r.render(box, vm);
    const beforeEdgeList = r._edgeList.map((e) => e.id).sort();
    const beforeRenderEdges = r.lastRender.edges;
    const ctx = r._ctx;
    const p = (id) => r.getPositions().get(id);
    const moveTo = (pt) => { r._onPointerMove({ clientX: pt.x, clientY: pt.y }); r._draw(); };
    const EDGE_COLORS = ["#58a6ff", "#d29922", "#3fb950"];
    const baseSnapshot = () => {
      ctx.strokes.length = 0;
      ctx.fillStyles.length = 0;
      r._draw();
      const strokes = ctx.strokes
        .filter((s) => EDGE_COLORS.includes(s.strokeStyle))
        .map((s) => ({
          strokeStyle: s.strokeStyle,
          lineWidth: s.lineWidth,
          alpha: s.alpha,
          dash: s.dash.slice(),
          from: s.from,
          to: s.to,
        }))
        .sort((a, b) => JSON.stringify(a).localeCompare(JSON.stringify(b)));
      const arrowFills = ctx.fillStyles.filter((c) => EDGE_COLORS.includes(c)).sort();
      return { strokes, arrowFills };
    };
    const drawAndCount = () => {
      ctx.strokes.length = 0;
      r._draw();
      return ctx.strokes.filter((s) => s.strokeStyle === "rgba(88,166,255,0.22)"
        && Math.abs(s.lineWidth - 6) < 0.01);
    };
    const clickNode = (id) => {
      r.selectNode(id);
      r._draw();
    };
    const baseBefore = baseSnapshot();
    assert.strictEqual(baseBefore.strokes.length, 4, "四条 shown 数据边都应有 base stroke");
    assert.strictEqual(baseBefore.arrowFills.length, 4, "每条 shown 数据边都应有一个箭头 fill");
    const byColor = (color) => baseBefore.strokes.filter((s) => s.strokeStyle === color);
    assert.ok(byColor("#58a6ff").every((s) => Math.abs(s.alpha - 0.45) < 1e-6 && Math.abs(s.lineWidth - 1.2) < 1e-6));
    assert.ok(byColor("#d29922").every((s) => Math.abs(s.alpha - 0.95) < 1e-6 && Math.abs(s.lineWidth - 2.4) < 1e-6));
    assert.ok(byColor("#3fb950").every((s) => Math.abs(s.alpha - 0.45) < 1e-6 && Math.abs(s.lineWidth - 1.2) < 1e-6));

    // hover node 005 → 相邻四条 shown 边 overlay；非相邻/base 外观必须逐项不变
    moveTo(p("kp-aur-005"));
    assert.strictEqual(r._hoverId, "kp-aur-005");
    assert.strictEqual(r._hoverEdgeId, null);
    assert.strictEqual(r.lastRender.edges, beforeRenderEdges, "hover 不得改变语义边统计");
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 4, "hover 005 应高亮 4 条相邻 shown 边");
    assert.deepStrictEqual(baseSnapshot(), baseBefore, "hover 前后每条 shown 数据边的 base stroke/alpha/width/dash/arrow 必须不变");
    const hoverNodeTokens = drawAndCount();
    assert.strictEqual(hoverNodeTokens.length, 4);
    assert.ok(hoverNodeTokens.every((s) => s.dash.length === 0), "hover 高亮 token 必须实线、无箭头");
    assert.deepStrictEqual(r._edgeList.map((e) => e.id).sort(), beforeEdgeList);

    // hover edge（005↔010 之间的 reference 边）→ 只高亮该 shown 边
    r.clearHover();
    r._draw();
    const a = p("kp-aur-005"), b = p("kp-aur-010");
    moveTo({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
    assert.strictEqual(r._hoverId, null);
    assert.ok(r._hoverEdgeId, "hover 到边时应设置 _hoverEdgeId");
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 1, "hover 边只高亮该边");
    assert.strictEqual(r.lastRender.edges, beforeRenderEdges);
    assert.deepStrictEqual(baseSnapshot(), baseBefore, "hover edge 也不得改变任何 data edge 外观");

    // hover 另一节点 → 切换高亮，不累计；base 外观仍不变
    moveTo(p("kp-aur-011"));
    assert.strictEqual(r._hoverId, "kp-aur-011");
    assert.strictEqual(r._hoverEdgeId, null);
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 2, "hover 011 只高亮它的两条 shown 边");
    assert.deepStrictEqual(baseSnapshot(), baseBefore, "切换 hover 对象不得改变 data edge 外观");

    // 空白 / mouseleave 退出
    moveTo({ x: 1, y: 1 });
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r._hoverEdgeId, null);
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 0);
    moveTo(p("kp-aur-005"));
    r._onPointerLeave();
    r._draw();
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r._hoverEdgeId, null);
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 0);

    // click 只改选中/preview，不产生边高亮
    r.clearHover();
    r._draw();
    const clickPt = p("kp-aur-005");
    r._onPointerDown({ clientX: clickPt.x, clientY: clickPt.y, button: 0, pointerId: 1 });
    r._onPointerUp({ pointerId: 1 });
    assert.strictEqual(r._hoverId, null, "pointerdown/click 不得设置 hover");
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 0, "pointerdown/click 不得产生边高亮");
    clickNode("kp-aur-005");
    assert.strictEqual(r._selectedId, "kp-aur-005");
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r.lastRender.hoverHighlightDraws, 0, "click/selected 不得驱动边高亮");
    assert.strictEqual(r.lastRender.edges, beforeRenderEdges);
    assert.deepStrictEqual(r._edgeList.map((e) => e.id).sort(), beforeEdgeList);
    assert.deepStrictEqual(baseSnapshot(), baseBefore, "click/selected 不得改变 data edge 外观");

    // 视图切换/导航渲染、reset、resize 后清除 hover
    moveTo(p("kp-aur-005"));
    r.render(box, vm);
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r._hoverEdgeId, null);
    moveTo(p("kp-aur-005"));
    r.resetView();
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r._hoverEdgeId, null);
    moveTo(p("kp-aur-005"));
    r.setPresentation(presentation);
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r._hoverEdgeId, null);
    moveTo(p("kp-aur-005"));
    r._onContainerResize();
    assert.strictEqual(r._hoverId, null);
    assert.strictEqual(r._hoverEdgeId, null);
    r.dispose();
  });

  // ── 18. rev66：通用 group 元数据 render_kind / materialize_hint 消费 ───────────
  check("group_render_kind_and_materialize_hint_are_generic", () => {
    const host = makeHost();
    const box = container();
    const vm = {
      nodes: [
        { id: "kp-a", kind: "kp", role: "member", presence: "shown", label: "A" },
        { id: "kp-e", kind: "kp", role: "member", presence: "shown", label: "E" },
      ],
      edges: [],
    };
    const presentation = {
      degrees: { "kp-a": 0, "kp-e": 0 },
      names: {},
      groups: [
        {
          group_id: "demo:GROUP_A", label: "A", member_ids: ["kp-a"], container: true,
          render_kind: "group", materialize_hint: true, x: 80, y: 100,
        },
        {
          group_id: "demo:SCAFFOLD_B", label: "B", member_ids: [], container: true,
          empty_container: true, render_kind: "group-scaffold", materialize_hint: true, x: 200, y: 160,
        },
        {
          group_id: "demo:ISOLATED_C", label: "C", member_ids: [], container: true,
          empty_container: true, render_kind: "group-scaffold", x: 300, y: 220,
        },
        {
          group_id: "demo:PROJECTION_D", label: "D", member_ids: [], container: true,
          render_kind: "group", materialize_hint: true, x: 360, y: 260,
        },
        {
          group_id: "demo:HIDDEN_E", label: "E", member_ids: ["kp-e"], container: true,
          materialize_hint: false, x: 420, y: 300,
        },
      ],
      links: [{ source: "group:demo:GROUP_A", target: "group:demo:SCAFFOLD_B", kind: "structure" }],
    };
    const r = new Adapter.Renderer2D(box, { host, presentation, animateForce: false });
    r.render(box, vm);

    const a = r.getNode("group:demo:GROUP_A");
    assert.ok(a, "有 shown VM 成员的 group 必须正常物化");
    assert.strictEqual(a.hitPolicy, "drill", "权威成员 group 必须可下钻");
    assert.strictEqual(a.renderKind, "group");

    const b = r.getNode("group:demo:SCAFFOLD_B");
    assert.ok(b, "group↔group 链上的 group-scaffold 空容器保留视觉脚手架");
    assert.strictEqual(b.hitPolicy, "none", "scaffold 不得命中/下钻");
    assert.strictEqual(b.renderKind, "group-scaffold");

    assert.strictEqual(r.getNode("group:demo:ISOLATED_C"), null, "孤立 group-scaffold 空容器不得物化");

    const d = r.getNode("group:demo:PROJECTION_D");
    // PROJECTION_D 的 materialize_hint=true + render_kind=group 是权威投影依据；允许正常下钻。
    assert.ok(d, "明确权威投影 group 应正常物化");
    assert.strictEqual(d.hitPolicy, "drill");

    assert.strictEqual(r.getNode("group:demo:HIDDEN_E"), null, "materialize_hint=false 必须不物化");
    const groupIds = new Set(r.getGroups().map((g) => g.group_id));
    assert.ok(!groupIds.has("demo:HIDDEN_E"), "materialize_hint=false 不得进入 group statistics");
    assert.ok(!groupIds.has("demo:ISOLATED_C"), "孤立 scaffold 不得进入 group statistics");
    assert.strictEqual(r.lastRender.groupScaffolds, 1);
    assert.strictEqual(r.lastRender.groupMaterializeSkipped, 2);
    r.dispose();
  });

  console.log(JSON.stringify({
    suite: "render_scene",
    results,
    passed: results.filter((r) => r.ok).length,
    failed: results.filter((r) => !r.ok).length,
  }));
}

run();
