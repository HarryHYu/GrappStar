"""Check of light_launcher/round2/HOW_FAR.md (dfd50079) by the system team's own way: hard stop 0.8 m before the scoop, 60 cm of way, short / middle / long throw equally often,
both drag sums count half. Tipping separately, with and without the half wheel by which a dug in rover sits lower.  python how_far_check.py"""
from dig import *
TH = {2.1: (1.7, 2.1, 2.5), 2.4: (1.9, 2.4, 2.8), 3.0: (2.4, 3.0, 3.5), 3.6: (2.8, 3.6, 4.2)}; TOP = .87; BASE = {2: .20, 3: .24, 5: .30}; WH = {2: .10, 3: .11, 5: .12}
if __name__ == '__main__':
    with Pool(4) as pool:
        p, e = var(.7, 'keel 1.5 x'); R = [pool.map(J, [(sim, dict(p), i, e) for i in range(n)], chunksize=3) for sim, n in (('C', 60), ('A', 11))]
    def ok(t, need, weak): return 100*np.mean([np.mean([x-.98-(w[np.argmax(T*weak >= need)] if (T*weak >= need).any() else 9) >= .6 for w, T in r for x in TH[t]]) for r in R])
    print('of 100, plain (scoop a quarter weaker)')
    for sh in (.3, .5, .8):
        for kg in (2, 3, 5): need = sh*(kg+TOP)*9.81; print(f'share {sh} {kg} kg, need {need:4.1f} N: '+' | '.join(f'{t} m {ok(t, need, 1):3.0f} ({ok(t, need, .75):.0f})' for t in TH))
    print('TIPPING, N at which the rear lifts, line level: theirs (rover alone, 12 cm) | whole weight, 12 cm | whole weight, dug in | dug in and line 9 degrees down, 17 cm ahead')
    for kg in (2, 3, 5):
        h = .12-WH[kg]/2; b = BASE[kg]/2; a = np.radians(9); print(f'  {kg} kg: {kg*9.81*b/.12:.0f} | {(kg+TOP)*9.81*b/.12:.0f} | {(kg+TOP)*9.81*b/h:.0f} | {(kg+TOP)*9.81*b/(h*np.cos(a)+.17*np.sin(a)):.0f} || need at share 0.3 / 0.5 / 0.8:', [round(s*(kg+TOP)*9.81) for s in (.3, .5, .8)])
    print('way left, throw - 0.18 - 0.8 - digging: ', {t: (round(t-.98-.4, 2), round(TH[t][0]-.98-.66, 2)) for t in TH})
    import json; M = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../scoop_tips/missions.json')); print('all together, 3 kg, share 0.3 and 0.5, of 100, from ../scoop_tips/missions.py (old, too kind: 54):', {k: (v['0.3 3 kg'], v['0.5 3 kg']) if isinstance(v, dict) else v for k, v in M.items()}, '| mass', .786+.08)
