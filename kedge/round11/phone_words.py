#!/usr/bin/env python3
"""The words the dart's own web page shows, read out of its program (firmware/dart/kedge_dart). Papers take them from here, docs/build/test_phone_words.py compares the rest.
python3 kedge/round11/phone_words.py prints them."""
import os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../firmware/dart/kedge_dart/")
INO, LOGIC = (open(D + f, encoding="utf-8").read() for f in ("kedge_dart.ino", "kedge_logic.h"))


def one(rx, text=INO):
    m = re.findall(rx, text); assert len(set(m)) == 1, f"the program does not say it once any more: {rx} {m}"
    return m[0]


GOOD_LONG = one(r"\{in:'([^']+)'")                                  # the line under ANCHORED when everything looks right
GOOD = re.sub(r"\s*\(.*\)$", "", GOOD_LONG)                         # without the bracket: what a paper quotes
NOT_SURE = one(r"not_sure:'([^':]+)")
NOT_IN = one(r"not_in:'([^':]+)")
ARMS = "arms " + one(r"arms_on_stops\?'([^']+)'")
ARMS_BAD = "arms " + one(r"arms_on_stops\?'[^']+':'([^']+)'")
GENTLY = one(r"arms_on_stops\?'[^']+':'[^']*: ([^']+)'")
PHASE = one(r"j\.phase==='(ANCHORED)'")
BUTTONS = re.findall(r"\['.','([^']+)'\]", INO)                      # motor buttons first, then STOP, AUTO anchor, RELEASE ...
AUTO, RELEASE, STOP = (next(b for b in BUTTONS if b.startswith(w)) for w in ("AUTO", "RELEASE", "STOP"))
MOTOR = next(b for b in BUTTONS if b.endswith("down"))
WHY = re.findall(r'say\(G_\w+, "([^"]+)"\)', LOGIC)
VERSION = one(r'#define KEDGE_FW_NUMBER "(\d+\.\d+)"', LOGIC)       # the one place the number stands
if __name__ == "__main__":
    for k in ("VERSION", "PHASE", "GOOD_LONG", "GOOD", "ARMS", "ARMS_BAD", "NOT_SURE", "NOT_IN", "AUTO", "RELEASE", "STOP", "MOTOR", "WHY"): print(f"{k:10s}", globals()[k])
