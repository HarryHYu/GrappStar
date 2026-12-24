"""Would a piece need less support if it stood another way on the plate? Every piece with supports, six ways, each sliced alone in the real program (tree supports, rim 8 mm).   python turned.py   writes turned.json"""
import sys, os, json, re, tempfile, zipfile, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../attack")]
from attack import R, ROOT; import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
FILE = "kedge/pack_v39/3_dart_test_build_PLA.3mf"; h = np.pi / 2; X = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
TURN = {"as now": np.eye(3), "upside down": X(2 * h), "on its back": X(h), "on its front": X(-h), "left end down": Y(-h), "right end down": Y(h)}
def grams(g):
    feat, on, s, top, z = "", False, 0., 0., 0.
    for l in open(g, errors="replace"):
        if l.startswith("; FEATURE"): feat = l[11:].strip()
        elif l.startswith("; Z_HEIGHT"): on = True; z = float(l.split(":")[1])
        elif l.startswith("; MACHINE_END"): on = False
        elif on and l[:3] in ("G1 ", "G2 ", "G3 ") and feat.startswith("Support"):
            e = re.search(r"E(-?\d*\.?\d+)", l)
            if e and float(e[1]) > 0 and re.search("[XY]", l): s += float(e[1]) * 2.405 / 1000 * 1.24; top = z
    return round(s, 2), top
def solo(q):
    n, k = q; v, t = P[n]; w = v @ TURN[k].T; w = w - w.min(0) + [40, 40, 0]
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        a = d + "/a.3mf"; R.write(a, [("p", w, t)], R.Job("x", "PLA", "plate", supports="tree"))
        try: R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, a)
        except RuntimeError: return q, None
        with zipfile.ZipFile(d + "/s.3mf") as z: m = {x.get("key"): x.get("value") for x in ET.fromstring(z.read("Metadata/slice_info.config")).find("plate").findall("metadata")}
        g, top = grams(d + "/plate_1.gcode"); return q, dict(support_g=g, support_up_to_mm=top, minutes=round(int(m["prediction"]) / 60), high_mm=round(float(np.ptp(w[:, 2])), 1))
if __name__ == "__main__":
    P = {n: (v, t) for n, v, t in R.read(ROOT + "/" + FILE)}; O = {}
    with ThreadPoolExecutor(3) as ex:
        for (n, k), r in ex.map(solo, [(n, k) for n in ("frame", "righting_leg", "cover_top", "cover_belly", "hatch", "leg_carrier", "cap_L", "drill_leg_L", "drill_leg_L_auger") for k in TURN]): O.setdefault(n, {})[k] = r
    json.dump(O, open(H + "/turned.json", "w"), indent=1)
    for n, r in O.items(): print(n, {k: (q and (q["support_g"], q["support_up_to_mm"], q["minutes"])) for k, q in r.items()})
