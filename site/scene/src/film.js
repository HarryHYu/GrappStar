// The film: which moment of the calculated mission is shown at which place of the scroll bar, where the camera stands, what is sharp.
import { Vector3, Quaternion, Matrix4, Vector4 } from '../vendor/three.min.js';
import { PIECES } from './pieces.js';

export const CHAPTERS = [
  { id: 'hero', title: 'The dart', len: 9, still: .22 },
  { id: 'load', title: 'Load', len: 7, still: .82 },
  { id: 'draw', title: 'Draw the springs', len: 12, still: .72 },
  { id: 'shot', title: 'Shot', len: 9, still: .66 },
  { id: 'flight', title: 'Flight', len: 7, still: .45 },
  { id: 'landing', title: 'Land and turn over', len: 11, still: .57 },
  { id: 'drill', title: 'Drill in', len: 12, still: .74 },
  { id: 'pull', title: 'Pull', len: 12, still: .30 },
  { id: 'home', title: 'Let go and come home', len: 13, still: .93 },
];
const GZ = -173, V = (x, y, z) => new Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
// Where the sun stands: on the side of the camera wherever a machine is shown, low behind the dart where it lies on the ground.
// [until, turn round (0 = along the flight, 90 = towards the camera's side), height], degrees. It jumps only at hard cuts; between the first two shots it wanders with the camera.
const SUN = { left: [149, 25.7, 0], front: [19.5, 25, 0], back: [-50.2, 21, 1] };                                   // the third: 1 = a warm sun behind things, 0 = a clearer one before them
const SKY = [[.95, 'left'], [5, 'front'], [7, 'back'], [7.42, 'left'], [8.24, 'front'], [9, 'front']];
const sunDir = ([az, el]) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return new Vector3(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)); };
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const s5 = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
// straight pieces with rounded corners: [[u, value], ...]
function course(k, u) {
  if (u <= k[0][0]) return k[0][1]; const n = k.length; if (u >= k[n - 1][0]) return k[n - 1][1];
  let i = 0; while (k[i + 1][0] < u) i++;
  const h = k[i + 1][0] - k[i][0], d = j => (k[j + 1][1] - k[j][1]) / (k[j + 1][0] - k[j][0]);
  const m = j => { if (j <= 0 || j >= n - 1) return 0; const a = d(j - 1), b = d(j); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
  const x = (u - k[i][0]) / h, x2 = x * x, x3 = x2 * x;
  return (2 * x3 - 3 * x2 + 1) * k[i][1] + (x3 - 2 * x2 + x) * h * m(i) + (-2 * x3 + 3 * x2) * k[i + 1][1] + (x3 - x2) * h * m(i + 1);
}

export class Film {
  constructor(stage) {
    this.stage = stage; const R = this.R = stage.rig, e = this.ev = stage.data.head.events;
    this.seat = { p: V(), q: new Quaternion() }; R.dartAt(0, this.seat.p, this.seat.q);
    this.fwd = V(-1, 0, 0).applyQuaternion(this.seat.q);
    const land = { p: V(), q: new Quaternion() }; R.dartAt(e.deploy0, land.p, land.q); this.rest = land;
    const hit = { p: V(), q: new Quaternion() }; R.dartAt(e.impact, hit.p, hit.q); this.hit = hit;
    { const q = x => this.toW(V(x, 0, 0).applyQuaternion(land.q).add(land.p)), a = q(155), b = q(16); this.bed = new Vector4(a.x, a.z, b.x, b.z); }
    { const p = V(), q = new Quaternion(); R.dartAt(e.righting0, p, q); this.slid = this.toW(V(40, 0, 0).applyQuaternion(q).add(p)); }                 // where it lies after the slide
    this.restC = this.toW(V(80, 0, 0).applyQuaternion(land.q).add(land.p));                    // middle of the dart where it lies
    this.away_ = Object.fromEntries(PIECES.map(p => [p.id, p.way]));
    this.springAway = V(...this.away_.springs);
    // course of sim time in every chapter
    const T = this.T = [
      () => 0, () => 0,
      u => course([[0, e.cock0], [.12, e.cock0 + .4], [.86, e.cocked - .4], [1, e.fire0]], u),
      u => course([[0, e.fire0], [.30, e.release - .03], [.40, e.release], [.62, e.home], [.72, e.sep], [.9, e.sep + .05], [1, e.sep + .115]], u),
      u => course([[0, e.sep + .115], [.85, e.impact - .16], [1, e.impact - .045]], u),
      u => course([[0, e.impact - .045], [.12, e.impact], [.24, e.impact + .16], [.42, e.righting0], [1, e.deploy0]], u),
      u => course([[0, e.deploy0], [.16, e.deploy0 + .25], [.90, e.anchored], [1, e.anchored + .3]], u),
      u => course([[0, e.tow0 - .35], [.08, e.tow0], [.36, e.taut - .12], [.46, e.taut], [.58, e.rover0 + .02], [.66, e.rover0 + 1.2], [1, e.rover1]], u),
      u => course([[0, e.release0], [.21, e.release1], [.23, e.reel0], [.49, e.approach0 - .4], [.52, e.approach0], [.88, e.seated], [1, e.seated + .1]], u),
    ];
    this.shots = this.cut();
  }
  toW(v) { return V(v.x / 1000, (v.z - GZ) / 1000, -v.y / 1000); }
  dartW(x, y, z) { return this.toW(V(x, y, z).applyMatrix4(this.R.joints[this.R.dartRoot].world)); }                    // a point of the dart, now
  baseW(x, y, z, joint) {                                                                                                       // a point of the launcher (rest frame), now
    const j = this.R.joints[joint ? this.R.byName[joint] : 0]; return this.toW(V(x, y, z).applyMatrix4(j.rest).applyMatrix4(j.world));
  }

  // What a shot is about, seen from the camera c: the middle and half the size of it, in tangents of the angle. D the dart, C the
  // calm middle of the landing, P the tip of the drill in front, A the launcher, R rail and sled, G the two big gears, W the winch
  seen(f, c) {
    const see = f.cam.see, s = f.s, q = [[0, 0, 0, 0], [0, 0, 0, 0]]; let i = 0; while (i < see.length - 2 && see[i + 1][0] <= s) i++;
    const k = ss(see[i][0], see[i + 1][0], s), inv = c.matrixWorldInverse, v = V(), lim = 2.6 * Math.tan(f.cam.fov * Math.PI / 360);
    const grow = (e, p) => { v.copy(p).applyMatrix4(inv); const z = Math.max(-v.z, .02), x = clamp(v.x / z, -lim, lim), y = clamp(v.y / z, -lim, lim); return [Math.min(e[0], x), Math.max(e[1], x), Math.min(e[2], y), Math.max(e[3], y)]; };
    const none = [1e9, -1e9, 1e9, -1e9], darts = this.near(f).map(d => [d[0], d[1].reduce(grow, none)]);                     // the dart now, a little before and a little later: no jerks when it turns
    for (const j of [0, 1]) {
      const [, sets, fill] = see[i + j]; let e = none; for (const n of sets) if (n !== 'D') e = this.about(n, f, c).reduce(grow, e);
      for (const [w, d] of sets.includes('D') ? darts : [[1, none]]) {
        const x0 = Math.min(e[0], d[0]), x1 = Math.max(e[1], d[1]), y0 = Math.min(e[2], d[2]), y1 = Math.max(e[3], d[3]);
        [(x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 / fill, (y1 - y0) / 2 / Math.min(fill, this.stage.rooms ? 2 : .96)].forEach((x, n) => { q[j][n] += w * x; });
      }
    }
    return q[0].map((a, n) => lerp(a, q[1][n], k));
  }
  near(f) {
    if (f.cam.near) return f.cam.near; const s = f.s, C = []; for (const x of [0, 160]) for (const y of [-20, 20]) for (const z of [-20, 22]) C.push([x, y, z]);
    if (s < 2) return f.cam.near = [[1, C.map(c => this.dartW(...c))]];
    const { a, b } = f.cam.shot, p = V(), q = new Quaternion(), o = [], n = 11; let sum = 0;
    for (let i = 0; i < n; i++) {
      const x = (i + 1) / (n + 1) * 2 - 1, w = (1 - x * x) ** 2, z = clamp(s + x * .06, Math.max(a, 2), b - 1e-4), c = Math.min(8, Math.floor(z)); this.R.dartAt(this.T[c](z - c), p, q);
      o.push([w, C.map(k => this.toW(V(...k).applyQuaternion(q).add(p)))]); sum += w;
    }
    return f.cam.near = o.map(([w, k]) => [w / sum, k]);
  }
  about(n, f, c) {
    const box = (lo, hi, fn) => { const o = []; for (const x of [lo[0], hi[0]]) for (const y of [lo[1], hi[1]]) for (const z of [lo[2], hi[2]]) o.push(fn(x, y, z)); return o; };
    if (n === 'P') return ['L', 'R'].map(m => this.toW(V(106, 0, 0).applyMatrix4(this.R.joints[this.R.byName['dart_pod_' + m]].world)));
    if (n === 'C') { const e = c.matrixWorld.elements, X = V(e[0], e[1], e[2]), Y = V(e[4], e[5], e[6]), r = .105; return [[1, 0], [-1, 0], [0, 1], [0, -.62]].map(([a, b]) => f.cam.calm.clone().addScaledVector(X, a * r).addScaledVector(Y, b * r)); }
    const L = this.stage.machines.launcher, G = { G: ['big_gear', 'drive_gear'], R: ['rail', 'sled'], W: ['drum', 'collar', 'winch_gear'] }[n], B = (this.sets ||= {})[n] ||= L.parts.reduce((b, p) => { if (!G || G.includes(p.g)) for (let i = 0; i < 3; i++) { b[0][i] = Math.min(b[0][i], p.lo[i]); b[1][i] = Math.max(b[1][i], p.hi[i]); } return b; }, [[1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]]);
    return box(B[0], B[1], (x, y, z) => V(x, y, z).applyMatrix4(L.uRoot.value));
  }

  // camera places. d: from the middle of the dart, b: from the foot of the launcher, w: on the field. p where it stands, l where it looks
  cut() {
    const r = this.restC, h = this.toW(this.hit.p);
    return [
      { a: 0, b: 3.92, see: [[0, 'D', .92], [.70, 'D', .88], [1.05, 'D', .68], [1.25, 'DA', 1.05], [1.45, 'A', 1.2], [1.62, 'DR', 1], [1.90, 'D', .54], [2.14, 'D', .54], [2.42, 'A', 1.22], [2.84, 'A', 1.22], [3.05, 'GD', .95], [3.40, 'GD', .95], [3.60, 'GDR', .95], [3.80, 'DR', .95], [3.92, 'DR', .95]], k: [
        { s: 0.00, d: [.110, .038, .290], l: [.002, -.004, 0], fov: 27, blur: .011 },
        { s: 0.45, d: [-.080, .028, .300], l: [.004, 0, 0], fov: 27, blur: .011 },
        { s: 0.85, d: [-.150, .065, .370], l: [0, .0, 0], fov: 30, blur: .008 },
        { s: 1.25, b: [.60, .27, .74], bl: [.14, .27, -.12], fov: 35, blur: .004 },
        { s: 1.62, b: [.40, .55, .36], bl: [.09, .295, -.14], fov: 33, blur: .005 },
        { s: 1.90, b: [.21, .61, .17], bl: [.065, .275, -.14], fov: 31, blur: .005 },
        { s: 2.14, b: [.24, .59, .22], bl: [.045, .26, -.14], fov: 32, blur: .004 },
        { s: 2.45, b: [.36, .37, .40], bl: [.045, .235, -.14], fov: 31, blur: .004 },
        { s: 2.80, b: [.33, .35, .39], bl: [.025, .225, -.14], fov: 31, blur: .004 },
        { s: 3.05, b: [.22, .29, .34], bl: [.080, .235, -.14], fov: 30, blur: .006 },
        { s: 3.40, b: [.12, .26, .36], bl: [.085, .240, -.14], fov: 30, blur: .006 },
        { s: 3.60, b: [.42, .40, .46], bl: [.17, .34, -.14], fov: 36, blur: .004 },
        { s: 3.80, b: [.56, .47, .52], bl: [.36, .45, -.14], fov: 38, blur: .004 },
        { s: 3.92, b: [.58, .48, .54], bl: [.40, .47, -.14], fov: 39, blur: .004 },
      ] },
      { a: 3.92, b: 5.0, see: [[3.92, 'D', .72], [4.35, 'D', .74], [4.70, 'D', .62], [5.00, 'D', .62]], k: [
        { s: 3.92, d: [-.10, -.02, .48], l: [.06, .025, 0], fov: 36, blur: .006 },
        { s: 4.05, d: [-.06, -.02, .46], l: [.05, .025, 0], fov: 36, blur: .006 },
        { s: 4.35, d: [.06, -.075, .40], l: [-.01, .010, 0], fov: 36, blur: .007 },
        { s: 4.70, d: [.22, -.09, .58], l: [-.13, .0, 0], fov: 40, blur: .004 },
        { s: 5.00, d: [.34, -.02, .46], l: [-.03, .0, 0], fov: 37, blur: .006 },
      ] },
      { a: 5.0, b: 6.02, see: [[5, 'C', .92], [5.80, 'C', .92], [6.02, 'D', .80]], k: [                                              // f: goes along with the dart, but calmly (mean over a little while), height over the ground
        { s: 5.00, f: [.40, .055, .42], fl: [.04, .130, 0], fov: 36, blur: .006 },
        { s: 5.16, f: [.34, .055, .42], fl: [.03, .100, 0], fov: 36, blur: .006 },
        { s: 5.30, f: [.26, .070, .42], fl: [.00, .045, 0], fov: 33, blur: .007 },
        { s: 5.44, f: [.20, .085, .40], fl: [.00, .040, 0], fov: 30, blur: .007 },
        { s: 5.60, f: [.14, .080, .37], fl: [.00, .042, 0], fov: 27, blur: .008 },
        { s: 6.02, f: [-.08, .105, .34], fl: [.00, .030, 0], fov: 31, blur: .009 },
      ] },
      { a: 6.02, b: 7.0, soft: true, see: [[6.02, 'D', .80], [6.30, 'DP', .86], [6.85, 'DP', .90], [7, 'DP', .86]], k: [
        { s: 6.02, w: [r.x - .08, .105, r.z + .34], wl: [r.x, .030, r.z], fov: 31, blur: .009 },
        { s: 6.30, w: [r.x - .05, .050, r.z + .33], wl: [r.x - .005, .012, r.z], fov: 29, blur: .007 },
        { s: 6.85, w: [r.x - .03, .026, r.z + .30], wl: [r.x - .015, -.004, r.z], fov: 27, blur: .007 },
        { s: 7.00, w: [r.x - .02, .030, r.z + .32], wl: [r.x - .02, .004, r.z], fov: 28, blur: .007 },
      ] },
      { a: 7.0, b: 7.42, see: [[7, 'W', .85], [7.42, 'W', .85]], k: [
        { s: 7.00, b: [-.50, .30, .16], bl: [-.215, .095, -.112], fov: 27, blur: .010 },
        { s: 7.42, b: [-.40, .33, .11], bl: [-.215, .100, -.115], fov: 26, blur: .010 },
      ] },
      { a: 7.42, b: 8.24, see: [[7.42, 'D', .72], [7.62, 'D', .70], [7.94, 'DA', .95], [8.06, 'DA', .95], [8.24, 'D', .72]], k: [
        { s: 7.42, w: [r.x + .13, .070, r.z + .32], wl: [r.x - .01, .035, r.z], fov: 32, blur: .009 },
        { s: 7.62, w: [r.x + .32, .110, r.z + .40], wl: [r.x - .06, .060, r.z], fov: 34, blur: .007 },
        { s: 7.98, w: [r.x + 3.10, .285, r.z + .52], wl: [r.x - .30, .115, r.z - .02], fov: 8, blur: .0015, foc: [r.x, .03, r.z] },
        { s: 8.24, w: [r.x + .36, .120, r.z + .36], wl: [r.x - .06, .045, r.z], fov: 32, blur: .008 },
      ] },
      { a: 8.24, b: 8.50, see: [[8.24, 'D', .72], [8.50, 'D', .60]], k: [
        { s: 8.24, d: [.18, .050, .34], l: [-.03, .004, 0], fov: 34, blur: .008 },
        { s: 8.50, d: [.34, .085, .42], l: [-.12, .020, 0], fov: 38, blur: .005 },
      ] },
      { a: 8.50, b: 9, see: [[8.50, 'A', 1], [8.64, 'AD', 1.06], [8.80, 'AD', 1.08], [9, 'A', 1.18]], k: [
        { s: 8.50, b: [.92, .15, .42], bl: [.30, .19, -.12], fov: 36, blur: .004 },
        { s: 8.76, b: [.66, .42, .50], bl: [.15, .28, -.13], fov: 34, blur: .005 },
        { s: 9.00, b: [.60, .44, .68], bl: [.055, .270, -.12], fov: 35, blur: .003 },
      ] },
    ];
  }

  sunAt(s) {
    const i = SKY.findIndex(q => s < q[0]), a = SUN[SKY[i < 0 ? SKY.length - 1 : i][1]]; if (s < .95 || s > 1.25) return sunDir(a);
    const k = ss(.95, 1.25, s), l = SUN.left; return sunDir([lerp(l[0], SUN.front[0], k), lerp(l[1], SUN.front[1], k)]);
  }
  low(s) { const q = SKY.find(q => s < q[0]) || SKY[SKY.length - 1]; return SUN[q[1]][2]; }
  at(s, stage) {
    s = clamp(s, 0, 8.9999); const c = Math.floor(s), u = s - c, e = this.ev, R = this.R, clock = stage.stilling || stage.reduced ? 0 : stage.clock;
    const f = { s, sun: this.sunAt(s), sunCol: this.low(s) ? null : [3.55, 2.72, 1.92], exposure: this.low(s) ? 1.32 : 1.08, bloom: this.low(s) ? .05 : .034, key: this.low(s) ? null : [-.62, .70, .45, .30], fx: {}, dust: 0, dustL: .03, fade: 1, labels: [], gone: {}, cam: {} };
    const t = f.t = this.T[c](u), pose = { t };
    if (c === 2) pose.smooth = 1.9 * ss(.02, .15, u) * (1 - ss(.80, .95, u));
    // ---- the dart before the film starts: it floats in the evening light, then slides into the half pipe
    if (s < 2) {
      const home = V().copy(this.fwd).multiplyScalar(lerp(330, 0, s5(1.02, 1.62, s))).add(this.seat.p);
      const k = s5(.62, 1.12, s), yaw = -.42 + .95 * u * (c === 0 ? 1 : 0) + (c === 1 ? .95 : 0) + .10 * Math.sin(clock * .35) + .0 * clock;
      const q = new Quaternion().setFromAxisAngle(V(0, 0, 1), Math.PI + yaw).multiply(new Quaternion().setFromAxisAngle(V(1, 0, 0), -.34 + .16 * Math.sin(clock * .27 + 1) + .5 * u * (c === 0 ? 1 : 1))).multiply(new Quaternion().setFromAxisAngle(V(0, 1, 0), .10 + .03 * Math.sin(clock * .4)));
      const mid = V(760, 140, 300), p = V(-80, 0, 0).applyQuaternion(q).add(mid);
      p.z += 5 * Math.sin(clock * .6); p.lerp(home, k); q.slerp(this.seat.q, k); pose.dart = { p, q };
    }
    R.pose(pose);
    if (s < 2) f.rope = this.slack(stage, s);
    // ---- the open side for the look at the gears
    if (s > 2.24 && s < 3.92) f.open = ss(2.24, 2.52, s);                                                                           // shut again behind the hard cut to the flight, when nobody sees it
    if (s > 2.78 && s < 3.92) f.side = ss(2.78, 3.0, s);                                                  // the motor side goes too: nothing stands before the gear with the gap
    if (s > 2.3 && s < 3.6) f.small = 'dart';
    if (c === 4) { const v = ss(.02, .22, u) * (1 - ss(.80, .98, u)); f.pan = [.085 * v, .012 * v]; }
    if (c === 8 && u > .24 && u < .5) f.pan = [.018, 0];
    if (c === 0 || s < 1.2) { const w = Math.sin(clock * .42 + u * 4.2 - 1.2), k = 1 - ss(.95, 1.2, s); f.key = [-.62 * (1 - k) + 1.25 * w * k, .70 - .12 * k, .45 - .1 * k * w * w, .30 + .45 * k]; }                    // a light that runs along the dart
    if (s >= 5 && s < 7) { const k = 1; f.key = [lerp(-.62, -.50, k), lerp(.70, .62, k), lerp(.45, .72, k), lerp(.95, 2.3, k)]; f.keyCol = [lerp(.92, 1.08, k), lerp(.98, 1, k), lerp(1.08, .92, k)]; }  // the sun stands behind the dart: a white board in front throws light back
    this.camera(f, s);
    // ---- what happens on the ground
    const h = this.toW(this.hit.p), r = this.restC;
    if (s > 4.9) {
      const k = clamp((t - e.impact) / .55), S1 = this.slid, z0 = h.z, end = S1.x + .04; const x1 = lerp(h.x, end, 1 - (1 - k) * (1 - k));
      if (t > e.impact) { f.fx.scuff = new Vector4(h.x - .01, Math.max(x1 - .06, h.x), (z0 + S1.z) / 2, k); f.dust = .34 * ss(0, .4, t - e.impact); }
      if (t > e.impact && t < e.impact + 2.6 && c === 5) { const A = V(h.x, .004, h.z), B = V(end - .02, .004, S1.z); f.fx.splash = { t: t - e.impact, from: A, to: B }; f.fx.dust = { t: t - e.impact, from: A, to: B, amt: .42, size: .045 }; }
    }
    if (t > e.righted - .5) { f.fx.bed = this.bed; f.fx.bedW = ss(e.righted - .5, e.deploy0 - 1, t); }
    if (c >= 6 && t >= e.drills0 - .4) this.drills(f, s, c, u, t);
    if (c === 7) f.dustL = .06;
    f.groundAt = f.cam.look; f.shadowAt = f.cam.look;
    f.shadowR = clamp(f.cam.pos.distanceTo(f.cam.look) * .95, .22, 3.2);
    f.base = null; if (s > 2.97 && s < 3.56) this.gap(f, s); this.words(f, s, c, u, t);
    return f;
  }

  // the rope between the seat and a dart that hangs in front of the launcher: it sags
  slack(stage, s) {
    const n = this.R.line(0, this.buf || (this.buf = new Float32Array(600))), p = this.buf, m = 25, end = V(164, 0, 0).applyMatrix4(this.R.joints[this.R.dartRoot].world), a = V(p[3 * m - 3], p[3 * m - 2], p[3 * m - 1]);
    const L = a.distanceTo(end), sag = L * .22 * ss(.02, .2, L / 1000);
    for (let i = m; i < n; i++) { const k = (i - m + 1) / (n - m); p[3 * i] = lerp(a.x, end.x, k); p[3 * i + 1] = lerp(a.y, end.y, k); p[3 * i + 2] = lerp(a.z, end.z, k) - sag * 4 * k * (1 - k); }
    return { p, n };
  }

  drills(f, s, c, u, t) {
    const e = this.ev, R = this.R, near = [], q = (n, x) => this.toW(V(x, 0, 0).add(V(50, n === 'L' ? 23 : -23, 11)).applyMatrix4(new Matrix4()));
    const at = (n, x) => { const j = R.joints[R.byName['dart_pod_' + n]]; return this.toW(V(x, 0, 0).applyMatrix4(j.world)); };
    const E = {}, spin = clamp((t - e.drills0) / (e.anchored - e.drills0));
    for (const n of 'LR') {
      const a = at(n, 8), b = at(n, 103), ax = b.clone().sub(a).normalize(); const L = b.y < 0 ? b.y / ax.y : 0; const ent = b.clone().addScaledVector(ax, -L);            // where the screw goes through the surface, and how far
      E[n] = { ent, ax, L: Math.max(0, L), side: ent.z };
    }
    const N = E.L.ent.z > E.R.ent.z ? 'L' : 'R', F = N === 'L' ? 'R' : 'L', out = c === 8 ? ss(0, .24, u) : 0;
    const grow = c === 6 ? ss(.25, 1, spin) : 1;
    f.fx.mound = [N, F].map(n => new Vector4(E[n].ent.x, E[n].ent.z, .021, (.0075 * grow + (c === 8 ? .001 : 0)) * (t > e.drills0 ? 1 : 0)));
    if (this.held && c > 6) f.fx.mound = this.held; else if (c === 6 && spin >= .98) this.held = f.fx.mound;
    if (c === 6) {
      f.fx.spoil = { t: t - e.drills0, end: e.anchored - e.drills0, e: [N, F].map(n => new Vector4(E[n].ent.x, E[n].ent.y + .002, E[n].ent.z, E[n].L)), ax: E[N].ax };
      const k = ss(.14, .34, u) * (1 - ss(.93, 1, u)) , z = lerp(.62, E[N].ent.z, k);
      if (k > 0) f.fx.cut = { plane: new Vector4(0, 0, 1, z), x: E[N].ent.x, a: new Vector4(E[N].ent.x, E[N].ent.y, E[N].L + .002, k > .98 ? 1 : 0), b: new Vector4(E[N].ax.x, E[N].ax.y, 0, 0) };
    }
  }

  // the middle of the dart in the landing chapter, as a calm eye follows it
  follow(s) {
    const o = V(), p = V(), q = new Quaternion(), n = 11; for (let i = 0; i < n; i++) { const u = clamp(s - 5 + (i / (n - 1) - .5) * .16); this.R.dartAt(this.T[5](u), p, q); o.add(this.toW(V(80, 0, 0).applyQuaternion(q).add(p))); }
    return o.multiplyScalar(1 / n);
  }

  camera(f, s) {
    const sh = this.shots.find(q => s >= q.a && s < q.b) || this.shots[this.shots.length - 1], K = sh.k;
    let i = 0; while (i < K.length - 2 && K[i + 1].s <= s) i++;
    const D = this.dartW(80, 0, 0), B = this.baseW(0, 0, GZ), O = V(0, 0, 0);
    const FC = K.some(q => q.f) ? this.follow(s) : null;
    const place = q => q.f ? [V(FC.x + q.f[0], q.f[1], FC.z + q.f[2]), V(FC.x + q.fl[0], q.fl[1], FC.z + q.fl[2])] : q.d ? [V(...q.d).add(D), V(...q.l).add(D)] : q.b ? [V(...q.b).add(B), V(...q.bl).add(B)] : [V(...q.w), V(...q.wl)];
    const P = K.map((q, j) => Math.abs(j - i) < 3 ? place(q) : null);
    const her = g => { const a = K[i], b = K[i + 1], h = b.s - a.s, x = clamp((s - a.s) / h), x2 = x * x, x3 = x2 * x;
      const m = j => { if (j <= 0 || j >= K.length - 1) return 0; return (g(j + 1) - g(j - 1)) / (K[j + 1].s - K[j - 1].s); };
      return (2 * x3 - 3 * x2 + 1) * g(i) + (x3 - 2 * x2 + x) * h * m(i) + (3 * x2 - 2 * x3) * g(i + 1) + (x3 - x2) * h * m(i + 1); };
    const v3 = w => V(her(j => P[j][w].x), her(j => P[j][w].y), her(j => P[j][w].z));
    const c = f.cam; c.pos = v3(0); c.look = v3(1); c.fov = her(j => K[j].fov); c.blur = Math.max(0, her(j => K[j].blur)); c.roll = her(j => K[j].roll || 0); c.minY = .010;
    c.see = sh.see; c.shot = sh; c.calm = FC;
    // a cut between two shots goes through a short dark moment
    const near = Math.min(...this.shots.slice(1).filter(q => !q.soft).map(q => Math.abs(s - q.a))); f.fade = .02 + .98 * ss(0, .014, near);
    if (K[i].foc || K[i + 1].foc) c.focusAt = null;
  }

  // nobody can stop in the dark moment of a cut
  offCut(s) { for (const q of this.shots) if (q.a && !q.soft && Math.abs(s - q.a) < .014) return q.a + (s < q.a ? -.014 : .014); return s; }

  // a drawn line where the big gear has no teeth for the sled, and on to its name. Behind the gap the gear has a full second ring for the small gear
  gap(f, s) {
    const at = (r, a) => this.baseW(68.6 + r * Math.cos(a), 129.5, 46.3 + r * Math.sin(a), 'launch_big_gear'), A = 1.80, B = 4.01, T = this.baseW(107, 129.5, -13), end = 1 - ss(3.50, 3.56, s), k = ss(2.97, 3.12, s) * end, l = ss(3.10, 3.18, s) * end;
    const [a, b] = at(50, A).distanceTo(T) > at(50, B).distanceTo(T) ? [A, B] : [B, A], q = x => lerp(a, b, x), arc = [...Array(41).keys()].map(i => at(50, q(k * i / 40)));            // it grows from the rack towards the name
    f.mark = k ? [arc, [at(46, a), at(54, a)]] : []; if (k > .99) f.mark.push([at(46, b), at(54, b)]); if (l) f.mark.push([at(54, b), at(54, b).lerp(T, l)]);
  }

  words(f, s, c, u, t) {
    const add = (id, text, at, a, b) => { if (s > a && s < b) f.labels.push({ id, text, at }); };
    add('pipe', 'half pipe', this.baseW(190, 140, 190, 'launch_carriage'), 1.55, 2.0);
    add('rope', 'rope', this.dartW(175, 0, 0), 1.62, 2.0);
    add('gear', 'big gear with a gap', this.baseW(84, 131, -15), 2.42, 3.02);
    add('gap', 'the gap: no teeth', this.baseW(107, 129.5, -15), 3.15, 3.54);
    add('spr', 'springs', this.baseW(110, s < 2.34 ? 78 : 187, 160), 2.02, 3.0);
    add('sled', 'sled', this.baseW(150, 131, 170, 'launch_carriage'), 2.05, 3.0);
add('leg', 'turning leg', this.toW(V(100, 0, 15).applyMatrix4(this.R.joints[this.R.byName.dart_leg].world)), c === 5 && t > this.ev.righting0 + .3 ? 5 : 9, 5.62);
    if (c === 5) for (const n of 'LR') if (this.R.joints[this.R.byName['dart_pod_' + n]].val > 4 && t < this.ev.righted + 1) add('roll', 'drill arm', this.toW(V(60, 0, 0).applyMatrix4(this.R.joints[this.R.byName['dart_pod_' + n]].world)), 5.6, 5.9);
    const pod = ['L', 'R'].map(n => q => this.toW(V(q, 0, 0).applyMatrix4(this.R.joints[this.R.byName['dart_pod_' + n]].world))).sort((a, b) => b(20).z - a(20).z)[0];                    // the arm on the side of the camera
    add('arm', 'drill arm', pod(20), 6.08, 6.5);
    add('screw', 'ground screw', pod(80), 6.45, 6.95);
    add('collar', 'sliding collar', this.baseW(-227, 100, -84, 'winch_collar'), 7.04, 7.40);
    add('drum', 'rope drum', this.baseW(-227, 135, -60), 7.04, 7.40);
  }

  // ---------------------------------------------------------------- one machine alone
  away(n, q) { return this.away_[q.g] || [0, 0, 0]; }
  orbit0(m) { return m === 'dart' ? { az: .62, el: .30, zoom: 1 } : { az: .62, el: .34, zoom: 1 }; }
  free(n, stage, x) {
    const R = this.R, dart = n === 'dart', b = stage.orb, k = ss(0, 1, x);
    if (!b.touched && !stage.reduced && !stage.stilling && !stage.opts.manual) b.az += .0022; else if (b.vaz && !stage.opts.manual) { b.az += b.vaz *= .93; }
    const f = { s: -1, t: 0, sun: V(-.35, .80, .50).normalize(), exposure: .80, bloom: .026, sunCol: [1.35, 1.28, 1.20], fx: {}, dust: 0, dustL: 0, labels: [], gone: {}, cam: {}, world: false, table: true, show: { dart, launcher: !dart }, explode: x, rope: false, bloom: .06, vig: .9 };
    const lift = dart ? 120 + 75 * k : 0;
    R.pose({ t: 0, dart: { p: V(-80, 0, GZ + lift), q: new Quaternion() } });
    stage.setShift(k);
    const c = dart ? V(.004, .118 + .092 * k, 0) : V(-.02 + .03 * k, .19 + .10 * k, -.05 + .02 * k), rad = (dart ? lerp(.30, .60, k) : lerp(1.02, 1.72, k)) * b.zoom;
    f.lift = dart ? 0 : .085 * k;
    f.cam = { look: c, pos: V(Math.sin(b.az) * Math.cos(b.el), Math.sin(b.el), Math.cos(b.az) * Math.cos(b.el)).multiplyScalar(rad).add(c), fov: 30, blur: lerp(.004, .0015, k), minY: .015, need: dart ? lerp(.118, .188, k) * b.zoom : lerp(.33, .43, k) * b.zoom };
    f.shadowAt = c; f.shadowR = dart ? lerp(.22, .36, k) : lerp(.42, .75, k);
    this.tags(f, n, stage, x); return f;
  }
  tags(f, n, stage, x) {
    if (x < .55 && !stage.lit) return; const m = stage.machines[n];
    if (!this.mid) { this.mid = {}; for (const q of ['dart', 'launcher']) for (const p of stage.machines[q].parts) { const g = this.mid[p.g] || (this.mid[p.g] = { lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] }); for (let i = 0; i < 3; i++) { g.lo[i] = Math.min(g.lo[i], p.lo[i]); g.hi[i] = Math.max(g.hi[i], p.hi[i]); } } }
    const k = ss(0, 1, x), root = this.R.joints[m.rootJoint].world;
    for (const p of PIECES) { if (p.of !== n || (stage.lit ? stage.lit !== p.id : !p.label)) continue; let g = this.mid[p.id]; if (p.id === 'springs') g = { lo: [20, 75, 90], hi: [160, 200, 190] }; if (!g) continue;
      const a = V((g.lo[0] + g.hi[0]) / 2 + p.way[0] * k, (g.lo[1] + g.hi[1]) / 2 + p.way[1] * k, lerp(g.lo[2], g.hi[2], .6) + p.way[2] * k); f.labels.push({ id: p.id, text: p.name, at: this.toW(a.applyMatrix4(root)).add(V(0, f.lift || 0, 0)) }); }
  }
}
