"""2. The same formulas against tests other people really did. If a formula misses here, it is not to be trusted for the dart."""
import math, numpy as np
from soil import *
def free_head(d, w, phi, c, g, f):                     # short free pile, load at the ground: force at which it turns over
    n = 400; z = (np.arange(n) + .5) * d / n; dz = d / n
    if f == "hansen": k = np.array([hansen_K(phi, zz / w) for zz in z]); p = (k[:, 0] * g * z + k[:, 1] * c) * w
    else: Kp = math.tan(R(45 + phi / 2)) ** 2; p = (3 * Kp * g * z + np.minimum(3 + .5 * z / w, 9) * c) * w
    M = np.cumsum(p * z) * dz; i = np.searchsorted(M, M[-1] / 2); P = np.cumsum(p) * dz; return 2 * P[i] - P[-1]

if __name__ == "__main__":
    def rows(t, L):
        print("\n" + t)
        for r in L: print("   " + r)
    rows("upright rod dragged in glass beads (Albert 1999: measured F = 2.43 x 2500 x g x w x d2)", [
     f"w {w*1e3:.0f} d {d*1e3:.0f} mm: measured {albert(d,w):.2f} N; wedge phi 22/26: {wedge(d,w,90,22,0,0,15e3)[0]:.2f}/{wedge(d,w,90,26,13,0,15e3)[0]:.2f}; Broms(26) {broms(d,w,26,0,15e3):.2f}; Hansen(26) {hansen(d,w,26,0,15e3):.2f}"
     for w, d in ((.019, .051), (.016, .0465), (.0047, .095))])
    L = []
    for d, F, a in ((.15, 300, 57), (.34, 730, 65)):
        for ph in (32, 38): L.append(f"21 mm spike, dry sand, {d*1e3:.0f} deep, leaning {a} deg: measured {F} N; wedge phi {ph}: smooth {wedge(d,.021,a,ph,0,0,16.9e3)[0]:.0f}, rough {wedge(d,.021,a,ph,.67*ph,0,16.9e3)[0]:.0f}, level force {wedge(d,.021,a,ph,0,0,16.9e3,level=True)[0]:.0f}; Hansen {hansen(d,.021,ph,0,16.9e3):.0f}; Broms {broms(d,.021,ph,0,16.9e3):.0f}")
    for c in (2e3, 4e3): L.append(f"12 mm spike, moist sand, 180 deep, about 58 deg: measured 1000 N; wedge phi 38 c {c/1e3:.0f} kPa rough {wedge(.18,.012,58,38,25,c,17.6e3)[0]:.0f}; Hansen {hansen(.18,.012,38,c,17.6e3):.0f}; Broms {broms(.18,.012,38,c,17.6e3):.0f}")
    rows("leaning spikes pulled sideways in beach sand (Earth and Space 2022; one main spike plus a smaller one half way up)", L)
    L = []
    for soil, Ls, F in (("loamy", .152, 83), ("loamy", .229, 243), ("sandy", .152, 32), ("sandy", .229, 108)):
        for c, ph in (((5e3, 30), (12e3, 32)) if soil == "loamy" else ((0, 34), (1e3, 34), (2e3, 34))):
            L.append(f"{soil}, {Ls*1e3:.0f} long: measured {F} N; free pile c {c/1e3:.0f} phi {ph}: Hansen {free_head(Ls,.013,ph,c,16e3,'hansen'):.0f}, Broms {free_head(Ls,.013,ph,c,16e3,'broms'):.0f}")
    rows("tent pegs levered square to the peg (Backpacking Light, 6 pulls each, error 15 to 25 %; peg width not given, 13 mm assumed)", L)
    rows("beach auger, 102 mm blade 229 deep, moist sand, pulled straight up: measured 173 N", [
     f"cone breakout phi {ph}, c {c/1e3:.1f} kPa: {16e3*math.pi*.229*(.102**2/4+.102*.229*math.tan(R(ph))/2+.229**2*math.tan(R(ph))**2/3) + c*math.pi*.229*(.102+.229*math.tan(R(ph))):.0f} N" for ph in (30, 36) for c in (0, 1e3)])
