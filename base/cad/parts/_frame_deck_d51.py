"""The deck of the D51 build (D55): two 8 mm tiles with everything printed on them that saves screws. Every module says what it
needs with deck_extra(P) -> dict (WORLD coordinates):

    add     solids standing on the deck (bridges over the launcher's feet, low ridges round the feet, the Jetson's rim)
    cut     solids taken out afterwards
    bolts   (x, y) where a bolt into the rover plate is wanted (close to the feet that pull)
    taps    (x, y) of holes an M3 x 8 goes straight into (2.6)

deck_holes(P) -> (x, y) keeps its meaning: an M3 insert there. The seam runs where nothing stands. (Frame's private helper; the
older builds keep their deck in frame.py.)"""
from __future__ import annotations

import math

import numpy as np
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union

from cad.lib import Part, prim, tf, fits, fasteners as FF
from . import _frame_util as U
from . import _frame_others as OTH

CORNER = 10.0                     # a rover bolt this far in from each corner
TAIL = 8.0                        # the seam's dovetails reach this far into tile 1
SEAM_GAP = 0.25                   # between the two tiles, on every flank of the dovetails (D68: 0.15 was the tightest fit of all printed parts)
LAYER = 0.2
RELIEF = (0.30, 0.15)             # the first and the second layer end this far inside the edge: a squashed first layer cannot jam the dovetails (D68)


def extras(P):
    """Everything the modules want on the deck, in the deck's frame (its top is z = 0)."""
    asm = OTH.load_others(P)
    out = dict(add=[], cut=[], bolts=[], taps=[])
    D = tf.T(0, 0, -float(P.LAYOUT["deck_top_z"]))
    for nm, m in (asm.modules.items() if asm is not None else ()):
        if hasattr(m, "deck_extra"):
            e = m.deck_extra(P)
            out["add"] += [prim.place(s, D) for s in e.get("add", [])]
            out["cut"] += [prim.place(s, D) for s in e.get("cut", [])]
            for k in ("bolts", "taps"):
                out[k] += [tuple(map(float, q)) for q in e.get(k, [])]
    return out


def _foot(s, z=0.5):
    return [Polygon(np.asarray(r)).buffer(0) for r in s.slice(z).to_polygons() if len(r) > 2]


def seam_at(y0, y1, spans, bed=240.0):
    """The seam's y: as far as possible from everything that stands or is screwed near it, both tiles on the bed."""
    best = (-1e9, None)
    for c in np.arange(y1 - bed + TAIL, y0 + bed + 0.01, 0.5):
        room = min([max(a - c, (c - TAIL) - b) for a, b in spans] + [50.0])
        if room > best[0] + 1e-9:
            best = (room, float(c))
    return best[1], best[0]


def deck(P, C, info):
    """Parts frame_deck_1 (the big tile, motor side) and frame_deck_2. Fills info (deck_rect, rover_holes, deck_pieces ...)."""
    fw = C["fw"]
    t = fw["deck_t"]
    fp = P.LAYOUT["footprint"]
    (x0, x1), (y0, y1) = fp["x"], fp["y"]
    info["deck_rect"] = (x0, x1, y0, y1)
    ex = extras(P)
    ins = list(info["deck_holes"])
    taps = ex["taps"] + list(info.get("deck_taps", []))
    corners = [(x0 + CORNER, y0 + CORNER), (x0 + CORNER, y1 - CORNER), (x1 - CORNER, y0 + CORNER)]      # the fourth is under the launcher
    rover = corners + ex["bolts"]
    stand = [pg for s in ex["add"] for pg in _foot(s)]
    # feet of the parts and everything printed on: no rover bolt within its head's reach, no seam
    feet = info["others_foot"] + stand
    for (x, y) in rover:
        if any(pg.buffer(3.6).contains(Point(x, y)) for pg in stand) or any(math.hypot(x - a, y - b) < 9.0 for a, b in ins + taps):
            info["warnings"].append(f"rover bolt ({x:.1f}, {y:.1f}) sits under something on the deck")
        if any(pg.buffer(3.6).contains(Point(x, y)) for pg in info["others_foot"]):
            info["warnings"].append(f"rover bolt ({x:.1f}, {y:.1f}) sits under a foot")
    spans = [(pg.bounds[1], pg.bounds[3]) for pg in stand] + [(y - 6.0, y + 6.0) for _, y in ins + taps + rover]
    c, room = seam_at(y0, y1, spans)
    if room < 2.0:
        info["warnings"].append(f"deck seam y {c:.1f}: only {room:.1f} mm to the next thing on the deck")
    seams = [dict(axis="y", c=c, n=3)]
    info["deck_seams"] = seams
    outline = sbox(x0, y0, x1, y1).buffer(-fw["deck_corner_r"]).buffer(fw["deck_corner_r"], 16)
    pieces = sorted(U.split_plate(outline, t, seams, tol=SEAM_GAP), key=lambda g: g.bounds[1])
    ok, parts = set(), []
    for k, pc in enumerate(pieces):
        s = [prim.extrude(prim.shapely_cs(pc), t, z=-t)]
        for a in ex["add"]:
            pg = unary_union(_foot(a))
            part = pc.intersection(pg).area / pg.area
            if part > 0.95:
                s.append(a ^ prim.extrude(prim.shapely_cs(pc), 200.0, z=-t))              # trimmed at the deck's round corner
            elif part > 0.01:
                info["warnings"].append(f"something printed on the deck crosses the seam or the edge at {pg.bounds}")
        cuts = list(ex["cut"])
        for (x, y) in ins:
            if pc.buffer(-4.0).contains(Point(x, y)):
                ok.add((round(x, 2), round(y, 2)))
                cuts += [U.insert_hole(x, y, 0.0), U.clear_hole(x, y, -t - 1, -1.0)]          # a longer screw goes on through
        for (x, y) in taps:
            if pc.buffer(-4.0).contains(Point(x, y)):
                ok.add((round(x, 2), round(y, 2)))
                cuts.append(FF.m3_tap(t + 1.0).translate((x, y, 0.0)))
        nr = 0
        for (x, y) in rover:
            if pc.contains(Point(x, y)):
                nr += 1
                cuts.append(U.clear_hole(x, y, -t - 1, 1, head_top=0.01, head_h=5.0))
        for i, d in enumerate(RELIEF):                                      # the lowest layers end a little earlier, all round the tile
            edge = pc.buffer(1.0, join_style=2).difference(pc.buffer(-d, join_style=2))
            z0, z1 = -t + LAYER * i - (0.1 if i == 0 else 0.0), -t + LAYER * (i + 1)
            cuts.append(prim.extrude(prim.shapely_cs(edge), z1 - z0, z=z0))
        sol = prim.diff(prim.union(s), cuts)
        parts.append(Part(f"frame_deck_{k + 1}", sol, "PLA", print_tf=U.print_flat(sol), color="#80888f", infill=1.0,
                          notes=("deck, motor side" if k == 0 else "deck, left side") + f": {nr} holes for M3 bolts into the rover (it is its own drill "
                          "template); the bridges on it hold the launcher's feet down, the low ridges place the other parts"))
    for (x, y) in ins + taps:
        if (round(x, 2), round(y, 2)) not in ok:
            info["warnings"].append(f"deck hole ({x:.1f}, {y:.1f}) is on the seam or off the deck")
    info["rover_holes"] = [(round(x, 1), round(y, 1)) for x, y in rover]
    info["deck_pieces"] = len(pieces)
    info["deck_taps_all"] = taps
    return parts
