"""D51 MVP physics, D52 winch drum: range at the fixed rail angle with the free drum spinning up with the dart (drum
and line inertia, the drag pad, the hub friction), the peak line tension in the 44 ms stroke and in flight, the drum's
overrun after landing, motor load for cock and reel, the dart-side tension law the firmware uses, the tow push on the
carriage, the snatch the two-stage fire avoids, the energy the carriage brings to its stop and the coupler shear pin
margin, and the strength checks of the winch parts (50 N tow plus 50 percent, and the shear pin slip).

    GRAPPSTAR_BUILD=D51 python d51.py [--out ../out/d51/physics]

Writes d51_physics.json and RANGE_NOTE.md (plain text, no em dashes). Uses the base physics models: launcher.launch
(the drum and the line on it reflected to the line as an extra mass, the pad and hub drag as a constant force) and
flight.simulate with reel_model=True (payout.Reel: the drum's inertia from the CAD, the pad torque, the hub friction).
"""
from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import replace

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")

import payout                                        # noqa: E402
from common import load_params                      # noqa: E402
from flight import simulate                          # noqa: E402
from launcher import launch                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "d51", "physics")

DART_KG = 0.2496          # KEDGE v35 with the nose putty (kedge/out35 mass props)
PITCH = 34.0
KT = 15.0 / (18.0 - 1.5)  # N m / A at the wiper output (typical wiper model, common.Wiper; MEASURE A6 / A7)
# ---- the D52 winch (cad/parts/winch.py, params D51 reel)
RATIO = 30.0 / 16.0       # drum turns per wiper turn (bus 30T, idler 76T, drum gear 16T)
R_EMPTY, R_FULL = 0.020, 0.029      # core r 20, 12 m of 1 mm line in the 10 mm groove to r 29
R_FL = 0.0315             # flange rim radius (the drag pad)
R_HUB = 0.01225           # drum hub on the d24 journal
LINE_M, LINE_A = 12.0, 1.15e-6      # line on the drum, packed area per m of line (m2)
I_DRUM = 1.39e-5          # kg m2: drum + dog ring, PPA-CF 100 percent, from the CAD (winch.py)
M_DRUM = 0.0313           # kg
MU_PAD, MU_HUB = 0.30, 0.25
# drive: two spur meshes 0.97 x 0.97, the idler on its printed pin 0.98, the drum shaft bushings 0.98
ETA_MESH = 0.97 * 0.97 * 0.98 * 0.98
GAIN_ROLLER = 1.02        # the lip roller (693ZZ) when the dart is below the axis; the line leaves the drum straight
GAIN_HUB = 1.0 + MU_HUB * R_HUB / R_FULL     # the free drum's hub friction grows with the line pull
SPRING_K, SPRING_F0, SPRING_PRE, STROKE = 0.125, 7.0, 23.8, 240.9    # Century C-243 (params SPRING), D30 preload
W_SPRING_OUT, W_SPRING_MID = 0.060, 0.124   # spring lines over the shoes: outer pair, the D51i centre spring over the dart
SHEAR_PIN_NM = 7.0        # D51i: printed PLA pin d4.8 in single shear at r 13 (30 MPa)
TRIP_COCK_A = 8.0
STOP_TRAVEL_MM = 23.8
COCK_STOP_DEG, FULL_DEG = 411.0, 424.8
MM_PER_DEG = 0.567
PAD_N = 1.5               # drag pad leaf preload (N): range 6.8 m, 0.6 m overrun after landing; the table varies it
FINGER_N = 0.8            # collar finger preload (N)
R_COLLAR = 0.023


def drum_props(p, line_left=None):
    """payout.reel_props for the D52 drum: inertia from the CAD, the line pack on the 20 mm core, 10 mm groove."""
    R = p.reel
    L = R["line_stored"] if line_left is None else line_left
    r = payout.line_radius(p, L)
    r_full = payout.line_radius(p, R["line_stored"])
    rc = R["core_d"] / 2
    I_line = 0.5 * p.line.lam * L * (rc ** 2 + r ** 2)
    I_line_full = 0.5 * p.line.lam * R["line_stored"] * (rc ** 2 + r_full ** 2)
    return dict(mass_empty=M_DRUM, inertia_empty=I_DRUM, inertia=I_DRUM + I_line, inertia_full=I_DRUM + I_line_full,
                r=r, r_full=r_full, r_core=rc, capacity_m=math.pi * R["width"] * (R_FL ** 2 - rc ** 2) / R["line_pitch"] ** 2,
                line_left=L, flange_margin_mm=(R_FL - r_full) * 1000)


payout.reel_props = drum_props                       # the Reel and launcher.reel_line_load read it from the module


def params(pad_n=PAD_N):
    p = load_params()
    p = replace(p, dart=replace(p.dart, mass=DART_KG))
    p.reel = dict(core_d=2 * R_EMPTY, flange_d=2 * R_FL, width=0.010, lay_width=None, wall=0.0078, flange_t=0.0025,
                  infill=1.0, line_pitch=math.sqrt(LINE_A), hub_mass=0.0, line_stored=LINE_M)
    hub0 = MU_HUB * (M_DRUM + p.line.lam * LINE_M) * 9.81 * R_HUB          # the drum's weight on its hub
    p = replace(p, bearing=replace(p.bearing, drag_torque=0.5 * hub0))     # Reel: 2 x drag_torque
    p.flight["eye_gain"] = GAIN_HUB
    ns = p.n_springs
    p.launch["spring_w"] = (2 * W_SPRING_OUT + (ns - 2) * W_SPRING_MID) / ns
    return p


def pad_line_n(pad_n, r=R_FULL):
    """Line drag of the pad (N) at pack radius r."""
    return MU_PAD * pad_n * R_FL / r


def stroke_load(p, pad_n):
    """(constant force N, extra mass kg) on the dart in the stroke: the pad and hub drag, the drum and its line."""
    rp = drum_props(p)
    hub0 = 2 * p.bearing.drag_torque / R_FULL
    m_eff = rp["inertia_full"] / rp["r_full"] ** 2 * GAIN_HUB
    return (pad_line_n(pad_n) + hub0) * GAIN_HUB, m_eff


def shot(p, pitch, pad_n):
    f, m = stroke_load(p, pad_n)
    r = launch(p, pitch, line_load=(f, m))
    v = r["v_muzzle"]
    fl = simulate(p, v, pitch, brake_n=pad_line_n(pad_n), reel_model=True)
    return v, r, fl, (f, m)


def stop_capacity_j():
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


def lewis_y(z):
    """Lewis form factor (module based, 20 deg full depth): sigma = F / (b m Y)."""
    return math.pi * (0.154 - 0.912 / z)


def strength(T_line):
    """Stresses (MPa) in the winch for a drum torque from the line pull T_line at the full drum, and at the shear pin
    slip (the most the drive can put in: 7 N m at the coupler)."""
    out = {}
    cases = dict(tow_75n=75.0 * R_FULL, pin_slip=SHEAR_PIN_NM * 16.0 / 30.0)
    allow = dict(ppa_xy=80.0, ppa_z=30.0, pla_xy=40.0, pla_z=15.0, gear_ppa=25.0)
    for k, Td in cases.items():
        Td_nmm = Td * 1000.0
        r_dog = 19.3
        F_dog = Td_nmm / r_dog / 3.0                      # half the 6 dogs carry it (print tolerances)
        dog = dict(force_per_dog_n=round(F_dog, 1), bearing_mpa=round(F_dog / (5.0 * 4.5), 2),
                   shear_mpa=round(F_dog / (5.0 * 8.4), 2), bend_mpa=round(F_dog * 2.75 / (5.0 * 8.4 ** 2 / 6.0), 2))
        dog["sf"] = round(allow["ppa_z"] / max(dog["bend_mpa"], dog["bearing_mpa"]), 1)
        lam = math.atan(36.0 / (2 * math.pi * 10.5))
        phi = math.atan(0.25 / math.cos(math.radians(45.0)))
        F_ax = Td_nmm / (10.5 * math.tan(lam + phi))
        helix = 2 * 0.5 * 2 * math.pi * 10.5               # 2 starts x half a turn in the 18 mm collar
        thr = dict(axial_n=round(F_ax, 0), flank_mpa=round(F_ax / (helix * 2.6), 2), ridge_shear_mpa=round(F_ax / (helix * 12.0), 2))
        thr["sf"] = round(allow["ppa_z"] / thr["flank_mpa"], 1)
        d = 18.0
        tau = 16 * Td_nmm / (math.pi * d ** 3)
        F_g = Td_nmm / 20.0 / math.cos(math.radians(20.0))   # drum gear (pitch r 20) tooth force
        M_b = F_g * 10.0                                      # gear centre 10 from the gear cheek bushing
        sig = 32 * M_b / (math.pi * d ** 3)
        vm = math.sqrt(sig ** 2 + 3 * tau ** 2)
        sh = dict(torsion_mpa=round(tau, 2), bend_mpa=round(sig, 2), von_mises_mpa=round(vm, 2),
                  sf=round(allow["ppa_z"] / vm, 1), note="d18 at the gear cheek; printed standing: bending across layers")
        Ft = Td_nmm / 20.0
        gears_ = {}
        for nm, z, b in (("drum_gear_16t", 16, 12.0), ("idler_76t", 76, 12.0), ("bus_30t", 30, 8.0)):
            s_ = Ft / (b * 2.5 * lewis_y(z))
            gears_[nm] = dict(lewis_mpa=round(s_, 1), sf=round(allow["gear_ppa"] / s_, 1))
        F_pin = 2 * Ft / math.cos(math.radians(20.0))        # worst case: both mesh forces in line on the idler pin
        pin = dict(force_n=round(F_pin, 0), bend_mpa=round(32 * F_pin * 6.5 / (math.pi * 16.0 ** 3), 2),
                   shear_mpa=round(F_pin / (math.pi * 8.0 ** 2), 2))
        pin["sf"] = round(allow["ppa_xy"] / pin["bend_mpa"], 1)
        out[k] = dict(drum_torque_nm=round(Td, 2), line_n_full=round(Td / R_FULL, 0), line_n_empty=round(Td / R_EMPTY, 0),
                      dogs=dog, screw=thr, shaft=sh, gears=gears_, idler_pin=pin)
    # the finger leaf, the drag pad leaf, the sleeve hex lost motion
    E = 8000.0
    leaf = lambda L, t, b, d: dict(k_n_per_mm=round(3 * E * b * t ** 3 / 12.0 / L ** 3, 2), stress_mpa=round(3 * E * t * d / (2 * L ** 2), 1))
    out["finger"] = dict(collar_leaf=leaf(12.8, 0.8, 8.0, FINGER_N / (3 * E * 8.0 * 0.8 ** 3 / 12.0 / 12.8 ** 3)),
                         pad_leaf=leaf(11.8, 0.8, 8.0, PAD_N / (3 * E * 8.0 * 0.8 ** 3 / 12.0 / 11.8 ** 3)),
                         note="PPA-CF leaves 0.8 x 8, printed on the side (bending in the layer plane); preload deflections "
                              "set the forces")
    hexF = SHEAR_PIN_NM * 1000.0 / 11.0 / 6.0
    out["sleeve_hex"] = dict(force_per_face_n=round(hexF, 0), contact_mpa=round(hexF / (2.8 * 10.5), 1),
                             note="36 deg lost motion: each shaft flat bears on the swept bore over 2.8 mm x 10.5 at the pin slip")
    out["frame"] = dict(gear_cheek_bend_mpa=round(out["pin_slip"]["idler_pin"]["force_n"] / 2 * 41.0 / (6.0 * 45.0 ** 2 / 6.0), 1),
                        note="PLA gear cheek as a cantilever from the rear plate (41 mm, 6 x 45 section) under the drum gear "
                             "reaction at the pin slip; printed standing (across layers, PLA z 15 MPa)")
    out["allow_mpa"] = allow
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    pads = [0.5, 1.0, 1.5, 2.0]
    pitches = [26.0, 30.0, 34.0, 38.0, 42.0]
    table = []
    for th in pitches:
        row = dict(pitch_deg=th, range_m=[], v_muzzle=[], t_flight_s=[], apex_m=[], overrun_m=[], slack_max_m=[])
        for pd in pads:
            p_ = params(pd)
            v, r, f, _ = shot(p_, th, pd)
            row["v_muzzle"].append(round(v, 3))
            row["range_m"].append(round(f["range_m"], 3))
            row["t_flight_s"].append(round(f["t_flight_s"], 3))
            row["apex_m"].append(round(f["apex_m"], 3))
            row["overrun_m"].append(round(f.get("overrun_after_landing_m", 0.0), 2))
            row["slack_max_m"].append(round(f.get("slack_max_m", 0.0), 3))
        table.append(row)
        print(th, row["v_muzzle"], row["range_m"], row["overrun_m"])
    best = {str(pd): max(((r["range_m"][k], r["pitch_deg"]) for r in table)) for k, pd in enumerate(pads)}
    p = params(PAD_N)
    v34, r34, f34, (f_line, m_eff) = shot(p, PITCH, PAD_N)
    # the line in the stroke: the drum (with its line) spins up with the dart; peak at the start (full draw)
    a_pk = r34["a_peak_g"] * 9.81
    t_peak = f_line + m_eff * a_pk
    rpm_muzzle = v34 / R_FULL * 60 / (2 * math.pi)
    e_drum = 0.5 * drum_props(p)["inertia_full"] * (v34 / R_FULL) ** 2
    spin = dict(drum_inertia_kg_m2=I_DRUM, line_pack_inertia_kg_m2=round(drum_props(p)["inertia_full"] - I_DRUM, 9),
                mass_eff_g=round(m_eff * 1000, 1), drag_n=round(f_line, 2), peak_line_n=round(t_peak, 1),
                accel_peak_g=r34["a_peak_g"], drum_rpm_at_muzzle=round(rpm_muzzle, 0), drum_energy_j=round(e_drum, 2),
                energy_share=round(e_drum / r34["energy_stored_j"], 3), t_stroke_ms=round(r34["t_stroke_ms"], 1),
                note="the drum and the line on it reflected to the line (I / r^2, x the hub friction gain), accelerated with "
                     "the dart and carriage; the tension peaks at the start of the stroke (full draw, peak acceleration) and "
                     "falls with the spring force")
    NS = p.n_springs
    PRELOAD_N = round(NS * (SPRING_F0 + SPRING_K * SPRING_PRE), 1)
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
    k, F0, pre, stroke = SPRING_K, SPRING_F0, SPRING_PRE, STROKE
    rb = 0.050
    ratio_g = 40.0 / 26.0
    eff_cock = 0.85

    def cock_torque(travel_mm):
        F = NS * (F0 + k * (pre + travel_mm))
        return F * rb / ratio_g / eff_cock

    tr_stop = 223.95 + (COCK_STOP_DEG - 395.0) * MM_PER_DEG
    t_stop = cock_torque(tr_stop)
    t_full = cock_torque(stroke)
    cock = dict(torque_nm_at_cock_stop=round(t_stop, 2), torque_nm_full=round(t_full, 2),
                current_a_at_cock_stop=round(1.5 + t_stop / KT, 2), current_a_full=round(1.5 + t_full / KT, 2),
                trip_a=TRIP_COCK_A, wiper_deg=COCK_STOP_DEG, travel_mm_at_cock_stop=round(tr_stop, 1),
                shear_pin_nm=SHEAR_PIN_NM, pin_margin_full=round(SHEAR_PIN_NM / t_full, 2),
                wiper_stall_nm=15.0, current_a_at_pin_slip=round(1.5 + SHEAR_PIN_NM / KT, 2),
                note="spring force on the rack through the big gear (r 50) and 40/26 to the wiper, efficiency 0.85; the "
                     "fire's first stage draws on to full draw (424.8) and the plateau (428.5)")

    def tow(T_dart, r):
        T_d = T_dart * GAIN_ROLLER
        tau_d = T_d * r
        tau_w = tau_d / RATIO / ETA_MESH                 # drum torque x (16 / 30) / efficiency
        return dict(T_drum_n=round(T_d, 1), drum_nm=round(tau_d, 2), wiper_nm=round(tau_w, 2),
                    current_a=round(1.5 + tau_w / KT, 2))

    k_full = KT * ETA_MESH / (RATIO * R_FULL) / GAIN_ROLLER
    k_empty = KT * ETA_MESH / (RATIO * R_EMPTY) / GAIN_ROLLER
    free_nmm = (MU_PAD * PAD_N * R_FL + MU_PAD * FINGER_N * R_COLLAR) * 1000.0
    reel = dict(
        rotor_ratio=RATIO, line_speed_mps_free=dict(full=round(45.0 / 60.0 * RATIO * 2 * math.pi * R_FULL, 3),
                                                    empty=round(45.0 / 60.0 * RATIO * 2 * math.pi * R_EMPTY, 3)),
        tow_40n=dict(full=tow(40.0, R_FULL), empty=tow(40.0, R_EMPTY)),
        tow_50n=dict(full=tow(50.0, R_FULL), empty=tow(50.0, R_EMPTY)),
        approach_20n_full=tow(20.0, R_FULL),
        k_n_per_a_full=round(k_full, 2), k_n_per_a_empty=round(k_empty, 2),
        offset_n=-1.5,
        line_at_shear_pin_n=dict(full=round(SHEAR_PIN_NM * ETA_MESH / (RATIO * R_FULL) / GAIN_ROLLER, 1),
                                 empty=round(SHEAR_PIN_NM * ETA_MESH / (RATIO * R_EMPTY) / GAIN_ROLLER, 1)),
        path_gain_tow=GAIN_ROLLER, drive_efficiency=round(ETA_MESH, 3),
        free_drag_drum_nmm=round(free_nmm, 1),
        law="T_dart = k_n_per_a_full x (r_full / r_pack) x (I - I_free) + offset_n",
        note=f"wiper 0.909 N m/A (common.Wiper: 15 N m stall at 18 A, 1.5 A free), drive {ETA_MESH:.3f} (two spur meshes, "
             f"the idler pin, the shaft bushings), drum {RATIO:g} x wiper; drum side to dart side {GAIN_ROLLER:g} (the lip "
             f"roller only: the line leaves the drum straight). The drag pad and the collar finger ({free_nmm:.0f} N mm at "
             "the drum) are inside I_free; -1.5 N is the start value. Calibrate with the luggage scale (MEASURE G9)")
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
    # the snatch the two-stage fire avoids: had the fire run drawn the last 7.8 mm (cock stop 411 to full draw) without the
    # take-up, the free drum would be jerked to the dart's speed when that slack ran out
    kk, F00, prel = 0.125, 7.0, 23.8

    def spring_e(x0, x1):
        f = lambda x: NS * (F00 + kk * (prel + 240.9 - x))
        return 0.5 * (f(x0) + f(x1)) * (x1 - x0) / 1000.0
    e_tot = spring_e(0.0, 240.9)
    slack_mm = (FULL_DEG - COCK_STOP_DEG) * MM_PER_DEG
    v_t = v34 * math.sqrt(spring_e(0.0, slack_mm) / e_tot)
    k_line = 3000.0 / 0.35                             # 1 mm braid EA about 3 kN over the 0.35 m from the drum to the knot
    m_red = m_eff * (DART_KG + p.launch["carriage_mass"]) / (m_eff + DART_KG + p.launch["carriage_mass"])
    snatch = dict(slack_mm=round(slack_mm, 1), v_when_taut_mps=round(v_t, 2), peak_n=round(v_t * math.sqrt(k_line * m_red), 0),
                  taut_peak_n=round(t_peak, 1),
                  note="if the fire skipped stage 2 (the take-up at full draw) the 7.8 mm drawn from the cock stop would hang "
                       "slack; the free drum (about 22 g reflected) would be jerked to the dart's speed through the line "
                       "(EA 3 kN over 0.35 m): the two-stage fire leaves the line taut at the pad tension (about 0.5 N) instead")
    st = strength(75.0)
    doc = dict(
        params="base/spec/params.py D51 (GRAPPSTAR_BUILD=D51), D52 winch drum", dart_kg=DART_KG, pitch_deg=PITCH,
        peel_n=round(pad_line_n(PAD_N) * GAIN_HUB, 2), pad_n=PAD_N, pads_n=pads, table=table,
        best={k_: dict(range_m=v_[0], pitch_deg=v_[1]) for k_, v_ in best.items()},
        at_34=dict(v_muzzle=round(v34, 3), energy_j=round(r34.get("energy_stored_j", 0.0), 2), range_m=round(f34["range_m"], 3),
                   t_flight_s=round(f34["t_flight_s"], 3), apex_m=round(f34["apex_m"], 3),
                   range_by_pad=dict(zip([str(x) for x in pads], next(r for r in table if r["pitch_deg"] == PITCH)["range_m"])),
                   drum_rpm_max=round(f34.get("reel_rpm_max", 0.0), 0), line_n_flight_max=round(f34.get("t_reel_max_n", 0.0), 2),
                   overrun_after_landing_m=round(f34.get("overrun_after_landing_m", 0.0), 2),
                   drum_stop_after_landing_s=round(f34.get("reel_stop_after_landing_s", 0.0), 2),
                   slack_max_m=round(f34.get("slack_max_m", 0.0), 3)),
        spin_up=spin, n_springs=NS, stop=stop, launch_accel=accel, cock=cock, reel=reel, snatch_avoided=snatch,
        strength=st,
        tow_push=dict(preload_n=PRELOAD_N, rows=push, cap_distance_m={"40": round(d_cap(40.0), 2), "50": round(d_cap(50.0), 2)},
                      note="push on the carriage along the rail = T (1 - cos a), a = the line's turn on the carriage front "
                           "(lip roller): rail pitch + the line's angle below horizontal to the dart; t_max_on_stop_n = the "
                           "tension that just balances the spring preload"))
    json.dump(doc, open(os.path.join(a.out, "d51_physics.json"), "w"), indent=1)
    L = []
    L.append("D51 range and motor note (physics, base/physics/d51.py), D52 winch drum")
    L.append("")
    L.append(f"Dart KEDGE v35, {DART_KG * 1000:.1f} g. {NS} Century C-243 springs, {r34.get('energy_stored_j', 0.0):.1f} J stored. "
             f"Muzzle {v34:.2f} m/s at {PITCH:g} deg: the line is taut through the pusher hole (the two-stage fire) and the "
             f"free drum spins up with the dart.")
    L.append("")
    L.append(f"Drum spin-up in the {spin['t_stroke_ms']} ms stroke: drum and dog ring {I_DRUM * 1e6:.1f} kg mm2 plus the line "
             f"on it {spin['line_pack_inertia_kg_m2'] * 1e6:.1f} kg mm2, at r 29: {spin['mass_eff_g']} g on the line. Peak line "
             f"tension {spin['peak_line_n']} N at the start of the stroke ({spin['accel_peak_g']:.1f} g), then falling; the "
             f"drum reaches {spin['drum_rpm_at_muzzle']:.0f} rpm and holds {spin['drum_energy_j']} J "
             f"({spin['energy_share'] * 100:.1f} percent of the springs). What limits it: the drum's and the line's inertia "
             f"(the flanges r 31.5 are most of it), times the dart's acceleration.")
    L.append("")
    L.append("Range (m) from the ground point under the rail pivot, level ground, by the drag pad preload:")
    L.append("pitch | " + " | ".join(f"pad {pd:g} N" for pd in pads))
    for r in table:
        L.append(f"{r['pitch_deg']:g} | " + " | ".join(f"{x:.2f}" for x in r["range_m"]))
    L.append("Overrun after landing (m of line the drum throws before the pad stops it): " +
             "; ".join(f"pad {pd:g} N: {next(r for r in table if r['pitch_deg'] == PITCH)['overrun_m'][k]:.2f}"
                       for k, pd in enumerate(pads)) + ".")
    L.append("")
    L.append(f"At the fixed {PITCH:g} deg with the {PAD_N:g} N pad ({pad_line_n(PAD_N):.2f} N of line drag at the full "
             f"drum): {f34['range_m']:.2f} m (flight {f34['t_flight_s']:.2f} s, apex {f34['apex_m']:.2f} m), line tension in "
             f"flight at most {f34.get('t_reel_max_n', 0.0):.2f} N, the drum up to {f34.get('reel_rpm_max', 0.0):.0f} rpm, "
             f"slack in flight at most {f34.get('slack_max_m', 0.0) * 1000:.0f} mm; after landing the drum throws "
             f"{f34.get('overrun_after_landing_m', 0.0):.2f} m of line in {f34.get('reel_stop_after_landing_s', 0.0):.2f} s "
             "before the pad stops it (it lies loose in front of the rail; a stiffer pad shortens it and the range).")
    L.append("")
    L.append(f"No slack at the shot: the fire stops on the plateau (428.5), takes up the {snatch['slack_mm']} mm at full draw, "
             f"then turns through the play to the release, so the line is taut at the pad tension. Without stage 2 the "
             f"slack would run out at {snatch['v_when_taut_mps']} m/s and snatch the free drum at about "
             f"{snatch['peak_n']:.0f} N instead of the {snatch['taut_peak_n']} N taut spin-up.")
    L.append("")
    L.append(f"Cock: {cock['torque_nm_at_cock_stop']} N m at the cock stop ({COCK_STOP_DEG:g} deg), {cock['torque_nm_full']} N m at "
             f"full draw: about {cock['current_a_at_cock_stop']} to {cock['current_a_full']} A (trip {TRIP_COCK_A:g} A). The "
             f"coupler shear pin slips at {SHEAR_PIN_NM:g} N m ({cock['pin_margin_full']} x the full-draw torque).")
    L.append(f"Springs: {NS} x Century C-243. The dart accelerates at up to {accel['a_peak_g']} g "
             f"({accel['t_stroke_ms']} ms stroke). Carriage stop: {stop['demand_j']} J of the {stop['capacity_j']} J the stop "
             f"units take ({stop['used'] * 100:.0f} percent).")
    L.append(f"Reel: drum {RATIO:g} x wiper, line {reel['line_speed_mps_free']['empty']} to {reel['line_speed_mps_free']['full']} "
             f"m/s at free speed. A 50 N tow at the dart needs {reel['tow_50n']['full']['wiper_nm']} N m "
             f"({reel['tow_50n']['full']['current_a']} A) with a full drum, {reel['tow_50n']['empty']['wiper_nm']} N m empty. "
             f"The shear pin slips at {reel['line_at_shear_pin_n']['full']} N (full) to {reel['line_at_shear_pin_n']['empty']} N "
             "(empty) at the dart.")
    L.append(f"Tension law for the firmware: T_dart = {k_full:.1f} x ({R_FULL * 1000:g} / r_pack) x (I - I_free) - 1.5 N.")
    L.append("")
    s75, sp = st["tow_75n"], st["pin_slip"]
    L.append("Strength (PPA-CF allowables 80 MPa in the layers, 30 across, gears 25; the lower of the two cases rules):")
    for nm, c in (("50 N tow + 50 percent", s75), ("shear pin slip", sp)):
        L.append(f"- {nm}: drum torque {c['drum_torque_nm']} N m (line {c['line_n_full']:.0f} N full drum). Dogs (3 of 6 "
                 f"loaded) {c['dogs']['force_per_dog_n']} N each, bending {c['dogs']['bend_mpa']} MPa, contact "
                 f"{c['dogs']['bearing_mpa']} MPa, SF {c['dogs']['sf']}. Screw: {c['screw']['axial_n']:.0f} N axial, flanks "
                 f"{c['screw']['flank_mpa']} MPa, SF {c['screw']['sf']}. Shaft d18: {c['shaft']['von_mises_mpa']} MPa, SF "
                 f"{c['shaft']['sf']}. Gears (Lewis): 16T {c['gears']['drum_gear_16t']['lewis_mpa']} MPa SF "
                 f"{c['gears']['drum_gear_16t']['sf']}, 76T {c['gears']['idler_76t']['lewis_mpa']} MPa, 30T "
                 f"{c['gears']['bus_30t']['lewis_mpa']} MPa SF {c['gears']['bus_30t']['sf']}. Idler pin "
                 f"{c['idler_pin']['bend_mpa']} MPa, SF {c['idler_pin']['sf']}.")
    L.append(f"- Finger leaves: collar {st['finger']['collar_leaf']['stress_mpa']} MPa, pad {st['finger']['pad_leaf']['stress_mpa']} "
             f"MPa (PPA-CF in the layers). Sleeve hex lost motion: {st['sleeve_hex']['contact_mpa']} MPa at the pin slip. "
             f"Frame gear cheek: {st['frame']['gear_cheek_bend_mpa']} MPa (PLA across layers 15).")
    L.append("")
    L.append(f"Tow push on the carriage over the lip roller at {PITCH:g} deg (spring preload {PRELOAD_N} N): " +
             "; ".join(f"dart {r['dart_m']:g} m: {r['push_n_at_50n']} N at 50 N" for r in push) +
             f". Cap the tow by line out: below 40 N inside {d_cap(40.0):.1f} m and 50 N inside {d_cap(50.0):.1f} m.")
    open(os.path.join(a.out, "RANGE_NOTE.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
