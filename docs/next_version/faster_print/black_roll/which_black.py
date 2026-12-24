"""Which launcher parts must be black, which may stay ordinary plastic?   python which_black.py  -> WHICH_BLACK.md
Pull and twist in the parts: the launcher's own sums, base/out/d51/physics (motor_chain.json, d51_physics.json). Allowed values: the same project's (base/physics/holds.py, D51.md part 7).
Grams: grams.json (slice_black.py) and kedge/round11/BLACK_ROLL.md. Only the main shaft's own twist is worked out here, no paper had it. No shape is changed."""
import json, math, os, re; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../../.."); J = lambda f: json.load(open(f if f[0] == "/" else R + "/" + f))
M, D, G = J("base/out/d51/physics/motor_chain.json"), J("base/out/d51/physics/d51_physics.json")["strength"], J(H + "/grams.json")
ALONG, ACROSS, TWIST, TOOTH, TOOTH1, NEED = 35., 15., 7.5, 15., 40., 1.5          # MPa for ordinary plastic: holds.py PLA_IN, PLA_Z, PLA_Z / 2; teeth for many times and for once, D51.md; the project's smallest factor
def chain(w): return [next(q["mpa"] for q in M[k] if w in q["link"]) for k in ("links_cock", "links_break")]
t, p = D["tow_75n"], D["pin_slip"]; two = lambda f: (f(t), f(p)); f2 = lambda v, a, b=None: (a / v[0], (b or a) / v[1])
main = [16 * n * 1e3 / (math.pi * 22.0 ** 3) for n in (M["cases"]["three springs"]["T_main"], M["break_main_nm"])]          # a round bar 22 mm thick, inside the six sided one (measured in the drawing: 11.0 mm from the middle to the flat)
low = lambda *q: (min(a[0] for a in q), min(a[1] for a in q))
end = [16 * q["drum_torque_nm"] * 1e3 / (math.pi * 16.8 ** 3) for q in (t, p)]          # the winch shaft's six sided end, 16.8 mm across (measured in the print file). The older sums took the round part, 19.8 mm: too good
F = {"winch_shaft": f2(end, TWIST),
     "winch_collar": low(f2(two(lambda q: q["dogs"]["bend_mpa"]), ACROSS), f2(two(lambda q: q["screw"]["flank_mpa"]), ACROSS)),
     "winch_gear": f2(two(lambda q: q["gears"]["drum_gear_20t"]["lewis_mpa"]), TOOTH, TOOTH1),
     "motor_shaft": low(f2(chain("shaft d20"), TWIST), f2(chain("shaft bending"), ACROSS), f2(chain("dogs of the floating joint, bending"), ACROSS)),
     "motor_disc": low(f2(chain("centre pin in the disc"), ALONG), f2(chain("side pressure in the disc"), ALONG), f2(chain("disc's slot"), ALONG)),
     "motor_puck": f2(chain("puck between"), ALONG), "motor_cover": f2(chain("ear screws"), ALONG),
     "drum_shaft": f2(main, TWIST), "motor_pinion": f2(chain("16T pinion"), TOOTH, TOOTH1)}
for n in ("motor_shaft", "motor_disc", "motor_puck", "motor_cover"): assert F[n][0] >= NEED and F[n][1] >= NEED - .005, (n, F[n])
g = lambda *n: sum(G[q]["grams"] for q in n); al = lambda n: G[n + ", black"]["grams"]
S, E = 3, 10          # GUESSED in BLACK_ROLL.md: grams lost at every start, and at the end of the roll
roll = open(R + "/kedge/round11/BLACK_ROLL.md").read(); dart = int(re.search(r"\*\*With these reprints\*\* \| \*\*(\d+) g", roll)[1]); fit = int(re.search(r"Launcher's black fit test \| (\d+) g", roll)[1]); old = int(re.search(r"All of it, with the wiper motor's parts too \| (\d+) g", roll)[1])
TALL = J("base/print_sets/ready/ready.json")["5_launcher_strong_parts_PPACF_b_tall_parts.3mf"]["grams"]
STEP = [("Dart, with its three reprints", dart), ("Launcher's black fit test", fit + S), ("Sled, gear axle, four pins, two keys", g("sled and small parts") + S), ("Yoke, sleeve, winch shaft, winch collar", TALL + S), ("Main shaft, small motor gear, winch gear", g("main shaft, small motor gear, winch gear") + S)]
need = sum(q for _, q in STEP); hot = al("motor_shaft") + al("motor_cover") + al("motor_disc") + al("motor_puck") + 2 * S
row = lambda n, what, why: f"| {what} | {al(n):.0f} g | {F[n][0]:.1f} | {F[n][1]:.2f} | {why} |"
left = 750 - E - need
o = ["# Which launcher parts must be black?", "", "24 December 2026. Made by `which_black.py`. **Everything is calculated, nothing black has been printed.** No shape changes.", "",
 f"**Answer: 15 of the 19 stay black. The four parts on the wiper motor may stay ordinary plastic, but only after a heat test. Then dart and launcher need about {need:.0f} g instead of {old} g: one 750 g roll is just enough, about {left:.0f} g are left, not enough for a new sled ({al('launch_carriage'):.0f} g). No heat test, or too hot: 750 g is {hot - left:.0f} g short. One 500 g roll never covers both.**", "",
 "**Corrected on 24 December after the launcher team's answer** (WHICH_BLACK_ANSWER, on helper/launcher-fix). The first version let the three winch parts stay ordinary too. That was wrong: see the next table.", "",
 "## Black, always", "", "How many times stronger than the load the part would be **in ordinary plastic**. The project asks for 1.5.", "", "| Part | Black | In use | When the motor's fuse breaks | Why black |", "|---|---|---|---|---|",
 f"| Sled, gear axle, four spring pins, two keys | {g('sled and small parts'):.0f} g | | | rule D64: no spring on ordinary plastic. The axle's rib and the keys are the brake that holds the drawn springs |",
 f"| Yoke and sleeve | {g('yoke and sleeve'):.0f} g | 0.97 | | the same rule: the yoke with one spring |",
 row("winch_shaft", "Winch shaft", "its six sided end is only 16.8 mm across. The first version used 19.8 mm and said 1.7"), row("winch_collar", "Winch collar", "strong enough on paper. But when it sticks, the sled can hang on the line, and nobody knows how ordinary teeth wear"),
 row("winch_gear", "Winch gear, 20 teeth", "just at the limit"), row("drum_shaft", "Main shaft", "just at the limit"), row("motor_pinion", "Small motor gear", "just at the limit, for hundreds of turns"), "",
 "**Why the winch parts count as spring parts:** in one known fault the sled falls into the line and hangs there. Then the springs pull through line, drum, collar, winch shaft and gears, while an adult goes near to cut the line. If one of them breaks then, the sled shoots.", "",
 "## May stay ordinary, 100 % full, if the heat test is passed", "", "| Part | Saved | In use | When the fuse breaks |", "|---|---|---|---|"]
o += [f"| {b} | {al(n):.0f} g | {F[n][0]:.1f} | {F[n][1]:.1f} |" for n, b in (("motor_shaft", "Motor shaft"), ("motor_disc", "Drive disc on the white wheel"), ("motor_puck", "Loose ring"), ("motor_cover", "Cover on the gearbox"))]
o += ["", "They lie in the same path as the winch parts, but they are strong enough. They are in the plain set already, so nothing extra is printed.", "",
 "**The heat test** (from the launcher team's answer). Nobody has measured how warm the gearbox gets. Rubber bands or no load, **no spring**, ordinary motor parts on. Five full draws one after the other, plug out, thermometer on the gearbox beside the cover, once more after 5 minutes. Take off the air's temperature, add 35. **Under 45 degrees: ordinary is fine. More, or no thermometer: these four black.** Once more after the first five shots with one spring, plug out and sled at the front.", "",
 "**What the sums leave out:** the blow when something slips, sharp corners, wear, a load that stays on for long, layers that stick badly.", "",
 "## What one roll covers, in this order", "", "| Print | Plastic | All together | Left on 750 g |", "|---|---|---|---|"]
s = 0
for a, b in STEP: s += b; o.append(f"| {a} | {b:.0f} g | {s:.0f} g | {750 - E - s:.0f} g |")
o += [f"| No heat test, or too hot: the four motor parts | {hot:.0f} g | {need + hot:.0f} g | **{hot - left:.0f} g short** |", "", "**So:** weigh the roll before every print. Do the heat test before the last black print. The dart's three reprints are counted in: not needed, then up to 77 g more are left.", "",
 f"**On a 500 g roll:** the dart, the fit test and the sled print fit ({dart + fit + S + g('sled and small parts') + S:.0f} g). Then it ends, and without the black yoke and sleeve no spring goes on.", "",
 "Counted in: 3 g for every start and 10 g at the end of the roll, both guessed. How to weigh the roll: [BLACK_ROLL.md](../../../../kedge/round11/BLACK_ROLL.md).", ""]
open(H + "/WHICH_BLACK.md", "w").write("\n".join(o)); print("\n".join(o)); assert "\u2014" not in "\n".join(o)
