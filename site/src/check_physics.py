#!/usr/bin/env python3
"""Does js/physics.js say the same as the project's own sums? Writes nothing. Needs node and a Python with numpy.

    python3 site/src/check_physics.py

1. 24 throws (one to three springs, brake 0.25 to 1.5 N, rail 20 to 50 degrees) against base/physics/d51.py
2. the program's pull limit near the launcher against base/out/d51/physics/d51_physics.json (tow_push)
3. 12 tipping cases against the table in docs/rover/ROVER_FIT.md, part 5 (rounded to 1 N there)
4. the first 2 cm of the drills: every number read out of docs/next_version/soil_hardness (HARDNESS.md, books.txt) and
   docs/review/attack_dart (SOIL_SECOND_OPINION.md, evidence/*.txt), and the outcomes that follow from them
5. the page "What comes next": every number on it, with the sentence of the report it comes from
"""
import ast, json, math, os, re, subprocess, sys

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
def row(text, head, file='a report'):
    """The cells behind the name of a row. The name is looked up, so a report may add rows, and a renamed row gives a clear sentence."""
    for l in text.splitlines():
        if l.replace('*', '').startswith('| ' + head): return [c.strip(' *') for c in l.strip('| ').split('|')][1:]
    sys.exit(f'DIFFERENT: {file} has no row that begins with "{head}" any more. Look what it is called now, then change site/src/check_physics.py')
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

# ---- 5. the page "What comes next". (words on the page, report, words or pattern in the report)
NV, LL, ONE, SET, SYS, ROVER = 'next_version/NEXT_VERSION.md', 'next_version/light_launcher/round2/ROUND2.md', 'next_version/one_scoop/ONE_SCOOP.md', 'next_version/set_before/KIT.md', 'next_version/SYSTEM_SUM.md', 'rover/ROVER_FIT.md'
SHEET, CART, TIP, SUMS = 'next_version/set_before/TEST_SHEET.md', 'next_version/which_ground/SAND_DAY.md', 'next_version/one_scoop/NOSE.md', 'next_version/system_sum/compare.txt'
NEXT = [
    ('about 6 N there', 'report/GrappStar_Report.md', r'How hard in dry sand\? \| about 6 N'), ('even a rover of 2 kg would need 25 N', SUMS, r'today: launcher[^\n]*\n\s+0 deg turning 2 kg NO \(25 N'),
    ('0.8 kg at most', SYS, r'\*\*0\.8 kg at most\*\*'), ('For rovers up to 5 kg in sand', SYS, 'For rovers up to 5 kg on level sand'), ('A line at most 12 cm', SYS, r'\*\*12 cm at most\*\* above the sand'),
    ('55 cm above the ground', ROVER, '55 cm above the ground'), ('at about 27 N, one of 3 kg at 22', ROVER, r'\| 3 kg \| 14 \| 22 \|.*\n\| 5 kg \| 17 \| 27 \|'), ('holds 50 N in dry sand', SYS, r'\*\*50 N\*\* on level dry sand'),
    ('With locked wheels every machine we have or have drawn fails', SYS, 'With dead wheels every machine we have or have drawn fails'), ('at least 80 percent', SYS, 'at least 80 %'), ('with half as much again in reserve', SYS, 'holds 1.5 times the need'),
    ('0.3 times its weight', SYS, '0.3 times the weight'), ('0 to 0.8', SYS, r'judgement \(0 to 0\.8\)'),
    ('a 10 cm screw', SET, '11.5 x 100 mm'), ('0.45 kg', SYS, r'0\.45 kg \(GUESSED\)'), ('about 21 N, or 31 at 12 volts', SYS, 'The winch then gives 31 instead of 21 N'),
    ('a robot of 2 or 3 kg', SYS, 'For 2 and 3 kg'), ('only about 4 N', SYS, 'Screw in dry sand, 4 N'), ('one printed piece of 119 g, about 140 with coins', ONE, '119 g by the slicer, about 140 g with coins'),
    ('55 N, somewhere between 30 and 90', ONE, 'best guess 55 N, range 30 to 90 N'), ('any rover in the table on level sand', SYS, r'Scoop, dry sand,\*\* 55 N \(30 to 90\), pulled tight first \| turning \| yes: all'), ('60 to 120 cm to reach its highest pull', ONE, 'between 60 and 120 cm'),
    ('held 75 N, measured', ONE, r'Rival, measured: 75 N'), ('It needs 0.5 to 0.6 m to climb out', LL, r'Needed: about 0\.5'), ('0.5 to 0.6 m to climb out of its own hole', SYS, r'Only out of its own hole \(0\.6 m\)'), ('In 10 to 20 of 100 simulated sands', LL, 'never holds in about 10 to 20 of 100 simulated sands'),
    ('A second team found mistakes in this drawing', LL, r'An attack by another team.* found real faults'), ('The hooks are mended on paper', LL, 'Hooks did not snap in, they stopped the sled'), ('the way the line is laid is being changed', 'review/attack_light/ATTACK.md', r'The line "past the right side of the red bar" lies on nothing there'),
    ('A cart of 5 kg', CART, 'stuck 5 kg cart'), ('Five times with the wheels tied', CART, 'Five rounds'), ('5.7 kg tied', CART, r'\*\*5\.7 \(4 to 11\.5\)\*\*'), ('2.5 kg free', CART, r'\*\*2\.5 \(1 to 5\)\*\*'), ('more than 0.8 times the weight', SYS, 'more than 0.8 times the weight, stop both ways for sand'),
    ('1.5 kg of push', SHEET, 'press with 1.5 kg'), ('by hand, take 30 minutes', SHEET, 'Part 1, by hand, 30 minutes'), ('1.2 hours of printing', SHEET, r'1_by_hand_PLA\.3mf` \(1\.2 hours'), ('8 of 10 hold 2.5 kg', SHEET, '8 of 10 hold 2.5 kg'), ('half of them hold under 1 kg', SHEET, 'half of them hold under 1 kg'),
    ('about 65 percent sure', SYS, '65 % sure'), ('Dragged 120 cm', CART, 'Pull 120 cm'), ('holds 50 N in 8 of 10 pulls', SYS, 'holds 50 N in 8 of 10 pulls'), ('under 4.3 kg', ONE, 'under 4.3 kg in dry sand'), ('a set of about 2 kg', SYS, r'goal is 2 kg and 150 N'),
    ('a 25 cm screw and a plough of 500 g', NV, 'Print a 25 cm screw')]
page = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', open(SITE + '/next.html', encoding='utf8').read().replace('&nbsp;', ' ')))
page = page[page.index("Today's launcher is a test machine"):page.index('Three years, if the soil agrees')]
wrong = []
for words, file, there in NEXT:
    if words not in page: wrong.append('not on the page: ' + words)
    if there and not re.search(there, read(file)): wrong.append(f'not in {file}: {there}')
need = [round((m + 2) * 9.81 * (math.sin(math.radians(30)) + .2 * math.cos(math.radians(30)))) for m in (17, 20)]
if f'{need[0]} to {need[1]} N' not in page: wrong.append(f'big robot: {need}')
# the light launcher: every number is looked up by the name of its row in ROUND2.md, first column = the version that is drawn
def cell(head, n=0): return nums(row(read(LL), head, LL)[n])
hand, motor, (far, near, wide), deck = cell('On the rover, by hand')[-1], cell('Motor (maker), driver')[0], cell('Lands, line on')[:3], cell('Deck must be')[0]
battery = float(re.search(r'battery (0\.\d+)', read(SUMS))[1])
way, short = cell('Way for the rover')[0], cell('Way for the rover', 1)[0]
dig, stop = (cell(h)[-1] for h in ('Scoop digs in', 'Stop 80 cm before it'))
for words in (f'{hand / 1000:.2f} kg as drawn', f'about {far:g} m far, somewhere between {near:g} and {wide:g}', f'The deck must be {deck:g} cm long', f'about {(hand + motor) / 1000 + battery:.2f} kg, just over the goal',
              f'needs about {100 * dig:.0f} cm to dig in', f'must stop {100 * stop:.0f} cm before it', f'leaves the rover {way:g} m if all goes well, and {short:g} m after a short throw'):
    if words not in page: wrong.append(f'the light launcher changed in {LL}. The page should now say: "{words}"')
deep, _, holds = row(read(SHEET), 'Settled soil,** motor, short point'.replace('*', ''), SHEET)[:3]
for words in (deep.replace(' of 10', ' times out of 10'), holds):
    if words not in page: wrong.append(f'the screw changed in {SHEET}. The page should now say: "{words}"')
# the table: read out of the system sum. Our own dart: need against the hold of its drills in dry sand, highest guess
cells = [re.findall(r'<td class="\w">(\w+)</td>', r) for r in re.findall(r'<tr>(.*?)</tr>', open(SITE + '/next.html', encoding='utf8').read()[open(SITE + '/next.html', encoding='utf8').read().index('class="fit"'):], re.S)[1:5]]
def verdicts(machine, line):
    if machine not in read(SUMS): sys.exit(f'DIFFERENT: {SUMS} has no machine "{machine}" any more, the table of the page cannot be compared')
    return [dict(NO='no', open='open', green='yes')[w] for w in re.findall(r'\d+ kg (NO|open|green)', next(l for l in read(SUMS)[read(SUMS).index(machine):].splitlines() if line in l))]
now_need = [int(n) for n in re.findall(r'\d+ kg \w+ \((\d+) N', next(l for l in read(SUMS)[read(SUMS).index('today:'):].splitlines() if '0 deg turning' in l))]
drills = max(nums(re.search(r'How hard in dry sand\? \| about 6 N, (3 to 14) N', read('report/GrappStar_Report.md'))[1]))
for got, right in zip(cells, (['no' if n > drills else 'open' for n in now_need], verdicts('today:', ' 0 deg turning'), verdicts('light launcher 0.51', ' 0 deg turning'), verdicts('light launcher 0.51', '15 deg turning')), strict=True):
    if got != right: wrong.append(f'table: page {got}, report {right}')
print(f'What comes next: {len(NEXT)} sentences, 16 cells of the table and 10 other numbers compared with the reports, {len(wrong)} different', *wrong, sep='\n  ')
ok = ok and not wrong
print('all agree' if ok else 'DIFFERENT')
sys.exit(not ok)
