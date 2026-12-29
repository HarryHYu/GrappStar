"""The red files again, with settings inside, under the same name in fixed/. No shape is changed; parts stay where they were to each other (the whole plate
goes to the middle of the bed). Settings: the dart's from docs/build/START_HERE.md (tree supports from the plate, 8 mm brim on six parts), the classroom's from
testkit/classroom/README.md.      python fixed.py, then python check.py"""
import importlib.util, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "../../../..")); sys.path.insert(0, ROOT + "/base")
from tools import ready_to_print as R          # noqa: E402
q = importlib.util.spec_from_file_location("hand", ROOT + "/docs/next_version/drill_bite/print/make.py"); HAND = importlib.util.module_from_spec(q); q.loader.exec_module(HAND)
V, C = "kedge/pack_v37/", "testkit/classroom/"
SIX = ["frame", "cover_top", "cover_belly", "righting_leg", "drill_leg_?_auger"]
FINE = dict(walls=2, infill=15, brim="plate", brim_mm=3.)
FILES = {V + "3_dart_test_build_PLA.3mf": ("PLA", dict(brim=SIX, supports="tree")),
         V + "2_dart_drills_PLA.3mf": ("PLA", dict(brim="plate")),
         V + "5_dart_real_covers_PETG.3mf": ("PETG", dict(brim="plate", brim_mm=12.)),
         V + "1_dart_fit_test_PLA.3mf": ("PLA", dict(brim="plate", brim_mm=5.)),
         V + "1_dart_fit_test_socket_piece_only_PLA.3mf": ("PLA", {}),
         V + "1_dart_fit_test_soft_pieces_TPU.3mf": ("TPU", {}),
         V + "3_dart_soft_parts_TPU.3mf": ("TPU", {}),
         C + "plate_1_rover.3mf": ("PLA", FINE), C + "plate_2_anchors.3mf": ("PLA", FINE),
         C + "plate_draft_all.3mf": ("PLA", dict(walls=2, infill=5, more={"layer_height": "0.28", "top_shell_layers": "3", "line_width": "0.55"}))}


def centred(f):
    P = R.read(os.path.join(ROOT, f)); a = np.vstack([v for _, v, _ in P]); m = np.r_[128 - (a.min(0) + a.max(0))[:2] / 2, -a[:, 2].min()]
    return [(n, v + m, t) for n, v, t in P]


def one(f):
    plastic, kw = FILES[f]; parts = centred(f)
    if f.endswith("2_dart_drills_PLA.3mf"):          # the two drills alone print their points in under 1 s a layer: the cooling ring of the hand test beside them
        w, s = HAND.ring(); right = max(v[:, 0].max() for _, v, _ in parts); parts.append((HAND.TOWER, w + [right + 26., 128., 0], s))
    out = os.path.join(H, "fixed", os.path.basename(f))
    R.write(out, parts, R.Job(os.path.relpath(out, ROOT), plastic, **kw), R.picture(parts, R.COLOUR[plastic]))
    print(os.path.basename(out))


if __name__ == "__main__":
    os.makedirs(H + "/fixed", exist_ok=True)
    for f in FILES: one(f)
