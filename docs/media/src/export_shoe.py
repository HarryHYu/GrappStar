"""The stick shoe of base/cad/parts/stick_shoe.py as a mesh for the still picture "sticks" (data/stick_shoe.npz, mm, the part's own frame).
    python export_shoe.py        needs numpy, manifold3d, shapely (not Blender)"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "base"))
from cad.parts import stick_shoe as S

m = S.solid().to_mesh()
np.savez_compressed(os.path.join(HERE, "data", "stick_shoe.npz"), v=np.asarray(m.vert_properties, np.float32)[:, :3], f=np.asarray(m.tri_verts, np.int32),
                    info=np.array([S.SOLE_L, S.SOLE_W, S.FLOOR, S.TILT, S.CHAN_L, *S.HOLE_X], np.float32))
print("triangles", len(m.tri_verts), "bounds", np.asarray(m.vert_properties)[:, :3].min(0), np.asarray(m.vert_properties)[:, :3].max(0))
