/* The 3D building steps (tools/build3d.py). window.B3D = {mesh: [{o, s, v, f, w}], items: {id: {g, n, c, m[12]}}, ch: [{id, t, s, need, steps}]}.
   A step: new = [{i: ids, p: offsets from far to near, l: label}], on, off, only, shift, pose, anim {m: {id: [12 numbers per frame]}, fps, stop}, v = [azimuth, height, closeness], look. */
{
const D = window.B3D, $ = id => document.getElementById(id), V3 = THREE.Vector3, M4 = THREE.Matrix4;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const box = $('view'), HOT = new THREE.Color('#ff9d1c').convertSRGBToLinear();
let R;
try { R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: !!window.B3D_SHOT }); }
catch (e) { $('load').textContent = 'This browser cannot show 3D. The same steps are in the building sheets.'; throw e; }
R.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
R.outputEncoding = THREE.sRGBEncoding;
box.prepend(R.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color('#0f5160');
const cam = new THREE.PerspectiveCamera(28, 1, 1, 20000); cam.up.set(0, 0, 1);
const ctl = new THREE.OrbitControls(cam, R.domElement); ctl.enableDamping = false; ctl.screenSpacePanning = true; ctl.rotateSpeed = .8;
scene.add(new THREE.HemisphereLight(0xffffff, 0x6d7f86, .72));
const key = new THREE.DirectionalLight(0xffffff, .62), fill = new THREE.DirectionalLight(0xffffff, .22);
scene.add(key, fill, key.target, fill.target);

// ---- shapes: made when a step first needs them
const bytes = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
function creased(pos, idx) {                       // smooth below 32 degrees, sharp above
  const nf = idx.length / 3, nv = pos.length / 3, cosT = Math.cos(32 * Math.PI / 180), fn = new Float32Array(nf * 3), fa = new Float32Array(nf);
  for (let f = 0; f < nf; f++) {
    const a = idx[3 * f] * 3, b = idx[3 * f + 1] * 3, c = idx[3 * f + 2] * 3;
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1;
    fa[f] = l; fn[3 * f] = x / l; fn[3 * f + 1] = y / l; fn[3 * f + 2] = z / l;
  }
  const cnt = new Uint32Array(nv + 1); for (const i of idx) cnt[i + 1]++; for (let i = 0; i < nv; i++) cnt[i + 1] += cnt[i];
  const adj = new Uint32Array(idx.length), at = cnt.slice(0, nv); for (let i = 0; i < idx.length; i++) adj[at[idx[i]]++] = (i / 3) | 0;
  const P = new Float32Array(nf * 9), N = new Float32Array(nf * 9);
  for (let f = 0; f < nf; f++) for (let k = 0; k < 3; k++) {
    const v = idx[3 * f + k], o = 9 * f + 3 * k; let x = 0, y = 0, z = 0;
    P[o] = pos[3 * v]; P[o + 1] = pos[3 * v + 1]; P[o + 2] = pos[3 * v + 2];
    for (let j = cnt[v]; j < cnt[v + 1]; j++) { const g = adj[j]; if (fn[3 * g] * fn[3 * f] + fn[3 * g + 1] * fn[3 * f + 1] + fn[3 * g + 2] * fn[3 * f + 2] >= cosT) { x += fn[3 * g] * fa[g]; y += fn[3 * g + 1] * fa[g]; z += fn[3 * g + 2] * fa[g]; } }
    const l = Math.hypot(x, y, z) || 1; N[o] = x / l; N[o + 1] = y / l; N[o + 2] = z / l;
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.computeBoundingBox(); return g;
}
const geos = [];
function geo(k) {
  if (geos[k]) return geos[k];
  const m = D.mesh[k], q = bytes(m.v, Int16Array), p = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) p[i] = m.o[i % 3] + (q[i] + 32500) * m.s;
  return geos[k] = creased(p, bytes(m.f, m.w ? Uint32Array : Uint16Array));
}
const mat12 = a => new M4().set(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11], 0, 0, 0, 1);
const T = {};
function item(id) {
  if (T[id]) return T[id];
  const d = D.items[id], col = new THREE.Color(d.c).convertSRGBToLinear();
  const m = new THREE.Mesh(geo(d.g), new THREE.MeshStandardMaterial({ color: col, roughness: .62, metalness: .04 }));
  m.matrixAutoUpdate = false; m.visible = false; m.userData.id = id; scene.add(m);
  return T[id] = { d, m, col, home: mat12(d.m), at: new M4() };
}

// ---- which parts are there in a step
let ci = 0, si = 0, S = null, here = [], fresh = new Set(), t0 = 0, dur = 0, running = false, needs = true, prog = 1, tags = [];
const chapter = () => D.ch[ci];
function present(c, n) {
  let on = new Set();
  for (let k = 0; k <= n; k++) {
    const s = c.steps[k]; (s.on || []).forEach(i => on.add(i));
    if (k < n) (s.new || []).forEach(g => g.i.forEach(i => on.add(i)));
    (s.off || []).forEach(i => on.delete(i));
    if (k === n && s.only) return new Set(s.only);
  }
  return on;
}
const off = new V3(), tmp = new M4(), va = new V3(), vb = new V3();
function along(p, f) {                             // a point of the way in, 0 far, 1 in place
  const L = []; let sum = 0;
  for (let i = 1; i < p.length; i++) { const d = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1], p[i][2] - p[i - 1][2]); L.push(Math.max(d, 12)); sum += Math.max(d, 12); }
  let x = f * sum;
  for (let i = 0; i < L.length; i++) { if (x <= L[i] || i === L.length - 1) { const u = Math.min(1, x / L[i]); return off.set(...p[i]).lerp(va.set(...p[i + 1]), u); } x -= L[i]; }
  return off.set(0, 0, 0);
}
const ease = u => u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u);
function pose(p) {                                 // p: 0 all new parts apart .. 1 all in place; for a moving test: the frame
  prog = p; needs = true;
  const shift = S.shift || {}, ps = S.pose || {}, an = S.anim;
  const put = (id, o) => { const t = item(id); t.at.copy(ps[id] ? mat12(ps[id]) : t.home); if (shift[id]) t.at.premultiply(tmp.makeTranslation(...shift[id])); if (o) t.at.premultiply(tmp.makeTranslation(o.x, o.y, o.z)); t.m.matrix.copy(t.at); t.m.matrixWorld.copy(t.at); };
  for (const id of here) put(id);
  const g = S.new || [], n = g.length;
  g.forEach((q, k) => { const u = an ? 1 : ease(p * n - k); const o = along(q.p, u).clone(); q.i.forEach(id => put(id, o)); });
  if (an) {
    const ids = Object.keys(an.m), N = an.m[ids[0]].length, x = Math.min(N - 1, p * (N - 1)), i = Math.floor(x), j = Math.min(N - 1, i + 1), f = x - i;
    for (const id of ids) { if (!T[id] || !T[id].m.visible) continue; const a = an.m[id][i], b = an.m[id][j], t = T[id]; t.at.copy(mat12(a.map((v, k) => v + (b[k] - v) * f))); t.m.matrix.copy(t.at); t.m.matrixWorld.copy(t.at); }
  }
}
function boxOf(ids) {
  const b = new THREE.Box3();
  for (const id of ids) { if (!D.items[id]) continue; const t = item(id); b.union(t.m.geometry.boundingBox.clone().applyMatrix4(t.at)); }
  return b;
}

// ---- camera
let orb = null, fly = null;
const corners = (b, L) => { for (let i = 0; i < 8; i++) L.push([i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z]); };
function goal() {                                  // everything that is there, and the new parts also where they start, inside the picture
  const [az, el, zoom] = S.v || [50, 25, 1], pts = [], must = [];
  pose(1);
  for (const id of S.look && S.look.length ? S.look : here) if (T[id] && T[id].m.visible) corners(boxOf([id]), pts);
  (S.new || []).forEach(g => { const b = boxOf(g.i); if (b.isEmpty()) return; corners(b, must); const o = along(g.p, 0).clone(), l = o.length(), far = S.far || 190; if (l > far) o.multiplyScalar(far / l); corners(b.clone().translate(o), must); });
  pts.push(...must);
  if (!pts.length) corners(new THREE.Box3(new V3(-50, -50, -50), new V3(50, 50, 50)), pts);
  const a = az * Math.PI / 180, e = el * Math.PI / 180, dir = new V3(Math.cos(e) * Math.cos(a), Math.cos(e) * Math.sin(a), Math.sin(e));
  const right = new V3(-Math.sin(a), Math.cos(a), 0), up = new V3().crossVectors(dir, right), tv = Math.tan(cam.fov * Math.PI / 360), th = tv * cam.aspect;
  const flat = L => L.map(p => { va.set(...p); return [va.dot(right), va.dot(up), va.dot(dir)]; }), Q = flat(pts), N = flat(must);
  const H = box.clientHeight || 400, mx = th * .93, top = tv * (1 - 44 / H), bot = tv * (1 - 40 / H);   // room for the names above and the button below
  const cz = Q.reduce((m, q) => m + q[2], 0) / Q.length, mid = (v, a, b) => Math.min(b, Math.max(a, v));
  const room = (L, d) => { let x0 = -1e9, x1 = 1e9, y0 = -1e9, y1 = 1e9; for (const q of L) { const w = d - (q[2] - cz); x0 = Math.max(x0, q[0] - mx * w); x1 = Math.min(x1, q[0] + mx * w); y0 = Math.max(y0, q[1] - top * w); y1 = Math.min(y1, q[1] + bot * w); } return [x0, x1, y0, y1]; };
  const fit = L => { let lo = 20 + Math.max(...L.map(q => q[2] - cz)), hi = 20000; for (let k = 0; k < 40; k++) { const d = (lo + hi) / 2, [a, b, e, f] = room(L, d); if (a <= b && e <= f) hi = d; else lo = d; } return hi; };   // the smallest distance that holds all points
  const all = fit(Q); let r = all / Math.max(1, zoom || 1); if (N.length) r = Math.min(all, Math.max(r, fit(N) * 1.02));   // closer than "everything", but never so close that a new part is cut off
  const A = room(Q, all); let cx = (A[0] + A[1]) / 2, cy = (A[2] + A[3]) / 2; if (N.length) { const B = room(N, r); cx = mid(cx, B[0], B[1]); cy = mid(cy, B[2], B[3]); }
  const c = new V3().addScaledVector(right, cx).addScaledVector(up, cy).addScaledVector(dir, cz);
  return { t: c, r, az: a, el: e };
}
function place(o) {
  orb = o; cam.position.set(o.t.x + o.r * Math.cos(o.el) * Math.cos(o.az), o.t.y + o.r * Math.cos(o.el) * Math.sin(o.az), o.t.z + o.r * Math.sin(o.el));
  cam.near = Math.max(1, o.r / 60); cam.far = o.r * 30; cam.updateProjectionMatrix(); ctl.target.copy(o.t); mine = true; ctl.update(); mine = false; light(); needs = true;
}
function light() { const r = orb.r; va.copy(cam.position).sub(ctl.target).normalize(); vb.set(0, 0, 1).cross(va).normalize();
  key.position.copy(ctl.target).addScaledVector(va, r).addScaledVector(vb, -r * .7); key.position.z += r * 1.1; key.target.position.copy(ctl.target);
  fill.position.copy(ctl.target).addScaledVector(va, r).addScaledVector(vb, r * 1.2); fill.target.position.copy(ctl.target); }
let touched = false, mine = false;                  // touched: a finger has turned or moved it. mine: the page itself moves the camera
ctl.addEventListener('start', () => { fly = null; });
ctl.addEventListener('change', () => { if (orb && !fly && !mine) { va.copy(cam.position).sub(ctl.target); orb = { t: ctl.target.clone(), r: va.length(), az: Math.atan2(va.y, va.x), el: Math.asin(va.z / va.length()) }; light(); touched = true; $('whole').hidden = false; } needs = true; });

// ---- a step
let done = {};
/* KEEP TWICE begin. One text, the same in every page (testkit/tests/keep_twice_test.js compares). Source: testkit/tools/keep_twice.js
   Why: when a page is opened as a file, localStorage sometimes answers "empty" for a whole visit although the numbers are there (seen in 1 of 4 to 1 of 10 fast
   reloads, Chromium). A page that then saves writes over everything. So: keep the text in localStorage AND in IndexedDB, count the saves, take the newer one,
   and write nothing before both were asked. read(): what localStorage says now. write(text): keep it. better(text): called when the other store knows more.
   both(mine, theirs): optional, joins two texts when a second open page has saved. state(ok): can this browser keep anything? */
function keepTwice(KEY, better, state, both) {
  "use strict";
  var N = KEY + "#n", n = 0, ready = false, waiting = null, line = Promise.resolve();
  function ls(f) { try { return f(window.localStorage); } catch (e) { return null; } }
  function db(f) {
    var work = new Promise(function (yes, no) {
      var q = window.indexedDB.open("keep_twice:" + KEY, 1);
      q.onupgradeneeded = function () { q.result.createObjectStore("s"); }; q.onerror = q.onblocked = function () { no(q.error); };
      q.onsuccess = function () { var d = q.result, out, t; try { t = d.transaction("s", "readwrite"); } catch (e) { d.close(); no(e); return; }
        t.oncomplete = function () { d.close(); yes(out); }; t.onerror = t.onabort = function () { d.close(); no(t.error); };
        var s = t.objectStore("s"), g = s.get("a"); g.onsuccess = function () { out = f(g.result || null, s); }; };
    });
    return Promise.race([work, new Promise(function (_, no) { setTimeout(function () { no(new Error("slow")); }, 4000); })]);
  }
  function lsWrite(t) { return !!ls(function (l) { l.setItem(KEY, t); l.setItem(N, String(n)); return l.getItem(KEY) === t; }); }
  function write(t) {
    if (!ready) { waiting = t; return; }
    var was = n; n = was + 1; var a = lsWrite(t), mine = n;
    line = line.then(function () { return db(function (o, s) { var x = t, k = mine; if (o && o.n > was && both) { x = both(t, o.t); k = o.n + 1; } else if (o && o.n >= k) k = o.n + 1; s.put({ n: k, t: x }, "a"); return { n: k, t: x }; }); })
      .then(function (r) { if (r.n > n) n = r.n; if (r.t !== t && mine + 1 >= n) { lsWrite(r.t); better(r.t); } state(true); }, function () { state(a); });
  }
  var first = db(function (o) { return o; }).then(function (o) { return { o: o, ok: true }; }, function () { return { o: null, ok: false }; }).then(function (r) {
    var m = +ls(function (l) { return l.getItem(N); }) || 0, here = ls(function (l) { return l.getItem(KEY); }), can = r.ok || !!ls(function (l) { l.setItem(KEY + "#try", "1"); var y = l.getItem(KEY + "#try") === "1"; l.removeItem(KEY + "#try"); return y; });
    n = Math.max(m, r.o ? r.o.n : 0); ready = true; state(can);
    if (r.o && (here === null || r.o.n > m)) { waiting = null; better(r.o.t); }                    /* localStorage was blind or old */
    else if (waiting !== null) { var w = waiting; waiting = null; write(w); } else if (here !== null && !r.o && r.ok) write(here);      /* numbers of the older page: make the second copy */
  });
  return { read: function () { return ls(function (l) { return l.getItem(KEY); }); }, write: write, done: function () { return first.then(function () { return line; }); } };
}
/* KEEP TWICE end */
const take = t => { try { const o = JSON.parse(t) || {}; for (const k in o) done[k] = Math.max(done[k] || 0, +o[k] || 0); } catch (e) {} };
const KEPT = keepTwice('b3d', t => { take(t); if (S) { words(); save(); } }, () => {}); take(KEPT.read());
const save = () => KEPT.write(JSON.stringify(done));
// The shapes come after the words (tools/build3d.py puts them behind this program). A step whose shapes are not there yet shows its words and waits.
let hold = true, shown = -1;
const there = () => [...here, ...fresh].every(i => !D.items[i] || D.mesh[D.items[i].g]) && !(S.anim && !S.anim.m);
const loading = on => { hold = on; $('load').hidden = !on; $('play').hidden = on; };
window.B3DMORE = () => { if (hold && S && shown >= 0 && there()) show(ci, si, true); };
function show(c, s, quiet) {
  const same = shown === c && S; ci = c; si = Math.max(0, Math.min(D.ch[c].steps.length - 1, s)); S = chapter().steps[si];
  here = [...present(chapter(), si)]; fresh = new Set((S.new || []).flatMap(g => g.i)); running = false; fly = null; shown = c;
  if (!there()) { loading(true); $('tags').innerHTML = ''; tags = []; words(); mark(quiet); return; }
  loading(false);
  for (const id of [...here, ...fresh]) item(id);
  for (const id in T) { const t = T[id], vis = fresh.has(id) || here.includes(id), hot = fresh.has(id); t.m.visible = vis; const m = t.m.material; m.color.copy(hot ? HOT.clone().lerp(t.col, .18) : t.col); }
  words(); const g = goal(); tagsMake(); touched = false; $('whole').hidden = true;
  if (!same || still || !orb || window.B3D_SHOT) { place(g); fly = null; } else { let d = g.az - orb.az; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; fly = { a: orb, b: { ...g, az: orb.az + d }, t: performance.now() }; }
  start(); mark(quiet);
}
function mark(quiet) {
  done[chapter().id] = Math.max(done[chapter().id] || 0, si); save();
  if (!quiet) { const h = '#' + chapter().id + '-' + (si + 1); if (location.hash !== h) try { history.replaceState(null, '', h); } catch (e) {} }
  $('card').scrollTop = 0;
}
function start() {
  const an = S.anim, n = (S.new || []).length;
  dur = an ? Object.values(an.m)[0].length / (an.fps || 20) * 1000 : n * 1250;
  $('again').hidden = !dur; $('again').textContent = an ? 'Play again' : 'Show again';
  if (!dur || still || window.B3D_SHOT) { running = false; pose(an ? 0 : 1); return; }
  running = true; t0 = performance.now() + (an ? 500 : 650); pose(0);
}
$('again').onclick = () => { if (still) { pose(S.anim ? 1 : 0); setTimeout(() => pose(S.anim ? 0 : 1), 1400); } else { running = true; t0 = performance.now() + 250; pose(0); } };
function words() {
  const c = chapter(); $('ttl').textContent = S.t; $('txt').innerHTML = '<p>' + S.x + '</p>'; $('card').className = S.k || '';
  $('need').hidden = si > 0; if (!si) $('need').innerHTML = '<b>' + c.t + '.</b> ' + c.s + '<ul>' + c.need.map(x => '<li>' + x + '</li>').join('') + '</ul>';
  $('cnt').textContent = 'Step ' + (si + 1) + ' of ' + c.steps.length;
  $('chs').innerHTML = D.ch.map((q, i) => '<button type="button" data-c="' + i + '" aria-current="' + (i === ci) + '">' + q.t + '<small>' + q.steps.length + '</small></button>').join('');
  const st = $('step'), n = c.steps.length; st.max = n; st.value = si + 1; st.style.setProperty('--d', Math.max(0, (done[c.id] ?? 0) / Math.max(1, n - 1) * 100) + '%'); st.setAttribute('aria-valuetext', 'Step ' + (si + 1) + ' of ' + n + ': ' + S.t);
  const last = si === c.steps.length - 1, nx = D.ch[ci + 1];
  $('prev').disabled = si === 0 && ci === 0; $('next').disabled = last && !nx; $('next').textContent = last && nx ? nx.t : 'Next';
  const cur = $('chs').children[ci]; if (cur) $('chs').scrollLeft = cur.offsetLeft - 40;
}
$('chs').onclick = e => { const b = e.target.closest('button'); if (b) { const c = +b.dataset.c; show(c, c === ci ? 0 : Math.min(done[D.ch[c].id] || 0, D.ch[c].steps.length - 1)); } };
$('step').oninput = e => { const i = +e.target.value - 1; if (i !== si) show(ci, i); };
$('whole').onclick = () => { if (hold) return; touched = false; $('whole').hidden = true; const p = prog, g = goal(); pose(p); if (still) place(g); else { let d = g.az - orb.az; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; fly = { a: orb, b: { ...g, az: orb.az + d }, t: performance.now() }; } };      // back to the view of the step
const step = d => { const n = si + d; if (n < 0) { if (ci) show(ci - 1, D.ch[ci - 1].steps.length - 1); } else if (n >= chapter().steps.length) { if (D.ch[ci + 1]) show(ci + 1, 0); } else show(ci, n); };
$('next').onclick = () => step(1); $('prev').onclick = () => step(-1);
addEventListener('keydown', e => { if (e.target.id === 'step') return; if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1); });

// ---- names of the new parts, beside them
function tagsMake() { $('tags').innerHTML = ''; tags = S.anim && !(S.new || []).length ? [] : (S.new || []).filter(g => g.l).map(g => { const l = document.createElement('i'), s = document.createElement('span'); s.textContent = g.l; $('tags').append(l, s); return { g, l, s, w: 0 }; }); tags.forEach(t => { t.w = t.s.offsetWidth; t.h = t.s.offsetHeight; }); }
function tagsPlace() {
  const w = box.clientWidth, h = box.clientHeight, used = [], n = (S.new || []).length;
  tags.forEach(t => {
    const k = S.new.indexOf(t.g), seen = S.anim ? prog < .02 || prog > .98 : prog * n > k - .15 || prog >= 1; t.s.hidden = t.l.hidden = !seen; if (!seen) return;
    const b = boxOf(t.g.i); b.getCenter(va).project(cam); const x = (va.x + 1) / 2 * w, y = (1 - va.y) / 2 * h;
    let best = null;
    for (const [dx, dy] of [[0, -58], [60, -46], [-60, -46], [70, 10], [-70, 10], [0, 62], [60, 52], [-60, 52], [0, -100], [80, -90], [-80, -90], [0, 104]]) {
      const X = Math.max(6, Math.min(w - t.w - 6, x + dx - t.w / 2)), Y = Math.max(6, Math.min(h - t.h - 62, y + dy - t.h / 2)), r = [X, Y, X + t.w, Y + t.h];
      let c = Math.hypot(X + t.w / 2 - x, Y + t.h / 2 - y) * .15 + (x > X - 4 && x < X + t.w + 4 && y > Y - 4 && y < Y + t.h + 4 ? 40 : 0);
      for (const u of used) if (r[0] < u[2] + 5 && r[2] > u[0] - 5 && r[1] < u[3] + 4 && r[3] > u[1] - 4) c += 300;
      if (!best || c < best.c) best = { c, X, Y, r };
    }
    used.push(best.r); t.s.style.transform = 'translate(' + best.X + 'px,' + best.Y + 'px)';
    const cx = Math.max(best.X + 6, Math.min(best.X + t.w - 6, x)), cy = y < best.Y ? best.Y : y > best.Y + t.h ? best.Y + t.h : best.Y + t.h / 2, L = Math.hypot(x - cx, y - cy);
    t.l.style.width = L + 'px'; t.l.style.transform = 'translate(' + cx + 'px,' + cy + 'px) rotate(' + Math.atan2(y - cy, x - cx) + 'rad)';
  });
}
// tap a part: its name
const ray = new THREE.Raycaster(); let down = null, tipT = 0;
R.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
R.domElement.addEventListener('pointerup', e => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; const q = R.domElement.getBoundingClientRect();
  ray.setFromCamera({ x: (e.clientX - q.left) / q.width * 2 - 1, y: 1 - (e.clientY - q.top) / q.height * 2 }, cam);
  const hit = ray.intersectObjects(Object.values(T).filter(t => t.m.visible).map(t => t.m))[0], tip = $('tip'); clearTimeout(tipT); tip.hidden = !hit;
  if (hit) { tip.textContent = D.items[hit.object.userData.id].n; tipT = setTimeout(() => { tip.hidden = true; }, 3500); }
});

function size() { const w = box.clientWidth, h = box.clientHeight; if (!w || !h) return; R.setSize(w, h, false); R.domElement.style.width = w + 'px'; R.domElement.style.height = h + 'px'; cam.aspect = w / h; cam.updateProjectionMatrix(); if (S && !hold && !touched) { const p = prog; place(goal()); pose(p); } needs = true; }
function tick(now) {
  if (fly) { const u = ease((now - fly.t) / 650), a = fly.a, b = fly.b, l = (x, y) => x + (y - x) * u, end = u >= 1; const o = { t: a.t.clone().lerp(b.t, u), r: l(a.r, b.r), az: l(a.az, b.az), el: l(a.el, b.el) }; place(o); if (end) fly = null; }
  if (running) { const p = Math.max(0, Math.min(1, (now - t0) / dur)); pose(p); if (p >= 1) running = false; }
  if (needs && !hold) { needs = false; R.render(scene, cam); tagsPlace(); }
  requestAnimationFrame(tick);
}
function fromHash() { const m = /^#([a-z]+)-(\d+)$/.exec(location.hash); if (!m) return null; const c = D.ch.findIndex(q => q.id === m[1]); return c < 0 ? null : [c, +m[2] - 1]; }
addEventListener('hashchange', () => { const h = fromHash(); if (h) show(...h, true); });
requestAnimationFrame(() => setTimeout(() => {
  const h = fromHash() || [0, Math.min(done[D.ch[0].id] || 0, D.ch[0].steps.length - 1)];
  size(); show(...h, true); size(); new ResizeObserver(size).observe(box); requestAnimationFrame(tick);
  window.B3DAPI = { show: (c, s) => show(c, s), pose, orbit: () => orb, info: () => ({ ci, si, here: here.length, fresh: fresh.size }), n: D.ch.map(c => c.steps.length), draw: () => { R.render(scene, cam); tagsPlace(); },
    seen: () => {                                  // for the test: how far the new parts reach, apart and in place, in parts of the picture (inside = -1 .. 1), and how big they are
      const out = [1e9, -1e9, 1e9, -1e9];
      for (const f of [0, 1]) { pose(f); cam.updateMatrixWorld(); for (const g of S.new || []) { const b = boxOf(g.i), L = []; if (b.isEmpty()) continue; corners(b, L); for (const c of L) { va.set(...c).project(cam); out[0] = Math.min(out[0], va.x); out[1] = Math.max(out[1], va.x); out[2] = Math.min(out[2], va.y); out[3] = Math.max(out[3], va.y); } } }
      return out.map(v => +v.toFixed(3));
    } };
}, 30));
}
