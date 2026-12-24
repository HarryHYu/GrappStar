"""Why my tree says 35 / 34 / 31 and the project's 58 / 32 / 10: one step at a time.   python bridge.py > bridge.txt
Written after my_tree.py was committed and after reading RULES.md. CALCULATED from GUESSES."""
import csv, os, numpy as np, my_tree as m
H = os.path.dirname(os.path.abspath(__file__)); G, N = 9.81, m.N; T = list(csv.DictReader(open(H+"/../places_main.csv")))
def world(kind_need, kind_screw, light, kg=3, seed=3, need_shift=None, screw_f=1., digs=.85, scoop_f=1., low=0.):
    r = np.random.default_rng(seed)
    if kind_need == "mine": drag = turned = m.drawn(r, *m.OWN)
    else: push = r.uniform(.09, .35, N); lo = np.maximum(.12, push); drag = r.uniform(lo, .97); turned = drag-push
    if need_shift: turned = turned*need_shift; drag = turned+push          # wheels that roll freely need the push of the motors more
    if kind_screw == "mine": hand = rover = m.drawn(r, *m.SCREW)*G
    else: i = r.integers(0, len(T), N); hand, rover = (np.array([float(q[c]) for q in T])[i] for c in SC)
    dead = r.random(N) < low; hand, rover = np.where(dead, 0, hand)*screw_f, np.where(dead, 0, rover)*screw_f
    dig = r.random(N) < digs; s = np.where(dig, 30*np.exp(.4*r.standard_normal(N)), 3.)*scoop_f; heavy = s*1.7
    return r, drag, turned, hand, rover, s, heavy
def truth(w, kg=3, scoop="heavy"):
    """what would really hold: the first that works, screw before scoop. Third: places in which the rover needs next to nothing, under 0.05 of its weight"""
    r, drag, t, hand, rover, s, heavy = w; n1, n2 = t*(kg+.45)*G, t*(kg+(.45 if scoop == "heavy" else .87))*G; H2 = heavy if scoop == "heavy" else s; A = (rover >= 1.5*n1) & (n1 <= 21); B = ~A & (H2 >= 1.5*n2) & (n2 <= (21 if scoop == "heavy" else 30)); return A, B
def doors(w):
    r, drag, t, hand, rover, s, heavy = w; e = lambda sd, *k: np.exp(sd*r.standard_normal((N, *k))); go = ((hand[:, None]*e(.3, 3) >= 24.5).sum(1) >= 2) & ((hand[:, None]*e(.3, 10) >= 24.5).sum(1) >= 8)
    f, u = drag*e(.2)*e(.3/8**.5), t*e(.2)*e(.3/8**.5)+.05*r.standard_normal(N); wheel = (f <= .49) | (u <= .49); sc = np.median(heavy[:, None]*e(.3, 5), axis=1)*e(.2) >= 43; return wheel & go, wheel & ~go & sc
def say(name, A, B, extra=""): print(f"{name:92s} {100*(~A & ~B).mean():3.0f} / {100*B.mean():3.0f} / {100*A.mean():3.0f}{extra}")
SC = None
if __name__ == "__main__":
    print("columns of places_main.csv:", ", ".join(T[0])); SC = [next(c for c in T[0] if all(x in c for x in k)) for k in (("long", "hand", "0.9"), ("long", "rover", "3"))] if any("long" in c for c in T[0]) else None; print("used:", SC)
    k = dict(kind_need="theirs", kind_screw="theirs", light=True); pull = lambda w, f=1.5: f
    def nothing(w): return f"   (needs under 0.05 of its weight: {100*(w[2] < .05).mean():.0f})"
    print("\nnone / scoop by hand / screw, of 100 places, 3 kg rover.  TRUTH = the anchor holds 1.5 times the need and the winch gives it.  TESTS = our pass marks say so")
    a = world("mine", "mine", 0); say("1 my tree, truth", *truth(a), nothing(a)); say("2 the same places, but judged by the pass marks of our tests", *doors(a))
    b = world("theirs", "mine", 0); say("3 as 2, wheels as in RULES.md (drag from 0.12 to 0.97 minus the push of the wheels)", *doors(b), nothing(b))
    c = world("theirs", "theirs", 0); say("4 as 3, screw from their table of places: that is the project's own number", *doors(c)); say("5 the places of 4, truth instead of tests", *truth(c), nothing(c)); say("6 as 5, light 104 g scoop", *truth(c, scoop="light"))
    r, drag, t, hand, rover, s, heavy = c; A, B = truth(c); D = doors(c); none = ~D[0] & ~D[1]; print(f"\nOf the {100*none.mean():.0f} places where our tests say 'none', the screw or the hand-laid scoop would hold (1.5 times) in {100*(none & (A | B)).mean():.0f}. In {100*(none & (t < .05)).mean():.0f} the rover needs next to nothing.")
    print(f"Of the {100*(D[0] | D[1]).mean():.0f} where our tests say 'build', it would hold in {100*((D[0] & (rover >= 1.5*t*3.45*G) | D[1] & (heavy >= 1.5*t*3.45*G)) & (t*3.45*G <= 21)).mean():.0f}, and in {100*((D[0] | D[1]) & (t < .05)).mean():.0f} it needs next to nothing: nobody needed a machine there.")
    print("Which pass mark says no?  " + "  ".join(f"{n} {100*x.mean():.0f}" for n, x in (("wheels", ~(((lambda f, u: (f <= .49) | (u <= .49))(drag, t)))), ("scoop under 43 N", heavy < 43), ("screw under 24.5 N", hand < 24.5))))
    print("\nOne input at a time, the project's sum (tests), low end | high end"); base = 100*none.mean()
    R = []
    for n, lo, hi, who in (("pull with turning wheels: 0.2 | 0.6 of the weight in the middle", dict(need_shift=.2/float(np.median(t))), dict(need_shift=.6/float(np.median(t))), "guess"), ("the scoop digs in: 100 | 10 of 100", dict(digs=1.), dict(digs=.1), "calculated, one of four starting guesses"),
                           ("scoop holds: 1.4 times | 0.7 times", dict(scoop_f=1.4), dict(scoop_f=.7), "calculated"), ("screw at its depth: 2 times | a quarter (low sum)", dict(screw_f=2.), dict(screw_f=.25), "calculated")):
        x, y = (doors(world("theirs", "theirs", 0, **q)) for q in (lo, hi)); say(n+", low", *x); say(n+", high", *y); R.append((n, 100*(~x[0] & ~x[1]).mean(), 100*(~y[0] & ~y[1]).mean(), who))
    import json; json.dump(dict(base=base, rows=R), open(H+"/bars.json", "w"), indent=1)
    say("\npull with turning wheels as much as blocked ones, 0.5 to 0.97 (dead motors)", *doors((lambda w: (w[0], (u := np.random.default_rng(9).uniform(.5, .97, N)), u, *w[3:]))(c)))
    print("\nWhich test moves the answer most for each hour?  Chance of 'none' for THIS place, before and after the test, how far it moves on average (points). Hours: our guesses, printing not counted")
    for dig, word in ((.85, "the scoop digs in in 85 of 100, as planned"), (.5, "in 50 of 100, the middle of 10 to 100 or so")):
        w = world("theirs", "theirs", 0, digs=dig, seed=5); r, drag, t, hand, rover, sc, heavy = w; A, B = doors(w); no = ~A & ~B; p0 = no.mean(); e = lambda sd: np.exp(sd*r.standard_normal(N))
        cart = t*5*e(.2)*e(.3/6**.5); three = ((hand[:, None]*np.exp(.3*r.standard_normal((N, 3))) >= 24.5).sum(1) >= 2); lineB = np.where(r.random(N) < .8, sc > 3.5, sc < 3.5)
        res = (("sand morning 1, wheels turned (page 12), with the evening before", 6, np.digitize(cart, (2.1, 2.9))), ("small red screw, first three tries", 1.5, three.astype(int)), ("scoop in salt, line B (page 9)", 1, lineB.astype(int)), ("garden pulls, two mornings (pages 7, 8)", 9, np.zeros(N, int)), ("drill by hand (pages 4 to 6)", 3, np.zeros(N, int)))
        print(f"  {word}: before 'none' {100*p0:.0f}")
        for n, h, k in res:
            q = [(100*(k == i).mean(), 100*no[k == i].mean()) for i in np.unique(k)]; mv = sum(a/100*abs(b-100*p0) for a, b in q); print(f"    {n:66s} moves {mv:4.1f} in {h:g} h = {mv/h:4.1f} an hour   " + "  ".join(f"[{a:.0f} of 100: none {b:.0f}]" for a, b in q))
