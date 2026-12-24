"""The small cart of the wheel test and the common plate with the scoop test's pieces.  python cart.py [slice]
Millimetres. Cart: x forward, z = 0 at the axles = the salt when the wheels are sunk to their axles. Screws M3x8 cut their own thread in PLA (2.7 mm hole)."""
import os, sys, json, zipfile, tempfile, numpy as np, trimesh
from shapely.geometry import box, Point; from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); EX = trimesh.creation.extrude_polygon; RHO = 1.24e-3
U = lambda *m: trimesh.boolean.union(list(m), engine='manifold'); X = lambda a, *b: trimesh.boolean.difference([a, *b], engine='manifold')
D, W, RIB, WB, IN, T = 40., 18., .8, 100., 44., 6.                 # wheel, width, ribs, wheelbase, width over the ears, thickness of an ear
GAP, WEB, PIN, PH = .5, 3., 10., 1.5                                # wheel to ear, web under the screw head, pin circle radius, pin hole (paperclip 0.9 to 1.0 mm)
def bar(p, q, r, n=32):
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q-p); c = trimesh.creation.cylinder(r, L, sections=n); c.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], (q-p)/L)); c.apply_translation((p+q)/2); return c
def wheel():
    """lies on its inner side. Inner face z 0, screw head sits on the web in a round well. 4 holes for the paperclip go right through"""
    a = np.linspace(0, 2*np.pi, 21)[:-1]; rib = [trimesh.transformations.rotation_matrix(t, [0, 0, 1]) for t in a]
    from shapely.affinity import rotate
    disc = unary_union([Point(0, 0).buffer(D/2-RIB, 64)]+[rotate(box(D/2-RIB-1, -.8, D/2, .8), np.degrees(t), origin=(0, 0)) for t in a])
    m = EX(disc, W); h = [bar((PIN*np.cos(t), PIN*np.sin(t), -1), (PIN*np.cos(t), PIN*np.sin(t), W+1), PH/2, 16) for t in np.arange(4)*np.pi/2]
    return X(m, bar((0, 0, -1), (0, 0, W+1), 1.7), bar((0, 0, WEB), (0, 0, W+1), 3.6), *h)
def frame():
    """a flat plate for the coins with four ears and a post for the thread. Its under side is 14 mm above the salt, only the ear tips dip in. Printed upside down, no supports"""
    F, TOP, L = 14., 17., WB+30
    p = [trimesh.creation.box(bounds=[[-L/2, -IN/2, F], [L/2, IN/2, TOP]])]; cut = []; up = lambda y1: [[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0], [0, 0, 0, 1]]
    for sx in (-1, 1):
        for sy in (-1, 1):
            y = max(sy*IN/2, sy*(IN/2-T)); e = EX(unary_union([Point(sx*WB/2, 0).buffer(4.5, 32), box(sx*WB/2-4.5, 0, sx*WB/2+4.5, F+1)]), T); e.apply_transform(up(y)); p.append(e)
            cut += [bar((sx*WB/2, sy*(IN/2+1), 0), (sx*WB/2, sy*(IN/2-T-1), 0), 1.35), bar((sx*WB/2, sy*(IN/2+1), PIN), (sx*WB/2, sy*(IN/2-T-1), PIN), PH/2, 16)]
    n = EX(unary_union([box(L/2-7, 5, L/2, F+1), Point(L/2-3.5, 5).buffer(3.5, 24)]), 5.); n.apply_transform(up(2.5)); p.append(n); cut.append(bar((L/2-3.5, -9, 5), (L/2-3.5, 9, 5), 1.))      # the eye for the thread, 5 mm over the salt
    return X(U(*p), *cut)
def screw(): return U(bar((0, 0, 0), (0, 0, 3), 2.75), bar((0, 0, .2), (0, 0, -8), 1.45))
def assembled(blocked=True):
    o = [('frame', frame())]; w = wheel()
    for sx in (-1, 1):
        for sy in (-1, 1):
            Q = np.array([[1, 0, 0, sx*WB/2], [0, 0, sy, sy*(IN/2+GAP)], [0, -sy, 0, 0], [0, 0, 0, 1.]]); a = w.copy(); a.apply_transform(Q); o.append((f'wheel{sx}{sy}', a)); s = screw(); s.apply_translation([0, 0, WEB]); s.apply_transform(Q); o.append((f'screw{sx}{sy}', s))
            if blocked: y0 = sy*(IN/2-T-1); y1 = sy*(IN/2+GAP+W+9); o.append((f'pin{sx}{sy}', U(bar((sx*WB/2, y0, PIN), (sx*WB/2, y1, PIN), .5, 16), bar((sx*WB/2, y1, PIN-.4), (sx*WB/2, y1, PIN+14), .5, 16))))
    return o
def onplate(): f = frame(); f.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); f.apply_translation(-f.bounds[0]); return f
def scoops():
    """the seven pieces, taken as they are from the other test's file"""
    n = ['block', 'plate', 'guide', 'scoop', 'flat_scoop', 'small_scoop', 'plough']; g = json.load(open(H+'/../table_test/grams.json')); b = trimesh.load(H+'/../table_test/table_test_plate.stl').split(only_watertight=True); o = []
    for m in b:
        q = m.volume*RHO; k = min(g, key=lambda k: abs(g[k]-q)); assert abs(g[k]-q) < .05, (k, q); o.append((k, m))
    assert sorted(k for k, _ in o) == sorted(n), [k for k, _ in o]; return o
def plate():
    """scoop pieces where they are (x 61 to 195, y 68 to 188), wheels in a row behind them, the frame in front. All 6 mm or more apart"""
    o = scoops(); f = onplate(); f.apply_translation([63, 14, 0]); o.append(('cart_frame', f))
    for i in range(4): m = wheel(); m.apply_translation([57+i*47, 218, 0]); o.append((f'cart_wheel_{i+1}', m))
    return o
def near(P):
    q = {n: unary_union([box(*m.bounds[0][:2], *m.bounds[1][:2])]) for n, m in P}; k = list(q); return min((round(q[a].distance(q[b]), 1), a, b) for i, a in enumerate(k) for b in k[i+1:])
if __name__ == '__main__':
    w, f = wheel(), frame(); print('wheel', w.is_watertight, round(w.volume*RHO, 1), 'g solid', w.extents.round(1), '| frame', f.is_watertight, len(f.split()), round(f.volume*RHO, 1), 'g', f.bounds.round(1).tolist())
    A = assembled(); bad = []
    for i, (n, a) in enumerate(A):
        for k, b in A[i+1:]:
            v = trimesh.boolean.intersection([a, b], engine='manifold').volume
            if v > .01: bad.append((n, k, round(v, 1)))
    print('overlaps, mm3 (a screw cuts its thread in the frame, nothing else may be here):', bad)
    P = plate(); B = np.array([m.bounds for _, m in P]); print('common plate:', len(P), 'pieces, closed', all(m.is_watertight for _, m in P), '| from', B[:, 0].min(0).round(1), 'to', B[:, 1].max(0).round(1), '| nearest boxes', near(P), '|', round(sum(m.volume for _, m in P)*RHO, 1), 'g solid')
    trimesh.util.concatenate([m for _, m in P]).export(H+'/table_plate_common.stl')
    if 'slice' in sys.argv:
        R = os.path.abspath(H+'/../../..'); sys.path.insert(0, R+'/base'); from tools import ready_to_print as T
        old = T.part_settings; T.part_settings = lambda job, n: dict(old(job, n), **({} if n.startswith('cart_') else {'sparse_infill_density': '100%', 'sparse_infill_pattern': 'zig-zag'}))      # scoops as strong as in their own file, only the cart is light
        sys.path.insert(0, H+'/../table_test'); from pieces import prop; P = [(n, prop(m) if n == 'plough' else m) for n, m in P]; print('nearest boxes with the post at the plough', near(P))
        with tempfile.TemporaryDirectory(dir=R) as d:
            f = d+'/table_plate_common_PLA.3mf'; T.write(f, [(n, m.vertices, m.faces) for n, m in P], None)
            with zipfile.ZipFile(f, 'a') as z: z.writestr('Metadata/model_settings.config', '<config>'+''.join(f'<object id="{2*i+2}"><metadata key="name" value="{n}"/></object>' for i, (n, _) in enumerate(P))+'</config>')
            j = T.Job(os.path.relpath(f, R), 'PLA', brim=['scoop', 'small_scoop', 'flat_scoop', 'plough'], brim_mm=4., walls=2, infill=10, more={'layer_height': '0.24'}, out=os.path.relpath(H, R)); T.make(j); r = T.check(j, pictures=H+'/img')
        r['bad'] += [f'not solid: {n} {x}' for n, x in r['filled'].items() if not n.startswith('cart_') and not .93 <= x <= 1.07]
        json.dump(r, open(H+'/slicer.json', 'w'), indent=1); print({k: r.get(k) for k in ('time_h', 'grams', 'printed_box', 'filled', 'supports', 'on_the_plate_mm2', 'warnings', 'notes', 'bad')})
