"""Numbers for SECOND_EVENING.pdf, from the drawing of the printed plastic dart (kedge/out37).  python second.py -> second.txt"""
from paths import *
RHO = 1.24e-3; o = []; say = lambda t: (o.append(t), print(t, flush=True)); PLA = ["frame", "tail_plate", "cover_top", "hatch", "cover_belly", "cap_L", "cap_R", "leg_carrier", "deck", "deck2", "righting_leg", "leg_coupler_L", "leg_coupler_R", "drill_leg_L", "drill_leg_L_auger", "drill_leg_R", "drill_leg_R_auger", "coupler_L", "coupler_R"]
V = {n: abs(M(n).volume)*RHO for n in PLA}; say(f"plastic only, solid PLA: {sum(V.values()):.0f} g, body {V['frame']:.0f}, one drill {V['drill_leg_L_auger']:.1f}, leg {V['righting_leg']:.1f}; 5 screws M3 x 8 and 5 inserts about {5*.75+5*.35:.0f} g more")
def turned(m, deg): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 1, 0], [50, 0, 11])); return m
tip = lambda deg: turned(M("drill_leg_L_auger"), deg).vertices; v = tip(0); k = np.argmax(np.linalg.norm(v-np.array([50, 23, 11]), axis=1)); p0 = v[k]; p1 = tip(49.75)[k]; say(f"point of the drill: folded {np.round(p0,1)}, down {np.round(p1,1)}; belly of the dart at z = {M('cover_belly').bounds[0][2]:.1f}")
low = M("cover_belly").bounds[0][2]; say(f"dart on the edge of a table, drills over the edge: the points stand {low-p1[2]:.0f} mm below the belly; between the two points {2*p1[1]:.0f} mm; folded {2*p0[1]:.0f} mm")
for d in (45, 47, 49.75, 52): q = tip(d)[k]; say(f"   at {d} degrees {low-q[2]:.0f} mm")
A = [m_(M(n)) for n in ("coupler_L", "drill_leg_L")]; B = [m_(M(n)) for n in ("frame", "cap_L")]; piv = np.array([50, 23, 11]); arm = 102.6-0
def hit(ax, a, off): 
    T = trimesh.transformations.rotation_matrix(a, ax, piv); T[:3, 3] += off; return sum(float((m.transform(T[:3]) ^ b).volume()) for m in A for b in B)
for nm, ax in (("sideways", [0, 0, 1]), ("the other way", [1, 0, 0])):
    r = []
    for s in (1, -1):
        a = 0
        for t in np.arange(.004, .08, .004):
            if min(hit(ax, s*t, np.array([x, 0, z])) for x in (-.15, 0, .15) for z in (-.15, 0, .15)) > .3: break
            a = t
        r.append(a)
    say(f"arm on its shaft, body and cap: tilts {math.degrees(r[0]):.1f} + {math.degrees(r[1]):.1f} degrees {nm}, at the drill's point {sum(r)*np.linalg.norm(p0-piv):.1f} mm in all")
f = M("frame"); s = f.section([1, 0, 0], [100, 0, 0]); y = np.abs(s.vertices[:, 1]); say("walls of the body at the middle, half distances: "+str(sorted(set(np.round(y[(y > 9) & (y < 14)], 2)))[:8])); say(f"covers {M('cover_top').extents[1]:.2f} and {M('cover_belly').extents[1]:.2f} wide, lower tray {M('deck').extents[1]:.2f}, upper {M('deck2').extents[1]:.2f}, six-sided piece {M('leg_coupler_L').extents.round(2)}")
open(HERE+"/second.txt", "w").write("\n".join(o)+"\n")
