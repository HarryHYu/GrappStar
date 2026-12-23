"""Shared helpers: load the parts of base/out/d51 (STL in print pose) and put them in the machine."""
import json, os, sys
import numpy as np, trimesh
from manifold3d import Manifold, Mesh, CrossSection
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
STL = os.path.join(ROOT, "base/out/d51/pack/stl")
ASM = json.load(open(os.path.join(ROOT, "base/out/d51/asm.json")))
PART = {p["name"]: p for p in ASM["parts"]}
def tm(name):
    m = trimesh.load(os.path.join(STL, name + ".stl")); m.merge_vertices(); return m
def man(m):
    return Manifold(Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def T(M, s): return s.transform(np.asarray(M, float)[:3, :4])
def printed(name): return man(tm(name))
def fat(name, d, dz=0.2, d1=0.0):
    """The part as a printer that lays every outline d too wide would make it: each layer's outline grown by d (holes shrink).
    d1: extra for the first layer (elephant foot)."""
    s = printed(name)
    if d == 0 and d1 == 0: return s
    b = s.bounding_box(); out = []
    n = int(np.ceil((b[5] - b[2]) / dz))
    for i in range(n):
        cs = s.slice(b[2] + (i + 0.5) * dz)
        g = d + (d1 if i == 0 else 0)
        cs = cs.offset(g) if g else cs
        if cs.is_empty(): continue
        out.append(cs.extrude(dz * 1.0005).translate((0, 0, b[2] + i * dz)))
    return Manifold.batch_boolean(out, __import__("manifold3d").OpType.Add)
def model(name, d=0.0, dz=0.2):
    """The (fat) part in its own model frame. The STL was moved to the corner of the bed, so the box in asm.json puts it back."""
    p = PART[name]; s = T(np.linalg.inv(np.array(p["print_tf"], float)), fat(name, d, dz) if d else printed(name)); r = T(np.linalg.inv(np.array(p["print_tf"], float)), printed(name))
    return s.translate(tuple(float(v) for v in np.array(p["bbox"][0]) - np.array(r.bounding_box()[:3])))
