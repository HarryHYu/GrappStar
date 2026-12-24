"""Which shape makes the 0.1 g six-sided piece give before the leg's ring when the layers hold only 12 MPa?  (LEG_ROUND_12.md)
All CALCULATED, nothing tested.  python leg_layers.py DIR [run]   (DIR gets one folder a variant; with "run" legfe37.py is run first, about 2 to 6 min each)"""
import os, sys, json, math, subprocess; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); D = sys.argv[1]
V = {"base": ({}, "as it is"), "f2": ({"h": .2}, "as it is, finer grid 0.2 mm"), "slot32": ({"slot_w": 3.2}, "shaft slot 3.2 wide"), "noslot": ({"slot_y": [7.3, 7.4]}, "no shaft slot at all (cannot be put on)"),
     "wide": ({"y1": 11.5}, "side plate 0.3 thicker"), "web": ({"y1": 11.5, "slot_y": [7.3, 9.6]}, "same, slot 0.3 shorter"), "R59": ({"R": 5.9}, "ring 0.3 thicker"),
     "all": ({"R": 5.9, "y1": 11.5, "slot_w": 3.2, "slot_y": [7.3, 9.6]}, "all of these together"), "small": ({"bore_r": 2.75, "hex_f": 2.54}, "smaller six-sided piece"), "four": ({"bore_r": 2.55, "hex_f": 2.34}, "much smaller six-sided piece")}
if "run" in sys.argv:
    for n, (a, _) in V.items(): os.makedirs(f"{D}/{n}", exist_ok=True); subprocess.run([sys.executable, ("round11/leg_long/fast.py" if n == "f2" else "legfe37.py"), "out39", os.path.abspath(f"{D}/{n}"), json.dumps(a)], cwd=K, check=True, stdout=subprocess.DEVNULL)
LIM, T = .38, .305; W = 12.; out = []; p = lambda s="": (print(s), out.append(s))
p("ALL CALCULATED (grid 0.3 mm, 99.5 % value; with 0.2 mm the ring is 5 % higher). The piece gives at 0.38 N m a side (with rubbing). Bad layers hold 12 MPa.")
p("\nHAND SUM, ring: about 4 flats share 297 N at 0.305 N m, so 93 N each at 0.38; section 2.55 x 3.4 = 8.7 mm2: 10.7 MPa before any bending. No room for error at 12.")
F = 2*LIM/.123; M = F*13; w = 4.35*2.2**2/6
p(f"HAND SUM, foot: {F:.1f} N at 123 mm from the hinge, all on one end 13 mm out: {M:.0f} N mm; section 4.35 x 2.2: {M/w:.0f} MPa; on both ends evenly {M/w/2:.0f}; length for 12 MPa {4.35*M/w/W:.1f} mm")
p("\nRING, layers as printed today (leg on its back), worst of both turning ways, pull / shear between layers")
for n, (_, t) in V.items():
    r = json.load(open(f"{D}/{n}/legfe37.json"))["res"].values(); a = max(q["across_z_tension"][0] for q in r); b = max(q["across_z_shear"][0] for q in r); m = max(a, b)*LIM/T
    p(f"  {t:42s}{a:5.1f} /{b:5.1f} at 0.305  -> {m:5.1f} at the piece's limit  {'ok' if m <= W else 'over 12'}")
r = json.load(open(f"{D}/base/legfe37.json"))["res"].values(); a = max(q["across_y_tension"][0] for q in r); b = max(q["across_y_shear"][0] for q in r); m = max(a, b)*LIM/T
p(f"  {'as it is, PRINTED ON ITS SIDE':42s}{a:5.1f} /{b:5.1f} at 0.305  -> {m:5.1f} at the piece's limit  {W/m:.2f} times safe")
r = json.load(open(f"{D}/f2/legfe37.json"))["res"].values(); a = max(q["across_y_tension"][0] for q in r); b = max(q["across_y_shear"][0] for q in r); m = max(a, b)*LIM/T
p(f"  {'the same, finer grid 0.2 mm':42s}{a:5.1f} /{b:5.1f} at 0.305  -> {m:5.1f} at the piece's limit  {W/m:.2f} times safe")
p("\nTILTED ROUND ITS LONG AXIS (0 = on its back, 90 = on its side): ring / foot, MPa between the layers at the piece's limit")
sig = [np.load(f"{D}/base/sig_{k}.npz")["s"] for k in (1, -1)]
for g in range(0, 91, 10):
    x = 0
    for sg in (1, -1):
        n = np.array([0, sg*math.sin(math.radians(g)), math.cos(math.radians(g))])
        for s in sig:
            Tn = s@n; N = Tn@n; x = max(x, np.percentile(np.maximum(N, 0), 99.5), np.percentile(np.linalg.norm(Tn-N[:, None]*n, axis=1), 99.5))
    x *= LIM/T; ps = np.radians(np.arange(17, 62)); f = max(np.max(M/w*np.sin(math.radians(62)-ps)/math.sin(math.radians(45))*np.sin(ps+q*math.radians(g))**2) for q in (1, -1)); p(f"  {g:3d} deg  {x:5.1f} / {f:5.1f}  {'both ok' if max(x, f) <= W else ''}")
open(H+"/checks/leg_layers.txt", "w").write("\n".join(out)+"\n")
