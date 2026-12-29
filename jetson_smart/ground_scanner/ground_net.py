"""The learned judge, second version. For every square: texture numbers from the beginning of the project's small detector (ground_features.onnx,
cut out of models/yolox_nano.onnx by make_feature_model.py; looked at from above at 64 points a square, so grain stays visible) plus colour and roughness numbers (tiny_net.features), then a very small network (numpy).
It says SOFT only when it is very sure. Taught by train_ground.py."""
import os

import cv2
import numpy as np

import tiny_net

PX = 64                                     # points per square that it wants to see
HERE = os.path.dirname(os.path.abspath(__file__))
CUT = os.path.join(HERE, "ground_features.onnx")
MODEL = os.path.join(HERE, "ground_net.npz")
SMALLER = (4, 8)                            # its two outputs are this much smaller than the picture
_cnn, _model = None, None


def cnn():
    global _cnn
    if _cnn is None:
        _cnn = cv2.dnn.readNetFromONNX(CUT)
    return _cnn


def cell_features(view, cells):
    """view: picture from above, sides are multiples of 32; cells: [(row, col)] of PX x PX squares -> one row of numbers each"""
    net = cnn()
    net.setInput(view.transpose(2, 0, 1)[None].astype(np.float32))
    maps = net.forward(net.getUnconnectedOutLayersNames())        # normal outputs: OpenCV 4 and 5 both give them
    out = []
    for r, c in cells:
        f = []
        for m, s in zip(maps, SMALLER):
            a = m[0, :, r * PX // s:(r + 1) * PX // s, c * PX // s:(c + 1) * PX // s].reshape(m.shape[1], -1)
            f += [a.mean(1), a.std(1)]
        f.append(tiny_net.features(cv2.resize(view[r * PX:(r + 1) * PX, c * PX:(c + 1) * PX], (32, 32), interpolation=cv2.INTER_AREA)))
        out.append(np.concatenate(f))
    return np.stack(out).astype(np.float32)


def shares(model, x):
    """soft, grass, stone-or-hard: three numbers per square that add up to 1"""
    h = (x - model["mean"]) / model["std"]
    h = np.maximum(h @ model["w1"] + model["b1"], 0)
    z = h @ model["w2"] + model["b2"]
    z = np.exp(z - z.max(1, keepdims=True))
    return z / z.sum(1, keepdims=True)


def decide(p, soft_sure, grass_sure, stone_sure):
    soft, grass, stone = p
    if stone >= stone_sure:
        return 3
    if grass >= grass_sure:
        return 2
    if soft >= soft_sure:
        return 1
    return 0


def classify_view(view, cells):
    """the answers 0..3 for these squares of the view from above"""
    global _model
    if _model is None:
        _model = dict(np.load(MODEL))
    if not cells:
        return []
    p = shares(_model, cell_features(view, cells))
    t = _model["sure"]
    return [decide(q, t[0], t[1], t[2]) for q in p]
