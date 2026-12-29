"""The 45-minute lesson played through on paper: what will the cups read, also when a group is sloppy?   python lesson_check.py -> lesson_check.txt
Only sums. The rover's weight and its middle of weight come from check.json (weight 65 g by the slicer). mm and grams."""
import os, json, math, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, "check.json")))
W = float(round(json.load(open(os.path.join(HERE, "slices.json")))["school_rover"]["grams"], -1))   # rover g, about: it changes with the printer
AXLE, FRONT = 17.5, 44.0                              # axle height; front axle x
D = FRONT - C["centre_of_mass"][0]                    # the weight sits this far behind the front axle
HIGH, LOW = (52.0, 97.0), (57.0, 27.0)                # where the thread leaves (x, height)
COIN, CUP = 5.0, 6.0

def tip(start, edge_ahead, end_h, pivot_h=AXLE, w=W, d=D):
    """hanging grams that lift the back wheels; the thread runs from the bar to the table edge"""
    ex, ez = 60.0 + edge_ahead, end_h
    ux, uz = ex - start[0], ez - start[1]; n = math.hypot(ux, uz); ux, uz = ux / n, uz / n
    arm = -((start[0] - FRONT) * uz - (start[1] - pivot_h) * ux)
    return w * d / arm if arm > 0 else math.inf

out = []
def say(t): out.append(t); print(t)
say(f"weight {W:.0f} g, {D:.0f} mm behind the front axle")
for w in (55, 65, 70, 75, 85):
    h, l = tip(HIGH, 150, 0, w=w), tip(LOW, 150, 0, w=w)
    say(f"rover {w} g: high {h:.0f} g = {math.ceil((h - CUP) / COIN)} coins, low {l:.0f} g = {math.ceil((l - CUP) / COIN)} coins")
say(f"set up as written (edge 15 cm ahead of the nose): high {tip(HIGH, 150, 0):.0f} g, low {tip(LOW, 150, 0):.0f} g")
for name, start in (("high", HIGH), ("low", LOW)):
    v = [tip(start, e, h, w=W * m, d=D + dd) for e, h, m, dd in itertools.product((80, 150, 300), (-20, 0, 15), (0.9, 1.1), (-5, 5))]
    say(f"sloppy (edge 8 to 30 cm, pencil or lower edge, weight +-10 %, its place +-5 mm): {name} {min(v):.0f} to {max(v):.0f} g")
say(f"if the axles do not turn in their slots (the rover tips about where the wheel touches): high {tip(HIGH, 150, 0, 0):.0f} g, low {tip(LOW, 150, 0, 0):.0f} g")
hi, lo = tip(HIGH, 150, 0), tip(LOW, 150, 0)
say(f"in {COIN:.0f} g coins with a {CUP:.0f} g cup: high {(hi - CUP) / COIN:.0f} coins, low {(lo - CUP) / COIN:.0f} coins (we stop at 30 coins = {30 * COIN + CUP:.0f} g)")
worst_high = tip(HIGH, 300, -20, w=W * 1.1, d=D + 5); worst_high = max(tip(HIGH, e, h, w=W * 1.1, d=D + 5) for e in (80, 150, 300) for h in (-20, 0, 15))
worst_low = min(tip(LOW, e, h, w=W * 0.9, d=D - 5) for e in (80, 150, 300) for h in (-20, 0, 15))
say(f"the worst sloppy pair: high {worst_high:.0f} g against low {worst_low:.0f} g, still {worst_low / worst_high:.1f} times; {(worst_low - worst_high) / COIN:.0f} coins apart")
for a in (40, 85, 170):
    say(f"anchor holds {a} g: turning point for a level thread = {(AXLE + W * D / a) / 10:.1f} cm over the table")
open(os.path.join(HERE, "lesson_check.txt"), "w").write("\n".join(out) + "\n")
