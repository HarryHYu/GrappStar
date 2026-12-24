"""The leg with a curved foot twice as long (grown only towards the nose): what does it meet when folded, while it swings, and in the launcher?  CALCULATED from the print meshes.
python fold.py [DIR]  -> fold.txt; DIR gets a copy of out39 with the long foot, for launcher_fit.py"""
import os, sys, json, shutil, numpy as np, trimesh, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); K = H+"/../.."; O = K+"/out39/"; J = json.load(open(O+"parts.json")); PP = {p["name"]: p for p in J["parts"]}; HX, HZ = 33., 14.5
def mani(v, f):
    m = m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)); m.merge()
    try: return m3.Manifold(m)
    except Exception: pass
    r = []                                                    # body by body; what is not closed is left out and named
    for c in trimesh.Trimesh(v, f, process=True).split(only_watertight=False):
        try: r.append(m3.Manifold(m3.Mesh(vert_properties=np.asarray(c.vertices, np.float32), tri_verts=np.asarray(c.faces, np.uint32))))
        except Exception: print("  not closed, left out: a body with", len(c.faces), "faces, size", c.extents.round(1))
    return m3.Manifold.batch_boolean(r, m3.OpType.Add)
def load(n):
    z = np.load(O+n+".npz"); v = np.asarray(z["v"], float); q = PP[n]
    while True:
        v = v+np.array(q["pos"], float)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    return mani(v, np.asarray(z["f"], np.int64))
def longer(leg, add=4.35):
    """the foot's own cross-section at its middle (x 155.8), pulled out towards the nose by add; the old foot's front rounding is swallowed"""
    s = leg.trim_by_plane((1, 0, 0), 155.3).trim_by_plane((-1, 0, 0), -156.3); return leg+m3.Manifold.batch_boolean([s.scale((1, 1, 1)).translate((-d, 0, 0)) for d in np.arange(0, add+1.6, .9)]+[s.translate((-(add+1.65-.0), 0, 0))], m3.OpType.Add)
if __name__ == "__main__":
    out = []; say = lambda t: (print(t), out.append(t)); leg = load("righting_leg"); lng = longer(leg); b = lng.bounding_box(); ext = lng-leg; e = ext.bounding_box()
    say(f"long foot: new material x {e[0]:.1f} to {e[3]:.1f} along the dart (foot before: 153.6 to 158.0), {ext.volume()/1000:.2f} cm3 = {ext.volume()*1.2e-3:.2f} g more")
    rest = {n: load(n) for n in PP if PP[n].get("root") != "righting_leg" and n not in ("righting_leg", "leg_shaft", "leg_coupler_L", "leg_coupler_R", "tow_line")}
    say("FOLDED, volume in the way (mm3), old foot / long foot:")
    for n, M in rest.items():
        a, c = (leg ^ M).volume(), (lng ^ M).volume()
        if c > .05 or a > .05: q = (lng ^ M).bounding_box(); say(f"  {n:18s}{a:7.2f} /{c:7.2f}   at x {q[0]:.1f} to {q[3]:.1f}, z {q[2]:.1f} to {q[5]:.1f}")
    say("what the new hollow needs (inner face 1.45 lower: 0.25 of air, 1.2 of wall). Frame and top cover ARE that wall; any other part named here would be hit, mm3:")
    low = ext.translate((0, 0, -1.45))+ext.translate((0, 0, -.8))
    for n, M in rest.items():
        c = (low ^ M).volume()
        if c > .05: q = (low ^ M).bounding_box(); say(f"  {n:18s}{c:7.2f}   at x {q[0]:.1f} to {q[3]:.1f}, |y| to {max(abs(q[1]), abs(q[4])):.1f}, z {q[2]:.1f} to {q[5]:.1f}")
    say("WHILE THE LEG SWINGS (drills folded), smallest gap of the new part, sampled each 2 degrees, everything but its own hollow (first 8 degrees):")
    allr = m3.Manifold.batch_boolean(list(rest.values()), m3.OpType.Add); g = min((ext.translate((-HX, 0, -HZ)).rotate((0, -a, 0)).translate((HX, 0, HZ)).min_gap(allr, 12.), a) for a in range(8, 179, 2)); g2 = min((ext.translate((-HX, 0, -HZ)).rotate((0, a, 0)).translate((HX, 0, HZ)).min_gap(allr, 12.), a) for a in range(8, 179, 2))
    sg = PP["righting_leg"].get("sgn"); say(f"  sgn {sg}: one way {g[0]:.2f} mm at {g[1]} deg, other way {g2[0]:.2f} at {g2[1]} deg")
    if len(sys.argv) > 1:
        D = sys.argv[1]; shutil.copytree(O, D, dirs_exist_ok=True); m = lng.translate((-HX, 0, -HZ)).to_mesh(); np.savez(D+"/righting_leg.npz", v=np.asarray(m.vert_properties)[:, :3], f=np.asarray(m.tri_verts)); trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)).export(D+"/righting_leg.stl")
    open(H+"/fold.txt", "w").write("\n".join(out)+"\n")
