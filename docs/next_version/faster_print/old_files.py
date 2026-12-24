"""Gives the older print files their settings and leaves their shapes alone, letter for letter.   python old_files.py make|check [words]      (BAMBU_STUDIO, BAMBU_WORK as in make_plates.py)
make: the text of every vertex and triangle is carried over unread from the old file into the new one; a hash of that text before and after must be the same. A plate that sits in
the corner of the bed is moved to the middle by its placing line only. check: the real Bambu Studio slices every file as it is; minutes and grams are compared with its paper."""
import sys, os, re, json, hashlib, zipfile, tempfile; from dataclasses import replace
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "attack")]
import attack as A; from attack import R, ROOT
import numpy as np
K, V, S, ST, W = "kedge/pack_v38/", "kedge/pack_v39/", "base/print_sets/", "base/stages/", "kedge/pack_v38/WAIT_for_the_five_sizes/"
J = R.Job; T, TB = "tree", "tree, no bridges"
# job, minutes and grams its paper names (KEDGE_round10_what_is_in_each_file, the building guide, the file's own sheet)
L = [(J(K + "1_dart_fit_test_PLA.3mf", "PLA", None, T, centre=True), 210, 68), (J(K + "1_dart_fit_test_socket_piece_only_PLA.3mf", "PLA", centre=True), 5, 1), (J(K + "1_dart_fit_test_soft_pieces_TPU.3mf", "TPU", centre=True), 15, 3),
     (J(K + "3_dart_soft_parts_TPU.3mf", "TPU", centre=True), 35, 7), (J(K + "3_dart_test_build_PLA.3mf", "PLA", R.SIX, T), 560, 145),
     (J(W + "round10_drills_PLA.3mf", "PLA", "plate", TB, brim_mm=5., centre=True), 60, 14), (J(K + "OLD_do_not_print/round10_strong_black_parts_PPA-CF.3mf", "PPA-CF", ["frame", "righting_leg"], TB), 395, 98), (J(W + "round10_covers_PETG.3mf", "PETG", ["cover_*"], TB, centre=True), 95, 16),
     # class pack: 20 percent inside on purpose, its sheet says so. Sled clamp: 10 percent. The rest is solid
     *[(J(f"docs/classpack/print/plate_{n}.3mf", "PLA", walls=6, infill=20), mi, g) for n, mi, g in (("one_kit", 155, 70), ("class_1", 470, 217), ("class_2", 285, 133))], (J("testkit/sled/sled_clamp_PLA.3mf", "PLA", infill=10, more={"layer_height": "0.28"}), 170, 114),
     # round 11: the fit test has the same shapes as round 10, the test build has new ones. The five pins: settings from docs/report/paper/PLAN.md, day 1
     (J(V + "1_dart_fit_test_PLA.3mf", "PLA", None, T, centre=True), 210, 68), (J(V + "1_dart_fit_test_socket_piece_only_PLA.3mf", "PLA", centre=True), 5, 1), (J(V + "1_dart_fit_test_soft_pieces_TPU.3mf", "TPU", centre=True), 15, 3), (J(V + "3_dart_test_build_PLA.3mf", "PLA", R.SIX, T), None, None),
     (J("docs/report/paper/experiment/pins/ALL_FIVE_PINS_plate_PLA.3mf", "PLA", "plate", T, centre=True, brim_mm=4., walls=6, more={"support_threshold_angle": "35"}), 240, 107),
     (J("docs/report/after_the_drill_test/three_drill_ends_PLA.3mf", "PLA", "plate"), 84, 21), (J("docs/review/attack_wiring/plug_key/on_key_x3_PLA.3mf", "PLA", "plate", T, brim_mm=5., more={"layer_height": "0.12"}), None, 1.5)]
def stages():
    """plastic, brim, time and weight of the step files, read from their table in the building guide"""
    t = open(ROOT + "/docs/build/GrappStar_Build_Guide.md", encoding="utf-8").read(); o = []
    for d in sorted(q for q in os.listdir(ROOT + "/base/stages") if os.path.isdir(f"{ROOT}/base/stages/{q}")):
        for f in sorted(q for q in os.listdir(f"{ROOT}/base/stages/{d}") if q.endswith(".3mf") and q != "measuring_card.3mf"):
            m = re.search(r"`" + re.escape(f) + r"`\s*\|\s*(PLA|TPU|PPA-CF)(,\sbrim\s5\smm)?\s*\|\s*(?:(\d+)\sh\s?)?(?:(\d+)(?:\smin)?)?\s*\|\s*(\d+)\sg", t); assert m, f
            o.append((J(f"{ST}{d}/{f}", m[1], "plate" if m[2] else None, brim_mm=5.), int(m[3] or 0) * 60 + int(m[4] or 0), int(m[5])))
    return o
def jobs(): return L + stages() + [(j, None, None) for j in R.TABLE if j.file.startswith(S) and not j.only]
OBJ = re.compile(r'<object id="(\d+)"([^>]*)>\s*<mesh>\s*(<vertices>.*?</vertices>)\s*(<triangles>.*?</triangles>)\s*</mesh>\s*</object>', re.S); ITEM = re.compile(r'<item ([^>]*?)/?>')
def texts(fn):
    """[(name, text of the vertices, text of the triangles, placing)] of every part, as it stands in the file"""
    with zipfile.ZipFile(fn) as z:
        one = {}; subs = [n for n in z.namelist() if n.startswith("3D/Objects/")]; main = z.read("3D/3dmodel.model").decode()
        for n in subs or ["3D/3dmodel.model"]:
            for m in OBJ.finditer(z.read(n).decode()): one[("/" + n if subs else "", m[1])] = m[3], m[4]
        up = {m[1]: (m[2], m[3]) for m in re.finditer(r'<object id="(\d+)".*?p:path="([^"]+)" objectid="(\d+)"', main, re.S)} if subs else {}; o = []
        for (n, _, _), it in zip(R.read(fn), ITEM.findall(main)):
            i = re.search(r'objectid="(\d+)"', it)[1]; tf = re.search(r'transform="([^"]+)"', it); o.append((n, *one[up[i] if subs else ("", i)], tf[1] if tf else "1 0 0 0 1 0 0 0 1 0 0 0"))
        assert len(o) == len(ITEM.findall(main)); return o
mark = lambda q: hashlib.sha256("\0".join(n + a + b for n, a, b, _ in q).encode()).hexdigest()
def make(job):
    fn = os.path.join(ROOT, job.file); old = texts(fn); P = R.read(fn); lo, hi = np.min([v.min(0) for _, v, _ in P], 0), np.max([v.max(0) for _, v, _ in P], 0)
    if A.inside(job.file): return
    s = np.array([128, 128, 0]) - (lo + hi) / 2 * [1, 1, 0] if job.centre else np.zeros(3); assert len({n for n, *_ in P}) == len(P)
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        a = d + "/a.3mf"; R.write(a, [(n, v + s, t) for n, v, t in P], job, R.picture([(n, v + s, t) for n, v, t in P], R.COLOUR[job.plastic]))
        with zipfile.ZipFile(a) as z: F = {n: z.read(n) for n in z.namelist()}
        for k, (n, v, t, tf) in enumerate(old):          # the old text in, and the old placing (moved for a plate in the corner)
            f = f"3D/Objects/object_{k + 1}.model"; F[f] = re.sub(r"<vertices>.*</triangles>", lambda m: v + "\n" + t, F[f].decode(), flags=re.S).encode()
            q = tf.split(); q[9:] = [repr(round(float(x) + float(y), 6)) if y else x for x, y in zip(q[9:], s)]; m = F["3D/3dmodel.model"].decode()
            F["3D/3dmodel.model"] = re.sub(rf'(<item objectid="{2 * k + 2}"[^>]*transform=")[^"]*', lambda h: h[1] + " ".join(q), m).encode()
        R.save(a, F); assert mark(texts(a)) == mark(old), "the shapes changed"; assert R.same_place([(n, v + s, t) for n, v, t in P], R.read(a)) < 1e-5
        data = open(a, "rb").read()
    open(fn, "wb").write(data)
def look(q):
    """the project's own strict check: opened by the real program as it is, every part solid, brims whole and touching nobody, supports only where asked, inside the bed"""
    job, mi, g = q; job = replace(job, out=os.path.dirname(job.file), centre=False)
    try: r = R.check(job)
    except (RuntimeError, AssertionError) as e: return job.file, {}, ["STOPPED " + str(e)[-300:]], []
    n = []
    if mi and abs(r["time_h"] * 60 - mi) > max(6, .1 * mi): n.append(f"paper {mi} min")
    if g and abs(r["grams"] - g) > max(1.5, .1 * g): n.append(f"paper {g} g")
    return job.file, r, r["bad"], n + r["notes"]
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    Q = [q for q in jobs() if len(sys.argv) < 3 or any(w in q[0].file for w in sys.argv[2:])]
    with ProcessPoolExecutor(4) as ex:
        if sys.argv[1] == "make": list(ex.map(make, [q[0] for q in Q])); print(len(Q), "files, every shape the same text as before")
        else:
            fn = H + "/old_files.json"; D = json.load(open(fn)) if os.path.exists(fn) else {}
            for f, r, bad, note in ex.map(look, Q):
                D[f] = dict(min=round(r.get("time_h", 0) * 60), g=round(r.get("grams", 0), 1), bad=bad, notes=note); print(f"{D[f]['min']:5d} min {D[f]['g']:6.1f} g  {'NOT OK' if bad else 'ok    '} {f}", "| " + "; ".join(bad) if bad else "", "| " + "; ".join(note) if note else "", flush=True)
            json.dump(D, open(fn, "w"), indent=1, sort_keys=True)
