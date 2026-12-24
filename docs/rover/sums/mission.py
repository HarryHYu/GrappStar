"""Where can it be pulled free from? Distance of the shot on slopes, how far the winch can pull, what the rope clears."""
import json, math, os, numpy as np
from model import *
import pull as PU
G0 = 9.81; th = math.radians(G["pitch"])
D = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../../../base/out/d51/physics/d51_physics.json"))
V = {1: D["one_spring"]["at_34"]["v_muzzle"], 2: D["two_springs"]["at_34"]["v_muzzle"], 3: D["at_34"]["v_muzzle"]}
R0 = {1: D["one_spring"]["at_34"]["range_m"], 2: D["two_springs"]["at_34"]["range_m"], 3: D["at_34"]["range_m"]}      # with the line, on the rover
# start: middle of the dart at the end of the push
from recoil_run import CM
START = np.array([CM[0], CM[2] - (DECK_BOT - 150.0)]) / 1000          # m from the main shaft, over the ground
m = DART_KG

def shot(v, sl, drag=0.42, H=0.15, dt=5e-4):
    """distance along the slope (m) from the main shaft; nose uphill sl deg; a constant pull of the rope (drag) and air"""
    b = math.radians(sl); x, z = START[0], START[1] + H - 0.15; vx, vz = v * math.cos(th), v * math.sin(th)
    gx, gz = -G0 * math.sin(b), -G0 * math.cos(b); t = 0; top = z
    while z > 0.021:
        s = math.hypot(vx, vz); f = drag + 0.5 * 1.2 * 0.6 * 0.0034 * s * s
        vx += (gx - f * vx / s / m) * dt; vz += (gz - f * vz / s / m) * dt; x += vx * dt; z += vz * dt; t += dt; top = max(top, z)
    return x, t, top

def cap(d, n):
    """what the base's program allows (N) with the dart d m in front: the sled must stay on its rings"""
    a = 34 + math.degrees(math.atan(0.565 / max(d, .01))); return min(50.0, 0.9 * D["one_spring"]["preload_n"] * n / (1.091 - math.cos(math.radians(a))))

if __name__ == "__main__":
    out = {}
    print("level:", {n: round(shot(V[n], 0)[0], 2) for n in V}, "project says", R0)
    k = {n: R0[n] / shot(V[n], 0)[0] for n in V}
    print("distance along the ground from the main shaft (m), slope nose uphill"); 
    for sl in (-20, -10, 0, 10, 20): q = {n: round(k[n] * shot(V[n], sl)[0], 1) for n in V}; out[f"range_{sl}"] = q; print("  ", sl, q)
    print("deck height 8, 15, 25 cm:", {h: {n: round(k[n] * shot(V[n], 0, H=h)[0], 2) for n in V} for h in (.08, .15, .25)})
    print("cap of the program (N) against the distance nose to dart"); 
    for n in (1, 2, 3): print("  springs", n, {d: round(cap(d, n)) for d in (0.5, 1, 1.5, 1.75, 2, 3, 4, 5.7)}); out[f"cap_{n}"] = {d: round(cap(d, n)) for d in (0.5, 1, 1.5, 1.75, 2, 3, 4, 5.7)}
    over = NOSE[0] / 1000
    print("how far the rover can be pulled before the program's cap falls under F: distance of the dart at the start minus that distance")
    for F in (15, 20, 27, 30, 40, 50):
        row = {}
        for n in (1, 2, 3):
            d0 = R0[n] - over; ds = [d0 - i * 0.01 for i in range(int(d0 * 100))]; ok = [d for d in ds if cap(d, n) >= F]; row[n] = round(d0 - ok[-1], 1) if ok and cap(d0, n) >= F else 0
        out[f"travel_{F}"] = row; print("  ", F, "N", row)
    h0 = PU.setup()["h"] / 1000
    print("rope height over level ground at x m in front of the nose, dart at d")
    for d in (2.0, 4.1, 5.7): print("  dart", d, {x: round(100 * (h0 - (h0 - .02) * x / d)) for x in (0.1, .25, .5, 1, 1.5, 2, 3, 4, 5) if x < d}, "angle down", round(math.degrees(math.atan((h0 - .02) / d)), 1))
    print("lip: rover in a hollow, dart on the flat behind the edge. The edge is H high, L in front of the nose; the rope touches when")
    for d in (2.0, 4.1, 5.7):
        row = {}
        for L in (0.3, .5, 1.0, 1.5): row[L] = round(100 * ((h0) - 0) if False else 100 * h0 , 0)
        # line from nose (h0) to the knot (H + 0.02) passes over the edge (L, H): touch if H > h0 - (h0 - H - .02) * L / d
        row = {L: round(100 * (h0 - (h0 - .02) * L / d) / (1 - L / d)) for L in (0.3, .5, 1.0, 1.5) if L < d}
        print("  dart", d, "edge may be up to (cm)", row)
    print("nose up by q deg while the ground ahead is level: rope height", {q: round(PU.setup()["zg"] * 0 + 0, 0) for q in ()})
    json.dump(out, open(H + "/mission.json", "w"), indent=1)
