"""The carriage with the drive cup. Built with the seat at z = 0; it slides on the two rails."""
from common import *

def cup():
    """turns the screw. Hollow, so that the line runs through it. Two dogs with two gaps of 60 degrees"""
    b = cyl(R_CUP, CUP_BOT, 4) + cyl(10, 4, 37) - cyl(R_CUPIN, CUP_BOT - 1, 0) - cyl(5.5, -1, 38)
    ring = cyl(R_CUPIN + 1, CUP_BOT, 0) - cyl(R_DOG, CUP_BOT - 1, 1) - cone(R_CUPIN + 1.2, R_DOG, CUP_BOT, CUP_BOT + 11)
    def sector(a0, a1):
        n = 8; p = [(0, 0)] + [(40*math.cos(math.radians(a0 + (a1-a0)*i/n)), 40*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n + 1)]
        return Pos(0, 0, CUP_BOT - 1) * extrude(Polygon(*p, align=None), -CUP_BOT + 1)
    return b + (ring & sector(120, 240)) + (ring & sector(-60, 60)) - cone(7.5, 5.5, -.01, 3) - cone(25, R_CUPIN - .5, CUP_BOT - .01, CUP_BOT + 4)

def funnel():
    """does not turn. Leads the head into the cup and carries the steel ring over which the line leaves"""
    f = cyl(R_SKIRT, FUN_Z, 3.5) - cyl(R_CUP + 1.5, -29, 4) - cone(R_MOUTH, R_LIP, FUN_Z, -31) - cyl(R_LIP, -31.1, -28.9)
    f -= cone(R_MOUTH + 3, R_MOUTH, FUN_Z - .01, FUN_Z + 2)
    f -= Pos(0, 0, FUN_Z) * Torus(R_MOUTH + 2, RING_WIRE/2 + .02)
    # lighter: thin wall where no load runs
    return f - (cyl(R_SKIRT + 1, -30, -3) - cyl(R_CUP + 4.5, -31, 0))

def steel_ring(): return Pos(0, 0, FUN_Z) * Torus(R_MOUTH + 2, RING_WIRE/2)

def housing():
    mx, my = 0, CD
    base = cyl(R_SKIRT, 4, 13) + box(-14, 14, 0, CD + 15, 4, 13) + box(20, 58, -RAIL_Y - 9, RAIL_Y + 9, 4, 13)
    top = cyl(20, 28, 36) + box(-20, 20, 0, CD + 27, 28, 31) + box(19.5, 58, -RAIL_Y - 9, RAIL_Y + 9, 28, 34) + cyl(20, 28, 31, 0, CD + M_OFF)
    wall = box(46, 54, -30, 30, 13, 28) + box(-14, 14, -37, -31, 5, 31) + cyl(20, 28, 31, 0, -18)
    b = base + top + wall
    for s in (1, -1):
        b += cyl(9.5, 4, 82, RAIL_X, s*RAIL_Y)
        b += box(9, 48, *sorted((s*8.5, s*12.5)), 34, 72)                    # cheeks of the top pulley
        b += box(44, 51.7, *sorted((s*8.5, s*30)), 34, 82)                    # back web, the springs hold here
    b -= box(8, 49, -8.5, 8.5, 41, 90) + cyl(25.5, 13, 28)
    b -= cyl(16.05, 5, 13.1) + cyl(12.5, 3, 6) + cyl(16.05, 29, 36.1) + cyl(12.5, 27, 30)
    b -= cyl(18, 13, 28, mx, my) + cyl(6.4, 24, 32, mx, my) + cyl(4.2, 3, 14, mx, my)
    b -= box(42, 48, -4, 4, 3, 45)                                          # the line from the foot roller
    for s in (1, -1):
        b -= cyl(RAIL_D/2 + .25, 0, 90, RAIL_X, s*RAIL_Y) + box(RAIL_X, 62, s*RAIL_Y - 4, s*RAIL_Y + 4, 0, 90)
        for k in range(6):
            b -= cyl(1.6, 27, 32, 15.5*math.cos(math.radians(60*k + 30)), CD + M_OFF + 15.5*math.sin(math.radians(60*k + 30)))
    b -= ycyl(2.5, -14, 14, P_X, P_Z)
    return b

def bearing(z): return cyl(16, z, z + 7) - cyl(10, z - 1, z + 8)
def parts():
    g = Pos(0, 0, 15) * (gear(Z_GEAR, MOD, 11) - Cylinder(10, 40)); p = Pos(0, CD, 14.5) * (gear(Z_PIN, MOD, 12) - Cylinder(M_SHAFT/2, 40) - Pos(0, 0, 10) * Cylinder(6.5, 3, align=MIN))
    m = {"screwmotor_" + k: (Pos(0, CD, MOTOR_FACE) * v, c) for k, (v, c) in motor().items()}
    return dict(cup=(cup(), "blue"), funnel=(funnel(), "orange"), steel_ring=(steel_ring(), "steel"), housing=(housing(), "grey"), bearing_1=(bearing(5), "steel"), bearing_2=(bearing(29), "steel"),
                gear_big=(g, "blue"), gear_small=(p, "blue2"), pulley_top=(Pos(P_X, 0, P_Z) * pulley(R_P, 9, 2.5), "blue"), pulley_top_axle=(ycyl(2.45, -14, 14, P_X, P_Z), "steel"), **m)
