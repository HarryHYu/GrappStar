"""CORRECTED 23 December 2026: every machine here THROWS its scoop, so it is the 104 g one: 31 N (0 to 52), one_scoop/NOSE.md. The 140 g one (55 N) must never be thrown. The plough row is out: no light launcher is drawn for it.
The chances come from ranges drawn by hand and are no real probabilities: SYSTEM_SUM.md now uses limits.py. AFTER reading: the same sum with the machines that exist or are drawn. Tipping now counts: line height above the sand when the rover is sunk to its axles
(it sinks by half a wheel). ok = holds 1.5 x the need, chance >= 80 %, rear wheels stay down at the pull that is NEEDED x 1.5. python compare.py"""
import sys, math, json, numpy as np
sys.path.insert(0, 'docs/next_version/system_sum'); import system as S
#          name                              without anchor kg   anchor     line height cm  winch N (long)
S.ANCH['thrown'] = ((0, 31, 52), .104)
SET = [("today: launcher 6.0 + battery, scoop", 6.4, 'thrown', 55, 40), ("half way B 3.2 + battery, scoop", 3.3, 'thrown', 15, 40),
       ("light launcher 0.66 with motor + battery 0.08, 104 g scoop", .736, 'thrown', 12, 40)]
if __name__ == '__main__':
    out = []
    for nm, rest, a, hl, wn in SET:
        print(nm)
        for sl in (0, 15):
            for st in ('turning', 'dead'):
                row = []
                for m in S.ROV:
                    M = m+rest+S.ANCH[a][1]; P = S.G*M*S.share(st, M, sl); H = S.ANCH[a][0][1]*S.SL[sl][1]; h = max(hl-S.WH[m]*50, 0)
                    tip = M*S.G*math.cos(math.radians(sl))*S.BASE[m]/2/(h/100) if h else 999; c = S.chance(st, M, sl, a)
                    why = [w for w, bad in (('anchor', H < 1.5*P or c < .8), ('tips', tip < 1.5*P), ('winch', wn < P)) if bad]; no = H < P and c < .2 or tip < P or wn < P
                    v = 'green' if not why else 'NO' if no else 'open'; row.append(f'{m} kg {v} ({P:.0f} N, tips {tip:.0f}, {c:.2f}{", "+"+".join(why) if why else ""})'); out.append((nm, sl, st, m, v, round(P), round(tip), round(c, 2), why))
                print(f'   {sl:2d} deg {st:7s}', ' | '.join(row))
    json.dump(out, open('docs/next_version/system_sum/compare.json', 'w'), indent=0)
    print('way left for the rover: see limits.txt and light_launcher/round2/ROUND2.md: 0.76 m, 0.32 m after a short throw')
    print('ALTERNATIVES, 5 kg rover: pressure under it and how deep it sinks standing still (sand 0.45 N/cm3)')
    for nm, A in (('4 wheels 12 x 5.4 cm', 4*5.4*2*math.sqrt(6*6-5*5)), ('4 wheels 20 x 7 cm', 4*7*2*math.sqrt(100-81)), ('2 tracks 25 x 5 cm', 250), ('4 plates 20 x 8 cm under the wheels', 640)): p = 49/A; print(f'   {nm:38s} {A:4.0f} cm2 {p*10:4.1f} kPa sinks {p/.45*10:.0f} mm')
    print('   second 5 kg rover: pulls about 0.2 (0.1 to 0.35) of its weight =', [round(49*x) for x in (.1, .2, .35)], 'N; stuck 5 kg rover with turning wheels needs', [round(49*x) for x in (0, .3, .8)])
    r = np.random.default_rng(2); print('   chance that it is enough: %.2f turning, %.2f dead' % ((r.triangular(.1, .2, .35, 40000) >= r.triangular(0, .3, .8, 40000)).mean(), (r.triangular(.1, .2, .35, 40000) >= r.triangular(.8, 1.3, 2.3, 40000)).mean()))
