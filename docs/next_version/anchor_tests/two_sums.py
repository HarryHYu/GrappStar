"""Why is our low sum so low, and what did others measure with something short?   python3 two_sums.py > two_sums.txt   (seconds)
Found on 24 December 2026, AFTER our guesses were fixed and before any pull. The guesses stay as they are.
1. The two sums differ in how much the cohesion of the soil counts. One term after the other is swapped.
2. Manuwa and Ademosun 2007, CIGR Ejournal IX, PM 06 016, https://cigrjournal.org/index.php/Ejounral/article/download/843/837/837 , Table 3 and Table 1(c): steel tines, upright (90 degrees), 15 cm deep, pulled sideways at 1 m/s through sandy clay loam in a box, 11.5 % water.
3. Jordan 2024, https://backpackinglight.com/how-do-tent-stakes-interact-with-soils-to-create-holding-power/ , table: 6 inch tent stakes pulled at right angles, mean of 6 places. Thickness, depth in the ground, moisture and strength of the soil are not written there."""
import math
import numpy as np
import predict as A
ST, G = A.ST, 9.81
KP = lambda ph: math.tan(math.radians(45 + ph / 2)) ** 2
def terms(weight, coh):
    """soil pressure with the weight term of one sum and the cohesion factor of the other"""
    def press(z, w, c, ph, g, f=None, de=0.):
        h = ST.hansen_K(ph, z / w); a = h[0] * g * z if weight == "high" else 3 * KP(ph) * g * z; k = h[1] if coh == "high" else ST.hansen_K(1e-3, z / w)[1] if coh == "high, friction 0" else min(3 + .5 * z / w, 9); return (a + k * c) * w
    return press
def stick(press, n=60):
    """middle kg of the thick stick, 8 cm deep, settled soil"""
    o = A.Q.outline("thick_stick"); keep = ST.press; ST.press = press
    try: return float(np.median([A.balance(A.Q.UP["thick_stick"]["deep"] / 1e3, lambda z: 2e-3 * o(z * 1e3), s, "x", 24)[0] for s in ST.soils("loam_settled", n)])) / G
    finally: ST.press = keep
TINE = dict(c=13300., ph=29.6, g=1520 * 1.115 * G, deep=.15, newton={.010: (127, 160, 290), .051: (515, 580, 640)})      # measured at a cone index of 200, 400, 800 kPa. c and friction belong to 690 to 725
def tine(w, which):
    z = (np.arange(200) + .5) / 200 * TINE["deep"]; return float(sum(ST.press(x, w, TINE["c"], TINE["ph"], TINE["g"], which) for x in z) * TINE["deep"] / 200)
def stake(soil, w, deep=.14):
    return [float(np.median([A.balance(deep, lambda z: w, s, m, 24, .005)[0] for s in ST.soils(soil, 60)])) for m in ("hansen", "broms")]
if __name__ == "__main__":
    print("CALCULATED. Our guesses were fixed before this and do not change.\n\n1. THICK STICK, SETTLED SOIL, kg")
    for t, a, b in (("low sum (Broms)", "low", "low"), ("high sum (Hansen)", "high", "high"), ("low sum, only the cohesion factor from the high one", "low", "high"), ("low sum, only the weight term from the high one", "high", "low"), ("high sum, the cohesion factor worked out without friction", "high", "high, friction 0")): print(f"   {t:60s}{stick(terms(a, b)):5.1f}")
    print("   Cohesion factor for a stick 25 mm wide, at 1, 4, 8 cm: low " + ", ".join(f"{min(3 + .5 * z / .025, 9):.1f}" for z in (.01, .04, .08)) + "; high with 30 degrees of friction " + ", ".join(f"{ST.hansen_K(30, z / .025)[1]:.0f}" for z in (.01, .04, .08)))
    print("\n2. UPRIGHT STEEL TINES, 15 cm DEEP, PULLED SIDEWAYS, MEASURED BY OTHERS, newtons (soft, middle, firm)")
    for w, m in TINE["newton"].items(): h, l = tine(w, "hansen"), tine(w, "broms"); print(f"   {1000 * w:.0f} mm wide: measured {m[0]}, {m[1]}, {m[2]}. High sum {h:.0f}, low sum {l:.0f}. Measured through high {m[0] / h:.2f} to {m[2] / h:.2f}, through low {m[0] / l:.2f} to {m[2] / l:.2f}")
    print("\n3. TENT STAKES, 6 INCH, MEASURED BY OTHERS: loamy 18.7 lb = 83 N, sandy 7.1 lb = 32 N. Our sums, 14 cm deep (GUESSED), 6 to 10 mm thick (GUESSED), high / low")
    for s, n in (("loam_settled", "settled soil"), ("bed_dug", "dug bed"), ("sand_damp", "damp sand")): print(f"   {n:13s}" + "   ".join("%d mm: %.0f / %.0f N" % (1000 * w, *stake(s, w)) for w in (.006, .008, .010)))
