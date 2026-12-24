"""Counts from out/*.json.   python table.py > out/table.txt     ranges: exact 95 % ranges (Poisson for false alarms, Clopper-Pearson for missed)"""
import json, glob, os, statistics as st
from scipy.stats import chi2, beta
H = os.path.dirname(os.path.abspath(__file__)); ORDER = ["clean", "motion blur", "grass in wind", "own shadow", "sun into the lens", "rolling shutter shake", "wheel in the picture", "low light", "plain sand", "camera 10 deg off", "frame drops", "rover sinks as it digs", "30 pictures a second", "garden afternoon"]
def poi(k, m): return (chi2.ppf(.025, 2*k)/2 if k else 0)/m, chi2.ppf(.975, 2*k+2)/2/m
def cp(k, n): return (beta.ppf(.025, k, n-k+1) if k else 0), (beta.ppf(.975, k+1, n-k) if k < n else 1)
print(f"{'condition':34s}{'false/10min (range)':>24s}{'clips':>7s}{'false STUCK':>12s} |{'missed (range)':>20s}{'1.5s':>6s}{'3s':>5s}{'5s':>5s}{'7s':>5s} median lead s{'':6s}{'2 s early (5,7 s)':>18s}{'STUCK never':>12s} | saw, seen/true, scatter")
have = {}
for f in sorted(glob.glob(H+"/out/*.json")):
    for r in json.load(open(f)): have.setdefault(r["cond"]+("" if "tag" not in r else ", "+r["tag"]), []).append(r)
for c in [k for k in ORDER if k in have]+[k for k in have if k not in ORDER]:
    R = have[c]; A = [r for r in R if r["dig"] is None]; G = [r for r in R if r["dig"]]; k = sum(len(r["warns"]) for r in A); m = len(A)/10; lo, hi = poi(k, m)
    # a warning helps when it comes after the slip began and before the stop
    lead = [next((r["stop"]-w for w in r["warns"] if r["T0"] <= w), -99) for r in G]; miss = [l <= 0 for l in lead]; n = len(G); a, b = cp(sum(miss), n) if n else (0, 1)
    by = {g: st.median([l for l, r in zip(lead, G) if r["dig"] == g]) for g in (1.5, 3, 5, 7) if any(r["dig"] == g for r in G)}; mis = {g: sum(q for q, r in zip(miss, G) if r["dig"] == g) for g in by}
    e = [l >= 2 for l, r in zip(lead, G) if r["dig"] >= 5]; md = lambda s: st.median([r[s] for r in A if r[s] is not None] or [0])
    print(f"{c:34s}{10*k/len(A):8.1f} ({10*lo*m/len(A):.1f} to {10*hi*m/len(A):.1f}){'':3s}{sum(1 for r in A if r['warns']):4d}/{len(A)}{sum(1 for r in A if r['stuck_times']):9d}/{len(A)} |{sum(miss):4d}/{n} ({100*a:.0f} to {100*b:.0f} %)  "+" ".join(f"{mis[g]:4d}" for g in by)+"   "+" ".join(f"{q:5.1f}" if q > -50 else " none" for q in by.values())+f"{sum(e):10d}/{len(e)}{sum(1 for r in G if r['stuck'] is None):12d}/{n} | {md('saw'):.2f}, {md('seen'):.2f}, {md('scatter'):.2f}")
