"""Soft finger turned half round about its own screw, or its back to the front: does it sit flat on the wall?"""
from wlib import *
fr = S["frame"]
for nm, yc, bk in W.fingers(m["P"]):
    f = S["fdrum" if nm == "drum" else "fcol"]; p = tf.apply(INV, np.array([[w["u_block"]-W.FR_FRONT-bk, yc, W.FIN_FOOT]], float))[0]
    for a in (0, 45, 90, 180): g = f.translate(tuple(-p)).rotate((a, 0, 0)).translate(tuple(p)); print(nm, "turned", a, "deg about its screw: overlap with the frame", round(ov(g, fr), 1), "mm3; reaches the drum or collar:", round(ov(g, S["drum"]+S["cin"]), 1))
