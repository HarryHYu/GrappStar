"""v37 round 4 (review minor): write the righting / tow sim's job from the FINAL CAD before the sim runs (round 3 ran a job made from an
earlier mass state: hull 199.2 g, CG x 82.9, while the final dart was 254.5 g, CG x 82.33).
The sim takes the HULL as one body and adds the two pods and the leg itself, so the job's hull is the folded dart minus every part
whose moving root is a pod or the leg: its mass and its CG (x along the dart; cgUp = its z). The tie is the line's exit (P.TIE).
  python3 simjob37.py ../../out37 F37_rigid_tie.job      (rewrites the job in place, prints what changed)"""
import json, sys
OUT, JOBF = sys.argv[1], sys.argv[2]
M = json.load(open(OUT + "/mass_props.json")); P = json.load(open(OUT + "/parts.json"))["P"]
tot = M["totals"]["folded"]; mov = {"drill_leg_L": [0.0, 0.0, 0.0, 0.0], "drill_leg_R": [0.0, 0.0, 0.0, 0.0], "righting_leg": [0.0, 0.0, 0.0, 0.0]}
for n, p in M["parts"].items():
    r = p.get("root")
    if r not in mov: continue
    m = (p.get("printed_g") if p.get("printable") else p.get("bought_g")) or 0.0; c = p["folded"]["centroid_mm"]
    mov[r][0] += m
    for i in range(3): mov[r][i + 1] += m * c[i]
hull = tot["mass_g"] - sum(v[0] for v in mov.values())
cg = [(tot["mass_g"] * tot["cg_mm"][i] - sum(v[i + 1] for v in mov.values())) / hull for i in range(3)]
J = json.load(open(JOBF)); old = dict(mass=J["D"]["hull"]["mass"], cgX=J["D"]["hull"]["cgX"], cgUp=J["cgUp"], tieY=J["cfg"].get("tieY"))
J["D"]["hull"]["mass"] = round(hull / 1000.0, 4); J["D"]["hull"]["cgX"] = round(cg[0], 2); J["cgUp"] = round(cg[2], 2)
J["D"]["pod"]["mass"] = round(mov["drill_leg_L"][0] / 1000.0, 4); J["D"]["leg"]["mass"] = round(mov["righting_leg"][0] / 1000.0, 4)
J["D"]["pod"].update(pivotX=float(P["DRILL_X"]), pivotY=float(P["DRILL_PIV_Z"]), stopDeg=float(P["DEPLOY_DEG"]), len=float(P["POD_TIP"]))   # round 6: the pods' axle and stops from the CAD too
J["cfg"]["tieX"] = float(P["L"]) if "L" in P else J["cfg"]["tieX"]; J["cfg"]["tieY"] = float(P["TIE"]["line_z"])
json.dump(J, open(JOBF, "w"))
print("sim job: hull %.1f g (was %.1f), CG x %.2f (was %.2f), z %.2f (was %.2f), pods %.1f g, leg %.1f g, tie z %.1f; dart %.1f g, CG x %.2f"
      % (hull, old["mass"] * 1000, cg[0], old["cgX"], cg[2], old["cgUp"], mov["drill_leg_L"][0], mov["righting_leg"][0], J["cfg"]["tieY"], tot["mass_g"], tot["cg_mm"][0]))
