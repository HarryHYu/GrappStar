"""The whole launcher on as few plates as possible (24 Dec 2026, the builder's wish).

The stages (tools/stages.py) stay the way to TEST the machine step by step. This makes the same parts in the fewest files:

  hand     the launcher and its winch in PLA, drawn with the hand crank: no motor needed (no springs on the plain moving parts: D64)
  soft     the bumpers and rubbing fingers in TPU
  drive    motor stand, gears, electronics box
  motor    cover, disc, ring, check sheet: drawn from guesses, only after the photos of the motor
  strong   the loaded parts again in PPA-CF

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.print_sets plan hand     only the packing of these sets
    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.print_sets hand soft     packs, writes, checks, slices, draws (no name: all)
    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.print_sets keys          the short print that tries the bearings' keys first
    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.print_sets howto         the two building sheets (after tools.stages)

Packing: outlines on a 2 mm grid, 24 directions, biggest first, many shuffled tries at once (one process per core).
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                       # noqa: E402
from tools import stage_kit as K                   # noqa: E402

OUT = os.path.join(BASE, "print_sets")
CELL = 2.0
DIRS = tuple(range(0, 360, 15))
MARGIN, GAP, BRIM = 3.0, 5.0, 8.0            # a wide brim: many parts stand tall. Nothing, brim included, nearer than 3 mm to the edge of the bed
MOTOR = ("motor_cover", "motor_disc")               # follow the measured motor
APART = ("launch_rail_front", "launch_rail_rear", "launch_carriage")      # tall or thin and long: one that falls over must not take the others along
STAY_PLA = ("launch_big_gear", "launch_drive_gear", "launch_spacer_drive", "launch_spacer_big", "winch_drum", "winch_bushing")      # PLA is strong enough for good (review D58)
FLAT = ("frame_deck_1", "launch_side_l", "launch_side_r")                 # nearly as big as the bed and flat: on plates without a brim
EITHER = ("frame_deck_2", "hand_crank", "safety_bar", "spring_pin", "bearing_key", "square_block", "launch_drive_gear", "launch_big_gear", "launch_spacer_big", "launch_spacer_drive",
          "winch_bushing", "winch_collar", "winch_drum")                   # low and wide: these stick without a brim too
NEED_BRIM = ("launch_carriage", "launch_rail_front", "launch_rail_rear", "winch_shaft", "drum_shaft")
WORDS = dict(key_try_ring="ring with a pocket", key_try_plug="plug with a rib", frame_ebay="the electronics box", frame_ebay_lid="the lid of the box", frame_ebay_esp_clamp="the small bar for the computer board",
             frame_deck_1="the big deck tile", frame_deck_2="the small deck tile", motor_cover="the new cover", motor_disc="the drive disc",
             motor_puck="the loose ring", motor_shaft="the motor shaft", motor_pinion="the small gear", motor_plate="the motor plate",
             drum_coupler="the main gear", drum_shaft="the main shaft", launch_side_l="the left side plate", launch_side_r="the right side plate",
             launch_rail_rear="the rear rail", launch_rail_front="the front rail", launch_carriage="the sled", launch_carriage_yoke="the yoke (pushes the dart)",
             launch_big_gear="the big gear", launch_drive_gear="the drive gear", launch_sleeve="the launch sleeve", launch_gear_stub="the gear axle",
             bearing_key="keys", launch_spacer_drive="the ring with a nose", launch_spacer_big="the plain ring", square_block="square blocks", spring_pin="pins",
             lever="contact levers", bumper="the soft bumpers", soft_finger="the soft fingers", winch_shaft="the winch shaft", winch_gear="the winch gear",
             winch_collar="the collar", winch_drum="the drum", winch_idler="the three equal gears", winch_idler_bar="the long bar",
             winch_bushing="the round bearing plate", winch_frame="the frame", winch_bracket="the gear stand", hand_crank="the hand crank",
             crank_extension="the crank extension", safety_bar="the red bar (red tape on it)", dummy_dart="the dummy dart", check_sheet="the check sheet",
             test_arm="the test arm", drill_guide="the drill guide", ring_04="thin ring 0.4", ring_08="thin ring 0.8")
SAME = dict(bearing_key=("launch_key_sprag", "launch_key_backstop"), square_block=("launch_winch_key_l", "launch_winch_key_r"), lever=("launch_sw_home", "launch_sw_seated", "winch_sw_index"),
            spring_pin=("launch_pin_yoke_l", "launch_pin_yoke_r", "launch_pin_gate_l", "launch_pin_gate_r"), bumper=("launch_bumper_l", "launch_bumper_r"),
            soft_finger=("winch_finger_drum", "winch_finger_collar"), winch_idler=("winch_idler_1", "winch_idler_2", "winch_idler_3"))


def _stamp():
    import glob
    import hashlib
    import inspect
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(BASE, "cad", "**", "*.py"), recursive=True) + glob.glob(os.path.join(BASE, "spec", "*.py")) + glob.glob(os.path.join(BASE, "spec", "*.json"))
                    + [q for q in [os.environ.get("GRAPPSTAR_MOTOR")] if q]):
        h.update(open(f, "rb").read())
    h.update((inspect.getsource(_items) + repr((SAME, MOTOR, AFTER, STAY_PLA, NEED_BRIM))).encode())          # which part belongs to which set
    return h.hexdigest()[:16]


def items():
    """The parts, remembered between runs (building them takes over a minute) as long as cad/ and spec/ stay the same."""
    import pickle
    import tempfile
    import manifold3d as m3
    fn = os.path.join(tempfile.gettempdir(), f"grappstar_items_{_stamp()}.pkl")
    if os.path.exists(fn):
        with open(fn, "rb") as fh:
            raw = pickle.load(fh)
        return {k: [K.Item(n, m3.Manifold(m3.Mesh64(vert_properties=v, tri_verts=t)), R, q, brim=b, model=mo) for n, v, t, R, q, b, mo in its] for k, its in raw.items()}
    I = _items()
    raw = {}
    for k, its in I.items():
        raw[k] = []
        for i in its:
            me = i.solid.to_mesh64()
            raw[k].append((i.name, np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), np.array(i.print_tf), i.qty, i.brim, i.model))
    with open(fn, "wb") as fh:
        pickle.dump(raw, fh)
    return I


S_DEEP = 0.4                                              # two layers of 0.2
# The S of the strong black parts: part -> (its middle on the part, the face's direction, up of the letter, height). Found by a search over every flat face (docs/review/attack_dart11/evidence/s_faces.py):
# at least 3 mm of air to every other part in all four states of the machine, at least 1.4 mm of plastic behind it, never looking down on the bed. The other black parts
# (bearing keys, collar, winch gear, motor disc and ring) touch something on every face that is big enough: they get none.
S_AT = {"launch_carriage_yoke": ((-7.5, 0.0, 94.0), (0, 0, 1), (1, 0, 0), 8.0), "launch_carriage": ((149.5, 0.0, 57.2), (0, 0, 1), (1, 0, 0), 7.5), "spring_pin": ((0.0, 39.4, 0.5), (0, 1, 0), (1, 0, 0), 6.0),
        "launch_gear_stub": ((0.0, 0.0, 40.5), (0, 0, 1), (0, 1, 0), 8.0), "launch_sleeve": ((0.0, 0.0, 59.0), (0, 0, 1), (0, 1, 0), 8.0), "winch_shaft": ((0.0, 0.0, 19.5), (0, 0, -1), (0, 1, 0), 8.0),
        "motor_shaft": ((0.0, 0.0, 30.5), (0, 0, 1), (0, 1, 0), 8.0), "drum_shaft": ((0.0, -11.0, 82.8), (0, -1, 0), (0, 0, 1), 7.5), "motor_pinion": ((-12.10, 5.39, 30.0), (0, 0, 1), (0.407, 0.914, 0), 5.5),
        "motor_cover": ((-33.5, -0.4, 0.0), (0, 0, -1), (0, 1, 0), 7.0)}


def strong_s(name, solid):
    """The same part with a sunk S on a face that carries nothing. Only for the black files, so that a plain yoke never gets a spring by mistake. Every shape else is untouched."""
    if name not in S_AT:
        return solid
    from shapely.geometry import LineString
    c, n, up, h = S_AT[name]
    n, up = np.asarray(n, float), np.asarray(up, float)
    r, w = 0.25 * h - 0.25, max(1.0, 0.14 * h)                    # two bows one over the other
    a = [(1.15 * r * math.cos(q), 0.25 * h - 0.25 + r * math.sin(q)) for q in np.radians(np.arange(25, 271, 9))]
    line = LineString(a + [(-x, -y) for x, y in a[::-1]]).buffer(w / 2, 8)
    return sunk(name, solid, line, c, n, up)


def front_arrow(name, solid):
    """An arrow to the front on the sled, in plain and in black: it also goes into the rail backward, and only a test shows it (docs/review/attack_launcher/WORST_TEN_BOOK_1.md)."""
    if name != "launch_carriage":
        return solid
    from shapely.geometry import Polygon
    return sunk(name, solid, Polygon([(0, 7), (4.2, 1.5), (1.1, 1.5), (1.1, -7), (-1.1, -7), (-1.1, 1.5), (-4.2, 1.5)]), (222.0, 0.0, 57.2), np.array([0.0, 0, 1]), np.array([1.0, 0, 0]))


def sunk(name, solid, line, c, n, up):
    """The part with an outline sunk into a flat face: middle c, face's direction n, up of the outline. Stops when it does not lie whole on the face or leaves less than 1 mm of plastic."""
    B = np.eye(4)
    B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = np.cross(up, n), up, n, np.asarray(c, float) - n * S_DEEP
    s = solid - prim.place(prim.extrude(prim.poly_cs(list(line.exterior.coords)[:-1]), S_DEEP + 0.5), B)
    lost, want = solid.volume() - s.volume(), line.area * S_DEEP
    assert abs(lost - want) < 0.03 * want + 0.05, (name, "the mark does not lie whole on its face", lost, want)
    B[:3, 3] = np.asarray(c, float) - n * (S_DEEP + 1.0)          # round the letter and behind it at least 1 mm of plastic is left
    wall = prim.place(prim.extrude(prim.poly_cs(list(line.buffer(1.0).exterior.coords)[:-1]), S_DEEP + 1.0 - 0.02), B)
    assert (wall - solid).volume() < 0.05, (name, "less than 1 mm of plastic beside or behind the mark", (wall - solid).volume())
    return s


def _items():
    """{set: [Item]}. Every printed part of the model is in 'test' or 'motor'; the loaded ones again in 'strong'."""
    from tools import stages as S
    from cad.parts import rig as RG
    P = S._P()
    parts, X = S.asm(P).parts, S._tools(P)
    twin = {n: k for k, v in SAME.items() for n in v}
    out = dict(test=[], strong=[], soft=[], motor=[], motor_strong=[])
    done = set()
    for n, p in parts.items():
        if not p.printed:
            continue
        k = twin.get(n, n)
        if k in done:
            continue
        done.add(k)
        q = len(SAME.get(k, (n,)))
        it = lambda: K.Item(k, p.solid, p.print_tf, q, brim=k in NEED_BRIM, model=SAME.get(k, (n,)))
        if p.material == "TPU":
            out["soft"].append(it())
        elif k in MOTOR:
            out["motor"].append(it())
            out["motor_strong"].append(it())
        else:
            out["test"].append(it())
            if p.material == "PPA-CF" and k not in STAY_PLA:
                out["motor_strong" if k in AFTER else "strong"].append(it())
    out["test"] += [K.Item(n, *X[n]) for n in ("hand_crank", "crank_extension", "safety_bar", "dummy_dart")]
    out["motor"] += [K.Item("check_sheet", RG.check_sheet(P), tf.I4), K.Item("test_arm", RG.arm_solid(), tf.I4), K.Item("drill_guide", RG.drill_guide(), tf.I4),
                     K.Item("ring_04", RG.shim(0.4), tf.I4), K.Item("ring_08", RG.shim(0.8), tf.I4)]
    return out


def mask(s, grow):
    """The part's outline seen from above on the grid, grown by 'grow' mm. Origin at the corner of the grown box."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt
    k = 4                                            # 0.5 mm pixels
    pad = int(math.ceil(grow / CELL)) + 1
    lo, hi = prim.bbox(s)
    w, h = int(math.ceil((hi[0] - lo[0]) / CELL)) + 2 * pad, int(math.ceil((hi[1] - lo[1]) / CELL)) + 2 * pad
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    polys = [np.asarray(p, float) for p in s.project().to_polygons()]
    area = lambda p: 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    off = np.array([lo[0] - pad * CELL, lo[1] - pad * CELL])
    for p in sorted(polys, key=lambda q: -abs(area(q))):
        d.polygon([tuple((q - off) / CELL * k) for q in p], fill=255 if area(p) > 0 else 0)
    a = np.asarray(im) > 0
    r = int(round(grow / CELL * k))
    if r:
        a = distance_transform_edt(~a) <= r
    a = a.reshape(h, k, w, k).max(axis=(1, 3))
    ys, xs = np.where(a.any(axis=1))[0], np.where(a.any(axis=0))[0]
    return a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], (off[0] + xs[0] * CELL, off[1] + ys[0] * CELL)


def shapes(its, brim):
    """[(name, copies, {brim or not: {direction: (mask with half the gap round it, offset)}}, area, volume cm3)]"""
    out = []
    for it in its:
        s, d = K.posed(it), {}
        for b in ((False,) if not brim or it.name in FLAT else (True, False) if it.name in EITHER else (True,)):
            d[b] = {a: mask(s.rotate((0, 0, float(a))), GAP / 2 + (BRIM / 2 + 0.5 if b else 0.0)) for a in DIRS}
        out += [(it.name, c, d, float(next(iter(d.values()))[0][0].sum()) * CELL ** 2, it.solid.volume() / 1000) for c in range(it.qty)]
    return out


def one_try(arg):
    """Pack in the given order, each part on the first plate that has room; a plate is with or without brim, as its first part needs it.
    Every second try fills up the plates first that were opened and are the lightest: no plate much longer than the others.
    Returns (plates, volume on the heaviest one, places, brim of every plate)."""
    from scipy.signal import fftconvolve
    sh, seed, maxh = arg
    rnd = random.Random(seed)
    n = int((K.BED - 2 * MARGIN + GAP) // CELL)          # half a gap may hang over the edge
    order = sorted(sh, key=lambda q: (True in q[2], -q[3] * (1.0 if seed == 0 else rnd.uniform(0.55, 1.6))))
    plates, res, kind, vol = [], [], [], []
    for name, c, both, area, v in order:
        spot = None
        go = list(range(len(plates)))
        if seed % 2:
            go.sort(key=lambda q: vol[q])
        for i in go + [len(plates)]:
            busy = plates[i] if i < len(plates) else None
            if busy is None:
                busy = np.zeros((n, n), np.float32)
                kind = kind[:i] + [True in both]
            if kind[i] not in both:
                continue
            d = both[kind[i]]
            if i < len(plates) and (busy < 0.5).sum() * CELL ** 2 < area * 0.98:
                continue
            if name in APART and any(q[0] in APART and q[2] == i for q in res):
                continue
            for a, (m, off) in d.items():
                if m.shape[0] > n or m.shape[1] > n:
                    continue
                hit = fftconvolve(busy, m[::-1, ::-1].astype(np.float32), mode="valid") > 0.5
                fr = np.argwhere(~hit)
                if len(fr):
                    j = int(np.argmin(np.maximum(fr[:, 0] + m.shape[0], fr[:, 1] + m.shape[1]) * 1000 + fr.sum(axis=1)))
                    y, x = fr[j]
                    cost = (max(y + m.shape[0], x + m.shape[1]), y + x)
                    if spot is None or cost < spot[0]:
                        spot = (cost, i, a, m, off, x, y)
            if spot:
                break
        if spot is None:
            raise ValueError(f"{name} does not fit on an empty bed")
        _, i, a, m, off, x, y = spot
        kind = kind[:max(len(plates), i + 1)]
        if i == len(plates):
            plates.append(np.zeros((n, n), np.float32))
            vol.append(0.0)
        vol[i] += v
        plates[i][y:y + m.shape[0], x:x + m.shape[1]] += m
        res.append((name, c, i, a, x * CELL - off[0], y * CELL - off[1]))
    return len(plates), max(vol), res, kind


def pack(its, brim, tries=48, name="set", material="PLA"):
    import time
    t = time.time()
    sh = shapes(its, brim)
    print(f"{name}: outlines {time.time() - t:.0f} s", flush=True)
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as ex:
        best = min(ex.map(one_try, [(sh, s, 0) for s in range(tries)]), key=lambda r: r[:2])
    by = {it.name: it for it in its}
    if any(k in S_AT for k in by):                                    # packed as they were, so no part moves; only then the marks go in
        by = {k: K.Item(k, front_arrow(k, strong_s(k, i.solid) if material == "PPA-CF" else i.solid), i.print_tf, i.qty, brim=i.brim, model=i.model) for k, i in by.items()}
    out = []
    for i in range(best[0]):
        pl = K.Plate(f"{name}_{i + 1}_of_{best[0]}" if best[0] > 1 else name, material, [])
        pl.with_brim = best[3][i]
        pl.name += "_with_brim" if best[3][i] else ""
        placed = []
        for nm, c, k, a, dx, dy in best[2]:
            if k != i:
                continue
            s = K.posed(by[nm]).rotate((0, 0, float(a))).translate((dx, dy, 0))
            placed.append((nm if by[nm].qty == 1 else f"{nm}_{c + 1}", by[nm], s))
            if by[nm] not in pl.items:
                pl.items.append(by[nm])
        lo = np.min([prim.bbox(s)[0] for *_, s in placed], axis=0)
        hi = np.max([prim.bbox(s)[1] for *_, s in placed], axis=0)
        mv = (K.BED - (hi - lo)) / 2 - lo
        assert (hi - lo)[:2].max() <= K.BED - 2 * MARGIN + 1e-6, (pl.name, hi - lo)
        pl.placed = sorted([(n, it, s.translate((mv[0], mv[1], 0))) for n, it, s in placed], key=lambda t: t[0])
        out.append(pl)
    return out


AFTER = ("motor_cover", "motor_disc", "motor_puck", "check_sheet")      # follow the photos of the motor
DRIVE = ("motor_plate", "drum_coupler", "drum_shaft", "motor_shaft", "motor_pinion", "winch_bracket", "winch_idler", "winch_idler_bar", "winch_gear", "lever",
         "frame_ebay", "frame_ebay_lid", "frame_ebay_esp_clamp")             # not needed while the launcher is drawn by hand
# set: (file name, material, brim, words about it)
SETS = dict(hand=("1_launcher_by_hand_PLA", "PLA", True, "The launcher and its winch, drawn with the hand crank. No motor, no wires. For all tests WITHOUT springs."),
            soft=("2_launcher_soft_parts_TPU", "TPU", False, "The rubber parts. They stay for good."),
            drive=("3_launcher_motor_side_PLA", "PLA", True, "Motor stand, gears and electronics box. Goes on when the launcher works by hand. The box can wait until last."),
            motor=("4_launcher_after_motor_photos_PLA", "PLA", False, "These touch your own motor, or help you to try it. Wait for the photos of the motor, then you get this file again."),
            strong=("5_launcher_strong_parts_PPACF", "PPA-CF", True, "Only the parts that carry the force, once more in the strong black plastic. After the PLA ones fit and turn well. They go in before the first spring."),
            motor_strong=("6_motor_strong_parts_PPACF", "PPA-CF", False, "The three parts on your motor, once more in the strong black plastic. After the photos, and after the plain ones have passed the motor test."))
TRIES = dict(hand=32, soft=4, drive=60, motor=8, strong=48, motor_strong=4)


def groups():
    I = items()
    t = [i for i in I["test"] if i.name not in AFTER]
    return dict(hand=[i for i in t if i.name not in DRIVE], soft=I["soft"], drive=[i for i in t if i.name in DRIVE],
                motor=I["motor"] + [i for i in I["test"] if i.name in AFTER], strong=I["strong"], motor_strong=I["motor_strong"])


def picture(pl, fn, w=1500):
    """The plate from above with the real name of every part on it."""
    from PIL import Image, ImageDraw, ImageFont
    col = {"PLA": "#5f8fc4", "PPA-CF": "#5d646c", "TPU": "#d79a2b"}[pl.material]
    k = w / K.BED
    ms = [("bed", prim.box(0, K.BED, 0, K.BED, -1.2, -0.05), "#d9d3c2", dict(edges=False))] + [(n, s, col) for n, _, s in pl.placed]
    v = K.view(fn, (K.BED / 2, K.BED / 2, 0), 900, -90, 90, w=w, h=w, shadow=200, ortho=K.BED, light=[-200, 0, 700])
    v["up"] = [0, 1, 0]
    K.shots(ms, [v])
    im = Image.open(fn).convert("RGB")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 40)
    from scipy.ndimage import distance_transform_edt
    marks, done = [], []
    for n, it, s in pl.placed:
        t = WORDS[it.name]
        if it.qty > 1 and t.endswith("s") and it.name != "lever":
            t = {"spring_pin": "pin", "bearing_key": "key", "square_block": "square block", "bumper": "soft bumper", "soft_finger": "soft finger", "winch_idler": "equal gear"}[it.name]
        t = "contact lever" if it.name == "lever" else "equal gear" if it.name == "winch_idler" else t.replace("the ", "", 1)
        g = Image.new("L", (w // 4, w // 4), 0)                          # the part seen from above, holes left out: the mark sits in its thickest place
        gd = ImageDraw.Draw(g)
        for q in sorted((np.asarray(q, float) for q in s.project().to_polygons()), key=lambda q: -np.prod(np.ptp(q, axis=0))):
            a = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
            gd.polygon([(x * k / 4, (K.BED - y) * k / 4) for x, y in q], fill=255 if a > 0 else 0)
        e = distance_transform_edt(np.pad(np.asarray(g) > 0, 1))
        yy, xx = np.unravel_index(int(np.argmax(e)), e.shape)
        b = d.textbbox((0, 0), t, font=f, anchor="mm")
        marks.append((t, (xx - 1) * 4.0, (yy - 1) * 4.0, (b[2] - b[0]) / 2 + 9))
    dots = [(x, y) for _, x, y, _ in marks]
    for t, x0, y0, hw in sorted(marks, key=lambda m: m[2]):
        best = None
        for r_ in range(60 if t == "key" else 0, 260, 20):                # the nearest free place round the mark; beside it when the part is smaller than its name
            for a in range(0, 360, 30) if r_ else (0,):
                x = min(max(x0 + 1.6 * r_ * math.cos(math.radians(a)), hw + 6), w - hw - 6)
                y = min(max(y0 + r_ * math.sin(math.radians(a)), 32), w - 32)
                if any(abs(x - x2) < hw + h2 + 6 and abs(y - y2) < 56 for x2, y2, h2 in done):
                    continue
                c = r_ + 60 * sum(abs(x - q[0]) < hw + 6 and abs(y - q[1]) < 34 for q in dots if q != (x0, y0))
                if best is None or c < best[0]:
                    best = (c, x, y)
        _, x, y = best
        done.append((x, y, hw))
        if abs(x - x0) > hw or abs(y - y0) > 26:
            d.line((x0, y0, min(max(x0, x - hw), x + hw), min(max(y0, y - 26), y + 26)), fill="black", width=5)
            d.ellipse((x0 - 9, y0 - 9, x0 + 9, y0 + 9), fill="black")
        d.rectangle((x - hw, y - 26, x + hw, y + 26), fill="white", outline="black", width=2)
        d.text((x, y), t, font=f, fill="black", anchor="mm")
    im.save(fn, quality=90)


FIRST = dict(hand=("winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "hand_crank", "launch_drive_gear", "bearing_key"))
# on the first plate: the whole winch and the first bearing seat. It can be built and tried while the rest prints, and it shows whether the gaps are right


def push_together(pls, k):
    """The packer does not know that the brim needs room at the edge too. places_<set>.json (made by tools.tighten_plate from the packed plate) moves the parts so
    that the whole brim ends MARGIN before the edge of the bed. Stops when the packed plate is no longer the one it was made for."""
    fn = os.path.join(OUT, f"places_{k}.json")
    if os.path.exists(fn):
        P = json.load(open(fn))
        assert len(pls) == 1 and sorted(P) == sorted(n for n, *_ in pls[0].placed), f"{fn} does not belong to these parts: run tools.tighten_plate again"
        new = []
        for n, it, s in pls[0].placed:
            a, dx, dy, cx, cy = P[n]
            lo, hi = prim.bbox(s)
            assert lo[0] - 1 < cx < hi[0] + 1 and lo[1] - 1 < cy < hi[1] + 1, (n, "was packed at another place: run tools.tighten_plate again")
            new.append((n, it, s.translate((-cx, -cy, 0)).rotate((0, 0, float(a))).translate((cx + dx, cy + dy, 0))))
        pls[0].placed = new
        lo, hi = np.min([prim.bbox(s)[0] for *_, s in new], axis=0)[:2], np.max([prim.bbox(s)[1] for *_, s in new], axis=0)[:2]
        edge = MARGIN + (BRIM if pls[0].with_brim else 0)
        assert lo.min() >= edge - 0.01 and hi.max() <= K.BED - edge + 0.01, (lo, hi)
    return pls


def plan(only=None, tries=None):
    out = {}
    for k, its in groups().items():
        if only and k not in only:
            continue
        nm, mat, brim, _ = SETS[k]
        f = [i for i in its if i.name in FIRST.get(k, ())]
        a = pack(f, brim, 12, nm, mat) if f else []
        b = pack([i for i in its if i not in f], brim, tries or TRIES[k], nm, mat)
        out[k] = push_together(a + b, k)
        if a:
            for i, p in enumerate(out[k]):
                p.name = f"{nm}_{i + 1}_of_{len(out[k])}" + ("_with_brim" if p.with_brim else "")
        for p in out[k]:
            g = sum(it.solid.volume() for _, it, _ in p.placed) * {"PLA": 1.24, "PPA-CF": 1.2, "TPU": 1.22}[p.material] / 1000
            print(f"{p.name:44s} {g:5.0f} g  {len(p.placed):2d} parts, {'brim' if p.with_brim else 'no brim'}: " + ", ".join(n for n, *_ in p.placed), flush=True)
    return out


def make(only=None):
    """Pack, write, check that nothing touches and nothing is missing, slice for real, draw."""
    if not only or {w.split(":")[0] for w in only} & {"motor", "motor_strong"}:
        from cad.parts import motor as MO
        from tools import stages as S
        MO.must_fit(S._P())
    os.makedirs(os.path.join(OUT, "pictures"), exist_ok=True)
    fn = os.path.join(OUT, "sets.json")
    res = json.load(open(fn)) if os.path.exists(fn) else {}
    which = {w.split(":")[0]: int(w.split(":")[1]) for w in only or [] if ":" in w}          # "hand:6": only the sixth plate of this set is written again
    for k, pls in plan([w.split(":")[0] for w in only] if only else None).items():
        want = sorted(f"{i.name}_{c + 1}" if i.qty > 1 else i.name for i in groups()[k] for c in range(i.qty))
        have = sorted(n for p in pls for n, *_ in p.placed)
        assert want == have, (k, set(want) ^ set(have))
        before = res.get(k, [])
        res[k] = []
        for i, p in enumerate(pls):
            if k in which and i + 1 != which[k]:
                assert before[i]["parts"] == [n for n, *_ in p.placed], (p.name, "is packed in another way than the file that lies there")
                res[k].append(before[i])
                continue
            for a in range(len(p.placed)):
                for b in range(a):
                    g = p.placed[a][2].min_gap(p.placed[b][2], 12.0)
                    assert g > GAP + (2 * BRIM if p.with_brim else 0) - 10.5, (p.name, p.placed[a][0], p.placed[b][0], g)
            f = K.write_plate(p, OUT)
            sl = K.slice_3mf(f, p.material, "100 %", brim=BRIM if p.with_brim else False)
            assert sl["ok"] and not sl["warnings"], (p.name, sl)
            picture(p, os.path.join(OUT, "pictures", p.name + ".jpg"))
            res[k].append(dict(file=p.name + ".3mf", material=p.material, brim=p.with_brim, time_h=sl["time_h"], grams=sl["grams"], parts=[n for n, *_ in p.placed]))
            print(f"  {p.name}: {sl['time_h']:.1f} h, {sl['grams']:.0f} g", flush=True)
    with open(fn, "w") as fh:
        json.dump(res, fh, indent=1)


# ------------------------------------------------------------------------------------------------ one sheet per set, without the plate codes of the stages
PLAIN = [("The files: 4h and 3d; the black parts of the motor side are 2e and 5e, for later.", "Three files, in this order: 5_launcher_strong_parts_PPACF_a_sled_and_small_parts, then 5_launcher_strong_parts_PPACF_b1_yoke_and_sleeve, last 5_launcher_strong_parts_PPACF_b2_winch_shaft_and_collar. The fourth, c_motor_side, is for the motor: **not needed before the first spring**. File 6 (disc, ring, cover) comes last of all."),
         ("The numbers are used in the steps; the letters below only show where each part lies on its plate.", "The numbers are used in the steps."),
         ("| 1 (right) | PPA-CF (4h) |", "| 1 (right) | the strong black parts |"), ("| 2 | PPA-CF (4h) |", "| 2 | the strong black parts |"),
         ("| 3, if you have a third one | PPA-CF (4h) |", "| 3, if you have a third one | the strong black parts |"),
         ("Stages 1 to 4 are passed, and the final parts are in the machine: 2e, 3d and 4h, all in PPA-CF.", "The launcher works by hand and the motor has passed its own test. The strong black parts must be in before any spring goes on."),
         ("The winch and the hand crank from stage 3.", "The winch and the hand crank from part A."), ("the winch from stage 3", "the winch from part A"),
         ("Iron at about 220 °C for PLA, 280 °C for PPA-CF", "Iron at about 220 °C for PLA, 280 °C for the black parts"),
         ("the small gear from stage 2", "the small gear from part A"), ("(as in stage 2)", "(as in part A)"), ("from stage 4", "from BOOK_3"), ("Winch gear from stage 3", "Winch gear"),
         ("goes back as in stage 4", "goes back as in BOOK_1"), ("as in stage 4", "as in BOOK_3"),
         ("did in stages 3 and 4", "did in BOOK_1"), ("This stage joins", "This part joins"), ("In this stage only", "On this sheet only"), ("In this stage", "On this sheet"), ("This stage shows", "This part shows"),
         ("**No spring on the plain plastic parts.**", "**No spring on the plain plastic parts. Look for the small sunk S** on the sled, the yoke, all four spring pins, the gear axle, the launch sleeve and the winch shaft: **no S, no spring.** (The two keys and the collar have no room for one.)"),
         ("this stage works without the line", "this part works without the line"), ("from stage 2", "from part A"), ("Winch gear from stage 3", "Winch gear")]
# less to measure, nothing to buy (his rules): a bank card is 0.76 mm thick (ISO 7810), five are 3.8 mm; half its long side is 43 mm; the long side of an A4 sheet is 29.7 cm
BLACK = """
## Changing the motor side to the strong black parts

After test 3, before the first spring. File 5_launcher_strong_parts_PPACF_c_motor_side: winch gear, main shaft, motor shaft, small gear. File 6_motor_strong_parts_PPACF: cover, drive disc, loose ring. **Weigh the roll before each: 140 g for each file. Not enough: buy nothing, ask us, and no test 4.**

1. Springs off, sled at the front, yellow plug out, big battery out. Take the motor's two wires off the driver. Jetson out, **then the third lever off (screw C): the motor unit does not come out past it.** 2 screws of the motor plate's foot, unit out to the right. Hold it, it falls over.
2. Main shaft and main gear off by hand. The two bits of filament out, small gear off. Motor flat on the table, shaft up: 3 screws, plate off. The old cover screws out, cover straight up, then shaft, ring and disc. Two fingers lift the disc by its two blocks. **Look at the plain parts:** bent, shiny or a slot that got wider? Photo. (Is the disc screwed on? First its 4 screws.)
3. The 3 brass inserts out of the plain cover: a screw half way in, the hot iron on the brass, pull the screw with pliers. Into the black cover with 280 °C.
4. The black parts go on as in part A, steps 3 to 10. Then its test 1. Do not skip it.
5. Winch gear: long bar off (2 screws), the three gears off, its own screw out. Black one on, all back as in "Gear stand", steps 3 to 5.
6. Unit, lever and wires back, test 1 by hand, two new bits of filament, then tests 2 and 3 once more.
"""
EASY = {"2_motor": [("cut 40 mm long", "cut 4 cm long: half the long side of a bank card"),
                    ("perhaps a drill with a 2.5 mm bit", "perhaps a drill with a 2.5 mm bit (none: buy nothing, and tell us if the second pin of the wheel is loose)"),
                    ("between 0.3 and 1 mm", "you feel it, but it is not more than a bank card is thick"),
                    # built once in the head: docs/review/attack_launcher/by_hand/BY_MOTOR.md
                    ("Grease the teeth of the white wheel and the worm again.", "**Try it in your hands:** the shaft (4) must turn in the new cover and in the motor plate, the small gear must slide onto it. Stiff: cut off strings. Still stiff: stop, never press. Then grease the teeth of the white wheel and the worm again."),
                    ("The disc must lie flat on the wheel.\n", "The disc must lie flat on the wheel, it must not rock. **See that it holds:** you see the second pin in its slot. Turn the disc by its two blocks: it gives less than 1 mm at its edge, then the wheel stops it. It gives more: the pin is loose, step 5.\n"),
                    ("If it stands off, something under it is too high: stop and send a photo.", "It stands off by 4 mm or more: the ring or the shaft sits a quarter turn wrong, or the pin is not in its slot. **Never pull it down with the screws.** Still off: stop and send a photo."),
                    ("The holes are deep, no finger gets in there:", "Each must go in at least 4 full turns (our cover is thicker than the steel one), else stop. The holes are 23 mm deep and 9 mm wide: a thin screwdriver or key goes in, a nut spanner does not, and no finger:"),
                    ("More: take the cover off and put", "It moves by half a finger: the ring (3) is missing. A little too much: take the cover off and put")],
        "4_launcher": [("A luggage scale that goes to 15 kg,", "A luggage scale that goes to 15 kg (none: the stick that shows kilos, PULL_WITHOUT_A_SCALE, and pull 1 kg more each time),"),
                       ("a tape measure,", "a tape measure (none: a cord with a knot after every long side of an A4 sheet, that is 30 cm),"),
                       ("up to 4 mm at the start", "up to 4 mm at the start (five bank cards on each other)"), ("It gives more than 4 mm:", "It gives more:"),
                       ("less than 1 mm: good.", "less than 1 mm: good. (A bank card is nearly as thick.)")],
        "5_all_together": [("9 m (not more: it would climb over the rim)", "9 m (not more: it would climb over the rim), about ten big steps"),
                             ("The strong black parts must be in before any spring goes on.", "The strong black parts must be in before any spring goes on: those of the launcher as BOOK_3 says, those of the motor side after test 3 (last page)."),
                             ("**When the winch pulls: 1 minute at most, then 3 minutes rest.**", "**When the winch pulls: 1 minute at most, then 3 minutes rest.** Before the next shot take all the pulled line off the drum by hand and wind it on again: a tight turn can bite between the others, and the 10 cm test does not find it."),
                             ("**Before test 4:** same place,", "**Before test 4:** the strong black parts of the motor side are in (last page). Same place,"),
                             ("\n## Send back\n", BLACK + "\n## Send back\n")]}
# these files are printed in another order than the stages: the big deck tile comes last (tools/book_of_plates.py), so step 3 needs a second stand
STAND = [("The big deck tile alone, without the small one, is your stand. Slide the foot of the right side plate (1, the one with the big SQUARE hole) back under the bridge on the tile until it stops, lower its front: "
          "the foot drops behind the low step. 1 screw at the front of the foot, and the plate stands by itself.",
          "The right side plate (1, the one with the big SQUARE hole) needs a stand: the big deck tile or two piles of heavy books. **Books:** the plate stands upright between the two piles, right up to 14 cm high, left only 8 cm: the gears pass over it. The left pile goes away before the left plate comes. "
          "**Tile:** alone, without the small one. Slide the foot of the plate back under the bridge on the tile until it stops, lower its front: the foot drops behind the low step. 1 screw at the front of the foot, and the plate stands by itself."),
         ("Now take the screw out of the foot, slide the launcher forward and lift it off the tile: it stands on its own two feet.",
          "Now it stands on its own two feet: take the books away, or take the screw out of the foot, slide the launcher forward and lift it off the tile.")]


def _stage_md(name, title):
    """A stage's sheet without its print tables, its pictures with full paths, its heading replaced."""
    import re
    d = os.path.join(BASE, "stages", name, "img")
    s = open(os.path.join(d, name + ".md")).read()
    sec = re.split(r"(?m)^(?=## )", s)
    s = "".join(x for x in sec if not x.startswith(("## Print", "## Save plastic")))
    s = re.sub(r"(?m)^# .*$", "# " + title, s, count=1)
    s = re.sub(r"\]\((?!/|http)([^ )]+)", lambda m: "](" + os.path.join(d, m.group(1)), s)
    from tools.stages import WHICH
    assert name.startswith(("0", "1")) or s.count(WHICH[1]) == 1, (name, "the line which set to follow has changed")
    s = s.replace(WHICH[1] + "\n\n", "")
    for a, b in PLAIN:
        s = s.replace(a, b)
    for a, b in EASY.get(name, ()):
        assert s.count(a) == 1, (name, "a place with something to measure has changed", a)
        s = s.replace(a, b)
    if name == "5_all_together":                             # the emergency list: the whole of it on one page
        h = "\n## It is drawn and the motor does not run any more\n"
        assert s.count(h) == 1, "the emergency list has another heading"
        s = s.replace(h, "\n@@pagebreak\n" + h)
    for a, b in STAND if name == "4_launcher" else ():
        assert s.count(a) == 1, ("the text about the stand has changed", a)
        s = s.replace(a, b)
    left = re.findall(r"\b[1-5][a-h](?:_\w+)?\b(?!\s*[|)]?\s*section)", re.sub(r"\]\([^)]*\)|CALIBRATION\.md, \w+", "", s))
    assert not left, (name, "plate codes left in the text", left)
    assert not re.findall(r"[Ss]tages? \d", s), (name, re.findall(r".{30}[Ss]tages? \d.{20}", s))
    return s


GUIDES = [dict(out="HOW_TO_BUILD_2_motor_side.pdf", title="The motor side: print it, build it, try it", foot="The motor side", sets=("drive", "motor"),
               about="Do this when the launcher works by hand, **so only after the police have answered.** **The file with \"after motor photos\" in its name waits for the photos of your motor:** the new cover, the drive disc, the loose ring and the check sheet in it are still drawn from guesses. The rest can be printed at any time.",
               stages=((2, "2_motor", "Part A: the motor on the table"), (5, "5_all_together", "Part B: everything together")))]


def howto():
    """The building sheet of the motor side (the launcher by hand has its own book, tools/book_of_plates.py): which files, then the steps of the stages, all with names instead of plate codes."""
    sys.path.insert(0, os.path.join(os.path.dirname(BASE), "docs", "build"))
    import make_guide as MG
    from cad.parts import hardware as HW
    from spec import params as P
    from tools.ready_to_print import RULE, prints
    res = json.load(open(os.path.join(OUT, "sets.json")))
    f = os.path.join(OUT, "ready", "ready.json")
    ready = json.load(open(f)) if os.path.exists(f) else {}
    by, tot = HW.by_stage(P), HW.totals(P)
    pic = lambda f: os.path.join(OUT, "pictures", f.replace(".3mf", ".jpg"))
    for g in GUIDES:
        n = [r for k in g["sets"] for r in res[k]]
        about = g["about"]
        if P.MOTOR.get("measured"):                       # the photos are in: the sheet must not say "guess" any more
            a, b = about.index(" waits for the photos"), about.index(" The rest can be")
            about = about[:a] + " is made for your motor now. Print it only when the check sheet, printed alone, fitted on the gearbox.**" + about[b:]
        md = [f"# {g['title']}", "", about, "", "**Print the files in the folder \"ready\":** they open in Bambu Studio with every setting inside. The sheet HOW_TO_OPEN_AND_PRINT shows how.", "", f"**{RULE}**", "",
              "**The best order is 2, 4a, 4b, 1, 3.** The pictures show the whole plates: 4a and 4b together are plate 4. What to clean and try after every plate is on AFTER_EACH_PLATE_motor_side. \"Send\" and \"send a photo\" always mean: in the chat.", "",
              "| File | Plastic | Time | Weight |", "|---|---|---|---|"]
        for r in n:
            for q in prints(r["file"][:-4]):                      # a long plate is printed as two or three smaller files
                b = ready.get(q + ".3mf", r)                      # what the real Bambu Studio says, else the old slicer
                m = 5 * round(b["time_h"] * 12)
                md.append(f"| {q} | {r['material']} | {m // 60} h {m % 60:02d} | {b['grams']:.0f} g |")
        ns, ni = (sum(by[k][w] for k, *_ in g["stages"]) for w in ("screws", "inserts"))
        md += ["", f"Count first: **{ns} screws M3 x 8 and {ni} brass inserts** for this sheet. (The finished launcher with its motor side: {tot['screws']} screws, {tot['inserts'] - HW.COUPON_INSERTS} inserts. With the fit test and new inserts in the parts that are printed twice: {tot['inserts_all_new']} inserts.)", "",
               "The folder base/stages has the same parts in many small files. **Follow this sheet.** Use the small files only to test one piece, or to print one part again.", "",
               "Do not scale or turn anything. If one part comes out bad, print only that one again: delete the others in the slicer.", ""]
        w, k = 84, 2                                          # two in a row: the names on them must be readable
        for i in range(0, len(n), k):
            two = n[i:i + k]
            md += ["| " + " | ".join(f"![]({pic(r['file'])} \"{w} mm\")" for r in two) + " |", "|" + "---|" * len(two), "| " + " | ".join(r["file"].replace(".3mf", "") for r in two) + " |", ""]
        for _, name, title in g["stages"]:
            md += [_stage_md(name, title), ""]                    # its heading starts a new page
        MG.build_pdf("\n".join(md), os.path.join(OUT, g["out"]), g["foot"])
        print("written:", g["out"], ns, "screws", ni, "inserts")


def try_keys():
    """0_try_the_keys_first: one short print before the first long plate. Both seats of the steel bearing, cut out of the real parts, and the two loose keys (D69)."""
    from cad.parts import coupon_base as C
    from tools import stages as S
    P = S._P()
    its = [K.Item("key_try_ring", C.key_try_ring(P), tf.Rx(180)), K.Item("key_try_plug", C.key_try_plug(P), tf.I4), K.Item("bearing_key", C.key_solid(), tf.I4, 2)]
    for i in its:
        r = K.print_checks(i)
        assert not r["fails"], (i.name, r["fails"])
    p, = pack(its, True, 8, "0_try_the_keys_first_PLA", "PLA")
    f = K.write_plate(p, OUT)
    sl = K.slice_3mf(f, "PLA", "100 %", brim=BRIM)
    assert sl["ok"] and not sl["warnings"] and sl["time_h"] < 1.0, sl
    picture(p, os.path.join(OUT, "pictures", p.name + ".jpg"))
    print(p.name, sl["time_h"], "h", sl["grams"], "g", sl["remarks"])
    from PIL import Image
    crop = os.path.join(OUT, "pictures", "try_the_keys_parts.jpg")
    Image.open(os.path.join(OUT, "pictures", p.name + ".jpg")).crop((380, 420, 1120, 1060)).save(crop, quality=90)
    key = os.path.join(OUT, "pictures", "try_the_keys_noses.jpg")
    S._key_picture(key)
    try_keys_sheet()


def try_keys_sheet():
    """only the paper TRY_THE_KEYS_FIRST.pdf, from the pictures that are there"""
    import shutil
    import tempfile
    crop, key = (os.path.join(OUT, "pictures", f"try_the_keys_{n}.jpg") for n in ("parts", "noses"))
    d = tempfile.mkdtemp()
    K.sheet(os.path.join(d, "TRY_THE_KEYS_FIRST.pdf"), "Try the keys first: 50 minutes", [
        ("p", "**Only after the police have answered the letter:** two of the four pieces are real parts of the launcher. Print **0_try_the_keys_first_PLA_with_brim** (folder \"ready\", 50 minutes, 20 g) before the first long plate. You need one of the two steel one-way bearings (a heavy ring, 47 mm wide). **Not found? Do not print this and not plate 1: tell us.** Nothing in the house replaces it. Take the brim (the thin rim) off all four pieces."),
        ("n", ["**Key.** Hold the wide nose of a key to the slot on the outside of the bearing. It goes in: use that side. It does not: turn the key round, the narrow nose fits. Neither fits, or there is no slot: stop, send a photo with a ruler.",
               "**Ring.** Key into the pocket from inside, that nose to the middle. Push the bearing in with your thumbs, its slot over the nose. It goes in by hand, the last bit a little harder, and the bearing cannot turn in the ring.",
               "**Plug.** Push it into the hole of the bearing, its rib in the slot. By hand. Hold the ring and turn the plug: one way it slips, the other way it grips."]),
        ("p", "**All three good:** print plate 1. **Too tight:** file the two broad sides of the key or the two sides of the rib, never a nose and never the top of the rib. Still tight: do not print plate 1, send a photo."),
        ("p", "**Write down:** wide or narrow nose. The second bearing is probably the same, try it too."),
        ("img", key, 150, "The same key (red) for both kinds of bearing."), ("img", crop, 90, "What is on the plate.")])
    shutil.copy(os.path.join(d, "TRY_THE_KEYS_FIRST.pdf"), OUT)


def first():
    """Only the first plate (the hand winch) again, after a change of its parts (D70). It is packed on its own, so no other plate moves."""
    nm, mat, brim, _ = SETS["hand"]
    p, = pack([i for i in groups()["hand"] if i.name in FIRST["hand"]], brim, 12, nm, mat)
    fn = os.path.join(OUT, "sets.json")
    allsets = json.load(open(fn))
    res = allsets["hand"][0]
    p.name = res["file"][:-4]
    assert p.with_brim and sorted(n for n, *_ in p.placed) == sorted(res["parts"]), (p.name, res)
    for a in range(len(p.placed)):
        for b in range(a):
            assert p.placed[a][2].min_gap(p.placed[b][2], 12.0) > GAP + 2 * BRIM - 10.5, (p.placed[a][0], p.placed[b][0])
    for _, it, _ in p.placed:
        r = K.print_checks(it)
        assert not r["fails"], (it.name, r["fails"])
    f = K.write_plate(p, OUT)
    sl = K.slice_3mf(f, p.material, "100 %", brim=BRIM)
    assert sl["ok"] and not sl["warnings"], sl
    res.update(time_h=sl["time_h"], grams=sl["grams"])
    with open(fn, "w") as fh:
        json.dump(allsets, fh, indent=1)
    print("written:", f, sl["time_h"], "h", sl["grams"], "g")
    picture(p, os.path.join(OUT, "pictures", p.name + ".jpg"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["first"]:
        sys.exit(first())
    if a[:1] == ["plan"]:
        plan(a[1:] or None)
    elif a[:1] == ["howto"]:
        howto()
    elif a[:1] == ["keys"]:
        try_keys()
    else:
        make(a or None)
