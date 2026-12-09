"""D51 MVP physics (in-line reel, D51g): range at the fixed rail angle with the spincast peel drag, motor load for cock
and reel, the dart-side tension law the firmware uses, the tow push on the carriage at the fixed angle and the tow
tension that keeps the carriage on its stop, the slack a short cock leaves at the shot (no snatch: the spool is
stationary), and (D51i, three springs) the energy the carriage brings to its stop and the coupler shear pin margin.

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
GAIN_FLIGHT = 1.00        # in line: the line leaves the eye straight along the axis (no pulley between the eye and the dart)
KT = 15.0 / (18.0 - 1.5)  # N m / A at the wiper output (typical wiper model, common.Wiper; MEASURE A6 / A7)
# in-line drive: bus 50T / cluster 25T 0.97, bevel 20T / 20T 0.95, lane gear / idler / rotor gear 0.97 x 0.97, plain
# bushings (cluster shaft, lane) 0.98 x 0.98, the idler on a 693ZZ
ETA_MESH = 0.97 * 0.95 * 0.97 * 0.97 * 0.98 * 0.98
RATIO = 1.25              # rotor turns per wiper turn
R_EMPTY, R_FULL = 0.014, 0.021      # D51 compact spool: core d28, 12 m of 1 mm line to about r 21
# tow / reel path gain spool side / dart side (in line): pickup pin wrap about 100 deg (mu 0.2): 1.42; the nose cone,
# the line turns 38 deg over the rotor face edge and 38 deg in the eye (77 deg, printed, mu 0.25): 1.40 (the line check
# measures the 38.3 deg); outside the reel only the lip roller (693ZZ) when the dart is below the axis: 1.02
CONE_DEG = 2 * 38.3
GAIN_PIN, GAIN_CONE, GAIN_ROLLER = 1.42, math.exp(0.25 * math.radians(CONE_DEG)), 1.02
GAIN_TOW = GAIN_PIN * GAIN_CONE * GAIN_ROLLER
SPRING_K, SPRING_F0, SPRING_PRE, STROKE = 0.125, 7.0, 23.8, 240.9    # Century C-243 (params SPRING), D30 preload
W_SPRING_OUT, W_SPRING_MID = 0.060, 0.124   # spring lines over the shoes: outer pair, the D51i centre spring over the dart
SHEAR_PIN_NM = 7.0        # D51i: printed PLA pin d4.8 in single shear at r 13 (30 MPa), was d4 / 5 N m (D26)
TRIP_COCK_A = 8.0         # D51i cock trip: above the 6.6 A peak at full draw, below the 9.2 A of the 7 N m pin
STOP_TRAVEL_MM = 23.8     # carriage stop travel to the solid stack (= the spring preload, launch_stop.TRAVEL)


def params():
    p = load_params()
    p = replace(p, dart=replace(p.dart, mass=DART_KG))
    p.flight["eye_gain"] = GAIN_FLIGHT
    ns = p.n_springs                       # params SPRING.qty: 3 in D51 (D51i)
    p.launch["spring_w"] = (2 * W_SPRING_OUT + (ns - 2) * W_SPRING_MID) / ns   # the springs' resultant line over the shoes
    return p


def stop_capacity_j():
    """Energy the carriage stop takes at its travel (both units), from the CAD stop module (launch_stop.stop_calc)."""
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(here, ".."), os.path.join(here, "..", "cad", "parts")):
        if d not in sys.path:
            sys.path.insert(0, d)
    try:
        import launch_stop as ST
        c = ST.stop_calc()
        return float(c["energy_j_at_travel"]), float(c["peak_force_n"]), float(c["peak_stress_mpa"])
    except Exception:                      # noqa: BLE001  (CAD libraries missing: the D51i numbers)
        return 5.48, 396.7, 37.7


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
    loss34 = max((best[str(pe)][0] - at["range_m"][k]) / best[str(pe)][0] for k, pe in enumerate(peels))
    v34, r34, f34 = shot(p, PITCH, PEEL)
    NS = p.n_springs
    PRELOAD_N = round(NS * (SPRING_F0 + SPRING_K * SPRING_PRE), 1)     # all springs at HOME (holds the carriage on its stop)
    # the carriage stop: the carriage's kinetic energy at the end of the stroke plus the springs' pull over the stop
    # travel (the spring coils' own energy goes into their coil clash, not into the stop)
    w_pull = NS * (SPRING_F0 * STOP_TRAVEL_MM + SPRING_K * (SPRING_PRE * STOP_TRAVEL_MM - STOP_TRAVEL_MM ** 2 / 2)) / 1000.0
    cap_j, cap_f, cap_s = stop_capacity_j()
    stop = dict(carriage_kg=p.launch["carriage_mass"], ke_carriage_j=round(r34["ke_carriage_j"], 2),
                spring_pull_j=round(w_pull, 2), demand_j=round(r34["ke_carriage_j"] + w_pull, 2),
                capacity_j=round(cap_j, 2), used=round((r34["ke_carriage_j"] + w_pull) / cap_j, 2),
                peak_force_n=round(cap_f, 1), leaf_stress_mpa=round(cap_s, 1),
                note="PLA flexure stop units (launch_stop.py), travel 23.8 mm to the solid stack")
    accel = dict(a_peak_g=round(r34["a_peak_g"], 1), t_stroke_ms=round(r34["t_stroke_ms"], 1),
                 f_carriage_full_n=round(r34["f_carriage_full_n"], 1),
                 note="dart acceleration on the carriage at the start of the shot (full draw)")
    # wind sensitivity at 34 deg, 0.8 N (tail / head 3 m/s), if the model takes wind
    # motor load: cock torque (spring force on the rack, D50 launch_kin), the reel by tension
    k, F0, pre, stroke = SPRING_K, SPRING_F0, SPRING_PRE, STROKE
    rb = 0.050                                   # big gear pitch radius (m2.5 40T), rack on it
    ratio_g = 40.0 / 26.0
    eff_cock = 0.85                              # rack + two meshes + shoes (D50 launch_kin 2.61 N m at full cock)

    def cock_torque(travel_mm):
        F = NS * (F0 + k * (pre + travel_mm))
        return F * rb / ratio_g / eff_cock

    t_stop = cock_torque(223.95)
    t_full = cock_torque(stroke)
    cock = dict(torque_nm_at_cock_stop=round(t_stop, 2), torque_nm_full=round(t_full, 2),
                current_a_at_cock_stop=round(1.5 + t_stop / KT, 2), current_a_full=round(1.5 + t_full / KT, 2),
                trip_a=TRIP_COCK_A, wiper_deg=395.0, time_s_at_free_speed=round(395.0 / (45.0 * 6.0), 2),
                shear_pin_nm=SHEAR_PIN_NM, pin_margin_full=round(SHEAR_PIN_NM / t_full, 2),
                wiper_stall_nm=15.0, current_a_at_pin_slip=round(1.5 + SHEAR_PIN_NM / KT, 2),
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
        path_gain_tow=round(GAIN_TOW, 2), path_gain_parts=dict(pin=GAIN_PIN, cone=round(GAIN_CONE, 3), lip_roller=GAIN_ROLLER),
        drive_efficiency=round(ETA_MESH, 3),
        law="T_dart = k_n_per_a_full x (r_full / r_pack) x (I - I_free) + offset_n",
        note=f"wiper 0.909 N m/A (common.Wiper: 15 N m stall at 18 A, 1.5 A free), drive {ETA_MESH:.3f} (four meshes incl. "
             f"one bevel, two plain bushings), rotor 1.25; spool side to dart side {GAIN_TOW:.2f} (pickup pin wrap 1.42, the "
             f"nose cone {GAIN_CONE:.2f}: 38 deg over the rotor edge and 38 deg in the eye, lip roller 1.02; no pulley). "
             "Offset: the drag disc and pin friction are inside I_free; -1.5 N is the start value. Calibrate with the "
             "luggage scale (MEASURE G9)")
    # tow push on the carriage over the lip roller at the fixed rail: T (1 - cos a), a = pitch + line angle below horizontal
    push = []
    pivot_h = 0.315
    for dist in (0.5, 1.0, 1.5, 2.0, 3.0, 4.5):
        a_ = PITCH + math.degrees(math.atan2(pivot_h + 0.25, dist))
        one = 1 - math.cos(math.radians(a_))
        push.append(dict(dart_m=dist, bend_deg=round(a_, 1), push_n_at_50n=round(50.0 * one, 1),
                         push_n_at_40n=round(40.0 * one, 1), t_max_on_stop_n=round(PRELOAD_N / one, 1),
                         t_max_with_margin_n=round(0.8 * PRELOAD_N / one, 1)))
    def d_cap(T, margin=0.8):
        lo, hi = 0.05, 20.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            a_ = PITCH + math.degrees(math.atan2(pivot_h + 0.25, mid))
            if margin * PRELOAD_N / (1 - math.cos(math.radians(a_))) < T:
                lo = mid
            else:
                hi = mid
        return hi
    # a short cock (SW_INDEX up to 36 deg ahead): the fire run draws the last 20 to 45 mm after the take-up, so that much
    # line lies slack between the eye and the cocked pusher at the release. Spool stationary: when the slack runs out the
    # line only starts to peel (peel force + the line's momentum flux mu v^2); the slack loop itself weighs grams/1000.
    kk, F00, prel = 0.125, 7.0, 23.8

    def spring_e(x0, x1):                                            # energy between carriage travels from full draw (mm)
        f = lambda x: NS * (F00 + kk * (prel + 240.9 - x))
        return 0.5 * (f(x0) + f(x1)) * (x1 - x0) / 1000.0
    e_tot = spring_e(0.0, 240.9)
    slack = []
    mu_line = 0.0006
    for dmm in (20.0, 36.0, 45.0):
        v_t = v34 * math.sqrt(spring_e(0.0, dmm) / e_tot)
        loop_kg = mu_line * dmm / 1000.0
        slack.append(dict(slack_mm=dmm, v_taut_mps=round(v_t, 2), momentum_flux_n=round(mu_line * v_t ** 2, 3),
                          loop_impulse_ns=round(loop_kg * v_t, 6), peel_n=PEEL,
                          loop_depth_mm=round(0.5 * math.sqrt(max(0.0, (22.0 + dmm) ** 2 - 22.0 ** 2)), 1)))
    doc = dict(
        params="base/spec/params.py D51 (GRAPPSTAR_BUILD=D51)", dart_kg=DART_KG, pitch_deg=PITCH, peel_n=PEEL,
        flight_gain=GAIN_FLIGHT, peels_n=peels, table=table,
        best={k_: dict(range_m=v_[0], pitch_deg=v_[1]) for k_, v_ in best.items()},
        at_34=dict(v_muzzle=round(v34, 3), energy_j=round(r34.get("energy_stored_j", 0.0), 2), range_m=round(f34["range_m"], 3),
                   t_flight_s=round(f34["t_flight_s"], 3), apex_m=round(f34["apex_m"], 3),
                   range_by_peel=dict(zip([str(x) for x in peels], at["range_m"]))),
        n_springs=NS, stop=stop, launch_accel=accel,
        cock=cock, reel=reel, tow_push=dict(preload_n=PRELOAD_N, rows=push,
                                            cap_distance_m={"40": round(d_cap(40.0), 2), "50": round(d_cap(50.0), 2)},
                                            note="push on the carriage along the rail = T (1 - cos a), a = the line's turn on the "
                                                 "carriage front (lip roller): rail pitch + the line's angle below horizontal to "
                                                 "the dart; t_max_on_stop_n = the tension that just balances the spring preload; "
                                                 "the in-line reel loads nothing else on the carriage (line check)"),
        short_cock=dict(rows=slack, note="slack left at the shot when the cock stops short; spool stationary: no snatch, the "
                                        "line goes taut at the peel force; loop depth below the line in the 22 mm between the "
                                        "eye and the cocked yoke"))
    json.dump(doc, open(os.path.join(a.out, "d51_physics.json"), "w"), indent=1)
    L = []
    L.append("D51 range and motor note (physics, base/physics/d51.py)")
    L.append("")
    L.append(f"Dart KEDGE v35, {DART_KG * 1000:.1f} g. {NS} Century C-243 springs, {r34.get('energy_stored_j', 0.0):.1f} J stored. "
             f"Muzzle {v34:.2f} m/s at {PITCH:g} deg with the line taut (take-up) and the {PEEL:g} N spincast peel.")
    L.append("")
    L.append("Range (m) from the ground point under the rail pivot, level ground:")
    L.append("pitch | " + " | ".join(f"{pe:g} N" for pe in peels))
    for r in table:
        L.append(f"{r['pitch_deg']:g} | " + " | ".join(f"{x:.2f}" for x in r["range_m"]))
    L.append("")
    L.append("Best angle per peel: " + "; ".join(f"{k_} N: {v_[0]:.2f} m at {v_[1]:g} deg" for k_, v_ in best.items()) + ".")
    L.append(f"At the fixed {PITCH:g} deg: {f34['range_m']:.2f} m at {PEEL:g} N (flight {f34['t_flight_s']:.2f} s, apex "
             f"{f34['apex_m']:.2f} m). The range curve is flat near the best angle: {PITCH:g} deg is within "
             f"{loss34 * 100:.0f} percent of the best angle for every peel from {peels[0]:g} to {peels[-1]:g} N. Measure the "
             f"peel (pull the line off the full spool with the luggage scale) and refit.")
    L.append("")
    L.append(f"Cock: {cock['torque_nm_at_cock_stop']} N m at the cock stop (395 deg), {cock['torque_nm_full']} N m at full draw: "
             f"about {cock['current_a_at_cock_stop']} to {cock['current_a_full']} A (trip {TRIP_COCK_A:g} A). The coupler "
             f"shear pin slips at {SHEAR_PIN_NM:g} N m ({cock['pin_margin_full']} x the full-draw torque, "
             f"{cock['current_a_at_pin_slip']} A); the wiper stalls near 15 N m.")
    L.append(f"Springs: {NS} x Century C-243, {r34.get('energy_stored_j', 0.0):.1f} J. The dart accelerates at up to "
             f"{accel['a_peak_g']} g on the carriage ({accel['t_stroke_ms']} ms stroke, {accel['f_carriage_full_n']} N at full draw). "
             f"Carriage stop: {stop['ke_carriage_j']} J kinetic ({stop['carriage_kg'] * 1000:.0f} g) + {stop['spring_pull_j']} J "
             f"spring pull over the travel = {stop['demand_j']} J of the {stop['capacity_j']} J the stop units take "
             f"({stop['used'] * 100:.0f} percent; peak {stop['peak_force_n']} N, leaves {stop['leaf_stress_mpa']} MPa).")
    L.append(f"Reel: rotor 1.25 x wiper, line {reel['line_speed_mps_free']['empty']} to {reel['line_speed_mps_free']['full']} m/s "
             f"at free speed. A 40 N tow at the dart needs {reel['tow_40n']['full']['wiper_nm']} N m ({reel['tow_40n']['full']['current_a']} A) "
             f"with a full spool, {reel['tow_40n']['empty']['wiper_nm']} N m empty. The shear pin ({SHEAR_PIN_NM:g} N m) slips at "
             f"{reel['line_at_shear_pin_n']['full']} N (full) to {reel['line_at_shear_pin_n']['empty']} N (empty) at the dart.")
    L.append(f"Tension law for the firmware: T_dart = {k_full:.1f} x ({R_FULL * 1000:g} / r_pack) x (I - I_free) - 1.5 N.")
    L.append("")
    L.append(f"Tow push on the carriage over the lip roller at {PITCH:g} deg (spring preload {PRELOAD_N} N): " +
             "; ".join(f"dart {r['dart_m']:g} m: {r['push_n_at_50n']} N at 50 N, {r['push_n_at_40n']} N at 40 N, the carriage "
                       f"stays on its stop up to {r['t_max_on_stop_n']} N" for r in push) +
             ". The in-line reel puts no load on the carriage between the eye and the pusher hole; only the line's turn over "
             "the lip roller at the carriage front pushes it, which is the fixed rail and the dart on the ground, not the "
             f"reel. Cap the tow by line out: the stop-holding tension (with a 0.8 margin) falls below 40 N inside "
             f"{d_cap(40.0):.1f} m and below 50 N inside {d_cap(50.0):.1f} m of dart distance.")
    L.append("")
    L.append("Short cock: " + "; ".join(f"{r['slack_mm']:g} mm slack goes taut at {r['v_taut_mps']} m/s, momentum flux "
                                         f"{r['momentum_flux_n']} N, loop impulse {r['loop_impulse_ns']} N s" for r in slack) +
             f". The spool does not turn, so the line only starts to peel ({PEEL:g} N): no snatch on the line or the dart and "
             "no range change. The loop hangs up to about 30 mm under the line between the eye and the cocked yoke, over "
             "the rail block, and pulls straight in the first 20 to 45 mm of the shot.")
    open(os.path.join(a.out, "RANGE_NOTE.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
