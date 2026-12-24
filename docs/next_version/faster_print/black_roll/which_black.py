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
F = {"winch_shaft": low(f2(two(lambda q: q["shaft"]["von_mises_mpa"]), ACROSS), f2(two(lambda q: q["shaft"]["torsion_mpa"]), TWIST)),
     "winch_collar": low(f2(two(lambda q: q["dogs"]["bend_mpa"]), ACROSS), f2(two(lambda q: q["screw"]["flank_mpa"]), ACROSS)),
     "winch_gear": f2(two(lambda q: q["gears"]["drum_gear_20t"]["lewis_mpa"]), TOOTH, TOOTH1),
     "motor_shaft": low(f2(chain("shaft d20"), TWIST), f2(chain("shaft bending"), ACROSS), f2(chain("dogs of the floating joint, bending"), ACROSS)),
     "motor_disc": low(f2(chain("centre pin in the disc"), ALONG), f2(chain("side pressure in the disc"), ALONG), f2(chain("disc's slot"), ALONG)),
     "motor_puck": f2(chain("puck between"), ALONG), "motor_cover": f2(chain("ear screws"), ALONG),
     "drum_shaft": f2(main, TWIST), "motor_pinion": f2(chain("16T pinion"), TOOTH, TOOTH1)}
for n in ("winch_shaft", "winch_collar", "winch_gear", "motor_shaft", "motor_disc", "motor_puck", "motor_cover"): assert F[n][0] >= NEED and F[n][1] >= NEED - .005, (n, F[n])
g = lambda *n: sum(G[q]["grams"] for q in n); al = lambda n: G[n + ", black"]["grams"]
S, E = 3, 10          # GUESSED in BLACK_ROLL.md: grams lost at every start, and at the end of the roll
roll = open(R + "/kedge/round11/BLACK_ROLL.md").read(); dart = int(re.search(r"\*\*With these reprints\*\* \| \*\*(\d+) g", roll)[1]); fit = int(re.search(r"Launcher's black fit test \| (\d+) g", roll)[1]); old = int(re.search(r"All of it, with the wiper motor's parts too \| (\d+) g", roll)[1])
STEP = [("Dart, with its three reprints", dart), ("Launcher's black fit test", fit + S), ("Sled, gear axle, four pins, two keys", g("sled and small parts") + S), ("Yoke and sleeve", g("yoke and sleeve") + S), ("Main shaft and small motor gear", g("main shaft and small motor gear") + S)]
need = sum(q for _, q in STEP); hot = al("motor_shaft") + al("motor_cover") + al("motor_disc") + al("motor_puck") + 2 * S
row = lambda n, what, why, plain=True: f"| {what} | {F[n][0]:.1f} | {F[n][1]:.1f} | {al(n):.0f} g | {why} |"
o = ["# Which launcher parts must be black?", "", "24 December 2026. Made by `which_black.py`. **Everything is calculated, nothing black has been printed.** No shape changes. **This is a proposal: the launcher team has to say yes.** Until then its list counts.", "",
 f"**Answer: seven of the 19 black parts can stay ordinary plastic, printed 100 % full. They are in the plain set anyway, so no gram more is printed. Dart and launcher then need about {need:.0f} g instead of {old} g. One 750 g roll is enough and leaves about {750 - E - need:.0f} g. One 500 g roll is still {need + E - 500:.0f} g short.**", "",
 "## Black, always: these carry the springs", "", "| Part | Black | Why |", "|---|---|---|",
 f"| Sled, gear axle, four spring pins, two keys | {g('sled and small parts'):.0f} g | rule D64: no spring on ordinary plastic. The axle's rib and the keys are the brake that holds the drawn springs |",
 f"| Yoke and sleeve | {g('yoke and sleeve'):.0f} g | the same rule. An ordinary yoke reaches only 0.97 with one spring, 1.5 is the least |",
 f"| Main shaft | {al('drum_shaft'):.0f} g | pulls the springs back. Ordinary: {F['drum_shaft'][0]:.1f} in use, but only {F['drum_shaft'][1]:.1f} when the fuse breaks, just at the limit |",
 f"| Small motor gear | {al('motor_pinion'):.0f} g | pulls the springs back. Ordinary teeth: {F['motor_pinion'][0]:.1f} in use, just at the limit, for hundreds of turns |", "",
 "## May stay ordinary plastic, 100 % full", "", "The numbers say how many times stronger the part is than it must be, in ordinary plastic. The project asks for 1.5.", "",
 "| Part | In use | When the fuse breaks | Saved | Remark |", "|---|---|---|---|---|",
 row("winch_shaft", "Winch shaft", "only the pull on the rope, no spring"), row("winch_collar", "Winch collar", "the same"), row("winch_gear", "Winch gear, 20 teeth", "**the weakest of the seven.** The three gears beside it are ordinary already (2.1 and 1.7). A white tooth: print it black"),
 row("motor_shaft", "Motor shaft", "**heat, see below**"), row("motor_disc", "Drive disc on the white wheel", "**heat, see below**"), row("motor_puck", "Loose ring", "**heat, see below**"), row("motor_cover", "Cover on the gearbox", "**heat, see below**"), "",
 f"**Heat is not known.** Nobody has measured how warm the wiper motor's gearbox gets. Bambu Studio's own profile takes 45 degrees as the point where ordinary plastic turns soft. So the four motor parts stay ordinary only if the gearbox stays cool: after the motor evening, battery out, lay a thermometer on the gearbox. **Under 40 degrees: fine. More, or no thermometer: print these four black, {hot:.0f} g.** The roll has that much, but then hardly anything is left for a failed print. And never leave the launcher in a hot car.", "",
 "**What these sums leave out:** sharp corners, wear, years of use, and layers that stick badly. Look for white lines after every winch day.", "",
 "## What one roll covers, in this order", "", "| Print | Plastic | All together | Left on 750 g |", "|---|---|---|---|"]
s = 0
for a, b in STEP: s += b; o.append(f"| {a} | {b:.0f} g | {s:.0f} g | {750 - E - s:.0f} g |")
o += [f"| Only if the motor runs hot: its four parts | {hot:.0f} g | {need + hot:.0f} g | {750 - E - need - hot:.0f} g |", "", f"What is left without the hot motor, {750 - E - need:.0f} g, pays for one new sled ({al('launch_carriage'):.0f} g) and one new yoke ({al('launch_carriage_yoke'):.0f} g).", "",
 f"**On a 500 g roll:** the dart, the fit test and the sled print fit ({dart + fit + S + g('sled and small parts') + S:.0f} g). Then it ends, and without the black yoke and sleeve no spring goes on.", "",
 "Counted in: 3 g for every start and 10 g at the end of the roll, both guessed. How to weigh the roll: [BLACK_ROLL.md](../../../../kedge/round11/BLACK_ROLL.md).", ""]
open(H + "/WHICH_BLACK.md", "w").write("\n".join(o)); print("\n".join(o)); assert "\u2014" not in "\n".join(o)
