"""Twelve pictures for the page "The dart in one evening", from the real shapes, seen from the side the hands see.  python pictures.py [numbers]"""
import sys, numba, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from paths import *
OR, YE, GR, LG, RED, CARD = "#ef8f3a", "#f2c14e", "#9aa1a9", "#cfd6dd", "#d0021b", "#c9a06a"; plt.rcParams["font.family"] = ["Liberation Sans"]
@numba.njit(cache=False)
def raster(P, nn, idx, col, lamp, w, h, Z, C, N, K):
    for t in range(len(P)):
        ax, ay, az = P[t, 0]; bx, by, bz = P[t, 1]; cx, cy, cz = P[t, 2]; d = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d) < 1e-12: continue
        x0, x1 = max(int(np.floor(min(ax, bx, cx))), 0), min(int(np.ceil(max(ax, bx, cx)))+1, w); y0, y1 = max(int(np.floor(min(ay, by, cy))), 0), min(int(np.ceil(max(ay, by, cy)))+1, h); sh = .42+.58*max(0., nn[t, 0]*lamp[0]+nn[t, 1]*lamp[1]+nn[t, 2]*lamp[2])
        for y in range(y0, y1):
            for x in range(x0, x1):
                l1 = ((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/d; l2 = ((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/d; l3 = 1-l1-l2
                if l1 < -1e-6 or l2 < -1e-6 or l3 < -1e-6: continue
                z = l1*az+l2*bz+l3*cz
                if z > Z[y, x]: Z[y, x] = z; K[y, x] = idx[t]; N[y, x] = nn[t]; C[y, x] = col[t]*sh
def view(ms, az, el, w=1050, h=500, pad=9):
    a, e = math.radians(az), math.radians(el); f = np.array([math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)]); r = np.array([-math.sin(a), math.cos(a), 0]); u = np.cross(f, r); lamp = f*.6+u*.7-r*.4; lamp /= np.linalg.norm(lamp)
    V = np.vstack([m.vertices for m, _ in ms]); X, Y = V@r, V@u; px = min(w/(np.ptp(X)+2*pad), h/(np.ptp(Y)+2*pad)); cx, cy = (X.max()+X.min())/2, (Y.max()+Y.min())/2; T, NN, I, CC = [], [], [], []
    for i, (m, c) in enumerate(ms): k = m.face_normals@f > 1e-6; t = m.triangles[k]; T.append(np.stack([(t@r-cx)*px+w/2, h/2-(t@u-cy)*px, t@f], 2)); NN.append(m.face_normals[k]); I.append(np.full(k.sum(), i)); CC.append(np.tile(matplotlib.colors.to_rgb(c), (k.sum(), 1)))
    Z = np.full((h, w), -1e9); C = np.ones((h, w, 3)); N = np.zeros((h, w, 3)); K = np.full((h, w), -1); raster(np.concatenate(T), np.concatenate(NN), np.concatenate(I), np.concatenate(CC), lamp, w, h, Z, C, N, K); E = np.zeros((h, w), bool)
    for ax in (0, 1): j = (np.diff(K, axis=ax) != 0) | (np.abs(np.diff(Z, axis=ax)) > 1.2) | ((np.diff(N, axis=ax)**2).sum(2) > .4); E[(slice(None, -1), slice(None)) if ax == 0 else (slice(None), slice(None, -1))] |= j
    C[E] *= .4; return C, lambda p: ((np.dot(p, r)-cx)*px+w/2, h/2-(np.dot(p, u)-cy)*px)
def mv(m, d): m = (M(m) if isinstance(m, str) else m).copy(); m.apply_translation(d); return m
def arrow(a, b, r=1.):
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d); h = min(5*r, .5*L); c = trimesh.creation.cylinder(r, L-h, sections=20); c.apply_translation((0, 0, (L-h)/2)); k = trimesh.creation.cone(2.4*r, h, sections=24); k.apply_translation((0, 0, L-h)); m = trimesh.util.concatenate([c, k]); m.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d/L)); m.apply_translation(a); return m
def flip(m): m = (M(m) if isinstance(m, str) else m).copy(); m.apply_transform(np.diag([1., -1, -1, 1])); return m
def turn(m, s, deg, piv): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 1, 0], piv)); return m
def corner(s, d=3., L=7., x0=146.): from shapely.geometry import Polygon; p = trimesh.creation.extrude_polygon(Polygon([(x0-.3, 21.6), (x0-.3, 21-d), (x0+L, 21.3)] if s > 0 else [(x0-.3, -21.6), (x0+L, -21.3), (x0-.3, -21+d)]), 24); p.apply_translation((0, 0, -10)); return p
G = lambda *n: [(M(a) if isinstance(a, str) else a, GR if a == "frame" else LG) for a in n]; INS = M("inserts").split(only_watertight=False)
SH = ["coupler_L", "coupler_R"]; BODY = ["frame", "leg_carrier", "deck", "deck2"]+SH; CL = BODY+["hatch", "cover_belly", "cover_top", "tail_plate"]
def steps(): 
    hs = near(23, 0, -14); D = arm("L"); tl = [near(155, 15, 3), near(155, -15, 3)]; cs = near(38, 24, 9)
    # number: parts, camera, labels (text, point in space, place in the picture 0..1)
    yield 1, [(flip("frame"), GR), (flip("leg_carrier"), OR), (flip("jst_loop"), OR), (flip("jst_charge"), OR), (flip(hs), OR), (mv("drill_leg_L_auger", (0, 48, -12)), LG)], (65, 38), [("deep square hole", (33, 0, 14), (.36, .03)), ("small round hole", (23, 0, 17), (.82, .01)), ("two square holes", (156, -4, 8), (.15, .84)), ("open end: 27 mm deep", (60, 71, -1), (.60, .95))]
    d = lambda n, k: (mv(n, (k, 0, 0))); P = arm("L"); yield 2, [(M(P[0]), LG), (d(P[1], 42), OR), (mv(M(P[2]), (22, 0, 0)), RED), (arrow((100, 23, 32), (72, 23, 32)), RED)], (62, 22), [("paperclip wire, last", tuple(M(P[2]).centroid+np.array([22, 0, 8])), (.70, .08)), ("drill", (135, 23, 14), (.18, .90)), ("arm", (50, 26, 11), (.88, .90))]
    yield 3, G("frame")+[(mv(i, (0, 16*np.sign(i.centroid[1]), 0) if i.centroid[0] < 60 and abs(i.centroid[1]) > 5 else (16, 0, 0) if i.centroid[0] > 100 else (0, 0, -16)), OR) for i in INS], (52, 14), [("1 each side", (38.5, 40, 9), (.88, .10)), ("2 at the tail", (170, 15, 3), (.12, .08)), ("1 below, near the nose", (23, 0, -30), (.72, .95))]
    r1 = roll(33, -14.5+.8); yield 4, [(flip("frame"), GR), (mv(flip("leg_carrier"), (0, 0, 40)), OR), (mv(flip(hs), (0, 0, 62)), "#333333"), (arrow((52, 0, 58), (52, 0, 36)), RED)], (62, 30), [("holder, card roll inside", (36, 5, 48), (.27, .10)), ("screw last", tuple(flip(hs).centroid+np.array([0, 0, 62])), (.92, .06)), ("foot to the nose", (24, 4, 54), (.90, .42)), ("belly up", (120, 0, 19), (.15, .45))]
    r2 = roll(50, 26); yield 5, G("frame")+[(r2, CARD), (mv("coupler_L", (0, 26, 0)), OR), (mv("coupler_R", (0, -26, 0)), OR), (arrow((50, 0, 82), (50, 0, 64)), RED)], (52, 34), [("card roll 2", (50, 0, 50), (.80, .12)), ("flat side up", (50, 46, 14), (.93, .72)), ("small hole first", (50, 33, 11), (.62, .95))]
    A = [turn(M(n), 1, 24, [50, 23, 11]) for n in D]; yield 6, G("frame")+[(m, LG) for m in A]+[(corner(1), OR)], (68, 24), [("file here", (147, 21, 4), (.12, .10)), ("arm only pushed on, no cap", (50, 33, 14), (.72, .93))]
    yield 7, G("frame", *SH)+[(mv("deck", (62, 0, -5)), OR), (mv("deck2", (74, 0, 9)), YE), (arrow((250, 24, 6), (225, 24, 6)), RED)], (48, 36), [("lower tray: broad tongue in front", (118, 8, -4), (.60, .95)), ("upper tray: 4 windows", (190, 0, 18), (.27, .06))]
    yield 8, G(*BODY)+[(mv("hatch", (4, 0, 24)), OR), (arrow((62, 0, 52), (62, 0, 38)), RED), (arrow((66, 14, 24), (54, 14, 24)), RED)], (52, 38), [("1 down, 2 forward", (62, 0, 50), (.30, .06)), ("two thin tongues to the nose", (47, 6, 36), (.72, .95))]
    yield 9, G(*BODY, "hatch")+[(mv("cover_top", (62, 0, 16)), OR), (mv("cover_belly", (44, 0, -26)), YE), (mv("tail_plate", (120, 0, 0)), OR)]+[(mv(t, (142, 0, 0)), "#333333") for t in tl]+[(arrow((255, 30, 20), (235, 30, 20)), RED)], (55, 22), [("top cover: long groove", (170, 0, 36), (.42, .05)), ("belly cover: smooth", (110, 10, -44), (.72, .84)), ("tail cover last, 2 screws", (278, 15, 0), (.22, .99))]
    yield 10, G(*CL)+[(mv("righting_leg", (0, 0, 30)), OR), (arrow((95, 0, 78), (95, 0, 58)), RED)], (55, 30), [("wide end to the tail", (150, 10, 50), (.17, .06)), ("two ears into the gaps", (33, 10, 45), (.80, .08))]
    c = mv("leg_coupler_L", (0, 22, 0)); q = trimesh.creation.cylinder(1.5, 8, sections=32); q2 = trimesh.creation.cylinder(2.75, 3, sections=32); q2.apply_translation((0, 0, 5.5)); q = trimesh.util.concatenate([q, q2]); q.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], [0, 1, 0])); q.apply_translation((33, 36, 14.5))
    yield 11, G(*CL, "righting_leg")+[(mv(n, (14, 14, 0)), LG) for n in D]+[(c, OR), (q, "#333333"), (mv("cap_L", (0, 52, 0)), YE), (mv(cs, (0, 72, 0)), "#333333")], (28, 30), [("1 arm", (64, 40, 12), (.12, .45)), ("2 six-sided piece, screw as handle", (33, 34, 17), (.62, .06)), ("3 cap, then the same screw", (40, 78, 12), (.45, .95))]
    L = turn(M("righting_leg"), 1, -178, [33, 0, 14.5]); FR = [M(a) for a in CL+["cap_L", "cap_R", "leg_coupler_L", "leg_coupler_R"]]; Z = [turn(M(n), 1, 49.75, [50, 0, 11]) for s in "LR" for n in arm(s)]
    yield 12, [(m, GR if i == 0 else LG) for i, m in enumerate(FR)]+[(L, OR)]+[(m, YE) for m in Z], (62, 16), [("leg, swung over the nose", (-30, 0, 16), (.78, .06)), ("both drills down", (95, 26, -45), (.18, .95))]
if __name__ == "__main__":
    want = [int(x) for x in sys.argv[1:]]
    for n, ms, cam, L in steps():
        if want and n not in want: continue
        C, to = view(ms, *cam); f = plt.figure(figsize=(7, 3.75), dpi=110); ax = f.add_axes([0, 0, 1, 1]); ax.imshow(C, extent=(0, 1050, 500, 0)); ax.set_xlim(0, 1050); ax.set_ylim(532, -30); ax.axis("off")
        T_ = [ax.annotate(t, to(p), xytext=(at[0]*1050, at[1]*500), textcoords="data", fontsize=21, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=1.8, color="k", shrinkB=0), bbox=dict(fc="w", ec="none", pad=2)) for t, p, at in L]; f.canvas.draw()
        for q in T_: b = matplotlib.text.Text.get_window_extent(q); k = 1050/f.bbox.width; x0, x1 = b.x0*k, b.x1*k; q.set_x(q.xyann[0]+max(0, 12-x0)-max(0, x1-1038))
        f.savefig(f"{HERE}/img/{n:02d}.png"); plt.close(f)
    from PIL import Image; F = [Image.open(f"{HERE}/img/{i:02d}.png") for i in range(1, 13) if os.path.exists(f"{HERE}/img/{i:02d}.png")]; w, h = F[0].size; s = Image.new("RGB", (w*3, h*4), "white"); [s.paste(q, (i % 3*w, i//3*h)) for i, q in enumerate(F)]
    if os.environ.get("SHEET"): s.resize((w*2, h*8//3)).save(os.environ["SHEET"])
