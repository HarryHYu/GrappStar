"""v37 quick checks (the slide sweeps cover removal too: the same path backwards) on exact meshes (run after every geometry change):
python3 check37.py OUT [--parts a,b] [--step 2] [--slides] [--thin]
- static: every pair of non-moving parts in the folded pose (bought parts that are designed to sit in printed ones are listed in OWN)
- swings: pods 0..DEPLOY (step) and the leg 0..LEG_DEG+rest vs every fixed part; hard stops (deploy +2.5 deg, fold -3 deg, leg rest)
- slides (--slides): insertion paths of the assembly order (covers along x from the tail, deck along x, tail plate up, leg carrier up,
  caps along y, couplers along y, pods' heads along y)
- launcher zones: nothing below z -1.1 outboard of |y| 25 (stop springs), nothing between r 21.05 and 26 below z -5 (cradle), folded bbox
- round 3: flexible parts (flex: the drill leads' free spans) are checked as laid in the folded pose, and over the deploy swing as a
  taut segment from the rail slot to the arm's lead hole (clearance to the arm, auger, frame, lid and covers; taut length vs the span);
  deck 1 is also checked pushed up FIT slide (where the TPU clamps put it); the leg's removal path (pod caps and leg couplers out, the holder
  and the leg N20 down, the leg up) and the top cover's slide with the leg raised to 90 deg
- thin (--thin): wall thickness of each printed part by inward rays from 4000 surface samples (5th percentile and min)
Writes OUT/check37.json and prints a short report."""
import json, math, os, sys, time, itertools, argparse
import numpy as np, trimesh, manifold3d as mf
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--parts", default=""); ap.add_argument("--step", type=float, default=2.0)
ap.add_argument("--slides", action="store_true"); ap.add_argument("--thin", action="store_true"); ap.add_argument("--noswing", action="store_true")
ap.add_argument("--jobs", type=int, default=1, help="share the angles and the slides out over this many processes (the same checks, the same report)")
ap.add_argument("--shard", default="0/1", help="(set by --jobs) i/n: only every n-th angle and slide; part 0 also does everything else")
A = ap.parse_args()
SH, NSH = (int(v) for v in A.shard.split("/")); MAIN = SH == 0
def is_bad(rep):
    return bool(rep["static"] or rep["swing"] or not rep["stops_ok"] or any(rep["slides"].values()) or rep["zones"]["stop_spring_zone_|y|>25_z<-0.6"] or rep["zones"]["cradle_belly_rule"]
                or rep["zones"].get("deck1_pushed_up_overlaps") or any(not v.get("ok", True) for v in rep.get("leads", {}).values()) or not rep["zones"].get("line_tie", {}).get("ok", False))
if A.jobs > 1:
    import subprocess
    t0 = time.time(); fn = lambda i: f"{A.out}/check37.part{i}.json"
    for i in range(A.jobs):
        if os.path.exists(fn(i)): os.remove(fn(i))
    arg = [a for k, a in enumerate(sys.argv[1:]) if a != "--jobs" and sys.argv[k] != "--jobs"]
    pr = [subprocess.Popen([sys.executable, os.path.abspath(__file__), *arg, "--shard", f"{i}/{A.jobs}"], stdout=subprocess.DEVNULL) for i in range(A.jobs)]
    rc = [p.wait() for p in pr]
    if any(rc): print("CHECK NOT DONE: a part stopped", rc); sys.exit(2)
    RP = [json.load(open(fn(i))) for i in range(A.jobs)]; rep = RP[0]
    for q in RP[1:]:
        for k, v in q["swing"].items(): rep["swing"][k] = (rep["swing"].get(k, []) + v)[:6]
        rep["slides"].update(q["slides"])
    n_ang = sum(q["angles"] for q in RP); rep["angles"] = n_ang; rep["seconds"] = round(time.time() - t0, 1)
    json.dump(rep, open(A.out + "/check37.json", "w"), indent=1); print(json.dumps(rep, indent=1))
    for i in range(A.jobs): os.remove(fn(i))
    print("CHECK", "ISSUES" if is_bad(rep) else "CLEAN"); sys.exit(0)
OUT = A.out
J = json.load(open(OUT + "/parts.json")); P = J["P"]
PP = {p["name"]: p for p in J["parts"]}
RAW = {n: (np.asarray(np.load(f"{OUT}/{n}.npz")["v"], float), np.asarray(np.load(f"{OUT}/{n}.npz")["f"], np.int64)) for n in PP}
FOCUS = set(A.parts.split(",")) if A.parts else None
kids = {}
for n, p in PP.items():
    if p.get("parent"): kids.setdefault(p["parent"], []).append(n)
def family(root):
    out = [root]
    for k in kids.get(root, []): out += family(k)
    return out
roots = [n for n, p in PP.items() if not p.get("parent")]
moving = [n for n in roots if PP[n].get("axis")]
LEG = [n for n in moving if PP[n].get("joint") == "leg"]
DEP = [n for n in moving if PP[n].get("joint") == "deploy"]
fixed = [n for n in roots if n not in moving]
FLEX = [n for n in PP if PP[n].get("flex")]

def T_of(name, deg):
    p = PP[name]
    return TM(p["pos"]) @ RM(math.radians(p.get("sgn", 1) * deg), [0, 1, 0])
def xf(name, T):
    v, f = RAW[name]; return (np.c_[v, np.ones(len(v))] @ T.T)[:, :3], f
def world(name, dep=0.0, leg=0.0):
    chain = []; q = PP[name]
    while True:
        chain.append(q)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    T = np.eye(4)
    for i, q in enumerate(chain[::-1]):
        if i == 0 and q.get("axis"):
            T = T_of(q["name"], leg if q.get("joint") == "leg" else dep)
        else:
            T = T @ TM(q["pos"])
    return xf(name, T)
def to_mf(v, f):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
def ov(a, b):
    (va, fa), (vb, fb) = a, b
    if (va.min(0) > vb.max(0) + 0.01).any() or (vb.min(0) > va.max(0) + 0.01).any(): return 0.0
    ma, mb = to_mf(va, fa), to_mf(vb, fb)
    if ma.status() != mf.Error.NoError or mb.status() != mf.Error.NoError: return -1.0
    return float((ma ^ mb).volume())
# designed contacts: bought parts pressed / screwed into printed ones, motor shafts in their gearboxes
OWN = {("deploy_shaft", "n20_deploy"), ("leg_shaft", "n20_leg"), ("inserts", "frame"), ("ballast", "nose"), ("screws", "inserts"), ("screws", "frame"),
       ("drill_leg_L_shaft", "drill_leg_L_auger"), ("drill_leg_R_shaft", "drill_leg_R_auger"),
       ("coupler_L", "deploy_shaft"), ("coupler_R", "deploy_shaft"), ("leg_coupler_L", "leg_shaft"), ("leg_coupler_R", "leg_shaft"),
       ("cell_pad_1", "cell_1"), ("cell_pad_2", "cell_2"), ("leg_carrier", "screws"),
       ("frame", "capacitor"), ("jst_plug", "jst_loop"), ("camera", "camera_dummy"),      # round 11: the dummy OR the camera
                         # round 8: the sockets sit free in their pockets now (checked); the plug's pins in the socket
       ("deck", "cell_pad_1"), ("deck", "cell_pad_2"),                   # round 3: deck 1 rides over the TPU clamps going in (0.3, reported under zones)
       ("drill_lead_L_span", "drill_leg_L_lead"), ("drill_lead_R_span", "drill_leg_R_lead"), ("drill_lead_L_span", "drill_lead_L"), ("drill_lead_R_span", "drill_lead_R"),
       }                                                                   # (the leads' parts meet end to end)
# v37: the TPU cell clamps' blades sit 0.80 into the cells by design (the preload; reported under "zones"), the holder screw clamps the holder                       # deck 1's ribs press the cell tops (0.1 interference, by design)
OWN = {tuple(sorted(p)) for p in OWN}
rep = {"static": {}, "swing": {}, "stops": {}, "slides": {}, "zones": {}, "thin": {}, "angles": 0}
def rec(key, a, b, tag, v, thr=0.05):
    if tuple(sorted((a, b))) in OWN: return
    if FOCUS and a not in FOCUS and b not in FOCUS: return
    if v > thr or v < -0.5:
        d = rep[key].setdefault(f"{a} | {b}", [])
        if len(d) < 6: d.append((tag, round(v, 2)))
t0 = time.time()
# folded world meshes
FOLD = {n: world(n) for n in PP}
fixed_all = [n for n in PP if n not in sum([family(r) for r in moving], [])]
for a, b in itertools.combinations(fixed_all if MAIN else [], 2):
    rec("static", a, b, "folded", ov(FOLD[a], FOLD[b]))
for r in moving if MAIN else []:                         # within each moving family (folded)
    for a, b in itertools.combinations(family(r), 2):
        rec("static", a, b, "family", ov(FOLD[a], FOLD[b]))
dep_fams = sum([family(r) for r in DEP], [])
leg_fam = sum([family(r) for r in LEG], [])
if not A.noswing:
    D = P["DEPLOY_DEG"]
    for d in (list(np.arange(0, D + 1e-6, A.step)) + [D])[SH::NSH]:
        rep["angles"] += 1
        M = {n: world(n, dep=d) for n in dep_fams}
        for a in dep_fams:
            for b in fixed_all + leg_fam:
                if b in FLEX and d > 0: continue                         # a lead's free span moves with the pod (checked taut below)
                rec("swing", a, b, f"d{d:.1f}", ov(M[a], FOLD[b]))
        for a, b in itertools.combinations(dep_fams, 2):
            ra = [r for r in DEP if a in family(r)][0]; rb = [r for r in DEP if b in family(r)][0]
            if ra != rb: rec("swing", a, b, f"d{d:.1f}", ov(M[a], M[b]))
    K = P["LEG_DEG"]
    for k in (list(np.arange(0, K + 1e-6, max(A.step, 1.0))) + [K])[SH::NSH]:
        rep["angles"] += 1
        M = {n: world(n, leg=k) for n in leg_fam}
        for a in leg_fam:
            for b in fixed_all + dep_fams:
                rec("swing", a, b, f"k{k:.0f}", ov(M[a], FOLD[b]))
# round 4 (review N3): the drill leads' free spans over the deploy swing. The rail's slot grips the leads, so each span has a FIXED
# length L0 (set at assembly): a cubic from the slot's mouth A (leaving out and up) to the arm hole's exit B (arriving along the hole's
# axis), its handles grown until the length is L0 at that angle (the slack bows up and out). It must clear the arm, auger, frame, lid,
# covers and cap at every angle with its own radius
def lead_bezier(a, ta, b, tb, k, n=41):
    a, ta, b, tb = (np.asarray(v, float) for v in (a, ta, b, tb)); ch = float(np.linalg.norm(b - a))
    c1, c2 = a + k * ch * ta, b + k * ch * tb
    t = np.linspace(0, 1, n)[:, None]
    pts = (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * b
    return pts, float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
def lead_k_for(a, ta, b, tb, L0):
    lo, hi = 0.0, 8.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lead_bezier(a, ta, b, tb, m)[1] < L0 else (lo, m)
    return (lo + hi) / 2
rep["leads"] = {}
if MAIN and not A.noswing and P.get("LEADS"):
    from trimesh.proximity import signed_distance
    def tmw(n, d): v, f = world(n, dep=d); return trimesh.Trimesh(v, f, process=False)
    for sd, L_ in P["LEADS"].items():
        arm = "drill_leg_" + sd
        worst = dict(min_clear=99.0, at=None, min_to={}, chord_min=99.0, chord_max=0.0, bow_k_max=0.0, top_z_max=-99.0)
        obst_fixed = {n: trimesh.Trimesh(*FOLD[n], process=False) for n in ("frame", "hatch", "cover_top", "cap_" + sd) if n in FOLD}
        for d in list(np.arange(0, P["DEPLOY_DEG"] + 1e-6, max(A.step, 1.0))) + [P["DEPLOY_DEG"]]:
            Tm = T_of(arm, d)
            obs = dict(obst_fixed); obs[arm] = tmw(arm, d); obs[arm + "_auger"] = tmw(arm + "_auger", d)
            for pth in L_["path"]:
                a_, ta = np.array(pth["A"]), np.array(pth["tA"])
                b_ = (Tm @ np.r_[pth["B_local"], 1.0])[:3]; tb = Tm[:3, :3] @ np.array(pth["tB_local"])
                k = lead_k_for(a_, ta, b_, tb, pth["L0"]); pts, _ = lead_bezier(a_, ta, b_, tb, k)
                ch = float(np.linalg.norm(b_ - a_))
                worst.update(chord_min=min(worst["chord_min"], round(ch, 2)), chord_max=max(worst["chord_max"], round(ch, 2)),
                             bow_k_max=max(worst["bow_k_max"], round(k, 2)), top_z_max=max(worst["top_z_max"], round(float(pts[:, 2].max()), 2)))
                q = pts[2:-3]                                                                      # (its ends sit in the grip and in the hole)
                for n, m in obs.items():
                    c = float((-signed_distance(m, q)).min()) - L_["r"]                        # trimesh: + inside, so clearance = -sd - r
                    if c < worst["min_to"].get(n, 99.0): worst["min_to"][n] = round(c, 2)
                    if c < worst["min_clear"]: worst.update(min_clear=round(c, 2), at=f"d{d:.1f} {n}")
        worst["L0"] = [p["L0"] for p in L_["path"]]; worst["out_of_slot_mm"] = L_.get("out_of_slot")
        worst["ok"] = bool(worst["min_clear"] >= 0.0 and worst["min_to"][arm + "_auger"] >= 0.2)   # it may lie on the slot's mouth, never on the turning auger
        rep["leads"][sd] = worst
# hard stops: pods against the frame, leg against frame + nose + covers
STOPP = ["frame"]
pods = [n for n in DEP if n.startswith("drill_leg")]
def stop_ov(d):
    return round(sum(max(ov(world(n, dep=d), FOLD[s]), 0) for n in pods for s in STOPP), 2)
if MAIN:
    D = P["DEPLOY_DEG"]
    rep["stops"] = {"deploy_at": stop_ov(D), "deploy_+1": stop_ov(D + 1.0), "deploy_+2.5": stop_ov(D + 2.5), "fold_at_0": stop_ov(0.0), "fold_-1": stop_ov(-1.0), "fold_-3": stop_ov(-3.0)}
    kr = P["LEG_DEG"] + P["LEG_REST_DEG"]
    LS = ["frame", "nose", "cover_top", "tail_plate"]
    def leg_ov(k):
        return round(sum(max(ov(world(n, leg=k), FOLD[s]), 0) for n in LEG for s in LS if s in FOLD), 2)
    rep["stops"].update({"leg_rest_-0.5": leg_ov(kr - 0.5), "leg_rest_+2": leg_ov(kr + 2.0), "leg_fold_0": leg_ov(0.0), "leg_fold_-2": leg_ov(-2.0)})
    st = rep["stops"]
    rep["stops_ok"] = bool(st["deploy_at"] == 0 and st["deploy_+2.5"] > 1 and st["fold_at_0"] == 0 and st["fold_-3"] > 1 and st["leg_rest_-0.5"] == 0
                           and st["leg_rest_+2"] > 1 and st["leg_fold_0"] == 0 and st["leg_fold_-2"] > 1)
# slides (assembly order): (moving set, fixed set, direction, distance)
if A.slides:
    LEADS_IN = tuple(n for n in PP if n.startswith("drill_lead_"))              # round 3: laid after the decks and the clamps (step 9)
    SL = [("cover_top", ["cover_top"], [n for n in fixed_all if n not in ("cover_top", "cover_belly", "tail_plate")], (1, 0, 0), 125.0),
          ("hatch", ["hatch"], [n for n in fixed_all if n not in ("hatch", "cover_top", "cover_belly", "tail_plate")], (0, 0, 1), 30.0, (4.0, 0, 0)),
          ("hatch_fwd", ["hatch"], [n for n in fixed_all if n not in ("hatch", "cover_top", "cover_belly", "tail_plate")], (1, 0, 0), 4.0),
          ("cover_belly", ["cover_belly"], [n for n in fixed_all if n not in ("cover_top", "cover_belly", "tail_plate")], (1, 0, 0), 145.0),
          ("deck", ["deck", "vtx", "bno085", "ina219"],
           [n for n in fixed_all if n not in ("deck", "deck2", "vtx", "bno085", "ina219", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna",
                                              "cover_top", "cover_belly", "tail_plate", "hatch") + LEADS_IN], (1, 0, 0), 110.0),
          ("deck2", ["deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna"],
           [n for n in fixed_all if n not in ("deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna",
                                              "cover_top", "cover_belly", "tail_plate", "hatch") + LEADS_IN], (1, 0, 0), 110.0),
          ("tail_plate", ["tail_plate"], [n for n in fixed_all if n not in ("tail_plate", "tow_line")], (1, 0, 0), 20.0),       # v37 tail cover comes off aft (line untied)
          # v37 TPU cell clamps go in after the cells, before deck 1: down at 1.0 inboard of their seat, then out into it (2 stages)
          ("cell_pad_1_out", ["cell_pad_1"], [n for n in fixed_all if n not in ("cell_pad_1", "cell_1", "deck", "vtx", "bno085", "ina219", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna", "cover_top", "hatch", "tail_plate") + LEADS_IN], (0, 1, 0), 1.0),
          ("cell_pad_1_up", ["cell_pad_1"], [n for n in fixed_all if n not in ("cell_pad_1", "cell_1", "deck", "vtx", "bno085", "ina219", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna", "cover_top", "hatch", "tail_plate") + LEADS_IN], (0, 0, 1), 25.0, (0, 1.0, 0.0)),
          ("cell_pad_2_out", ["cell_pad_2"], [n for n in fixed_all if n not in ("cell_pad_2", "cell_2", "deck", "vtx", "bno085", "ina219", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna", "cover_top", "hatch", "tail_plate") + LEADS_IN], (0, -1, 0), 1.0),
          ("cell_pad_2_up", ["cell_pad_2"], [n for n in fixed_all if n not in ("cell_pad_2", "cell_2", "deck", "vtx", "bno085", "ina219", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna", "cover_top", "hatch", "tail_plate") + LEADS_IN], (0, 0, 1), 25.0, (0, -1.0, 0.0)),
          ("leg_carrier", ["leg_carrier", "n20_leg"], [n for n in fixed_all if n not in ("leg_carrier", "n20_leg", "cover_belly")], (0, 0, -1), 40.0),
          ("n20_deploy", ["n20_deploy"], [n for n in fixed_all if n not in ("n20_deploy", "cover_top", "hatch")], (0, 0, 1), 40.0)]
    # round 3 (review B1): the leg comes OFF this way: pod caps and leg couplers out (above), belly cover off, the holder screw out and the holder
    # with the leg N20 down (its stubs leave the cheeks by their slots), then the leg up; or, powered, raise the leg and slide the top cover
    LEGOUT = ("cap_L", "cap_R")                                   # round 9: the caps (their fingers keep the leg couplers in) come off first
    SL.append(("leg_n20_down", ["leg_carrier", "n20_leg", "leg_shaft"], [n for n in fixed_all if n not in ("leg_carrier", "n20_leg", "cover_belly") + LEGOUT] + ["righting_leg"], (0, 0, -1), 40.0))
    SL.append(("leg_up", ["righting_leg"], [n for n in fixed_all if n not in ("leg_carrier", "n20_leg", "cover_belly") + LEGOUT], (0, 0, 1), 40.0))
    SL.append(("cover_top_leg_at_90", ["cover_top"], [n for n in fixed_all if n not in ("cover_top", "cover_belly", "tail_plate")] + ["righting_leg@90"], (1, 0, 0), 125.0))
    for s_, sd in ((1, "L"), (-1, "R")):                          # round 3: the deploy couplers go in from outside along y (checked with the covers and the lid on: the stricter case)
        SL.append((f"coupler_{sd}", [f"coupler_{sd}"], [n for n in fixed_all if n not in ("cap_L", "cap_R")] + ["deploy_shaft"], (0, s_, 0), 25.0))
    for s_, sd in ((1, "L"), (-1, "R")):                          # round 9: the leg couplers go in through the front block's U groove, straight from the side or from above,
        LO = 6.6; REST = [n for n in fixed_all + dep_fams if n not in LEGOUT] + ["righting_leg"]     # the caps off, the folded pods on; then the caps go on over them
        SL.append((f"leg_coupler_{sd}_out", [f"leg_coupler_{sd}"], REST, (0, s_, 0), 30.0))
        SL.append((f"leg_coupler_{sd}_up", [f"leg_coupler_{sd}"], REST, (0, 0, 1), 25.0, (0, s_ * LO, 0)))
    for s_ in (1, -1):
        cp = "cap_L" if s_ > 0 else "cap_R"
        SL.append((cp, [cp], [n for n in fixed_all + dep_fams if n != cp] + ["righting_leg", "leg_coupler_L", "leg_coupler_R", "coupler_L", "coupler_R"], (0, s_, 0), 20.0))   # round 9: last of all, with everything in; the finger is 14 long
        pod = "drill_leg_L" if s_ > 0 else "drill_leg_R"          # the pod goes on before its cap: head slid onto the coupler along y
        fam = family(pod); cpl = "coupler_L" if s_ > 0 else "coupler_R"
        SL.append((pod, fam, [n for n in fixed_all if n not in (cp, "screws")] + [cpl, "deploy_shaft"], (0, s_, 0), 22.0))
    # round 7 (new order): the deploy couplers go in before the lid, the covers and the tail cover, so those must pass them, on and off
    # round 8: the pods too (their leads are pulled in and soldered from above, before the lid); the ON plug is out until the end
    SL = [(t[0], t[1], [n for n in t[2] if n not in ("jst_plug", "on_key")] + (["coupler_L", "coupler_R", "deploy_shaft"] + dep_fams if t[0] in ("hatch", "hatch_fwd", "cover_top", "cover_belly", "tail_plate", "cover_top_leg_at_90") else []), *t[3:]) for t in SL]
    SL.append(("jst_plug", ["jst_plug"] + [n for n in ("on_key",) if n in PP], [n for n in fixed_all if n not in ("jst_plug", "on_key")] + dep_fams, (1, 0, 0), 14.0))     # round 11: with its key; the line stays tied
    if "contact_bridge" in PP:                                    # round 11, in this order: spring, bridge with the plate, cell 2, ring and strip, cell 1 (its bay is open from above; the soft bridge gives way)
        BAY = [n for n in ("frame", "capacitor", "bms_2s", "jst_loop", "jst_charge", "n20_deploy") if n in PP]; PLA = ["contact_bridge", "contacts_rear_plate"]
        SL += [("contact_spring_in", ["contacts_front_spring"], BAY, (1, 0, 0), 5.0), ("contact_spring_up", ["contacts_front_spring"], BAY, (0, 0, 1), 25.0, (5.0, 0, 0)), ("spring_collar_up", ["spring_collar"], BAY, (0, 0, 1), 25.0),
               ("contact_bridge_in", PLA, BAY, (-1, 0, 0), 2.0), ("contact_bridge_up", PLA, BAY, (0, 0, 1), 25.0, (-2.0, 0, 0)),
               ("cell_2_back", ["cell_2", "cell_ring_2"], BAY + PLA + ["spring_collar"], (-1, 0, 0), 6.0), ("cell_2_up", ["cell_2", "cell_ring_2"], BAY + PLA, (0, 0, 1), 25.0, (-6.0, 0, 0)),
               ("cell_1_up", ["cell_1", "cell_ring_1", "contacts_mid_strip"], BAY + PLA + ["cell_2", "cell_ring_2"], (0, 0, 1), 25.0),
               ("camera_dummy_out", ["camera_dummy"], ["frame"], (-1, 0, 0), 20.0)]
    SL += [(n, [n], ["frame", "capacitor", "deck", "cell_2", "tow_line"] + [m for m in ("jst_loop", "jst_charge") if m != n], (1, 0, 0), 15.0) for n in ("jst_loop", "jst_charge")]   # in from behind
    MF = {n: to_mf(*FOLD[n]) for n in PP}
    FOLD["righting_leg@90"] = world("righting_leg", leg=90.0); MF["righting_leg@90"] = to_mf(*FOLD["righting_leg@90"])
    for sl in SL[SH::NSH]:
        tag, mov, fix, dvec, dist = sl[:5]; base = np.array(sl[5] if len(sl) > 5 else (0, 0, 0), float)
        if not all(m in PP for m in mov): continue
        worst = {}
        for t in np.arange(dist, -1e-6, -0.5):
            off = np.array(dvec, float) * t + base
            for a in mov:
                ma = MF[a].translate(tuple(float(c) for c in off))
                lo, hi = np.array(ma.bounding_box()[:3]), np.array(ma.bounding_box()[3:])
                for b in fix:
                    if b in mov or b in ("screws",) or tuple(sorted((a, b))) in OWN: continue
                    vb = FOLD[b][0]
                    if (lo > vb.max(0) + 0.01).any() or (vb.min(0) > hi + 0.01).any(): continue
                    v = float((ma ^ MF[b]).volume())
                    if v > 0.05 and v > worst.get(f"{a} | {b}", (0,))[0]: worst[f"{a} | {b}"] = (round(v, 2), round(float(t), 1))
        rep["slides"][tag] = worst
    # round 8 (second review): the M3 x 8 that is the leg couplers' handle, any head, 4 turns in: straight out 30 with its coupler (round 9: the caps off), or out 6.0 and up; the pods on
    if MAIN and "righting_leg" in PP:
        for s_, sd in ((1, "L"), (-1, "R")):
            for head, hd, hh in (("cap", 5.5, 3.0), ("countersunk", 5.6, 1.7)):
                under = P["LEG_CPL_Y1"] + 6.0 - (hh if head == "countersunk" else 0.0)
                cy = [trimesh.creation.cylinder(radius=1.5, height=8.0, sections=48), trimesh.creation.cylinder(radius=hd / 2, height=hh, sections=48)]
                cy[1].apply_translation([0, 0, 4.0 + hh / 2 - (hh if head == "countersunk" else 0.0)])
                scr = mf.Manifold()
                for c_ in cy:
                    c_.apply_transform(trimesh.transformations.rotation_matrix(-s_ * math.pi / 2, [1, 0, 0])); c_.apply_translation([P["LEG_X"], s_ * (P["LEG_CPL_Y1"] - 2.0 + 4.0), P["LEG_Z"]])
                    scr = scr + to_mf(c_.vertices, c_.faces)
                worst = {}
                for dy, dz in [(d_, 0.0) for d_ in np.arange(0, 30.01, 0.25)] + [(6.0, h_) for h_ in np.arange(0.25, 20.0, 0.25)]:
                    q_ = scr.translate((0.0, float(s_ * dy), float(dz)))
                    for b in ("frame", "drill_leg_" + sd, "hatch", "cover_top", "nose"):
                        if b not in MF: continue
                        v = float((q_ ^ MF[b]).volume())
                        if v > 0.05 and v > worst.get(b, (0,))[0]: worst[b] = (round(v, 2), dy, dz)
                rep["slides"][f"leg_handle_{sd}_{head}"] = worst
if NSH > 1 and not MAIN:
    json.dump(rep, open(f"{OUT}/check37.part{SH}.json", "w")); sys.exit(0)
# launcher zones (folded): stop springs, cradle belly rule, bbox
allv = np.vstack([FOLD[n][0] for n in PP])
rep["zones"]["folded_bbox"] = [round(float(x), 1) for x in allv.min(0)] + [round(float(x), 1) for x in allv.max(0)]
spr, bel = {}, {}
for n in PP:
    tm = trimesh.Trimesh(*FOLD[n], process=False); pts = np.vstack([tm.vertices, tm.sample(6000)])
    m = (np.abs(pts[:, 1]) > 25.0) & (pts[:, 2] < -1.1 + 0.5)
    if m.any(): spr[n] = round(float(pts[m, 2].min()), 2)
    m = pts[:, 2] < -5.0; r = np.hypot(pts[m, 1], pts[m, 2])
    bad = (r > P["R_OUT"] + 0.05) & (r < 26.0)
    if bad.any(): bel[n] = round(float(r[bad].max()), 2)
rep["zones"]["stop_spring_zone_|y|>25_z<-0.6"] = spr
rep["zones"]["cradle_belly_rule"] = bel
# round 3 (review S1): deck 1 as the clamps put it, FIT slide up: against the lips, clear of everything else
D1F = [n for n in ("deck", "vtx", "bno085", "ina219") if n in FOLD]
up = {}
for a in D1F:
    va, fa = FOLD[a]; mv = (va + np.array([0, 0, P.get("D1_UP", 0.0)]), fa)
    for b in fixed_all:
        if b in D1F or b.startswith("cell_pad") or b in FLEX: continue
        v = ov(mv, FOLD[b])
        if v > 0.05: up[f"{a} | {b}"] = round(v, 2)
rep["zones"]["deck1_pushed_up_overlaps"] = up
rep["zones"]["deck1_rides_over_clamps_mm3"] = {f"cell_pad_{i}": round(ov(FOLD["deck"], FOLD[f"cell_pad_{i}"]), 2) for i in (1, 2) if f"cell_pad_{i}" in FOLD}
# v37: the TPU cell clamps' designed interference with their cells (mm3; the preload: about 0.45 deep along the blade's foot)
rep["zones"]["cell_clamp_interference_mm3"] = {f"cell_pad_{i}": round(ov(FOLD[f"cell_pad_{i}"], FOLD[f"cell_{i}"]), 2) for i in (1, 2) if f"cell_pad_{i}" in FOLD}
# round 3 LINE TIE: the line clear of the frame (it lies 0.05 off the bar in the model) and of the tail cover (the cover carries no tow),
# the strands and the cover's window inside the launcher pusher's Ø14 hole (centred on the axis) where they cross the pusher face
if "tow_line" in FOLD and "tail_plate" in FOLD and "TIE" in P:
    lv = FOLD["tow_line"][0]; Lx = P["L_HULL"]
    tie = {}
    for nm in ("frame", "tail_plate", "deck"):
        if nm not in FOLD: continue
        tm_ = trimesh.Trimesh(*FOLD[nm], process=False)
        sel = lv[np.linalg.norm(lv[:, 1:] - np.array([P["TIE"]["line_y"], P["TIE"]["line_z"]]), axis=1) < 12.0]
        sd = trimesh.proximity.signed_distance(tm_, sel)                   # > 0 inside the part
        tie[f"line_min_clear_to_{nm}"] = round(float(-sd.max()), 3)
    tie["strands_r_max_at_face"] = round(max(math.hypot(h[1], h[2]) for h in P["TIE"]["holes"]) + P["TIE"]["line_d"] / 2, 2)   # (where the strands cross x 160)
    sec = trimesh.Trimesh(*FOLD["tail_plate"], process=False).section(plane_origin=[Lx - 0.02, 0, 0], plane_normal=[1, 0, 0])
    wr = None
    if sec is not None:
        for d_ in sec.discrete:
            c_ = d_.mean(0)
            if math.hypot(c_[1] - P["TIE"]["line_y"], c_[2] - P["TIE"]["line_z"]) < 3.0:
                wr = round(float(np.hypot(d_[:, 1], d_[:, 2]).max()), 2)
    tie["window_r_max_at_face"] = wr
    tie["pusher_hole_r"] = 7.0
    tie["ok"] = bool(tie.get("line_min_clear_to_frame", -1) >= 0 and tie.get("line_min_clear_to_tail_plate", -1) > 0.1 and
                     (tie["strands_r_max_at_face"] or 99) <= 7.0 and (wr or 99) <= 7.0)
    rep["zones"]["line_tie"] = tie
# thin walls
if A.thin:
    for n, p in PP.items():
        if not p["printable"]: continue
        if FOCUS and n not in FOCUS: continue
        tm = trimesh.Trimesh(*RAW[n], process=True)
        pts, fi = trimesh.sample.sample_surface(tm, 4000, seed=1)
        nrm = tm.face_normals[fi]
        loc, ri, ti = tm.ray.intersects_location(pts - nrm * 1e-3, -nrm, multiple_hits=False)
        d = np.full(len(pts), np.nan); d[ri] = np.linalg.norm(loc - pts[ri], axis=1)
        d = d[np.isfinite(d)]
        if len(d): rep["thin"][n] = dict(min=round(float(d.min()), 2), p1=round(float(np.percentile(d, 1)), 2), p5=round(float(np.percentile(d, 5)), 2))
rep["step_deg"] = A.step; rep["seconds"] = round(time.time() - t0, 1)
json.dump(rep, open(OUT + ("/check37.part0.json" if NSH > 1 else "/check37.json"), "w"), indent=1)
print(json.dumps(rep, indent=1))
print("CHECK", "ISSUES" if is_bad(rep) else "CLEAN")
