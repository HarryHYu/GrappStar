#!/usr/bin/env python3
"""The trick with the drills: turn them forward for a moment. Does a dart that holds answer with more current than one that slides?  python3 trick.py -> trick.txt
C calculated with the project's own drill sum (kedge/soil/drill_in.py), G guessed. Nothing measured."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "kedge", "soil"))
from drill_in import torque, STALL, L0
rng = np.random.default_rng(5); N = 4000; L = []
def p(s): L.append(s); print(s)
PAIR, FREE = 700., 70.                   # mA, both drills: held still (bench, one number for the program), turning free
def current(t, st): return np.minimum(PAIR, FREE + (PAIR - FREE) * t / st)
p("Current of both drills in a short turn forward, mA, middle value (10 to 90 of 100). Alarm line: 1 of 100 darts that hold cross it")
p(f"{'ground':16}{'holds, not turned before':>28}{'holds, turned 5 times before':>31}{'slides':>20}{'slides caught, line fits the 1st / the 2nd':>45}")
for nm, c, ph, g in (("dry sand", 0, 32, 16), ("damp sand", 1.2, 34, 17), ("dug bed", 2, 28, 13), ("settled loam", 8, 30, 17)):
    st = rng.uniform(*STALL, N); sp = np.exp(rng.normal(0, .3, N)); skin = np.array([torque(L0, 49.75, c * 1e3 * k, ph, g * 1e3) for k in sp])      # C, G the soil differs by a factor 1.35
    push = rng.uniform(.3, .6, N) * 10 * .008                             # C the rope's 20 N press each drill with 10 N against the soil, holding or sliding alike. G friction 0.3 to 0.6, thread radius 8 mm
    again = lambda: np.exp(rng.normal(0, .1, N))                          # G the same drill in the same hole, twice
    base = current(skin * again(), st)                                    # known from the end of the drilling: every dart is compared with itself
    h = current((skin + push) * again(), st); worn = current((skin * rng.uniform(.5, 1, N) + push) * again(), st)      # the thread keeps 50 to 100 % of the soil's stickiness once it has turned (drill_in.py)
    s = current((skin * rng.uniform(.5, 1, N) + push) * again(), st)      # G a sliding drill has lost its soil on the back side: up to half
    q = lambda x: f"{np.median(x):.0f} ({np.quantile(x, .1):.0f} to {np.quantile(x, .9):.0f})"
    a, b = np.quantile(h / base, .01), np.quantile(worn / base, .01)
    p(f"{nm:16}{q(h):>28}{q(worn):>31}{q(s):>20}{f'{100 * np.mean(s / base < a):.0f} / {100 * np.mean(s / base < b):.0f} of 100':>45}")
turn = (.25 + .2) * 70 / 60              # C the program does not look for 0.25 s after a motor starts and then waits 0.2 s; 60 to 70 turns a minute (docs/review/second_sums.md)
p(f"\nThe shortest turn that gives an answer: 0.45 s = {turn:.2f} turns = {turn * 12:.0f} mm of thread (12 mm a turn). A quarter turn is over before the program looks.")
p(f"One such turn every 3 s in a pull of 60 s: {20 * turn:.0f} turns in a hole that is 4 threads deep, with arms that cannot go deeper: the thread cuts its own soil loose.")
open(os.path.join(HERE, "trick.txt"), "w").write("\n".join(L) + "\n")
