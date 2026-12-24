"""One PDF with a picture of every print file of the launcher and what is in it, in plain words: base/stages/WHAT_IS_IN_EACH_FILE.pdf.

    python -m tools.stage_index        (after tools.stages; takes the texts and pictures of the stage sheets)"""
from __future__ import annotations

import os
import re
import shutil
import tempfile

from PIL import Image

from tools import stage_kit as K

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(BASE, "stages")
STAGES = [   # folder, heading, why it is there
    ("0_measuring_card", "0  Measuring card", "To measure the wiper motor by photo. Lay the motor on it and take the photos the sheet asks for."),
    ("1_fit_test", "1  Fit test", "Small pieces that show which gaps your printer needs. Print this one first."),
    ("2_motor", "2  Motor", "Everything round the wiper motor and its white wheel. After the photos: the cover and the disc follow the real motor."),
    ("3_winch_by_hand", "3  Winch", "The winch alone, turned by hand."),
    ("4_launcher", "4  Launcher", "The deck, the rail and the sled, drawn by hand, no motor yet."),
    ("5_all_together", "5  All together", "The gears between motor and winch, and the box for the electronics."),
]
WHICH_ALL = ("p", "The folder base/print_sets has the same launcher in the fewest files. **To build it, follow base/print_sets** (BOOK_1 first). The files here are for testing one piece at a time, or for printing one part again.")
LATER = {"2c_check_sheet": "Only after the photos of the motor.", "2d_cover_and_disc": "Only after the photos of the motor.", "2e_final_set": "The strong set. Only after the PLA one is good.", "3d_winch_final": "The strong set. Only after the PLA one is good.",
         "4h_moving_final": "The strong set. After the PLA one turns well, and before the first spring.", "4f_moving_try": "The try-out in cheap PLA. Never a spring on these."}


def rows(folder):
    md = os.path.join(ST, folder, "img", folder + ".md")
    out = []
    for ln in open(md, encoding="utf-8"):
        c = [q.strip() for q in ln.strip().strip("|").split("|")]
        if len(c) == 5 and c[0].endswith(".3mf"):
            out.append(c)
    return out


def main():
    bl = [("p", "One picture for each print file of the launcher. The first number is the stage: 1 comes before 2, and so on. The sheet in each folder says how to build and test that stage. The measuring card has no picture here: it is on its own sheet, base/stages/0_measuring_card/0_measuring_card.pdf."), WHICH_ALL]
    n = 0
    tmp = tempfile.mkdtemp()                                           # copies: K.sheet cuts the white border off the picture files
    for folder, head, why in STAGES:
        bl += ([("pb",)] if folder[0] == "4" else []) + [("h", head), ("p", why)]
        rr = rows(folder)
        if folder.startswith("0"):
            continue
        assert rr, folder
        for f, mat, what, sett, tw in rr:
            stem = f[:-4]
            pic = shutil.copy(os.path.join(ST, folder, "img", stem + ".jpg"), tmp)
            K.trim(pic)
            w, h = Image.open(pic).size
            what = re.sub(r"\bA = ([^;]*)$", r"\1", what) if ";" not in what else what
            cap = f"**{stem}**: {what[0].upper() + what[1:]}. {LATER.get(stem, '')} **{mat}**, {sett}, {tw}."
            bl.append(("img", pic, min(86.0, (38.0 if stem == "3c_soft_fingers" else 64.0) * w / h), cap.replace("..", ".").replace(".  **", ". **")))
            n += 1
    fn = os.path.join(ST, "WHAT_IS_IN_EACH_FILE.pdf")
    md = K.sheet_md
    K.sheet_md = lambda *a: None                                       # only the PDF
    try:
        K.sheet(fn, "The launcher's print files", bl)
    finally:
        K.sheet_md = md
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{fn}: {n} files")


if __name__ == "__main__":
    main()
