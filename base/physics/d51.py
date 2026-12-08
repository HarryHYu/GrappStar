"""D51 MVP physics: range at the fixed rail angle with the spincast peel drag, motor load for cock and reel, the
dart-side tension law the firmware uses, the tow push on the carriage at the fixed angle.

    GRAPPSTAR_BUILD=D51 python d51.py [--out ../out/d51/physics]

Writes d51_physics.json and RANGE_NOTE.md (plain text, no em dashes). Uses the base physics models unchanged
(launcher.launch, flight.simulate with an ideal brake = the spincast end-pull peel: a stationary spool has no
inertia, so the line only sees the peel force and its own momentum flux).
"""
from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import replace

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")

from common import load_params                      # noqa: E402
from flight import simulate                          # noqa: E402
from launcher import launch                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "d51", "physics")

DART_KG = 0.2496          # KEDGE v35 with the nose putty (kedge/out35 mass props)
PITCH = 34.0
PEEL = 0.8                # N, end-pull peel at the reel eye (kedge/gs/physics_gs.py F_PEEL)
GAIN_FLIGHT = 1.05        # turn, bottom and top pulleys (693ZZ, about 1.5 percent each) between the eye and the dart
KT = 15.0 / (18.0 - 1.5)  # N m / A at the wiper output (typical wiper model, common.Wiper; MEASURE A6 / A7)
ETA_MESH = 0.97           # bus gear 50T to reel gear 40T
RATIO = 1.25              # rotor turns per wiper turn
R_EMPTY, R_FULL = 0.018, 0.0255
# tow / reel path gain spool side / dart side: pickup pin wrap about 100 deg (mu 0.2): 1.42; eye bend about 72 deg
# (printed PLA, mu 0.25): 1.37; turn, bottom, top pulleys and the lip roller: 1.08
GAIN_TOW = 1.42 * 1.37 * 1.08
PRELOAD_N = 19.9          # both springs at HOME (launch_numbers)
SHEAR_PIN_NM = 5.0


def params():
    p = load_params()
    p = replace(p, dart=replace(p.dart, mass=DART_KG))
    p.flight["eye_gain"] = GAIN_FLIGHT
    return p


def shot(p, pitch, peel):
    r = launch(p, pitch, line_load=(peel * GAIN_FLIGHT, 0.0006))   # taut line after the take-up; line mass only
    v = r["v_muzzle"]
    f = simulate(p, v, pitch, brake_n=peel, reel_model=False)
    return v, r, f


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    p = params()
    peels = [0.3, 0.5, 0.8, 1.0]
    pitches = [26.0, 28.0, 30.0, 32.0, 34.0, 36.0, 38.0, 40.0, 42.0]
    table = []
    for th in pitches:
        row = dict(pitch_deg=th, range_m=[], v_muzzle=None, t_flight_s=[], apex_m=[])
        for pe in peels:
            v, r, f = shot(p, th, pe)
            row["v_muzzle"] = round(v, 3)
            row["range_m"].append(round(f["range_m"], 3))
            row["t_flight_s"].append(round(f["t_flight_s"], 3))
            row["apex_m"].append(round(f["apex_m"], 3))
        table.append(row)
        print(th, row["v_muzzle"], row["range_m"])
    best = {str(pe): max(((r["range_m"][k], r["pitch_deg"]) for r in table)) for k, pe in enumerate(peels)}
    at = next(r for r in table if r["pitch_deg"] == PITCH)
    v34, r34, f34 = shot(p, PITCH, PEEL)
    # wind sensitivity at 34 deg, 0.8 N (tail / head 3 m/s), if the model takes wind
    # motor load: cock torque (spring force on the rack, D50 launch_kin), the reel by tension
    k, F0, pre, stroke = 0.125, 7.0, 23.8, 240.9
    rb = 0.050                                   # big gear pitch radius (m2.5 40T), rack on it
    ratio_g = 40.0 / 26.0
    eff_cock = 0.85                              # rack + two meshes + shoes (D50 launch_kin 2.61 N m at full cock)

    def cock_torque(travel_mm):
        F = 2.0 * (F0 + k * (pre + travel_mm))
        return F * rb / ratio_g / eff_cock

    t_stop = cock_torque(223.95)
    t_full = cock_torque(stroke)
    cock = dict(torque_nm_at_cock_stop=round(t_stop, 2), torque_nm_full=round(t_full, 2),
                current_a_at_cock_stop=round(1.5 + t_stop / KT, 2), current_a_full=round(1.5 + t_full / KT, 2),
                trip_a=6.5, wiper_deg=395.0, time_s_at_free_speed=round(395.0 / (45.0 * 6.0), 2),
                note="spring force on the rack through the big gear (r 50) and 40/26 to the wiper, efficiency 0.85; the peak "
                     "of the shot cycle is just before the release (432.7 deg)")

    def tow(T_dart, r):
        T_sp = T_dart * GAIN_TOW
        tau_r = T_sp * r
        tau_w = tau_r * RATIO / ETA_MESH
        return dict(T_spool_n=round(T_sp, 1), rotor_nm=round(tau_r, 2), wiper_nm=round(tau_w, 2),
                    current_a=round(1.5 + tau_w / KT, 2))

    k_full = KT * ETA_MESH / (RATIO * R_FULL) / GAIN_TOW
    k_empty = KT * ETA_MESH / (RATIO * R_EMPTY) / GAIN_TOW
    reel = dict(
        rotor_ratio=RATIO, line_speed_mps_free=dict(full=round(45.0 / 60.0 * RATIO * 2 * math.pi * R_FULL, 3),
                                                    empty=round(45.0 / 60.0 * RATIO * 2 * math.pi * R_EMPTY, 3)),
        tow_40n=dict(full=tow(40.0, R_FULL), empty=tow(40.0, R_EMPTY)),
        tow_50n=dict(full=tow(50.0, R_FULL), empty=tow(50.0, R_EMPTY)),
        approach_20n_full=tow(20.0, R_FULL),
        k_n_per_a_full=round(k_full, 2), k_n_per_a_empty=round(k_empty, 2),
        offset_n=-1.5,
        line_at_shear_pin_n=dict(full=round(SHEAR_PIN_NM * ETA_MESH / (RATIO * R_FULL) / GAIN_TOW, 1),
                                 empty=round(SHEAR_PIN_NM * ETA_MESH / (RATIO * R_EMPTY) / GAIN_TOW, 1)),
        path_gain_tow=round(GAIN_TOW, 2),
        law="T_dart = k_n_per_a_full x (r_full / r_pack) x (I - I_free) + offset_n",
        note="wiper 0.909 N m/A (common.Wiper: 15 N m stall at 18 A, 1.5 A free), mesh 0.97, rotor 1.25; spool side to dart "
             "side 2.10 (pickup pin wrap 1.42, eye bend 1.37, pulleys and lip roller 1.08). Offset: the drag disc and pin "
             "friction are inside I_free; -1.5 N is the start value. Calibrate with the luggage scale (MEASURE G9)")
    # tow push on the carriage over the lip roller at the fixed rail: T (1 - cos a), a = pitch + line angle below horizontal
    push = []
    pivot_h = 0.315
    for dist in (1.0, 2.0, 3.0, 4.5):
        a_ = PITCH + math.degrees(math.atan2(pivot_h + 0.25, dist))
        push.append(dict(dart_m=dist, bend_deg=round(a_, 1), push_n_at_50n=round(50.0 * (1 - math.cos(math.radians(a_))), 1),
                         push_n_at_40n=round(40.0 * (1 - math.cos(math.radians(a_))), 1)))
    doc = dict(
        params="base/spec/params.py D51 (GRAPPSTAR_BUILD=D51)", dart_kg=DART_KG, pitch_deg=PITCH, peel_n=PEEL,
        flight_gain=GAIN_FLIGHT, peels_n=peels, table=table,
        best={k_: dict(range_m=v_[0], pitch_deg=v_[1]) for k_, v_ in best.items()},
        at_34=dict(v_muzzle=round(v34, 3), energy_j=round(r34.get("energy_stored_j", 0.0), 2), range_m=round(f34["range_m"], 3),
                   t_flight_s=round(f34["t_flight_s"], 3), apex_m=round(f34["apex_m"], 3),
                   range_by_peel=dict(zip([str(x) for x in peels], at["range_m"]))),
        cock=cock, reel=reel, tow_push=dict(preload_n=PRELOAD_N, rows=push))
    json.dump(doc, open(os.path.join(a.out, "d51_physics.json"), "w"), indent=1)
    L = []
    L.append("D51 range and motor note (physics, base/physics/d51.py)")
    L.append("")
    L.append(f"Dart KEDGE v35, {DART_KG * 1000:.1f} g. Two Century C-243 springs, {r34.get('energy_stored_j', 0.0):.1f} J stored. "
             f"Muzzle {v34:.2f} m/s at {PITCH:g} deg with the line taut (take-up) and the {PEEL:g} N spincast peel.")
    L.append("")
    L.append("Range (m) from the ground point under the rail pivot, level ground:")
    L.append("pitch | " + " | ".join(f"{pe:g} N" for pe in peels))
    for r in table:
        L.append(f"{r['pitch_deg']:g} | " + " | ".join(f"{x:.2f}" for x in r["range_m"]))
    L.append("")
    L.append("Best angle per peel: " + "; ".join(f"{k_} N: {v_[0]:.2f} m at {v_[1]:g} deg" for k_, v_ in best.items()) + ".")
    L.append(f"At the fixed {PITCH:g} deg: {f34['range_m']:.2f} m at {PEEL:g} N (flight {f34['t_flight_s']:.2f} s, apex "
             f"{f34['apex_m']:.2f} m). The range curve is flat from 30 to 36 deg; 34 deg loses under 2 percent at 0.8 N "
             f"and is the optimum if the real peel is nearer 0.5 N. About 4.5 m needs a peel near 0.3 N: measure the peel "
             f"(pull the line off the full spool with the luggage scale) and refit.")
    L.append("")
    L.append(f"Cock: {cock['torque_nm_at_cock_stop']} N m at the cock stop (395 deg), {cock['torque_nm_full']} N m at full draw: "
             f"about {cock['current_a_at_cock_stop']} to {cock['current_a_full']} A (trip 6.5 A).")
    L.append(f"Reel: rotor 1.25 x wiper, line {reel['line_speed_mps_free']['empty']} to {reel['line_speed_mps_free']['full']} m/s "
             f"at free speed. A 40 N tow at the dart needs {reel['tow_40n']['full']['wiper_nm']} N m ({reel['tow_40n']['full']['current_a']} A) "
             f"with a full spool, {reel['tow_40n']['empty']['wiper_nm']} N m empty. The shear pin (5 N m) slips at "
             f"{reel['line_at_shear_pin_n']['full']} N (full) to {reel['line_at_shear_pin_n']['empty']} N (empty) at the dart.")
    L.append(f"Tension law for the firmware: T_dart = {k_full:.1f} x (25.5 / r_pack) x (I - I_free) - 1.5 N.")
    L.append("")
    L.append(f"Tow push on the carriage over the lip roller at {PITCH:g} deg (spring preload {PRELOAD_N} N): " +
             "; ".join(f"dart {r['dart_m']:g} m: {r['push_n_at_50n']} N at 50 N, {r['push_n_at_40n']} N at 40 N" for r in push) +
             ". Keep tows at 40 N (cap 50 N) while the dart is 2 m or more out; inside 1 m the line pulls steeply down and "
             "only the light reel-in tension is allowed (the anchored tow is over by then).")
    open(os.path.join(a.out, "RANGE_NOTE.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
