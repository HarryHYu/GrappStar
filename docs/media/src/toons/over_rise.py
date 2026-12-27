"""bu0c_rise: no words. Only the sun that flashes on the far body like a star on the song's first three hits."""
import math, over_build as O, timeline as TL
SHOTS = ["bu0c_rise"]; HITS = [TL.SEC["bu0c_rise"] - 4.405 + a for a in (0.40, 0.99, 1.71)]
def bu0c_rise(t, im, m):
    s = max([k * (1 - max(t - h, 0) / 0.42) ** 2 if -0.01 <= t - h < 0.42 else 0.0 for h, k in zip(HITS, (0.45, 0.6, 0.8))])      # each one a little bigger
    return O.glint(im, m["star"][0], m["star"][1], s) if s > 0.02 and "star" in m and m["star"][2] > 0 else im
