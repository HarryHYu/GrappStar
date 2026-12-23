// node run_ground.mjs OUTDIR WORKER WORKERS [name filter]   runs the cases of cases.mjs, one line of JSON a run in OUTDIR/<case>.jsonl, skips what is
// there. Two workers at most on the shared machine: nice -n 10 node run_ground.mjs /tmp/x 0 2 & nice -n 10 node run_ground.mjs /tmp/x 1 2 &
import fs from 'fs'; import { run, rng } from './ground_sim.mjs'; import { CASES } from './cases.mjs';
const [out, w, W, filt] = [process.argv[2], +process.argv[3], +process.argv[4], process.argv[5]]; fs.mkdirSync(out, { recursive: true });
const f2 = (k, v) => typeof v === 'number' ? +v.toFixed(k === 'sink' ? 4 : 2) : v; let i = 0;
for (const [id, [o, n]] of Object.entries(CASES)) {
  if (filt && !new RegExp(filt).test(id)) continue; if (i++ % W !== w) continue;
  const f = `${out}/${id.replace(/[\/ ,]/g, '_')}.jsonl`; if (fs.existsSync(f)) continue; const t = Date.now(), L = []; let ok = 0;
  const h = id.replace(/^(v48|noisy\d?)\//, '').replace(/^(slope\/)?loam/, 'slope/loam').replace(/^slope\//, 's/').split('').reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 100003, 7);   // 4.8 meets the same landings as 4.7
  for (let k = 0; k < n; k++) { const seed = 1000 * (h % 9000) + k, r = rng(seed + 5e6), p = { ...o, seed }; if (p.phi === null) p.phi = 360 * r(); else if (p.phi) p.phi *= r() < 0.5 ? -1 : 1; if (p.back) p.roll = 150 + 60 * r(); if (p.noise) p.noise = { ...p.noise, lag: 0.05 + 0.1 * r() };
    const q = run(p); q.phi = p.phi; ok += q.ok; L.push(JSON.stringify(q, f2)); }
  fs.writeFileSync(f, L.join('\n') + '\n'); console.log(id, `${ok}/${n}`, ((Date.now() - t) / n / 1000).toFixed(1) + ' s/run');
}
