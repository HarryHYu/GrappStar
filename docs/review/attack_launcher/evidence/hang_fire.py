"""Hand sums, each done twice where it matters. Units: N, mm, N mm unless said."""
import math as m
F = lambda n, x: n * (4.0 + 0.114 * (x + 23.8))          # n springs, draw x mm
E = lambda n, x: n * (4.0 * x + 0.114 * ((x + 23.8) ** 2 - 23.8 ** 2) / 2) / 1000
print("spring force at full draw 241 mm, 1/2/3:", [round(F(n, 241), 1) for n in (1, 2, 3)], "N; stored", [round(E(n, 241), 1) for n in (1, 2, 3)], "J")
print("energy left at the first BAR line (211) and at 169 mm, 3 springs:", round(E(3, 211), 1), round(E(3, 169), 1), "J")
print("\n1 COLLAR JAMMED ON THE SHAFT (screw lead 45, r 11.5, 45 deg flanks, ring r 11.5)")
lam = m.atan(45 / (2 * m.pi * 11.5)); print(" lead angle", round(m.degrees(lam), 1))
finger = 0.88 * 0.5 * 23, 0.88 * 1.5 * 1.0 * 23     # push 0.88 N (good to 1.5), friction 0.5..1.0
print(" soft finger can turn the collar with", [round(x) for x in finger], "N mm")
for pull in (5, 20, 50):
    for mu in (.08, .12, .16, .2, .25, .3, .4):
        ph = m.atan(mu / m.cos(m.radians(45)))
        on = 11.5 * m.tan(lam + ph) + mu * 11.5      # torque per N of squeeze, tightening
        off = 11.5 * m.tan(ph - lam) + mu * 11.5     # to loosen; negative = comes off alone
        N = pull * 27 / on
        print(f"  pull {pull:2d} N, friction {mu:.2f}: squeeze {N:4.0f} N, loosening needs {N*off:6.0f} N mm", "JAMS" if N * off > finger[0] else "ok")
print("\n2 SLED HANGS ON THE LINE (collar still in the drum when the gear lets go)")
for n in (1, 2, 3):
    f = F(n, 238); tq = f * 27 * 1.5 / 1000
    print(f"  {n} springs: line {f:.0f} N, main shaft {tq:.1f} N m; steady share of the filament fuse (10.16): {tq/10.16:.0%}, sudden load up to twice: {2*tq/10.16:.0%}")
print("\n3 STOP FORCE ON THE SIDE PLATE (hottest point 25 MPa at 510 N, finite elements of the design team; PLA 35 MPa once, about half for many shots)")
for nm, N in (("two springs, expected rubber", 397 * (9.9 / 14.8) ** .5), ("three springs, expected rubber", 397), ("three springs, stiffest rubber", 512), ("three springs, second calculation 640 N scaled to 14.8 J", 640 * (14.8 / 18.1) ** .5), ("three springs, EMPTY, 870 N scaled", 870 * (14.8 / 18.1) ** .5)):
    print(f"  {nm:58s} {N:4.0f} N: {N*25/510:4.1f} MPa, factor {35/(N*25/510):.1f}")
print("\n4 THE LOADED RED BAR: to pull it out against friction 0.3 on both faces:", [round(2 * .3 * F(n, 211)) for n in (1, 2, 3)], "N for 1, 2, 3 springs. Then the sled is free")
print("\n5 LINE PAID OUT if the drum stays locked while the motor runs on from the shot (431.9) to the rest (553.8):", round((553.8 - 431.9) * 1.5 * m.pi / 180 * 27), "mm")
