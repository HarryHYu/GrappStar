"""The first evening with the plastic dart, played on the real shapes (kedge/out37): does every part still go in, in the order of the page?  python paths.py -> paths.txt
Every new part is moved along its way in steps of 0.5 mm against everything that is in already. Overlap in mm3; under 0.05 = free."""
import json, os, math, numpy as np, trimesh, manifold3d as mf
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+"/../../../kedge/out37"; J = {p["name"]: p for p in json.load(open(OUT+"/parts.json"))["parts"]}
def M(n):
    p = J[n]; d = np.load(f"{OUT}/{n}.npz"); q = J[p["parent"]] if p.get("parent") else p; return trimesh.Trimesh(np.asarray(d["v"], float)+np.array(q.get("pos") or (0, 0, 0)), d["f"], process=False)
def m_(m): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
def roll(x, z0): m = trimesh.creation.cylinder(5.2, 33, sections=48); m.apply_translation((x, 0, z0+16.5)); return m
def arm(s): return [f"drill_leg_{s}", f"drill_leg_{s}_auger", f"drill_leg_{s}_wire"]
SCR = M("screws").split(only_watertight=False)
near = lambda x, y, z: min(SCR, key=lambda m: np.linalg.norm(m.centroid-np.array([x, y, z])))
def way(new, inn, d, dist, base=(0, 0, 0), step=.5):
    d, base = np.array(d, float), np.array(base, float); A = [(n if isinstance(n, str) else "screw", m_(M(n) if isinstance(n, str) else n)) for n in new]; B = [(n if isinstance(n, str) else "screw", m_(M(n) if isinstance(n, str) else n)) for n in inn]; w = {}
    for t in np.arange(dist, -1e-6, -step):
        for a, ma in A:
            q = ma.translate(tuple(d*t+base))
            for b, mb in B:
                v = float((q^mb).volume()); k = f"{a} / {b}"
                if v > .05 and v > w.get(k, (0, 0))[0]: w[k] = (round(v, 1), float(t))
    return w
if __name__ == "__main__":
    o = []; say = lambda t, w: (o.append(f"{t}: "+("free" if not w else "; ".join(f"{k} {v[0]} mm3, {v[1]:g} mm before the end" for k, v in sorted(w.items(), key=lambda q: -q[1][0])[:4]))), print(o[-1], flush=True))
    hs = near(23, 0, -14); sh = ["coupler_L", "coupler_R"]; body = ["frame", "leg_carrier", "deck", "deck2"]; closed = body+sh+["hatch", "cover_belly", "cover_top", "tail_plate"]
    say("holder up from below", way(["leg_carrier"], ["frame"], (0, 0, -1), 40)); say("lower tray from the tail", way(["deck"], ["frame", "leg_carrier"], (1, 0, 0), 130)); say("upper tray", way(["deck2"], ["frame", "leg_carrier", "deck"], (1, 0, 0), 130))
    for s, y in (("L", 1), ("R", -1)): say(f"round shaft {s}", way([f"coupler_{s}"], body, (0, y, 0), 30))
    say("lid down", way(["hatch"], body+sh, (0, 0, 1), 30, (4, 0, 0))); say("lid forward", way(["hatch"], body+sh, (1, 0, 0), 4))
    say("belly cover, holder's screw in", way(["cover_belly"], body+sh+["hatch", hs], (1, 0, 0), 150)); say("top cover", way(["cover_top"], body+sh+["hatch", "cover_belly"], (1, 0, 0), 130)); say("tail cover", way(["tail_plate"], body+["cover_belly", "cover_top"], (1, 0, 0), 20))
    say("SHEET: leg down, arms and caps on", way(["righting_leg"], closed+arm("L")+arm("R")+["cap_L", "cap_R"], (0, 0, 1), 40)); say("PAGE: leg down, no arms, no caps", way(["righting_leg"], closed, (0, 0, 1), 40))
    for s, y in (("L", 1), ("R", -1)):
        say(f"PAGE: arm {s} on, leg already lies there", way(arm(s), closed+["righting_leg"], (0, y, 0), 30)); say(f"six-sided piece {s}, arm on", way([f"leg_coupler_{s}"], closed+["righting_leg"]+arm(s), (0, y, 0), 30)); say(f"cap {s}", way([f"cap_{s}"], closed+["righting_leg", f"leg_coupler_{s}"]+arm(s), (0, y, 0), 20))
    one = ["frame"]; say("ONE HOUR: leg down, only the body", way(["righting_leg"], one, (0, 0, 1), 40)); s6 = ["leg_coupler_L", "leg_coupler_R"]
    for s, y in (("L", 1), ("R", -1)): say(f"ONE HOUR: six-sided piece {s}", way([f"leg_coupler_{s}"], one+["righting_leg"], (0, y, 0), 30)); say(f"ONE HOUR: cap {s}", way([f"cap_{s}"], one+["righting_leg"]+s6, (0, y, 0), 20))
    F = [(n, m_(M(n))) for n in one+["cap_L", "cap_R"]]; w = {}; ax = M(s6[0]).bounds.mean(0)
    for a in range(0, 181, 5):
        for n in ["righting_leg"]+s6:
            m = M(n); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(-a), [0, 1, 0], [ax[0], 0, ax[2]]))
            for k, b in F:
                v = float((m_(m)^b).volume())
                if v > .05: w[f"{n} / {k} at {a} degrees"] = (round(v, 1), 0)
    say("ONE HOUR: leg swings from the back to straight out in front, 0 to 180 degrees", w)
    c = M("coupler_L").bounds; k = M("leg_coupler_L").bounds; f = M("frame").bounds
    o.append(f"round shaft: from y {c[0][1]:.1f} to {c[1][1]:.1f}, six-sided piece from {k[0][1]:.1f} to {k[1][1]:.1f}; a card roll 10.4 thick ends at 5.2")
    for n in ("frame", "cover_top", "cover_belly", "deck", "deck2", "hatch", "righting_leg", "leg_carrier", "cap_L", "coupler_L", "leg_coupler_L", "tail_plate", "drill_leg_L", "drill_leg_L_auger"): o.append(f"{n:18} {np.round(M(n).extents, 1)}")
    print("\n".join(o[-15:])); open(HERE+"/paths.txt", "w").write("\n".join(o)+"\n")
