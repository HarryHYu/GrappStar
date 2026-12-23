"""Drum, ratchet, pawl, winch motor. Sits on the back plate above the robot's deck."""
from common import *
def drum():
    w = DR_W/2
    d = ycyl(DR_R, -w, w, DR_X, DR_Z) + ycyl(DR_FL, w, w + 2, DR_X, DR_Z) + ycyl(DR_FL, -w - 2, -w, DR_X, DR_Z)
    n = 14; pts = []                                                       # ratchet wheel: the pull of the line turns it against the pawl
    for i in range(n):
        a = 2*math.pi*i/n; pts += [(DR_X + 20.5*math.cos(a), DR_Z + 20.5*math.sin(a)), (DR_X + 16.5*math.cos(a + .06), DR_Z + 16.5*math.sin(a + .06))]
    d += prism_xz(pts, w + 1.9, w + 7)
    return d - ycyl(M_SHAFT/2, -40, 5, DR_X, DR_Z) - ycyl(2.5, 5, 40, DR_X, DR_Z)
def line_pack(r=14.1): return ycyl(r, -DR_W/2, DR_W/2, DR_X, DR_Z) - ycyl(DR_R, -30, 30, DR_X, DR_Z)
def pawl(up=0.):
    p = prism_xz([(76.5, 287), (83.5, 287), (92.5, 271.6), (90, 268.6), (87, 268.9), (76.5, 279)], 20, 24.5) - ycyl(2, 10, 40, 80, 283)
    return Pos(80, 0, 283) * Rot(0, -up, 0) * Pos(-80, 0, -283) * p
def servo(): return box(71.5, 83.7, 33.5, 60, 272, 294.8) + ycyl(5.8, 31.2, 33.5, 80, 283) + ycyl(1.9, 20, 31.2, 80, 283)
def bearing(): return ycyl(8, 26, 31, DR_X, DR_Z) - ycyl(2.5, 25, 32, DR_X, DR_Z)
def axle(): return ycyl(2.45, 5.5, 32, DR_X, DR_Z)
def parts():
    m = {"winchmotor_" + k: (Pos(DR_X, -27, DR_Z) * Rot(90, 0, 0) * Rot(0, 0, 0) * v, c) for k, (v, c) in motor().items()}
    return dict(drum=(drum(), "blue"), line_on_drum=(line_pack(), "line"), pawl=(pawl(), "orange"), pawl_servo=(servo(), "black"), drum_bearing=(bearing(), "steel"), drum_axle=(axle(), "steel"), **m)
