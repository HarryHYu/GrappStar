"""The classroom set as it stands on the table -> one .stl per piece, and geom.json (what "try it" needs to know about the shapes).
    <python with manifold3d, trimesh, numpy, scipy> make_stl.py <testkit/classroom> OUTFOLDER
Everything is read from that folder's make.py (the desk model's drawing helpers lie beside it), so new parts only need this run again."""
import os, sys, json, importlib.util
import numpy as np
sys.dont_write_bytecode = True
folder, out = os.path.abspath(sys.argv[1]), sys.argv[2]
spec = importlib.util.spec_from_file_location("classroom", os.path.join(folder, "make.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
os.makedirs(out, exist_ok=True)
for name, solid in K.rover().items(): K.tm(solid).export(os.path.join(out, name + ".stl"))
length = K.GRIP + K.LEN; upright = {}
for i, (name, make) in enumerate(K.ANCHORS.items()):              # lying flat in a row in front of the rover, as on the table
    stand = np.array([[0, 0, 1, -1.8], [-1, 0, 0, 0], [0, -1, 0, length], [0, 0, 0, 1]], float) if name == "anchor_plate" else np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, length], [0, 0, 0, 1]], float)
    t = K.tm(make()); t.apply_transform(stand)                    # standing: knob up, tip at z = 0
    lie = np.array([[0, 0, 1, -length / 2], [0, 1, 0, -62.0 - 30.0 * i], [-1, 0, 0, 0], [0, 0, 0, 1]], float); t.apply_transform(lie)
    lift = np.eye(4); lift[2, 3] = -t.bounds[0][2]; t.apply_transform(lift); t.export(os.path.join(out, name + ".stl")); upright[name] = np.linalg.inv(lift @ lie).ravel().round(5).tolist()
third_ring = K.GRIP + 30                                          # "push the anchor down to the third ring from the knob"
json.dump(dict(pivot=[K.XF, 14.0], high=list(K.HIGH), low=list(K.LOW), drum=[K.WX, K.WZ], teeth=K.TEETH, upright=upright, sink=length - third_ring, hole=third_ring - 9.0), open(os.path.join(out, "geom.json"), "w"))
