"""The winch of plate 1 on a cart, turned by hand: crank force, stresses in plain PLA, line, tipping. All CALCULATED, friction and need GUESSED where it says so.

    python3 docs/next_version/winch_rescue/sums.py > docs/next_version/winch_rescue/sums.txt"""
import math

G = 9.81
R0, WG, A = 20.0, 10.0, 1.15               # drum's core radius, groove width, mm2 of the wound line for each mm (base/cad/parts/winch.py)
HUB, FAR, JOURNAL, RMAJ, RMIN, LEAD = 13.25, 13.0, 9.9, 13.0, 10.0, 45.0
MU = (0.10, 0.15, 0.30)                    # vaseline, usual, dry: GUESSED
ARMS = dict(long=110.0, short=60.0)
PLA = dict(xy=40.0, z=15.0)                # allowed in base/physics/d51.py, MPa


def r_pack(m):
    """Radius of the wound line with m metres on the drum."""
    return math.sqrt(R0 ** 2 + m * 1000.0 * A / (math.pi * WG))


def crank_nmm(F, r, mu):
    """Torque at the shaft for a line pull F at radius r: the drum's pull and the rubbing in the two bearings that carry it."""
    # the drum sits between the far bearing (r 13) and the middle one (r 9.9); lever arms along the shaft from the drawing: 21 and 51 mm
    far, mid = F * 51.0 / 72.0, F * 21.0 / 72.0
    return F * r + mu * (far * FAR + mid * JOURNAL)


def stresses(F, r):
    """PLA, line pull F at radius r. Only the collar, its screw, the shaft, the crank: no gear turns."""
    T = F * r
    dog = T / 19.3 / 3.0                                      # half of the six teeth carry
    ax = 2 * math.pi * T / LEAD                               # the screw pulls the collar into the drum
    I = math.pi * 19.8 ** 3 / 16
    bend = F * 51.0 * 21.0 / 72.0
    out = [("collar's teeth, root (across the layers)", 6 * dog * 5.0 / (5.0 * 8.4 ** 2), PLA["z"]),
           ("collar's teeth, side pressure", dog / (5.0 * 4.5), PLA["xy"]),
           ("coarse screw, flanks", ax / (2 * 18.0 / 45.0 * math.pi * 23.0 * 3.0), PLA["xy"]),
           ("shaft, twist and bending (across the layers)", math.sqrt((2 * bend / I) ** 2 + 3 * (T / I) ** 2), PLA["z"])]
    hand = T / ARMS["short"]
    out.append(("short crank, arm beside the hub (along the layers)", hand * 43.0 / (12.0 * 17.0 ** 2 / 6), PLA["xy"]))
    out.append(("short crank, arm at the pencil hole", hand * 22.0 / (12.0 * (17.0 ** 3 - 8.5 ** 3) / (6 * 17.0)), PLA["xy"]))
    pen = T / 38.0
    out.append(("pencil 7 mm that holds the crank (wood)", pen * 15.5 / (math.pi * 7.0 ** 3 / 32), 40.0))
    out.append(("each of the 2 screws between winch and foot, pull in N", F / 2 + F * 5.0 / 90.0, 300.0))
    out.append(("each of the 4 screws in the deck, sideways, pressure on 3 mm PLA", F / 4 / (3.0 * 3.0), PLA["xy"]))
    return out


def tip(kg, h, ahead):
    """Pull in N at height h (mm) that lifts the rear wheels; ahead: front axle ahead of the weight's middle (mm)."""
    return kg * G * ahead / h


if __name__ == "__main__":
    print("LINE ON THE DRUM: " + ", ".join(f"{m} m: r {r_pack(m):.1f} mm, {2 * math.pi * r_pack(m) / 10:.0f} cm of line a turn" for m in (1, 3, 5, 9)))
    print("\nHAND ON THE CRANK, N (3 m on the drum; friction 0.10 / 0.15 / 0.30)")
    for F in (25, 50, 70):
        r = r_pack(3)
        print(f"  line {F} N: " + "; ".join(f"{k} arm {ARMS[k]:.0f} mm " + " / ".join(f"{crank_nmm(F, r, m) / ARMS[k]:.0f}" for m in MU) for k in ARMS) + f"; torque {crank_nmm(F, r, .15) / 1000:.2f} N m")
    print("\nSTRESS IN PLAIN PLA (MPa, 5 m on the drum)")
    for F in (25, 50, 70):
        print(f"  line {F} N")
        for n, s, a in stresses(F, r_pack(5)):
            print(f"    {n:66s} {s:6.1f} of {a:g}  factor {a / s:.1f}")
    print("\nHAND LETS GO while the line is tight: how fast the handle comes back (stretch of line, cart and anchor 1 to 3 cm, GUESSED)")
    J = 0.5 * 0.040 * 0.024 ** 2 + 0.5 * 0.1 * 0.012 ** 2 + 0.031 * 0.045 ** 2
    for F in (25, 50, 70):
        print(f"  {F} N: " + " to ".join(f"{math.sqrt(2 * (0.5 * F * d) / J) * 0.06:.0f}" for d in (0.01, 0.03)) + " m/s")
    print("\nTHE HAND ON THE CRANK LIFTS A SIDE OF THE CART (handle 143 mm beside the middle, wheels 97 mm): N at the handle that does it")
    for kg in (3, 5):
        print(f"  {kg} kg: pulling UP {kg * G * 97 / (143 + 97):.0f} N, pushing DOWN {kg * G * 97 / (143 - 97):.0f} N")
    sand = [(0.62, 0.0), (0.42, 0.0), (0.41, -44.0)]                  # litres, mm to the left of the middle: two bags at the back, one front right; the rest of the 3 kg sits in the middle
    lever = 97 + sum(v * 1.6 * y for v, y in sand) / 3.0
    print(f"\nLEFT HAND, cart 3 kg with three bags: the crank pulled UP at 143 mm tips it over the right wheels, the weight holds with a lever of {lever:.0f} mm")
    for kg, F in ((2, 8), (3, 12), (4, 16), (5, 20)):
        need = F * (143 + 97) - 3 * G * lever
        print(f"  {kg} kg on the scale, {F} N at the crank: press " + (f"{need / (70 + 97) / G:.1f} kg on the front left corner (70 mm left), {need / (97 - 44) / G:.1f} kg on the front bag" if need > 0 else "nothing"))
    print("\nTIPPING (N of line pull that lifts the rear wheels, front axle 98 mm ahead of the middle)")
    for kg in (3, 5):
        for h in (47, 70, 550):
            print(f"  {kg} kg, line {h:3d} mm above the ground: weight in the middle {tip(kg, h, 98):4.0f}, weight 40 mm behind the middle {tip(kg, h, 138):4.0f}")
    print("\nNEED against ANCHOR (N): need from docs/next_version/which_ground (x weight), anchors from their own papers")
    for kg in (3, 5):
        print(f"  cart {kg} kg: wheels free and dug in 0.5 x weight (0.2 to 1.0) = {0.5 * kg * G:.0f} ({0.2 * kg * G:.0f} to {kg * G:.0f}); wheels locked 1.15 x (0.8 to 2.3) = {1.15 * kg * G:.0f} ({0.8 * kg * G:.0f} to {2.3 * kg * G:.0f})")
