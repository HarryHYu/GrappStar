"""The print for the hand test: one drill of the dart, unchanged, and a thin ring beside it that gives every layer time to cool.
    python make.py          writes HAND_TEST_one_drill_PLA.3mf      python make.py page     writes PRINT_CHECK.pdf (needs trimesh, shapely, Chrome)
Why: the drill's last centimetre prints in under 2 s a layer when it stands alone or beside its arm, so the point can come out soft. No support:
the two ledges inside the socket are 0.6 and 1.15 mm wide. Numbers of the slices: SLICES.md."""
import math, os, subprocess, sys, tempfile
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "../../../..")); sys.path.insert(0, ROOT + "/base")
from tools import ready_to_print as R          # noqa: E402
SRC = ROOT + "/docs/next_version/faster_print/spares/ready/right_drill_and_arm.3mf"; OUT = H + "/HAND_TEST_one_drill_PLA.3mf"; DRILL, TOWER = "drill_leg_R_auger", "cooling_ring_throw_away"


def drill():
    return next((v, t) for n, v, t in R.read(SRC) if n == DRILL)


def ring(d=30., wall=.86, h=94., k=120):
    a = np.linspace(0, 2 * math.pi, k, endpoint=False); v = np.array([[r * math.cos(q), r * math.sin(q), z] for z in (0, h) for r in (d / 2, d / 2 - wall) for q in a]); t = []
    for i in range(k):
        j = (i + 1) % k; o0, i0, o1, i1 = 0, k, 2 * k, 3 * k
        t += [[o0 + i, o0 + j, o1 + j], [o0 + i, o1 + j, o1 + i], [i0 + i, i1 + j, i0 + j], [i0 + i, i1 + i, i1 + j], [o1 + i, o1 + j, i1 + j], [o1 + i, i1 + j, i1 + i], [o0 + i, i0 + j, o0 + j], [o0 + i, i0 + i, i0 + j]]
    return v, np.array(t)


def parts():
    v, t = drill(); v = v - np.r_[(v.min(0) + v.max(0))[:2] / 2, v[:, 2].min()] + [110., 128., 0]; w, s = ring()
    return [(DRILL, v, t), (TOWER, w + [146., 128., 0], s)]


def threemf():
    p = parts(); R.write(OUT, p, R.Job(os.path.relpath(OUT, ROOT), "PLA", "plate", supports="", walls=4, infill=100, brim_mm=8., more={"initial_layer_speed": ["30", "30"]}), R.picture(p, R.COLOUR["PLA"]))
    print(OUT)


def page():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    v, t = drill(); v = v - np.r_[(v.min(0) + v.max(0))[:2] / 2, v[:, 2].min()]
    s = unary_union([q for q in (Polygon(v[f][:, [0, 2]]).buffer(.01) for f in t) if q.area > 1e-3]).simplify(.05)
    pts = " ".join(f"{x:.2f},{94 - z:.2f}" for x, z in s.exterior.coords); body = f'<polygon points="{pts}" fill="#bcd" stroke="#123" stroke-width=".4"/>'
    svg = lambda box, inner, w=34: f'<svg viewBox="{box}" width="{w}mm">{inner}</svg>'
    tip = lambda p: f'<polygon points="{p}" fill="#bcd" stroke="#123" stroke-width=".3"/>'
    good = tip("0,16 4,16 5,9 7,0 9,9 10,16 14,16"); blunt = tip("0,16 4,16 5,9 6,3 8,3 9,9 10,16 14,16"); bent = tip("0,16 4,16 6,9 11,1 10,9 10,16 14,16")
    cards = [
        ("1. The point", svg("-1 -1 16 18", good, 17) + svg("-1 -1 16 18", blunt, 17) + svg("-1 -1 16 18", bent, 17) + "<br><small>good &emsp;&emsp; still good (1 mm flat) &emsp;&emsp; not good</small>",
         "Look against a window, then press sideways with a fingernail. <b>Good:</b> straight, hard, flat at most 1 mm.", "Bent, hairy or it gives under the nail: print again. Ring beside it printed to the top? Fan running?"),
        ("2. The thread", svg("-10 -2 20 50", body, 16),
         "Run a finger down each turn. <b>Good:</b> every turn whole, no string or lump. A rough under side is normal.", "A lump or string: cut it off with side cutters. A turn missing or broken: print again."),
        ("3. The socket", svg("-12 -12 24 24", '<circle r="9.35" fill="#bcd" stroke="#123" stroke-width=".4"/><circle r="8.15" fill="#fff" stroke="#123" stroke-width=".4"/><circle r="7" fill="none" stroke="#123" stroke-width=".3" stroke-dasharray="1,1"/>', 24),
         "Look in with a torch. Nothing to pull out. A slightly hanging ring deep inside (27 mm) is fine. <b>Good:</b> the thick end is round, no split.", "Thin wall split or torn off with the rim on the plate: print again, take the rim off with a knife, do not tear."),
        ("4. Straight", svg("-2 -2 120 34", '<rect x="0" y="22" width="40" height="8" fill="#ddd" stroke="#123" stroke-width=".4"/>' + f'<g transform="translate(6,12.6) rotate(90) translate(0,-94)">{body}</g>', 52),
         "Lay the thick end on the table, the thread sticks out over the edge. Roll it one turn and watch the point. <b>Good:</b> the point moves less than 2 mm.", "More: it was bent while warm or came loose. Print again. Never bend it back."),
        ("5. Layer gaps", svg("0 0 40 16", "".join(f'<rect x="2" y="{y}" width="14" height="1.6" fill="#bcd" stroke="#123" stroke-width=".2"/>' for y in (1, 2.8, 4.6, 6.4, 8.2, 10)) + "".join(f'<rect x="{24 + (y > 4) * 1.5}" y="{y}" width="14" height="1.6" fill="#bcd" stroke="#123" stroke-width=".2"/>' for y in (1, 2.8, 6.4, 8.2, 10)), 40) + "<br><small>good &emsp;&emsp;&emsp;&emsp;&emsp; a gap</small>",
         "Hold it against the window and turn it. <b>Good:</b> no line of light, no shifted step.", "A gap or step: do not turn it into the ground. Dry the filament, wash the plate, print again.")]
    h = "".join(f"<tr><th>{n}<td class=d>{d}<td>{a}<td>{b}" for n, d, a, b in cards)
    html = f"""<!DOCTYPE html><meta charset=utf-8><title>Is the drill print good enough?</title><style>@page{{size:A4;margin:11mm 12mm}}body{{font:10.5pt/1.3 "Liberation Sans",Arial,sans-serif;margin:0;color:#000}}h1{{font-size:17pt;margin:0 0 4pt}}
table{{border-collapse:collapse;width:100%;table-layout:fixed}}td,th{{border:.6pt solid #555;padding:4pt 5pt;vertical-align:top;text-align:left}}col.a{{width:23mm}}col.b{{width:56mm}}.d{{text-align:center}}small{{font-size:8pt}}p{{margin:5pt 0}}</style>
<h1>Is the print good enough? Two minutes</h1><p>Before the drill goes into any ground. Glasses on if you cut. First take off the flat rim round the thick end. The thin ring printed beside it is only for cooling: throw it away.</p>
<table><col class=a><col class=b><col><col><tr><th>Look at<th>Picture<th>How, and what is good<th>If not{h}</table>
<p><b>All five good:</b> go on with the drill test. Write here: date ______ point good / blunt / bent. <b>Only the point is soft or bent and you cannot print again:</b> a yes still counts, a no does not (a guess).</p>"""
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(html); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/PRINT_CHECK.pdf", d + "/a.html"], check=True, capture_output=True)


if __name__ == "__main__":
    page() if sys.argv[1:] == ["page"] else threemf()
