"""What is in each square of ground? Plain computer vision, no network, no learning.

  SOFT     earth or sand colour, and nothing with a sharp outline on it
  GRASS    much of the square is plant green
  STONE    sharp outlines: stones, roots, edges, anything hard looking
  UNKNOWN  it cannot tell: too dark, too bright, too far, outside the picture, or a colour that is not earth
It looks at colour and outlines only. It can't feel: a soft looking crust can be hard, and a flat stone with the colour of the earth can be missed."""
import importlib.util

import cv2
import numpy as np

from ground import CELL_PX, COLS, ROWS

UNKNOWN, SOFT, GRASS, STONE = 0, 1, 2, 3
NAMES = {UNKNOWN: "do not know", SOFT: "soft soil", GRASS: "grass", STONE: "stones or hard edges"}

# the numbers of the rules. They were set on drawn test ground (make_test_ground.py), not on a real garden.
GRASS_PART = 0.28          # this part of the square is plant green -> grass
EDGE_LEVEL = 70            # strength from which a brightness step counts as a sharp outline
STONE_EDGES = 0.075        # this part of the square is outline -> stone
STONE_PALE = 0.12          # this part is grey or whitish and clearly different from the earth around -> stone
EARTH_PART = 0.55          # this part must have earth colour before it may be called soft
DARK = 70                  # mean brightness below: not called soft or stone (dim pictures hide stones)
BLACK = 35                 # mean brightness below: cannot tell at all
SHARP = 8.0                # the whole view is smoother than this (blurred, out of focus): cannot tell anything
MIN_CELL_PIXELS = 18       # a square narrower than this in the camera picture is too far
MIN_INSIDE = 0.85


def features(view):
    """per pixel maps of the view from above"""
    hsv = cv2.cvtColor(view, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    green = (h >= 28) & (h <= 90) & (s >= 60) & (v >= 30)
    earth = (h >= 5) & (h < 28) & (s >= 45) & (v >= 35)
    grey = cv2.GaussianBlur(view, (0, 0), 1.0)
    grey = cv2.cvtColor(grey, cv2.COLOR_BGR2GRAY)
    grey = cv2.medianBlur(grey, 5)                                   # the grain of earth and sand goes away, outlines stay
    gain = min(max(125.0 / max(float(np.median(grey)), 1.0), 0.7), 2.0)       # the same stone gives the same outline in weak light
    grey = cv2.convertScaleAbs(grey, alpha=gain)
    gx, gy = cv2.Sobel(grey, cv2.CV_32F, 1, 0), cv2.Sobel(grey, cv2.CV_32F, 0, 1)
    edge = cv2.magnitude(gx, gy) > EDGE_LEVEL
    pale = (s < 45) & (v > 60)
    return green, earth, edge, pale, v


def judge(view, inside, cell_widths):
    """view, inside: from Camera.top_view; cell_widths: width in camera pixels of a square per row. Returns labels[ROWS, COLS]"""
    green, earth, edge, pale, v = features(view)
    out = np.full((ROWS, COLS), UNKNOWN, np.uint8)
    core = cv2.erode(inside, np.ones((5, 5), np.uint8)) > 0             # not the black rim where the picture ends
    if core.any() and cv2.Laplacian(cv2.cvtColor(view, cv2.COLOR_BGR2GRAY), cv2.CV_32F)[core].var() < SHARP:
        return out
    for r in range(ROWS):
        if cell_widths[r] < MIN_CELL_PIXELS:
            continue
        for c in range(COLS):
            sl = (slice(r * CELL_PX, (r + 1) * CELL_PX), slice(c * CELL_PX, (c + 1) * CELL_PX))
            seen = inside[sl] > 0
            if seen.mean() < MIN_INSIDE:
                continue
            bright = v[sl][seen]
            if bright.mean() < BLACK or (bright >= 253).mean() > 0.5:
                continue
            g, e = green[sl][seen].mean(), earth[sl][seen].mean()
            if g >= GRASS_PART:
                out[r, c] = GRASS                        # grass is still seen in shade, and it is never a "go"
            elif bright.mean() < DARK:
                continue
            elif (edge[sl][seen] & ~green[sl][seen]).mean() >= STONE_EDGES or (pale[sl][seen].mean() >= STONE_PALE and e >= 0.25):
                out[r, c] = STONE
            elif e >= EARTH_PART:
                out[r, c] = SOFT
    return out


class Steady:
    """one wrong look must not make a square flicker: the last few answers vote"""
    def __init__(self, keep=5):
        self.keep, self.past = keep, []

    def __call__(self, labels):
        self.past = (self.past + [labels])[-self.keep:]
        stack = np.stack(self.past)
        votes = np.stack([(stack == k).sum(axis=0) for k in (UNKNOWN, SOFT, GRASS, STONE)])
        now = np.take_along_axis(votes, stack[-1][None], axis=0)[0]        # votes for what was seen just now
        return np.where(now == votes.max(axis=0), stack[-1], votes.argmax(axis=0)).astype(np.uint8)

    def clear(self):
        self.past = []


def load_network(path):
    """A network can take over the decision (switch --net FILE.py). The file must have
    classify(squares) -> labels: squares = list of 32 x 32 BGR pictures seen from above, labels = the numbers 0..3 above."""
    spec = importlib.util.spec_from_file_location("ground_net", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "classify", None)) and not callable(getattr(mod, "classify_view", None)):
        raise ValueError(path + " has no classify(squares)")

    px = getattr(mod, "PX", CELL_PX)                      # a judge may want to see the squares finer than the rules do
    whole = getattr(mod, "classify_view", None)

    def with_net(view, inside, cell_widths):
        fine = view
        if view.shape[0] != ROWS * CELL_PX:
            view = cv2.resize(view, (COLS * CELL_PX, ROWS * CELL_PX), interpolation=cv2.INTER_AREA)
            inside = cv2.resize(inside, (COLS * CELL_PX, ROWS * CELL_PX), interpolation=cv2.INTER_NEAREST)
        rules = judge(view, inside, cell_widths)
        out = rules.copy()
        core = cv2.erode(inside, np.ones((5, 5), np.uint8)) > 0
        v = cv2.cvtColor(view, cv2.COLOR_BGR2HSV)[..., 2]
        if core.any() and cv2.Laplacian(cv2.cvtColor(view, cv2.COLOR_BGR2GRAY), cv2.CV_32F)[core].var() < SHARP:
            return np.full_like(out, UNKNOWN)
        where = [(r, c) for r in range(ROWS) for c in range(COLS) if cell_widths[r] >= MIN_CELL_PIXELS
                 and (inside[r * CELL_PX:(r + 1) * CELL_PX, c * CELL_PX:(c + 1) * CELL_PX] > 0).mean() >= MIN_INSIDE]
        if where:
            if whole:
                got = whole(fine, where)
            else:
                got = mod.classify([view[r * CELL_PX:(r + 1) * CELL_PX, c * CELL_PX:(c + 1) * CELL_PX].copy() for r, c in where])
            for (r, c), k in zip(where, got):
                k = k if k in NAMES else UNKNOWN
                sl = (slice(r * CELL_PX, (r + 1) * CELL_PX), slice(c * CELL_PX, (c + 1) * CELL_PX))
                dim = v[sl][inside[sl] > 0].mean() < DARK
                if (dim and k != GRASS) or (k == SOFT and rules[r, c] == STONE):   # in doubt it is never soft
                    k = UNKNOWN
                out[r, c] = k
        return out
    with_net.px = px
    return with_net


def best_spot(labels, camera, w, h, wanted=1.2):
    """the soft square with the most soft squares around it, not too far to the side, about `wanted` metres away.
    None when no square has soft ground on at least 7 of the 9 places around and no stone among them."""
    best, value = None, -1e9
    for r in range(1, ROWS - 1):
        for c in range(1, COLS - 1):
            near = labels[r - 1:r + 2, c - 1:c + 2]
            if labels[r, c] != SOFT or (near == SOFT).sum() < 7 or (near == STONE).any():
                continue
            x, z = camera.cell_centre(r, c, w, h)
            wide = labels[max(r - 2, 0):r + 3, max(c - 2, 0):c + 3]
            v = (wide == SOFT).sum() * 0.3 - abs(x) * 2.0 - abs(z - wanted) * 1.5
            if v > value:
                best, value = (r, c), v
    return best
