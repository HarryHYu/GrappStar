"""All sizes and loads of the light launcher, in mm, N, g unless the name says otherwise.
Source tags: MEASURED (by a maker or a paper), CALCULATED, GUESSED."""
import math
G = 9.81
# --- layout (x along the barrel, forward; y left/right; z up; the anchor's rod lies on y=0, z=0) ---
RAIL_Y, RAIL_OD, RAIL_ID = 30.0, 10.0, 8.0     # two carbon tubes
RAIL_X0, RAIL_X1 = 36.0, 352.0
SLED_L = 60.0                                  # long guide so that it does not jam
DRAWN_X, STROKE = 60.0, 200.0
HOME_X = DRAWN_X + STROKE
BUMP_T = 14.0
MUZ_X0, MUZ_X1 = HOME_X + SLED_L + BUMP_T, 354.0
ROD_D = 8.0                                    # tail rod of the anchor, 8/6 carbon tube
# --- drum and clutch ---
DRUM_X, CORE_R, DRUM_W, FLANGE_R = 18.0, 7.5, 26.0, 13.5
LINE_D, LINE_L = 0.5, 6.5                      # mm, m
DRUM_Z = -(CORE_R + 1.2)
HEX = 7.0                                      # across flats, hub the clutch collar slides on
CL_TRAVEL = 6.0
# --- hinge on the rover ---
PIV_X, PIV_Z = 4.0, -32.0
PIV_H = 88.0                                   # hinge above the ground
UP_DEG = 38.0
STOP_A = 35.0                                  # flat stop, ahead of the hinge
# --- rubber: natural latex tube 3 x 5 mm, 2 loops = 4 strands ---
TUBE_OD, TUBE_ID, STRANDS = 5.0, 3.0, 4
G_LATEX = 0.35                                 # MPa. FITTED to published band pulls, band thickness GUESSED; range 0.28 to 0.42
LAM_MAX = 4.25                                 # longest stretch, times the free length
BAND_HOME = 100.0                              # hook to hook at home
ETA_RUBBER = 0.80                              # share given back. GUESSED from 19 % loss reported for natural rubber
MU_SLIDE = 0.25
# --- masses of bought parts, g ---
M_MOTOR = 91.0                                 # MEASURED by the maker (data page)
ANCHOR = 250.0
# --- motor 99:1, 25 mm, 12 V: MEASURED / extrapolated by the maker ---
KGCM = G * 0.01                                # N m per kg cm
T_STALL, T_SHORT, T_LONG = 29 * KGCM, 8 * KGCM, 4 * KGCM
RPM0, I_STALL, I0 = 100.0, 5.0, 0.25
RHO = dict(PPA=1.20e-3, PETG=1.27e-3, TPU=1.21e-3)   # g/mm3; typical, GUESSED
def smooth_r(layers_full=None):
    """Radius of the line's middle with all the line on the drum (layers side by side, 10 % lost), first and last layer."""
    left, r, n = LINE_L * 1000, CORE_R + LINE_D / 2, 0
    turns = DRUM_W / LINE_D * 0.9
    while True:
        left -= turns * 2 * math.pi * r
        if left <= 0: return CORE_R + LINE_D / 2, r
        r += LINE_D
R_EMPTY, R_FULL = smooth_r()
