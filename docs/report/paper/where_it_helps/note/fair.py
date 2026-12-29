"""Numbers for the paper after the referee: leave out rovers that can simply reverse; anchor alone; all slopes up or down. CALCULATED FROM GUESSES.  python fair.py -> fair.txt"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../system"); from chain import *
B1, B2 = "backs out, also without the alarm", "backs out because of the alarm"; L, A = M["light launcher, cocked by hand"], M["arm, sets every 4 m"]; o = []
for two in (False, True):
    w = rovers(40000, 1, P, two=two); a = play(w, P, **L); r = play(w, P, **A); alone = play(w, P, **dict(L, alarm=False, back=False)); na = play(w, P, **dict(L, alarm=False)); can = a[B1]; k = ~can; m = lambda v: 100*float(v[k].mean())
    o += [f"SET {1+two}", f"  can reverse without any alarm: {100*can.mean():.1f} of 100 that cannot go on forward; motors dead {100*w['dead'].mean():.0f}, uphill {100*(w['b'] > 0).mean():.0f}",
          f"  of the OTHERS: saved by alarm and reversing {m(a[B2]):.1f}, by the thrown anchor after that {m(a['anchor']):.1f}; arm every 4 m: alarm {m(r[B2]):.1f}, anchor {m(r['anchor']):.1f}, stays out {m(r['stays out, safe']):.1f}",
          f"  the other order, thrown anchor without alarm: {m(na['anchor']):.1f}; alarm and anchor together {m(a[B2])+m(a['anchor']):.1f}", f"  of all: thrown anchor alone, no alarm, no reversing: {100*alone['anchor'].mean():.1f}"]
    for nm, d in (("all uphill", 0.), ("all downhill", 1.)): q = dict(P, down=d); t = pc(play(rovers(40000, 1, q, two=two), q, **L)); o.append(f"  {nm}: alarm and reversing {t[B1]+t[B2]:.0f} (without alarm {t[B1]:.0f}), thrown anchor {t['anchor']:.0f}")
    lo = []
    for k_, v_ in (("drag_turning", 1.5), ("drag_turning", 2/3), ("push", .5), ("push", 1.3), ("hold", .6), ("hold", 1.5), ("alarm", .35), ("alarm", .9), ("tipping", .5), ("tipping", 1.), ("dead", .3), ("dead", .05), ("whole", .7), ("whole", 1.1)): q = dict(P, **{k_: v_}); lo.append((pc(play(rovers(40000, 1, q, two=two), q, **L))["anchor"], k_, round(v_, 2)))
    o.append(f"  thrown anchor, one guess changed: from {min(lo)} to {max(lo)}")
open(HERE+"/fair.txt", "w").write("CALCULATED FROM GUESSES. Light launcher, one throw.\n"+"\n".join(o)+"\n"); print("\n".join(o))
