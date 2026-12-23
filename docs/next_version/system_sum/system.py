"""The whole system: what may launcher + winch + battery + anchor weigh. Fixed BEFORE reading LIGHT_SET.md and the light launcher study. python system.py
need  P = g x total x (R + k sin slope). R: PULL_SECOND_OPINION.md. low / best / high
hold  H: scoop 30 / 55 / 90 N simulated (ONE_SCOOP.md), plough 58 / 75 / 90 N measured by its makers in dry beach sand (NUMBERS.md)
slope: the anchor lies uphill and is pulled downhill: hold x sin(phi - slope)/sin(phi), phi 32 deg = 0.55 at 15 deg; range 0.5 to 0.9, best 0.65 (GUESSED)
tipping: winch at 1.5 x P must not lift the rear wheels: height <= weight x half wheelbase / (1.5 P). Line level, balance point midway."""
import math, json, numpy as np
G = 9.81; ROV = (2, 3, 5, 10); BASE = {2: .20, 3: .24, 5: .30, 10: .40}; WH = {2: .10, 3: .11, 5: .12, 10: .15}   # wheelbase, wheel: GUESSED, 5 kg = 0.30 as in NUMBERS.md
D = {2: (.9, 1.6, 3.0), 5: (.8, 1.3, 2.3), 10: (.8, 1.2, 2.1), 30: (.8, 1.0, 1.8)}
def R(state, M):
    if state == 'turning': return (0., .3, .8)
    return tuple(float(np.interp(math.log(max(M, 2)), [math.log(k) for k in D], [D[k][i] for k in D])) for i in range(3))
ANCH = {'scoop': ((30, 55, 90), .092), 'plough': ((58, 75, 90), .250)}; SL = {0: (1, 1, 1), 15: (.5, .65, .9)}
k = lambda st: .9 if st == 'dead' else 1.
def share(st, M, sl, i=1): return R(st, M)[i]+k(st)*math.sin(math.radians(sl))
def max_total(st, sl, H, i=1, sf=1.5):
    lo, hi = .1, 200.
    for _ in range(50): m = (lo+hi)/2; lo, hi = (m, hi) if sf*G*m*share(st, m, sl, i) < H else (lo, m)
    return lo
rng = np.random.default_rng(1); N = 40000
def tri(t): return np.full(N, t[0]) if t[0] == t[2] else rng.triangular(*t, N)
def chance(st, M, sl, a): return float((tri(ANCH[a][0])*tri(SL[sl]) >= G*M*(tri(R(st, M))+k(st)*math.sin(math.radians(sl)))).mean())
RIVAL = .543                                                       # launcher, winch and trigger of the rival, MEASURED by its makers, without anchor
def run(rest=RIVAL, show=True):
    out = []
    for a in ANCH:
        for sl in (0, 15):
            for st in ('turning', 'dead'):
                H = ANCH[a][0][1]*SL[sl][1]; Mx = max_total(st, sl, H); Mc = max_total(st, sl, H, 2, 1.0)
                for m in ROV:
                    M = m+rest+ANCH[a][1]; P = G*M*share(st, M, sl); c = chance(st, M, sl, a); h = M*G*math.cos(math.radians(sl))*BASE[m]/2/(1.5*P)
                    nom = H >= 1.5*P; col = 'GREEN' if nom and c >= .8 else 'IMPOSSIBLE' if H < P and c < .2 else 'open'
                    out.append(dict(anchor=a, slope=sl, wheels=st, rover=m, budget=round(Mx-m, 1), careful=round(Mc-m, 1), pull=round(P), winch=round(1.5*P), hold=round(H), height_cm=round(100*h), of_base=round(h/BASE[m], 2), chance=round(c, 2), verdict=col))
    if show:
        print(f'with a system of {rest*1000:.0f} g + anchor. budget = most that launcher + winch + battery + anchor may weigh, kg, at 1.5 safety and best guesses; careful = same with the high drag, no extra safety')
        for r in out: print('  {anchor:6s} {slope:2d} deg {wheels:7s} rover {rover:2d} kg: budget {budget:5.1f} careful {careful:5.1f} | needs {pull:3d} N, winch {winch:3d}, anchor holds {hold:2d} | line at most {height_cm:3d} cm up = {of_base} x wheelbase | chance {chance:.2f} {verdict}'.format(**r))
    return out
def throw(m, a, move):
    drag, rest = 1.2, .5; X = move+drag+rest; ma = ANCH[a][1]; v = math.sqrt(G*X/math.sin(math.radians(2*34))); return X, v, .5*ma*v*v
if __name__ == '__main__':
    o = run(); json.dump(o, open('docs/next_version/system_sum/system.json', 'w'), indent=0)
    print('\nthe same with today\'s launcher of 6.6 kg (dart exchanged for the scoop)'); q = run(6.4, False); print('  verdicts, scoop:', [(r['rover'], r['slope'], r['wheels'], r['verdict'], r['chance']) for r in q if r['anchor'] == 'scoop'])
    print('\nTHROW = way the rover has to move + 1.2 m drag of the anchor + 0.5 m between anchor and rover at the end; 34 deg, no line drag')
    for nm, mv in (('only out of its own hole (wheelbase + 2 wheels) 0.6 m', .6), ('across a 2.5 m soft patch', 2.5)):
        for a in ANCH: X, v, E = throw(5, a, mv); print(f'  {nm:52s} {a:6s}: {X:.1f} m, {v:.1f} m/s, {E:.1f} J in the anchor (add about 30 % for the line)')
    print('\nMY OWN GUESS of a light system, g: anchor 92, line 5 m + knots 10, drum and housing 90, winch motor with gears 150, throwing spring and tube 150, trigger 30, driver board 30, wires 30, battery 0 (the rover\'s) or 80 =', 92+10+90+150+150+30+30+30, 'to', 92+10+90+150+150+30+30+30+80)
    for F in (20, 40, 60): print(f'  winch {F} N at 2 cm/s: {F*.02:.1f} W of pull, on a 10 mm drum radius {F*.01:.2f} N m')
