"""The screw that stays in the ground. z = 0 is the ground line."""
from build123d import *
from params import *

def rod():
    b = Pos(0, 0, -285) * Cylinder(D_ROD/2, 299, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tip = Pos(0, 0, -300) * Cone(.8, D_ROD/2, 15, align=(Align.CENTER, Align.CENTER, Align.MIN))
    eye = Pos(0, 0, EYE_Z) * Rot(90, 0, 0) * Torus(4.2, 1.6)
    post = Pos(0, 0, 13) * Cylinder(2.5, 4)
    return b + tip + eye + post

def thread(z0, z1):
    """printed sleeve with the thread; two of them, because 285 mm do not fit a 256 mm printer"""
    h = z1 - z0
    core = Pos(0, 0, z0) * Cylinder(D_CORE/2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    path = Pos(0, 0, z0 + 2) * Helix(PITCH, h - 5, D_CORE/2 - 1)
    p = path @ 0
    prof = Plane(p, x_dir=(1, 0, 0), z_dir=path % 0) * Polygon((0, -2.4), (D_THREAD/2 - D_CORE/2 + 1, -.9), (D_THREAD/2 - D_CORE/2 + 1, .9), (0, 2.4), align=None)
    fl = sweep(prof, path=path, is_frenet=True)
    return core + fl - Pos(0, 0, z0 - 1) * Cylinder(D_ROD/2, h + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))

def neck():
    """orange tube with a slot to the robot: from above the line runs in its middle, from the side it slips out of the slot down to the eye"""
    c = lambda r, z0, z1: Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = c(R_HEAD, -3, 10) + Pos(0, 0, 10) * Cone(R_HEAD, R_NECK, 3, align=(Align.CENTER, Align.CENTER, Align.MIN)) + c(R_NECK, 13, PIN_Z)
    b += (Pos(0, 0, PIN_Z) * Sphere(R_HEAD)) & c(30, PIN_Z - 30, HT)        # a ball, so that the cup may sit on it at an angle
    b -= c(R_BORE, 14, HT + 1) + c(D_ROD/2, -4, 14.1)
    b -= Pos(R_HEAD/2 + 2, 0, (15 + HT + 1)/2) * Box(R_HEAD + 4, SLOT_W, HT - 14)
    return b - pins(3.0)

def pins(r=2.95):
    return Compound(children=[Pos(0, 0, PIN_Z) * Rot(0, 0, a) * Pos((R_PIN + 8)/2, 0, 0) * Rot(0, 90, 0) * Cylinder(r, R_PIN - 8) for a in PIN_ANG])

def parts():
    return dict(rod=(rod(), "steel"), thread_low=(thread(-285, -145), "red"), thread_top=(thread(-145, -3), "red"), neck=(neck(), "orange"), pins=(pins(), "steel"))
