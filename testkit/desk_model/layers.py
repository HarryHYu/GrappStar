"""What is really printed: slices single parts with PrusaSlicer and compares every layer's paths with the part's true outline.
    python layers.py            -> layers.json and pictures/layers.png     (needs prusa-slicer, numpy, pillow, manifold3d, trimesh)
For each part: the narrowest line the slicer laid, and the share of the outline that got no plastic within 0.3 mm (a lost wall would show here)."""
import os, re, json, math, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw
import make, slice as sl

HERE = os.path.dirname(os.path.abspath(__file__)); PX = 16
PARTS = ["drill_left", "drill_right", "leg", "gears", "pivot_pin", "axle"]

def paths(name, d):
    stl = os.path.join(d, name + ".stl"); make.tm(make.printing(name)).export(stl)
    ini = os.path.join(d, "c.ini"); open(ini, "w").write("\n".join(f"{k} = {v}" for k, v in dict(sl.CFG, brim_width=0).items()) + "\n")
    out = os.path.join(d, name + ".gcode")
    subprocess.run(["prusa-slicer", "-g", "--load", ini, "--center", "128,128", "--output", out, stl], check=True, capture_output=True)
    layers, x, y, w, z = {}, 0.0, 0.0, 0.45, 0.0
    for line in open(out):
        if line.startswith(";WIDTH:"): w = float(line[7:])
        elif line.startswith(";Z:"): z = float(line[3:])
        elif line.startswith(("G1 ", "G0 ")):
            v = dict((p[0], float(p[1:])) for p in line.split(";")[0].split()[1:] if p[0] in "XYE")
            nx, ny = v.get("X", x), v.get("Y", y)
            if v.get("E", 0) > 0 and ("X" in v or "Y" in v) and z > 0: layers.setdefault(round(z, 2), []).append((x - 128, y - 128, nx - 128, ny - 128, w))
            x, y = nx, ny
    return layers

def main():
    res, tiles = {}, []
    with tempfile.TemporaryDirectory() as d:
        for name in PARTS:
            L = paths(name, d); m = make.printing(name); b = m.bounding_box()
            W, H = int((b[3] - b[0] + 4) * PX), int((b[4] - b[1] + 4) * PX)
            to = lambda x, y: ((x - b[0] + 2) * PX, H - (y - b[1] + 2) * PX)
            worst, miss, total, widths, shown = 0.0, 0, 0, [], None
            for z, segs in sorted(L.items()):
                polys = m.slice(z - 0.1).to_polygons()
                im = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(im)
                for x0, y0, x1, y1, w in segs:
                    r = (w / 2 + 0.3) * PX; p, q = to(x0, y0), to(x1, y1); dr.line([p, q], fill=1, width=int(2 * r))
                    for c in (p, q): dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=1)
                    widths.append(w)
                got = np.asarray(im); n = m_ = 0
                for poly in polys:
                    for a, c in zip(poly, np.roll(poly, -1, axis=0)):
                        k = max(1, int(np.linalg.norm(c - a) * 8))
                        for t in np.arange(k) / k:
                            px, py = to(*(a + (c - a) * t)); n += 1; m_ += not got[min(H - 1, max(0, int(py))), min(W - 1, max(0, int(px)))]
                miss += m_; total += n; worst = max(worst, m_ / max(1, n))
                if shown is None and z >= (b[5] - b[2]) * 0.5: shown = (z, segs, polys)
            z, segs, polys = shown
            pic = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(pic)
            for x0, y0, x1, y1, w in segs: dr.line([to(x0, y0), to(x1, y1)], fill=(232, 98, 44), width=max(1, int(w * PX) - 1))
            for poly in polys: dr.line([to(*p) for p in poly] + [to(*poly[0])], fill=(0, 0, 0), width=1)
            dr.text((4, 2), f"{name}, layer at {z:.1f} mm", fill="black"); tiles.append(pic)
            res[name] = dict(layers=len(L), narrowest_line_mm=round(float(np.percentile(widths, 0.5)), 2), outline_without_plastic_percent=round(100 * miss / max(1, total), 2), worst_layer_percent=round(100 * worst, 1))
            print(name, res[name], flush=True)
    W = max(t.width for t in tiles); sheet = Image.new("RGB", (W * 2, sum(max(tiles[i].height, tiles[i + 1].height) + 8 for i in range(0, len(tiles), 2))), "white"); y = 0
    for i in range(0, len(tiles), 2):
        sheet.paste(tiles[i], (0, y)); sheet.paste(tiles[i + 1], (W, y)); y += max(tiles[i].height, tiles[i + 1].height) + 8
    sheet.save(os.path.join(HERE, "pictures", "layers.png")); json.dump(res, open(os.path.join(HERE, "layers.json"), "w"), indent=1)

if __name__ == "__main__": main()
