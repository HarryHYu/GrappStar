"""KEDGE v37 harness: firmware v4 pin map (firmware/dart/WIRING.md), 48 wires on the v37 routes, cut list CSV + JSON (47 of them are threaded
through the dart by wirepath37.py; number 16 is the diode's own lead at the XIAO's 5V pad).
  python3 wires37.py OUT PACK
Passages (frame build): deck 2's edges (|y| 6.4..8.0 beside the drivers and the XIAO, z 8.9..13) for the logic harness; three wire
windows in deck 2 (|y| 8.7, inside the ledges) and three slot pairs in deck 1 to go between the decks; the RIGHT corridor beside the
cells (|y| 9.4..11.1, z -9..-2, through both bulkheads' wire windows) for the power run to the tail sockets (the BMS fills the left
corridor along cell 1); the drill leads out of the two rail lead slots at x 60.45..61.45, z 13.5..15.9 (round 6); the capacitor's two wires come up behind both decks at the tail (round 7). Length rule as v29 / v35: Manhattan
length x 1.15 + 30 mm, rounded up to 5 mm.
v36 change: the CAPACITOR moves to the XIAO side of the Schottky (between the diode's cathode / the XIAO 5V pad and XIAO GND), wires 47-48.
v37 changes: the JST headers sit in pockets on the bay floor (x 150.., below the line's tie block), the capacitor in a cup at
x 143.5; the BMS 3.4 mm aft; the leg N20 leads leave the back of the holder's slot and the deploy N20 leads go forward under its
cradle's front wall, both up the lead passage behind the holder (|y| < 1.5) and across into the right channel (|y| 9.0..11.15,
above the belly hooks: in v36 these leads crossed the belly cover's hook path). Round 3: the drill leads run forward on deck 2, back
aft beside the boards (the SERVICE LOOP, about 35 mm, inside the bay: a pod comes off without cutting) and forward again, up past the
lid's notch and out of the rail's lead slot, then over the arm's shoulder into its lead hole and down to the motor's terminals.
Round 6: run it, then wirepath37.py (it threads every wire through the CAD), then this again: the cut lengths are then the measured ones."""
import json, math, csv, sys, os
import numpy as np
OUT, PK = sys.argv[1], sys.argv[2]; os.makedirs(PK, exist_ok=True)
P = json.load(open(f"{OUT}/parts.json"))["P"]
X = {k: np.array(v, float) for k, v in dict(
    xiao=(143.0, 0, 10.0), xiao_5v=(135.0, 5.0, 10.0), drv1=(93.2, 0, 9.5), drv2=(114.7, 0, 9.5), ina=(115.9, 0, 4.0), bno=(131.0, 0, 4.0),
    mp=(70.7, 0.5, 10.0), vtx=(61.0, 0, 4.0), vtx_r=(100.0, 0, 4.0), bms_f=(66.9, 10.85, -4.0), bms_r=(106.9, 10.85, -4.0), cam=(20.0, 0, -2.4),
    sprg=(58.8, 4.0, -9.2), plate=(137.0, 4.0, -9.2), mid=(99.2, 0, -0.4), mid_s=(99.2, 9.0, -1.0),
    win_fL=(57.6, 10.3, -5.0), win_fR=(57.6, -10.3, -5.0), win_rL=(138.2, 10.3, -5.0), win_rR=(138.2, -10.3, -5.0),
    corR_f=(62.0, -10.3, -5.0), corR_r=(136.0, -10.3, -5.0), sockL=(150.2, 4.3, -13.5), sockR=(150.2, -4.3, -12.25), cap=(143.5, 0, -2.0),
    win_dL=(97.6, 8.1, 4.8), win_dR=(97.6, -8.1, 4.8), d2r_L=(129.0, 8.1, 8.3), d2r_R=(129.0, -8.1, 8.3),   # round 5: the windows through both decks, and deck 2's rear pair
    edge_fL=(60.0, 7.2, 10.5), edge_fR=(60.0, -7.2, 10.5), over_bh_L=(57.5, 8.5, 4.0), over_bh_R=(57.5, -8.5, 4.0),
    chan_R=(41.0, -10.0, -6.0), pass_x=(41.0, 0.0, -10.5), pass_dn=(41.0, 0.0, -17.0), deploy_tabs=(50.0, 0, -17.5), carrier_slot=(37.0, 0.0, -14.6), leg_tabs=(33.0, 0, -12.5),
    side_fb_R=(40.0, -10.0, -8.0), run_L=(84.2, 7.65, 9.75), run_R=(84.2, -7.65, 9.75), loopa_L=(100.0, 9.85, 11.3), loopa_R=(100.0, -9.85, 11.3),
    loopb_L=(63.6, 9.85, 12.45), loopb_R=(63.6, -9.85, 12.45), tail_ch=(150.0, -9.6, -2.0), tail_up=(155.2, -8.6, 4.0), slot_L=(61.9, 12.1, 14.7), slot_R=(61.9, -12.1, 14.7),
    armx_L=(56.2, 18.0, 17.5), armx_R=(56.2, -18.0, 17.5), term_L=(60.5, 19.5, 10.7), term_R=(60.5, -19.5, 10.7)).items()}
# solder pads and terminals (boards parts side up, as they lie on the decks): INA219 and BNO085 with their row of pads on the LEFT, the
# DRV8833 logic rows left and motor rows right, the MP1584's input end to the front, the XIAO's USB-C to the tail (D0 to D5 left, 5V,
# GND, 3V3, D8, D9 right), the VTX's pads left. Which way round matters only for wire lengths
def _row(x0, n, y, z, step=2.54): return [(x0 + step * i, y, z) for i in range(n)]
PAD = dict(
    spr=(60.3, 5.4, -9.0), plate=(139.6, 0.0, -9.0), mid=(99.35, 8.6, -2.6),
    bms_bm=(108.2, 10.6, -6.5), bms_b_=(65.4, 10.6, -6.0), bms_bp=(108.2, 10.6, -4.0), bms_pp=(108.2, 10.6, -1.5), bms_p_=(65.4, 10.6, -2.5),
    chg1=(148.6, -4.45, -14.75), chg2=(148.6, -4.45, -12.25), chg3=(148.6, -4.45, -9.75), loop1=(148.6, 4.45, -14.75), loop2=(148.6, 4.45, -12.25),
    mp_inp=(60.6, -6.1, 10.6), mp_inm=(60.6, 7.1, 10.6), mp_outp=(81.1, -6.1, 10.6), mp_outm=(81.1, 7.1, 10.6),
    ina_vinp=(108.8, 8.9, 3.6), ina_vinm=(111.34, 8.9, 3.6), ina_sda=(113.88, 8.9, 3.6), ina_scl=(116.42, 8.9, 3.6), ina_gnd=(118.96, 8.9, 3.6), ina_vcc=(121.5, 8.9, 3.6),
    bno_sda=(137.8, 10.0, 3.6), bno_scl=(140.3, 10.0, 3.6), bno_gnd=(142.9, 10.0, 3.6), bno_vin=(147.9, 10.0, 3.6),
    vtx_5v=(77.6, 6.9, 4.8), vtx_gnd=(80.6, 6.9, 4.8), vtx_vid=(83.6, 6.9, 4.8), cam_p=(20.3, -1.5, -2.4), cam_m=(20.3, 0.0, -2.4), cam_v=(20.3, 1.5, -2.4),
    # round 6: the carrier's real pad order (the maker's drawing; Harry's photos p. 37, 38 show the same board): the end with the two SQUARE
    # pads (GND both sides) to the TAIL, logic row left, motor row right; its motor supply pad is marked VIN
    drv1_a1=(89.48, -5.1, 11.2), drv1_a2=(92.02, -5.1, 11.2), drv1_b2=(94.56, -5.1, 11.2), drv1_b1=(97.10, -5.1, 11.2), drv1_vm=(99.64, -5.1, 11.2), drv1_gnd2=(102.18, -5.1, 11.2),
    drv1_slp=(86.94, 5.1, 11.2), drv1_ai1=(89.48, 5.1, 11.2), drv1_ai2=(92.02, 5.1, 11.2), drv1_bi2=(94.56, 5.1, 11.2), drv1_bi1=(97.10, 5.1, 11.2), drv1_gnd=(102.18, 5.1, 11.2),
    drv2_a1=(110.98, -5.1, 11.2), drv2_a2=(113.52, -5.1, 11.2), drv2_b2=(116.06, -5.1, 11.2), drv2_b1=(118.60, -5.1, 11.2), drv2_vm=(121.14, -5.1, 11.2), drv2_gnd2=(123.68, -5.1, 11.2),
    drv2_slp=(108.44, 5.1, 11.2), drv2_ai1=(110.98, 5.1, 11.2), drv2_ai2=(113.52, 5.1, 11.2), drv2_bi2=(116.06, 5.1, 11.2), drv2_bi1=(118.60, 5.1, 11.2), drv2_gnd=(123.68, 5.1, 11.2),
    x_d0=(150.9, 8.2, 10.6), x_d1=(148.4, 8.2, 10.6), x_d2=(145.8, 8.2, 10.6), x_d3=(143.3, 8.2, 10.6), x_d4=(140.7, 8.2, 10.6), x_d5=(138.2, 8.2, 10.6),
    x_5v=(150.9, -8.2, 10.6), x_gnd=(148.4, -8.2, 10.6), x_3v3=(145.8, -8.2, 10.6), x_d9=(140.7, -8.2, 10.6), x_d8=(138.2, -8.2, 10.6),
    dep_p=(45.2, 0.0, -18.7), dep_m=(52.0, 0.0, -18.7), leg_p=(38.0, 0.0, -15.4), leg_m=(31.2, 0.0, -15.4),   # round 6: the two tabs stand fore and aft of the motor's back bump (x +-3.65)
    slot_R=(60.95, -10.6, 14.1), slot_L=(60.95, 10.6, 14.1), slot_R2=(60.95, -10.6, 15.3), slot_L2=(60.95, 10.6, 15.3),
    lpf_R=(105.0, -8.6, 10.7), lpf_L=(105.0, 8.6, 10.7), lpr_R=(127.0, -9.2, 10.7), lpr_L=(127.0, 9.2, 10.7),
    lpf_R2=(105.0, -8.6, 12.2), lpf_L2=(105.0, 8.6, 12.2), lpr_R2=(127.0, -9.2, 12.2), lpr_L2=(127.0, 9.2, 12.2),   # the drill leads' service loop, beside DRV#2
    cap_p=(144.7, 0.0, -1.7), cap_m=(142.3, 0.0, -1.7),
    # 24 Dec: places five wires must pass, so that the threaded way (and with it the cut length) is the way the papers tell the builder to lay them
    via_corR=(100.0, -10.3, -5.0), via_winL=(97.6, 8.1, 8.6), via_d2R=(129.0, -8.1, 9.0), via_d2L=(129.0, 8.1, 9.0))
if P.get("ROUND") == 11:                                                # round 11: spring in its pocket in the hard seat, plate on the soft bridge, strip behind the soft ring
    PAD.update(spr=(58.3, 4.2, -5.0), plate=(136.6, 2.2, -3.8), mid=(98.05, 9.0, -2.6)); X.update(sprg=np.array([58.3, 4.0, -5.0]), plate=np.array([136.5, 3.0, -4.0]), mid=np.array([98.0, 0, -0.4]), mid_s=np.array([98.0, 9.0, -1.0]))
# wire number -> its pads (and via points: the service loops)
ENDS = {1: "spr bms_b_", 2: "mid bms_bm", 3: "plate bms_bp", 4: "bms_b_ chg1", 5: "bms_bm chg2", 6: "bms_bp chg3", 7: "bms_pp loop1", 8: "loop2 via_corR mp_inp", 9: "mp_inp ina_vinp",
        10: "ina_vinm via_winL drv1_vm", 11: "drv1_vm drv2_vm", 12: "bms_p_ mp_inm", 13: "mp_outm drv1_gnd", 14: "drv1_gnd2 drv2_gnd2", 15: "mp_outp x_5v", 17: "mp_outm x_gnd", 18: "mp_outp vtx_5v",
        19: "mp_outm vtx_gnd", 20: "vtx_5v cam_p", 21: "vtx_gnd cam_m", 22: "vtx_vid cam_v", 23: "x_3v3 drv1_slp", 24: "drv1_slp drv2_slp", 25: "x_3v3 via_d2R ina_vcc", 26: "ina_vcc bno_vin",
        27: "x_gnd via_d2R ina_gnd", 28: "ina_gnd bno_gnd", 29: "x_d4 ina_sda", 30: "ina_sda bno_sda", 31: "x_d5 via_d2L ina_scl", 32: "ina_scl bno_scl", 33: "x_d0 drv1_ai1", 34: "x_d1 drv1_ai2",
        35: "x_d2 drv1_bi1", 36: "x_d3 drv1_bi2", 37: "x_d8 drv2_ai1", 38: "x_d9 drv2_ai2", 39: "drv1_a1 dep_p", 40: "drv1_a2 dep_m", 41: "drv1_b1 leg_p", 42: "drv1_b2 leg_m",
        43: "drv2_a1 lpf_R lpr_R slot_R", 44: "drv2_a2 lpf_R2 lpr_R2 slot_R2", 45: "drv2_a1 lpf_L lpr_L slot_L", 46: "drv2_a2 lpf_L2 lpr_L2 slot_L2", 47: "cap_p x_5v", 48: "cap_m x_gnd"}
# round 7 (review: wirepath37 found ways a hand cannot lay, e.g. frame wires between the decks, which slide in already wired): each wire's
# way in the order of the run sheet. low = in the frame under deck 1 before the decks go in; front = from the frame up over the front bulkhead
# onto deck 2's top, soldered last; tail = from the bay up behind both decks, soldered last; drill = on deck 2, out through the rail's slot;
# bench = board to board, soldered with the two decks in the hand (through their windows only); cam = VTX to camera over the front bulkhead
WAY = {**{n: "low" for n in range(1, 8)}, **{n: "front" for n in (8, 12, 39, 40, 41, 42)}, **{n: "tail" for n in (47, 48)}, **{n: "drill" for n in (43, 44, 45, 46)}, **{n: "cam" for n in (20, 21, 22)}}
def L(names, extra=0):
    pts = [X[n] for n in names]; d = sum(np.abs(pts[i + 1] - pts[i]).sum() for i in range(len(pts) - 1))
    return int(math.ceil((d * 1.15 + 30 + extra) / 5.0) * 5)
W = []
def w(fr, to, col, g, names, note="", extra=0):
    n = len(W) + 1; e = ENDS.get(n)                         # (16, the Schottky's own lead at the XIAO's 5V pad, has no path: 48 wires, 47 threaded)
    W.append(dict(n=n, fr=fr, to=to, col=col, g=g, len=L(names, extra), note=note, route=list(names)))
    W[-1]["way"] = WAY.get(n, "bench")
    if e: W[-1]["pads"] = [list(PAD[k]) for k in e.split()]
LOG_F = ["edge_fR", "over_bh_R"]; LOG_L = ["edge_fL", "over_bh_R"]      # deck 2's right (39, 40) or left (41, 42) edge forward, over the front bulkhead on the right
w("Front spring (B-, cell 1 base)", "BMS B-", "black", "22 AWG", ["sprg", "win_fL", "bms_f"], "solder to the spring tab before the spring goes into the frame; out the front bulkhead's left window to the BMS's front end")
w("BM strip tab (between the cells)", "BMS BM", "white", "26 AWG", ["mid", "mid_s", "bms_r"], "solder it to the tab in your hand; no cell is in yet; the tab sits 0.4 under the cell tops")
w("Rear plate (B+, cell 2 button)", "BMS B+", "red", "22 AWG", ["plate", "win_rL", "bms_r"], "out the rear bulkhead's left window, forward beside cell 2")
for i, (pin, col) in enumerate((("B-", "black"), ("BM", "white"), ("B+", "red"))):
    w("BMS " + pin, "Charge socket pin %d (JST-XH 3-pin, right, tail face)" % (i + 1), col, "26 AWG", ["bms_f" if i == 0 else "bms_r", "win_rL", "sockR"], "balance charge; behind the rear bulkhead to the right header" if i == 0 else "")
w("BMS P+", "Power loop socket pin 1 (JST-XH 2-pin, left, tail face)", "red", "22 AWG", ["bms_r", "win_rL", "sockL"], "the shorting plug is the ON switch")
w("Power loop socket pin 2", "MP1584 IN+", "red", "22 AWG", ["sockL", "corR_r", "corR_f", "over_bh_R", "mp"], "round behind the rear bulkhead to the right, forward on the RIGHT beside the cells, up over the front bulkhead (never over the cells: they go in later)")
w("MP1584 IN+ (same pad)", "INA219 VIN+", "red", "26 AWG", ["mp", "win_dL", "ina"], "the buck taps before the shunt; back along the MP1584's right edge, across between the two boards to the LEFT and down the long window (round 7: 26 AWG, all the motors together take under 2 A)")
w("INA219 VIN-", "DRV#1 VM (marked VIN)", "red", "26 AWG", ["ina", "win_dL", "drv1"], "motor supply, 6.8 to 8.4 V; up the long LEFT window, straight across the top of DRV#1 to its right row")
w("DRV#1 VM (marked VIN)", "DRV#2 VM (marked VIN)", "red", "26 AWG", ["drv1", "drv2"], "deck 2 neighbours")
w("BMS P-", "MP1584 IN-", "black", "22 AWG", ["bms_f", "win_fL", "over_bh_L", "mp"], "main ground")
w("MP1584 OUT-", "DRV#1 GND", "black", "26 AWG", ["mp", "drv1"], "the MP1584's two minus pads are joined on the board (check: meter beeps IN- to OUT-)")
w("DRV#1 GND", "DRV#2 GND", "black", "26 AWG", ["drv1", "drv2"], "")
w("MP1584 OUT+ (5.04 V)", "Schottky anode (diode stripe toward the XIAO)", "orange", "24 AWG", ["mp", "xiao_5v"], "set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink, at the XIAO end")
w("Schottky cathode (stripe)", "XIAO 5V", "orange", "24 AWG", ["xiao_5v", "xiao_5v"], "keep it short: the diode sits on the XIAO's 5V pad")
w("MP1584 OUT-", "XIAO GND", "black", "24 AWG", ["mp", "xiao_5v"], "")
w("MP1584 OUT+", "VTX 5V in", "orange", "26 AWG", ["mp", "win_dL", "vtx"], "down through deck 2's left window")
w("MP1584 OUT-", "VTX GND", "black", "26 AWG", ["mp", "win_dL", "vtx"], "")
for nm, col, fr in (("Camera + (red)", "orange", "VTX 5V in (same pad)"), ("Camera - (black)", "black", "VTX GND (same pad)"), ("VTX video in", "yellow", "Camera video (yellow)")):
    w(fr, nm, col, "28 AWG", ["vtx", "over_bh_R", "side_fb_R", "cam"], "these three may stay out on the first build (18 and 19 go in): fit the camera, do not wire it yet; over the front bulkhead on the right, beside the carrier, through the camera hole" if col == "orange" else "")
w("XIAO 3V3", "DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN)", "red/white", "28 AWG", ["xiao", "drv1"], "wakes the driver; first the meter in ohms: SLP to VIN 10 kilohm or more, or OL (WIRING.md step B6)")
w("DRV#1 SLP", "DRV#2 SLP", "red/white", "28 AWG", ["drv1", "drv2"], "")
w("XIAO 3V3", "INA219 VCC", "red/white", "28 AWG", ["xiao", "d2r_R", "ina"], "down the short RIGHT window")
w("INA219 VCC", "BNO085 VIN", "red/white", "28 AWG", ["ina", "bno"], "deck 1 neighbours")
w("XIAO GND", "INA219 GND", "black", "28 AWG", ["xiao", "d2r_R", "ina"], "down the short RIGHT window")
w("INA219 GND", "BNO085 GND", "black", "28 AWG", ["ina", "bno"], "")
w("XIAO D4", "INA219 SDA", "blue", "28 AWG", ["xiao", "d2r_L", "ina"], "I2C SDA; down the short LEFT window")
w("INA219 SDA", "BNO085 SDA", "blue", "28 AWG", ["ina", "bno"], "")
w("XIAO D5", "INA219 SCL", "green", "28 AWG", ["xiao", "d2r_L", "ina"], "I2C SCL; down the short LEFT window")
w("INA219 SCL", "BNO085 SCL", "green", "28 AWG", ["ina", "bno"], "")
for pin, to, col, what in (("D0", "DRV#1 AIN1", "purple", "deploy"), ("D1", "DRV#1 AIN2", "grey", "deploy"), ("D2", "DRV#1 BIN1", "purple", "righting leg"), ("D3", "DRV#1 BIN2", "grey", "righting leg")):
    w("XIAO " + pin, to, col, "28 AWG", ["xiao", "drv1"], what + " (along deck 2's left edge)")
for pin, to, col in (("D8", "DRV#2 AIN1 (only AIN1: NO bridge to BIN1)", "purple"), ("D9", "DRV#2 AIN2 (only AIN2: NO bridge to BIN2)", "grey")):
    w("XIAO " + pin, to, col, "28 AWG", ["xiao", "drv2"], "drills")
w("DRV#1 AOUT1", "Deploy N20 + (red)", "red", "28 AWG", ["drv1"] + LOG_F + ["chan_R", "pass_x", "pass_dn", "deploy_tabs"], "v37: over the front bulkhead, down the right channel, across and down the lead passage behind the holder, forward under the cradle's front wall to the end-cap tabs (never across the belly hooks)")
w("DRV#1 AOUT2", "Deploy N20 - (black)", "black", "28 AWG", ["drv1"] + LOG_F + ["chan_R", "pass_x", "pass_dn", "deploy_tabs"], "")
w("DRV#1 BOUT1", "Leg N20 + (red)", "red", "28 AWG", ["drv1"] + LOG_L + ["chan_R", "pass_x", "carrier_slot", "leg_tabs"], "v37: down the right channel, across and down the lead passage, in at the back of the holder's slot to the end-cap tabs (solder before the holder goes in; 40 mm slack). On deck 2: cross to the LEFT in front of the deck, back along the MP1584's left edge, across between the two boards to DRV#1 (six wires do not fit on the right)", extra=40)
w("DRV#1 BOUT2", "Leg N20 - (black)", "black", "28 AWG", ["drv1"] + LOG_L + ["chan_R", "pass_x", "carrier_slot", "leg_tabs"], "", extra=40)
pod = 30                                    # round 3: the service loop is in the route (run_ -> loopa_ -> loopb_); round 8: soldered to the motor first, to DRV#2 LAST (30 to hold and cut)
w("DRV#2 AOUT1", "Drill motor RIGHT + (red)", "red", "28 AWG", ["drv2", "run_R", "loopa_R", "loopb_R", "slot_R", "armx_R", "term_R"], "deck 2's right edge forward, a service loop aft beside the boards (35 mm), out of the right rail's lead slot (x 60.5 to 61.5, z 13.5 to 15.9), into the arm's lead hole on the shoulder's top (silicone wire)", extra=pod)
w("DRV#2 AOUT2", "Drill motor RIGHT - (black)", "black", "28 AWG", ["drv2", "run_R", "loopa_R", "loopb_R", "slot_R", "armx_R", "term_R"], "", extra=pod)
w("DRV#2 AOUT1 (same pad as the RIGHT red)", "Drill motor LEFT - (black)  SWAPPED", "black", "28 AWG", ["drv2", "run_L", "loopa_L", "loopb_L", "slot_L", "armx_L", "term_L"], "reversed on purpose: the pair counter-rotates (left pod = left-hand auger, as v35)", extra=pod)
w("DRV#2 AOUT2 (same pad as the RIGHT black)", "Drill motor LEFT + (red)  SWAPPED", "red", "28 AWG", ["drv2", "run_L", "loopa_L", "loopb_L", "slot_L", "armx_L", "term_L"], "", extra=pod)
w("Capacitor + (long leg, 470 to 1000 uF)", "XIAO 5V (the Schottky's cathode side)", "orange", "28 AWG", ["cap", "tail_ch", "tail_up", "xiao_5v"], "solder it to the leg BEFORE the capacitor goes into its cup; out to the RIGHT past the rope block, hanging out of the tail; after the decks are in, up behind them to the XIAO. On the XIAO side of the Schottky: it holds the XIAO up through a cell-contact bounce")
w("Capacitor - (striped leg)", "XIAO GND", "black", "28 AWG", ["cap", "tail_ch", "tail_up", "xiao_5v"], "as 47")
assert len(W) == 48, len(W)
# round 6: once wirepath37 has threaded the harness through the CAD, the cut lengths come from the measured paths: path x 1.1 (a hand does
# not lay the shortest way) + 25 (stripping and a finger's worth at each end), up to the next 5; the leg motor's two + 40 (the holder hangs
# down on them while you work), the drill leads + their run outside the rail and inside the arm
PATH = {}
if os.path.exists(f"{OUT}/wirepath.json"):
    PATH = {r["n"]: r["length"] for r in json.load(open(f"{OUT}/wirepath.json"))["wires"] if r.get("length")}
LEAD_OUT = {43: ("R", 0), 44: ("R", 1), 45: ("L", 0), 46: ("L", 1)}
for r in W:
    if r["n"] not in PATH: continue
    x_ = 40 if r["n"] in (41, 42) else (P["LEADS"][LEAD_OUT[r["n"]][0]]["out_of_slot"][LEAD_OUT[r["n"]][1]] + 5 if r["n"] in LEAD_OUT else 0)
    if "MP1584" in r["fr"] + r["to"]: x_ += 14                   # its + and - may sit on the other side (13 mm across): read the board's labels
    r["path_mm"] = PATH[r["n"]]; r["len"] = int(math.ceil((PATH[r["n"]] * 1.1 + 25 + x_) / 5.0) * 5)
with open(f"{PK}/wire_cut_list.csv", "w", newline="") as f:
    cw = csv.writer(f); cw.writerow(["#", "from", "to", "colour", "gauge", "cut length mm", "note", "route"])
    for r in W: cw.writerow([r["n"], r["fr"], r["to"], r["col"], r["g"], r["len"], r["note"], " > ".join(r["route"])])
json.dump(dict(wires=W, points={k: [round(float(t), 2) for t in v] for k, v in X.items()}), open(f"{PK}/wires.json", "w"), indent=1)
tot = {}
for r in W: tot[(r["g"], r["col"])] = tot.get((r["g"], r["col"]), 0) + r["len"]
print(len(W), "wires; total mm by gauge/colour:", {f"{g} {c}": v for (g, c), v in sorted(tot.items())})
