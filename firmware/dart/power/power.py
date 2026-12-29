#!/usr/bin/env python3
"""Supply sums of the black dart: cells, contacts, wires, 5 V converter, small computer, motors.

    python3 power.py            print the tables
    python3 power.py --write    put them into POWER.md (between the marks)
    python3 power.py --check    sums make sense, and POWER.md holds these tables (exit code 1 if not)

Nothing here was measured on the dart, except the motor currents (MEASURED on the bench at 8 V, kedge/CLAUDE.md part 2).
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WIRES = os.path.join(HERE, "..", "..", "..", "kedge", "pack_v39", "wire_cut_list.csv")

# ---- MEASURED (bench, 8.0 V)
STALL = {"pods": 0.18, "leg": 0.18, "drills": 0.70}        # A, a standing motor behaves like a resistor
WORK = {"pods": 0.18, "leg": 0.16, "drills": 0.42}         # A while working hard (the drills in loam: CALCULATED earlier, loadMa)
HIGH = 1.7 / (1.06 * 8.4 / 8.0)                            # the high end of "all at once 1.1 to 1.7 A at 8.4 V"
# ---- DATA SHEETS (links in POWER.md)
R_SWITCH = 0.150; T_OFF = 100e-9; UVLO = 2.6               # MP1584: switch, shortest off time, stops below
T_SOFT = 1.5e-3; I_LIMIT = 4.0                             # MP1584: soft start, lowest current limit
V_RESET = 2.44                                             # ESP32-S3 brownout, level 7
V_SENSOR = 3.0                                             # INA219 lowest supply
SHUNT = 0.100                                              # INA219 board, marked R100
OHM_M = {22: 0.0530, 24: 0.0842, 26: 0.1339, 28: 0.2129}   # copper, ohm per metre
# ---- GUESSED
R_CELL = 0.10                                              # one cell with its own button and base, warm (15 to 120 milliohm in the sources)
R_BMS = 0.05; R_CONTACT = 0.02; N_CONTACT = 5              # good contacts: spring, strip (2 sides), plate, plug (2 pins as one)
F_SW = 1.0e6; R_COIL = 0.05; V_DIODE = 0.35                # switching speed and coil of the small 5 V board; one Schottky
EFF5 = 0.85; EFF3 = 0.90; R3 = 0.15                        # converter 5 V, converter 3.3 V on the XIAO, its switch and coil
I_VIDEO = 0.30; P_XIAO = 0.55; P_XIAO_PEAK = 1.30          # video transmitter + camera (A); XIAO + sensors (W): mean, and a WiFi burst (340 mA at 3.3 V)
R_CAP = 0.08                                               # the capacitor's own resistance
MAH = 700 * 0.90                                           # HIBATT 700 to 800 mAh, 90 % usable (dart_anchor.py)
# rest voltage of ONE cell against the charge left (typical 18350 of this kind; the curve of these cells is not known)
OCV = ((0.00, 3.00), (0.03, 3.20), (0.05, 3.30), (0.10, 3.45), (0.20, 3.55), (0.35, 3.65), (0.50, 3.75), (0.75, 3.95), (1.00, 4.18))
PACK = {"full": 8.4, "half": 7.5, "nearly empty": 6.6}


def wires():
    r = {}
    for row in csv.DictReader(open(WIRES)):
        g = int(re.match(r"(\d+)", row["gauge"]).group(1))
        r[int(row["#"])] = float(row["cut length mm"]) / 1000 * OHM_M[g]
    return r


W = wires()
R_IN = W[1] + W[3] + W[7] + W[8] + W[12]                   # cells to the converter and back, all current
R_MOT = W[9] + SHUNT + W[10] + W[13]                       # converter pads to the first driver and back, motors only
R_XIAO = W[15] + W[16] + W[17]
R_GOOD = 2 * R_CELL + R_BMS + N_CONTACT * R_CONTACT


def solve(ocv, amps, worn=0.0, worn_mot=0.0, worn_xiao=0.0, video=True, peak=True, high=1.0):
    """amps: motor amps at 8.0 V together. Returns a dict, or None if the voltage falls together (no steady point)."""
    r_src = R_GOOD + R_IN + worn
    g = amps * high / 8.0                                  # motors as a resistor (1 / ohm), driver and leads inside
    p = P_XIAO_PEAK if peak else P_XIAO

    def at(v):                                             # v = converter input; returns the current drawn there + details
        i_m = v * g / (1 + g * (R_MOT + worn_mot))
        dmax = 1 - T_OFF * F_SW
        i5 = (I_VIDEO if video else 0) + p / 4.3
        for _ in range(30):
            v5 = min(5.04, dmax * v - i5 * (R_SWITCH + R_COIL) - 0.04)
            ix = p / max(v5 - V_DIODE, 0.5)
            i5 = (I_VIDEO if video else 0) + ix
        vx = v5 - V_DIODE - ix * (R_XIAO + worn_xiao)      # at the XIAO's 5V pin
        v3 = min(3.3, vx - V_DIODE - ix * R3)              # behind the XIAO's own diode and its 3.3 V converter
        return i_m, 5.04 * i5 / EFF5 / v if v5 >= 5.039 else i5 * v5 / EFF5 / v, v5, vx, v3

    v = ocv
    while v > UVLO:                                        # from above: the highest steady point is the real one
        i_m, i_c, v5, vx, v3 = at(v)
        if ocv - r_src * (i_m + i_c) >= v:
            return dict(vin=v, i_motor=i_m, i_all=i_m + i_c, v5=v5, vx=vx, v3=v3, rail=v - i_m * (W[9] + SHUNT + worn_mot),
                        drop=v5 < 5.0, sensor=v3 < V_SENSOR, reset=v3 < V_RESET)
        v -= 0.002
    return None


def word(s):
    if s is None or s["reset"]: return "RESTART"
    if s["sensor"]: return "sensors stop"
    if s["v3"] < 3.29: return "runs, 3.3 V sags"
    return "runs"


def table_stall():
    L = ["| Cells | Motors standing | Worn clip | Voltage at the converter | 5 V rail | XIAO 5V pin | Computer | Page shows: rail, current | Program |", "|---|---|---|---|---|---|---|---|---|"]
    sets = (("one (pods)", 0.18, 1.0), ("pods + drills", 0.88, 1.0), ("all four", 1.06, 1.0), ("all four, high end", 1.06, HIGH))
    for c, v in PACK.items():
        for n, a, h in sets:
            for w in (0.0, 0.5):
                s = solve(v, a, w, high=h)
                if s is None: L.append(f"| {c} {v:.1f} V | {n} | {w:.1f} ohm | falls together | | | RESTART | | |"); continue
                L.append(f"| {c} {v:.1f} V | {n} | {w:.1f} ohm | {s['vin']:.2f} V | {s['v5']:.2f} V{' (drops out)' if s['drop'] else ''} | {s['vx']:.2f} V | {word(s)} | {s['rail']:.2f} V, {s['i_motor']*1000:.0f} mA | {'LOW_RAIL after 0.5 s' if s['rail'] < 5.6 else 'goes on'} |")
    return L


def limit(ocv, amps, bad, **k):
    r = 0.0
    while r < 200:
        if bad(solve(ocv, amps, **{k["place"]: r})): return r
        r += 0.01 if r < 5 else 0.1
    return None


def table_contact():
    low = lambda s: s is None or s["rail"] < 5.6
    rst = lambda s: s is None or s["reset"]
    f = lambda x: "never" if x is None else f"{x:.1f} ohm" if x >= 0.05 else "already without"
    L = ["| One weak contact | Cells | Anchor stops with LOW_RAIL from | Computer restarts from |", "|---|---|---|---|"]
    for name, place in (("in the battery line: spring, strip, plate, ON plug, wires 1, 3, 7, 8, 12", "worn"), ("in the motor line: wires 9, 10", "worn_mot"), ("in the computer line: wires 15, 16, 17", "worn_xiao")):
        for c, v in PACK.items():
            L.append(f"| {name} | {c} {v:.1f} V | {f(limit(v, 0.60, low, place=place))} | {f(limit(v, 0.60, rst, place=place))} |")
    return L


def ride(cap, gap, p, video=True):
    """a battery contact opens for gap seconds; returns (lowest 3.3 V rail, highest current out of the 5 V board).
    The capacitor feeds the XIAO alone (the diode stands before it). The 5 V board stops at once and starts again softly."""
    dt = 1e-5; vc = 5.04 - V_DIODE - p / 4.7 * R_XIAO; t = 0.0; low = 9.0; top = 0.0
    while t < gap + 0.006:
        ref = 5.04 * min(1.0, max(0.0, t - gap) / T_SOFT)
        i_in = min(max(0.0, (ref - V_DIODE - vc) / (R_XIAO + R_CAP)), I_LIMIT - (I_VIDEO if video else 0))
        ix = p / max(vc - V_DIODE, 0.5); vc += (i_in - ix) * dt / cap
        low = min(low, min(3.3, vc - V_DIODE - ix * R3)); top = max(top, i_in + (I_VIDEO if video and ref > 0 else 0)); t += dt
        if low < V_RESET: return low, top
    return low, top


def bridged(cap, p):
    lo, hi = 0.0, 0.2
    if ride(cap, 0.0, p)[0] < V_RESET: return 0.0
    while hi - lo > 5e-5:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ride(cap, m, p)[0] >= V_RESET else (lo, m)
    return lo


def table_gap():
    L = ["| Capacitor | Gap it bridges, quiet | Gap it bridges, the WiFi sending all the time | Highest current when the 5 V board starts from empty |", "|---|---|---|---|"]
    for c, n in ((470e-6, "470 uF"), (1000e-6, "1000 uF"), (2000e-6, "two of 1000 uF (no room)")):
        L.append(f"| {n} | {bridged(c, P_XIAO)*1000:.0f} ms | {bridged(c, P_XIAO_PEAK)*1000:.0f} ms | {start(c):.1f} A |")
    return L + ["| none | 0 ms | 0 ms | small |"]


def start(cap):
    """the ON plug goes in, capacitor empty: highest current out of the 5 V board (soft start, then its own limit)"""
    vc = t = top = 0.0
    while t < 0.01:
        i = min(max(0.0, (5.04 * min(1.0, t / T_SOFT) - V_DIODE - vc) / (R_XIAO + R_CAP)), I_LIMIT - I_VIDEO)
        vc += (i - (P_XIAO / vc if vc > 3 else 0)) * 1e-6 / cap; top = max(top, i + I_VIDEO); t += 1e-6
    return top


def left(v):                                               # share of the charge left at a rest voltage of the pair
    c = v / 2
    for (q0, a), (q1, b) in zip(OCV, OCV[1:]):
        if c <= b: return max(0.0, q0 + (q1 - q0) * (c - a) / (b - a))
    return 1.0


def volts(q):
    for (q0, a), (q1, b) in zip(OCV, OCV[1:]):
        if q <= q1: return 2 * (a + (b - a) * (q - q0) / (q1 - q0))
    return 2 * OCV[-1][1]


def motors_mah(anchor_s, drill_s, flips):
    turn = flips * 2 * 10 * WORK["leg"]                    # leg over and back, 10 s each way
    anchor = anchor_s * (WORK["pods"] + WORK["drills"]) + drill_s * WORK["drills"]
    return (turn + anchor) / 3.6, (anchor * 1.3) / 3.6     # release 1.3 times the anchor, as dart_anchor.py


I_VID = solve(7.4, 0, peak=False)["i_all"]; I_NOVID = solve(7.4, 0, peak=False, video=False)["i_all"]
KINDS = (("easy: loose soil, lands right way up", 10, 10, 0), ("usual: one turn over, 45 s", 45, 15, 1), ("hard: firm loam, 90 s, two turns", 90, 25, 2))


def table_landings():
    L = ["| Landing | Motors: anchor | Motors: letting go | Video and WiFi, 10 minutes | One landing | Landings from one charge | Without video |", "|---|---|---|---|---|---|---|"]
    for n, a, d, f in KINDS:
        x, y = motors_mah(a, d, f); vid = I_VID * 600 / 3.6; nov = I_NOVID * 600 / 3.6
        L.append(f"| {n} | {x:.0f} mAh | {y:.0f} mAh | {vid:.0f} mAh | {x+y+vid:.0f} mAh | {int(MAH/(x+y+vid))} | {int(MAH/(x+y+nov))} |")
    return L


def need(kind, minutes):
    _, a, d, f = KINDS[kind]; x, y = motors_mah(a, d, f)
    return x + y + I_VID * minutes * 60 / 3.6


def table_refuse():
    sag = I_VID * (R_GOOD + R_IN)
    L = ["| Page shows, at rest | Real rest voltage | Charge left | Hard landing: anchor and let go, 10 min video | Program now |", "|---|---|---|---|---|"]
    now = {6.4: "/auto refused", 6.6: "/auto refused under this", 6.8: "says battery low, video off under this", 7.0: "/arm with anchor on landing refused under this", 7.2: "goes on; paper says charge", 7.4: "goes on"}
    for v, t in now.items():
        m = left(v + sag) * MAH; n = need(2, 10)
        L.append(f"| {v:.1f} V | {v+sag:.2f} V | {m:.0f} mAh ({left(v+sag)*100:.0f} %) | needs {n:.0f} mAh: {'enough' if m >= 1.25*n else 'just' if m >= n else 'NOT enough'} | {t} |")
    return L


def table_plug():
    L = ["| Whole battery line | Page lower than the meter said before the plug went in | The same, camera and video not wired |", "|---|---|---|"]
    for n, w in (("good (0.37 ohm)", 0), ("worn clip 0.5 ohm more", 0.5), ("worn clip 1.0 ohm more", 1.0)):
        a, b = (8.2 - solve(8.2, 0, w, peak=False, video=x)["rail"] for x in (True, False))
        L.append(f"| {n} | {a:.2f} V | {b:.2f} V |")
    return L


def blocks():
    return dict(plug=table_plug(), stall=table_stall(), contact=table_contact(), gap=table_gap(), landings=table_landings(), refuse=table_refuse())


def fill(text):
    for k, L in blocks().items():
        text, n = re.subn(rf"(<!-- {k} -->\n).*?(<!-- end -->)", lambda m: m[1] + "\n".join(L) + "\n" + m[2], text, flags=re.S)
        if n != 1: sys.exit("mark missing in POWER.md: " + k)
    return text


def check():
    ok = lambda c, m: c or sys.exit("FAILED: " + m)
    a = solve(8.4, 0, peak=False); ok(abs(a["v5"] - 5.04) < 1e-6 and a["v3"] == 3.3 and a["i_motor"] == 0, "quiet dart, full cells")
    ok(abs(8.4 - a["i_all"] * (R_GOOD + R_IN) - a["vin"]) < 0.005, "Ohm's law at the battery")
    for v in PACK.values():
        q = [solve(v, i, w) for i in (0.18, 1.06) for w in (0, 0.5)]
        ok(q[0]["vin"] > q[1]["vin"] and q[0]["vin"] > q[2]["vin"], "more ohms or more motors: less voltage")
    ok(solve(3.0, 1.06, 0.5) is None or solve(3.0, 1.06, 0.5)["reset"], "3 V cannot run the computer")
    ok(all(abs(left(volts(q)) - q) < 1e-9 for q in (0.02, 0.1, 0.4, 0.9)), "charge curve there and back")
    p = os.path.join(HERE, "POWER.md"); t = open(p).read(); ok(fill(t) == t, "POWER.md is older than power.py: run --write")
    print("all sums and tables agree")


if __name__ == "__main__":
    if "--write" in sys.argv:
        p = os.path.join(HERE, "POWER.md"); t = fill(open(p).read()); open(p, "w").write(t)
    elif "--check" in sys.argv: check()
    else:
        print(f"wires {R_IN:.3f} ohm, motor line {R_MOT:.3f}, good battery line {R_GOOD+R_IN:.2f}; quiet current {I_VID*1000:.0f} mA with video, {I_NOVID*1000:.0f} without")
        for k, L in blocks().items(): print("\n" + k); print("\n".join(L))
