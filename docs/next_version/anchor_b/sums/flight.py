"""Does the fork land point first? Plane flight with pitching: tail ring + line drag. Start angle against distance and landing angle. Run: python flight.py"""
import math, json, numpy as np
R = math.radians
def fly(m, I, xcg, v0, deg, S=.0042, xf=.264, xb=.231, Sb=.0040, line=.08, x_line=.265, q0=0., wob=0., h0=.35, dt=5e-4):
    """x measured from the tips. S: side area of the tail ring (span x chord x 2), slope 3 per rad; Sb body (flat), slope 1.2; line: drag pull at the tail in N (grows with speed squared, value at 8 m/s)"""
    x, y = 0., h0; vx, vy = v0 * math.cos(R(deg)), v0 * math.sin(R(deg)); th, q = R(deg + wob), q0; t = 0; mx = 0; ym = 0
    while y > 0 and t < 4:
        v = math.hypot(vx, vy); g = math.atan2(vy, vx); a = math.atan2(math.sin(th - g), math.cos(th - g)); Q = .6 * v * v
        ln = Q * S * 3 * math.sin(a) + 1e-12; lb = Q * Sb * 1.2 * math.sin(a); D = Q * .0016 + line * (v / 8) ** 2; Lf = line * (v / 8) ** 2 * math.sin(a)
        M = -(ln * (xf - xcg) + lb * (xb - xcg) + Lf * (x_line - xcg)) - Q / v * S * 3 * (xf - xcg) ** 2 * q
        N = ln + lb; ax = (-D * math.cos(g) - N * math.sin(g)) / m; ay = (-D * math.sin(g) + N * math.cos(g)) / m - 9.81
        vx += ax * dt; vy += ay * dt; x += vx * dt; y += vy * dt; q += M / I * dt; th += q * dt; t += dt; ym = max(ym, y)
        if y < ym: mx = a
    return dict(dist=x, t=t, axis=-math.degrees(th), path=-math.degrees(math.atan2(vy, vx)), v=math.hypot(vx, vy), top=ym)
if __name__ == "__main__":
    import sys, os
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mass.json"); M = json.load(open(f)) if os.path.exists(f) else dict(m=.128, I=8.5e-4, xcg=.150)
    print(M)
    for v in (7., 8., 9.):
        for deg in (45, 60, 68, 74):
            rr = [fly(M["m"], M["I"], M["xcg"], v, deg, q0=q, wob=w) for q in (-1.5, 0, 1.5) for w in (-4, 0, 4)]; n = fly(M["m"], M["I"], M["xcg"], v, deg)
            print(f"{v:.0f} m/s, thrown at {deg}: {n['dist']:.1f} m, top {n['top']:.1f} m, {n['t']:.2f} s, hits {n['v']:.1f} m/s, path {n['path']:.0f}, dart axis {n['axis']:.0f} deg below level (with a bad start {min(r['axis'] for r in rr):.0f} to {max(r['axis'] for r in rr):.0f})")
