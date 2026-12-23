"""Rope taken off the sled's nose and led low to the front of the deck: is there a way (meshes), and when does the rover tip?"""
import json, math, numpy as np
from model import *
import cutplane as SL, pull as PU
ex, ey, ez = np.eye(3); S = 4; box = (-265, 245, -176, 236)
drum, r_full = np.array([-227.6, -84.6]), 27.
def solid_at(y, skip=("winch_drum", "winch_shaft", "winch_line")):
    o = SL.cut(np.array([0, y, 0.]), ey, ex, ez, box, "/dev/shm/x.png", S=S); a = np.zeros(next(iter(o.values())).shape, bool)
    for n, m in o.items():
        if not n.startswith(skip): a |= m
    return a, o
if __name__ == "__main__":
    out = {}; Zof = lambda i: box[3] - (i + .5) / S; X = lambda x: int((x - box[0]) * S)
    print("gap between the lid of the electronics box and what is above it, x -182 to -120; and free height in front of the box over the deck, x -45 to 53")
    for y in range(96, 188, 6):
        a, o = solid_at(y + .37); lid = max((Zof(np.argmax(o[n].any(1))) for n in o if n.startswith("frame_ebay")), default=None); gap = []
        for x in np.arange(-181, -120, 1.): col = np.where(a[:, X(x)])[0]; z = Zof(col); up = z[z > (lid or -165) + .4]; gap.append(up.min() - (lid or -165) if len(up) else 999)
        fr = [];
        for x in np.arange(-45, 53, 1.): z = Zof(np.where(a[:, X(x)])[0]); up = z[z > DECK_TOP + 4]; fr.append(up.min() - DECK_TOP if len(up) else 999)
        out[y] = (None if lid is None else round(lid, 1), round(min(gap), 1), round(min(fr), 1)); print("  y", y, "lid top", out[y][0], "smallest gap over it", out[y][1], "| in front of the box: free height over the deck", out[y][2])
    def tip(p, mr=5., d=4., **kw):
        keep = PU.ROPE; PU.ROPE = np.array(p, float); s = PU.setup(mr, **kw); t = float(PU.tip(s, d)[0]); h = PU.ROPE[2] - s["zg"]; PU.ROPE = keep; return round(t), round(h)
    P = {"now, sled's nose": PU.ROPE, "eye at the deck's front edge, 5.5 cm over the plate": (53, 139, DECK_BOT + 55), "eye at the deck's front edge, 2.5 cm over the plate": (53, 139, DECK_BOT + 25), "ring on the rover's plate, 10 cm ahead of the deck": (153, 139, DECK_BOT)}
    for k, p in P.items(): out[k] = {mr: tip(p, mr) for mr in (3, 5, 10)}; print(k, "tips at N, height mm:", out[k])
    # rope angle from the drum under the end of the rail
    q = np.array([-180., -104.]) - drum; L = np.linalg.norm(q)
    for r in (20., 27.): a = math.degrees(math.atan2(q[1], q[0]) - math.asin(r / L)); print("rope leaves the drum", round(a), "deg, pushes on the rear edge of the box with", round(2 * math.sin(math.radians(abs(a)) / 2), 2), "x the pull (radius", r, ")")
    # rope left on the nose, sled tied, down to a ring on the plate: bends and forces, friction 0.1
    n = np.array([237., 226.]); g = np.array([153., -173.]); d1 = (g - n) / np.linalg.norm(g - n); u = np.array([math.cos(PU.th), math.sin(PU.th)]); wrap = math.degrees(math.acos(u @ d1)); out_ = np.array([math.cos(.04), -math.sin(.04)]); w2 = math.degrees(math.acos(d1 @ out_)); T = 38.
    Tm = T * math.exp(.1 * math.radians(w2)); Tr = Tm * math.exp(.1 * math.radians(wrap)); push = Tr - Tm * math.cos(math.radians(wrap)); print("nose bend", round(wrap), "ring bend", round(w2), "| 38 N at the dart:", round(Tm), "N between ring and nose,", round(Tr), "N at the drum; pushes the sled back with", round(push), "N, ring pulled with", round(float(np.linalg.norm(Tm * d1 - T * out_))), "N; the program would show", round(Tr / 1.091), "N")
    out["tied"] = dict(wrap=wrap, ring=w2, drum=Tr, push=push); json.dump(out, open(H + "/low_eye.json", "w"), indent=1, default=float)
