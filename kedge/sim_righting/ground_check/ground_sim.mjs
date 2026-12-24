// The dart on real ground: slopes, bumps, stones, furrows, walls, soft soil, slippery ground, weak leg motor, a pulling line.
// Physics: Rapier (the engine and the solver settings of ../index.html simCore), 1 ms steps, contact shapes / masses / inertias from the CAD
// (geometry.json). The brain is NOT a copy: it is the dart's real program (firmware/dart/kedge_dart/kedge_logic.h, unchanged, compiled to
// fw/kedge_fw_v47.wasm and fw/kedge_fw_v48.wasm). It gets what the real one gets, every 5 ms: motor current, battery voltage, the BNO085's acceleration. It gives motor
// directions back. So steps, limits, retries and tilt thresholds are the program's own.
// Frame: y at right angles to the mean ground, x where the nose points at the start, z to the right. A slope is gravity leaning over:
// phi = the way the nose points at the start, 0 uphill, 90 across, 180 downhill.
import fs from 'fs';
import RAPIER from '../v37_check/node_modules/@dimforge/rapier3d-compat/rapier.es.js';
await RAPIER.init();
const here = f => new URL(f, import.meta.url);
const GEO = JSON.parse(fs.readFileSync(here('geometry.json')));
export const DEG = Math.PI / 180, MM = 1e-3, G = 9.81;
// ---- vectors, quaternions (as simCore)
export const V = (x = 0, y = 0, z = 0) => ({ x, y, z });
export const add = (a, b) => V(a.x + b.x, a.y + b.y, a.z + b.z), sub = (a, b) => V(a.x - b.x, a.y - b.y, a.z - b.z), scl = (a, s) => V(a.x * s, a.y * s, a.z * s);
export const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z, cross = (a, b) => V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
export const len = a => Math.hypot(a.x, a.y, a.z), norm = a => scl(a, 1 / (len(a) || 1));
export const qmul = (a, b) => ({ w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z, x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w });
export const qconj = q => ({ x: -q.x, y: -q.y, z: -q.z, w: q.w });
export const qrot = (q, v) => { const tx = 2 * (q.y * v.z - q.z * v.y), ty = 2 * (q.z * v.x - q.x * v.z), tz = 2 * (q.x * v.y - q.y * v.x);
  return V(v.x + q.w * tx + (q.y * tz - q.z * ty), v.y + q.w * ty + (q.z * tx - q.x * tz), v.z + q.w * tz + (q.x * ty - q.y * tx)); };
export const qaxis = (ax, a) => { const n = norm(ax), s = Math.sin(a / 2); return { x: n.x * s, y: n.y * s, z: n.z * s, w: Math.cos(a / 2) }; };
export function rng(seed) { let a = (seed * 7919 + 13) >>> 0; return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// CAD (x aft from the nose, y to the dart's right, z up; mm) -> sim body frame (x forward, y up, z right; m), origin on the axis at the hull's CG station
const X0 = GEO.mass.hull.cg[0], B = p => V((X0 - p[0]) * MM, p[2] * MM, p[1] * MM), Bd = p => V(-p[0] * MM, p[2] * MM, p[1] * MM), BI = I => V(I[0], I[2], I[1]);
const PIV = B(GEO.pivot), HIN = B(GEO.hinge), TIE = B(GEO.tie), IMU = B([141.5, 0, 4]), TIPX = GEO.pod_tip * MM, TIPZ = GEO.pod_y * MM;
export const NOSE = B([10, 0, -18]), TAILB = B([156, 0, -21]);
const PTS = [...Object.values(GEO.hull).flat().map(B), ...Object.values(GEO.pods).flat().map(p => add(PIV, Bd(p))), ...Object.values(GEO.leg).flat().map(p => add(HIN, Bd(p)))];
const ROUND = { 'front block': [20, 44], 'tail ring': [152, 160] };
const QI = { x: 0, y: 0, z: 0, w: 1 }, GR = (m, f) => ((m & 0xffff) << 16) | (f & 0xffff);

// ---- soils. mu: plastic on that ground. c kPa, phi deg, g kN/m3 (kedge/soil/SOIL_CHECK.md section 3.4) for how far the leg sinks in
export const SOILS = {
  hard: { mu: 0.6, soft: false }, loam: { mu: 0.6, soft: true, c: 5, phi: 28, g: 17 }, lawn: { mu: 0.6, soft: true, c: 10, phi: 28, g: 17 },
  dugbed: { mu: 0.55, soft: true, c: 2, phi: 28, g: 12.5 }, dampsand: { mu: 0.5, soft: true, c: 1.2, phi: 35, g: 17 }, drysand: { mu: 0.5, soft: true, c: 0, phi: 32, g: 15 },
  mud: { mu: 0.35, soft: true, c: 1.5, phi: 5, g: 16 },
};
// ---- motors: 27 rpm at 12 V worm N20; free 25 mA, stall 180 mA at 8 V (bench, kedge/dart_model.py), 0.21 N m stall at 7.4 V = the documents' value,
// worked out from the current, never measured (their own range 0.157 to 0.262). Speeds at 8.0 V: the program's kickSwingMs and podsTravelMs
export const MOTOR = { T74: 0.21, leg: 178 / 3.8, pods: 49.75 / 1.55, iFree: 25, iStallPerV: 22.5 };
const stallT = (Vb, k = 1) => k * MOTOR.T74 * (MOTOR.iStallPerV * Vb - MOTOR.iFree) / (MOTOR.iStallPerV * 7.4 - MOTOR.iFree);

const FW = {};
function firmware(file) {   // one instance of the program; its event lines go to ev[]
  FW[file] ??= new WebAssembly.Module(fs.readFileSync(here('fw/' + file)));
  const o = { ev: [] }, inst = new WebAssembly.Instance(FW[file], { env: { acosf: Math.acos, js_log: (p, n) => o.ev.push(Buffer.from(inst.exports.memory.buffer, p, n).toString()) } });
  return Object.assign(o, inst.exports);
}
export const SEQ = ['idle', 'leg out', 'leg back', 'pods out', 'pods back', 'settle', 'deploy', 'after', 'done', 'aborted'], S_DEPLOY = 6;
const SET = { legOutMaxMs: 0, rightTries: 1, rightedMaxDeg: 2, rightAcceptDeg: 3, rollLevelDeg: 4, legOutStallMa: 5, legStallMs: 6, legOverDeg: 7, rightInvDeg: 8, legOverMs: 9, slopeMaxDeg: 10, rollTurnDeg: 11, rollHalf: 12, rollHoldMs: 13, rollRiseDeg: 14 };   // 10 to 14: from version 4.8 on

// a hinge with a self-locking worm and two hard stops (simCore's Hinge); the motor law works on the true load, not on the filtered one
class Hinge {
  constructor(body, axisL, o) { Object.assign(this, { body, axisL }, o); this.th = this.om = this.phi = this.phiDot = 0; this.tauG = this.tauS = this.tauF = 0; this.dir = 0;
    this.cG = 0.3 * Math.sqrt(this.kG * this.Ip); this.cS = 0.4 * Math.sqrt(this.kS * this.Ip); this.axisW = V(); this.bl = 1.5 * DEG; this.phi = -this.bl - 0.13 / this.kG; this.ma = 0; this.pk = 0; }   // folded = driven against its fold stop, as after power-on
  measure(qh, wh) {
    const qr = qmul(qconj(qh), this.body.rotation()), s = qr.x * this.axisL.x + qr.y * this.axisL.y + qr.z * this.axisL.z, a = 2 * Math.atan2(s, qr.w);
    let d = a - this.th; d = ((d + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; this.th += d;
    this.axisW = qrot(qh, this.axisL); this.om = dot(sub(this.body.angvel(), wh), this.axisW);
  }
  torque(dt, hull, Vb) {
    this.phiDot = 0; let ma = 0;
    if (this.dir) {
      const load = Math.max(0, this.dir * this.tauG) + this.fric, w0 = this.speed * Vb / 8, f = 1 - load / this.stall;
      if (f > 0) { this.phiDot = this.dir * w0 * f; this.phi += this.phiDot * dt; }
      ma = MOTOR.iFree + (MOTOR.iStallPerV * Vb - MOTOR.iFree) * Math.min(1, load / this.stall); this.pk = Math.max(this.pk, Math.min(load, this.stall));
    }
    this.ma = ma;
    const d = this.phi - this.th, dz = d > this.bl ? d - this.bl : d < -this.bl ? d + this.bl : 0; let tg = 0, ts = 0;
    const aG = 1 + (this.cG * dt + this.kG * dt * dt) / this.Ip, aS = 1 + (this.cS * dt + this.kS * dt * dt) / this.Ip;   // one step looked ahead, so the stiff springs stay calm
    if (dz) { tg = (this.kG * dz + (this.cG + this.kG * dt) * (this.phiDot - this.om)) / aG; if (tg * dz < 0) tg = 0; }
    if (this.th > this.max) ts = Math.min(0, (-this.kS * (this.th - this.max) - (this.cS + this.kS * dt) * this.om) / aS); else if (this.th < 0) ts = Math.max(0, (-this.kS * this.th - (this.cS + this.kS * dt) * this.om) / aS);
    this.tauG = tg; this.tauS = ts; const t = tg + ts;
    if (t) { this.body.addTorque(scl(this.axisW, t), true); hull.addTorque(scl(this.axisW, -t), true); }
  }
}
const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
// ---- ground shapes. Each gives the height h(x, z) of the soil in m
function groundOf(t, r) {
  if (!t || t.type === 'plane') return { h: () => 0, flat: true };
  if (t.type === 'bumps') {   // random waves round the wavelength L; rms like a sine wave of height A from hollow to crest
    const n = 48, w = []; for (let i = 0; i < n; i++) { const a = 2 * Math.PI * r(), k = 2 * Math.PI / (t.L * (0.7 + 0.8 * r())); w.push([k * Math.cos(a), k * Math.sin(a), 2 * Math.PI * r()]); }
    const s = t.A / 2 / Math.sqrt(n); return { h: (x, z) => { let y = 0; for (const [a, b, c] of w) y += Math.cos(a * x + b * z + c); return y * s; } }; }
  if (t.type === 'furrow') { const a = (t.dir ?? 360 * r()) * DEG, o = (t.off ?? (r() - 0.5)) * t.W, c = Math.cos(a), s = Math.sin(a);   // rows, wavelength W, depth A, along direction dir
    return { h: (x, z) => t.A / 2 * Math.cos(2 * Math.PI * ((-s * x + c * z) + o) / t.W) }; }
  throw new Error('ground ' + t.type);
}

export class GroundSim {
  constructor(o) {
    this.o = o = Object.assign({ slope: 0, phi: 0, start: 'laid', roll: null, seed: 1, soil: 'hard', V: 7.4, kT: 1, grease: 0, T: 0.05, line: 'behind', dt: 0.001, iters: 4, fw: 'kedge_fw_v47.wasm' }, o);
    const r = this.r = rng(o.seed), R = RAPIER, dt = this.dt = o.dt, soil = this.soil = Object.assign({}, SOILS[o.soil]); if (o.mu != null) soil.mu = o.mu; if (o.rigid) soil.soft = false;
    const s = o.slope * DEG, ph = (o.phi ?? 0) * DEG; this.uphill = V(Math.cos(ph), 0, Math.sin(ph)); this.up = V(Math.sin(s) * Math.cos(ph), Math.cos(s), Math.sin(s) * Math.sin(ph));
    const w = this.w = new R.World(scl(this.up, -G)); w.timestep = dt;
    const ip = w.integrationParameters; ip.numSolverIterations = o.iters; ip.contact_natural_frequency = o.freq ?? 240; ip.normalizedAllowedLinearError = 0.0002;
    // ---- ground
    const gt = this.ground = groundOf(o.ground, r), fix = this.fix = w.createRigidBody(R.RigidBodyDesc.fixed()), gm = d => d.setFriction(soil.mu).setRestitution(0.02).setRestitutionCombineRule(R.CoefficientCombineRule.Min).setCollisionGroups(GR(1, 0xffff));
    if (gt.flat) w.createCollider(gm(new R.ColliderDesc(new R.HalfSpace(V(0, 1, 0)))), fix);
    else { const S = this.size = o.start === 'thrown' ? 3 : 1.4, cell = Math.max(0.008, Math.min(0.02, (o.ground.L ?? o.ground.W ?? 0.1) / 6)) * (o.cell ?? 1), n = Math.round(S / cell), h = new Float32Array((n + 1) * (n + 1));
      for (let c = 0; c <= n; c++) for (let q = 0; q <= n; q++) h[c * (n + 1) + q] = gt.h((c / n - 0.5) * S, (q / n - 0.5) * S);
      w.createCollider(gm(R.ColliderDesc.heightfield(n, n, h, V(S, 1, S))), fix); }
    // ---- the dart lies (dropped 3 mm) or is thrown
    const roll = o.roll ?? 360 * r() - 180, q0 = this.place(o, roll, r);
    const p0 = this.p0; this.roll0 = roll;
    const M = GEO.mass, body = (m, cg, I, at, v) => w.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(at.x, at.y, at.z).setRotation(q0).setLinvel(v.x, v.y, v.z).setAngvel(this.w0).setCanSleep(false).setCcdEnabled(!!o.ccd).setAdditionalMassProperties(m * MM, cg, I, QI));
    const mat = d => d.setDensity(0).setFriction(soil.mu).setRestitution(0.02).setRestitutionCombineRule(R.CoefficientCombineRule.Min), hull = (pts, f, g, b) => w.createCollider(mat(R.ColliderDesc.convexHull(new Float32Array(pts.map(f).flatMap(p => [p.x, p.y, p.z])))).setCollisionGroups(GR(g, 1)), b);
    const hb = this.hull = body(M.hull.g, B([M.hull.cg[0], 0, M.hull.cg[2]]), BI(M.hull.I), p0, this.v0); for (const k in GEO.hull) if (!o.facets && ROUND[k]) { const [a, b] = ROUND[k];   // the two round rings (dia 42) stay round, so the dart can roll on them
      w.createCollider(mat(R.ColliderDesc.roundCylinder((b - a) / 2 * MM - 0.002, 0.019, 0.002)).setTranslation((X0 - (a + b) / 2) * MM, 0, 0).setRotation(qaxis(V(0, 0, 1), -Math.PI / 2)).setCollisionGroups(GR(2, 1)), hb); } else hull(GEO.hull[k], B, 2, hb);
    const pb = body(M.pods.g, Bd([M.pods.cg[0], 0, M.pods.cg[2]]), BI(M.pods.I), add(p0, qrot(q0, PIV)), this.v0); this.podCol = Object.keys(GEO.pods).map(k => hull(GEO.pods[k], Bd, 4, pb));
    const lI = o.legI ?? 3e-5, lb = body(M.leg.g, Bd(M.leg.cg), V(2e-6, lI, lI), add(p0, qrot(q0, HIN)), this.v0);   // the leg's own inertia is 9.4e-6 (CAD); 3e-5 keeps the explicit springs calm at 1 ms (checked with 9.4e-6 at 0.25 ms)
    if (!soil.soft) for (const k in GEO.leg) hull(GEO.leg[k], Bd, 8, lb);
    const ax = V(0, 0, -1), jt = (at, b) => { const j = w.createImpulseJoint(R.JointData.revolute(at, V(), ax), hb, b, true); j.setContactsEnabled(false); return j; }; jt(PIV, pb); jt(HIN, lb);
    // pods swing down: the tips (pointing aft, -x) go to the belly (-y): that is +z rotation; the leg swings up over the nose: -z rotation
    this.pods = new Hinge(pb, V(0, 0, 1), { max: GEO.deploy_deg * DEG, kG: o.kG ?? 10, kS: (o.kSr ?? 4) * (o.kG ?? 10), Ip: 7e-5, speed: MOTOR.pods * DEG, stall: stallT(o.V, o.kP ?? 1), fric: 0 });
    this.leg = new Hinge(lb, V(0, 0, -1), { max: GEO.leg_deg * DEG, kG: o.kG ?? 10, kS: 2 * (o.kG ?? 10), Ip: lI + 1.2e-5, speed: MOTOR.leg * DEG, stall: stallT(o.V, o.kT), fric: o.grease });
    if (soil.soft) this.softLeg();
    // ---- line
    const D = 3, dirs = { behind: V(-1, 0, 0), uphill: this.uphill, downhill: scl(this.uphill, -1), left: V(-this.uphill.z, 0, this.uphill.x), right: V(this.uphill.z, 0, -this.uphill.x) };
    this.reel = add(add(scl(dirs[o.line], D), V(p0.x, 0, p0.z)), V(0, 0.55, 0)); this.L0 = null; this.Tline = 0;
    // ---- program
    this.fw = firmware(o.fw); this.fw.fw_init(); for (const k in (o.set || {})) this.fw.fw_set(SET[k], o.set[k]);
    this.t = 0; this.n = 0; this.phase = 'land'; this.stillT = 0; this.vPrev = null; this.res = { ok: false }; this.trace = []; this.maxLegT = 0; this.seq = 0; this.flips = 0; this.legStuck = false; this.fwT0 = 1000;
  }
  low(q, p) { let d = Infinity; for (const b of PTS) { const v = add(p, qrot(q, b)); d = Math.min(d, v.y - this.ground.h(v.x, v.z)); } return d; }
  place(o, roll, r) {
    this.w0 = V(); let q;
    if (o.start === 'thrown') {   // as ../index.html: 6.8 m/s, path 25 to 55 deg below level, the nose along the path, some spin
      const gam = (o.gamma ?? 25 + 30 * r()) * DEG, yaw = (r() - 0.5) * 10 * DEG, u = this.up, x = qrot(qaxis(V(0, 1, 0), yaw), V(1, 0, 0)), f = norm(sub(x, scl(u, dot(x, u)))), d = sub(scl(f, Math.cos(gam)), scl(u, Math.sin(gam)));
      const e = norm(cross(d, u)), y = cross(e, d), m = [d, y, e], tr = m[0].x + m[1].y + m[2].z; q = matq(m); q = qmul(q, qaxis(V(1, 0, 0), roll * DEG)); this.w0 = V((r() - 0.5) * 4, (r() - 0.5) * 2, (r() - 0.5) * 4); this.v0 = scl(d, o.speed ?? 6.8);
      this.p0 = V(); let lift = -this.low(q, V()); this.p0 = add(V(0, lift + 0.03, 0), scl(d, -0.02)); if (d.y > -0.05) this.p0.y += 0.02; return q; }
    q = qmul(qaxis(V(0, 0, 1), (r() - 0.5) * 6 * DEG), qaxis(V(1, 0, 0), roll * DEG)); this.v0 = V(); this.p0 = V((o.shift?.[0] ?? 0) * MM, 0, (o.shift?.[1] ?? 0) * MM);
    if (o.obstacle) this.obstacle(o.obstacle, r, q);
    let up = -this.low(q, this.p0) + 0.003; if (this.stone) for (const b of PTS) { const v = add(this.p0, qrot(q, b)); up = Math.max(up, this.stoneTop(v.x, v.z) - v.y + 0.003); }
    this.p0.y += up; return q;
  }
  obstacle(k, r, q) {
    const R = RAPIER, w = this.w, mk = d => w.createCollider(d.setFriction(this.soil.mu).setRestitution(0.02).setCollisionGroups(GR(1, 0xffff)), this.fix);
    if (k.type === 'stone') {   // an egg shaped stone, a third of it in the ground, somewhere under or beside the dart
      const a = k.D / 2 * (0.85 + 0.3 * r()), b = k.D / 2 * (0.65 + 0.3 * r()), c = k.D / 2 * (0.85 + 0.3 * r()), x = k.x ?? (r() - 0.5) * 0.2, z = k.z ?? (r() - 0.5) * 0.12, y0 = b / 3; this.stone = { a, b, c, x, z, y0 };
      const p = []; for (let i = 0; i < 80; i++) { const t = Math.acos(1 - 2 * (i + 0.5) / 80), f = i * 2.39996; p.push(a * Math.sin(t) * Math.cos(f), b * Math.cos(t), c * Math.sin(t) * Math.sin(f)); }
      mk(R.ColliderDesc.convexHull(new Float32Array(p)).setTranslation(x, y0 + this.ground.h(x, z), z)); }
    if (k.type === 'wall') {   // a wall with its face at distance gap from the dart: side 'flank', 'nose', 'tail'
      const e = PTS.map(b => qrot(q, b)), H = k.H ?? 0.12, T = 0.5; let c;
      if (k.side === 'nose') c = V(Math.max(...e.map(v => v.x)) + k.gap + T, 0, 0); else if (k.side === 'tail') c = V(Math.min(...e.map(v => v.x)) - k.gap - T, 0, 0); else c = V(0, 0, Math.max(...e.map(v => v.z)) + k.gap + T);
      this.wall = { c, T, H, side: k.side }; mk(R.ColliderDesc.cuboid(k.side === 'flank' ? 3 : T, H, k.side === 'flank' ? T : 3).setTranslation(c.x, 0, c.z)); }
  }
  stoneTop(x, z) { const s = this.stone; if (!s) return -1; const e = 1 - ((x - s.x) / s.a) ** 2 - ((z - s.z) / s.c) ** 2; return e > 0 ? s.y0 + this.ground.h(s.x, s.z) + s.b * Math.sqrt(e) : -1; }
  inWall(p) { const w = this.wall; if (!w || p.y > w.H) return false; return w.side === 'flank' ? Math.abs(p.z - w.c.z) < w.T : Math.abs(p.x - w.c.x) < w.T; }
  // ---- soft ground under the leg: 12 points, each pushes the soil down when it presses harder than the soil can bear (strip footing formula)
  softLeg() {
    const S = this.soil, p = S.phi * DEG, Nq = Math.exp(Math.PI * Math.tan(p)) * Math.tan(Math.PI / 4 + p / 2) ** 2, Nc = S.phi ? (Nq - 1) / Math.tan(p) : 5.14, Ng = (Nq - 1) * Math.tan(1.4 * p), Kp = Math.tan(Math.PI / 4 + p / 2) ** 2;
    this.sf = { Nq, Nc, Ng, Kp, c: S.c * 1e3, g: S.g * 1e3 }; this.sp = []; const y = [6.5, 4.5, -4], X = [124.9, 119.2];
    for (const x of X) for (const [yy, zz] of [[6.4, 0], [3.4, 9.6], [3.4, -9.6], [-4.6, 17.6], [-4.6, -17.6]]) this.sp.push({ p: Bd([x, zz, yy]), pad: true, w: 0.009, l: x > 120 ? 0.0022 : 0.0022, zp: 0, s: null });
    for (const [x, l] of [[104, 0.018], [84, 0.022], [60, 0.025], [36, 0.025]]) this.sp.push({ p: Bd([x, 0, 5]), pad: false, w: 0.0075, l, zp: 0, s: null });
    this.legSink = 0;
  }
  softForces() {
    if (!this.sp) return; const f = this.sf, b = this.leg.body, mu = this.soil.mu, kn = 700, kt = 500, T0 = b.translation(), Q0 = b.rotation(); let deep = 0, c = null, vl, om;
    for (const s of this.sp) {
      const P = add(T0, qrot(Q0, s.p)), d = this.ground.h(P.x, P.z) - P.y; if (d <= 0) { s.zp = 0; s.s = null; continue; } if (!c) { c = b.worldCom(); vl = b.linvel(); om = b.angvel(); }
      const cap = (f.c * f.Nc * 1.2 + f.g * d * f.Nq + 0.4 * f.g * Math.min(s.w, s.l) * f.Ng) * s.w * s.l; let Fn = kn * (d - s.zp); if (Fn > cap) { s.zp = d - cap / kn; Fn = cap; } if (Fn < 0) Fn = 0;
      const v = add(vl, cross(om, sub(P, c))); if (Fn > 0) Fn = Math.max(0, Fn - 0.25 * v.y);
      if (!s.s) s.s = V(P.x, 0, P.z); let tx = P.x - s.s.x, tz = P.z - s.s.z; const td = Math.hypot(tx, tz), tc = mu * Fn + (0.5 * f.g * d * d * f.Kp + 2 * f.c * d * Math.sqrt(f.Kp)) * s.w * 1.5 * (s.pad ? 0.5 : 0.3);
      if (kt * td > tc) { const k = tc / kt / td, mv = td - tc / kt; s.s = V(P.x - tx * k, 0, P.z - tz * k); tx *= k; tz *= k; s.zp *= Math.exp(-mv / 0.01); }
      b.addForceAtPoint(V(-kt * tx - 0.2 * v.x, Fn, -kt * tz - 0.2 * v.z), P, true); if (Fn > 0.02 && s.pad) deep = Math.max(deep, d);
    }
    if (this.seq === 1) this.legSink = Math.max(this.legSink, deep);
  }
  wpt(b, p) { return add(b.translation(), qrot(b.rotation(), p)); }
  pt(p) { return this.wpt(this.hull, p); }
  tilt() { const u = qrot(this.hull.rotation(), V(0, 1, 0)); return Math.acos(Math.max(-1, Math.min(1, dot(u, this.up)))) / DEG; }       // what the sensor sees: against plumb
  tiltG() { return Math.acos(Math.max(-1, Math.min(1, qrot(this.hull.rotation(), V(0, 1, 0)).y))) / DEG; }                               // against the ground
  tiltL() {   // against the soil right under it (a plane through the heights under the hull, 140 x 40 mm): in a furrow the belly can lie flat on a slope
    if (this.ground.flat) return this.tiltG(); let n = 0, X = 0, Y = 0, Z = 0; const L = [];
    for (let i = 0; i < 8; i++) for (const k of [-20, -10, 0, 10, 20]) { const p = this.pt(B([10 + 20 * i, k, 0])), y = this.ground.h(p.x, p.z); L.push([p.x, y, p.z]); n++; X += p.x; Y += y; Z += p.z; }
    let a = 0, b = 0, c = 0, d = 0, e = 0; for (const [x, y, z] of L) { const u = x - X / n, v = y - Y / n, w = z - Z / n; a += u * u; b += u * w; c += w * w; d += u * v; e += w * v; }
    const D = a * c - b * b, N = norm(V(-(d * c - e * b) / D, 1, -(e * a - d * b) / D)); return Math.acos(Math.max(-1, Math.min(1, dot(qrot(this.hull.rotation(), V(0, 1, 0)), N)))) / DEG;
  }
  line() {
    const o = this.o, e = this.pt(TIE), d = sub(this.reel, e), L = len(d); let T = o.T;
    if (o.slack != null) { this.L0 ??= L + o.slack; const v = add(this.hull.linvel(), cross(this.hull.angvel(), sub(e, this.hull.worldCom()))), x = L - this.L0; T = x > 0 ? Math.max(0, 600 * x - 1.0 * dot(v, d) / L) : 0; }
    this.Tline = T; if (T) this.hull.addForceAtPoint(scl(d, T / L), e, true);
  }
  imu(dt5) {   // acceleration at the sensor over the last 5 ms, in its own axes (x nose, y left, z up)
    const p = this.pt(IMU), v = add(this.hull.linvel(), cross(this.hull.angvel(), sub(p, this.hull.worldCom()))), a = this.vPrev ? scl(sub(v, this.vPrev), 1 / dt5) : V(); this.vPrev = v;
    const f = qrot(qconj(this.hull.rotation()), add(a, scl(this.up, G))), n = () => 0.03 * (this.r() - 0.5), g = V(f.x + n(), -f.z + n(), f.y + n()); return this.o.noise ? this.shaky(g, dt5) : g;
  }
  // a real sensor in a shaking dart: o.noise = { rms: degrees (half of it new in every reading, half slow, 50 ms), spikes: how many a second (one reading, 10 to
  // 15 degrees wrong), lag: s }. The length of the reading shakes by 5 % too (the program ignores readings off by more than 15 %)
  shaky(g, d5) {
    const k = this.o.noise, z = this.nz ??= { r: rng(this.o.seed + 12345), a: [0, 0], q: [] }, r = z.r, w = Math.exp(-d5 / 0.05), s = k.rms * Math.SQRT1_2 * DEG, e = [0, 0];
    for (const i of [0, 1]) { z.a[i] = w * z.a[i] + Math.sqrt(1 - w * w) * s * gauss(r); e[i] = z.a[i] + s * gauss(r); }
    if (r() < (k.spikes ?? 0) * d5) { const b = 2 * Math.PI * r(), m = (10 + 5 * r()) * DEG; e[0] += m * Math.cos(b); e[1] += m * Math.sin(b); }
    const m = Math.hypot(...e); if (m > 0) { const l = len(g), u = norm(Math.abs(g.z) < 0.9 * l ? cross(g, V(0, 0, 1)) : cross(g, V(1, 0, 0))), v = norm(cross(g, u)); g = qrot(qaxis(add(scl(u, e[0] / m), scl(v, e[1] / m)), m), g); }
    z.q.push(scl(g, 1 + 0.05 * gauss(r))); return z.q.length > Math.round((k.lag ?? 0) / d5) ? z.q.shift() : z.q[0];
  }
  step() {
    const hb = this.hull, dt = this.dt; for (const b of [hb, this.pods.body, this.leg.body]) { b.resetForces(true); b.resetTorques(true); }
    const qh = hb.rotation(), wh = hb.angvel(); this.pods.measure(qh, wh); this.leg.measure(qh, wh);
    const every = Math.round(0.005 / dt); if (this.n % every === 0) this.brain(0.005);
    this.pods.torque(dt, hb, this.o.V); this.leg.torque(dt, hb, this.o.V);
    if (this.o.start === 'thrown' && this.phase === 'land') this.ploughDrag();
    this.line(); this.softForces(); if (this.phase === 'drill') this.drills(dt);
    const w = this.w; w.physicsPipeline.step(w.gravity, w.integrationParameters, w.islands, w.broadPhase, w.narrowPhase, w.bodies, w.colliders, w.impulseJoints, w.multibodyJoints, w.ccdSolver); this.t += dt; this.n++;   // = w.step() without the rebuild of its ray casting tree
  }
  ploughDrag() { const p = this.hull.translation(), v = this.hull.linvel(), s = len(v), w = this.hull.angvel(), sw = len(w); if (this.low(this.hull.rotation(), p) > 0.004) return; if (s > 0.05) this.hull.addForce(scl(v, -0.35 * s), true); if (sw > 0.5) this.hull.addTorque(scl(w, -6e-6 * sw), true); }
  brain(d5) {
    const a = this.imu(d5), F = this.fw, now = this.fwT0 + Math.round(this.t * 1000), g = Math.hypot(a.x, a.y, a.z) / G, R = this.res;
    if (this.phase === 'drill') return this.drillWatch(d5);
    F.fw_imu(now, a.x, a.y, a.z); F.fw_tick(now, this.pods.ma + this.leg.ma, this.o.V);
    if (this.phase === 'land') {   // the program calls it landed after 1 s of quiet (|a| 0.85 to 1.15 g); the rover then sends /auto
      this.stillT = g > 0.85 && g < 1.15 ? this.stillT + d5 : 0;
      if ((this.stillT > 1 && this.t > 0.3) || this.t > 8) { this.phase = 'auto'; R.t0 = this.t; R.rest = this.tiltG(); R.start = this.hull.translation(); if (this.o.wait) this.o.wait(this); F.fw_auto(now); }
    } else if (this.phase === 'auto') {
      const s = F.fw_seq(), tl = this.tilt(); if (s === 3 && this.seq !== 3) (R.rolls ??= []).push([tl, tl]); if (s === 3) { const q = R.rolls.at(-1); q[1] = Math.max(q[1], tl); }   // each pod roll: tilt when it began, largest tilt in it
      if (s !== this.seq) { this.onSeq(this.seq, s); this.seq = s; }
      if (s === 1 && this.leg.dir > 0) this.maxLegT = Math.max(this.maxLegT, Math.min(this.leg.tauG + this.leg.fric, this.leg.stall));
      const p = this.hull.translation(), gone = Math.hypot(p.x - R.start.x, p.z - R.start.z); this.gone = gone;
      if (F.fw_fault()) return this.end('fault');
      if (s === S_DEPLOY) { this.accept(); return; }
      if (gone > (this.size ? this.size / 2 - 0.12 : 3) || p.y < -0.5) return this.end('slid away');
    }
    this.pods.dir = F.fw_dir(0); this.leg.dir = F.fw_dir(1); if (this.t > 260) this.end('time');
  }
  onSeq(a, b) { if (b === 1) { this.flips++; this.over = false; } if (a === 1 && this.tilt() > 90) this.legStuck = true; }
  end(why) { const R = this.res; R.why = why; R.fault = this.fw.fw_fault(); R.tilt = this.tilt(); R.tiltG = this.tiltG(); this.finish(); }
  finish() { const R = this.res, p = this.hull.translation(); Object.assign(R, { t: this.t - (R.t0 ?? 0), moves: this.fw.fw_moves(), inv: this.fw.fw_inv(), flips: this.flips, legT: this.maxLegT, legStuck: this.legStuck, sink: this.legSink ?? 0, roll0: this.roll0, gone: R.start ? Math.hypot(p.x - R.start.x, p.z - R.start.z) : 0 }); this.done = true; }
  tips() { return [-1, 1].map(s => this.wpt(this.pods.body, V(-TIPX, 0, s * TIPZ))); }
  // ---- the program says "upright": how far is each drill's tip from the ground, how far must the arms still swing?
  accept() {
    const R = this.res, q = this.hull.rotation(), th0 = this.pods.th / DEG; R.why = 'upright'; R.accT = this.t - R.t0; R.tilt = this.tilt(); R.tiltG = this.tiltG(); R.lean = Math.asin(Math.max(-1, Math.min(1, qrot(q, V(0, 0, 1)).y))) / DEG; R.tail = -Math.asin(Math.max(-1, Math.min(1, qrot(q, V(1, 0, 0)).y))) / DEG; R.podDeg = th0; R.tiltL = this.tiltL();
    const f = qrot(q, V(1, 0, 0)); R.head = Math.atan2(cross(V(this.uphill.x, 0, this.uphill.z), V(f.x, 0, f.z)).y, f.x * this.uphill.x + f.z * this.uphill.z) / DEG;
    const at = (s, th) => { const a = th * DEG, l = add(PIV, V(-TIPX * Math.cos(a), -TIPX * Math.sin(a), s * TIPZ)), P = this.pt(l); return P.y - Math.max(this.ground.h(P.x, P.z), this.stoneTop(P.x, P.z)); };
    R.reach = [-1, 1].map(s => { for (let th = Math.min(th0, 49.5); th <= 49.75; th += 0.25) if (at(s, th) <= 0.0005) return th; return null; });
    R.end = [-1, 1].map(s => at(s, 49.75) / MM); const f0 = R.reach.map(v => v ?? 99), first = Math.min(...f0); R.gap = first > 90 ? null : Math.max(0, at(f0[0] <= f0[1] ? 1 : -1, first) / MM);
    this.fwEv = this.fw.ev.length; this.phase = 'drill'; this.g0 = this.gBody(); this.tD = this.t; this.seq = 6; this.pods.dir = 1; this.leg.dir = 0; this.dr = [-1, 1].map(s => ({ s, on: false, A: null, stone: false })); this.quiet = 0;
  }
  // ---- "if the drills bite": each screw that has reached soil pulls itself in along its own axis (at most Fs) and holds sideways (plastic); shows whether both get in, and how deep
  drills(dt) {
    const pb = this.pods.body, axis = qrot(pb.rotation(), V(-1, 0, 0)), k = 1500, Fs = 5, Tp = this.tips(), c = pb.worldCom(), vl = pb.linvel(), om = pb.angvel(), up = V(0, 1, 0);
    if (!this.soft) { this.soft = true; for (const cl of this.podCol) cl.setCollisionGroups(GR(4, 0)); }
    this.dr.forEach((d, i) => { const P = Tp[i], z = this.ground.h(P.x, P.z) - P.y;
      if (!d.stone && (this.stoneTop(P.x, P.z) > P.y || this.inWall(P))) { d.stone = true; }
      if (d.stone) { const y = Math.max(this.stoneTop(P.x, P.z), -1) - P.y; if (y > 0) pb.addForceAtPoint(V(0, Math.min(6, 1500 * y), 0), P, true); return; }
      if (!d.on) { if (z > 0) { d.on = true; d.A = P; } else return; }
      d.A = add(d.A, scl(axis, 0.03 * dt)); let e = sub(P, d.A), al = dot(e, axis), lat = sub(e, scl(axis, al)); const cap = Math.max(1.5, 20 * Math.min(1, Math.max(0, z) / 0.05)), ll = len(lat), m = cap / k;
      if (Math.abs(al) * k > Fs) { const over = al - Math.sign(al) * Fs / k; d.A = add(d.A, scl(axis, over)); al -= over; } if (ll > m) { const over = scl(lat, (ll - m) / ll); d.A = add(d.A, over); lat = sub(lat, over); }
      if (z < -0.004) { d.on = false; return; } const v = add(vl, cross(om, sub(P, c))); pb.addForceAtPoint(add(add(scl(axis, -k * al), scl(lat, -k)), scl(v, -1)), P, true); });
  }
  drillWatch(d5) {
    const v = len(this.hull.linvel()), w = len(this.hull.angvel()), t = this.t - this.tD, D = this.tips().map(P => (this.ground.h(P.x, P.z) - P.y) / MM); this.quiet = v < 0.004 && w < 0.05 && this.pods.th > 0.98 * this.pods.max ? this.quiet + d5 : 0;
    if (this.pods.th >= this.pods.max && this.pods.tauG > 0.15) this.pods.dir = 0;
    if ((t > 1 && this.quiet > 0.5) || t > 14) { const R = this.res; R.depth = this.dr.map((d, i) => d.stone ? -1 : D[i]); R.stone = this.dr.some(d => d.stone); R.endTiltG = this.tiltG(); R.endTilt = this.tilt(); R.drillT = t; R.up = R.tiltG < 60 && R.endTiltG < 35; R.ok = R.up && Math.min(...R.depth) >= 25; R.turn = Math.acos(Math.min(1, dot(this.g0, this.gBody()))) / DEG; R.podEnd = this.pods.th / DEG; this.finish(); }
  }
  gBody() { const q = this.hull.rotation(); return qrot({ x: -q.x, y: -q.y, z: -q.z, w: q.w }, this.up); }   // where up is, seen from the dart
  frame() { const h = this.hull, p = h.translation(), q = h.rotation(); return { t: +this.t.toFixed(3), p: [p.x, p.y, p.z], q: [q.x, q.y, q.z, q.w], pods: this.pods.th / DEG, leg: this.leg.th / DEG, seq: this.phase === 'land' ? 0 : this.seq, legT: this.leg.tauG, tilt: this.tilt() }; }
  free() { this.w.free(); }
}
function matq([a, b, c]) {   // columns a (x), b (y), c (z)
  const m00 = a.x, m10 = a.y, m20 = a.z, m01 = b.x, m11 = b.y, m21 = b.z, m02 = c.x, m12 = c.y, m22 = c.z, t = m00 + m11 + m22; let s, q;
  if (t > 0) { s = Math.sqrt(t + 1) * 2; q = { w: s / 4, x: (m21 - m12) / s, y: (m02 - m20) / s, z: (m10 - m01) / s }; }
  else if (m00 > m11 && m00 > m22) { s = Math.sqrt(1 + m00 - m11 - m22) * 2; q = { w: (m21 - m12) / s, x: s / 4, y: (m01 + m10) / s, z: (m02 + m20) / s }; }
  else if (m11 > m22) { s = Math.sqrt(1 + m11 - m00 - m22) * 2; q = { w: (m02 - m20) / s, x: (m01 + m10) / s, y: s / 4, z: (m12 + m21) / s }; }
  else { s = Math.sqrt(1 + m22 - m00 - m11) * 2; q = { w: (m10 - m01) / s, x: (m02 + m20) / s, y: (m12 + m21) / s, z: s / 4 }; } return q;
}
export function run(o, every = 0) {
  const s = new GroundSim(o), k = every ? Math.round(every / s.dt) : 0; let bad = false;
  while (!s.done) { s.step(); if (k && s.n % k === 0) s.trace.push(s.frame()); if (s.n % 200 === 0) { const p = s.hull.translation(); if (!isFinite(p.x + p.y + p.z) || len(s.hull.linvel()) > 60) { bad = true; break; } } }
  const r = { seed: o.seed, ...s.res }; if (bad) { r.ok = false; r.why = 'blow up'; } delete r.start; if (every) { r.trace = s.trace; r.ev = s.fw.ev; r.stoneAt = s.stone; r.wallAt = s.wall; if (!s.ground.flat) { r.grid = []; for (let i = 0; i <= 120; i++) for (let j = 0; j <= 120; j++) r.grid.push(+(1000 * s.ground.h((i / 60 - 1) * 0.6, (j / 60 - 1) * 0.6)).toFixed(1)); } } s.free(); return r;
}
export { GEO, stallT };
