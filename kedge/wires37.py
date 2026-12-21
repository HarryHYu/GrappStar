"""KEDGE v37 harness: firmware v4 pin map (firmware/dart/WIRING.md), 48 wires on the v37 routes, cut list CSV + JSON.
  python3 wires37.py OUT PACK
Passages (frame build): deck 2's edges (|y| 6.4..8.0 beside the drivers and the XIAO, z 8.9..13) for the logic harness; three wire
windows in deck 2 (|y| 8.7, inside the ledges) and three slot pairs in deck 1 to go between the decks; the RIGHT corridor beside the
cells (|y| 9.4..11.1, z -9..-2, through both bulkheads' wire windows) for the power run to the tail sockets (the BMS fills the left
corridor along cell 1); the drill leads out of the two rail lead slots at x 60.6..63.2, z 14..15.4 (round 3). Length rule as v29 / v35: Manhattan
length x 1.15 + 30 mm, rounded up to 5 mm.
v36 change: the CAPACITOR moves to the XIAO side of the Schottky (between the diode's cathode / the XIAO 5V pad and XIAO GND), wires 47-48.
v37 changes: the JST headers sit in press pockets on the bay floor (x 150.25.., below the line screw's bosses), the capacitor in a cup at
x 143.5; the BMS 3.4 mm aft; the leg N20 leads leave the back of the holder's slot and the deploy N20 leads go forward under its
cradle's front wall, both up the lead passage behind the holder (|y| < 1.5) and across into the right channel (|y| 9.0..11.15,
above the belly hooks: in v36 these leads crossed the belly cover's hook path). Round 3: the drill leads run forward on deck 2, back
aft beside the boards (the SERVICE LOOP, about 35 mm, inside the bay: a pod comes off without cutting) and forward again, up past the
lid's notch and out of the rail's lead slot, then over the arm's shoulder into its lead hole and down to the motor's terminals."""
import json, math, csv, sys, os
import numpy as np
OUT, PK = sys.argv[1], sys.argv[2]; os.makedirs(PK, exist_ok=True)
P = json.load(open(f"{OUT}/parts.json"))["P"]
X = {k: np.array(v, float) for k, v in dict(
    xiao=(143.0, 0, 10.0), xiao_5v=(135.0, 5.0, 10.0), drv1=(93.2, 0, 9.5), drv2=(114.7, 0, 9.5), ina=(115.9, 0, 4.0), bno=(131.0, 0, 4.0),
    mp=(70.7, 0, 10.0), vtx=(61.0, 0, 4.0), vtx_r=(100.0, 0, 4.0), bms_f=(66.9, 10.85, -4.0), bms_r=(106.9, 10.85, -4.0), cam=(20.0, 0, -2.4),
    sprg=(58.8, 4.0, -9.2), plate=(137.0, 4.0, -9.2), mid=(99.2, 0, -0.4), mid_s=(99.2, 9.0, -1.0),
    win_fL=(57.6, 10.3, -5.0), win_fR=(57.6, -10.3, -5.0), win_rL=(138.2, 10.3, -5.0), win_rR=(138.2, -10.3, -5.0),
    corR_f=(62.0, -10.3, -5.0), corR_r=(136.0, -10.3, -5.0), sockL=(150.2, 4.3, -13.5), sockR=(150.2, -4.3, -12.25), cap=(143.5, 0, -2.0),
    d1f_R=(67.5, -8.1, 0.8), d1r_R=(133.7, -8.1, 0.8), d1t_L=(143.5, 8.1, 0.8), d1t_R=(143.5, -8.1, 0.8),
    d2f_L=(67.0, 8.7, 8.3), d2f_R=(67.0, -8.7, 8.3), d2m_R=(103.0, -8.7, 8.3), d2r_L=(129.0, 8.7, 8.3), d2r_R=(129.0, -8.7, 8.3),
    edge_fL=(60.0, 7.2, 10.5), edge_fR=(60.0, -7.2, 10.5), over_bh_L=(57.5, 8.5, 4.0), over_bh_R=(57.5, -8.5, 4.0),
    chan_R=(41.0, -10.0, -6.0), pass_x=(41.0, 0.0, -10.5), pass_dn=(41.0, 0.0, -17.0), deploy_tabs=(50.0, 0, -17.5), carrier_slot=(37.0, 0.0, -14.6), leg_tabs=(33.0, 0, -12.5),
    side_fb_R=(40.0, -10.0, -8.0), run_L=(84.2, 7.65, 9.75), run_R=(84.2, -7.65, 9.75), loopa_L=(100.0, 9.85, 11.3), loopa_R=(100.0, -9.85, 11.3),
    loopb_L=(63.6, 9.85, 12.45), loopb_R=(63.6, -9.85, 12.45), slot_L=(61.9, 12.1, 14.7), slot_R=(61.9, -12.1, 14.7),
    armx_L=(56.2, 18.0, 17.5), armx_R=(56.2, -18.0, 17.5), term_L=(60.5, 19.5, 10.7), term_R=(60.5, -19.5, 10.7)).items()}
def L(names, extra=0):
    pts = [X[n] for n in names]; d = sum(np.abs(pts[i + 1] - pts[i]).sum() for i in range(len(pts) - 1))
    return int(math.ceil((d * 1.15 + 30 + extra) / 5.0) * 5)
W = []
def w(fr, to, col, g, names, note="", extra=0):
    W.append(dict(n=len(W) + 1, fr=fr, to=to, col=col, g=g, len=L(names, extra), note=note, route=list(names)))
LOG_F = ["edge_fR", "over_bh_R"]                    # deck 2's right edge forward, over the front bulkhead
w("Front spring (B-, cell 1 base)", "BMS B-", "black", "22 AWG", ["sprg", "win_fL", "bms_f"], "solder to the spring tab before the cells go in; out the front bulkhead's left window to the BMS's front end")
w("BM strip tab (between the cells)", "BMS BM", "white", "26 AWG", ["mid", "mid_s", "bms_r"], "solder before the cells go in; the tab sits 0.4 under the cell tops")
w("Rear plate (B+, cell 2 button)", "BMS B+", "red", "22 AWG", ["plate", "win_rL", "bms_r"], "out the rear bulkhead's left window, forward beside cell 2")
for i, (pin, col) in enumerate((("B-", "black"), ("BM", "white"), ("B+", "red"))):
    w("BMS " + pin, "Charge socket pin %d (JST-XH 3-pin, right, tail face)" % (i + 1), col, "26 AWG", ["bms_r", "win_rL", "sockR"], "balance charge; behind the rear bulkhead to the right header" if i == 0 else "")
w("BMS P+", "Power loop socket pin 1 (JST-XH 2-pin, left, tail face)", "red", "22 AWG", ["bms_r", "win_rL", "sockL"], "the shorting plug is the ON switch")
w("Power loop socket pin 2", "INA219 VIN+", "red", "22 AWG", ["sockL", "d1t_L", "ina"], "up through deck 1's tail slot")
w("INA219 VIN+ (same pad)", "MP1584 IN+", "red", "22 AWG", ["ina", "d2m_R", "mp"], "buck taps before the shunt")
w("INA219 VIN-", "DRV#1 VM", "red", "22 AWG", ["ina", "d2m_R", "drv1"], "motor rail 6.0 to 8.4 V")
w("DRV#1 VM", "DRV#2 VM", "red", "22 AWG", ["drv1", "drv2"], "deck 2 neighbours")
w("BMS P-", "MP1584 IN-", "black", "22 AWG", ["bms_f", "d1f_R", "d2f_R", "mp"], "main ground")
w("MP1584 IN- (same pad)", "DRV#1 GND", "black", "22 AWG", ["mp", "drv1"], "")
w("DRV#1 GND", "DRV#2 GND", "black", "22 AWG", ["drv1", "drv2"], "")
w("MP1584 OUT+ (5.04 V)", "Schottky anode (diode stripe toward the XIAO)", "orange", "24 AWG", ["mp", "xiao_5v"], "set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink, at the XIAO end")
w("Schottky cathode (stripe)", "XIAO 5V", "orange", "24 AWG", ["xiao_5v", "xiao_5v"], "keep it short: the diode sits on the XIAO's 5V pad")
w("MP1584 OUT-", "XIAO GND", "black", "24 AWG", ["mp", "xiao_5v"], "")
w("MP1584 OUT+", "VTX 5V in", "orange", "26 AWG", ["mp", "d2f_L", "vtx"], "down through deck 2's front window")
w("MP1584 OUT-", "VTX GND", "black", "26 AWG", ["mp", "d2f_L", "vtx"], "")
for nm, col, fr in (("Camera + (red)", "orange", "VTX 5V in (same pad)"), ("Camera - (black)", "black", "VTX GND (same pad)"), ("VTX video in", "yellow", "Camera video (yellow)")):
    w(fr, nm, col, "28 AWG", ["vtx", "win_fR", "side_fb_R", "cam"], "optional for the MVP: fit the camera, do not wire it yet; forward through the front bulkhead's right window, beside the carrier, through the camera hole" if col == "orange" else "")
w("XIAO 3V3", "DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN)", "red/white", "28 AWG", ["xiao", "drv1"], "wakes the driver; meter check first (WIRING.md step B6)")
w("DRV#1 SLP", "DRV#2 SLP", "red/white", "28 AWG", ["drv1", "drv2"], "")
w("XIAO 3V3", "INA219 VCC", "red/white", "28 AWG", ["xiao", "d2r_L", "ina"], "")
w("INA219 VCC", "BNO085 VIN", "red/white", "28 AWG", ["ina", "bno"], "deck 1 neighbours")
w("XIAO GND", "INA219 GND", "black", "28 AWG", ["xiao", "d2r_L", "ina"], "")
w("INA219 GND", "BNO085 GND", "black", "28 AWG", ["ina", "bno"], "")
w("XIAO D4", "INA219 SDA", "blue", "28 AWG", ["xiao", "d2r_L", "ina"], "I2C SDA")
w("INA219 SDA", "BNO085 SDA", "blue", "28 AWG", ["ina", "bno"], "")
w("XIAO D5", "INA219 SCL", "green", "28 AWG", ["xiao", "d2r_L", "ina"], "I2C SCL")
w("INA219 SCL", "BNO085 SCL", "green", "28 AWG", ["ina", "bno"], "")
for pin, to, col, what in (("D0", "DRV#1 AIN1", "purple", "deploy"), ("D1", "DRV#1 AIN2", "grey", "deploy"), ("D2", "DRV#1 BIN1", "purple", "righting leg"), ("D3", "DRV#1 BIN2", "grey", "righting leg")):
    w("XIAO " + pin, to, col, "28 AWG", ["xiao", "drv1"], what + " (along deck 2's left edge)")
for pin, to, col in (("D8", "DRV#2 AIN1 (only AIN1: NO bridge to BIN1)", "purple"), ("D9", "DRV#2 AIN2 (only AIN2: NO bridge to BIN2)", "grey")):
    w("XIAO " + pin, to, col, "28 AWG", ["xiao", "drv2"], "drills")
w("DRV#1 AOUT1", "Deploy N20 + (red)", "red", "26 AWG", ["drv1"] + LOG_F + ["chan_R", "pass_x", "pass_dn", "deploy_tabs"], "v37: over the front bulkhead, down the right channel, across and down the lead passage behind the holder, forward under the cradle's front wall to the end-cap tabs (never across the belly hooks)")
w("DRV#1 AOUT2", "Deploy N20 - (black)", "black", "26 AWG", ["drv1"] + LOG_F + ["chan_R", "pass_x", "pass_dn", "deploy_tabs"], "")
w("DRV#1 BOUT1", "Leg N20 + (red)", "red", "26 AWG", ["drv1"] + LOG_F + ["chan_R", "pass_x", "carrier_slot", "leg_tabs"], "v37: down the right channel, across and down the lead passage, in at the back of the holder's slot to the end-cap tabs (solder before the holder goes in; 40 mm slack)", extra=40)
w("DRV#1 BOUT2", "Leg N20 - (black)", "black", "26 AWG", ["drv1"] + LOG_F + ["chan_R", "pass_x", "carrier_slot", "leg_tabs"], "", extra=40)
pod = 5                                     # round 3: the service loop is in the route (run_ -> loopa_ -> loopb_); 5 mm of slack outside
w("DRV#2 AOUT1", "Drill motor RIGHT + (red)", "red", "26 AWG", ["drv2", "run_R", "loopa_R", "loopb_R", "slot_R", "armx_R", "term_R"], "deck 2's right edge forward, a service loop aft beside the boards (35 mm), out of the right rail's lead slot (x 60.6..63.2, z 14..15.4), into the arm's lead hole on the shoulder's top (silicone wire)", extra=pod)
w("DRV#2 AOUT2", "Drill motor RIGHT - (black)", "black", "26 AWG", ["drv2", "run_R", "loopa_R", "loopb_R", "slot_R", "armx_R", "term_R"], "", extra=pod)
w("DRV#2 AOUT1 (same pad as the RIGHT red)", "Drill motor LEFT - (black)  SWAPPED", "black", "26 AWG", ["drv2", "run_L", "loopa_L", "loopb_L", "slot_L", "armx_L", "term_L"], "reversed on purpose: the pair counter-rotates (left pod = left-hand auger, as v35)", extra=pod)
w("DRV#2 AOUT2 (same pad as the RIGHT black)", "Drill motor LEFT + (red)  SWAPPED", "red", "26 AWG", ["drv2", "run_L", "loopa_L", "loopb_L", "slot_L", "armx_L", "term_L"], "", extra=pod)
w("Capacitor + (long leg, 470 to 1000 uF)", "XIAO 5V (the Schottky's cathode side)", "orange", "24 AWG", ["cap", "d1t_R", "xiao_5v"], "v36: on the XIAO side of the Schottky, so it holds the XIAO up through a cell-contact bounce; the can stands in the tail bay")
w("Capacitor - (striped leg)", "XIAO GND", "black", "24 AWG", ["cap", "d1t_R", "xiao_5v"], "")
assert len(W) == 48, len(W)
with open(f"{PK}/wire_cut_list.csv", "w", newline="") as f:
    cw = csv.writer(f); cw.writerow(["#", "from", "to", "colour", "gauge", "cut length mm", "note", "route"])
    for r in W: cw.writerow([r["n"], r["fr"], r["to"], r["col"], r["g"], r["len"], r["note"], " > ".join(r["route"])])
json.dump(dict(wires=W, points={k: [round(float(t), 2) for t in v] for k, v in X.items()}), open(f"{PK}/wires.json", "w"), indent=1)
tot = {}
for r in W: tot[(r["g"], r["col"])] = tot.get((r["g"], r["col"]), 0) + r["len"]
print(len(W), "wires; total mm by gauge/colour:", {f"{g} {c}": v for (g, c), v in sorted(tot.items())})
