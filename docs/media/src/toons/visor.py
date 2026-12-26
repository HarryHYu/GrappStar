"""Keeps his face inside the glass of the helmet: tongue, teeth, beard, nose, eyes. Call it after the man is built for this picture:
    visor.fit(him.k, visor.ramp(i, RANGES))            (mo1 to mo3b have film_moon.tuck() and do not need it)
Every point near or beyond the glass is pushed back towards the middle of the helmet along one smooth curve (the further out, the more; the order front to back
stays, so nothing is pressed flat). At the sides, below and behind, the white shell is closed: there a point is only held back just before it would
come through (the beard's lower edge when the mouth is wide open). dent: how far the visor is pressed in (figure's lengths) round the direction nc: the face stays behind the rubber too."""
import numpy as np
from mathutils import Matrix

R_IN = 0.385 * 0.955            # inside of the glass (toon.helmet), figure's lengths, round the middle of the head (0, 0, 0.265)
MARGIN, SOFT = 0.012, 0.075     # stays this far inside; the curve begins this far before that
SHELL_SOFT = 0.020              # behind the white shell (inside 0.363) it begins late: what one sees through the glass does not change
FACE = {"toon_" + n for n in ("hair", "mouth", "tongue", "teeth", "nose", "cheek", "cheek_blue", "eye", "iris", "pupil", "glint", "skin", "skin_blue")}


def ramp(i, ranges, fade=4.0):
    """0 to 1: full inside the ranges [(a, b)] (picture numbers), soft over `fade` pictures outside each end"""
    w = max([min(1.0, max(0.0, 1.0 - max(a - i, i - b, 0.0) / fade)) for a, b in ranges] or [0.0])
    return w * w * (3 - 2 * w)


def fit(k, weight=1.0, dent=0.0, nc=(1.0, -0.05, 0.30), shell=0.0):
    """shell 0..1: besides, hold what lies behind the white shell (tips of the top hair), whether the glass needs it or not; the glass side is left as it is"""
    if weight <= 0 and shell <= 0: return
    C = (k.H @ Matrix.Translation((0, 0, 0.265))).inverted(); n_ = np.array(nc, float); n_ /= np.linalg.norm(n_)
    for o in k.parts:
        try:
            if o.data.materials[0].name not in FACE: continue
        except (ReferenceError, IndexError): continue
        M = np.array(C @ o.matrix_basis); n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        w = v @ M[:3, :3].T + M[:3, 3]; r = np.maximum(np.linalg.norm(w, axis=1), 1e-9); d = w / r[:, None]
        lim = np.full(n, R_IN - MARGIN)
        if dent > 1e-4: s = np.arccos(np.clip(d @ n_, -1, 1)) * 0.368; lim -= np.maximum(dent * np.exp(-(s / 0.105) ** 2) - 0.20 * dent * np.exp(-((s - 0.19) / 0.050) ** 2), 0)
        r0 = lim - SOFT; new = np.where(r > r0, r0 + SOFT * (1 - np.exp(-np.maximum(r - r0, 0) / SOFT)), r)
        r1 = lim - SHELL_SOFT; hid = np.where(r > r1, r1 + SHELL_SOFT * (1 - np.exp(-np.maximum(r - r1, 0) / SHELL_SOFT)), r)
        front = np.clip((d[:, 0] - 0.25) / 0.20, 0, 1); front = front * front * (3 - 2 * front)          # 1 where one looks through glass, 0 where the shell is
        new = r + (new * front + hid * (1 - front) - r) * weight
        if shell > 0:
            side = np.clip((d[:, 0] - 0.47) / 0.08, 0, 1); side = 1 - side * side * (3 - 2 * side)       # the shell covers d_x < 0.47
            new = np.minimum(new, r + (hid - r) * shell * side)
        if np.abs(new - r).max() < 1e-5: continue
        w = d * new[:, None]; I = np.linalg.inv(M); o.data.vertices.foreach_set("co", (w @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()
