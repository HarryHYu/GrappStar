"""Print check of the five pins: slices them with the project's own settings, looks at every layer, does the strength sum by hand a second way.
Needs prusa-slicer, numpy, trimesh, manifold3d. The sums take seconds, the slicer some minutes. Writes check_print.json. Nothing here was printed."""
import json, math, os, re, subprocess, sys, tempfile
import numpy as np, manifold3d as m3
from design import *
from pins import pin
from predict import section
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, *[".."] * 4); LAYER = .2
def cfg():
    """the project's slicer settings, read as text from base/tools/stage_kit.py, so that its other needs are not loaded"""
    t = open(os.path.join(ROOT, "base", "tools", "stage_kit.py")).read(); c = eval(re.search(r"^SLICE_CFG = (dict\(.*?\))\n", t, re.S | re.M).group(1)); m = eval("{" + re.search(r'"PLA": dict\(.*?\)', t, re.S).group(0) + "}")
    return dict(c, **m["PLA"], perimeters=6, fill_density="100%", brim_width=4, brim_type="outer_only", support_material=1, support_material_auto=1, support_material_buildplate_only=1, support_material_threshold=35, support_material_style="snug")
def slice_(files, c, extra=()):
    with tempfile.TemporaryDirectory() as d:
        open(d + "/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in c.items()) + "\n"); r = subprocess.run(["prusa-slicer", "-g", "--load", d + "/c.ini", *extra, "--output", d + "/o.gcode", *files], capture_output=True, text=True, timeout=1500); assert os.path.exists(d + "/o.gcode"), r.stdout + r.stderr
        G = open(d + "/o.gcode").read(); t = re.search(r"estimated printing time \(normal mode\) = (.*)", G).group(1); h = sum(float(a) * {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u] for a, u in re.findall(r"(\d+)([dhms])", t))
        z = sorted({float(q) for b in re.split(r"(?=;TYPE:)", G) if b.startswith(";TYPE:Support") for q in re.findall(r"Z([\d.]+)", b)})
        return dict(hours=round(h, 2), grams=round(max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", G)), 1), supports=";TYPE:Support" in G, words=[x.strip() for x in (r.stdout + r.stderr).splitlines() if re.search("stability|adhesion|overhang|floating|bridg", x, re.I)])
def layers(m, L, tip):
    """steepest places: for every layer the plastic that hangs more than 0.28 mm (flatter than 35 degrees) over the layer below, thick part and point apart"""
    prev, o = None, dict(point=0., thick=0.); z1 = m.bounding_box()[5]
    for k in range(int(z1 / LAYER)):
        c = m.slice((k + .5) * LAYER).simplify(.01)
        if prev is not None:
            for d in (c - prev.offset(LAYER * 1.4, m3.JoinType.Round, 2, 16)).decompose():
                b = d.bounds(); per = sum(np.linalg.norm(p - np.roll(p, 1, 0), axis=1).sum() for p in d.to_polygons())
                if d.area() > .2 and 2 * d.area() / per > .03: w = "point" if (b[0] + b[2]) / 2 < tip else "thick"; o[w] = max(o[w], d.area())
        prev = c
    return {k: round(v, 1) for k, v in o.items()}
def hand(shape, w, kg, L=DEPTH / 1e3, e=CORD / 1e3):
    """bending by hand, no soil values. The soil can push evenly (stiff loam) or grow with depth (sand). Balance about the cord gives the turning point."""
    P = kg * G; out = {}
    for n, k in (("even", 0), ("grows with depth", 1)):
        f = lambda a: 2 * (a ** (k + 2) / (k + 2) + e * a ** (k + 1) / (k + 1)) - (L ** (k + 2) / (k + 2) + e * L ** (k + 1) / (k + 1)); lo, hi = 0, L
        for _ in range(60): a = (lo + hi) / 2; lo, hi = (a, hi) if f(a) < 0 else (lo, a)
        q = P * (k + 1) / (2 * a ** (k + 1) - L ** (k + 1)); x = (P * (k + 1) / q) ** (1 / (k + 1)); out[n] = P * (e + x) - q * x ** (k + 2) * (1 / (k + 1) - 1 / (k + 2))
    M = max(out.values()); s = M * 1e3 / section(thick(shape, w), FLAT[w]); return dict(kg=kg, moment_Nm={k: round(v, 2) for k, v in out.items()}, MPa=round(s, 1), breaks_at_kg=round(kg * 40 / s, 1))
if __name__ == "__main__":
    R = dict(pins={f"{a}_{w}x{L}": layers(pin(a, w, L), L, .9 * w) for a, w in PINS for L in (DEPTH,)}, strength={f"{a}_{w}": hand(a, w, LIMIT_KG[a, w]) for a, w in PINS})
    R["hex"] = dict(hole=HEX + .6, across_the_sides=HEX, room_each_side=.3, height_of_the_end={w: round(HEX / 2 + min(FLAT[w], HEX / 2), 2) for w in PEGS}); print(json.dumps(R, indent=1), flush=True)
    R["plate"] = slice_([os.path.join(HERE, "pins", "ALL_FIVE_PINS_plate_PLA.3mf")], cfg(), ["--dont-arrange"]); print(R["plate"]); json.dump(R, open(os.path.join(HERE, "check_print.json"), "w"), indent=1)
