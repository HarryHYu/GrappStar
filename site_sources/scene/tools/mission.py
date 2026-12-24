"""The course of the whole mission (joints, dart, rope) for the film scene, out of base/tools/system_sim.py, without its page and
without its long clearance checks. The landing is one of the D51 search's runs in which the dart ends on its back, so that the
leg has to turn it over (3 of 24 in the search with the corrected springs; mostly one drill arm rolls it upright).

    cd base; ../kedge/.venv/bin/python -W ignore ../site_sources/scene/tools/mission.py WORK PICK.json OUT.json"""
import json
import os
import sys

sys.dont_write_bytecode = True
BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "base"))
sys.path.insert(0, BASE)


def main(work, pick, out):
    from landing import newest                                        # the speed out of the newest physics
    newest()
    os.environ["SYSTEM_PICK"] = os.path.abspath(pick)
    from tools import system_sim as S
    M, B, D, line, ts, gt, bs = S.build(work, False, 0.05)
    S.encode_mesh = lambda *a: None                                  # the shapes come from export.py
    enc = S.encode(M, B, D, line, ts, gt, bs)
    for i in range(len(M.phases) - 1):
        M.phases[i]["t1"] = M.phases[i + 1]["t0"]
    M.phases[-1]["t1"] = round(float(ts[-1]), 4)
    data = dict(tracks=enc["tracks"], phases=M.phases, states=enc["states"], dart_track=enc["dart_track"], ground_z=S.GROUND_BASE_Z,
                marks=dict(rail_y=B.n["Y0"] + B.g["y_line"], moves=M.sim.summary["moves"], pick=M.pick["inputs"]),
                events={k: round(float(v), 4) for k, v in M.events.items()})
    json.dump(data, open(out, "w"), separators=(",", ":"))
    print(out, os.path.getsize(out), data["marks"], data["events"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
