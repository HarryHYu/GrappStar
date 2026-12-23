"""The design in one place. Every other script reads it from here. Lengths in mm unless a name says otherwise."""
SHAPES = ("peg", "screw")            # plain round peg, printed screw. Same OUTSIDE width, same point, same flat side
WIDTHS = (16, 24)                    # outside width
DEPTHS = (50, 100)                   # depth in the ground
STATES = ("dug", "left")             # one half of every strip is dug over, the other half is left alone. A coin decides which
STRIPS = 6
UP = (16, 100)                       # the check pull straight up: one size only, one peg and one screw in every half
CORE = {16: 12.0, 24: 16.0}          # core of the screw
PITCH = {16: 8.0, 24: 12.0}
FLAT = {16: 4.8, 24: 6.4}            # flat side to print on, distance from the middle (peg and screw alike). The pull goes toward the ROUND side
NECK, NECK_D, HEX, HEX_L = 12.0, 11.0, 13.2, 22.0  # free neck above the ground line, six sided end (fits docs/next_version/tests/handle.stl)
CORD = 6.0                           # the cord pulls this far above the ground
SPACING = 400.0                      # from spot to spot
SPOTS = (6, 2)                       # spots in one half: 10 used, 2 spare
LIMIT_KG = {16: 10.0, 24: 20.0}      # stop here, see predict.py: the plastic, and the back of the person who pulls
MARGIN = 1.25                        # "practically the same" means a ratio between 1/1.25 = 0.80 and 1.25
G = 9.81
