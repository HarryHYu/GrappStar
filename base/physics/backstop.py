"""What holds the drawn springs: every place the backstop's torque goes through, from the big gear to the side plate (D69).

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m physics.backstop        writes out/d51/physics/backstop.json, exit 1 when a factor is too small

Load: three springs at the most the maker allows (38.4 N each) on the teeth at r 50, no help from friction. Every contact is worked out for a bearing
with a 3 mm and with a 6 mm slot outside and 1.6 deep in the bore, with every printed face 0.2 mm too small AND the steel's edges rounded by 0.2.
Hand sums, sizes from the CAD. Nothing has been loaded for real yet.

Allowed values (MPa):
  PLA     35 short, along the layers and in pressure (as in physics/holds.py; pressure really carries more); 12.5 for an hour: printed PLA kept
          creeping slowly and evenly for one hour at 12.5 to 15 MPa of pull and ran away at 17.5 to 20 (Gebrehiwot and others 2023,
          doi 10.1007/s11665-023-08278-6, tough PLA, best direction). An hour of pressure is milder than that.
  PPA-CF  60 along the layers and in pressure, 28 in shear and 15 across the layers (the project's careful values: the maker's sheet says 168 and 57)
          CREEP for an hour: a GUESS, half of the careful values.
Two factors: x careful is against these values, the same rule as everywhere in the launcher (1.5 at least). x strength is against what the
plastic really breaks at (3 at least on this path): PLA as above, PPA-CF 60 % of the maker's sheet for damp, printing and notches (100 along the
layers and in pressure, 55 shear, 30 shear across the layers; the 60 % is a GUESS)."""
from __future__ import annotations

import json
import math
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p_ in (BASE, os.path.join(BASE, "cad", "parts")):
    if p_ not in sys.path:
        sys.path.insert(0, p_)

SPRING_MAX_N, N_SPRINGS = 38.4, 3
MIN_SF, MIN_CAREFUL = 3.0, 1.5
REAL = {"PLA": dict(press=35.0, bend=35.0, shear=17.5), "PPA-CF": dict(press=100.0, bend=100.0, shear=55.0, layer_shear=30.0)}
OK = {"PLA": dict(press=35.0, bend=35.0, shear=17.5, hour=12.5), "PPA-CF": dict(press=60.0, bend=60.0, shear=28.0, layer_shear=15.0, hour=30.0)}
EDGE = 0.2                 # rounded edge of the steel's slots


def rows(P, torque_nmm=None, err=None):
    import launch_d54 as D
    from cad.lib import bearings as B
    n = D.L(P)
    e_ = B.PRINT_ERR if err is None else err
    T = torque_nmm or SPRING_MAX_N * N_SPRINGS * n["rb"]
    out = []

    def add(where, what, mpa, mat, kind):
        a = OK[mat][kind]
        hour = OK[mat]["hour"] * (0.5 if kind.endswith("shear") else 1.0)
        out.append(dict(where=where, what=what, mat=mat, mpa=round(mpa, 1), allowed=a, careful=round(a / mpa, 1), sf=round(REAL[mat][kind] / mpa, 1), sf_hour=round(hour / mpa, 1)))
    L_key = B.KEY_L - 2 * B.KEY_LEAD
    for (w, d), nose in zip(B.CSK20_OSLOTS, B.KEY_N):
        where = f"outer slot {w:g} mm"
        top = math.sqrt(23.5 ** 2 - (w / 2) ** 2) - EDGE                        # the slot's side goes from its floor to here
        crest = max(B.KEY_CREST + 2 * e_ - B.KEY_RIDGE, 23.5 - d) + e_ / 2            # a thin key, pushed towards the slot's floor by the pocket's ridges
        r = 0.5 * (top + crest)
        F = T / r
        add(where, "key's nose against the steel (pressure)", F / (L_key * (top - crest)), "PPA-CF", "press")
        wn = nose - 2 * e_
        add(where, "key's nose, root (shear)", 1.5 * F / (L_key * wn), "PPA-CF", "shear")
        add(where, "key's nose, root (bending)", F * (B.KEY_R[0] - r) / (L_key * wn ** 2 / 6), "PPA-CF", "bend")
        # the pocket: turning moment of the key between its flanks and its flat back and front (over the wide middle)
        y = B.KEY_W / 2
        r_in = max(math.sqrt(D.SEAT_R ** 2 - y ** 2), B.KEY_R[0]) + e_
        dep = B.KEY_R[1] - e_ - r_in
        lever = 0.5 * (r_in + B.KEY_R[1] - e_) - r
        Fp = T / (0.5 * (r_in + B.KEY_R[1]))
        add(where, "key in the gear's pocket, side (pressure)", Fp / (L_key * dep), "PLA", "press")
        add(where, "key in the gear's pocket, back (it wants to tip; pressure)", 4 * F * lever / (L_key * (B.KEY_W - 1.0) ** 2) * 1.5, "PLA", "press")
        wall = D.KEY_BOSS_R - B.KEY_POCKET_R
        add(where, "gear's hub beside the pocket (pull round the hub)", F / (L_key * (D.KEY_BOSS_R - D.SEAT_R)), "PLA", "bend")
        assert wall > 1.5
    L_rib = 14.0 - 0.4 - 1.0
    for w, d in B.CSK20_ISLOTS[:1]:
        where = f"slot in the bore, {d:g} deep"
        lo, hi = math.sqrt(100.0 - (w / 2) ** 2) + EDGE, B.RIB_CREST - e_
        r = 0.5 * (lo + hi)
        F = T / r
        wr = B.RIB_W - 2 * e_
        r0 = math.sqrt((D.SLEEVE_R0 - 0.15 - e_) ** 2 - (wr / 2) ** 2)
        add(where, "rib of the axle against the steel (pressure)", F / (L_rib * (hi - lo)), "PPA-CF", "press")
        add(where, "rib of the axle, root (shear)", 1.5 * F / (L_rib * wr), "PPA-CF", "shear")
        add(where, "rib of the axle, root (bending)", F * (r - r0) / (L_rib * wr ** 2 / 6), "PPA-CF", "bend")
    add("axle", "twist of the 20 mm axle (shear between layers)", 2 * T / (math.pi * (D.SLEEVE_R0 - 0.15 - e_) ** 3), "PPA-CF", "layer_shear")
    add("axle", "its square in the right side plate (pressure)", 3 * T / ((D.PL_T - 0.4) * D.STUB_SQ ** 2), "PLA", "press")
    return out


def blow(P, k_n_mm=190.0):
    """The jolt when the springs push the gear back through the play until the brake grips. k: stiffness of everything in the way, seen at the teeth:
    a GUESS from the axle's twist, the bearing and the teeth, good to a factor of 1.6. The dart only leans on the yoke: it is pushed along, but flies on
    when the sled stops, and the crank runs on through the other bearing (both found by the attack on D69, docs/review/attack_launcher/ATTACK_FIX.md:
    its own sum says 2.9 times). Returns rows (how, mm of fall, N at the teeth, times the still load)."""
    import launch_d54 as D
    from cad.lib import bearings as B
    n = D.L(P)
    F, hits = N_SPRINGS * 34.0, 0.146 + 0.05 + 0.04                        # sled with yoke, a third of the springs, big gear
    along = float(P.DART["mass_kg"]) + 0.478                                # dart, and the crank as seen at the teeth
    fits_ = D.slot_fits(P)
    deg = max(q[3] for q in fits_[:2]) + max(q[3] for q in fits_[2:]) + math.degrees(2 * 0.2 / 25.0)
    out = []
    for nm, dg in (("play of the key and the rib", deg), ("a thin fixed rib in a 6 mm slot (not built)", math.degrees((6.0 - B.KEY_N[0]) / 22.8) + fits_[2][3])):
        s = math.radians(dg) * n["rb"]
        for how, v in (("motor lets it back", 75.0), ("hand brings the crank back, 1 turn a second", 200.0), ("hand lets go of the crank", None)):
            e = (F - 10.0) * s * hits / (hits + along) if v is None else 0.5 * hits * v * v / 1000.0       # N mm
            pk = F + math.sqrt(F * F * (v is None) + 2 * k_n_mm * e)
            out.append(dict(play=nm, how=how, deg=round(dg, 1), mm=round(s, 1), n=round(pk), times=round(pk / F, 1)))
    return out


def after_blow(P):
    """The hit when the hand lets go, against the strength: the weakest place with every face 0.2 too small and as drawn. [(print, what, factor)]"""
    import launch_d54 as D
    hit = next(q["n"] for q in blow(P) if q["how"].startswith("hand lets go"))
    out = []
    for nm, e in (("every face 0.2 too small", None), ("as drawn", 0.0)):
        w = min((q for q in rows(P, torque_nmm=hit * D.L(P)["rb"], err=e)), key=lambda q: q["sf"])
        out.append(dict(print=nm, where=w["where"], what=w["what"], mpa=w["mpa"], sf=w["sf"]))
    return out


def main():
    from tools.params import load_params
    P = load_params()
    r, b, h = rows(P), blow(P), after_blow(P)
    od = os.path.join(BASE, "out", "d51", "physics")
    os.makedirs(od, exist_ok=True)
    T = SPRING_MAX_N * N_SPRINGS * 50.0 / 1000
    json.dump(dict(torque_nm=T, rows=r, blow=b, after_blow=h), open(os.path.join(od, "backstop.json"), "w"), indent=1)
    print(f"torque {T:.2f} N m, every printed face 0.2 mm too small")
    bad = 0
    for q in r:
        ok = q["sf"] >= MIN_SF and q["careful"] >= MIN_CAREFUL and q["sf_hour"] >= 1.0
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {q['where']:26s} {q['what']:62s} {q['mat']:7s} {q['mpa']:5.1f} MPa  x{q['sf']} strength, x{q['careful']} careful, x{q['sf_hour']} for an hour")
    for q in b:
        print(f"       {q['play']:46s} {q['how']:46s} {q['mm']:4.1f} mm, {q['n']:4d} N at the teeth ({q['times']} times)")
    for q in h:
        print(f"       after the hand lets go, {q['print']}: weakest {q['what']}, {q['mpa']} MPa, x{q['sf']} strength" + ("  ONLY JUST: a rule on the sheets, never let go" if q["sf"] < 1.5 else ""))
    print("BACKSTOP " + ("OK" if not bad else f"FAIL ({bad})"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
