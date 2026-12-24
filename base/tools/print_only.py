"""One piece of the launcher failed or snapped? One small print instead of the whole plate.

    cd base; ../kedge/.venv/bin/python -m tools.print_only                                   the list of all pieces
    ... -m tools.print_only "winch shaft" collar -o /tmp/spare.3mf                           one ready file with these pieces
    ... -m tools.print_only sled --black                                                     the strong black one instead of plain PLA

A piece is called by its plain name or by its name in the drawing. Shape, turning, plastic, walls, infill, rim and supports are those of the plate it comes from
(TABLE in ready_to_print), only its place on the bed is new. With BAMBU_STUDIO set (see tools/bambu_x2d) the real program slices the file at once: minutes, grams, warnings.
"""
from __future__ import annotations

import argparse
import dataclasses
import functools
import os
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
from tools import ready_to_print as R             # noqa: E402

# name in the drawing: (plain name, what it does in about five words). Pieces that are the same share one line: key = the name without its number
PLAIN = {
    "winch_frame": ("winch frame", "holds the whole winch"), "hand_crank": ("hand crank", "your hand turns the winch"), "launch_drive_gear": ("drive gear", "gear with a steel bearing inside"),
    "winch_shaft": ("winch shaft", "carries drum and collar"), "winch_drum": ("rope drum", "the rope winds onto it"), "winch_collar": ("collar", "couples the drum to the shaft"),
    "winch_bushing": ("round bearing plate", "closes the frame, guides the shaft"), "bearing_key": ("loose key", "joins steel bearing and gear"),
    "bumper": ("soft bumper", "catches the sled, softly"), "soft_finger": ("soft finger", "rubs a little, a brake"),
    "launch_carriage": ("sled", "carries the dart along the rail"), "launch_gear_stub": ("gear axle", "the big gear turns on it"), "launch_sleeve": ("launch sleeve", "brings the turn into the launcher"),
    "crank_extension": ("crank extension", "makes the crank reach further out"), "launch_big_gear": ("big gear", "pulls the sled back"),
    "launch_side_r": ("right side plate", "holds rail, axle and gears"), "launch_spacer_big": ("plain ring", "keeps the big gear in place"), "launch_spacer_drive": ("ring with a nose", "keeps the drive gear in place"),
    "launch_side_l": ("left side plate", "holds rail and gears"), "spring_pin": ("spring pin", "a spring hangs on it"), "square_block": ("square block", "takes the load off two screws"),
    "launch_rail_rear": ("rear rail", "lower half of the rail"), "safety_bar": ("red bar", "blocks the sled while you work"), "dummy_dart": ("dummy dart", "a heavy dart for tries"),
    "launch_rail_front": ("front rail", "upper half of the rail"), "launch_carriage_yoke": ("yoke", "wide fork, pushes the dart"), "frame_deck_2": ("small deck tile", "hooks onto the big tile"),
    "frame_deck_1": ("big deck tile", "everything stands on it"),
    "winch_bracket": ("gear stand", "carries the three equal gears"), "motor_shaft": ("motor shaft", "brings the motor's turn out"), "lever": ("contact lever", "tells the computer: I am pressed"),
    "drum_shaft": ("main shaft", "from main gear to launcher"), "frame_ebay": ("electronics box", "holds all the boards"), "frame_ebay_esp_clamp": ("small bar", "holds the computer board down"),
    "winch_gear": ("winch gear", "turns the winch shaft"), "winch_idler": ("row gear", "one of three equal gears"),
    "motor_plate": ("motor plate", "carries the motor"), "frame_ebay_lid": ("lid of the box", "closes the electronics box"),
    "drum_coupler": ("main gear", "the motor turns it"), "motor_pinion": ("small gear", "sits on the motor shaft"), "winch_idler_bar": ("long bar", "holds the three posts together"),
    "motor_cover": ("gearbox cover", "closes the motor's gearbox"), "motor_disc": ("drive disc", "turns with the white wheel"), "motor_puck": ("loose ring", "joins disc and motor shaft"),
    "test_arm": ("test arm", "first load for the motor"), "check_sheet": ("check sheet", "shows if the photos fit"), "drill_guide": ("drill guide", "guides the drill bit"),
    "ring_04": ("thin ring 0.4", "takes up play"), "ring_08": ("thin ring 0.8", "takes up play"),
    "key_try_ring": ("try ring", "only to try the steel bearing"), "key_try_plug": ("try plug", "only to try the steel bearing"),
}


def kind(name):
    """the name without the number of equal pieces"""
    if name in PLAIN:
        return name
    k = re.sub(r"_\d+$", "", name)
    assert k in PLAIN, f"{name} has no plain name yet: add it to PLAIN in tools/print_only.py"
    return k


@functools.lru_cache(None)
def plates():
    """[(Job of a ready file of the launcher, [names of its pieces])], as it is printed today: the smaller prints, not the long plates"""
    return [(j, [n for n, *_ in _read(R.outer(j))]) for j in R.TABLE if j.out == R.READY and j.file.startswith(R.S)]


@functools.lru_cache(4)
def _read(fn):
    return R.read(fn)


def find(word, black=False):
    """[(Job, name)] for a plain name or a name of the drawing; a plain name of equal pieces means one of them"""
    w = word.strip().lower().replace("-", " ")
    hit = [(j, n) for j, ps in plates() if (j.plastic == "PPA-CF") == black for n in ps if w in (n, n.replace("_", " "))] or \
          [(j, n) for j, ps in plates() if (j.plastic == "PPA-CF") == black for n in ps if w == PLAIN[kind(n)][0]]
    assert hit, f"no piece is called '{word}'" + (" in black plastic" if black else "") + ". The list: python -m tools.print_only"
    return hit


def arrange(parts, gap=8., rim=0.):
    """only moved, never turned: rows, the deepest first, the whole in the middle of the bed"""
    g, best = gap + 2 * rim, None
    for wide in range(60, 245, 12):
        x = y = row = 0.
        out = []
        for n, v, t in sorted(parts, key=lambda p: -np.ptp(p[1][:, 1])):
            s = np.ptp(v, axis=0)
            if x and x + s[0] > wide:
                x, y, row = 0., y + row + g, 0.
            out.append((n, v - v.min(0) + [x, y, 0], t))
            x, row = x + s[0] + g, max(row, s[1])
        hi = np.max([v.max(0) for _, v, _ in out], 0)
        if best is None or max(hi[:2]) < max(best[1][:2]):
            best = out, hi
    out, hi = best
    room = R.BED - 2 * rim - (0 if len(parts) == 1 else 4)
    assert max(hi[:2]) <= room, f"too many pieces for one bed: {hi[0]:.0f} x {hi[1]:.0f} mm"
    order = {n: i for i, (n, *_) in enumerate(parts)}
    return sorted([(n, v + [R.BED / 2 - hi[0] / 2, R.BED / 2 - hi[1] / 2, 0], t) for n, v, t in out], key=lambda p: order[p[0]])


def together(parts):
    """moved as one block to the middle of the bed"""
    lo, hi = np.min([v.min(0) for _, v, _ in parts], 0), np.max([v.max(0) for _, v, _ in parts], 0)
    return [(n, v + [R.BED / 2 - (lo[0] + hi[0]) / 2, R.BED / 2 - (lo[1] + hi[1]) / 2, -lo[2]], t) for n, v, t in parts]


def make(words, fn, black=False):
    """Writes one ready file. words: names, or (Job, name) pairs. Returns (Job, names)"""
    got = []
    for w in words:
        c = [w] if isinstance(w, tuple) else find(w, black)
        got.append(next((q for q in c if q not in got), c[0]))
    assert len({(id(j), n) for j, n in got}) == len(got), "there are not that many of this piece on the plates"
    jobs = {id(j): j for j, _ in got}.values()
    first = next(iter(jobs))
    same = lambda j: (j.plastic, j.walls, j.infill, j.supports, str(j.support_only), str(sorted(j.more.items())))
    assert len({same(j) for j in jobs}) == 1, "these pieces need different plastic or settings: make two files"
    # a rim for those whose own plate has one
    rim = [n for j, n in got if R.brimmed(j, n)]
    job = dataclasses.replace(first, only=None, name=os.path.basename(fn), brim=None if not rim else "plate" if len(rim) == len(got) else rim, brim_mm=max(j.brim_mm for j in jobs))
    src = [next(p for p in _read(R.outer(j)) if p[0] == n) for j, n in got]
    names = [n for _, n in got]
    if len(set(names)) < len(names):                       # equal names from two plates
        names = [f"{n}_{names[:i].count(n) + 1}" if names.count(n) > 1 else n for i, n in enumerate(names)]
        src = [(n, v, t) for n, (_, v, t) in zip(names, src)]
    # pieces of one plate stay where they stand there, as if the others were deleted (big ones lie into each other); from two plates: rows
    parts = together(src) if len(jobs) == 1 else arrange(src, rim=job.brim_mm if rim else 0.)
    R.write(fn, parts, job, R.picture(parts, R.COLOUR[job.plastic]))
    return job, names


def sliced(fn, keep=None):
    """minutes, grams, warnings of the real program; keep: copy the G-code to this file"""
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        shutil.copy(fn, os.path.join(d, "a.3mf"))
        log = R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, os.path.join(d, "a.3mf"))
        with zipfile.ZipFile(os.path.join(d, "s.3mf")) as z:
            pl = ET.fromstring(z.read("Metadata/slice_info.config")).find("plate")
        m = {x.get("key"): x.get("value") for x in pl.findall("metadata")}
        if keep:
            shutil.copy(os.path.join(d, "plate_1.gcode"), keep)
    warn = [w for w in R.messages(log)[0] if not any(s in w for s, _ in R.SEEN)]
    return dict(minutes=round(int(m["prediction"]) / 60), grams=round(float(m["weight"]), 1), outside=m.get("outside") != "false", warnings=warn,
                names={int(o.get("identify_id")): o.get("name") for o in pl.findall("object")})


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("piece", nargs="*")
    p.add_argument("-o", "--out", default="")
    p.add_argument("--black", action="store_true", help="the strong black piece (PPA-CF)")
    a = p.parse_args(a)
    if not a.piece:
        for j, ps in plates():
            print("\n" + os.path.basename(R.outer(j)), j.plastic)
            for n in ps:
                print(f"   {PLAIN[kind(n)][0]:24s} {n}")
        return 0
    fn = os.path.abspath(a.out or "print_only_" + "_".join(re.sub(r"\W+", "_", w) for w in a.piece)[:60] + ".3mf")
    job, names = make(a.piece, fn, a.black)
    print(f"{fn}\n   {job.plastic}, from {os.path.basename(job.file)}: {', '.join(names)}")
    if job.plastic == "PPA-CF":
        print("   strong black piece: a big S on it with a light pen as soon as it is clean, the plain one has the same shape")
    if os.environ.get("BAMBU_STUDIO"):
        r = sliced(fn)
        print(f"   {r['minutes']} minutes, {r['grams']} g", "" if not r["warnings"] and not r["outside"] else f"NOT OK {r['warnings']} {'outside the bed' if r['outside'] else ''}")
        return int(bool(r["warnings"]) or r["outside"])
    print("   not sliced: BAMBU_STUDIO is not set")
    return 0


if __name__ == "__main__":
    sys.exit(main())
