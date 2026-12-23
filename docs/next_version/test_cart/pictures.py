"""python pictures.py   the cart with 5 kg of bottles, the building steps, the parts as they are printed. Drawn point by point, so nothing hides wrongly."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from cart import *
COL = dict(deck="#5b87a8", wheel="#565d66", axle="#c9a227", pin="#d0562f", screw="#111111", bottle="#a9d3ea")
def moved(m, *d): m = m.copy(); m.apply_translation(d); return m
def view(ms, az, el, px=7., lim=None):
    """orthographic picture with a depth buffer: every triangle is filled with points"""
    a, e = math.radians(az), math.radians(el); f = np.array([math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)]); r = np.array([-math.sin(a), math.cos(a), 0]); u = np.cross(f, r); lamp = f*.6+u*.7-r*.4; lamp /= np.linalg.norm(lamp); allv = np.vstack([m.vertices for _, m in ms]); X, Y = allv@r, allv@u
    x0, x1, y0, y1 = lim or (X.min()-4, X.max()+4, Y.min()-4, Y.max()+4); w, h = int((x1-x0)*px), int((y1-y0)*px); Z = np.full(w*h, -1e9); C = np.ones((w*h, 3)); N = np.zeros((w*h, 3)); K = np.full(w*h, -1)
    for i, (k, m) in enumerate(ms):
        keep = m.face_normals@f > 1e-6; t = m.triangles[keep]; nn = m.face_normals[keep]; P = np.stack([(t@r-x0)*px, (y1-t@u)*px, t@f], 2)
        for T_, q in zip(P, nn):
            lo = np.maximum(np.floor(T_[:, :2].min(0)).astype(int), 0); hi = np.minimum(np.ceil(T_[:, :2].max(0)).astype(int)+1, (w, h))
            if (hi <= lo).any(): continue
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0])+.5, np.arange(lo[1], hi[1])+.5); (ax, ay, az_), (bx, by, bz), (cx, cy, cz) = T_; d = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(d) < 1e-9: continue
            l1 = ((by-cy)*(gx-cx)+(cx-bx)*(gy-cy))/d; l2 = ((cy-ay)*(gx-cx)+(ax-cx)*(gy-cy))/d; l3 = 1-l1-l2; ok = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6); z = l1*az_+l2*bz+l3*cz; ix = (gy-.5).astype(int)*w+(gx-.5).astype(int); ix, z = ix[ok], z[ok]; g = z > Z[ix]; ix = ix[g]; Z[ix] = z[g]; N[ix] = q; K[ix] = i; C[ix] = np.array(matplotlib.colors.to_rgb(COL[k]))*(.42+.58*max(0, q@lamp))
    Z, K, N, C = Z.reshape(h, w), K.reshape(h, w), N.reshape(h, w, 3), C.reshape(h, w, 3); edge = np.zeros((h, w), bool)
    for ax in (0, 1): j = (np.diff(K, axis=ax) != 0) | (np.abs(np.diff(Z, axis=ax)) > 2.5) | ((np.diff(N, axis=ax)**2).sum(2) > .35); edge[(slice(None, -1), slice(None)) if ax == 0 else (slice(None), slice(None, -1))] |= j
    C[edge] *= .35; to = lambda p: ((np.dot(p, r)-x0)*px, (y1-np.dot(p, u))*px); return C, to
def screw_at(sx, sy, dz=0): y = sy*(HALF-EAR/2); return add(cyl(2.8, R-12+dz, R-9.4+dz, sx*XA, y), cyl(1.5, R-9.5+dz, R-1.4+dz, sx*XA, y))
def cart(lock=True, bottles=False):
    o = [("deck", deck())]
    for sx in (-1, 1):
        for sy in (-1, 1): o += [("wheel", place(wheel(), sx, sy)), ("axle", put_axle(sx, sy)), ("screw", screw_at(sx, sy))]+([("pin", put_pin(sx, sy))] if lock else [])
    return o+([("bottle", b) for b in bottles_()] if bottles else [])
def bottles_():
    o = []
    for y, z in ((-44.2, TOP+44), (44.2, TOP+44), (0, TOP+44+76.4)):
        a = np.array([[-150, 40], [-146, 44], [70, 44], [110, 30], [128, 15], [150, 15], [150, 0], [-150, 0]]); m = trimesh.creation.revolve(np.c_[a[::-1, 1], a[::-1, 0]], sections=64); m.fix_normals(); m.invert() if m.volume < 0 else None; m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0])); m.apply_translation((0, y, z)); o.append(m)
    return o
def note(ax, to, p, t, at, **k): ax.annotate(t, to(p), xytext=at, textcoords="axes fraction", fontsize=k.get("fs", 16), ha=k.get("ha", "center"), va="center", arrowprops=dict(arrowstyle="-", lw=1.1, color="k", shrinkB=0), bbox=dict(fc="w", ec="none", pad=1.5))
def main():
    f = plt.figure(figsize=(14, 7.2)); A = f.add_axes([.0, .06, .53, .84]); C, to = view(cart(True, True), -52, 24, 4); A.imshow(C); f.text(.265, .915, "5 kg: three full 1.5 litre bottles, tied on. Wheels locked", ha="center", fontsize=17)
    ax = f.add_axes([.54, .06, .45, .84]); C, to2 = view(cart(True), -52, 28, 5); ax.imshow(C); f.text(.765, .915, "The empty cart", ha="center", fontsize=17)
    note(ax, to2, (TIE[0]+6, -5, TIE[1]-8), "hole for the cord", (.86, .02)); note(ax, to2, (XA-PR, -110, R+6), "locking pin, lever up", (.3, .02)); note(ax, to2, (-XA, -109, R-4), "axle", (.06, .12)); note(ax, to2, (-80, 66, TOP), "windows for the string", (.15, .99))
    for q in (A, ax): q.axis("off")
    f.savefig(HERE+"/img/cart.png", dpi=120); plt.close(f)
def steps():
    f = plt.figure(figsize=(15, 5.4)); sx, sy = 1, -1; near = cut(deck(), box(-200, 25, -200, 200, 0, 99), box(-200, 200, -20, 200, 0, 99)); w = place(wheel(), sx, sy)
    P = [("1  Wheel and axle on", [("deck", near), ("wheel", moved(w, 0, -28, 0)), ("axle", moved(put_axle(sx, sy), 0, -75, 0))], -60, 24), ("2  Turn over, one screw", None, 0, 0), ("3  Lock: push the pin in", [("deck", near), ("wheel", w), ("axle", put_axle(sx, sy)), ("pin", moved(put_pin(sx, sy, False), 0, -45, 0))], -60, 24), ("4  Lever up: locked", [("deck", near), ("wheel", w), ("axle", put_axle(sx, sy)), ("pin", put_pin(sx, sy))], -60, 24)]
    up = lambda m: (lambda q: (q.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])), q)[1])(m.copy()); P[1] = (P[1][0], [(k, up(m)) for k, m in (("deck", near), ("wheel", w), ("axle", put_axle(sx, sy)), ("screw", screw_at(sx, sy, -32)))], 60, 38)
    for i, (t, ms, a, e) in enumerate(P): ax = f.add_axes([.005+.25*i, .02, .24, .86]); C, _ = view(ms, a, e, 5); ax.imshow(C); ax.axis("off"); f.text(.125+.25*i, .93, t, ha="center", fontsize=15.5)
    f.savefig(HERE+"/img/steps.png", dpi=120); plt.close(f)
def parts():
    f = plt.figure(figsize=(14, 4.6)); P = printed()
    for i, (k, t, wd) in enumerate((("deck", "deck (1), top side down", .4), ("wheel", "wheel (4)", .24), ("axle", "axle (4)", .15), ("pin", "locking pin (4)", .17))):
        ax = f.add_axes([[.0, .42, .68, .84][i], .02, [.41, .25, .13, .15][i], .84]); C, _ = view([(k, P[k])], -60, 38, [4, 6, 12, 12][i]); ax.imshow(C); ax.axis("off"); f.text([.2, .545, .745, .915][i], .93, t, ha="center", fontsize=17)
    f.savefig(HERE+"/img/parts.png", dpi=110); plt.close(f)
if __name__ == "__main__": [dict(cart=main, steps=steps, parts=parts)[k]() for k in (sys.argv[1:] or ("cart", "steps", "parts"))]
