// The runs of the failure pictures, written frame by frame. node trace.mjs OUT.json   (options as in cases.mjs; a seed of null looks for the first run
// that ends as wanted)
import fs from 'fs'; import { run } from './ground_sim.mjs';
const side = r => r.why === 'fault', hang = r => r.why === 'upright' && !r.ok && r.gap > 10, T = [
  ['slope', { slope: 15, phi: -90, seed: 4001 }],
  ['downhill', { slope: 20, phi: -180, seed: 468001 }],
  ['slide', { slope: 30, phi: 0, roll: 175, seed: null }, r => r.why === 'slid away'],
  ['weak', { roll: 175, seed: 4, kT: 0.6 }],
  ['bumps', { rigid: true, ground: { type: 'bumps', L: 0.1, A: 0.04 }, seed: null }, hang],
  ['stone', { rigid: true, obstacle: { type: 'stone', D: 0.06 }, seed: null }, r => !r.ok],
  ['proposal', { slope: 15, phi: -90, seed: 4001, fw: 'kedge_fw_v48.wasm' }]];
const out = {}; for (const [name, o, want] of T) { o.soil = 'loam'; let r, n = 0; if (o.seed === null) do r = run({ ...o, seed: o.seed = 7000 + n++ }, 0.05); while (!want(r) && n < 25); else r = run(o, 0.05);
  out[name] = { o, r }; console.log(name, r.ok, r.why, 'tilt to ground', r.tiltG?.toFixed(0), 'depth', r.depth?.map(v => v.toFixed(0)), 'moves', r.moves, 'seed', o.seed, 't', r.t?.toFixed(0)); }
fs.writeFileSync(process.argv[2], JSON.stringify(out));
