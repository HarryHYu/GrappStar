// The film: which moment of the calculated mission is shown at which place of the scroll bar, where the camera stands, what is sharp.
import { Vector3, Quaternion, Matrix4, Vector4 } from '../vendor/three.min.js';
import { PIECES } from './pieces.js';
import { DECK } from './rover.js';

export const CHAPTERS = [
  { id: 'hero', title: 'The dart', len: 9, still: 0 },
  { id: 'load', title: 'Load', len: 7, still: .82 },
  { id: 'draw', title: 'Draw the springs', len: 12, still: .72 },
  { id: 'shot', title: 'Shot', len: 9, still: .641 },
  { id: 'flight', title: 'Flight', len: 7, still: .30 },
  { id: 'landing', title: 'Land and turn over', len: 11, still: .60 },
  { id: 'drill', title: 'Drill in', len: 12, still: .74 },
  { id: 'pull', title: 'Pull', len: 12, still: .56 },
  { id: 'home', title: 'Let go and come home', len: 13, still: .985 },
];
const GZ = -173, V = (x, y, z) => new Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
// The shot runs by itself, once and in real time, as soon as the scroll passes a; b is the place where the film goes on. Seconds before and after the release
export const BANG = { a: 3.60, b: 3.74, wait: .25, len: 1.2 };
// In which part of each chapter its words are on the screen. Between them there is a picture without words. The page may bring its own list
export const TEXT = [[0, .46], [.08, .80], [.08, .80], [.06, .50], [.12, .72], [.24, .86], [.32, .88], [.08, .80], [.08, .60]];
const TILT = 15 * Math.PI / 180;                                          // the slope of the pull shot: the example the page Try it says yes to
// Where the sun stands: on the side of the camera wherever a machine is shown, low behind the dart where it lies on the ground.
// [until, turn round (0 = along the flight, 90 = towards the camera's side), height], degrees. It jumps only at hard cuts; between the first two shots it wanders with the camera.
const SUN = { left: [149, 25.7, 0], front: [19.5, 25, 0], back: [-50.2, 21, 1], slope: [58, 30, 0] };                                   // the third: 1 = a warm sun behind things, 0 = a clearer one before them
const SKY = [[.95, 'left'], [5, 'front'], [7, 'back'], [7.42, 'left'], [8, 'slope'], [9, 'front']];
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
    this.stage = stage; const R = this.R = stage.rig; R.lift = DECK * 1000; const e = this.ev = stage.data.head.events;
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
      u => course([[0, e.fire0], [.36, e.release - .34], [.60, e.release - BANG.wait], [1, e.release]], u),
      () => 0,
      u => course([[0, e.impact - .045], [.12, e.impact], [.24, e.impact + .17], [.33, e.impact + .62], [.45, 52.1], [.62, 53.45], [.73, 54.5], [.80, 57], [.92, 62.4], [1, e.deploy0]], u),
      u => course([[0, e.deploy0], [.16, e.deploy0 + .25], [.88, e.anchored], [1, e.anchored + .3]], u),
      u => course([[0, e.tow0 - .1], [.06, e.tow0], [.24, e.taut - .08], [.30, e.taut + .02], [.36, e.tension40], [.42, e.rover0 + .25], [.46, e.rover0 + .8], [1, e.rover1]], u),
      u => course([[0, e.release0], [.21, e.release1], [.23, e.reel0], [.49, e.approach0 - .4], [.52, e.approach0], [.88, e.seated], [1, e.seated + .1]], u),
    ];
    this.shots = this.cut();
  }
  // the moment of the mission at place s
  time(s) {
    const e = this.ev, c = Math.min(8, Math.floor(s));
    if (s >= BANG.a && s < BANG.b) return e.release - BANG.wait + (s - BANG.a) / (BANG.b - BANG.a) * BANG.len;
    if (s >= BANG.b && s < 5) return course([[0, e.sep - .022], [.07, e.sep + .006], [.92, e.impact - .13], [1, e.impact - .045]], (s - BANG.b) / (5 - BANG.b));
    return this.T[c](s - c);
  }
  toW(v) { return V(v.x / 1000, (v.z - GZ) / 1000, -v.y / 1000); }
  dartW(x, y, z) { return this.toW(V(x, y, z).applyMatrix4(this.R.joints[this.R.dartRoot].world)); }                    // a point of the dart, now
  baseW(x, y, z, joint) {                                                                                                       // a point of the launcher (rest frame), now
    const j = this.R.joints[joint ? this.R.byName[joint] : 0]; return this.toW(V(x, y, z).applyMatrix4(j.rest).applyMatrix4(j.world));
  }

  // What a shot is about, seen from the camera c: the middle and half the size of it, in tangents of the angle. D the dart, C the
  // calm middle of the landing, P the tips of the drills, A the launcher, V launcher and rover, K the wheels on this side, R rail and sled, G the two big gears,
  // T the last tooth, F the way out of the rail, W the winch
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
      const x = (i + 1) / (n + 1) * 2 - 1, w = (1 - x * x) ** 2, z = clamp(s + x * .06, Math.max(a, 2), b - 1e-4), tz = this.time(z); this.R.dartAt(tz, p, q);
      o.push([w, C.map(k => this.toW(V(...k).applyQuaternion(q).add(p)))]); sum += w;
    }
    return f.cam.near = o.map(([w, k]) => [w / sum, k]);
  }
  about(n, f, c) {
    const box = (lo, hi, fn) => { const o = []; for (const x of [lo[0], hi[0]]) for (const y of [lo[1], hi[1]]) for (const z of [lo[2], hi[2]]) o.push(fn(x, y, z)); return o; };
    if (n === 'P') return ['L', 'R'].map(m => this.toW(V(106, 0, 0).applyMatrix4(this.R.joints[this.R.byName['dart_pod_' + m]].world)));
    if (n === 'C') { const e = c.matrixWorld.elements, X = V(e[0], e[1], e[2]), Y = V(e[4], e[5], e[6]), r = .105; return [[1, 0], [-1, 0], [0, 1], [0, -.62]].map(([a, b]) => f.cam.calm.clone().addScaledVector(X, a * r).addScaledVector(Y, b * r)); }
    if (n === 'V') return box([-355, -170, 0], [200, 310, 545], (x, y, z) => this.baseW(x, y, z + GZ - DECK * 1000));
    if (n === 'K') return box([-350, -175, 0], [200, -120, 150], (x, y, z) => this.baseW(x, y, z + GZ - DECK * 1000));
    if (n === 'F') return [this.baseW(560, 140, 560), this.baseW(500, 140, 560)];
    if (n === 'T') return box([26, 131, 60], [72, 131, 104], (x, y, z) => this.baseW(x, y, z));
    const L = this.stage.machines.launcher, G = { G: ['big_gear', 'drive_gear'], R: ['rail', 'sled'], W: ['drum', 'collar', 'winch_gear'] }[n], B = (this.sets ||= {})[n] ||= L.parts.reduce((b, p) => { if (!G || G.includes(p.g)) for (let i = 0; i < 3; i++) { b[0][i] = Math.min(b[0][i], p.lo[i]); b[1][i] = Math.max(b[1][i], p.hi[i]); } return b; }, [[1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]]);
    return box(B[0], B[1], (x, y, z) => V(x, y, z).applyMatrix4(L.uRoot.value));
  }

  // camera places. d: from the middle of the dart, b: from the foot of the launcher, w: on the field. p where it stands, l where it looks
  cut() {
    const r = this.restC, h = this.toW(this.hit.p);
    const G2 = BANG.a + (BANG.wait + .02) / BANG.len * (BANG.b - BANG.a);                                                   // the last tooth has just let go: straight to the wide picture
    return [
      { a: 0, b: BANG.a, see: [[0, 'D', .92], [.42, 'D', .88], [.62, 'KD', .96], [.92, 'VD', 1], [1.25, 'VD', 1], [1.45, 'A', 1.12], [1.62, 'DR', .84], [1.90, 'D', .54], [2.14, 'D', .54], [2.42, 'A', 1.06], [2.80, 'A', 1.06], [3.05, 'GD', .95], [3.40, 'GD', .95], [3.60, 'T', .92]], k: [
        { s: 0.00, d: [.110, .038, .290], l: [.002, -.004, 0], fov: 27, blur: .011 },
        { s: 0.40, d: [-.060, .030, .300], l: [.004, 0, 0], fov: 27, blur: .010 },
        { s: 0.64, b: [.70, .02, .66], bl: [.12, .06, -.07], fov: 34, blur: .003 },
        { s: 0.92, b: [.72, .14, .84], bl: [.05, .16, -.08], fov: 34, blur: .003 },
        { s: 1.25, b: [.60, .27, .76], bl: [.10, .24, -.12], fov: 35, blur: .004 },
        { s: 1.62, b: [.40, .55, .36], bl: [.09, .295, -.14], fov: 33, blur: .005 },
        { s: 1.90, b: [.21, .61, .17], bl: [.065, .275, -.14], fov: 31, blur: .005 },
        { s: 2.14, b: [.24, .59, .22], bl: [.045, .26, -.14], fov: 32, blur: .004 },
        { s: 2.45, b: [.36, .33, .46], bl: [.0, .16, -.10], fov: 31, blur: .004 },
        { s: 2.80, b: [.33, .32, .44], bl: [-.01, .17, -.12], fov: 31, blur: .004 },
        { s: 3.06, b: [.22, .29, .34], bl: [.080, .235, -.14], fov: 30, blur: .006 },
        { s: 3.38, b: [.12, .26, .36], bl: [.085, .240, -.14], fov: 30, blur: .006 },
        { s: 3.60, b: [.075, .278, -.016], bl: [.049, .253, -.131], fov: 34, blur: .010 },
      ] },
      { a: BANG.a, b: G2, soft: true, see: [[BANG.a, 'T', .92], [G2, 'T', .95]], k: [
        { s: BANG.a, b: [.075, .278, -.016], bl: [.049, .253, -.131], fov: 34, blur: .010 },
        { s: G2, b: [.073, .277, -.018], bl: [.049, .253, -.131], fov: 34, blur: .010 },
      ] },
      { a: G2, b: BANG.b, snap: true, see: [[G2, 'AF', 1.0], [BANG.b, 'AF', 1.0]], k: [
        { s: G2, b: [.74, .10, .72], bl: [.20, .30, -.10], fov: 42, blur: .002 },
        { s: BANG.b, b: [.74, .10, .72], bl: [.20, .30, -.10], fov: 42, blur: .002 },
      ] },
      { a: BANG.b, b: 5.0, snap: true, see: [[BANG.b, 'DR', .95], [3.95, 'D', .60], [4.30, 'D', .60], [4.70, 'D', .62], [5.00, 'D', .62]], k: [
        { s: BANG.b, b: [-.66, .44, .44], bl: [.45, .60, -.12], fov: 40, blur: .003 },
        { s: 3.96, d: [-.36, .10, .56], l: [.06, 0, 0], fov: 37, blur: .004 },
        { s: 4.24, d: [.46, .15, .30], l: [-.10, -.02, 0], fov: 38, blur: .003 },
        { s: 4.50, d: [.56, .02, .24], l: [-.12, -.01, 0], fov: 38, blur: .003 },
        { s: 4.74, d: [.50, -.10, .34], l: [-.10, .0, 0], fov: 38, blur: .004 },
        { s: 5.00, d: [.34, -.02, .46], l: [-.03, .0, 0], fov: 37, blur: .006 },
      ] },
      { a: 5.0, b: 6.02, see: [[5, 'C', .92], [5.80, 'C', .92], [6.02, 'D', .80]], k: [                                              // f: goes along with the dart, but calmly (mean over a little while), height over the ground
        { s: 5.00, f: [.40, .055, .42], fl: [.04, .130, 0], fov: 36, blur: .006 },
        { s: 5.16, f: [.34, .055, .42], fl: [.03, .100, 0], fov: 36, blur: .006 },
        { s: 5.32, f: [.34, .080, .36], fl: [.00, .045, 0], fov: 33, blur: .006 },
        { s: 5.46, f: [.36, .105, .25], fl: [.00, .035, 0], fov: 31, blur: .006 },
        { s: 5.64, f: [.34, .105, .25], fl: [.00, .035, 0], fov: 29, blur: .006 },
        { s: 5.80, f: [.22, .100, .34], fl: [.00, .035, 0], fov: 28, blur: .007 },
        { s: 6.02, f: [-.02, .105, .35], fl: [.00, .030, 0], fov: 31, blur: .008 },
      ] },
      { a: 6.02, b: 7.0, soft: true, see: [[6.02, 'D', .80], [6.30, 'DP', .86], [6.85, 'DP', .88], [7, 'DP', .84]], k: [
        { s: 6.02, w: [r.x - .02, .105, r.z + .35], wl: [r.x, .030, r.z], fov: 31, blur: .008 },
        { s: 6.30, w: [r.x - .10, .080, r.z + .33], wl: [r.x - .002, .008, r.z], fov: 29, blur: .006 },
        { s: 6.60, w: [r.x - .13, .070, r.z + .30], wl: [r.x + .004, -.006, r.z], fov: 28, blur: .005 },
        { s: 6.88, w: [r.x - .17, .078, r.z + .28], wl: [r.x + .004, -.006, r.z], fov: 28, blur: .005 },
        { s: 7.00, w: [r.x - .17, .080, r.z + .30], wl: [r.x + .000, -.002, r.z], fov: 29, blur: .005 },
      ] },
      { a: 7.0, b: 7.42, see: [[7, 'W', .98], [7.42, 'W', .98]], k: [
        { s: 7.00, b: [-.52, .205, .18], bl: [-.200, .118, -.112], fov: 27, blur: .008 },
        { s: 7.42, b: [-.43, .215, .16], bl: [-.200, .122, -.112], fov: 26, blur: .008 },
      ] },
      { a: 7.42, b: 8.0, see: [[7.42, 'V', .98], [7.66, 'V', .92], [7.86, 'DV', .97], [8, 'DV', .97]], k: [                              // the slope: the rover creeps up along the rope
        { s: 7.42, b: [.72, .06, 1.15], bl: [.02, .10, -.07], fov: 33, blur: .002 },
        { s: 7.66, b: [1.15, .08, .85], bl: [.10, .10, -.07], fov: 33, blur: .002 },
        { s: 7.88, w: [r.x + .34, .14, r.z + .52], wl: [r.x - .55, .13, r.z + .05], fov: 34, blur: .003 },
        { s: 8.00, w: [r.x + .36, .15, r.z + .50], wl: [r.x - .50, .13, r.z + .05], fov: 34, blur: .003 },
      ] },
      { a: 8.0, b: 8.24, see: [[8, 'D', .72], [8.24, 'D', .72]], k: [
        { s: 8.00, w: [r.x + .20, .075, r.z + .34], wl: [r.x - .01, .030, r.z], fov: 32, blur: .008 },
        { s: 8.24, w: [r.x + .32, .110, r.z + .34], wl: [r.x - .03, .035, r.z], fov: 32, blur: .008 },
      ] },
      { a: 8.24, b: 8.50, see: [[8.24, 'D', .72], [8.50, 'D', .60]], k: [
        { s: 8.24, d: [.18, .050, .34], l: [-.03, .004, 0], fov: 34, blur: .006 },
        { s: 8.50, d: [.34, .085, .42], l: [-.12, .020, 0], fov: 38, blur: .004 },
      ] },
      { a: 8.50, b: 9, see: [[8.50, 'AD', 1], [8.66, 'DR', .9], [8.82, 'DR', .86], [9, 'V', 1.10]], k: [
        { s: 8.50, b: [.92, .15, .42], bl: [.30, .19, -.12], fov: 36, blur: .003 },
        { s: 8.68, b: [.72, .52, .26], bl: [.13, .34, -.135], fov: 32, blur: .005 },
        { s: 8.82, b: [.52, .64, .24], bl: [.08, .28, -.135], fov: 31, blur: .005 },
        { s: 9.00, b: [.57, .66, .25], bl: [.06, .23, -.130], fov: 33, blur: .003 },
      ] },
    ];
  }

  digging(s) { return ss(.50, .58, s) * (1 - ss(.98, 1.07, s)); }
  sunAt(s) {
    const i = SKY.findIndex(q => s < q[0]), a = SUN[SKY[i < 0 ? SKY.length - 1 : i][1]]; if (s < .95 || s > 1.25) return sunDir(a);
    const k = ss(.95, 1.25, s), l = SUN.left; return sunDir([lerp(l[0], SUN.front[0], k), lerp(l[1], SUN.front[1], k)]);
  }
  low(s) { const q = SKY.find(q => s < q[0]) || SKY[SKY.length - 1]; return SUN[q[1]][2]; }
  at(s, stage) {
    s = clamp(s, 0, 8.9999); const c = Math.floor(s), u = s - c, e = this.ev, R = this.R, held = stage.stilling || stage.reduced, clock = held ? (c ? 3.1 : 0) : stage.clock;              // the still of the first chapter is the very first picture of the film, so that the change to the moving one does not show
    const f = { s, sun: this.sunAt(s), sunCol: this.low(s) ? null : [3.55, 2.72, 1.92], exposure: this.low(s) ? 1.32 : 1.08, bloom: this.low(s) ? .05 : .026, key: this.low(s) ? null : [-.62, .70, .45, .30], fx: {}, dust: 0, dustL: .03, fade: 1, labels: [], gone: {}, cam: {} };
    const t = f.t = this.time(s), pose = { t }; R.lift = DECK * 1000; f.rover = { x: 0, dug: 1 };
    if (c === 2) pose.smooth = 1.9 * ss(.02, .15, u) * (1 - ss(.80, .95, u));
    // ---- the dart before the film starts: it floats in the evening light, then slides into the half pipe. In the first second and a half the rope pulls tight and one drill turns once
    if (s < 2) {
      const home = V().copy(this.fwd).multiplyScalar(lerp(330, 0, s5(1.02, 1.62, s))).add(this.seat.p);
      const k = s5(.62, 1.12, s), hang = 1 - ss(.45, .75, s), wake = ss(0, 1.5, clock), yaw = -.42 + .95 * u * (c === 0 ? 1 : 0) + (c === 1 ? .95 : 0) + (.13 * Math.sin(clock * .785) - .04 * (1 - wake)) * (.35 + .65 * hang);
      const q = new Quaternion().setFromAxisAngle(V(0, 0, 1), Math.PI + yaw).multiply(new Quaternion().setFromAxisAngle(V(1, 0, 0), -.34 + .17 * Math.sin(clock * .61 + 1) + .5 * u * (c === 0 ? 1 : 1))).multiply(new Quaternion().setFromAxisAngle(V(0, 1, 0), .10 + .04 * Math.sin(clock * .9)));
      const mid = V(760, 140, 300), p = V(-80, 0, 0).applyQuaternion(q).add(mid);
      p.z += 6 * Math.sin(clock * .785 + .4); p.lerp(home, k); q.slerp(this.seat.q, k); pose.dart = { p, q };
      pose.values = { dart_auger_R: 360 * s5(.35, 1.75, clock), dart_auger_L: -360 * s5(4.6, 6.2, clock % 8) };
      // the wheels turn and find nothing to hold on to: the rover sinks in, the soil flies
      const d = this.dug = ss(.52, 1.0, s); f.rover.dug = lerp(.30, 1, d); f.rover.y = .014 * (1 - d); f.rover.spin = stage.wheel || 0; R.lift += 14 * (1 - d);
      if (s > .50 && s < 1.12) f.fx.spray = { t: stage.stilling || stage.reduced ? 3.3 : stage.clock, amt: this.digging(s), x: 0 };
    }
    R.pose(pose); f.rover.x = R.joints[0].val / 1000;
    const hard = c === 6 ? (1 - (this.dug1 ?? 1)) * ss(6.02, 6.12, s) : 0; f.dug = 1 - hard; if (hard) this.standing(f, pose, hard);
    if (s < 2) f.rope = this.slack(stage, s);
    if (s >= 7.42 && s < 8) f.tilt = TILT;
    if (s >= 7 && s < 7.42) f.rope = this.tighten(s, clock);
    // ---- the open side for the look at the gears
    if (s > 2.24 && s < BANG.b) f.open = ss(2.24, 2.52, s);                                                                           // shut again behind the hard cut to the flight, when nobody sees it
    if (s > 2.78 && s < BANG.b) f.side = ss(2.78, 3.0, s);                                                  // the motor side goes too: nothing stands before the gear with the gap
    if (s > 2.3 && s < 3.4) f.small = 'dart';
    if (s >= BANG.b && s < 5) { const v = ss(3.86, 4.05, s) * (1 - ss(4.82, 4.98, s)); f.pan = [.070 * v, .010 * v]; }
    if (s >= BANG.a && s < BANG.b) this.bang(f, t - e.release);
    if (c === 8 && u > .24 && u < .5) f.pan = [.018, 0];
    if (c === 0 || s < 1.2) {                                                                                      // a light that runs along the dart, at once when the page opens and then every eight seconds
      const k = 1 - ss(.55, .9, s), w = held ? -.35 : clock < 2.2 ? lerp(-1.15, 1.15, ss(.1, 1.6, clock)) : Math.cos((clock - 2.2) * .785) * 1.15, g = Math.exp(-w * w * 1.4) + .35;
      f.key = [-.62 * (1 - k) + 1.5 * w * k, .70 - .05 * k, .45 - .1 * k, .30 + 1.5 * k * g]; f.keyCol = [1.05, .98, .90];
    }
    if (s >= 5 && s < 7) { f.key = [-.50, .62, .72, 2.3]; f.keyCol = [1.08, 1, .92]; }  // the sun stands behind the dart: a white board in front throws light back
    this.camera(f, s);
    // ---- what happens on the ground
    const h = this.toW(this.hit.p), r = this.restC;
    if (s > 4.9) {
      const k = clamp((t - e.impact) / .55), S1 = this.slid, z0 = h.z, end = S1.x + .04; const x1 = lerp(h.x, end, 1 - (1 - k) * (1 - k));
      if (t > e.impact) { f.fx.scuff = new Vector4(h.x - .01, Math.max(x1 - .06, h.x), (z0 + S1.z) / 2, k); f.dust = .34 * ss(0, .4, t - e.impact); }
      if (t > e.impact && t < e.impact + 2.6 && c === 5) { const A = V(h.x, .004, h.z), B = V(end - .02, .004, S1.z); f.fx.splash = { t: t - e.impact, from: A, to: B }; f.fx.dust = { t: t - e.impact, from: A, to: B, amt: .42, size: .045 }; }
    }
    if (t > e.righted - .5) { f.fx.bed = this.bed; f.fx.bedW = ss(e.righted - .5, e.deploy0 - 1, t) * (1 - (f.up || 0)); }
    if (c >= 6 && t >= e.drills0 - .4) this.drills(f, s, c, u, t);
    if (c === 7) f.dustL = .06;
    f.groundAt = f.cam.look; f.shadowAt = f.cam.look;
    f.shadowR = clamp(f.cam.pos.distanceTo(f.cam.look) * .95, .22, 3.2);
    if (c === 7) f.pull = 17 * clamp(this.R.pull(t) / 40);                                                // the calculated need of this slope, reached in the way the simulated winch pulls tight
    f.stakes = s >= BANG.a && (s < 7.42 || s >= 8);
    f.base = null; if (s > 2.97 && s < 3.50) this.gap(f, s); this.words(f, s, c, u, t);
    return f;
  }

  // the shot itself, in real time. x: seconds after the last tooth has let go
  bang(f, x) {
    const e = this.ev, hit = x - (e.home - e.release), k = f.cam; f.exposure *= 1.03;
    if (hit > 0) {
      const a = Math.exp(-hit / .034), w = hit * 2 * Math.PI * 21; f.kick = [-.006 * a * Math.cos(w), .0035 * a * Math.cos(w * 1.27), .002 * a * Math.sin(w)]; f.roll = .007 * a * Math.cos(w * .9);       // the blow of the sled goes through the camera: 6 mm, 0.4 degrees, three pictures long
      f.shake = [3.4 * Math.exp(-hit / .17), hit * 2 * Math.PI * 23];                                                                                                          // the springs shiver on
      f.fx.dust = { t: hit * 1.4, from: this.baseW(-190, -60, GZ), to: this.baseW(60, 190, GZ), amt: 1.25, size: .055 };
    }
    if (x > -.01 && x < .5) { const at = d => { const p = V(), q = new Quaternion(); this.R.dartAt(f.t + d, p, q); return this.toW(V(80, 0, 0).applyQuaternion(q).add(p)); }; f.run = [at(-.0055), at(.0055)]; }
  }

  // the rope between the seat and a dart that hangs in front of the launcher: it sags
  slack(stage, s) {
    const n = this.R.line(0, this.buf || (this.buf = new Float32Array(600))), p = this.buf, m = 25, end = V(164, 0, 0).applyMatrix4(this.R.joints[this.R.dartRoot].world), a = V(p[3 * m - 3], p[3 * m - 2], p[3 * m - 1]);
    const L = a.distanceTo(end), c = stage.stilling || stage.reduced ? (s < 1 ? 0 : 9) : stage.clock, pull = 1 - Math.exp(-c * 3.2) * Math.cos(c * 9), sag = L * lerp(.24, .10, s > .3 ? 1 : pull) * ss(.02, .2, L / 1000);                   // it pulls tight when the page opens and swings a little
    for (let i = m; i < n; i++) { const k = (i - m + 1) / (n - m); p[3 * i] = lerp(a.x, end.x, k); p[3 * i + 1] = lerp(a.y, end.y, k); p[3 * i + 2] = lerp(a.z, end.z, k) - sag * 4 * k * (1 - k); }
    return { p, n };
  }

  // close to the winch: the loose rope between drum and sled is pulled straight and trembles for a moment
  tighten(s, clock) {
    const n = this.R.line(this.R.now, this.buf || (this.buf = new Float32Array(600))), p = this.buf, loose = 1 - ss(7.10, 7.26, s), hum = ss(7.22, 7.26, s) * (1 - ss(7.27, 7.40, s)) * Math.sin(clock * 88), m = 20;
    for (let i = 0; i <= m; i++) { const k = Math.sin(Math.PI * i / m), x = 24 * loose * k + 1.7 * hum * k; p[3 * i] += .55 * x; p[3 * i + 2] -= .83 * x; } return { p, n };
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
    f.fx.mound = [N, F].map(n => new Vector4(E[n].ent.x, E[n].ent.z, .021, (.0075 * grow * (.25 + .75 * f.dug) + (c === 8 ? .001 : 0)) * (t > e.drills0 ? 1 : 0)));
    if (this.held && c > 6) f.fx.mound = this.held; else if (c === 6 && spin >= .98 && f.dug === 1) this.held = f.fx.mound;
    if (c === 6) {
      f.fx.spoil = { t: t - e.drills0, end: e.anchored - e.drills0, e: [N, F].map(n => new Vector4(E[n].ent.x, E[n].ent.y + .002, E[n].ent.z, E[n].L)), ax: E[N].ax };
      const k = ss(.14, .34, u) * (1 - ss(.93, 1, u)), far = ss(.60, .72, u), z = lerp(.62, lerp(E[N].ent.z, E[F].ent.z, far), k), W = far < .5 ? N : F, on = k > .98 && (far < .02 || far > .98) ? 1 : 0;           // the cut goes to the drill in front, then on to the one behind: then both are to be seen
      if (k > 0) f.fx.cut = { plane: new Vector4(0, 0, 1, z), x: E[W].ent.x, a: new Vector4(E[W].ent.x, E[W].ent.y, E[W].L + .002, on), b: new Vector4(E[W].ax.x, E[W].ax.y, 0, 0) };
      this.depthLine(f, u, z, E[N].ent.x);
    }
  }

  // Settled soil lets only the points in (CALCULATED, docs/next_version/drill_bite/hold_there: it stops at 5 or 13 mm along the drill, by two sums).
  // The arms go on to their stops all the same, so the dart stands up on its nose and on its two drills and lifts its tail
  standing(f, pose, k) {
    const R = this.R, d = R.dart, D = .0078, root = R.joints[R.dartRoot].world.clone(), P = V(22, 0, -21).applyMatrix4(root), ax = V(0, 1, 0).transformDirection(root), tips = ['L', 'R'].map(n => V(103, 0, 0).applyMatrix4(R.joints[R.byName['dart_pod_' + n]].world)), was = V(166, 0, 0).applyMatrix4(root);
    const turn = a => new Quaternion().setFromAxisAngle(ax, -a), deep = a => { const q = turn(a); return tips.reduce((m, p) => m - (p.clone().sub(P).applyQuaternion(q).add(P).z - GZ) / 2000, 0); };
    if (deep(0) <= D) return; let lo = 0, hi = .9; for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (deep(m) > D) lo = m; else hi = m; }
    const q = turn(lo * k); f.up = Math.min(1, lo * k / .06); pose.dart = { p: d.p.clone().sub(P).applyQuaternion(q).add(P), q: q.clone().multiply(d.q) }; R.pose(pose);
    const n = R.lineN, p = this.ropeUp ||= new Float32Array(n * 3), go = V(166, 0, 0).applyMatrix4(R.joints[R.dartRoot].world).sub(was); R.line(R.now, p); const e = 3 * n - 3, x = p[e], y = p[e + 1];
    for (let i = 0; i < n; i++) { const w = 1 - ss(0, 420, Math.hypot(p[3 * i] - x, p[3 * i + 1] - y)); p[3 * i] += go.x * w; p[3 * i + 1] += go.y * w; p[3 * i + 2] += go.z * w * w; }
    f.rope = { n, p };                                                                                    // the last piece of the rope goes up with the tail
  }

  // a drawn line where the tips are to arrive: 46.5 mm under the ground in a dug bed, about 1 cm in settled soil
  depthLine(f, u, z, x) {
    const k = ss(.40, .50, u) * (1 - ss(.88, .92, u)); if (k <= 0) return; const y = -lerp(.0078, .0465, f.dug), q = (a, b) => V(x + a, b, z + .0012), x0 = .062, x1 = lerp(x0, -.062, k), D = []; for (let a = x0; a > x1; a -= .009) D.push([q(a, y), q(Math.max(a - .0055, x1), y)]);
    f.mark = [...D, [q(x0 + .008, y), q(x0 + .008, -.001)], [q(x0 + .002, -.001), q(x0 + .014, -.001)], [q(x0 + .002, y), q(x0 + .014, y)]]; f.deep = q(x0 + .008, y * .55);
  }

  // the middle of the dart in the landing chapter, as a calm eye follows it
  follow(s) {
    const o = V(), p = V(), q = new Quaternion(), n = 11; for (let i = 0; i < n; i++) { const u = clamp(s - 5 + (i / (n - 1) - .5) * .16); this.R.dartAt(this.time(5 + u), p, q); o.add(this.toW(V(80, 0, 0).applyQuaternion(q).add(p))); }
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
    if (f.kick) { c.pos.x += f.kick[0]; c.pos.y += f.kick[1]; c.pos.z += f.kick[2]; c.roll += f.roll; }
    c.see = sh.see; c.shot = sh; c.calm = FC;
    // a cut between two shots goes through a short dark moment
    const near = Math.min(...this.shots.slice(1).filter(q => !q.soft && !q.snap).map(q => Math.abs(s - q.a))); f.fade = .02 + .98 * ss(0, .014, near);
    if (K[i].foc || K[i + 1].foc) c.focusAt = null;
  }

  // nobody can stop in the dark moment of a cut
  offCut(s) { for (const q of this.shots) if (q.a && !q.soft && !q.snap && Math.abs(s - q.a) < .014) return q.a + (s < q.a ? -.014 : .014); return s; }

  // a drawn line where the big gear has no teeth for the sled, and on to its name. Behind the gap the gear has a full second ring for the small gear
  gap(f, s) {
    const at = (r, a) => this.baseW(68.6 + r * Math.cos(a), 129.5, 46.3 + r * Math.sin(a), 'launch_big_gear'), A = 1.80, B = 4.01, T = this.baseW(107, 129.5, -13), end = 1 - ss(3.42, 3.50, s), k = ss(2.97, 3.12, s) * end, l = ss(3.10, 3.18, s) * end;
    const [a, b] = at(50, A).distanceTo(T) > at(50, B).distanceTo(T) ? [A, B] : [B, A], q = x => lerp(a, b, x), arc = [...Array(41).keys()].map(i => at(50, q(k * i / 40)));            // it grows from the rack towards the name
    f.mark = k ? [arc, [at(46, a), at(54, a)]] : []; if (k > .99) f.mark.push([at(46, b), at(54, b)]); if (l) f.mark.push([at(54, b), at(54, b).lerp(T, l)]);
  }

  words(f, s, c, u, t) {
    const add = (id, text, at, a, b) => { if (s > a && s < b) f.labels.push({ id, text, at }); };
    add('rover', 'stand-in rover', this.baseW(120, -92, GZ - 32), .66, .97);
    add('rover', 'stand-in rover', this.baseW(120, -92, GZ - 32), 7.46, 7.80);
    if (s >= 3.80 && s < 4.90) for (let m = 1; m < 5; m++) f.labels.push({ id: 'm' + m, text: m + ' m', along: [V(.105 + m, .02, -.75), V(.105 + m, .02, -6.8)] });
    add('pipe', 'half pipe', this.baseW(190, 140, 190, 'launch_carriage'), 1.55, 2.0);
    add('rope', 'rope', this.dartW(175, 0, 0), 1.62, 2.0);
    add('gear', 'big gear', this.baseW(84, 131, -15), 2.42, 3.02);
    add('gap', 'the gap: no teeth', this.baseW(107, 129.5, -15), 3.15, 3.46);
    add('spr', 'springs', this.baseW(110, s < 2.34 ? 78 : 187, 160), 2.02, 3.0);
    add('sled', 'sled', this.baseW(150, 131, 170, 'launch_carriage'), 2.05, 3.0);
    add('leg', 'turning leg', this.toW(V(100, 0, 15).applyMatrix4(this.R.joints[this.R.byName.dart_leg].world)), c === 5 && t > this.ev.righting0 + .3 ? 5 : 9, 5.62);
    if (c === 5) for (const n of 'LR') if (this.R.joints[this.R.byName['dart_pod_' + n]].val > 4 && t < this.ev.righted + 1) add('roll', 'drill arm', this.toW(V(60, 0, 0).applyMatrix4(this.R.joints[this.R.byName['dart_pod_' + n]].world)), 5.6, 5.9);
    const pod = ['L', 'R'].map(n => q => this.toW(V(q, 0, 0).applyMatrix4(this.R.joints[this.R.byName['dart_pod_' + n]].world))).sort((a, b) => b(20).z - a(20).z)[0];                    // the arm on the side of the camera
    if (f.deep) add(...(f.dug > .5 ? ['deep', '46.5 mm, calculated'] : ['deep1', 'about 1 cm, calculated']), f.deep, 6.40, 6.90);
    add('arm', 'drill arm', pod(20), 6.08, 6.5);
    add('screw', 'ground screw', pod(80), 6.45, 6.95);
    add('collar', 'sliding collar', this.baseW(-227, 100, -84, 'winch_collar'), 7.04, 7.40);
    add('drum', 'rope drum', this.baseW(-227, 135, -60), 7.04, 7.40);
  }

  // ---------------------------------------------------------------- one machine alone
  away(n, q) { return this.away_[q.g] || [0, 0, 0]; }
  orbit0(m) { return m === 'dart' ? { az: .62, el: .30, zoom: 1 } : { az: .62, el: .34, zoom: 1 }; }
  free(n, stage, x) {
    const R = this.R, dart = n === 'dart', b = stage.orb; R.lift = 0; const k = ss(0, 1, x);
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
