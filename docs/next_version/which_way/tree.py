"""Is there one machine worth building, or none? Decision tree with measured gates as a small Monte Carlo. python tree.py
"Worth building" = it frees a 3 kg rover, dug in on LEVEL ground, wheels turning: hold and winch at least the need. The gates ask for 1.5 times.
SECOND VERSION. The first (first_run.txt, inputs and gates fixed in 9fe19918) said "none" in 70 % of the cases, although by the same guesses one machine is strong enough in 89 %:
its gate judged FREELY turning wheels, a rover DRIVES them. Changed after seeing that: a step "wheels turned by hand" on the same sand day, and the table no longer closes the wheel door. Inputs unchanged,
one added: garden_right. THIRD: the table evening is out of the main tree, because the tree with it takes longer and is wrong more often (line TREE).
Label of every input: M measured by others, P published / calculated by a team in this repository, G guessed here."""
import math, sys, json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N = 200000; G = 9.81; ln = math.log
IN = dict(
    drill_ok=(.50, 'G', 'chance of a yes in settled soil at 150 g (SOIL_SECOND_OPINION: 50 %, 5 to 85)'),
    free=(.55, 'G', 'pull with freely turning wheels / weight, middle (WHEEL_TEST, 5 kg cart; 90 % between 0.27 and 1.1)'), free_sd=(.42, 'G', 'its spread, natural log'),
    driven=((.3, 1.), 'G', 'driven wheels need this part of what free ones need, all equally likely'),
    model=(.35, 'G', 'error when the small cart stands for the big one, log'), site=(.20, 'G', 'one sand against another, log'), pull=(.30, 'G', 'one pull against the next, log'),
    kind=(.55, 'G', 'chance that the kind sums are right for the small screw (KIT, reached.txt) and not the harsh one'),
    screw_kind=(60., 'P', 'N, middle hold at the depth reached, kind sums 52 to 95'), screw_harsh=(15., 'P', 'N, the same, harsh sum 7 to 30'), screw_sd=(.40, 'G', 'spread, log'),
    skate=(.15, 'P', 'share of simulated sands in which the 104 g scoop never holds (10 and 18 of 100)'), scoop=(30., 'P', 'N, 104 g scoop after 66 cm (36 and 25)'), scoop_sd=(.40, 'G', 'spread, log'),
    big=(1.7, 'P', '140 g scoop of the sand day / the 104 g one (55/36 and 48/25)'), table_right=(.80, 'G', 'chance that the small scoop at the table does the same as the big one: digs or slides'),
    letter=(.50, 'G', 'chance that the police registry says yes'), screw_winch=(21., 'P', 'N, winch of the set, one spare motor'), launcher_winch=(30., 'P', 'N, motor still to buy'),
    hand=(.05, 'P', 'error of the helper on the sticks after the correction, share of the weight (wheel_test/turned.py: 0.2 kg of 5)'), house=(.25, 'G', 'toy or pram from home stands for the rover: other wheels, log'), garden_right=(.75, 'G', 'chance that the long screw of the garden test shows which kind of sum is right'), top_screw=(.45, 'G', 'kg on the rover'), top_scoop=(.87, 'P', 'kg on the rover'))
#         hours of the student (sheets, all guesses), print hours, grams of plastic, what
COST = dict(drill=(1.5, 0, 0, 'one drill turned in by hand, 24 tries'), screw=(1.0, 1.2, 33, 'small screw by hand, 3 pulls'), table=(3.0, 3.2, 79, 'small cart and small scoops at the table'),
            sand=(5.0, 12.4, 419, 'sand day: 5 kg cart, scoop'), turned=(1.0, 0, 0, 'same day: 8 pulls more, a second person turns the wheels'), sand_turned=(6.0, 12.4, 419, 'the same sand day and wheels turned by hand'), home=(4.5, 0, 0, 'sand day with a pram or toy from home, no scoop, no printing'), sand_cart=(4.5, 8.0, 301, 'sand day, cart only'), ten=(2.5, 3.8, 116, 'ten screws with the motor'), garden=(4.0, 3.7, 121, 'garden pulls: screw against stick'), letter=(1.0, 0, 0, 'letter, an adult sends it'))
def world(n=N, seed=7, kg=3., wheels='guess', drag=(.12, .97), own=(.09, .35), **ch):
    r = np.random.default_rng(seed); v = {k: x[0] for k, x in IN.items()}; v.update(ch); w = {}
    w['free'] = v['free']*np.exp(v['free_sd']*r.standard_normal(n)); w['driven'] = w['free']*r.uniform(*v['driven'], n)
    if wheels == 'measured':   # WHEELS_MEASURED.md: whole drag of a dug-in rover between shallow rolling and blocked, minus what turning wheels push by themselves
        u = np.random.default_rng(seed+900); o = u.uniform(*own, n); lo = np.maximum(drag[0], o); w['free'] = lo+(drag[1]-lo)*u.random(n); w['driven'] = np.maximum(w['free']-o, 1e-3)   # a stuck rover drags with more than its wheels push, otherwise it is not stuck
    if wheels == 'blocked': u = np.random.default_rng(seed+900); w['free'] = w['driven'] = u.uniform(.71, .97, n)
    if wheels == 'careful': u = np.random.default_rng(seed+900); w['driven'] = .6*np.exp(.2*u.standard_normal(n)); w['free'] = np.maximum(w['driven'], .97*u.random(n)**.5)   # 24 Dec 2026: 0.57 (a car jerked out, driver drove) and 0.6 (army rule for tracks), docs/report/PULL_TO_WEIGHT.md. Spread 0.2: G. A second look, not the main sum
    if wheels == 'dragged along': u = np.random.default_rng(seed+900); w['free'] = u.uniform(*drag, n); w['driven'] = u.uniform(.27, .37, n)
    k = r.random(n) < v['kind']; w['kind'] = k; w['screw'] = np.where(k, v['screw_kind'], v['screw_harsh'])*np.exp(v['screw_sd']*r.standard_normal(n))
    sk = r.random(n) < v['skate']; w['skate'] = sk; w['scoop'] = np.where(sk, 3., v['scoop']*np.exp(v['scoop_sd']*r.standard_normal(n))); need = lambda top: w['driven']*G*(kg+top)
    w['T_screw'] = np.minimum(w['screw'], v['screw_winch']) >= need(v['top_screw']); w['T_scoop'] = np.minimum(w['scoop'], v['launcher_winch']) >= need(v['top_scoop'])
    # what the tests show
    z = lambda sd, m=1: np.exp(sd*(r.standard_normal((n, m)) if m > 1 else r.standard_normal(n)))
    w['o_drill'] = r.binomial(10, np.clip(r.beta(1.2, 1.2, n)*v['drill_ok']*2, 0, 1))
    w['o_table'] = w['free']*z(v['model'])*z(v['pull']/8**.5); digs = (w['scoop'] > 13); same = r.random(n) < v['table_right']; w['o_dig'] = np.where(same, digs, ~digs)
    w['o_cart'] = w['free']*z(v['site'])*z(v['pull']/8**.5); w['o_turned'] = w['driven']*z(v['site'])*z(v['pull']/8**.5)+v['hand']*r.standard_normal(n); w['o_home'] = w['o_turned']*z(v['house']); w['o_scoop'] = np.median(w['scoop'][:, None]*z(v['pull'], 5), axis=1)*z(v['site'])*v['big']
    w['o_screw3'] = (w['screw'][:, None]*z(v['pull'], 3) >= 25).sum(1); w['o_screw10'] = (w['screw'][:, None]*z(v['pull'], 10) >= 25).sum(1); w['letter'] = r.random(n) < v['letter']; w['o_garden'] = w['kind'] ^ (r.random(n) > v['garden_right']); return w
GATE = dict(cart=.5, scoop=43., screw3=2, screw10=8)
def run(w, g=GATE, table=False, turned=True):
    """order: screw by hand - (table) - sand - ten screws - letter. Returns end, hours, print hours, grams"""
    n = len(w['free']); end = np.full(n, '', object); C = np.zeros((n, 3)); live = np.ones(n, bool)
    def pay(m, t): C[m] += COST[t][:3]
    pay(live, 'screw'); S = w['o_screw3'] >= g['screw3']; B = np.ones(n, bool)
    if table: pay(live, 'table'); B = w['o_dig'].copy()
    stop = live & ~S & ~B; end[stop] = 'none: no anchor holds'; live &= ~stop
    pay(live & B, 'sand'); pay(live & ~B, 'sand_cart'); hard = live & (w['o_cart'] > g['cart'])
    if turned: pay(hard, 'turned'); hard &= w['o_turned'] > g['cart']
    end[hard] = 'none: wheels too hard in sand'; live &= ~hard; B &= w['o_scoop'] >= g['scoop']
    q = live & S; pay(q, 'ten'); ok = q & (w['o_screw10'] >= g['screw10']); end[ok] = 'BUILD: screw set first'; live &= ~ok
    q = live & B; pay(q, 'letter'); end[q & w['letter']] = 'BUILD: thrown scoop'; end[q & ~w['letter']] = 'scoop holds, may not be thrown: lay it out first'; live &= ~q; end[live] = 'none: no anchor holds'; return end, C
def bits(truth, obs):
    """information in bits that an observation gives about the truth"""
    t = np.unique(truth, return_inverse=True)[1]; o = np.unique(obs, return_inverse=True)[1]; J = np.histogram2d(t, o, bins=(t.max()+1, o.max()+1))[0]/len(t); a, b = J.sum(1, keepdims=True), J.sum(0, keepdims=True); k = J > 0
    return float((J[k]*np.log2((J/(a*b))[k])).sum())
q = lambda x, n=12: np.digitize(x, np.quantile(x, np.linspace(0, 1, n+1)[1:-1]))
if __name__ == '__main__' and 'inputs' in sys.argv: [print(f'{k:16s} {str(v[0]):12s} {v[1]}  {v[2]}') for k, v in IN.items()]; sys.exit()
if __name__ == '__main__':
    w = world(); T = w['T_screw']*2+w['T_scoop']; print('TRUTH by these guesses, 3 kg, level: screw set first would do it %.0f %%, thrown scoop %.0f %%, at least one %.0f %%' % (100*w['T_screw'].mean(), 100*w['T_scoop'].mean(), 100*(T > 0).mean()))
    e, C = run(w); out = {}
    print('\nENDS'); [out.setdefault(k, (round(100*(e == k).mean(), 1), C[e == k].mean(0).round(1).tolist())) for k in sorted(set(e))]
    for k, (p, c) in sorted(out.items(), key=lambda x: -x[1][0]): print(f'  {p:5.1f} %  {k:52s} student {c[0]:4.1f} h, printer {c[1]:4.1f} h, {c[2]:3.0f} g')
    print('  mean: student %.1f h, printer %.1f h, %.0f g; hours, half of the cases between %.1f and %.1f' % (*C.mean(0), *np.percentile(C[:, 0], (25, 75)))); b1 = e == 'BUILD: screw set first'; b2 = e == 'BUILD: thrown scoop'; none = np.array([x.startswith('none') for x in e])
    print('  right when it says build: screw %.0f %%, scoop %.0f %%. Says none although one would have done it: %.0f %% of all cases' % (100*w['T_screw'][b1].mean(), 100*w['T_scoop'][b2].mean(), 100*(none & (T > 0)).mean()))
    H0 = bits(T, T); A = {'drill': w['o_drill'], 'screw': w['o_screw3'], 'table': q(w['o_table'])*2+w['o_dig'], 'sand': q(w['o_cart'], 8)*8+q(w['o_scoop'], 8), 'sand_turned': q(w['o_turned'], 8)*8+q(w['o_scoop'], 8),  'sand_cart': q(w['o_cart']), 'home': q(w['o_home']), 'ten': w['o_screw10'], 'garden': w['o_garden']*1}
    A['letter'] = w['letter']*1; print(f'\nDOUBT about which of the two works: {H0:.2f} bits. Taken away by one test alone'); I = {k: bits(T, a) for k, a in A.items()}
    for k in sorted(I, key=lambda k: -I[k]/COST[k][0]): print(f'  {COST[k][3]:45s} {100*I[k]/H0:4.0f} % of the doubt, {COST[k][0]:.1f} h, {100*I[k]/H0/COST[k][0]:4.1f} % for each hour')
    print('\nIF A GUESS IS WRONG: share of ends, screw / thrown / lay out / none | mean hours'); V = [('as it is', {}), ('kind sums right 25 %', dict(kind=.25)), ('kind sums right 80 %', dict(kind=.8)), ('free wheels 0.35', dict(free=.35)), ('free wheels 0.80', dict(free=.8)), ('scoop skates in 40 %', dict(skate=.4)), ('letter yes 20 %', dict(letter=.2)), ('letter yes 80 %', dict(letter=.8)), ('driven wheels need 0.6 to 1.0 of free', dict(driven=(.6, 1.)))]
    S = []
    for nm, kw in (('with the table evening', dict(table=True)), ('without turning by hand', dict(turned=False))): x, c = run(w, **kw); no = np.array([y.startswith('none') for y in x]); print(f'  TREE {nm}: none %.0f %%, wrongly none %.0f %%, %.1f h, %.0f g' % (100*no.mean(), 100*(no & (T > 0)).mean(), c[:, 0].mean(), c[:, 2].mean()))
    for nm, ch in V:
        x, c = run(world(60000, 8, **ch)); f = [100*np.mean(x == 'BUILD: screw set first'), 100*np.mean(x == 'BUILD: thrown scoop'), 100*np.mean(x == 'scoop holds, may not be thrown: lay it out first')]; f.append(100-sum(f)); S.append((nm, f)); print(f'  {nm:38s} '+' / '.join(f'{y:3.0f}' for y in f)+f' | {c[:, 0].mean():.1f}')
    x, c = run(w, dict(GATE, cart=.7)); print('  wheel gate 0.7 (2 kg rover)', {k: round(100*np.mean(x == k)) for k in sorted(set(x))}); json.dump(dict(ends=out, info={k: [I[k]/H0, COST[k][0]] for k in I}, sens=S, bits=H0, hours=C[:, 0].mean()), open(H+'/tree.json', 'w'), indent=0)
    W = world(wheels='careful'); x, c = run(W); no = np.array([y.startswith('none') for y in x]); print('  CAREFUL, driven wheels need about 0.6 of the weight: strong enough: screw %.0f %%, scoop %.0f %%; no machine %.0f %%' % (100*W['T_screw'].mean(), 100*W['T_scoop'].mean(), 100*no.mean()))
    print('\nBIGGER ROVER: the same two machines. Doors for the wheel share from the same hold: 25 N / 1.5 / weight')
    for kg in (2., 3., 5., 10., 20.):
        W = world(100000, 9, kg=kg); g = dict(GATE, cart=25/1.5/G/(kg+.45)); x, c = run(W, g); y = [100*np.mean(x == k) for k in ('BUILD: screw set first', 'BUILD: thrown scoop', 'scoop holds, may not be thrown: lay it out first')]; print(f"  {kg:4.0f} kg: door at {g['cart']:.2f} | strong enough: screw {100*W['T_screw'].mean():.0f} %, scoop {100*W['T_scoop'].mean():.0f} % | ends screw / thrown / laid / none "+' / '.join(f'{k:.0f}' for k in y+[100-sum(y)])+f" | pull needed, middle {np.median(W['driven'])*G*(kg+.45):.0f} N, winch 21")
