"""all pulls with their settings -> out/pulls.csv, and the curves -> out/curves.csv"""
import glob, os, csv, numpy as np, importlib.util as iu
q = iu.spec_from_file_location("sm", "sum.py"); m = iu.module_from_spec(q); q.loader.exec_module(m)
D = dict(mu=.5, mur=.1, coh=0, E="2e6", muw=.4, cohwall=.5, gap=.002, d=5, v=.05, angle=50, rope=5, part=1, body=1, lock=0, rpm=0, m=.2551, ropex=160, ropez=18, Lx=.24, Ly=.111, H=.105, pack=""); K = list(D); W = []; cv = {}
cmd = {l.split()[0]: l for f in ("all.txt", "all2.txt", "all3.txt", "all4.txt", "all5.txt") for l in open(f).read().splitlines()}
S = dict(sand="mu=.5 mur=.125 coh=0", moist="mu=.5 mur=.125 coh=36000", bed="mu=.5 mur=.125 coh=12000", damp="mu=.5 mur=.125 coh=5200", moistsmooth="mu=.35 mur=.05 coh=36000")
for f in sorted(glob.glob("runs/*_p*.csv")):
    n = os.path.basename(f)[:-4]
    if not os.path.exists(f[:-4] + ".log"): continue
    a = open(f[:-4] + ".log").readline().split() if n not in cmd else " ".join(S.get(z, z) for z in cmd[n].split()[1:]).split(); o = m.one(f)
    if not o: continue
    k = dict(D); k.update({z.split("=")[0]: z.split("=")[1] for z in a if "=" in z and z.split("=")[0] in D}); soil = "sand" if n.startswith(("loose", "dense")) else n.split("_")[0]
    k["coh"] = float(k["coh"]) / 4          # pull / grain diameter^2, as in SETTINGS.md
    W.append([n, soil] + [k[z] for z in K] + [round(o[z], 2) for z in ("high3", "at3", "high10", "left20", "pitch20", "lift20", "turn")])
    r = np.genfromtxt(f, delimiter=",", names=True); w = np.arange(.5, 25.6, .5); cv[n] = np.round([r["rope_N"][(r["way_mm"] >= x - .25) & (r["way_mm"] < x + .25)].mean() if ((r["way_mm"] >= x - .25) & (r["way_mm"] < x + .25)).any() else np.nan for x in w], 2)
H = ["name", "soil", "friction", "rolling_share", "stickiness_Pa", "stiffness_Pa", "friction_on_drill", "stickiness_on_drill_share", "reach_of_stickiness_share", "grain_mm", "pull_speed_m_s", "drill_angle_deg", "rope_up_deg", "part_of_drill_in", "body_touches_ground", "can_not_tip", "drill_turns_per_min_plus_is_outward", "dart_kg", "rope_tie_from_point_mm", "rope_tie_height_mm", "box_x_m", "half_box_y_m", "box_depth_m", "filling", "highest_N_mean_over_3mm", "at_way_mm", "highest_in_first_10mm_N", "left_after_20mm_N", "nose_up_at_20mm_deg", "lifted_at_20mm_mm", "most_torque_one_drill_Nm"]
with open("out/pulls.csv", "w", newline="") as f: csv.writer(f).writerows([["# SIMULATED, not measured. program hold.cpp"], H] + W)
with open("out/curves.csv", "w", newline="") as f: x = csv.writer(f); x.writerow(["way_mm (simulated rope pull in N, mean over 0.5 mm)"] + list(cv)); x.writerows([[w[i]] + [cv[n][i] for n in cv] for i in range(len(w))])
print(len(W), "pulls")
