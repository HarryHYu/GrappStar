"""Makes 60-second films of a drawn scale for trying by_eye.html (needs ffmpeg). MADE UP, NOT A MEASUREMENT.

    python by_eye_films.py FOLDER [how many seeds]        then: node by_eye_trial.js FOLDER"""
import json, os, subprocess, sys
import cv2
import numpy as np
import made_any_films as M

#           name       fps  width height  codec
KINDS = [("wide30", 30, 1280, 720), ("tall30", 30, 720, 1280), ("wide60", 60, 1280, 720), ("uhd30", 30, 3840, 2160), ("turned30", 30, 1280, 720)]


def pull(r, seconds=60):
    """what the display shows, ten pictures a second of truth: quiet, a slow pull with jerks, a slip, dragging, let go"""
    t = np.arange(0, seconds, 0.1)
    t0, t1 = r.uniform(3, 10), r.uniform(25, 45)
    peak = r.uniform(3, 9)
    x = np.clip((t - t0) / (t1 - t0), 0, 1)
    v = peak * (1 - (1 - x) ** 1.8) * (1 + .03 * np.sin(t * 7)) * (t < t1)
    drag = peak * r.uniform(.35, .6)
    v += (t >= t1) * (t < t1 + 8) * drag * (1 + .08 * np.sin(t * 3))
    v = np.round(np.repeat(v[::3], 3)[:len(t)] / .02) * .02          # the display changes about three times a second
    return v


def make(folder, seed, name, fps, w, h):
    r = np.random.default_rng(seed)
    style = M.make_style(r, False)
    style["glare"] = False
    values = pull(r)
    tall = h > w
    path = os.path.join(folder, "%s_%d.mp4" % (name, seed))
    bw, bh = (M.W, M.H)
    cut = slice(None) if not tall else slice((bw - 406) // 2, (bw + 406) // 2)
    ow, oh = (406, 720) if tall else (bw, bh)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (ow, oh), "-r", str(fps), "-i", "-",
                           "-vf", "scale=%d:%d" % (w, h), "-c:v", "libsvtav1", "-preset", "12", "-crf", "40", "-g", str(fps), "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    cache, pos = {}, np.zeros(2)
    noise = [r.normal(0, 3, (bh, bw, 1)).astype(np.float32) for _ in range(5)]
    for i in range(int(60 * fps)):
        v = values[min(len(values) - 1, int(i / fps * 10))]
        text = "%.2f" % v
        if text not in cache:
            im = M.draw_scale(style, text, "kg")[0].astype(np.float32)
            cache[text] = im
        pos = pos * .9 + r.normal(0, 1.2 * (30 / fps) ** .5, 2)
        A = np.float32([[1.25, 0, -0.125 * bw + pos[0]], [0, 1.25, -0.125 * (bh - 60) + pos[1]]])
        out = np.clip(cv2.warpAffine(cache[text], A, (bw, bh), borderMode=cv2.BORDER_REFLECT) + noise[i % 5], 0, 255).astype(np.uint8)
        ff.stdin.write(out[:, cut].tobytes())
    ff.stdin.close(); ff.wait()
    if name == "turned30":                       # as a phone does it: the picture lies on its side, a note in the file says "turn it"
        side = path + ".side.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", "transpose=1", "-c:v", "libsvtav1", "-preset", "12", "-crf", "40", "-g", "30", side], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-display_rotation", "90", "-i", side, "-c", "copy", path], check=True)
        os.remove(side)
    return dict(file=os.path.basename(path), kind=name, seed=seed, fps=fps, values=[round(float(a), 2) for a in values])


if __name__ == "__main__":
    folder, seeds = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
    os.makedirs(folder, exist_ok=True)
    out = []
    for s in range(seeds):
        for name, fps, w, h in KINDS:
            if name == "uhd30" and s: continue
            out.append(make(folder, 500 + s, name, fps, w, h)); print(out[-1]["file"], flush=True)
    json.dump(out, open(os.path.join(folder, "truth.json"), "w"))
