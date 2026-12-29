// The toy rover teaches by doing: tap the parts together, push an anchor into the sand, thread a bar, turn the winch with a thumb.
// Millimetres, z up. All places and sizes come from the set's make.py (data block, see build_page.py).
import { WebGLRenderer, Scene, OrthographicCamera, Group, Mesh, BufferGeometry, BufferAttribute, BoxGeometry, TorusGeometry, TubeGeometry, CurvePath, LineCurve3,
  Raycaster, Vector2, MeshStandardMaterial, HemisphereLight, DirectionalLight, Vector3, Quaternion, Matrix4, Box3, DoubleSide } from "three";
import { toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";

const D = window.GS_D, G = D.geom, V3 = Vector3, M4 = Matrix4, $ = q => document.querySelector(q), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => (x = clamp(x), x * x * (3 - 2 * x));
// ---- by the set's sums (testkit/classroom/README.md), nothing printed or tried
const LIFT = { high: 30, low: 190 };                                   // grams of pull that lift the back of the rover
const ANCHORS = { anchor_plate: ["Flat plate", 110], anchor_screw: ["Screw", 55], anchor_peg: ["Round peg", 35] };   // grams at which the anchor gives way
const NAMES = { side_wheel_side: "Side plate with bars", side_pawl_side: "Other side plate", pawl: "Catch", winch: "Winch", wheels_rear: "Wheels", wheels_front: "Wheels", anchor_plate: "Flat plate", anchor_screw: "Screw", anchor_peg: "Round peg" };
const STEPS = [
  [["side_wheel_side"], "Tap the glowing part", "It is the side plate with the bars. On your table it lies flat, bars up."],
  [["pawl"], "The catch", "Tap the catch: it slides onto its bar, either way round."],
  [["side_pawl_side"], "Close the frame", "Tap the other side plate: press it on at both ends until it clicks."],
  [["winch"], "The winch", "Tap the winch. The catch swings out of its way first."],
  [["wheels_rear", "wheels_front"], "Wheels", "Tap a wheel pair: it presses up into the slots underneath."],
  [["wheels_rear", "wheels_front"], "Wheels", "And the other pair."],
];
const TRAY = ["side_wheel_side", "pawl", "wheels_rear", "anchor_peg", "side_pawl_side", "winch", "wheels_front", "anchor_screw", "anchor_plate"];
TRAY.splice(0, 9, "wheels_rear", "winch", "anchor_screw", "side_pawl_side", "anchor_peg", "pawl", "wheels_front", "anchor_plate", "side_wheel_side");   // not in the order one needs them

// ---- the scene
const stage = $("#stage"), canvas = $("#c"), renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new Scene(), camera = new OrthographicCamera(-1, 1, 1, -1, 1, 4000); camera.up.set(0, 0, 1);
scene.add(new HemisphereLight("#f4f7ff", "#8a7458", 3.4)); const sun = new DirectionalLight("#fff4e6", 2.4); sun.position.set(120, -260, 300); scene.add(sun);
const mat = (color, more = {}) => new MeshStandardMaterial({ color, roughness: 0.6, metalness: 0.05, side: DoubleSide, ...more });
const parts = {};
async function load() {
  const raw = atob(D.blob), b = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) b[i] = raw.charCodeAt(i);
  const buf = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  let since = performance.now();
  for (const [name, color, vo, vn, io, ic] of D.meshes) {
    const q = new Int16Array(buf, vo, vn * 3), pos = new Float32Array(vn * 3); for (let i = 0; i < pos.length; i++) pos[i] = q[i] * D.step;
    let geo = new BufferGeometry(); geo.setAttribute("position", new BufferAttribute(pos, 3)); geo.setIndex(new BufferAttribute(new Uint16Array(buf, io, ic).slice(), 1)); geo = toCreasedNormals(geo, Math.PI * 38 / 180);
    geo.computeBoundingBox(); const box = geo.boundingBox, c = box.getCenter(new V3()); geo.translate(-c.x, -c.y, -c.z);                  // turns round its own middle
    const mesh = new Mesh(geo, mat(color)), g = new Group(); g.add(mesh); scene.add(g); g.visible = false;
    parts[name] = { name, g, mesh, home: c, size: box.getSize(new V3()), in: 0, color };
    if (!name.startsWith("anchor")) { const ghost = new Mesh(geo, mat("#8fa6d8", { transparent: true, opacity: 0.09, depthWrite: false })); ghost.position.copy(c); scene.add(ghost); parts[name].ghost = ghost; }   // where it will go
    if (performance.now() - since > 40) { await new Promise(r => setTimeout(r)); since = performance.now(); }
  }
}
const slab = (color, x0, x1, y0, y1, z0, z1, more) => { const m = new Mesh(new BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat(color, more)); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); scene.add(m); return m; };
const AX = 168, props = new Group(); scene.add(props);
{
  const add = (...a) => props.add(slab(...a)); const front = G.pivot[0] + G.wheel;
  add("#343a44", -78, AX - 52, -44, 44, -7, -0.3); add("#8a2d22", front + 0.5, front + 24, -36, 36, 0, 14);
  add("#c9a66b", AX - 52, AX + 40, -34, 34, -55, -0.2, { transparent: true, opacity: 0.4, depthWrite: false });
  add("#3d4652", AX - 55, AX + 43, 34, 37, -58, 5); add("#3d4652", AX - 55, AX - 52, -37, 37, -58, 5); add("#3d4652", AX + 40, AX + 43, -37, 37, -58, 5); add("#3d4652", AX - 55, AX + 43, -37, 37, -61, -55);
  props.visible = false;
}
const rings = {};                                                       // the two bars one can thread
for (const k of ["high", "low"]) { const r = new Mesh(new TorusGeometry(8, 1.6, 10, 36), mat("#f0b429", { emissive: "#c98a10" })); r.position.set(G[k][0], 0, G[k][1] - 3); r.rotation.x = Math.PI / 2; r.visible = false; scene.add(r); rings[k] = r; }
const rope = new Mesh(new BufferGeometry(), mat("#ff4a38", { emissive: "#c02a1c" })); rope.visible = false; rope.frustumCulled = false; scene.add(rope);
const flash = new Mesh(new TorusGeometry(1, 0.07, 8, 40), mat("#ffd34d", { emissive: "#ffd34d", transparent: true })); flash.visible = false; scene.add(flash);

// ---- state
const S = { phase: "build", step: 0, anchor: null, line: null, turn: 0, pull: 0, lift: 0, give: 0, seen: {}, fly: null, sound: false };
const START = { yaw: 0.31, pitch: 0.313, zoom: 1, px: 0, py: 0 };
let view = { dir: new V3(), ...START }, W = 1, H = 1, scale = 1, dirty = false;
const redraw = () => { if (!dirty) { dirty = true; requestAnimationFrame(tick); } };
const right = new V3(), up = new V3();
function look() {                                                       // what has to be in the picture now, and where the tray lies below it
  W = stage.clientWidth; H = stage.clientHeight; renderer.setSize(W, H, false);
  view.dir.set(Math.sin(view.yaw) * Math.cos(view.pitch), -Math.cos(view.yaw) * Math.cos(view.pitch), Math.sin(view.pitch));
  const trayOn = S.phase === "build" || S.phase === "anchor", share = S.phase === "build" ? 0.47 : S.phase === "anchor" ? 0.7 : 1;
  const b = S.phase === "apart" ? new Box3(new V3(-72, -60, -148), new V3(72, 50, 122)) : S.phase === "build" ? new Box3(new V3(-68, -34, 0), new V3(68, 30, 106)) : new Box3(new V3(-70, -34, -50), new V3(AX + 42, 30, 108));
  const c = b.getCenter(new V3()), d = view.dir; right.crossVectors(new V3(0, 0, 1), d).normalize(); up.crossVectors(d, right);
  let rx = 0, uy = 0; for (let i = 0; i < 8; i++) { const p = new V3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).sub(c); rx = Math.max(rx, Math.abs(p.dot(right))); uy = Math.max(uy, Math.abs(p.dot(up))); }
  scale = Math.min(W * 0.49 / rx, H * share * 0.47 / uy);              // pixels per millimetre
  scale *= view.zoom;
  const shift = (H * (1 - share) / 2) / scale, mid = c.clone().addScaledVector(up, -shift).addScaledVector(right, -view.px / scale).addScaledVector(up, view.py / scale);
  camera.left = -W / 2 / scale; camera.right = W / 2 / scale; camera.top = H / 2 / scale; camera.bottom = -H / 2 / scale; camera.updateProjectionMatrix();
  camera.position.copy(mid).addScaledVector(d, 1500); camera.lookAt(mid); camera.updateMatrixWorld(); view.mid = mid; view.share = share; view.tray = trayOn;
  layTray();
}
const toScreen = p => { const q = p.clone().project(camera); return [(q.x + 1) / 2 * W, (1 - q.y) / 2 * H]; };
const fromScreen = (x, y) => view.mid.clone().addScaledVector(right, (x - W / 2) / scale).addScaledVector(up, (H / 2 - y) / scale).addScaledVector(view.dir, 250);
const trayPose = {};
function layTray() {
  const box = $("#tray"); box.innerHTML = "";
  const names = S.phase === "build" ? TRAY : S.phase === "anchor" ? ["anchor_peg", "anchor_screw", "anchor_plate"] : [];
  const cols = 3, rows = Math.ceil(names.length / cols) || 1, top = H * view.share + 4, cw = W / cols, ch = (H - top - 2) / rows;
  names.forEach((n, i) => {
    const p = parts[n]; if (!p || p.in) return;
    const x = (i % cols) * cw, y = top + Math.floor(i / cols) * ch;
    const b = document.createElement("button"); b.className = "cell"; b.style.cssText = `left:${x + 3}px;top:${y + 2}px;width:${cw - 6}px;height:${ch - 4}px`; b.textContent = NAMES[n]; b.dataset.part = n; b.onclick = () => tap(n); box.append(b);
    // lying in the tray: its broad side to the looker, as large as its cell allows
    const lie = lay(p), r = Math.min((cw - 16) / (lie.w * scale), (ch - 22) / (lie.h * scale), 1 / view.zoom);
    trayPose[n] = { at: fromScreen(x + cw / 2, y + (ch - 12) / 2), q: lie.q, s: r };
  });
}
function lay(p) {                                                       // turn a part so that its two longest sides face the camera, the longest across
  const e = [["x", p.size.x], ["y", p.size.y], ["z", p.size.z]].sort((a, b) => b[1] - a[1]), unit = k => new V3(k === "x" ? 1 : 0, k === "y" ? 1 : 0, k === "z" ? 1 : 0);
  const a = unit(e[0][0]), b = unit(e[1][0]), n = new V3().crossVectors(a, b);
  const from = new M4().makeBasis(a, b, n), to = new M4().makeBasis(right, up, view.dir);
  return { q: new Quaternion().setFromRotationMatrix(to.multiply(from.transpose())), w: e[0][1], h: e[1][1] };
}

// ---- where everything is now
function turnAbout(x, z, a) { return new M4().makeTranslation(x, 0, z).multiply(new M4().makeRotationY(a)).multiply(new M4().makeTranslation(-x, 0, -z)); }
function homeMatrix(n) {                                                // a built part's place, with everything that moves it
  const p = parts[n], m = new M4().makeTranslation(p.home.x, p.home.y, p.home.z);
  if (n.startsWith("anchor")) return turnAbout(AX, -30, -0.42 * S.give).premultiply(new M4().makeTranslation(-30 * S.give, 0, 5 * S.give)).multiply(new M4().makeTranslation(AX, 0, -G.sink)).multiply(m);
  if (n === "winch") m.premultiply(turnAbout(G.winch[0], G.winch[1], S.turn));
  if (n === "pawl" && S.swing) m.premultiply(turnAbout(G.catch[0], G.catch[1], S.swing * G.swing * Math.PI / 180));
  return m.premultiply(turnAbout(G.pivot[0], G.pivot[1], S.lift));
}
// taken apart: how far each part moves when the slider is at the end, and what it is, in plain words by its looks
const APART = {
  side_wheel_side: [[0, -42, 0], "Blue side with pegs", "One wall of the rover. Its round bars hold both walls together and carry the thread."],
  side_pawl_side: [[0, 42, 0], "Blue side with holes", "The other wall. It clicks onto the pegs and closes the frame."],
  winch: [[0, -84, 34], "Orange wheel on a shaft", "The winch: you turn it by hand and it winds the thread in."],
  pawl: [[0, 0, 78], "Yellow cross", "The catch: it drops onto the teeth so the winch cannot turn back."],
  wheels_rear: [[-34, 0, -30], "Black wheels, back", "Two wheels and their axle in one piece."],
  wheels_front: [[34, 0, -30], "Black wheels, front", "They stand against the book, so the rover cannot roll."],
  anchor_plate: [[0, 0, 0], "Wide grey blade", "An anchor. Widest towards the pull, so by our sums it holds most."],
  anchor_screw: [[0, 0, 0], "Grey screw", "An anchor. Narrower than the blade: by our sums it holds about half as much."],
  anchor_peg: [[0, 0, 0], "Grey round stick", "An anchor. The narrowest, so by our sums it holds least."],
};
const BESIDE = { anchor_plate: -62, anchor_screw: -98, anchor_peg: -134 };
function apartMatrix(n) {
  const p = parts[n], o = APART[n][0], k = S.apart;
  if (n.startsWith("anchor")) return new M4().makeTranslation(0, 0, BESIDE[n]).multiply(new M4().makeRotationY(Math.PI / 2));      // lying under the rover, one below the other
  return new M4().makeTranslation(p.home.x + o[0] * k, p.home.y + o[1] * k, p.home.z + o[2] * k);
}
function place() {
  for (const p of Object.values(parts)) {
    const f = S.fly?.name === p.name ? S.fly : null, t = trayPose[p.name];
    if (S.phase === "apart") { apartMatrix(p.name).decompose(p.g.position, p.g.quaternion, p.g.scale); p.g.visible = true; }
    else if (p.in || f) {
      homeMatrix(p.name).decompose(p.g.position, p.g.quaternion, p.g.scale);
      if (f) { const u = ease(f.u); p.g.position.lerpVectors(f.from.at, p.g.position.clone(), u); p.g.position.z += Math.sin(Math.PI * u) * 45; p.g.quaternion.slerpQuaternions(f.from.q, p.g.quaternion.clone(), u); p.g.scale.setScalar(f.from.s + (1 - f.from.s) * u); }
      p.g.visible = true;
    } else if (t && (S.phase === "build" || (S.phase === "anchor" && p.name.startsWith("anchor")))) { p.g.position.copy(t.at); p.g.quaternion.copy(t.q); p.g.scale.setScalar(t.s); p.g.visible = true; }
    else p.g.visible = false;
  }
  for (const p of Object.values(parts)) if (p.ghost) p.ghost.visible = S.phase === "build" && !p.in && S.fly?.name !== p.name;
  props.visible = S.phase !== "build" && S.phase !== "apart";
  for (const k in rings) rings[k].visible = S.phase === "thread" && S.want === k;
  rope.visible = !!S.line && S.phase !== "thread" && S.phase !== "apart";
  if (rope.visible) thread();
}
function thread() {
  const R = turnAbout(G.pivot[0], G.pivot[1], S.lift), y = G.line_y, drum = new V3(G.winch[0], y, G.winch[1] + 6).applyMatrix4(R), over = new V3(G[S.line][0], y, G[S.line][1]).applyMatrix4(R);
  const hole = new V3(AX, y, G.hole).applyMatrix4(turnAbout(AX, -30, -0.42 * S.give).premultiply(new M4().makeTranslation(-30 * S.give, 0, 5 * S.give)));
  const pts = [drum, over, S.anchor ? hole : new V3(AX - 40, y, 2)], path = new CurvePath(); for (let i = 1; i < pts.length; i++) path.add(new LineCurve3(pts[i - 1], pts[i]));
  rope.geometry.dispose(); rope.geometry = new TubeGeometry(path, 48, 1.1, 6, false);
}

// ---- words
function words() {
  let h = "", t = "";
  if (S.phase === "apart") { const a = APART[S.lit]; h = a ? a[1] : "Tap a part"; t = a ? a[2] : "Slide to pull the rover apart. Turn it with one finger."; }
  else if (S.phase === "build") [, h, t] = STEPS[S.step];
  else if (S.phase === "anchor") { h = "Push an anchor into the sand"; t = "Guess first: which of the three holds most? Tap one."; }
  else if (S.phase === "thread") { h = S.want === "high" ? "Thread it high" : "Now thread it low"; t = `Tap the yellow ring: the thread goes over the ${S.want} bar. A book stands against the front wheels: the rover is stuck.`; }
  else if (S.phase === "turn") {
    if (S.lift > 0.02) { h = "It tips"; t = `The back lifted at about ${LIFT.high} g: the thread is 75 mm above the axle, a long lever. The winch did not pull harder.`; }
    else if (S.give > 0.02) { h = "It pulls"; t = `All four wheels stayed down. The ${ANCHORS[S.anchor][0].toLowerCase()} gave way at about ${ANCHORS[S.anchor][1]} g; the back would need ${LIFT.low} g, 1 cm above the axle.`; }
    else { h = "Turn the winch"; t = "Circle the wheel below with your thumb. The catch lets it turn one way only. What gives way first?"; }
  } else { h = "That is the lesson"; t = "Pull low. And an anchor holds by the width it shows to the pull, not by looking clever."; }
  $("#h").textContent = h; $("#t").textContent = t;
  $("#dial").hidden = S.phase !== "turn"; $("#meter").hidden = S.phase !== "turn"; $("#end").hidden = S.phase !== "end"; $("#acts").hidden = S.phase !== "turn" || !(S.lift > 0.02 || S.give > 0.02);
  $("#go").textContent = S.line === "high" ? "Now the low bar" : "Done";
  $("#meter").innerHTML = `<b>${Math.round(S.pull)}</b> g <small>pull, by our sums</small>`;
  $("#count").textContent = S.phase === "build" ? `${S.step} of 6 parts` : "";
  $("#pull-apart").hidden = S.phase !== "apart"; $("#take").textContent = S.phase === "apart" ? "Back to building" : "Take it apart";
}

// ---- doing
function click(at) {
  flash.position.copy(at); flash.userData.t = 0; flash.visible = true;
  if (!S.sound) return; const a = (click.a ??= new AudioContext()), o = a.createOscillator(), g = a.createGain();
  o.type = "square"; o.frequency.value = 1900; g.gain.setValueAtTime(0.12, a.currentTime); g.gain.exponentialRampToValueAtTime(0.001, a.currentTime + 0.05); o.connect(g).connect(a.destination); o.start(); o.stop(a.currentTime + 0.06);
}
const anims = [];
const anim = (ms, fn) => new Promise(done => { anims.push({ t: null, ms, fn, done }); redraw(); });
let busy = false;
async function tap(name) {
  if (busy) return;
  if (S.phase === "build" && !(STEPS[S.step][0].includes(name) && !parts[name].in)) {       // the wrong part stays where it lies
    const b = $(`[data-part=${name}]`); b.classList.remove("no"); void b.offsetWidth; b.classList.add("no"); $("#t").textContent = `Not yet. ${STEPS[S.step][2]}`; return;
  }
  if (S.phase !== "build" && !(S.phase === "anchor" && name.startsWith("anchor"))) return;
  busy = true; $(`[data-part=${name}]`)?.remove();
  if (name === "winch") await anim(450, u => S.swing = ease(u));
  S.fly = { name, u: 0, from: trayPose[name] }; await anim(650, u => S.fly.u = u);
  parts[name].in = 1; S.fly = null; click(parts[name].g.position.clone());
  if (name === "winch") await anim(450, u => S.swing = 1 - ease(u));
  if (S.phase === "build") { S.step++; if (S.step === STEPS.length) { await anim(500, () => {}); S.phase = "anchor"; look(); } }
  else { S.anchor = name; await anim(300, () => {}); S.phase = "thread"; S.want = S.seen.high ? "low" : "high"; look(); }
  busy = false; words(); redraw(); marks();
}
function marks() {                                                      // the part that is next glows, in the tray too
  const next = S.phase === "build" ? STEPS[S.step][0].filter(n => !parts[n].in) : [];
  for (const p of Object.values(parts)) { p.mesh.material.emissive.set(next.includes(p.name) ? p.color : "#000000"); p.mesh.material.emissiveIntensity = next.includes(p.name) ? 0.55 : 0; }
  for (const b of document.querySelectorAll(".cell")) b.classList.toggle("next", next.includes(b.dataset.part));
  redraw();
}
function threadIt() { if (S.phase !== "thread") return; S.line = S.want; S.phase = "turn"; S.pull = 0; S.lift = 0; S.give = 0; click(rings[S.line].position.clone()); words(); look(); redraw(); }
function wind(rad) {                                                    // the thumb turned the wheel by rad, forwards
  if (S.phase !== "turn" || rad <= 0 || busy || S.lift > 0.02 || S.give > 0.02) return;
  const before = Math.floor(S.turn / (2 * Math.PI) * G.teeth);
  S.turn += rad; S.pull += rad / (2 * Math.PI) * 45; $("#knob").style.transform = `rotate(${S.turn}rad)`;
  if (Math.floor(S.turn / (2 * Math.PI) * G.teeth) !== before && S.sound) click(parts.winch.g.position.clone());
  const limit = S.line === "high" ? LIFT.high : ANCHORS[S.anchor][1];
  if (S.pull >= limit) {
    S.pull = limit; busy = true;
    anim(900, u => { if (S.line === "high") S.lift = 0.5 * ease(u); else S.give = ease(u); }).then(() => { busy = false; S.seen[S.line] = 1; words(); redraw(); });
    if (S.line === "high") S.lift = 0.03; else S.give = 0.03;
    words();
  } else words();
  redraw();
}
function go() {
  if (S.line === "high") { S.phase = "thread"; S.want = "low"; S.lift = 0; S.line = null; }
  else S.phase = "end";
  words(); look(); redraw();
}
function again(anchorOnly) {
  S.turn = 0; S.pull = S.lift = S.give = 0; S.line = null; S.seen = {};
  if (anchorOnly) { parts[S.anchor].in = 0; S.anchor = null; S.phase = "anchor"; }
  else { for (const p of Object.values(parts)) p.in = 0; S.anchor = null; S.step = 0; S.phase = "build"; }
  words(); look(); marks();
}

// ---- take it apart, at any time, and come back to where one was
let held = null;
function light(name) {
  S.lit = name;
  for (const p of Object.values(parts)) { p.mesh.material.emissive.set(p.name === name ? "#ff8a2a" : "#000000"); p.mesh.material.emissiveIntensity = p.name === name ? 0.6 : 0; }
  words(); redraw();
}
function takeApart() {
  if (busy) return;
  if (S.phase === "apart") { Object.assign(view, START); S.phase = held; S.lit = null; words(); look(); light(null); marks(); return; }
  held = S.phase; S.phase = "apart"; S.apart = +$("#apart").value / 1000; Object.assign(view, START, { yaw: 0.75, pitch: 0.42 }); light(null); look(); redraw();
}
$("#take").onclick = takeApart;
$("#apart").addEventListener("input", e => { S.apart = e.target.value / 1000; redraw(); });

// ---- one finger turns, two fingers move and zoom, twice goes back to the start view
const touch = new Map(); let pinch = null, began = null, tappedAt = -1e9;
const ray = new Raycaster();
function partUnder(x, y) {
  const r = canvas.getBoundingClientRect(); ray.setFromCamera(new Vector2((x - r.left) / W * 2 - 1, 1 - (y - r.top) / H * 2), camera);
  const hit = ray.intersectObjects(Object.values(parts).filter(p => p.g.visible).map(p => p.mesh), false)[0];
  return hit ? Object.values(parts).find(p => p.mesh === hit.object).name : null;
}
canvas.addEventListener("pointerdown", e => { touch.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture?.(e.pointerId); began = touch.size === 1 ? [e.clientX, e.clientY, e.timeStamp] : null; pinch = null; });
canvas.addEventListener("pointermove", e => {
  const was = touch.get(e.pointerId); if (!was) return; const now = [e.clientX, e.clientY]; touch.set(e.pointerId, now);
  if (touch.size === 1) { if (began && Math.hypot(now[0] - began[0], now[1] - began[1]) < 8) return; view.yaw -= (now[0] - was[0]) * 0.01; view.pitch = clamp(view.pitch + (now[1] - was[1]) * 0.008, -0.1, 1.45); }
  else {
    const [a, b] = [...touch.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    if (pinch) { view.zoom = clamp(view.zoom * d / pinch.d, 0.6, 3.5); view.px += m[0] - pinch.m[0]; view.py += m[1] - pinch.m[1]; }
    pinch = { d, m };
  }
  look(); marks();
});
const lifted = e => {
  if (!touch.delete(e.pointerId)) return; pinch = null;
  if (e.type !== "pointerup" || !began || Math.hypot(e.clientX - began[0], e.clientY - began[1]) >= 8 || e.timeStamp - began[2] > 600) return;
  if (e.timeStamp - tappedAt < 400) { tappedAt = -1e9; Object.assign(view, START); look(); marks(); return; }
  tappedAt = e.timeStamp;
  if (S.phase === "apart") light(partUnder(e.clientX, e.clientY));
  else if (S.phase === "thread") { const r = canvas.getBoundingClientRect(), [x, y] = toScreen(rings[S.want].position); if (Math.hypot(e.clientX - r.left - x, e.clientY - r.top - y) < 48) threadIt(); }
};
for (const t of ["pointerup", "pointercancel"]) canvas.addEventListener(t, lifted);

// ---- hands
let last = null;
const dial = $("#dial"), angleAt = e => { const r = dial.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2); };
dial.addEventListener("pointerdown", e => { last = angleAt(e); dial.setPointerCapture?.(e.pointerId); e.preventDefault(); });
dial.addEventListener("pointermove", e => { if (last === null) return; const a = angleAt(e), d = Math.atan2(Math.sin(a - last), Math.cos(a - last)); last = a; wind(d); });
for (const t of ["pointerup", "pointercancel"]) dial.addEventListener(t, () => last = null);
dial.addEventListener("keydown", e => { if (["ArrowRight", "ArrowUp", " ", "Enter"].includes(e.key)) { wind(0.5); e.preventDefault(); } });
$("#ring").onclick = threadIt; $("#go").onclick = go; $("#other").onclick = () => again(true); $("#again").onclick = () => again(false);
$("#sound").onclick = () => { S.sound = !S.sound; $("#sound").setAttribute("aria-pressed", S.sound); $("#sound").textContent = S.sound ? "Sound on" : "Sound off"; };

// ---- drawing, only while something happens
function tick(now) {
  dirty = false;
  for (let i = anims.length - 1; i >= 0; i--) { const a = anims[i]; a.t ??= now; const u = clamp((now - a.t) / a.ms); a.fn(u); if (u >= 1) { anims.splice(i, 1); a.done(); } }
  place();
  if (flash.visible) { const t = (flash.userData.t += 1 / 22); flash.scale.setScalar(6 + 34 * t); flash.quaternion.copy(camera.quaternion); flash.material.opacity = 1 - t; if (t >= 1) flash.visible = false; }
  renderer.render(scene, camera);
  const b = $("#ring"); b.hidden = S.phase !== "thread";
  if (!b.hidden) { const [x, y] = toScreen(rings[S.want].position); b.style.left = x + "px"; b.style.top = y + "px"; b.setAttribute("aria-label", `Thread the ${S.want} bar`); }
  if (anims.length || flash.visible) redraw();
}
// on your table (true size): iPhone and iPad open the .usdz, Android the .glb over https
{
  const a = $("#ar"), name = a.dataset.ar, ios = document.createElement("a").relList?.supports?.("ar"), android = /Android/i.test(navigator.userAgent) && location.protocol === "https:";
  if (name && (ios || android)) {
    const img = new Image(); img.alt = "Put it on your table"; img.src = "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="304" height="80"><text x="152" y="50" text-anchor="middle" font-family="-apple-system,system-ui,Roboto,sans-serif" font-size="25" font-weight="700" letter-spacing="1.5" fill="#eef1f4">ON YOUR TABLE</text></svg>'); a.append(img); a.hidden = false;
    a.href = ios ? `${name}.usdz#allowsContentScaling=0` : "intent://arvr.google.com/scene-viewer/1.0?file=" + encodeURIComponent(new URL(name + ".glb", location.href).href) + "&mode=ar_preferred&resizable=false#Intent;scheme=https;package=com.google.android.googlequicksearchbox;action=android.intent.action.VIEW;end;";
  }
}
(async () => {
  await load(); $("#load").hidden = true;
  words(); look(); marks();
  new ResizeObserver(() => { look(); marks(); }).observe(stage);
  window.TE = { S, view, takeApart, light, toScreen, parts, tap, threadIt, wind, go, again, busy: () => busy || anims.length > 0 };
})().catch(e => { $("#load").textContent = "This browser cannot show the model"; throw e; });
addEventListener("pagehide", () => { renderer.dispose(); renderer.forceContextLoss(); }); addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
canvas.addEventListener("webglcontextlost", e => e.preventDefault()); canvas.addEventListener("webglcontextrestored", () => location.reload());
