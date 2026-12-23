"""Where every group is in a given moment. World: ground z = 0, x forward, screw enters the ground at the origin when it is set."""
import math, numpy as np
from params import *
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = x, y, z; return m
def Rz(a): a = math.radians(a); m = np.eye(4); m[0, :2] = math.cos(a), -math.sin(a); m[1, :2] = math.sin(a), math.cos(a); return m
def Ry(a): a = math.radians(a); m = np.eye(4); m[0, 0] = m[2, 2] = math.cos(a); m[0, 2] = math.sin(a); m[2, 0] = -math.sin(a); return m
def about(m, p): return T(*p) @ m @ T(*[-v for v in p])
MAST = Ry(-LEAN)                                        # mast frame to world: the top leans to -x
CUP_PARTS = ("cup", "gear_big")
def pose(name, group, seat=SEAT_HIGH, drive=0., slide=0., turn=0., screw="cup", drum=0., pawl=0.):
    """4x4 for one part. drive: robot x, slide: side slide, turn: cup angle. screw 'cup' = hangs in the cup, 'ground' = stays set"""
    rob = T(drive); mod = rob @ T(0, slide) @ MAST
    if group == "screw": return MAST if screw == "ground" else mod @ T(0, 0, seat - HT) @ Rz(turn)
    if group == "carriage":
        if name in CUP_PARTS: return mod @ T(0, 0, seat) @ Rz(turn)
        if name == "gear_small": return mod @ T(0, 0, seat) @ T(0, CD) @ Rz(-turn*Z_GEAR/Z_PIN) @ T(0, -CD)
        return mod @ T(0, 0, seat)
    if group == "fixed": return rob @ MAST
    if name in ("drum", "line_on_drum"): return mod @ about(Ry(drum), (DR_X, 0, DR_Z))
    if name == "pawl": return mod @ about(Ry(-pawl), (80, 0, 283))
    return mod
