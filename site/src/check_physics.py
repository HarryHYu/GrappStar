#!/usr/bin/env python3
"""Does js/physics.js say the same as the project's own sums? Writes nothing. Needs node and a Python with numpy.

    python3 site/src/check_physics.py

1. 24 throws (one to three springs, brake 0.25 to 1.5 N, rail 20 to 50 degrees) against base/physics/d51.py
2. the program's pull limit near the launcher against base/out/d51/physics/d51_physics.json (tow_push)
3. 12 tipping cases against the table in docs/rover/ROVER_FIT.md, part 5 (rounded to 1 N there)
"""
import json, os, subprocess, sys

sys.dont_write_bytecode = True
os.environ['GRAPPSTAR_BUILD'] = 'D51'
SITE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
BASE = os.path.join(os.path.dirname(SITE), 'base')
sys.path[:0] = [BASE + '/physics', BASE]
import d51  # noqa: E402

cases = []
for springs in (1, 2, 3):
    for pad in (0.25, 0.5, 1.0, 1.5):
        for pitch in ((20., 26., 34., 42., 50.) if pad == 0.5 else (34.,)):
            v, _, f, _ = d51.shot(d51.params(pad, springs), pitch, pad)
            cases.append(dict(springs=springs, pad=pad, pitch=pitch, v=v, range=f['range_m'], time=f['t_flight_s'], apex=f['apex_m']))
rows = json.load(open(BASE + '/out/d51/physics/d51_physics.json'))['tow_push']['rows']
limits = [dict(springs=2, dist=r['dart_m'], n=r['t_max_with_margin_n']) for r in rows]
tips = [dict(mass=m + 6.0, slope=s, n=n) for m, line in {3: (22, 28, 32), 5: (27, 33, 38), 10: (40, 48, 54), 15: (53, 62, 69)}.items()
        for s, n in zip((0, 10, 20), line)]

JS = '''import { shoot, programPull, tipsAt } from %s;
const d = JSON.parse(process.argv[1]), out = { throws: [], limits: [], tips: [] };
for (const c of d.cases) { const s = shoot(c); out.throws.push(['v', 'range', 'time', 'apex'].map(k => Math.abs(s[k] / c[k] - 1))); }
for (const c of d.limits) out.limits.push(Math.abs(Math.min(programPull(c), 40) - Math.min(c.n, 40)));
for (const c of d.tips) out.tips.push(Math.abs(tipsAt(c) - c.n));
console.log(JSON.stringify(out));''' % json.dumps('file://' + SITE + '/js/physics.js')
r = json.loads(subprocess.run(['node', '--input-type=module', '-e', JS, json.dumps(dict(cases=cases, limits=limits, tips=tips))],
                              capture_output=True, text=True, check=True).stdout)
worst = max(map(max, r['throws']))
print(f"{len(cases)} throws: worst difference {worst:.1e} of the value")
print(f"{len(limits)} pull limits: worst difference {max(r['limits']):.2f} N")
print(f"{len(tips)} tipping cases: worst difference {max(r['tips']):.2f} N")
ok = worst < 1e-3 and max(r['limits']) < 0.1 and max(r['tips']) < 0.6
print('all agree' if ok else 'DIFFERENT')
sys.exit(not ok)
