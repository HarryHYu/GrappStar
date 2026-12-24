"""Shared helpers of the test stages (base/stages/*): plates as 3MF, print checks, real slices, pictures, build sheets.

plates    Plate(name, material, items) -> <name>.3mf, every part flat on the bed, 256 x 256 bed with a margin
checks    per part, layer by layer in its print pose: floating islands (a patch that starts in the air), steep
          overhangs, sealed voids (a hollow no slicer support could be taken out of), one body, watertight
slices    PrusaSlicer on every 3MF: time, grams, and whether it wants supports
pictures  shots(meshes, views): three.js in headless Chromium with an exact camera
sheets    sheet(fn, title, blocks): plain black Liberation Sans PDF in short plain words
"""
from __future__ import annotations

import base64
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                       # noqa: E402

BED = 256.0
MARGIN = 6.0
GAP = 6.0
LAYER = 0.2
STAGES = os.path.join(BASE, "stages")


# ------------------------------------------------------------------------------------------------ plates
@dataclass
class Item:
    name: str
    solid: object
    print_tf: np.ndarray
    qty: int = 1
    note: str = ""
    support: bool = False            # the part is meant to be printed with supports
    brim: bool = False
    model: tuple = ()                # the parts of the assembly these copies are (empty: the part of the same name, if any)


@dataclass
class Plate:
    name: str
    material: str
    items: list
    note: str = ""
    infill: str = "100 %"
    layer: str = "0.2 mm"
    placed: list = field(default_factory=list)
    nest: bool = False               # pack by the parts' real outlines (small parts into the corners of a diagonal one)


def posed(it):
    """The part in its print pose, lowest point at z 0, corner of its box at x 0, y 0."""
    s = prim.place(it.solid, it.print_tf)
    lo, _ = prim.bbox(s)
    return s.translate((-lo[0], -lo[1], -lo[2]))


def nest(plate, bed=BED, margin=MARGIN, gap=GAP):
    """Pack by outlines on a 1 mm grid: biggest box first, each one turned by 0, 90, 180 or 270 deg, at the free place
    nearest to the front left corner. Raises when they do not fit."""
    from PIL import Image, ImageDraw
    from scipy.signal import fftconvolve
    from scipy.ndimage import binary_dilation
    n = int(bed - 2 * margin)
    yy, xx = np.mgrid[-gap:gap + 1, -gap:gap + 1]
    disk = xx ** 2 + yy ** 2 <= gap ** 2 + 0.1

    def mask(s):
        lo, hi = prim.bbox(s)
        w, h = int(math.ceil(hi[0])) + 1, int(math.ceil(hi[1])) + 1
        k = 4
        im = Image.new("L", (w * k, h * k), 0)
        d = ImageDraw.Draw(im)
        polys = [np.asarray(p, float) for p in s.project().to_polygons()]
        area = lambda p: 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
        for p in sorted(polys, key=lambda q: -abs(area(q))):
            d.polygon([tuple(q * k) for q in p], fill=255 if area(p) > 0 else 0)
        a = np.asarray(im).reshape(h, k, w, k).max(axis=(1, 3)) > 0
        return a
    jobs = [(it, c, posed(it)) for it in plate.items for c in range(it.qty)]
    jobs.sort(key=lambda j: -float(mask(j[2]).size))
    busy = np.zeros((n, n), bool)
    out = []
    for it, c, s in jobs:
        best = None
        for q in range(4):
            r = s.rotate((0, 0, 90.0 * q))
            lo, _ = prim.bbox(r)
            r = r.translate((-lo[0], -lo[1], 0))
            m = mask(r)
            if m.shape[0] > n or m.shape[1] > n:
                continue
            hit = fftconvolve(busy.astype(float), m[::-1, ::-1].astype(float), mode="valid") > 0.5
            free = np.argwhere(~hit)
            if len(free):
                i = int(np.argmin(np.maximum(free[:, 0] + m.shape[0], free[:, 1] + m.shape[1]) * 1000 + free.sum(axis=1)))
                y, x = free[i]
                cost = (max(y + m.shape[0], x + m.shape[1]), y + x)
                if best is None or cost < best[0]:
                    best = (cost, r, m, x, y)
        if best is None:
            raise ValueError(f"plate {plate.name}: no room for {it.name}")
        _, r, m, x, y = best
        blk = np.zeros((n, n), bool)
        blk[y:y + m.shape[0], x:x + m.shape[1]] = m
        busy |= binary_dilation(blk, structure=disk)
        out.append((it.name if it.qty == 1 else f"{it.name}_{c + 1}", it, r, float(x), float(y)))
    lo = np.array([min(x for *_, x, y in out), min(y for *_, x, y in out)])
    hi = np.array([max(x + prim.bbox(r)[1][0] for _, _, r, x, y in out), max(y + prim.bbox(r)[1][1] for _, _, r, x, y in out)])
    off = (bed - (hi - lo)) / 2 - lo
    plate.placed = sorted([(nm, it, r.translate((x + off[0], y + off[1], 0))) for nm, it, r, x, y in out], key=lambda t: t[0])
    return plate


def arrange(plate, bed=BED, margin=MARGIN, gap=GAP):
    """Pack the parts on one bed (rectangles, 90 deg turns allowed). Raises when they do not fit."""
    if plate.nest:
        return nest(plate, bed, margin, gap)
    import rectpack
    S, rects = 100.0, []
    for it in plate.items:
        s = posed(it)
        lo, hi = prim.bbox(s)
        for c in range(it.qty):
            rects.append((it, c, s, hi[0], hi[1]))
    use = bed - 2 * margin + gap
    pk = None
    for algo in (rectpack.MaxRectsBssf, rectpack.MaxRectsBaf, rectpack.GuillotineBssfSas, rectpack.SkylineBlWm):
        for sort in (rectpack.SORT_AREA, rectpack.SORT_LSIDE, rectpack.SORT_PERI):
            pk = rectpack.newPacker(rotation=True, pack_algo=algo, sort_algo=sort)
            for k, r in enumerate(rects):
                pk.add_rect(int(math.ceil((r[3] + gap) * S)), int(math.ceil((r[4] + gap) * S)), rid=k)
            pk.add_bin(int(use * S), int(use * S))
            pk.pack()
            if len(pk) and len(pk[0]) == len(rects):
                break
        else:
            continue
        break
    if not len(pk) or len(pk[0]) != len(rects):
        raise ValueError(f"plate {plate.name}: {len(rects)} parts do not fit one {bed:g} mm bed")
    ux = max(r.x + r.width for r in pk[0]) / S - gap
    uy = max(r.y + r.height for r in pk[0]) / S - gap
    plate.placed = []
    for r in pk[0]:
        it, c, s, w, h = rects[r.rid]
        if r.width != int(math.ceil((w + gap) * S)):
            s = s.rotate((0, 0, 90)).translate((h, 0, 0))
        s = s.translate(((bed - ux) / 2 + r.x / S, (bed - uy) / 2 + r.y / S, 0))
        nm = it.name if it.qty == 1 else f"{it.name}_{c + 1}"
        plate.placed.append((nm, it, s))
    plate.placed.sort(key=lambda t: t[0])
    return plate


def write_plate(plate, out):
    from tools.pack import write_3mf
    if not plate.placed:
        arrange(plate)
    fn = os.path.join(out, plate.name + ".3mf")
    ms = []
    for nm, it, s in plate.placed:
        m = prim.to_trimesh(s)
        m.merge_vertices()
        ms.append((nm, m))
    write_3mf(fn, ms)
    return fn


# ------------------------------------------------------------------------------------------------ checks
def _stays(s, c, z, layer):
    """A patch that starts in the air is real if the shape goes on above it. Wedges start with an edge as thin as a hair: the size of the first patch says
    nothing (D67: two of them slipped under a limit of 0.15 mm2). Alone and gone after three layers: a crumb, no line of the nozzle is that small."""
    if c.area() > 0.15:
        return True
    up = s.slice(z + 3 * layer)
    near = c.offset(0.5)
    return any(q.area() > 0.1 for q in up.decompose() if (q ^ near).area() > 0.01)


def print_checks(it, layer=LAYER, max_step=None):
    """Layer checks in the print pose. Returns dict(islands, overhang_mm2, voids, shells, watertight, size, grams...)."""
    from tools.audit import print_check
    s = posed(it)
    lo, hi = prim.bbox(s)
    r = dict(name=it.name, size=[round(float(h), 1) for h in hi], shells=prim.shells(s))
    tm = prim.to_trimesh(s)
    tm.merge_vertices()
    r["watertight"] = bool(tm.is_watertight)
    r["voids"] = sum(1 for c in tm.split(only_watertight=False) if c.volume < -0.5)
    pc = print_check(s, np.eye(4), (BED, BED, 256.0))
    r["bed_mm2"], r["fails"] = pc["bed_contact_mm2"], list(pc["_fails"])
    prev, isl, worst, bridge = None, [], 0.0, 0.0
    n = int(math.ceil(hi[2] / layer))
    for k in range(n):
        z = (k + 0.5) * layer
        if z >= hi[2] - 1e-6:
            break
        cs = s.slice(z)
        if prev is not None and not cs.is_empty():
            over = cs - prev.offset(layer * 1.05)               # more than 45 deg beyond the layer below
            a = over.area()
            if a > 0.002:
                worst = max(worst, a)
                for c in cs.decompose():
                    if c.area() > 0.003 and (c ^ prev).area() < 1e-3 and _stays(s, c, z, layer):
                        isl.append((round(z, 2), round(c.area(), 2)))
        prev = cs
    r["islands"] = isl
    r["overhang_layer_mm2"] = round(worst, 1)
    r["overhang_mm2"] = pc["overhang_mm2"]
    if r["shells"] != 1:
        r["fails"].append(f"{r['shells']} loose bodies")
    if not r["watertight"]:
        r["fails"].append("not watertight")
    if r["voids"]:
        r["fails"].append(f"{r['voids']} sealed hollow(s)")
    if isl and not it.support:
        r["fails"].append(f"{len(isl)} layer patch(es) start in the air, first at z {isl[0][0]}")
    return r


SLICE_CFG = dict(nozzle_diameter=0.4, filament_diameter=1.75, bed_shape="0x0,256x0,256x256,0x256", max_print_height=256,
                 layer_height=0.2, first_layer_height=0.2, perimeters=4, top_solid_layers=5, bottom_solid_layers=5,
                 fill_pattern="rectilinear", perimeter_speed=180, external_perimeter_speed=120, small_perimeter_speed=60,
                 infill_speed=200, solid_infill_speed=180, top_solid_infill_speed=120, bridge_speed=40, travel_speed=400,
                 first_layer_speed=50, skirts=0, gcode_flavor="marlin2", machine_max_acceleration_x=10000,
                 machine_max_acceleration_y=10000, machine_max_acceleration_extruding=10000,
                 machine_max_acceleration_travel=12000, machine_max_feedrate_x=500, machine_max_feedrate_y=500,
                 machine_max_jerk_x=9, machine_max_jerk_y=9, default_acceleration=6000,
                 external_perimeter_acceleration=4000, slowdown_below_layer_time=6, min_print_speed=15,
                 use_relative_e_distances=1, layer_gcode="G92 E0")
MATERIAL = {"PLA": dict(filament_density=1.24, temperature=215, first_layer_temperature=220, bed_temperature=60,
                        filament_max_volumetric_speed=16),
            "PPA-CF": dict(filament_density=1.20, temperature=290, first_layer_temperature=290, bed_temperature=100,
                           filament_max_volumetric_speed=8),
            "TPU": dict(filament_density=1.22, temperature=230, first_layer_temperature=230, bed_temperature=40,
                        filament_max_volumetric_speed=3.2)}


def _slice_key(fn, cfg):
    """What decides the answer of the slicer: the meshes in the 3MF and the settings."""
    import hashlib
    import zipfile
    h = hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode())
    with zipfile.ZipFile(fn) as z:
        for n in sorted(z.namelist()):
            if n.endswith(".model"):
                h.update(re.sub(rb"[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}|<metadata[^>]*>[^<]*</metadata>", b"", z.read(n)))
    return h.hexdigest()


def slice_3mf(fn, material="PLA", infill="100 %", supports=False, brim=False, walls=None, keep=False, pattern="gyroid"):
    """Slice for real with PrusaSlicer. Returns dict(time_h, grams, notes)."""
    cfg = dict(SLICE_CFG, **MATERIAL[material])
    if walls:
        cfg["perimeters"] = walls
    p = float(re.sub(r"[^0-9.]", "", str(infill)) or 100)
    cfg["fill_density"] = f"{p:g}%"
    if p < 100:
        cfg["fill_pattern"] = pattern
    if supports:
        cfg.update(support_material=1, support_material_auto=1, support_material_buildplate_only=0,
                   support_material_style="organic", support_material_threshold=40)
    if brim:
        cfg.update(brim_width=5 if brim is True else float(brim), brim_type="outer_only")
    key, cf = _slice_key(fn, cfg), os.path.join(tempfile.gettempdir(), "grappstar_slices.json")      # same plate, same settings: same answer
    known = json.load(open(cf)) if os.path.exists(cf) else {}
    if key in known and not keep:
        return known[key]
    with tempfile.TemporaryDirectory() as d:
        ini = os.path.join(d, "c.ini")
        with open(ini, "w") as fh:
            fh.write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n")
        g = os.path.join(d, "o.gcode") if not keep else keep
        r = subprocess.run(["prusa-slicer", "-g", "--load", ini, "--dont-arrange", "--output", g, fn], capture_output=True, text=True,
                           timeout=1500)
        log = r.stdout + r.stderr
        if not os.path.exists(g):
            return dict(ok=False, log=log[-1500:])
        t, grams, types = None, 0.0, set()
        with open(g) as fh:
            for ln in fh:
                if ln.startswith(";TYPE:"):
                    types.add(ln[6:].strip())
                elif ln.startswith("; estimated printing time (normal mode)"):
                    t = ln.split("=")[1].strip()
                elif ln.startswith("; filament used [g]") or ln.startswith("; total filament used [g]"):
                    grams = max(grams, float(ln.split("=")[1].split(",")[0]))
    h = sum(float(a) * f for a, f in ((m, {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u]) for m, u in re.findall(r"(\d+)([dhms])", t or "")))
    warn = [x.strip() for x in log.splitlines() if "=>" not in x and re.search(r"warn|floating|stability|loose|empty layer|outside|error|overhang|collaps", x, re.I)]
    # PrusaSlicer's stability remarks come as a block "part name / remark, remark": {part: [remarks]}
    remarks, m = {}, re.search(r"stability issues:\s*(.*?)\n\s*Consider", log, re.S)
    if m:
        ln = [x.strip() for x in m.group(1).splitlines() if x.strip()]
        cur = None
        for x in ln:
            if re.match(r"^(Low bed|Thin frag|Floating|Loose|Collaps|Long br)", x):
                remarks.setdefault(cur or "all", []).extend(y.strip() for y in x.split(","))
            else:
                cur = x
        warn = [w for w in warn if "stability issues" not in w and not re.match(r"^(Low bed|Thin frag|Floating|Loose|Collaps|Long br)", w)]
    known[key] = dict(ok=True, time_h=round(h, 2), grams=round(grams, 1), supports_used="Support material" in types, warnings=warn[:6], remarks=remarks)
    with open(cf, "w") as fh:
        json.dump(known, fh)
    return known[key]


# ------------------------------------------------------------------------------------------------ pictures
def _b(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def shots(meshes, views, bg="#ffffff"):
    """meshes: [(name, solid or (v, f), colour[, dict(alpha, metal, rough, edges)])]; views: dicts from view()."""
    from tools.render import WEB, _node_env
    ms = []
    for it in meshes:
        v, f = it[1] if isinstance(it[1], tuple) else prim.mesh_of(it[1])
        ms.append(dict(name=it[0], v=_b(np.asarray(v, np.float32)), f=_b(np.asarray(f, np.uint32)), color=it[2],
                       **(it[3] if len(it) > 3 else {})))
    fd, fn = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump(dict(meshes=ms, views=views, bg=bg), fh)
    try:
        r = subprocess.run(["node", os.path.join(WEB, "shot3.js"), fn], capture_output=True, text=True, env=_node_env(), timeout=900)
    finally:
        os.unlink(fn)
    if r.returncode or "ERR" in r.stdout:
        raise RuntimeError((r.stdout + r.stderr)[-2000:])


def view(out, at, dist, az, el, w=1100, h=850, fov=25, clip=None, **kw):
    """Camera at azimuth az, elevation el (deg) round the point at. clip = (nx, ny, nz, d): keeps n.x + d > 0."""
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    v = dict(w=w, h=h, fov=fov, pos=(np.array(at, float) + dist * d).tolist(), at=[float(x) for x in at], out=out,
             shadow=kw.pop("shadow", 300), **kw)
    if abs(el) > 88:
        v["up"] = [math.cos(a + math.pi), math.sin(a + math.pi), 0] if el > 0 else [math.cos(a), math.sin(a), 0]
    if clip is not None:
        v["clip"] = [float(x) for x in clip]
    return v


def project(v, pts):
    """Pixel positions of 3D points in the picture of view v (perspective, fov = vertical angle)."""
    pos, at = np.array(v["pos"], float), np.array(v["at"], float)
    f = (at - pos) / np.linalg.norm(at - pos)
    up = np.array(v.get("up", [0, 0, 1]), float)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    q = np.asarray(pts, float).reshape(-1, 3) - pos
    k = v["h"] / 2 / math.tan(math.radians(v["fov"]) / 2)
    z = q @ f
    return [(v["w"] / 2 + k * a / c, v["h"] / 2 - k * b / c) for a, b, c in zip(q @ r, q @ u, z)]


def label_view(v, marks, size=38):
    """Labels on a picture made with view v: marks = [(text, (x, y) of the text in pixels, (X, Y, Z) place in the model)]."""
    ps = project(v, [m[2] for m in marks])
    label_image(v["out"], [(m[0], m[1], p) for m, p in zip(marks, ps)], size=size)


def label_image(fn, marks, title=None, out=None, size=38):
    """Write numbers or words on a picture with a thin line to the place: marks = [(text, (x, y) text, (x, y) place)]."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(fn).convert("RGB")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", size)
    for t, (x, y), p in marks:
        b = d.textbbox((x, y), t, font=f, anchor="mm")
        dx, dy = max(0, 8 - b[0]) - max(0, b[2] + 8 - im.width), max(0, 6 - b[1]) - max(0, b[3] + 6 - im.height)      # never over the edge
        x, y = x + dx, y + dy
        b = d.textbbox((x, y), t, font=f, anchor="mm")
        if p is not None:
            d.line([(x, y), p], fill="black", width=2)
            d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill="black")
        d.rectangle([b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4], fill="white", outline="black")
        d.text((x, y), t, font=f, fill="black", anchor="mm")
    im.save(out or fn)


def plate_picture(plate, fn, w=900):
    """Top view of the plate as it sits on the bed (front of the printer at the bottom), names next to the parts."""
    cols = {"PLA": "#c9ccd1", "PPA-CF": "#5a5f66", "TPU": "#e0b040"}
    k = w / BED
    ms = [("bed", prim.box(0, BED, 0, BED, -1.2, -0.05), "#f2efe6", dict(edges=False))]
    ms += [(nm, s, cols.get(plate.material, "#bbbbbb")) for nm, _, s in plate.placed]
    v = view(fn, (BED / 2, BED / 2, 0), 900, -90, 90, w=w, h=w, shadow=200, ortho=BED, light=[-200, 0, 700])
    v["up"] = [0, 1, 0]
    shots(ms, [v])
    marks, i = [], {}
    for nm, it, s in plate.placed:
        if it.name in i:
            continue
        i[it.name] = chr(65 + len(i))                      # letters: the numbers belong to the build steps
        lo, hi = prim.bbox(s)
        c = ((lo[0] + hi[0]) / 2 * k, (BED - (lo[1] + hi[1]) / 2) * k)
        marks.append((str(i[it.name]), c, None))
    label_image(fn, marks)
    return i


# ------------------------------------------------------------------------------------------------ build sheets
def trim(fn, pad=14, thr=246):
    """Cut the empty white border off a picture (in place)."""
    from PIL import Image
    im = Image.open(fn).convert("RGB")
    a = np.asarray(im).min(axis=2) < thr
    ys, xs = np.where(a.any(axis=1))[0], np.where(a.any(axis=0))[0]
    if len(ys) == 0:
        return fn
    b = (max(0, xs[0] - pad), max(0, ys[0] - pad), min(im.width, xs[-1] + pad), min(im.height, ys[-1] + pad))
    if b != (0, 0, im.width, im.height):
        im.crop(b).save(fn, quality=88)
    return fn


def sheet_md(fn, title, blocks):
    """The same sheet as Markdown, beside its pictures (<stage>/img/<stage>.md): docs/build/make_guide.py puts these files into
    the build guide, so the guide and the printed sheets cannot say different things. A picture's title is its width on paper."""
    from tools import pack
    d = os.path.join(os.path.dirname(fn), "img")
    out = [f"# {title}"]
    pic = lambda path, w, cap: f'![{cap}]({os.path.relpath(path, d)} "{w:.0f} mm")'
    cell = lambda c: str(c).replace("|", "/").replace("\n", " ")
    row = lambda r: "| " + " | ".join(cell(c) for c in r) + " |"
    for b in blocks:
        k = b[0]
        if k == "h":
            out.append("## " + b[1])
        elif k == "p":
            out.append(b[1])
        elif k == "box":
            out.append("> " + b[1])
        elif k == "n":
            out.append("\n".join(f"{i + 1}. {t}" for i, t in enumerate(b[1])))
        elif k == "b":
            out.append("\n".join(f"- {t}" for t in b[1]))
        elif k == "img":
            out.append(pic(b[1], b[2], (b[3] if len(b) > 3 else "") or ""))
        elif k == "imgs":
            w = b[2] / len(b[1]) - 2
            out.append("\n".join([row([pic(q[0], w, "") for q in b[1]]), "|" + "---|" * len(b[1]), row([q[1] for q in b[1]])]))
        elif k == "t":
            out.append("\n".join([row(b[1][0]), "|" + "---|" * len(b[1][0])] + [row(r) for r in b[1][1:]]))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, os.path.splitext(os.path.basename(fn))[0] + ".md"), "w", encoding="utf-8") as f:
        f.write(pack.clean("\n\n".join(out)) + "\n")


def sheet(fn, title, blocks):
    """Plain black PDF. blocks: ("h", text) heading, ("p", text), ("n", [texts]) numbered, ("b", [texts]) bullets,
    ("img", path, width mm[, caption]), ("t", rows, widths[, size of the letters]) table, ("pb",) page break, ("box", text) framed warning."""
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle
    from tools import pack
    sheet_md(fn, title, blocks)
    st, P, tbl, _ = pack.pdf_kit()
    reg, bold, _ = pack.fonts()
    st["B"] = ParagraphStyle("b2", fontName=reg, fontSize=11, leading=15.5, spaceAfter=4)
    li = ParagraphStyle("li", parent=st["B"], leftIndent=16, bulletIndent=0, spaceAfter=3.5)
    li2 = ParagraphStyle("li2", parent=li, leftIndent=21)                      # room for "10."
    cap = ParagraphStyle("cap", fontName=reg, fontSize=9.5, leading=12.5, spaceAfter=6)

    def esc(t):
        t = pack.clean(t).replace("`", "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return re.sub(r"\*\*(.+?)\*\*", rf'<font name="{bold}">\1</font>', t)
    el = [Paragraph(esc(title), st["H1"])]
    hold = []
    for b in blocks:
        k = b[0]
        if k == "h":
            hold = [Paragraph(esc(b[1]), st["H2"])]
            continue
        if k == "p":
            x = [Paragraph(esc(b[1]), st["B"])]
        elif k in ("n", "b"):
            x = [Paragraph(esc(t), li2 if k == "n" and len(b[1]) > 9 else li, bulletText=(f"{i + 1}." if k == "n" else "-")) for i, t in enumerate(b[1])]
        elif k == "img":
            trim(b[1])
            x = [pack.pdf_image(b[1], b[2], b[4] if len(b) > 4 else None)] + ([Paragraph(esc(b[3]), cap)] if len(b) > 3 and b[3] else [Spacer(1, 6)])
            el.append(KeepTogether(hold + x))              # one flat block: nested ones start a new page too early
            hold = []
            continue
        elif k == "imgs":                                    # pictures side by side: (path, caption) list, total width
            n = len(b[1])
            w = b[2] / n - 2
            x = [Table([[pack.pdf_image(q[0], w) for q in b[1]], [Paragraph(esc(q[1]), cap) for q in b[1]]], colWidths=[(w + 2) * mm] * n,
                       style=TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 3), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("NOSPLIT", (0, 0), (-1, -1))]))]
        elif k == "t":
            rows = [[c.replace("**", "").replace("`", "") if isinstance(c, str) else c for c in row] for row in b[1]]     # no marks in cells
            x = [tbl(rows, b[2], b[3] if len(b) > 3 else 9.5), Spacer(1, 7)]
        elif k == "box":
            x = [Table([[Paragraph(esc(b[1]), st["B"])]], colWidths=[174 * mm], style=TableStyle([("BOX", (0, 0), (-1, -1), 1.2, colors.black),
                 ("LEFTPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)])), Spacer(1, 7)]
        elif k == "pb":
            x = [PageBreak()]
        else:
            raise ValueError(k)
        if hold:
            el.append(KeepTogether(hold + x[:1]))
            el += x[1:]
            hold = []
        else:
            el += x
    doc = pack.doc_template(fn, title, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=14 * mm, invariant=1)

    def foot(c, d):
        c.setFont(reg, 8.5)
        c.drawCentredString(105 * mm, 8 * mm, f"{pack.clean(title)}, page {d.page}")
    doc.build(el, onFirstPage=foot, onLaterPages=foot, canvasmaker=pack.canvasmaker())


def sheet_png(fn, out, dpi=60):
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", fn, out], check=True)
