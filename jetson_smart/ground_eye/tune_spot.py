"""Choose the thresholds of the spot rule on pictures that are neither trained on nor tested on.
  python tune_spot.py ground_eye.onnx folder"""
import glob, sys, itertools, json
import numpy as np, cv2
import ground_eye as ge
net = ge.Net(sys.argv[1]); data = []
for p in sorted(glob.glob(sys.argv[2] + "/*.png")):
    img = cv2.imread(p[:-4] + ".jpg"); prob = net(img)
    data.append((ge.ground_map(prob, 0.5, 10.0, 73.0, img.shape[1] / img.shape[0]), cv2.resize(cv2.imread(p, 0), (ge.W, ge.H), interpolation=cv2.INTER_NEAREST)))
for need_prob, need_soft, max_hard in itertools.product((0.6, 0.75, 0.85), (0.75, 0.9), (0.0, 0.02)):
    n = good = stony = 0
    for m, t in data:
        spot, _ = ge.best_spot(m, need_prob=need_prob, need_soft=need_soft, max_hard=max_hard)
        if not spot: continue
        X, Z = np.meshgrid(m["x"], m["z"]); d2 = (X - spot["x"]) ** 2 + (Z - spot["z"]) ** 2
        disc = (d2 <= 0.09) & m["seen"]; ring = (d2 <= 0.36) & m["seen"]
        td = t[m["v"][disc], m["u"][disc]]
        if not (td < 4).any(): continue
        n += 1; good += (td[td < 4] == 0).mean() >= 0.75; stony += (t[m["v"][ring], m["u"][ring]] == 2).mean() > 0.02
    print(f"need_prob {need_prob} need_soft {need_soft} max_hard {max_hard}: spots {n}, really soft {good / max(n, 1):.2f}, stones near {stony / max(n, 1):.2f}")
