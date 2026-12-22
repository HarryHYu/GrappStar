"""Electronics box of the D51 build (D55): the same boards in the same places as _frame_ebay, with four screws instead of
sixteen, all of them M3 x 8 straight into the plastic (no brass inserts).

- The box puts two tongues under the launcher's bridges on the deck (from behind), one screw through a tab on its left side
  holds it down. Nothing has to be opened for that.
- The lid slides in from the left in two grooves (there is no room to lift it off under the rail and the winch) and takes one
  screw at its left end.
- The ESP32's clamp goes into a slot on one side and takes one screw on the other.
- The motor driver sits on two pins and two screws.
- The small board (perfboard) slides into two grooves from above; the lid keeps it there.

Box frame as in _frame_ebay (x along the long side, y across, z up, 0 on the deck). On the deck it is turned so that y = 0 (USB
and battery plug) faces the rear, y = W (tongues, wires out) the front, x = 0 the left. (Frame's private helper.)"""
from __future__ import annotations

import numpy as np

from cad.lib import Part, prim, tf, fits, fasteners as FF
from . import _frame_util as U
from . import _frame_ebay as E

L, W, H, WALL, FLOOR = E.L, E.W, E.H, E.WALL, E.FLOOR
ZC = E.ESP_CLAMP_Z
TONGUES, TONGUE_L, TONGUE_H = ((0.0, 15.8), (72.2, 93.8)), 5.5, 13.0        # x ranges
TAB = (-11.0, 54.0, 70.0, 4.0)            # x0, y0, y1, thickness of the tab with the screw into the deck
TAB_SCREW = (-5.6, 62.0)
EXIT = (101.0, 118.0)                     # wires to the motor and the three contacts, in the front wall
XT60_X = 110.0                            # battery plug in the rear wall
LID_SCREW = (7.2, 88.0)
LID_T = 4.0                               # height of the grooves; the lid is 0.4 thinner
GR0, GR1 = 1.4, 3.8                       # wall left outside the groove at its bottom and at the top edge (45 deg between)
LEDGE = 5.2                               # the ledge the lid slides on reaches in to here
FUSE_DY = 8.0                             # the fuse sits this much further in than in the older box (the grooved posts)
PERF_X = (E.PERF_HOLES[0][0] + E.PERF_HOLES[1][0]) / 2
PERF_Z = E.PERF_HOLES[0][1] - 2.5
BTS_PINS, BTS_SCREWS = (1, 2), (0, 3)     # which of the driver's four holes sit on pins and which take a screw


def _tap(x, y, z, depth=8.0):
    return FF.m3_tap(depth).translate((x, y, z))


def perf_solid():
    """The perfboard: 55 x 31, no holes to drill."""
    a, b, t = E.PERF
    y = WALL + E.PERF_STAND
    return prim.box(PERF_X - a / 2, PERF_X + a / 2, y, y + t, PERF_Z - b / 2, PERF_Z + b / 2)


def box_solid():
    box = prim.box(0, L, 0, W, 0, H) - prim.box(WALL, L - WALL, WALL, W - WALL, FLOOR, H + 1)
    adds, cuts = [], []
    # tongues in front, screw tab on the left with a rib either side of the screw
    for x0, x1 in TONGUES:
        t = prim.box(x0, x1, W - 0.01, W + TONGUE_L, 0, TONGUE_H)
        adds.append(t - prim.place(prim.box(-1, x1 - x0 + 1, 0, 9, 0, 9), tf.mul(tf.T(x0, W + TONGUE_L - 1.5, 0.0), tf.Rx(-45))) -
                    prim.place(prim.box(-1, x1 - x0 + 1, 0, 9, 0, 9), tf.mul(tf.T(x0, W + TONGUE_L, TONGUE_H - 1.5), tf.Rx(45))))
    x0, y0, y1, th = TAB
    adds.append(prim.box(x0, 0.01, y0, y1, 0, th))
    for yy in (y0, y1 - 3.0):
        M = np.array([[1, 0, 0, 0], [0, 0, 1, yy], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        adds.append(prim.place(prim.extrude(prim.poly_cs([(x0, 0.5), (0.01, 0.5), (0.01, 14.0), (x0, th)]), 3.0), M))
    cuts.append(U.clear_hole(*TAB_SCREW, -1, th + 1.0))
    # lid screw's post, slots for the lid's hooks
    lx, ly = LID_SCREW
    zl = H - LID_T
    adds.append(prim.box(WALL - 0.01, lx + 4.5, ly - 5.0, ly + 5.0, FLOOR - 0.01, zl))
    cuts.append(_tap(lx, ly, zl, 9.0))
    q = LEDGE - WALL
    for side in (0, 1):                                    # grooves in the walls y = 0 and y = W, ledges below them
        prof = [(WALL - 0.01, zl - q - 1.0), (LEDGE, zl - 1.0), (LEDGE, H), (WALL - 0.01, H)]
        gr = [(GR0, zl), (60.0, zl), (60.0, H + 1.0), (GR1 + 1.0, H + 1.0), (GR1, H), (GR0, H - (GR1 - GR0))]
        for poly, x0, x1, into in ((prof, WALL, L - WALL, adds), (gr, -1.0, L - LEDGE + 1.0, cuts)):
            if side:
                poly = [(W - a, b) for a, b in poly][::-1]
            M = np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            into.append(prim.place(prim.extrude(prim.poly_cs(poly), x1 - x0), M))
    M = np.array([[1, 0, 0, 0], [0, 0, 1, WALL - 0.01], [0, 1, 0, 0], [0, 0, 0, 1]], float)                       # ledge on the far wall
    adds.append(prim.place(prim.extrude(prim.poly_cs([(L - WALL + 0.01, zl - q - 1.0), (L - WALL + 0.01, zl), (L - LEDGE, zl), (L - LEDGE, zl - 1.0)]), W - 2 * WALL + 0.02), M))
    cuts.append(prim.box(-1, WALL + 1, GR0, W - GR0, zl, H + 1))                                                    # the lid goes in here
    # ESP32: pillar under the USB end between the two connectors, pillar and stop under the module's overhang, a post with a
    # slot for one end of the clamp, a post with a screw for the other
    ex, ey, _ = E.PLACE["esp32"]
    bw, bl, bt = E.BOARD["esp32"]["pcb"]
    adds.append(prim.box(ex + 9.5, ex + 15.5, ey + 0.6, ey + 5.6, FLOOR - 0.01, E.ESP_Z))
    adds.append(prim.box(ex + 4.5, ex + 21.0, ey + bl + 0.6, ey + bl + 5.8, FLOOR - 0.01, E.ESP_Z + bt))
    adds.append(prim.box(ex + 4.5, ex + 21.0, ey + bl + 6.6, ey + bl + 9.0, FLOOR - 0.01, ZC))
    yc = ey + bl + 4.0
    adds.append(prim.box(WALL - 0.01, ex - 1.2, yc - 7.0, yc + 7.0, FLOOR - 0.01, ZC + 8.0))
    cuts.append(prim.box(5.0, ex, yc - 4.3, yc + 4.3, ZC, ZC + 4.5))
    px = ex + bw + 5.0
    adds.append(prim.box(px - 4, px + 4, yc - 4.0, yc + 4.0, FLOOR - 0.01, ZC))
    cuts.append(_tap(px, yc, ZC))
    ux = ex + E.BOARD["esp32"]["usb_x"][1]
    uz = E.ESP_Z + bt + 1.6
    cuts.append(prim.box(ux - E.USB_OPEN[0] / 2, ux + E.USB_OPEN[0] / 2, -1, WALL + 1, uz - E.USB_OPEN[1] / 2, uz + E.USB_OPEN[1] / 2))
    # two grooved posts for the perfboard
    a, b, t = E.PERF
    y = WALL + E.PERF_STAND
    for sg in (-1, 1):
        xe = PERF_X + sg * a / 2
        xa, xb = sorted((xe - sg * 2.5, xe + sg * 2.6))
        adds.append(prim.box(xa, xb, WALL - 0.01, y + t + 2.4, FLOOR - 0.01, H - LID_T - 0.4))
        xa, xb = sorted((xe - sg * 3.0, xe + sg * 0.4))
        cuts.append(prim.box(xa, xb, y - 0.3, y + t + 0.3, PERF_Z - b / 2, H))
    # motor driver: four posts, two with a pin, two with a screw hole
    bx, by, _ = E.PLACE["bts7960"]
    for i, (hx, hy) in enumerate(E.BOARD["bts7960"]["holes"]):
        adds.append(prim.cyl(4.0, E.BTS_Z - FLOOR + 0.01, bx + hx, by + hy, FLOOR - 0.01))
        if i in BTS_PINS:
            adds.append(prim.cyl(1.4, 1.6, bx + hx, by + hy, E.BTS_Z - 0.01, r2=1.2))
        else:
            cuts.append(_tap(bx + hx, by + hy, E.BTS_Z))
    for i in range(6):                                                    # air for its heatsink
        cuts.append(prim.box(L - WALL - 1, L + 1, by + 4 + i * 7.5, by + 8 + i * 7.5, FLOOR + 4.0, E.BTS_Z - 1.0))
    # fuse holder: two low cradles and a cable tie
    fx, fy, _ = E.PLACE["fuse"]
    fy += FUSE_DY
    fl, fw, fh = E.BOARD["fuse"]["body"]
    for xx in (fx + 8, fx + fl - 12):
        adds.append(prim.box(xx, xx + 4, fy - 2, fy + fw + 2, FLOOR - 0.01, FLOOR + 6) - prim.box(xx - 1, xx + 5, fy, fy + fw, FLOOR + 2, FLOOR + 7))
    cuts += E._tie_pair(fx + fl / 2, fy - 4.5, fy + fw + 4.5)
    # openings: wires in front, battery plug at the rear; a cable tie anchor inside at each and at the USB plug
    cuts.append(prim.box(EXIT[0], EXIT[1], W - WALL - 1, W + 1, FLOOR + 2.0, FLOOR + 12.0))
    xc = E.BOARD["xt60"]["cut"]
    cuts.append(prim.box(XT60_X - xc[0] / 2, XT60_X + xc[0] / 2, -1, WALL + 1, FLOOR + 6.0, FLOOR + 6.0 + xc[1]))
    for (ax, ay) in (((EXIT[0] + EXIT[1]) / 2 + 3.0, W - WALL - 7.0), (XT60_X, 30.0), (ex + bw / 2, ey + 14.0)):
        s = prim.box(ax - 3, ax + 3, ay - 5, ay + 5, FLOOR - 0.01, FLOOR + 6.0)
        adds.append(s - prim.box(ax - 4, ax + 4, ay - 2.0, ay + 2.0, FLOOR - 0.5, FLOOR + 3.0))
    return prim.tidy(prim.diff(prim.union([box] + adds), cuts))


def lid_solid():
    """Lid: a flat plate with 45 deg edges that slides in the grooves from the left, a grille over the motor driver, a grip
    and one screw at the left end."""
    g, zl = 0.3, H - LID_T
    z0, z1 = zl + 0.2, H - 0.2
    k = (GR1 - GR0)
    prof = [(GR0 + g, z0), (W - GR0 - g, z0), (W - GR0 - g, zl + LID_T - k - g * 0.4), (W - GR1 - g, z1), (GR1 + g, z1), (GR0 + g, zl + LID_T - k - g * 0.4)]
    x1 = L - LEDGE + 1.0 - 0.5
    M = np.array([[0, 0, 1, 0.0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    lid = prim.place(prim.extrude(prim.poly_cs(prof), x1), M)
    lead = prim.place(prim.box(-20.0, 20.0, -20.0, 0.0, -1.0, 80.0), tf.mul(tf.T(x1 - 3.0, GR0 + g, 0.0), tf.Rz(14.0)))          # narrower nose
    lead2 = prim.place(prim.box(-20.0, 20.0, 0.0, 20.0, -1.0, 80.0), tf.mul(tf.T(x1 - 3.0, W - GR0 - g, 0.0), tf.Rz(-14.0)))
    lead, lead2 = lead ^ prim.box(x1 - 3.0, x1 + 5.0, -30, W + 30, -1, 90), lead2 ^ prim.box(x1 - 3.0, x1 + 5.0, -30, W + 30, -1, 90)
    lx, ly = LID_SCREW
    cuts = [U.clear_hole(lx, ly, z0 - 1, z1 + 1, head_top=z1 + 0.01, head_h=0.8), lead, lead2]
    for i in range(3):                                    # grip: three shallow grooves
        cuts.append(prim.box(5.0 + 4.0 * i, 7.0 + 4.0 * i, 20.0, 60.0, z1 - 1.0, z1 + 1.0))
    bx, by, _ = E.PLACE["bts7960"]
    for i in range(10):                                   # over the board and the warm air beside it
        y_ = by - 4 + i * 6.0
        if y_ + 3 < W - LEDGE - 3.0:
            cuts.append(prim.box(bx - 4, bx + 54, y_, y_ + 3.0, z0 - 1, z1 + 1))
    return prim.tidy(prim.diff(lid, cuts))


def clamp_solid():
    """Bar over the ESP32's module: one end in the slot, one screw at the other."""
    ex, ey, _ = E.PLACE["esp32"]
    bw, bl, _ = E.BOARD["esp32"]["pcb"]
    yc = ey + bl + 4.0
    c = prim.box(5.4, ex + bw + 9.0, yc - 4.0, yc + 4.0, ZC, ZC + 4.0)
    return c - U.clear_hole(ex + bw + 5.0, yc, ZC - 1, ZC + 5)


HARDWARE = dict(deck_tab=1, lid=1, esp_clamp=1, driver=len(BTS_SCREWS))


def build(P, C, info):
    M = E.place_bay(C, [], C["fw"].get("ebay"), info)
    col, light = "#9aa4ae", "#c9d1d9"
    box, lid, cl = box_solid(), lid_solid(), clamp_solid()
    out = [Part("frame_ebay", box, "PLA", place=M, print_tf=U.print_flat(box), infill=1.0, color=col,
                notes="electronics box: places for the ESP32 (USB slot in the rear wall), the motor driver with air slots, the fuse and the small "
                      "board; two tongues go under the bridges on the deck, one M3 x 8 through the tab on its left into the deck"),
           Part("frame_ebay_lid", lid, "PLA", place=M, print_tf=U.print_flat(lid), infill=1.0, color=light,
                notes="lid of the electronics box: slides in from the left in its two grooves, one M3 x 8 at its left end"),
           Part("frame_ebay_esp_clamp", cl, "PLA", place=M, print_tf=U.print_flat(cl), infill=1.0, color=light,
                notes="bar over the ESP32: one end in the slot, one M3 x 8 at the other")]
    refs = dict(frame_pcb_esp32="ESP32-S3 board", frame_pcb_bts7960="BTS7960 43 A motor driver module (IBT-2)",
                frame_perfboard="perfboard 55 x 31 (dividers, pull-downs, 3V3 and GND)", frame_fuse_20a="inline fuse holder with a 20 A fuse")
    models = E.board_models()
    models["frame_perfboard"] = perf_solid()
    models["frame_fuse_20a"] = models["frame_fuse_20a"].translate((0.0, FUSE_DY, 0.0))
    for nm, ref in refs.items():
        out.append(Part(nm, models[nm], "bought", place=M, color="#2b6e3f" if "pcb" in nm else "#c03030", bought_ref=ref, notes=ref))
    tap = tuple(tf.apply(M, [(TAB_SCREW[0], TAB_SCREW[1], 0)])[0][:2])
    return out, dict(M_bay=M, deck_holes=[], deck_taps=[tap], as5600={})
