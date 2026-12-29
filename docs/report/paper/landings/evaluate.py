"""Reads the landings and prints all numbers of RESULT.md:   python evaluate.py CSV_FOLDER [OUT_FOLDER: writes the figures and the small tables]"""
import csv, glob, math, os, sys
from collections import Counter, defaultdict
D = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else None
COL = "n,cls,v0,wind,brake,mu,slope,phi,A,L,first,vhit,angle,rest,restTilt,slide,time1,result,fault,moves,leg,arms,secs,tilt,tipL,tipR,turnsRest,turnsEnd,caught,moved,legT,simS".split(",")
CL = ["flat", "bumps 1 to 5 cm", "slope 5 to 25 deg", "loose stones", "all together"]; START = 1000


def load(v):
    R = {}
    for f in sorted(glob.glob(f"{D}/{v}_[0-4]_*.csv")):
        for q in csv.reader(open(f)):
            if len(q) != len(COL): continue
            r = {k: (x if k in ("first", "rest", "result") else float(x)) for k, x in zip(COL, q)}; r["cls"] = int(r["cls"]); r["n"] = int(r["n"])
            r["upright"] = r["result"] == "upright" and r["tilt"] < 45; r["touch"] = r["upright"] and min(r["tipL"], r["tipR"]) >= 0; r["deep"] = r["upright"] and min(r["tipL"], r["tipR"]) >= 25
            r["wrap"] = r["turnsEnd"] >= 0.75; r["ok"] = r["touch"] and not r["wrap"]; R[(r["cls"], r["n"])] = r
    return R


def wilson(k, n, z=1.96):
    if not n: return 0, 0, 1
    p = k / n; d = 1 + z * z / n; c = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return p, max(0, c - h), min(1, c + h)


fl = lambda x: math.floor(1000 * x + 1e-9) / 10                               # never round up
def pc(L, key):
    L = list(L); k = sum(bool(key(r) if callable(key) else r[key]) for r in L); p, a, b = wilson(k, len(L)); return f"{k} of {len(L)} = {fl(p):.1f} % ({fl(a):.1f} to {math.ceil(1000 * b - 1e-9) / 10:.1f})"


down = lambda x: math.trunc(10 * x) / 10                                   # a change, cut towards zero
def med(L): L = sorted(L); return (L[len(L) // 2], L[int(0.9 * len(L))], L[-1]) if L else (0, 0, 0)
def paired(A, B, key, sel=lambda r: True):
    K = [k for k in A if k in B and sel(A[k])]; b = sum(A[k][key] and not B[k][key] for k in K); c = sum(B[k][key] and not A[k][key] for k in K); n = len(K); d = (c - b) / n; s = math.sqrt(max(b + c - (c - b) ** 2 / n, 1e-9)) / n; return n, b, c, 100 * d, 100 * (d - 1.96 * s), 100 * (d + 1.96 * s)


if __name__ == "__main__":
    T0 = load("today"); V = sorted({os.path.basename(f).rsplit("_", 3)[0] for f in glob.glob(D + "/*.csv")} - {"today"})
    M = [r for r in T0.values() if r["n"] >= START]; print("MAIN today", len(M), dict(Counter(r["result"] for r in M)))
    if M:
        ok_ = lambda L, k: pc(L, k)
        for k, nm in (("upright", "stands upright"), ("touch", "both drills reach the ground"), ("deep", "both drills 25 mm or more"), ("wrap", "rope 3/4 turn or more round the body at the end"), (lambda r: r["turnsRest"] >= 0.75, "rope round the body after landing"), ("caught", "rope touches leg or arms at the end"), ("ok", "GOOD: both drills reach, rope not round")): print(f"  {nm:52s} all {ok_(M, k)}"); [print(f"      {CL[c]:20s} {ok_([r for r in M if r['cls'] == c], k)}") for c in range(5)]
        L = [r for r in M if r["rest"] != "none"]; print("first touch", Counter(r["first"] for r in M), "\nrest", Counter(r["rest"] for r in L)); print("nose angle at touch: median, 90 %", med([-r["angle"] for r in M])[:2], "speed", med([r["vhit"] for r in M]))
        for c in range(5): print("  slide", CL[c], "median %.2f  9 of 10 under %.2f  most %.2f m" % med([r["slide"] for r in L if r["cls"] == c]), " moved while righting median %.2f, 9 of 10 under %.2f" % med([r["moved"] for r in L if r["cls"] == c and r["result"] == "upright"])[:2])
        for a in ("belly", "side", "back", "upended"): Q = [r for r in L if r["rest"] == a]; print("  from", a, len(Q), "good", pc(Q, "ok"), "moves", sorted(Counter(int(r["moves"]) for r in Q if r["touch"]).items()), "leg flips", sorted(Counter(int(r["leg"]) for r in Q if r["touch"]).items()))
        Q = [r for r in M if r["touch"]]; print("moves to upright (good ones)", sorted(Counter(int(r["moves"]) for r in Q).items()), "leg used in", pc(Q, lambda r: r["leg"] > 0), "seconds median, 9 of 10", med([r["secs"] for r in Q])[:2])
        B = [r for r in L if r["rest"] == "back"]; print("on the back, up after the FIRST leg flip", pc(B, lambda r: r["touch"] and r["leg"] == 1))
        print("why not good:", Counter("rope" if r["touch"] else "a drill hangs in the air" if r["upright"] else "wrongly called upright" if r["result"] == "upright" else r["result"] for r in M if not r["ok"]))
        q = lambda r: r["ok"] or (r["result"] == "gave up" and r["tilt"] < 45 and min(r["tipL"], r["tipR"]) >= 0 and not r["wrap"]); print("gave up although it lies under 45 deg to the ground and both drills would reach:", sum(q(r) and not r["ok"] for r in M), "of", sum(r["result"] == "gave up" for r in M), "that gave up. If the program drilled there instead: good would be", pc(M, q)); [print(f"      {CL[c]:20s} {pc([r for r in M if r['cls'] == c], q)}") for c in range(5)]
        print("reasons on 'all together':", Counter(("rope" if r["touch"] else "drill in the air" if r["upright"] else "slid or rolled over 1 m" if r["result"] in ("slid away", "off the field") else "gave up, lies fairly right" if r["tilt"] < 45 else "gave up on its side" if r["tilt"] < 110 else "gave up on its back") for r in M if r["cls"] == 4 and not r["ok"]))
        print("false 'upright' of the program", pc([r for r in M if r["result"] == "upright"], lambda r: r["tilt"] >= 45 or min(r["tipL"], r["tipR"]) < 0))
        BINS = {}
        for c in range(5):
            for r in M:
                if r["cls"] != c: continue
                b = CL[c]
                if c == 1: b = f"bumps {'over 3.5' if r['A'] > 35 else '2 to 3.5' if r['A'] > 20 else 'under 2'} cm, " + ("closer than 20 cm" if r["L"] < 200 else "20 to 40 cm apart")
                if c == 2: b = f"slope {'20 to 25' if r['slope'] > 20 else '15 to 20' if r['slope'] > 15 else '5 to 15'} deg, " + ("slippery (friction under 0.5)" if r["mu"] < 0.5 else "friction 0.5 and more")
                if c == 4: b = ("slope over 15 deg" if r["slope"] > 15 else "slope under 15 deg") + f" with stones and bumps {'over 3.5' if r['A'] > 35 else '2 to 3.5' if r['A'] > 20 else 'under 2'} cm"
                BINS.setdefault(b, []).append(r)
        print("KINDS OF GROUND, worst first"); [print(f"  {b:70s} {pc(L, 'ok')}   mostly: {Counter('rope' if r['touch'] else 'drill in the air' if r['upright'] else 'wrongly upright' if r['result'] == 'upright' else r['result'] for r in L if not r['ok']).most_common(2)}") for b, L in sorted(BINS.items(), key=lambda q: sum(r["ok"] for r in q[1]) / len(q[1]))]
    W = {"flat": (0,), "rough": (1, 4)}
    for part, sel in (("TRIAL", lambda r: r["n"] < START), ("MAIN", lambda r: r["n"] >= START)):
        for v in V:
            B = load(v); n = sum(1 for k, r in B.items() if sel(r) and k in T0)
            if not n: continue
            for key in ("ok", "touch"): q = paired(T0, B, key, sel); print(f"{part} {v:14s} {key:6s} n {q[0]}  lost {q[1]} won {q[2]}  change {down(q[3]):+.1f} points ({q[4]:+.1f} to {q[5]:+.1f})", end="   ")
            K = [k for k in T0 if k in B and sel(T0[k])]; bk = lambda R: sum(R[k]["rest"] == "back" for k in K); wr = lambda R: sum(R[k]["wrap"] for k in K); sl = lambda R: med([R[k]["slide"] for k in K])[0]; cg = lambda R: sum(R[k]["caught"] for k in K)
            print(f"on back {bk(T0)}->{bk(B)} rope round {wr(T0)}->{wr(B)} caught {cg(T0)}->{cg(B)}"); 
            if part == "MAIN":
                print("   ", v, "good", pc([r for r in B.values() if sel(r)], "ok"))
                for c in range(5): q = paired(T0, B, "ok", lambda r: sel(r) and r["cls"] == c); print(f"      {CL[c]:20s} {pc([r for r in B.values() if sel(r) and r['cls'] == c], 'ok')}   change {down(q[3]):+.1f} ({q[4]:+.1f} to {q[5]:+.1f})")
