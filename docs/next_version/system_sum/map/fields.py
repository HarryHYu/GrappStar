"""What gets a stuck rover out of dry sand when nobody is near? One rule for every field of the map.  python fields.py
need = m g (wheel share + slope share); wheel share: limits and sources in SYSTEM_SUM.md. 15 degrees = the way out leads UP. Everything with 1.5 in reserve.
grip of a rover on loose sand 0.26 of its weight (MEASURED by others 0.25 to 0.27, net pull), a helper on firm level ground 0.5 (0.35 to 0.7, GUESSED).
order of simplicity: drive back - throw a scoop (one machine, only if the light launcher fits: 2 kg and more, deck 36 cm) - helper rover."""
import os, sys, math, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..'); import system as S, limits as L
MASS = (1, 2, 3, 5, 7, 10, 15, 20); s15 = math.sin(math.radians(15)); GRIP, FIRM = .26, .5
WB = lambda m: float(__import__('numpy').interp(m, list(S.BASE), list(S.BASE.values()))); WHL = lambda m: float(__import__('numpy').interp(m, list(S.WH), list(S.WH.values())))
SIT = ('not yet stuck', 'wheels begin to slip', 'dug in, wheels turn', 'dug in, wheels dead')
def share(sit, m): return {SIT[0]: (0, 0, 0), SIT[1]: (.05, .12, .2), SIT[2]: S.R('turning', m), SIT[3]: S.R('dead', m)}[sit]       # low, best, high
def field(sit, sl, m):
    lo, b, hi = share(sit, m); s = s15 if sl else 0; own = GRIP if sit in SIT[:2] else 0     # wheels that still grip help; dug in, their help is already in the wheel share
    if sit in SIT[:2] and hi+s <= GRIP+.005: return dict(way='back', left=round(GRIP-hi-s, 2))
    b2 = max(b+s-own, 0) if sit in SIT[:2] else b+s
    S.BASE.setdefault(m, WB(m)); S.WH.setdefault(m, WHL(m)); r = None
    if m >= 2:
        r, why = L.lim(m, .84, 30, 12, 30, 0 if not sl else 15); r = r+own if sit in SIT[:2] else r
        if r >= b: return dict(way='scoop', bears=round(r, 2), need=round(b, 2))
    return dict(way='helper', times=round(1.5*b2/FIRM, 1), low=round((max(lo+s-own, 0))/.7, 1), high=round((hi+s-own)/.35, 1), scoop_bears=None if r is None else round(r, 2))
if __name__ == '__main__':
    F = [dict(sit=a, slope=sl, m=m, **field(a, sl, m)) for a in SIT for sl in (0, 15) for m in MASS]; json.dump(F, open(H+'/fields.json', 'w'), indent=0)
    for a in SIT:
        for sl in (0, 15): print(f'{a:22s} {sl:2d}', ' | '.join(f"{q['m']} {q['way']} "+str({'back': q.get('left'), 'scoop': (q.get('bears'), q.get('need')), 'helper': (q.get('times'), q.get('low'), q.get('high'))}[q['way']]) for q in F if q['sit'] == a and q['slope'] == sl))
    print('person on the edge with a rope tied on before, 15 kg on the scale at most = 147 N: heaviest rover, best / high need, level:', {a: [max((m for m in range(1, 41) if m*9.81*share(a, m)[i] <= 147), default=0) for i in (1, 2)] for a in SIT[2:]}, '15 degrees:', {a: [max((m for m in range(1, 41) if m*9.81*(share(a, m)[i]+s15) <= 147), default=0) for i in (1, 2)] for a in SIT[2:]})
    print('today: dart drills 6 N / 1.5 with 6.5 kg on top bear a wheel share of', [round(6/1.5/9.81/(m+6.5), 2) for m in MASS], '| screw 4 N, set 0.45 kg:', [round(4/1.5/9.81/(m+.45), 2) for m in MASS])
