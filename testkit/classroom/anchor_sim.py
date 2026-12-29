"""Will a class see which anchor holds most? Simulated classes with unsteady hands, before and after three tricks.
    python anchor_sim.py     -> anchor_sim.txt, pictures/spread.webp        (needs numpy, pillow)
Every spread below is OUR ASSUMPTION about 12 to 16 year olds, not a measurement. The force is Broms' sum for a short pile,
H = 0.5 g B L^3 Kp / (e + L), in table salt or rice. Forces in grams."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))

MEDIA = dict(salt=(12.5, 33.0), rice=(8.5, 32.0))                       # kN/m3, friction angle
ANCHORS = dict(plate=34.0, screw=16.0, peg=10.0)                        # width that faces the pull, mm
DEEP, TOTAL = 45.0, 79.0                                                # planned depth in the box; hole height + depth (stays the same)
CUP, COIN = 6.0, 5.0

# the spread of one try, and the same with the trick
HANDS = dict(depth=5.0,        # mm, standard deviation of how deep it is pushed ("about the third ring")
             fill=0.25,        # how the salt lies: poured, stirred, pressed (log spread of the force)
             stop=0.20,        # when a group says "now it has given way"
             speed=0.10,       # coins dropped in hard or laid in gently (they read low by the jolt)
             direction=10.0,   # degrees: thread not level, plate not square to it
             count=0.5)        # coins miscounted (standard deviation, in coins)
TRICK = dict(depth=2.0, fill=0.12, stop=0.09, speed=0.03, direction=4.0, count=0.0)

def true_force(name, medium, L=DEEP):
    g, phi = MEDIA[medium]; kp = (1 + math.sin(math.radians(phi))) / (1 - math.sin(math.radians(phi)))
    return 0.5 * g * 1000 * (ANCHORS[name] / 1000) * (L / 1000) ** 3 * kp / (TOTAL / 1000) / 9.81 * 1000

def tries(name, medium, s, shape, rng, water=False, widths=None):
    L = np.clip(DEEP + rng.normal(0, s["depth"], shape), 25, 58)
    F = true_force(name, medium) * (L / DEEP) ** 3 * (widths or {}).get(name, 1.0)
    F = F * np.exp(rng.normal(0, s["fill"], shape) + rng.normal(0, s["stop"], shape))
    F = F * (1 - np.abs(rng.normal(0, s["speed"], shape)))                       # a jolt makes it give way early
    up = np.radians(rng.normal(0, s["direction"], shape)); F = F * np.clip(1 - 0.8 * np.tan(up), 0.5, 1.5)
    if name == "plate":                                                          # turned: less wide face, a little edge
        t = np.radians(rng.normal(0, s["direction"], shape)); F = F * (np.abs(np.cos(t)) + 5.0 / 34.0 * np.abs(np.sin(t)))
    if water: return np.maximum(F + rng.normal(0, 1.0, shape), 0)                # weighed on the kitchen scale afterwards
    coins = np.maximum(np.ceil((F - CUP) / COIN) + np.round(rng.normal(0, s["count"], shape)), 0)
    return CUP + COIN * coins

def classes(medium, s, rng, n=20000, groups=6, k=3, water=False, widths=None):
    """share of classes: the plate has the highest middle value in at least 5 of 6 groups; in all 6; and the class's middle value of each"""
    mid = {}
    bias = {key: rng.normal(0, v, (n, groups, 1)) for key, v in dict(depth=2.0, common=0.20).items()}   # one group's habits and its box, the same for its three anchors
    for name in ANCHORS:
        x = tries(name, medium, s, (n, groups, k), rng, water, widths) * np.exp(bias["common"]) * (1 + 3 * bias["depth"] / DEEP * (s["depth"] / HANDS["depth"]))
        mid[name] = np.median(x, axis=2)
    wins = ((mid["plate"] > mid["screw"]) & (mid["plate"] > mid["peg"])).sum(axis=1)
    return float((wins >= 5).mean()), float((wins == 6).mean())

def one_source(key, medium, rng):
    """how much one group's single try jumps when only this is unsteady (standard deviation / mean, the plate)"""
    s = {k: (v if k == key else 0.0) for k, v in HANDS.items()}
    x = tries("plate", medium, s, 200000, rng, water=(key != "count")); return float(x.std() / x.mean())

def main():
    rng = np.random.default_rng(1); out = []
    def say(t): out.append(t); print(t)
    say("true force by the sum, g: " + ";  ".join(f"{m}: " + ", ".join(f"{a} {true_force(a, m):.0f}" for a in ANCHORS) for m in MEDIA))
    say("\nhow much a single try of the plate jumps, one source at a time (spread / middle), in salt:")
    jump = sorted(((one_source(k, "salt", rng), k) for k in HANDS), reverse=True)
    for v, k in jump: say(f"  {k:10s} {100 * v:5.1f} %")
    top = [k for _, k in jump[:3]]
    say("the three biggest: " + ", ".join(top))
    for k in top:
        HANDS_after = one_source_value(k, TRICK[k], "salt", rng)
        say(f"  trick for {k}: {100 * dict((b, a) for a, b in jump)[k]:.1f} % -> {100 * HANDS_after:.1f} %")
    after = {k: (TRICK[k] if k in top else v) for k, v in HANDS.items()}
    say("\nshare of simulated classes (6 groups, 3 tries) where the plate is top in at least 5 of 6 groups (in brackets: in all 6)")
    res = {}
    for m in MEDIA:
        for label, s, w in (("as before", HANDS, False), ("three tricks", after, False), ("three tricks and water", dict(after, speed=TRICK["speed"], count=0.0), True)):
            a, b = classes(m, s, rng, water=w); res[(m, label)] = a; say(f"  {m:5s} {label:24s} {100 * a:5.1f} %  ({100 * b:4.1f} %)")
    say("\nif the real anchors differ less than our sum says (salt, three tricks and water):")
    final = dict(after, speed=TRICK["speed"], count=0.0)
    for ratio in (1.8, 1.5, 1.3):
        widths = dict(screw=true_force("plate", "salt") / true_force("screw", "salt") / ratio)
        widths["peg"] = min(widths["screw"], 1.0)
        a, b = classes("salt", final, rng, water=True, widths=widths); say(f"  plate only {ratio} x the screw: {100 * a:5.1f} %  ({100 * b:4.1f} %)")
    say("\nif hands are half as unsteady again (every spread x 1.5, after the tricks too):")
    for label, s, w in (("as before", HANDS, False), ("three tricks and water", final, True)):
        a, b = classes("salt", {k: 1.5 * v for k, v in s.items()}, rng, water=w); say(f"  {label:24s} {100 * a:5.1f} %  ({100 * b:4.1f} %)")
    assert res[("salt", "three tricks and water")] >= 0.9 and res[("rice", "three tricks and water")] >= 0.9, res
    open(os.path.join(HERE, "anchor_sim.txt"), "w").write("\n".join(out) + "\n")
    figure(HANDS, final, res, np.random.default_rng(3))

def one_source_value(key, value, medium, rng):
    s = {k: (value if k == key else 0.0) for k in HANDS}
    x = tries("plate", medium, s, 200000, rng, water=(key != "count")); return float(x.std() / x.mean())

def figure(before, after, res, rng):
    """every dot is one try, salt: 300 of them per anchor"""
    W, H = 1600, 900; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    F = "/usr/share/fonts/truetype/liberation/LiberationSans"
    f = lambda n, b=False: ImageFont.truetype(F + ("-Bold.ttf" if b else "-Regular.ttf"), n)
    top = 250.0; y0, y1 = 790, 170
    Y = lambda g: y0 - (y0 - y1) * min(g, top) / top
    d.text((40, 24), "One try each, in salt: what 300 unsteady hands would read (simulated)", font=f(40, True), fill="#111111")
    colour = dict(plate="#2353c4", screw="#E8622C", peg="#77797f")
    for panel, (title, s, water, key) in enumerate((("Before: coins by hand, “about the third ring”", before, False, "as before"), ("After: three tricks, water poured slowly", after, True, "three tricks and water"))):
        x0 = 130 + panel * 760
        d.text((x0, 92), title, font=f(30, True), fill="#111111")
        d.text((x0, 130), f"plate top in 5 of 6 groups: {100 * res[('salt', key)]:.0f} of 100 classes", font=f(27), fill="#111111")
        for g in range(0, 251, 50):
            d.line((x0, Y(g), x0 + 640, Y(g)), fill="#dddddd", width=2)
            if panel == 0: d.text((112, Y(g)), f"{g} g", font=f(24), fill="#444444", anchor="rm")
        for i, name in enumerate(ANCHORS):
            cx = x0 + 110 + i * 210; x = tries(name, "salt", s, 300, rng, water)
            for v in x:
                px = cx + rng.uniform(-55, 55); d.ellipse((px - 3.5, Y(v) - 3.5, px + 3.5, Y(v) + 3.5), fill=colour[name])
            lo, mid, hi = np.percentile(x, (10, 50, 90))
            d.line((cx - 75, Y(mid), cx + 75, Y(mid)), fill="black", width=6)
            for q in (lo, hi): d.line((cx - 45, Y(q), cx + 45, Y(q)), fill="black", width=2)
            d.line((cx, Y(lo), cx, Y(hi)), fill="black", width=2)
            d.text((cx, 815), {"plate": "flat plate", "screw": "screw", "peg": "round peg"}[name], font=f(28, True), fill=colour[name], anchor="ma")
    d.text((40, 866), "Thick line: the middle. Thin lines: 8 of 10 tries lie between them. The spreads of the hands are assumed, not measured.", font=f(22), fill="#444444")
    path = os.path.join(HERE, "pictures", "spread.webp"); im.save(path, "WEBP", quality=88); assert os.path.getsize(path) < 200_000

if __name__ == "__main__": main()
