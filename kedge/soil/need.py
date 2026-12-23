"""7. What the rover needs, and other ways out of the ground (classical checks)"""
import math
R = math.radians
def need(m, sl, f): return m * 9.81 * (math.sin(R(sl)) + f * math.cos(R(sl)))
print("pull needed (N), wheels giving nothing"); H = (("rolling on firm soil", .08), ("loose sand", .3), ("half dug in", .6), ("sunk to the hubs", 1.0))
print(" " * 24 + "".join(f"{m} kg: " + " ".join(f"{s:>5d}" for s in (0, 15, 30)) + "   " for m in (5, 10, 20)))
for n, f in H: print(f"{n:22s}{f:4.2f}" + "".join("       " + " ".join(f"{need(m, s, f):5.0f}" for s in (0, 15, 30)) + " " for m in (5, 10, 20)))
print("heaviest rover (kg) for a hold of 6 / 17 / 38 / 49 N")
for n, f in H: print(f"{n:22s}", "  ".join(f"{s} deg: " + "/".join(f"{F/need(1, s, f):.1f}" for F in (6, 17, 38, 49)) for s in (0, 15, 30)))
print("\nstraight pull out along the drill, pair (N), and lift-out of a plate / cone")
D, L, d = .016, .0607, .0465
for nm, c, ph, g in (("dry sand", 0, 32, 16e3), ("dug bed", 2e3, 28, 13e3), ("loam", 5e3, 28, 18e3), ("firm", 12e3, 32, 17e3)):
    z = d / 2; cyl = 2 * (.8 * c + g * z * math.tan(R(ph))) * math.pi * D * L
    t = math.tan(R(ph)); cone = 2 * (g * math.pi * d * (D * D / 4 + D * d * t / 2 + d * d * t * t / 3) + c * math.pi * d * (D + d * t))
    HD = d / D; Ku = .95; MA = 2 * (math.pi * c * D * d + min(1 + (.1 + .05 * (ph - 25) / 10) * HD, 1.6) * math.pi / 2 * g * D * d * d * Ku * t)
    Fc = min(1.2 * HD, 9); das = 2 * math.pi * D * D / 4 * (c * Fc + g * d)
    print(f"  {nm:9s} thread cylinder {cyl:5.1f}   friction-angle cone (Mitsch and Clemence type) {cone:5.1f}   Meyerhof and Adams {MA:5.1f}   single plate in clay (Das) {das:5.1f}")
print("\nbending of the printed drill at the ground line, 25 / 40 N a drill spread over the length: %.0f / %.0f MPa" % tuple(F * L / 2 * 1e0 / (math.pi * .0095 ** 3 / 32) / 1e6 for F in (25, 40)))
