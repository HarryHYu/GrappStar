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
RJ = J("base/print_sets/ready/ready.json"); TALL = RJ["5_launcher_strong_parts_PPACF_b_tall_parts.3mf"]["grams"]
STEP = [("Dart, with its three reprints", dart), ("Launcher's black fit test", fit + S), ("Sled, gear axle, four pins, two keys", g("sled and small parts") + S), ("Yoke, sleeve, winch shaft, winch collar", TALL + S), ("Motor side: main shaft, motor shaft, small motor gear, winch gear", RJ["5_launcher_strong_parts_PPACF_c_motor_side.3mf"]["grams"] + S)]
need = sum(q for _, q in STEP); hot = RJ["6_motor_strong_parts_PPACF.3mf"]["grams"] + S
row = lambda n, what, why: f"| {what} | {al(n):.0f} g | {F[n][0]:.1f} | {F[n][1]:.2f} | {why} |"
left = 750 - E - need; hand = sum(q for _, q in STEP[:4]); every = need + hot
o = ["# Which launcher parts must be black?", "", "24 December 2026. Made by `which_black.py`. **Everything is calculated, nothing black has been printed.** No shape changes.", "",
 "**Answered: all of them. No black part of the launcher becomes ordinary plastic.** This page began as a proposal to save seven. The launcher team checked it part by part and said no: [WHICH_BLACK_ANSWER](../../../review/attack_launcher/WHICH_BLACK_ANSWER.md). The first version of this page was wrong.", "",
 f"**So one 750 g roll is {every - 750 + E:.0f} g short for dart and launcher together ({every:.0f} g). But it covers the dart, its three reprints and everything black that the launcher needs for the first spring by hand: {hand:.0f} g, {750 - E - hand:.0f} g left.** The motor side comes after that, disc, loose ring and cover last. **A second roll is bought only when the police have said yes and the first is nearly used up.**", "",
 "## Why the seven stay black", "", "How many times stronger than the load the part would be **in ordinary plastic**. The project asks for 1.5.", "", "| Part | Black | In use | When the motor's fuse breaks | Why black |", "|---|---|---|---|---|",
 row("winch_shaft", "Winch shaft", "too weak: its six sided end is only 16.8 mm across. The first version used 19.8 mm and said 1.7"), row("winch_gear", "Winch gear, 20 teeth", "just at the limit"), row("winch_collar", "Winch collar", "when it sticks, the sled can hang on the line. Nobody knows how ordinary teeth wear")]
o += [row(n, b, "heat") for n, b in (("motor_shaft", "Motor shaft"), ("motor_disc", "Drive disc on the white wheel"), ("motor_puck", "Loose ring"), ("motor_cover", "Cover on the gearbox"))]
o += ["", "**The fault behind the winch parts:** the sled falls into the line and hangs there. Then the springs pull through line, drum, collar, winch shaft and gears, while an adult goes near to cut the line. If one of them breaks then, the sled shoots.", "",
 "**Heat:** the rover paper calculates 22 to 27 degrees above the air for the motor, with 10 minutes pause between missions (section 6 of [ROVER_FIT](../../../rover/ROVER_FIT.md), good to about half, the motor is guessed). In a shed of 35 degrees that is 57 to 62. Bambu Studio's own profile takes 45 as the point where ordinary plastic turns soft.", "",
 "The others were never in question: sled, gear axle, pins, keys, yoke and sleeve carry the springs (rule D64). " + f"Main shaft and small motor gear in ordinary plastic: only {F['drum_shaft'][1]:.1f} and {F['motor_pinion'][0]:.1f}.", "",
 "## What one roll covers, in this order", "", "| Print | Plastic | All together | Left on 750 g |", "|---|---|---|---|"]
s = 0
for a, b in STEP: s += b; o.append(f"| {a} | {b:.0f} g | {s:.0f} g | {750 - E - s:.0f} g |")
o += [f"| Last: disc, loose ring, cover on the wiper motor | {hot:.0f} g | {every:.0f} g | **{every - 750 + E:.0f} g short** |", "", f"**So:** weigh the roll before every print. After the first four lines stop and count: the launcher works by hand without the last two. Springs only when the police have answered and an adult is there. The three reprints of the dart are counted in. Not needed, then up to 77 g more are left, still {every - 77 - 750 + E:.0f} g too few for everything.", "",
 f"**On a 500 g roll:** the dart, the fit test and the sled print fit ({dart + fit + S + g('sled and small parts') + S:.0f} g). Then it ends, and without the black yoke and sleeve no spring goes on.", "",
 "Counted in: 3 g for every start and 10 g at the end of the roll, both guessed. How to weigh the roll: [BLACK_ROLL.md](../../../../kedge/round11/BLACK_ROLL.md).", ""]
open(H + "/WHICH_BLACK.md", "w").write("\n".join(o)); print("\n".join(o)); assert "\u2014" not in "\n".join(o)
