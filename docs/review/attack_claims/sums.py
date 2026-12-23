#!/usr/bin/env python3
"""Own sums, worked out again from the inputs only. No program of the project is imported. Standard library only, about 5 seconds.
Run: python3 docs/review/attack_claims/sums.py        Everything is CALCULATED. Inputs marked (guess) are the project's guesses.
"ok" = the project's number lies within the tolerance beside it. "LOOK" = it does not, see ATTACK_CLAIMS.md."""
import math, random
G = 9.81; sin, cos, rad = math.sin, math.cos, math.radians
n = 0
def show(what, mine, theirs, unit, tol=0.05, note=""):
    global n; n += 1
    ok = abs(mine - theirs) <= tol * max(abs(theirs), 1e-9)
    print(f"{n:2d} {'ok  ' if ok else 'LOOK'} {what:<66} mine {mine:9.3g}  project {theirs:9.3g} {unit:<8}{note}")
def info(s): print("        ", s)

print("== A. springs, speed, throw")
F0, K, X1, X2 = 4.0, 114.0, 0.0238, 0.2647                      # N, N/m, m: maker's two limits, not weighed (guess)
F = lambda x: F0 + K * x
E1 = F0 * (X2 - X1) + K / 2 * (X2**2 - X1**2)
show("energy in three springs", 3 * E1, 14.8, "J")
show("force of three drawn springs", 3 * F(X2), 103, "N")
DART, SLED, SPR, DRUM, MU, TH = 0.2547, 0.1473, 0.0530, 0.0294, 0.30, rad(34)   # kg; friction (guess)
def shot(k):
    """the push in small steps: springs - friction (weight and the couple of the springs on the rail) - weight along the rail - finger on the drum"""
    m = DART + SLED + DRUM + k * SPR / 3; c = {1: .058, 2: .011, 3: .0327}[k]; x, v, t, dt = X2, 0.0, 0.0, 1e-5
    a0 = 0
    while x > X1:
        f = k * F(x); fr = MU * ((DART + SLED) * G * cos(TH) + 2 * f * c / 0.115)      # guide length of the sled about 115 mm (guess)
        a = (f - fr - (DART + SLED) * G * sin(TH) - 0.42) / m; a0 = max(a0, a); v += a * dt; x -= v * dt; t += dt
    return v, t, a0 / G
def fly(v, h=0.47, line=0.46, th=TH, slope=0.0):
    """dart as a ball: weight, air (Cd A = 0.0016 m2, guess), line that pulls back along the path"""
    x = 0; z = h; vx, vz = v * cos(th), v * sin(th); t = 0; top = z; dt = 2e-4
    while z > x * math.tan(slope):
        s = math.hypot(vx, vz); d = (0.5 * 1.2 * 0.0016 * s * s + line) / DART
        vx -= d * vx / s * dt; vz -= (G + d * vz / s) * dt; x += vx * dt; z += vz * dt; t += dt; top = max(top, z)
    return x, t, top
V = {}
for k, sp, di in ((3, 7.24, 4.8), (2, 6.03, 3.5), (1, 3.82, 1.7)):
    v, t, a = shot(k); V[k] = v; show(f"speed, {k} spring(s)", v, sp, "m/s", .06, f"(push {1000*t:.0f} ms, {a:.0f} g)" + (" my friction guess weighs most here; not an error of the project" if k == 1 else ""))
    show(f"distance, {k} spring(s), line on, rover", fly(sp)[0], di, "m", .06, "(with the project's speed)")
show("distance, 3 springs, no line", fly(7.24, line=0)[0], 5.5, "m")
show("highest point, 3 springs", fly(7.24)[2], 1.25, "m")
show("energy in the flying dart, 3 springs", DART / 2 * 7.24**2, 6.7, "J")
info(f"brake on the line 0.26 / 1.24 N instead of 0.46: {fly(7.24, line=.26)[0]:.1f} / {fly(7.24, line=1.24)[0]:.1f} m (project 5.2 / 3.6)")
info(f"spring 10 % weaker or stronger in energy: {fly(7.24*.95)[0]:.1f} to {fly(7.24*1.05)[0]:.1f} m")

print("== B. holding force: pressure on two leaning drills, then slide or tip, whichever comes first")
A, LEN, BELLY, ROPE = rad(49.75), 0.0607, 0.5, 0.018
def width(s):                                                    # from the tip: point 14 mm long, then 16 mm
    return 0.016 * min(1, s / 0.014)
def hold(c, phi, gam, ropeh=ROPE):
    """c kPa, phi deg, gam kN/m3. Pressure = c*(3+z/2w up to 9) + 3 Kp gam z, square to the drill. Tail edge 160 mm, drill enters at 77 mm, tip 116 mm"""
    kp = math.tan(rad(45 + phi / 2))**2; P = Mx = Mz = 0.0; N = 200
    for i in range(N):
        s = LEN * (i + .5) / N; z = (LEN - s) * sin(A); w = width(s)
        p = c * min(9, 3 + 0.5 * z / 0.016) + 3 * kp * gam * z; f = 2 * p * 1000 * w * LEN / N
        P += f; Mz += f * z; Mx += f * (0.077 + (LEN - s) * cos(A))
    zc, xc = Mz / P, Mx / P; W = 0.2547 * G
    hold.last = P; H, D = P * sin(A), P * cos(A); slide = H + BELLY * (D + W)
    need, have = ropeh * slide + zc * H, D * (0.160 - xc) + W * (0.160 - 0.082)
    return slide, need / have, slide * min(1, have / need)
random.seed(1)
CL = dict(loam=((3, 8), (27, 33), (14, 18), 38, (20, 60)), bed=((1, 3), (25, 31), (11, 14), 17, (10, 28)), damp=((.5, 2), (32, 38), (16, 18), 14, (8, 25)), dry=((0, .3), (30, 40), (14.5, 17), 6, (3, 14)))
for k, (c, f, g, best, (lo, hi)) in CL.items():
    r = sorted(hold(random.uniform(*c), random.uniform(*f), random.uniform(*g))[2] for _ in range(1500)); q = lambda p: r[int(p * len(r))]
    show(f"hold, {k}", q(.5), best, "N", .35, f"(10 to 90 %: {q(.1):.0f} to {q(.9):.0f}; project likely {lo} to {hi})")
s, ratio, h = hold(5, 28, 18); info(f"middle loam (5 kPa, 28 deg): slides at {s:.0f} N; nose-up moment is {ratio:.2f} of what holds it down. Close to 1: neither 'slides first' nor 'tips first' is safe to claim")
info(f"the same with the rope 55 cm up, dart 2 m away: rope rises {math.degrees(math.atan(.53/2)):.0f} degrees, so the belly rubs less and the nose lifts sooner")
P1 = 75 / hold(5, 28, 18)[0] * hold.last / 2; show("force on each arm stop at 75 N", P1 * (0.1026 - 0.028) / 0.0147, 197, "N", .20, "(soil force on one drill x 75 mm / 14.7 mm)")

print("== C. what a rover needs, and what the launcher itself eats")
need = lambda m, a, f=0.2: m * G * (sin(rad(a)) + f * cos(rad(a)))
show("launcher alone, 6 kg, 30 degrees", need(6, 30), 40, "N")
show("mass that 38 N move on 30 degrees", 38 / need(1, 30), 5.8, "kg")
show("50 kg rover on 30 degrees", need(50, 30), 330, "N")
show("home page: 20 kg, 15 degrees, wheels manage 10", 20 * G * (sin(rad(15)) - math.tan(rad(10)) * cos(rad(15))) / G, 1.7, "kg", .05)
def even(hold_, m=6.6):
    a = 0.0
    if need(m, 0) > hold_: return None
    while need(m, a) < hold_: a += .01
    return a
for g_, h_ in (("settled soil", 38), ("dug bed", 17), ("damp sand", 14), ("dry sand", 6)):
    e = even(h_); info(f"the 6.6 kg set uses up the whole {h_} N of {g_} by itself (freely rolling wheels, drag 0.2) " + (f"from {e:.0f} degrees on" if e is not None else "even on level ground"))
info(f"on 30 degrees the set asks for {need(6.6, 30):.0f} N and gives 38: with freely rolling wheels the rover is better off WITHOUT it")

print("== D. tipping, wheel base 30 cm, launcher in the middle, line 55.3 cm up")
def tip(m, slope=0, L=6.25, h=0.553, zL=0.29, zr=0.10, base=0.30, xl=0.014):
    a = rad(slope); hold_ = G * (m * (base / 2 * cos(a) + zr * sin(a)) + L * ((base / 2 - xl) * cos(a) + zL * sin(a)))
    down = math.atan((h - 0.02) / 4); return hold_ / (h * cos(down) + 0.148 * sin(down))      # rope comes off 14.8 cm ahead of the front axle and goes down to the dart 4 m away
for m, t in ((3, 22), (5, 27), (10, 40), (15, 53)): show(f"tips, {m} kg rover, level", tip(m), t, "N")
show("tips, 5 kg rover, 20 degrees uphill", tip(5, 20), 38, "N", .08)
for m in (5, 10, 15):
    info(f"{m:2d} kg rover + launcher on 30 degrees, freely rolling wheels: needs {need(m+6.25,30):.0f} N, tips at about {tip(m,30):.0f} N, dart holds 38 N, program stops at 40 N")
show("next page: 5 kg rover, line at 10 cm, 2 kg set", 7 * G * .15 / .10, 100, "N")
m = 11.25; info(f"window on the level, 5 kg rover: may pull 2/3 of the tipping pull = {2/3*tip(5):.0f} N = {2/3*tip(5)/m/G:.2f} of its weight. The wheels must miss by less than that, or the anchor cannot help")

print("== E. gears, winch, current (motor 6 N m, 12 A held, 1.5 A free: guess)")
draw = 3 * F(X2) * 0.050 * 26 / 40 / 0.85
show("main shaft at full draw", draw, 3.9, "N m")
show("filament fuse / draw (report line 170 says 2.2)", 10.16 / draw, 2.2, "x", .05)
KT = 1.978 * 6 / 10.5; show("current at full draw", 1.5 + draw / KT, 5.0, "A")
main = 50 * 1.091 * 0.027 * 1.5 / 0.649
show("main shaft at 50 N", main, 3.4, "N m"); show("current at 50 N", 1.5 + main / KT, 4.5, "A")
rpm = 16.4 * (1 - main / 11.87) * 1.5; v50 = rpm / 60 * 2 * math.pi * 0.027
show("winding speed at 50 N, full drum", 100 * v50, 4.6, "cm/s", .08)
show("film f_pull2 'calculated speed'", 100 * 16.4 * 1.5 / 60 * 2 * math.pi * .027, 11, "cm/s", .05, "(mine: free running, the fastest there is)")
info(f"winch power at 40 N and 5 cm/s: {40*.05:.1f} W")

print("== F. batteries, time")
show("rover battery with 19 W", 11.1 * 5.2 * .8 / 19, 2.4, "h"); show("rover battery with 25 W", 11.1 * 5.2 * .8 / 25, 1.84, "h", .05, "(same project, two answers)")
show("dart battery", .9 * .7 * 7.4 * .85 / (5 * .43), 1.85, "h")
info(f"drilling 46.5 mm deep along a 50 degree drill = {LEN*1000:.0f} mm; pitch 12 mm at 60 turns a minute: {LEN*1000/12/60*60:.1f} s without any slip, 9 to 15 s needs {LEN*1000/12/9*100:.0f} to {LEN*1000/12/15*100:.0f} % feed")

print("== G. weight, print, money")
bought = dict(motor=1.28, bearings=.24, springs=.16, boards=.11 + .20, wires=.08, screws=.06)
show("launcher empty, motor 1.28 kg", 3.94 + sum(bought.values()), 6.0, "kg"); show("with battery and dart", 3.94 + sum(bought.values()) + .34 + .255, 6.6, "kg")
show("study guide line 375 (battery and dart included)", 3.94 + sum(bought.values()) + .34 + .255, 6.2, "kg", .05)
hrs = [71.80, 3.92, 33.45, 5.42, 21.71, 5.31]; show("launcher print time", sum(hrs), 142, "h", .01)
info("plastic that the 15 plates really use, from ready.json: 4.29 kg PLA, 0.576 kg PPA-CF, 0.051 kg TPU = 4.9 kg. Site: 3.3 + 0.64 kg")
show("shopping, sum of the site's lines", 276 + 120 + 69 + 60 + 53 + 633, 1211, "A$", .001)
show("gain per launcher sold", 2500 - 1906, 594, "A$", .001); show("ours : theirs, launcher weight", 6.0 / .543, 11, "x")
info(f"hold per kg carried, dry sand: theirs {75/.793:.0f} N/kg measured, ours {6/6.6:.1f} N/kg calculated. Settled loam: ours {38/6.6:.1f} N/kg, theirs unknown")

print("== H. eyes, dice, Moon")
show("dart 8.5 J on 12 mm across", 8.5 / (math.pi * .006**2) / 1000, 75, "kJ/m2")
low = lambda k: .025**(1 / k)
show("10 of 10: true rate at least", 100 * low(10), 69, "%", .01); show("20 of 20", 100 * low(20), 83, "%", .01); show("30 of 30", 100 * low(30), 88, "%", .01)
w = lambda k: 100 * k / (k + 1.96**2); info(f"testkit T1 says 72 and T3 says 89: that is the other formula (Wilson): {w(10):.0f} and {w(30):.0f}. Two formulas in one project")
show("dart on the Moon", .255 * 1.62, .4, "N")

print("== I. the study's points, with the weight and hold that its own drawing gives")
WT = dict(hold=25, proof=20, stuck=15, simple=15, weight=10, law=10, back=5)
pts = lambda **s: sum(WT[a] * s[a] for a in WT) / 5
h5 = lambda *h: 5 * sum(min(1, x / 150) for x in h) / 4
show("screw first, as printed", pts(hold=h5(110, 165, 145, 250), proof=4, stuck=2, simple=4, weight=4.2, law=5, back=4), 79, "points", .01)
show("plough, as printed", pts(hold=h5(150, 170, 120, 165), proof=3, stuck=5, simple=4, weight=2.8, law=1, back=3), 73, "points", .01)
info(f"screw first with 1.6 kg as drawn (3.0 for weight like idea 8, 1.61 kg): {pts(hold=h5(110,165,145,250),proof=4,stuck=2,simple=4,weight=3.0,law=5,back=4):.0f}")
info(f"... and the 30 mm screw that is drawn (73, 109, 95, 221 N):            {pts(hold=h5(73,109,95,221),proof=4,stuck=2,simple=4,weight=3.0,law=5,back=4):.0f}   (plough 73)")
info(f"plough if it only skates in settled soil (their own low end, 0 N):       {pts(hold=h5(150,170,120,0),proof=3,stuck=5,simple=4,weight=2.8,law=1,back=3):.0f}")
print(n, "numbers compared")
