"""Sums 7 to 10: winch and motor, rover, battery, strength by hand."""
import math
G = 9.81
print("== 7 WINCH ==")
T0, I0, IS, W0 = 6.0, 1.5, 12.0, 45 * 2 * math.pi / 60         # white wheel at 12 V: held torque, free and held current, free speed
R_M = 12 / IS
RW = 0.020 + 0.010 + 0.030                                      # wires 2 m of 14 AWG and plugs; pack; driver, ohm
print("wires, plugs, pack and driver: %.3f ohm" % RW)
ke = (12 - I0 * R_M) / W0
print("copper law: 12 V / 12 A gives %.1f N m per A before friction, the given 6 N m means only %.0f %% comes through the worm" % (ke, 100 * T0 / ((IS - I0) * ke)))


def gear(z1, z2, mu, r_bush_mm, m=2.5):
    """share that gets through one pair: sliding teeth, and the driven gear's plain bearing"""
    teeth = math.pi * mu * (1 / z1 + 1 / z2) * 0.75
    f = 1 / math.cos(math.radians(20))
    bush = mu * r_bush_mm * f / (m * z2 / 2)
    return (1 - teeth) * (1 - bush)


def pair1(mu):
    """white wheel -> main shaft: teeth, main gear on its d26 stub, and the small gear's d20 shaft in the cover
    (gear radius 20 mm, sits outside its bearing: 1.5 times the tooth force)"""
    return gear(16, 44, mu, 13) * (1 - mu * 10 / 20 * 1.06 * 1.5)


def chains(mu):
    e1 = pair1(mu)
    e2 = 1.0
    for a, b in ((30, 26), (26, 26), (26, 26), (26, 20)):       # a loose gear in the row feels the push of both neighbours
        e2 *= 1 - math.pi * mu * (1 / a + 1 / b) * 0.75
    e2 *= (1 - mu * 2 * 10 / 32.5) ** 3                         # three posts d20, two forces each
    e2 *= 1 - mu * 13 / 27 * 1.2                                # drum shaft in plain bearings
    return e1, e2


def winch(T, r=0.027, mu=0.12, V=11.1, t0=T0, lip=1.09):
    e1, e2 = chains(mu)
    drum = T * lip * r
    main = drum * 1.5 / e2
    wheel = main / 2.75 / e1
    I = I0 + (IS - I0) * wheel / t0
    vm = V - I * RW
    w = (vm - I * R_M) / ke
    v = max(0, w) / 2.75 * 1.5 * r
    pin = V * I
    heat = I * I * R_M + (vm * I - I * I * R_M - T * v) * 0.5       # guess: half of all rubbing is inside the motor
    return drum, main, wheel, I, v, I * RW, pin, heat, T * v / pin


for mu in (.08, .12, .2):
    print("friction %.2f: motor pair %.2f, winch row %.2f" % (mu, *chains(mu)))
print("pull N | drum N m  main  wheel | A | cm/s | volts lost in wires | W in | W heat in the motor | useful share")
for T in (0, 15, 27, 40, 50):
    print("%4d | %.2f %.2f %.2f | %.1f | %.1f | %.2f | %.0f | %.0f | %.2f" % ((T,) + tuple(x * (100 if i == 4 else 1) for i, x in enumerate(winch(T)))))
for nm, k in (("best (12 N m, little rub)", dict(mu=.08, t0=12)), ("worst (4.5 N m, dry)", dict(mu=.2, t0=4.5))):
    q = winch(50, **k)
    print("50 N, %s: main %.2f, wheel %.2f N m, %.1f A, %.1f cm/s" % (nm, q[1], q[2], q[3], q[4] * 100))
a, b = winch(20), winch(50)
print("slope for the program: %.1f N per A (full drum)" % (30 / (b[3] - a[3])))
for T in (40, 50):
    q = winch(T)[7] * 120
    print("2 minutes at %d N: %.1f kJ of heat, whole motor (1.28 kg, 460 J/kg K) +%.0f K, winding and core alone (0.3 kg) at most +%.0f K" % (T, q / 1000, q / (1.28 * 460), winch(T)[3] ** 2 * R_M * 120 / (.3 * 420)))
q = (11.1 / (R_M + RW)) ** 2 * R_M
print("held still: %.1f A, %.0f W, copper alone +%.0f K in 30 s" % (11.1 / (R_M + RW), q, q * 30 / (.15 * 390)))
print("draw with 3 springs:")
for nm, F in (("stated", 120.4), ("maker", 102.6)):
    for mu in (.12, .2):
        e1 = pair1(mu)
        ed = (1 - math.pi * mu * (1 / 26 + 1 / 40) * .75) * (1 - .1)      # one pair, rack and sled rub 10 %
        m = F * .05 * 26 / 40 / ed
        w = m / 2.75 / e1
        print("  %s springs, friction %.2f: main %.2f, wheel %.2f N m, %.1f A" % (nm, mu, m, w, I0 + (IS - I0) * w / T0))

print("\n== 8 ROVER ==  launcher 6.0 kg, 13.5 mm ahead of the middle, 134 mm over the plate (15 cm)")


def tip(mr, wb=.30, h=.55, ahead=.18 + .1195, dart=4.0, slope=0.0, ml=6.0):
    """line pull that lifts the rear wheels; slope + is nose up. Turning about the front wheels' foot."""
    s = math.radians(slope)
    f = wb / 2
    mom = 0
    for m, x, z in ((mr, 0, .10), (ml, .0135, .284)):
        mom += m * G * ((f - x) * math.cos(s) + z * math.sin(s))
    b = math.atan2(h - .02, dart)
    return mom / (h * math.cos(b) + (ahead - f) * math.sin(b)), mom


for mr in (3, 5, 10, 15):
    t, _ = tip(mr)
    lo, hi = tip(mr, h=.60)[0], tip(mr, h=.50)[0]
    tot = mr + 6
    s = math.radians(30)
    print("  %2d kg: tips at %.0f N (line 60 / 50 cm high: %.0f / %.0f) | 30 deg slope: tips at %.0f, needs %.0f firm (0.1), %.0f (0.2), %.0f loose (0.3) | level, stuck: 0.3: %.0f, 0.6: %.0f, 1.0: %.0f N" % (
        mr, t, lo, hi, tip(mr, slope=30)[0], *[tot * G * (math.sin(s) + f * math.cos(s)) for f in (.1, .2, .3)], *[tot * G * f for f in (.3, .6, 1.0)]))

print("\n== 9 BATTERY ==")


def wh(p, t):
    return p * t / 3600


eta = 11.1
draw = {n: wh(eta * (I0 + i / 2), 24) + wh(eta * (I0 + .3), 24) for n, i in ((1, 1.4), (2, 2.7), (3, 4.1))}    # half forward against the springs, half back
wind = wh(eta * 1.6, 6 / .055)
tow = wh(winch(40)[6], 2.2 / winch(40)[4])
gentle = wh(eta * 1.8, 40)
one = draw[3] + wind + tow + gentle
print("draw %.2f, gentle %.2f, tow 2.2 m at 40 N %.2f, wind home 6 m %.2f: together %.2f Wh (range %.1f to %.1f)" % (draw[3], gentle, tow, wind, one, .7 * one, 1.7 * one))
use = 57.7 * .8
for p in (12, 19, 25):
    print("  computer and radio %d W: empty in %.1f h; rounds of 5 min one after the other: %.0f; one each 10 min: %.0f" % (p, use / p, use / (one + p * 5 / 60), use / (one + p / 6)))
print("  motor only (computer on its own supply): %.0f rounds" % (use / one))
tb = .7 * .9 / (2.15 / .85 / 7.4)
print("  dart: %.1f h waiting; drills and arms per round about %.3f Ah of 0.7" % (tb, (.7 * 12 * 2 + .18 * 30) / 3600))

print("\n== 10 STRENGTH ==  PPA-CF 60-120 along, 25-30 across; PLA 40-55, 15-30; half to a third of that for many pulls")


def show(nm, s, lim, note=""):
    print("  %-52s %6.1f MPa of %4.0f  factor %.1f  %s" % (nm, s, lim, lim / s, note))


for P in (38, 75):
    # drill force: friction on the belly takes the rest; force square to the drill, elevation 40 deg
    R = (P - .35 * 2.5) / (math.cos(math.radians(40.25)) + .35 * math.sin(math.radians(40.25))) / 2
    r = 32 / math.sin(math.radians(49.75)) + .57 * 61                  # axle to the middle of the soil force
    Mz = R * r / 1000
    stop = Mz / .0147
    print(" pull %d N: %.1f N on each drill, %.2f N m about the axle, stop %.0f N" % (P, R, Mz, stop))
    od, idd = 15.9, 13.0
    I = math.pi * (od ** 4 - idd ** 4) / 64
    show("drill arm: tube round the motor, d15.9/13", Mz * 1000 * .84 / (I / (od / 2)), 60, "bending, layers in the plane")
    F = stop + R * .6
    M9 = F * 3.5
    show("dart axle d9 (3.5 mm overhang), across layers", M9 / (math.pi * 9 ** 3 / 32) + 0, 30)
    show("  same, shear", 4 / 3 * F / (math.pi * 81 / 4), 15)
    M5 = P * 5.0 / 4
    show("line post d5.8, 5 mm free, notch 1.5", 1.5 * M5 / (math.pi * 5.8 ** 3 / 32), 30, "across layers")
for nm, T in (("main shaft hex 22, 3 springs 4.6 N m", 4.6), ("  tow 50 N, 3.4 N m", 3.4), ("  filament breaks, 10.2 N m", 10.2)):
    show(nm, 5.32 * T * 1000 / 22 ** 3, 15, "twist, shear across layers")
for T in (50, 149):
    show("winch shaft hex 16.8 at %d N" % T, 5.32 * T * 1.09 * 27 / 16.8 ** 3, 15)
for nm, F in (("stated 40.1 N", 40.1), ("maker 34.2 N", 34.2)):
    d, Dm = 1.3716, 14.5
    b = 16 * F * Dm / (math.pi * d ** 3) * 1.08 + 4 * F / (math.pi * d * d)
    show("spring hook, bending, " + nm, b, .75 * 1650, "hard drawn wire, 75 % of 1650")
    show("  coils, twist", 8 * F * Dm / (math.pi * d ** 3) * 1.14, .45 * 1650)
Fp = 2 * 40.1
show("spring pin d8, two springs, slots 6.6 wide", Fp / 2 * 6.6 / 4 / (math.pi * 512 / 32), 60)
show("  shear at the four edges", 4 / 3 * 40.1 / 2 / (math.pi * 16), 15)
print("  pin screws: shape carries the pull; side force from rubbing %.0f N of 300 N a screw" % (.3 * Fp))
print("  M3 x 8 in plastic: 5 mm of thread, pi x 3 x 5 x 15 MPa x 0.5 = %.0f N" % (math.pi * 3 * 5 * 15 * .5))
print("  sled stop 700 N on 2 ears 8 thick, 23 wide, 23 out: %.1f MPa bending (PLA, blow)" % (350 * 14 / (23 * 16 ** 2 / 6)))
