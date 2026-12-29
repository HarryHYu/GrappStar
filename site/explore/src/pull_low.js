// "Pull low": how high may the rope leave a rover that pulls itself out of sand? Built into ../pull_low.html by pull_low.py. Centimetres, y up, x forward.
import { WebGLRenderer, Scene, OrthographicCamera, Group, Mesh, BoxGeometry, CylinderGeometry, TorusGeometry, MeshLambertMaterial, HemisphereLight, DirectionalLight, Vector3, Color } from "three";

// ---- numbers, all calculated from guesses, nothing tested
// docs/report/paper/where_it_helps/rope_rule/ROPE_RULE.md: wheelbase of the model rover; 1 kg kit aboard; balance point in the middle; tipping: pull x height = weight x (distance balance point - front axle)
// docs/report/paper/where_it_helps/target/target_now.txt, "ROPE, third set, 55 N, sits 90": of 100 rovers that need more than reversing, the anchor saves, rope 55 / 18 / 8 cm up
const ROVERS = { 5: { base: 30, third: 10, out: [[8, 34.4], [18, 25.2], [55, 6.3]] }, 7: { base: 34, third: 11, out: [[8, 28.9], [18, 24.7], [55, 7.4]] }, 10: { base: 38, third: 13, out: [[8, 23.0], [18, 21.8], [55, 8.6]] } };
const G = 9.81, LOW = 5, HIGH = 55, YAW = 0.22, EL = 0.14;      // the angle it is looked at from
const $ = q => document.querySelector(q), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const state = { kg: 5, h: 30, pull: 40 };
const facts = () => {
  const r = ROVERS[state.kg], weight = (state.kg + 1) * G, a = r.base / 2, tipAt = weight * a / state.h, tips = state.pull > tipAt;
  let out = null; const p = r.out;
  if (state.h >= p[0][0]) for (let i = 1; i < p.length; i++) if (state.h <= p[i][0]) { out = p[i - 1][1] + (p[i][1] - p[i - 1][1]) * (state.h - p[i - 1][0]) / (p[i][0] - p[i - 1][0]); break; }
  const rear = Math.max(0, (weight * a - state.pull * state.h) / r.base);
  return { r, weight, tipAt, tips, out, calculated: p.some(q => q[0] === state.h), rear, front: weight - rear };
};

// ---- the drawing
const stage = $("#stage"), canvas = $("#c"), renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new Scene(), camera = new OrthographicCamera(-1, 1, 1, -1, 1, 1000);
scene.add(new HemisphereLight("#eaf0ff", "#3a2f22", 2.2)); const sun = new DirectionalLight("#fff4e6", 1.6); sun.position.set(40, 80, 90); scene.add(sun);
const mat = c => new MeshLambertMaterial({ color: c });
const add = (to, geo, c, x, y, z, rx = 0) => { const m = new Mesh(geo, mat(c)); m.position.set(x, y, z); m.rotation.x = rx; to.add(m); return m; };
const rover = new Group(), body = new Group(); scene.add(rover); rover.add(body);        // rover: its origin is where the front wheels touch the floor
let guide, sandTop = 0, builtKg = 0, angle = 0;
function makeRover() {
  body.clear(); builtKg = state.kg;
  const { base } = ROVERS[state.kg], R = 6 * (state.kg / 5) ** 0.29, deck = base / 2, half = base * 0.42;
  for (const x of [0, -base]) {
    add(body, new CylinderGeometry(1, 1, half * 2, 12), "#8d929a", x, R, 0, Math.PI / 2);
    for (const z of [-half, half]) { add(body, new CylinderGeometry(R, R, 5, 28), "#24262c", x, R, z, Math.PI / 2); add(body, new CylinderGeometry(R * 0.42, R * 0.42, 5.6, 20), "#e8622c", x, R, z, Math.PI / 2); for (let i = 0; i < 4; i++) { const b = add(body, new BoxGeometry(1.1, R * 1.5, 5.8), "#4a4e57", x, R, z); b.rotation.z = i * Math.PI / 4; } }
  }
  add(body, new BoxGeometry(base + 8, 3.5, half * 1.5), "#2456c9", -base / 2, deck - 1.75, 0);
  add(body, new BoxGeometry(base * 0.42, 6, half * 0.9), "#9da3ab", -base * 0.6, deck + 3, 0);
  add(body, new CylinderGeometry(3, 3, 7, 20), "#e8622c", -base * 0.2, deck + 3, 0, Math.PI / 2);                 // the winch
  add(body, new BoxGeometry(1.6, HIGH + 3, 1.6), "#6d7380", mast(), (HIGH + 3) / 2 + 1, 0);                           // a mast to carry the guide
  add(body, new BoxGeometry(4.5, 0.6, 2), "#f0b429", mast(), ROVERS[state.kg].third, 0);                              // a third of the wheelbase
  guide = add(body, new TorusGeometry(2.1, 0.7, 10, 24), "#f0b429", mast(), state.h, 0); guide.rotation.y = Math.PI / 2;
  add(body, new BoxGeometry(mast() + 3, 1.6, 3), "#6d7380", mast() / 2, deck - 2.5, 0);
  sandTop = R * 0.75;
}
const mast = () => 6 * (state.kg / 5) ** 0.29 + 4;
const sand = new Mesh(new BoxGeometry(400, 40, 52), new MeshLambertMaterial({ color: "#b89463", transparent: true, opacity: 0.62, depthWrite: false })); scene.add(sand);
let view = { x0: -50, x1: 40, y0: -12, y1: 62 };
function frameCamera() {
  const w = stage.clientWidth, h = stage.clientHeight, base = ROVERS[state.kg].base;
  renderer.setSize(w, h, false);
  let width = base + 44, height = 82; const cx = -base / 2 + 4; if (width / height < w / h) width = height * w / h; else height = width * h / w;
  view = { x0: cx - width / 2, x1: cx + width / 2, y0: -19, y1: -19 + height };
  camera.left = view.x0; camera.right = view.x1; camera.top = view.y1; camera.bottom = view.y0; camera.updateProjectionMatrix();
  camera.position.set(0, 0, 0); camera.rotation.set(-EL, -YAW, 0, "YXZ"); camera.translateZ(300); camera.updateMatrixWorld();
}
const px = v => { const q = v.clone().project(camera); return { x: (q.x + 1) / 2 * stage.clientWidth, y: (1 - q.y) / 2 * stage.clientHeight }; };

// ---- arrows and words on top
const svg = $("#over");
function draw() {
  if (builtKg !== state.kg) makeRover();
  const f = facts(), { base } = f.r; guide.position.y = state.h;
  body.position.set(0, 0, 0); rover.rotation.z = -0;
  rover.rotation.z = -angle; sand.position.set(0, sandTop - 20, -4); sand.scale.set(1, 1, 1);
  rover.updateMatrixWorld(true);
  const at = (x, y) => px(new Vector3(x, y, 0).applyMatrix4(rover.matrixWorld));
  const exit = at(mast(), state.h), com = at(-base / 2, base / 2 + 1), rearC = at(-base, 0), frontC = at(0, 0), ball = at(-base * 0.2, base / 2 + 3);
  const scale = Math.min(stage.clientHeight * 0.34, stage.clientWidth * 0.34) / Math.max(100, f.weight);          // pixels per newton
  let s = "";
  const arrow = (a, dx, dy, color, label, side = 1) => {
    const len = Math.hypot(dx, dy); if (len < 2) return `<text x="${a.x}" y="${a.y + 14}" fill="${color}" text-anchor="middle">${label}</text>`;
    const ux = dx / len, uy = dy / len, b = { x: a.x + dx, y: a.y + dy }, head = Math.min(11, len * 0.6);
    return `<line x1="${a.x}" y1="${a.y}" x2="${b.x - ux * head}" y2="${b.y - uy * head}" stroke="${color}" stroke-width="4.5"/><path d="M${b.x},${b.y} L${b.x - ux * head - uy * head * 0.55},${b.y - uy * head + ux * head * 0.55} L${b.x - ux * head + uy * head * 0.55},${b.y - uy * head - ux * head * 0.55} Z" fill="${color}"/><text x="${clamp(b.x, 44, stage.clientWidth - 44)}" y="${dy > 0 ? b.y + 13 : dy < 0 ? a.y + 13 : b.y - (len < 60 ? 32 : 9) * side}" fill="${color}" text-anchor="middle">${label}</text>`;
  };
  // the rope: from the winch over the guide, level to the anchor far ahead
  s += `<polyline points="${ball.x},${ball.y} ${exit.x},${exit.y} ${stage.clientWidth},${exit.y}" fill="none" stroke="#ff5a44" stroke-width="2"/>`;
  s += `<text x="${stage.clientWidth - 6}" y="${exit.y + 15}" text-anchor="end" fill="#ff8a78">to the anchor</text>`;
  s += arrow({ x: exit.x + 24, y: exit.y }, Math.min(state.pull * scale, stage.clientWidth - exit.x - 34), 0, "#ff5a44", `pull ${state.pull} N`);
  s += arrow(com, 0, f.weight * scale * 0.55, "#eef1f4", `weight ${Math.round(f.weight)} N`);
  s += arrow({ x: frontC.x, y: frontC.y + f.front * scale * 0.55 }, 0, -f.front * scale * 0.55, "#6fd08c", `${Math.round(f.front)} N`);
  s += f.tips ? `<text x="${Math.max(66, rearC.x)}" y="${rearC.y - stage.clientHeight * 0.16}" text-anchor="middle" fill="#ffd34d">rear wheels in the air</text>` : arrow({ x: rearC.x, y: rearC.y + f.rear * scale * 0.55 }, 0, -f.rear * scale * 0.55, "#6fd08c", `${Math.round(f.rear)} N`);
  svg.innerHTML = s;
  const grip = $("#grip"); grip.style.left = exit.x + "px"; grip.style.top = exit.y + "px"; grip.setAttribute("aria-valuenow", state.h);
  renderer.render(scene, camera);
}

// ---- words and the small curve
function words() {
  const f = facts();
  $("#verdict").textContent = f.tips ? "It tips over before it pulls free" : "It stays on its wheels";
  $("#verdict").className = f.tips ? "bad" : "good";
  $("#tip").innerHTML = `Rope ${state.h} cm up: it may pull at most <b>${Math.round(f.tipAt)} N</b> (${(f.tipAt / G).toFixed(1)} kg on a luggage scale), then the rear wheels lift.`;
  $("#out").innerHTML = f.out === null ? `<b>?</b> not calculated under 8 cm` : `<b>${Math.round(f.out)}</b> of 100 stuck rovers get out<small>${f.calculated ? "a calculated point" : "read between the calculated points"}</small>`;
  $("#hv").textContent = state.h + " cm"; $("#pv").textContent = state.pull + " N";
  for (const b of document.querySelectorAll("[data-kg]")) b.setAttribute("aria-pressed", +b.dataset.kg === state.kg);
  const W = 300, H = 74, X = h => 24 + (h - LOW) / (HIGH - LOW) * (W - 34), Y = n => H - 14 - n / 40 * (H - 22), p = f.r.out;
  let s = `<line x1="24" y1="${Y(0)}" x2="${W - 10}" y2="${Y(0)}" stroke="#3a404a"/><polyline points="${p.map(q => X(q[0]) + "," + Y(q[1])).join(" ")}" fill="none" stroke="#6fd08c" stroke-width="2"/><line x1="${X(LOW)}" y1="${Y(p[0][1])}" x2="${X(p[0][0])}" y2="${Y(p[0][1])}" stroke="#6fd08c" stroke-dasharray="2 3" opacity=".5"/>`;
  for (const [h, n] of p) s += `<circle cx="${X(h)}" cy="${Y(n)}" r="4" fill="#0b0d10" stroke="#6fd08c" stroke-width="2"/><text x="${X(h) + (h > 40 ? -4 : 4)}" y="${Y(n) - 7}" text-anchor="${h > 40 ? "end" : "start"}">${Math.round(n)}</text><text x="${X(h)}" y="${H - 2}" text-anchor="${h > 40 ? "end" : "middle"}" class="soft">${h} cm</text>`;
  s += `<line x1="${X(state.h)}" y1="6" x2="${X(state.h)}" y2="${Y(0)}" stroke="#ff5a44" stroke-width="1.5"/>`;
  $("#curve").innerHTML = s;
  $("#third").textContent = `Here: ${f.r.third} cm, the yellow mark on the mast.`;
}

// ---- it moves only while something changes
let running = false, last = 0;
function step(now) {
  const f = facts(), target = f.tips ? Math.min(0.6, 14 / state.h + 0.1) : 0, dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
  angle += clamp(target - angle, -dt * 1.6, dt * (0.35 + angle * 2.2));
  draw();
  if (Math.abs(angle - target) > 0.001) requestAnimationFrame(step); else running = false;
}
function change() { words(); if (!running) { running = true; last = performance.now(); requestAnimationFrame(step); } }
const setH = h => { state.h = Math.round(clamp(h, LOW, HIGH)); $("#h").value = state.h; change(); };
$("#h").addEventListener("input", e => setH(+e.target.value));
$("#p").addEventListener("input", e => { state.pull = +e.target.value; change(); });
for (const b of document.querySelectorAll("[data-kg]")) b.onclick = () => { state.kg = +b.dataset.kg; frameCamera(); change(); };
const grip = $("#grip"); let held = null;
grip.addEventListener("pointerdown", e => { held = { y: e.clientY, h: state.h }; grip.setPointerCapture?.(e.pointerId); e.preventDefault(); });
grip.addEventListener("pointermove", e => { if (held) setH(held.h + (held.y - e.clientY) * (view.y1 - view.y0) / stage.clientHeight); });
for (const t of ["pointerup", "pointercancel"]) grip.addEventListener(t, () => held = null);
grip.addEventListener("keydown", e => { const d = { ArrowUp: 1, ArrowDown: -1, ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { setH(state.h + d); e.preventDefault(); } });
new ResizeObserver(() => { frameCamera(); change(); }).observe(stage);
addEventListener("pagehide", () => { renderer.dispose(); renderer.forceContextLoss(); }); addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
if (top === self) $("#back").hidden = false;
// twice on the drawing: everything back as it was at the start
let tap = 0;
canvas.addEventListener("click", () => { if (performance.now() - tap < 340) { Object.assign(state, { kg: 5, h: 30, pull: 40 }); $("#h").value = 30; $("#p").value = 40; frameCamera(); change(); tap = 0; } else tap = performance.now(); });
makeRover(); frameCamera(); words(); draw();
window.PL = { state, facts, set(o) { Object.assign(state, o); $("#h").value = state.h; $("#p").value = state.pull; frameCamera(); change(); }, angle: () => angle };
