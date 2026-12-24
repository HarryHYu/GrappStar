"""The student's January, played on paper: all tests by today's rules, with a hidden truth, rain, broken pieces and skipped mornings.   python january.py > january.txt   (about half a minute, fixed seeds)

One month = one garden, one sand, one 3 kg rover. The truth is drawn first and nobody sees it. Then the tests are done by the rules of their sheets, and every answer is held against the truth.
The truths of screw, scoop and wheels are the ones of WHICH_WAY (today.py). For each truth there is a chance of WRONG = 1 in 4 that it does NOT come from our guess but from a pot where we are badly wrong.
100 blocks of 1,000 months. Every share is of 100 months. Nothing here is measured, and every number in P is a guess of ours (G) or copied from a sheet (S)."""
import itertools, json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../report/paper/garden_pulls")]
from today import today; from places import COL; import two_steps as TS
g = 9.81; ln = np.log
P = dict(
    wrong=(.25, 'G', 'chance, for each truth alone, that we are badly wrong'), mornings=(8, 'G', 'mornings that are planned in January'), rain=(.25, 'G', 'a planned morning is lost by rain, garden and drill'), rain_sand=(.35, 'G', 'the same for the sand: it must be dry, and no wind'), skip=(.10, 'G', 'nobody has time or wants to'),
    broke=(.07, 'G', 'something breaks and there is no spare: a garden morning stops after 3 rounds'), short=(.10, 'G', 'a sand morning ends with fewer than 5 rounds: no answer, do it again'), scoop_broke=(.10, 'G', 'the scoop breaks on sand morning 2: do it again'),
    hand=(.25, 'G', 'one try of the drill against the next, log'), flat=(1.2, 'G', 'the flat drill needs so much more push'), one_cm=(.55, 'G', 'push for 1 cm / push for 2 cm'), pull=(.30, 'G', 'one pull against the next, screw and sand, log'), day=(.15, 'G', 'one day against another, screw, log'), site=(.20, 'G', 'the sand of the test against the sand of the crossing, log'), helper=(.05, 'G', 'error of the helper who turns the wheels, share of the weight'), big=(1.7, 'S', '140 g scoop / 104 g scoop'))
HOURS = dict(drill=.5, hour=1., bed=.5, ten=1., garden1=2.75, garden2=2.75, garden3=2.75, sand1=3.35, sand2=3.5)                                    # hours of the sheets, all guessed
A, B, C, D, E, F_, G3 = ('drill', 'hour'), ('bed', 'ten'), ('garden1',), ('garden2',), ('sand1',), ('sand2',), ('garden3',)                       # what fits into one morning
CALENDAR = (A, B, C, D, E, F_, G3); SANDFIRST = (A, B, E, F_, C, D, G3); LATE = (A, E, F_, B, C, D, G3)
ASK = ('drill', 'screw', 'thread', 'wheels', 'turned', 'scoop')
NAME = dict(drill='Does the drill get in? (plan YES, HALF or NO)', screw='Can a 3 kg rover set the small screw?', thread='Does the thread count? (garden)', wheels='Do free wheels help? (sand 1)', turned='Do turned wheels need under half of the weight? (sand 1)', scoop='Does the scoop hold more than the locked cart needs? (sand 2)', machine='Which machine, or none? (all together)')
YES, NO, MID, OPEN = 1, 2, 3, 0

def truth(n, seed, wrong=None, **kw):
    """the hidden month. wrong: 0 = all our guesses hold, 1 = we are badly wrong everywhere"""
    r = np.random.default_rng(seed); v = {k: x[0] for k, x in P.items()}; v['wrong'] = v['wrong'] if wrong is None else wrong; v.update(kw); z = lambda s=1., *m: s * r.standard_normal((n, *m)); bad = lambda: r.random(n) < v['wrong']; two = lambda a, b: np.where(r.random(n) < .5, a, b); t = {}
    w = today(n, seed + 1, kg=3, push='hand 0.9'); hold = w['T'][:, COL(68, 'hand 0.9') + 2] / g; own = w['T'][:, COL(68, 3) + 2] / g; x = np.where(bad(), two(.3, 3.), 1.); t['hold'], own = hold * x, own * x
    a = r.random(n) < .5; need = np.exp(np.where(a, 5.53, 4.73) + z(.935)); b = bad(); c = r.integers(0, 3, n); t['need'] = np.where(b & (c == 0), need * 8, np.where(b & (c == 1), need / 8, need)); t['byhand'] = b & (c == 2); t['bed'] = np.where(a, .37, .29)       # g of push for 2 cm: gives 29 and 62 of 100 gardens at 150 g, and 70 and 95 in a dug bed, as in EXPECT.md
    q = r.choice([TS.THICK, TS.THICK ** .5, 1.], n); t['q'] = np.where(bad(), two(1.8, .8), q); t['sd'] = r.choice([.2, .28, .4], n) * np.where(bad(), 1.5, 1.)
    L = 1.05 * np.exp(z(.25)); F = np.minimum(w['free'], L); b = bad(); F = np.where(b, two(L, F * .35), F); Dr = np.minimum(np.where(bad(), two(w['driven'] * 2, w['driven'] * .3), w['driven']), L); t['locked'], t['free'], t['driven'] = L, F, Dr
    S = np.where(bad(), two(3., w['scoop'] * 2), w['scoop']) / g; t['scoop'] = S; site = np.exp(z(v['site'])); t['Fs'], t['Ds'], t['Ls'] = F * site, Dr * site, L * site; t['Ss'] = S * v['big'] * np.exp(z(v['site']))
    t['reserve_screw'] = np.minimum(own, 21 / g) / (Dr * 3.45); t['reserve_scoop'] = np.minimum(S, 30 / g) / (Dr * 3.87); t['v'], t['r'], t['z'], t['n'] = v, r, z, n; return t

def tests(t):
    """what every test would say, if it is done. YES, NO, MID (the sheet has an answer in the middle) or OPEN"""
    v, r, z, n = t['v'], t['r'], t['z'], t['n']; o = {}
    # the drill: 2 of 3 at 45 degrees and 2 of 3 flat, more than the wrong way. NO only when 1 kg stays under 1 cm, also in the bed
    into = lambda push, need, k: push * np.exp(z(v['hand'], k)) >= need[:, None]; N = t['need']; first = (into(150, N, 3).sum(1) >= 2) & (into(150, N * v['flat'], 3).sum(1) >= 2) & ~t['byhand']; kilo = into(1000, N * v['one_cm'], 3).any(1); bed = into(1000, N * v['one_cm'] * t['bed'], 3).any(1); again = (into(150, N, 10).sum(1) >= 5) & (into(150, N * v['flat'], 10).sum(1) >= 5)
    o['drill'] = np.where(first, YES, np.where(kilo, MID, OPEN)); o['drill+bed'] = np.where(first & again, YES, np.where(first | kilo | bed, MID, NO))
    T = np.where((N * v['flat'] <= 150) & ~t['byhand'], YES, np.where(N * v['one_cm'] * np.minimum(t['bed'], 1) > 1000, NO, MID)); t['T_drill'] = T
    # the small screw: 2 of 3 hold 2.5 kg, then 8 of 10. Most between 1.5 and 2.5: the sheet waits for the wheels
    h = t['hold'][:, None]; x = np.minimum(h * np.exp(z(v['pull'], 3)), 3); k = (x >= 2.5).sum(1); mid = ((x >= 1.5) & (x < 2.5)).sum(1) >= 2; low = (x < 1.5).sum(1) >= 2; y = (h * np.exp(z(v['pull'], 10) + z(v['day'], 1)) >= 2.5).sum(1)
    o['hour'] = np.where(k >= 2, MID, np.where(low, NO, OPEN)); o['hour+ten'] = np.where(k >= 2, np.where(y >= 8, YES, NO), o['hour']); o['needs ten'] = k >= 2; t['T_screw_hold'] = np.where(t['hold'] >= 2.5, YES, NO)
    # the garden: 97 % range after the rounds of two mornings, half way rule, eight more rounds
    x = z(1., 20, 3) * t['sd'][:, None, None]; x[:, :, 0] += ln(TS.THICK); x[:, :, 1] += ln(t['q'])[:, None]; d = x[:, :, 1:2] - x[:, :, [0, 2]]
    def look(c):
        m = d[:, c]; k = len(c); w = TS.t_mark(k) * m.std(1, ddof=1) / k ** .5; m = m.mean(1); less, more = -m[:, 0] / w[:, 0], m[:, 1] / w[:, 1]; return np.where((less > 1) & (more > 1), MID, np.where(more > 1, YES, np.where(less > 1, NO, OPEN))), np.maximum(less, more)
    for k in (6, 9, 12): o['garden', k], near = look(list(range(k))); o['half', k] = (o['garden', k] == OPEN) & (near >= TS.HALF); o['garden', k, 3] = look(list(range(k)) + list(range(12, 20)))[0]
    # sand morning 1: 6 rounds, 5 of them over 1 and the middle one 1.5 or more = yes. Morning 2: 5 rounds, all over 1. 2 or fewer over 1 = no
    p = lambda m, k=6: 5 * m[:, None] * np.exp(z(v['pull'], k)); verdict = lambda a, b: (lambda q: np.where(((q > 1).sum(1) >= 5) & (np.median(q, 1) >= 1.5), YES, np.where((q > 1).sum(1) <= 2, NO, OPEN)))(a / b)
    Lo, Fr, Tu = p(t['Ls']), p(t['Fs']), np.maximum(p(t['Ds']) + 5 * z(v['helper'])[:, None], 0); o['wheels'] = verdict(Lo, Fr); m = np.median(Tu, 1); o['turned'] = np.where(m < 2.1, YES, np.where(m > 2.9, NO, OPEN)); o['freepull'] = np.median(Fr, 1)
    Sc = np.minimum(t['Ss'][:, None] * np.exp(z(v['pull'], 5)), 7); o['scoop'] = verdict(Sc, p(t['Ls'], 5)); o['scoop kg'] = Sc.mean(1); return o

def right(t, k, a):
    """is this clear answer true?"""
    q = t['q']
    if k == 'drill': return a == t['T_drill']
    if k == 'screw': return a == t['T_screw_hold']
    if k == 'thread': up, down = q > 1.001, q < TS.THICK * .999; return np.where(a == YES, up, np.where(a == NO, down, up & down))
    if k == 'wheels': T = t['Ls'] / t['Fs'] >= 1.2                                       # the mark of the wheel test sheet: under 1.2 turning does not help much
    if k == 'turned': T = t['Ds'] < .5
    if k == 'scoop': T = t['Ss'] > 5 * t['Ls']
    return np.where(a == YES, T, ~T)

HOME, TRIP = .15, .40                                                              # G: a planned morning at home / a planned trip to the sand does not happen, for whatever reason
BOTH = ((HOME, (A,)), (HOME, (A, B)), (HOME, (C, D)), (HOME, (C, D)), (TRIP, (E,)))                                    # calendar for both competitions: drill and first hour, 26 or 27 Dec, garden 28 and 29 Dec, sand morning 1 on 10 Jan
DIAMOND = BOTH[:4] + ((TRIP, (E,)), (TRIP, (E, F_)))                                                                  # only Diamond: sand on 2 or 3 Jan, and on 9 or 10 Jan. Two days to choose from count as one trip
def play(t, o, plan=CALENDAR, mornings=None, drop=(), smart=False, dates=None):
    """the month. plan = what is done on which morning, in this order. A lost morning is lost, the next one takes the same job. smart: is it too wet for the sand, the next garden job is done instead. dates: a real calendar instead, for each morning (chance that it fails, jobs in the order in which they are taken)"""
    v, n = t['v'], t['n']; r = np.random.default_rng(77); M = v['mornings'] if mornings is None else mornings; plan = [tuple(j for j in m if j not in drop) for m in plan]; plan = [m for m in plan if m]; done = {j: np.zeros(n, bool) for j in HOURS}; rounds = np.zeros((n, 2), int); hours = np.zeros(n); used = np.zeros(n, int)
    def wanted(m):
        w = np.zeros(n, bool)
        for j in m:
            if j == 'ten': w |= o['needs ten'] & done['hour'] & ~done['ten']
            elif j == 'garden3': k = rounds.sum(1); half = np.select([k == c for c in (6, 9, 12)], [o['half', c] for c in (6, 9, 12)], False); w |= done['garden2'] & half & ~done['garden3']
            elif j == 'garden2': w |= done['garden1'] & ~done['garden2']
            else: w |= ~done[j]
        return w
    for day in range(len(dates) if dates else M):
        if dates: v = dict(v, skip=0., rain=dates[day][0], rain_sand=dates[day][0]); plan = dates[day][1]
        lost, wet = r.random(n) < v['skip'], r.random(n); trouble = r.random(n); free = ~lost
        for m in plan:
            go = free & wanted(m); sand = m[0].startswith('sand'); dry = wet >= (v['rain_sand'] if sand else v['rain']); ok = go & dry
            free &= ~(ok if smart else go)                                                  # the morning is used up, or lost to the rain
            used += ok
            for j in m:
                if j == 'ten': k = ok & o['needs ten'] & done['hour']
                else: k = ok
                hours += k * HOURS[j]
                if j == 'garden1': rounds[k, 0] = np.where(trouble[k] < v['broke'], 3, 6)
                if j == 'garden2': rounds[k, 1] = np.where(trouble[k] < v['broke'], 3, 6)
                if j == 'sand1': k = k & (trouble >= v['short'])
                if j == 'sand2': k = k & (trouble >= v['short'] + v['scoop_broke'])
                done[j] |= k
    a = {}; a['drill'] = np.where(done['drill'], np.where(done['bed'], o['drill+bed'], o['drill']), OPEN); s = np.where(done['hour'], np.where(done['ten'], o['hour+ten'], o['hour']), OPEN); a['screw'] = np.where(s == MID, OPEN, s)
    k = rounds.sum(1); one = np.select([k == c for c in (6, 9, 12)], [o['garden', c] for c in (6, 9, 12)], OPEN); two = np.select([k == c for c in (6, 9, 12)], [o['garden', c, 3] for c in (6, 9, 12)], OPEN); a['thread'] = np.where(done['garden2'], np.where(done['garden3'], two, one), OPEN)
    a['wheels'] = np.where(done['sand1'], o['wheels'], OPEN); a['turned'] = np.where(done['sand1'], o['turned'], OPEN); a['scoop'] = np.where(done['sand2'], o['scoop'], OPEN)
    # the big question, by the rule of WHICH_WAY: wheels too hard = none. Else a screw that passed, else a scoop that held 4.3 kg, else none. A test that is missing or in the middle leaves it open
    hard = (a['turned'] == NO) & (o['freepull'] > 2.45); easy = done['sand1'] & ((a['turned'] == YES) | (o['freepull'] <= 2.45)); sc = np.where(done['sand2'], np.where(o['scoop kg'] >= 4.3, YES, NO), OPEN); b = np.zeros(n, int)
    b = np.where(hard, 9, b); b = np.where(easy & (a['screw'] == YES), 1, b); b = np.where(easy & (a['screw'] == NO) & (sc == YES), 2, b); b = np.where((a['screw'] == NO) & (sc == NO), 9, b); a['machine'] = b; return a, hours, used, done

def judge(t, a):
    """share of months: clear and right, clear and wrong, no clear answer. For the machine: 'build it' is wrong when it does not even hold what the rover needs, 'none' is wrong when one of them holds 1.5 times the need"""
    J = {}
    for k in ASK: c = a[k] != OPEN; y = right(t, k, a[k]); J[k] = (c & y, c & ~y)
    b = a['machine']; y = np.where(b == 1, t['reserve_screw'] >= 1, np.where(b == 2, t['reserve_scoop'] >= 1, (t['reserve_screw'] < 1.5) & (t['reserve_scoop'] < 1.5))); J['machine'] = ((b > 0) & y, (b > 0) & ~y); return J
def bits(T, o):
    """how much of the doubt about T an answer takes away, 0 to 1"""
    J = np.histogram2d(T, o, bins=(np.arange(T.max() + 2) - .5, np.arange(o.max() + 2) - .5))[0] / len(T); a, b = J.sum(1, keepdims=True), J.sum(0, keepdims=True); k = J > 0; h = a[a > 0]; return float((J[k] * np.log2(J[k] / (a * b)[k])).sum() / -(h * np.log2(h)).sum())
pc = lambda x: 100 * float(np.mean(x))
def months(t, o, **kw):
    a, h, u, d = play(t, o, **kw); J = judge(t, a); R = sum(J[k][0].astype(int) for k in ASK); W = sum(J[k][1].astype(int) for k in ASK); return dict(J={k: (pc(v[0]), pc(v[1])) for k, v in J.items()}, right=float(R.mean()), wrong=float(W.mean()), none=pc(R + W == 0), any_wrong=pc(W > 0), hours=float(h.mean()), mornings=float(u.mean()), block=(R, W, J), done={k: pc(v) for k, v in d.items()})
def show(m, head):
    print(f"\n{head}\n   {'':64s} right  wrong  no clear answer"); [print(f"   {NAME[k]:64s} {a:4.0f}   {b:4.0f}   {100 - a - b:4.0f}") for k, (a, b) in m['J'].items()]
    print(f"   Of the first six questions: {m['right']:.1f} clear and right, {m['wrong']:.2f} clear and wrong. No clear answer to any of the six: {m['none']:.0f}. At least one wrong one: {m['any_wrong']:.0f}. Outside {m['hours']:.0f} h on {m['mornings']:.1f} mornings")
if __name__ == '__main__':
    n = 100000; out = {}; [print(f'{k:12s} {v[0]:<6g} {v[1]}  {v[2]}') for k, v in P.items()]; t = truth(n, 11); o = tests(t); m = months(t, o); show(m, 'JANUARY AS IT IS PLANNED, 8 mornings, order of the calendar'); out['base'] = m
    print(f"   Two months in a row differ. In blocks of 1,000 months the shares move by about {np.std([100 * m['block'][2]['machine'][0][i:i + 1000].mean() for i in range(0, n, 1000)]):.1f}.   Done: " + ', '.join(f'{k} {v:.0f}' for k, v in m['done'].items()))
    s = months(t, o, plan=SANDFIRST); show(s, 'THE SAME, SAND BEFORE GARDEN'); out['sandfirst'] = s; s = months(t, o, plan=SANDFIRST, smart=True); show(s, 'SAND BEFORE GARDEN, AND WHEN IT IS TOO WET FOR SAND THE GARDEN IS DONE'); out['smart'] = s
    for w, k in ((0., 'IF ALL OUR GUESSES HOLD'), (1., 'IF WE ARE BADLY WRONG EVERYWHERE')): q = truth(n, 21, wrong=w); s = months(q, tests(q)); show(s, k); out[f'wrong{w:g}'] = s
    print('\nONE TEST ALONE, done to its end without rain: clear and right / wrong, hours, right minus wrong for each hour | doubt about the next machine it takes away, for each hour')
    Tm = np.where(t['reserve_screw'] >= 1.5, 1, 0) + np.where(t['reserve_scoop'] >= 1.5, 2, 0); g3 = o['half', 12]; th = np.where(g3, o['garden', 12, 3], o['garden', 12]); scr = np.where(o['hour+ten'] == MID, OPEN, o['hour+ten']); tq = np.digitize(o['freepull'], (1.5, 2.45, 3.5)); sk = np.digitize(o['scoop kg'], (1, 3, 4.3, 6)); R = {}
    for k, qs, h, ob in (('drill, 3 tries a line', (('drill', o['drill']),), .5, o['drill']), ('drill, bed and ten more', (('drill', o['drill+bed']),), 1., o['drill+bed']), ('small screw, first hour only', (('screw', np.where(o['hour'] == MID, OPEN, o['hour'])),), 1., o['hour']), ('small screw, with the ten more', (('screw', scr),), 1. + o['needs ten'].mean(), o['hour'] * 4 + o['hour+ten']), ('garden, 2 mornings', (('thread', o['garden', 12]),), 5.5, o['garden', 12]), ('garden, with the 3rd when half way', (('thread', th),), 5.5 + 2.75 * g3.mean(), th), ('sand morning 1', (('wheels', o['wheels']), ('turned', o['turned'])), 3.35, o['turned'] * 4 + tq), ('sand morning 2', (('scoop', o['scoop']),), 3.5, sk)):
        a = sum(pc((x != OPEN) & right(t, q, x)) for q, x in qs); b = sum(pc((x != OPEN) & ~right(t, q, x).astype(bool)) for q, x in qs); e = 100 * bits(Tm, ob); R[k] = (a, b, h, (a - b) / h, e, e / h); print(f'   {k:36s} {a:4.0f} / {b:3.0f}   {h:4.1f} h   {(a - b) / h:5.0f}   | {e:4.1f} % in all, {e / h:4.1f} an hour')
    out['alone'] = R; out['sand1'] = {k: (pc((o[k] != OPEN) & right(t, k, o[k])), pc((o[k] != OPEN) & ~right(t, k, o[k]))) for k in ('wheels', 'turned')}; print('   sand morning 1 in two parts: ' + ', '.join(f'{k} {a:.0f} / {b:.0f}' for k, (a, b) in out['sand1'].items()))
    print('\nLEAVE ONE OUT: 8 mornings, order of the calendar | sand before garden. Change of: right answers of six, wrong ones, right machine answer, wrong machine answer, hours'); out['drop'] = {}
    for k, d in (('drill', ('drill', 'bed')), ('bed and ten more tries of the drill', ('bed',)), ('small screw', ('hour', 'ten')), ('ten more sticks of the small screw', ('ten',)), ('garden, all', ('garden1', 'garden2', 'garden3')), ('garden, third morning', ('garden3',)), ('sand morning 1', ('sand1',)), ('sand morning 2', ('sand2',))):
        v = []
        for plan in (CALENDAR, SANDFIRST): a, b = months(t, o, plan=plan), months(t, o, plan=plan, drop=d); v.append((b['right'] - a['right'], b['wrong'] - a['wrong'], b['J']['machine'][0] - a['J']['machine'][0], b['J']['machine'][1] - a['J']['machine'][1], b['hours'] - a['hours']))
        out['drop'][k] = v; print(f'   without {k:36s} ' + '  |  '.join(f'{x[0]:+.2f} {x[1]:+.2f}  {x[2]:+3.0f} {x[3]:+3.0f}  {x[4]:+.1f} h' for x in v))
    print('\nONLY THREE MORNINGS ARE FREE (rain still takes some of them)'); a = months(t, o, mornings=3); show(a, 'three mornings, order of the calendar'); out['three'] = a; best = []
    for c in itertools.permutations(CALENDAR[:6], 3):
        if D in c and C not in c[:c.index(D)]: continue                                    # no second garden morning without a first one
        x = months(t, o, plan=c + tuple(m for m in SANDFIRST if m not in c), mornings=3); best.append((x['right'] - x['wrong'], x['J']['machine'][0] - x['J']['machine'][1], c, x))
    for i, w in ((0, 'most right minus wrong answers'), (1, 'most right minus wrong machine answers')):
        x = max(best, key=lambda q: q[i]); show(x[3], f"three mornings, {w}: " + ', then '.join(' + '.join(m) for m in x[2])); out[f'three_best{i}'] = x[3]; out[f'three_plan{i}'] = x[2]
    print('\nWHAT THE WRONG MACHINE ANSWERS ARE, sand before garden: of 100 months'); a = play(t, o, plan=SANDFIRST)[0]; b = a['machine']; out['kinds'] = K = {k: (pc(b == c), pc((b == c) & ~judge(t, a)['machine'][0])) for k, c in (('screw', 1), ('scoop', 2), ('none', 9), ('open', 0))}; [print(f'   {k:6s} said {x:3.0f}' + (f', wrong {y:3.0f}' if k != 'open' else '')) for k, (x, y) in K.items()]
    print('\nTHE BEST ORDER FOR 8 MORNINGS, of all 360 (20,000 months): right machine minus wrong | right minus wrong of the six'); ts = truth(20000, 12); os_ = tests(ts); L = []
    for c in itertools.permutations(CALENDAR[:6]):
        if c.index(C) > c.index(D): continue
        x = months(ts, os_, plan=c + (G3,)); L.append((x['J']['machine'][0] - x['J']['machine'][1], x['right'] - x['wrong'], c))
    word = lambda c: ', '.join('+'.join(m) for m in c); out['orders'] = {}
    for k, key in (('machine', lambda x: (round(x[0]), x[1])), ('six', lambda x: x[1]), ('worst for the machine', lambda x: -x[0])): x = max(L, key=key); out['orders'][k] = (x[0], x[1], word(x[2])); print(f'   best for {k}: {x[0]:.0f} | {x[1]:.2f}: {word(x[2])}' if k[0] != 'w' else f'   {k}: {x[0]:.0f} | {x[1]:.2f}: {word(x[2])}')
    for k, c in (('calendar', CALENDAR), ('sand before garden', SANDFIRST), ('sand first, extra tries last', LATE)): x = months(t, o, plan=c); out['orders'][k] = (*x['J']['machine'], x['right'], x['wrong']); print(f"   {k}: machine {x['J']['machine'][0]:.0f} right {x['J']['machine'][1]:.0f} wrong, six {x['right']:.1f} right {x['wrong']:.2f} wrong")
    print('\nIF ONE OF OUR GUESSES IS WRONG: right / wrong machine answers, right answers of six (calendar | sand before garden)'); out['sens'] = {}
    for k, kw in (('as it is', {}), ('no rain at all', dict(rain=0., rain_sand=0.)), ('rain takes half of the mornings', dict(rain=.5, rain_sand=.6)), ('nobody ever skips', dict(skip=0.)), ('3 of 10 mornings skipped', dict(skip=.3)), ('pulls scatter by 20 %', dict(pull=.2)), ('pulls scatter by 45 %', dict(pull=.45)), ('sand differs twice as much from place to place', dict(site=.4)), ('sand mornings fail twice as often', dict(short=.2, scoop_broke=.2)), ('badly wrong in half of all truths', dict(wrong=.5))):
        kw = dict(kw); w = kw.pop('wrong', None); q = truth(50000, 31, wrong=w, **kw); u = tests(q); v = [months(q, u, plan=p) for p in (CALENDAR, SANDFIRST)]; out['sens'][k] = [(*x['J']['machine'], x['right']) for x in v]; print(f'   {k:48s} ' + '  |  '.join(f'{x[0]:3.0f} / {x[1]:2.0f}  {x[2]:.1f}' for x in out['sens'][k]))
    print('\nTHE TWO REAL CALENDARS (15 of 100 mornings at home fail, 40 of 100 trips to the sand)'); out['calendars'] = {}
    for k, d in (('both competitions, one sand morning on 10 January', BOTH), ('only Diamond, sand on 2 or 3 and on 9 or 10 January', DIAMOND)): x = months(t, o, dates=d); out['calendars'][k.split(',')[0]] = x; show(x, k)
    print('\nHOW MANY MORNINGS: right answers of six, wrong, right machine, wrong machine (calendar | sand before garden)'); out['many'] = {}
    for k in (2, 3, 4, 5, 6, 8, 10, 12): v = [months(t, o, plan=p, mornings=k) for p in (CALENDAR, SANDFIRST)]; out['many'][k] = [(x['right'], x['wrong'], *x['J']['machine']) for x in v]; print(f'   {k:2d} mornings: ' + '  |  '.join(f'{x[0]:.1f} {x[1]:.2f}  {x[2]:3.0f} {x[3]:3.0f}' for x in out['many'][k]))
    clean = lambda x: {k: clean(v) for k, v in x.items() if k != 'block'} if isinstance(x, dict) else x; json.dump(clean(out), open(os.path.join(H, 'january.json'), 'w'), indent=0)
