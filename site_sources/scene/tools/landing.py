"""base/tools/system_landing.py with the newest speed of the dart (base/out/d51/physics/d51_physics.json, three springs on the rover).
The same arguments as there; give --out a scratch folder.

    cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -W ignore ../site_sources/scene/tools/landing.py --n 24 --seed 1 --nproc 1 --out DIR --node-path NODE_MODULES"""
import json
import os
import sys

sys.dont_write_bytecode = True
BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "base"))
sys.path.insert(0, BASE)


def newest():
    from spec import params as P
    d = json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))
    P.LAUNCH["flight"]["v_muzzle"] = d["at_34"]["v_muzzle"]
    return d


if __name__ == "__main__":
    d = newest()
    from tools import system_landing as L
    print("speed", d["at_34"]["v_muzzle"], flush=True)
    sys.exit(L.main(sys.argv[1:]))
