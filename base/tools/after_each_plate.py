"""The sheet "It is off the printer, what now?" (23 Dec 2026): one page after every plate of the launcher.

For somebody who prints the launcher for about a week: what to clean, what to check by hand, what can be built and tried NOW, and when to stop.
So a wrong hole is found after the first plate and not after 72 hours.

    GRAPPSTAR_BUILD=D51 OMP_NUM_THREADS=1 ../kedge/.venv/bin/python -m tools.after_each_plate            measures, draws what is missing, writes the PDF
    GRAPPSTAR_BUILD=D51 OMP_NUM_THREADS=1 ../kedge/.venv/bin/python -m tools.after_each_plate gaps       only the table of the measured gaps
    GRAPPSTAR_BUILD=D51 OMP_NUM_THREADS=1 ../kedge/.venv/bin/python -m tools.after_each_plate again b1   draws picture b1 again (no name: all of them)

(run in base/)

Every gap in the text is measured here on the shapes that are printed (tools.print_sets.items) and compared with WANT: when somebody changes a fit in
cad/lib/fits.py, this stops until the sheet says the new number. Times and weights come from print_sets/ready/ready.json, the plates from sets.json.
The pictures go to the temporary folder, named after the state of cad/ and spec/.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                       # noqa: E402
from tools import print_sets as PS                 # noqa: E402
from tools import stage_kit as K                   # noqa: E402

OUT = os.path.join(PS.OUT, "AFTER_EACH_PLATE_motor_side.pdf")
STAGES = os.path.join(BASE, "stages")
TITLE = "After each plate: it is off the printer, what now?"
HAND = "1_launcher_by_hand_PLA_"
MOTOR = "3_launcher_motor_side_PLA_"

# the order this sheet recommends: (key, file without .3mf)
ORDER = [("p1", HAND + "1_of_7_with_brim"), ("soft", "2_launcher_soft_parts_TPU"), ("p6", HAND + "6_of_7_with_brim"), ("p4", HAND + "4_of_7"), ("p3", HAND + "3_of_7"),
         ("p7", HAND + "7_of_7_with_brim"), ("p5", HAND + "5_of_7_with_brim"), ("p2", HAND + "2_of_7"),
         ("m2", MOTOR + "2_of_4_with_brim"), ("m4", MOTOR + "4_of_4_with_brim"), ("m1", MOTOR + "1_of_4_with_brim"), ("m3", MOTOR + "3_of_4_with_brim")]
FILE = dict(ORDER)

# what the text relies on: these parts have to be on these plates, or the sheet is wrong
NEEDS = dict(p1=("winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "hand_crank", "launch_drive_gear", "bearing_key_1", "bearing_key_2"),
             soft=("bumper_1", "bumper_2", "soft_finger_1", "soft_finger_2"),
             p6=("launch_big_gear", "launch_carriage", "launch_gear_stub", "launch_sleeve", "crank_extension"),
             p4=("launch_side_r", "launch_spacer_big", "launch_spacer_drive"),
             p3=("launch_side_l", "spring_pin_1", "spring_pin_2", "spring_pin_3", "spring_pin_4", "square_block_1", "square_block_2"),
             p7=("dummy_dart", "launch_rail_rear", "safety_bar"), p5=("frame_deck_2", "launch_carriage_yoke", "launch_rail_front"), p2=("frame_deck_1",),
             m2=("lever_3", "motor_shaft", "winch_bracket"), m4=("drum_shaft", "frame_ebay", "frame_ebay_esp_clamp", "winch_gear", "winch_idler_1", "winch_idler_3"),
             m1=("frame_ebay_lid", "motor_plate", "winch_idler_2"), m3=("drum_coupler", "lever_1", "lever_2", "motor_pinion", "winch_idler_bar"))
STRONG = dict(p1=("winch_shaft", "winch_collar", "bearing_key_1", "bearing_key_2"), soft=(), p6=("launch_carriage", "launch_gear_stub", "launch_sleeve"), p4=(), p3=("spring_pin_1", "spring_pin_2", "spring_pin_3", "spring_pin_4"),
              p7=(), p5=("launch_carriage_yoke",), p2=(), m2=("motor_shaft",), m4=("drum_shaft", "winch_gear"), m1=(), m3=("motor_pinion",))


# ------------------------------------------------------------------------------------------------ the gaps, measured on the shapes that are printed
_M = {}


def model():
    if not _M:
        from tools import stages as S
        from cad.parts import launch_d54 as D, winch as W
        P = S._P()
        I = PS.items()
        _M.update(P=P, D=D, W=W, n=D.L(P), w=W.N(P), A={i.name: i.solid for k in I for i in I[k]}, items={i.name: i for k in ("strong", "test", "soft") for i in I[k]})
        _M["RW"] = D._LA()._rail_to_world(P, D.pitch(P))
    return _M


def _sec(s, ax, v):
    """Outlines of a cut at x, y or z = v. Points: (y, z), (x, z) or (x, y)."""
    if ax == "y":
        return [np.asarray(q, float) * [1, -1] for q in s.rotate((90, 0, 0)).slice(float(v)).to_polygons()]
    if ax == "x":
        return [np.asarray(q, float)[:, ::-1] * [1, -1] for q in s.rotate((0, -90, 0)).slice(float(v)).to_polygons()]
    return [np.asarray(q, float) for q in s.slice(float(v)).to_polygons()]


def _round(s, v, c=(0.0, 0.0), ax="z"):
    """(smallest, largest) distance of the innermost outline round the point c: a hole's radius is the first, a shaft's the second.
    For a six sided or square one the first is half the width across the flats."""
    from shapely.geometry import Point, Polygon
    qs = [q for q in _sec(s, ax, v) if Polygon(q).contains(Point(*c))]
    if not qs:
        raise ValueError(f"no outline round {c} at {ax} = {v}")
    q = min(qs, key=lambda q: Polygon(q).area) - np.array(c)
    d = np.roll(q, -1, 0) - q
    t = np.clip(-(q * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
    return float(np.hypot(*(q + t[:, None] * d).T).min()), float(np.hypot(*q.T).max())


def gaps():
    """{name: gap a side in mm}"""
    m = model()
    A, D, W, n, w = (m[k] for k in ("A", "D", "W", "n", "w"))
    hole = lambda *a: _round(*a)[0]
    rod = lambda *a: _round(*a)[1]
    flat = lambda *a: _round(*a)[0]
    cd, ax = n["cd"], (W.U_D, w["w_d"])
    ch = W._cheeks(m["P"])
    g = {}
    g["shaft in round plate"] = hole(A["winch_bushing"], 160.0) - rod(A["winch_shaft"], 160.0)
    g["drum on shaft"] = hole(A["winch_drum"], 130.0) - rod(A["winch_shaft"], 130.0)
    g["shaft in frame"] = hole(A["winch_frame"], sum(ch["mid"]) / 2, ax, "y") - rod(A["winch_shaft"], 88.0)
    g["round plate in frame"] = hole(A["winch_frame"], sum(ch["far"]) / 2, ax, "y") - max(np.hypot(*q.T).max() for q in _sec(A["winch_bushing"], "z", 157.0))
    g["collar on screw"] = hole(A["winch_collar"], 105.0) - flat(A["winch_shaft"], 105.0)
    g["crank on winch"] = flat(A["hand_crank"], 9.0) - flat(A["winch_shaft"], 30.0)
    seat = [np.hypot(*q[q[:, 0] < 0].T).max() for q in _sec(A["launch_drive_gear"], "z", 10.0) if (q[:, 0] < 0).any()]      # not on the side of the key's pocket
    g["bearing in drive gear"] = sorted(seat)[0] - 23.5                      # the steel ring is 47.0 wide
    g["bearing in big gear"] = sorted(np.hypot(*q[q[:, 0] < 0].T).max() for q in _sec(A["launch_big_gear"], "z", 0.0) if (q[:, 0] < 0).any())[0] - 23.5
    from shapely.geometry import Polygon, box
    stub = [Polygon(q) for q in _sec(A["launch_gear_stub"], "z", 0.0)][0].intersection(box(-30, -30, 0, 30))     # the half without the rib
    g["axle in bearing"] = 10.0 - max(math.hypot(*p) for p in stub.exterior.coords)
    g["big gear on axle"] = hole(A["launch_big_gear"], 15.0) - rod(A["launch_gear_stub"], 15.0)
    g["extension on sleeve"] = flat(A["crank_extension"], 55.0) - flat(A["launch_sleeve"], 55.0)
    g["crank on extension"] = flat(A["hand_crank"], 9.0) - flat(A["crank_extension"], 90.0)
    g["axle square in plate"] = flat(A["launch_side_r"], -32.0, (cd, 0.0), "y") - flat(A["launch_gear_stub"], -32.0)
    sl = [q for q in _sec(A["launch_sleeve"], "z", -32.0)]
    g["sleeve in right plate"] = hole(A["launch_side_r"], -32.0, (0.0, 0.0), "y") - max(np.hypot(*q.T).max() for q in sl)
    g["rings"] = hole(A["launch_spacer_big"], 23.0) - rod(A["launch_gear_stub"], 23.0)
    g["axle in left plate"] = hole(A["launch_side_l"], 32.0, (cd, 0.0), "y") - rod(A["launch_gear_stub"], 32.0)
    g["sleeve in left plate"] = hole(A["launch_side_l"], 32.0, (0.0, 0.0), "y") - rod(A["launch_sleeve"], 32.0)
    y, ww = D.WINCH_KEYS[0]
    g["blocks in frame"] = flat(A["winch_frame"], -181.0, (y, ww), "x") - flat(A["square_block"], 0.0)
    g["blocks in rail"] = flat(A["launch_rail_rear"], -175.0, (y, ww), "x") - flat(A["square_block"], 0.0)
    g["lugs in plate"] = flat(A["launch_side_l"], 32.0, (-42.0, 47.0), "y") - flat(A["launch_rail_rear"], 28.4, (-42.0, 47.0), "y")
    g["sled in rail, sideways"] = _wall(A["launch_rail_rear"], -60.0) - prim.bbox(A["launch_carriage"])[1][1]
    q = min(_sec(A["launch_carriage"], "z", 56.0), key=lambda q: abs(q[:, 0].mean() + 10.0) + abs(q[:, 1].mean()))
    t = [q_ for q_ in _sec(A["launch_carriage_yoke"], "z", 56.0) if abs(q_[:, 1]).max() < 20.0][0]
    g["yoke tongue in sled"] = float(np.min(np.r_[t.min(0) - q.min(0), q.max(0) - t.max(0)]))
    win = [q for q in _sec(A["launch_rail_rear"], "y", 25.0) if abs(q[:, 0].mean() + 127.5) < 1.0][0]
    bar = _sec(A["safety_bar"], "y", 0.0)[0]
    g["red bar in window, along the rail"] = float(bar[:, 0].min() - win[:, 0].min())
    ph = D.gate_pin_u(m["P"])
    g["pin in fork"] = hole(A["launch_rail_front"], 55.0, (ph, D.PIN_W), "y") - float(_sec(A["spring_pin"], "y", 15.0)[0][:, 0].max())
    a1, a2 = (Polygon(max(_sec(A[k], "z", -4.0), key=lambda q: Polygon(q).area)) for k in ("frame_deck_1", "frame_deck_2"))
    g["deck tiles"] = a1.distance(a2)
    # motor side
    x, z = w["row"][1]
    g["gear on post"] = hole(A["winch_idler"], 42.0) - rod(A["winch_bracket"], 42.0, (x, z), "y")
    g["bar on post"] = hole(A["winch_idler_bar"], 34.0, (x, z), "y") - rod(A["winch_bracket"], 33.5, (x, z), "y")
    g["bar round winch gear"] = hole(A["winch_idler_bar"], 32.0, w["d"], "y") - max(np.hypot(*q.T).max() for q in _sec(A["winch_gear"], "z", 30.0))
    g["winch gear on shaft"] = flat(A["winch_gear"], 40.0) - flat(A["winch_shaft"], 40.0)
    g["main shaft in main gear"] = flat(A["drum_coupler"], 45.0) - flat(A["drum_shaft"], 45.0)
    g["main shaft's thin end in sleeve"] = hole(A["launch_sleeve"], -18.0) - rod(A["drum_shaft"], 115.0)
    g["main gear on motor plate"] = hole(A["drum_coupler"], 20.0) - rod(A["motor_plate"], 20.0, (0.0, 0.0), "y")
    q = [q for q in _sec(A["motor_plate"], "y", -2.0) if 300.0 < Polygon(q).area < 360.0][0]
    g["motor shaft in motor plate"] = float(np.ptp(q[:, 0]) / 2) - rod(A["motor_shaft"], 0.0)
    g["small gear on motor shaft"] = hole(A["motor_pinion"], 15.0) - rod(A["motor_shaft"], 15.0)
    return {k: round(float(v), 2) + 0.0 for k, v in g.items()}


def _wall(rail, u):
    """Inner face of the rail's wall (y) at u, at the height of the sled's edge."""
    from shapely.geometry import LineString, Polygon
    y0 = min(p.exterior.intersection(LineString([(5.0, 56.0), (27.0, 56.0)])).bounds[0] for p in (Polygon(q) for q in _sec(rail, "x", u)) if p.exterior.intersects(LineString([(5.0, 56.0), (27.0, 56.0)])))
    return float(y0)


WANT = {"shaft in round plate": 0.25, "drum on shaft": 0.30, "shaft in frame": 0.25, "round plate in frame": 0.20, "collar on screw": 0.40, "crank on winch": 0.30,
        "bearing in drive gear": 0.15, "bearing in big gear": 0.15, "axle in bearing": 0.15, "big gear on axle": 0.25, "extension on sleeve": 0.20, "crank on extension": 0.20,
        "axle square in plate": 0.20, "sleeve in right plate": 0.25, "rings": 0.35, "axle in left plate": 0.20, "sleeve in left plate": 0.25, "blocks in frame": 0.20,
        "blocks in rail": 0.20, "lugs in plate": 0.20, "sled in rail, sideways": 0.80, "yoke tongue in sled": 0.20, "red bar in window, along the rail": 0.40, "pin in fork": 0.25,
        "deck tiles": 0.25, "gear on post": 0.25, "bar on post": 0.20, "bar round winch gear": 0.25, "winch gear on shaft": 0.20, "main shaft in main gear": 0.20,
        "main shaft's thin end in sleeve": 0.25, "main gear on motor plate": 0.25, "motor shaft in motor plate": 0.25, "small gear on motor shaft": 0.20}


def check():
    """Stops when the sheet would say something that is no longer true."""
    g = gaps()
    bad = [f"{k}: drawn {g.get(k)}, the sheet says {v}" for k, v in WANT.items() if g.get(k) is None or abs(g[k] - v) > 0.011]
    sets = json.load(open(os.path.join(PS.OUT, "sets.json")))
    on = {r["file"].replace(".3mf", ""): sorted(r["parts"]) for v in sets.values() for r in v}
    strong = {p for r in sets["strong"] for p in r["parts"]}
    for k, f in ORDER:
        if on.get(f) != sorted(NEEDS[k]):
            bad.append(f"{f}: the parts on it are now {on.get(f)}")
        if sorted(STRONG[k]) != sorted(p for p in NEEDS[k] if p in strong):
            bad.append(f"{f}: parts that come again in strong plastic are now {sorted(p for p in NEEDS[k] if p in strong)}")
    d = model()["A"]["dummy_dart"].volume() * 1.24e-3
    if abs(d - 255.0) > 1.0:
        bad.append(f"the dummy weighs {d:.0f} g, the sheet says 255")
    if bad:
        raise SystemExit("AFTER_EACH_PLATE no longer fits the drawing:\n  " + "\n  ".join(bad))
    return g


# ------------------------------------------------------------------------------------------------ pictures
def _pics():
    d = os.path.join(tempfile.gettempdir(), "grappstar_after_plate_" + PS._stamp())
    os.makedirs(d, exist_ok=True)
    return d


def plate_solids(f):
    """[(name, solid)] as they lie on the plate. A file saved by Bambu Studio keeps each shape in a file of its own and the names in model_settings.config."""
    import manifold3d as m3
    M, P = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}", "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"
    tr = lambda e: [[float(x) for x in e.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()][k::3] for k in range(3)]
    out = []
    with zipfile.ZipFile(os.path.join(PS.OUT, f + ".3mf")) as z:
        r = ET.fromstring(z.read("3D/3dmodel.model"))
        cfg = "Metadata/model_settings.config"
        names = {o.get("id"): o.find("metadata[@key='name']").get("value") for o in ET.fromstring(z.read(cfg)).iter("object")} if cfg in z.namelist() else {}
        lies = {i.get("objectid"): tr(i) for i in r.iter(M + "item")}
        for o in r.iter(M + "object"):
            got = [(o.find(M + "mesh"), None)] if o.find(M + "mesh") is not None else []
            for c in o.iter(M + "component"):
                q = ET.fromstring(z.read(c.get(P + "path").lstrip("/")))
                got.append((next(x for x in q.iter(M + "object") if x.get("id") == c.get("objectid")).find(M + "mesh"), tr(c)))
            for me, at in got:
                v = np.array([[float(q.get(a)) for a in "xyz"] for q in me.find(M + "vertices")])
                t = np.array([[int(q.get(a)) for a in ("v1", "v2", "v3")] for q in me.find(M + "triangles")], np.uint64)
                s = m3.Manifold(m3.Mesh64(vert_properties=v, tri_verts=t))
                for w in (at, lies.get(o.get("id"))):
                    s = s.transform(w) if w else s
                out.append((names.get(o.get("id")) or o.get("name"), s))
    return out


# edges on the bed side that have to fit something. "holes": holes of this area in mm2, "outer": the outer edge, "in": the outer edge only inside this box of the part's own frame
RED = dict(winch_drum=("holes", 100, 1000), winch_bushing=("holes", 100, 1000), winch_collar=("holes", 100, 1000), winch_shaft=("outer",), winch_frame=("holes", 150, 260),
           launch_big_gear=("holes", 100, 1000), launch_sleeve=("holes", 100, 1000), launch_carriage=("outer",), launch_side_l=("holes", 100, 1000), launch_side_r=("holes", 100, 1000),
           launch_rail_rear=("in", (-180, -23, 36.5), (-170, 23, 65)), launch_rail_front=("in", (255, -23, 46.5), (262, 23, 65)), launch_carriage_yoke=("in", (-16, -14, 52), (-14, 14, 59)),
           frame_deck_2=("in", (-184, 135.5, -9), (52, 144.7, 0)), frame_deck_1=("in", (-184, 135.5, -9), (52, 144.7, 0)),
           drum_shaft=("outer",), winch_gear=("holes", 200, 300), winch_idler_bar=("holes", 600, 800))


def _on_plate(nm, s):
    """Matrix from the part's own frame to its place on the plate (found again by comparing the boxes in all directions)."""
    it = model()["items"][nm]
    a0, a1 = prim.bbox(s)
    p = prim.place(it.solid, it.print_tf)
    best = None
    for a in PS.DIRS:
        lo, hi = prim.bbox(p.rotate((0, 0, float(a))))
        e = float(np.abs((np.array(hi) - lo) - (np.array(a1) - a0)).max())
        c = (np.array(a0) - lo)
        if e < 0.02:
            q = p.rotate((0, 0, float(a))).translate(tuple(c))
            v = (q ^ s).volume() / s.volume()
            if best is None or v > best[0]:
                best = (v, tf.mul(tf.T(*c), tf.Rz(float(a)), it.print_tf))
    if best is None or best[0] < 0.99:
        raise ValueError(f"{nm}: place on the plate not found")
    return best[1]


def turned_over(key, fn):
    """The plate seen from below: the brim, and in red the edges to scrape."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    f = FILE[key]
    ms, items, no = [], [], np.zeros((1500 // CELL, 1500 // CELL), bool)
    k = 1500 / K.BED
    for nm, s in plate_solids(f):
        base = re.sub(r"_[1-4]$", "", nm) if nm not in PS.WORDS else nm
        base = nm if nm in RED or nm in ("frame_deck_1", "frame_deck_2") else base
        ms.append((nm, s, "#8fb4dc"))
        items.append((_word(nm), _flat_mask(s, k)))
        cs = [np.asarray(q, float) for q in s.slice(0.1).to_polygons()]
        sg = lambda q: 0.5 * float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]))
        outer, holes = [Polygon(q) for q in cs if sg(q) > 0], [Polygon(q) for q in cs if sg(q) < 0]
        full = unary_union(outer)
        if "with_brim" in f:
            b = full.buffer(8.0, 16).difference(full.buffer(0.1))
            ms.append((nm + "_brim", prim.extrude(prim.shapely_cs(b), 0.2, z=0.0), "#f0dcae", dict(edges=False, noshadow=True)))
        r = RED.get(base)
        if r:
            band = lambda q: q.buffer(1.1, 8).difference(q.buffer(-1.1, 8))
            if r[0] == "holes":
                red = unary_union([band(q) for q in holes if r[1] < q.area < r[2]])
            else:
                red = unary_union([band(q) for q in outer])
            rs = prim.extrude(prim.shapely_cs(red), 0.7, z=-0.6)
            if r[0] == "in":
                M = _on_plate(base, s)
                (x0, y0, z0), (x1, y1, z1) = r[1], r[2]
                rs = rs ^ prim.extrude(prim.place(prim.box(x0, x1, y0, y1, z0, z1), M).project(), 10.0, z=-5.0)
            if rs.volume() < 0.5:
                raise ValueError(f"nothing red on {nm}")
            no |= _flat_mask(rs, k)
            ms.append((nm + "_red", rs, "#e00000", dict(edges=False)))
    v = K.view(fn, (K.BED / 2, K.BED / 2, 0), 900, -90, -90, w=1500, h=1500, shadow=0, ortho=K.BED, light=[200, 60, -700], amb=0.72, dir=0.22)
    v["up"] = [0, 1, 0]
    K.shots(ms, [v])
    _names(fn, items, 60, no, own=0.0)


def from_above(key, fn):
    """The plate as it comes out of the printer (front of the printer at the bottom)."""
    ps = plate_solids(FILE[key])
    v = K.view(fn, (K.BED / 2, K.BED / 2, 0), 900, -90, 90, w=1500, h=1500, shadow=0, ortho=K.BED, light=[-300, -100, 600], amb=0.6, dir=0.45)
    v["up"] = [0, 1, 0]
    K.shots([(nm, s, "#e0a83c" if key == "soft" else "#8fb4dc") for nm, s in ps], [v])
    _names(fn, [(_word(nm), _flat_mask(s, 1500 / K.BED, mirror=False)) for nm, s in ps], 60, own=0.0)


SHORT = dict(launch_carriage_yoke="yoke", safety_bar="red bar", frame_ebay_esp_clamp="small bar", winch_bushing="round bearing plate", launch_spacer_drive="ring with a nose", frame_ebay="box", frame_ebay_lid="lid",
             spring_pin="pin", bearing_key="key", square_block="square block", lever="contact lever", winch_idler="equal gear", bumper="soft bumper", soft_finger="soft finger")
CELL = 5                                                                 # pixels per cell of the masks that keep the names off the parts


def _word(nm):
    b_ = re.sub(r"_[1-4]$", "", nm)
    return SHORT.get(nm) or SHORT.get(b_) or PS.WORDS.get(nm, PS.WORDS.get(b_)).replace("the ", "", 1)


def _names(fn, items, size, forbid=None, own=1.0):
    """Names on a picture, each next to its part with a short line, or on it. items = [(text, mask of the part's visible cells)]; no name lies on the
    cells of forbid. own = how much a name dislikes lying on its own part."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import distance_transform_edt as edt
    im = Image.open(fn).convert("RGB")
    d, f = ImageDraw.Draw(im), ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", size)
    H, W_ = items[0][1].shape
    tot = lambda m: np.pad(np.cumsum(np.cumsum(m, 0), 1), ((1, 0), (1, 0))).astype(float)
    area = lambda t, x0, x1, y0, y1: t[y1, x1] - t[y0, x1] - t[y1, x0] + t[y0, x0]
    allm = sum(m.astype(int) for _, m in items) > 0
    items = [i for i in items if i[0]]
    no = tot(forbid if forbid is not None else np.zeros((H, W_), bool))
    done, lines = [], []
    x2d = lambda a, b: a[0] * b[1] - a[1] * b[0]
    cross = lambda p, q, r, s_: x2d(q - p, r - p) * x2d(q - p, s_ - p) < 0 and x2d(s_ - r, p - r) * x2d(s_ - r, q - r) < 0
    for t, m in sorted(items, key=lambda i: int(i[1].sum())):
        if not m.any():
            raise ValueError(f"{t} cannot be seen in {fn}")
        e = edt(np.pad(m, 1))[1:-1, 1:-1]
        _, near = edt(~(e >= min(4.0, 0.6 * e.max())), return_indices=True)
        l_ = d.textbbox((0, 0), t, font=f, anchor="mm")
        hw, hh = int((l_[2] - l_[0]) / 2 + 9) // CELL + 1, int(size * 0.62) // CELL + 1
        ys, xs = np.mgrid[hh + 1:H - hh - 1:3, hw + 1:W_ - hw - 1:3]
        ys, xs = ys.ravel(), xs.ravel()
        n = 4.0 * hw * hh
        A_ = lambda q: area(q, xs - hw, xs + hw, ys - hh, ys + hh)
        mine, other, bad = A_(tot(m)) / n, A_(tot(allm & ~m)) / n, A_(no)
        ny, nx = near[0][ys, xs], near[1][ys, xs]
        bx, by = np.clip(nx, xs - hw, xs + hw), np.clip(ny, ys - hh, ys + hh)
        L_ = np.hypot(nx - bx, ny - by)
        small = m.sum() < 2.5 * n
        c = np.where(mine > 0.75, 0, L_ + 3.0) + 70 * other + 25 * (3.0 if small else own) * mine + 1e6 * (bad > 0)
        for t2, m2 in items:
            if m2 is not m:
                c = c + 150 * A_(tot(m2)) / max(m2.sum(), 1)
        for x2, y2, w2 in done:
            c = c + 1e6 * ((np.abs(xs - x2) < hw + w2 + 2) & (np.abs(ys - y2) < 2 * hh + 1))
        for i in np.argsort(c)[:4000]:
            p, q = np.array([bx[i], by[i]], float), np.array([nx[i], ny[i]], float)
            if mine[i] <= 0.75 and any(cross(p, q, r, s_) for r, s_ in lines):
                continue
            on = [p + (q - p) * k_ for k_ in np.linspace(0, 1, 15)]
            if mine[i] <= 0.75 and any(abs(o[0] - x2) < w2 + 1 and abs(o[1] - y2) < hh + 1 for o in on for x2, y2, w2 in done):
                continue
            break
        x, y = int(xs[i]), int(ys[i])
        done.append((x, y, hw))
        if mine[i] <= 0.75:
            lines.append((p, q))
            d.line([tuple(p * CELL), tuple(q * CELL)], fill="black", width=4)
            d.ellipse([q[0] * CELL - 8, q[1] * CELL - 8, q[0] * CELL + 8, q[1] * CELL + 8], fill="black")
        d.rectangle([(x - hw) * CELL, (y - hh) * CELL, (x + hw) * CELL, (y + hh) * CELL], fill="white", outline="black", width=2)
        d.text((x * CELL, y * CELL), t, font=f, fill="black", anchor="mm")
    im.save(fn, quality=88)


def _flat_mask(s, k, mirror=True):
    """Cells a solid covers on the picture of the whole plate."""
    from PIL import Image, ImageDraw
    n = 1500 // CELL
    g = Image.new("L", (n, n), 0)
    gd = ImageDraw.Draw(g)
    for q in sorted((np.asarray(q, float) for q in s.project().to_polygons()), key=lambda q: -np.prod(np.ptp(q, axis=0))):
        a = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        gd.polygon([(((K.BED - x) if mirror else x) * k / CELL, (K.BED - y) * k / CELL) for x, y in q], fill=255 if a > 0 else 0)
    return np.asarray(g) > 0


def _seen(v, solids):
    """{name: cells of the picture where this part is the one in front}"""
    H, W_ = v["h"] // CELL, v["w"] // CELL
    pos, at = np.array(v["pos"], float), np.array(v["at"], float)
    f = (at - pos) / np.linalg.norm(at - pos)
    z, who = np.full(H * W_, 1e9), np.full(H * W_, -1)
    rng = np.random.default_rng(0)
    for i, s in enumerate(solids.values()):
        me = s.to_mesh64()
        T = np.asarray(me.vert_properties)[:, :3][np.asarray(me.tri_verts).astype(int)]
        ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        j = rng.choice(len(T), 150000, p=ar / ar.sum())
        a = rng.random((len(j), 2))
        a = np.where(a.sum(1, keepdims=True) > 1, 1 - a, a)
        p = T[j, 0] + a[:, :1] * (T[j, 1] - T[j, 0]) + a[:, 1:] * (T[j, 2] - T[j, 0])
        px = np.array(K.project(v, p))
        dep = (p - pos) @ f
        x, y = (px[:, 0] // CELL).astype(int), (px[:, 1] // CELL).astype(int)
        ok = (x >= 0) & (x < W_) & (y >= 0) & (y < H)
        c, dep = (y * W_ + x)[ok], dep[ok]
        o = np.argsort(-dep)
        near = np.full(H * W_, 1e9)
        near[c[o]] = dep[o]
        q = near < z - 0.5
        z[q], who[q] = near[q], i
    return {k: (who == i).reshape(H, W_) for i, k in enumerate(solids)}


def _fit(fn, solids, az, el, w, h, m=(60, 60, 60, 60), **kw):
    """The view from az, el in which the solids just fill the picture; m = free pixels left, top, right, below."""
    pts = np.vstack([np.asarray(s.to_mesh64().vert_properties)[:, :3][::3] for s in solids.values()])
    at, dist = (pts.min(0) + pts.max(0)) / 2, 1500.0
    for _ in range(12):
        v = K.view(fn, at, dist, az, el, w=w, h=h, fov=20, **kw)
        q = np.array(K.project(v, pts))
        lo, hi = q.min(0), q.max(0)
        s = max((hi[0] - lo[0]) / (w - m[0] - m[2]), (hi[1] - lo[1]) / (h - m[1] - m[3]))
        pos = np.array(v["pos"])
        f = (at - pos) / dist
        r = np.cross(f, [0, 0, 1])
        r /= np.linalg.norm(r)
        mm = 2 * dist * math.tan(math.radians(10)) / h
        at = at + mm * (((lo + hi)[0] / 2 - (m[0] + w - m[2]) / 2) * r - ((lo + hi)[1] / 2 - (m[1] + h - m[3]) / 2) * np.cross(r, f))
        dist *= s
    return K.view(fn, at, dist, az, el, w=w, h=h, fov=20, **kw)


COL = dict(winch_shaft="#3a3f45", winch_gear="#d97a00", winch_collar="#ff4f00", winch_drum="#9aa4ae", winch_idler="#2563eb", winch_idler_bar="#5a5f65", winch_bushing="#3a3f45", winch_frame="#aab4be",
           soft_finger="#e0b040", winch_bracket="#9aa4ae", launch_side_l="#a9c8a2", launch_side_r="#a9c8a2", launch_rail_rear="#c9ccd1", launch_rail_front="#b0b8c4", launch_carriage="#4c86c6",
           launch_carriage_yoke="#d98a3a", launch_big_gear="#3d7cc9", launch_drive_gear="#2f6db5", launch_sleeve="#3a3f45", launch_gear_stub="#3a3f45", launch_spacer_drive="#5a5f65", launch_spacer_big="#5a5f65",
           square_block="#d0a030", bumper="#404040", frame_deck_1="#a4abb2", frame_deck_2="#8b939b", hand_crank="#d97a00", crank_extension="#d97a00", safety_bar="#d01818", dummy_dart="#e8c040",
           motor_plate="#7f98b5", motor_shaft="#3a3f45", motor_pinion="#d97a00", drum_coupler="#2f9e6e", drum_shaft="#3a3f45", frame_ebay="#c9b48a", frame_ebay_lid="#c9b48a", lever="#5fae5f", bearing_key="#d01818", steel="#777c84")


def _parts():
    """What the pictures need, in the rail's own frame (x along the rail to the front, y to the left, z up) and, made from it, standing as in the machine: (rail, world)."""
    m = model()
    A, D, W, n, w, RW = (m[k] for k in ("A", "D", "W", "n", "w", "RW"))
    Y, cd, Y0 = tf.Rx(-90), n["cd"], n["Y0"]
    big = tf.mul(tf.T(cd, 0, 0), Y)
    wd = tf.mul(tf.T(W.U_D, -Y0, w["w_d"]), Y)                       # the drum's frame
    L = {k: (A[k], tf.I4) for k in ("launch_side_l", "launch_side_r", "launch_rail_rear", "launch_rail_front", "winch_frame", "safety_bar")}
    L.update({k: (A[k], Y) for k in ("launch_drive_gear", "launch_sleeve", "launch_spacer_drive", "crank_extension")})
    L.update({k: (A[k], big) for k in ("launch_big_gear", "launch_gear_stub", "launch_spacer_big")})
    L.update({k: (A[k], wd) for k in ("winch_shaft", "winch_drum", "winch_bushing", "winch_gear")})
    L["collar_in"], L["collar_out"] = (A["winch_collar"], wd), (A["winch_collar"], tf.mul(wd, tf.T(0, 0, -W.TRAVEL)))
    L["steel_1"], L["steel_2"] = (D.sprag_solid(m["P"]), tf.mul(Y, tf.T(0, 0, D.SPR1_Y[0]))), (D.sprag_solid(m["P"]), tf.mul(big, tf.T(0, 0, D.SPR2_Y[0])))
    kz = tf.T(0, 0, -0.3 - D._BR().KEY_L)
    L["key_1"], L["key_2"] = (A["bearing_key"], tf.mul(Y, tf.T(0, 0, D.SPR1_Y[1]), kz)), (A["bearing_key"], tf.mul(big, tf.T(0, 0, D.SPR2_Y[1]), kz))
    for k, (y, ww) in zip("rl", D.WINCH_KEYS):
        L["block_" + k] = (A["square_block"], tf.mul(tf.T(D.U_REAR, y, ww), tf.Ry(90), tf.Rz(45)))
    for sg, sd in ((1, "l"), (-1, "r")):
        L["bumper_" + sd] = (A["bumper"], tf.mul(tf.T(D.ear_u(m["P"]), sg * D.BUMP_Y, 0), tf.Rz(180)))
    for nm, yc, back in W.fingers(m["P"]):
        L["finger_" + nm] = (A["soft_finger"], tf.mul(tf.inv(RW), W.finger_place(m["P"], yc, back)))
    L["crank"] = (A["hand_crank"], D.crank_place(m["P"], 60.0))
    L["winch_crank"] = (A["hand_crank"], tf.mul(tf.T(W.U_D, W.GEAR_HUB_Y0 - 0.5 + 12.5 - Y0, w["w_d"]), tf.Rx(90), tf.Rz(-55)))
    uc = n["u_c_home"]
    dart = tf.mul(tf.T(uc + D.dart_info(m["P"])["L"], 0, n["w_dart"] - 0.4), tf.Rz(180))
    slide = lambda u: {"sled": (A["launch_carriage"], tf.T(uc - u, 0, 0)), "yoke": (A["launch_carriage_yoke"], tf.T(uc - u, 0, 0)), "dummy": (A["dummy_dart"], tf.mul(tf.T(-u, 0, 0), dart))}
    return L, slide


def _colour(k):
    k = {"collar_in": "winch_collar", "collar_out": "winch_collar", "crank": "hand_crank", "winch_crank": "hand_crank", "sled": "launch_carriage", "yoke": "launch_carriage_yoke", "dummy": "dummy_dart"}.get(k, k)
    k = re.sub(r"_(l|r|1|2|3|drum|collar)$", "", k) if k not in COL else k
    return COL[{"block": "square_block", "finger": "soft_finger", "key": "bearing_key"}.get(k, k)]


def build_picture(key, fn):
    """What can be built after this plate."""
    m = model()
    A, D, W, n, w, RW = (m[k] for k in ("A", "D", "W", "n", "w", "RW"))
    L, slide = _parts()
    dz, Y = w["deck_z"], tf.Rx(-90)
    got = lambda ks, X=tf.I4, off={}: {k: prim.place(L[k][0], tf.mul(X, tf.T(*off.get(k, (0, 0, 0))), L[k][1])) for k in ks}
    ride = lambda u, ks: {k: prim.place(slide(u)[k][0], tf.mul(RW, slide(u)[k][1])) for k in ks}
    gears = ["launch_gear_stub", "launch_big_gear", "steel_2", "key_2", "launch_sleeve", "launch_drive_gear", "steel_1", "key_1"]
    box_ = ["launch_side_r", "launch_side_l", *gears, "launch_spacer_big", "launch_spacer_drive", "launch_rail_rear"]
    whole = [*box_, "launch_rail_front", "bumper_l", "bumper_r", "block_l", "block_r", "winch_frame", "winch_shaft", "winch_drum", "winch_bushing", "collar_out"]
    ground, m_, wh = None, (40, 40, 40, 40), (1300, 850)
    if key == "p1":
        B, cam = got(["winch_frame", "winch_shaft", "winch_drum", "winch_bushing", "collar_out", "winch_crank"]), (-150, 38)
        t, m_ = {"winch_bushing": "round bearing plate", "winch_drum": "drum", "collar_out": "collar: one finger here", "winch_crank": "hand crank", "winch_frame": "frame", "winch_shaft": "winch shaft"}, (200, 90, 200, 40)
    elif key == "p6":
        o = {"launch_gear_stub": (110, -70, 0), "steel_2": (110, -30, 0), "key_2": (110, -8, 0), "key_1": (0, 0, 0), "launch_big_gear": (110, 15, 0), "launch_sleeve": (0, -70, 0), "steel_1": (0, -20, 0), "launch_drive_gear": (0, 15, 0), "crank_extension": (0, 45, 0), "crank": (0, 75, 0)}
        B, cam = got([*gears, "crank_extension", "crank"], off=o), (-40, 18)
        t, m_ = {"launch_gear_stub": "gear axle", "steel_2": "steel bearing", "key_2": "key", "launch_big_gear": "big gear", "launch_sleeve": "launch sleeve", "steel_1": "steel bearing", "launch_drive_gear": "drive gear", "crank_extension": "extension", "crank": "crank"}, (60, 90, 60, 60)
    elif key == "p4":
        B, cam = got(["launch_side_r", *gears, "crank_extension", "crank"], RW), (55, 20)
        ground, wh, m_ = prim.box(-125, 135, 30, 260, dz - 5, dz), (1300, 1000), (230, 40, 230, 70)
        t = {"launch_side_r": "right side plate", "launch_big_gear": "big gear", "launch_drive_gear": "drive gear", "crank": "crank", "crank_extension": "extension"}
    elif key == "p3":
        o = {"launch_side_l": (0, 130, 0), "launch_spacer_big": (0, 55, 0), "launch_spacer_drive": (0, 55, 0)}
        B, cam = got(["launch_side_r", *gears, "launch_spacer_big", "launch_spacer_drive", "launch_side_l"], RW, o), (38, 18)
        t, m_ = {"launch_side_r": "right side plate", "launch_spacer_big": "plain ring", "launch_spacer_drive": "ring with a nose", "launch_side_l": "left side plate", "launch_big_gear": "big gear"}, (200, 60, 200, 50)
    elif key == "p7":
        B, cam = got([*box_, "crank_extension", "crank", "safety_bar"], RW), (118, 26)
        B.update(ride(185.0, ["sled"]))
        t, wh, m_ = {"launch_rail_rear": "rear rail", "safety_bar": "red bar", "sled": "sled", "launch_big_gear": "big gear", "crank": "crank", "launch_side_l": "left side plate"}, (1300, 1000), (150, 50, 150, 40)
    elif key in ("p5", "p2"):
        B, cam = got([*whole, "crank_extension", "crank", "finger_drum", "finger_collar"], RW), (48, 20)
        B.update(ride(0.0, ["sled", "yoke"] + (["dummy"] if key == "p2" else [])))
        t = {"launch_rail_front": "front rail", "yoke": "yoke", "sled": "sled", "bumper_l": "soft bumper", "winch_bushing": "winch", "crank": "crank"}
        if key == "p2":
            B.update({k: A[k].translate((0, 0, dz)) for k in ("frame_deck_1", "frame_deck_2")})
            t = {"frame_deck_1": "big deck tile", "frame_deck_2": "small deck tile", "dummy": "dummy dart", "launch_rail_front": "front rail", "crank": "crank"}
        wh, m_ = (1300, 1000), (120, 60, 120, 40)
    else:
        B, cam = got([*whole, *([] if key == "m2" else ["winch_gear"])], RW), (-122, 25)
        B.update(ride(0.0, ["sled", "yoke"]))
        B.update({k: A[k].translate((0, 0, dz)) for k in ("frame_deck_1", "frame_deck_2")})
        B["winch_bracket"] = A["winch_bracket"]
        for i in dict(m2=(), m4=(1, 2), m1=(0, 1, 2), m3=(0, 1, 2))[key]:
            x, z = w["row"][i]
            B[f"winch_idler_{i + 1}"] = prim.place(A["winch_idler"], tf.mul(tf.T(x, 0, z), Y))
        if key == "m2":
            t = {"winch_bracket": "gear stand", "frame_deck_1": "big deck tile", "winch_drum": "winch"}
        elif key == "m4":
            B["drum_shaft"] = prim.place(A["drum_shaft"], tf.mul(tf.T(0, -110, 0), Y))
            t = {"winch_gear": "winch gear", "winch_idler_2": "equal gear", "winch_idler_3": "equal gear", "drum_shaft": "main shaft"}
        elif key == "m1":
            B["motor_plate"] = A["motor_plate"].translate((60, -130, 0))
            t = {"winch_idler_1": "third equal gear", "motor_plate": "motor plate"}
        else:
            B["winch_idler_bar"], B["motor_plate"] = A["winch_idler_bar"], A["motor_plate"]
            B["drum_coupler"], B["drum_shaft"] = prim.place(A["drum_coupler"], Y), prim.place(A["drum_shaft"], Y)
            t = {"winch_idler_bar": "long bar", "drum_coupler": "main gear", "motor_plate": "motor plate"}
        wh, m_ = (1300, 1000), (60, 60, 60, 40)
    v = _fit(fn, B, *cam, *wh, m=m_)
    K.shots([(k, s, _colour(k)) for k, s in B.items()] + ([("ground", ground, "#e9e6df", dict(edges=False))] if ground is not None else []), [v])
    shutil.copy(fn, fn.replace("b_" + key, "n_" + key))                 # without names, for the small row on the first page
    see = _seen(v, B)
    _names(fn, [(t.get(k), q) for k, q in see.items()], 46, own=1.0)


# ------------------------------------------------------------------------------------------------ the text
# per plate: title, what to clean, checks [(name, do, must, if not)], what can be built and tried now, strong plastic later. {name} in braces is a gap from gaps().
TEXT = dict(
    p1=dict(
        title="the winch, and the test for all other plates", w=56, bw=60,
        clean="Take the brim off all nine parts, also off the two tiny keys (do not lose them), also out of every gap between the teeth of the drive gear. Red edges: the big hole of the drum, the hole of the round bearing plate, the hole of the collar, "
              "the rim at the thick end of the winch shaft, and the two square holes in the frame.",
        checks=[("Weight", "All nine clean parts on the kitchen scale.", "About {grams} g together.", "Much less (under {less} g): the inside was not printed full. Look at the settings before you print anything else."),
                ("Shaft and drum", "Hold the winch shaft upright, six sided end up, and drop the drum over it. Then the round bearing plate the same way.",
                 "The drum slides down by itself ({drum on shaft}). The plate turns freely with a light wobble ({shaft in round plate}).", "Scrape the red edges once more. Still stuck: stop, send a photo, do not print the next plate."),
                ("Collar", "Put the collar on the coarse screw of the shaft and turn it.", "It runs over the whole screw with one light finger and rattles a little ({collar on screw}).", "Look for strings of plastic in the screw and in the collar and cut them off."),
                ("A screw straight into plastic", "Round bearing plate into the big round opening of the frame, its peg in the small hole, 1 screw M3 x 8. In and out three times.",
                 "The plate goes in by hand ({round plate in frame}). The screw bites every time and stops when its head touches.", "It turns without biting, or the plastic splits: stop, send a photo. All screws of the launcher hold in the same way."),
                ("Steel bearing", "Hold the wide nose of a small key to the slot on the outside of the bearing. It goes in: use that side. It does not: turn the key round. Put the key into the pocket in the seat of the drive gear, that nose to the middle. Push the bearing in with your thumbs, its slot over the nose. Hold the gear and turn the inner ring with a finger.",
                 "It goes in without a hammer ({bearing in drive gear}), the last bit a little harder. One way the ring slips, the other way it grips.", "Scrape where the bearing goes in. Never file the teeth."),
                ("Crank", "Push the hand crank onto the six sided end of the shaft.", "On and off by hand ({crank on winch}).", "Clean the corners of the six sided hole.")],
        build="**The winch, without its two soft fingers.** Sheet 1, part A, steps 3 to 7 (vaseline, drum and collar into the frame, shaft through, round plate, crank). Then **Test 1, in and out**: "
              "lay one finger lightly on the collar, it does the work of the soft finger. Crank counter-clockwise: the collar walks into the drum and the drum turns along. Clockwise: it walks out and the drum is free. 30 times. "
              "This is the cleverest part of the whole machine, and you know on day one whether it works.",
        strong="winch shaft, collar and the two keys", stay="Frame, drum, round plate, drive gear and crank stay."),
    soft=dict(
        title="the soft parts",
        clean="No brim on this plate. Pull thin strings off with your fingers, cut thicker ones with scissors. The long flat side of the two soft fingers must be smooth: it rubs on the drum.",
        checks=[("Bumper", "Squeeze a soft bumper (the two rings) flat between finger and thumb, let go.", "Round again at once, no split between the layers.", "It cracks or stays flat: the plastic was wet or printed too cold. Dry the roll, print again."),
                ("Soft finger", "Hold the foot and bend the strip by 5 mm, ten times.", "It comes back every time.", "The same."),
                ("Screw", "Push an M3 screw through the hole in each foot.", "It goes through by hand or with a light turn.", "Turn the screw through once, it clears the hole.")],
        build="**The complete winch.** Take the shaft out again, screw in the two soft fingers (sheet 1, part A, step 1) and knot the line into the drum (step 2), then put it together as before. "
              "Now **all four tests of part A**: in and out by itself, the free drum with 120 g and 30 g, winding 5 m, and the full 2 litre bottle. Feet away from under the bottle, and never let go of the crank while it hangs. "
              "Part A of sheet 1 is then finished: fill in its table.",
        extra="While the soft roll is in: the file 3_dart_soft_parts_TPU for the dart takes only {dart} more.",
        strong="", stay="The soft parts stay as they are."),
    p6=dict(
        title="big gear, sled, and the brake",
        clean="Brim off, also between all teeth of the big gear. The sled stands on one long edge on the plate: cut its brim off along the whole length, then run your nail along that edge. It slides in the rail later, so no step may be left. "
              "Red edges: that long edge, the hole in the big gear, the hole in the cup of the launch sleeve.",
        checks=[("Sled straight", "Stand the sled on the edge it was printed on, on a glass plate or a flat table. Try to push a bank card (0.76 mm) under its middle and under its ends.", "The card does not go under anywhere.",
                 "An end has come off the plate while printing. Do not bend it by force: wash the plate, print only the sled again."),
                ("The brake", "Key and second steel bearing into the back of the big gear, the same way as in the drive gear. Push the gear axle through the bearing and the gear, its rib in the slot of the inner ring.",
                 "In by hand ({bearing in big gear} at the steel, {big gear on axle} in the gear). Hold the axle: the gear turns one way only.", "It turns both ways or not at all: scrape, look at the rib. Not solved: stop, send a photo. This brake holds the springs later."),
                ("Sleeve", "The launch sleeve into the bearing of the drive gear, its rib in the slot.", "In by hand.", "Scrape the rib lightly at its end."),
                ("Crank", "Extension onto the six sided end of the sleeve, crank onto the extension.", "On and off by hand ({extension on sleeve}, the crank the same).", "Clean the corners of the holes."),
                ("Teeth", "Lay both gears on the table the way they were printed, teeth in teeth, and turn one of them all the way round.", "The other turns along and rattles a tiny bit, no tooth sticks.", "Look for brim between the teeth.")],
        build="**The brake in your hand.** Get the directions right now (sheet 1, part B, step 2). Look at the open side with the bearing and hold the gear still. Drive gear: the inner ring grips when you turn it clockwise. "
              "Big gear: it grips counter-clockwise. Wrong way round: bearing out, other way up. Then hold the drive gear in one hand and crank with the other: one way it takes the gear along, the other way it runs free, like a ratchet.",
        strong="sled, gear axle and launch sleeve", stay="Big gear and extension stay."),
    p4=dict(
        title="the right side plate",
        clean="No brim on this plate. The side that lay on the plate is the inner side and must be flat. Red edges: the four small square holes, the big square hole, the big round hole.",
        checks=[("Flat", "Inner side down on the table. Try the bank card under every corner.", "It does not go under.", "A little more is no harm, the screws pull it flat. 2 mm or more: print it again."),
                ("Gear axle", "Push the axle with its square into the big square hole, from the outside.", "In by hand until its round flange touches ({axle square in plate}). The two holes in the flange stand over the two holes in the plate.", "Scrape the square hole, mostly its corners."),
                ("Launch sleeve", "Thin end first through the big round hole, from the outside. Turn it.", "It turns freely with a light wobble ({sleeve in right plate}).", "Scrape the edge of the hole. Still stuck: stop, send a photo."),
                ("Two rings", "Plain ring over the thin end of the axle, ring with the nose over the thin end of the sleeve.", "They drop on by themselves ({rings}).", "Cut off strings.")],
        build="**The gears on their plate.** Somebody holds the plate upright on the table. Axle in from outside with 2 screws, big gear on it (sheet 1, part B, step 4), then the drive gear with the sleeve pushed in from outside (step 5), extension and crank on the end. "
              "Look from the left, the side with the crank, and hold both gears on with your other hand. Crank **counter-clockwise: both gears turn. Clockwise: only the crank turns, the gears stand still.** That is how the sled is drawn later, and why it cannot slip back.",
        strong="", stay="All three parts stay."),
    p3=dict(
        title="the left side plate",
        clean="No brim on this plate. Red edges: the four small square holes and the two round holes of the left side plate. The four pins and the two square blocks need nothing, only strings off.",
        checks=[("Same as the right one", "Lay both side plates together, flat inner sides facing each other.", "Same outline all round. Held against a lamp, the four square holes and the four small screw holes are in line.", "Out of line by more than 0.5 mm: one of them moved while printing. Print that one again."),
                ("Bearing holes", "Push the thin end of the gear axle into one round hole and the thin end of the sleeve into the other.", "Both turn freely ({axle in left plate} at the axle, {sleeve in left plate} at the sleeve).", "Scrape the edges once more. Still stuck: stop, send a photo."),
                ("Square blocks", "Push a block into each of the two square holes of the winch frame.", "In by hand, and half of it stays outside ({blocks in frame}).", "Scrape the hole in the frame."),
                ("Pins", "Turn an M3 screw into the hole of one pin, twice.", "It bites, the pin does not split.", "Stop, send a photo. The pins hold the springs later, the black ones more than these.")],
        build="**The closed gearbox, still without screws.** Take the right plate with its gears from last time. Plain ring onto the axle, ring with the nose onto the sleeve, nose first, then the left plate over both ends (sheet 1, part B, step 6; the rails and the 4 screws are missing). "
              "Press the two plates together lightly with your hands and crank again: the same result as before, and nothing may scrape or get stiff.",
        strong="four pins", stay="Left side plate and square blocks stay."),
    p7=dict(
        title="the rear rail", w=60, bw=66,
        clean="Brim off. The rear rail stands on its rear end: cut the brim out of the channel as well, the sled runs in there. Red edge: the inside of that channel. The dummy dart and the red bar only need their brim off.",
        checks=[("Dummy dart", "Lay it on the kitchen scale.", "255 g, give or take 10 g.", "Much lighter: it was not printed full. For the shots later the weight must be right."),
                ("Brass insert, cold", "Set an insert on one of the 4 mm holes in the rear end of the rail.", "It stands on the hole or goes in only a little.", "It drops in, or the ruler shows that it is 5 mm thick or more: stop, no hot iron yet, send a photo with the ruler beside it. All other insert holes are the same."),
                ("Sled in the rail", "Slide the sled in, teeth down, and tilt the rail.", "It slides by its own weight ({sled in rail, sideways}).", "Scrape the red edge and the long edge of the sled again."),
                ("Side plates", "Push the square lugs of the rail into the square holes of both side plates.", "In by hand until the plate lies flat ({lugs in plate}).", "Scrape the square holes."),
                ("Red bar", "Push it from the left through both windows of the rail and out again.", "It goes through, slides back by 3 mm, and its hook sits behind the far wall. Pushed forward it comes out again.", "Cut off strings in the windows."),
                ("Winch", "Two square blocks into the winch frame, hold it against the rear end of the rail.", "The blocks go into the rail too, the screw holes are in line.", "Scrape the square holes of the frame.")],
        build="**A gearbox that stands on its own feet.** Melt 4 inserts into the rear rail (sheet 1, part B, step 1: 2 at the rear end, 2 in the left flank), then steps 3 to 6 without the front rail. Your stand is two equal piles of heavy books, the big deck tile comes later: "
              "the right side plate stands upright between them. With all screws in, crank again. Then put the sled in from the front, teeth down, and push it back until the big gear takes it: **the crank pulls it the last 7 cm or so to the rear and then lets it go.** "
              "One hand behind the rail, or it slides out there. Leave the winch off for now: without the front rail the whole thing can tip over backwards.",
        strong="", stay="Rear rail, red bar and dummy dart stay."),
    p5=dict(
        title="front rail and yoke: the whole launcher",
        clean="Brim off, also inside the channel of the front rail and in the slots of the yoke. Red edges: the inside of the channel, the tongue of the yoke, and the whole edge with the three wedges on the small deck tile.",
        checks=[("Sled through both rails", "Take the left side plate off the gearbox and turn the gap in the big gear up. Hold the front rail 1 cm to the left of the right plate, lower it from above over the big gear, then push its lugs into the right plate. Push the sled through both rails.", "It passes the joint without a jerk.", "Scrape both ends of the channel at the joint."),
                ("Yoke", "Push the tongue of the yoke into the slot of the sled.", "In by hand ({yoke tongue in sled}), and the four screw holes are in line.", "Scrape the tongue."),
                ("Bumpers", "Push the soft bumpers onto the square pegs of the two ears.", "They go on with a firm push.", "Clean the last bits of brim off the pegs."),
                ("Pins", "Push a pin through the slots at the front of the rail and through the fork of the yoke.", "In and out by hand ({pin in fork}). Then put the pins away, no spring goes on.", "Look for strings in the holes."),
                ("Dummy dart", "Lay it into the half pipe of the yoke.", "It lies flat and comes out when you lift it.", "Cut off strings.")],
        build="**The whole launcher, by hand, without springs.** Melt in 2 inserts at the front rail and 4 at the yoke (sheet 1, part B, step 1). Front rail from above over the big gear, gap up, then into the right side plate with 2 screws, left plate back on (step 6), then sled, winch and crank (steps 7, 8 and 10). "
              "The deck is still missing: stand the launcher on the table on its own two feet and keep a hand on it. Now **Test 1 of part B, all six points**: ten times the crank draws the sled back and lets it go, it never slips back, and the red bar holds it.",
        strong="yoke", stay="Front rail and small deck tile stay."),
    p2=dict(
        title="the big deck tile",
        clean="No brim on this plate. Red edge: the whole edge with the three notches. The two lowest layers of both tiles are drawn a little smaller, so there should be no lip. Feel for it with your nail, on the small tile too, and cut off only what sticks out ({deck tiles}).",
        checks=[("Flat", "Tile on the table, bank card under the corners.", "It does not go under.", "Up to 2 mm: the screws in the board pull it down. More: print it again."),
                ("Two tiles", "Slide the big and the small tile together from above, first one wedge, then all three.", "They go down with the weight of your hands.", "Scrape both edges again, at the bottom where the first layer was. Still stuck: stop, send a photo. No hammer, the wedges break."),
                ("Feet", "Slide the two feet of the launcher back under the two bridges, then lower its nose.", "The feet go under and drop behind the two low steps.", "Cut off strings under the bridges."),
                ("No play", "Press the nose of the launcher down hard.", "The rear end does not lift at all.", "Packing tape on the rear tabs of the feet, layer by layer (sheet 1, part B, step 9).")],
        build="**Sheet 1 is complete, except for the springs.** Melt 2 inserts into the deck (step 1), then step 9: board or weights, the deck, the launcher on it, 1 screw at the front of each foot. Do Test 1 of part B once more, now with the launcher held down. Fill in the table at its end, the lines without springs.",
        strong="", stay="The big deck tile stays."),
    m2=dict(
        title="the gear stand",
        clean="Brim off, nothing else. Wipe the three round posts of the stand with your finger: no strings, no blobs.",
        checks=[("Gear stand", "Set it on the deck between the low ridges.", "It stands flat, both screw holes over the holes in the deck.", "Cut the rest of the brim off its foot."),
                ("Contact lever", "Push it onto the small square lug on the outside of the front rail, then press its end.", "On by hand, it bends and springs back.", "It breaks at the thin place: print only the lever again."),
                ("Motor shaft", "Push a piece of 1.75 mm filament through its three pairs of small holes.", "Straight through all three.", "Clean the holes with a warm needle.")],
        build="Sheet 2, part B, \"Gear stand\", steps 1 and 2: 4 inserts into the deck, stand on with 2 screws, and the thin wire under its screw. That screw cannot be reached later.",
        strong="motor shaft", stay="Gear stand and contact lever stay."),
    m4=dict(
        title="winch gear, two equal gears, main shaft, box",
        clean="Brim off, also between all teeth. Red edges: the hole of the winch gear, the lower end of the main shaft.",
        checks=[("Equal gears", "One onto each of the two posts nearest to the winch.", "They turn freely with a light wobble ({gear on post}).", "Look for strings on the posts."),
                ("Winch gear", "Onto the six sided end of the winch shaft.", "On by hand ({winch gear on shaft}).", "Scrape it."),
                ("Main shaft", "Its thin end into the cup of the launch sleeve, on the right of the launcher.", "In by hand, with about a tenth of a turn of play: that is on purpose.", "Scrape the corners of the shaft.")],
        build="Turn one of the two equal gears with your finger: **the winch gear, the shaft and the collar turn along, and the drum winds** one way and is free the other way. "
              "If you have the electronics already: the computer board into the box, the small bar over its end (part B, \"Electronics\", step 1).",
        strong="main shaft and winch gear", stay="Equal gears, box and small bar stay."),
    m1=dict(
        title="motor plate, third gear, lid",
        clean="Brim off. No red edges.",
        checks=[("Third gear", "Onto the last free post.", "All three turn together, and every pair rattles a tiny bit.", "Look for brim between the teeth, then see sheet 2, part B, \"Gear stand\", step 5."),
                ("Motor shaft", "Turn it in the round hole of the motor plate.", "Freely, with a light wobble ({motor shaft in motor plate}).", "Cut off strings."),
                ("Lid", "Slide it from the left into the two grooves of the box.", "In by hand, all the way.", "Scrape its two long edges.")],
        build="Set the motor plate on the deck between its ridges and turn in the 2 screws through its foot, as a trial. The row of gears now reaches from the winch to the place of the main gear.",
        strong="", stay="All three parts stay."),
    m3=dict(
        title="main gear, long bar, small gear, two levers",
        clean="Brim off, also between all teeth. Red edge: the big ring of the long bar.",
        checks=[("Long bar", "Over the ends of all three posts and round the hub of the winch gear.", "On by hand ({bar on post} at the posts, {bar round winch gear} round the hub).", "Never force it: loosen the stand and the rear rail as in sheet 2, part B, \"Gear stand\", step 4."),
                ("Main gear", "Onto the thick stub of the motor plate. Then the main shaft into its six sided hole.", "It turns freely ({main gear on motor plate}), the shaft goes in by hand ({main shaft in main gear}).", "Look for strings."),
                ("Small gear", "Onto the motor shaft. Look through the three pairs of small holes.", "On by hand ({small gear on motor shaft}), and you can see through all three pairs.", "Clean the holes with a warm needle."),
                ("Two levers", "The same as the first one, onto the lugs outside the front rail.", "They bend and spring back.", "Print again.")],
        build="**All gears together, still without the motor.** Sheet 2, part B: the long bar (\"Gear stand\", step 4), the levers, and \"The motor unit\", steps 3 to 5, with the bare motor plate (take it off the deck again first) and without the small gear. "
              "Then **Test 1: by hand, no battery, no springs**: one way the crank draws the sled and the drum stands still, the other way the drum winds and the big gear stands still.",
        strong="small gear", stay="Main gear, long bar and levers stay."),
)

# what the overview says about each plate: (when, after it you can try)
TRY = dict(p1=("1st day", "**The winch**, turned by hand. And every size of gap in the launcher: this plate is the test for all others"), soft=("2nd day", "**The complete winch**, all its tests, also with the 2 litre bottle"),
           p6=("2nd day", "**The brake** and the crank as a ratchet, in your hand"), p4=("3rd day", "**Both gears turn** on their plate, one way only"), p3=("3rd day", "The closed gearbox, held together by hand"),
           p7=("4th day", "The gearbox stands by itself and **pulls the sled**"), p5=("5th day", "**The whole launcher** draws and lets go, no springs"), p2=("6th day", "The same on its deck. Sheet 1 is done, except the springs"),
           m2=("", "Gear stand on the deck, one contact lever"), m4=("", "Two gears turn the winch"), m1=("", "Three gears in a row, motor plate on the deck"), m3=("", "**All gears by hand**, Test 1 of sheet 2"))


def _hm(h):
    m = 5 * round(h * 12)
    return (f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} minutes").replace(" ", "\u00a0")


def markdown(pic):
    """pic(kind, key) = path of a picture."""
    g = check()
    ready = json.load(open(os.path.join(PS.OUT, "ready", "ready.json")))
    r = {k: ready[f + ".3mf"] for k, f in ORDER}
    it, sol = model()["items"], model()["A"]
    base = lambda nm: nm if nm in sol else re.sub(r"_[1-4]$", "", nm)
    whole = 5 * round(0.98 * sum(sol[base(nm)].volume() for nm in NEEDS["p1"]) * 1.24e-3 / 5)      # Bambu Studio lays about 2 % less plastic than the full volume
    num = {k: f"{v:.2f}" for k, v in WANT.items()}                       # the drawn number, checked against the shape
    num["sled in rail, sideways"] = f"{WANT['sled in rail, sideways']:.1f}"
    num.update(grams=str(whole), less=str(10 * int(whole * 0.085)), dart=_hm(ready["3_dart_soft_parts_TPU.3mf"]["time_h"]))
    first = [True]

    def gap(m):
        if m.group(1) not in WANT:
            return num[m.group(1)]
        t = f"drawn gap {num[m.group(1)]} mm a side" if first[0] else f"gap {num[m.group(1)]}"
        first[0] = False
        return t
    fill = lambda t: re.sub(r"\{([^}]+)\}", gap, t)
    hours = lambda ks: sum(r[k]["time_h"] for k in ks)
    keys = [k for k, _ in ORDER]
    hand, motor = keys[:8], keys[8:]
    short = lambda k: ("soft parts TPU" if k == "soft" else ("by hand " if k[0] == "p" else "motor side ") + re.search(r"\d_of_\d", FILE[k]).group(0))
    nr = {k: i + 1 for i, k in enumerate(keys)}
    by_number = hours(["p1", "p2", "p3", "p4", "p5", "p6"])
    md = [f"# {TITLE}", "",
          "One page for every plate of the launcher: what to clean, what to try by hand, what you can already build with it, and when to stop. So a hole that is too tight shows up after the first plate and not after three days of printing. Nothing here needs to be bought.", "",
          "**Print the plates in this order, not in the order of the numbers in their names.** "
          f"By the numbers you would print {by_number:.0f} hours before the first gear can turn. In this order it is {hours(keys[:3]):.0f}, and the winch works after the first day. The big deck tile, large and simple, comes last. Do not rename the files.", "",
          "| Done | Order | Plate | When | Time | Weight | After it you can try |", "|---|---|---|---|---|---|---|"]
    for k in keys:
        md.append(f"| □ | **{nr[k]}** | {short(k)} | {TRY[k][0] or 'later'} | {_hm(r[k]['time_h'])} | {r[k]['grams']:.0f} g | {TRY[k][1]} |")
    strip = [("p1", "after plate 1"), ("p6", "after plate 3"), ("p4", "after plate 4"), ("p7", "after plate 6"), ("p5", "after plate 7")]
    assert all(q.endswith(f" {nr[k]}") for k, q in strip)
    md += ["", "| " + " | ".join(f"![]({pic('small', k)} \"32 mm\")" for k, _ in strip) + " |", "|" + "---|" * len(strip), "| " + " | ".join(q for _, q in strip) + " |"]
    md += ["", f"Plates 1 to 8 are the launcher by hand crank: {hours(hand):.0f} hours of printing. Started at 7 in the morning they take 6 days, and no plate prints while everybody sleeps. Plates 9 to 12 are the motor side, {hours(motor):.0f} hours more. They can wait until the launcher works by hand.", "",
           "**Three rules**", "",
           "1. The next plate starts only when all checks of the last one are ticked.",
           "2. A check fails and cleaning does not help: stop, take a photo of the two parts with a ruler beside them, send it in the chat, and do not print on. Every gap is one number in the drawing. Changing it and sending new files is quick, filing for a week is not.",
           "3. **No spring goes on any of these parts.** All of this works with the hand crank, without springs and without the motor. The springs wait for the strong black parts and for the answer to the letter (sheet 1).", "",
           "\"Sheet 1\" is HOW_TO_BUILD_1_by_hand, \"sheet 2\" is HOW_TO_BUILD_2_motor_side: the building steps are there. All pictures are computer pictures of the drawing. All numbers are calculated or measured on the drawing, nobody has printed these parts yet.", "",
           "@@pagebreak", "## The same after every plate", "",
           "**What you need:** a sharp knife, one screw M3 x 8 and its key, one brass insert, the two steel one-way bearings, a ruler, a bank card (it is 0.76 mm thick), the kitchen scale. A caliper is good to have, but no check needs one.", "",
           "**Cleaning**", "",
           "1. Let the plate get cold before you take the parts off. They come off by themselves or when you bend the steel sheet a little. Warm parts bend.",
           "2. There are no supports on any plate, so there is nothing to break out of holes.",
           "3. Files with \"with_brim\" in the name have a thin skirt round every part, 8 mm wide and one layer thick (sand colour in the pictures). Pull it off and cut the rest with the knife flat along the part, away from your fingers. No bit of it may stay between gear teeth.",
           "4. The first layer gets pressed a little wider than drawn. On most edges that does no harm. **The red edges in the pictures have to fit onto something:** go round them once with the knife held at a slant, until your nail feels no lip. Take off that lip and nothing more.",
           "5. Nothing else gets scraped, filed or sanded. Never file gear teeth because of a tight hole.", "",
           f"![]({pic('lip', 'lip')} \"110 mm\")", "",
           "**How a fit should feel.** The drawing leaves a gap on purpose, and \"0.25 mm a side\" means that the hole is 0.5 mm wider than the shaft. In print it comes out a little smaller. Plate 1 has every size of gap in it that the launcher uses, so it tells you how your printer does with all the others:", "",
           "| Drawn gap a side | Try it on plate 1 | It should feel like this |", "|---|---|---|",
           f"| {num['bearing in drive gear']} mm | steel bearing in the drive gear | goes in with your thumbs, no hammer |",
           f"| {num['round plate in frame']} mm | round bearing plate in the frame | goes in by hand, hardly any play |",
           f"| {num['shaft in round plate']} mm | winch shaft in the round bearing plate | turns freely with a light wobble |",
           f"| {num['drum on shaft']} mm | drum on the shaft, crank on the six sided end | slides by itself, wobbles clearly |",
           f"| {num['collar on screw']} mm | collar on the coarse screw | runs easily and rattles |", "",
           "**Too tight in one place:** scrape the red edge once more, then turn the two parts in each other a few times. **Too tight everywhere, or so loose that a part moves by more than 1 mm:** that is the printer or the drawing and not your cleaning. Do not file, do not scale the files, do not print the next plate. Send a photo.", "",
           "**One bad part:** print only that one again. Open the same file and delete the other parts.", "",
           "**On the first day already:** hold one brass insert to the ruler. If it is about 5 mm wide, melt nothing in, and send the number in the chat before you print the plate with the rear rail (number 6), the first one with holes for inserts.", "",
           "**Steel bearings not there yet?** Do the checks with them later, but before you print number 6.", ""]
    for k in keys:
        t, f, first[0] = TEXT[k], FILE[k], True
        full = k in hand
        md += ["@@pagebreak"] if full or k != "m4" else [""]
        md += [f"## {nr[k]}. {t['title'][0].upper()}{t['title'][1:]}", "", f"File: **{f}**. {_hm(r[k]['time_h'])}, {r[k]['grams']:.0f} g.", ""]
        top, under, build = pic("top", k), pic("under", k), pic("build", k)
        if full:
            md += [f"| ![]({top} \"{t.get('w', 66)} mm\") | ![]({under or build} \"{t.get('w', 66) if under else 88} mm\") |", "|---|---|",
                   "| On the plate, from above | " + ("Turned over" + (": sand = brim, red = scrape" if "brim" in f else ": red = scrape") if under else "What you can build now") + " |", ""]
        else:
            c = [(top, "From above")] + ([(under, "Sand = brim, red = scrape")] if under else []) + [(build, "What you can build now")]
            w = 40 if k in ("m2", "m4") else 52
            md += ["| " + " | ".join(f"![]({p} \"{w if q != 'What you can build now' else w + (0 if k in ('m2', 'm4', 'm3') else 14)} mm\")" for p, q in c) + " |", "|" + "---|" * len(c), "| " + " | ".join(q for _, q in c) + " |", ""]
        md += [f"**Clean.** {fill(t['clean'])}", "", "**Check**", ""]
        md += [f"{i}. □ **{a}.** {fill(b)} **Must:** {fill(c)} **If not:** {fill(d)}" for i, (a, b, c, d) in enumerate(t["checks"], 1)]
        md += ["", "**With this plate you can already build and try**", ""]
        if full and under:
            md += [f"![]({build} \"{t.get('bw', 84)} mm\")"]
        md += ["", fill(t["build"]), ""]
        if t.get("extra"):
            md += [fill(t["extra"]), ""]
        md += [(f"**Comes again in strong black plastic, before the first spring:** {t['strong']}. " if t["strong"] else "**Nothing here comes again in strong plastic.** ") + t["stay"], ""]
    md += ["## And then", "",
           "- **The file with \"after_motor_photos\" in its name waits.** The parts in it are drawn from guesses until the photos of your motor are there.",
           "- **Strong black plastic:** file 5 comes when everything above works without springs. All shapes are then proven in cheap plastic, and only the loaded parts are printed again. File 6 belongs to the motor and waits for its photos too.",
           "- **Springs** go on after that, and only when the answer to the letter to the police is there. BOOK_3_springs_and_shots says how.", ""]
    return "\n".join(md)


def lip_picture(_, fn):
    """Cut through an edge on the bed: the lip of the first layer, and what the knife takes off."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1500, 430), "white")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 34)
    for x, t in ((20, "fresh from the plate, cut through"), (800, "after one round with the knife")):
        d.text((x, 8), t, font=f, fill="black")
        a, b = [(x, 70), (x + 330, 70), (x + 330, 300)], [(x, 330)]
        edge = [(x + 336, 306), (x + 362, 314), (x + 362, 330)] if x < 700 else [(x + 330, 304), (x + 308, 330)]
        d.polygon(a + edge + b, fill="#8fb4dc", outline="black", width=4)
        d.rectangle((x, 332, x + 660, 352), fill="#9a9a9a") if x < 700 else None
        d.text((x + 100, 180), "part", font=f, fill="black")
        d.text((x + 440, 120), "hole", font=f, fill="black")
    d.line([(440, 260), (372, 312)], fill="#e00000", width=6)
    d.ellipse((362, 306, 378, 322), fill="#e00000")
    d.text((446, 232), "the lip, red", font=f, fill="#c00000")
    d.text((20, 366), "printer's plate", font=f, fill="black")
    d.polygon([(1078, 372), (1136, 296), (1420, 120), (1450, 168)], fill="#d8d8d8", outline="black", width=4)
    d.text((1250, 300), "knife", font=f, fill="black")
    im.save(fn, quality=90)


def pictures(again=None):
    """Draws what is missing. again = list of names such as b_p1 (empty: all of them)."""
    from PIL import Image
    d = _pics()
    want = [("lip", lip_picture)]
    for k, f in ORDER:
        want.append((f"t_{k}", from_above))
        if k == "soft":
            continue
        want.append((f"b_{k}", build_picture))
        if any(nm in RED for nm in NEEDS[k]):
            want.append((f"u_{k}", turned_over))
    for nm, fun in want:
        fn = os.path.join(d, nm + ".jpg")
        if not os.path.exists(fn) or again == [] or nm in (again or []):
            fun(nm[2:], fn)
            for q in {fn, fn.replace("b_", "n_")} & {os.path.join(d, x) for x in os.listdir(d)}:
                K.trim(q, pad=14)
                im = Image.open(q)
                im.thumbnail((1150, 1150))
                im.save(q, quality=88)
            print("drawn:", fn, flush=True)
    return d


def main(again=None):
    sys.path.insert(0, os.path.join(os.path.dirname(BASE), "docs", "build"))
    import make_guide as MG
    check()
    d = pictures(again)

    def pic(kind, k):
        if k == "soft" and kind != "top":
            return None if kind == "under" else os.path.join(STAGES, "3_winch_by_hand", "img", "bench.jpg")
        fn = os.path.join(d, dict(top="t_", under="u_", build="b_", small="n_", lip="")[kind] + k + ".jpg")
        return fn if os.path.exists(fn) else None
    md = markdown(pic)
    # plates 1 to 8 are in the book now (tools/book_of_plates.py): this sheet keeps the four plates of the motor side
    md = md[md.index("## 9. "):]
    for a, b in (("Sheet 2, part B", "HOW_TO_BUILD_2_motor_side, part B"), ("sheet 2, part B", "HOW_TO_BUILD_2_motor_side, part B")):
        md = md.replace(a, b)
    md = md.replace("## 10. ", "@@pagebreak\n## 10. ", 1)
    assert not re.search(r"[Ss]heet [12]\b", md), re.findall(r".{40}[Ss]heet [12]\b.{20}", md)
    md = ("# The four plates of the motor side: clean, check, try\n\nOne after the other, when BOOK_1 is finished. The rules are the same as there: cold plate, skirt off, knife round the red edges, "
          "the next plate only when all boxes are ticked. Stop means: a photo into the chat.\n\n") + md
    assert "\u2014" not in md and "\u2013" not in md, "no long dashes"
    MG.build_pdf(md, OUT, "The four plates of the motor side")
    print("written:", OUT)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["gaps"]:
        for k_, v_ in gaps().items():
            print(f"{k_:40s} {v_:5.2f}   sheet {WANT.get(k_)}")
    else:
        main(a[1:] if a[:1] == ["again"] else None)
