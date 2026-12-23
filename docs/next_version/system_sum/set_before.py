"""Anchor set on firm ground BEFORE the crossing, rover winds itself back. First run fixed before reading NEXT_VERSION.md (set_before_first_guess.txt, screw 13 x 100 mm).
Then changed ONE thing, for a reason in that same output: 13 x 100 mm needs 0.117 N m in settled soil, more than the 0.087 of a spare drill motor. So 10 x 100 mm. python set_before.py
Need as in system.py (sunk to the axles, dry loose sand). Extra mass on the rover 0.45 kg (GUESSED, list below). Line from the rear at axle height, so tipping does not count.
Slope: stuck while driving UP = pulled back DOWN (slope helps); stuck while driving DOWN = pulled back UP (worst)."""
import math, json, sys, numpy as np
sys.path.insert(0, 'docs/next_version/system_sum'); import system as S
G = 9.81; EXTRA = .45; rng = np.random.default_rng(4); N = 40000
A = {'screw 10 x 100 mm in settled garden soil': (12, 61, 110),   # = the 10 mm stick, 100 deep, of NUMBERS.md
     'the same screw in damp sand': (5, 23, 45), 'scoop in dry sand (set and pulled tight first)': (30, 55, 90), 'the same screw in dry sand': (2, 4, 11)}
def need(st, M, sl, i): return G*M*(S.R(st, M)[i]+S.k(st)*math.sin(math.radians(sl)))
if __name__ == '__main__':
    print('PUSH the rover can give before its rear wheels lift: screw 5 cm behind the rear axle / midway between the axles')
    for m in S.ROV: M = m+EXTRA; L = S.BASE[m]; f = M*G*L/2/(L+.05); print(f'  {m} kg: {f:.0f} N (use two thirds: {f*2/3:.0f}) / {M*G:.0f} N')
    print('TURNING FORCE of a screw, N m = 0.8 c x pi D^2 L / 2; spare drill motor stops at 0.087 (two thirds), stall 0.13')
    for D, Lg in ((10, 100), (13, 60), (13, 100), (20, 100)): print(f'  {D} x {Lg} mm:', {n: round(.8*c*math.pi*(D/1e3)**2*Lg/1e3/2, 3) for n, c in (('dug bed', 2e3), ('settled soil', 5.5e3), ('lawn', 12e3))})
    out = []
    for a, H in A.items():
        print(a, H, 'N')
        for sl, t in ((0, 'level'), (-15, '15 deg, back is downhill'), (15, '15 deg, back is uphill')):
            for st in ('turning', 'dead'):
                r = []
                for m in S.ROV:
                    M = m+EXTRA; P = max(need(st, M, sl, 1), 0); c = float((S.tri(H) >= G*M*(S.tri(S.R(st, M))+S.k(st)*math.sin(math.radians(sl)))).mean())
                    v = 'green' if H[1] >= 1.5*P and c >= .8 else 'NO' if H[1] < P and c < .2 else 'open'; r.append(f'{m} kg {v} ({P:.0f} N, {c:.2f})'); out.append((a, sl, st, m, v, round(P), round(c, 2)))
                print(f'   {t:26s} {st:7s}', ' | '.join(r))
    json.dump(out, open('docs/next_version/system_sum/set_before.json', 'w'), indent=0)
    print('WINCH from one spare drill motor: 0.087 N m on a 5 mm drum = %.0f N, stall %.0f. Line round a roller at the anchor and back to the rover: x 1.8 = %.0f N' % (.087/.005, .13/.005, .087/.005*1.8))
    for ln in (10, 20): print(f'  drum radius with {ln} m of 0.5 mm line on it, 30 mm wide: {math.sqrt(25+ln*1000*.196/.7/(math.pi*30)):.1f} mm')
    print('BENDING of a printed 10 mm screw at 61 N, moment about 0.35 x 100 mm x pull: %.0f MPa. Printed upright PLA breaks at about 15 to 30 across the layers, black nylon printed LYING takes about 80 along them' % (61*35/(math.pi*10**3/32)))
    print('MASS g, GUESSED: screw 20, its motor and slide 90, winch motor 25, drum and frame 80, line 10, driver and small computer 40, wires and screws 45, small battery 80 =', 20+90+25+80+10+40+45+80, '; I use 450')
