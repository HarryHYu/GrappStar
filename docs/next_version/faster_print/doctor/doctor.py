"""What can go wrong on the launcher's big plates and the dart's black plates, read out of the real program's own slices.   python doctor.py [words]   (BAMBU_STUDIO, BAMBU_WORK as in ../make_plates.py)
For every part: when it is whole, how high on how big a foot, its first layer, how far 3 N at the nozzle move its top (beam with the real sections), long flat edges (warping),
grams of support, minutes and grams printed when the plate stops at half time. Writes doctor.json. All CALCULATED."""
import sys, os, re, json, zipfile, tempfile, shutil, collections, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../attack")]
import xml.etree.ElementTree as ET, numpy as np, manifold3d as m3, trimesh
import attack as A; from attack import R, ROOT
RD = "base/print_sets/ready/"; W = "kedge/pack_v38/WAIT_for_the_five_sizes/"
F = sorted(RD + f for f in os.listdir(ROOT + "/" + RD) if f.endswith(".3mf") and "dart" not in f) + ["kedge/pack_v38/OLD_do_not_print/round10_strong_black_parts_PPA-CF.3mf"]
def bend(M, lo, hi, E, dz=1.):
    h = hi[2] - lo[2]; mv = 0
    for z in np.arange(dz / 2, h, dz):
        I = np.zeros((2, 2)); a = 0; c = np.zeros(2)
        for p in M.slice(lo[2] + z).to_polygons():
            p = np.asarray(p); q = np.roll(p, -1, 0); k = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]; a += k.sum() / 2; c += ((p + q) * k[:, None]).sum(0) / 6
            I[0, 0] += ((p[:, 0]**2 + p[:, 0]*q[:, 0] + q[:, 0]**2) * k).sum() / 12; I[1, 1] += ((p[:, 1]**2 + p[:, 1]*q[:, 1] + q[:, 1]**2) * k).sum() / 12; I[0, 1] += ((p[:, 0]*q[:, 1] + 2*p[:, 0]*p[:, 1] + 2*q[:, 0]*q[:, 1] + q[:, 0]*p[:, 1]) * k).sum() / 24
        if a < .5: continue
        c /= a; I[1, 0] = I[0, 1]; I -= a * np.outer(c, c); mv += 3 * (h - z)**2 / (E * max(np.linalg.eigvalsh(I)[0], 1e-3)) * dz
    return mv
def one(f):
    fn = os.path.join(ROOT, f); s = A.inside(f); E = 4300. if "PPA" in s["filament_settings_id"] else 60. if "TPU" in s["filament_settings_id"] else 2500.
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        shutil.copy(fn, d + "/a.3mf"); log = R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, d + "/a.3mf")
        with zipfile.ZipFile(d + "/s.3mf") as z: pl = ET.fromstring(z.read("Metadata/slice_info.config")).find("plate")
        N = {int(o.get("identify_id")): o.get("name") for o in pl.findall("object")}; m = {x.get("key"): x.get("value") for x in pl.findall("metadata")}; one_ = next(iter(N.values())) if len(N) == 1 else None
        tot = int(m["prediction"]) / 60; rem = first = None; lab = None; feat = ""; z = 0; x = y = 0; on = False; last = {}; g = collections.defaultdict(lambda: [0, 0, 0, 0]); half = 0; w1 = {}; w = 0; Z = {}
        rho = float(next((re.split("[:=]", v)[1].split(",")[0] for v in open(d + "/plate_1.gcode", errors="replace") if v.startswith("; filament_density")), 1.24)); k = math.pi * 1.75**2 / 4 / 1000 * rho
        for l in open(d + "/plate_1.gcode", errors="replace"):
            if l.startswith("M73 P") and " R" in l: rem = int(re.search(r"R(\d+)", l)[1]); first = first or rem
            elif l.startswith("; Z_HEIGHT"): z = float(l.split(":")[1]); on = True; Z[z] = first - rem
            elif l.startswith("; FEATURE: "): feat = l[11:].strip()
            elif l.startswith("; LINE_WIDTH: "): w = float(l[14:])
            elif "start printing object, unique label id" in l: lab = int(l.rsplit(":", 1)[1])
            elif l.startswith("; MACHINE_END"): on = False
            elif on and l[:3] in ("G1 ", "G2 ", "G3 "):
                q = dict(re.findall(r"([XYE])(-?\d*\.?\d+)", l.split(";")[0])); nx, ny = float(q.get("X", x)), float(q.get("Y", y)); e = float(q.get("E", 0))
                if e > 0 and (nx, ny) != (x, y):
                    n = one_ or N.get(lab); i = 1 if feat.startswith("Support") else 2 if feat == "Brim" else 0; g[n][i] += e * k
                    if i == 0: last[n] = first - rem
                    if first - rem <= tot / 2: g[n][3] += e * k * (i == 0)
                    if z < .3 and i == 0: w1.setdefault(n, collections.Counter())[round(w, 2)] += math.hypot(nx - x, ny - y)
                x, y = nx, ny
    P = {}; box = [1e9, 1e9, -1e9, -1e9]
    for n, v, t in R.read(fn):
        T = trimesh.Trimesh(v, t, process=True); M = m3.Manifold(m3.Mesh(np.asarray(T.vertices, np.float32), np.asarray(T.faces, np.uint32))); lo, hi = v.min(0), v.max(0); c = M.slice(lo[2] + .1); b = c.bounds(); h = float(hi[2] - lo[2]); D = c.decompose()
        P[n] = dict(whole_min=last.get(n), high=round(h, 1), foot=[round(b[2] - b[0], 1), round(b[3] - b[1], 1)], foot_mm2=round(c.area()), feet=len(D), smallest_foot_mm2=round(min(q.area() for q in D), 1), top_moves_mm=round(float(bend(M, lo, hi, E)), 2) if h > 25 else 0,
                    first_layer_line=max(w1.get(n, {0: 0}), key=lambda q: w1[n][q]) if n in w1 else None, size=[round(float(q)) for q in hi - lo], g=round(g[n][0], 1), support_g=round(g[n][1], 1), g_at_half=round(g[n][3], 1))
    q = lambda t: max([a for a, b in Z.items() if b <= t] or [0])
    return os.path.basename(f), dict(min=round(tot), g=float(m["weight"]), plastic=s["filament_settings_id"].split(" @")[0], brim=s["brim_type"] != "no_brim", warnings=R.messages(log)[0], height_after={t: q(t) for t in (20, 60, 120, 240)}, parts=dict(sorted(P.items(), key=lambda q: q[1]["whole_min"] or 0)))
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    fs = [f for f in F if len(sys.argv) < 2 or any(w in f for w in sys.argv[1:])]; J = H + "/doctor.json"; D = json.load(open(J)) if os.path.exists(J) else {}
    with ProcessPoolExecutor(3) as ex:
        for n, r in ex.map(one, fs):
            D[n] = r; print(f"\n{n}  {r['min']} min {r['g']} g {r['warnings'] or ''} {r['height_after']}")
            for k, p in r["parts"].items(): print(f"   whole {p['whole_min'] or 0:5d}  high {p['high']:6.1f} foot {str(p['foot']):15s} {p['foot_mm2']:6d} mm2 ({p['feet']}, least {p['smallest_foot_mm2']}) top {p['top_moves_mm']:5.2f} line {p['first_layer_line']} g {p['g']:6.1f} half {p['g_at_half']:6.1f} sup {p['support_g']:4.1f}  {k}", flush=True)
    json.dump(D, open(J, "w"), indent=1)
