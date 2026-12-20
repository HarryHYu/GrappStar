"""v36 hand calculations (no simulation): deploy-stop lever, face load, contact pressure and the PPA-CF stresses, v35 vs v36.
python3 calc36.py  -> phys36/calc36.json

Stop contact from the exact meshes: the pod is turned DELTA past its deploy angle into its stop part (v35 hull_top, v36 frame); the
overlap is the thin wedge the rigid rotation pushes into the stop face. With an elastic stop (pressure proportional to the local
penetration, which is DELTA x the lever t of that point) the moment M = k DELTA Int t^2 dA and the force F = k DELTA Int t dA, so the
effective lever is the volume-weighted mean of t over the overlap wedge; t = |r x n| (r from the pivot in x-z, n the stop face normal).
Contact area = area of the stop part's triangles inside the turned pod. Loads: the v35 righting / tow sim gives 4.24 N m on the two
deploy stops at a 55 N tow (2.12 a pod); the same number follows by hand from the review's probe at slip (20.1 N across the drill at
101 mm = 2.03 N m), so it is trusted; at the 75 N design tow it is scaled to 2.89 N m a pod (the sim's soil slips near 49 N, so 75 N is
the strength case, not a holding claim)."""
import json, math, os, sys
import numpy as np, trimesh, manifold3d as mf
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
HERE = os.path.dirname(os.path.abspath(__file__))
DELTA = 1.0
DC = 9.0                                                        # v36 coupler diameter (polish: Ø9 torque section; v35 7.0)
DC_END = 8.0                                                    # its end in the cap's blind bore (1.6 long)
D1, D2 = 3.0, 4.0                                               # incremental wedge past the carve gap (v35 0.1, v36 0.15 mm)
ALLOW = {"PPA-CF": (80.0, 30.0), "PLA": (40.0, 15.0)}       # MPa in the layers / across them (repo convention, base physics)

def load(out, n):
    z = np.load(os.path.join(HERE, out, n + ".npz")); return np.asarray(z["v"], float), np.asarray(z["f"], np.int64)
def posed(out, n, deg):
    J = json.load(open(os.path.join(HERE, out, "parts.json"))); p = {q["name"]: q for q in J["parts"]}[n]
    v, f = load(out, n); T = TM(p["pos"]) @ RM(math.radians(p.get("sgn", 1) * deg), [0, 1, 0])
    return trimesh.Trimesh((np.c_[v, np.ones(len(v))] @ T.T)[:, :3], f, process=False), J["P"]
def M3(m): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))

def stop_contact(out, pod, stop, sgn_side=1):
    J = json.load(open(os.path.join(HERE, out, "parts.json"))); P = J["P"]
    D = P["DEPLOY_DEG"]; piv = np.array([P["DRILL_X"], P["DRILL_PIV_Z"]])
    sv, sf = load(out, stop); st = trimesh.Trimesh(sv, sf, process=False)
    arm1, _ = posed(out, pod, D + D1); arm = posed(out, pod, D + D2)[0]
    S_ = M3(st); I1 = M3(arm1) ^ S_; I2 = M3(arm) ^ S_
    I = I2 - I1                                                  # the wedge added between D1 and D2: every face point is engaged
    me = I.to_mesh()
    Im = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)
    V = float(I.volume())
    pts = trimesh.sample.volume_mesh(Im, 60000)
    _, _, tri = trimesh.proximity.closest_point(st, pts)
    n = st.face_normals[tri][:, [0, 2]]; n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
    r = pts[:, [0, 2]] - piv
    t = np.abs(r[:, 0] * n[:, 1] - r[:, 1] * n[:, 0]); rr = np.linalg.norm(r, axis=1)
    lever = float(t.mean())
    N = 400000; sp, _ = trimesh.sample.sample_surface(st, N, seed=7)
    lo, hi = Im.bounds[0] - 0.5, Im.bounds[1] + 0.5; sel = ((sp > lo) & (sp < hi)).all(1)
    inside = np.zeros(len(sp), bool); inside[sel] = arm.contains(sp[sel])
    A = float(inside.sum()) * st.area / N
    # Int t dA from the wedge volume (V = DELTA Int t dA) gives the peak pressure for a load F: p_max = F t_max / Int t dA
    It = V / math.radians(D2 - D1)
    return dict(wedge_3to4deg_mm3=round(V, 2), overlap_at_4deg_mm3=round(float(I2.volume()), 2), lever_eff_mm=round(lever, 2), lever_range_mm=[round(float(np.percentile(t, 2)), 1), round(float(np.percentile(t, 98)), 1)],
                radius_range_mm=[round(float(np.percentile(rr, 2)), 1), round(float(np.percentile(rr, 98)), 1)], contact_area_mm2=round(A, 1),
                Int_t_dA_mm3=round(It, 1), t_max_mm=round(float(np.percentile(t, 99)), 2),
                patch_x=[round(float(pts[:, 0].min()), 1), round(float(pts[:, 0].max()), 1)], patch_y=[round(float(pts[:, 1].min()), 1), round(float(pts[:, 1].max()), 1)],
                patch_z=[round(float(pts[:, 2].min()), 1), round(float(pts[:, 2].max()), 1)])

def pod_loads(M_Nm, lever_mm, ray_deg=None, soil=(-13.5, -18.7), scale=1.0):
    """per pod: stop force, pivot reaction (x-z) for a stop force tangential at the contact; soil force from the review's probe at slip (55 N)"""
    F = M_Nm / (lever_mm / 1000.0)
    if ray_deg is None:
        return dict(stop_N=round(F, 0))
    a = math.radians(ray_deg); fs = F * np.array([-math.sin(a), math.cos(a)])            # CCW tangent: pushes the pod back toward fold
    soil = np.array(soil) * scale
    Rp = -(fs + soil)                                                                     # on the arm from the axle
    return dict(stop_N=round(F, 0), stop_vec_N=[round(float(c), 1) for c in fs], pivot_reaction_on_axle_N=[round(float(c), 1) for c in -Rp],
                pivot_reaction_N=round(float(np.linalg.norm(Rp)), 0))

def main(res):
    R = dict(what=__doc__.split("\n\n")[0], delta_deg=DELTA, allowables_MPa=ALLOW)
    c35 = stop_contact("out35", "drill_leg_L", "hull_top")
    c36 = stop_contact("out36", "drill_leg_L", "frame")
    R["stop_contact"] = {"v35": c35, "v36": c36}
    M55, M75 = 4.24 / 2, 4.24 / 2 * 75 / 55
    R["pod_moment_Nm"] = {"55 N tow (sim)": round(M55, 2), "75 N tow (design)": round(M75, 2)}
    out = {}
    for tag, c, ray in (("v35", c35, None), ("v36", c36, 233.0)):
        row = {}
        for k, M in (("55N", M55), ("75N", M75)):
            L_ = pod_loads(M, c["lever_eff_mm"], ray, scale=(1.0 if k == "55N" else 75 / 55))
            F = L_["stop_N"]
            L_["mean_pressure_MPa"] = round(F / c["contact_area_mm2"], 1)
            L_["peak_pressure_MPa"] = round(F * c["t_max_mm"] / c["Int_t_dA_mm3"], 1)
            row[k] = L_
        out[tag] = row
    # the v35 figure in CLAUDE.md / the review: 8.5 mm -> 250 N at 55 N
    out["v35_as_quoted"] = dict(lever_mm=8.5, stop_N_55=round(M55 / 0.0085), note="CLAUDE.md / V35_REVIEW: about 250 N on each 8.5 mm stop face")
    R["stop_loads"] = out
    # ---- PPA-CF stresses (hand), 75 N tow and landing
    F75 = out["v36"]["75N"]["stop_N"]; Rv = np.array(out["v36"]["75N"]["pivot_reaction_on_axle_N"]); Rm = float(np.linalg.norm(Rv))
    S = {}
    # horn root (arm, PPA-CF printed on its side: horn bending in the layer plane): section at r 7.5 (the horn meets the head and neck)
    b_y, w_root, r_root = 5.55, 7.4, 7.5
    Mh = F75 * (c36["lever_eff_mm"] - r_root); sig = 6 * Mh / (b_y * w_root ** 2)
    S["arm horn root bending (in layers)"] = dict(M_Nmm=round(Mh), sigma_MPa=round(sig, 1), SF=round(ALLOW["PPA-CF"][0] / sig, 1))
    p_pk = out["v36"]["75N"]["peak_pressure_MPa"]
    S["stop face contact, arm and lobe (compression)"] = dict(peak_MPa=p_pk, mean_MPa=out["v36"]["75N"]["mean_pressure_MPa"], SF_vs_80=round(80 / p_pk, 1))
    # lobe root on the rail / front block: force at |y| 16.2, 3 mm outboard of the rail face; footprint 11 x 15 mm (x, z) on the plane y 13.15
    fx, fz = abs(out["v36"]["75N"]["stop_vec_N"][0]), abs(out["v36"]["75N"]["stop_vec_N"][1]); dy = 3.0
    s1 = fx * dy / (15 * 11 ** 2 / 6) + fz * dy / (11 * 15 ** 2 / 6); t1 = F75 / (11 * 15)
    S["frame lobe root (bending along y, in the x-y layers)"] = dict(sigma_MPa=round(s1, 1), tau_MPa=round(t1, 1), SF=round(ALLOW["PPA-CF"][0] / max(s1, 1e-6), 0))
    # coupler between the rail journal (effective at |y| 11) and the cap bore (27.2); head load spread over |y| 13.45..26.0
    a_, b_, h0, h1 = 12.15, 27.1, 13.45, 26.0; span = b_ - a_; q = Rm / (h1 - h0); xc = (h0 + h1) / 2
    Rb = Rm * (xc - a_) / span; Ra = Rm - Rb
    ys = np.linspace(a_, b_, 400); Mx = [Ra * (y - a_) - q * max(0.0, min(y, h1) - h0) ** 2 / 2 * (1 if y >= h0 else 0) if y <= h1 else Rb * (b_ - y) for y in ys]
    Mmax = max(abs(m) for m in Mx); sc = Mmax / (math.pi * DC ** 3 / 32)
    S["coupler bending, held both sides (in layers)"] = dict(R_axle_N=round(Rm), inner_journal_N=round(Ra), cap_bore_N=round(Rb), M_max_Nmm=round(Mmax), sigma_MPa=round(sc, 1),
                                                         SF=round(ALLOW["PPA-CF"][0] / sc, 1))
    S["cap bore bearing (layers in x-z, in-plane)"] = dict(p_MPa=round(Rb / (DC_END * 1.6), 1), SF_vs_80=round(80 / (Rb / (DC_END * 1.6)), 1))
    S["rail journal (2.0) + U-slot journal (5.0) bearing"] = dict(p_MPa=round(Ra / (DC * 7.0), 1))
    # v35 coupler for comparison: overhung beyond the hull bore (bore edge |y| 21.6, head centroid 27.9), stop force at the quoted lever
    F35 = out["v35"]["75N"]["stop_N"]; M35 = F35 * (27.9 - 21.6); s35 = M35 / (math.pi * 7.0 ** 3 / 32)
    S["v35 coupler bending, overhung (for comparison)"] = dict(load_N=round(F35), M_Nmm=round(M35), sigma_MPa=round(s35, 1), SF=round(80 / s35, 1),
                                                               note="plus part of it through the N20 output stub until the 0.2 mm bore clearance closes (review 4b)")
    # tail plate: tie web sheared out on two y-planes (3.2 tall x 4.0 deep each), in the x-y layers; line bearing on the rounded web
    T = 75.0
    S["tail plate tie web shear (in layers)"] = dict(tau_MPa=round(2 * T / (2 * 3.2 * 4.0), 1), SF=round(ALLOW["PPA-CF"][0] * 0.55 / (2 * T / (2 * 3.2 * 4.0)), 1),
                                                     note="in-plane shear allowable taken as 0.55 x 80")
    S["tail plate tie, line bearing on the web"] = dict(p_MPa=round(2 * T / (1.2 * 3.2), 0), note="Dyneema 1.2 on the 3.2 web, edges rounded; compression in the layers")
    S["tail plate T-tongues (bearing on the slot lips, neck tension)"] = dict(bearing_MPa=round(T / 2 / (2 * 1.0 * 18.0), 2), neck_MPa=round(T / 2 / (1.3 * 18.0), 1), head_thickness_mm=1.3)
    S["rails, tow tension"] = dict(sigma_MPa=round(T / (2 * 2.0 * 32.0), 2), note="rails 2.0 (1.5 below z -10 and at the board pockets)")
    # landing: 2.5 N m through the deploy worm (both pods), 1.25 a coupler
    Tl = 1250.0
    tau = 16 * Tl / (math.pi * DC ** 3)
    S["coupler torsion at landing (layers along the axle: part of the shear is interlaminar)"] = dict(tau_MPa=round(tau, 1), SF_across=round(ALLOW["PPA-CF"][1] * 0.6 / tau, 1),
                                                                                                     SF_vs_30=round(ALLOW["PPA-CF"][1] / tau, 1), v35_style_Ø8_tau_MPa=round(16 * Tl / (math.pi * 8.0 ** 3), 1),
                                                                                                     note="interlaminar shear allowable taken as 0.6 x 30")
    S["arm D bore at landing (snug D fit: flat 4.5 wide x 12.5)"] = dict(p_MPa=round(Tl / 1.5 / (4.5 * 12.5), 1))
    S["frame deploy cradle at landing (can couple on the tube walls)"] = dict(p_MPa=round(2500.0 / 12.0 / (10.0 * 12.0), 2))
    S["leg couplers at landing (1.8 N m, two Ø6, unchanged from v35)"] = dict(tau_MPa=round(16 * 900.0 / (math.pi * 6.0 ** 3), 1), note="open item: bench test B2 decides the worms anyway")
    R["stresses_75N_and_landing"] = S
    os.makedirs(res, exist_ok=True); json.dump(R, open(os.path.join(res, "calc36.json"), "w"), indent=1)
    return R

if __name__ == "__main__":
    R = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "phys36"))
    print(json.dumps(R["stop_contact"], indent=1)); print(json.dumps(R["stop_loads"], indent=1)); print(json.dumps(R["stresses_75N_and_landing"], indent=1))
