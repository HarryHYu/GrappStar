"""The cart in the hands: what fails first when it is pulled until it tips, ballast that slides, play, a fall.  python hands.py > hands.txt
CALCULATED. GUESSED: PLA 50 MPa along the layers, 25 across; friction of a bag or bottle on the deck 0.3; 15 %: only 4 walls = 1.7 mm carry."""
import math
G, F = 9.81, 61.0                                                     # 6.2 kg on the scale: a 3 kg cart lifts its rear wheels
W = 3.0 * G
rows = [("wheel's rim between two spokes, tipping: all weight on two wheels, set down with a bump of 3", 29.1 * (3 * W / 2) / 74, 50, 1.0),
        ("wheel's rim, standing still", 14.5 * (W / 4) / 37, 50, 1.0),
        ("locking pin, ONE wheel holds the pull", 8.1 * F / 70, 50, .85),
        ("spoke beside the pin, ONE wheel", 8.3 * F / 70, 50, .85),
        ("eye for the cord, along the layers, straight", 8.8 * F / 70, 50, 1.0),
        ("eye, pulled 30 degrees to the side, across the layers", 1.8 * F / 70, 25, 1.0),
        ("round lip for the winch's line, across the layers", F * 5.0 / (16 * 8 ** 2 / 6) + F * .3 / (16 * 8), 25, .8),
        ("axle at the deck", 4.9 * (3 * W / 2) / 74, 50, .75)]
if __name__ == "__main__":
    print(f"3 kg cart, {F:.0f} N = {F / G:.1f} kg on the scale                                                      MPa   times, solid   times, 15 %")
    for n, s, a, q in sorted(rows, key=lambda r: r[2] / r[1] * r[3]):
        print(f"  {n:<88} {s:5.1f}   {a / s:5.1f}   {a / s * q:5.1f}")
    print("\nBALLAST. 3 kg, line 47 mm high: the rear wheels lift at, kg on the scale (weight's middle ahead of (+) or behind (-) the cart's middle)")
    print("  " + ", ".join(f"{d:+d} mm: {3 * (98 - d) / 47:.1f}" for d in (-40, -20, 0, 20, 40)))
    print(f"  a loose bag or bottle starts to slide on a slope of {math.degrees(math.atan(.3)):.0f} degrees or when the cart jumps forward with 0.3 g")
    print("\nDUG IN TO THE AXLES: the sand stands 47.5 mm above the wheels' foot; the winch's line leaves the cart at 47 mm, the cord's eye is at 50, the deck's top at 60")
    print("  so the winch's line would run IN the sand's surface, and the short crank would dip 20 mm into it (../winch_rescue). With the winch: sink the cart 25 mm only")
    print("\nPLAY a side, mm: axle in the deck 0.30 (was 0.15), wheel on its axle 0.35, locking pin 0.35. Left when the printer is off by 0.2 / 0.3: 0.10 / 0, 0.15 / 0.05, 0.15 / 0.05")
    print(f"\nFALL from a table, 75 cm: empty cart {.311 * G * .75:.1f} J, with 3 kg {3 * G * .75:.0f} J. A rim breaks at about 126 N on one spot: a wheel is lost, also empty, on stone")
