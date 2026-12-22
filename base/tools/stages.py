"""Build the test stages (base/stages/*): prints, real slices, pictures and the build sheets.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.stages 0 [1 2 ...]
"""
from __future__ import annotations

import json
import os
import sys

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                       # noqa: E402
from tools import stage_kit as K                   # noqa: E402

STAGES = K.STAGES


def dirs(name):
    d = os.path.join(STAGES, name)
    os.makedirs(os.path.join(d, "img"), exist_ok=True)
    return d


def hm(h):
    """Hours as plain words, rounded up to 5 minutes."""
    import math
    m = int(math.ceil(h * 60 / 5.0) * 5)
    return f"{m} min" if m < 60 else (f"{m // 60} h" + (f" {m % 60} min" if m % 60 else ""))


# ------------------------------------------------------------------------------------------------ stage 0
def stage0():
    from tools import measure_card as MC
    d = dirs("0_measuring_card")
    MC.main(["--out", d])
    it = K.Item("measuring_card", MC.card_solid(), tf.I4)
    rep = K.print_checks(it)
    sl = K.slice_3mf(os.path.join(d, "measuring_card.3mf"), "PLA", "100 %")
    print(json.dumps(rep), json.dumps(sl))
    assert not rep["fails"] and sl["ok"], (rep, sl)
    img = lambda n: os.path.join(d, "img", n)
    K.sheet(os.path.join(d, "0_measuring_card.pdf"), "Stage 0: the measuring card", [
        ("p", "The gearbox of your wiper motor has never been measured, and two printed parts have to fit it exactly. This "
              "card does the measuring: you lay the open motor in it and take three photos. The round holes in the card are "
              "at known places, so all the sizes can be worked out from the photos. You do not have to measure anything."),
        ("h", "Print"),
        ("t", [["File", "Material", "Settings", "Time and weight"],
               ["measuring_card.3mf", "any PLA, one colour, best white or another light colour", "0.2 mm layers, no support, as it lies",
                f"about {hm(sl['time_h'])}, {sl['grams']:.0f} g"]], [42, 52, 48, 32]),
        ("p", "No time to print? measuring_card_paper.pdf has the same dots for a normal paper printer. Print it on A4 at "
              "100 percent (not \"fit to page\") and check the 100 mm line on it with a ruler."),
        ("h", "Get the motor ready"),
        ("n", ["Unplug the motor from everything.",
               "Take off the flat round steel cover (the small screws round its edge). Keep the cover and the screws.",
               "Wipe the grease off the top edge of the gearbox and off the top of the white wheel, so the edges can be seen. "
               "Leave the grease in the teeth.",
               "Lay the card on a table that has another colour than the card: a white card on a dark table, a dark card on "
               "white paper.",
               "Lay the motor in the big opening of the card, open side up, with the long round can pointing out through the "
               "open end. The motor may not cover the four big holes in the corners."]),
        ("h", "Take the photos"),
        ("p", "Normal camera (1x), no zoom, no flash, about 40 cm away. The whole card must be in every photo, sharp, with no "
              "bright reflections on the wheel. **Do not move the card or the motor between photos 1, 2 and 3.**"),
        ("imgs", [(img("photo_top.jpg"), "Photo 1: from straight above."), (img("photo_left.jpg"), "Photo 2: from the left, about half way down."),
                  (img("photo_front.jpg"), "Photo 3: from the front, about half way down.")], 174),
        ("n", ["From straight above.", "From the left side, leaning about half way down.", "From the front (the closed end of the card), about half way down.",
               "Now lay the steel cover (inside facing up) and its screws in the opening. One photo from straight above.",
               "Hold the white wheel with two fingers and try to lift it straight up, turning it a little. If it comes out "
               "easily, lay it upside down in the opening and take one photo from straight above, then put it back. If it "
               "does not come out easily, leave it in."]),
        ("p", "The pictures above are drawn by a computer to show the idea. Your motor will look a bit different."),
        ("h", "One small test"),
        ("n", ["Put a dot on the white wheel with a marker pen, near its edge.",
               "Hold the motor down, keep fingers, hair and sleeves away from the wheel, and connect it to the 12 V battery (through "
               "the fuse). Count how often the dot comes round in 30 seconds.",
               "Swap the two wires and do it again."]),
        ("h", "Send back"),
        ("b", ["The photos (as they come from the phone, not screenshots).",
               "The two counts from the small test.",
               "Did the wheel lift out easily: yes or no.",
               "Does anything stick up from the wheel besides the pin in its middle? If yes, does it wobble or is it firm?"]),
        ("p", "Then the cover and the disc that touch your motor are made to fit, and stage 2 can be printed."),
    ])
    return rep, sl


def main(argv=None):
    a = argv or sys.argv[1:]
    for k in a:
        globals()[f"stage{k}"]()


if __name__ == "__main__":
    main()
