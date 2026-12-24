"""ONE part of the launcher by hand prints fat, its neighbour is right: which joints of BOOK_1 bind? d = 0.15 and 0.30 mm on every side of its outline (0.3 and 0.6 across). Heights stay right.
The part is grown layer by layer as it lies on the printer, put into the machine and overlapped with its neighbour; the hand may shift it by up to d in each direction.
Gears are left out: turned teeth are not the overlap of one place. Steel bearing: no print, so by the drawn gap of 0.15.
   cd GrappStar; kedge/.venv/bin/python -B docs/review/attack_launcher/evidence/one_tight.py          (a few minutes)"""
import itertools, sys, concurrent.futures as cf
from common import *
PAIRS = [("winch_bushing", "winch_frame"), ("winch_shaft", "winch_bushing"), ("winch_shaft", "winch_frame"), ("winch_shaft", "winch_drum"), ("launch_gear_stub", "launch_side_r"), ("launch_gear_stub", "launch_side_l"), ("launch_sleeve", "launch_side_r"),
         ("launch_winch_key_r", "winch_frame"), ("launch_winch_key_r", "launch_rail_rear"), ("launch_carriage", "launch_rail_front"), ("launch_carriage_yoke", "launch_carriage"), ("launch_rail_rear", "launch_side_r"), ("launch_rail_front", "launch_side_r"),
         ("launch_pin_yoke_l", "launch_carriage_yoke"), ("launch_pin_gate_l", "launch_rail_front"), ("frame_deck_1", "frame_deck_2"), ("launch_side_l", "frame_deck_1"), ("launch_side_r", "frame_deck_1"), ("launch_side_r", "frame_deck_2")]
def place(n, s): return T(np.array(PART[n]["place"]), s)
def job(q):
    n, b, d = q; o = place(b, model(b, 0)); f0 = place(n, model(n, 0)); bb = o.bounding_box(); f = place(n, model(n, d, 1.0)); base = (f0 ^ o).volume()
    mv = [np.array(m) * d for m in itertools.product((-1, 0, 1), repeat=3)]
    near = Manifold.cube(tuple(bb[i + 3] - bb[i] + 4 for i in range(3))).translate(tuple(bb[i] - 2 for i in range(3))); f = f ^ near
    return n, b, d, min((f.translate(tuple(map(float, m))) ^ o).volume() for m in mv) - base, base
if __name__ == "__main__":
    print("fat part -> neighbour: overlap in mm3 that no small shift takes away, at 0.15 / 0.30 a side (under 1: goes together)", flush=True); r = {}
    with cf.ProcessPoolExecutor(4) as ex:
        for f in cf.as_completed([ex.submit(job, (a, b, d)) for p in PAIRS for a, b in (p, p[::-1]) for d in (.15, .30)]):
            n, b, d, v, base = f.result(); r.setdefault((n, b), {})[d] = v
            if len(r[n, b]) == 2: print(f"{n:22s} -> {b:22s} {max(0, r[n, b][.15]):8.1f} {max(0, r[n, b][.30]):8.1f}" + (f"   (drawn overlap {base:.0f}: pressed or screwed)" if base > 1 else ""), flush=True)
