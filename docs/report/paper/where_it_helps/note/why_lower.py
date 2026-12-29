"""From the first run (67, 68) to the last (45, 44): which corrected rule took how much away. One after the other, set 1.  python why_lower.py -> why_lower.txt"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../system"); import chain as C; from chain import *
H = os.path.dirname(os.path.abspath(__file__)); NOW = dict(P); K = dict(SITS=dict(SITS), HOLD=dict(HOLD), WHOLE=dict(WHOLE)); L = dict(M["light launcher, cocks itself"]); A = dict(M["arm, sets every 4 m"])
q = dict(P, sinks=False, alarm=.72, stop=(0., .6), down=0., least=0., again=1., throw=4.6, fooled=0., test=25/7.33); SITS.update(B2=.70, C=.75); HOLD.update(B2=50.); WHOLE.update(B2=1.); L["mass"] = (.85, 1.2); A["mass"] = (1.4, 1.6); o = []
def show(n):
    w = rovers(40000, 1, q)
    if q["down"] == 0: pass
    l, a = pc(play(w, q, **L)), pc(play(w, q, **A)); o.append((n, good(l), good(a), a["stays out, safe"]))
show("first run (almost: the arm's line is counted from the start)")
q["down"] = .5; show("half of the slopes go down, not up")
q["alarm"] = .60; show("the alarm comes in time in 60, not 72 of 100")
q["stop"] = (0., 1.); show("the rover stands deeper when it stops")
SITS.update(K["SITS"]); HOLD.update(K["HOLD"]); WHOLE.update(K["WHOLE"]); show("blade sits 60 not 70 or 75, breaks more often")
q.update(again=.6, throw=3.); show("2nd and 3rd throw work less often, shorter throw")
q.update(least=.1, fooled=.05, test=5.); L["mass"] = LIGHT; A["mass"] = (1.5, 1.9); show("the rest: smallest need, stronger test, heavier sets")
q["sinks"] = True; show("the rope exit sinks with the rover: tipping was counted too hard")
t = "CALCULATED FROM GUESSES, set 1. Rovers out of 100: light launcher that cocks itself | arm that sets every 4 m (+ stays out)\n"; b = None
for n, l, a, s in o: t += f"{n:64s}{l:5.1f} {'' if b is None else format(l-b[0], '+.1f'):>6s} |{a:5.1f} {'' if b is None else format(a-b[1], '+.1f'):>6s} (+{s:.0f})\n"; b = l, a
open(H+"/why_lower.txt", "w").write(t); print(t)
