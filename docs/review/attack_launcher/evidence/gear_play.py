"""Play of every gear pair when all outlines print d mm fat on each face (d < 0: thin). Real tooth outlines cut out of the print meshes.
Play = how far one gear can turn while the other stands still, in mm at the pitch circle; also with the centres 0.2 mm closer than drawn. None = teeth overlap at every angle, they bind."""
from common import *
from manifold3d import CrossSection
def cut(n, z):                                    # outline in the model's own frame (all gears lie on the printer)
    return model(n).slice(z)
def play(a, b, ca, cb, pitch_deg_b, rb, closer=0.0):
    v = np.array(cb, float) - ca; v *= 1 - closer / np.linalg.norm(v)
    free = []
    for ph in np.arange(0, pitch_deg_b, 0.05):
        if (b.rotate(ph).translate(tuple(v)) ^ a).area() < 1e-3: free.append(ph)
    if not free: return None
    # widest window (cyclic)
    f = np.array(free); gaps = np.diff(np.r_[f, f[0] + pitch_deg_b]); k = int(np.argmax(gaps)); w = pitch_deg_b - gaps[k]
    return round(float(np.radians(w) * rb), 2)
J = {j["name"]: j["origin"] for j in ASM["joints"]}
main = (0.0, 0.0); XZ = lambda n: np.array([J[n][0], -J[n][2]])    # gear frames: Rx(-90), local y = -world z
pairs = [
 ("drive gear / big gear (hand)", "launch_drive_gear", 13, main, "launch_big_gear", 13, (82.75, 0), 40, 50.0),
 ("small gear / main gear (motor)", "drum_coupler", 8, main, "motor_pinion", 8, XZ("motor_pinion"), 16, 20.0),
 ("main gear / first of three", "drum_coupler", 42, main, "winch_idler_1", 42, XZ("winch_idler_1"), 26, 32.5),
 ("first / second of three", "winch_idler_1", 42, XZ("winch_idler_1"), "winch_idler_2", 42, XZ("winch_idler_2"), 26, 32.5),
 ("third / winch gear", "winch_idler_3", 42, XZ("winch_idler_3"), "winch_gear", 42, XZ("winch_shaft"), 20, 25.0)]
print("pair".ljust(34), "d each face:", *[f"{d:+.2f}".rjust(12) for d in (-0.05, 0, .05, .10, .15, .20)], "  (drawn centres | centres 0.2 closer)")
for nm, a, za, ca, b, zb, cb, z, r in pairs:
    A, B = cut(a, za), cut(b, zb); row = []
    for d in (-0.05, 0, .05, .10, .15, .20):
        g = (lambda s: s.offset(d) if d else s)
        A2, B2 = g(A), g(B)
        row.append(f"{play(A2,B2,ca,cb,360/z,r)}|{play(A2,B2,ca,cb,360/z,r,.2)}".rjust(12))
    print(nm.ljust(46), *row)
