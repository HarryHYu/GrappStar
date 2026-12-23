"""Rails, foot with fork, back plate, top yoke with springs, side slide."""
from common import *

def fork_plate():
    """V mouth, open to the back. The neck slides in when the robot backs up"""
    a = math.radians(45); pts = [(66, -36), (66, 36), (40, 38), (20, 38), (-20, 42), (MOUTH_X, MOUTH_Y + 9), (MOUTH_X, MOUTH_Y), (-R_FORK, R_FORK), (FORK_DX, R_FORK), (FORK_DX, -R_FORK), (-R_FORK, -R_FORK), (MOUTH_X, -MOUTH_Y), (MOUTH_X, -MOUTH_Y - 9), (-20, -42), (20, -38), (40, -38)]
    p = Pos(0, 0, FORK_Z0) * extrude(Polygon(*pts, align=None), FORK_Z1 - FORK_Z0)
    return p - cyl(R_FORK, FORK_Z0 - 1, FORK_Z1 + 1, FORK_DX)

def foot():
    b = fork_plate()
    for s in (1, -1):
        b += cyl(10, RAIL_Z0, 112, RAIL_X, s*RAIL_Y) + box(50, 66, s*RAIL_Y - 7, s*RAIL_Y + 7, RAIL_Z0, 112)
        b += box(45, 66, *sorted((s*7.5, s*12.5)), FORK_Z1 - 1, 103) + box(57, 66, *sorted((s*12, s*32)), FORK_Z1 - 1, 103)
        # ribs that stiffen the fork arms from below
        b += prism_xz([(60, 73), (-40, 73), (-40, 69), (30, 62), (60, 62)], *sorted((s*29, s*33)))
    for s in (1, -1): b -= cyl(RAIL_D/2 + .05, RAIL_Z0 + 2, 120, RAIL_X, s*RAIL_Y)
    return b - ycyl(2.5, -14, 14, F_X, F_Z)

def fingers():
    """two soft fingers: keep the screw from swinging out on the road, bend away for the neck"""
    o = []
    for s in (1, -1):
        o.append(Pos(0, 0, FORK_Z0 + 2) * extrude(Polygon((-24, s*25.6), (-29, s*29), (-27.5, s*8), (-24, s*8), align=None), 4))
    return Compound(children=o)

def plate():
    b = box(PLATE_X0, PLATE_X1, -48, 48, 68, PLATE_Z1) - box(60, 75, -13, 13, 82, 222) - box(60, 75, -30, 30, 280, 291)
    for z0, z1 in ((178, 224),): b -= box(60, 75, 20, 31, z0, z1) + box(60, 75, -31, -20, z0, z1)
    for s in (1, -1):
        b += box(56.3, 66, s*RAIL_Y - 2.7, s*RAIL_Y + 2.7, 112, PLATE_Z1)     # webs that carry the rails
        for z in ROD_Z: b += box(70.9, 94, *sorted((s*25, s*45)), z - 10, z + 10)
        # winch cheeks
    b += prism_xz([(70.9, 215), (70.9, 296), (84, 296), (108, 262), (108, 238), (98, 232)], 26, 31) + prism_xz([(70.9, 212), (70.9, 294), (100, 279), (116, 262), (116, 238), (100, 228)], -27, -23)
    for z in ROD_Z: b -= ycyl(6.15, -60, 60, ROD_X, z)
    return b - ycyl(8.05, 25, 32, DR_X, DR_Z) - ycyl(6.4, -30, -20, DR_X, DR_Z) - ycyl(2, 20, 40, 80, 283)

def yoke():
    b = box(38, 76, -48, 48, 590, 606) - box(38, 47, -32, 32, 585, 610) - box(56, 80, -24.5, 24.5, 585, 602)
    for s in (1, -1): b += box(56, 68, *sorted((s*24.5, s*28)), 604, 626)
    b = b + box(56, 68, -2, 2, 604, 626)
    b -= box(47, 56.1, -26, -14, 580, 620) + box(47, 56.1, 14, 26, 580, 620)
    for s in (1, -1): b -= cyl(RAIL_D/2 + .05, 580, 604, RAIL_X, s*RAIL_Y)
    return Pos(0, 0, 6) * (b - ycyl(2, -30, 30, 62, 619))

def spools(): return Compound(children=[ycyl(10, s*20 - 4.3, s*20 + 4.3, 62, 625) - ycyl(2, s*20 - 6, s*20 + 6, 62, 625) for s in (1, -1)])
def spool_axle(): return ycyl(1.95, -28, 28, 62, 625)
def rail(s): return cyl(RAIL_D/2, RAIL_Z0 + 2, 609.8, RAIL_X, s*RAIL_Y) - cyl(RAIL_ID/2, 0, 700, RAIL_X, s*RAIL_Y)
def slide_rod(z): return ycyl(6, -ROD_Y + 2, ROD_Y - 2, ROD_X, z) - ycyl(5, -200, 200, ROD_X, z)
def end_block(s):
    """wedge that holds the leaning slide on the upright back of the robot (x = ROB_X0 in the robot's frame)"""
    c, k = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN)); f = lambda z: (ROB_X0 + z*k)/c
    b = prism_xz([(75, 93), (74, 168), (f(168), 168), (f(93), 93)], *sorted((s*96, s*ROD_Y)))
    b -= ycyl(9, -120, 120, 98, 130)
    for z in ROD_Z: b -= ycyl(6.02, *sorted((s*90, s*108)), ROD_X, z)
    return b
def coil(y0, y1, z, r=8.2, w=.7, turns=8):
    h = Helix(abs(y1 - y0)/turns, abs(y1 - y0), r); p = Plane(h @ 0, z_dir=h % 0) * Circle(w)
    return Pos(ROD_X, min(y0, y1), z) * Rot(-90, 0, 0) * sweep(p, path=h, is_frenet=True)
def switch(): return box(31, 43, -4, 4, FORK_Z0 - 6, FORK_Z0) + box(27, 31, -2, 2, FORK_Z0 - 4, FORK_Z0)

def parts_slide():
    """moves to the side with the mast"""
    return dict(foot=(foot(), "green"), fingers=(fingers(), "yellow"), plate=(plate(), "green"), yoke=(yoke(), "green"), rail_L=(rail(1), "carbon"), rail_R=(rail(-1), "carbon"),
                spring_spools=(spools(), "steel"), spool_axle=(spool_axle(), "dark"), pulley_foot=(Pos(F_X, 0, F_Z) * pulley(R_F, 9, 2.5), "blue"), pulley_foot_axle=(ycyl(2.45, -14, 14, F_X, F_Z), "steel"), switch=(switch(), "black"))
def parts_fixed():
    """screwed to the robot"""
    return dict(slide_rod_low=(slide_rod(ROD_Z[0]), "carbon"), slide_rod_high=(slide_rod(ROD_Z[1]), "carbon"), end_block_L=(end_block(1), "green"), end_block_R=(end_block(-1), "green"))
