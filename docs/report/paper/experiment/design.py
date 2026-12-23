"""The design in one place. Every other script reads it from here. Lengths in mm unless a name says otherwise.
Changed on 23 December 2026 after a review, before anything was printed or pulled: docs/review/peer_review/ANSWER.md"""
SCREWS = (16, 24)                    # outside width of the two screws
CORE = {16: 12, 24: 16}              # core of each screw. There is a plain peg of every core and of every outside width
PEGS = (12, 16, 24)                  # the 16 mm peg is the outside width of the small screw AND the core of the big one
PINS = (("peg", 12), ("screw", 16), ("peg", 16), ("screw", 24), ("peg", 24))
DEPTH = 75                           # depth in the ground, the same for all
STATES = ("dug", "left")             # one half of every strip is dug over, the other half is left alone. A coin decides which
STRIPS, MORE = 10, 14                # 10 strips. 14 if the spread after CHECK strips is over SPREAD (analyse.py spread). No other number
CHECK, SPREAD = 5, .21
UP = 16                              # the check pull straight up: the 16 mm peg and the 16 mm screw, in the half left alone
PITCH = {16: 8.0, 24: 12.0}
FLAT = {12: 4.8, 16: 4.8, 24: 6.4}   # flat side to print on, distance from the middle. The pull goes toward the ROUND side, peg and screw alike
GRAMS = {("peg", 12): 14, ("screw", 16): 15, ("peg", 16): 19, ("screw", 24): 24, ("peg", 24): 33}   # printed solid, whole pin, by volume (pins.py). Weigh them
NECK, NECK_D, HEX, HEX_L = 12.0, 11.0, 13.2, 22.0  # free neck above the ground line, six sided end (fits docs/next_version/tests/handle.stl)
CORD = 6.0                           # the cord pulls this far above the ground
SPACING = 400.0                      # from spot to spot
SPOTS = (4, 2)                       # spots in one half: at most 7 used, the rest spare
LIMIT_KG = {("peg", 12): 10.0, ("screw", 16): 10.0, ("peg", 16): 15.0, ("screw", 24): 15.0, ("peg", 24): 15.0}   # stop here, see predict.py
G = 9.81
def thick(shape, w): return CORE[w] if shape == "screw" else w     # what has to carry the bending
