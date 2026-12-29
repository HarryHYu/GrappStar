#!/usr/bin/env python3
"""Ground eye: paint one camera picture by kind of ground and suggest where to land the anchor, 3 to 5 m ahead.

  python3 ground_eye.py --camera 0                       live window, q quits, s saves the picture
  python3 ground_eye.py --image photo.jpg --out out.jpg  one picture

It only looks and suggests. It never moves or throws anything.
Give your own camera height (m) and downward tilt (degrees): the distances depend on them."""
import argparse, json, math, os, sys, time
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["soft soil/sand", "grass", "stones/hard", "unknown"]
COLOURS = np.array([(0, 200, 255), (60, 200, 60), (60, 60, 230), (160, 160, 160)], np.uint8)     # BGR
MEAN, STD = np.array((0.485, 0.456, 0.406), np.float32), np.array((0.229, 0.224, 0.225), np.float32)
W, H = 448, 256                      # what the network sees
SURE = 0.5                           # below this a pixel counts as unknown

class Net:
    def __init__(s, path):
        try:
            import onnxruntime as ort
            s.ort = ort.InferenceSession(path, providers=ort.get_available_providers()); s.name = s.ort.get_inputs()[0].name
        except ImportError:
            s.ort = None; s.cv = cv2.dnn.readNetFromONNX(path)
    def __call__(s, bgr):
        """BGR picture -> (4, H, W) probabilities."""
        x = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255
        x = ((x - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)
        if s.ort: y = s.ort.run(None, {s.name: x})[0][0]
        else: s.cv.setInput(x); y = s.cv.forward()[0]
        y = y - y.max(0, keepdims=True); p = np.exp(y); return p / p.sum(0, keepdims=True)

def classes(p, sure=SURE):
    c = p.argmax(0).astype(np.uint8); c[p.max(0) < sure] = 3; return c

def ground_map(p, height, tilt, hfov, aspect=16 / 9, z=(2.4, 5.6), x=(-1.8, 1.8), cell=0.1):
    """Look up every ground cell (flat ground assumed) in the picture: probabilities on a top-down grid."""
    h, w = p.shape[1:]; fx = (w / 2) / math.tan(math.radians(hfov) / 2)
    fy = fx * (h / w) * aspect                                     # square pixels in the camera's own picture
    t = math.radians(tilt)
    zz = np.arange(z[0], z[1] + 1e-6, cell); xx = np.arange(x[0], x[1] + 1e-6, cell)
    X, Z = np.meshgrid(xx, zz)
    fwd = Z * math.cos(t) + height * math.sin(t); down = height * math.cos(t) - Z * math.sin(t)
    u = np.round(w / 2 + fx * X / fwd).astype(int); v = np.round(h / 2 + fy * down / fwd).astype(int)
    seen = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    g = np.zeros((4,) + X.shape, np.float32); g[3] = 1
    g[:, seen] = p[:, v[seen], u[seen]]
    return dict(p=g, x=xx, z=zz, u=u, v=v, seen=seen)

def best_spot(m, radius=0.3, keep_off=0.6, need_soft=0.75, need_prob=0.85, max_hard=0.0, z=(3.0, 5.0)):
    """The best soft patch 3 to 5 m ahead, away from stones. None and a reason when nothing is clearly good."""
    g, xx, zz = m["p"], m["x"], m["z"]
    c = classes(g); c[~m["seen"]] = 3
    X, Z = np.meshgrid(xx, zz); best = None; why = {"not enough soft ground": 0, "stones or hard ground close by": 0, "not sure enough": 0, "outside the picture": 0}
    for cz in np.arange(z[0], z[1] + 1e-6, 0.2):
        for cx in np.arange(-1.2, 1.21, 0.2):
            d2 = (X - cx) ** 2 + (Z - cz) ** 2; disc = d2 <= radius ** 2; ring = d2 <= keep_off ** 2
            if m["seen"][disc].mean() < 0.95: why["outside the picture"] += 1; continue
            soft = (c[disc] == 0).mean(); prob = g[0][disc].mean(); hard = (c[ring & m["seen"]] == 2).mean()
            if hard > max_hard: why["stones or hard ground close by"] += 1; continue
            if soft < need_soft: why["not enough soft ground"] += 1; continue
            if prob < need_prob: why["not sure enough"] += 1; continue
            score = soft * prob - 0.03 * abs(cx) - 0.01 * abs(cz - 4.0) - (c[ring & m["seen"]] == 3).mean() * 0.2
            if best is None or score > best["score"]:
                best = dict(x=float(cx), z=float(cz), score=float(score), soft=float(soft), prob=float(prob))
    return best, None if best else max(why, key=why.get)

def paint(bgr, p, m, spot, why, radius=0.3):
    h, w = bgr.shape[:2]
    c = cv2.resize(classes(p), (w, h), interpolation=cv2.INTER_NEAREST)
    out = cv2.addWeighted(bgr, 0.55, COLOURS[c], 0.45, 0)
    s = w / 1280
    if spot:
        g_h, g_w = p.shape[1:]
        a = np.linspace(0, 2 * math.pi, 48)
        pts = []
        for t in a:
            i = int(np.argmin(np.abs(m["z"] - (spot["z"] + radius * math.sin(t))))); j = int(np.argmin(np.abs(m["x"] - (spot["x"] + radius * math.cos(t)))))
            pts.append((int(m["u"][i, j] * w / g_w), int(m["v"][i, j] * h / g_h)))
        cv2.polylines(out, [np.array(pts)], True, (255, 255, 255), max(2, int(3 * s)))
        side = "left" if spot["x"] < -0.1 else "right" if spot["x"] > 0.1 else "straight"
        text = f"land {spot['z']:.1f} m ahead, {abs(spot['x']):.1f} m {side}  (sure {spot['prob']:.0%})"
    else:
        text = f"no good spot: {why}"
    def write(t, y, col):
        cv2.putText(out, t, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8 * s + 0.2, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(out, t, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8 * s + 0.2, col, 1, cv2.LINE_AA)
    write(text, int(34 * s) + 8, (255, 255, 255))
    for k, n in enumerate(NAMES):
        write(n, h - 12 - int(30 * s) * (3 - k), tuple(int(v) for v in COLOURS[k]))
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--camera", help="camera number or /dev/video path"); src.add_argument("--image")
    ap.add_argument("--out", default="ground_eye_out.jpg"); ap.add_argument("--model", default=os.path.join(HERE, "ground_eye.onnx"))
    ap.add_argument("--height", type=float, default=0.5, help="camera above the ground, m")
    ap.add_argument("--tilt", type=float, default=10.0, help="camera looks down, degrees")
    ap.add_argument("--hfov", type=float, default=None, help="horizontal field of view, degrees (default: from ../../jetson/calib (Kiyo X), else 73)")
    o = ap.parse_args()
    if o.hfov is None:
        o.hfov = 73.0
        try:
            k = json.load(open(os.path.join(HERE, "..", "..", "jetson", "calib", "intrinsics.json")))
            fx = k["fx"]; width = k["calib_size"][0]
            o.hfov = math.degrees(2 * math.atan(width / 2 / fx))
        except Exception:
            pass
    net = Net(o.model)
    def one(frame):
        t = time.time(); p = net(frame); m = ground_map(p, o.height, o.tilt, o.hfov, frame.shape[1] / frame.shape[0]); spot, why = best_spot(m)
        return paint(frame, p, m, spot, why), spot, why, time.time() - t
    if o.image:
        frame = cv2.imread(o.image)
        if frame is None: sys.exit(f"cannot read {o.image}")
        out, spot, why, dt = one(frame); cv2.imwrite(o.out, out)
        print(json.dumps(dict(spot=spot, why=why, seconds=round(dt, 3), saved=o.out))); return
    cam = cv2.VideoCapture(int(o.camera) if o.camera.isdigit() else o.camera)
    cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG")); cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280); cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cam.isOpened(): sys.exit(f"cannot open camera {o.camera}")
    n = 0
    while True:
        ok, frame = cam.read()
        if not ok: sys.exit("no picture from the camera")
        out, spot, why, dt = one(frame)
        cv2.imshow("ground eye", out); key = cv2.waitKey(1) & 0xFF
        if key == ord("q"): break
        if key == ord("s"): n += 1; cv2.imwrite(f"ground_{n:03d}.jpg", frame); cv2.imwrite(f"ground_{n:03d}_painted.jpg", out)
if __name__ == "__main__": main()
