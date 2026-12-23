"""How much bigger may the unknown wiper motor be than the guess before it hits a printed part? Run with manifold3d 3.5.4, from base/."""
import os, sys, numpy as np
os.environ["GRAPPSTAR_BUILD"] = "D51"; sys.dont_write_bytecode = True; sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "cad/parts")]
from tools.params import load_params
P = load_params()
from cad.parts import motor as MO
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
gb = next(p for p in MO.parts(P) if p.name == "motor_gearbox")
g = gb.solid.transform(np.array(gb.place, float)[:3, :4]); print("guessed motor, world box:", np.round(g.bounding_box(), 1)); print({k: v for k, v in P.MOTOR.items() if not isinstance(v, dict)})
J = {j["name"]: j for j in C.ASM["joints"]}
for n, p in C.PART.items():
    if not p["printed"] or p["joint"] or n in ("motor_cover",): continue
    s = C.T(np.array(p["place"], float), C.model(n)); d = g.min_gap(s, 60.0)
    if d < 40: print(f"  room to {n:22s} {d:5.1f} mm")
