"""Is there a screw for the crank, where do its two holes meet, which of the six ways round lets it in, and what is gained?"""
from wlib import *; sh, ck = S["shaft"], S["crank"]
rod = lambda z, a, r=.5, L=30: m3.Manifold.cylinder(L, r, r, 16).rotate((90, 0, 0)).translate((0, 0, float(z))).rotate((0, 0, float(a)))
ck = min((Rz(ck, a) for a in np.arange(-6, 6.1, .5)), key=lambda s: ov(s, sh))
def holes(s, lab):
    out = []
    for z in np.arange(20.5, 32, .5):
        for a in range(0, 360, 5):
            full = rod(z, a) ^ m3.Manifold.cylinder(200, 19.5, 19.5, 64).translate((0, 0, -50)); v = ov(full, s); 
            if v < .05*full.volume(): out.append((float(z), a))
    print(lab, "a thin rod from the outside to the middle is free at (z, angle):", out[:12], len(out))
holes(sh, "shaft:"); holes(ck, "crank:")
for k in range(6):
    c = Rz(ck, 60*k); best = max((ov(rod(z, a, 1.2, 40) ^ m3.Manifold.cylinder(100, 14, 14).translate((0, 0, -20)), sh+c), 0) for z in (24.,) for a in (0,)); print(f"  crank turned {60*k} deg on the six sides: fits", ov(c, sh) < 1)
