"""Where should the anchor go? Looks at one picture (and at the shape of the ground, measured while driving) and SUGGESTS a spot.

It says no when a person or animal is in the picture, when it cannot check for them, when the ground is not soil or grass, not flat,
not clear, or simply when it is not sure. It never throws. The result has no switch, no command and no connection to the launcher."""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import List, Optional, Tuple

import cv2
import numpy as np

from .camera_motion import rays
from .ground_shape import Shape
from .seeing import Look, Watcher

UNKNOWN, GRASS, SOIL, SAND, STONE, OTHER = 0, 1, 2, 3, 4, 5
WORD = {UNKNOWN: "not seen", GRASS: "grass", SOIL: "soil", SAND: "sand", STONE: "stone or paving", OTHER: "something else"}


@dataclass
class SpotConfig:
    near_m: float = 1.5
    far_m: float = 5.0
    side_m: float = 1.2
    cell_m: float = 0.05
    half_w_m: float = 0.25               # the dart needs this much clear ground left and right (GUESSED: nobody has measured the spread)
    half_l_m: float = 0.40               # and this much before and behind (the springs alone spread 4.4 to 5.2 m)
    max_slope_deg: float = 5.0           # simulated: stands up on smooth ground up to 6 degrees, half the time at 10 to 15 (NUMBERS)
    min_good: float = 0.93               # share of cells that must be soil or grass
    throws_m: Tuple[float, ...] = (1.7, 3.5, 4.8)       # 1, 2, 3 springs, from the ground under the rail (calculated, NUMBERS)
    throw_tol_m: float = 0.30
    cam_ahead_m: float = 0.15            # the camera sits this far ahead of the rail's pivot and
    cam_right_m: float = 0.19            # this far right of the throwing line (base/spec/params.py)
    in_line_deg: float = 4.0             # inside this the rover need not be turned
    min_sure: float = 0.60
    tiny_m: float = 0.25                 # a weak sighting smaller than this (height and width) is a thing, not somebody


@dataclass
class Suggestion:
    """Only words and numbers for a person. confirm_by_person is always True and cannot be switched off."""
    spot: Optional[Tuple[float, float]] = None          # right, ahead of the camera, m
    sure: float = 0.0
    ground: str = ""
    slope_deg: Optional[float] = None
    range_m: float = 0.0                                # from under the rail
    bearing_deg: float = 0.0                            # from the throwing line, right +
    springs: int = 0
    move: str = ""
    refused: List[str] = field(default_factory=list)
    look: Optional[Look] = None
    maps: dict = field(default_factory=dict)

    @property
    def confirm_by_person(self) -> bool:
        return True

    @property
    def text(self) -> str:
        if self.spot is None:
            return "NO SUGGESTION: " + "; ".join(self.refused)
        return (f"SUGGESTION, a person decides: {self.range_m:.1f} m ahead, {self.ground}, slope about {self.slope_deg:.0f} degrees, "
                f"{self.springs} spring{'s' if self.springs > 1 else ''}. {self.move} I am {100 * self.sure:.0f} % sure. "
                "Look yourself: nobody in the zone of 20 x 10 m, also beside and behind.")


def ground_kind(img: np.ndarray) -> np.ndarray:
    """What the colour says, for every pixel. Simple limits on purpose, anybody can check them with a colour picker."""
    s = cv2.GaussianBlur(img, (0, 0), 2.0)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
    h, sa, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    b, g, r = (s[..., i].astype(int) for i in range(3))
    k = np.full(h.shape, OTHER, np.uint8)
    k[(sa < 38)] = STONE
    warm = (h <= 24) | (h >= 174)
    k[warm & (sa >= 38) & (sa <= 200) & (v < 165)] = SOIL
    k[warm & (sa >= 25) & (sa < 110) & (v >= 165)] = SAND
    k[(h > 24) & (h < 92) & (sa >= 70) & (10 * (2 * g - r - b) > r + g + b)] = GRASS          # tried on real photos: SMART_ROVER.md
    k[v < 14] = UNKNOWN
    return k


def odd_things(img, cam, y_from, y_to):
    """Mask of pixels that stand out from the ground round them: stones, roots, rubbish. Every distance is looked at in its own scale
    (one pixel = 1 cm at that distance), so a stone of 5 cm looks the same near and far."""
    h, w = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    out = np.zeros((h, w), np.float32)
    edges = np.geomspace(y_from, y_to, 7)
    for y0, y1 in zip(edges, edges[1:]):
        a, b = cam.world_to_pixel(0, y1), cam.world_to_pixel(0, y0)
        if a is None or b is None:
            continue
        top, bot = int(max(0, a[1])), int(min(h, b[1] + 1))
        if bot - top < 3:
            continue
        ym = math.sqrt(y0 * y1)
        k = min(1.0, 100 * ym / cam.fx)                          # cm per pixel
        pad = int(18 / k)
        t0, b1 = max(0, top - pad), min(h, bot + pad)
        s = cv2.resize(lab[t0:b1], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        fine = cv2.GaussianBlur(s, (0, 0), 1.3)
        # the ground round it: a flat wide window, because the ground is seen at a flat angle
        ksz = (61, 15)
        mean = cv2.blur(fine, ksz)
        var = cv2.blur((fine - mean) ** 2, ksz)
        tot = cv2.blur(var, (121, 25))                           # what is usual here
        d = np.sqrt(np.sum((fine - mean) ** 2 / (np.minimum(var, 2.0 * tot) + np.float32([9., 3., 3.])), 2))
        d = cv2.resize(d, (w, b1 - t0), interpolation=cv2.INTER_LINEAR)
        out[top:bot] = d[top - t0:bot - t0]
    return out


class SpotFinder:
    def __init__(self, cam, cfg: SpotConfig = SpotConfig(), watcher: Optional[Watcher] = None):
        self.cam, self.c = cam, cfg
        self.watcher = watcher or Watcher()

    def _grid(self):
        c = self.c
        xs = np.arange(-c.side_m - c.half_w_m, c.side_m + c.half_w_m + 1e-6, c.cell_m)
        ys = np.arange(c.near_m - c.half_l_m, c.far_m + c.half_l_m + 1e-6, c.cell_m)
        return xs, ys

    def cells(self, img):
        """The ground from above: kind of ground and "something odd", 5 cm cells."""
        c = self.c
        h, w = img.shape[:2]
        cam = self.cam.for_size(w, h)
        xs, ys = self._grid()
        n = 3
        sub = (np.arange(n) - (n - 1) / 2) * c.cell_m / n
        X, Y = np.meshgrid((xs[:, None] + sub).ravel(), (ys[:, None] + sub).ravel())
        P = np.c_[X.ravel(), Y.ravel(), np.full(X.size, -cam.height_m)] @ cam.rotation()
        uv = cv2.projectPoints(np.c_[P[:, :2] / np.maximum(P[:, 2:], .05), np.ones(len(P))], np.zeros(3), np.zeros(3), cam.K(),
                               np.array(cam.dist or [0, 0, 0, 0.]))[0].reshape(-1, 2)
        inside = (P[:, 2] > .05) & (uv[:, 0] >= 0) & (uv[:, 1] >= 0) & (uv[:, 0] < w - 1) & (uv[:, 1] < h - 1)
        ui, vi = np.clip(uv[:, 0], 0, w - 1).astype(int), np.clip(uv[:, 1], 0, h - 1).astype(int)
        kind, odd = ground_kind(img), odd_things(img, cam, ys[0], ys[-1])
        shp = (len(ys), n, len(xs), n)
        k = np.where(inside, kind[vi, ui], UNKNOWN).reshape(shp).transpose(0, 2, 1, 3).reshape(len(ys), len(xs), -1)
        o = np.where(inside, odd[vi, ui], 0).reshape(shp).transpose(0, 2, 1, 3).reshape(len(ys), len(xs), -1).max(2)
        cnt = np.stack([(k == i).mean(2) for i in range(6)], 2)
        return xs, ys, cnt.argmax(2).astype(np.uint8), o, uv

    def _tiny(self, look, shape):
        """A weak "sheep" that is 8 cm high on the ground close by is a stone. It stays in the list as a thing and blocks its place."""
        cam = self.cam.for_size(shape[1], shape[0])
        seen = []
        for s in look.seen:
            if s.kind != "thing" and s.score < .5 and s.box[0] > 3 and s.box[2] < shape[1] - 4 and s.box[1] > 3 and s.box[3] < shape[0] - 4:
                g = cam.ground_point((s.box[0] + s.box[2]) / 2, s.box[3])
                if g and g[1] < 7 and max(s.box[3] - s.box[1], s.box[2] - s.box[0]) * g[1] / cam.fx < self.c.tiny_m:
                    s = replace(s, name="small thing", kind="thing")
            seen.append(s)
        return replace(look, seen=seen)

    def suggest(self, img, shape: Optional[Shape] = None, rover_pitch_deg: Optional[float] = None, rover_roll_deg: Optional[float] = None,
                slope_by_hand_deg: Optional[float] = None, soil_checked: bool = False, look: Optional[Look] = None) -> Suggestion:
        """rover_pitch / roll: how the rover itself stands (nose up +, right side down +), from a tilt sensor or a phone laid on it.
        soil_checked: a person has pushed a stick into the bare ground there and says it is soil. Colour cannot tell soil from sand, gravel
        or dry hard earth (real photos: only 43 % of the soil was seen as soil or grass, and 35 % of the gravel too), so without it only
        grass is suggested.
        slope_by_hand: a person has measured the slope at the spot (phone on a board); then shape and tilt are not needed."""
        c = self.c
        S = Suggestion()
        look = look or self.watcher.look(img)
        S.look = look
        if not look.ok:
            S.refused.append(look.why)
            return S
        look = self._tiny(look, img.shape)
        S.look = look
        if look.alive():
            S.refused.append("I see a " + " and a ".join(sorted({s.name for s in look.alive()})) + ". Nobody may be in front of the launcher")
            return S
        if any(s.kind == "car" for s in look.seen):
            S.refused.append("I see a " + next(s.name for s in look.seen if s.kind == "car"))
            return S
        xs, ys, kind, odd, _ = self.cells(img)
        good = np.isin(kind, (GRASS, SOIL))
        if not soil_checked:
            good = kind == GRASS
        block = odd > 3.2
        h, w = img.shape[:2]
        cam = self.cam.for_size(w, h)
        for s in look.seen:                                      # bottles, chairs, balls: block the ground under and behind them
            p0, p1 = cam.ground_point(s.box[0], s.box[3]), cam.ground_point(s.box[2], s.box[3])
            if p0 and p1:
                yb = min(p0[1], p1[1])
                block |= (xs[None, :] > min(p0[0], p1[0]) - .3) & (xs[None, :] < max(p0[0], p1[0]) + .3) & (ys[:, None] > yb - .3) & (ys[:, None] < yb + 1.5)
        S.maps = {"xs": xs, "ys": ys, "kind": kind, "block": block, "odd": odd}
        kw, kl = int(round(2 * c.half_w_m / c.cell_m)) | 1, int(round(2 * c.half_l_m / c.cell_m)) | 1
        box = lambda a: cv2.boxFilter(a.astype(np.float32), -1, (kw, kl), borderType=cv2.BORDER_CONSTANT)     # noqa: E731
        share, bad = box(good), box(block)
        cand = (share >= c.min_good) & (bad < 1.5 / (kw * kl)) & (np.abs(xs)[None, :] <= c.side_m) & (ys[:, None] >= c.near_m) & (ys[:, None] <= c.far_m)
        S.maps["cand"] = cand
        if not cand.any():
            soil = box(np.isin(kind, (GRASS, SOIL)))
            if not soil_checked and ((soil >= c.min_good) & (np.abs(xs)[None, :] <= c.side_m)).any():
                S.refused.append("it may be bare soil, but by colour I cannot tell soil from sand, gravel or hard earth. Push a stick in and tell me")
            elif share[(ys >= c.near_m) & (ys <= c.far_m)].max() < c.min_good:
                f = np.bincount(kind[(ys >= c.near_m) & (ys <= c.far_m)].ravel(), minlength=6)
                f[[GRASS, SOIL]] = 0
                S.refused.append(f"no clear patch of soil or grass, I see mostly {WORD[int(f.argmax())]}")
            else:
                S.refused.append("no patch without stones, roots or other things")
            return S
        # nearest to a throw the launcher can make, nearly in line, far from anything odd
        X, Y = np.meshgrid(xs, ys)
        xr, yr = X + c.cam_right_m, Y + c.cam_ahead_m
        rng, bear = np.hypot(xr, yr), np.degrees(np.arctan2(xr, yr))
        off = np.min(np.abs(rng[..., None] - np.array(c.throws_m)), 2)
        free = cv2.distanceTransform((~block).astype(np.uint8), cv2.DIST_L2, 3) * c.cell_m
        val = (1.5 * (off < c.throw_tol_m) - off - .06 * np.maximum(np.abs(bear) - c.in_line_deg, 0) - .02 * np.abs(bear) + .8 * np.minimum(free, .8)
               - 1.2 * np.maximum(rng - 3.8, 0) + (share - 1))              # past 4 m the slope cannot be measured well: nearer first
        val = np.where(cand, val, -99)
        why = "I could not measure the slope"
        for _ in range(3):
            i, j = np.unravel_index(val.argmax(), val.shape)
            if val[i, j] <= -90:
                break
            x, y = float(xs[j]), float(ys[i])
            ok, slope, unsure, why, x, y = self._flat(shape, x, y, rover_pitch_deg, rover_roll_deg, slope_by_hand_deg)
            if ok:
                xr1, yr1 = x + c.cam_right_m, y + c.cam_ahead_m
                r1, b1 = math.hypot(xr1, yr1), math.degrees(math.atan2(xr1, yr1))
                sure = float(min(1, (share[i, j] - .8) / .2) * min(1, .5 + free[i, j] / .7) * (1 - .06 * unsure) * (1 if y < 4 else .85))
                if sure < c.min_sure:
                    why = f"only {100 * sure:.0f} % sure of the best spot"
                else:
                    n = int(np.argmin(np.abs(np.array(c.throws_m) - r1)))
                    S.spot, S.sure, S.slope_deg = (x, y), min(sure, .95), slope
                    S.ground = WORD[int(np.bincount(kind[max(0, i - kl // 2):i + kl // 2 + 1, max(0, j - kw // 2):j + kw // 2 + 1].ravel()).argmax())]
                    S.range_m, S.bearing_deg, S.springs = r1, b1, n + 1
                    m = []
                    if abs(S.bearing_deg) > c.in_line_deg:
                        m.append(f"Turn the rover {abs(S.bearing_deg):.0f} degrees {'right' if S.bearing_deg > 0 else 'left'}.")
                    d = S.range_m - c.throws_m[n]
                    if abs(d) > c.throw_tol_m:
                        m.append(f"The throw is {'too short' if d > 0 else 'too long'} by {abs(d):.1f} m: move the rover.")
                    S.move = " ".join(m) or "The rover can stay where it is."
                    return S
            if why.startswith("the ground at the spot is hidden"):
                val[Y > ys[i] - .3] = -99                        # what lies behind it is hidden too
            val[(np.abs(X - xs[j]) < .45) & (np.abs(Y - ys[i]) < .7)] = -99
        S.refused.append(why)
        return S

    def _flat(self, shape, x, y, pitch, roll, hand):
        """(ok, slope, unsure, why not, x, y): x, y put right for ground that is not level with the wheels"""
        lim = self.c.max_slope_deg
        if hand is not None:
            return abs(hand) <= lim, float(abs(hand)), 1.0, f"the slope is {abs(hand):.0f} degrees, over {lim:.0f}", x, y
        if shape is None or not shape.ok:
            return False, None, 9, "I could not measure the slope" + (f": {shape.why}" if shape else ": no pictures from driving") + ". Lay a phone on the spot", x, y
        if pitch is None or roll is None:
            return False, None, 9, "I do not know how the rover itself stands. Lay a phone on its plate", x, y
        w = shape.walk(x * (y + .4) / y, y + .4)                 # a little farther: the ground behind the spot counts too
        h, k = self.cam.height_m, x / y
        lost = (False, None, 9, "the ground at the spot is hidden or too plain to measure its slope", x, y)
        if len(w) < 3:
            return lost
        t = np.array([q[2:4] for q in w])                        # one patch alone can be wrong: take the middle of three neighbours
        t = np.array([np.median(t[max(0, i - 1):i + 2], 0) for i in range(len(t))])
        w = [(q[0], q[1], a, b, q[4], q[5]) for q, (a, b) in zip(w, t)]
        # the line of sight through the flat-ground spot meets the real ground nearer (hill) or farther (dip)
        u = np.linspace(w[0][1], w[-1][1], 400)
        z = np.interp(u, [q[1] for q in w], [q[5] for q in w])
        hit = np.flatnonzero(z >= h * (1 - u / y) - 1e-4)
        if not len(hit):
            return lost
        yt = float(u[hit[0]])
        q = min(w, key=lambda q: abs(q[1] - yt))
        xt = k * yt
        if yt < self.c.near_m - .15:
            return False, None, 9, "the ground rises close in front of the rover", xt, yt
        if w[-1][1] < yt + .2:
            return lost
        steep = [math.hypot(p[2] + pitch, p[3] - roll) for p in w if p[1] <= yt + .45]
        s = math.hypot(q[2] + pitch, q[3] - roll)
        if s > lim:
            return False, s, q[4], f"the slope is about {s:.0f} degrees, over {lim:.0f}", xt, yt
        if s + q[4] > lim + 1.0 or max(steep) > lim + 1.5:
            return False, s, q[4], f"I am not sure of the slope (about {s:.0f}, plus or minus {q[4]:.0f} degrees)", xt, yt
        return True, s, q[4], "", xt, yt
