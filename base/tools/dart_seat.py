"""Does the dart really lie on the yoke? python -m tools.dart_seat OUT

The collision audit only says that nothing overlaps: a dart that floats 5 mm over its seat would pass it. Here the dart is pushed
a little in every direction from its place on the drawn-home sled. Backward, down and sideways it must meet the yoke at once, upward
it must be free. kedge/launcher_fit.py asks the same of the part launch_carriage, but the half pipe is on launch_carriage_yoke since D54.
It also compares the base's copy of the dart (cad/parts/launch_dart_v37*) with the dart's own files (kedge/out37), when they are there.
Writes OUT/dart_seat.json, exit code 1 on a fault."""
from __future__ import annotations

import json
import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]
KEDGE = os.path.join(os.path.dirname(BASE), "kedge", "out37")
SEAT = "launch_carriage_yoke"
# push in the dart's frame (x to its tail, y left, z up), mm -> must it touch the yoke?
PUSH = {"on its seat": ((0, 0, 0), False), "back 0.1": ((0.1, 0, 0), True), "down 0.1": ((0, 0, -0.1), True), "left 0.4": ((0, 0.4, 0), True),
        "right 0.4": ((0, -0.4, 0), True), "up 1": ((0, 0, 1), False), "up 30": ((0, 0, 30), False)}


def main(argv=None):
    from cad.lib import prim
    from tools.assembly import Assembly
    out = (argv or sys.argv[1:])[0]
    asm = Assembly.load()
    S = dict(cock=0.0, phase="load")
    W = asm.world(S)
    dart, faults, rep = asm.parts["launch_dart"].solid, [], {}
    yoke = asm.posed(SEAT, S, W)
    for name, (v, touch) in PUSH.items():
        vol = (prim.place(dart.translate(v), W["launch_dart"]) ^ yoke).volume()
        ok = (vol > 0.5) == touch and (touch or vol < 1e-3)
        rep[name] = dict(overlap_mm3=round(vol, 2), must_touch=touch, ok=ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name:12s} {vol:8.2f} mm3 in the yoke, {'must touch' if touch else 'must be free'}")
        if not ok:
            faults.append(name)
    fn = os.path.join(KEDGE, "mass_props.json")
    if os.path.exists(fn):
        m = float(json.load(open(fn))["totals"]["folded"]["mass_g"])
        want = 1000.0 * asm.P.DART["mass_kg"]
        rep["mass"] = dict(dart_files_g=m, params_g=want)
        print(f"  dart: {m:.1f} g in its own files, {want:.1f} g in params")
        if abs(m - want) > 2.0:
            faults.append(f"the dart weighs {m:.1f} g now, params DART says {want:.1f}: run the physics again")
    rep["faults"] = faults
    with open(os.path.join(out, "dart_seat.json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    print("SEAT OK" if not faults else "SEAT FAULT: " + ", ".join(faults))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
