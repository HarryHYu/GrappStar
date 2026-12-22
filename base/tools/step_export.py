"""Faceted STEP export: one STEP per part (local frame) and one assembly STEP with every part placed at a state.

python -m tools.step_export OUT [--only demo] [--state '{"t": 0}'] [--parts a,b] [--jobs 4] [--no-assembly]

Each part mesh becomes planar faces (OCP): small coplanar groups of triangles are merged into one polygon face, the
rest stay triangles; vertices and edges are shared, so the shell is closed without sewing (a mesh simplified by 0.02 mm
and sewing like kedge/meshstep.py are the fallbacks). A part of several bodies, or with closed cavities, becomes one
solid for each body, with its cavities as inner shells. Writes OUT/step/<name>.step, OUT/step/assembly_rest.step (state = first
timeline state, the rest state, unless --state is given) and OUT/step/step_report.json. Every file is read back
with build123d and checked: each part file for a valid shape and its volume against the part; the assembly file for
one named child per part, each child's volume against its own part (not only the total). An invalid file does not
stop the run (every other file is still written), but the exit code is 2 when any part or the assembly reimports
invalid, 1 when an export crashed, else 0.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from tools.pack import only_list  # noqa: E402

VOL_TOL = 0.01          # relative volume difference allowed on reimport
FACET_MAX_EDGES = 48    # merge coplanar triangles only while the polygon stays small (big polygons slow STEP I/O)

_JOB = {}               # per process: set by _init


# ---------------------------------------------------------------------------------------------- mesh -> solid
def _clean(v, f, tol=1e-4):
    """Merge vertices closer than tol and drop the triangles that collapse."""
    v = np.asarray(v, float)
    q = np.round(v / tol).astype(np.int64)
    _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    f = inv.reshape(-1)[np.asarray(f, np.int64)]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return v[idx], f[ok]


SIMPLIFY = 0.02         # mm: last try before sewing, for a body whose tiny slivers no exact method can turn into faces


def _clean_own(v, f, tol=1e-4):
    """Like _clean, but only along edges: two surfaces that touch in a line keep their own points there."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v, f = np.asarray(v, float), np.asarray(f, np.int64)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = e[np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) < tol]
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2), directed=False)
    _, idx = np.unique(lab, return_index=True)
    f = lab[f]
    return v[idx], f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]


def _simplified(v, f):
    from cad.lib import prim
    return _clean_own(*prim.mesh_of(prim.from_mesh(v, f).simplify(SIMPLIFY)))


def _facet_loops(v, f, fc, normal):
    """Boundary loops of a coplanar triangle group, outer first, or None when it is not a simple polygon (+ holes)."""
    de = set()
    for a, b, c in f[fc]:
        de |= {(a, b), (b, c), (c, a)}
    bnd = [(a, b) for a, b in de if (b, a) not in de]
    if len(bnd) > FACET_MAX_EDGES:
        return None
    nxt = {}
    for a, b in bnd:
        if a in nxt:
            return None                          # pinched vertex
        nxt[a] = b
    loops = []
    while nxt:
        a0, b = nxt.popitem()
        loop = [a0]
        while b != a0:
            if b not in nxt:
                return None
            loop.append(b)
            b = nxt.pop(b)
        loops.append(loop)
    ax = int(np.argmax(np.abs(normal)))
    i, j = [k for k in range(3) if k != ax]
    sgn = np.sign(normal[ax])

    def area(lp):
        p = v[lp]
        return 0.5 * sgn * np.sum(p[:, i] * np.roll(p[:, j], -1) - np.roll(p[:, i], -1) * p[:, j])

    ar = [area(lp) for lp in loops]
    outer = [k for k, a in enumerate(ar) if a > 0]
    if len(outer) != 1:
        return None
    return [loops[outer[0]]] + [lp for k, lp in enumerate(loops) if k != outer[0]]


def _build(v, f, merge=True):
    """Shared vertices and edges, planar faces, shell closed without sewing. Returns (TopoDS_Solid, face count)."""
    import trimesh
    from OCP.BRep import BRep_Builder
    from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeSolid,
                                    BRepBuilderAPI_MakeVertex, BRepBuilderAPI_MakeWire)
    from OCP.gp import gp_Pnt
    from OCP.TopoDS import TopoDS, TopoDS_Shell
    V = [BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float, p))).Vertex() for p in v]
    E = {}

    def edge(a, b):
        k = (a, b) if a < b else (b, a)
        e = E.get(k)
        if e is None:
            e = E[k] = BRepBuilderAPI_MakeEdge(V[k[0]], V[k[1]]).Edge()
        return e if a < b else TopoDS.Edge(e.Reversed())

    def wire(loop):
        mw = BRepBuilderAPI_MakeWire()
        for a, b in zip(loop, loop[1:] + loop[:1]):
            mw.Add(edge(a, b))
        return mw.Wire()

    B = BRep_Builder()
    sh = TopoDS_Shell()
    B.MakeShell(sh)
    done = np.zeros(len(f), bool)
    n_faces = 0
    if merge:
        tm = trimesh.Trimesh(v, f, process=False)
        for fc, nrm in zip(tm.facets, tm.facets_normal):
            loops = _facet_loops(v, f, fc, nrm)
            if loops is None:
                continue
            mf = BRepBuilderAPI_MakeFace(wire(loops[0]), True)
            if not mf.IsDone():
                continue
            for lp in loops[1:]:
                mf.Add(wire(lp))
            B.Add(sh, mf.Face())
            done[fc] = True
            n_faces += 1
    for a, b, c in f[~done]:
        B.Add(sh, BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(edge(a, b), edge(b, c), edge(c, a)).Wire(), True).Face())
        n_faces += 1
    sh.Closed(True)
    return BRepBuilderAPI_MakeSolid(sh).Solid(), n_faces


def _sewn(v, f, tol=1e-3):
    """Fallback: independent triangles sewn together (like kedge/meshstep.py), slower but tolerant."""
    from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeSolid,
                                    BRepBuilderAPI_Sewing)
    from OCP.gp import gp_Pnt
    from OCP.ShapeFix import ShapeFix_Solid
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    sew = BRepBuilderAPI_Sewing(tol)
    pts = [gp_Pnt(*map(float, p)) for p in v]
    for a, b, c in f:
        poly = BRepBuilderAPI_MakePolygon(pts[a], pts[b], pts[c], True)
        if poly.IsDone():
            fc = BRepBuilderAPI_MakeFace(poly.Wire(), True)
            if fc.IsDone():
                sew.Add(fc.Face())
    sew.Perform()
    ex = TopExp_Explorer(sew.SewedShape(), TopAbs_SHELL)
    ms = BRepBuilderAPI_MakeSolid()
    n = 0
    while ex.More():
        ms.Add(TopoDS.Shell(ex.Current()))
        n += 1
        ex.Next()
    if n == 0:
        raise RuntimeError("sewing produced no shell")
    fix = ShapeFix_Solid(ms.Solid())
    fix.Perform()
    return fix.Solid(), len(f)


def _bodies(v, f):
    """The separate closed surfaces of a mesh, sorted into bodies: list of (outer (v, f), [cavity (v, f), ...]).

    One shell must be ONE connected surface. A part made of several bodies (the dart: hull, motors, prongs, cells) or
    with closed cavities is not valid as one shell, and sewing it loses volume."""
    from manifold3d import Manifold, Mesh
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v, f = np.asarray(v, float), np.asarray(f, np.int64)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])       # the mesh's own topology: bodies that only touch stay apart
    n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2), directed=False)
    if n == 1:
        return [((v, f), [])]
    outer, inner = [], []
    for k in range(n):
        t = f[lab[f[:, 0]] == k]
        if not len(t):
            continue
        used, t = np.unique(t, return_inverse=True)
        w, t = v[used], t.reshape(-1, 3)
        a, b, c = w[t[:, 0]], w[t[:, 1]], w[t[:, 2]]
        vol = float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)
        if abs(vol) > 1e-3:                                # mm3: smaller ones are rounding crumbs of the mesh
            (outer if vol > 0 else inner).append((abs(vol), w, t))
    outer.sort(key=lambda o: o[0])                         # a cavity belongs to the smallest body round it
    out = [((w, t), []) for _, w, t in outer]
    solids = [Manifold(Mesh(w.astype(np.float32), t.astype(np.uint32))) for _, w, t in outer]
    for vol, w, t in inner:
        cav = Manifold(Mesh(w.astype(np.float32), t[:, ::-1].astype(np.uint32)))
        for (_, holes), so in zip(out, solids):
            if (cav ^ so).volume() > 0.5 * vol:
                holes.append((w, t))
                break
        else:
            raise RuntimeError(f"cavity of {vol:.2f} mm3 lies in no body")
    return out


def _with_cavities(solid, holes):
    """A body with its closed cavities: the same solid with one more shell for each of them."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    ms = BRepBuilderAPI_MakeSolid(solid)
    for w, t in holes:
        raw, _ = _build(*_clean(w, t), merge=False)
        ms.Add(TopoDS.Shell(TopExp_Explorer(raw, TopAbs_SHELL).Current()))
    return ms.Solid()


def mesh_to_solid(v, f):
    """(vertices, faces) -> (build123d Solid or Compound of planar faces, method, face count): one solid for each body."""
    from build123d import Compound, Solid
    got = []
    for (w, t), holes in _bodies(v, f):
        s, method, n = _body_to_solid(w, t)
        if holes:
            s = Solid(_with_cavities(s.wrapped, holes))
            n += sum(len(h[1]) for h in holes)
        got.append((s, method, n))
    worst = max((g[1] for g in got), key=METHODS.index)
    return (got[0][0] if len(got) == 1 else Compound(children=[g[0] for g in got])), worst, sum(g[2] for g in got)


METHODS = ("facets", "triangles", "simplified", "sewn")


def _body_to_solid(v, f):
    """One connected closed surface -> (Solid, method, face count). Tries merged facets, then plain triangles, then the
    triangles of the mesh simplified by SIMPLIFY, then sewing; the first valid one wins."""
    from build123d import Solid
    v0, f0 = v, f
    v, f = _clean(v, f)
    last = None
    for method in METHODS:
        try:
            if method == "sewn":
                raw, n = _sewn(v, f)
            elif method == "simplified":
                raw, n = _build(*_simplified(v0, f0), merge=False)
            else:
                raw, n = _build(v, f, merge=(method == "facets"))
            s = Solid(raw)
            if s.volume < 0:
                s = Solid(raw.Reversed())
            if s.is_valid or method == "sewn":
                return s, method, n
        except Exception as e:                   # noqa: BLE001
            last = e
    raise RuntimeError(f"no valid solid ({last})")


def location(M):
    from build123d import Location
    from OCP.gp import gp_Trsf
    M = np.asarray(M, float)
    t = gp_Trsf()
    t.SetValues(*[float(M[i, j]) for i in range(3) for j in range(4)])
    return Location(t)


def check_step(fn, ref_volume, n_solids=None, full=True):
    """Reimport and validate. Returns dict(ok, valid, n_solids, volume, rel_err, error)."""
    from build123d import import_step
    r = dict(file=os.path.basename(fn), ok=False)
    try:
        shp = import_step(fn)
        solids = shp.solids()
        r["n_solids"] = len(solids)
        r["valid"] = bool(shp.is_valid) if full else None
        vol = float(sum(abs(s.volume) for s in solids))
        r["volume"] = round(vol, 2)
        r["rel_err"] = round(abs(vol - ref_volume) / max(ref_volume, 1e-9), 5)
        r["ok"] = r["valid"] is not False and len(solids) > 0 and r["rel_err"] < VOL_TOL
        if n_solids is not None and len(solids) != n_solids:
            r["ok"] = False
            r["error"] = f"{len(solids)} solids, expected {n_solids}"
        elif not r["ok"]:
            r["error"] = ("invalid shape" if r["valid"] is False else "no solid" if not solids
                          else f"volume {vol:.1f} vs {ref_volume:.1f} mm3")
    except Exception as e:                       # noqa: BLE001  report, never fail the pipeline
        r["error"] = f"{type(e).__name__}: {e}"
    return r


def check_assembly_step(fn, ref_volumes: dict) -> dict:
    """Reimport an assembly STEP whose children are labelled by part name and check every child against its own part
    volume (a swapped, missing or empty solid fails even when the total happens to match). Returns dict(ok, n_solids,
    volume, rel_err (of the total), bad: [part: why], error)."""
    from build123d import import_step
    r = dict(file=os.path.basename(fn), ok=False, bad=[])
    try:
        shp = import_step(fn)
        r["n_solids"] = len(shp.solids())
        kids = {}
        for ch in getattr(shp, "children", ()) or ():
            kids.setdefault(ch.label, []).append(ch)
        tot = 0.0
        for name, ref in ref_volumes.items():
            got = kids.pop(name, [])
            if len(got) != 1:
                r["bad"].append(f"{name}: {len(got)} children with this name, expected 1")
                continue
            sol = got[0].solids()
            vol = float(sum(abs(s.volume) for s in sol))
            tot += vol
            err = abs(vol - ref) / max(ref, 1e-9)
            if not sol or err >= VOL_TOL:
                r["bad"].append(f"{name}: {len(sol)} solids, volume {vol:.1f} vs {ref:.1f} mm3")
        for name in kids:
            r["bad"].append(f"{name}: unexpected child")
        ref_tot = sum(ref_volumes.values())
        r["volume"] = round(tot, 2)
        r["rel_err"] = round(abs(tot - ref_tot) / max(ref_tot, 1e-9), 5)
        r["ok"] = not r["bad"]
        if r["bad"]:
            r["error"] = f"{len(r['bad'])} of {len(ref_volumes)} parts wrong: " + "; ".join(r["bad"][:5])
    except Exception as e:                       # noqa: BLE001
        r["error"] = f"{type(e).__name__}: {e}"
    return r


# ---------------------------------------------------------------------------------------------- jobs
def _part_job(name):
    from build123d import export_step
    from cad.lib import prim
    p = _JOB["asm"].parts[name]
    t0 = time.time()
    fn = os.path.join(_JOB["sdir"], f"{name}.step")
    v, f = prim.mesh_of(p.solid)
    r = dict(file=os.path.basename(fn), ok=False)
    try:
        sol, method, n = mesh_to_solid(v, f)
        sol.label = name
        export_step(sol, fn)
        r = check_step(fn, p.solid.volume())
        r.update(method=method, step_faces=n)
    except Exception as e:                       # noqa: BLE001
        r["error"] = f"{type(e).__name__}: {e}"
        r["crashed"] = True
    r.update(part=name, triangles=int(len(f)), seconds=round(time.time() - t0, 2))
    return r


def _assembly_job(names):
    from build123d import Compound, export_step
    from cad.lib import prim
    asm, W = _JOB["asm"], _JOB["W"]
    t0 = time.time()
    fn = os.path.join(_JOB["sdir"], "assembly_rest.step")
    r = dict(file=os.path.basename(fn), ok=False)
    try:
        placed = []
        for n in names:
            sol, _, _ = mesh_to_solid(*prim.mesh_of(asm.parts[n].solid))
            s2 = sol.moved(location(W[n]))
            s2.label = n
            placed.append(s2)
        comp = Compound(children=placed)
        comp.label = "assembly_rest"
        export_step(comp, fn)
        r = check_assembly_step(fn, {n: asm.parts[n].solid.volume() for n in names})
    except Exception as e:                       # noqa: BLE001
        r["error"] = f"{type(e).__name__}: {e}"
        r["crashed"] = True
    r.update(n_parts=len(names), seconds=round(time.time() - t0, 2))
    return r


def _dispatch(task):
    kind, arg = task
    return _part_job(arg) if kind == "part" else _assembly_job(arg)


def _init(only, state, sdir):
    """Worker set-up (also used in the parent): the assembly, the world poses at the state, the output folder."""
    from tools.assembly import Assembly
    from tools.params import load_params
    from tools.timeline import timeline
    P = load_params()
    asm = Assembly.load(P, only_list(only))
    S = state if state is not None else timeline(P, 0.5)[0]
    _JOB.update(asm=asm, S=S, W=asm.world(S), sdir=sdir)


MAX_TRIS = 100000         # faceted STEP costs about 1 to 2 ms per face: bigger meshes are skipped (use the STL)


def run(out, only=None, state=None, part_names=None, jobs=None, assembly=True, log=print, max_tris=MAX_TRIS) -> dict:
    sdir = os.path.join(out, "step")
    os.makedirs(sdir, exist_ok=True)
    _init(only, state, sdir)
    asm, S = _JOB["asm"], _JOB["S"]
    names = [n for n in asm.parts if not part_names or n in part_names]
    # longest first: the assembly, then the parts by triangle count
    size = {n: len(asm.parts[n].solid.to_mesh().tri_verts) for n in names}
    skipped = sorted(n for n in names if max_tris and size[n] > max_tris)
    for n in skipped:
        log(f"  {n:28s} {size[n]:7d} tri: skipped (over {max_tris}); use the STL")
    names = [n for n in names if n not in skipped]
    tasks = ([("asm", names)] if assembly else []) + [("part", n) for n in sorted(names, key=lambda n: -size[n])]
    jobs = max(1, min(jobs or os.cpu_count() or 1, len(tasks)))
    t0 = time.time()
    if jobs > 1:
        # spawn, not fork: manifold and OCP may run threads, and a forked child can deadlock on their locks
        with mp.get_context("spawn").Pool(jobs, initializer=_init, initargs=(only, state, sdir)) as pool:
            res = pool.map(_dispatch, tasks, chunksize=1)
    else:
        res = [_dispatch(t) for t in tasks]
    rep = dict(created=time.strftime("%Y-%m-%d %H:%M"), state={k: v for k, v in S.items() if isinstance(v, (int, float, str))},
               parts=sorted([r for r in res if "part" in r], key=lambda r: names.index(r["part"])),
               assembly=res[0] if assembly else None, seconds=round(time.time() - t0, 1))
    rep["crashed"] = [r.get("part", "assembly") for r in res if r.get("crashed")]
    rep["skipped"] = [dict(part=n, triangles=size[n]) for n in skipped]
    rep["max_tris"] = max_tris
    for r in rep["parts"]:
        err = f"  vol err {100 * r['rel_err']:.3f} %" if "rel_err" in r else ""
        log(f"  {r['part']:28s} {r['triangles']:7d} tri -> {r.get('step_faces', 0):6d} faces ({r.get('method', '-')}) "
            f"{r['seconds']:6.1f} s  {'ok' if r['ok'] else 'INVALID ' + r.get('error', '')}{err}")
    a = rep["assembly"] or dict(n_parts=0, seconds=0, ok=True, error="")
    if rep["assembly"]:
        log(f"  assembly_rest.step: {a['n_parts']} parts, {a['seconds']} s, {'ok' if a['ok'] else 'INVALID ' + a.get('error', '')}")
    bad = [r["part"] for r in rep["parts"] if not r["ok"]]
    rep["invalid"] = bad + ([] if a["ok"] else ["assembly_rest"])
    with open(os.path.join(sdir, "step_report.json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    log(f"step: {len(rep['parts'])} parts, {len(bad)} invalid{': ' + ', '.join(bad) if bad else ''}, "
        f"assembly {'ok' if a['ok'] else 'INVALID'}, {rep['seconds']} s -> {sdir}")
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--only", default="")
    ap.add_argument("--state", default="", help="JSON dict of the master state for the assembly STEP")
    ap.add_argument("--parts", default="", help="comma list: only these parts")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--no-assembly", action="store_true", help="skip the assembly STEP")
    ap.add_argument("--max-tris", type=int, default=MAX_TRIS, help="skip parts with more triangles (0 = no limit)")
    a = ap.parse_args(argv)
    rep = run(a.out, a.only, json.loads(a.state) if a.state else None, only_list(a.parts), a.jobs, not a.no_assembly,
              max_tris=a.max_tris)
    if rep["crashed"]:
        return 1
    return 2 if rep["invalid"] else 0


if __name__ == "__main__":
    sys.exit(main())
