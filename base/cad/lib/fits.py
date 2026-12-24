"""Fit allowances for the Bambu X2D (0.4 nozzle). One place to tune after the builder prints the fit coupon.

D53 (22 Dec 2026): opened up after the dart's first real print ("our intricate parts are barely fitting"): the values
below that say A SIDE are the fit table of base/spec/ASSUMPTIONS.md and of the stage 1 coupon (three sizes of each fit).
The rest are diametral (added to the nominal diameter) unless named _R (radial)."""

# the fit table (a side)
RUN = 0.25               # round printed shaft turning in a printed bore
SLIDE = 0.20             # part pushed over or into another by hand and then held by a screw (hex, D flat, socket)
KEY = 0.20               # key or dog in its slot
LOOSE = 0.40             # rough parts, never touching in use
STEEL = 0.15             # printed bore over a steel part that must come off again (bearing, rod)

# holes and pins (PLA, holes printed vertical)
HOLE_CLEAR = 0.50        # free running / clearance on a bolt or shaft (diametral)
HOLE_SLIDE = 2 * SLIDE   # sliding fit (pin that must move by hand)
HOLE_PRESS = -0.10       # light press of a steel part into a printed bore (smooth bore, no ribs)
FIL_D = 2.1              # hole for a bit of 1.75 filament that keeps a part on (stage 1, test 3)
HOLE_HORIZ_EXTRA = 0.15  # extra for holes printed horizontal (sag on the roof)

# 608 bearing seats with crush ribs
BRG_RIB_BORE = 0.30      # bore oversize between the ribs (bearing never touches the wall)
BRG_RIB_INTERF = 0.15    # each rib reaches this far inside the nominal OD (radial interference)

# printed-on-printed
SHAFT_IN_BORE = 2 * RUN  # printed shaft running in a printed bore (diametral)
KEY_CLEAR = KEY          # key in keyway, each side
GEAR_BACKLASH = 0.45     # circumferential backlash at the pitch circle (mm), shared between the pair. D59: was 0.25 (0.15 for the launcher's own
                         # gears): teeth that print 0.05 to 0.1 fat on every face, a normal good print, would have bound
GEAR_CENTER_EXTRA = 0.25 # added to gear centre distances (D59: was 0.15, the launcher's own gears 0.1). ONE table for every gear of the build
GEAR_BED_RELIEF = 0.5    # 45 deg relief of the teeth on the side that lies on the print bed (the first layers squash outwards)
LAYER = 0.2              # layer height used for heights of bridges and sacrificial layers

# fasteners
M3_CLEAR_D = 3.4
M3_CLOSE_D = 3.2
M3_TAP_D = 2.6           # self tapping into PLA
# "M3 x 4 x 5" is read two ways by the shops: 4 hole, 5 long (about 4.2 to 4.6 outside), or 4 long, 5 outside. Stage 1, test 6 tells which:
# the widest of the holes INSERT_TRY the cold insert does not drop into. Put that number here (and tell the dart: it uses 4.0 as well).
M3_INSERT_D = 4.0        # heat-set insert hole, straight
INSERT_TRY = (4.0, 4.3, 4.6)
M3_INSERT_L = 5.0        # the holes are 6 deep and more: both lengths fit
M3_HEAD_D = 5.5 + 0.6    # SHCS head 5.5, counterbore 6.1
M3_HEAD_WIDE_D = 6.6     # D69: counterbore that also takes a round head 6 mm wide; so far only on the plates that were made again with D69
M3_HEAD_H = 3.0
M3_NUT_AF = 5.5 + 0.3    # nut trap across flats
M3_NUT_H = 2.4 + 0.3
M3_NYLOC_H = 4.0 + 0.3
M8_CLEAR_D = 8.5
M8_NUT_AF = 13.0 + 0.4
M8_NUT_H = 6.5 + 0.3
