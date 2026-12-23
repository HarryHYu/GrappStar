"""How should the thread grow behind the point? Small search for ends c, d, e. Score = mean share over the four sums. Run: python search.py (under a minute)"""
import bite
from bite import *
VAR = {}
for kind_ in "cde":
    for end in (9, 14, 20, 28, 36):
        for load in (1.0, .7):
            for core in ((3.2, 11), (2.2, 11)) if kind_ == "c" else ((4.9, 0),):
                if kind_ == "c": c = after40(np.interp(S, [0, core[1], 14.4, 34], [.8, core[0], 4.9, 4.9]), tod_c); o = np.where(S < .8, 0, np.interp(S, [.8, end], [2.4, 13.])); d = D_(c, np.maximum(o, np.where(S < .8, 0, c + .8)), .5, load, .18)
                elif kind_ == "d": c = after40(np.full_like(S, 4.9), tod_c); o = np.where(S < 1.5, 0, np.interp(S, [1.5, end], [5.8, 13.])); d = D_(c, np.maximum(o, np.where(S < 1.5, 0, c + .8)), .5, load, .18, cut=(1.5, .5))
                else: c = after40(np.where(S < 10.2, 0, np.interp(S, [10.2, 13, 34], [2.6, 4.9, 4.9])), tod_c); o = np.where(S < 13.2, 0, np.interp(S, [13.2, max(end, 16)], [5.4, 13.])); d = D_(c, np.maximum(o, np.where(S < 13.2, 0, c + .8)), .5, load, .18, wire=1.57, wr=4., wl=10.2)
                VAR[f"{kind_} thread full at {end} mm, underside {'45' if load == 1 else '55'} deg, core {core[0]}"] = d
VAR["a today"] = DES["a today"]
def j(n):
    bite.DES[n] = VAR[n]; o = []
    for soil, g in (("dug bed", 150), ("dug bed", 300), ("settled loam", 300), ("settled loam", 500), ("settled loam", 1000)):
        o.append(np.mean([share_in(*job((n, soil, k, t))[1:], g * .00981, 40) for k in (0, 1) for t in (True, False)]))
    return n, o
if __name__ == "__main__":
    with Pool() as p: r = p.map(j, list(VAR), chunksize=2)
    print("mean share %, 40 mm in: bed 150 g, bed 300 g, loam 300 g, loam 500 g, loam 1000 g")
    for n, o in sorted(r, key=lambda t: (t[0][0], -sum(t[1]))): print(f"{n:62s}" + " ".join(f"{x:5.0f}" for x in o) + f"   sum {sum(o):.0f}")
