#!/usr/bin/env python3
"""Make SAFE_THIS_WEEK.pdf (one page for the wall) from SAFE_THIS_WEEK.md, in the look of the other safety cards.

Run from the repo folder:  kedge/.venv/bin/python docs/safety/make_safe_this_week.py
"""
import sys

import make_safety as M

M.fonts()
sys.exit(0 if M.make("SAFE_THIS_WEEK", False, 10.9, 10.4, True) else "more than one page")
