"""Puts the mission with today's springs (site_sources/scene/tools/data/mission.json.gz: 14.78 J, about 7.3 m/s, 4.6 m; made by
site_sources/scene/tools/mission.py) into the finished mission page base/out/system/sim.html. Only the movement and its words
change, the parts stay.      python base/tools/mission_page_springs.py

tools.system_sim still flies its page from base/out/system/landing/pick_d51.json, a landing found with the older, stronger
springs. After that program has run, start this one again, or let tools.system_landing find a new landing first."""
import base64
import gzip
import json
import os
import re

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(BASE, "out", "system", "sim.html")
DATA = os.path.join(BASE, "..", "site_sources", "scene", "tools", "data", "mission.json.gz")


def main():
    s = open(PAGE, encoding="utf8").read(); m = re.search(r"window\.CAD_DATA\s*=\s*", s); D, end = json.JSONDecoder().raw_decode(s, m.end()); N = json.load(gzip.open(DATA))
    f32 = lambda t: np.frombuffer(base64.b64decode(t), np.float32); old = {j["name"]: j for j in D["tracks"]["joints"]}; e = N["events"]; T = np.array(N["tracks"]["t"]); at = lambda v, t: float(np.interp(t, T, v))
    for j in N["tracks"]["joints"]:                                       # the joints keep their places, only their movement is new
        o = old[j["name"]]; [o.pop(k, None) for k in ("v", "c", "f64")]; o.update({k: j[k] for k in ("v", "c", "f64") if k in j})
        want = dict(dart_auger_L=-1, dart_auger_R=1).get(j["name"])       # the stored course turns the drills as for an older dart: docs/media/src/check_drill_hand.py
        if want and (at(f32(j["v"]), e["anchored"]) - at(f32(j["v"]), e["drills0"])) * want < 0: o["v"] = base64.b64encode((-f32(j["v"])).tobytes()).decode()
    assert len(old) == len(N["tracks"]["joints"])
    D["tracks"].update({k: N["tracks"][k] for k in ("n", "t", "line")}); p = f32(N["dart_track"]["p"]).reshape(-1, 3); x = lambda t: at(p[:, 0], t)
    for k in ("phases", "states", "dart_track", "events"): D[k] = N[k]
    D["moves"] = [q["move"] for q in N["marks"]["moves"]]; D["marks"].update(range_m=round((x(e["impact"]) - x(e["sep"])) / 1000, 2), impact_m=round(x(e["impact"]) / 1000, 3), rest_m=round(x(e["anchored"]) / 1000, 3))
    D["box_track"][1][0] = round(float(p[:, 0].max()) + 200, 2)
    open(PAGE, "w", encoding="utf8").write(s[:m.end()] + json.dumps(D, separators=(",", ":")).replace("</", "<\\/") + s[end:]); print(D["marks"], D["moves"], os.path.getsize(PAGE))


if __name__ == "__main__":
    main()
