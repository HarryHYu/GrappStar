"""Written AFTER reading the project's code: my own mistakes put right, and the proofs for the differences."""
import contextlib
import io
import math
import a_spring_shot_flight as A
with contextlib.redirect_stdout(io.StringIO()):
    import d_machine as M

print("1 sled stop again. A coil spring answers slowly: its wave needs sqrt(m/k) = %.0f ms, the stop lasts 4 ms. So not a third of" % (1000 * math.sqrt(A.SPRING_KG / 125)))
print("  the spring mass hits the ring, only a push sqrt(k m) v per spring:")
for n in (1, 2, 3):
    for nm, s in (("stated", A.STATED), ("maker", A.CAT)):
        v = A.shot(n, s)["v"]
        row = []
        for e in (30e6, 60e6, 110e6):
            k = e * (0.023 * 0.004 ** 3 / 12) / (0.149 * 0.01125 ** 3)
            f0 = n * (s[0] + s[1] * A.X0) + n * math.sqrt(s[1] * A.SPRING_KG) * v / 2
            x = (f0 + math.sqrt(f0 * f0 + k * A.M_SLED * v * v)) / k
            row.append(k * x)
        print("   %d springs, %s: %.0f / %.0f / %.0f N for ring stiffness 30 / 60 / 110 MPa" % (n, nm, *row))

print("\n2 battery again: 24 short steps, most of each step turns empty; and after a 4.4 m throw and 2.2 m of tow only about 2 to 4 m are left to wind")
fwd = sum(17.1 / 98 / (1 - .4 * (i + .5) / 24) * 11.1 * (1.5 + 3.3 * (.25 + .75 * (i + .5) / 24)) + 36 / 98 * 11.1 * 1.6 for i in range(24))
back = 24 * 45 / 59 * .6 * 11.1 * 1.6
wind = 11.1 * 1.6 * 3 / .055
tow = M.winch(40, mu=.15)[6] * 2.2 / M.winch(40, mu=.15)[4]
gentle = .3 * 11.1 * 1.7 * 40
tot = (fwd + back + wind + tow + gentle) / 3600
print("  draw %.2f, wind home %.2f, tow %.2f, gentle %.2f: %.2f Wh a round" % ((fwd + back) / 3600, wind / 3600, tow / 3600, gentle / 3600, tot))
for p in (19, 25):
    print("  computer %d W, one round each 10 min: %.0f rounds; motor alone: %.0f" % (p, 46.2 / (tot + p / 6), 46.2 / tot))

print("\n3 winch with the project's friction 0.15 in MY formulas:")
q, a = M.winch(50, mu=.15), M.winch(20, mu=.15)
print("  motor pair %.2f, row %.2f; 50 N: main %.2f, wheel %.2f N m, %.2f A; slope %.1f N/A (project 0.72, 0.65, 3.41, 1.72, 4.51, 16.6)" % (*M.chains(.15), q[1], q[2], q[3], 30 / (q[3] - a[3])))

print("\n4 one spring sits 47 mm beside the middle, not 65:")
v47 = A.shot(1)["v"]
A.SIDE[1] = .065
v65 = A.shot(1)["v"]
A.SIDE[1] = .047
print("  47 mm: %.2f m/s, 65 mm: %.2f m/s (project 4.22)" % (v47, v65))

print("\n5 the tow pushes the sled off its stop: push = T (1.091 - cos bend), bend = 34 deg + atan(0.565 / distance)")


def bend(d):
    return math.radians(34) + math.atan2(.565, d)


for nm, pre in (("stated, 2 springs", 2 * (7 + 125 * .0238)), ("maker, 2 springs", 2 * (A.CAT[0] + A.CAT[1] * .0238)),
                ("maker, 3 springs", 3 * (A.CAT[0] + A.CAT[1] * .0238)), ("maker, 1 spring", A.CAT[0] + A.CAT[1] * .0238)):
    r = []
    for d in (1, 2, 3, 4, 5):
        r.append(.9 * pre / (1.091 - math.cos(bend(d))))
    far = .9 * pre / (1.091 - math.cos(math.radians(34)))
    print("  %-18s rest force %4.1f N: allowed pull at 1 / 2 / 3 / 4 / 5 m: %s N; very far away %.0f N" % (nm, pre, " / ".join("%.0f" % x for x in r), far))

print("\n6 drill speed: 100 turns a minute is at 12 V; the dart has 7.4 V (6 to 8.4)")
for V in (6.8, 7.4, 8.4):
    w0 = 100 * V / 12
    print("  %.1f V: free %.0f turns a minute, 109 mm of way at 12 mm a turn: %.1f s free, %.1f s at 40 %% of the held torque" % (V, w0, 109 / 12 / w0 * 60, 109 / 12 / (.6 * w0) * 60))
print("\n7 leg: at the 150 mA stop the motor gives (150-25)/(180-25) x 0.21 = %.2f N m; my slow torque on the back is 0.16 without rubbing" % (.21 * 125 / 155))
print("\n8 the spring law against the maker's own limit point (302 mm, 38.4 N): stated %.1f N, that is %+.0f %%" % (7 + .125 * 302, 100 * ((7 + .125 * 302) / 38.4 - 1)))
print("  for any opening force from 0 to 7 N the maker's point gives k = %.3f to %.3f N/mm; 0.125 needs an opening force of %.1f N" % ((38.4 - 7) / 302, 38.4 / 302, 38.4 - .125 * 302))
for f0 in (0.65, 2.5, 4.0, 5.5, 7.0):
    k = (38.4 - f0) / .302
    print("    opening %.2f N, k %.0f N/m: %.1f N drawn, %.2f J a spring, rest force of two %.1f N" % (f0, k, f0 + k * .265, A.energy((f0, k)), 2 * (f0 + k * .0238)))
