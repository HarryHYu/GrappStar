"""Sums 1 to 3: springs, shot, sled stop, flight. Own method, no project code imported.
Units SI. Inputs: D51.md, KNOW_YOUR_MACHINE.md, the data blocks of params.py, spring positions from the CAD."""
import math
import random

G = 9.81
RAIL = math.radians(34)
STROKE, X0 = 0.241, 0.024
M_DART, M_SLED = 0.255, 0.146
WIRE, OD, FREE = 1.3716e-3, 15.875e-3, 0.1651           # 0.054 in, 5/8 in, 6-1/2 in
STATED = (7.0, 125.0)                                    # F0 N, k N/m
LB, IN = 4.44822, 0.0254
# maker: 8.64 lb at 11.9 in of stretch (shops); rate 0.65 (one shop, unit taken as lb/in); F0 is what is left over
K_CAT = 0.65 * LB / IN
CAT = (8.64 * LB - K_CAT * 11.9 * IN, K_CAT)


def coil():
    """rate from wire and coil: k = G d^4 / (8 D^3 N), body 5.25 in"""
    D = OD - WIRE
    out = []
    for g, body in ((77e9, 5.35), (79.3e9, 5.25), (80e9, 5.10)):
        n = body * IN / WIRE - 1
        out.append(g * WIRE ** 4 / (8 * D ** 3 * n))
    wire_len = math.pi * D * (5.25 * IN / WIRE + 2)
    return out, wire_len * math.pi * WIRE ** 2 / 4 * 7850


def energy(s):
    return s[0] * STROKE + 0.5 * s[1] * ((X0 + STROKE) ** 2 - X0 ** 2)


SPRING_KG = coil()[1]
# line of pull of the springs beside the middle of the rail (one side 47 mm, third 65 mm outside), mm -> m
SIDE = {1: 0.047, 2: 0.0, 3: (47 - 47 + 65) / 3 / 1000.0}
GUIDE = 0.20                                             # guided length of the sled
UP_OFF = 0.007                                           # springs (w 74) against the centre of the moving mass


def shot(n, s=STATED, mu=0.30, peel=0.46, line_kg_m=0.0007, m_dart=M_DART, r=0.027, drum_i=1.76e-5):
    """RK-free small steps in time. Friction: weight, plus the sled pressed crooked by the off-centre springs."""
    m_drum = (drum_i + 9 * line_kg_m * 0.0245 ** 2) / r ** 2
    m = m_dart + M_SLED + n * SPRING_KG / 3 + m_drum
    tilt = 2 * mu * (SIDE[n] + UP_OFF) / GUIDE
    x = v = t = wf = apk = 0.0
    dt = 1e-5
    while x < STROKE:
        fs = n * (s[0] + s[1] * (X0 + STROKE - x))
        fr = mu * (m_dart + M_SLED) * G * math.cos(RAIL) + tilt * fs
        a = (fs - fr - peel - (m_dart + M_SLED) * G * math.sin(RAIL)) / m
        apk = max(apk, a)
        v += a * dt
        x += v * dt
        t += dt
        wf += fr * v * dt
    return dict(v=v, t=t, g=apk / G, friction=wf, m=m, line=peel + m_drum * apk)


def stop(n, v, s=STATED, e_tpu=60e6):
    """Sled and a third of the springs run into two bumpers, each two oval TPU rings in a row (4 thick, 23 wide, mean
    radius 11.25 mm). One ring squeezed across: k = E I / (0.149 R^3). The springs still pull while it is stopped."""
    ring = e_tpu * (0.023 * 0.004 ** 3 / 12) / (0.149 * 0.01125 ** 3)
    k = 2 * ring / 2                                      # two bumpers side by side, two rings in a row
    ms = M_SLED + n * SPRING_KG / 3
    fp = n * (s[0] + s[1] * X0)
    x = (fp + math.sqrt(fp * fp + k * ms * v * v)) / k    # k x^2/2 = m v^2/2 + fp x
    return 0.5 * ms * v * v, k * x, math.pi / 2 * math.sqrt(ms / k), x


def flight(v0, peel=0.46, h=0.47, cda=0.0014, line_kg_m=0.0007, rover=True, line=9.0, used=0.5, drum=True, th=RAIL):
    """Point mass, air drag, line. The line pulls with the drum's rub plus what it takes to change the drum's speed
    (it runs at the dart's speed), never pushes. Drum radius falls as the line goes. The line in the air is heavy:
    half its weight hangs on the dart, the other half on the launcher."""
    x, z, vx, vz, t = 0.0, h, v0 * math.cos(th), v0 * math.sin(th), 0.0
    dt = 1e-4
    s = zmax = 0.0
    vline = v0
    out = None
    while z > 0.02:
        v = math.hypot(vx, vz)
        left = max(line - used - s, 0.0)
        if left <= 0 and out is None:
            out = (x, z, v)
            break
        r = math.sqrt(0.020 ** 2 + left * 1.15e-6 / (math.pi * 0.010))
        rub = peel * 0.027 / r if drum else 0.0
        me = (1.76e-5 + left * line_kg_m * 0.0245 ** 2) / r ** 2 if drum else 0
        d = math.hypot(x, z - h) or 1e-9
        ux, uz = (x / d, (z - h) / d) if d > 0.05 else (math.cos(th), math.sin(th))
        va = vx * ux + vz * uz                              # speed at which line is asked for
        slack = va < vline - 0.02
        acc = (va - vline) / dt if not slack else 0.0
        T = 0.0 if slack else max(0.0, rub + me * max(-60, min(60, acc)))
        vline = max(0.0, vline - rub / max(me, 1e-6) * dt) if slack else va
        T = min(T, 5.0)
        ml = line_kg_m * d if drum else 0.0
        q = 0.5 * 1.2 * cda * v
        m = M_DART + ml / 2
        ax = (-T * ux - q * vx) / m
        az = (-T * uz - q * vz) / m - G
        vx += ax * dt
        vz += az * dt
        x += vx * dt
        z += vz * dt
        s = max(s, d)
        t += dt
        zmax = max(zmax, z)
    return dict(x=x, t=t, top=zmax, v=math.hypot(vx, vz), vz=vz, vline=vline, out=s, end=out)


def line_end(v, k_line=1850.0):
    """Dart at speed v comes to the end of a tight line: F = v sqrt(k m). k: 667 N at 4 % stretch over 9 m."""
    return v * math.sqrt(k_line * M_DART)


def pct(a, p):
    a = sorted(a)
    return a[int(p * (len(a) - 1))]


if __name__ == "__main__":
    ks, mk = coil()
    print("rate from wire and coil N/m: low %.0f mid %.0f high %.0f; spring mass %.1f g" % (*ks, mk * 1000))
    print("maker: rate %.1f N/m, opening force %.2f N, 8.64 lb = %.1f N" % (CAT[1], CAT[0], 8.64 * LB))
    print("stated law at the maker's 302 mm: %.1f N, maker's limit 38.4 N" % (STATED[0] + STATED[1] * .302))
    for nm, s in (("stated", STATED), ("maker", CAT)):
        print(f"\n{nm}: rest {s[0]+s[1]*X0:.1f} N, drawn {s[0]+s[1]*.265:.1f} N, energy {energy(s):.2f} J each")
        for n in (1, 2, 3):
            a = shot(n, s)
            e, f, ts, tr = stop(n, a["v"], s)
            b = flight(a["v"])
            c = flight(a["v"], drum=False)
            print(f" {n}: v {a['v']:.2f} m/s, friction {a['friction']:.2f} J, {a['t']*1000:.0f} ms, {a['g']:.0f} g, line {a['line']:.1f} N | stop {e:.1f} J "
                  f"{f:.0f} N {ts*1000:.1f} ms {tr*1000:.0f} mm | range {b['x']:.2f} m (no line {c['x']:.2f}), {b['t']:.2f} s, top {b['top']:.2f}, lands {b['v']:.1f} m/s, line out {b['out']:.2f} m")
    random.seed(1)
    print("\nranges, 10 to 90 %, spring anywhere between maker and stated; rub 0.25 to 1.0 N; sled friction 0.2 to 0.45; CdA 6 to 30 cm2")
    for n in (1, 2, 3):
        V, X, F, E = [], [], [], []
        for _ in range(250):
            q = random.random()
            s = (CAT[0] + q * (7 - CAT[0]), CAT[1] + q * (125 - CAT[1]))
            pe = random.uniform(.25, 1.0)
            a = shot(n, s, mu=random.uniform(.2, .45), peel=pe, r=0.027)
            V.append(a["v"]); E.append(energy(s) * n)
            X.append(flight(a["v"], peel=pe, cda=random.uniform(.0006, .003))["x"])
            F.append(stop(n, a["v"], s, random.uniform(40e6, 110e6))[1])
        print(n, "E %.1f-%.1f J  v %.1f-%.1f  range %.1f-%.1f m  stop %.0f-%.0f N" % (min(E), max(E), pct(V, .1), pct(V, .9), pct(X, .1), pct(X, .9), pct(F, .1), pct(F, .9)))
    print("\n9 m of line: when is it used up? (stated springs, 0.5 m stays on the drum and at the rail)")
    for v in (8.1, 9, 10, 11):
        for pe in (.25, .46):
            b = flight(v, peel=pe)
            print(v, pe, "range %.2f, out %.2f, end %s" % (b["x"], b["out"], b["end"]), "force at end %.0f N" % (line_end(b["end"][2]) if b["end"] else 0))
    print("if the line jams on the drum at once near landing speed 7.5 m/s: %.0f N" % line_end(7.5))
