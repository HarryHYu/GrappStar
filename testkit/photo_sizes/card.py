"""The card's marks and the solver of base/tools/measure_photo.py: one place for both, nothing is copied."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "base", "tools"))
from measure_photo import *                                   # noqa: E402,F401,F403
from measure_photo import _apply, _homog                      # noqa: E402,F401
