"""A rope that comes along from the start: drag, corners, drum, person, sand bag, garden test. All CALCULATED; what is GUESSED or MEASURED is said beside it.

    python3 docs/next_version/rope_from_the_start/sums.py > docs/next_version/rope_from_the_start/sums.txt"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "which_ground"))
import pull as Q                                                             # need of a stuck rover, corrected numbers of which_ground

G = 9.81
# weight of the line, g for each metre. Calculated from thickness, density and 3/4 filling; string and washing line GUESSED
LINES = {"1 mm Dyneema": 0.6, "kitchen string, brick line 1.5 to 2 mm": 1.7, "2 mm polyester cord": 3.2, "washing line 4 mm": 10.0}
# line sliding over ground, low / best / high: GUESSED. No page with measured numbers for thin line found
GROUND = {"sand": (0.3, 0.5, 0.8), "gravel": (0.35, 0.6, 1.0), "grass": (0.4, 0.8, 1.5)}
CORNER = (0.26, 0.38, 0.50)                                                  # MEASURED: 1 mm Dyneema on smooth bark, redwood (mean of 10), cast iron. arXiv 2208.10646
GRIP = (0.20, 0.26, 0.35)                                                    # pull of a rover on loose sand, share of its weight (which_ground, what_would_help)
MASS = (2, 5, 20)
QUARTER = math.pi / 2


def drag(L, w, mu, corners=0, muc=0.38, T0=0.0):
    """Pull at the rover, N, that drags L metres of line (w g/m), corners of 90 degrees spread evenly along it, T0: the hand's brake at the far end"""
    n = corners + 1
    T = T0
    for i in range(n):
        T += mu * w / 1000 * G * L / n
        if i < corners:
            T *= math.exp(muc * QUARTER)
    return T


def stop_length(P, *a, **k):
    lo, hi = 0.0, 1e6
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if drag(m, *a, **k) < P else (lo, m)
    return lo


def need(m, kind, k=1):
    """start of slipping / dug in, wheels turning / dug in, wheels dead"""
    # turn: middle 0.3 of the weight. Careful: 0.6, two numbers of others, docs/report/PULL_TO_WEIGHT.md
    return m * G * dict(start=(0.05, 0.1, 0.2)[k], turn=Q.TURN[k], dead=Q.share(m, k))[kind]


def wheel_angle(behind, half):
    """The line leaves the rover 'behind' mm behind the rear edge of its wheels (minus: in front of it). Turn of the rover at which a tight line touches a wheel."""
    return 180 - math.degrees(math.atan2(half, behind))


def lift_off(h, T, w):
    """How far behind the rover a line held at height h (m) with pull T (N) first touches the ground"""
    return math.sqrt(2 * h * T / (w / 1000 * G))


def main():
    p = print
    p("1. DRAG IN N at the rover. Best (low to high). Line slides along behind the rover, nobody brakes it.")
    for n, w in LINES.items():
        p(f"   {n}, {w} g/m")
        for g, mu in GROUND.items():
            p(f"      {g:<7}" + "".join(f"   {L:>2} m: {drag(L, w, mu[1]):4.2f} ({drag(L, w, mu[0]):.2f} to {drag(L, w, mu[2]):.2f})" for L in (10, 20, 50)))
    p("\n   One corner of 90 degrees multiplies what hangs behind it by", " / ".join(f"{math.exp(c * QUARTER):.2f}" for c in CORNER), "(low / best / high), two by", " / ".join(f"{math.exp(2 * c * QUARTER):.2f}" for c in CORNER), ", three by", " / ".join(f"{math.exp(3 * c * QUARTER):.2f}" for c in CORNER))
    p("   50 m on grass, corners 0 / 1 / 2 / 3:")
    for n, w in LINES.items():
        p(f"      {n:<40}" + " / ".join(f"{drag(50, w, 0.8, c):.1f}" for c in range(4)) + " N;  with a hand that brakes with 1 N: " + " / ".join(f"{drag(50, w, 0.8, c, T0=1.0):.1f}" for c in range(4)))
    p("\n   WHAT A ROVER CAN PULL on loose sand, N:", ", ".join(f"{m} kg: {m * G * GRIP[1]:.0f} ({m * G * GRIP[0]:.0f} to {m * G * GRIP[2]:.0f})" for m in MASS))
    p("   THE ROPE STOPS THE ROVER at this length in m, grass, hand brakes with 1 N. Best (bad case: high frictions, low grip). Corners 0 / 1 / 2 / 3")
    for n, w in LINES.items():
        for m in MASS:
            p(f"      {n:<40} {m:>2} kg: " + " / ".join(f"{stop_length(m * G * GRIP[1], w, 0.8, c, T0=1.0):.0f} ({stop_length(m * G * GRIP[0], w, 1.5, c, muc=0.5, T0=1.0):.0f})" for c in range(4)))
    p("\n2. DRUM. 50 m of line. At the person: the rover drags. On the rover: line lies still, the rover carries it and pulls against the drum's brake (0.5 N).")
    for n, w in list(LINES.items())[:3]:
        p(f"   {n}: on the rover {50 * w:.0f} g of line plus a drum of 50 to 100 g (GUESSED); at the person, corners 0 / 1 / 2 / 3, brake 0.5 N: " + " / ".join(f"{drag(50, w, 0.8, c, T0=0.5):.1f}" for c in range(4)) + " N")
    p("   share of a 2 kg rover's pull taken by 20 m of string, corners 0 to 3, brake 0.5 N:", " / ".join(f"{100 * drag(20, 1.7, .8, c, T0=.5) / (2 * G * .26):.0f} %" for c in range(4)))
    p("   THE RESCUE goes round the same corners. Hand pulls 100 N, the rover gets: " + ", ".join(f"{c} corners {100 * math.exp(-CORNER[1] * QUARTER * c):.0f} N ({100 * math.exp(-CORNER[2] * QUARTER * c):.0f} to {100 * math.exp(-CORNER[0] * QUARTER * c):.0f})" for c in range(4)))
    p("   A winch ON the rover has it the other way round: the rover gets all of its pull, the far end feels only that smaller part.")
    p("   Slack: a line laid in a quarter circle of 5 m radius is", f"{5 * QUARTER - 5 * math.sqrt(2):.2f} m longer than the straight way. So much comes in before it pulls.")
    p("\n3. LINE AND WHEELS on the test cart (wheels reach 145 mm from the middle, 105 mm to the side)")
    for n, d in (("tied to the deck's edge", -29), ("tied to the wide bar", 29), ("tail 20 cm longer than the wheels", 200), ("tail 40 cm", 400)):
        p(f"   {n:<36} a tight line touches a wheel when the rover has turned {wheel_angle(d, 105):.0f} degrees")
    for h in (0.05, 0.3, 0.5):
        p(f"   string held {100 * h:.0f} cm high with 0.5 N: first touches the ground {lift_off(h, 0.5, 1.7):.1f} m behind the rover (0.1 N: {lift_off(h, 0.1, 1.7):.1f} m)")
    for m in MASS:
        p(f"   {m} kg, axles 196 mm apart, tips backwards with a level pull at 5 cm: {m * G * 98 / 50:.0f} N; at 50 cm: {m * G * 98 / 500:.1f} N" + ("  (a rover of 20 kg is longer in truth and stands better)" if m == 20 else ""))
    p("\n4. PERSON AND SAND BAG. Hand needed, N, best (low to high), with 0 / 1 / 2 corners at best friction")
    for m in MASS:
        for k, t in (("start", "just slipping"), ("turn", "dug in, wheels turn"), ("dead", "dug in, wheels dead")):
            b = [math.exp(CORNER[1] * QUARTER * c) for c in range(3)]
            p(f"   {m:>2} kg {t:<20} {need(m, k):4.0f} ({need(m, k, 0):.0f} to {need(m, k, 2):.0f})   corners: " + " / ".join(f"{need(m, k) * q:.0f}" for q in b) + f"   bag that stays put on the ground if the rover winches itself, no corner: {need(m, k) / (0.5 * G):.1f} kg")
    p("   person of 50 kg, shoes 0.48 (MEASURED shoe on shop floor) :", f"{0.48 * 50 * G:.0f} N before the feet slide; wet grass 0.3 (GUESSED): {0.3 * 50 * G:.0f} N")
    p("   bag on the ground holds 0.5 of its weight (GUESSED): 3 kg", f"{0.5 * 3 * G:.0f} N, 5 kg {0.5 * 5 * G:.0f} N, 10 kg {0.5 * 10 * G:.0f} N")
    for b in (15, 25, 35):
        p(f"   rover left to itself on a slope of {b} degrees, wheels free: bag on level ground at the top, kg:", ", ".join(f"{m} kg rover {m * math.sin(math.radians(b)) / 0.5:.1f}" for m in MASS))
    p("   line laid once round a tree (360 degrees) before the bag:", f"times {math.exp(CORNER[1] * 2 * math.pi):.0f} ({math.exp(CORNER[0] * 2 * math.pi):.0f} to {math.exp(CORNER[2] * 2 * math.pi):.0f})")
    p("\n6. GARDEN TEST, 20 m, toy car 0.7 kg (GUESSED), pulls 0.35 of its weight on short grass (GUESSED):", f"{0.7 * G * 0.35:.1f} N")
    for n in ("kitchen string, brick line 1.5 to 2 mm", "washing line 4 mm"):
        w = LINES[n]
        for c in range(3):
            P = 0.7 * G * 0.35
            v = [drag(20, w, GROUND["grass"][k], c, CORNER[k]) for k in (1, 0, 2)]
            p(f"   {n:<40} corners {c}: {v[0]:.2f} N ({v[1]:.2f} to {v[2]:.2f})  = {100 * v[0]:.0f} g of water;  car stops after {stop_length(P, w, .8, c):.0f} m")


if __name__ == "__main__":
    main()
