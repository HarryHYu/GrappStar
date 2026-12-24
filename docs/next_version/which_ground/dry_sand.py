"""How deep is bare sand dry, so many days after rain?   python dry_sand.py > dry_sand.txt      CALCULATED, nothing measured.
The dry layer on top only lets water vapour through, and that is slow. It gets thicker with the square root of time:
thickness^2 = 2 x D x (vapour at the wet edge - vapour in the air) x time / (water in the sand), all in m, s, kg.
D = 2.5e-5 m2/s x pores 0.42 x 0.66 (vapour in the pores of sand). Air 24 degrees, 65 % damp, 14 g water in a m3. Damp sand holds 3 to 5 % water by weight, 1550 kg/m3.
Wet edge warm by the sun: 25 degrees (23 g/m3) on dull days, 32 (34 g) as a middle, 38 (46 g) in full sun. Sun heat and wind help more than the plain sum says: 1 to 3 times (guessed)."""
D = 2.5e-5 * .42 * .66
CASES = (("slow: dull days, 5 % water", .023, .05, 1.), ("middle: sun, 4 % water, 2 times", .034, .04, 2.), ("fast: full sun, 3 % water, 3 times", .046, .03, 3.))
def cm(days, wet, water, more): return 100 * (2 * D * more * (wet - .014) * days * 86400 / (water * 1550)) ** .5
if __name__ == "__main__":
    print("dry layer in cm after so many days without rain\n" + " " * 38 + "".join(f"{d:6d}" for d in (1, 2, 4, 7, 14, 28)))
    for n, *k in CASES: print(f"{n:38s}" + "".join(f"{cm(d, *k):6.1f}" for d in (1, 2, 4, 7, 14, 28)) + f"     10 cm: {(10 / cm(1, *k)) ** 2:4.0f} days, 18 cm: {(18 / cm(1, *k)) ** 2:4.0f} days")
