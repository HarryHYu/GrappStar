"""The Moon: no air, the big yank"""
import math
from anim import *
from film import shot
import scenes as Q
from scenes import G3
from worlds import moon_day, HAND, ROVER


@shot("mo3_yank")
def mo3_yank(o):
    """the anchor lies out there; he braces and yanks; he and the anchor fly at each other, pass and leave the picture"""
    m, fl = moon_day()
    him = Actor("astronaut", "him"); an = K.anchor(root=Matrix()); ring0 = Vector((0, 0, 0.85)); cam = Cam([(0, (0.42, -2.30, 0.40), (0.05, 0, 0.36), 34), (9, (0.42, -2.30, 0.40), (0.05, 0, 0.36), 34)])
    keys = Keys([(0.0, dict(hip=(0, 0, 0.44), lean=(0, 6, 0), head=(0, -6, 0), L=(0.42, 0.12, 0.72), R=(0.36, -0.10, 0.62), brow=-10, mouth=0.0, helmet=True)), (1.2, dict(hip=(-0.05, 0, 0.36), lean=(0, -14, 0), brow=-22, L=(0.40, 0.12, 0.62), R=(0.34, -0.10, 0.55))), (1.45, dict(hip=(0.10, 0, 0.46), lean=(0, 30, 0), wide=1.0, brow=26, mouth=1.0, lid=0.0), pop), (2.2, dict(lean=(0, 0, 0), head=(0, -40, 0), L=(0.55, 0.30, 0.85), R=(0.45, -0.40, 0.95), fL=(-0.22, 0.24, 0.02), fR=(0.02, -0.20, 0.16), toe=(35, 20)))])
    Y = 1.40; vx = 0.35
    def man(t):
        s = max(t - Y, 0.0); return T(-0.62 + 0.42 * s, 0.03, 0.139 + 0.18 * s - 0.0 * s * s) @ R("Y", min(60, 60 * soft(s / 1.2))) @ S(G3)
    def anc(t):
        s = max(t - Y, 0.0); return T(1.05 - 0.75 * s, -0.10, 0.045 + 0.26 * soft(s / 0.9)) @ R("Z", 5) @ R("Y", -74 - 60 * s * 0.4) @ R("Z", 90) @ S(G3 * 1.05)
    hand = lambda t: man(t) @ Vector(keys(t)["L"]); ring = lambda t: anc(t) @ ring0; rp = Rope(hang(hand(0), ring(0), 1.55, 60, fl), 1.55, lambda t: (hand(t), ring(t)), 9.0, 1.62, fl); g = Grit("puff", (1.12, -0.10, 0.03), (-0.6, 0, 0.8), 0.7, 0.5, 400, 1.62, Y, 0.12, floor=fl)
    def fr(i): t = i / FPS; him.set(keys(t), man(t)); moving(an.root, i, anc); cord("rope", rp.at(t)); g.set(t); cam.set(t)
    fr.marks = lambda i: dict(ring=ring(i / FPS)); return fr
