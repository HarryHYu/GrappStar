"""v37 hand calculations (no simulation): deploy-stop lever, face load, contact pressure and the PPA-CF stresses, v36 vs v37, plus the v37 line screw (round 3), the drill drive, holder screw, trays and leg couplers.
python3 calc37.py  -> phys37/calc37.json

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
    c35 = stop_contact("out36", "drill_leg_L", "frame")              # (named c35 below for the old code path: here it is v36)
    c36 = stop_contact("out37", "drill_leg_L", "frame")
    R["stop_contact"] = {"v36": c35, "v37": c36}
    M55, M75 = 4.24 / 2, 4.24 / 2 * 75 / 55
    R["pod_moment_Nm"] = {"55 N tow (sim)": round(M55, 2), "75 N tow (design)": round(M75, 2)}
    out = {}
    for tag, c, ray in (("v36", c35, 233.0), ("v37", c36, 233.0)):
        row = {}
        for k, M in (("55N", M55), ("75N", M75)):
            L_ = pod_loads(M, c["lever_eff_mm"], ray, scale=(1.0 if k == "55N" else 75 / 55))
            F = L_["stop_N"]
            L_["mean_pressure_MPa"] = round(F / c["contact_area_mm2"], 1)
            L_["peak_pressure_MPa"] = round(F * c["t_max_mm"] / c["Int_t_dA_mm3"], 1)
            row[k] = L_
        out[tag] = row
    # the v35 figure in CLAUDE.md / the review: 8.5 mm -> 250 N at 55 N

    R["stop_loads"] = out
    # ---- PPA-CF stresses (hand), 75 N tow and landing
    F75 = out["v37"]["75N"]["stop_N"]; Rv = np.array(out["v37"]["75N"]["pivot_reaction_on_axle_N"]); Rm = float(np.linalg.norm(Rv))
    S = {}
    # horn root (arm, PPA-CF printed on its side: horn bending in the layer plane): section at r 7.5 (the horn meets the head and neck)
    b_y, w_root, r_root = 18.8 - 13.45, 7.4, 7.5                   # v37 horn band 5.35 (v36 5.55: 0.2 off so the front block skin over its sweep is 1.2)
    Mh = F75 * (c36["lever_eff_mm"] - r_root); sig = 6 * Mh / (b_y * w_root ** 2)
    S["arm horn root bending (in layers)"] = dict(M_Nmm=round(Mh), sigma_MPa=round(sig, 1), SF=round(ALLOW["PPA-CF"][0] / sig, 1))
    p_pk = out["v37"]["75N"]["peak_pressure_MPa"]
    S["stop face contact, arm and lobe (compression)"] = dict(peak_MPa=p_pk, mean_MPa=out["v37"]["75N"]["mean_pressure_MPa"], SF_vs_80=round(80 / p_pk, 1))
    # lobe root on the rail / front block: force at |y| 16.2, 3 mm outboard of the rail face; footprint 11 x 15 mm (x, z) on the plane y 13.15
    fx, fz = abs(out["v37"]["75N"]["stop_vec_N"][0]), abs(out["v37"]["75N"]["stop_vec_N"][1]); dy = 3.0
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
    # ---- v37 round 3 LINE SCREW: the line loops round a steel M3 x 30 across the tail bay (x, z from parts.json), carried by two PPA-CF
    # bosses on the JST block 3.6 either side of the line, and by both rails / tail blocks
    J7 = json.load(open(os.path.join(HERE, "out37", "parts.json"))); P7 = J7["P"]; LS7 = P7["LINE_SCREW"]
    T = 75.0; d_root = 2.39; Zs = math.pi * d_root ** 3 / 32; As_ = 5.03; Sy88 = 640.0
    Lb = 2 * LS7["bosses"][0]; Mb = T * Lb / 4; sb = Mb / Zs
    S["line screw bending at 75 N between the bosses (M3 8.8, root Ø2.39)"] = dict(span_mm=round(Lb, 1), M_Nmm=round(Mb), sigma_MPa=round(sb), SF_yield=round(Sy88 / sb, 1))
    Lr = 2 * 11.15; Mr = T * Lr / 4; sr = Mr / Zs
    S["line screw bending if the bosses gave way (span between the rails)"] = dict(span_mm=round(Lr, 1), sigma_MPa=round(sr), SF_yield=round(Sy88 / sr, 2), note="the fallback: still under yield")
    S["line screw shear (two sections)"] = dict(tau_MPa=round(T / 2 / As_, 1))
    hb = LS7["z"] - P7["JST_BLK"][1] if "JST_BLK" in P7 else 4.05
    Mbo = T / 2 * 4.05; Zbo = 3.0 * 6.0 ** 2 / 6
    S["line screw boss bending (3 wide, 6 deep, load 4.05 over the JST block; ACROSS the layers)"] = dict(M_Nmm=round(Mbo), sigma_MPa=round(Mbo / Zbo, 1),
        SF_vs_20_interlayer=round(20.0 / (Mbo / Zbo), 1), note="interlayer tension; if a boss cracks the screw still spans the rails (above)")
    S["boss / rail bearing on the screw"] = dict(p_MPa=round(T / 2 / (3.0 * 3.0), 1))
    S["the line on the screw (Ø1.2 Dyneema round Ø3 steel, two strands)"] = dict(p_MPa=round(T / 2 / (1.2 * 1.5), 1), bend_ratio_D_over_d=round(3.0 / 1.2, 1),
        note="Dyneema keeps about half its strength at D/d 2.5: a 1.2 line (about 100 kg) still holds 50 kg against the 7.6 kg design pull; the tail cover's hole edges are rounded r 1.0")
    S["rails, tow path from the screw (two rails, 2.0 x 30 each above z -10)"] = dict(sigma_MPa=round(T / (2 * 2.0 * 30.0), 2), note="the rails carry it forward to the front block and the lobes")
    # ---- v37 round 3 DRILL DRIVE: two jammed M3 nuts drive the hex pocket (torque only); thrust goes hub -> shoulder, pull hub -> lock wire
    Tm = 130.0; rf = 2.4; Fn = Tm / rf / 6; Ac = 3.18 * 0.3 * 2 * P7["NUT_T"]
    S["drill drive: two jammed M3 nuts in the PLA hex pocket at the motor's stall (0.13 N m)"] = dict(force_per_flat_N=round(Fn, 1), bearing_MPa=round(Fn / Ac, 1),
        float_each_way_mm=P7["NUT_FLOAT"], jam_torque_Nmm_typ=600, note="the jam (two spanners) holds about 600 N mm on the thread, five times the stall; the nuts never touch the pocket's ends (1.2 float each way, more than the hub's 0.2 + 0.33 travel and the motor's 0.4 off its post)")
    S["tail cover (no tow): two M3 x 8 cap screws into inserts in the tail blocks"] = dict(note="it only pushes on the launcher's pusher (compression on the flat face), closes the slides and holds the JST headers in")
    # ---- leg N20 holder screw: holder + N20 about 13 g; landing 150 g on it (belly first), the screw takes it in tension
    mh = 0.013; Fl = mh * 9.81 * 150
    S["holder screw (M3 x 8 into an insert, 5 mm thread) at a 150 g landing"] = dict(load_N=round(Fl, 1), insert_pullout_N_typ=400, SF=round(400 / Fl, 0),
        note="the holder sits on the well's roof by its worm box: a nose-down landing pushes it up into the frame, not on the screw")
    # ---- trays: deck 2 with its boards about 14 g, deck 1 with its boards about 16 g; 150 g landing along x on the front stop / wedge
    for nm, m_ in (("deck 2 (wedge seat at the front, tail tongues)", 0.014), ("deck 1 (front tongue stop, tail tongues)", 0.016)):
        F_ = m_ * 9.81 * 150
        S["%s at a 150 g landing along x" % nm] = dict(load_N=round(F_, 1), bearing_MPa=round(F_ / (2 * 1.2 * 4.0), 1), note="on two 4 mm wide 1.2 edges (front stops / tongues), or the tail cover pockets")
    # ---- TPU cell clamps: blade 1.8 x 20, 4.0 long cantilever, foot 0.45 into the cell (bends out about 0.53)
    E_tpu = 26.0; I_ = 20.0 * 1.8 ** 3 / 12; k_ = 3 * E_tpu * I_ / 4.0 ** 3; d_ = 0.53
    S["TPU cell clamp (per cell)"] = dict(k_N_per_mm=round(k_, 1), side_N=round(k_ * d_, 1), normal_N=round(k_ * d_ / math.cos(math.radians(31.5)), 1),
        down_N=round(k_ * d_ * math.tan(math.radians(31.5)), 1), strain=round(3 * d_ * 1.8 / (2 * 4.0 ** 2), 3),
        note="TPU 95A E about 26 MPa (could be twice that: then twice the force); the v36 ribbed tray pressed the cells with about 0.2 N")
    # ---- leg couplers: v37 ends at the plug's inner face; the cheek is carried by the knuckle wall bore (2.3 long) and the N20 stub
    Fleg = 20.0; arm_ = 4.0
    Mc = Fleg / 2 * arm_; sc_ = Mc / (math.pi * 6.0 ** 3 / 32 * 0.85)
    S["leg coupler, cheek cantilevered from the knuckle wall bore (20 N on the leg, two couplers)"] = dict(M_Nmm=round(Mc), sigma_MPa=round(sc_, 1), SF=round(ALLOW["PPA-CF"][0] / sc_, 0),
        bore_bearing_MPa=round(Fleg / 2 / (6.0 * 2.3), 2), note="0.85: the D flat at 2.23; the plug only holds it in now (its top would be a feather if it also carried a bearing)")
    S["rails, tow tension"] = dict(sigma_MPa=round(T / (2 * 2.0 * 32.0), 2), note="rails 2.0 (1.5 below z -10 and at the board pockets)")
    # landing: 2.5 N m through the deploy worm (both pods), 1.25 a coupler
    Tl = 1250.0
    tau = 16 * Tl / (math.pi * DC ** 3)
    S["coupler torsion at landing (layers along the axle: part of the shear is interlaminar)"] = dict(tau_MPa=round(tau, 1), SF_across=round(ALLOW["PPA-CF"][1] * 0.6 / tau, 1),
                                                                                                     SF_vs_30=round(ALLOW["PPA-CF"][1] / tau, 1), v35_style_Ø8_tau_MPa=round(16 * Tl / (math.pi * 8.0 ** 3), 1),
                                                                                                     note="interlaminar shear allowable taken as 0.6 x 30")
    S["arm D bore at landing (D fit + 0.2: flat 4.5 wide x 12.5)"] = dict(p_MPa=round(Tl / 1.5 / (4.5 * 12.5), 1))
    S["frame deploy cradle at landing (can couple on the tube walls)"] = dict(p_MPa=round(2500.0 / 12.0 / (10.0 * 12.0), 2))
    S["leg couplers at landing (1.8 N m, two Ø6 with the D flat at 2.23)"] = dict(tau_MPa=round(16 * 900.0 / (math.pi * 6.0 ** 3 * 0.88), 1), note="open item: bench test B2 decides the worms anyway")
    R["stresses_75N_and_landing"] = S
    # v37 round 2: the drill auger's lock wire (per drill). Design pull 100 N: the auger's thread can pull at most about
    # F = 2 pi T eta / p = 2 pi x 0.13 N m x 0.5 / 0.012 m = 34 N at the drill motor's stall (about 1.3 kg cm at 8 V), the tow loads a
    # drill about 4 N along its axis (sim), so 100 N is SF 3 on the motor-limited pull (the coordinator's 50 N x 2)
    LW = P7.get("LOCK_WIRE", dict(d=1.0, r_centre=8.05, bushing_groove=[7.45, 10.05, 11.25], hub_groove=[8.65, 9.925, 11.375], hub_behind=1.225))
    F = 100.0; wrap = 300.0 / 360.0; d_w = LW["d"]; rb, rh = LW["bushing_groove"][0], LW["hub_groove"][0]
    R_BORE7, R_HUB7, R_BUSH7 = P7["SLEEVE_BORE"] / 2, P7["HUB_D"] / 2, (P7["SLEEVE_BORE"] - P7["FIT"]["run"]) / 2     # round 3: bushing Ø15.9
    e_h = rb + d_w - R_BORE7                                   # the wire's reach into the hub groove, wire on the groove bottom (worst)
    e_b = R_BUSH7 - rb                                         # its depth in the bushing groove
    A_h = e_h * 2 * math.pi * (R_BORE7 + e_h / 2) * wrap
    A_sh = 2 * math.pi * rh * LW["hub_behind"] * wrap
    A_w = math.pi * (R_HUB7 ** 2 - rh ** 2)
    A_b = e_b * 2 * math.pi * (rb + e_b / 2) * wrap
    A_bs = math.pi * rb ** 2 - (math.pi * 6.2 ** 2 - 2 * 0.5 * 6.2 ** 2 * (2 * math.acos(5.2 / 6.2) - math.sin(2 * math.acos(5.2 / 6.2))))
    S["drill lock wire (per drill), 100 N pull: hub groove flank bearing (PLA auger)"] = dict(engagement_mm=round(e_h, 2), area_mm2=round(A_h, 1), p_MPa=round(F / A_h, 1), SF_vs_50=round(50.0 / (F / A_h), 1))
    S["drill lock wire: hub ring behind the groove, shear (1.2 axial, across the layers' bonds)"] = dict(area_mm2=round(A_sh, 1), tau_MPa=round(F / A_sh, 2), SF_vs_15=round(15.0 / (F / A_sh), 1))
    S["drill lock wire: hub wall over the groove (%.2f), tension across the layers" % (R_HUB7 - rh)] = dict(area_mm2=round(A_w, 1), sigma_MPa=round(F / A_w, 2), SF_vs_15=round(15.0 / (F / A_w), 1))
    S["drill lock wire: a side load lands on the bushing first (round 3, review S4)"] = dict(hub_on_bushing_radial_play_mm=round(R_BORE7 - R_BUSH7, 3),
        wire_channel_radial_play_both_sides_mm=round(rh - rb - d_w, 3), ok=bool(R_BORE7 - R_BUSH7 < rh - rb - d_w),
        note="the hub touches the bushing before its groove can pinch the wire")
    S["drill lock wire: bushing groove flank bearing (PPA-CF arm)"] = dict(engagement_mm=round(e_b, 2), area_mm2=round(A_b, 1), p_MPa=round(F / A_b, 1), SF_vs_80=round(80.0 / (F / A_b), 1))
    S["drill lock wire: bushing section at the groove (round the motor's terminal space)"] = dict(area_mm2=round(A_bs, 1), sigma_MPa=round(F / A_bs, 2))
    S["drill lock wire: the wire (steel Ø1.0, sheared along its length)"] = dict(tau_MPa=round(F / (d_w * 2 * math.pi * LW["r_centre"] * wrap), 2))
    S["drill lock wire: friction torque at the full 100 N (steel on PPA-CF, mu 0.2)"] = dict(T_Nm=round(0.2 * F * LW["r_centre"] / 1000.0, 3),
        at_34N_Nm=round(0.2 * 34.0 * LW["r_centre"] / 1000.0, 3), note="only while the auger pulls; like the push on the shoulder face; the gearbox carries none of it")
    os.makedirs(res, exist_ok=True); json.dump(R, open(os.path.join(res, "calc37.json"), "w"), indent=1)
    return R

if __name__ == "__main__":
    R = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "phys37"))
    print(json.dumps(R["stop_contact"], indent=1)); print(json.dumps(R["stop_loads"], indent=1)); print(json.dumps(R["stresses_75N_and_landing"], indent=1))
