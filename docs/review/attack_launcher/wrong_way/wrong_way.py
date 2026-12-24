#!/usr/bin/env python3
"""Launcher by hand (BOOK_1): which parts also go in the wrong way round, or in the place of another part? MEASURED in the drawing, nothing printed.

    cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python ../docs/review/attack_launcher/wrong_way/wrong_way.py        writes wrong_way.json, about 2 minutes

Every part is turned in all 24 square ways at its own place (or at the place of its look alike), its shaft or its face kept in line, moved up to 1 mm, and what is left is the
overlap with all its neighbours in mm3. A soft guess: up to 3 mm3 a hand pushes in, over 20 it stops. "way in" is NOT tried here, only whether it can sit there."""
import itertools
import json
import os
import sys

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "base"))
from cad.lib import prim, tf  # noqa: E402
from tools import stages as S  # noqa: E402

OFF = ("motor_", "launch_spring", "launch_line", "winch_line", "launch_dart", "frame_pcb", "frame_perf", "frame_fuse", "frame_ebay", "base_jetson", "winch_idler", "winch_bracket", "drum_", "winch_gear",
       "winch_sw", "launch_sw")            # not in BOOK_1

# (words, part that is tried, place it goes to, frame: "rail" or "world", point it is turned about: "own" middle or a shaft, parts that are not there yet)
JOBS = [
    ("LEFT side plate in the place of the right one", "launch_side_l", "launch_side_r", "world", "box", ()),
    ("RIGHT side plate in the place of the left one", "launch_side_r", "launch_side_l", "world", "box", ()),
    ("ring with a nose where the plain ring belongs", "launch_spacer_drive", "launch_spacer_big", "world", "box", ()),
    ("plain ring where the ring with a nose belongs", "launch_spacer_big", "launch_spacer_drive", "world", "box", ()),
    ("ring with a nose, turned", "launch_spacer_drive", "launch_spacer_drive", "world", "box", ()),
    ("big gear, turned", "launch_big_gear", "launch_big_gear", "world", "box", ("launch_backstop", "launch_key_backstop")),
    ("drive gear, turned", "launch_drive_gear", "launch_drive_gear", "world", "box", ("launch_sprag", "launch_key_sprag")),
    ("gear axle, turned", "launch_gear_stub", "launch_gear_stub", "world", "box", ("launch_backstop",)),
    ("sled, turned", "launch_carriage", "launch_carriage", "rail", "box", ("launch_carriage_yoke",)),
    ("yoke on the sled, turned", "launch_carriage_yoke", "launch_carriage_yoke", "rail", "box", ("launch_bumper_l", "launch_bumper_r", "launch_pin_yoke_l", "launch_pin_yoke_r")),
    ("bumper, turned", "launch_bumper_l", "launch_bumper_l", "rail", "box", ()),
    ("spring pin at the front of the rail, turned", "launch_pin_gate_l", "launch_pin_gate_l", "rail", "box", ()),
    ("spring pin in the yoke, turned", "launch_pin_yoke_l", "launch_pin_yoke_l", "rail", "box", ()),
    ("rear rail, turned", "launch_rail_rear", "launch_rail_rear", "rail", "box", ("winch_frame",)),
    ("front rail, turned", "launch_rail_front", "launch_rail_front", "rail", "box", ("launch_bumper_l", "launch_bumper_r")),
    ("winch frame on the rail, turned", "winch_frame", "winch_frame", "rail", "box", ("winch_shaft", "winch_drum", "winch_collar", "winch_bushing", "winch_finger_drum", "winch_finger_collar")),
    ("round bearing plate, turned", "winch_bushing", "winch_bushing", "rail", "box", ()),
    ("drum, turned", "winch_drum", "winch_drum", "rail", "box", ()),
    ("collar, turned", "winch_collar", "winch_collar", "rail", "box", ()),
    ("square block, turned", "launch_winch_key_l", "launch_winch_key_l", "rail", "box", ()),
    ("soft finger of the drum, turned", "winch_finger_drum", "winch_finger_drum", "rail", "box", ()),
    ("small deck tile, turned", "frame_deck_2", "frame_deck_2", "world", "box", ()),
    ("big deck tile, turned", "frame_deck_1", "frame_deck_1", "world", "box", ()),
]
mid = lambda m: (np.array(m.bounding_box()[:3]) + np.array(m.bounding_box()[3:])) / 2
size = lambda m: np.array(m.bounding_box()[3:]) - np.array(m.bounding_box()[:3])


def turns():
    out = []
    for p in itertools.permutations(range(3)):
        for s in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for i, (a, b) in enumerate(zip(p, s)):
                R[i, a] = b
            if np.linalg.det(R) > 0:
                out.append(R)
    return sorted(out, key=lambda R: -np.trace(R))


def say(R):
    if np.allclose(R, np.eye(3)):
        return "as drawn"
    c = (np.trace(R) - 1) / 2
    a = np.degrees(np.arccos(np.clip(c, -1, 1)))
    if a > 179:
        ax = "xyz"[int(np.argmax(np.diag(R)))] if np.isclose(np.max(np.diag(R)), 1) else "a corner"
    else:
        v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        ax = ("-" if v[np.argmax(abs(v))] < 0 else "") + "xyz"[int(np.argmax(abs(v)))] if (abs(v) > 1e-6).sum() == 1 else "a corner"
    return f"{a:.0f} deg about {ax}"


def turned(m, R):
    M = np.eye(4)
    M[:3, :3] = R
    return prim.place(m, M)


def best(w, goal, nb, lim=1.0):
    """smallest overlap when the box of w is lined up with the box of goal (middle or either side on every axis), then moved by up to lim"""
    c, d = mid(goal), size(goal) - size(w)
    w = w.translate(tuple(-mid(w)))
    starts = {tuple(np.round(c + np.array(al) * d / 2, 3)) for al in itertools.product((-1, 0, 1), repeat=3)} if np.abs(d).max() > 0.02 else {tuple(c)}
    r = (1e9, None)
    for s in starts:
        v = (w.translate(s) ^ nb).volume()
        if v < r[0]:
            r = (v, np.array(s))
    c0, st = r[1], 0.5
    while st > 0.05 and r[0] > 0.01:
        for k in np.vstack([np.eye(3), -np.eye(3)]) * st:
            q = r[1] + k
            if np.abs(q - c0).max() <= lim and (v := (w.translate(tuple(q)) ^ nb).volume()) < r[0] - 1e-3:
                r = (v, q)
                break
        else:
            st /= 2
    return r[0]


def main():
    P = S._P()
    A = S.asm(P)
    W = A.world({})
    from cad.parts import launch_d54 as L
    U = {"world": np.eye(4), "rail": tf.Ry(L.pitch(P))}
    body = {f: {n: prim.place(p.solid, tf.mul(U[f], W[n])) for n, p in A.parts.items() if not n.startswith(OFF)} for f in U}
    out = {}
    for words, part, place, fr, _, gone in JOBS:
        B = body[fr]
        goal = B[place]
        lo, hi = np.array(goal.bounding_box()[:3]) - 40, np.array(goal.bounding_box()[3:]) + 40
        near = [n for n, q in B.items() if n not in (part, place, *gone) and (np.array(q.bounding_box()[:3]) < hi).all() and (np.array(q.bounding_box()[3:]) > lo).all()]
        if part != place:
            near = [n for n in near if n != part]
        nb = prim.union([B[n] for n in near])
        rows = []
        for R in turns():
            w = turned(B[part], R)
            if np.abs(size(w) - size(goal)).max() > 12:
                continue
            rows.append((round(float(best(w, goal, nb)), 1), say(R)))
        same = next((v for v, t in rows if t == "as drawn"), None)
        wrong = sorted((v, t) for v, t in rows if t != "as drawn" or part != place)
        out[words] = dict(as_drawn=same if part == place else round(float((goal ^ nb).volume()), 1), wrong=wrong[:4])
        print(f"{words:52s} right {out[words]['as_drawn']}   wrong: " + "; ".join(f"{v:g} ({t})" for v, t in wrong[:4]), flush=True)
    json.dump(out, open(H + "/wrong_way.json", "w"), indent=1)


if __name__ == "__main__":
    main()
