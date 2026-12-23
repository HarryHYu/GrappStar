"""Drill entry statics, v37 (22 Dec 2026): how hard do the two drill tips press on the ground, and does a gentle pull on the line help?
Planar, quasi-static, dart upright on flat ground. The pods swing about a fixed hinge, so a tip cannot be pushed in along its own axis by the
pod motor: the push comes from the dart's weight (the tail lifts off once the tips touch) and from the line.
Frame: x aft from the nose tip, z up, belly at z -21. Run: python entry37.py [out37 [phys37]]  -> phys37/entry37.json"""
import json, math, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out37"; RES = sys.argv[2] if len(sys.argv) > 2 else "phys37"
J = json.load(open(f"{OUT}/parts.json")); P = J["P"]; M = json.load(open(f"{OUT}/mass_props.json"))
PX, PZ, TIP = P["DRILL_X"], P.get("DRILL_PIV_Z", 9.5), P.get("POD_TIP", 102.6); DEP = P["DEPLOY_DEG"]
_t = M["totals"]["folded"]; W = _t["mass_g"] / 1000 * 9.81; CG = (_t["cg_mm"][0], _t["cg_mm"][2])   # N, mm
NOSE = (22.0, -21.0); TAIL = (156.0, -21.0); LINE = (160.0, -3.0)   # belly contact points front / rear, line exit
rot = lambda p, a: (p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a))   # +a = tail UP in ground axes -> see below
rows = []
def tip(th): t = math.radians(th); return (PX + TIP * math.cos(t), PZ - TIP * math.sin(t))
th0 = math.degrees(math.asin((PZ + 21) / TIP))
def solve(th, T, up=6.0):
    """pods at th, tips just on the surface, line pull T (N) at `up` deg above level. Returns pitch, tip force, axial push per drill."""
    tx, tz = tip(th)
    phi = math.atan2(-21 - tz, tx - NOSE[0])            # body pitch: nose down, tail up, standing on the nose edge and the tips
    G = lambda p: ((p[0] - NOSE[0]) * math.cos(phi) - (p[1] - NOSE[1]) * math.sin(phi), (p[0] - NOSE[0]) * math.sin(phi) + (p[1] - NOSE[1]) * math.cos(phi))
    cg, ln, tp = G(CG), G(LINE), G((tx, tz))
    assert abs(tp[1]) < 1e-6
    Tx, Tz = T * math.cos(math.radians(up)), T * math.sin(math.radians(up))
    # moments about the nose edge (tail down +): W*x + Tx*z - Tz*x = N*x_tip
    N = (W * cg[0] + Tx * ln[1] - Tz * ln[0]) / tp[0]; Ntot = W - Tz
    lift = N > Ntot; N = min(N, Ntot)                    # nose off the ground: the tips carry everything (then the body tips back, drills steeper)
    ax = math.radians(th) - phi                          # drill axis below level
    push = N * math.sin(ax) + Tx * math.cos(ax); side = N * math.cos(ax) - Tx * math.sin(ax)   # along the drill, and across it (+ = digs, - = skates out)
    return dict(pods_deg=th, pull_N=T, tail_up_deg=round(math.degrees(phi), 1), drill_below_level_deg=round(math.degrees(ax), 1), tips_down_N_each=round(N / 2, 2), push_along_drill_N_each=round(push / 2, 2), across_N_each=round(side / 2, 2), nose_lifts=lift)
for th in (th0 + .01, 25, 35, DEP):
    for T in (0, 1, 2, 3, 5): rows.append(solve(round(th, 2), T))
# self feed: level body, drill moving only along itself: the dart slides aft while the pods swing
slide = TIP * (math.log(math.tan(math.radians(DEP) / 2)) - math.log(math.tan(math.radians(th0) / 2)))
def cone_d(push, q):                                     # depth at which a point (0.6 dia, 6 at 14 mm) carries `push` in soil of tip resistance q (MPa)
    d = math.sqrt(4 * push / math.pi / q); return max(0, (d - 0.6) / (5.4 / 14))
soil = {n: {f"pull {T} N": round(cone_d(solve(DEP, T)["push_along_drill_N_each"], q), 1) for T in (0, 2, 5)} for n, q in (("loose garden bed 0.1 MPa", .1), ("moist loam 0.4 MPa", .4), ("lawn 1.0 MPa", 1.0))}
res = dict(tips_touch_at_deg=round(th0, 1), deployed_deg=DEP, dart_slides_aft_mm=round(slide), pitch_mm=12, rpm=100, feed_time_s=round(slide / (12 * 100 / 60), 1), statics=rows, point_goes_in_before_any_screwing_mm=soil)
json.dump(res, open(f"{RES}/entry37.json", "w"), indent=1)
print({k: v for k, v in res.items() if k != "statics"})
for r in rows: print(r)
