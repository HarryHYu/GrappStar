"""The thing that nobody can see from the rover: a low hump, and in the hollow behind it a big stone, just before the spot the machine picked (4.8 m ahead).
Shared by ea2b_scan and the flight shots, so that both show the same ground and the same stone. Not a shot (the name does not start with film_).
Use:   f = E.Field(5, ...);  ea_hazard.shape(f, spot)        BEFORE f.build(), so that ground, crumbs and grass all follow it
       ea_hazard.build(f, spot);   instead of f.build(): the ground mesh is fine enough there for the hump to show
       o = ea_hazard.stone(f, spot)
spot = (x, y) of the picked spot in the scene, the dart flies towards +x. s = how big the scene is drawn: 1 = true metres; 1 / timeline.BIG where launcher and dart are drawn small on the old rover."""
import numpy as np
import gs_models as D, gs_env as E

PICKED = 4.80                               # m from the launcher's main shaft: where it first means to land (the stone lies here)
SHORT = 4.30                                # m: where it lands after the rope has pulsed (soft soil, in front of the hump)
HUMP = dict(back=0.35, high=0.070, long=0.13, wide=0.50)       # crest this far before the spot, height, half length along x, half width
DIP = dict(back=0.07, deep=0.050, long=0.17, wide=0.34)        # the hollow in which the stone lies
STONE = dict(back=0.07, half=(0.130, 0.165, 0.085), sunk=0.030)      # half sizes along x, y, z; its middle this far above the floor of the hollow


def lift(x, y, spot, s=1.0):
    """height (scene units) that the hump and the hollow add to the ground"""
    x, y = np.asarray(x, float), np.asarray(y, float); h = 0.0
    for q, H in ((HUMP, HUMP["high"]), (DIP, -DIP["deep"])):
        u = (x - (spot[0] - q["back"] * s)) / (q["long"] * s); v = (y - spot[1]) / (q["wide"] * s); h = h + H * s * np.exp(-u ** 2 - v ** 4)
    return h


def shape(f, spot, s=1.0):
    """puts hump and hollow into the field's own height"""
    z = f.z; f.z = lambda x, y, micro=True: z(x, y, micro) + lift(x, y, spot, s); return f


def build(f, spot, s=1.0, step=0.012):
    """f.build() with extra grid lines round hump and hollow (the field's own mesh is some 40 cm coarse 4 m from the middle). Returns the ground object"""
    g = E.graded; done = []
    def fine(c, d, half, far, *a):
        lo, hi = ((spot[0] - 0.95 * s, spot[0] + 0.45 * s) if not done else (spot[1] - 0.80 * s, spot[1] + 0.80 * s)); done.append(1); q = g(c, d, half, far, *a); return np.unique(np.r_[q, np.arange(lo, hi, step * s)])
    E.graded = fine
    try: return f.build()
    finally: E.graded = g


def stone(f, spot, s=1.0, name="hazard_stone"):
    """the big stone; returns the object. Its top stays just under the line of sight over the hump from the rover's camera"""
    v, g = E.ico(5, 311, 0.14, 0.70, 2.2); o = D.obj(name, D.mesh(name, v * np.array(STONE["half"]) * s, g, E.stone_mat(), smooth=0), "ENV"); o.data.shade_smooth()
    x, y = spot[0] - STONE["back"] * s, spot[1]; o.location = (x, y, float(f.z(x, y)) + STONE["sunk"] * s); o.rotation_euler = (0, 0, 0.6); return o
