"""What front edge comes out of the printer?  Slices the scoop with the real Bambu Studio and reads the plastic back out of the print path.
BAMBU_HOME=... python slice_edge.py [job ...]     jobs: size:drawn edge:wall method   e.g. .8125:.5:classic"""
import os, sys, re, json, zipfile, tempfile, shutil; import numpy as np
from shapely.geometry import LineString, Point; from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path[:0] = [H, H + "/../one_scoop", R + "/base"]; sys.dont_write_bytecode = True
from scoop_cad import *; from tools import ready_to_print as T
def slice_(name, m, walls, more, d):
    c = (m.bounds[0] + m.bounds[1]) / 2; m = m.copy(); m.apply_translation([128 - c[0], 128 - c[1], -m.bounds[0][2]]); f = f"{d}/{name}.3mf"; T.write(f, [(name, m.vertices, m.faces)], None)
    with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", f'<config><object id="2"><metadata key="name" value="{name}"/></object></config>')
    j = T.Job(os.path.relpath(f, R), "PLA", brim="plate", brim_mm=8., walls=walls, infill=100, out=os.path.relpath(d, R), more=more); T.make(j); r = T.check(j); return r, m, [os.path.join(a, x) for a, _, q in os.walk(d) for x in q]
KEEP = {}
def grab(fn, *a, _o=T.gcode, **k): KEEP["g"] = open(fn, errors="replace").read(); return _o(fn, *a, **k)
T.gcode = grab
def beads(g):
    """{z: [(x0, y0, x1, y1, width, feature)]} of every printed line"""
    x = y = z = 0.; w = .42; ft = ""; o = {}; rel = True; e0 = 0.
    for l in g.splitlines():
        if l.startswith("; Z_HEIGHT:"): z = float(l.split(":")[1])
        elif l.startswith("; LINE_WIDTH:"): w = float(l.split(":")[1])
        elif l.startswith("; FEATURE:"): ft = l.split(":")[1].strip()
        elif l[:3] in ("G0 ", "G1 ", "G2 ", "G3 "):
            v = {t[0]: float(t[1:]) for t in l.split(";")[0].split()[1:] if t[0] in "XYE" and len(t) > 1}; nx, ny = v.get("X", x), v.get("Y", y)
            if v.get("E", 0) > 0 and (nx, ny) != (x, y) and "Brim" not in ft and "Custom" not in ft: o.setdefault(round(z, 2), []).append((x, y, nx, ny, w, ft))
            x, y = nx, ny
    return o
def edge(o, m, p):
    """thickness of the plastic, square to the blade, at .1 / .5 / 1 / 2 mm behind where it ends at the slanted front edges; how much shorter than drawn; widths of the lines there"""
    T0 = piece(p)[1]; c = piece(p)[0].bounds.mean(0); shift = np.array([128 - c[0], 128 - c[1], 0]); lean = np.radians(p["lean"]); L = p["L"]; out = []; short = []; ws = []
    slope = np.arctan2((p["W"] - p["nose"]) / 2, L * (1 - p["rear"]))                # the edge against the middle line
    for z in sorted(o)[::7]:
        u = None; P0 = trimesh.transform_points([[0, 0, 0], [L, 0, 0]], T0); f = (z - .1 - P0[0, 2]) / (P0[1, 2] - P0[0, 2]); u = f * L
        if not .3 * L < u < .93 * L: continue
        half = p["W"] / 2 - (u - p["rear"] * L) * (p["W"] - p["nose"]) / 2 / (L * (1 - p["rear"])); x0 = (P0[0] + f * (P0[1] - P0[0]) + shift)[0]; y0 = shift[1]
        S_ = [(a, b, c_, d, w) for a, b, c_, d, w, _f in o[z]]; U = unary_union([LineString([(a, b), (c_, d)]).buffer(w / 2, 8) for a, b, c_, d, w in S_ if abs((a + c_) / 2 - x0) < 14])
        for s in (-1, 1):
            strip = U.intersection(Polygon([(x0 - 6, y0 + s * (half - 5)), (x0 + 6, y0 + s * (half - 5)), (x0 + 6, y0 + s * (half + 2)), (x0 - 6, y0 + s * (half + 2))]))
            if strip.is_empty: continue
            b = strip.bounds; end = abs(b[3] - y0) if s > 0 else abs(y0 - b[1]); short.append((half - end) * np.cos(slope)); r = []
            for back in (.1, .5, 1., 2.): q = strip.intersection(LineString([(x0 - 6, y0 + s * (end - back / np.cos(slope))), (x0 + 6, y0 + s * (end - back / np.cos(slope)))])); r.append(q.length * np.cos(lean))
            out.append(r); ws += [w for a, b_, c_, d, w in S_ if abs((a + c_) / 2 - x0) < 4 and max(abs(b_ - y0), abs(d - y0)) > half - 1.2]
    q = lambda v: np.round(np.percentile(v, (10, 50, 90)), 2).tolist(); return dict(thick=[q(np.array(out)[:, k]) for k in range(4)], shorter=q(short), lines=q(ws) if ws else None, n=len(out))
if __name__ == "__main__":
    F = H + "/slice_edge.json"; J = json.load(open(F)) if os.path.exists(F) else {}
    ME = {"classic": {}, "arachne": {"wall_generator": "arachne"}, "thin": {"detect_thin_wall": "1"}, "line35": {"outer_wall_line_width": "0.35"}, "line30": {"outer_wall_line_width": "0.3"}}
    for a in sys.argv[1:] or [".8125:.5:classic"]:
        s, e, me = a.split(":"); s, e = float(s), float(e); p = par(s, edge=e, keelx=1.5 if s == .7 else 1.); d = tempfile.mkdtemp(dir=R)
        try: r, m, _ = slice_("scoop", piece(p)[0], 4 if s > .5 else 2, dict(ME[me]), d)
        finally: shutil.rmtree(d)
        J[a] = dict(time_h=r.get("time_h"), grams=r.get("grams"), bad=r.get("bad"), warnings=r.get("warnings"), **edge(beads(KEEP["g"]), m, p)); json.dump(J, open(F, "w"), indent=0); q = J[a]
        print(f"{a:22s} {q['time_h']} h {q['grams']} g | thick at .1/.5/1/2 mm behind the end, middle: {[t[1] for t in q['thick']]}, 10 to 90 % of the first: {q['thick'][0][0]} to {q['thick'][0][2]} | ends {q['shorter'][1]} mm ({q['shorter'][0]} to {q['shorter'][2]}) short of the drawing | lines {q['lines']} | {q['bad']} {q['warnings']}", flush=True)
