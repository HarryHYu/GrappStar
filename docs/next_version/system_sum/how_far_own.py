"""Own check for "how far must the scoop be thrown", fixed BEFORE the launcher team's page. Success = the sand lets the scoop hold the need, and the rover still gets 0.5 m of way.
way = real throw - 0.18 (winch, rail, line end) - 0.8 (stop) - digging in that sand. Real throw = nominal x normal(1, 0.1), so 20 % short is a 1 in 40 case (GUESSED).
Digging: the simulated sands of dig.py, 104 g scoop, sums C and A. Total mass = rover + 0.84 kg. Not in here: breaking on landing, bad landing pose, knots.  python how_far_own.py"""
from dig import *
if __name__ == '__main__':
    rng = np.random.default_rng(5); z = 1+.1*rng.standard_normal(4000)
    with Pool(4) as pool:
        p, e = var(.7, 'keel 1.5 x'); R = {sim: pool.map(J, [(sim, dict(p), i, e) for i in range(n)], chunksize=3) for sim, n in (('C', 60), ('A', 11))}
    print('share of throws that free the rover by 0.5 m, %, sum C / sum A; last column: never holds in this sand, however far')
    for kg in (2, 3, 5):
        for sh in (.3, .5, .7):
            for sf in (1., 1.5):
                need = sf*sh*(kg+.84)*9.81; o = []; d = {s: np.array([w[np.argmax(T >= need)] if (T >= need).any() else np.inf for w, T in r]) for s, r in R.items()}
                for X in (2.1, 2.4, 3.0, 3.6): o.append(' / '.join('%3.0f' % (100*np.mean((X*z)[:, None]-.98-d[s][None] >= .5)) for s in 'CA'))
                print(f'{kg} kg, wheel share {sh}, reserve x{sf}: need {need:4.1f} N | '+' | '.join(f'{X} m: {q}' for X, q in zip((2.1, 2.4, 3.0, 3.6), o))+' | never '+' / '.join('%.0f' % (100*np.mean(np.isinf(d[s]))) for s in 'CA'))
