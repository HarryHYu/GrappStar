"""Part L: the student begins later. The words come from docs/build/started_late/make_page.py, so that page and help say the same."""
import os, re, sys
from tree_k import *
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../started_late"))
import make_page as _late
_b = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t); _up = lambda t: t[0].upper() + t[1:]
_IDS = ("la_27", "la_30", "la_2", "la_5", "la_8", "la_two", "la_hour", "la_adult", "la_plans", "la_print"); _PIC = ("s_pieces",) * 5 + ("s_pieces", "s_pieces", "s_cart", "s_screw", "k_brim")
assert len(_IDS) == len(_late.ROWS) == len(_PIC), "a new line in make_page.ROWS needs a name and a picture here"
for i, r, pic in zip(_IDS, _late.ROWS, _PIC):
    E(i, _up(re.search(r"\*\*Rule: (.+?)\.\*\*", r[1])[1]), [_b(r[1]), "<b>Falls away:</b> " + r[2] + ".", "<b>Print:</b> " + r[3] + ".", "<b>You can hand in:</b> " + r[4] + "."] + ["Hours and chances are guesses."] * any(c.isdigit() for c in r[4] + r[1].split("About")[-1][:4]), [("SL", r[1].split(" **")[0]), ("SL", r[4])], kind="ok", pic=pic)
    N[i].update(ol="Clear. Back to the start")
M("m_late", "You begin later? Which line fits?", [("*" + (x if x[0] in "NOT" else "I begin on " + x), pic, i) for i, (x, *_), pic in zip(_IDS, _late.ROWS, _PIC)])
item("m_small", "I begin late, or have little time", "s_pieces", "m_late")
