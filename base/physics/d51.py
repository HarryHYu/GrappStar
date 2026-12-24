"""D51 build physics, state D55 (launcher of flat plates, winch drum, the real wiper motor through 2.75:1): range at the
fixed rail angle with the free drum spinning up with the dart (drum and line inertia, the rubbing finger, the hub
friction), the line tension in the stroke and in flight, the drum's overrun after landing, motor load for cocking and
winding, the tension law the firmware uses, the tow's push on the carriage, the carriage's stop in the TPU bumpers, and
the strength of the winch (50 N tow plus 50 percent, and the moment the filament pins in the motor drive break).
Everything is worked out for THREE springs (the design) and for the TWO that are certainly there.

    GRAPPSTAR_BUILD=D51 python d51.py [--out ../out/d51/physics]

Writes d51_physics.json and RANGE_NOTE.md (plain text, no em dashes). Uses the base physics models: launcher.launch
(the drum and the line on it reflected to the line as an extra mass, the finger and hub drag as a constant force) and
flight.simulate with reel_model=True (payout.Reel). Masses and the drum's inertia are taken from the CAD.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from dataclasses import replace

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")

import payout                                        # noqa: E402
from common import load_params                      # noqa: E402
from flight import simulate                          # noqa: E402
from launcher import launch                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "d51", "physics")

sys.path[:0] = [d for d in (os.path.join(HERE, ".."), os.path.join(HERE, "..", "cad", "parts")) if d not in sys.path]
import motor_chain                                   # noqa: E402

RHO_PPA = 1.25e-6         # kg/mm3


def cad_props():
    """Moving mass of the carriage, the drum's mass and inertia, the dart's mass: from the CAD models themselves."""
    import launch_d54 as D
    import winch as W
    from tools.params import load_params as lp
    from cad.lib import prim
    P = lp()
    out = {}
    m = 0.0
    for q in D.parts(P):
        if q.joint == "launch_carriage" and q.material == "PPA-CF":
            m += q.solid.volume() * RHO_PPA
    out["carriage_kg"] = round(m, 4)
    d = W.drum_solid(P)
    v, f = prim.mesh_of(d)[:2]
    v, f = np.asarray(v, float), np.asarray(f, int)
    t = v[f]
    vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6.0
    sq = lambda i: (vol * ((t[:, :, i].sum(1)) ** 2 + (t[:, :, i] ** 2).sum(1)) / 20.0).sum()
    out["drum_kg"] = round(float(vol.sum()) * RHO_PPA, 4)
    out["drum_i"] = float((sq(0) + sq(1)) * RHO_PPA * 1e-6)              # about the drum's axis (local z)
    out["dart_kg"] = float(P.DART["mass_kg"])
    return out


CAD = cad_props()
DART_KG = CAD["dart_kg"]
PITCH = 34.0
# ---- the motor (params MOTOR, all guesses until the bottle test of stage 2) at the main shaft, through 16 : 44 teeth
from tools.params import load_params as _lp           # noqa: E402
_P = _lp()
MOTOR = _P.MOTOR
GAIN_MAIN = 4.6 / motor_chain.chain(_P, 4.6)["T_wheel"]     # main shaft torque per wheel torque (gears, printed bearings)
KT_WHEEL = MOTOR["stall_nm"] / (MOTOR["stall_a"] - MOTOR["free_a"])
KT = KT_WHEEL * GAIN_MAIN                             # N m per A at the main shaft
I_FREE = MOTOR["free_a"]
N0_MAIN = MOTOR["n0_rpm"] / MOTOR["ratio"]            # rpm of the main shaft, free
STALL_MAIN = MOTOR["stall_nm"] * GAIN_MAIN
# ---- the winch (cad/parts/winch.py, params D51 reel)
RATIO = 30.0 / 20.0       # drum turns per main shaft turn (30T, three equal 26T in a row, 20T: D57)
RP_DRUM = 25.0            # pitch radius of the winch gear (20T m2.5), mm
R_EMPTY, R_FULL = 0.020, _P.D51["reel"]["spool_r_full"] / 1000.0      # core r 20, 9 m of 1 mm line in the 10 mm groove to r 27 (12 m would fill it to r 29)
R_FL = 0.0315             # flange rim radius (the finger rubs here)
R_HUB = 0.01325           # drum hub on the d26 journal
LINE_M, LINE_A = float(_P.D51["reel"]["line_m"]), 1.15e-6      # line on the drum, packed area per m of line (m2)
I_DRUM, M_DRUM = CAD["drum_i"], CAD["drum_kg"]
MU_PAD, MU_HUB = 0.60, 0.25         # TPU finger on PPA-CF, PPA-CF on PPA-CF
# drive: four spur meshes 0.97 each, the winch shaft bearings 0.98, three gears on their greased d20 posts: in a straight row the two tooth
# forces on a gear point the same way, so its post carries twice the tooth force and each gear loses 2 x mu x post radius / pitch radius
MU_POST = 0.15                      # printed gear on a printed post with vaseline (motor_chain's greased bearings); dry about 0.25
ETA_POST = 1.0 - 2.0 * MU_POST * 10.0 / 32.5            # D58: 0.91 a gear (D57 said 0.97, the old big wheel's number)
ETA_MESH = 0.97 ** 4 * ETA_POST ** 3 * 0.98
MU_NOSE = 0.10                      # Dyneema on the sled's printed round nose
GAIN_ROLLER = math.exp(MU_NOSE * math.radians(50.0))   # the line bends about 50 deg over the nose in a tow: about 1.09
GAIN_HUB = 1.0 + MU_HUB * R_HUB / R_FULL     # the free drum's hub friction grows with the line pull
SPRING_K, SPRING_F0, SPRING_PRE, STROKE = _P.SPRING["k_n_per_mm"], _P.SPRING["F0_n"], 23.8, 240.9    # Century C-243 (params SPRING), D30 preload
W_PUSH, W_SPRING = 0.085, 0.074     # dart axis and spring pins over the track
Y_THIRD, Y_ONE = 0.065, 0.047       # the third spring sits this far to the side of the middle (outside the right one), a single one 47 mm: it twists the sled
SHOE = (0.252, 0.209)               # sled length inside the track, cocked and at home
PIN_NM = motor_chain.pins_nm(int(MOTOR["shear_pins"]))[1]                 # the filament pins break at the latest here (pinion)
SHEAR_PIN_NM = PIN_NM * MOTOR["ratio"] * 0.96                             # the same at the main shaft
TRIP_COCK_A = 8.0
STOP_TRAVEL_MM = 24.0
COCK_STOP_DEG, FULL_DEG = 411.0, 424.8
MM_PER_DEG = 0.567
PAD_N = 0.5               # the TPU finger's push on the drum's rim (N)
FINGER_N = 0.8            # and on the collar
R_COLLAR = 0.023
NS_ALL = (3, 2)           # springs: the design, and what is certainly there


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


def params(pad_n=PAD_N, ns=3):
    p = load_params()
    p = replace(p, dart=replace(p.dart, mass=DART_KG))
    p.reel = dict(core_d=2 * R_EMPTY, flange_d=2 * R_FL, width=0.010, lay_width=None, wall=0.0078, flange_t=0.0025,
                  infill=1.0, line_pitch=math.sqrt(LINE_A), hub_mass=0.0, line_stored=LINE_M)
    hub0 = MU_HUB * (M_DRUM + p.line.lam * LINE_M) * 9.81 * R_HUB          # the drum's weight on its hub
    p = replace(p, bearing=replace(p.bearing, drag_torque=0.5 * hub0))     # Reel: 2 x drag_torque
    p.flight["eye_gain"] = GAIN_HUB
    p = replace(p, n_springs=ns)
    # the couples on the sled: spring line under the dart's axis, and the third spring off to one side
    p.launch.update(carriage_mass=CAD["carriage_kg"], push_w=W_PUSH, shoe_len_cocked=SHOE[0], shoe_len_home=SHOE[1],
                    spring_w=W_PUSH - (W_PUSH - W_SPRING) - (Y_ONE if ns == 1 else Y_THIRD / ns if ns % 2 else 0.0))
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


E_TPU = (30.0, 60.0)      # MPa, stiffness of printed TPU 95A: soft and hard end
E_FAST = 100.0            # the same in a blow of a few milliseconds, or a harder TPU: only for the strength checks (physics/holds.py)
BUMP_WALL = 3.5           # mm, wall of the bumper's rings (cad/parts/launch_d54.BUMP_T)


def bumper(e_j, E):
    """The two TPU bumpers (each two rings behind each other, outside d 28, wall BUMP_WALL, 23 high) taking e_j joules: ring
    formula, travel (mm) and peak force (N) of both together; past 24 mm the rings close and the force climbs."""
    D = 28.0 - BUMP_WALL
    ring = E * 23.0 * BUMP_WALL ** 3 / 12.0 / (0.149 * (D / 2) ** 3)            # N/mm of one ring pressed flat
    k = 2 * ring / 2.0
    x = math.sqrt(2.0 * e_j * 1000.0 / k)
    if x > 24.0:                                      # beyond: twice as stiff (the arms of the rings come together)
        e1 = e_j * 1000.0 - 0.5 * k * 24.0 ** 2
        f1 = k * 24.0
        x = 24.0 + (-f1 + math.sqrt(f1 ** 2 + 2 * 2 * k * e1)) / (2 * k)
        return dict(k_n_mm=round(k, 1), travel_mm=round(x, 1), peak_n=round(f1 + 2 * k * (x - 24.0), 0))
    return dict(k_n_mm=round(k, 1), travel_mm=round(x, 1), peak_n=round(k * x, 0))


def lewis_y(z):
    """Lewis form factor (module based, 20 deg full depth): sigma = F / (b m Y)."""
    return math.pi * (0.154 - 0.912 / z)


def strength(T_line):
    """Stresses (MPa) in the winch for a drum torque from the line pull T_line at the full drum, and at the shear pin
    break (the most the drive can put in)."""
    out = {}
    cases = dict(tow_75n=75.0 * R_FULL, pin_slip=min(SHEAR_PIN_NM, 1.2 * STALL_MAIN) / RATIO)
    allow = dict(ppa_xy=80.0, ppa_z=30.0, pla_xy=40.0, pla_z=15.0, gear_ppa=25.0, gear_pla=15.0)
    for k, Td in cases.items():
        Td_nmm = Td * 1000.0
        r_dog = 19.3
        F_dog = Td_nmm / r_dog / 3.0                      # half the 6 dogs carry it (print tolerances)
        dog = dict(force_per_dog_n=round(F_dog, 1), bearing_mpa=round(F_dog / (5.0 * 4.5), 2),
                   shear_mpa=round(F_dog / (5.0 * 8.4), 2), bend_mpa=round(F_dog * 2.75 / (5.0 * 8.4 ** 2 / 6.0), 2))
        dog["sf"] = round(allow["ppa_z"] / max(dog["bend_mpa"], dog["bearing_mpa"]), 1)
        rt = 11.5                                          # mean thread radius (d26 / d20)
        lam = math.atan(45.0 / (2 * math.pi * rt))
        phi = math.atan(0.25 / math.cos(math.radians(45.0)))
        F_ax = Td_nmm / (rt * math.tan(lam + phi))
        helix = 2 * (18.0 / 45.0) * 2 * math.pi * rt     # 2 starts x 0.4 turn in the 18 mm collar
        thr = dict(axial_n=round(F_ax, 0), flank_mpa=round(F_ax / (helix * 2.6), 2), ridge_shear_mpa=round(F_ax / (helix * 12.0), 2))
        thr["sf"] = round(allow["ppa_z"] / thr["flank_mpa"], 1)
        d = 19.8
        tau = 16 * Td_nmm / (math.pi * d ** 3)
        F_g = Td_nmm / RP_DRUM / math.cos(math.radians(20.0))   # winch gear tooth force
        M_b = F_g * 10.0                                      # gear centre 10 from the gear cheek bushing
        sig = 32 * M_b / (math.pi * d ** 3)
        vm = math.sqrt(sig ** 2 + 3 * tau ** 2)
        sh = dict(torsion_mpa=round(tau, 2), bend_mpa=round(sig, 2), von_mises_mpa=round(vm, 2),
                  sf=round(allow["ppa_z"] / vm, 1), note="d19.8 at the gear wall; printed standing: bending across layers")
        # the six sided end inside the winch gear is thinner than the round part and carries the whole twist (found 24 Dec 2026; the table in D51.md had only the round part)
        tau6 = Td_nmm / 944.0        # mm3, 16.8 mm across, measured: cut through the print mesh: docs/review/attack_launcher/evidence/shaft_twist.py
        sh["hex_torsion_mpa"], sh["hex_sf"] = round(tau6, 2), round(allow["ppa_z"] / 2 / tau6, 1)          # shear between the layers: half of the pull across them
        Ft = Td_nmm / RP_DRUM
        gears_ = {}
        for nm, z, b in (("drum_gear_20t", 20, 12.0), ("row_26t", 26, 12.0), ("bus_30t", 30, 12.0)):
            s_ = Ft / (b * 2.5 * lewis_y(z))
            pla = nm != "drum_gear_20t"                                # the row and the main gear are PLA (D55, D57)
            al = (allow["gear_pla"] if pla else allow["gear_ppa"]) if k == "tow_75n" else (40.0 if pla else 60.0)   # pins breaking happens once: strength, not life
            gears_[nm] = dict(lewis_mpa=round(s_, 1), sf=round(al / s_, 1))
        F_pin = 2 * Ft / math.cos(math.radians(20.0))        # a gear of the row pushes its post with both tooth forces; the bar over the post's end is left out
        pin = dict(force_n=round(F_pin, 0), bend_mpa=round(32 * F_pin * 9.0 / (math.pi * 20.0 ** 3), 2),
                   shear_mpa=round(F_pin / (math.pi * 10.0 ** 2), 2))
        pin["sf"] = round(allow["pla_z"] / pin["bend_mpa"], 1)            # d20 post of the gear stand, printed standing
        out[k] = dict(drum_torque_nm=round(Td, 2), line_n_full=round(Td / R_FULL, 0), line_n_empty=round(Td / R_EMPTY, 0),
                      dogs=dog, screw=thr, shaft=sh, gears=gears_, idler_pin=pin)
    E = 45.0                                               # TPU fingers: strip 2.0 x 8, 16 free
    leaf = lambda L, t, b, dfl: dict(push_n=round(3 * E * b * t ** 3 / 12.0 / L ** 3 * dfl, 2), strain=round(3 * t * dfl / (2 * L ** 2), 3))
    out["finger"] = dict(collar=leaf(16.0, 2.0, 8.0, 5.0), drum=leaf(16.0, 2.0, 8.0, 3.0),
                         note="the same TPU finger twice; a bent strip by formula, so good to a factor of 1.5")
    hexF = min(SHEAR_PIN_NM, 1.2 * STALL_MAIN) * 1000.0 / 11.0 / 6.0
    out["sleeve_hex"] = dict(force_per_face_n=round(hexF, 0), contact_mpa=round(hexF / (2.8 * 10.5), 1),
                             note="36 deg lost motion: each shaft flat bears on the swept bore over 2.8 mm x 10.5 when the pins break")
    # the frame on the rail's rear end: line pull at the pack's top and the tooth force on the winch gear, moments about the
    # upper edge of the joint (u -178, w 53); two screws hold it (w 28.5)
    import winch as W
    n = W.N(_P)
    c_, s_a = n["cp"], n["sp"]
    for key in ("tow_75n", "pin_slip"):
        F = out[key]["line_n_full"]
        Dv = np.array([W.U_D, n["w_d"]])
        ix, iz = n["row"][-1][0] - n["d"][0], n["row"][-1][1] - n["d"][1]
        e = np.array([ix * c_ + iz * s_a, -ix * s_a + iz * c_])       # from the winch shaft to the last gear of the row, rail frame
        e = e / np.linalg.norm(e)
        Ft = F * R_FULL * 1000.0 / RP_DRUM
        tg = np.array([-e[1], e[0]])                                   # the tooth force turns the shaft against the line's pull
        # line pulls +u at the top: moment (clockwise in u, w) -F r; the tooth force must give the opposite sense
        Fg = Ft * tg if (e[0] * tg[1] - e[1] * tg[0]) > 0 else -Ft * tg
        Fg = Fg - Ft * math.tan(math.radians(20.0)) * e                # teeth push each other apart
        P0 = np.array([-178.0, 53.0])
        mom = lambda pnt, f: (pnt[0] - P0[0]) * f[1] - (pnt[1] - P0[1]) * f[0]
        M = mom(Dv + np.array([0.0, R_FULL * 1000.0]), np.array([F, 0.0])) + mom(Dv + RP_DRUM * e, Fg)
        S = max(0.0, -M) / (2 * 24.5)                             # negative: the lower edge opens; the screws sit 24.5 below the upper one
        out[key]["frame"] = dict(line_pull_n=F, moment_nm=round(M / 1000.0, 2), screw_n=round(S, 0), gear_force_n=round(float(np.linalg.norm(Fg)), 0),
                                 wall_mpa=round(max(F, float(np.linalg.norm(Fg))) * 36.0 / (7.0 * 45.0 ** 2 / 6.0), 1))
    out["allow_mpa"] = allow
    return out


def hand_check(p, r, ns):
    """The launch speed by plain energy: spring energy less friction and gravity, shared by everything that moves."""
    f1, f0 = ns * (SPRING_F0 + SPRING_K * (SPRING_PRE + STROKE)), ns * (SPRING_F0 + SPRING_K * SPRING_PRE)
    e = 0.5 * (f1 + f0) * STROKE / 1000.0
    th = math.radians(PITCH)
    m = p.launch["carriage_mass"] + DART_KG
    mu = p.launch["mu_rail"]
    dw = W_PUSH - p.launch["spring_w"]
    lost = (m * 9.81 * (math.sin(th) + mu * math.cos(th)) + mu * 2 * 0.5 * (f1 + f0) * dw / 0.23) * STROKE / 1000.0
    f, me = stroke_load(p, PAD_N)
    lost += f * STROKE / 1000.0
    ms = ns * p.spring.mass / 3.0
    v = math.sqrt(2 * (e - lost) / (m + me + ms))
    ld = v * math.cos(th)                                             # range in air without drag, from the muzzle to the ground
    h = p.launch["deck_h"] + 0.165 + 0.17
    t = (v * math.sin(th) + math.sqrt((v * math.sin(th)) ** 2 + 2 * 9.81 * h)) / 9.81
    return dict(spring_j=round(e, 2), lost_j=round(lost, 2), moving_g=round((m + me + ms) * 1000, 0), v_mps=round(v, 2),
                range_no_drag_m=round(ld * t, 2))


def case(ns):
    """Shot, stop and cock for ns springs."""
    p = params(PAD_N, ns)
    v, r, f, (f_line, m_eff) = shot(p, PITCH, PAD_N)
    a_pk = r["a_peak_g"] * 9.81
    t_peak = f_line + m_eff * a_pk
    pre = round(ns * (SPRING_F0 + SPRING_K * SPRING_PRE), 1)
    w_pull = ns * (SPRING_F0 * STOP_TRAVEL_MM + SPRING_K * (SPRING_PRE * STOP_TRAVEL_MM - STOP_TRAVEL_MM ** 2 / 2)) / 1000.0
    dem = r["ke_carriage_j"] + w_pull
    soft, hard, fast = bumper(dem, E_TPU[0]), bumper(dem, E_TPU[1]), bumper(dem, E_FAST)
    stop = dict(carriage_kg=p.launch["carriage_mass"], ke_carriage_j=round(r["ke_carriage_j"], 2), spring_pull_j=round(w_pull, 2),
                demand_j=round(dem, 2), soft_tpu=soft, hard_tpu=hard, peak_force_n=hard["peak_n"], stiffest_tpu=fast, room_mm=40.0,
                note="two TPU bumpers; the rings are fully closed after about 40 mm")

    def cock_torque(travel_mm):
        return ns * (SPRING_F0 + SPRING_K * (SPRING_PRE + travel_mm)) * 0.050 / (40.0 / 26.0) / 0.85
    tr = 223.95 + (COCK_STOP_DEG - 395.0) * MM_PER_DEG
    t_stop, t_full = cock_torque(tr), cock_torque(STROKE)
    w_nm = t_full / GAIN_MAIN
    cock = dict(torque_nm_at_cock_stop=round(t_stop, 2), torque_nm_full=round(t_full, 2),
                wheel_nm_full=round(w_nm, 2), wheel_nm_full_dry=round(motor_chain.chain(_P, t_full, motor_chain.MU_WORST)["T_wheel"], 2),
                share_of_stall=round(w_nm / MOTOR["stall_nm"], 2), rpm_main_at_full=round(N0_MAIN * (1 - t_full / STALL_MAIN), 1),
                current_a_at_cock_stop=round(I_FREE + t_stop / KT, 2), current_a_full=round(I_FREE + t_full / KT, 2),
                trip_a=TRIP_COCK_A, wiper_deg=COCK_STOP_DEG, travel_mm_at_cock_stop=round(tr, 1),
                shear_pin_nm=round(SHEAR_PIN_NM, 2), pin_margin_full=round(SHEAR_PIN_NM / t_full, 2),
                wiper_stall_nm=round(STALL_MAIN, 1), current_a_at_pin_slip=round(I_FREE + SHEAR_PIN_NM / KT, 2),
                note="at the main shaft: spring force on the rack through the big gear (r 50) and 40/26, efficiency 0.85")
    at = dict(v_muzzle=round(v, 3), energy_j=round(r.get("energy_stored_j", 0.0), 2), range_m=round(f["range_m"], 3),
              t_flight_s=round(f["t_flight_s"], 3), apex_m=round(f["apex_m"], 3),
              drum_rpm_max=round(f.get("reel_rpm_max", 0.0), 0), line_n_flight_max=round(f.get("t_reel_max_n", 0.0), 2),
              overrun_after_landing_m=round(f.get("overrun_after_landing_m", 0.0), 2),
              drum_stop_after_landing_s=round(f.get("reel_stop_after_landing_s", 0.0), 2),
              slack_max_m=round(f.get("slack_max_m", 0.0), 3), hand_check=hand_check(p, r, ns))
    accel = dict(a_peak_g=round(r["a_peak_g"], 1), t_stroke_ms=round(r["t_stroke_ms"], 1), f_carriage_full_n=round(r["f_carriage_full_n"], 1),
                 note="dart acceleration on the carriage at the start of the shot (full draw)")
    return dict(n_springs=ns, at_34=at, launch_accel=accel, stop=stop, cock=cock, preload_n=pre, peak_line_n=round(t_peak, 1)), (p, v, r, f, f_line, m_eff)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    pads = [0.25, 0.5, 1.0, 1.5]
    pitches = [26.0, 30.0, 34.0, 38.0, 42.0]

    def rows(ns, pads_):
        table = []
        for th in pitches:
            row = dict(pitch_deg=th, range_m=[], v_muzzle=[], t_flight_s=[], apex_m=[], overrun_m=[], slack_max_m=[])
            for pd in pads_:
                p_ = params(pd, ns)
                v, r, f, _ = shot(p_, th, pd)
                row["v_muzzle"].append(round(v, 3))
                row["range_m"].append(round(f["range_m"], 3))
                row["t_flight_s"].append(round(f["t_flight_s"], 3))
                row["apex_m"].append(round(f["apex_m"], 3))
                row["overrun_m"].append(round(f.get("overrun_after_landing_m", 0.0), 2))
                row["slack_max_m"].append(round(f.get("slack_max_m", 0.0), 3))
            table.append(row)
            print(ns, th, row["v_muzzle"], row["range_m"], row["overrun_m"])
        return table
    table, table2 = rows(3, pads), rows(2, pads)
    best = {str(pd): max(((r["range_m"][k], r["pitch_deg"]) for r in table)) for k, pd in enumerate(pads)}
    c3, (p, v34, r34, f34, f_line, m_eff) = case(3)
    c2, (p2, v2, _, f2, _, _) = case(2)
    c1, _ = case(1)
    dp = drum_props(p)
    e_drum = 0.5 * dp["inertia_full"] * (v34 / R_FULL) ** 2
    spin = dict(drum_inertia_kg_m2=round(I_DRUM, 9), line_pack_inertia_kg_m2=round(dp["inertia_full"] - I_DRUM, 9),
                mass_eff_g=round(m_eff * 1000, 1), drag_n=round(f_line, 2), peak_line_n=c3["peak_line_n"],
                accel_peak_g=r34["a_peak_g"], drum_rpm_at_muzzle=round(v34 / R_FULL * 60 / (2 * math.pi), 0), drum_energy_j=round(e_drum, 2),
                energy_share=round(e_drum / r34["energy_stored_j"], 3), t_stroke_ms=round(r34["t_stroke_ms"], 1),
                note="the drum and the line on it reflected to the line (I / r^2, x the hub friction gain), accelerated with "
                     "the dart and carriage; the tension peaks at the start of the stroke and falls with the spring force")

    def tow(T_dart, r):
        T_d = T_dart * GAIN_ROLLER
        tau_d = T_d * r
        tau_w = tau_d * RATIO / ETA_MESH                 # the drum turns RATIO times as fast as the main shaft, so the shaft gives RATIO times its torque
        return dict(T_drum_n=round(T_d, 1), drum_nm=round(tau_d, 2), wiper_nm=round(tau_w, 2), wheel_nm=round(tau_w / GAIN_MAIN, 2),
                    current_a=round(I_FREE + tau_w / KT, 2))
    k_full = KT * ETA_MESH / (RATIO * R_FULL) / GAIN_ROLLER
    k_empty = KT * ETA_MESH / (RATIO * R_EMPTY) / GAIN_ROLLER
    lim = min(SHEAR_PIN_NM, STALL_MAIN)
    reel = dict(
        rotor_ratio=RATIO, line_speed_mps_free=dict(full=round(N0_MAIN / 60.0 * RATIO * 2 * math.pi * R_FULL, 3),
                                                    empty=round(N0_MAIN / 60.0 * RATIO * 2 * math.pi * R_EMPTY, 3)),
        tow_40n=dict(full=tow(40.0, R_FULL), empty=tow(40.0, R_EMPTY)),
        tow_50n=dict(full=tow(50.0, R_FULL), empty=tow(50.0, R_EMPTY)),
        approach_20n_full=tow(20.0, R_FULL),
        k_n_per_a_full=round(k_full, 2), k_n_per_a_empty=round(k_empty, 2), offset_n=-1.5,
        line_at_shear_pin_n=dict(full=round(lim * ETA_MESH / (RATIO * R_FULL) / GAIN_ROLLER, 1),
                                 empty=round(lim * ETA_MESH / (RATIO * R_EMPTY) / GAIN_ROLLER, 1)),
        path_gain_tow=round(GAIN_ROLLER, 3), drive_efficiency=round(ETA_MESH, 3),
        law="T_dart = k_n_per_a_full x (r_full / r_pack) x (I - I_free) + offset_n",
        note=f"motor guess: wheel {MOTOR['stall_nm']:g} N m and {MOTOR['stall_a']:g} A when held, {MOTOR['free_a']:g} A free; the gears to the "
             f"main shaft give {GAIN_MAIN:.2f} x the wheel's torque; winch drive {ETA_MESH:.3f}, drum {RATIO:g} x the main shaft; the "
             f"line over the sled's nose {GAIN_ROLLER:.2f}. Calibrate with the luggage scale")
    # the tow pushes the carriage back: T (drum side of the nose) less the dart side's part along the rail
    push, pivot_h, pre2 = [], 0.315, c2["preload_n"]

    def bend(d):
        return PITCH + math.degrees(math.atan2(pivot_h + 0.25, d))
    for dist in (0.5, 1.0, 1.5, 2.0, 3.0, 4.5):
        a_ = bend(dist)
        one = GAIN_ROLLER - math.cos(math.radians(a_))
        push.append(dict(dart_m=dist, bend_deg=round(a_, 1), push_n_at_50n=round(50.0 * one, 1), push_n_at_40n=round(40.0 * one, 1),
                         t_max_on_stop_n=round(pre2 / one, 1), t_max_with_margin_n=round(0.9 * pre2 / one, 1)))

    def d_cap(T, margin=0.9, pre2=pre2):
        lo, hi = 0.05, 20.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if margin * pre2 / (GAIN_ROLLER - math.cos(math.radians(bend(mid)))) < T:
                lo = mid
            else:
                hi = mid
        return hi
    # the snatch the two-stage fire avoids
    slack_mm = (FULL_DEG - COCK_STOP_DEG) * MM_PER_DEG
    e_ = lambda x0, x1: 3 * (SPRING_F0 + SPRING_K * (SPRING_PRE + 240.9 - 0.5 * (x0 + x1))) * (x1 - x0) / 1000.0
    v_t = v34 * math.sqrt(e_(0.0, slack_mm) / e_(0.0, 240.9))
    mc = DART_KG + p.launch["carriage_mass"]
    v_pk = v_t * math.sqrt(3000.0 / 0.35 * m_eff * mc / (m_eff + mc))
    snatch = dict(slack_mm=round(slack_mm, 1), v_when_taut_mps=round(v_t, 2), peak_n=round(v_pk, 0), taut_peak_n=c3["peak_line_n"],
                  note="if the fire skipped the last take-up, the 7.8 mm drawn from the cock stop would hang loose and the free drum "
                       "would be jerked to the dart's speed (line EA 3 kN over 0.35 m)")
    st = strength(75.0)
    doc = dict(
        params="base/spec/params.py D51 (GRAPPSTAR_BUILD=D51), state D55", dart_kg=DART_KG, pitch_deg=PITCH, cad=CAD,
        motor=dict(measured=MOTOR["measured"], stall_nm=MOTOR["stall_nm"], gain_main=round(GAIN_MAIN, 3), stall_main_nm=round(STALL_MAIN, 2),
                   n0_main_rpm=round(N0_MAIN, 1), kt_main=round(KT, 3)),
        peel_n=round(pad_line_n(PAD_N) * GAIN_HUB, 2), pad_n=PAD_N, pads_n=pads, table=table,
        drag_n=[round(stroke_load(params(x), x)[0], 2) for x in pads],
        best={k_: dict(range_m=v_[0], pitch_deg=v_[1]) for k_, v_ in best.items()},
        at_34=dict(c3["at_34"], range_by_pad=dict(zip([str(x) for x in pads], next(r for r in table if r["pitch_deg"] == PITCH)["range_m"]))),
        spin_up=spin, n_springs=3, stop=c3["stop"], launch_accel=c3["launch_accel"], cock=c3["cock"], reel=reel, snatch_avoided=snatch,
        two_springs=dict(c2, table=table2), one_spring=c1, strength=st,
        tow_push=dict(preload_n=c3["preload_n"], preload_used_n=pre2, rows=push,
                      cap_distance_m={"40": round(d_cap(40.0, pre2=c3["preload_n"]), 2), "50": round(d_cap(50.0, pre2=c3["preload_n"]), 2)},
                      cap_distance_two_springs_m={"30": round(d_cap(30.0), 2), "35": round(d_cap(35.0), 2)},
                      note="push on the carriage along the rail = T (gain - cos a), a = the line's bend over the sled's nose; rows: "
                           "worked out with TWO springs holding the carriage home; cap_distance_m: with all three"))
    json.dump(doc, open(os.path.join(a.out, "d51_physics.json"), "w"), indent=1)
    L = []
    A = L.append
    A("Range, motor and strength note of the base (physics, base/physics/d51.py), state D55")
    A("")
    A(f"Dart KEDGE v37, {DART_KG * 1000:.1f} g. Moving parts of the launcher {CAD['carriage_kg'] * 1000:.0f} g, drum {CAD['drum_kg'] * 1000:.0f} g (all from the CAD).")
    A("")
    A("| Springs | energy (J) | speed (m/s) | range (m) | flight (s) | highest point (m) | same speed by hand formula |")
    A("|---|---|---|---|---|---|---|")
    for c in (c3, c2, c1):
        q = c["at_34"]
        A(f"| {c['n_springs']} | {q['energy_j']} | {q['v_muzzle']:.2f} | {q['range_m']:.2f} | {q['t_flight_s']:.2f} | {q['apex_m']:.2f} | {q['hand_check']['v_mps']} |")
    A("")
    A(f"Rail at {PITCH:g} deg, level ground, measured from under the main shaft. The finger on the drum pushes with {PAD_N:g} N, which is "
      f"{doc['drag_n'][pads.index(PAD_N)]:.2f} N of drag on the line. More or less push (three springs, {PITCH:g} deg):")
    r_ = next(r for r in table if r["pitch_deg"] == PITCH)
    A("; ".join(f"{x:g} N: {r_['range_m'][k]:.2f} m, {r_['overrun_m'][k]:.2f} m of loose line after landing" for k, x in enumerate(pads)) + ".")
    A("")
    for c in (c3, c2):
        k = c["cock"]
        A(f"Cocking {c['n_springs']} springs: {k['torque_nm_full']} N m at the main shaft, {k['wheel_nm_full']} N m at the motor's white wheel ({k['wheel_nm_full_dry']} "
          f"without grease): {100 * k['share_of_stall']:.0f} percent of the guessed {MOTOR['stall_nm']:g} N m, about {k['current_a_full']} A (trip {TRIP_COCK_A:g} A). "
          f"The filament pins break at {k['shear_pin_nm']} N m at the main shaft ({k['pin_margin_full']} times).")
        q = c["stop"]
        A(f"Stopping the carriage, {c['n_springs']} springs: {q['demand_j']} J into the two TPU bumpers: {q['soft_tpu']['travel_mm']} mm and {q['soft_tpu']['peak_n']:.0f} N if the TPU is soft, "
          f"{q['hard_tpu']['travel_mm']} mm and {q['hard_tpu']['peak_n']:.0f} N if hard (40 mm is all there is).")
    A(f"The dart is pushed with up to {c3['launch_accel']['a_peak_g']} g ({c3['launch_accel']['t_stroke_ms']} ms stroke). The line is taut at the shot and pulls the drum round with "
      f"at most {c3['peak_line_n']} N.")
    A("")
    A(f"Winch: line {reel['line_speed_mps_free']['empty'] * 100:.1f} to {reel['line_speed_mps_free']['full'] * 100:.1f} cm/s at free speed. A 50 N tow needs {reel['tow_50n']['full']['wheel_nm']} N m at the "
      f"white wheel ({reel['tow_50n']['full']['current_a']} A) with a full drum. The most the drive can pull before the pins break or the motor stops: "
      f"{reel['line_at_shear_pin_n']['full']:.0f} N (full drum) to {reel['line_at_shear_pin_n']['empty']:.0f} N (empty).")
    A(f"Tension law for the firmware: T_dart = {k_full:.1f} x ({R_FULL * 1000:g} / r_pack) x (I - I_free) - 1.5 N (from the motor guess: calibrate with the luggage scale).")
    A(f"A strong pull with the dart close and low pushes the carriage back off its place: keep it under 40 N inside {d_cap(40.0, pre2=c3['preload_n']):.1f} m and under 50 N inside {d_cap(50.0, pre2=c3['preload_n']):.1f} m (three springs). With two springs: under 30 N inside {d_cap(30.0):.1f} m and under 35 N inside {d_cap(35.0):.1f} m.")
    A("")
    A("Strength of the winch (allowed: PPA-CF 80 MPa along the layers, 30 across, gear teeth 25; PLA 40 and 15, gear teeth 15, once 40):")
    for nm, c in (("50 N tow and half as much again", st["tow_75n"]), ("the pins break", st["pin_slip"])):
        A(f"- {nm}: drum torque {c['drum_torque_nm']} N m (line {c['line_n_full']:.0f} N, full drum). Dogs {c['dogs']['bend_mpa']} MPa (factor {c['dogs']['sf']}), screw "
          f"{c['screw']['flank_mpa']} MPa ({c['screw']['sf']}), shaft {c['shaft']['von_mises_mpa']} MPa ({c['shaft']['sf']}), its thinner six sided end {c['shaft']['hex_torsion_mpa']} MPa ({c['shaft']['hex_sf']}), 20 teeth gear {c['gears']['drum_gear_20t']['lewis_mpa']} MPa "
          f"({c['gears']['drum_gear_20t']['sf']}), row of 26 teeth {c['gears']['row_26t']['lewis_mpa']} MPa ({c['gears']['row_26t']['sf']}), 30 teeth ring {c['gears']['bus_30t']['lewis_mpa']} MPa ({c['gears']['bus_30t']['sf']}), post of a gear of the row {c['idler_pin']['bend_mpa']} MPa ({c['idler_pin']['sf']}).")
    A(f"- Launch sleeve's hex cup when the pins break: {st['sleeve_hex']['contact_mpa']} MPa. Winch frame: its two screws pull with {st['tow_75n']['frame']['screw_n']:.0f} N each at the tow, {st['pin_slip']['frame']['screw_n']:.0f} N when the pins break "
      f"(an M3 insert holds about 600 N or more in PLA); its walls {st['pin_slip']['frame']['wall_mpa']} MPa.")
    open(os.path.join(a.out, "RANGE_NOTE.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
