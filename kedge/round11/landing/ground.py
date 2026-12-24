"""How far and how hard does the folded dart stop, straight onto nose, flank, tail, belly or back?   python ground.py -> ground.json, ground.txt
Real outer shape (out39) as a height map: every spot of the dart that is under the surface feels the hardness q. No tumbling, all the speed INTO the ground goes into this one hit: careful side.
q (MPa): dug bed 0.15, moist lawn 0.5, settled soil 1.0, dry hard 2.0 (GUESSED; range of kedge/soil/SOIL_CHECK.md 4.3). Stone: elastic, see stone()."""
import os, json, math, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); O = H+"/../../out39/"; J = json.load(open(O+"parts.json")); PP = {p["name"]: p for p in J["parts"]}; M = json.load(open(O+"mass_props.json"))["totals"]["folded"]["mass_g"] / 1000; G = 9.81; S = .5
SOIL = {"dug bed": .15, "moist lawn": .5, "settled soil": 1.0, "dry hard": 2.0}; WAY = {"nose": (0, -1), "tail": (0, 1), "flank": (1, 1), "belly": (2, -1), "back": (2, 1)}; NECK = 76.   # x where the arm's neck ends inside the drill's sleeve
def pts(n):
    z = np.load(O+n+".npz"); v = np.asarray(z["v"], float); q = PP[n]
    while True:
        v = v+np.array(q["pos"], float)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    m = trimesh.Trimesh(v, z["f"], process=False); np.random.seed(1); return np.vstack([m.vertices, trimesh.sample.sample_surface(m, int(m.area*40), seed=1)[0]])
OUT = [n for n in PP if n in ("frame", "nose", "tail_plate", "cover_top", "cover_belly", "hatch", "cap_L", "cap_R", "righting_leg", "camera_dummy") or n.endswith("auger") or n in ("drill_leg_L", "drill_leg_R")]
P = [(n, pts(n)) for n in OUT]
def hmap(way):
    ax, s = WAY[way]; o = [i for i in range(3) if i != ax]; XY = np.vstack([p[:, o] for _, p in P]); D = np.hstack([p[:, ax]*s for _, p in P]); I = np.hstack([np.full(len(p), i) for i, (_, p) in enumerate(P)])
    k = np.floor((XY-XY.min(0))/S).astype(int); key = k[:, 0]*100000+k[:, 1]; r = np.lexsort((-D, key)); u, f = np.unique(key[r], return_index=True); j = r[f]; return dict(d=D.max()-D[j], part=I[j], xy=XY[j], o=o)
def curve(h, dmax=140, n=1401):
    d = np.linspace(0, dmax, n); s = np.sort(h["d"]); return d, np.searchsorted(s, d)*S*S            # depth mm, area mm2
def stop(h, q, v):
    d, A = curve(h); F = q*A; E = np.cumsum((F-M*G)*np.gradient(d))/1e3; e = .5*M*v*v; i = int(np.searchsorted(E, e)); i = min(i, len(d)-1); return d[i], F[:i+1].max()
if __name__ == "__main__":
    out = []; say = lambda t="": (print(t), out.append(t)); R = {}; HM = {w: hmap(w) for w in WAY}
    say(f"dart {M*1000:.0f} g. Speed INTO the ground 3.1 m/s = fall from 0.5 m, 4.4 = 1 m, 5 = a throw of 7 m/s coming in at 45 degrees, 6.5 and 8 = the same steeper and faster. CALCULATED")
    say(f"{'':8s}{'ground':14s}"+"".join(f"{v:>5.1f} m/s: mm    N     g |" for v in (3.1, 4.4, 5., 6.5, 8.)))
    for w, h in HM.items():
        for s, q in SOIL.items():
            l = f"{w:8s}{s:14s}"
            for v in (3.1, 4.4, 5., 6.5, 8.):
                d, F = stop(h, q, v); m = h["d"] < d; sh = {n: float(q*S*S*(m & (h["part"] == i)).sum()) for i, (n, _) in enumerate(P)}; aug = [i for i, (n, _) in enumerate(P) if n.endswith("auger")]; x = {}
                if w in ("flank", "belly", "back"):
                    for i in aug:
                        a = m & (h["part"] == i) & (h["xy"][:, 0] > NECK); x[P[i][0]] = (float(q*S*S*a.sum()), float((q*S*S*(h["xy"][a, 0]-NECK)).sum()))
                R[f"{w}|{s}|{v}"] = dict(mm=float(d), N=float(F), g=float(F/M/G), share={k: round(b, 1) for k, b in sh.items() if b > 1}, drill={k: [round(b[0], 1), round(b[1])] for k, b in x.items()}); l += f"{d:12.0f}{F:6.0f}{F/M/G:6.0f} |"
            say(l)
    json.dump(R, open(H+"/ground.json", "w"), indent=0)
    say("\nflank, 5 m/s: who carries it (N), and the bending of the drill behind the end of the arm's neck (N mm)")
    for s in SOIL: r = R[f"flank|{s}|5.0"]; say(f"  {s:14s}{r['share']}  {r['drill']}")
    open(H+"/ground.txt", "w").write("\n".join(out)+"\n")
