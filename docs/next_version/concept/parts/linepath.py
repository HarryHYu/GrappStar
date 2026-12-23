"""Where the line runs: drum, foot roller, top pulley, down through the hollow drive, screw. Points in the mast frame (x, z), y = 0."""
import math, numpy as np
from params import *
def mast_points(seat, full=False):
    rd = 14.1 if full else DR_R + .6; a0 = -.09
    Q = [(DR_X - rd*math.cos(a0), DR_Z - rd*math.sin(a0))] + [(F_X + R_F*math.cos(a), F_Z + R_F*math.sin(a)) for a in np.linspace(a0, -math.pi, 14)]
    return Q + [(P_X + R_P*math.cos(a), seat + P_Z + R_P*math.sin(a)) for a in np.linspace(0, math.pi, 20)]
def over_ring(seat): return [(-4.2, seat + 6), (-4.9, seat + 1.5)] + [(-(R_MOUTH + 2) + 3.7*math.cos(a), seat + FUN_Z - 3.7*math.sin(a)) for a in np.linspace(.62, 1.4, 6)]
