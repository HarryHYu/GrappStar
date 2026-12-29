"""Makes demo.mp4: the scanner on four free photos (picked as examples), two and a half seconds each, squares appearing from near to far.
    python make_demo.py PHOTO_FOLDER        (photos from COCO val2017 or your own; needs ffmpeg; name the photographers when you show the film)"""
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scanner                                              # noqa: E402
from draw import screen, words                              # noqa: E402
from ground import COLS, ROWS, Camera                       # noqa: E402
from judge import UNKNOWN, best_spot, judge, load_network   # noqa: E402

# photo number, camera height (m) and tilt (degrees): ESTIMATED by eye, nobody measured them
SHOTS = [(343315, 1.5, 28), (152465, 1.3, 30), (314541, 1.5, 20), (359855, 1.1, 40)]
FPS, EACH = 15, 38
W, H = 1280, 720


def fill(img):
    k = max(W / img.shape[1], H / img.shape[0])
    big = cv2.resize(img, (int(round(img.shape[1] * k)), int(round(img.shape[0] * k))), interpolation=cv2.INTER_CUBIC)
    y, x = (big.shape[0] - H) * 3 // 4, (big.shape[1] - W) // 2       # keep the ground, lose some sky
    return big[y:y + H, x:x + W].copy()


def main(folder):
    net = load_network(scanner.NET)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo.mp4")
    ff = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryslow", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for num, height, tilt in SHOTS:
        photo = fill(cv2.imread(os.path.join(folder, "%012d.jpg" % num)))
        cam = Camera(height, tilt, 60.0)
        view, inside = cam.top_view(photo)
        labels = net(view, inside, [cam.pixels_per_cell(r, W, H) for r in range(ROWS)])
        spot = best_spot(labels, cam, W, H, wanted=cam.start(W, H) + 1.0)
        for i in range(EACH):
            shown = np.full((ROWS, COLS), UNKNOWN, np.uint8)
            rows = min(ROWS, max(0, (i - 4) * ROWS // 12))
            shown[:rows] = labels[:rows]
            if i < 4:
                frame = photo.copy()
                words(frame, "computer guess, not measured", W * 0.985, H * 0.965, 0.9, "right")
            else:
                done = i >= 18
                frame = screen(photo.copy(), cam, shown, spot if done else None, why="no good spot seen" if done else "looking at the ground")
            words(frame, "example photo COCO %d (CC BY / BY-SA). Camera height and angle estimated." % num, W * 0.012, H * 0.965, 0.6)
            ff.stdin.write(frame.tobytes())
        print(num, {int(k): int(v) for k, v in zip(*np.unique(labels, return_counts=True))}, "spot", spot)
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    print(out, os.path.getsize(out) // 1000, "kB")


if __name__ == "__main__":
    main(sys.argv[1])
