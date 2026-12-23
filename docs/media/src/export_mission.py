"""Cuts the motion out of the mission page's data (base/out/system/base/page_data.json, made by base/tools/system_sim.py; not kept in git) into data/mission.npz.
    python export_mission.py [page_data.json] [data folder]"""
import base64, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "base/out/system/base/page_data.json"); out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "data")
d = json.load(open(src)); tr = d["tracks"]; a = lambda s: np.frombuffer(base64.b64decode(s), np.float32); n = len(tr["t"]); D = dict(t=np.array(tr["t"], float))
for j in tr["joints"]: D["j|" + j["name"]] = a(j["v"]) if "v" in j else np.full(1, float(j["c"]), np.float32)
D["p"] = a(d["dart_track"]["p"]).reshape(-1, 3); D["q"] = a(d["dart_track"]["q"]).reshape(-1, 4); D["line"] = a(tr["line"]["p"]).reshape(n, -1, 3)
for k, v in d["states"].items():
    try: D["s|" + k] = np.array(v, float)
    except Exception: pass
D["info"] = np.array(json.dumps(dict(events=d["events"], phases=d["phases"]))); np.savez_compressed(os.path.join(out, "mission.npz"), **D); print(os.path.getsize(os.path.join(out, "mission.npz")))
