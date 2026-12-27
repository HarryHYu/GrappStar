"""The very first seconds: black, GRAPPSTAR, a line like the rope, a name. The music plays the first four bars of the tune over it (cues.json).
The name is not in this repository: it is read from ~/gs_render/name.txt.   python intro.py   -> ~/gs_render/join/in0_name.mp4 (no Blender, no parts)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import timeline as TL, join
K = "in0_name"; BAR = TL.SEC[K] / 4; FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"; ROPE = (255, 122, 26)
def soft(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def spaced(d, cx, y, s, f, gap, col):
    """letters with a little more air between them, the whole line centred on cx, standing on y"""
    w = [d.textlength(c, font=f) for c in s]; x = cx - (sum(w) + gap * (len(s) - 1)) / 2; x0 = x
    for c, q in zip(s, w): d.text((x, y), c, font=f, fill=col, anchor="ls"); x += q + gap
    return x0, x - gap


def picture(t, name, W=1920, H=1080):
    q = 2; im = Image.new("RGB", (W * q, H * q), (0, 0, 0)); d = ImageDraw.Draw(im); k = q * H / 1080; out = 1 - soft((t - (TL.SEC[K] - 0.42)) / 0.34); a = soft(t / 0.30) * out; b = soft((t - BAR) / 0.35) * out
    x0, x1 = spaced(d, W * q / 2, 545 * k, "GRAPPSTAR", ImageFont.truetype(FONT % "Bold", int(176 * k)), 14 * k, (int(255 * a),) * 3)
    g = soft((t - 0.45) / (BAR - 0.35)); c = tuple(int(v * out) for v in ROPE)                      # the rope runs out from left to right, the name comes when it is there
    if g > 0 and out > 0: d.line((x0, 606 * k, x0 + (x1 - x0) * g, 606 * k), fill=c, width=int(6 * k))
    if b > 0: spaced(d, W * q / 2, 700 * k, "by " + name, ImageFont.truetype(FONT % "Regular", int(62 * k)), 3 * k, (int(235 * b),) * 3)
    z = 1 + 0.035 * t / TL.SEC[K]; w, h = W * q / z, H * q / z; x, y = (W * q - w) / 2, (H * q - h) / 2; return im.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))          # comes a little nearer all the time


if __name__ == "__main__":
    name = open(os.path.expanduser("~/gs_render/name.txt"), encoding="utf-8").read().strip(); os.makedirs(join.OUT, exist_ok=True); w = join.write(os.path.join(join.OUT, K + ".mp4"))
    for n in range(TL.pictures(K)): w.stdin.write(np.asarray(picture(n / TL.FPS, name)).tobytes())
    w.stdin.close(); w.wait(); print(K, TL.pictures(K), "pictures")
