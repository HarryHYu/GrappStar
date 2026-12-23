"""The three drawings of the page "What comes next" as plain meshes for ways.html.  python export.py OUT.json
Needs cadquery, trimesh, manifold3d. Nothing is changed: the parts come from the three teams' own drawings."""
import json, math, os, subprocess, sys
import numpy as np, trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
NV = os.path.join(HERE, '..', '..', '..', 'next_version')


def pack(m):
    return dict(v=np.round(m.vertices, 2).ravel().tolist(), f=m.faces.ravel().tolist())


def launcher():
    sys.path.insert(0, NV + '/light_launcher/round2')
    import check as C, parts as P
    o = {n: C.mesh(w) for n, w in P.assembled().items() if n != 'red_bar'}
    X = np.linalg.inv(C.deck_inv())
    s = C.scoop(.60)
    s = C.mv(s, (C.seat(s, C.mesh(P.pusher())), 0, 0))
    s.apply_transform(X)
    spring = C.spring(0)
    spring.apply_transform(X)
    return {**o, 'scoop': s, 'spring': spring, 'deck': C.mesh(P.box(-30, P.WX + P.BX - 4.1, -75, 75, -8, -.1))}


def scoop():
    sys.path.insert(0, NV + '/one_scoop')
    import scoop_cad as S
    p = S.par()
    m, e, tip = S.solid(p), S.eye(p), np.array([p['L'], 0, 0])
    m.apply_transform(trimesh.transformations.rotation_matrix(math.atan2(e[2], e[0] - tip[0]), [0, 1, 0]))   # stands on nose and line end
    m.apply_translation((0, 0, -m.bounds[0][2]))
    return {'scoop': m}


def screw():
    sys.path.insert(0, NV + '/set_before')
    import kit as K
    c, _ = K.coupler()
    o = dict(base=K.base(), carriage=K.carriage(0.), motor_floor=K.floor(0.), motor=K.motor(0.), coupler=c, screw=K.screw(),
             bottle=K.cyl(42, K.Z_TRAY + K.TRAY + .2, K.Z_TRAY + K.TRAY + 250))
    for i, (r, s) in enumerate(zip(K.rails(), (-1, 1))):
        o['rail%d' % i] = K.rail_cut(r, s)
    return o


if __name__ == '__main__':
    if len(sys.argv) == 3:                                          # one drawing in its own process: their modules have the same names
        json.dump({k: pack(m) for k, m in globals()[sys.argv[2]]().items()}, open(sys.argv[1], 'w'))
    else:
        out, jobs = sys.argv[1], ('screw', 'scoop', 'launcher')
        runs = [subprocess.Popen([sys.executable, '-B', __file__, f'{out}.{j}', j]) for j in jobs]
        assert not any([r.wait() for r in runs])
        json.dump({j: json.load(open(f'{out}.{j}')) for j in jobs}, open(out, 'w'))
        [os.remove(f'{out}.{j}') for j in jobs]
        print({j: list(v) for j, v in json.load(open(out)).items()})
