"""The one pass rule for the small screw (FIRST_HOUR, print file 02_small_screw_and_key) in the sum of RULES.md.  python one_rule.py > one_rule.txt
Long point only.  Wheel door 0.49 of the weight for 2 and 3 kg.  2 of the first 3 hold the kilos, then 8 of 10 more, all by hand.  No screw for 5 kg and more: it would need 4 kg, over the 3 kg stop of the plastic."""
import json, numpy as np; from today import today, COL, Z, G, H, KEYS, line; from tree import run, GATE, bits, q
NEED = {2: 17.7, 3: 24.5}
def rule(kg, n=100000, seed=7, who=None, f=None, **kw):
    who = who or {2: 'hand 0.6', 3: 'hand 0.9'}.get(kg, 'hand'); w = today(n, seed, kg=kg, push=who, **kw); r = np.random.default_rng(seed+77)
    h = w['T'][:, COL(68, who)+2]; z = lambda m: np.minimum(h[:, None]*np.exp(.3*r.standard_normal((n, m))), 60) >= NEED.get(kg, 1e9)
    w['o_screw3'] = z(3).sum(1); w['o_screw10'] = z(10).sum(1); f and f(w); w['T_screw'] = np.minimum(w['T'][:, COL(68, kg)+2], 21.) >= w['driven']*G*(kg+.45); e, C = run(w, dict(GATE, cart=.49 if kg < 5 else 25/1.5/G/(kg+.45))); y = [100*np.mean(e == k) for k in KEYS]; return y+[100-sum(y)], w, e
if __name__ == '__main__':
    out = {}; print('of 100 places, settled soil: screw / thrown scoop / laid out by hand / no machine')
    for kg in (2, 3, 5, 10, 20):
        y, w, e = rule(kg); out[f'rover {kg}'] = y; a, b = (w['o_screw3'] >= 2), (w['o_screw10'] >= 8); none = np.array([x.startswith('none') for x in e]); s = e == KEYS[0]; t = w['T_screw']|w['T_scoop']
        print(f"  {kg:2d} kg: {line(y)} | first three passed {100*a.mean():3.0f}, then ten passed too {100*(a&b).mean():3.0f} | 'screw' and strong enough on its own rover {100*w['T_screw'][s].mean() if s.any() else 0:.0f} | none although one was strong enough {100*(none&t).mean():.0f}")
        if kg == 3:
            out['wrongly'] = float(100*(none&t).mean()); T = w['T_screw']*2+w['T_scoop']; h0 = bits(T, T); let = np.array(['thrown' in x or 'letter' in x or 'lay' in x for x in e]); door = w['o_cart'] > .49; out['hours'] = float(1+a.mean()+5+door.mean()+let.mean())
            A = dict(sand_turned=(q(w['o_turned'], 8)*8+q(w['o_scoop'], 8), 6.), hour=(w['o_screw3'], 1.), ten=(w['o_screw3']*11+w['o_screw10'], 2.), table=(q(w['o_table'])*2+w['o_dig'], 3.), garden=(w['o_garden']*1, 4.), drill=(w['o_drill'], 1.5)); out['info'] = {k: [bits(T, o)/h0, c] for k, (o, c) in A.items()}; print('     doubt taken away, share, hours:', {k: (round(100*v[0]), v[1]) for k, v in out['info'].items()}, f"mean {out['hours']:.1f} h of tests")
    for kg in (2, 3): print(f'  {kg} kg in a dug bed: {line(rule(kg, soil="wet")[0])}')
    print('CAREFUL, turning wheels need about 0.6 of the weight, instead of a middle of 0.37:'); [print(f"  {kg:2d} kg: {line(rule(kg, wheels='careful')[0])}") for kg in (2, 3, 5)]
    json.dump(out, open(H+'/one_rule.json', 'w'), indent=0)
