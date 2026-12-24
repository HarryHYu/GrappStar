"""KEDGE v37: where each board lies on its deck and which wire goes on which pad, seen from above with the nose at the bottom, pointing at you (so the dart's LEFT is on your left).
  python3 boards37.py OUT PACK  -> OUT/review/boards.png   (positions from the CAD, wire numbers from PACK/wires.json)"""
import json, sys, os, re, ast
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
plt.rcParams["font.family"] = "Liberation Sans"
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, PK = sys.argv[1], sys.argv[2]
P = json.load(open(f"{OUT}/parts.json"))["P"]; W = json.load(open(f"{PK}/wires.json"))["wires"]; LAY = P["LAY"]
SIZE = {"xiao": (22.75, 17.74), "drv8833_1": (20.31, 12.70), "drv8833_2": (20.31, 12.70), "ina219": (25.69, 20.32), "bno085": (25.72, 22.77), "mp1584": (22.26, 16.96)}
src = open(f"{HERE}/kedge_v37.py").read(); VTX = ast.literal_eval(re.search(r"^VTX_PTS = (.*)$", src, re.M).group(1))
WIN = ast.literal_eval(re.search(r"^DECK_WIN = (\([^)]*\))", src, re.M).group(1)); WIN2 = ast.literal_eval(re.search(r"^DECK2_WIN2 = (\([^)]*\))", src, re.M).group(1))
NAME = {"xiao": "XIAO\n(USB at the tail)", "drv8833_1": "DRV#1\nleg,\nlowering", "drv8833_2": "DRV#2\ndrills", "ina219": "INA219", "bno085": "BNO085", "mp1584": "MP1584", "vtx": "VTX"}
LAB = {"mp_inp": "IN+ *", "mp_inm": "IN- *", "mp_outp": "OUT+ *", "mp_outm": "OUT- *", "ina_vinp": "VIN+", "ina_vinm": "VIN-", "ina_sda": "SDA", "ina_scl": "SCL", "ina_gnd": "GND", "ina_vcc": "VCC",
       "bno_sda": "SDA", "bno_scl": "SCL", "bno_gnd": "GND", "bno_vin": "VIN", "vtx_5v": "5V", "vtx_gnd": "GND", "vtx_vid": "video",
       "x_5v": "5V", "x_gnd": "GND", "x_3v3": "3V3", **{"x_d%d" % i: "D%d" % i for i in range(10)}}
for d in "12":
    LAB.update({f"drv{d}_vm": "VIN", f"drv{d}_gnd": "GND", f"drv{d}_gnd2": "GND", f"drv{d}_a1": "AOUT1", f"drv{d}_a2": "AOUT2", f"drv{d}_b1": "BOUT1", f"drv{d}_b2": "BOUT2", f"drv{d}_slp": "SLP",
                f"drv{d}_ai1": "AIN1", f"drv{d}_ai2": "AIN2", f"drv{d}_bi1": "BIN1", f"drv{d}_bi2": "BIN2"})
ns = {"P": json.load(open(f"{OUT}/parts.json"))["P"], "np": __import__("numpy"), "X": {}}; exec(re.search(r"^def _row.*?(?=^# wire number)", open(f"{HERE}/wires37.py").read(), re.M | re.S).group(0), ns); PAD = ns["PAD"]
ENDS = ast.literal_eval(re.search(r"^ENDS = (\{.*?\})\n", open(f"{HERE}/wires37.py").read(), re.M | re.S).group(1)); at = {}
for n, e in ENDS.items():
    e = e.split()
    for k in (e[0], e[-1]): at.setdefault(k, []).append(n)
at.setdefault("x_5v", []).append(16)
fig, ax = plt.subplots(1, 2, figsize=(7.4, 7.2))
for a, (deck, names, z) in zip(ax, (("DECK 1 (lower)", ("vtx", "ina219", "bno085"), (59.0, 155.7, 11.0)), ("DECK 2 (upper)", ("mp1584", "drv8833_1", "drv8833_2", "xiao"), (58.4, 154.4, 10.85)))):
    x0, x1, hy = z
    a.add_patch(Rectangle((-hy, x0), 2 * hy, x1 - x0, fc="#f2f2f2", ec="black", lw=1.2))
    for w in ((WIN,) if deck.startswith("DECK 1") else (WIN, WIN2)):
        for s in (1, -1): a.add_patch(Rectangle((min(-s * w[2], -s * w[3]), w[0]), w[3] - w[2], w[1] - w[0], fc="white", ec="black", lw=0.8, zorder=3))
    for n in names:
        lx, ly, _ = LAY[n]
        if n == "vtx": a.add_patch(Polygon([(-(ly + q), lx + p) for p, q in VTX], fc="#d5e3f0", ec="black", lw=0.9, zorder=2)); cx, cy = 0, lx + 20
        else: b, h = SIZE[n]; a.add_patch(Rectangle((-ly - h / 2, lx), h, b, fc="#d5e3f0", ec="black", lw=0.9, zorder=2)); cx, cy = -ly, lx + b / 2
        a.text(cx, cy, NAME[n], ha="center", va="center", fontsize=8.5, zorder=5)
    pre = ("ina_", "bno_", "vtx_") if deck.startswith("DECK 1") else ("mp_", "drv1", "drv2", "x_"); side = {1: [], -1: []}
    for k, (px, py, pz) in PAD.items():
        if k.startswith("vtx_"):                                       # wires37's point is where the wire's end lies, just off the edge; the pad itself sits on the board: 0.9 inside the outline
            q = [(p1[1] + (p2[1] - p1[1]) * (px - LAY["vtx"][0] - p1[0]) / (p2[0] - p1[0])) for p1, p2 in zip(VTX, VTX[1:] + VTX[:1]) if p1[0] != p2[0] and min(p1[0], p2[0]) <= px - LAY["vtx"][0] <= max(p1[0], p2[0])]
            py = min(py, LAY["vtx"][1] + max(q) - 0.9)
        if k.startswith(pre) and k in LAB: side[1 if py > 0 else -1].append((px, py, k))
    for s, L in side.items():
        L.sort(); ys = [q[0] for q in L]
        for i in range(1, len(ys)): ys[i] = max(ys[i], ys[i - 1] + 2.75)                    # labels at least 2.75 apart, upwards
        for (px, py, k), yl in zip(L, ys):
            a.plot([-py], [px], "o", ms=3.4, color="#b8860b", mec="black", mew=0.4, zorder=6); xl = -s * 13.2
            a.plot([-py, xl], [px, yl], color="0.45", lw=0.5, zorder=4)
            on = sorted(q for q in at.get(k, []) if (k, q) != ("x_5v", 15)); t = "%s: %s" % (LAB[k], ", ".join(map(str, on)) if on else "free")      # wire 15 ends on the diode, wire 16 goes on to the pad
            a.text(xl - s * 0.4, yl, t, ha="right" if s > 0 else "left", va="center", fontsize=7.4)
    if deck.startswith("DECK 2"):                                          # the diode (Schottky) between wires 15 and 16: its plain end to 15, its stripe to 16
        Y = LAY["xiao"][0] + 1.0; a.plot([14, 28.5], [Y, Y], color="black", lw=1.1, zorder=4); a.add_patch(Rectangle((18.5, Y - 1.1), 5.5, 2.2, fc="#333333", ec="black", lw=0.8, zorder=5))
        a.add_patch(Rectangle((22.3, Y - 1.1), 0.9, 2.2, fc="white", ec="none", zorder=6)); a.text(16, Y + 0.6, "15", ha="center", va="bottom", fontsize=7.4); a.text(26.4, Y + 0.6, "16", ha="center", va="bottom", fontsize=7.4)
        a.text(21.2, Y - 1.8, "the diode, in wire 15 to 16:\nstripe on the side of 16.\nOnly 16 goes on to 5V", ha="center", va="top", fontsize=6.6, linespacing=1.15)
    a.text(0, x1 + 7.5, deck, ha="center", fontsize=10, fontweight="bold"); a.text(0, x1 + 4.2, "tail", ha="center", fontsize=8.5)
    a.text(0, x0 - 3.6, "NOSE, pointing at you", ha="center", fontsize=8.5); a.text(-13, x0 - 3.6, "LEFT", ha="right", fontsize=8.5); a.text(13, x0 - 3.6, "RIGHT", ha="left", fontsize=8.5)
    a.set_xlim(-30, 30); a.set_ylim(52, 167); a.set_aspect("equal"); a.axis("off")
os.makedirs(f"{OUT}/review", exist_ok=True); fig.subplots_adjust(0, 0, 1, 1, 0.02, 0); fig.savefig(f"{OUT}/review/boards.png", dpi=220); print("wrote", f"{OUT}/review/boards.png")
