"""All-together ground with friction and bounce a third lower and higher, and why landings fail there:   python sens.py FOLDER"""
import sys, os, csv, math; F = sys.argv[1]; sys.argv[1] = F + "/csv"; import evaluate as E
from collections import Counter
T = {k: r for k, r in E.load("today").items() if k[0] == 4 and k[1] < 60}
def why(r):
    if r["ok"]: return "good"
    if r["touch"]: return "rope round the body"
    if r["upright"]: return "one or both drills in the air"
    if r["result"] in ("slid away", "off the field"): return "slid or rolled more than about 1 m"
    if r["tilt"] >= 110: return "gave up, on its back"
    if r["tilt"] >= 45: return "gave up, on its side"
    return "gave up although it lies fairly right (under 45 deg to the ground)" + (", both drills would reach" if min(r["tipL"], r["tipR"]) >= 0 else ", a drill in the air")
if __name__ == "__main__":
    print("as it is", len(T), Counter(why(r) for r in T.values()).most_common())
    for f in ("0.6667", "1.3333"):
        os.makedirs(F + "/s" + f, exist_ok=True); open(f"{F}/s{f}/today_4_00000_00060.csv", "w").write(open(f"{F}/sens/{f}.csv").read()); E.D = F + "/s" + f; R = E.load("today"); print(f, len(R), "good", E.pc(R.values(), "ok"), "change %.1f (%.1f to %.1f)" % E.paired(T, R, "ok")[3:], Counter(why(r) for r in R.values() if not r["ok"]).most_common())
    mu = sorted(r["mu"] for r in T.values()); print("friction", mu[0], mu[-1])
