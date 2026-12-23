"""Third version of the table (after the review and the light launcher's drawing). No chances and no "yes" any more. For every machine and rover: THE LARGEST WHEEL SHARE IT CAN STILL PULL.
wheel share = level pull that moves the stuck rover / its whole weight. The wheel test measures exactly this number (blocked, and turning freely).
limit = smallest of  anchor hold / 1.5 ,  winch ,  tipping pull / 1.5 ; divided by the weight ; minus the slope's part.  python limits.py
GUESSED: wheelbases, wheel sizes, hold on the slope 0.65 (0.5 to 0.9), battery 80 g. CALCULATED: holds (dig.py, ONE_SCOOP.md), masses and throws of the light launcher (round2/ROUND2.md)."""
import sys, os, math, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import system as S
G = 9.81
# every THROWN scoop is the 104 g one (one_scoop/NOSE.md: sums C and A 38 and 25 N, sometimes it skates: 0). The 140 g one, 55 N, must never be thrown
# name, everything on top with battery and anchor kg, hold N (low, middle, high) after the digging the throw allows, line height cm, winch N, digging allowed m
SETS = [('today, 6.5 kg', 6.50, (0, 31, 52), 55, 40), ('half way, 3.4 kg', 3.40, (0, 31, 52), 15, 40),
        ('light, short throw 2.1 m', .84, (0, 30, 55), 12, 30), ('light, long throw 3.6 m', .87, (0, 31, 52), 12, 30)]
def lim(m, top, hold, h_cm, winch, sl=0, sf=1.5, base=None, loss=.65):
    M = (m+top)*G; s = math.sin(math.radians(sl)); h = max(h_cm/100-S.WH[m]/2, .001); tip = M*math.cos(math.radians(sl))*(base or S.BASE[m])/2/h
    a = {'anchor': hold*(loss if sl else 1)/sf, 'winch': winch, 'tips': tip/sf}; k = min(a, key=a.get); return a[k]/M-s, k
def before(m, hold, way, top=.45, winch=21, sf=1.5):
    """set before the crossing; way = +1 pulled down the slope, -1 up, 0 level"""
    M = (m+top)*G; return min(hold*(.65 if way < 0 else 1)/sf, winch)/M+way*math.sin(math.radians(15))
if __name__ == '__main__':
    o = []
    for n, top, hd, h, w in SETS:
        for sl in (0, 15):
            r = []
            for m in S.ROV:
                a, k = lim(m, top, hd[1], h, w, sl); b = lim(m, top, hd[0], h, w, sl, 1.)[0]; o.append((n, sl, m, round(a, 2), k, round(b, 2))); r.append(f'{m} kg {a:5.2f} {k:6s} (weak anchor, no reserve {b:5.2f})')
            print(f'{n:26s} {sl:2d} deg |', ' | '.join(r))
    print('guesses that matter, light short throw, 3 kg:', {f'wheelbase {b:.2f}': round(lim(3, *SETS[2][1:2], 30, 12, 30, 0, base=b)[0], 2) for b in (.18, .24, .30)}, {f'slope hold x{l}': round(lim(3, SETS[2][1], 30, 12, 30, 15, loss=l)[0], 2) for l in (.5, .65, .9)})
    print('heaviest things on top so that a wheel share of 0.3 / 0.5 / 0.7 still works, hold 30 N, level:', {m: [round(30/1.5/G/s-m, 1) for s in (.3, .5, .7)] for m in S.ROV})
    print('way for the rover: line = throw + 0.01 - 0.07 - 0.12; minus 0.8 m stop; minus digging'); [print(f'  throw {t}: digging 0.4 m -> {t+.01-.19-.8-.4:.2f} m, 0.66 m -> {t+.01-.19-.8-.66:.2f} m, 1.2 m -> {t+.01-.19-.8-1.2:.2f} m') for t in (1.7, 2.14, 2.5, 3.6, 2.8)]
    B = {}
    for hd in (7, 15, 25, 52, 95):
        for wy, nm in ((0, 'level'), (1, 'stuck driving up'), (-1, 'stuck driving down')): B[f'{hd} {nm}'] = [round(before(m, hd, wy), 2) for m in (2, 3, 5)]; print(f'set before, screw holds {hd:2d} N, {nm:18s} 2 / 3 / 5 kg:', B[f'{hd} {nm}'])
    json.dump(dict(limits=o, before=B), open(H+'/limits.json', 'w'), indent=0)
