"""How warm do dry sand and a printed piece on it get on a January morning near Sydney?   python sun.py > sun.txt
CALCULATED, nothing measured. Clear sky, 10 January, summer time. Sand: 30 cm deep in layers, warmed by the sun, cooled by air and sky, four days in a row. Piece: sun on top, air and sky, warm sand below.
GUESSED: sand throws back 35 % of the light, carries heat badly (0.25 W/m K, dry), wind, heat transfer; a light piece takes 60 % of the sun, a dark one 90 %. Good to about 6 degrees at best."""
import math
def height(h, lat=-33.9, dec=-22., noon=13.05): r = math.radians; return max(0., math.sin(r(lat)) * math.sin(r(dec)) + math.cos(r(lat)) * math.cos(r(dec)) * math.cos(r(15 * (h - noon))))
def sun(h): c = height(h); return 1098 * c * math.exp(-.057 / c) if c > .01 else 0.          # W per m2 on level ground, clear sky (Haurwitz' rule)
def air(h, lo, hi): return lo + (hi - lo) * max(0., math.sin(math.pi * (h - 6) / 19)) if h >= 6 else lo
def sand(lo, hi, wind, alb=.35, k=.25, rc=1.3e6, deep=.3, n=40):
    dz = deep / n; T = [lo + 3 + 4 * math.exp(-i * dz / .08) for i in range(n)]; dt = .4 * rc * dz * dz / k; dt = 3600 / math.ceil(3600 / dt); out = {}
    for s in range(round(4 * 86400 / dt)):
        H = (s * dt / 3600) % 24; A = air(H, lo, hi); q = (1 - alb) * sun(H) + .95 * 5.67e-8 * (.80 * (A + 273) ** 4 - (T[0] + 273) ** 4) + (4 + 4 * wind) * (A - T[0])
        N = T[:]; N[0] += dt / (rc * dz / 2) * (q - k * (T[0] - T[1]) / dz)
        for i in range(1, n - 1): N[i] += dt * k / rc / dz / dz * (T[i - 1] - 2 * T[i] + T[i + 1])
        T = N; out[round(((s + 1) * dt / 3600) % 24, 3)] = T[0]
    return out
def piece(take, S, A, below, wind):
    T = A
    for _ in range(400): T += .02 * (.8 * take * S + .9 * 5.67e-8 * (.8 * (A + 273) ** 4 - (T + 273) ** 4) + 1.6 * (8 + 6 * wind) * (A - T) + 6 * (below - T))
    return T
if __name__ == "__main__":
    for name, lo, hi, w in (("ordinary day, 19 to 28 degrees, light wind", 19, 28, 2.), ("hot day, 24 to 36 degrees, light wind", 24, 36, 2.), ("hot day, 24 to 36 degrees, hardly any wind", 24, 36, 1.)):
        T = sand(lo, hi, w); print(f"\n{name}\n clock   air  sand  light piece  dark piece")
        for h in (7, 8, 9, 10, 11, 12): A = air(h, lo, hi); B = T[float(h)]; print(f" {h:4d}   {A:4.0f}  {B:4.0f}  {piece(.6, sun(h), A, B, w):8.0f}  {piece(.9, sun(h), A, B, w):10.0f}")
