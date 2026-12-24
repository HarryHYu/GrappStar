"""The day the photos of the wiper motor arrive: from its sizes to a verdict, the print files and the answer to the student.

    cd base
    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.motor_day ../testkit/photo_sizes/work/motor.json                 only looks: does it fit, what changes (half a minute)
    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.motor_day ../testkit/photo_sizes/work/motor.json --make          the same, then writes the files into the repository
    ... --make --out FOLDER                                                                                       a rehearsal: everything goes into FOLDER, nothing into the repository

The sizes come from testkit/photo_sizes/photo.py motor solve --write. The page for this day: testkit/motor_day/MOTOR_DAY.pdf.
A motor that can not take our parts ends here with exit code 2 and a sentence that names the size. No print file is written then.

What --make does, in this order: 1. spec/motor_measured.json   2. the check sheet alone as a finished print file (that one goes to the student first)
3. plate 4 (PLA) and plate 6 (black) anew, sliced   4. the finished files of both in print_sets/ready   5. answer/: one picture, one file, one sentence.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

ERR = 0.35                     # mm: how wrong a size from three photos may be (testkit/photo_sizes/RESULTS.md, on drawn photos)
AIR = 4.0                      # mm between the motor and everything it does not belong to
SPEC = os.path.join(BASE, "spec", "motor_measured.json")
PLATES = {"motor": "4_launcher_after_motor_photos_PLA", "motor_strong": "6_motor_strong_parts_PPACF"}
FIRST = "4_FIRST_check_sheet_PLA"
PAPERS = ("docs/build/START_HERE.md rows 7 and 9 and the row \"Size of the wiper motor's gearbox\"", "docs/build/answers/rows.py, answer motor_photos",
          "base/print_sets/HOW_TO_BUILD_2_motor_side.pdf (tools.stages 2, then tools.print_sets howto)", "base/spec/DECISIONS.md (a new line)")


class No(Exception):
    """the motor can not take our parts: .words for the student, .why for us, .size"""

    def __init__(s, words, why, size):
        super().__init__(words)
        s.words, s.why, s.size = words, why, size


def load(fn):
    """The sizes, looked at before anything is built. Stops on what is missing, is no number or can not be a wiper motor."""
    d = json.load(open(fn, encoding="utf-8"))
    from tools.measure_photo import EARS_FIXED, NEED
    miss = [k for k in NEED + (("crank_below_rim", "crank_r") if "crank_d" in d else ()) if k not in d]
    if "ears_fixed" not in d:
        miss.append("ears_fixed")
    elif d["ears_fixed"] not in EARS_FIXED:
        raise SystemExit(f"ears_fixed must be one of {list(EARS_FIXED)}")
    if "rim_in_d" not in d:
        miss.append("rim_in_d (the opening: mark \"rim_in\" in two photos)")
    if miss:
        raise SystemExit("NOT ENOUGH SIZES, nothing was built. Missing: " + ", ".join(miss))
    num = {k: v for k, v in d.items() if k not in ("ears", "ears_fixed", "source", "measured", "crank")}
    bad = [k for k, v in num.items() if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)]
    if bad:
        raise SystemExit(f"not a number: {', '.join(bad)}")
    if not (30 < d["rim_d"] < 130 and 20 < d["rim_in_d"] < d["rim_d"] and 15 < d["wheel_d"] < d["rim_in_d"] and 2 < d["pin_d"] < 15 and -15 < d["wheel_below_rim"] < 40
            and len(d["ears"]) >= 2 and all(len(e) == 3 and math.hypot(e[0], e[1]) < 90 for e in d["ears"])):
        raise SystemExit("These sizes can not be an open wiper motor (wheel inside opening inside edge, holes round it). A point sits on the wrong edge: look at the check_ pictures.")
    return d


SAY = {"rim_in_d": "the opening of the gearbox is {have:.0f} mm wide and our drive disc needs {need:.0f} mm",
       "wheel_d": "the white wheel is {have:.0f} mm across and our screws need {need:.0f} mm",
       "wheel_below_rim": "the white wheel stands too high, it would rub on our cover",
       "crank_r": "the second steel pin on the white wheel is {have:.0f} mm from the middle and our disc can not reach it there",
       "crank_d": "the second steel pin on the white wheel is too thick for our disc",
       "ears": "all the screw holes of the steel cover are on one side, our cover would lift on the other",
       "ear": "one screw hole is only {have:.0f} mm from the steel pin in the middle and our cover needs {need:.0f} mm"}


def words_for(r):
    return SAY["ear" if r["size"].startswith("ears[") else r["size"]].format(**r)


def judge(P, log=print):
    """Turns the motor if the plate's screws ask for it, then: every limit, the gaps of the turning parts, the rest of the machine. Raises No."""
    from cad.parts import motor as MO
    rows = MO.limits(P)
    for r in rows:
        log(f"  {r['size']:16s}{r['have']:8.2f}   {'at most ' if r['most'] else 'at least'}{r['need']:8.2f}   to spare {r['spare']:6.2f}   " + ("IMPOSSIBLE" if r["spare"] < 0 else "CLOSE: measure this one with a caliper" if r["spare"] < ERR else "fits") + f"   ({r['words']})")
    bad = [r for r in rows if r["spare"] < 0]
    if bad:
        w = min(bad, key=lambda r: r["spare"])
        raise No("This motor does not fit our parts: " + words_for(w) + ".", "; ".join(f"{r['size']} {r['have']:g}, needs {'at most' if r['most'] else 'at least'} {r['need']:g}" for r in bad), w["size"])
    t = MO.turn(P)
    if t is None:
        raise No("This motor does not fit our parts: its cover screws and the screws of our motor plate meet, however we turn it.", f"ears {P.MOTOR['ears']} against 3 inserts on r {MO.BOLT_R}", "ears")
    if t:
        P.MOTOR = dict(P.MOTOR, turn_deg=t)
        log(f"  the motor is built in turned by {t:+.0f} deg: otherwise a cover screw would meet a screw of the motor plate, which is printed already")
    f = MO.checks(P)
    if f:
        raise No("This motor does not fit our parts yet: we have to change something first.", "; ".join(f), "")
    near = neighbours(P)
    log("  the rest of the machine: " + (f"nearest is {near[0][0]}, {near[0][1]:.1f} mm" if near else "nothing within 12 mm"))
    if near and near[0][1] < AIR:
        raise No("This motor does not fit into the machine: it would touch another part.", f"{near[0][0]} is {near[0][1]:.1f} mm away, {AIR:g} needed", "")
    return [r for r in rows if r["spare"] < ERR], t


def neighbours(P):
    """[(part, mm)] of everything that is nearer than 12 mm to the gearbox, its can or the new cover."""
    from cad.lib import prim
    from cad.parts import motor as MO
    from tools import stages as S
    A = S.asm(P)
    W, M, out = A.world({}), MO.M_motor(P), {}
    mine = [prim.place(s, M) for s in (MO.gearbox_solid(P), MO.cover_solid(P))]
    for n, p in A.parts.items():
        if n.startswith("motor_"):
            continue
        q = prim.place(p.solid, W[n])
        g = min(s.min_gap(q, 12.0) for s in mine)
        if g < 12.0:
            out[n] = g
    return sorted(out.items(), key=lambda x: x[1])


def printed(P):
    """{name: solid} of every printed part that could know the motor"""
    from cad.parts import motor as MO, rig as RG
    d = {p.name: p.solid for p in MO.parts(P) if p.printed}
    return dict(d, check_sheet=RG.check_sheet(P), test_arm=RG.arm_solid(), drill_guide=RG.drill_guide(), ring_04=RG.shim(0.4), ring_08=RG.shim(0.8))


def lay(s):
    """moved to the corner of the box round it: where a part stands does not count, only its shape"""
    b = s.bounding_box()
    return s.translate((-b[0], -b[1], -b[2]))


def changed(old, new):
    out = []
    for n in new:
        a, b = lay(old[n]), lay(new[n])
        if (a - b).volume() + (b - a).volume() > 1.0:           # mm3
            out.append(n)
    return out


def table(ch, log=print):
    """Which finished files are for the bin and which stay, with their machine time."""
    D = json.load(open(os.path.join(BASE, "print_sets", "ready", "ready.json")))
    sets = json.load(open(os.path.join(BASE, "print_sets", "sets.json")))
    parts = {x["file"]: x["parts"] for s in sets.values() for x in s}
    from tools import ready_to_print as RP
    only = {j.name: j.only for j in RP.TABLE if j.only}
    new, keep = [], []
    for f, r in D.items():
        if r["folder"] != ".":
            continue
        ps = only.get(f) or parts.get(f) or []
        (new if any(p in ch for p in ps) else keep).append((f, r["time_h"], r["grams"]))
    log(f"  shapes that change: {', '.join(ch) or 'none'}")
    for f, h, g in new:
        log(f"  PRINT ANEW  {f}  (the old one: {60 * h:.0f} min, {g:.0f} g)")
    log(f"  STAY GOOD   {len(keep)} files, {sum(h for _, h, _ in keep):.0f} h of printing, among them all of " + ", ".join(sorted({f.split('_')[0] for f, *_ in keep})))
    return new, keep


# ------------------------------------------------------------------------------------------------ the answer to the student
def draw(P, fn, no=None):
    """The motor from above with the check sheet on it (or with the size that is wrong). Drawn from the sizes, never the photo: that one stays out of the repository."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from cad.parts import motor as MO, rig as RG
    m, k, W, H = MO.cfg(P), 16.0, 2000, 1900
    turn = math.radians(90 - m["can_dir_deg"])                      # the can points up, as in the photo from above
    c, s = math.cos(turn), math.sin(turn)
    at = lambda x, y: (W / 2 + k * (c * x - s * y), 1010 - k * (s * x + c * y))
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    import matplotlib
    F = lambda z: ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans-Bold.ttf"), z)

    def disc(x, y, r, **kw):
        q = at(x, y)
        d.ellipse((q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k), **kw)
    a = math.radians(m["can_dir_deg"])
    u, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    can = lambda g: [at(*(n * (m["can_offset"] + sg * (m["can_d"] / 2 - g)) + u * v)) for sg, v in ((-1, 8), (-1, 58), (1, 58), (1, 8))]
    d.polygon(can(0), fill="#8d959c")
    d.polygon(can(6), fill="#a9b1b8")
    for x, y, h in m["ears_m"]:
        disc(x, y, 5.4, fill="#8d959c")
    disc(m["rim_dx"], m["rim_dy"], m["rim_d"] / 2, fill="#8d959c")
    disc(m["rim_dx"], m["rim_dy"], m["rim_in_d"] / 2, fill="#3a3f45")
    disc(0, 0, m["wheel_d"] / 2, fill="#f7f7f2", outline="#777777", width=4)
    disc(0, 0, m["pin_d"] / 2, fill="#8d959c", outline="black", width=3)
    if m.get("crank"):
        disc(m["crank_r"] * math.cos(a + 1.9), m["crank_r"] * math.sin(a + 1.9), m["crank_d"] / 2, fill="#8d959c", outline="black", width=3)

    def label(t, xy, to, col="black", size=50):
        f = F(size)
        b = d.multiline_textbbox(xy, t, font=f, anchor="mm", align="center")
        mid = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        if to:
            d.line((*mid, *to), fill=col, width=7)
            d.ellipse((to[0] - 12, to[1] - 12, to[0] + 12, to[1] + 12), fill=col)
        d.rectangle((b[0] - 16, b[1] - 12, b[2] + 16, b[3] + 12), fill="white", outline=col, width=4)
        d.multiline_text(xy, t, font=f, fill=col, anchor="mm", align="center")
    side = 1 if at(*(n * m["can_offset"]))[0] < W / 2 else -1          # words go to the side without the can
    if no is None:
        o = MO.cover_outline(P)
        lay_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        e = ImageDraw.Draw(lay_)
        e.polygon([at(x, y) for x, y in o.exterior.coords], fill=(255, 150, 40, 235), outline=(150, 70, 0, 255), width=5)

        def hole(x, y, r):
            q = at(x, y)
            e.ellipse((q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k), fill=(0, 0, 0, 0), outline=(150, 70, 0, 255), width=4)
        hole(0, 0, RG.sheet_hole_r(P))
        for x, y, h in m["ears_m"]:
            hole(x, y, (h + 0.6) / 2)
        hole((MO.R_BODY + 0.5) * math.cos(a), (MO.R_BODY + 0.5) * math.sin(a), 3.0)
        im.paste(lay_, (0, 0), lay_)
        r = 0.5 * (RG.sheet_hole_r(P) + MO.R_BODY)
        d.text(at(-r * math.cos(a), -r * math.sin(a)), "UP", font=F(76), fill="black", anchor="mm")
        for x, y, h in m["ears_m"]:                             # the dark hole of the gearbox shows through
            disc(x, y, h / 2, fill="black")
        x, y, h = min(m["ears_m"], key=lambda q: at(*q[:2])[1])
        label("the motor's\nlong can", (W / 2 + side * 640, 200), at(*(n * m["can_offset"] + u * 50)))
        label("small notch:\non the can's side", (W / 2 + side * 690, 420), at((MO.R_BODY + 0.5) * math.cos(a), (MO.R_BODY + 0.5) * math.sin(a)))
        q = at(RG.sheet_hole_r(P) * math.cos(a - side * 1.6), RG.sheet_hole_r(P) * math.sin(a - side * 1.6))
        e1 = [t for t in (at(x, y) for x, y, _ in m["ears_m"])]
        low = max(e1, key=lambda t: t[1])
        label(f"{len(e1)} holes: you must see\nthe gearbox's holes in them", (480, 1815), low)
        label("the same narrow gap\nall round the white wheel", (1480, 1815), (W / 2 + (RG.sheet_hole_r(P) - 0.5) * k * 0.72, 1010 + (RG.sheet_hole_r(P) - 0.5) * k * 0.69))
    else:
        for x, y, h in m["ears_m"]:
            disc(x, y, h / 2, fill="black")
        if no == "rim_in_d":
            p, q = at(m["rim_dx"] - m["rim_in_d"] / 2 * c, m["rim_dy"] + m["rim_in_d"] / 2 * s), at(m["rim_dx"] + m["rim_in_d"] / 2 * c, m["rim_dy"] - m["rim_in_d"] / 2 * s)
        elif no == "wheel_d":
            p, q = at(-m["wheel_d"] / 2 * c, m["wheel_d"] / 2 * s), at(m["wheel_d"] / 2 * c, -m["wheel_d"] / 2 * s)
        elif no.startswith("ears["):
            x, y, _ = m["ears_m"][int(no[5:-1])]
            p, q = at(0, 0), at(x, y)
        else:
            p = q = None
        if p:
            d.line((*p, *q), fill="#d01818", width=16)
            for t in (p, q):
                d.ellipse((t[0] - 20, t[1] - 20, t[0] + 20, t[1] + 20), fill="#d01818")
            r = next(r for r in MO.limits(P) if r["size"] == no)
            label(f"{r['have']:.0f} mm\nwe need {r['need']:.0f} mm", (W / 2, 1790), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), "#d01818", 60)
    im.resize((1200, 1140), Image.LANCZOS).save(fn, quality=92)
    return fn


def sentence(no=None, minutes=None):
    if no is None:
        return (f"Print {FIRST} ({minutes:.0f} min) and lay it on the open gearbox like in the picture: "
                "does it look the same, yes or no, and send one photo from straight above.")
    return f"Do not print file 4 (after motor photos) and file 6 (motor strong): {no.words[:-1].split(': ', 1)[-1]}. We change our parts, you change nothing on the motor."


def answer(P, folder, no=None, minutes=None):
    os.makedirs(folder, exist_ok=True)
    draw(P, os.path.join(folder, "picture.jpg"), None if no is None else no.size)
    t = sentence(no, minutes)
    with open(os.path.join(folder, "sentence.txt"), "w", encoding="utf-8") as f:
        f.write(t + "\n")
    print("\nTO THE STUDENT:", t, "\n  picture:", os.path.join(folder, "picture.jpg"), "" if no is not None else "\n  file: " + os.path.join(folder, FIRST + ".3mf"))


# ------------------------------------------------------------------------------------------------ the files
def make(P, out=None):
    """All print files that follow the motor. out: a folder for a rehearsal, the repository stays as it is. Returns {file: result of the check}."""
    from cad.lib import tf
    from cad.parts import rig as RG
    from tools import print_sets as PS, ready_to_print as RP, stage_kit as K, stages as S
    repo = os.path.abspath(out) if out else os.path.dirname(BASE)
    ps, ans = os.path.join(repo, "base", "print_sets"), os.path.join(repo, "answer") if out else os.path.join(BASE, "print_sets", "motor_answer")
    os.makedirs(ps, exist_ok=True)
    RP.REPO, RP.BASE, PS.OUT = repo, os.path.join(repo, "base"), ps
    res = {}
    # the check sheet alone comes first: ten minutes show whether the photos were read right, before the five hours of plate 4
    K.write_plate(K.Plate(FIRST, "PLA", [K.Item("check_sheet", RG.check_sheet(P), tf.I4)]), ps)
    j = RP.Job(os.path.relpath(os.path.join(ps, FIRST + ".3mf"), repo), "PLA", out=os.path.relpath(ans, repo))
    RP.make(j)
    res[FIRST] = RP.check(j)
    os.remove(os.path.join(ps, FIRST + ".3mf"))
    S._ASM.clear()                                             # the machine is built again, now with this motor
    PS.make(list(PLATES))
    if RP.main(["make", *PLATES.values()]):
        print("(NOT OK above: read why before the files go out)")
    D = json.load(open(os.path.join(ps, "ready", "ready.json")))
    res.update({n: D[n + ".3mf"] for n in PLATES.values()})
    return res, ans


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sizes")
    ap.add_argument("--make", action="store_true", help="write the print files")
    ap.add_argument("--out", help="a rehearsal: everything goes into this folder")
    a = ap.parse_args(argv)
    t0 = time.time()
    if os.environ.get("GRAPPSTAR_BUILD") != "D51":
        raise SystemExit("start it with GRAPPSTAR_BUILD=D51 in front")
    if os.environ.get("GRAPPSTAR_MOTOR"):
        raise SystemExit("GRAPPSTAR_MOTOR is set by this program itself, not by hand")
    d = load(a.sizes)
    from tools import stages as S
    P = S._P()
    P.MOTOR = dict(P.MOTOR_GUESS)                               # what is printed already was drawn from the guess: that is what we compare with
    old = printed(P)
    P.MOTOR = P.motor_measured(P.MOTOR_GUESS, d)
    print("DOES IT FIT?")
    where = os.path.join(os.path.abspath(a.out), "answer") if a.out else os.path.join(BASE, "print_sets", "motor_answer")
    try:
        close, t = judge(P)
    except No as e:
        print("\nNO. " + e.words + "\n  for us: " + e.why + "\n  No print file was written.")
        if a.make:
            answer(P, where, no=e)
        return 2
    print("YES." + (" But look again at: " + ", ".join(r["size"] for r in close) if close else ""))
    print("\nWHAT CHANGES")
    table(changed(old, printed(P)))
    if not a.make:
        print(f"\nNothing was written. With --make it is. ({time.time() - t0:.0f} s)")
        return 0
    d = dict(d, turn_deg=t)
    fn = os.path.join(os.path.abspath(a.out), "motor_measured.json") if a.out else SPEC
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    json.dump(d, open(fn, "w", encoding="utf-8"), indent=1)
    if a.out:
        os.environ["GRAPPSTAR_MOTOR"] = fn                     # the processes started from here must see the same motor
    res, where = make(P, a.out)
    answer(P, where, minutes=60 * res[FIRST].get("time_h", 0) or 10)
    print("\nMACHINE TIME (sliced, not printed)")
    for n, r in res.items():
        print(f"  {n:44s}{60 * r.get('time_h', 0):5.0f} min{r.get('grams', 0):7.1f} g   {'OK' if not r['bad'] else 'NOT OK: ' + '; '.join(r['bad'])}")
    print("\nSTILL TO DO BY HAND: " + "; ".join(PAPERS) + f"\n({time.time() - t0:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
