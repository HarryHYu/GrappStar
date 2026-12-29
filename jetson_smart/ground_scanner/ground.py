"""Where a point of the ground is in the camera picture, and the grid that lies on the ground.
Ground: flat. x = metres to the right of the camera, z = metres ahead. The camera is `height` metres above the ground and looks down by `tilt` degrees.
The lens is treated as ideal (no bending), so near the corners of a wide webcam a cell can be a few centimetres off."""
import json
import math
import os

import numpy as np

CELL = 0.20                          # metres, side of one square
COLS = 10                            # squares from left to right (2 m)
ROWS = 12                            # squares from near to far
CELL_PX = 32                         # pixels per square in the view from above
LIMITS = {"height": (0.10, 2.0), "tilt": (5.0, 70.0), "hfov": (30.0, 130.0)}
STANDARD = {"height": 0.50, "tilt": 25.0, "hfov": 72.0}


class Camera:
    def __init__(self, height=0.50, tilt=25.0, hfov=72.0, near=None):
        self.height, self.tilt, self.hfov, self.near = height, tilt, hfov, near

    def focal(self, w):
        return w / 2 / math.tan(math.radians(self.hfov) / 2)

    def project(self, x, z, w, h):
        """ground point -> (u, v) in a picture of w x h, or None if it is behind the camera"""
        t = math.radians(self.tilt)
        depth = z * math.cos(t) + self.height * math.sin(t)
        down = self.height * math.cos(t) - z * math.sin(t)
        if depth <= 0.02:
            return None
        f = self.focal(w)
        return (w / 2 + f * x / depth, h / 2 + f * down / depth)

    def horizon(self, w, h):
        """the picture line where flat ground ends"""
        return h / 2 - self.focal(w) * math.tan(math.radians(self.tilt))

    def start(self, w, h):
        """distance of the first row: the nearest ground that is still in the picture"""
        if self.near is not None:
            return self.near
        t = math.radians(self.tilt)
        r = (h - 4 - h / 2) / self.focal(w)                 # slope of the ray through the lowest picture line
        a = math.atan(r) + t                                # its angle below level
        z = self.height / math.tan(a) if a > 0.02 else 10.0
        return min(max(math.ceil(z * 20) / 20, 0.10), 5.0)

    def cell_corners(self, row, col, w, h):
        """the four corners of one square: near left, near right, far right, far left (picture pixels)"""
        z0 = self.start(w, h) + row * CELL
        x0 = (col - COLS / 2) * CELL
        p = [self.project(x0, z0, w, h), self.project(x0 + CELL, z0, w, h),
             self.project(x0 + CELL, z0 + CELL, w, h), self.project(x0, z0 + CELL, w, h)]
        return None if any(q is None for q in p) else np.array(p, np.float32)

    def cell_centre(self, row, col, w, h):
        return ((col - COLS / 2 + 0.5) * CELL, self.start(w, h) + (row + 0.5) * CELL)

    def top_view(self, picture, px=CELL_PX):
        """the ground seen from straight above. Returns (view, inside): row 0 of the view is the NEAREST row of the grid.
        inside = 255 where the view shows a real picture point"""
        import cv2                                          # only here, so that make_test_ground.py runs inside Blender
        h, w = picture.shape[:2]
        z0 = self.start(w, h)
        x0, x1, z1 = -COLS / 2 * CELL, COLS / 2 * CELL, z0 + ROWS * CELL
        ground = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        src = np.array([self.project(x, z, w, h) for x, z in ground], np.float32)
        W, H = COLS * px, ROWS * px
        dst = np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32)
        m = cv2.getPerspectiveTransform(src, dst)
        view = cv2.warpPerspective(picture, m, (W, H), flags=cv2.INTER_LINEAR)
        inside = cv2.warpPerspective(np.full((h, w), 255, np.uint8), m, (W, H), flags=cv2.INTER_NEAREST)
        return view, inside

    def pixels_per_cell(self, row, w, h):
        """how wide one square of this row is in the real picture"""
        z = self.start(w, h) + (row + 0.5) * CELL
        a, b = self.project(0, z, w, h), self.project(CELL, z, w, h)
        return 0 if a is None or b is None else abs(b[0] - a[0])

    def save(self, path):
        with open(path, "w") as f:
            json.dump({"height": round(self.height, 3), "tilt": round(self.tilt, 2), "hfov": self.hfov}, f)

    @classmethod
    def load(cls, path, **given):
        d, problem = {}, ""
        if os.path.exists(path):
            try:
                with open(path) as f:
                    d = {k: float(v) for k, v in json.load(f).items() if k in ("height", "tilt", "hfov")}
            except (OSError, ValueError, AttributeError, TypeError):
                problem = "settings not readable: standard height and tilt"
                print(problem + " (" + path + ")")
        d.update({k: v for k, v in given.items() if v is not None})
        for k, (low, high) in LIMITS.items():
            if k in d:
                d[k] = min(max(d[k], low), high) if math.isfinite(d[k]) else STANDARD[k]
        camera = cls(**d)
        camera.problem = problem
        return camera
