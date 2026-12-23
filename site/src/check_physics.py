#!/usr/bin/env python3
"""Does js/physics.js say the same as the project's own sums? Writes nothing. Needs node and a Python with numpy.

    python3 site/src/check_physics.py

1. 24 throws (one to three springs, brake 0.25 to 1.5 N, rail 20 to 50 degrees) against base/physics/d51.py
2. the program's pull limit near the launcher against base/out/d51/physics/d51_physics.json (tow_push)
3. 12 tipping cases against the table in docs/rover/ROVER_FIT.md, part 5 (rounded to 1 N there)
4. the first 2 cm of the drills: every number read out of docs/next_version/soil_hardness (HARDNESS.md, books.txt) and
   docs/review/attack_dart (SOIL_SECOND_OPINION.md, evidence/*.txt), and the outcomes that follow from them
"""
import ast, json, os, re, subprocess, sys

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

# ---- 4. the first 2 cm
DOCS = os.path.join(os.path.dirname(SITE), 'docs')
read = lambda p: open(os.path.join(DOCS, p), encoding='utf8').read()
nums = lambda s: [float(x) for x in re.findall(r'\d+(?:\.\d+)?', s)]
row = lambda text, head: [c.strip(' *') for c in next(l for l in text.splitlines() if l.replace('*', '').startswith('| ' + head)).strip('| ').split('|')][1:]
hard, books, second = read('next_version/soil_hardness/HARDNESS.md'), read('next_version/soil_hardness/books.txt'), read('review/attack_dart/SOIL_SECOND_OPINION.md')
own, comp = read('review/attack_dart/evidence/bite_own.txt'), read('review/attack_dart/evidence/bite_compare.txt')
want, soils = {}, dict(sand='dry sand', damp='damp sand', bed='dug bed', loam='settled loam')
table2 = hard[hard.index('table 2)'):]
need1, slack1, g300 = (row(table2, h) for h in ("Today's dart:", 'both drills in, rope slack', 'both drills in, 300 g'))
for i, (k, name) in enumerate(soils.items()):
    # 200 g is only in books.txt: lowest strict and highest kind of the two runs with the hardness from the books
    runs = [b[b.index(name):][:1500] for b in books.split('== ') if b.startswith('BOOKS')]
    g200 = [[float(re.search(kind + r'\s+dart both drills in: slack \d+ %, 200 g (\d+) %', b)[1]) for b in runs] for kind in ('strict', 'kind')]
    one = [nums(slack1[i]), [min(g200[0]), max(g200[1])], nums(g300[i])]
    one = [[v[0], v[-1]] for v in one]
    sec = second[second.index('**Share of soils'):]
    line = row(sec, name.capitalize())
    share = [100. if 'nearly all' in c else nums(c)[0] for c in line[:2]]
    mine = ast.literal_eval(re.search('^' + name + ' ({.*})$', own, re.M)[1])
    spread, at1 = [mine['need'][0], mine['need'][2]], [mine['share']['1 N']]
    part = re.search('  ' + name + r' q .*?my turning help.*?push needed \[(.*?)\] N; gets in ({.*?})', comp, re.S)
    if part:
        lo, _, hi = nums(part[1].replace('. ', '.0 ')); spread = [min(spread[0], lo), max(spread[1], hi)]; at1.append(ast.literal_eval(part[2])['1 N'])
    want[k] = dict(need1=nums(need1[i]), one=one, need2=spread, share=[share[0], sum(at1) / len(at1), share[1]])
push2 = [nums(c) for c in row(second, 'Along the drill, leg folded')]
JS = """import { BITE, PUSH, bite } from %s;
const ends = {}; for (const soil of ['loam', 'bed', 'damp', 'sand', 'hard']) ends[soil] = [0, .5, 1, 1.5, 2, 2.5, 3].map(pull => bite({ soil, pull }).end);
console.log(JSON.stringify({ BITE, PUSH, ends, at: [0, 1.96, 2.94].map(pull => bite({ soil: 'bed', pull }).push) }));""" % json.dumps('file://' + SITE + '/js/physics.js')
g = json.loads(subprocess.run(['node', '--input-type=module', '-e', JS], capture_output=True, text=True, check=True).stdout)
bad, count = [], 0
def same(what, a, b, tol):
    global count
    for x, y in zip(a, b, strict=True):
        count += 1
        if abs(x - y) > tol: bad.append(f'{what}: page {x}, report {y}')
for k, w in want.items():
    b = g['BITE'][k]
    same(k + ' need, first sum', b['one']['need'], w['need1'], 0)
    same(k + ' share low, first sum', b['one']['lo'], [v[0] for v in w['one']], 0)
    same(k + ' share high, first sum', b['one']['hi'], [v[1] for v in w['one']], 0)
    same(k + ' need, second sum', b['two']['need'], w['need2'], 0.06)      # rounded to 0.1 N on the page
    same(k + ' share, second sum', b['two']['share'], w['share'], 0.6)
same('push low', g['PUSH']['lo'], [v[0] for v in push2], 0)
same('push high', g['PUSH']['hi'], [v[1] for v in push2], 0)
for got, first in zip(g['at'], (0.2, 1.15, 1.6)):                          # the first report's own push must lie inside the band
    count += 1
    if not got[0] <= first <= got[1]: bad.append(f'push {first} of the first report is outside {got}')
print(f'first 2 cm: {count} numbers compared with the two reports, {len(bad)} different', *bad, sep='\n  ')
for k, v in g['ends'].items(): print(f'  {k:5s} rope 0 to 3 N:', ' '.join(v))
ok = ok and not bad
print('all agree' if ok else 'DIFFERENT')
sys.exit(not ok)
