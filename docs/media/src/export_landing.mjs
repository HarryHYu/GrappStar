// One landing of the dart, worked out with the dart's real program 4.8 inside (kedge/sim_righting/ground_check/ground_sim.mjs), written pose by pose for the
// film d_righting2 and its sound. Calculated, never tested on soil. It needs the packages of kedge/sim_righting/v37_check (npm ci there).
//   node docs/media/src/export_landing.mjs [FILE]        writes docs/media/src/data/landing_v48.json
//   node docs/media/src/export_landing.mjs FILE SEED GAMMA SPEED ROLL    another landing, every 4 ms (GAMMA = how steep it comes in, degrees, m/s, degrees).
//   The one of ea4b_flight's end and ea5b_flip, with the speed and the way of that flight:   node docs/media/src/export_landing.mjs docs/media/src/data/landing_wobble.json 772 60.7 5.52 2
import fs from 'fs'; import { fileURLToPath } from 'url'; import path from 'path';
const here = path.dirname(fileURLToPath(import.meta.url)), repo = process.env.GS_REPO ?? path.join(here, '../../..'), out = process.argv[2] ?? path.join(here, 'data/landing_v48.json');
const { run, GEO, qmul, qconj } = await import(path.join(repo, 'kedge/sim_righting/ground_check/ground_sim.mjs'));
const own = process.argv[3], o = { slope: 0, start: 'thrown', soil: 'loam', seed: own ? +own : 128, fw: 'kedge_fw_v48.wasm', ...(own ? { gamma: +process.argv[4] } : {}), ...(process.argv[5] ? { speed: +process.argv[5] } : {}), ...(process.argv[6] ? { roll: +process.argv[6] } : {}) }, r = run(o, 0.001), T = r.trace, f = (v, n) => +v.toFixed(n), Q = q => ({ x: q.q[0], y: q.q[1], z: q.q[2], w: q.q[3] }), rows = [];
for (let i = 0; i < T.length; i++) {
  const c = T[i].t, quick = c > 3.9 && c < 5.3 || c > 8.4 && c < 9.8; if (i && i % (own ? 4 : c < 1.2 ? 2 : quick ? 4 : 20)) continue; const q = T[i], a = T[Math.max(i - 1, 0)], b = T[Math.min(i + 1, T.length - 1)], h = b.t - a.t, k = qmul(Q(b), qconj(Q(a))), s = k.w < 0 ? -2 / h : 2 / h;      // speeds from the pose before and after
  rows.push([f(q.t, 3), ...q.p.map(v => f(v, 5)), ...[q.q[3], q.q[0], q.q[1], q.q[2]].map(v => f(v, 5)), ...[0, 1, 2].map(j => f((b.p[j] - a.p[j]) / h, 4)), ...[k.x, k.y, k.z].map(v => f(v * s, 3)), f(q.leg, 2), f(q.pods, 2), f(q.pods, 2), f(q.tilt, 1), q.seq]); }
fs.writeFileSync(out, JSON.stringify({ meta: { note: 'calculated with the dart program 4.8, never tested on soil', options: o, axes: 'x the way it was thrown, y up, z to the right; dart: x nose, y top, z right, origin cgX mm behind the nose', step: own ? '4 ms' : '2 ms until 1.2 s, then 20 ms, 4 ms while it turns over',
  hull: { cgX: f(GEO.mass.hull.cg[0], 3), nose: 20, len: 160, r: 21 }, log: r.ev, result: { upright: r.why === 'upright', after_s: f(r.accT, 2), moves: r.moves } },
  cols: ['t', 'px', 'py', 'pz', 'qw', 'qx', 'qy', 'qz', 'vx', 'vy', 'vz', 'wx', 'wy', 'wz', 'leg_deg', 'podL_deg', 'podR_deg', 'tilt', 'step'], rows }).replace(/\],\[/g, '],\n['));
console.log(rows.length, 'poses', r.why, r.ev);
