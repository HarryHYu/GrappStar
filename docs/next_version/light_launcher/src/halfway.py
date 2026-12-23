"""The half way launcher: hours and grams from the project's own slicer list, new parts by a line through that list.  python halfway.py
KNOWN = part exists, time and grams from print_report.json. NEW = my guess of the grams, hours from the fit."""
import json, os, math
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../base")
P = {p["name"]: p for p in json.load(open(R+"/out/d51/pack/print_report.json"))["parts"]}
sets = json.load(open(R+"/print_sets/sets.json"))
print("present launcher, files in base/print_sets:", {k: (round(sum(x["time_h"] for x in v), 1), round(sum(x["grams"] for x in v))) for k, v in sets.items()}, "all:", round(sum(x["time_h"] for v in sets.values() for x in v), 1), "h")
fit = {}
for m in ("PLA", "PPA-CF"):
    a = np.array([(p["mass_g"], p["time_h"]) for p in P.values() if p["material"] == m]); fit[m] = np.polyfit(a[:, 0], a[:, 1], 1)
    e = np.polyval(fit[m], a[:, 0])/a[:, 1]; print(m, f"hours = {fit[m][1]:.2f} + {fit[m][0]:.4f} x grams")
hrs = lambda m, g, n: n*fit[m][1]+g*fit[m][0]
known = lambda names: (sum(P[n]["time_h"] for n in names), sum(P[n]["mass_g"] for n in names))
WINCH = "winch_frame winch_shaft winch_collar winch_drum winch_bushing winch_finger_collar winch_finger_drum".split()
MOTOR = "motor_cover motor_disc motor_puck motor_shaft".split()
BUMP = ["launch_bumper_l", "launch_bumper_r"]
NEW = dict(rails=("PLA", 420, 4), front_and_ties=("PLA", 120, 3), foot_and_prop=("PLA", 200, 3), red_bar=("PLA", 25, 1), sled=("PPA-CF", 130, 2), hook=("PPA-CF", 25, 3))
BM = dict(motor_mount=("PLA", 150, 1), box=("PLA", 50, 2)); CH = dict(crank=("PLA", 71, 1), pawl=("PPA-CF", 15, 2))
def total(kn, new, bought):
    h, g = known(kn); 
    for m, w, n in new.values(): h += hrs(m, w, n); g += w
    n_parts = len(kn)+sum(x[2] for x in new.values()); return h, g, g+bought, n_parts
B = total(WINCH+MOTOR+BUMP, {**NEW, **BM}, 1190+160+110+60+40); C = total(WINCH+BUMP, {**NEW, **CH}, 160+30)
for n, r in (("B motor winds, hook throws", B), ("C hand winds, hook throws", C)): print(f"{n}: {r[0]:.0f} h, printed {r[1]:.0f} g, launcher {r[2]/1000:.1f} kg, about {r[3]} printed parts")
win = [x for x in sets["hand"] if "1_of_7" in x["file"]][0]; print("winch plate that all can use:", win["file"], win["time_h"], "h")
# the draw with the motor straight on the winch (no gears)
F = 3*(4+.114*(23.8+240.9)); 
for r in (21, 29): print(f"three springs {F:.0f} N on the drum at {r} mm: {F*1.06*r/1000:.1f} N m at the white wheel = {F*1.06*r/60:.0f} % of 6 N m (range of the guess 4.5 to 12: {F*1.06*r/45:.0f} to {F*1.06*r/120:.0f} %); tow 50 N: {50*1.09*r/1000:.1f} N m. Today 2.0 and 1.7 N m")
print(f"hook: rubs with {.25*F:.0f} N, a 1 : 3 lever makes it {.25*F/3:.0f} N, x 6 mm crank = {.25*F/3*.006:.2f} N m; the drill gear motor stalls at about 0.18 N m at 7.4 V")
