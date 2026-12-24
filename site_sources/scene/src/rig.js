// The machines as they move: the joints of base/tools/system_sim.py, posed at any moment of the mission, and one small
// texture that carries place and look of every part to the shaders.
import { Matrix4, Vector3, Quaternion, DataTexture, RGBAFormat, FloatType, NearestFilter, Color } from '../vendor/three.min.js';

const V = (x, y, z) => new Vector3(x, y, z);
const ONE = V(1, 1, 1);
export const TEXELS = 8;                                                // for each part: 3 place, colour, surface, print direction, extra

export class Rig {
  constructor(data) {
    const h = data.head;
    this.head = h;
    this.t = Float64Array.from(data.get('t'), x => x / 1e4);
    this.n = this.t.length;
    this.jv = data.get('j'); this.jc = h.toc.j.c;
    this.dp = data.get('dp'); this.dq = data.get('dq');
    this.lines = data.get('l'); this.lineN = h.tracks.line;
    this.joints = h.joints.map(j => {
      const pre = new Matrix4().makeTranslation(...j.origin);
      if (j.base) { const m = new Matrix4(); m.set(...j.base); pre.multiply(m); }
      return { name: j.name, parent: j.parent, kind: j.kind, axis: V(...j.axis), pre, col: j.t, c: j.c || 0, val: 0, world: new Matrix4(), rest: new Matrix4(), delta: new Matrix4() };
    });
    this.byName = Object.fromEntries(this.joints.map((j, i) => [j.name, i]));
    // The stored course can still turn the drills as for an older dart, whose threads were the other way round. Going in, the left drill (left-hand thread) turns
    // anticlockwise seen towards its tip, the right one clockwise. If the data is right nothing changes. docs/media/src/check_drill_hand.py reads the threads from the drawing
    for (const [n, want] of [['dart_auger_L', -1], ['dart_auger_R', 1]]) { const e = h.events, j = this.joints[this.byName[n]]; j.sign = (this.value(n, e.anchored) - this.value(n, e.drills0)) * want < 0 ? -1 : 1; }
    this.dartRoot = this.byName.dart_root;
    this.dart = { p: V(0, 0, 0), q: new Quaternion() };
    this.rover = 0; this.lift = 0;
    this.pose({ t: 0 });
    for (const j of this.joints) j.rest.copy(j.world).invert();
    this.when = h.events; const at = t => { this.dartAt(t, _p, _q2); return _p.x; }; this.span = [at(this.when.sep), at(this.when.impact)];
    this.machine = {};
  }

  // where moment t lies between the samples
  index(t) {
    const T = this.t;
    if (t <= T[0]) return [0, 0];
    if (t >= T[this.n - 1]) return [this.n - 2, 1];
    let lo = 0, hi = this.n - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (T[m] <= t) lo = m; else hi = m; }
    return [lo, (t - T[lo]) / (T[hi] - T[lo])];
  }

  value(name, t) {
    const j = this.joints[this.byName[name]];
    if (j.col === undefined) return j.c;
    const [i, f] = this.index(t), a = this.jv[i * this.jc + j.col], b = this.jv[(i + 1) * this.jc + j.col];
    return (a + (b - a) * f) / 100;
  }

  dartAt(t, p, q) {
    const [i, f] = this.index(t), P = this.dp, Q = this.dq;
    p.set(P[3 * i] + (P[3 * i + 3] - P[3 * i]) * f, P[3 * i + 1] + (P[3 * i + 4] - P[3 * i + 1]) * f, P[3 * i + 2] + (P[3 * i + 5] - P[3 * i + 2]) * f).multiplyScalar(1 / 20);
    q.set(Q[4 * i], Q[4 * i + 1], Q[4 * i + 2], Q[4 * i + 3]).normalize();
    _q.set(Q[4 * i + 4], Q[4 * i + 5], Q[4 * i + 6], Q[4 * i + 7]).normalize();
    q.slerp(_q, f); p.z += this.lift * (this.k = this.up(t, p));
  }
  // The mission was worked out with the launcher standing on the ground. Here it stands on a rover: this is how much of the rover's height
  // (0 to 1) the dart has at moment t. All of it in the rail, less and less on the way through the air, none on the ground, and all again on the way up into the rail
  up(t, p) {
    const e = this.when; if (!this.lift || t <= e.sep) return 1;
    if (t < e.impact) return 1 - Math.min(1, Math.max(0, (p.x - this.span[0]) / (this.span[1] - this.span[0])));
    return t < e.reel1 ? 0 : Math.min(1, Math.max(0, (p.z + 173 - 21) / 351));
  }

  // s: {t, values: {joint: value}, smooth: seconds, dart: {p, q}}
  pose(s) {
    const [i, f] = this.index(s.t);
    for (const j of this.joints) {
      let v = j.c;
      if (s.values && j.name in s.values) v = s.values[j.name];
      else if (j.col !== undefined) {
        if (s.smooth) {                                                 // time lapse: the mean over a little while, as a long exposure sees it
          v = 0;
          for (let k = -3; k <= 3; k++) v += this.value(j.name, s.t + s.smooth * k / 6);
          v /= 7;
        } else { const a = this.jv[i * this.jc + j.col], b = this.jv[(i + 1) * this.jc + j.col]; v = (a + (b - a) * f) / 100; }
      }
      j.val = s.values && j.name in s.values ? v : v * (j.sign || 1);
    }
    if (s.dart) { this.dart.p.copy(s.dart.p); this.dart.q.copy(s.dart.q); } else this.dartAt(s.t, this.dart.p, this.dart.q);
    for (const j of this.joints) {
      if (j.kind === 'free') { j.world.compose(this.dart.p, this.dart.q, ONE); continue; }
      j.world.copy(j.pre);
      if (j.parent >= 0 && j.name !== 'dart_root') j.world.premultiply(this.joints[j.parent].world);
      if (j.kind === 'slide') _m.makeTranslation(j.axis.x * j.val, j.axis.y * j.val, j.axis.z * j.val);
      else if (j.kind === 'rev') _m.makeRotationAxis(j.axis, j.val * Math.PI / 180);
      else _m.identity();
      j.world.multiply(_m); if (j === this.joints[0]) j.world.elements[14] += this.lift;
    }
    this.now = s.t;
  }

  pull(t) { const [i, f] = this.index(t), L = this.head.states.tension; return L[i] + ((L[i + 1] ?? L[i]) - L[i]) * f; }                     // N in the rope

  // the rope at moment t as points in mm (base frame)
  line(t, out) {
    const [i, f] = this.index(t), c = this.lineN * 3, L = this.lines, a = i * c, b = a + c;
    for (let k = 0; k < c; k++) out[k] = (L[a + k] + (L[b + k] - L[a + k]) * f) / 5;
    if (this.lift) {
      const n = this.lineN, e = this.when, m = 25, E = 3 * n - 3, x0 = out[3 * m], z0 = out[3 * m + 2], x1 = out[E], z1 = out[E + 2], dx = Math.max(1, x1 - x0); this.dartAt(t, _p, _q2); const end = this.k;
      const air = t <= e.sep ? 1 : t < e.impact ? 1 : 1 - Math.min(1, (t - e.impact) / 1.2);                         // in the air it is a matter of how far along the rope, on the ground of how high the rope lies there
      for (let k = 0; k < n; k++) {
        let w = 1; if (k >= m && t > e.sep) { const h = Math.min(1, Math.max(0, (out[3 * k] - x0) / dx)), g = Math.min(1, Math.max(0, (out[3 * k + 2] - z1) / Math.max(1, z0 - z1))); w = air * (1 + (end - 1) * h) + (1 - air) * (end + (1 - end) * g); }
        out[3 * k + 2] += this.lift * w;
      }
    }
    return this.lineN;
  }
}
const PX = -227.6, PZ = -84.6;                                          // axis of the drum (rest frame, mm)
const _p = V(0, 0, 0), _q2 = new Quaternion(), _q = new Quaternion(), _m = new Matrix4(), _n = new Matrix4(), _c = new Color();

// one machine: its parts, their places in the machine's own frame, and the texture
export class Machine {
  constructor(rig, name, looks) {
    this.rig = rig; this.name = name;
    this.parts = rig.head.blocks[name].parts;
    this.rootJoint = name === 'dart' ? rig.dartRoot : 0;
    const n = this.parts.length;
    this.data = new Float32Array(n * TEXELS * 4);
    this.tex = new DataTexture(this.data, TEXELS, n, RGBAFormat, FloatType);
    this.tex.minFilter = this.tex.magFilter = NearestFilter;
    this.root = new Matrix4(); this.rootInv = new Matrix4(); this.restRootInv = new Matrix4();
    this.shift = this.parts.map(() => V(0, 0, 0));
    this.parts.forEach((p, i) => {
      const o = i * TEXELS * 4 + 12, d = this.data, L = looks[p.m];
      _c.set(p.c);
      d.set([_c.r, _c.g, _c.b, p.m], o);
      d.set([L.rough, L.metal, L.f0 ?? 0.04, p.still ? 1 : 0], o + 4);
      d.set([p.pd[0], p.pd[1], p.pd[2], (i * 0.6180339) % 1], o + 8);
      d.set([0, 1, 0, 0], o + 12);                                       // light, alive, spare, spare
    });
    this.moves = this.parts.map(p => this.isMoving(p.j));
    // rest: the vertices are stored in the base frame (launcher) or in the dart's own frame
    this.isDart = name === 'dart';
  }
  isMoving(j) {
    while (j >= 0 && j !== this.rootJoint) { if (this.rig.joints[j].col !== undefined) return true; j = this.rig.joints[j].parent; }
    return false;
  }
  update() {
    const J = this.rig.joints, d = this.data;
    this.root.copy(J[this.rootJoint].world); this.rootInv.copy(this.root).invert();
    if (!this._rest) { this._rest = J[this.rootJoint].rest.clone().invert(); }
    this.parts.forEach((p, i) => {
      const o = i * TEXELS * 4, j = J[p.j];
      _m.multiplyMatrices(this.rootInv, j.world).multiply(j.rest);       // rest base frame -> root frame now
      if (this.isDart) _m.multiply(this._rest);                          // the dart's rest frame is its own root
      if (p.m === 14) { const k = this.pack(); _m.multiply(_n.makeTranslation(PX, 0, PZ)).multiply(_n.makeScale(k, 1, k)).multiply(_n.makeTranslation(-PX, 0, -PZ)); }
      const e = _m.elements, s = this.shift[i];
      d[o] = e[0]; d[o + 1] = e[4]; d[o + 2] = e[8]; d[o + 3] = e[12] + s.x;
      d[o + 4] = e[1]; d[o + 5] = e[5]; d[o + 6] = e[9]; d[o + 7] = e[13] + s.y;
      d[o + 8] = e[2]; d[o + 9] = e[6]; d[o + 10] = e[10]; d[o + 11] = e[14] + s.z;
    });
    this.tex.needsUpdate = true;
  }
  cut(fn) { this.parts.forEach((p, i) => { this.data[i * TEXELS * 4 + 19] = fn(p) || 0; }); }                     // 1 the near half of the launcher, 2 the motor side
  fade(fn) { this.parts.forEach((p, i) => { this.data[i * TEXELS * 4 + 26] = fn(p); }); }                                 // 0 there, 1 gone
  pack() { const [i, f] = this.rig.index(this.rig.now), L = this.rig.head.states.line, out = L[i] + (L[i + 1] - L[i]) * f; return Math.sqrt(.36 + .64 * Math.max(0, 1 - out / 13)); }   // the wound rope gets thinner as the line runs out
  setGlow(fn) { this.parts.forEach((p, i) => { const v = fn(p), o = i * TEXELS * 4 + 24; this.data[o] = v[0]; this.data[o + 1] = v[1]; }); this.tex.needsUpdate = true; }
}
