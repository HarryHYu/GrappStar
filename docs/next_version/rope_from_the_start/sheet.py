"""The one page.  cd base; ../kedge/.venv/bin/python ../docs/next_version/rope_from_the_start/sheet.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
B = os.path.join(HERE, "..", "..", "..", "base")
sys.path[:0] = [HERE, B, os.path.join(B, "cad", "parts")]

import picture                                                    # noqa: E402
from tools import stage_kit as K                                  # noqa: E402

picture.main()
d = tempfile.mkdtemp()
K.sheet(os.path.join(d, "ROPE_FROM_THE_START.pdf"), "Never let go of the rope: a test in 30 minutes", [
    ("p", "All calculated, nothing tried. **The idea:** the rover drives in with a line on its back. If it gets stuck, you pull it out the way it came. **What we found:** the line itself weighs almost nothing. **Corners** are what kills it."),
    ("img", os.path.join(HERE, "img", "rope.png"), 165),
    ("p", "**You need:** a toy car, 20 m of kitchen string, a rubber band, a ruler, a cup with a handle, water, tape, 2 heavy chairs, a barbecue stick 30 cm long, a luggage scale, a glove. Nothing is printed."),
    ("n", ["**Make a scale (5 min).** Hang the cup on the rubber band. Mark how long it gets with 25, 50, 100 and 200 ml of water. 100 ml is 100 g (count the empty cup too).",
           "**Pull 20 m of string over grass (6 min)** by the rubber band, slowly. First straight, then round one chair leg, then round two. Each corner is a square one, 90 degrees.",
           "**Drive (5 min).** String on the back of the car, a loop with tape over the knot. 20 m straight, then round both chairs. Then you brake the string a little with two fingers and drive again.",
           "**Turn and reverse (8 min).** Five times each: car drives back 1 m and nobody takes in the string. The same, but you take it in. Then tape the stick to the back of the car, string along it to its tip, and do both again.",
           "**Pull it out (6 min).** Tape the wheels so that they do not turn. Pull the car half a metre with the luggage scale, straight, then round both chairs."]),
    ("t", [["What", "We expect", "Measured"],
           ["Pull, 20 m straight", "27 g (13 to 50)", ""], ["Pull, one corner", "38 g (17 to 80)", ""], ["Pull, two corners", "54 g (20 to 135)", ""],
           ["Car with 20 m of string, two corners", "gets there, hardly slower", ""], ["The same, two fingers brake", "stops, or its wheels spin", ""],
           ["String in the wheels, reversing, string loose", "4 of 5 (guess)", ""], ["The same, string taken in", "1 of 5 (guess)", ""], ["The same two with the stick", "2 of 5 and 0 of 5 (guess)", ""],
           ["Pull it out, wheels taped, straight", "0.35 kg (0.2 to 0.6)", ""], ["The same round two corners", "3 times as much (2 to 5)", ""]], [84, 56, 34]),
    ("p", "**The idea is in trouble if** two corners cost more than 5 times the straight pull (rows 3 and 10), or the string is in the wheels 2 times or more although you take it in."),
    ("box", "Small forces only. No string over a path where people walk or cycle. **For a real rover:** glove on, never wind the line round your hand, nobody in line with it, stop at 15 kg on the scale or earlier if the rover tips, an adult is there."),
])
shutil.copy(os.path.join(d, "ROPE_FROM_THE_START.pdf"), HERE)
