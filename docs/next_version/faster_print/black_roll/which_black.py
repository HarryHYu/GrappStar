"""Which launcher parts must be black, which may stay ordinary plastic?   python which_black.py  -> WHICH_BLACK.md
Pull and twist in the parts: the launcher's own sums, base/out/d51/physics (motor_chain.json, d51_physics.json). Allowed values: the same project's (base/physics/holds.py, D51.md part 7).
Grams of single parts: grams.json (slice_black.py). Grams of the prints: plan.py, out of the sliced files. Only the main shaft's own twist is worked out here, no paper had it. No shape is changed."""
import json, math, os, re, sys; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../../.."); J = lambda f: json.load(open(f if f[0] == "/" else R + "/" + f))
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
sys.path.insert(0, H); sys.dont_write_bytecode = True; import plan as P          # the grams, out of the sliced files
row = lambda n, what, why: f"| {what} | {al(n):.0f} g | {F[n][0]:.1f} | {F[n][1]:.2f} | {why} |"
o = ["# Which launcher parts must be black?", "", "24 December 2026. Made by `which_black.py`. **Everything is calculated, nothing black has been printed.** No shape changes.", "",
 "**Answered: all of them. No black part of the launcher becomes ordinary plastic.** This page began as a proposal to save seven. The launcher team checked it part by part and said no: [WHICH_BLACK_ANSWER](../../../review/attack_launcher/WHICH_BLACK_ANSWER.md). The first version of this page was wrong.", "",
 f"**Nothing more is bought now. One 750 g roll covers the dart and the whole launcher worked by hand ({P.hand + P.reserve:.0f} g); the motor side comes after that, and its last three parts (disc, loose ring, cover) wait until the launcher has worked by hand.** In the {P.hand + P.reserve:.0f} g are three prints of the dart once more. Without them it is {P.hand:.0f} g, {P.use - P.hand:.0f} g left. All black prints together: {P.every:.0f} g, {P.every - P.use:.0f} g more than the roll gives, even when nothing fails.", "",
 "## Why the seven stay black", "", "How many times stronger than the load the part would be **in ordinary plastic**. The project asks for 1.5.", "", "| Part | Black | In use | When the motor's fuse breaks | Why black |", "|---|---|---|---|---|",
 row("winch_shaft", "Winch shaft", "too weak: its six sided end is only 16.8 mm across. The first version used 19.8 mm and said 1.7"), row("winch_gear", "Winch gear, 20 teeth", "just at the limit"), row("winch_collar", "Winch collar", "when it sticks, the sled can hang on the line. Nobody knows how ordinary teeth wear")]
o += [row(n, b, "heat") for n, b in (("motor_shaft", "Motor shaft"), ("motor_disc", "Drive disc on the white wheel"), ("motor_puck", "Loose ring"), ("motor_cover", "Cover on the gearbox"))]
o += ["", "**The fault behind the winch parts:** the sled falls into the line and hangs there. Then the springs pull through line, drum, collar, winch shaft and gears, while an adult goes near to cut the line. If one of them breaks then, the sled shoots.", "",
 "**Heat:** the rover paper calculates 22 to 27 degrees above the air for the motor, with 10 minutes pause between missions (section 6 of [ROVER_FIT](../../../rover/ROVER_FIT.md), good to about half, the motor is guessed). In a shed of 35 degrees that is 57 to 62. Bambu Studio's own profile takes 45 as the point where ordinary plastic turns soft.", "",
 "The others were never in question: sled, gear axle, pins, keys, yoke and sleeve carry the springs (rule D64). " + f"Main shaft and small motor gear in ordinary plastic: only {F['drum_shaft'][1]:.1f} and {F['motor_pinion'][0]:.1f}.", "",
 "## What one roll covers, and what if a plate fails", "", "In the order of printing. A print fails once, at its very end, and nothing of it can be used: that is the worst case.", "", "| Print | This print | All together | If it fails once: launcher by hand, and the motor side? |", "|---|---|---|---|"]
s = 0; U = P.upto("dart") + P.need("fit") + P.need("sled"); bad = P.use - P.hand - P.reserve - P.need("tall"); assert 500 - P.END - U > P.need("tall_yoke_sleeve") and 500 - P.END - U < P.need("tall")
for n, w, g_ in P.ORDER: s += P.need(n); o.append(f"| {'**' if n == 'tall' else ''}{w}{'**' if n == 'tall' else ''} | {P.need(n):.0f} g | {s:.0f} g, {P.left(s)} | {('**' + P.fits(n) + '**' if P.fails(n) < 0 else P.fits(n)) if g_ != 'motor' else 'the launcher by hand is done, this waits'} |")
o += ["", f"**The tall parts are the only plate whose loss one roll cannot carry.** " + f"{-P.fails('tall'):.0f} g short is less than our guesses are good for, so it may just fit. Do not count on it. So:", "",
 "1. **Print the tall plate last of the launcher by hand.** Then the roll tells the truth: weigh it, and everything else is there already. The motor side comes only after it.",
 f"2. **Better: print it in two goes.** Open the file, delete winch shaft and collar, print yoke and sleeve ({P.need('tall_yoke_sleeve'):.0f} g). Then the same file, the other two ({P.need('tall_shaft_collar'):.0f} g). One start more, and when the bigger half fails, {P.two:.0f} g are still left. Nothing else in the file changes, all stays 100 % full.",
 f"3. **It stopped near the end?** Collar and sleeve are whole at 92 % ([the pieces](../launcher_pieces/README.md)). Then only yoke and winch shaft again, {P.need('tall_again'):.0f} g: {P.near_end:.0f} g left.",
 "4. **Last of all the three parts on the wiper motor.** They fit on no roll of 750 g together with the rest.", "",
 f"**Two bad days:** the dart uses its whole reserve (body, go 1, drills once more, {P.reserve:.0f} g) and the tall plate fails too: {-bad:.0f} g short. In two goes: the roll is used up to the last gram, so do not count on it either.", "",
 f"**On a 500 g roll:** the dart, the fit test and the sled plate fit ({U:.0f} g). Then {500 - P.END - U:.0f} g are left: enough for yoke and sleeve alone, not for the winch shaft and collar too.", "",
 f"**What is in the grams:** out of the sliced files of today, parts, supports and rim. The program does not count what the printer pushes out to clean itself: {P.START} g for every start and {P.END} g at the end of the roll are GUESSED. Weigh the roll before and after the first small piece, then we know. How: [BLACK_ROLL.md](../../../../kedge/round11/BLACK_ROLL.md). A print file has changed? `slice_all.py`, then `which_black.py`; `docs/build/test_black_roll.py` goes red until then.", ""]
open(H + "/WHICH_BLACK.md", "w").write("\n".join(o)); print("\n".join(o)); assert "\u2014" not in "\n".join(o)
