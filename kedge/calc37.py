"""v37 hand calculations (no simulation): deploy-stop lever, face load, contact pressure and the PPA-CF stresses, v36 vs v37, plus the v37 line tie (round 3: a printed bar, Kt at its fillets), the drill drive (one nut + a jam insert), holder screw, trays and leg couplers.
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
OUT7 = os.environ.get("CALC_OUT", "out37")                     # round 4: the build to read (a scratch build for checks)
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
    lo_, hi_ = Im.bounds[0] - 2.0, Im.bounds[1] + 2.0                      # round 3: work on the stop part's faces near the contact only (the full
    keep_ = ((st.triangles_center > lo_) & (st.triangles_center < hi_)).all(1)   # frame mesh made closest_point run out of memory)
    st = trimesh.Trimesh(st.vertices, st.faces[keep_], process=False); st.remove_unreferenced_vertices()
    pts = np.vstack([trimesh.sample.volume_mesh(Im, 8000, seed=s) for s in range(20)])      # the same points in every run, and enough of them: 6 batches of other points gave 197 to 199 N on the stop, 60 give 198 (round 3: in batches: one 60000 call ran out of memory)
    _, _, tri = trimesh.proximity.closest_point(st, pts)
    n = st.face_normals[tri][:, [0, 2]]; n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
    r = pts[:, [0, 2]] - piv
    t = np.abs(r[:, 0] * n[:, 1] - r[:, 1] * n[:, 0]); rr = np.linalg.norm(r, axis=1)
    lever = float(t.mean())
    N = int(min(12000, 40.0 * st.area)); sp, _ = trimesh.sample.sample_surface(st, N, seed=7)      # (round 3: on the faces near the contact, up to 12000)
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
    c36 = stop_contact(OUT7, "drill_leg_L", "frame")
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
    # ---- v37 round 4 LINE TIE (Harry: no screw, printed PPA-CF; "tapered, smooth, no sharp corner"; review N1: threadable): the line
    # runs round a Ø6 POST inside a horizontal U tunnel in the tie block (frame, belly down: layers in x-y). The post is the half-disc
    # inside the U, joined to the block above and below the tunnel (its roots are the tunnel's own round, r = bore / 2). Loaded by the
    # line at its mid-height, it is a short beam built in at both ends across the layers: bending M = F h / 8, shear 1.5 V / A per end.
    # Peak stresses use Peterson's shoulder-fillet factor in bending, fitted as Kt = 0.90 (r/d)^-0.28 (D/d >= 2, r/d 0.05 to 0.4)
    J7 = json.load(open(os.path.join(HERE, OUT7, "parts.json"))); P7 = J7["P"]; LT = P7["LINE_TIE"]
    T = 75.0
    def Kt(r, d): return 0.90 * (r / d) ** -0.28
    rp, hb_, rr_ = LT["post_d"] / 2, LT["bore"], LT["post_root_r"]
    A_hd = math.pi * rp ** 2 / 2; I_hd = (math.pi / 8 - 8 / (9 * math.pi)) * rp ** 4; c_hd = rp * (1 - 4 / (3 * math.pi))
    Mp = T * hb_ / 8; sp = Mp / (I_hd / c_hd); kp = Kt(rr_, 2 * rp)
    S["line tie post, Ø%.1f half-disc, %.1f free between the tunnel's floor and roof (bending ACROSS the layers)" % (2 * rp, hb_)] = dict(
        M_Nmm=round(Mp, 1), sigma_nominal_MPa=round(sp, 1), Kt_root_r=rr_, Kt=round(kp, 2), sigma_peak_MPa=round(kp * sp, 1),
        SF_vs_20_interlayer=round(20.0 / (kp * sp), 1), note="75 N at mid-height, built in above and below (M = F h / 8); the half-disc's section modulus about y")
    # round 4 review: the tunnel's roof is only about 1.6 (1.2 at the teardrop's flat top) under the block's top, so the post's upper end may
    # act PINNED rather than built in: then M = F h / 4 at mid-height (no root Kt there). The truth is between the two; quote both
    sp_pin = (T * hb_ / 4) / (I_hd / c_hd)
    S["line tie post, the range: ends built in (above) to pinned (the thin tunnel roof)"] = dict(sigma_built_in_nominal_MPa=round(sp, 1),
        sigma_pinned_MPa=round(sp_pin, 1), SF_vs_20_interlayer_pinned=round(20.0 / sp_pin, 2),
        at_40N_PLA_frame_pinned_MPa=round(sp_pin * 40 / T, 1), SF_vs_PLA_15_at_40N=round(15.0 / (sp_pin * 40 / T), 2),
        at_150N_PPA_CF_pull_test_pinned_MPa=round(sp_pin * 150 / T, 1),
        note="no free way to stiffen it (a lower tunnel moves the line, a higher block meets deck 1, a thicker post moves the mouths and the "
             "window): run sheet section 9 has a luggage scale pull test, 40 N on a PLA test frame, 150 N on PPA-CF")
    tau_p = 1.5 * (T / 2) / A_hd
    S["line tie post shear at its two roots (across the layers)"] = dict(area_mm2=round(A_hd, 1), tau_max_MPa=round(tau_p, 1), SF_vs_15_interlayer=round(15.0 / tau_p, 1))
    S["the line on the post (Ø1.2 Dyneema, two strands round Ø%.1f)" % (2 * rp)] = dict(p_MPa=round(T / 2 / (rp * 1.2), 1), bend_ratio_D_over_d=round(2 * rp / 1.2, 1),
        note="Dyneema keeps about 70 %% of its strength at D/d %.1f; the line runs ALONG the layers round the post (smooth that way); polish the tunnel once with the threader (run sheet)" % (2 * rp / 1.2))
    x0b, x1b, y0b, y1b, zjb, ztb = LT["block"]
    bb, hb, arm = (y1b - y0b), (x1b - x0b), LT["axis"][2] - zjb
    Mr = T * arm; Zr = bb * hb ** 2 / 6; kr = Kt(LT["root_fillet"], bb)
    S["tie block root on the JST block (horizontal section %.1f x %.1f, 75 N at %.1f above it: ACROSS the layers)" % (bb, hb, arm)] = dict(
        M_Nmm=round(Mr), sigma_nominal_MPa=round(Mr / Zr, 1), Kt_side_fillets_r=LT["root_fillet"], Kt=round(kr, 2), sigma_peak_MPa=round(kr * Mr / Zr, 1),
        SF_vs_20_interlayer=round(20.0 / (kr * Mr / Zr), 1), interlayer_shear_MPa=round(1.5 * T / (bb * hb), 2),
        note="the block's front and aft faces run flush into the JST block's (no notch where the bending stress peaks); the r 3 fillets are at its sides")
    Ls = 2 * (P7["WAIST"] - P7["RAIL_T"]); hj = zjb - P7["KEEL_Z"]; Mj = T * Ls / 8; Zj = hj * hb ** 2 / 6; kj = Kt(3.0, hb)
    S["JST block (bay floor, %.1f between the rails, %.1f tall) carrying the tie to the rails and keel (IN the layers)" % (Ls, hj)] = dict(
        M_Nmm=round(Mj), sigma_nominal_MPa=round(Mj / Zj, 2), Kt_front_corner_fillets_r=3.0, Kt=round(kj, 2), sigma_peak_MPa=round(kj * Mj / Zj, 2),
        rail_joint_shear_MPa=round(T / (2 * hb * hj), 2), note="also sits on the keel and the tail blocks; built in at both rails: M = F L / 8")
    S["rails, tow path from the tie (two rails, 2.0 x 30 each above z -10)"] = dict(sigma_MPa=round(T / (2 * 2.0 * 30.0), 2), note="the rails carry it forward to the front block and the lobes")
    # ---- v37 round 3 DRILL DRIVE: one M3 nut drives the hex pocket (torque only), a brass insert screwed against it locks it (Harry: no
    # buying, 2 nuts); thrust goes hub -> shoulder, pull hub -> lock wire
    Tm = 130.0; rf = 2.4; Fn = Tm / rf / 3; Ac = 3.18 * 0.3 * P7["NUT_T"]
    S["drill drive: one M3 nut in the PLA hex pocket at the motor's stall (0.13 N m), three flats bearing"] = dict(force_per_flat_N=round(Fn, 1), bearing_MPa=round(Fn / Ac, 1),
        SF_vs_PLA_60=round(60.0 / (Fn / Ac), 1), float_each_way_mm=P7["NUT_FLOAT"],
        note="the nut never touches the pocket's ends (1.2 float each way, more than the hub's 0.2 + 0.33 travel and the motor's 0.4 off its post)")
    Fj = 500.0; mu = 0.15; d2 = 2.675; pitch = 0.5; rface = 2.0
    Tt = Fj * (0.16 * pitch + mu * 0.58 * d2 + mu * rface); Tl = Fj * (mu * 0.58 * d2 - 0.16 * pitch + mu * rface)
    S["drill drive: the brass insert as the nut's jam nut"] = dict(jam_preload_N=Fj, tighten_torque_Nmm=round(Tt), nut_breakaway_Nmm=round(Tl), SF_vs_stall=round(Tl / Tm, 1),
        note="pliers on the insert's knurl, a 5.5 spanner on the nut, about 0.3 N m (a firm squeeze). Drilling IN pushes each nut INTO its insert (the right drill's insert is on the gearbox side, the left's on the tip side): no slip possible that way. Drilling OUT relies on the preload: holds about %.2f N m against the 0.13 stall" % (Tl / 1000))
    S["tail cover (no tow): two M3 x 8 into inserts in the tail blocks"] = dict(note="it only pushes on the launcher's pusher (compression on the flat face), closes the slides and holds the JST headers in; the line passes its window without touching it")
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
    # v37 round 4 (coordinator): the leg's drive chain at the sim's HELD righting peak, 0.61 N m (the worm holding while the dart rocks
    # back onto the leg; the motor itself drives at most its 0.21 N m stall), per cheek: equal share 0.305 N m, and 70 % on one cheek
    # 0.427 N m. Targets: SF 2 at the equal share, 1.2 at 70 %. Links: (1) the coupler's D socket on the N20's steel D stub (Ø3, flat
    # 0.5 deep), (2) the coupler in torsion, (3) the cheek's six-flat bore in bearing, (4) the cheek's ring (voxel FE, legfe37.py).
    # D-flat bearing: elastic pressure rising from the flat's middle to its corner (no friction): mean F / (L w) with F = 1.5 T / w per
    # loaded half-flat; with friction (mu 0.25) and the flat yielded the capacity is s L w (w / 2 + mu (e + R)). Allowables PPA-CF 80 in
    # the layers, 30 across (interlaminar shear 0.6 x 30 for the coupler's torsion, as the deploy couplers), PLA 40 / 15
    T_eq, T_70, T_land = 305.0, 427.0, 950.0
    sh_r, sh_e = P7["SHAFT_D"] / 2, 1.00; w_s = math.sqrt(sh_r ** 2 - sh_e ** 2)
    KN_Y7 = P7.get("N20_BOXW", 9.94) / 2 + P7["FIT"]["box"]; L_s = P7["LEG_STUB"] - P7.get("LEG_CPL_YA", KN_Y7 + 0.15) - 0.3    # (round 7: 0.3 of it is the lead-in at the socket's mouth)
    p_s = lambda T_: 1.5 * T_ / (L_s * w_s ** 2)
    cap_s = 80.0 * L_s * w_s * (w_s / 2 + 0.25 * (sh_e + sh_r))
    nf = P7.get("LEG_CPL_NF", 1); hf = P7.get("LEG_CPL_HF", 2.8); rc = P7["LEG_CPL_D"] / 2
    w_f = math.sqrt(rc ** 2 - hf ** 2) if nf > 1 else math.sqrt(rc ** 2 - P7["LEG_CPL_FLAT"] ** 2)
    L_c = P7["CH_Y1"] - P7["CH_Y0"]
    ndr = len(P7.get("LEG_DRIVE_DEG") or []) or None                         # round 5: only the four side flats drive (none meets the stub slot)
    n_eff = ndr if ndr else ((nf - 0.6) if nf > 1 else 1.0)                  # (round 4: the stub slot took about 0.6 of a flat's bearing)
    p_c = lambda T_: (T_ / (n_eff * 2.0 / 3.0 * w_f)) / (L_c * w_f)
    seg = (rc ** 2 * (2 * math.acos(hf / rc) - math.sin(2 * math.acos(hf / rc))) / 2) if nf > 1 else 0.0
    d_eq = math.sqrt((math.pi * rc ** 2 - nf * seg) * 4 / math.pi) if nf > 1 else P7["LEG_CPL_D"] * 0.97
    tau_c = lambda T_: 16 * T_ / (math.pi * d_eq ** 3 * (1 - ((sh_r * 2 + 0.1) / d_eq) ** 4))
    FE = {}
    fp = os.path.join(res, "legfe37.json")
    if os.path.exists(fp): FE = json.load(open(fp))["res"]
    ccw = FE.get("CCW (righting)", {}); cw = FE.get("CW", {})
    ring_ten = max(ccw.get("across_z_tension", [0])[0], cw.get("across_z_tension", [0])[0]); ring_sh = max(ccw.get("across_z_shear", [0])[0], cw.get("across_z_shear", [0])[0])
    ring_p1 = max(ccw.get("p1", [0])[0], cw.get("p1", [0])[0])
    chain = {
        "1 coupler socket on the steel stub (PPA-CF, %.2f engaged)" % L_s: dict(mean_bearing_MPa_equal=round(p_s(T_eq), 1), SF_equal=round(80 / p_s(T_eq), 2),
            SF_70pc=round(80 / p_s(T_70), 2), capacity_with_friction_Nm=round(cap_s / 1000, 2), SF_equal_with_friction=round(cap_s / T_eq, 2), SF_70pc_with_friction=round(cap_s / T_70, 2),
            note="THE LIMIT: the N20's stub (Ø3, D flat 0.5 deep) is what it is and its length is cut to %.1f; the socket is PPA-CF" % P7["LEG_STUB"]),
        "2 coupler torsion (six-flat Ø6, d_eq %.2f, the socket inside)" % d_eq: dict(tau_MPa_equal=round(tau_c(T_eq), 1), SF_equal_vs_18=round(18 / tau_c(T_eq), 2), SF_70pc=round(18 / tau_c(T_70), 2)),
        "3 cheek bore bearing (%d flats, half width %.2f, %.1f long, PPA-CF leg)" % (ndr or nf, w_f, L_c): dict(mean_bearing_MPa_equal=round(p_c(T_eq), 1), SF_equal_vs_80=round(80 / p_c(T_eq), 2),
            SF_70pc=round(80 / p_c(T_70), 2), SF_equal_if_PLA_40=round(40 / p_c(T_eq), 2)),
        "4 cheek ring (voxel FE, 99.5th percentile, leg crown down)": dict(across_layers_tension_MPa=ring_ten, across_layers_shear_MPa=ring_sh, in_layers_principal_MPa=ring_p1,
            SF_equal_vs_30=round(30 / max(ring_ten, ring_sh, 1e-9), 2), SF_70pc=round(30 / max(ring_ten, ring_sh, 1e-9) * T_eq / T_70, 2), SF_in_layers_vs_80=round(80 / max(ring_p1, 1e-9), 2),
            SF_equal_if_PLA_15=round(15 / max(ring_ten, ring_sh, 1e-9), 2), fe_rotation_rad=ccw.get("theta"),
            note="the old single D flat: %s" % ("37 MPa across the layers (FE), the cheek bent by the flat-up / round-down pair")),
    }
    S["leg drive chain at the held righting peak (round 4): per link, equal share and 70 % on one cheek"] = dict(links=chain,
        hard_landing_1p9Nm="the coupler's socket on the steel stub gives first (about %.2f N m a side with friction, %.2f without, against 0.95 a side): a 0.1 g PPA-CF coupler to reprint (plate B); then the stub, the gearbox and the cheek see no more than that (the cheek ring at that torque %.0f MPa across the layers of 30, the coupler %.0f MPa of 18)"
            % (cap_s / 1000, 80 * L_s * w_s ** 2 / 2 / 1000, ring_ten * cap_s / T_eq, tau_c(cap_s)),
        bench="run sheet section 9: the leg check with 0.5 kg on the pad (about 0.6 N m)")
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
