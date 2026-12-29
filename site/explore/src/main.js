// The 3D page. Bundled with three.js into ../app.js (see README.md). All lengths in millimetres, z up, as in the launcher's own frame.
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { toCreasedNormals, mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

const M = window.GS_MODEL, CFG = M.config, VIEWS = Object.fromEntries(CFG.views.map(v => [v.id, v])), V3 = THREE.Vector3, M4 = THREE.Matrix4, $ = q => document.querySelector(q);
const HOT = new THREE.Color("#e8622c"), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => (x = clamp(x), x * x * (3 - 2 * x)), seg = (t, a, b) => ease((t - a) / (b - a)), lerp = (a, b, t) => a + (b - a) * t;

async function unpack(data = window.GS_DATA) {
  const raw = atob(data), b = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) b[i] = raw.charCodeAt(i);
  return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}

const canvas = $("#c"), renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene(); scene.background = new THREE.Color("#0b0d10");
const camera = new THREE.PerspectiveCamera(30, 1, 5, 20000); camera.up.set(0, 0, 1);
const sky = new THREE.HemisphereLight("#dfe8ff", "#20242c", 0.7); scene.add(sky);
for (const [c, i, p] of [["#fff4e8", 2.0, [300, -500, 700]], ["#8fb4ff", 1.1, [-500, 500, 250]]]) { const l = new THREE.DirectionalLight(c, i); l.position.set(...p); scene.add(l); }
const controls = new OrbitControls(camera, canvas); controls.enableDamping = true; controls.dampingFactor = 0.09; controls.minDistance = 60; controls.maxDistance = 6000; controls.rotateSpeed = 0.9;

let dirty = true; const redraw = () => { dirty = true; };
// the reflections take a weak phone a second to make: the light model does with brighter lamps, they come with the full one
function reflections() { scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55; sky.intensity = 0.7; sky.groundColor.set("#20242c"); dirty = true; }
if (M.meshes[0].length > 7) { sky.intensity = 2.1; sky.groundColor.set("#8a857c"); } else reflections();
const parts = [], pick = [], machine = new THREE.Group(), world = new THREE.Group(); scene.add(world, machine);
// the joints of the machine that "how it works" moves (only a machine that has them shows that button)
const piv = {}; for (const [k, p] of Object.entries(M.piv ?? {})) piv[k.slice(5)] = new V3(...p.at);
function frameOf(name) { const p = M.piv?.[name]; if (!p) return [new V3(1, 0, 0), new V3(0, 1, 0), new V3(0, 0, 1)]; const x = new V3(...p.x).normalize(), y = new V3(...p.y).normalize(); return [x, y, new V3().crossVectors(x, y).normalize()]; }
const [EX, EY, EZ] = frameOf("dart_leg");
const AIM = M.R ? new V3(M.R[0][0], M.R[1][0], M.R[2][0]).normalize() : new V3(1, 0, 0);   // the way the rail points: forward and up

const mats = {};
function material(key, ghost = 0, hot = false) {
  const id = key + "|" + ghost + "|" + hot; if (mats[id]) return mats[id];
  const [c, metal, rough, alpha] = M.mats[key];
  const m = new THREE.MeshStandardMaterial({ color: c, metalness: metal, roughness: rough, transparent: !!ghost || alpha !== undefined, opacity: ghost || (alpha ?? 1), depthWrite: !ghost && alpha === undefined, side: ghost ? THREE.FrontSide : THREE.DoubleSide, forceSinglePass: true });
  if (hot) { m.color.copy(HOT); m.emissive.copy(HOT); m.emissiveIntensity = 0.25; m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
  return (mats[id] = m);
}
// numbers stored as differences, low and high bytes apart (build.py)
const words = (buf, at, n) => { const b = new Uint8Array(buf, at, n * 2), w = new Uint16Array(n); for (let i = 0; i < n; i++) w[i] = b[i] | b[n + i] << 8; return w; };
function points(buf, at, n, into, from) {
  const d = words(buf, at, n * 3);
  for (let k = 0; k < 3; k++) { let sum = 0; for (let i = 0; i < n; i++) { sum = (sum + d[k * n + i]) << 16 >> 16; into[(from + i) * 3 + k] = sum * M.step + M.mid[k]; } }
}
function shape(pos, buf, io, ic) {
  if (!ic) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(0), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(0), 3)); return g; }
  const idx = words(buf, io, ic); for (let i = 0, last = 0; i < ic; i++) { const z = idx[i]; last += z & 1 ? -((z + 1) >> 1) : z >> 1; idx[i] = last; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setIndex(new THREE.BufferAttribute(idx, 1));
  return toCreasedNormals(geo, Math.PI * 38 / 180);
}
const list = [];                                                            // the meshes in the order of the data
const breathe = since => performance.now() - since > 40 ? new Promise(r => setTimeout(() => r(performance.now()))) : since;
async function build(buf) {
  let since = performance.now();
  M.parts.forEach((p, i) => { const g = new THREE.Group(); machine.add(g); parts.push({ ...p, i, group: g, meshes: [], box: new THREE.Box3(), shown: true, ghost: 0 }); if (p.box) parts[i].box.set(new V3(...p.box.slice(0, 3)), new V3(...p.box.slice(3))); });
  for (const [pi, mat, joint, vo, vn, io, ic] of M.meshes) {                  // with a light model, these are its points and corners
    const pos = new Float32Array(vn * 3); points(buf, vo, vn, pos, 0);
    const geo = shape(pos, buf, io, ic), p = parts[pi], mesh = new THREE.Mesh(geo, material(mat)); mesh.matrixAutoUpdate = false; mesh.userData = { part: p, joint, mat };
    p.group.add(mesh); p.meshes.push(mesh); list.push(mesh); pick.push(mesh);
    if (!p.fixed && !M.parts[pi].box) { geo.computeBoundingBox(); p.box.union(geo.boundingBox); }
    since = await breathe(since);
  }
  for (const p of parts) p.c = p.box.getCenter(new V3());
  layout();
}

// ------------------------------------------------------------------ apart
// Each group spreads out from its own middle: along its axes by "spread", then up by "lift". A part may add "shift" (along the same axes) or set "off" (its whole way).
let dartC, launchC;
function layout() {
  const boxes = {}; for (const p of parts) (boxes[p.g] ??= new THREE.Box3()).union(p.box);
  const mids = Object.fromEntries(Object.entries(boxes).map(([g, b]) => [g, b.getCenter(new V3())]));
  dartC = mids.dart; launchC = mids.launcher;
  const n = parts.length;
  parts.forEach((p, i) => {
    p.order = i / Math.max(1, n - 1);
    if (p.way) { p.off = new V3(...p.way); return; }
    const g = CFG.groups[p.g] ?? {}, axes = frameOf(g.axes), spread = g.spread ?? [0.7, 0.7, 0.8], r = p.c.clone().sub(mids[p.g]), off = new V3();
    axes.forEach((a, k) => off.addScaledVector(a, r.dot(a) * spread[k] + (p.shift?.[k] ?? 0)));
    p.off = off.add(new V3(...(g.lift ?? [0, 0, 0])));
  });
}
let apart = 0;
function place(e) {
  for (const p of parts) { p.group.quaternion.identity(); const q = ease(e * 1.7 - (1 - p.order) * 0.7); p.group.position.copy(p.off).multiplyScalar(q); }
}
const special = v => v === "how" || v === "steps" || v === "try";           // views with their own panel; parts are not drawn as one
let tryIt = null;
function visibleBox(e) {
  const out = [];
  for (const p of parts) if (p.shown && !p.faint) { const q = ease(e * 1.7 - (1 - p.order) * 0.7); out.push(p.box.clone().translate(p.off.clone().multiplyScalar(q))); }
  return out;
}

// ------------------------------------------------------------------ camera
let fly = null;
const camDir = v => (v === "how" ? [0.1, -1, 0.28] : VIEWS[v].camera);
function fit(boxes, dir, fill = 1, quick = false) {
  const list = [boxes].flat(), all = list.reduce((a, b) => a.union(b), new THREE.Box3());
  const d = new V3(...dir).normalize(), c = all.getCenter(new V3()), x = new V3().crossVectors(new V3(0, 0, 1), d).normalize(), y = new V3().crossVectors(d, x);
  const w = innerWidth, h = innerHeight, wide = w >= 900, how = special(view), top = $("header").offsetHeight - 8, bottom = view === "steps" || view === "try" ? (wide ? 60 : $("footer").offsetHeight - 14) : how ? (wide ? 60 : $("#how").offsetHeight + 56) : $("footer").offsetHeight - 14;
  const names = how || quickLoop ? 0 : seg(apart, 0.3, 0.8) * (wide ? 150 : 46);
  const side = how && matchMedia("(max-height:520px) and (orientation:landscape) and (max-width:1000px)").matches;          // a phone held sideways: the text stands beside the model
  const left = side ? $(view === "try" ? "#try" : "#how").offsetWidth + 16 : wide && how ? 440 : 8 + names, right = (side ? 40 : wide ? (how ? 30 : 60) : 8) + names, usew = (w - left - right) / w, useh = Math.max(0.25, (h - top - (side ? 50 : bottom)) / h);
  const tv = Math.tan(camera.fov * Math.PI / 360), th = tv * w / h;
  const pts = []; for (const b of list) for (let i = 0; i < 8; i++) pts.push(new V3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).sub(c));
  const mid = new V3(); let dist = 0;
  for (let pass = 0; pass < 3; pass++) {                                        // closest distance at which all corners are inside the free room, then centred in it
    dist = 0; for (const p0 of pts) { const p = p0.clone().sub(mid); dist = Math.max(dist, p.dot(d) + Math.max(Math.abs(p.dot(x)) / (th * usew), Math.abs(p.dot(y)) / (tv * useh))); }
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p0 of pts) { const p = p0.clone().sub(mid), z = dist - p.dot(d), u = p.dot(x) / z, v = p.dot(y) / z; x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); }
    mid.addScaledVector(x, (x0 + x1) / 2 * dist).addScaledVector(y, (y0 + y1) / 2 * dist);
  }
  dist *= fill;
  const target = c.clone().add(mid).addScaledVector(y, (top - (side ? 50 : bottom)) / h * dist * tv).addScaledVector(x, (right - left) / w * dist * th);
  const pos = target.clone().addScaledVector(d, dist);
  if (quick) { camera.position.copy(pos); controls.target.copy(target); controls.update(); fly = null; }
  else fly = { t: performance.now(), p0: camera.position.clone(), c0: controls.target.clone(), p1: pos, c1: target };
  redraw();
}

// ------------------------------------------------------------------ together: all parts of one look are drawn as one (far fewer draw calls)
const merged = {}; let joined = false;
function mergedFor(v) {
  if (merged[v]) return merged[v];
  const g = new THREE.Group(), bins = new Map();
  for (const p of parts) if (p.shown) for (const m of p.meshes) { const k = m.userData.mat + "|" + p.ghost; if (!bins.has(k)) bins.set(k, [m.userData.mat, p.ghost, []]); bins.get(k)[2].push(m.geometry); }
  for (const [mat, gh, geos] of bins.values()) g.add(new THREE.Mesh(mergeGeometries(geos, false), material(mat, gh)));
  machine.add(g); return (merged[v] = g);
}
function show() {                                                            // which meshes are drawn now
  joined = !special(view) && apart < 0.002;
  if (joined) mergedFor(view);
  for (const [v, g] of Object.entries(merged)) g.visible = joined && v === view;
  for (const p of parts) {
    const hot = p === selected;
    p.group.visible = p.shown && (!joined || hot);
    for (const m of p.meshes) m.material = material(m.userData.mat, hot ? 0 : p.ghost, hot);
  }
  if (view === "steps") buildFrame(bs, bt);
  if (view === "try") tryIt.frame();
  redraw();
}

// ------------------------------------------------------------------ views
let view = CFG.views[0].id, selected = null, ready = false;
function setView(v, quick = false) {
  if (view === "how" && v !== "how") leaveHow();
  if (view === "steps" && v !== "steps") playing = false;
  view = v; selected = null; $("#card").hidden = true;
  document.querySelectorAll("nav button").forEach(b => b.setAttribute("aria-pressed", b.dataset.view === v));
  const panel = special(v); $("#how").hidden = !panel || v === "try"; $("#slide").hidden = panel; $("#walk").hidden = v !== "steps"; if ($("#try")) $("#try").hidden = v !== "try"; tryIt?.show(v === "try"); arLink();
  const def = VIEWS[v] ?? {};                                        // a view shows one group, or all; "electric" makes the rest a ghost
  for (const p of parts) {
    p.shown = !def.group || p.g === def.group;
    p.ghost = !def.electric ? 0 : !p.e ? 0.035 : p.shell ? 0.16 : 0;
    p.faint = !!def.electric && !p.e;
  }
  show();
  if (panel) { apart = 0; $("#apart").value = 0; place(0); }
  if (v === "how") enterHow(quick);
  else if (v === "steps") buildStep(bs, quick);
  else if (v === "try") { fit(tryIt.box(), camDir("try"), 1.0, quick); }
  else { place(apart); fit(visibleBox(apart), camDir(v), 1.02, quick); }
  redraw();
}
// ------------------------------------------------------------------ on your table: iPhone and iPad open the .usdz, Android the .glb (needs https), a computer shows nothing
const ios = document.createElement("a").relList?.supports?.("ar"), android = /Android/i.test(navigator.userAgent) && location.protocol === "https:";
if (ios || android) {
  const label = '<svg xmlns="http://www.w3.org/2000/svg" width="304" height="80"><rect x="1" y="1" width="302" height="78" rx="6" fill="#14171c" stroke="#e8622c" stroke-width="2"/><text x="152" y="49" text-anchor="middle" font-family="-apple-system,system-ui,Roboto,sans-serif" font-size="25" font-weight="700" letter-spacing="1.5" fill="#eef1f4">ON YOUR TABLE</text></svg>';
  const img = new Image(); img.alt = ""; img.src = "data:image/svg+xml," + encodeURIComponent(label); $("#ar").append(img); $("#ar").hidden = false;
}
function arLink() {
  const list = CFG.ar ?? [], f = (list.find(a => a.group && a.group === VIEWS[view]?.group) ?? list.find(a => !a.group))?.file, a = $("#ar");
  if (!f) { a.hidden = true; return; }
  if (ios) a.href = `ar/${f}.usdz#allowsContentScaling=0`;                  // true size
  else if (android) a.href = "intent://arvr.google.com/scene-viewer/1.0?file=" + encodeURIComponent(new URL(`ar/${f}.glb`, location.href).href) + "&mode=ar_preferred&resizable=false&title=" + encodeURIComponent(CFG.name)
    + "#Intent;scheme=https;package=com.google.android.googlequicksearchbox;action=android.intent.action.VIEW;S.browser_fallback_url=" + encodeURIComponent(location.href) + ";end;";
}

// ------------------------------------------------------------------ a tapped part
function select(p) {
  selected = p; const card = $("#card"); if (parts.length) show();
  if (!p) { card.hidden = true; redraw(); return; }
  card.hidden = false; card.querySelector("h2").textContent = p.n; card.querySelector("small").textContent = p.d; card.querySelector("div").textContent = p.s; redraw();
}
const ray = new THREE.Raycaster(); let down = null, fingers = 0, tapped = [0, 0, -1e9];
function partAt(x, y) {
  ray.setFromCamera(new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), camera);
  const hits = ray.intersectObjects(pick.filter(m => m.userData.part.shown && !m.userData.part.faint && m.visible && (!special(view) || m.parent.visible)), false);
  const solid = hits.find(h => h.object.userData.mat !== "petg");                // a tap goes through the clear covers to what one sees behind them
  return (solid && hits[0] && solid.distance - hits[0].distance < 45 ? solid : hits[0])?.object.userData.part ?? null;
}
canvas.addEventListener("pointerdown", e => { fingers++; down = fingers === 1 ? [e.clientX, e.clientY, e.timeStamp] : null; fly = null; });
addEventListener("pointercancel", () => { fingers = 0; down = null; });
addEventListener("pointerup", e => {
  fingers = Math.max(0, fingers - 1); if (!down || e.target !== canvas) return;
  if (ready && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 8 && e.timeStamp - down[2] < 600) {
    if (e.timeStamp - tapped[2] < 400 && Math.hypot(e.clientX - tapped[0], e.clientY - tapped[1]) < 30) { tapped = [0, 0, -1e9]; select(null); $("#home").click(); }     // twice: back to the start view
    else { tapped = [e.clientX, e.clientY, e.timeStamp]; select(partAt(e.clientX, e.clientY)); }
  }
  down = null;
});
$("#card button").onclick = () => select(null);
document.querySelectorAll("nav button").forEach(b => b.onclick = () => ready && setView(b.dataset.view));
$("#apart").addEventListener("input", e => {
  if (!ready) return;
  apart = e.target.value / 1000; place(apart); show();
  fit(visibleBox(apart), camera.position.clone().sub(controls.target).toArray(), 1.02, true);
});
const zoom = k => { fly = null; camera.position.sub(controls.target).multiplyScalar(k).clampLength(controls.minDistance, controls.maxDistance).add(controls.target); redraw(); };
$("#in").onclick = () => zoom(0.8); $("#out").onclick = () => zoom(1.25);
$("#home").onclick = () => { controls.enableDamping = false; controls.update(); controls.enableDamping = true;      // no spin left over from the last drag
  if (view === "how") return step(cur, false); if (view === "steps") return buildStep(bs); if (view === "try") return fit(tryIt.box(), camDir("try"), 1.0); fit(visibleBox(apart), camDir(view), 1.02); };
addEventListener("keydown", e => { if (e.key === "Escape") select(null); });
controls.addEventListener("change", redraw);

// ------------------------------------------------------------------ pulled apart: thin lines with the names of the most important parts
const svg = $("#names"), tags = new Map();
function tag(p) {
  if (tags.has(p)) return tags.get(p);
  const ns = "http://www.w3.org/2000/svg", g = document.createElementNS(ns, "g"), line = document.createElementNS(ns, "polyline"), dot = document.createElementNS(ns, "circle"), text = document.createElementNS(ns, "text");
  dot.setAttribute("r", 2); text.textContent = p.n; text.addEventListener("click", () => select(p)); g.append(line, dot, text); svg.append(g);
  const t = { g, line, dot, text, w: 0 }; tags.set(p, t); return t;
}
function names() {
  const a = special(view) || quickLoop ? 0 : seg(apart, 0.45, 0.8);
  svg.style.opacity = a; svg.style.display = a ? "" : "none"; for (const t of tags.values()) t.g.style.display = "none";
  if (!a) return;
  const w = innerWidth, h = innerHeight, wide = w >= 900, top = $("header").offsetHeight + 4, low = h - $("footer").offsetHeight - 4 - (wide ? 0 : 0), v = new V3();
  camera.updateMatrixWorld();
  const list = (VIEWS[view].names ?? "").split(" ").map(k => parts.find(p => p.k === k && p.shown && !p.faint)).filter(Boolean).map(p => {
    v.copy(p.c).add(p.group.position).project(camera); return { p, x: (v.x + 1) / 2 * w, y: (1 - v.y) / 2 * h };
  }).sort((a, b) => a.x - b.x);
  const half = Math.ceil(list.length / 2), gap = wide ? 30 : 24;
  for (const side of [0, 1]) {
    const col = (side ? list.slice(half) : list.slice(0, half)).sort((a, b) => a.y - b.y);
    let y = top + 8; for (const q of col) { q.ly = Math.max(y, q.y); y = q.ly + gap; }
    y = low; for (let i = col.length - 1; i >= 0; i--) { col[i].ly = Math.min(col[i].ly, y); y = col[i].ly - gap; }
    for (const q of col) {
      const t = tag(q.p), x = side ? w - (wide ? 40 : 6) : wide ? 40 : 6; t.g.style.display = "";
      t.text.setAttribute("x", x); t.text.setAttribute("y", q.ly - 3); t.text.setAttribute("text-anchor", side ? "end" : "start");
      t.w ||= t.text.getComputedTextLength();
      const end = side ? x - t.w - 4 : x + t.w + 4;
      t.line.setAttribute("points", `${x},${q.ly + 2} ${end},${q.ly + 2} ${q.x},${q.y}`); t.dot.setAttribute("cx", q.x); t.dot.setAttribute("cy", q.y);
    }
  }
}

// ------------------------------------------------------------------ how it works
const STEPS = [
  ["Stuck", "The rover is stuck: its wheels only dig deeper.", 2.6],
  ["Aim", "A camera looks for a spot ahead, and one motor draws back three springs.", 3.2],
  ["Throw", "The springs throw the dart and its rope, 4.8 m by our sums (drawn shorter here).", 3.6],
  ["Drill in", "The dart is meant to stand itself up and screw two drills into the soil, and by our sums they often do not get deep.", 5.0],
  ["Pull", "If the anchor holds, the motor winds the rope in, today from 55 cm up, which can tip a rover, so a lower rope is what we work on.", 4.0],
  ["Home", "The drills are meant to turn out again, so that the winch can bring the dart back.", 4.2],
];
let cur = 0, t0 = 0, playing = false, runs = 0;
const GROUND = -354, LAND = 980, SUNK = 34;        // the rope leaves the launcher 55 cm over the ground, as today
let soil = null;
const rover = new THREE.Group(), wheels = [], extras = new THREE.Group(); world.add(extras);
function stage() {
  const dark = new THREE.MeshStandardMaterial({ color: "#20242b", roughness: 0.6, metalness: 0.4 }), tyre = new THREE.MeshStandardMaterial({ color: "#0e0f12", roughness: 0.9 }), rim = new THREE.MeshStandardMaterial({ color: "#e8622c", roughness: 0.45 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(360, 300, 92), dark); body.position.set(-20, 80, -226); rover.add(body);
  for (const x of [-150, -20, 110]) for (const y of [-100, 260]) {
    const w = new THREE.Group(), t = new THREE.Mesh(new THREE.CylinderGeometry(58, 58, 40, 24), tyre), h = new THREE.Mesh(new THREE.BoxGeometry(70, 44, 14), rim);
    w.add(t, h); w.position.set(x, y, GROUND + 58); rover.add(w); wheels.push(w);
  }
  machine.add(rover);
  soil = new THREE.Mesh(new THREE.PlaneGeometry(6000, 3000), new THREE.MeshStandardMaterial({ color: "#2b241e", roughness: 1 })); soil.position.z = GROUND; extras.add(soil);
  const grid = new THREE.GridHelper(6000, 60, 0x4a3b2e, 0x3a3027); grid.rotation.x = Math.PI / 2; grid.position.z = GROUND + 0.6; extras.add(grid);
  extras.visible = rover.visible = false;
}
const shadow = (() => {
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 8, 64, 64, 64);
  r.addColorStop(0, "rgba(0,0,0,.8)"); r.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(250, 110), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); m.visible = false; world.add(m); return m;
})();
const N = 90, ropeGeo = new THREE.BufferGeometry(); ropeGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(N * 3), 3));
const rope = new THREE.Line(ropeGeo, new THREE.LineBasicMaterial({ color: "#f0b429" })); rope.frustumCulled = false; rope.visible = false; world.add(rope);
const crumbs = (() => {
  const g = new THREE.TetrahedronGeometry(2.6), m = new THREE.MeshStandardMaterial({ color: "#6b5341", roughness: 1 }), im = new THREE.InstancedMesh(g, m, 90); im.visible = false; im.frustumCulled = false; world.add(im); return im;
})();
function setRope(points) {                                                   // through the points, the last stretch hanging
  const p = ropeGeo.attributes.position, n = points.length - 1, v = new V3();
  for (let i = 0; i < N; i++) {
    const u = i / (N - 1) * n, k = Math.min(n - 1, Math.floor(u)), f = u - k; v.lerpVectors(points[k], points[k + 1], f);
    if (k === n - 1) v.z = Math.max(GROUND + 3, v.z - ropeSag * Math.sin(Math.PI * f));
    p.setXYZ(i, v.x, v.y, v.z);
  }
  p.needsUpdate = true;
}
let ropeSag = 0;
const byKey = k => parts.find(p => p.k === k);
function about(c, axis, a) { return new M4().makeTranslation(c.x, c.y, c.z).multiply(new M4().makeRotationAxis(axis, a)).multiply(new M4().makeTranslation(-c.x, -c.y, -c.z)); }
const move = v => new M4().makeTranslation(v.x, v.y, v.z);
const tailPoint = () => piv.pod.clone();
// the dart on the ground: level, nose forward, rolled by roll degrees round its own length
const LEVEL = new M4().makeBasis(new V3(-1, 0, 0), new V3(0, -1, 0), new V3(0, 0, 1)).multiply(new M4().makeBasis(EX, EY, EZ).transpose());
function lying(x, z, roll, pitch = 0) {
  return new M4().makeTranslation(x, 140, z).multiply(new M4().makeRotationY(pitch)).multiply(new M4().makeRotationX(roll)).multiply(LEVEL).multiply(new M4().makeTranslation(-dartC.x, -dartC.y, -dartC.z));
}
let feet = null;
function height(roll) {                                                      // how far the dart's lowest point is under its middle, rolled by roll
  if (!feet) {
    feet = []; const v = new V3();
    for (const p of parts) if (p.g === "dart" && p.k !== "dline") for (const m of p.meshes) if (!m.userData.joint) { const a = m.geometry.attributes.position; for (let i = 0; i < a.count; i += 17) feet.push(v.fromBufferAttribute(a, i).clone()); }
  }
  const R = new M4().makeRotationX(roll).multiply(LEVEL).multiply(new M4().makeTranslation(-dartC.x, -dartC.y, -dartC.z)), v = new V3(); let low = 0;
  for (const q of feet) low = Math.min(low, v.copy(q).applyMatrix4(R).z);
  return -low;
}
function pose({ sled = 0, dart = null, leg = 0, pod = 0, spin = 0, drive = 0, drum = 0, roverX = 0 }) {
  const back = AIM.clone().multiplyScalar(-M.stroke * sled), sledM = move(back), carried = dart === null;
  const D = dart ?? sledM.clone(), R = move(new V3(roverX, 0, 0));
  const jm = { "": new M4(), axle: new M4(),
    leg: about(piv.leg, EY, -leg * Math.PI / 180), podL: about(piv.podL, EY, pod * Math.PI / 180), podR: about(piv.podR, EY, pod * Math.PI / 180) };
  jm.augL = jm.podL.clone().multiply(about(piv.augL, EX, spin)); jm.augR = jm.podR.clone().multiply(about(piv.augR, EX, -spin));
  for (const p of parts) {
    let own = null;
    if (p.g === "launcher") {
      if (p.k === "sled" || p.k === "yoke") own = R.clone().multiply(sledM);
      else if (p.k === "springs") {                                              // they stretch from their front ends
        const a = new V3(164, p.c.y, 199), k = 1 + M.stroke * sled / 180, d = AIM, s = new M4().set(
          1 + (k - 1) * d.x * d.x, (k - 1) * d.x * d.y, (k - 1) * d.x * d.z, 0, (k - 1) * d.y * d.x, 1 + (k - 1) * d.y * d.y, (k - 1) * d.y * d.z, 0, (k - 1) * d.z * d.x, (k - 1) * d.z * d.y, 1 + (k - 1) * d.z * d.z, 0, 0, 0, 0, 1);
        own = R.clone().multiply(move(a)).multiply(s).multiply(move(a.clone().negate()));
      }
      else if (p.k === "big" || p.k === "drive" || p.k === "wgear" || p.k === "drum") {
        const a = p.k === "big" ? drive : p.k === "drive" ? -drive * 1.55 : drum; own = R.clone().multiply(about(p.c, new V3(0, 1, 0), a));
      } else own = R.clone();
    }
    for (const mesh of p.meshes) { mesh.matrix.copy(p.g === "dart" ? D.clone().multiply(jm[mesh.userData.joint] ?? jm[""]) : own); mesh.matrixWorldNeedsUpdate = true; }
    if (p.k === "rope") for (const mesh of p.meshes) mesh.visible = mesh.userData.mat !== "rope";
  }
  rover.position.x = roverX; wheels.forEach(w => w.rotation.y = roverX / 58);
  // rope: drum -> over the front of the rail -> the dart's tail
  const tail = new V3(11, 139.5, 106).applyMatrix4(D.clone()); if (carried) tail.x += roverX;
  const drumAt = new V3(-228 + roverX, 138, -60), front = new V3(178 + roverX, 139.5, 196);
  setRope(carried ? [drumAt, front.clone().add(back), tail] : [drumAt, front, tail]);
}

// flight from the rail to the ground, shortened
function flight(u) {
  const a = dartC.clone(), b = new V3(LAND, 140, rest(0)), p = a.clone().lerp(b, u); p.z += 4 * 330 * u * (1 - u);
  const slope = (b.z - a.z + 4 * 330 * (1 - 2 * u)) / (b.x - a.x), pitch = -Math.atan(slope);
  const along = lying(p.x, p.z, 0, pitch);
  const start = new M4(), k = ease(u * 6);                                     // out of the rail first, then along its path
  if (k >= 1) return along;
  const q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion().setFromRotationMatrix(along), q = q0.slerp(q1, k);
  const rot = new M4().makeRotationFromQuaternion(q);
  const c = dartC.clone().addScaledVector(AIM, u * 900).lerp(p, k);
  return start.copy(move(c)).multiply(rot).multiply(move(dartC.clone().negate()));
}

const rest = roll => GROUND + height(roll);
const sight = (() => { const g = new THREE.BufferGeometry().setFromPoints([new V3(), new V3()]), l = new THREE.Line(g, new THREE.LineDashedMaterial({ color: "#8fd0ff", dashSize: 22, gapSize: 16 })); l.visible = false; l.frustumCulled = false; world.add(l); return l; })();
function dirt(spots, t, spread, back = 0) {                                  // crumbs thrown up at these places
  crumbs.visible = true; const m = new M4();
  for (let j = 0; j < crumbs.count; j++) {
    const c = spots[j % spots.length], h = (j * 0.618 + t * 3.1) % 1, a = j * 2.4, r = 6 + spread * h * (0.4 + Math.abs(Math.sin(a * 3)));
    m.makeRotationZ(a + h * 5).setPosition(c.x + 8 + Math.cos(a) * r - back * h, c.y + Math.sin(a) * r, GROUND + 4 * 11 * h * (1 - h) + 2); crumbs.setMatrixAt(j, m);
  }
  crumbs.instanceMatrix.needsUpdate = true;
}
function sink(by) { machine.position.z = -by; }                              // rover and launcher sit this much deeper
function frame(i, t) {                                                        // t: 0..1 of the step
  crumbs.visible = false; sight.visible = false; ropeSag = 0; sink(0);
  shadow.visible = i >= 2; shadow.position.set(LAND + 60, 140, GROUND + 1.5);
  if (i === 0) {                                                             // wheels spin, the rover digs itself in
    const k = seg(t, 0.05, 0.9); pose({}); sink(SUNK * k); wheels.forEach((w, n) => w.rotation.y = t * 40 + n);
    if (t > 0.05 && t < 0.95) dirt([...wheels].map(w => new V3(w.position.x - 40, w.position.y, 0)), t, 30, 90);
  }
  if (i === 1) {
    const k = seg(t, 0.3, 0.92); pose({ sled: k, drive: k * 9 }); sink(SUNK);
    const p = sight.geometry.attributes.position, eye = byKey("watch").c; p.setXYZ(0, eye.x, eye.y, eye.z - SUNK); const u = seg(t, 0, 0.3); p.setXYZ(1, lerp(eye.x, LAND + 60, u), lerp(eye.y, 140, u), lerp(eye.z - SUNK, GROUND + 4, u)); p.needsUpdate = true; sight.computeLineDistances(); sight.visible = true;
  }
  if (i === 2) {                                                             // out of the rail, through the air, down
    sink(SUNK);
    if (t < 0.66) { const s = 1 - seg(t, 0.08, 0.14), u = clamp((t - 0.12) / 0.54); ropeSag = 40 * u; pose({ sled: s, dart: t < 0.12 ? null : flight(u), drive: 9, drum: -u * 25 }); shadow.visible = false; }
    else { const u = seg(t, 0.66, 0.92), bounce = Math.abs(Math.sin(u * Math.PI * 2)) * 60 * (1 - u), roll = u * 1.92; ropeSag = 120; pose({ dart: lying(LAND + u * 60, rest(roll) + bounce, roll, 0.25 * (1 - u)) }); shadow.position.x = LAND + u * 60; }
  }
  if (i === 3) {                                                             // stands up with its leg, folds the arms down, drills
    sink(SUNK); ropeSag = 120;
    const out = seg(t, 0.03, 0.3), inn = seg(t, 0.36, 0.48), leg = 150 * out * (1 - inn), roll = 1.92 * (1 - seg(t, 0.1, 0.32)), k = seg(t, 0.45, 0.66), d = seg(t, 0.63, 0.96);
    pose({ dart: lying(LAND + 60, rest(roll) - 12 * d, roll), leg, pod: 49.75 * k, spin: d * 60 });
    if (d > 0 && d < 1) dirt(byKey("drills").meshes.map(mesh => { mesh.geometry.computeBoundingBox(); const b = mesh.geometry.boundingBox, c = b.getCenter(new V3()), ends = [b.min.x, b.max.x].map(x => new V3(x, c.y, c.z).applyMatrix4(mesh.matrix)), [lo, hi] = ends.sort((p, q) => p.z - q.z); return lo.clone().lerp(hi, clamp((GROUND - lo.z) / Math.max(1, hi.z - lo.z))); }), t, 26);
  }
  if (i === 4) {                                                             // the rope comes tight, the rover climbs out
    const k = seg(t, 0.18, 0.92); ropeSag = 120 * (1 - seg(t, 0, 0.16));
    pose({ dart: lying(LAND + 60, rest(0) - 12, 0), pod: 49.75, roverX: k * 330, drum: k * 30 }); sink(SUNK * (1 - seg(t, 0.18, 0.5)));
  }
  if (i === 5) {                                                             // drills out, the winch fetches the dart onto its rail
    const out = seg(t, 0.04, 0.36), u = seg(t, 0.42, 0.94); ropeSag = 90 * (1 - u);
    const dart = t < 0.42 ? lying(LAND + 60, rest(0) - 12 * (1 - out), 0) : u >= 1 ? move(new V3(330, 0, 0)) : move(new V3(lerp(60, 330, u), 0, 0)).multiply(flight(1 - u));
    pose({ dart, pod: 49.75 * (1 - seg(t, 0.2, 0.42)), spin: -out * 60, roverX: 330, drum: 30 + u * 25 }); shadow.visible = u < 0.3;
    if (out > 0 && out < 1) dirt([new V3(LAND + 40, 125, 0), new V3(LAND + 40, 155, 0)], t, 22);
  }
  const open = i === 3 || i >= 4; if (soil.material.transparent !== open) { soil.material.transparent = open; soil.material.opacity = open ? 0.55 : 1; soil.material.depthWrite = !open; soil.material.needsUpdate = true; }
  redraw();
}
function howBox(i) {
  if (i === 0) return new THREE.Box3(new V3(-260, -140, GROUND - 60), new V3(200, 300, 170));
  if (i === 1) return new THREE.Box3(new V3(-260, -30, GROUND), new V3(420, 300, 230));
  if (i === 2) return new THREE.Box3(new V3(-250, 0, GROUND), new V3(LAND + 80, 280, 390));
  if (i === 3) return new THREE.Box3(new V3(LAND - 45, 100, GROUND - 45), new V3(LAND + 160, 180, GROUND + 95));
  return new THREE.Box3(new V3(-230, 0, GROUND), new V3(LAND + 140, 280, 230));
}
function step(i, play = true) {
  cur = i; select(null);
  document.querySelectorAll(".step").forEach((b, k) => b.setAttribute("aria-pressed", k === i));
  $("#how h2").textContent = `${i + 1}. ${STEPS[i][0]}`; $("#how p").textContent = STEPS[i][1];
  fit(howBox(i), i < 2 ? [-0.15, -1, 0.3] : i === 3 ? [0.55, -1, 0.3] : camDir("how"), 1.0);
  t0 = performance.now() + 650; playing = play; runs = 3; frame(i, play ? 0 : 1);
}
function enterHow(quick) { extras.visible = rover.visible = rope.visible = true; step(0); if (quick && fly) fly.t -= 1000; }
function leaveHow() {
  extras.visible = rover.visible = rope.visible = crumbs.visible = shadow.visible = sight.visible = false; playing = false; sink(0);
  for (const p of parts) for (const mesh of p.meshes) { mesh.matrix.identity(); mesh.matrixWorldNeedsUpdate = true; mesh.visible = true; }
}
if (CFG.how) STEPS.forEach((s, i) => { const b = document.createElement("button"); b.className = "step"; b.textContent = i + 1; b.setAttribute("aria-label", s[0]); b.onclick = () => step(i); $("#how .steps").append(b); });

// ------------------------------------------------------------------ build it, step by step (a config with "steps")
// A step: "move": {key: [x, y, z, start]} the parts that are new or move now, from that offset into place (start: 0..1, later ones wait);
// "hold": {"parts": "a b", "at": [x, y, z]} these are put together away from their place; "fit": keys the camera looks at; "camera": from where.
const BUILD = CFG.steps ?? [], FIRST = {}, glows = [], glowing = {};
BUILD.forEach((s, i) => { for (const k of Object.keys(s.move ?? {})) FIRST[k] ??= i; });
let bs = 0, bt = 1, bt0 = 0;
function glow(key) {
  if (!glowing[key]) { const m = material(key).clone(); const hsl = m.color.getHSL({}); if (hsl.l < 0.06) m.emissive.set("#a04a10"); else m.emissive.copy(m.color); glows.push(glowing[key] = m); }
  return glowing[key];
}
const heldAt = (s, k) => new V3(...(s.hold?.parts.split(" ").includes(k) ? s.hold.at : [0, 0, 0]));
function buildFrame(i, t) {
  const s = BUILD[i]; bt = t;
  for (const p of parts) {
    const mv = s.move?.[p.k], at = heldAt(s, p.k), there = (FIRST[p.k] ?? -1) <= i;
    if (mv) { const d = mv[3] ?? 0; at.addScaledVector(new V3(mv[0], mv[1], mv[2]), 1 - ease((t - d) / (1 - d))); }
    p.group.quaternion.identity(); p.group.position.copy(at); p.group.visible = there && (!s.fit || s.fit.split(" ").includes(p.k));      // a close-up shows only its own parts
    for (const m of p.meshes) m.material = p === selected ? material(m.userData.mat, 0, true) : mv ? glow(m.userData.mat) : material(m.userData.mat);
  }
  tryIt?.loose(!!s.thread);
  redraw();
}
function buildStep(i, quick = false) {
  bs = clamp(i, 0, BUILD.length - 1); selected = null; $("#card").hidden = true;
  const s = BUILD[bs];
  document.querySelectorAll(".step").forEach((b, k) => b.setAttribute("aria-pressed", k === bs));
  $("#how h2").textContent = `${bs + 1}. ${s.title}`; $("#how p").textContent = s.text;
  $("#back").disabled = bs === 0; $("#next").textContent = bs === BUILD.length - 1 ? "Start again" : "Next";
  const look = s.fit ? s.fit.split(" ") : parts.filter(p => (FIRST[p.k] ?? -1) <= bs).map(p => p.k), boxes = [];
  for (const p of parts) if (look.includes(p.k)) {
    const at = heldAt(s, p.k), mv = s.move?.[p.k];
    boxes.push(p.box.clone().translate(at)); if (mv) boxes.push(p.box.clone().translate(at.clone().add(new V3(mv[0], mv[1], mv[2]))));
  }
  fit(boxes, s.camera ?? camDir("steps"), 1.04, quick);
  playing = true; runs = 3; bt0 = performance.now() + 500; buildFrame(bs, 0);
}
if (BUILD.length && !CFG.how) BUILD.forEach((s, i) => { const b = document.createElement("button"); b.className = "step"; b.textContent = i + 1; b.setAttribute("aria-label", s.title); b.onclick = () => buildStep(i); $("#how .steps").append(b); });
$("#back").onclick = () => buildStep(bs - 1);
$("#next").onclick = () => buildStep(bs === BUILD.length - 1 ? 0 : bs + 1);
addEventListener("keydown", e => { if (view === "steps" && (e.key === "ArrowRight" || e.key === "ArrowLeft")) buildStep(bs + (e.key === "ArrowRight" ? 1 : -1)); });

// ------------------------------------------------------------------ run
let left = false;
addEventListener("pagehide", () => { left = true; renderer.dispose(); renderer.forceContextLoss(); });
addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); });
canvas.addEventListener("webglcontextrestored", () => { if (!left) location.reload(); });
let lastW = 0, lastH = 0, bench = false, quickLoop = false, balls = null;
const LOOP_EL = 0.45;
function loopFrame(u) {                                                       // u = 0..1, the last picture leads back into the first
  if (!quickLoop) {
    quickLoop = true; setView(CFG.views.find(v => !v.steps).id, true); document.body.classList.add("loop"); resize(); controls.enableDamping = false;
    balls = [0, 1].map(e => {                                                   // how far the camera must be so that no part leaves the picture at any angle
      const boxes = visibleBox(e), c = boxes.reduce((a, b) => a.union(b), new THREE.Box3()).getCenter(new V3()), tv = Math.tan(camera.fov * Math.PI / 360), o = new V3(), z = new V3(0, 0, 1);
      let far = 0;
      for (let i = 0; i < 72; i++) {
        const az = i / 72 * Math.PI * 2, d = new V3(Math.cos(LOOP_EL) * Math.cos(az), Math.cos(LOOP_EL) * Math.sin(az), Math.sin(LOOP_EL)), right = new V3().crossVectors(z, d).normalize(), up = new V3().crossVectors(d, right);
        for (const bx of boxes) for (let k = 0; k < 8; k++) {
          o.set(k & 1 ? bx.max.x : bx.min.x, k & 2 ? bx.max.y : bx.min.y, k & 4 ? bx.max.z : bx.min.z).sub(c);
          const y = o.dot(up); far = Math.max(far, o.dot(d) + Math.max(Math.abs(o.dot(right)) / (0.95 * tv), Math.abs(y) / ((y > 0 ? 0.82 : 0.92) * tv)));
        }
      }
      return { c, far };
    });
  }
  apart = seg(u, 0.1, 0.42) - seg(u, 0.6, 0.93); place(apart); show();
  const c = balls[0].c.clone().lerp(balls[1].c, apart), far = lerp(balls[0].far, balls[1].far, apart);
  const az = -1.05 + u * Math.PI * 2, d = new V3(Math.cos(LOOP_EL) * Math.cos(az), Math.cos(LOOP_EL) * Math.sin(az), Math.sin(LOOP_EL));
  camera.position.copy(c).addScaledVector(d, far); controls.target.copy(c); camera.lookAt(c); camera.updateMatrixWorld(); fly = null; renderer.render(scene, camera); dirty = false;
}
function resize() {
  const w = innerWidth, h = innerHeight; if (w === lastW && h === lastH) return; lastW = w; lastH = h;
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  if (ready) { if (view === "how") step(cur, false); else if (view === "steps") buildStep(bs, true); else if (view === "try") fit(tryIt.box(), camDir("try"), 1.0, true); else fit(visibleBox(apart), camDir(view), 1.02, true); }
  redraw();
}
addEventListener("resize", resize);
let sharp = Math.min(devicePixelRatio, 2), before = 0, slow = 0;
function pace(now) {                                                        // many slow pictures one after another: draw with fewer pixels from then on
  if (dirty && before && now - before < 400) slow = now - before > 45 ? slow + 1 : Math.max(0, slow - 1);
  before = dirty ? now : 0;
  if (slow < 12 || sharp <= 1 || window.GS_SHOTS) return;
  slow = 0; sharp = Math.max(1, sharp - 0.5); renderer.setPixelRatio(sharp); renderer.setSize(innerWidth, innerHeight, false); dirty = true;
}
function tick(now) {
  if (fly) {
    const u = ease((now - fly.t) / 650); camera.position.lerpVectors(fly.p0, fly.p1, u); controls.target.lerpVectors(fly.c0, fly.c1, u); if (u >= 1) fly = null; dirty = true;
  }
  if (view === "steps") {                                                    // the new part slides in, rests, and does it again; it glows all the time
    if (playing) {
      const u = (now - bt0) / 1700; buildFrame(bs, clamp(u)); if (u >= 2.2) { bt0 = now + 150; if (--runs <= 0) { playing = false; buildFrame(bs, 1); } }
      for (const m of glows) m.emissiveIntensity = playing ? 0.32 + 0.3 * Math.sin(now / 230) : 0.4;
      dirty = true;
    }
  }
  else if (view === "how" && playing) { const t = (now - t0) / (STEPS[cur][2] * 1000); frame(cur, clamp(t)); if (t >= 1.35) { t0 = now + 200; if (--runs <= 0) { playing = false; frame(cur, 1); } } }      // each step runs again and again
  controls.update();
  pace(now);
  if (dirty || bench) { dirty = false; renderer.render(scene, camera); names(); }
  requestAnimationFrame(tick);
}

// the second half: only the points the light model did not have, and the full corners; the shapes change where they stand
async function refine(light) {
  await new Promise((done, fail) => { if (window.GS_FULL) return done(); const tag = document.createElement("script"); tag.src = "model_full.js"; tag.onload = done; tag.onerror = fail; document.body.append(tag); });
  const buf = await unpack(window.GS_FULL); let since = performance.now(); const made = [];
  for (let n = 0; n < M.meshes.length; n++) {
    const [, , , vo, nc, , , vo2, vn, io2, ic] = M.meshes[n], pos = new Float32Array(vn * 3);
    points(light, vo, nc, pos, 0); points(buf, vo2, vn - nc, pos, nc); made.push(shape(pos, buf, io2, ic));
    since = await breathe(since);
  }
  list.forEach((mesh, n) => { mesh.geometry.dispose(); mesh.geometry = made[n]; });
  for (const [v, g] of Object.entries(merged)) { machine.remove(g); g.children.forEach(m => m.geometry.dispose()); delete merged[v]; }
  feet = null; window.GS_FULL = null; show(); reflections(); window.GS.full = true;
}

(async () => {
  const started = performance.now();
  let light;
  try { light = await unpack(); await build(light); }
  catch (e) { $("#load").textContent = "This browser cannot show the model"; throw e; }
  if (CFG.how) stage(); resize(); await new Promise(r => setTimeout(r)); ready = true; setView(CFG.views[0].id, true); await new Promise(r => setTimeout(r)); await renderer.compileAsync(scene, camera); renderer.render(scene, camera); $("#load").hidden = true; $("#poster").hidden = true;
  requestAnimationFrame(tick);
  window.GS = {                                                                   // for the tests and the loop
    full: M.meshes[0].length < 8, ready: performance.now() - started, parts, select, setView, step, loopFrame, buildStep, sharp: () => sharp, tryIt: () => tryIt, buildShow: t => { playing = false; window.GS.settle(); buildFrame(bs, t); }, at: () => bs, camera, frame: (i, t) => { playing = false; window.GS.settle(); frame(i, t); },
    settle: () => { if (fly) { camera.position.copy(fly.p1); controls.target.copy(fly.c1); fly = null; controls.update(); } dirty = true; },
    apart: v => { $("#apart").value = v * 1000; $("#apart").dispatchEvent(new Event("input")); }, partAt, info: () => renderer.info.render,
    fps: ms => new Promise(res => { let n = 0; const t = performance.now(); bench = true; const c = () => { camera.position.sub(controls.target).applyAxisAngle(new V3(0, 0, 1), 0.02).add(controls.target); n++; if (performance.now() - t < ms) requestAnimationFrame(c); else { bench = false; res(n * 1000 / (performance.now() - t)); } }; requestAnimationFrame(c); }),
  };
  if (!window.GS.full) refine(light).catch(e => console.error("the full model did not come", e));
})();
