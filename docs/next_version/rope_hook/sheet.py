"""The one page for the test.  Called by parts.py"""
import os
import shutil
import tempfile

import parts as H
from tools import stage_kit as K


def sheet():
    d = tempfile.mkdtemp()
    K.sheet(os.path.join(d, "ROPE_HOOK.pdf"), "A hook that goes on from 2 m away", [
        ("p", "All calculated, nothing printed or tried yet. **You need:** the two parts (rope_hook_PLA, 1 h 55, 74 g), 2 screws M3 x 8, string and tape, a stick 2 m long and 2 cm thick, 4 m of rope (3 to 5 mm), a luggage scale, the printed test cart with 3 kg on it, a ruler, glasses."),
        ("imgs", [(H.IMG("cart.jpg"), "Bar on the rover, hook on the stick.")], 66),
        ("imgs", [(H.IMG("steps.png"), "From the side. Green: the bar, cut through.")], 165),
        ("n", ["**Bar.** Lay it on the front edge of the deck, in the middle. Drill two 3.4 mm holes from below through the edge, at the two front holes of the bar (6 mm from the edge). 2 screws from below. Tie the back of each arm down with string: groove, then through the window of the deck.",
               "**Hook.** Lay its thick end on the stick and wind string and tape round both, in the two grooves. Rope through the big hole, knot. Scale on the other end.",
               "**Put it on.** Stand 2 m in front. Hold the head a little LOW, so that the bar meets the upper half of the slope. Push slowly until it drops with a click. Pull a little: does it stay?",
               "**Pull** by the rope, never by the stick. Put the stick down, stand 3 m away, to the side, rope low.",
               "**Let go.** Rope loose first. Lift the stick 3 cm, then back. Tight, it should not open."]),
        ("box", "**STOP at 4 kg on the scale with the 3 kg cart** (2 kg cart: 2.5, 5 kg cart: 6.5). Above that the rear wheels can lift. Glasses on, an adult is there, nobody in line with the rope: the hook can fly."),
        ("t", [["Try", *[str(k) for k in range(1, 11)], "Hits"],
               ["A  by hand, stick 2 m, one push each"] + [""] * 11,
               ["B  stick on books, slid along the floor"] + [""] * 11,
               ["    B starts this many cm off (at the nose)", "0", "+3", "-3", "+5", "-5", "0", "+5", "-5", "+7", "-7", ""],
               ["    B turned by this many degrees", "0", "0", "0", "0", "0", "10", "10", "10", "0", "0", ""]], [66, *[10] * 10, 14]),
        ("p", "**Write:** 1 = hangs on and holds 2 kg. 0 = missed. **We expect:** A 8 of 10 (5 to 9). B 8 of 10: only the two tries at 7 cm miss. **It works** when A gets 7 or more. Then shake the rope loose and tight ten times: it should stay on."),
        ("p", "**How strong?** Only the two parts, without the cart: tie both arms of the bar to a table leg, hook on, pull with the scale to 15 kg and stop there. It should hold. We expect it to break at about 34 kg (20 to 60), so you should not see it."),
    ])
    shutil.copy(os.path.join(d, "ROPE_HOOK.pdf"), H.HERE)
