"""One landing of the D51 search in which the dart comes to rest on its back and the leg turns it over (tools/mission.py films it).

    cd base; ../kedge/.venv/bin/python -W ignore ../site_sources/scene/tools/pick_leg.py SEARCH.json RUN_ID OUT_DIR NODE_MODULES

The search is base/tools/system_landing.py (its own output folder, not base/out). Same steps as its last part, for a run of choice."""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "base"))
sys.path.insert(0, BASE)


def main(search, run, out, nodes):
    from tools import system_landing as L
    from tools.system_sim import Base
    import numpy as np
    d = json.load(open(search))
    r = next(x for x in d["runs"] if x["id"] == int(run))
    B = Base(os.path.abspath(os.path.join(os.path.dirname(search), "..")), False, print)
    job = L.DM.sim_job()
    cgx = job["D"]["hull"]["cgX"] / 1000.0
    geom, cloud = L.Geom(B, cgx), L.DM.dart_cloud()
    c = L.Case(geom, r["inputs"], cloud, float(B.peel))
    sim = os.path.abspath(os.path.join(out, "sim_pick_leg.json"))
    dj = dict(job, out=sim, seed=0, init=c.sim_init(cgx, geom.reel), dump=True, dtFine=0.002, tFine=3.0, dtCoarse=0.01)
    subprocess.run(["node", os.path.join(L.MOTION, "sim_dump.mjs"), json.dumps(dj)], check=True, env=dict(os.environ, NODE_PATH=nodes), cwd=out)
    p = os.path.join(out, "pick_leg.json")
    json.dump(dict(inputs=r["inputs"], search=search, search_id=r["id"], v_muzzle=d["v_muzzle"], peel_n=d["peel_n"], rail_deg=B.pitch, slide_m=geom.slide,
                   cg_d=c.cg_d.tolist(), reel_world=geom.reel.tolist(), t_flight=c.t_fl, rows=np.round(c.rows[::5].tolist() + [c.rows[-1].tolist()], 7).tolist(),
                   summary=c.summary(), sim=os.path.relpath(sim, L.ROOT), job=job), open(p, "w"))
    t = json.load(open(sim))
    print(p, {k: (v if len(str(v)) < 900 else type(v).__name__) for k, v in t.items()} if isinstance(t, dict) else len(t))


if __name__ == "__main__":
    main(*sys.argv[1:5])
