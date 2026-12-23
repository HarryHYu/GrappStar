// The project's own throw model, carried over line by line from base/physics (launcher.py, flight.py, payout.py)
// with the launcher's present numbers (base/physics/d51.py). Checked against the Python version: site/src/check_physics.py.
// Everything here is a calculation. No spring has been weighed and nothing has been fired yet.

const G = 9.81, RHO = 1.20, PI = Math.PI;

export const MODEL = {
  dart: { mass: 0.2547, cda: 0.0026 },
  line: { d: 0.001, lam: 0.0006, cdn: 1.2, cfa: 0.010 },
  spring: { k: 114, f0: 4.0, mass: 0.05300129601155581, preload: 0.0238 },
  stroke: 0.2409, sled: 0.1521, mu: 0.30,
  pushW: 0.085, springW: 0.074, third: 0.065, single: 0.047, shoe: [0.252, 0.209],
  pivotH: 0.315, releaseU: 0.149, dartW: 0.085, guideU: -0.2, guideW: 0.085,
  drum: { i: 1.763683959572249e-05, m: 0.0408, core: 0.020, width: 0.010, pitch2: 1.15e-6, rim: 0.0315, stored: 9 },
  gain: 1.1226851851851851, hub: 0.0007506489375000001, muPad: 0.60, rFull: 0.027,
};

const lineRadius = left => {
  const d = MODEL.drum;
  return Math.sqrt(d.core ** 2 + Math.max(left, 0) * d.pitch2 / (PI * d.width));
};
const drumInertia = left => {
  const d = MODEL.drum, r = lineRadius(left);
  return d.i + 0.5 * MODEL.line.lam * left * (d.core ** 2 + r ** 2);
};
export const fingerDrag = pad => MODEL.muPad * pad * MODEL.drum.rim / MODEL.rFull;

// what the line does to the dart while the springs push: a steady drag and the drum that has to spin up
function strokeLoad(pad) {
  const full = MODEL.drum.stored;
  return {
    force: (fingerDrag(pad) + 2 * MODEL.hub / MODEL.rFull) * MODEL.gain,
    mass: drumInertia(full) / lineRadius(full) ** 2 * MODEL.gain,
  };
}

// one shot from full draw: every spring is cut into 16 masses with stiff bits between, the sled and the dart ride on the rail
export function launch({ springs = 3, pitch = 34, pad = 0.5, n = 16, dt = 1e-5 } = {}) {
  const M = MODEL, sp = M.spring, S = M.stroke, th = pitch * PI / 180;
  const e0 = sp.preload, eFull = e0 + S, load = strokeLoad(pad);
  const force = x => (x > 0 ? sp.f0 + sp.k * x : 0), energy = x => sp.f0 * x + 0.5 * sp.k * x * x;
  const resist = m => m * G * (Math.sin(th) + M.mu * Math.cos(th));
  const springW = M.springW - (springs === 1 ? M.single : springs % 2 ? M.third / springs : 0), dw = Math.abs(M.pushW - springW);
  const tilt = (F, x) => {                                  // the springs pull under the dart: the sled presses harder on its rail
    const L = Math.max(0.03, M.shoe[0] + (M.shoe[1] - M.shoe[0]) * Math.min(Math.max(x / S, 0), 1));
    return M.mu * 2 * F * dw / L;
  };
  const mNode = sp.mass / n, kEl = sp.k * n, extFull = eFull / n, kSolid = 200 * kEl, cEl = 0.04 * Math.sqrt(kEl * mNode);
  const u = new Float64Array(n + 1), w = new Float64Array(n + 1), fs = new Float64Array(n + 1);
  const kCord = 3e5, fFull = force(eFull), md = M.dart.mass, mc = M.sled;
  let x = 0, v = 0, t = 0, aPeak = 0;
  const trace = [];
  while (x < S && t < 1) {
    for (let i = 1; i <= n; i++) {
      const ext = extFull - (u[i] - u[i - 1]);
      fs[i] = (ext > 0 ? sp.f0 + kEl * ext : kSolid * ext) + cEl * (w[i - 1] - w[i]);
    }
    const cord = Math.max(0, fFull + kCord * (u[n] - x));
    for (let i = 1; i <= n; i++) {
      let f = fs[i] - (i < n ? fs[i + 1] : 0);
      if (i === n) f -= cord;
      w[i] += f / (i === n ? mNode / 2 : mNode) * dt;
      u[i] += w[i] * dt;
    }
    const F = springs * cord;
    const a = (F - resist(mc) - resist(md) - load.force - tilt(F, x)) / (mc + md + load.mass);
    if (a > aPeak) aPeak = a;
    v += a * dt; x += v * dt;
    if (v < 0 && t > 1e-3) return { stalled: true, v: 0 };
    if (Math.round(t / dt) % 200 === 0) trace.push([t, x, v]);
    t += dt;
  }
  return { v, tStroke: t, energy: springs * (energy(eFull) - energy(e0)), aPeakG: aPeak / G, springLoad: springs * fFull, trace };
}

// the flight: the dart is a point with air drag, the line a chain of small weights that the free drum lets out
export function fly({ v, pitch = 34, pad = 0.5, record = true } = {}) {
  const M = MODEL, L = M.line, th = pitch * PI / 180, c = Math.cos(th), s = Math.sin(th);
  const seg = 0.60, ea = 3000, brake = fingerDrag(pad), mb = L.lam * seg;
  const ex = M.guideU * c - M.guideW * s, ez = M.pivotH + M.guideU * s + M.guideW * c;
  const mx = M.releaseU * c - M.dartW * s, mz = M.pivotH + M.releaseU * s + M.dartW * c;
  let X = [mx], Z = [mz], VX = [v * c], VZ = [v * s];                       // the last one is the dart
  const d0 = Math.hypot(mx - ex, mz - ez), ux0 = (mx - ex) / d0, uz0 = (mz - ez) / d0;
  let payRate = Math.max(0, VX[0] * ux0 + VZ[0] * uz0), l0 = d0, paid = d0, omega = payRate / lineRadius(M.drum.stored - d0);
  const brakeTorque = brake * lineRadius(M.drum.stored), hub = 2 * M.hub;
  const dt = Math.min(2e-4, 0.35 * Math.sqrt(mb / (ea / seg)));
  let t = 0, apex = mz, landed = false, next = 0;
  const path = [];
  const snap = () => path.push({ t, x: X[X.length - 1], z: Z[Z.length - 1], line: [[ex, ez], ...X.map((q, i) => [q, Z[i]])] });
  while (t < 6) {
    if (record && t >= next) { snap(); next += 0.02; }
    const n = X.length, FX = new Array(n).fill(0), FZ = new Array(n).fill(0);
    let T0 = 0, px = ex, pz = ez, pvx = 0, pvz = 0, ux = 0, uz = 0, u0x = 0, u0z = 0;
    for (let i = 0; i < n; i++) {
      const dx = X[i] - px, dz = Z[i] - pz, len = Math.max(Math.hypot(dx, dz), 1e-6);
      ux = dx / len; uz = dz / len;
      if (i === 0) { u0x = ux; u0z = uz; pvx = payRate * ux; pvz = payRate * uz; }
      const rest = i === 0 ? Math.max(l0, 1e-4) : seg, k = ea / rest;
      let T = k * (len - rest);
      if (T > 0) T += Math.sqrt(k * mb) * ((VX[i] - pvx) * ux + (VZ[i] - pvz) * uz); else T = 0;
      if (T < 0) T = 0;
      if (i === 0) T0 = T;
      FX[i] -= T * ux; FZ[i] -= T * uz;
      if (i > 0) { FX[i - 1] += T * ux; FZ[i - 1] += T * uz; }
      const vmx = 0.5 * (VX[i] + pvx), vmz = 0.5 * (VZ[i] + pvz), vt = vmx * ux + vmz * uz;
      const vnx = vmx - vt * ux, vnz = vmz - vt * uz, vn = Math.hypot(vnx, vnz), q = -0.5 * RHO * L.d * len;
      const fx = q * (L.cdn * vn * vnx + PI * L.cfa * Math.abs(vt) * vt * ux), fz = q * (L.cdn * vn * vnz + PI * L.cfa * Math.abs(vt) * vt * uz);
      FX[i] += 0.5 * fx; FZ[i] += 0.5 * fz;
      if (i > 0) { FX[i - 1] += 0.5 * fx; FZ[i - 1] += 0.5 * fz; }
      px = X[i]; pz = Z[i]; pvx = VX[i]; pvz = VZ[i];
    }
    const j = n - 1, sp = Math.hypot(VX[j], VZ[j]);
    for (let i = 0; i < n; i++) FZ[i] -= (i === j ? M.dart.mass + 0.5 * mb : mb) * G;
    FX[j] -= 0.5 * RHO * M.dart.cda * sp * VX[j]; FZ[j] -= 0.5 * RHO * M.dart.cda * sp * VZ[j];
    for (let i = 0; i < n; i++) {
      const m = i === j ? M.dart.mass + 0.5 * mb : mb;
      VX[i] += FX[i] / m * dt; VZ[i] += FZ[i] / m * dt;
      X[i] += VX[i] * dt; Z[i] += VZ[i] * dt;
      if (i < j && Z[i] < 0) { Z[i] = 0; VX[i] = 0; VZ[i] = 0; }
    }
    // the drum
    let dl = 0;
    if (paid < M.drum.stored) {
      const left = M.drum.stored - paid, r = lineRadius(left), drive = T0 / M.gain * r, res = brakeTorque + hub;
      if (omega > 0 || drive > res) { omega = Math.max(0, omega + (drive - res) / drumInertia(left) * dt); dl = omega * r * dt; }
    } else omega = 0;
    paid += dl; l0 += dl; payRate = dl / dt;
    if (l0 > 2 * seg) {                                                       // a new bit of line leaves the drum
      const f = (l0 - seg) / l0, vx = payRate * u0x, vz = payRate * u0z;
      const nx = ex + (X[0] - ex) * f, nz = ez + (Z[0] - ez) * f, nvx = vx + f * (VX[0] - vx), nvz = vz + f * (VZ[0] - vz);
      X.unshift(nx); Z.unshift(nz); VX.unshift(nvx); VZ.unshift(nvz); l0 -= seg;
    }
    const k = X.length - 1;
    if (Z[k] > apex) apex = Z[k];
    t += dt;
    if (Z[k] <= 0) { landed = true; break; }
  }
  if (record) snap();
  const k = X.length - 1;
  return { landed, range: X[k], time: t, apex, vEnd: Math.hypot(VX[k], VZ[k]), path };
}

export function shoot(o = {}) {
  const a = launch(o), f = fly({ ...o, v: a.v });
  return { ...a, ...f };
}

// pull on the line that moves a rover up a slope: weight along the slope, plus rolling drag, less what the wheels still do.
// wheelsAlone = the steepest slope in degrees that the wheels manage without help, or null for wheels that do nothing.
export function pullNeeded({ mass, slope, wheelsAlone = null, drag = 0.2, g = G }) {
  const a = slope * PI / 180;
  const net = wheelsAlone === null ? drag : -Math.tan(wheelsAlone * PI / 180);
  return Math.max(0, mass * g * (Math.sin(a) + net * Math.cos(a)));
}
export function heaviest({ pull, slope, wheelsAlone = null, drag = 0.2, g = G }) {
  const one = pullNeeded({ mass: 1, slope, wheelsAlone, drag, g });
  return one > 1e-9 ? pull / one : Infinity;
}

// The rope leaves the launcher 55 cm above the ground, so it also pulls the rover over its front wheels. This is the pull
// that lifts the rear wheels, straight ahead, nose uphill, dart 4 m away. Level plate 15 cm high, launcher in the middle
// (docs/rover/ROVER_FIT.md). 0 = it falls over backward by itself. Lengths in metres from the front wheels' ground point. mass = rover and launcher together.
export function tipsAt({ mass, slope = 0, base = 0.3, g = G }) {
  const mid = -base / 2, M = 6.0, sl = Math.tan(slope * PI / 180), gl = Math.hypot(sl, 1), rope = [mid + 0.29838, 0.55328], far = Math.hypot(4, 0.02 - rope[1]);
  const pull = [4 / far, (0.02 - rope[1]) / far], turn = (x, z, fx, fz) => x * fz - z * fx;
  const weigh = edge => turn(mid - edge, 0.10, -sl / gl, -1 / gl) * Math.max(0, mass - M) + turn(mid + 0.01376 - edge, 0.28364, -sl / gl, -1 / gl) * M;
  const own = weigh(0);
  if (weigh(-base) >= 0) return 0;                          // so steep that it falls over backward by itself
  return Math.max(0, -own * g / turn(rope[0], rope[1], pull[0], pull[1]));
}

// holding force of the present dart in N: best guess and likely range, from the project's soil sums of 23 December 2026
// (a wedge of soil in front of two leaning drills, 200 random soils for each kind). None of them is measured.
export const SOILS = {
  loam: { name: 'Settled, moist garden soil', short: 'settled garden soil', lo: 20, hold: 38, hi: 60 },
  bed:  { name: 'Freshly dug garden bed', short: 'a freshly dug bed', lo: 10, hold: 17, hi: 28 },
  damp: { name: 'Damp sand', short: 'damp sand', lo: 8, hold: 14, hi: 25 },
  sand: { name: 'Dry sand', short: 'dry sand', lo: 3, hold: 6, hi: 14 },
  hard: { name: 'Hard dry ground, gravel', short: 'hard dry ground', lo: 0, hold: 0, hi: 0 },
};
// how hard the launcher's program pulls: 40 N, and less near the launcher, because the steep rope would push the sled off its
// stop. Fewer springs hold the sled less. The same formula as towCapN() in firmware/base (three springs 41 N with the dart
// 2 m away, two 27 N, one 14 N). It works the pull out from the motor's current; a short, stiff rope can overshoot by 10 to 18 N.
export const PULL_STOP = 40;
export function programPull({ springs, dist, rail = 34 }) {
  const held = 12.06 * springs / 2, push = 1.091 - Math.cos(rail * PI / 180 + Math.atan(0.566 / Math.max(dist, 0.01)));
  return Math.min(PULL_STOP, held / push);
}

// Do the drills get into the ground at all? Two teams worked it out separately and do not agree. Nothing here is measured.
// PUSH: what one drill has along its own length, in N, for a pull on the rope of 0, 1 and 3 N (second sum; the first says 0.2 and 1.6).
// need: the push one drill needs, in N. share: how many of 100 such soils let it in, middle values, at a rope pull of `at` N.
// one = docs/next_version/soil_hardness/HARDNESS.md, table 2 and books.txt (both drills all the way in; 0, 200 and 300 g on the rope)
// two = docs/review/attack_dart/SOIL_SECOND_OPINION.md and its evidence (one drill past the first 20 mm). At 1 N: middle of its two runs.
// Hard, dry ground was in neither sum. It counts as a no, because in firm lawn, which is softer, both already say "mostly not" with a slack rope.
export const PUSH = { at: [0, 1, 3], lo: [.17, .3, 1.3], hi: [.25, .7, 1.8] };
const AT1 = [0, 1.96, 2.94], AT2 = [0, 1, 3];
export const BITE = {
  loam: { one: { need: [5, 30], at: AT1, lo: [0, 0, 0], hi: [0, 0, 0] }, two: { need: [.1, 6], at: AT2, share: [10, 22, 50] } },
  bed:  { one: { need: [1.9, 11], at: AT1, lo: [0, 0, 0], hi: [0, 7, 35] }, two: { need: [0, 2.5], at: AT2, share: [30, 53, 85] } },
  damp: { one: { need: [0, 2.2], at: AT1, lo: [8, 28, 42], hi: [80, 88, 93] }, two: { need: [0, .7], at: AT2, share: [50, 81, 95] } },
  sand: { one: { need: [.5, 2.2], at: AT1, lo: [2, 23, 38], hi: [27, 68, 80] }, two: { need: [0, .1], at: AT2, share: [100, 100, 100] } },
};
const along = (x, xs, ys) => { let i = 1; while (i < xs.length - 1 && x > xs[i]) i++; const t = Math.max(0, Math.min(1, (x - xs[i - 1]) / (xs[i] - xs[i - 1]))); return ys[i - 1] + (ys[i] - ys[i - 1]) * t; };
export const YES = 50, NO = 20;                              // both sums at least YES: it probably gets in. Both at most NO: it probably stays out. Our choice.
export function bite({ soil, pull }) {
  const push = [along(pull, PUSH.at, PUSH.lo), along(pull, PUSH.at, PUSH.hi)], b = BITE[soil];
  if (!b) return { push, end: 'out' };
  const one = (along(pull, b.one.at, b.one.lo) + along(pull, b.one.at, b.one.hi)) / 2, two = along(pull, b.two.at, b.two.share);
  return { push, one: { need: b.one.need, share: one }, two: { need: b.two.need, share: two }, end: Math.min(one, two) >= YES ? 'in' : Math.max(one, two) <= NO ? 'out' : 'open' };
}

// ---------- "Would any of this help my robot?"  The numbers in HELP are written by  python3 site/src/check_physics.py --write
// out of the reports and their programs. Do not type into the line: the check stops when it differs from the reports.
// HELP-BEGIN
export const HELP = {rover:{m:[2,3,5,10],base:[0.2,0.24,0.3,0.4],wheel:[0.1,0.11,0.12,0.15]},turning:[0.0,0.3,0.8],locked:{m:[2,5,10,30],r:[[0.9,1.6,3.0],[0.8,1.3,2.3],[0.8,1.2,2.1],[0.8,1.0,1.8]]},firmRoll:[0.05,0.1,0.2],firmLocked:[0.3,0.5,0.8],uphill:{deg:15,f:[0.5,0.65,0.9]},scoop:[30,55,90],thrown:[0,31.5,51.5455],thrownTwo:[25.0,38.0],light:{mass:0.837,line:12.0,winch:40.0,deck:36.0,way:[0.32,0.76],wayNeeded:0.5},set:{mass:0.45,winch:21.0},wiper:{mass:1.7,winch:50.0},screw:{loam:{m:[2.0,3.0,5.0],low:[7.0,28.0,36.0],best:[52.0,84.0,107.0],high:[104.0,109.0,116.0],two:[0.78,0.86,0.94],harsh:[0.68,0.75,0.84]},bed:{m:[2.0,3.0,5.0],low:[15.0,15.0,17.0],best:[36.0,38.0,43.0],high:[40.0,40.0,43.0],two:[0.93,0.94,0.92],harsh:[0.81,0.71,0.43]},damp:{m:[2.0,3.0,5.0],low:[19.0,19.0,20.0],best:[54.0,54.0,54.0],high:[54.0,54.0,54.0],two:[1.0,0.99,0.96],harsh:[0.94,0.82,0.51]}},lawnTurn:0.16,lift:30.0,today:{mass:6.6,line:55.0},second:[5,10,17]};
// HELP-END

const interp = (x, xs, ys) => { if (x <= xs[0]) return ys[0]; for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[ys.length - 1]; };
const tri = ([a, b, c], p) => { if (c === a) return a; const f = (b - a) / (c - a); return p < f ? a + Math.sqrt(p * (c - a) * (b - a)) : c - Math.sqrt((1 - p) * (c - a) * (c - b)); };
const STEPS = 32, PS = Array.from({ length: STEPS }, (_, i) => (i + .5) / STEPS);
const LOOSE = ['sand', 'damp', 'bed'];
/* drag as a share of the weight: low, best, high. Loose ground, sunk to the axles: SYSTEM_SUM (dry sand; nobody has the others). Firm ground: the row for wet grass in which_ground. */
export function dragOf({ ground, locked, total }) {
  if (!LOOSE.includes(ground)) return locked ? HELP.firmLocked : HELP.firmRoll;
  return locked ? [0, 1, 2].map(i => interp(Math.log(Math.max(total, 2)), HELP.locked.m.map(Math.log), HELP.locked.r.map(r => r[i]))) : HELP.turning;
}
/* pull to move everything, N. slope in degrees, minus = the way back is downhill */
const needOf = (total, r, slope, ground, locked) => { const a = slope * PI / 180, loose = LOOSE.includes(ground); return Math.max(0, total * G * (loose ? r + (locked ? .9 : 1) * Math.sin(a) : r * Math.cos(a) + Math.sin(a))); };
/* how much one guess alone can turn the answer: share of its range on the other side */
const turns = (need, hold, drag, total, slope, ground, locked, lose) => {
  const best = need[1] <= hold[1], other = n => n / STEPS;
  return { need: other(PS.filter(p => (needOf(total, tri(drag, p), slope, ground, locked) <= hold[1]) !== best).length), hold: other(PS.filter(p => (need[1] <= tri(hold, p)) !== best).length) };
};
/* a line, an anchor and a winch. The same sum as docs/next_version/system_sum/compare.py: yes = holds 1.5 times the need, chance 80 % or more, the rear wheels stay down, the winch can do it */
export function rescue({ mass, extra, slope, locked, ground, hold, back = false, line = 0, winch, tipping = true }) {
  const total = mass + extra, up = back ? -slope : slope, drag = dragOf({ ground, locked, total }), need = drag.map(r => needOf(total, r, up, ground, locked));
  const lose = back ? [1, 1, 1] : [0, 1, 2].map(i => 1 + (HELP.uphill.f[i] - 1) * slope / HELP.uphill.deg), held = hold.map((h, i) => h * lose[i]);
  let n = 0; for (const p of PS) { const w = needOf(total, tri(drag, p), up, ground, locked); for (const q of PS) for (const s of slope && !back ? PS : [.5]) if (tri(hold, q) * tri(lose, s) >= w) n++; }
  const chance = n / STEPS / STEPS / (slope && !back ? STEPS : 1);
  const high = Math.max(0, line - interp(mass, HELP.rover.m, HELP.rover.wheel) * 50), tips = tipping && high ? total * G * Math.cos(slope * PI / 180) * interp(mass, HELP.rover.m, HELP.rover.base) / 2 / (high / 100) : Infinity;
  const why = [held[1] < 1.5 * need[1] || chance < .8 ? 'hold' : '', tips < 1.5 * need[1] ? 'tips' : '', winch < need[1] ? 'winch' : ''].filter(Boolean);
  const no = (held[1] < need[1] && chance < .2) || tips < need[1] || winch < need[1];
  return { total, need, hold: held, chance, tips, winch, why, verdict: why.length ? no ? 'no' : 'open' : 'yes', turns: turns(need, held, drag, total, up, ground, locked) };
}
const throwScoop = o => rescue({ ...o, ground: 'sand', extra: HELP.light.mass, hold: HELP.thrown, line: HELP.light.line, winch: HELP.light.winch });
/* today's launcher on ground where its drills could hold: never more than "open", because of the first 2 cm */
const today = o => {
  const s = SOILS[o.ground]; if (!s || !s.hold || o.ground === 'sand') return null;
  const r = rescue({ ...o, extra: HELP.today.mass, hold: [s.lo, s.hold, s.hi], line: HELP.today.line, winch: PULL_STOP });
  return { ...r, verdict: r.verdict === 'no' || r.need[1] > s.hold * .8 || r.need[1] > r.tips * 2 / 3 ? 'no' : 'open' };
};
/* set before the crossing, the way back. The patch ahead is loose sand; ground = what lies behind the robot, where the anchor sits */
const setFirst = o => {
  const q = { ...o, ground: 'sand', back: true, tipping: false }, sandy = o.ground === 'sand', at = HELP.screw[o.ground];
  if (!sandy && !at) return null;
  const pick = k => interp(o.mass, at.m, at[k]), hold = sandy ? HELP.scoop : [pick('low'), pick('best'), pick('high')];
  let r = rescue({ ...q, extra: HELP.set.mass, hold, winch: HELP.set.winch }), big = false;
  if (r.need[1] > r.winch) { r = rescue({ ...q, extra: HELP.wiper.mass, hold, winch: HELP.wiper.winch }); big = true; }
  if (r.need[1] > r.winch) return { ...r, big, verdict: 'no' };
  if (sandy) return { ...r, big, verdict: r.verdict };
  // the screw: the verdict of SYSTEM_SUM at 2, 3 and 5 kg, by its own rule. Over 5 kg nobody worked it out
  const table = pick('two') >= .8 && pick('harsh') >= .6 ? 'yes' : 'open';
  return { ...r, big, verdict: o.mass > at.m[at.m.length - 1] || o.locked ? 'open' : o.slope >= HELP.uphill.deg ? 'yes' : table, chance: pick('two') };
};
/* the whole question. stuck: it sits in `ground` now. not stuck: `ground` is behind it and loose sand ahead */
export function advise(o) {
  const thrown = o.stuck && o.ground === 'sand' ? throwScoop(o) : null, old = o.stuck ? today(o) : null, set = o.stuck ? null : setFirst(o);
  const way = set ? (o.ground === 'sand' ? 'lay' : 'screw') : thrown ? 'throw' : old ? 'today' : 'none', r = set || thrown || old;
  if (r && r.verdict !== 'no') return { way, ...r };
  const free = o.locked ? advise({ ...o, locked: false }) : null;                                             // what turning wheels would change
  return { way: 'none', tried: r ? way : '', ...(r || { need: dragOf({ ground: o.stuck ? o.ground : 'sand', locked: o.locked, total: o.mass }).map(d => needOf(o.mass, d, o.stuck ? o.slope : -o.slope, o.stuck ? o.ground : 'sand', o.locked)), hold: null }), verdict: 'no', free };
}
