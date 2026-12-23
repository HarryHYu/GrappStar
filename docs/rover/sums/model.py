"""Own mass model of the launcher and winch (D59): mass, centre of gravity and inertia out of the triangle meshes.
World frame of the launcher: x forward, y left, z up, zero on the main shaft (mm in the files, m in the results)."""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(H + "/parts.json")); M = np.load(H + "/parts.npz")
RHO = {"PLA": 1.24e-6, "PPA-CF": 1.20e-6, "TPU": 1.22e-6}            # kg per mm3
# bought parts, kg: (value, low, high, where from)
BOUGHT = {
    "motor_gearbox": (1.28, 0.9, 1.5, "a 12 V wiper motor of this size in a shop list: 1280 g; not weighed"),
    "launch_sprag": (0.12, 0.10, 0.15, "ring of steel 20 x 47 x 14, three quarters full"),
    "launch_backstop": (0.12, 0.10, 0.15, "the same"),
    "frame_pcb_esp32": (0.010, 0.008, 0.012, "typical"), "frame_pcb_bts7960": (0.066, 0.05, 0.08, "typical, with heat sink"),
    "frame_perfboard": (0.010, 0.005, 0.015, "typical"), "frame_fuse_20a": (0.025, 0.015, 0.035, "typical"),
    "base_jetson": (0.20, 0.17, 0.30, "no maker's number found; board, module, heat sink, fan"),
}
SPRING_KG = 0.052          # own sum: wire 1.37 mm, 92 turns of 14.5 mm, hooks
SCREWS_KG = 57 * 0.0009 + 20 * 0.0004
WIRES_KG = 0.08
DART_KG = 0.2547
LINE_KG_M = 0.0007
SKIP = ("motor_white_wheel", "motor_wheel_pin", "motor_shear_pins", "motor_disc_screws")      # inside the motor's own mass, or nothing


def solid(v, f):
    """volume, centre, inertia about the centre (unit density) of a closed mesh"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    d = np.einsum("ij,ij->i", a, np.cross(b, c)); V = d.sum() / 6
    C = ((a + b + c) * d[:, None]).sum(0) / 24 / V
    S = np.zeros((3, 3))
    s = a + b + c
    for i in range(3):
        for j in range(3):
            S[i, j] = ((a[:, i] * a[:, j] + b[:, i] * b[:, j] + c[:, i] * c[:, j] + s[:, i] * s[:, j]) * d).sum() / 120
    S -= V * np.outer(C, C)
    return V, C, np.trace(S) * np.eye(3) - S


def posed(name, state="home"):
    T = np.array(J["world"][state][name]); v = M[name + "|v"]
    return v @ T[:3, :3].T + T[:3, 3], M[name + "|f"]


def rows(state="home", springs=3, dart=False, jetson=True, dart_at=None, line_m=9.0, over=None):
    out = []
    for n, r in J["rows"].items():
        if n in SKIP or n.startswith(("launch_line", "winch_line", "launch_spring", "launch_dart")) or (n == "base_jetson" and not jetson):
            continue
        v, f = posed(n, state); V, C, I = solid(v, f)
        if r["printed"]:
            m = V * RHO[r["material"]]
        else:
            m = (over or {}).get(n, BOUGHT[n][0])
        out.append((n, m, C, I * m / V))
    tot = sum(q[1] for q in out); cg = sum(q[1] * q[2] for q in out) / tot
    for nm, m in (("screws and inserts", SCREWS_KG),):
        out.append((nm, m, cg, np.zeros((3, 3))))
    C = posed("frame_ebay", state)[0].mean(0); out.append(("wires", WIRES_KG, C, np.zeros((3, 3))))
    # springs: from the front pin to the yoke pin; a coil's mass is spread evenly between them
    for k, s in zip("rlm", range(springs)):
        a, b = posed(f"launch_spring_{k}_hook_a", state)[0].mean(0), posed(f"launch_spring_{k}_hook_c", state)[0].mean(0)
        L = b - a; I = SPRING_KG * (L @ L * np.eye(3) - np.outer(L, L)) / 12
        out.append((f"spring {k}", SPRING_KG, (a + b) / 2, I))
    C = posed("winch_drum", state)[0].mean(0); out.append(("line on the drum", LINE_KG_M * line_m, C, np.zeros((3, 3))))
    if dart:
        v, f = posed("launch_dart", state); V, C0, I = solid(v, f)
        R = np.array(J["world"][state]["launch_dart"]); C = R[:3, :3] @ np.array([82.0, 0, 1.4]) + R[:3, 3]      # report: balance point 82 behind the nose
        out.append(("dart", DART_KG, C, I * DART_KG / abs(V)))
    if dart_at is not None:
        out.append(("dart", DART_KG, np.array(dart_at, float), np.eye(3) * DART_KG * 160 ** 2 / 12))
    return out


def total(rs):
    m = sum(q[1] for q in rs); c = sum(q[1] * q[2] for q in rs) / m
    I = np.zeros((3, 3))
    for _, w, q, J0 in rs:
        e = q - c; I += J0 + w * (e @ e * np.eye(3) - np.outer(e, e))
    return m, c, I * 1e-6                       # kg, mm, kg m2


G = J["geo"]; RW = np.array(J["rail_to_world"])
def rail(u, w, y=0.0): return (RW @ np.array([u, y, w, 1.0]))[:3]
NOSE = rail(G["u_c_home"] + G["nose"][0], G["nose"][1])                     # centre of the sled's round nose, sled at the front
DECK_TOP, DECK_BOT = G["deck_z"], G["deck_z"] - 8.0
FP = G["footprint"]                                                          # x0 x1 y0 y1

if __name__ == "__main__":
    print("nose", NOSE.round(1), " above the deck's underside", round(NOSE[2] - DECK_BOT, 1), " before the front edge", round(NOSE[0] - FP[1], 1),
          " footprint", FP, " middle y", sum(FP[2:]) / 2)
    cases = {
        "empty (no dart, sled at the front)": dict(),
        "dart loaded": dict(dart=True),
        "drawn (sled 233 mm back, dart in)": dict(state="drawn", dart=True),
        "reeling (dart out, 4.4 m of rope out)": dict(line_m=4.6),
        "dart hangs from the nose": dict(dart_at=NOSE + np.array([6, 0, -90])),
    }
    res = {}
    for k, kw in cases.items():
        r = rows(**kw); m, c, I = total(r)
        res[k] = dict(kg=round(m, 2), x=round(c[0]), y=round(c[1]), z=round(c[2]), over_deck_underside=round(c[2] - DECK_BOT), behind_front_edge=round(FP[1] - c[0]),
                      right_of_rope=round(NOSE[1] - c[1]), from_right_edge=round(c[1] - FP[2]), Ixx=round(I[0, 0], 4), Iyy=round(I[1, 1], 4), Izz=round(I[2, 2], 4))
        print(k, res[k])
    r = rows(); 
    g = {}
    for n, m, c, _ in r: g.setdefault(n.split("_")[0] if n not in ("motor_gearbox", "base_jetson") else n, 0.0); g[n.split("_")[0] if n not in ("motor_gearbox", "base_jetson") else n] += m
    print({k: round(v, 3) for k, v in g.items()})
    pr = sum(m for n, m, c, _ in r if n in J["rows"] and J["rows"][n]["printed"]); print("printed", round(pr, 3))
    lo = total(rows(over={k: v[1] for k, v in BOUGHT.items()})); hi = total(rows(over={k: v[2] for k, v in BOUGHT.items()}))
    print("low / high bought masses", round(lo[0], 2), lo[1].round(), round(hi[0], 2), hi[1].round())
    for n, m, c, _ in sorted(r, key=lambda q: -q[1])[:14]: print(f"{n:26s} {m:6.3f} {c.round()}")
    allv = np.vstack([posed(n)[0] for n in J["rows"] if not n.startswith(("launch_dart", "launch_line", "winch_line"))])
    print("whole launcher, box", allv.min(0).round(1), allv.max(0).round(1))
    for n in J["rows"]:
        v = posed(n)[0]
        if n.startswith(("launch_line", "launch_spring")): continue
        if v[:, 0].max() > FP[1] - 1 or v[:, 0].min() < FP[0] + 1 or v[:, 1].max() > FP[3] - 1 or v[:, 1].min() < FP[2] + 1: print("sticks out", n, v.min(0).round(), v.max(0).round())
    print("drawn, rearmost", {n: posed(n, "drawn")[0].min(0).round().tolist() for n in ("launch_carriage", "launch_carriage_yoke", "launch_dart")})
    json.dump(res, open(H + "/mass.json", "w"), indent=1)
