"""Hand sums: what is left of a section when only its walls and closed layers are solid (infill counts a tenth). python sections.py
6 walls = 2.4 mm sure, 5 closed layers = 1.0 mm. PLA: 35 MPa along, 15 across the layers, 7.5 shear between layers (physics/holds.py)."""
CORE = 0.10
bend = lambda b, h, wb, wh: 1.0 if b <= 2*wb or h <= 2*wh else 1 - (1-CORE) * (b-2*wb) * (h-2*wh)**3 / (b*h**3)
area = lambda a, b, wa, wb: 1.0 if a <= 2*wa or b <= 2*wb else 1 - (1-CORE) * (a-2*wa) * (b-2*wb) / (a*b)
if __name__ == "__main__":
    print("deck plate, 8 mm, bent (1 m wide): share of strength and stiffness left %.2f" % bend(1000, 8, 0, 1.0))
    M = 249 * 30 / 4                                   # one insert pulled with 249 N half way between two holds 30 mm apart, 30 mm wide strip
    s = M / (30 * 8**2 / 6); print("   249 N between two holds 30 mm apart, strip 30 wide: %.1f MPa solid, %.1f light, of 35" % (s, s / bend(1e3, 8, 0, 1)))
    t = 249 / (4 * 18 * 8); print("   the same 249 N leaves a solid block 18 x 18 x 8 as shear: %.2f MPa; soft inside may carry %.2f, the 2.4 mm of walls round the screw hole come on top" % (t, CORE * 7.5))
    print("front rail, root of a stop ear 24.5 x 25, across the layers: %.2f left; factor 6.0 -> %.1f by the mean stress (holds.py)" % (bend(24.5, 25, 2.4, 2.4), 6.0 * bend(24.5, 25, 2.4, 2.4)))
    print("front rail, channel wall 6 mm: %.2f left (it is nearly all wall)" % bend(100, 6, 2.4, 2.4))
    print("rear rail, square lug 12 x 11: %.2f left" % area(12, 11, 2.4, 1.0))
    print("steady pull, one screw in a 50 N tow: 53 N = %.2f of the 249 N case, so the same share of its stress" % (53/249))
    w = 6.6 * 9.81; print("weight of the whole machine on the deck: %.0f N on 550 cm2 = %.4f MPa" % (w, w / 55000))
    print("springs on the front rail's two seats: 34 N each drawn, at most 10 minutes; at rest 6.7 N each")
