"""Set before the crossing: ONE small motor screws the anchor in, lets go of it, and later winds the rover back.   python parts.py -> stl/, print/, parts.json
mm.  Ground at z = 0 (screw all the way in), spindle axis x = y = 0, the rover is at +x and drives away toward +x, the line runs to -x.  Seen from above: right turn = screws in, left turn = lifts, then winds.
The spindle is a coarse screw in a fixed nut.  Its pitch is the pitch of the ground screw, so it pushes exactly as fast as the ground screw bites."""
import json, math, os, sys, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/.."); sys.dont_write_bytecode = True
import kit as K
from kit import box, cyl, hole, add, cut, both
PITCH, WAY = 8., 110.
INS, TAP, FREE, HD = 2.0, 1.3, 1.7, 3.2                                   # radii: insert, screw cuts its thread, free, head
# ---- ground screw: thread of the kit, new head.  Everything of the head is one shape pulled along y, so it still prints lying on its flat side
F = K.FLAT; Z_SQ, Z_T, Z_TOP = 10., 14.3, 19.3; TW = 6.5                  # square neck from, T head from, to; half width of the T
def ground(point="long"):
    s = cut(K.screw(point), box(-50, 50, -50, 50, Z_SQ-1, 99)); g = 3.45   # round neck for the loop of the line
    h = add(s, box(-F, F, -F, F, Z_SQ-1.2, Z_T+.2), box(-TW, TW, -F, F, Z_T, Z_TOP)); return h
# ---- spindle, drawn in its LOWEST place: lower end at z = C0
C0 = Z_SQ+.5; RR, RO, FITR = 10.2, 12.7, .3                                # root and outside of the feed thread, play in the nut
O_TH, O_COL, COL, TEETH = 23.5, 138., 14., 2.                              # from the lower end: thread, collar with the two shaft screws, its height; teeth on top
DR_H, FLOAT, JR = 24., 2.6, 3.6                                            # drum height, its play up and down, journal
O_DR = O_COL+COL; O_FL = O_DR+DR_H+FLOAT+.6                                # drum; lower face of the carriage
FL = 7.; O_MF = O_FL+FL                                                    # motor's face
def ridge(z0, z1, r, o, w, extra=0., body=None):
    """right hand thread on a round bar, 45 degree flanks, w = width of its crest"""
    n = 96; z = np.arange(z0, z1+.01, .4); f = np.arange(n)*2*np.pi/n; Z, A = np.meshgrid(z, f, indexing="ij"); u = np.abs((Z-PITCH*A/(2*np.pi)+PITCH/2) % PITCH-PITCH/2)
    h = np.clip((w/2+extra+(o-r)-u), 0, o-r); h = np.minimum(h, np.clip(np.minimum(Z-z0, z1-Z), 0, 9)); R = r+h; V = np.c_[(R*np.cos(A)).ravel(), (R*np.sin(A)).ravel(), Z.ravel()]; k = len(z)
    i = np.arange((k-1)*n).reshape(k-1, n); j = np.roll(i, -1, 1); q = [np.c_[i.ravel(), j.ravel(), (j+n).ravel()], np.c_[i.ravel(), (j+n).ravel(), (i+n).ravel()]]; a, b = len(V), len(V)+1; V = np.vstack([V, [0, 0, z[0]], [0, 0, z[-1]]]); e = np.arange(n); g = np.roll(e, -1)
    q += [np.c_[g, e, np.full(n, a)], np.c_[e+(k-1)*n, g+(k-1)*n, np.full(n, b)]]; t = trimesh.Trimesh(V, np.vstack(q)); t.fix_normals(); return t
def crown(z, up=True, n=8, r0=6.6, r1=12.2, gap=0.):
    """saw teeth.  They push when the spindle turns left (seen from above) and slip when it turns right"""
    o = []
    for t in range(n):
        for c in range(3):
            a0, a1 = (2*math.pi/n*(t+(c+e)/3) for e in (0, 1)); h0, h1 = TEETH*c/3, TEETH*(c+1)/3; P = []
            for a, h in ((a0, h0), (a1, h1)):
                for r in (r0, r1): P += [(r*math.cos(a), r*math.sin(a), z-.5 if up else z+TEETH+.5), (r*math.cos(a), r*math.sin(a), z+h+(0 if up else gap))]
            o.append(trimesh.convex.convex_hull(np.array(P)))
    return add(*o)
def shaft_screws(z): return [q for s, dz in ((1, 3.4), (-1, -3.4)) for q in (hole(HD, (s*9.4, 0, z+dz), (s*30, 0, z+dz)), hole(INS, (s*4.2, 0, z+dz), (s*12, 0, z+dz)), hole(1.75, (0, 0, z+dz), (s*9, 0, z+dz)))]
def spindle():
    z = C0; b = add(ridge(z+O_TH-.01, z+O_COL+.5, RR, RO, 1.5), cyl(RR, z, z+O_TH+1), cyl(RO, z+O_COL+.4, z+O_DR-TEETH), cyl(RR, z+O_COL-2.5, z+O_COL+.5, r2=RO), crown(z+O_DR-TEETH), cyl(6.3, z+O_DR-3, z+O_DR), cyl(JR, z+O_DR-1, z+O_FL+4.2))
    c = [box(-TW-.3, TW+.3, -30, F+.3, z+3.5, z+3.5+5.6), box(-F-.25, F+.25, -30, F+.3, z-1, z+4)]                                                                    # T slot, open toward -y of the spindle
    c += [cyl(K.SHAFT_D/2+.25, z+O_COL-9, z+O_FL+9)]+shaft_screws(z+O_COL+COL/2-1); c += [cyl(5.5, z+22, z+O_COL-14), cyl(5.5, z+O_COL-14.01, z+O_COL-9.5, r2=1.5), cyl(1.5, z+16.5, z+22.01, r2=5.5)]     # hollow, closed with 45 degree cones
    m = cut(b, *c); return m
def drum(gap=.35):
    z = C0+O_DR-TEETH; t = z+DR_H+TEETH; b = add(crown(z, False, gap=gap), cyl(12.2, z+TEETH+.3, z+TEETH+2.3), cyl(12.2, z+TEETH+2.29, z+TEETH+2.3+6.6, r2=5.6), cyl(5.6, z+TEETH+2, t), cyl(12.2, t-2, t))
    return cut(b, cyl(JR+.25, z-5, t+5), hole(1., (9.2, 0, t-5), (9.2, 0, t+5)))      # the line goes up through the hole in the flange, knot on top
# ---- base plate with the nut and the tray
B0, BT, NUT = C0+WAY+2.5, 4., 20.; TX0, TX1, TYH = -84., -20., 32.            # underside of the plate, thickness, height of the nut; tray
U_IN, U_X0, U_X1, UT = 19., -15., 17., 4.                                  # tower: half width inside, front edge, inner face of its back; wall
def lug(y0, y1, x, z, up): return trimesh.convex.convex_hull(np.vstack([cyl(5, y0, y1).vertices[:, [0, 2, 1]]+[x, 0, z], box(x-7, x+7, y0, y1, up-1, up).vertices]))
RL_R, RL_W = 8., 4.6; RBZ = B0+14.; RBX = TX0+3.                              # rollers; lower one over the rear lip of the tray
def base():
    z = B0; b = add(box(TX0, U_X1+UT, -TYH, TYH, z, z+BT), cyl(RO+4.2, z, z+NUT)); w = 2.2
    b = add(b, box(TX0, TX1, -TYH, -TYH+w, z, z+22), box(TX0, TX1, TYH-w, TYH, z, z+22), box(TX1-w, TX1, -TYH, TYH, z, z+22))                                          # tray, open at the rear
    b = add(b, box(TX0, TX0+w, -TYH, -9, z, z+22), box(TX0, TX0+w, 9, TYH, z, z+22), box(TX0, TX0+14, 5.2, 11.2, z, z+22), box(TX0, TX0+14, -9.2, -5.2, z, z+11))
    for s in (-1, 1): b = add(b, box(-13, U_X1-.2, *sorted((s*(U_IN-.25), s*(U_IN-6))), z+BT-.5, z+BT+11))                                                              # blocks inside the tower's walls
    c = [ridge(z-3.0, z+NUT+8, RR+FITR, RO+FITR, 1.5, .25)]                                                                                                          # nut
    for s in (-1, 1):
        for x in (-7.5, 10): c += [hole(INS, (x, s*(U_IN-5.2), z+BT+6), (x, s*(U_IN+1), z+BT+6)), hole(TAP, (x, s*(U_IN-6.5), z+BT+6), (x, s*(U_IN+1), z+BT+6))]
    c += [hole(INS, (RBX+4, 5, RBZ+3), (RBX+4, 20, RBZ+3)), trimesh.convex.convex_hull(np.array([(TX0-1, y_, z+BT+q) for y_ in (-9, 9) for q in (-1.5, 1)]+[(TX0+1.5, y_, z+BT+q) for y_ in (-9, 9) for q in (0, 1)]))]          # the rear lip is sloped off, the line slides there
    return cut(b, *c)
def roller():
    a = [cyl(RL_R, 0, .8), cyl(RL_R, .79, RL_W/2, r2=RL_R-1.5), cyl(RL_R-1.5, RL_W/2-.01, RL_W-.79, r2=RL_R), cyl(RL_R, RL_W-.8, RL_W)]
    return cut(add(*a), cyl(FREE, -1, 9))
def to_y(m, x, y, z):
    """turn a part with its axis along z so that the axis lies along +y, foot at y"""
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2, (1, 0, 0))); m.apply_translation((x, y, z)); return m
# ---- tower
LIFT = 4.; T0 = B0+BT+.2; DZ = C0+WAY+LIFT; T1 = DZ+O_MF+K.MB[2]+14.          # the rubber band lifts the carriage this much out of the nut
DLINE = DZ+O_DR+2+13.                                                      # middle of the drum when it winds
RAX = -40.                                                                 # upper roller
def tower():
    y = U_IN; b = add(box(U_X1, U_X1+UT, -y-UT, y+UT, T0, T1), *[box(U_X0, U_X1+.1, *sorted((s*y, s*(y+UT))), T0, T1) for s in (-1, 1)])
    b = add(b, *[trimesh.convex.convex_hull(np.array([(x, s*q, z) for z in (T0+22, T1) for x, q in ((U_X0, y+.1), (U_X0, y-3.), (U_X0+1.2, y-3.), (U_X0+4.2, y+.1))])) for s in (-1, 1)])     # lips that keep the carriage in
    b = add(b, trimesh.convex.convex_hull(np.vstack([box(RAX-6, RAX+6, y, y+UT, DLINE-12, DLINE).vertices, box(U_X0, U_X0+6, y, y+UT, DLINE-34, DLINE+16).vertices])), trimesh.convex.convex_hull(np.vstack([box(RAX-6, RAX+6, 3.4, y+.5, DLINE-12, DLINE).vertices, box(RAX+6, RAX+20, y, y+.5, DLINE-12, DLINE).vertices])))          # arm of the upper roller, sloped so that it prints without support
    c = [hole(FREE, (x, s*(y-1), B0+BT+6), (x, s*(y+9), B0+BT+6)) for s in (-1, 1) for x in (-7.5, 10)]
    c += [hole(INS, (RAX, 3, DLINE-6), (RAX, 9, DLINE-6)), hole(TAP, (RAX, 3, DLINE-6), (RAX, 11, DLINE-6))]
    for q in range(3): z = T0+30+46*q; c += [trimesh.convex.convex_hull(np.array([(x, *p) for x in (10, 40) for p in ((-13, z+13), (0, z), (13, z+13), (13, z+25), (0, z+38), (-13, z+25))]))]          # windows
    for q in range(3):
        z = T0+34+44*q
        for s in (-1, 1): c.append(trimesh.convex.convex_hull(np.array([(x_, yy, zz) for yy in (s*(y-1), s*(y+9)) for x_, zz in ((-6, z+9), (3, z), (12, z+9), (12, z+21), (3, z+30), (-6, z+21))]))) if z+30 < DLINE-36 else None
    c += [hole(FREE, (10, s*14.5, z), (40, s*14.5, z)) for s in (-1, 1) for z in (T0+14, T0+27)]                                                                            # to the rover's rear edge
    c += [hole(TAP, (4, s*(y-1), T1-6), (4, s*(y+9), T1-6)) for s in (-1, 1)]                                                                                              # pegs of the rubber band
    return cut(b, *[q for q in c if q is not None])
# ---- carriage and its lid, drawn in the lowest place
def carriage():
    z = C0+O_FL; f = C0+O_MF; t = f+K.MB[2]; y = U_IN-.35; bx, by = K.MB[0]/2+.2, K.MB[1]/2+.2
    b = add(box(U_X0+4.6, U_X1-.35, -y, y, z, z+FL), box(-bx-2.4, bx+2.4, -by-2.4, by+2.4, z+1, t-.3), *[box(U_X0+4.6, U_X1-.35, *sorted((s*y, s*(y-2.6))), z, t-.3) for s in (-1, 1)], *[box(-2, 2, *sorted((s*(by+1), s*(y-1))), z, t-.3) for s in (-1, 1)])
    b = add(b, *[box(U_X0+4.6, U_X0+12, *sorted((s*(y), s*(y-8))), z, t-.3) for s in (-1, 1)], *[box(U_X1-7.6, U_X1-.35, *sorted((s*(y), s*(y-8))), z, t-.3) for s in (-1, 1)])
    c = [box(-bx, bx, -by, by, f, t+9), cyl(JR+.25, z-1, z+4.5), cyl(K.SHAFT_D/2+.5, z, f+1), hole(INS, (-14, 0, z+3.4), (-7.2+2, 0, z+3.4)), hole(TAP, (-14, 0, z+3.4), (-4.6, 0, z+3.4))]
    c += [cyl(TAP, t-9, t+1, *p) for p in LID]
    return cut(b, *c)
LID = ((U_X0+8.4, U_IN-4.6), (U_X1-4.2, -U_IN+4.6))
def lid():
    t = C0+O_MF+K.MB[2]; y = U_IN-.35; b = add(box(U_X0+4.6, U_X1-.35, -y, y, t, t+3.2), *[box(-3, 3, *sorted((s*(y-6), s*(y-.2))), t, t+9) for s in (-1, 1)])
    return cut(b, box(-4, 4, -4.2, 4.2, t-1, t+9), *[cyl(FREE, t-1, t+9, *p) for p in LID], *[hole(2.2, (-9, s*(y-3.1), t+5.4), (9, s*(y-3.1), t+5.4)) for s in (-1, 1)])            # two ears with holes for the rubber band
def finger():
    """soft (TPU): rubs on the drum's upper flange, so the drum stands still while the spindle turns right"""
    z = C0+O_FL; b = add(box(-16.2, -10.6, -5, 5, z-.1+0, z+6.9), box(-16.2, -14.2, -5, 5, z-5, z+1), box(-16.2, -11.7, -5, 5, z-5.4, z-.4)); return cut(b, hole(FREE, (-20, 0, z+3.4), (-9, 0, z+3.4)))
def key():
    """for the hand: the same T slot as in the spindle, with a wide handle"""
    z = C0; b = add(cyl(RR+1.4, z, z+14), trimesh.convex.convex_hull(np.vstack([cyl(6, z, z+9, x).vertices for x in (-38, 38)]))); return cut(b, box(-TW-.3, TW+.3, -30, F+.3, z+3.5, z+9.1), box(-F-.25, F+.25, -30, F+.3, z-1, z+4), cyl(1.8, z-1, z+10, 38), cyl(1.8, z-1, z+10, -38), box(-30, 30, -30, -math.sqrt((RR+1.4)**2-(TW+.3)**2), z-1, z+20))          # mouth cut straight, so that the slot's roof is a bridge from leg to leg; two small holes for the luggage scale
def up(m, d): m = m.copy(); m.apply_translation((0, 0, d)); return m
def motor(d=0): return up(add(box(-6, 6, -5, 5, C0+O_MF, C0+O_MF+K.MB[2]), cyl(K.SHAFT_D/2, C0+O_MF-K.SHAFT_L, C0+O_MF+1)), d)
def rollers(): return to_y(roller(), RAX, 3.3-RL_W, DLINE-6), to_y(roller(), RBX+4, 5.1-RL_W, RBZ+3)
P = dict(ground=(ground, 1), spindle=(spindle, 1), drum=(drum, 1), base=(base, 1), tower=(tower, 1), carriage=(carriage, 1), lid=(lid, 1), roller=(roller, 2), finger_TPU=(finger, 1), key=(key, 1))
R_ = lambda ax, d: trimesh.transformations.rotation_matrix(math.radians(d), dict(x=(1, 0, 0), y=(0, 1, 0))[ax])
TURN = dict(drum=("x", 180), tower=("y", 90), finger_TPU=("x", 90))
if __name__ == "__main__":
    out = {}; [os.makedirs(f"{H}/{d}", exist_ok=True) for d in ("stl", "print", "img")]
    for n, (f, q) in P.items():
        m = f(); k = len(m.split(only_watertight=False)); g = m.volume*1.24e-3; out[n] = dict(number=q, grams=round(g, 1), size=[round(float(x), 1) for x in m.extents]); print(f"{n:11s} x{q} {g:6.1f} g {out[n]['size']} closed {m.is_watertight} bodies {k}"); m.export(f"{H}/stl/{n}.stl")
        if n in TURN: m.apply_transform(R_(*TURN[n]))
        if n == "ground": m = trimesh.load(f"{H}/stl/ground.stl"); m.apply_transform(R_("x", 90))
        m.apply_translation(-m.bounds.mean(0)*[1, 1, 0]-[0, 0, m.bounds[0][2]]); m.export(f"{H}/print/{n}.stl")
    print("printed", round(sum(v["grams"]*v["number"] for v in out.values())), "g; tower", round(T1-T0), "mm, top", round(T1), "mm above the ground, plate", round(B0)); json.dump(out, open(H+"/parts.json", "w"), indent=1)
