"""The thinking part of a smarter rover. It only looks, counts and SUGGESTS.

Nothing in this package opens the serial port of the launcher, talks to the dart or drives a wheel. A person throws, a person pulls.
The camera model is the one of the rover's program (jetson/grappstar), so its calibration files work here too.
"""
import os
import sys

_JETSON = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "jetson"))
if os.path.isdir(_JETSON) and _JETSON not in sys.path:
    sys.path.append(_JETSON)
