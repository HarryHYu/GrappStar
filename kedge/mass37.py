"""v37 mass properties (massprops.py format, so mass34.load / flight35 work): every part's volume, area, centroid and unit-density
inertia in the folded, deployed and leg-out poses, with the v37 materials (Harry 20 Dec: everything prints at 100 % infill now, PLA included):
  PPA-CF parts (parts.json "material") 100 % infill, 1.20 g/cm3 (assumed; check the spool's data sheet)
  PETG covers and lid: solid (1 mm shells print solid), 1.27 g/cm3
  TPU nose: solid, 1.21 g/cm3
  PLA parts (leg, augers): solid (100 %), 1.24 g/cm3
  bought parts: dart_model.BOUGHT_G (catalogue, not weighed) + screws / inserts; the putty only when PUTTY_G is set
python3 mass37.py OUT [PUTTY_G]  -> OUT/mass_props.json"""
import json, math, sys, os, numpy as np, trimesh
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dart_model as dm
OUT = sys.argv[1]; PUTTY = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
J = json.load(open(OUT + "/parts.json")); P = J["P"]; PP = {p["name"]: p for p in J["parts"]}
RHO = {"PPA-CF": 1.20e-3, "PETG": 1.27e-3, "TPU": 1.21e-3, "PLA": 1.24e-3}
WALL, INFILL = 1.7, 1.00                    # v37: 100 % infill everywhere
BOUGHT = dict(dm.BOUGHT_G)
BOUGHT.update({"n20_leg": 10.5, "contacts_front_spring": 0.5, "contacts_mid_strip": 0.3, "contacts_rear_plate": 0.3,
               "screws": 5 * 0.55, "inserts": 5 * 0.25, "tow_line": 0.0})   # round 3: 5 x M3 x 8, 5 inserts in the frame (the drills' nut + jam insert parts carry 0.5 g each)
ZERO = set(dm.ZERO_G) | {"leg_shaft"} | ({"camera"} if "camera_dummy" in PP else set())       # round 11: the first throws fly with the soft dummy in the camera's place
EXTRA = [("wiring + solder (v37: corridors beside the cells, deck to the tail, drill service loops)", 12.5, (95.0, 0.0, -2.0)),
         ("tape, heat shrink, zip ties (no glue in v37)", 2.0, (90.0, 0.0, 0.0)), ("tether knot and line round the frame's tie bar", 0.5, (158.0, 0.0, -3.0))]
kids = {}
def root(n):
    while PP[n].get("parent"): n = PP[n]["parent"]
    return n
POSES = dict(folded=dict(kick=0.0, deploy=0.0), deployed=dict(kick=0.0, deploy=P["DEPLOY_DEG"]), leg_out=dict(kick=P["LEG_DEG"], deploy=0.0))
def T(n, pose):
    r = root(n); p = PP[r]; M = np.eye(4)
    chain = []; q = PP[n]
    while True:
        chain.append(q)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    for i, q in enumerate(chain[::-1]):
        if i == 0 and q.get("axis"):
            d = POSES[pose]["kick"] if q.get("joint") == "leg" else POSES[pose]["deploy"]
            M = M @ TM(q["pos"]) @ RM(math.radians(q.get("sgn", 1) * d), [0, 1, 0])
        else:
            M = M @ TM(q["pos"])
    return M
def part_g(n, m):
    p = PP[n]
    if n == "ballast": return PUTTY
    if p.get("mass_g") is not None: return float(p["mass_g"])
    if p["printable"]:
        mat = p.get("material", "PLA"); V = m.volume
        if mat == "PLA":
            shell = min(V, m.area * WALL); return RHO["PLA"] * (shell + INFILL * max(0.0, V - shell))
        return RHO[mat] * V
    if n in ZERO: return 0.0
    return BOUGHT.get(n, 0.0)
out = {}; tot = {k: [0.0, np.zeros(3)] for k in POSES}; bymat = {}
for n, p in PP.items():
    z = np.load(f"{OUT}/{n}.npz"); m = trimesh.Trimesh(np.asarray(z["v"], float), z["f"], process=False)
    row = dict(printable=p["printable"], group=p["group"], parent=p.get("parent"), root=root(n), material=p.get("material"),
               volume_mm3=round(float(m.volume), 1), area_mm2=round(float(m.area), 1), watertight=bool(m.is_watertight))
    g = part_g(n, m)
    if p["printable"]:
        row["printed_g"] = round(g, 2); bymat[p.get("material", "PLA")] = bymat.get(p.get("material", "PLA"), 0) + g
    else: row["bought_g"] = round(g, 2)
    for pose in POSES:
        mm = m.copy(); mm.apply_transform(T(n, pose))
        c = mm.center_mass if mm.is_watertight and mm.volume > 1 else mm.bounds.mean(0)
        row[pose] = dict(centroid_mm=[round(float(x), 2) for x in c],
                         inertia_unit_density_mm5=[[round(float(x), 1) for x in r_] for r_ in (mm.moment_inertia if mm.is_watertight else np.zeros((3, 3)))])
        tot[pose][0] += g; tot[pose][1] += g * np.asarray(c)
    out[n] = row
totals = {}
for pose, (M, mc) in tot.items():
    for nm, g, c in EXTRA:
        M += g; mc = mc + g * np.asarray(c)
    totals[pose] = dict(mass_g=round(float(M), 1), cg_mm=[round(float(x), 2) for x in mc / M])
pg = sum(r.get("printed_g", 0) for r in out.values()); bg = sum(r.get("bought_g", 0) for r in out.values()) + sum(e[1] for e in EXTRA)
json.dump(dict(frame="dart: nose tip x 0, +x to the tail, +y left, +z up (hull axis z 0), belly z -21 lying flat",
               poses={k: dict(leg_or_kick_deg=v["kick"], deploy_deg=v["deploy"]) for k, v in POSES.items()},
               print_rule=dict(rho_g_mm3=RHO, pla_wall_mm=WALL, pla_infill=INFILL, ppa_petg_tpu="solid"), ballast_g=PUTTY,
               totals=totals, printed_g=round(pg, 1), printed_by_material={k: round(v, 1) for k, v in bymat.items()}, bought_g=round(bg, 1),
               extras=[[e[0], e[1], list(e[2])] for e in EXTRA], parts=out), open(OUT + "/mass_props.json", "w"), indent=1)
print("printed", round(pg, 1), "g", {k: round(v, 1) for k, v in bymat.items()}, "| bought + extras", round(bg, 1), "g | putty", PUTTY)
for k, v in totals.items(): print(k, v)
for n, r in sorted(out.items(), key=lambda kv: -kv[1].get("printed_g", 0))[:14]:
    if r.get("printed_g"): print("  %-18s %-6s %6.2f g  %6.2f cm3" % (n, r["material"], r["printed_g"], r["volume_mm3"] / 1000))
