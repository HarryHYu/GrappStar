"""The trees far behind in r_two_grounds are out of focus, and with few samples some of their tops stay grainy. This smooths these few places, in all pictures alike.
The dart, the line and the ground are never in them: the program stops if something with colour (orange, or nearly black) comes in.
  python treetops.py NAME OUT      parts of NAME in docs/media/film/parts -> pictures OUT/0000.png ...   (farm.sh join does it by itself)"""
import glob, os, subprocess, sys

import numpy as np
from PIL import Image, ImageFilter

FILM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "film")
# size of the picture, then the places: left, top, right, bottom
PLACES = dict(r_two_grounds=((1920, 1080), [(698, 85, 957, 200), (1661, 85, 1920, 200)]), r_two_grounds_tall=((1080, 1920), [(770, 20, 1080, 150), (770, 984, 1080, 1114)]))
SOFT, EDGE = 5.0, 14                                   # how far it is smoothed, and how wide the change to the rest is (pixels)


def smooth(im, places):
    for x0, y0, x1, y1 in places:
        a = np.asarray(im.crop((x0, y0, x1, y1))).astype(int); hot = (a[..., 0] - a[..., 2] > 70) | (a.sum(2) < 90); assert hot.sum() < 20, f"something else than trees in {x0, y0, x1, y1}"
        m = Image.new("L", im.size, 0); m.paste(255, (x0 + EDGE, y0 + EDGE, x1 if x1 >= im.width - 3 or x1 == 957 else x1 - EDGE, y1 - EDGE)); m = m.filter(ImageFilter.GaussianBlur(EDGE / 2.5))
        big = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(SOFT)); im.paste(big, (x0, y0), m.crop((x0, y0, x1, y1)))
    return im


if __name__ == "__main__":
    name, out = sys.argv[1:3]; (w, h), places = PLACES[name]; os.makedirs(out, exist_ok=True); i = 0
    for f in sorted(glob.glob(f"{FILM}/parts/{name}_[0-9]*.mp4")):
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(b := p.stdout.read(w * h * 3)) == w * h * 3: smooth(Image.frombytes("RGB", (w, h), b), places).save(f"{out}/{i:04d}.png", compress_level=1); i += 1
        assert p.wait() == 0, f
    print(name, i, "pictures")
