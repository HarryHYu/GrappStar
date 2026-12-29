"""The classroom set as it stands on the table -> one .stl per piece, and geom.json (what the page needs to know about the shapes).
    <python with manifold3d, trimesh, numpy, scipy> make_stl.py <testkit/classroom> OUTFOLDER
Everything is read from that folder's make.py (the desk model's drawing helpers lie beside it), so new parts only need this run again."""
import os, sys, json, importlib.util
import numpy as np
sys.dont_write_bytecode = True
folder, out = os.path.abspath(sys.argv[1]), sys.argv[2]
spec = importlib.util.spec_from_file_location("classroom", os.path.join(folder, "make.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
os.makedirs(out, exist_ok=True)
for name, solid in K.rover().items(): K.tm(solid).export(os.path.join(out, name + ".stl"))
length = K.GRIP + K.LEN; deep = 45.0                              # the sheet: anchors 45 mm deep in the sand
for i, (name, make) in enumerate(K.ANCHORS.items()):              # standing: knob up, tip at z = 0, the flat plate's face towards the pull
    stand = np.array([[0, 0, 1, -K.PT / 2], [-1, 0, 0, 0], [0, -1, 0, length], [0, 0, 0, 1]], float) if name == "anchor_plate" else np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, length], [0, 0, 0, 1]], float)
    t = K.tm(make()); t.apply_transform(stand); t.export(os.path.join(out, name + ".stl"))
json.dump(dict(pivot=[K.XF, K.WR], rear=K.XR, wheel=K.WR, high=[K.HIGH[0], K.HIGH[1] + K.DZ + K.BAR], low=[K.LOW[0], K.LOW[1] + K.DZ + K.BAR], winch=[K.WX, K.WZ], line_y=K.LINE_Y, teeth=K.TEETH,
               catch=list(K.PIV), swing=K.SWUNG - K.rest_lift(K.winch()), sink=deep, hole=length - 12.0 - deep), open(os.path.join(out, "geom.json"), "w"))
