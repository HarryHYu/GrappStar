"""landing.py with the body angles that flight37.json gives for the normal 34 deg rail (body 48 to 78 deg nose down), followed for 0.45 s: nose hit, fall over, slap."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, 'docs/review/attack_dart/evidence'); import landing as L
def job(j): q, v, p, b = j; return j, L.land(v, p, b-p, q, T=.45, dt=2e-5)
if __name__ == '__main__':
    J = [(q, v, 45, b) for q in (.15, .5, 1.5) for v in (6.1, 7.3) for b in (48, 55, 62, 70, 78)]
    with Pool(4) as po: R = po.map(job, J, chunksize=1)
    out = []
    for (q, v, p, b), r in R: out.append(dict(q=q, v=v, body=b, **{k: float(x) for k, x in r.items()})); print(f"q {q} v {v} body {b} nose down: arm {r['T_arm']:.2f} N m, cells {r['g_cells']:.0f} g, contact open in all {r['open_ms_weak']:.0f} ms (weak spring) {r['open_ms_strong']:.0f} (strong), left open by {r['stays_weak']:.1f} / {r['stays_strong']:.1f} mm, ends at {r['end']:.0f} deg")
    json.dump(out, open('docs/review/attack_dart/evidence/landing_real.json', 'w'), indent=0)
