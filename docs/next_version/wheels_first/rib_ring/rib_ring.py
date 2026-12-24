"""Ribs to screw round a wheel that is already there. Three numbers in, print files out.
    python rib_ring.py 100 40 hard        wheel 100 mm high, 40 mm wide, hard tyre (or: soft). Writes ring_100x40_hard.stl (one piece) and prints how many you need
mm. The ring comes in 2 pieces (3 from 120 mm of wheel height on). M3 x 8 screws pull the pieces together round the wheel, lips on both sides keep it from walking off.
Printed lying on its side, as it is written. Needs: numpy, trimesh, shapely, manifold3d. Calculated and drawn only, never printed."""
import math, os, sys
from dataclasses import dataclass
import numpy as np, trimesh
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.affinity import rotate
HERE = os.path.dirname(os.path.abspath(__file__)); RHO = 1.24e-3
TAP, CLEAR, HEAD, FLANGE = 1.3, 1.7, 3.2, 2.6                         # radius of the hole the screw cuts into, of the free hole, of the room for its head; plastic under the head
UNDER = 1.4                                                            # plastic between the head's room and the wheel
N = 24
def cut(a, *b): return trimesh.boolean.difference([a, *b], engine="manifold")
def add(*m): return trimesh.boolean.union(list(m), engine="manifold")
def both(a, b): return trimesh.boolean.intersection([a, b], engine="manifold")
def spin(m, deg): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1])); return m


@dataclass
class Ring:
    D: float; b: float; soft: bool = False; lip: float = 1.6; notch: float = 0.           # wheel: height, width; thickness of the lips; width of a gap in the outer lip (cart: for the lever of its locking pin)
    def __post_init__(s):
        if not (60 <= s.D <= 250 and 10 <= s.b <= 80): raise SystemExit("The wheel must be 60 to 250 mm high and 10 to 80 mm wide.")
        s.h = max(5., round(.05*s.D*2)/2); s.t = 2.4
        s.r = s.D/2*(.99 if s.soft else 1.); s.deep = 4. if s.soft else 2.2; s.gap = 2. if s.soft else 1.6     # inside; how far the lips reach in; gap at each joint
        s.H = 2*s.lip+.3+s.b+s.deep; s.ro = s.r+s.t+s.h; s.parts = 2 if s.D < 120 else 3
        s.rc = s.r+UNDER+HEAD; s.rb = max(s.ro, s.rc+TAP+1.6)          # middle of the screw; top of the screw blocks
        s.zs = [s.H/2] if s.b < 40 else [s.H*.25, s.H*.75]; s.tool = 2.2 if s.b < 22 else 3.4                    # screws; radius of the way for the tool
        s.la, s.lb = s.gap/2+FLANGE+11.5, s.gap/2+7.6                  # length of the two blocks at a joint: with the head, with the thread
        s.screws = s.parts*len(s.zs)
    def section(s):
        """the ring's cut face, r and z. The lower lip lies flat on the bed, the upper one starts with a slope of 45 degrees, so nothing hangs in the air"""
        r, H, l, d = s.r, s.H, s.lip, s.deep; return [(r-d, 0), (r+s.t, 0), (r+s.t, H), (r-d, H), (r-d, H-l), (r, H-l-d), (r, l), (r-d, l)]
    def rib_angles(s):                                                 # 0 = joint. Positive = side with the head
        q = 360/s.parts; k = N//s.parts; return [(i+.5)*q/k for i in range(k)]
    def piece(s):
        q = 360/s.parts; R = s.rb+5
        ring = trimesh.creation.revolve(np.array(s.section()+[s.section()[0]]), sections=int(24*math.ceil(s.D/12)))
        ring.fix_normals()
        # x = along the rim, y = away from the axle; joint at the top. Angle a goes to the right: (sin a, cos a)
        at = lambda a, rr: (rr*math.sin(math.radians(a)), rr*math.cos(math.radians(a)))
        sector = lambda a0, a1, rr: Polygon([(0, 0)]+[at(a, rr) for a in np.linspace(a0, a1, 40)])
        turn = lambda p, a: rotate(p, -a, origin=(0, 0))
        disk = lambda rr: Point(0, 0).buffer(rr, 180)
        # the piece runs from joint 0 (its head block, on the right of the gap) to joint q (its thread block, on the left of that gap)
        A = Polygon([(s.gap/2, s.r-1), (s.la, s.r-1), (s.la, R), (s.gap/2, R)]); B = turn(Polygon([(-s.gap/2, s.r-1), (-s.lb, s.r-1), (-s.lb, R), (-s.gap/2, R)]), q)
        blocks = unary_union([A, B]).intersection(disk(s.rb)).difference(disk(s.r))
        ribs = []
        for a in s.rib_angles():
            xa, xb = s.r*math.radians(a), s.r*math.radians(q-a)
            if xa < s.la+3.5 or xb < s.lb+3.5: continue
            o = s.r+s.t; ribs.append(turn(Polygon([(-1.8, o-.8), (1.8, o-.8), (1.8, o), (1., s.ro), (-1., s.ro), (-1.8, o)]), a))
        s.n_ribs = len(ribs)
        m = add(ring, *[trimesh.creation.extrude_polygon(g, s.H) for g in list(getattr(blocks, "geoms", [blocks]))+ribs])
        # cut the piece out: everything outside the two joint faces goes
        far = 2*R; g = s.gap/2
        keep = sector(0, q, far)
        for a, sg in ((0, 1), (q, -1)): keep = keep.difference(turn(Polygon([(sg*g, 0), (sg*g, far), (-sg*30, far), (-sg*30, 0)]) if s.parts > 2 else Polygon([(sg*g, 0), (sg*g, far), (-sg*far, far), (-sg*far, 0)]), a))
        m = both(m, trimesh.creation.extrude_polygon(keep.buffer(0), s.H+2).apply_translation((0, 0, -1)))
        out = []
        for z in s.zs: out += s.holes(z, q)
        if s.notch: x = trimesh.creation.box((s.notch, 2*s.deep+40, 20)); x.apply_translation((0, s.r+19, s.lip+.3+s.b-.2+10)); out.append(spin(x, -q/2))
        m = cut(m, *out); m.merge_vertices(); return m
    def rod(s, x0, x1, rad, z, n=40):
        c = trimesh.creation.cylinder(rad, abs(x1-x0), sections=n); c.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0])); c.apply_translation(((x0+x1)/2, s.rc, z)); return c
    def slot(s, x0, x1, rad, z):
        b = trimesh.creation.box((abs(x1-x0), 60, 2*rad)); b.apply_translation(((x0+x1)/2, s.rc+30, z)); return add(s.rod(x0, x1, rad, z), b)
    def holes(s, z, q):
        g = s.gap/2; o = [s.rod(g-1, g+FLANGE+1, CLEAR, z), s.slot(g+FLANGE, s.la+1, HEAD, z), s.slot(s.la, 4*s.rb, s.tool, z)]
        t = s.rod(-g+1, -g-6.4, TAP, z); return o+[spin(t, -q)]
    def screw(s, z): return add(s.rod(s.gap/2+FLANGE, s.gap/2+FLANGE-8, 1.5, z), s.rod(s.gap/2+FLANGE, s.gap/2+FLANGE+3, 2.75, z))
    def wheel(s): c = trimesh.creation.cylinder(s.r, s.b, sections=360); c.apply_translation((0, 0, s.lip+.3+s.b/2)); return c
    def all(s): p = s.piece(); return [spin(p, -360/s.parts*i) for i in range(s.parts)]
    def name(s): return f"ring_{s.D:g}x{s.b:g}_{'soft' if s.soft else 'hard'}"
    def closes(s): return s.gap*s.parts/math.pi                        # how much smaller the inside can get, mm of wheel height
    def opens(s): return (3.4-s.gap)*s.parts/math.pi                   # wider: the screw must still hold by 2 mm


SIZES = [("cart", Ring(95, 14, False, 1.2, 20.), 4), ("small", Ring(65, 26, True), 4), ("middle", Ring(100, 40, False), 4), ("big", Ring(150, 50, True), 4)]


def tell(s, p):
    print(f"{s.name()}: {s.parts} pieces a wheel, {s.screws} screws M3 x 8 a wheel, {p.volume*RHO:.1f} g a piece, {p.volume*RHO*s.parts:.0f} g a wheel. Over the ribs {2*s.ro:.1f} mm, {s.H:.1f} mm wide.")
    print(f"  fits wheels from {s.D-s.closes():.1f} to {s.D+s.opens():.1f} mm. Ribs {s.h:g} mm high, {s.n_ribs*s.parts} and {2*s.parts} screw blocks. Free room needed: {s.rb-s.D/2:.1f} mm all round, {s.lip+.3:.1f} mm on the flat side, {s.lip+s.deep:.1f} mm on the other.")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in ("hard", "soft"): raise SystemExit(__doc__)
    s = Ring(float(sys.argv[1]), float(sys.argv[2]), sys.argv[3] == "soft"); p = s.piece(); assert p.is_watertight
    p.apply_translation(-p.bounds[0]); p.export(s.name()+".stl"); tell(s, p)
