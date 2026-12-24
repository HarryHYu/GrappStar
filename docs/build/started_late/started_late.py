"""The student begins late: what still fits until the hand-in?   python started_late.py > started_late.txt     Seconds, fixed seed.
CALCULATED from GUESSES, nothing measured. Hours of the jobs: docs/report/plan_hours.py. The student has about 3 hours a day (1.5 to 4.5, guess), and a quarter of all time goes to trouble.
Hand in: Conrad Thu 7 January (it ends on the 8th, the clear yes about the AI tool must be there on the 6th), Diamond Wed 13 January (it ends on the 15th at 9).
CORE = what every honest entry needs. Only what is left over goes to more tests, in this order: small red screw, sand, garden (both mornings, else no answer)."""
import random, sys
CORE = dict(drill=1.5, again=1.0, dart=5.0, film=3.0, write=4.0, hand_in=1.5); SHORT = dict(CORE, dart=1.0, again=0.)          # short: only leg, caps and tape (thin folder, page 10), and three tries of each line
CONRAD = dict(drill=1.5, again=1.0, screw=1.5, dart=5.0, film=5.0, write=3.0, go=3.0); CSHORT = dict(CONRAD, dart=1.0, again=0.)
MORE = dict(screw=1.5, sand=4.75, garden=9.0); PRINTS = dict(screw="02, 46 min", garden="01a, 2 h 52", sand="none with a toy cart")
STARTS = ((27, "27 December"), (30, "30 December"), (33, "2 January"), (36, "5 January"), (39, "8 January")); END, CEND = 44, 38          # day 32 = 1 January; the 13th and the 7th are for handing in
G = dict(day=(1.5, 4.5), trouble=1.25, adult=.80, rain=.25, sandrain=.35, plans=(3, 9), yes=.5, yeslag=(1, 10), toy=.5, answer=(3, 12), answers=.7)
def play(s, seed=1, N=40000, **k):
    g = dict(G, **k); R = random.Random(seed); c = dict(core=0, short=0, screw=0, sand=0, garden=0, half=0, conrad=0, cshort=0)
    for _ in range(N):
        h = [R.uniform(*g["day"]) / g["trouble"] for _ in range(s, END)]; H = sum(h); HC = sum(h[:max(0, CEND - s)]); core = H >= sum(CORE.values()); c["core"] += core; c["short"] += H >= sum(SHORT.values()); left = H - sum(CORE.values() if core else SHORT.values())
        plans = s + R.uniform(*g["plans"]) if g["plans"] else 99; yes = s + R.uniform(*g["yeslag"]) if R.random() < g["yes"] and R.random() < g["toy"] else 99; done = {}; got = 0; used = set()
        for d in range(s + 1, END):
            ok, dry, dry_s, eve = R.random() < g["adult"], R.random() >= g["rain"], R.random() >= g["sandrain"], R.random() < .9
            if "screw" not in done and d >= plans and eve and dry and left >= MORE["screw"]: done["screw"] = d; left -= MORE["screw"]          # also after 4 pm
            if "sand" not in done and d > yes and ok and dry_s and left >= MORE["sand"]: done["sand"] = d; left -= MORE["sand"]; continue
            if got < 2 and d >= plans + 2 and ok and dry and left >= MORE["garden"] / 2 and (got or left >= MORE["garden"]): got += 1; left -= MORE["garden"] / 2
        for q in done: c[q] += 1
        c["garden"] += got == 2; c["half"] += got == 1
        mail = s + R.uniform(*g["answer"]) <= 37 and R.random() < g["answers"]; second = plans <= 36; c["conrad"] += mail and second and HC >= sum(CONRAD.values()); c["cshort"] += mail and second and HC >= sum(CSHORT.values())
    return {k: 100 * v / N for k, v in c.items()}
def hours(s, end=END): return (end - s) * sum(G["day"]) / 2 / G["trouble"]
if __name__ == "__main__":
    print(f"needed, hours: Diamond core {sum(CORE.values()):g}, short {sum(SHORT.values()):g}; Conrad {sum(CONRAD.values()):g}, short {sum(CSHORT.values()):g}")
    print("start          hours for work until Diamond / Conrad   of 100: core  short core | more: red screw  sand  garden whole (half) | Conrad possible, with the whole dart / short")
    for d, n in STARTS: p = play(d); print(f"{n:14s} {hours(d):6.0f} / {max(0, hours(d, CEND)):3.0f} {'':22s} {p['core']:4.0f} {p['short']:9.0f}   | {p['screw']:14.0f} {p['sand']:6.0f} {p['garden']:9.0f} ({p['half']:.0f}) {'':3s} | {p['conrad']:4.0f} / {p['cshort']:.0f}")
    print("\nthe same, no cable plans at all"); [print(f"{n:14s} core {p['core']:.0f}, short {p['short']:.0f}, sand {p['sand']:.0f}, screw and garden 0") for d, n in STARTS for p in [play(d, plans=None)]]
    print("\ntwo hours a day and not three"); [print(f"{n:14s} core {p['core']:.0f}, short {p['short']:.0f}, screw {p['screw']:.0f}, sand {p['sand']:.0f}, garden {p['garden']:.0f}, Conrad short {p['cshort']:.0f}") for d, n in STARTS for p in [play(d, day=(1., 3.))]]
    print(f"\ntwo free mornings in all, 4 hours each: {8 / G['trouble']:.1f} hours of work. Drill {CORE['drill']}, one clip instead of a film 0.5, write 2.5, hand in {CORE['hand_in']}: {CORE['drill'] + .5 + 2.5 + CORE['hand_in']:g}")
