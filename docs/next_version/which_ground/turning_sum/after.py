"""AFTER the exam was failed: would another setting have saved the sum? Not an exam, only a look. Nothing from here is used.   python after.py   writes after.txt
Tried: with and without the two corrections; sand behind the wheel 0 / 0.25 / 0.5 / 0.9 of the depth; rubbing between wheel and sand 0.6 / 0.7 / 0.85 / 1 of that inside the sand; stickiness of the sand as printed or 0. 64 settings."""
import math, os, statistics as st, sys; sys.dont_write_bytecode = True
import wheel_sum as M, exam as E
def errors(corr, back, rub, stick):
    M.KAPPA = back; r = []
    for L in E.LAB.values():
        kc, kp, n, c, phi, K = L["soil"]; soil = (kc, kp, n, c*stick, math.degrees(math.atan(math.tan(math.radians(phi))*rub)), K)
        r.append(st.median(abs(M.wheel(L["load"], u["r"], u["b"], s, soil, u["rib"], corr)[0]*L["load"]-q)/q for u in L["runs"] for s, q in u["pull"].items()))
    return r
A = [(c, b, r, s, errors(c, b, r, s)) for c in (True, False) for b in (0, .25, .5, .9) for r in (.6, .7, .85, 1) for s in (0, 1)]
ok = lambda e: [x <= .3 for x in e]; n = [sum(ok(a[4])) for a in A]
t = [f"{len(A)} settings. Laboratories passed: "+", ".join(f"{k} of 4 with {n.count(k)}" for k in sorted(set(n))), "ribbed wheels (A and D) both pass with "+str(sum(ok(a[4])[0] and ok(a[4])[3] for a in A))+", smooth wheels (B and C) both pass with "+str(sum(ok(a[4])[1] and ok(a[4])[2] for a in A))+", all four with "+str(n.count(4)), "", "corrections, sand behind, rubbing, stickiness: middle error A B C D"]
t += [f"{'yes' if c else 'no '} {b:4} {r:4} {s}: "+" ".join(f"{x*100:4.0f} %" for x in e) for c, b, r, s, e in A]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "after.txt"), "w").write("\n".join(t)+"\n"); print("\n".join(t[:3]))
