"""The drill as a solid, one function for the simulation's distance table and for the STL. s = distance back from the point (mm).
Run: python drill.py NAME out.sdf   (writes the table the simulation reads; the printable STL comes from make_stl.py)"""
import sys, numpy as np
from scipy.ndimage import distance_transform_edt

BASE = dict(pitch=12.0, D=16.0, core=8.0, starts=1, taper=14.0, tipD=4.8, tip_len=10.5, crest=0.7, root=8.0, shank_at=58.0, shankD=18.7, bore=3.1)
# pitch, D outside width, core thickness, starts (threads), taper = length over which the thread grows to full width (mm behind the point), tipD/tip_len = the point,
# crest and root = axial width of the wing at its outer edge and at the core, shank = the motor's sleeve behind the thread, bore = hole for the motor shaft
VARIANTS = {
    "today": {}, "pitch8": dict(pitch=8, root=5.5), "pitch10": dict(pitch=10, root=6.8), "pitch16": dict(pitch=16), "narrow13": dict(D=13), "wide19": dict(D=19),
    "thincore": dict(core=6.4), "thickcore": dict(core=10.0), "cone": dict(taper=40.0), "straight": dict(taper=5.0), "two_start": dict(starts=2, root=4.0),
    "tip_blunt": dict(tip_len=4.0, tipD=6.4), "tip_long": dict(tip_len=16.0, tipD=6.0), "wing_thin": dict(root=4.0, crest=0.8), "wing_wide": dict(root=10.0, crest=1.6),
    # candidates put together from the single changes (printable: wing edge 1.6 mm or more, core wall round the shaft hole 1.6 mm or more)
    "A_p16_thin": dict(pitch=16, core=6.4, root=6.0, crest=1.8), "B_p16_wide": dict(pitch=16, D=18, core=6.6, root=6.0, crest=1.8),
    "C_p16_longtip": dict(pitch=16, core=6.4, root=6.0, crest=1.8, tip_len=16, tipD=5.0), "D_p16_two": dict(pitch=16, starts=2, core=6.4, root=4.0, crest=1.8),
    "E_wide_longtip": dict(pitch=16, D=18, core=6.6, root=6.0, crest=1.8, tip_len=16, tipD=5.0), "F_wide_longtip_straight": dict(pitch=16, D=18, core=6.6, root=6.0, crest=1.8, tip_len=16, tipD=5.0, taper=6),
    "G_p20_wide_longtip": dict(pitch=20, D=18, core=6.6, root=7.0, crest=1.8, tip_len=16, tipD=5.0),
    # the same with wings that print standing without supports (under side 43 degrees from upright, edge 1.6 mm) and a point whose wall round the
    # steel shaft is 1.6 mm or more: core radius 3.2 mm where the shaft ends, 10.4 mm behind the point
    "P1_d16_p16": dict(pitch=16, D=16, core=6.4, crest=1.6, under=0.95, top=0.4, tip_len=10.4, tipD=6.4),
    "P2_d18_p16": dict(pitch=16, D=18, core=6.6, crest=1.6, under=0.95, top=0.4, tip_len=10.4, tipD=6.4),
    "P3_d18_p20": dict(pitch=20, D=18, core=6.6, crest=1.6, under=0.95, top=0.4, tip_len=10.4, tipD=6.4),
    "P4_d20_p20": dict(pitch=20, D=20, core=6.6, crest=1.6, under=0.95, top=0.4, tip_len=10.4, tipD=6.4),
}

def params(name):
    p = dict(BASE); p.update(VARIANTS[name]) if name in VARIANTS else p.update(dict((k, float(v)) for k, v in (q.split("=") for q in name.split(","))))
    p["starts"] = int(p["starts"]); return p

def inside(p, x, y, s, bore=False):
    """True where the drill's plastic (and the steel shaft in it) is"""
    r = np.hypot(x, y); th = np.arctan2(y, x); Rc = p["core"] / 2; Ro = p["D"] / 2; tl, rt = p["tip_len"], p["tipD"] / 2
    tp = 0.6 if "under" in p else 0.3; core = np.where(s < tl, tp + (rt - tp) * np.clip(s / tl, 0, 1), rt + (Rc - rt) * np.clip((s - tl) / 6.0, 0, 1))        # the point, then the core
    out = (s >= 0) & (r <= core)
    start = 0.5 * tl                                                                                                        # the thread begins half way up the point
    env = core + (Ro - core) * np.clip((s - start) / max(p["taper"], 1e-3), 0, 1)
    lead = p["pitch"]; space = lead / p["starts"]
    u = np.mod(s - lead * th / (2 * np.pi), space); u = np.where(u > space / 2, u - space, u)                               # axial distance to the middle of the nearest wing
    f = np.clip((r - core) / np.maximum(Ro - core, 1e-3), 0, 1); half = 0.5 * (p["root"] + (p["crest"] - p["root"]) * f)
    half = np.where(u > 0, half, half * 0.8)                                                                                # the two flanks are not quite alike, as today's
    if "under" in p:                                                                                                        # printable wing: the face that looks to the base slopes (axial mm per radial mm), the other is steeper
        half = 0.5 * p["crest"] + np.where(u > 0, p["under"], p["top"]) * np.clip(env - r, 0, None)
    out |= (s >= start) & (s <= p["shank_at"]) & (r <= env) & (np.abs(u) <= half)
    out |= (s > p["shank_at"] - 4) & (r <= np.clip(Rc + (p["shankD"] / 2 - Rc) * (s - p["shank_at"] + 4) / 8.0, Rc, p["shankD"] / 2))
    if bore: out &= ~((r < p["bore"] / 2) & (s > 10.0))
    return out

H, HALF, S0, S1 = 0.25, 12.0, -3.0, 70.0

def table(p, h=H):
    x = np.arange(-HALF, HALF + h / 2, h); s = np.arange(S0, S1 + h / 2, h)
    X, Y, S = np.meshgrid(x, x, s, indexing="ij"); m = inside(p, X, Y, S)
    d = distance_transform_edt(~m) * h - distance_transform_edt(m) * h + np.where(m, h / 2, -h / 2)
    return d.astype(np.float32), x, s

if __name__ == "__main__":
    p = params(sys.argv[1])
    d, x, s = table(p)
    with open(sys.argv[2], "wb") as f: f.write(np.array([len(x), len(s)], "<i4").tobytes()); f.write(np.array([H, -HALF, S0], "<f4").tobytes()); f.write(d.tobytes())
