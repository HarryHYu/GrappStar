"""Which planned test changes a decision, and how often for each hour of the student?   python tests_worth.py > tests_worth.txt   (half a minute, fixed seeds)
Pretend data, nothing measured. The world of garden, sand, screw, scoop and wheels is the one of next_version/which_way/january.py, unchanged: 100,000 imagined months, in 1 of 4 a truth lies far from our guess.
For each test: what would we do TODAY, without it? What would we do after it, by the rule of its sheet? "Changes" = share of months in which the two differ. Not counted: a good number for the paper.
MACHINE questions (none / small screw / scoop laid out by hand): rule of WHAT_WOULD_CHANGE_THE_ANSWER.md. Right = the machine holds 1.5 times what the rover needs, or none does.
Lines marked G: the chance itself is a guess, or comes from the "how sure" of predictions.csv. Minutes: from the sheets where they say it, else G. With the evening before and after, without printing and without the way there."""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [os.path.join(H, "../next_version/which_way")]
import january as J
N = 100000; T = J.truth(N, 11); O = J.tests(T); R = np.random.default_rng(5); pc = lambda x: 100 * float(np.mean(x)); z = lambda s=1., *m: s * R.standard_normal((N, *m))
RS, RC = T["reserve_screw"] >= 1.5, T["reserve_scoop"] >= 1.5; RIGHT = [~RS & ~RC, RS, RC]           # none / screw / scoop: 1.5 times the need, the pass mark of our own rules
def machine(cart=None, screw=None, scoop=None):
    """(changes, right today, right after) of 100. Rule of WHAT_WOULD_CHANGE_THE_ANSWER.md: today none. One good number is enough to change that, a bad cart ends it; the screw goes before the scoop"""
    act = np.zeros(N, int); yes = lambda x: np.zeros(N, bool) if x is None else x == J.YES
    act = np.where(yes(cart) | yes(scoop), 2, act); act = np.where(yes(screw), 1, act)
    if scoop is not None: act = np.where((act == 2) & ~yes(scoop), 0, act)
    if cart is not None: act = np.where(~yes(cart), 0, act)
    return pc(act != 0), pc(RIGHT[0]), pc(np.choose(act, RIGHT))
bins = lambda x, *b: np.digitize(x, b)
CART = O["turned"]; SCREW = O["hour+ten"]; SCOOP = np.where(O["scoop kg"] >= 4.4, J.YES, J.NO)
TABLE = np.where(T["free"] * np.exp(z(.35)) * np.exp(z(.3 / 8 ** .5)) < .5, J.YES, J.NO)                       # small cart in salt: freely rolling wheels, small for big 35 %
# --- the drill, first visit line by line (as in january.py) and the second visit of page 6
into = lambda push, need, k: push * np.exp(z(.25, k)) >= need[:, None]
need = T["need"]; flat = need * 1.2; lean = into(150, need, 3).sum(1); fl = into(150, flat, 3).sum(1); kilo = into(1000, need * .55, 3).any(1); bed = into(1000, need * .55 * T["bed"], 3).any(1); one = into(150, need * .55, 3).any(1)
YES = (lean >= 2) & (fl >= 2) & ~T["byhand"]; NO = ~kilo & ~bed & ~YES; HALF = ~YES & ~NO
again = np.where(YES, into(50, flat, 10).sum(1) < 5, np.where(NO, into(1000, need * .55, 5).any(1) | into(1000, need * .55 * T["bed"], 5).any(1), False))
tries = 6 + 3 * (lean >= 2) + 3 * ~one; bed_needed = ~kilo & ~YES
# --- scoop in salt. How often it bites, of 10. A dropped: half our judgement (6, 2 to 9), half the sum in 3D (1, 0 to 6). B laid down: 9 (6 to 10). C with coins: 10 (8 to 10)
s = lambda m, sd: 1 / (1 + np.exp(-(math.log(m / (1 - m)) + z(sd)))); pB = s(.88, 1.3); pA = np.minimum(np.where(R.random(N) < .5, s(.6, 1.2), s(.12, 1.5)), pB); pC = np.maximum(s(.94, 1.), pB)
a8, b8, c8 = (R.binomial(10, p) >= 8 for p in (pA, pB, pC))
# --- ribs: smooth 2 cm (0 to 4, half sure), ribs 8 (6 to 10, 45 % sure), five pairs, one run 2 cm off
d = (8 + z(3.35)) - (2 + z(2.97)); ribs = ((d[:, None] + z(2.8, 5)) > 0).sum(1)
# --- a plain stick, 2 cm thick, 20 cm deep, on the cart morning: enough for this cart? 2.4 kg (1.1 to 6.6, STAKE.md), against what the turned wheels need on the same morning
stick = 2.4 * np.exp(np.where(R.random(N) < .5, -abs(z(.61)), abs(z(.79)))); pull = 5 * T["Ds"]; seen = np.median(pull[:, None] * np.exp(z(.3, 4)), 1) + 5 * z(.05)
def plain(k, more=1.): stick_ = stick * more; x = np.median(stick_[:, None] * np.exp(z(.3, k)), 1); act = x > seen; true = stick_ > pull; return pc(~act), pc(true), pc(act == true)
def plain_blind(): act = 2.4 > seen; return pc(act == (stick > pull))
# --- helper's push: dry run against writing 0.7 for everybody (turned_decides.py: sticks 28 cm)
def dry_run(n=100000):
    p = np.maximum(0, .7 + z(.31)); f = np.clip(3.5 + z(1.4), 1.5, 5.5); D = 1.5 * np.exp(z(.2)); r = lambda x: np.round(x, 1); med = lambda x: np.median(r(x[:, None] * (1 + z(.05, 3))), 1); dd, ss = med(D), med(D * (1 + p / f)); t = 1.7 * np.exp(z(.7))
    m = np.median(r(np.maximum(0, t - p)[:, None] * np.exp(z(.235, 4))), 1); v = lambda x: bins(x, 2.1, 2.9); return pc(v(m + (np.maximum(0, 4 * (ss - dd) / dd) + .7) / 2) != v(m + .7))
THREAD = O["garden", 12] == J.YES
def rows():
    """name, page, minutes, decision, what we do today, changes of 100, kind, before 15 January?"""
    r = []; add = lambda *x: r.append(x); M = lambda **o: machine(**o)[0]
    k = 1 + O["needs ten"].mean(); add("Small red screw, first hour and ten more", "sheet Small_screw", 60 * k, "a machine, or none", "none", M(screw=SCREW), "C")
    add("Sand morning 1: six TURNED, two LOCKED", "11, 12", 315, "a machine, or none", "none", M(cart=CART), "C")
    add("Sand morning 2: big scoop", "sand sheet", 240, "a machine, or none", "none", M(scoop=SCOOP), "C")
    add("Drill, page 4, first visit", "4, 5", 90, "door YES, HALF or NO", "HALF", pc(~HALF), "C")
    add("Drill, page 6, door YES or NO", "6", 60, "stay at the door, or go to HALF", "stay", pc(again[~HALF]), "C")
    add("Drill, page 6, door HALF", "6", 40, "none: it stays HALF whatever comes", "HALF", 0, "rule")
    add("Nail or rod", "6", 45, "none: 'the drill decides, the rod says why'", "", 0, "rule")
    add("Garden, two mornings", "7, 8", 540, "next anchor: thread or plain stick", "plain stick", pc(THREAD), "C")
    add("Scoop in salt, line A", "9", 45, "print the big scoop, 4.4 h?", "print", pc(a8 & ~b8), "C, G")
    add("Scoop in salt, line B", "9", 50, "print the big scoop, 4.4 h?", "print", pc(~b8), "C, G")
    add("Scoop in salt, line C (only after a no in B)", "9", 35, "none: a weak yes prints only if the printer is idle", "", 0, "rule")
    add("Ribs on the cart, five pairs", "sand sheet", 60, "ribs on the real wheels?", "yes", pc(ribs <= 2), "C, G")
    add("Small cart in salt (wheel test)", "Wheel test 1", 80, "a machine, or none", "none", M(cart=TABLE), "C")
    add("Webcam ruler, rounds 1 and 5", "EYE_TEST", 40, "use the webcam for slip?", "yes", 35, "G")
    add("Broomstick evening", "SLIP_EVENING", 120, "show it in a film?", "yes", 20, "G")
    add("Motor of the leg, step 0", "ONE_MOTOR", 15, "cut and solder it, 3 to 4 h?", "yes", 35, "G")
    add("Wiper motor on the scale", "motor side, stage 2", 30, "three springs, or two", "three", 100 * .5 * math.erfc(math.log(4 / 2.2) / .5 / 2 ** .5), "G")
    add("Springs with water bottles", "T8", 75, "throw one spring away?", "no", 5, "G")
    add("First drops of the black dart", "FIRST_DROPS", 45, "go on to shots, or print again", "go on", 15, "G")
    add("Dry run with the sticks, D and S", "11", 45, "the word on page 12, against writing 0.7", "0.7", dry_run(), "C")
    add("NEW: plain stick beside the cart, one pull", "12, new", 10, "stick is enough for this cart?", "yes", plain(1)[0], "C, G")
    return sorted(r, key=lambda x: -x[5] / x[2])
if __name__ == "__main__":
    print(f"{'test':50s}{'minutes':>8s}{'changes of 100':>16s}{'changes an hour':>17s}   decision  [without the test]")
    for n, pg, m, dec, no, c, kind in rows(): print(f"{n:50s}{m:8.0f}{c:14.0f}  {60*c/100/m:15.2f}    {dec} [{no}] {kind}")
    print(f"\nMACHINE QUESTION, of 100. 1.5 times enough: screw {pc(RS):.0f}, scoop {pc(RC):.0f}, neither {pc(RIGHT[0]):.0f}. Right answers today (none) / after")
    for n, o in (("sand morning 1", dict(cart=CART)), ("small screw", dict(screw=SCREW)), ("big scoop", dict(scoop=SCOOP)), ("table cart in salt", dict(cart=TABLE)), ("cart and screw", dict(cart=CART, screw=SCREW)), ("cart and scoop", dict(cart=CART, scoop=SCOOP)), ("all three", dict(cart=CART, screw=SCREW, scoop=SCOOP))): c, a, b = machine(**o); print(f"   {n:28s} {a:3.0f} / {b:3.0f}   changes {c:3.0f}")
    print(f"\nDRILL. Doors of 100: YES {pc(YES):.0f}, HALF {pc(HALF):.0f}, NO {pc(NO):.0f}. Page 6 moves the door: YES to HALF {pc(again[YES]):.0f} of 100, NO to HALF {pc(again[NO]):.0f}. Over all doors {pc(again):.0f}")
    print(f"   leaning and WRONG way first (6 tries), flat only if 2 of 3 leaning went in, 1 kg only if no try with 150 g got to 1 cm: {tries.mean():.1f} tries and not 12. A try with 150 g got to 1 cm, but none of three with 1 kg: {pc(one & ~kilo):.1f} of 100. Dug bed needed in {pc(bed_needed):.0f}")
    print(f"SALT. 8 or more in A {pc(a8):.0f}, in B {pc(b8):.0f}, in C {pc(c8):.0f}. A yes and B no: {pc(a8 & ~b8):.0f}")
    print(f"RIBS farther in 5 of 5: {pc(ribs == 5):.0f}, in 2 or fewer: {pc(ribs <= 2):.0f}")
    for k in (1, 3): c, t, r = plain(k); print(f"PLAIN STICK, {k} pull{'s' if k > 1 else ''}: enough in {t:.0f} of 100, we say no in {c:.0f}, right in {r:.0f}. With the cart alone and our guess of 2.4 kg: {plain_blind():.0f}. Turned wheels need, middle: {np.median(pull):.1f} kg")
    print("   if the stick really holds 0.7 / 1.4 times our guess, one pull: we say no in " + " / ".join(f"{plain(1, m)[0]:.0f}" for m in (.7, 1.4)) + " of 100")
