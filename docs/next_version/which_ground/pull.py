"""How hard must one pull?  P = m g (R cos b + sin b), wheels dead, line along the slope.  python pull.py
R = resistance as a share of the weight.  Each case: name, slope b in degrees, R low / middle / high, where R comes from."""
import math
G = 9.81
CASES = [("Loose sand, dug in, level", 0, .3, .57, 1.0, "middle: one car measured with a load cell, 1605 of about 2840 kg; low, high: guessed"),
         ("Loose sand, dug in, 15 deg uphill", 15, .3, .57, 1.0, "same"),
         ("Wet soft soil, sunk to the axles, level", 0, .5, 1.0, 2.0, "rule of thumb for trucks, never measured on a rover"),
         ("Firm wet grass, wheels spin, 20 deg uphill", 20, .05, .10, .2, "guessed; the slope does most of it"),
         ("Snow, belly on the snow, level", 0, .21, .4, .8, "low: robot of about 60 to 80 kg driving in soft snow, measured; rest guessed")]
def pull(m, b, r): b = math.radians(b); return m*G*(r*math.cos(b)+math.sin(b))
if __name__ == "__main__":
    print("measured car:", round(1605/2840, 3))
    for n, b, lo, mid, hi, src in CASES:
        print(f"{n:45s}", *(f"{m} kg: {pull(m,b,mid):.0f} ({pull(m,b,lo):.0f} to {pull(m,b,hi):.0f}) N |" for m in (2, 10, 30, 60)), src)
    print("heaviest rover a pull can free, level sand, R 0.57 (0.3 to 1.0):")
    for p in (40, 75, 95, 150): print(p, "N:", round(p/G/.57, 1), "kg", f"({p/G/1.0:.0f} to {p/G/.3:.0f})")
