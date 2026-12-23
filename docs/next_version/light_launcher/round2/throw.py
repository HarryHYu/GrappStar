"""What does a slower throw cost, and does a brake on the last bit of line help?  CALCULATED with point masses.  python throw.py
The line pulls back toward the rail's end.  Rail end 25 cm above the deck, deck 8 cm above the sand.  1 mm line, 0.7 g/m (G), laid loose: every bit of line is jerked up to speed (that costs half of its work)."""
import math
UP, G, LAM = math.radians(27), 9.81, .7e-3
def leave(draw, m, sled=.057, spring=.053, eta=.85): W = 1e-3*((4+.114*23.8)*draw+.057*draw**2); return math.sqrt(2*W*eta/(m+sled+spring/3))
def fly(v, m, h=.33, brake=0., from_=9., wind=0., T0=.15, dt=2e-4, cda=.006):
    x, z, vx, vz, t = 0., h, v*math.cos(UP), v*math.sin(UP), 0.
    while z > 0:
        s = math.hypot(vx, vz); T = T0+LAM*s*s+(brake if x > from_ else 0); D = .6*cda*s; M = m+LAM*x/2
        r = math.hypot(x, h-z)+1e-9; vx += (-D*(vx-wind)-T*x/r)/M*dt; vz += (-G*m-D*vz+T*(h-z)/r)/M*dt; x += vx*dt; z += vz*dt; t += dt
        if vx < 0: vx = 0
    return x, math.hypot(vx, vz), vz, t
if __name__ == "__main__":
    for g in (69, 104):
        m = g/1000; print(f"scoop {g} g")
        for d in (241, 200, 163, 130): v = leave(d, m); x, w, vz, t = fly(v, m); x0, w0, *_ = fly(v, m, T0=0, h=.33); a = fly(v*.93, m, T0=.3)[0]; b = fly(v*1.05, m, T0=.05)[0]; print(f"   draw {d} mm: leaves {v:.1f} m/s, {m*v*v/2:.1f} J, lands {x:.1f} m away ({a:.1f} to {b:.1f}) at {w:.1f} m/s")
    m = .104
    for d in (241, 163):
        v = leave(d, m); x, w, _, _ = fly(v, m)
        for B in (0, 2, 4, 6): y, u, vz, _ = fly(v, m, brake=B, from_=x-.5); print(f"104 g, draw {d}: brake {B} N on the last 50 cm: lands at {y:.2f} m with {u:.1f} m/s, of it down {-vz:.1f}")
        print(f"   the last 50 cm take {.5/(v*math.cos(UP)):.2f} s; a hand needs about 0.2 s only to react")
