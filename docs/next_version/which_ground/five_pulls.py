"""Only five pulls at the beach: which ones tell the most?   python five_pulls.py   writes five_pulls.txt     CALCULATED from guesses, nobody has pulled yet.
The same imagined morning as in turned_decides.py: single pulls scatter 24 % (also 35 %), scale in 0.1 kg steps, the helper really pushes 0.7 kg (0.3 to 1.1), the dry run gives the push from the table, half way to 0.7.
T = wheels turned by the helper, L = locked. Locked wheels truly need 5.0 kg (our guess), or, as the bad case, exactly as much as turned ones.
Strict rule: a hint only if ALL turned pulls, push added, lie on one side: all under 2.1 = "looks possible", all over 2.9 = "looks like none". Else no hint.
Loose rule: the middle one of the turned pulls decides, as on the full morning."""
import math, os, random, statistics as st
N = 20000; TRUTH = (1.0, 1.7, 2.5, 3.0, 4.0); G = random.Random
def one(R, T, n, scatter):
    p = max(0., R.gauss(.7, .31)); f = min(5.5, max(1.5, R.gauss(3.5, 1.4))); D = 1.5*math.exp(R.gauss(0, .2)); r = lambda x: round(x*10)/10; q = lambda x: st.median(r(x*R.gauss(1, .05)) for _ in range(3)); d, s = q(D), q(D*(1+p/f))
    a = (max(0., 4*(s-d)/d)+.7)/2; return [r(max(0., T-p)*math.exp(R.gauss(0, scatter)))+a for _ in range(n)], p
def sides(n, strict, scatter=.235):
    o = []
    for T in TRUTH:
        R = G(7); y = z = 0
        for _ in range(N):
            v, _p = one(R, T, n, scatter); lo, hi = (max(v), min(v)) if strict else (st.median(v),)*2; y += lo < 2.1; z += hi > 2.9
        o.append((100*y/N, 100*(N-y-z)/N, 100*z/N))
    return o
def split(nt, nl, T, L, scatter=.235):
    """of 100: every locked pull shows more than every turned one with its push"""
    R = G(9); return 100*sum(min(L*math.exp(R.gauss(0, scatter)) for _ in range(nl)) > max(one(R, T, nt, scatter)[0]) for _ in range(N))/N
def run():
    o = ["of 100 mornings: looks possible / no hint / looks like none", " "*40+"".join(f"  truth {T:3.1f} kg " for T in TRUTH)]
    for name, n, strict, sc in (("full morning, 6 turned, middle one", 6, False, .235), ("5 turned, middle one", 5, False, .235), ("3 turned, middle one", 3, False, .235), ("5 turned, all on one side", 5, True, .235), ("3 turned, all on one side", 3, True, .235), ("3 turned, all on one side, scatter 35 %", 3, True, .35)):
        o.append(f"{name:40s}"+"".join("  %3.0f/%3.0f/%3.0f " % x for x in sides(n, strict, sc)))
    o += ["", "Locked against turned: of 100, every locked pull is over every turned one (push added)", " "*34+"locked truly 5.0, turned 1.7   turned 3.0   no difference, both 3.0"]
    for nt, nl in ((3, 2), (2, 3), (4, 1)): o.append(f"{nt} turned, {nl} locked".ljust(34)+f"{split(nt, nl, 1.7, 5):18.0f}{split(nt, nl, 3, 5):18.0f}{split(nt, nl, 3, 3):18.0f}")
    o += ["By pure chance, when both kinds are the same: 3 and 2 pulls 1 in 10, 4 and 1 pulls 1 in 5, 5 and 0 can not show it"]
    return "\n".join(o)+"\n"
if __name__ == "__main__":
    t = run(); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "five_pulls.txt"), "w").write(t); print(t)
