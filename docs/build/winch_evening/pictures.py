"""Pictures of WINCH_EVENING.pdf, all from the real shapes of the drawing (base/cad). Bottle, scale, board and books are drawn by hand.
   cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -W ignore -B ../docs/build/winch_evening/pictures.py        (needs node with playwright, one minute)"""
import os, sys
os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../base"))
from cad.lib import prim, tf  # noqa: E402
from cad.parts import winch as W, launch_d54 as D  # noqa: E402
from tools import stages as S, stage_kit as K  # noqa: E402
P = S._P(); n = W.N(P); RW, w_d, Y0 = n["W"], n["w_d"], n["Y0"]; I = lambda f: f"{H}/img/{f}.jpg"
PARTS = ["winch_frame", "winch_finger_drum", "winch_finger_collar", "winch_collar", "winch_drum", "winch_shaft", "winch_bushing"]
A = {k: v for k, v in S.placed(P, ["winch_*"], dict(clutch=0.0), RW).items() if k in PARTS}; B = {k: v for k, v in S.placed(P, ["winch_*"], dict(clutch=1.0), RW).items() if k in PARTS}
col = {k: S.asm(P).parts[k].color for k in PARTS}; OR = "#d97a00"
crank = prim.place(D.crank_solid(P), tf.mul(tf.T(W.U_D, W.CRANK_FACE - Y0, w_d), tf.Rx(90), tf.Rz(-60)))
mid = lambda s, o=(0, 0, 0): [0.5 * (a + b) + q for a, b, q in zip(*prim.bbox(s), o)]
def shot(name, ms, at, dist, az, el, marks=(), w=1100, h=800, size=40, **k):
    v = K.view(I(name), at, dist, az, el, w=w, h=h, fov=25, **k); K.shots(ms, [v])
    if marks: K.label_view(v, marks, size=size)
    K.trim(I(name))
def table():
    """what lies on the table: every part as it comes from the printer"""
    parts = S.asm(P).parts; X = S._tools(P); x, ms, mk = 0.0, [], []
    for t, k in (("frame", "winch_frame"), ("shaft", "winch_shaft"), ("drum", "winch_drum"), ("collar", "winch_collar"), ("plate", "winch_bushing"), ("soft fingers", "winch_finger_drum"), ("", "winch_finger_collar"), ("crank", "hand_crank")):
        s = prim.place(*(X[k] if k in X else (parts[k].solid, parts[k].print_tf))); a, b = prim.bbox(s)
        if b[1] - a[1] > b[0] - a[0] + 20: s = prim.place(s, tf.Rz(90)); a, b = prim.bbox(s)
        s = s.translate((x - a[0], -b[1], -a[2])); ms.append((k, s, col.get(k, OR)))
        if t: mk.append((t, None, (x + (b[0] - a[0] + (26 if "soft" in t else 0)) / 2, 0, 0)))
        x += b[0] - a[0] + (10 if k == "winch_finger_drum" else 40)
    v = K.view(I("table"), (x / 2 - 20, -35, 0), 1350, -90, 50, w=2400, h=900, fov=17); K.shots(ms, [v]); q = K.project(v, [m[2] for m in mk])
    K.label_image(I("table"), [(t, (p[0], 620), None) for (t, _, _), p in zip(mk, q)], size=34); K.trim(I("table"))
def steps():
    fr = ("frame", A["winch_frame"], col["winch_frame"]); at = lambda k, o=(0, 0, 0): (k, A[k].translate(o), col[k]); F = ("winch_finger_drum", "winch_finger_collar")
    shot("s2", [fr] + [at(f, (-30, 0, 45)) for f in F], (-205, 0, 40), 560, 160, 42, [("2 soft fingers", (330, 200), mid(A[F[0]], (-30, 0, 45))), ("foot down", (850, 190), [*mid(A[F[1]], (-30, 0, 45))[:2], prim.bbox(A[F[1]])[0][2] + 47])])
    shot("s4", [fr, *map(at, F), at("winch_drum", (0, 6, 78)), at("winch_collar", (0, -6, 78))], (-215, 0, 62), 760, -128, 26, [("drum", (300, 200), mid(A["winch_drum"], (0, 6, 78))), ("collar", (850, 230), mid(A["winch_collar"], (0, -6, 78)))])
    shot("s5", [fr, *map(at, F), at("winch_drum"), at("winch_collar"), at("winch_shaft", (0, 120, 0))], (-215, 40, 40), 860, 135, 26, [("shaft", (250, 330), mid(A["winch_shaft"], (0, 135, 0))), ("big opening", (500, 250), (W.U_D, prim.bbox(A["winch_frame"])[1][1], w_d + 25))])
    shot("s6", [fr, *map(at, F), at("winch_drum"), at("winch_collar"), at("winch_shaft"), at("winch_bushing", (0, 45, 0)), ("crank", crank.translate((0, -35, 0)), OR)], (-215, 0, 40), 900, -128, 24, [("round plate", (260, 260), mid(A["winch_bushing"], (0, 45, 0))), ("crank", (930, 500), mid(crank, (0, -35, 0)))])
def bench():
    f0, u0, y0, L = W.FR_W0, -178.0, prim.bbox(A["winch_frame"])[0][1], 340.0; rt = 0.5 * (W.R0 + W.R_MID) + 4.0; yl = n["y"]["line"] - Y0; ue = u0 + L; rod = S._rod
    z = f0 - 60.0          # top of the scale: it hangs under the board's edge
    ms = [(k, v, col[k]) for k, v in B.items()] + [("crank", crank, OR), ("board", prim.box(u0, ue, y0, y0 + 200, f0, f0 + 18), "#d8b98a"), ("table", prim.box(u0 - 150, ue - 4, y0, y0 + 330, f0 - 26, f0 - .1), "#e9e6df"),
          ("tape", prim.box(ue - 26, ue + .8, yl - 22, yl + 22, f0 + 17, f0 + 18.6) + prim.box(ue - .1, ue + .8, yl - 22, yl + 22, f0 + 2, f0 + 18.6), "#f0c020"),
          ("line", prim.union([rod((W.U_D, yl, w_d + rt), (ue + 1, yl, f0 + 19), 1.2), rod((ue + 1, yl, f0 + 19), (ue + 2, yl, z), 1.2)]), "#d02020"),
          ("pack", prim.place(prim.tube(rt, W.R0, W.WG - 1.0, z=0.0), tf.mul(tf.T(W.U_D, yl + W.WG / 2 - .5, w_d), tf.Rx(90))), "#d02020"),
          ("scale", prim.box(ue - 12, ue + 16, yl - 30, yl + 30, z - 85, z), "#3a3f45"), ("screen", prim.box(ue + 15.9, ue + 17, yl - 20, yl + 20, z - 50, z - 20), "#cfe8c8"),
          ("hook", rod((ue + 2, yl, z - 84), (ue + 2, yl, z - 118), 2.5), "#888888"),
          ("bottle", prim.cyl(42, 150, x=ue + 2, y=yl, z=z - 345) + prim.cyl(42, 40, x=ue + 2, y=yl, z=z - 195.01, r2=14) + prim.cyl(14, 38, x=ue + 2, y=yl, z=z - 155.5), "#7fb0d8")]
    ms += [(f"book{k}", prim.box(u0 + 120, u0 + 300, 16 + 4 * k, 104 + 2 * k, f0 + 18.1 + 24 * k, f0 + 42 + 24 * k), ("#b57f7f", "#7f98b5")[k]) for k in range(2)]
    shot("bench", ms, (u0 + 160, y0 + 90, f0 - 160), 1900, -48, 20, [("scale", (1330, 500), (ue + 16, yl + 28, z - 40)), ("tape", (1300, 280), (ue - 8, yl + 14, f0 + 18.6)), ("books", (800, 110), (u0 + 210, 60, f0 + 68)), ("2 litres", (900, 800), (ue - 30, yl, z - 300)), ("crank past the edge", (420, 560), mid(crank))], w=1500, h=1100, size=40)
def right():
    """the finished winch from above behind: finger on the drum, finger on the collar"""
    ms = [(k, v, col[k]) for k, v in B.items()] + [("crank", crank, OR)]
    shot("done", ms, (-215, -20, 40), 800, -128, 30, [("teeth in teeth", (700, 170), [*mid(B["winch_collar"])[:1], prim.bbox(B["winch_drum"])[0][1], prim.bbox(B["winch_collar"])[1][2]])])
if __name__ == "__main__":
    for k in sys.argv[1:] or ("table", "steps", "bench", "right"): globals()[k]()
