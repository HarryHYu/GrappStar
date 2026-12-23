"""The brake's ribs with three springs drawn: as drawn, and cut to the bearing's real slots."""
F = 3 * (4.0 + 0.114 * 264.7); T = F * 50 / 1000; L = 13.6
print(f"rack force {F:.0f} N, brake torque {T:.1f} N m (one spring {T/3:.1f})")
def row(n, r, w, h):      # r of the push, rib width, height that really touches
    Q = T * 1000 / r; print(f"  {n:44s} push {Q:4.0f} N: side pressure {Q/(h*L):5.1f} MPa, shear at the root {Q/(w*L):4.1f}, bending {6*Q*h/2/(L*w*w):5.1f}")
row("outer rib in the PLA gear, as drawn 5.6 wide", 22.85, 5.6, 1.15)
row("outer rib, 2.6 wide for a 3 mm slot", 22.85, 2.6, 1.15)
row("inner rib on the black axle, as drawn 2.6 tall", 11.4, 5.6, 2.45)
row("inner rib, 1.4 tall for a 1.6 slot", 10.8, 5.6, 1.25)
print("allowed: PLA about 35 short, 15 for many times or for minutes; PPA-CF side pressure about 60 short, 30 for minutes")
Fd = T * 26 / 40 * 1000 / 0.9
print(f"drive gear and sleeve carry {Fd/1000:.1f} N m, {Fd/1000/T:.0%} of that")
