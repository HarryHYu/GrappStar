#!/usr/bin/env python3
"""Does js/physics.js say the same as the project's own sums? Writes nothing. Needs node and a Python with numpy.

    python3 site/src/check_physics.py            compares
    python3 site/src/check_physics.py --write    first writes the numbers for scoops, screws and winches into js/physics.js

1. 24 throws (one to three springs, brake 0.25 to 1.5 N, rail 20 to 50 degrees) against base/physics/d51.py
2. the program's pull limit near the launcher against base/out/d51/physics/d51_physics.json (tow_push)
3. 12 tipping cases against the table in docs/rover/ROVER_FIT.md, part 5 (rounded to 1 N there)
4. the first 2 cm of the drills: every number read out of docs/next_version/drill_bite/turning/expect.json (both sums, corrected) and
   docs/review/attack_dart/SOIL_SECOND_OPINION.md (the push), and the outcomes that follow from them
5. the page "What comes next": every number on it, with the sentence of the report it comes from
"""
import json, math, os, re, subprocess, sys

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
D = 'next_version/drill_bite/'
expect, legs, grams = json.loads(read(D + 'turning/expect.json')), read(D + 'tricks/leg_cases.txt'), read(D + 'tricks/more_push.txt')
def leg_case(name, which, how):
    m = re.search(rf'^{name} +{which} +leg {how}: +(\d+) / +(\d+)', legs, re.M)
    if not m: sys.exit(f'DIFFERENT: leg_cases.txt has no line "{name} {which} leg {how}" any more. Look there, then change site/src/check_physics.py')
    return [float(m[1]), float(m[2])]
want = {k: {t: dict(need=[expect[f'dart|{name}|{w}|0|True']['need'][i] for i in (0, 2)], out=leg_case(name, w, 'OUT +90 s'), back=leg_case(name, w, 'back +25 s')) for t, w in (('one', 'first'), ('two', 'second'))}
        for k, name in dict(sand='dry sand', damp='damp sand', bed='dug bed', loam='settled loam').items()}
def newtons(line):
    m = re.search(rf'^{line} +(\d+) +\d+ +(\d+)', grams, re.M)
    if not m: sys.exit(f'DIFFERENT: more_push.txt has no line "{line}" any more')
    return [float(m[1]) * .00981, float(m[2]) * .00981]
JS = """import { BITE, PUSH, bite } from %s;
const ends = {}; for (const soil of ['loam', 'bed', 'damp', 'sand', 'hard']) ends[soil] = ['out', 'back'].map(leg => bite({ soil, leg }).end);
console.log(JSON.stringify({ BITE, PUSH, ends }));""" % json.dumps('file://' + SITE + '/js/physics.js')
g = json.loads(subprocess.run(['node', '--input-type=module', '-e', JS], capture_output=True, text=True, check=True).stdout)
bad, count = [], 0
def same(what, a, b, tol):
    global count
    for x, y in zip(a, b, strict=True):
        count += 1
        if abs(x - y) > tol: bad.append(f'{what}: page {x}, report {y}')
for k, w in want.items():
    for t, n in (('one', 'first'), ('two', 'second')):
        same(f'{k} need, {n} sum', g['BITE'][k][t]['need'], w[t]['need'], 0.06)      # rounded to 0.1 N on the page
        for how in ('out', 'back'): same(f'{k} leg {how}, {n} sum', [g['BITE'][k][t][how][x] for x in ('past', 'all')], w[t][how], 0)
for how, line in (('out', 'leg out in front of the nose'), ('back', 'now, slack rope')): same(f'push, leg {how}', g['PUSH'][how], newtons(line), 0.006)
# the same numbers in the words of the pages
third = read(D + 'second_chance/SECOND_CHANCE.md')
m = re.search(r'as we guessed before, it is roughly (\d+ to \d+) of 100 places by three sums, in lawns in (\d+ to \d+), in dry ground hardly ever', third) or sys.exit('DIFFERENT: SECOND_CHANCE.md has no "Better sentence" like that any more. Look there, then change the pages and site/src/check_physics.py')
soil3 = f'roughly {m[1]} of 100 places in settled, moist garden soil, in {m[2]} in lawns, in dry ground hardly ever'
gentle = round(max(expect[f'dart|dug bed|{w}|1|True']['full'] for w in ('first', 'second')))
own = nums(row(third, 'Settled garden soil, moist', 'SECOND_CHANCE.md')[1]); allbed = '%d to %d' % tuple(sorted(want['bed'][s]['out'][1] for s in ('one', 'two')))
for page, words in {'index': [f'from hardly ever to nearly always, by how hard the first 5&nbsp;cm are ({m[1]} of 100 with our old guess)'], 'dart': [soil3, 'only {today} of 100 in settled, moist soil', '{bed} of 100, in damp sand {damp}', allbed + f' in a dug bed, up to {gentle} with a gentle pull'], 'proof': [f'With our old guess: {m[1]} of 100 there, {m[2]} in lawns, in dry ground hardly ever' + ', in a freshly dug bed {bed}, in damp sand {damp}'], 'build': [f'about {allbed.split()[0]} to {gentle} of 100 tries'],
                    'try': ['A third sum, made later on its own, says %d to %d of 100 there, so all three together say roughly %s. In lawns it is %s' % (*own, m[1], m[2])]}.items():
    text = open(f'{SITE}/src/build.py' if page == 'build' else f'{SITE}/src/pages/{page}.html', encoding='utf8').read(); sp = lambda k, how='out': '%d to %d' % tuple(sorted(want[k][s][how][0] for s in ('one', 'two')))
    for w in words:
        count += 1; w = w.format(loam=sp('loam'), bed=sp('bed'), damp=sp('damp'), today=sp('loam', 'back'))
        if w not in text: bad.append(f'{page}.html does not say "{w}"')
print(f'first 2 cm: {count} numbers compared with the sums, {len(bad)} different', *bad, sep='\n  ')
for k, v in g['ends'].items(): print(f'  {k:5s} leg out, leg folded:', ' '.join(v))
ok = ok and not bad

# ---- 6. scoops, screws and winches on the page Next: the numbers are written out of the reports and their programs, never typed
sys.path[:0] = [DOCS + '/next_version/system_sum', DOCS + '/next_version/which_ground']
import limits as LI, system as SY, pull as PU  # noqa: E402
def one(pattern, file, what, group=1):
    m = re.search(pattern, read(file))
    if not m: sys.exit(f'DIFFERENT: {file} does not say any more {what}. Look there, then change site/src/check_physics.py')
    return float(m[group])
LLR, FAR, SM, NO, KI = 'next_version/light_launcher/round2/ROUND2.md', 'next_version/light_launcher/round2/HOW_FAR.md', 'next_version/SYSTEM_SUM.md', 'next_version/one_scoop/NOSE.md', 'next_version/system_sum/reached_harsh.txt'
wet = {n: r for n, _, r in PU.CASES}
ro = lambda x: round(float(x), 4)
SETS = {n: s for n, *s in LI.SETS}
def machine(start):
    """one machine of docs/next_version/system_sum/limits.py: kg on top, hold N (low, middle, high), line cm, winch N"""
    for n, s in SETS.items():
        if n.startswith(start): return s
    sys.exit(f'DIFFERENT: limits.py has no machine that begins with "{start}" any more: {list(SETS)}')
LS, TD = machine('light, short throw'), machine('today')
far3 = lambda head: nums(row(read(FAR), head, FAR)[2])[0]                      # the third column is the drawn launcher, 3.0 m
if '**3.0 m**' not in next(l for l in read(FAR).splitlines() if l.startswith('| |')): sys.exit(f'DIFFERENT: the drawn throw in {FAR} is not 3.0 m any more')
b = re.search(r'140 g scoop \((\d+) N, (\d+) to (\d+)\) is in no row', read(SM))
if not b: sys.exit(f'DIFFERENT: {SM} does not say any more what the 140 g scoop holds')
big = [float(b[k]) for k in (2, 1, 3)]
WW, CA = 'next_version/who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md', 'next_version/who_gets_stuck/CASES.md'
helps = lambda head: [int(nums(c)[0]) for c in row(read(WW), head, WW)[:2]]
slip5 = nums(row(read(WW), 'Just starting to slip, not dug in', WW)[0])       # N for 5 kg: best, low, high
stuck25 = {k: int(nums(row(read(CA), n, CA)[0])[0]) for k, n in dict(hard='hard things', mud='mud or soft wet soil', loose='loose soil', snow='snow or ice', water='under water', sea='soft sea floor', wood='forest plants', unknown='not stated').items()}
WAY = 'next_version/which_way/places.txt'
def screw(name):
    """docs/next_version/which_way/places.txt: what the screw with the long point (the better one) holds at the depth to which a rover of 2, 3 and 5 kg can press it. low, middle, high in N"""
    part = read(WAY)[re.search('^' + name + r', \d+ cases', read(WAY), re.M).start():].split('\n\n')[0]
    q = [re.search(rf'long  point, {m} kg rover *: .*\| +(\d+) \((\d+) to (\d+)\) N', part) for m in (2, 3, 5)]
    if not all(q): sys.exit(f'DIFFERENT: {WAY} is written in another way for {name}')
    return dict(m=[2, 3, 5], low=[float(x[2]) for x in q], best=[float(x[1]) for x in q], high=[float(x[3]) for x in q])
def older_screw(name):
    """damp sand is not in places.txt yet: docs/next_version/system_sum/reached_harsh.txt, from before turning was found to help less"""
    part = read(KI)[read(KI).index(name + ' | same, motor at 12 V'):].split('\n')[1:4]
    q = [re.search(r'(\d+) kg: .*hold (\d+) / (\d+) N, harsh (\d+) / (\d+) N; level', l) for l in part]
    if not all(q): sys.exit(f'DIFFERENT: {KI} is written in another way for {name}')
    return dict(m=[int(x[1]) for x in q], low=[min(float(x[4]), float(x[5])) for x in q], best=[min(float(x[2]), float(x[3])) for x in q], high=[max(float(x[2]), float(x[3])) for x in q])
HELP = dict(
    rover=dict(m=list(SY.ROV), base=[SY.BASE[m] for m in SY.ROV], wheel=[SY.WH[m] for m in SY.ROV]),
    turning=list(SY.R('turning', 5)), locked=dict(m=sorted(SY.D), r=[list(SY.D[m]) for m in sorted(SY.D)]),
    firmRoll=list(wet['Firm wet grass, wheels roll, 20 deg uphill']), firmLocked=list(wet['Firm wet grass, wheels DEAD, 20 deg uphill']),
    uphill=dict(deg=15, f=LI.lim.__defaults__[-1]), reserve=LI.lim.__defaults__[1],
scoop=big, thrown=list(LS[1]),
    # line and winch: limits.py. Mass, deck and way: the 3.0 m launcher, which limits.py does not have yet. way = after a short throw and slow digging, and when all goes well
    light=dict(mass=nums(row(read(FAR), 'Extra mass on the rover', FAR)[0])[0], line=LS[2], winch=LS[3], deck=nums(row(read(LLR), 'Deck must be', LLR)[0])[0], way=[far3('Way left: short throw'), far3('Way left: expected throw')], wayNeeded=one(r'Needed: (0\.\d+) to 0\.6 m', FAR, 'how much way is needed')),
    set=dict(mass=LI.before.__defaults__[0], winch=LI.before.__defaults__[1]), pass_=one(r'\*\*(\d+) N, the pass mark of the hand test\*\*', SM, 'what the screw has to hold'),
    wiper=dict(mass=one(r'set about (\d\.\d) kg, (\d+) N\)', SM, 'what the set with the wiper motor weighs'), winch=one(r'set about (\d\.\d) kg, (\d+) N\)', SM, 'what the wiper winch pulls', 2)),
    screw=dict(loam=screw('settled garden soil'), bed=screw('dug bed'), damp=older_screw('damp sand')), lawnTurn=one(r'needs (0\.\d+) N m, twice', SM, 'what a lawn needs to turn the screw'),
    lift=one(r'one person for every (\d+) kg', '../site/src/pages/why.html', 'how much one person lifts'), slip=[round(x / 5 / 9.81, 2) for x in (slip5[1], slip5[0], slip5[2])], drive=one(r'pushed itself with (\d+) to 27 % of its weight', WW, 'what the wheels can give') / 100, cases=dict(all=sum(stuck25.values()), early=helps('Notice slipping early'), scoop=helps('Scoop'), second=helps('Second robot')), stuck=stuck25,
    today=dict(mass=one(r'launcher_ready_kg = (\d\.\d)', '../site/src/facts.txt', 'the weight of the launcher'), line=one(r'line (?:leaves|would leave) (\d+) cm above the ground', 'report/GrappStar_Report.md', 'how high the line leaves today')),
    second=[round(49 * x) for x in (.1, .2, .35)] if '= [5, 10, 17] N' in read('next_version/system_sum/compare.txt') else sys.exit('DIFFERENT: compare.txt has another second rover'))
HELP['pass'] = HELP.pop('pass_')
line_ = 'export const HELP = ' + json.dumps(HELP, separators=(',', ':')).replace('"', "'") + ';'
line_ = re.sub(r"'(\w+)':", r'\1:', line_)
JSF = SITE + '/js/physics.js'
src = open(JSF, encoding='utf8').read()
a_, b_ = src.index('// HELP-BEGIN\n') + 14, src.index('\n// HELP-END')
if '--write' in sys.argv:
    open(JSF, 'w', encoding='utf8').write(src[:a_] + line_ + src[b_:])
    print('js/physics.js: the numbers for scoops, screws and winches written. Now run build.py')
elif src[a_:b_] != line_:
    sys.exit('DIFFERENT: the reports have other numbers than js/physics.js. Run  python3 site/src/check_physics.py --write  then site/src/build.py, and read the pages again')
LJ = json.load(open(DOCS + '/next_version/system_sum/limits.json'))

# ---- 7. "How late is too late?": the sinking wheel. Its numbers come out of the program of the report, a line in js/next-page.js like HELP
import importlib.util  # noqa: E402
PN, CAM = 'next_version/who_gets_stuck/point_of_no_return', '../jetson_smart/WEBCAM_ALONE.md'
spec = importlib.util.spec_from_file_location('spin', f'{DOCS}/{PN}/src/dig.py'); SP = importlib.util.module_from_spec(spec); spec.loader.exec_module(SP)
WR, WB = SP.WHEELS['wide 100 x 50']; LOAD, NS = 5., (0, .05, .1, .15, .25, .35, .5, .75, 1, 1.5, 2, 3, 4, 5)
DIG = dict(n=NS, r=WR * 1000, v=one(r'At (0\.\d+) m/s a 95 mm wheel', PN + '/POINT_OF_NO_RETURN.md', 'how fast the rover drives'))
SJ = json.load(open(f'{DOCS}/{PN}/src/dig.json')); bad7 = []
for q in ('smooth', 'ribbed'):                                             # for each number of turns: lowest, best, highest sinkage in mm
    SP.surf(q); z0 = [SP.dig1(LOAD, WR, WB, 0, s) for s in SP.STIFF]
    one_ = [[SP.cap(SP.dig1(LOAD, WR, WB, n, s), WR) for s in SP.STIFF] for n in NS]
    two_ = [[SP.cap(SP.dig2(LOAD, WR, WB, n, d, z), WR) if n else z for d, z in zip(SP.LAYER[q], z0)] for n in NS]
    nr = SP.no_return(WR, WB, LOAD); mm = lambda t: [[round(x * 1000, 1) for x in r] for r in t]
    DIG[q] = dict(z=[mm(one_), mm(two_)], late=[[round(x, 2) for x in sorted(nr[k])] for k in (1, 2)])
    ref = SJ[f'{q}|wide 100 x 50|5']
    if any(abs(a - b) > 1e-6 for r in ref['rows'] for k, t in (('z1', one_), ('z2', two_)) for a, b in zip(r[k], t[NS.index(r['N'])])) or any(abs(a - b) > 1e-6 for k in '12' for a, b in zip(ref['nr'][k], nr[int(k)])): bad7.append(f'{q}: dig.json is older than dig.py')
cam = {k: [nums(c)[0] for c in row(read(CAM), t, CAM)[:6]] for k, t in dict(fast='1 to 2 s', mid='2 to 4 s', slow='4 to 8 s').items()}
DIG['cam'] = {k: dict(runs=int(c[0]), before=int(c[1]), two=int(c[2]), warn=c[3], stuck=round(c[5] - c[3], 1)) for k, c in cam.items()}   # seconds: warned before the stop, said STUCK after it
dl = re.sub(r"'(\w+)':", r'\1:', 'const DIG = ' + json.dumps(DIG, separators=(',', ':')).replace('"', "'") + ';')
NPF = SITE + '/js/next-page.js'; src = open(NPF, encoding='utf8').read(); a_, b_ = src.index('// DIG-BEGIN\n') + 13, src.index('\n// DIG-END')
if '--write' in sys.argv: open(NPF, 'w', encoding='utf8').write(src[:a_] + dl + src[b_:]); print('js/next-page.js: the numbers for the sinking wheel written')
elif src[a_:b_] != dl: sys.exit('DIFFERENT: the sinking wheel has other numbers than its reports. Run  python3 site/src/check_physics.py --write  then site/src/build.py, and read the page again')
print(f'sinking wheel: {len(NS)} depths for 2 wheels and 2 sums, 3 webcam rows, {len(bad7)} different', *bad7, sep='\n  ')
ok = ok and not bad7

# ---- 5. the page "What comes next". (words on the page, report, words or pattern in the report)
NV, LL, ONE, SET, SYS, ROVER = 'next_version/NEXT_VERSION.md', 'next_version/light_launcher/round2/ROUND2.md', 'next_version/one_scoop/ONE_SCOOP.md', 'next_version/set_before/KIT.md', 'next_version/SYSTEM_SUM.md', 'rover/ROVER_FIT.md'
WHEEL, HOUR, WHY9 = 'next_version/wheel_test/WHEEL_TEST.md', 'next_version/set_before/machine/FIRST_HOUR.md', 'next_version/which_way/README.md'
SHEET, CART, TIP, SUMS = 'next_version/set_before/TEST_SHEET.md', 'next_version/which_ground/SAND_DAY.md', 'next_version/one_scoop/NOSE.md', 'next_version/system_sum/compare.txt'
NEXT = [
    ('a quarter of the speed gives four times the time', PN + '/POINT_OF_NO_RETURN.md', 'A quarter of the speed gives four times the time'), ('stood still for good after about 3.5 turns', PN + '/POINT_OF_NO_RETURN.md', r'stopped for good after about 3\.5 turns'),
    ('push with 0.3 times its weight', PN + '/POINT_OF_NO_RETURN.md', r'a motor that can push 0\.3 times the weight'), ('made-up digging', CAM, 'with a made-up digging in laid over it'), ('no wheel sensor', CAM, 'No wheel sensor'),
    ('A rover of 3 kg can press with only 0.9 kg', HOUR, r'\*\*0\.9 kg\*\* \(3 kg rover\)'), ('46 minutes of printing', HOUR, '46 minutes, 21 g'), ('last three go into a hole knocked in first', HOUR, 'Tries 10 to 12: hole first'), ('2 of the first 3 hold 2.5 kg and then 8 of 10 more', WHY9, r'2 of the first 3, then 8 of 10 more'), ('in 15 of 100 places', WHY9, 'the ten as well in 15'), ('a small rover cannot knock one', WHY9, 'a small rover cannot knock a hole'),
    ('about 6 N there', 'report/GrappStar_Report.md', r'How hard in dry sand\? \| about 6 N'), ('even a rover of 2 kg would need 25 N', SUMS, r'today: launcher[^\n]*\n\s+0 deg turning 2 kg NO \(25 N'),
    ('0.8 kg at most', SYS, r'\*\*0\.8 kg at most\*\*'), ('For rovers up to 5 kg in sand', SYS, 'For rovers up to 5 kg on level sand'), ('A line at most 12 cm', SYS, r'\*\*12 cm at most\*\* above the sand'),
    ('55 cm above the ground', ROVER, '55 cm above the ground'), ('at about 27 N, one of 3 kg at 22', ROVER, r'\| 3 kg \| 14 \| 22 \|.*\n\| 5 kg \| 17 \| 27 \|'), ('holds 50 N in dry sand', SYS, r'\*\*50 N\*\* on level dry sand'),
    ('With locked wheels, by our sums, every machine we have drawn fails', SYS, 'With dead wheels every machine we have or have drawn fails'), ('with half as much again in reserve', SYS, 'the anchor holds 1.5 times the need'),
    ('For slowly turning wheels we guess 0.3', SYS, 'for wheels that turn slowly: 0.3 times the weight'), ('anything from 0 to 0.8', SYS, r'judgement \(0 to 0\.8\)'), ('it should hold about 30 N, and anything from 0 to 55 is possible', SYS, r'about 30 N\. The whole range is 0 to 55'),
    ('a 10 cm screw', SET, '11.5 x 100 mm'), ('0.45 kg', SYS, r'0\.45 kg \(GUESSED\)'), ('only about 4 N', SYS, 'Screw in dry sand, 4 N'), ('one printed piece of 119 g, about 260 with the coins taped on for the test', ONE, '119 g by the slicer.*about 260 g with the 120 g on the blade'), ('lift the worst case to about 71', 'next_version/scoop_tips/COINS.md', r'86 / 100 / 71 held until the cord is tight'),
    ('55 N, somewhere between 30 and 90', ONE, 'best guess 55 N, range 30 to 90 N'), ('0.87, 0.62 and 0.39 of the weight', SYS, r'now the winch is the limit \| 0\.87 / 0\.62 / 0\.39'), ('60 to 120 cm to reach its highest pull', ONE, 'between 60 and 120 cm'),
    ('held 75 N, measured', ONE, r'Rival, measured: 75 N'), ('It needs 0.5 to 0.6 m to climb out', LL, r'0\.5 to 0\.6 m are needed'), ('0.5 to 0.6 m to climb out of its own hole', SYS, r'Only out of its own hole \(0\.6 m\)'), 
    ('A second run of the AI tool found mistakes in this drawing', LL, r'An attack by another team.* found real faults'), ('The hooks are mended on paper', LL, 'Hooks did not snap in, they stopped the sled'), ('the way the line is laid is changed on paper', LL, r'straight over the peak of the scoop'),
    ('Under 8 of 10 each time, the big scoop is not printed', 'next_version/which_way/DOES_IT_DIG_IN.md', 'Fewer: do not print it'), ('Wheels blocked 4.3 kg 2.5 to 11.5', CART, r'\*\*4\.3 \(2\.5 to 11\.5\)\*\*'), ('Wheels turned slowly by a helper 1.7 kg 0.7 to 4.2', 'next_version/which_ground/SAND_DAY.md', r'1\.7 kg \(0\.7 to 4\.2\)'),
    ('more than 0.31 times the weight of this cart', 'report/GrappStar_Report.md', r'0\.31 \(5 kg\), no light anchor of ours is enough in sand'),
    ('Dragged 120 cm', CART, 'Pull 120 cm'), ('holds 2.5 kg in 8 of 10 pulls after 66 cm', FAR, 'the scoop holds 2.5 kg in 8 of 10 pulls after 66 cm'), ('under 0.35 of the weight', FAR, 'Wheel share under 0.35 in the test'), ('not the next machine to build', FAR, 'no thrown scoop as the next machine'), ('under 4.3 kg', ONE, 'under 4.3 kg in dry sand'), ('a set of about 2 kg', SYS, r'goal is 2 kg and 150 N'),
    ('a 25 cm screw and a plough of 500 g', NV, 'Print a 25 cm screw')]
page = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', open(SITE + '/next.html', encoding='utf8').read().replace('&nbsp;', ' ')))
page = page[page.index('What we test first'):page.index('Three years, if the soil agrees')]
if os.path.exists(DOCS + '/next_version/which_ground/careful.txt'): NEXT += [('are about 0.6. If that is right', 'report/HOW_HARD_SOURCES.md', r'0\.57 \(one jerk on a car that drove along\) and 0\.6 \(army rule, tracks up to the hub in mud')]
if 'Thrown scoop, 104 g' in read('NUMBERS.md'):                          # comes with helper/attack-dart; after that the condition can go
    TH = 'next_version/scoop_tips/THROWN.md'
    NEXT += [('the light scoop holds after only 12 to 17 of 100 throws', TH, r'\*\*12 to 17 of 100 throws\*\*'), ('about 10 of 100 missions would free the rover', TH, r'\*\*9 to 13\*\* free the rover'), ('it digs in 10 to 100 times of 100, we plan with 85', TH, 'in 10 to 100 of 100, we plan with 85')]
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
short, way = HELP['light']['way']
dig, slow, stop = one(r'expected throw, digging (\d+) cm', FAR, 'how the scoop digs in'), one(r'short throw, digging (\d+) cm', FAR, 'how slowly the scoop may dig in'), 100 * one(r'minus (0\.\d+) m rest', FAR, 'where the winch must stop')
if abs(hand / 1000 + motor / 1000 + battery - HELP['light']['mass']) > .006: wrong.append(f"light launcher: {hand} + {motor} g + battery is not {HELP['light']['mass']} kg")
for w in (f'{way:g} m if all goes as expected, {short:g} m after a short throw and slow digging',):
    if w not in read(LL): wrong.append(f'{LL} and {FAR} do not agree on the way: {w}')
for words in (f'{hand / 1000:.2f} kg as drawn', f'about {far:.1f} m far, somewhere between {near:g} and {wide:g}', f'The deck must be {deck:g} cm long', f'about {(hand + motor) / 1000 + battery:.2f} kg, over the goal',
              f'needs {dig:.0f} to {slow:.0f} cm to dig in', f'must stop {stop:.0f} cm before it', f'leaves the rover {way:g} m if all goes well, and {short:g} m after a short throw and slow digging'):
    if words not in page: wrong.append(f'the light launcher changed in {LL}. The page should now say: "{words}"')
# the small screw: one line of the test sheet for each push, short / long point; and which way wins, out of the newest column of the decision
R9 = [[nums(p) for p in c.replace('3+', '3').split(' / ')] for c in row(read(SHEET), '0.9 kg, by hand', SHEET)[:4]]
W9 = [nums(row(read(WHY9), n, WHY9)[k])[0] for k in (0, 2) for n in ('Screw, set before', 'Scoop, thrown after', 'Scoop, laid out', 'No machine')]
for words in (f'stops after about {R9[1][0][0]:g} cm and holds about {R9[2][0][0]:g} kg there, somewhere between {R9[2][0][1]:g} and {R9[2][0][2]:g}', f'With a longer point it is {R9[1][1][0]:g} cm and {R9[2][1][0]:g} kg',
              f'In {W9[7]:.0f} of them the answer was that no machine is worth building, in {W9[5] + W9[6]:.0f} a scoop that a person lays out by hand first, and in {W9[4]:.0f} the screw', f'On 23 December the screw was still in front, with {W9[0]:.0f}'):
    if words not in page: wrong.append(f'the screw or the decision changed in {SHEET} or {WHY9}. The page should now say: "{words}"')
# who really gets stuck: the bars and the words
whole = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', open(SITE + '/next.html', encoding='utf8').read().replace('&nbsp;', ' ')))
rows25 = {k: int(n) for n, k in re.findall(r'<li style="--n:(\d+)" data-k="(\w+)">', open(SITE + '/next.html', encoding='utf8').read())}
if rows25 != stuck25: wrong.append(f'who gets stuck: page {rows25}, report {stuck25}')
e, m_ = HELP['cases']['early']
for words, there in ((f"We read {HELP['cases']['all']} public reports", r'Who has the problem\? 25 robots that got stuck'), ('None of them fits our anchor', r'None of the 25 fits our anchor'), ('40, 104 and 470 kg', r'weigh 40 kg, 104 kg and 470 kg'),
                     ('5 machines were never recovered', r'5 of the 25 machines were lost for good'), ('Nobody in these reports asks for an anchor that is thrown', 'Nobody in these pages asks for an anchor that is thrown'), (f'would probably have helped in {e} of the 25 cases, and perhaps in {m_} more', None)):
    if words not in whole: wrong.append('not on the page: ' + words)
    if there and not re.search(there, read(CA)): wrong.append(f'not in {CA}: {there}')
if HELP['cases']['scoop'] != [0, 0] or 'A scoop like ours in none.' not in whole: wrong.append(f"the scoop would have helped in {HELP['cases']['scoop']} cases")
# the table: every box out of the system sum, and its colour
html = open(SITE + '/next.html', encoding='utf8').read()
cells = [re.findall(r'<td class="(\w)">([\w.]+)</td>', r) for r in re.findall(r'<tr>(.*?)</tr>', html[html.index('class="fit"'):], re.S)[1:4]]
def boxes(start, slope):
    out = [(q[3]) for q in LJ['limits'] if q[0].startswith(start) and q[1] == slope]
    return paint(out)
def paint(out): return [('n', 'no') if v < 0 else ('y' if v >= HELP['turning'][2] else 'o', f'{v:.2f}') for v in out]
light = lambda slope: paint([round(LI.lim(m, HELP['light']['mass'], HELP['thrown'][1], HELP['light']['line'], HELP['light']['winch'], slope)[0], 2) for m in SY.ROV])   # the 3.0 m launcher: the report's own sum with its new mass
for got, right in zip(cells, (boxes('today', 0), light(0), light(15)), strict=True):
    if got != right: wrong.append(f'table: page {got}, report {right}')
print(f'What comes next: {len(NEXT)} sentences, 12 cells of the table and 10 other numbers compared with the reports, {len(wrong)} different', *wrong, sep='\n  ')
ok = ok and not wrong
# ---- 8. the open data page: every line and every figure against the project's own lists; the page's own reader against Python's
import html as H_, tables as TB  # noqa: E402
bad8, pg, DP = [], open(SITE + '/data.html', encoding='utf8').read(), 'file://' + SITE + '/js/csv.js'
raw = {n: H_.unescape(re.search(rf'id="raw-{n}"[^>]*>\n(.*?)</textarea>', pg, re.S)[1]) for n in TB.SOURCES}
seen = json.loads(subprocess.run(['node', '--input-type=module', '-e', f'import {{readCSV}} from "{DP}"; let t = ""; for await (const c of process.stdin) t += c; console.log(JSON.stringify(Object.values(JSON.parse(t)).map(readCSV)))'], input=json.dumps(raw), capture_output=True, text=True, check=True).stdout)
cs = lambda f: list(csv8.DictReader(open(DOCS + '/' + f, encoding='utf8', newline='')))
import csv as csv8  # noqa: E402
S1, S2, S3, S4 = cs('next_version/who_gets_stuck/cases.csv'), cs('next_version/who_gets_stuck/what_would_help/helps.csv'), cs('report/paper/anchors_table.csv'), cs('report/pull_to_weight/pull_to_weight.csv')
for (n, text), rows, src in zip(raw.items(), seen, (S1, S3, S4), strict=True):
    if text != open(f'{SITE}/data/{n}.csv', encoding='utf8').read(): bad8.append(f'{n}: the text in the page is not the file')
    if len(rows) != len(src) or any(q[k] != v for q, r in zip(rows, src) for k, v in r.items()): bad8.append(f'{n}: the file is not the list of the project, run build.py')
for q, r in zip(seen[0], S2, strict=True):
    if any(q['ours: ' + k] != v for k, v in r.items() if k not in ('no', 'who', 'ground_group', 'mass_group')): bad8.append(f'case {r["no"]}: our judgement differs')
flat = lambda t: re.sub(r'\s+', ' ', H_.unescape(re.sub(r'<[^>]+>', ' ', t)))
def body8(i):
    m = re.search(rf'<tbody id="{i}"(.*?)</tbody>', pg, re.S)
    if not m: bad8.append('no line ' + i); return '', ''
    return m[1], flat(m[1])
for r, h in zip(S1, S2):
    t, w = body8('case-' + r['no'])
    if any(x not in w for x in (r['who'], r['what_happened'], r['ground'], r['cost'], r['how_free'], r['place_in_source'], h['why'])) or any(H_.escape(u) not in t for u in r['link'].split(' ; ')) or f'data-ground="{r["ground_group"]}"' not in t or f'data-end="{r["freed_group"]}"' not in t: bad8.append(f'case {r["no"]} is not on the page as in the list')
    kg = re.search(r'data-kg="([^"]*)"', t)[1]
    if (kg == '') != ('not stated' in r['mass_kg']) or not r['mass_kg'].replace('about ', '').startswith(kg): bad8.append(f'case {r["no"]}: mass {kg}, list {r["mass_kg"]}')
for i, r in enumerate(S3):
    t, w = body8(f'anchor-{i + 1}')
    d = dict(re.findall(r'data-([a-z]+)="([^"]*)"', t))
    if any(x not in w for x in (r['name'], r['soil'], r['mass_as_printed'], r['note'].rstrip('.'))) or float(d['kg']) != float(r['own_mass_kg']) or float(d['force']) != float(r['force_N']) or d['state'] != r['state'] or (r['state'] == 'measured' and H_.escape(r['link']) not in t): bad8.append(f'{r["name"]} is not on the page as in the list')
for r in S4:
    t, w = body8('pull-' + r['no'])
    want = [r[k] for k in ('name', 'share', 'share_as_printed', 'soil', 'depth_as_printed', 'mass_as_printed', 'how_measured', 'who', 'place_in_source', 'wheels')] + [r['note'].rstrip('.')] + ([f"{r['low_share']} to {r['high_share']}"] if r['low_share'] else [])
    if any(x and x not in w for x in want) or any(H_.escape(u) not in t for u in r['link'].split(' ; ')) or f'data-state="{r["state"]}"' not in t or f'data-stuck="{r["stuck"]}"' not in t: bad8.append(f'pull {r["no"]} is not on the page as in the list')
for w in (f'{len(S4)} lines, {sum(r["state"] == "measured" for r in S4)} of them measured', 'A collection, not a survey. None of it is from us, and none is a small dug in rover.', f'{sum(r["stuck"] == "yes" for r in S4)} are about something that was stuck'):
    if w not in flat(pg): bad8.append('not on the data page: ' + w)
n8 = [len(S1), sum(r['state'] == 'measured' for r in S3), sum(r['freed_group'].startswith('never') for r in S1), sum('not stated' in r['mass_kg'] for r in S1)]
for w in (f'{n8[0]} public reports of robots that got stuck, and {n8[1]} anchors that somebody', f'{n8[2]} of the {n8[0]} were never recovered', f'{n8[3]} reports give no mass', 'A tent stake of 14 g held 243 N in loam, a thrown plough of 250 g held 75 N'):
    if w not in flat(pg) + pg: bad8.append('not on the data page: ' + w)
g8 = {k: sum(r['ground_group'].startswith(k) for r in S1) for k in ('loose', 'hard', 'mud')}
if f'We read {n8[0]} public reports of stuck robots. Only {g8["loose"]} of them were in loose soil. {g8["hard"]} were caught on hard things like rails, pipes and rubble, and {g8["mud"]} were in mud' not in flat(open(SITE + '/why.html', encoding='utf8').read()): bad8.append('why.html counts the stuck robots in another way')
if len(re.findall('<tbody ', pg)) != len(S1) + len(S3) + len(S4): bad8.append('the page has another number of lines')
# "Try it": the page has the numbers and the sum of the project's own page, and its words for a browser without JavaScript say the same for 3 kg, 4 smooth wheels of 10 x 5 cm, sunk to their middle in dry sand
own = re.search(r'const D = .*?(?=if \(typeof document)', read('next_version/which_way/anchor_page/WILL_AN_ANCHOR_HELP.html'), re.S)[0].strip()
if own not in open(SITE + '/js/data-anchor.js', encoding='utf8').read(): bad8.append('js/data-anchor.js is not the sum of WILL_AN_ANCHOR_HELP.html any more, run build.py')
plain = json.loads(subprocess.run(['node', '--input-type=module', '-e', f'import {{answer}} from "file://{SITE}/js/data-anchor.js"; const w = answer(3, 4, 100, 50, false, "half", "dry").ways; console.log(JSON.stringify(Object.fromEntries(Object.entries(w).map(([k, v]) => [k, v.says]))))'], capture_output=True, text=True, check=True).stdout)
t8 = open(SITE + '/try.html', encoding='utf8').read(); t8 = flat(t8[t8.index('id="plain"'):t8.index('More numbers are on')])
if plain != dict(friend='yes', ribs='open', scoop='open', screw='open', stick='open', dart='open') or 'Then no machine is needed' not in t8 or 'No anchor of ours is clearly enough. Whether the scoop, the screw, the stick or our dart would do it, nobody knows.' not in t8: bad8.append(f'Try it without JavaScript: the sum says {plain}')
print(f'open data: {len(S1)} robots, {len(S3)} anchors, {len(S4)} pulls, the three files and the plain answer of Try it, {len(bad8)} different', *bad8, sep='\n  ')
ok = ok and not bad8
# ---- 9. "Where would it be a yes?" on the page Why: the shares, the gravity and the holds of docs/report/where_is_it_a_yes/map.py, and what WHAT_IS_IT_FOR.md counts
sys.path.insert(0, DOCS + '/report/where_is_it_a_yes')
import map as MP  # noqa: E402
line9 = 'const YES = ' + f"{{ share: {json.dumps([int(x) if x == int(x) else x for x in MP.TURN])}, gravity: {{ {', '.join(f'{w}: {g}' for w, g in MP.G.items())} }}, dart: {{ {', '.join(f'{w}: {h[0]}' for w, h in MP.HOLD['our dart'].items())} }} }};"
bad9 = [] if line9 in open(SITE + '/js/why-page.js', encoding='utf8').read() else [f'js/why-page.js must say: {line9}']
if '**The count: nine times no, once not needed, twice it cannot be told. In none would our pull clearly have mattered.**' not in read('report/WHAT_IS_IT_FOR.md'): bad9.append('WHAT_IS_IT_FOR.md counts in another way')
if 'Nine times no. Once it was not needed. Twice nobody can tell.' not in flat(open(SITE + '/why.html', encoding='utf8').read()): bad9.append('why.html does not give the count of the twelve machines')
if not math.isclose(MP.limit(40, 9.81, 0, 2, True), 40 / 9.81 / MP.TURN[2], rel_tol=1e-6): bad9.append('map.py works in another way')
hard, tryp = read('report/HOW_HARD_TO_PULL.md'), flat(open(SITE + '/try.html', encoding='utf8').read())
if not re.search(r'\*\*1\.5 kg\*\*, careful \*\*3 kg\*\* \| 0 to 4 kg', hard) or not re.search(r'\*\*6\.5 kg\*\* \| 2\.5 to 11\.5 kg', hard): bad9.append('HOW_HARD_TO_PULL.md has other numbers now, look at the top of try.html')
if 'about 1.5 kg on a luggage scale, careful 3 kg.' not in tryp or 'A guess, nobody we found has measured it.' not in tryp: bad9.append('try.html does not say the first answer of HOW_HARD_TO_PULL.md')
if '**On paper the stake wins in damp sand and in soil, clearly. In dry sand it does not: there it is about level with our light scoop' not in read('report/STAKE.md') or 'clearly wins on paper in damp sand and in soil. In dry sand it is about level with our light scoop.' not in flat(open(SITE + '/why.html', encoding='utf8').read()): bad9.append('STAKE.md and why.html do not say the same about the stake')
print(f'where would it be a yes, and how hard must I pull: {len(bad9)} different', *bad9, sep='\n  ')
ok = ok and not bad9
print('all agree' if ok else 'DIFFERENT')
sys.exit(not ok)
