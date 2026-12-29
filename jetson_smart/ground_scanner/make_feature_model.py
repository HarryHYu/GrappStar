"""Cuts ground_features.onnx out of models/yolox_nano.onnx (Apache 2.0, see models/README.md): the beginning of the network up to the two maps
that ground_net.py looks at, as ordinary outputs, so that OpenCV 4 and 5 both give them. Needs the package onnx; run once, not on the Jetson."""
import os

import onnx
from onnx import utils

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "..", "models", "yolox_nano.onnx"), os.path.join(HERE, "ground_features.onnx")
m = onnx.load(SRC)
out = {n.name: n.output[0] for n in m.graph.node}
utils.extract_model(SRC, DST, [m.graph.input[0].name], [out["Concat_66"], out["Concat_112"]])
cut = onnx.load(DST)
for v in [cut.graph.input[0]] + list(cut.graph.output):          # any picture size that is a multiple of 32
    d = v.type.tensor_type.shape.dim
    d[2].dim_param, d[3].dim_param = v.name + "_h", v.name + "_w"
del cut.graph.value_info[:]
onnx.save(cut, DST)
print(os.path.getsize(DST) // 1000, "kB", [o.name for o in cut.graph.output])
