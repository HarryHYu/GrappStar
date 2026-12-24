"""How often does "cart turned" on the sand morning give the right side?   python turned_decides.py   writes turned_decides.txt     CALCULATED from guesses, nobody has pulled yet.
The page's rule: middle one of six pulls + helper's push: under 2.1 kg "possible", over 2.9 "none", between "too close to call".
One imagined morning: the truth is one whole pull for this cart in this sand. Six pulls scatter 24 % each (so the middle one 12 %, as in push_needed.py), read in steps of 0.1 kg.
The helper really pushes 0.7 kg (0.3 to 1.1 in 8 of 10). The dry run gives D and S, middle of three, 0.1 kg steps, 5 % off. The page multiplies (S - D) / D by 4, the true factor is 1.5 to 5.5.
One step of 0.1 kg in S moves the push by 4 x 0.1 / 1.5 = 0.27 kg. That is where the 0.27 comes from: it is not the step of the scale.
Second scale = the sticks are pulled forward by a cord with its own scale, in the sand, in every pull: it shows the push itself, 0.15 kg off (GUESSED). Needs one person more."""
import math, os, random, statistics as st
N = 20000; TRUTH = (1.0, 1.7, 2.5, 3.0, 4.0)
def morning(R, T, rounds=6, push="page", stick=1., step=.1, read=.05, dry=3, scatter=.235, factor=(3.5, 1.4), pull_off=0.):
    p = max(0., R.gauss(.7, .31))*stick; f = min(5.5, max(1.5, R.gauss(*factor))); D = 1.5*math.exp(R.gauss(0, .2)); S = D*(1+p/f); r = lambda x: round(x/step)*step
    m = st.median(r(max(0., T-p)*math.exp(R.gauss(0, scatter))) for _ in range(rounds)); q = lambda x: st.median(r(x*R.gauss(1, read)) for _ in range(dry)); d, s = q(D), q(S); own = max(0., 4*(s-d)/d)
    a = {"page": own, "0.7": .7*stick, "half": (own+.7*stick)/2, "none": 0., "scale": r(max(0., p+R.gauss(0, .15)))}[push]; return m+a
def table(**k):
    o = []
    for T in TRUTH:
        R = random.Random(7); v = [morning(R, T, **k) for _ in range(N)]; o.append((100*sum(x < 2.1 for x in v)/N, 100*sum(2.1 <= x <= 2.9 for x in v)/N, 100*sum(x > 2.9 for x in v)/N))
    return o
CASES = (("as on the page", {}), ("12 rounds, not 6", dict(rounds=12)), ("dry run 9 times, not 3", dict(dry=9)), ("scale in 0.01 kg steps, everywhere", dict(step=.01)), ("sticks twice as long, 56 cm", dict(stick=.5)), ("push: 0.7 for everybody", dict(push="0.7")), ("push: half way between own number and 0.7", dict(push="half")),
         ("half way and 12 rounds", dict(push="half", rounds=12)), ("half way and long sticks", dict(push="half", stick=.5)), ("long sticks, half way, 12 rounds", dict(push="half", stick=.5, rounds=12)), ("second scale on the sticks, in the sand", dict(push="scale")), ("second scale and 12 rounds", dict(push="scale", rounds=12)), ("push left out", dict(push="none")),
         ("pulls scatter 35 %, as on the page", dict(scatter=.35)), ("pulls scatter 35 %, half way", dict(scatter=.35, push="half")), ("pulls scatter 35 %, long sticks", dict(scatter=.35, stick=.5)))
def run():
    o = ["of 100 mornings: says possible / too close / none", " "*44+"".join(f"  truth {T:3.1f} kg " for T in TRUTH)]
    for n, k in CASES: o.append(f"{n:44s}"+"".join("  %3.0f/%3.0f/%3.0f " % x for x in table(**k)))
    return "\n".join(o)+"\n"
if __name__ == "__main__":
    t = run(); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "turned_decides.txt"), "w").write(t); print(t)
