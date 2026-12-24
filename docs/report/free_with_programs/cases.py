"""A made up rover in five cases: what does slip_back.py say?   python cases.py   writes cases.txt and cases.png
The rover is simple on purpose: it comes 90 % of the way of its wheels, or a part of it. Whether it comes out backwards is SET by the case, not calculated. So this shows the program, not the sand."""
import os, random, sys; sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import slip_back as S
V, HZ = .15, 10
def part(case, t, v):
    """(part of the wheels' way that the rover comes, times the usual current)"""
    if v < 0: return (0., 1.4) if case == 3 else (.8, 1.1)
    if case in (2, 3) and t >= 8: return max(0., .9*(1-(t-8)/1.5)), 1.4      # digs in within 1.5 s
    if case == 4 and 8 <= t < 8.2: return .1, 1.8                              # a bump, over it in 0.2 s
    if case == 5 and 8 <= t < 8.5: return .1, 1.8                              # a bump that holds it for 0.5 s: it would have come over
    return .9, 1.
NAMES = {1: "firm ground", 2: "digs in, comes out backwards", 3: "digs in, does not come out", 4: "short bump, 0.2 s", 5: "bump, 0.5 s: false alarm"}
def play(case, seconds=40, seed=0, amps=True, yes=True):
    R = random.Random(seed); s = S.SlipBack(); v = 0.; out = []
    for i in range(int(seconds*HZ)):
        t = i/HZ; p, c = part(case, t, v); moved = v*p/HZ+R.gauss(0, .0012); a = s.update(t, V, moved, (.8*c*R.gauss(1, .05) if v else 0.) if amps else None, yes); v = a.speed; out.append((t, a))
    return out
def pieces(out):
    q = []
    for t, a in out:
        if not q or q[-1][1] != a.word: q.append([t, a.word, a.why])
    return q
def text(case):
    o = play(case); q = pieces(o); e = o[-1][1]; n = sum(w == S.CREEP for _, w, _ in q)
    if n > 2: k = [i for i, x in enumerate(q) if x[1] == S.CREEP]; q = q[:k[0]+2]+[[q[k[1]][0], "...", f"{n-1} more pushes back, a look after each"]]+[[o[-1][0]-sum(a.why == e.why for _, a in o)/HZ+1/HZ, e.word, e.why]]
    return [f"{case}. {NAMES[case]}"]+[f"   {t:5.1f} s  {w:10s}  {y}" for t, w, y in q]
def many(case, n=200, **k):
    """over n runs: how often it stopped the wheels, how long after 8.0 s (middle, longest), how it ended"""
    T, end = [], []
    for i in range(n):
        o = play(case, seed=i, **k); f = next((t for t, a in o if a.word != S.GO), None); end.append(o[-1][1].word if o[-1][1].word != S.STOP else "came back"); T += [f-8] if f is not None else []
    T.sort(); return f"{NAMES[case]:32s} wheels off in {len(T):3d} of {n}"+(f", {T[len(T)//2]:.1f} s after it began (longest {T[-1]:.1f})" if T else "")+", end: "+", ".join(f"{e} {end.count(e)}" for e in sorted(set(end)))
if __name__ == "__main__":
    t = "\n".join(l for c in NAMES for l in text(c)+[""])+"\n200 runs each, with a current meter:\n"+"\n".join(many(c) for c in NAMES)+"\n\n200 runs each, without:\n"+"\n".join(many(c, amps=False) for c in NAMES)+"\n"; open(H+"/cases.txt", "w").write(t); print(t)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11}); C = {S.GO: "#2a78d6", S.STOP: "#c9c9c9", S.CREEP: "#eda100", S.GIVE_UP: "#c9302c"}; f, a = plt.subplots(figsize=(9, 3.2))
    for c in NAMES:
        o = play(c); q = pieces(o); ends = [x[0] for x in q[1:]]+[o[-1][0]+1/HZ]
        for (t0, w, _), t1 in zip(q, ends): a.barh(-c, t1-t0, left=t0, color=C[w], height=.62)
    for w, x in C.items(): a.barh(0, 0, color=x, label=w)
    a.axvline(8, color="#111", lw=1, ls=(0, (3, 3))); a.text(8.2, -.42, "it happens", fontsize=9.5); a.set(yticks=[-c for c in NAMES], yticklabels=list(NAMES.values()), xlim=(0, 40), ylim=(-5.5, -.15), xlabel="seconds")
    [a.spines[k].set_visible(False) for k in ("top", "right", "left")]; a.tick_params(axis="y", length=0); a.legend(ncol=4, loc="lower center", bbox_to_anchor=(.4, 1.0), frameon=False); f.savefig(H+"/cases.png", dpi=150, bbox_inches="tight")
