// The righting simulation (../../sim_righting/v37_check/run37_shared.mjs, unchanged on disk) with three additions made in memory:
//  1  foot shape: 'bar' = as always; 'barlong' = the bar twice as long (a second one 4.35 mm nearer to the nose); 'arch' / 'archlong' = the real curved foot (radius 21, 62 degrees each side)
//  2  what the ground does to the leg while the dart gets up: force at the foot, its share sideways to the leg (N), averaged over 5 ms
//     (vmax = the winch reels in no faster than this, m/s; without it the pull is constant and can throw the dart)
//  3  test 'legfront': the dart upright, arms down, leg out in front, then rope 1 N, then 5 N by mistake, then slack
// node leg_sim.mjs '<job>'     job = {foot, kind: 'land' or 'legfront', soil, n, seed0, pin, out}
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const H = path.dirname(new URL(import.meta.url).pathname), C = path.resolve(H, '../../sim_righting/v37_check'), J = JSON.parse(process.argv[2]);
let s = fs.readFileSync(C + '/run37_shared.mjs', 'utf8'); const rep = (a, b) => { if (s.split(a).length !== 2) throw new Error('not found once: ' + a); s = s.replace(a, () => b); };
const base = JSON.parse(fs.readFileSync(C + '/F39_rigid_tie.job', 'utf8'));
if (J.foot.endsWith('long')) base.D.leg.mass += 0.0003;
rep("from '@dimforge/rapier3d-compat'", `from ${JSON.stringify(pathToFileURL(C + '/node_modules/@dimforge/rapier3d-compat/rapier.es.js').href)}`);
rep("new URL('../index.html', import.meta.url).pathname", JSON.stringify(path.resolve(C, '../index.html')));
rep('JSON.parse(process.argv[2])', 'JSON.parse(process.env.LEG_BASE)');
rep('    v36Hull(this);\n', '    v36Hull(this); footShape(this);\n');
rep('  step() {\n    super.step();\n', '  step() {\n    super.step(); footLoad(this);\n');
s = s.slice(0, s.indexOf('const out = [];\nfor (const job of JOB.jobs)'));
s += `
const LJ = JSON.parse(process.env.LEG_JOB);
function footShape(sim) {
  const w = sim.w, b = sim.leg.body, pad = b.collider(1), K = D.leg, R = RAPIER, grp = pad.collisionGroups(), L = K.len * MM, pr = K.pad * MM;
  const mat = d => d.setDensity(0).setFriction(0.8).setRestitution(0.02).setRestitutionCombineRule(R.CoefficientCombineRule.Min).setCollisionGroups(grp);
  if (LJ.foot === 'barlong') w.createCollider(mat(R.ColliderDesc.capsule(K.padW / 2 * MM - pr, pr)).setTranslation(-L + 0.00435, 0, 0).setRotation(qaxis(V(1, 0, 0), Math.PI / 2)), b);
  if (LJ.foot.startsWith('arch')) {
    w.removeCollider(pad, false); const x0 = -L - 0.0022, x1 = -L + (LJ.foot === 'archlong' ? 0.0065 : 0.0022), p = [];
    for (let i = 0; i <= 24; i++) { const a = (-62 + 124 * i / 24) * DEG; for (const r of [21, 19]) for (const X of [x0, x1]) p.push(X, (r * Math.cos(a) - K.hingeY) * MM, r * Math.sin(a) * MM); }
    w.createCollider(mat(R.ColliderDesc.convexHull(new Float32Array(p))), b);
  }
}
function footLoad(sim) {   // upper bound for the sideways share: the rubbing is taken fully sideways, as far as the leg's side direction lies in the ground plane
  const b = sim.leg.body; let N = 0, T = 0;
  for (let i = 0; i < b.numColliders(); i++) { const c = b.collider(i); sim.w.contactPairsWith(c, o => sim.w.contactPair(c, o, m => { for (let k = 0; k < m.numContacts(); k++) { N += m.contactImpulse(k) || 0; T += Math.hypot(m.contactTangentImpulseX(k) || 0, m.contactTangentImpulseY(k) || 0); } })); }
  N /= DT; T /= DT; const zS = qrot(b.rotation(), V(0, 0, 1)), ny = Math.abs(zS.y), side = N * ny + T * Math.sqrt(1 - ny * ny);
  const f = sim.ff || (sim.ff = { N: 0, S: 0, M: 0, max: {} }), a = 1 / 5; f.N += (N - f.N) * a; f.S += (side - f.S) * a; f.M += (Math.abs(sim.leg.tauG) - f.M) * a;
  const p = sim.stage || sim.phase, e = f.max[p] || (f.max[p] = { N: 0, S: 0, M: 0, both: 0, th: 0 });
  e.N = Math.max(e.N, f.N); e.M = Math.max(e.M, f.M); if (f.S > e.S) { e.S = f.S; e.M_then = f.M; e.th = sim.leg.deg; }
}
const res = [];
if (LJ.kind === 'land') for (let i = 0; i < LJ.n; i++) {
  const o = { pose: LJ.pose || 'random', seed: LJ.seed0 + i, soil: LJ.soil, dist: 3, cgUp: JOB.cgUp, mass: 'brief', layout: JOB.layout };
  const s = new SimV34({ ...o, ...core.landingFor(o.pose, o.seed) }); while (!s.finished && !['stuck', 'anchor'].includes(s.phase) && s.t < 90 && !s.result.blowup) s.step();
  res.push({ seed: o.seed, up: s.result.righted, t: +(s.result.rightT || 0).toFixed(1), moves: s.result.moves, ff: s.ff.max, legUsed: s.ctl.notes, blow: s.result.blowup }); s.free();
} else for (const T of LJ.pulls) {
  const o = { pose: 'belly', seed: LJ.seed0, soil: LJ.soil, dist: 3, cgUp: JOB.cgUp, mass: 'brief', layout: JOB.layout }, s = new SimV34({ ...o, ...core.landingFor('belly', o.seed) });
  while (s.phase !== 'anchor' && s.t < 60) s.step();
  s.phase = 'test'; s.firmware = () => { }; if (LJ.pin) for (const k of ['L', 'R']) s.pods[k].col.setFriction(5);
  const run = (name, sec) => { s.stage = name; const n = Math.round(sec / DT); let hi = 0; for (let i = 0; i < n; i++) { if (LJ.vmax) { const e = s.eyeMid(), v = s.lastE ? dot(sub(s.lastE, e), norm(sub(e, s.reel))) / DT : 0; s.lastE = e; if (v > LJ.vmax && s.T > 0) s.T *= 0.5; } s.step(); hi = Math.max(hi, s.pitchDeg || 0); } return { pitch: +(s.pitchDeg).toFixed(1), top: +hi.toFixed(1), x: +(s.hull.translation().x * 1000).toFixed(0), leg: +s.leg.deg.toFixed(0), arm: +s.drive.deg.toFixed(0), now_Nm: +Math.abs(s.leg.tauG).toFixed(3), foot_N: +s.ff.N.toFixed(2) }; };
  const x = {}; s.drive.setTarget(D.pod.stopDeg); x.arms = run('arms', 11); s.leg.setTarget(178); x.legout = run('legout', 7); s.Tset = 1; x.rope1 = run('rope1', 3); s.Tset = T; x.mistake = run('mistake', LJ.hold || 1); s.Tset = 0; s.T = 0; x.slack = run('slack', 3);
  res.push({ T, x, ff: s.ff.max, blow: s.result.blowup }); s.free();
}
fs.writeFileSync(LJ.out, JSON.stringify({ job: LJ, res }));
`;
process.env.LEG_BASE = JSON.stringify(base); process.env.LEG_JOB = JSON.stringify({ ...J, out: path.resolve(J.out) });
const f = path.join(process.env.TMPDIR || '/tmp', `leg_sim_${process.pid}.mjs`); fs.writeFileSync(f, s); try { await import(pathToFileURL(f).href); } finally { fs.unlinkSync(f); }
