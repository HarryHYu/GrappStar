#!/usr/bin/env python3
"""Rough cut of both competition films, and the shot list, all from the lists below.

    kedge/.venv/bin/python docs/report/rough_cut/rough_cut.py            both films and SHOT_LIST.pdf (about 1 minute)
    ... rough_cut.py pdf | openings | long | short | frames                         only one of them; frames: one picture every 5 seconds into FOLDER/check

Needs ffmpeg, Pillow, reportlab, pypdf. Real shots go in with put_in.py, nobody has to change anything here.
Everything that moves is one of our own computer films (docs/media/film). Nothing is downloaded. The only sound is the computed sound of these films, quiet."""
import hashlib
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../..")
MED = R + "/docs/media/"
W, HH, FPS = 1920, 1080, 24
WPS, CPS = 2.5, 17                                     # words and letters a second that can be read
LOUD, PEAK = -16.0, -1.5                               # as loud as videos usually are (LUFS), and the highest peak (dB)
FILM = {}                                              # own shots: key of a card -> file

# the student's shots: key -> (title, where, who has the phone, phone, what must be in the picture, today?, drawing)
SHOT = dict(
    hand=("the plastic dart in your hand, turned slowly", "table, window light", "helper holds it", "50 cm in front, a little above", "whole dart, both drills, the leg, a ruler", "YES", "dart"),
    leg=("the leg turns the dart over, moved by hand", "short grass or towel", "on a stand", "as high as the dart, 80 cm to the side", "whole dart, your hand, card MOVED BY HAND", "YES, if it is cleaned and put together dry", "leg"),
    parts=("launcher parts that are really printed by then", "table", "helper holds it", "from above, 60 cm", "only real parts, card with the date", "no, print the repaired parts first", "parts"),
    drill150=("drill turned into the ground by hand, push 150 g", "garden, not dug", "on a stand, helper starts it", "level with the ground, 40 cm to the side", "drill, ruler standing beside it, card with date, soil and push", "YES", "drill"),
    drill1kg=("the same drill, 1 kg. Door HALF: the way that worked", "garden, not dug", "on a stand, helper starts it", "level with the ground, 40 cm to the side", "drill, ruler, card with the new push", "YES", "drill"),
    setup=("garden pull test: a piece goes into the soil", "garden", "on a stand", "1 m to the side, 30 cm high", "piece, hammer or screwdriver, card with its name", "no, the plate prints 5 h. Practice pull", "setup"),
    pull=("one whole pull, no cut, until it lets go", "garden", "on a stand, helper starts it", "1 m to the side, 30 cm high, not in line with the cord", "number on the scale, centimetre marks, piece, date", "no, the plate prints 5 h. Practice pull", "pull"),
    rod=("thin rod pressed into the soil with the kitchen scale", "same spot as the drill", "on a stand", "level with the ground, 50 cm to the side", "rod with its rings, number on the scale", "YES, if you have the 8 mm rod", "rod"),
    fail=("your best failure, whole, not cut short", "where it happened", "as in the shot that failed", "leave it as it was", "the moment it goes wrong, date slip", "YES, if a drill try goes wrong", "fail"),
    next=("the next test, being set up", "garden or table", "helper holds it", "1 m away", "the next piece to be tested, card with the day", "no, at the end of the test day", "setup"),
    print=("your hands clean a printed part", "table", "helper holds it", "over your shoulder, no face", "hands, part, knife, glasses on", "YES", "hands"),
    measure=("your hands write a result on the form", "garden", "helper holds it", "over your shoulder, no face", "form, pen, the piece beside it, no names", "YES, at the drill test", "form"),
    talk=("you say what does not work yet", "table, quiet room", "on a stand, eye height", "1 m in front", "you or only your hands, the dart, no school shirt", "better after the tests", "talk"),
    names=("card with the names of the team", "made on the computer", "nobody", "no phone needed", "names of the members, name of the concept", "YES", "names"),
)
# tests that may happen or not. No empty card for them: a part comes into the long film by itself as soon as its clip is there (OPTIONAL).
# key -> (as above, seconds of the whole pull)
EXTRA = dict(
    locked=("stuck cart, wheels LOCKED, one whole pull", "dry sand", "helper walks beside it", "50 cm from the scale, not in line with the cord", "scale, wheels, ruler, slip with LOCKED, round and date", "no: cart, sand and an adult", "cart", 40),
    free=("the same cart, wheels FREE, one whole pull", "dry sand", "helper walks beside it", "50 cm from the scale, not in line with the cord", "scale, wheels, ruler, slip with FREE, round and date", "no: cart, sand and an adult", "cart", 40),
    scoop=("the scoop digs in, one whole pull of 120 cm", "dry sand", "helper walks beside it", "50 cm from the scale, not in line with the cord", "scoop, scale, ruler, smooth sand before, hole after, date", "no: scoop (4.4 h), sand and an adult", "scoop", 120),
    table=("small scoop in a tin of salt, one whole try", "kitchen table", "on a stand", "40 cm to the side, as high as the rim of the tin", "tin, small scoop, thread, cup, ruler, slip with the date", "no, the small scoop prints 42 minutes", "salt", 30),
)
A, P, C, T = "film", "picture", "card", "text"
LONG = [
    ("The problem", [
        (P, "rover_hero.jpg", 5, "A rover can get stuck in soft ground. Nobody can push it."),
        (A, "c_flight2", 0, 5, "Our idea: it throws a small anchor on a rope."),
        (A, "e_drills", 1, 5, "The anchor drills itself in. Then a winch pulls.")]),
    ("What we built", [
        (T, 3, "What we built"),
        (C, "hand", 12, "This is our model of the anchor, a plain plastic test print. We call it the dart. It is 16 cm long."),
        (A, "k_glass", 0, 8, "Planned inside: two batteries, a small computer, four motors."),
        (C, "leg", 12, "It can land on its back. Then the leg turns it over. Here we move it by hand."),
        (A, "m_glass_launcher", 0, 8, "The launcher: springs throw the dart, the winch winds the rope in."),
        (C, "parts", 8, "These launcher parts are printed. The rest is still a drawing.")]),
    ("What we measured", [
        (T, 3, "What we measured"),
        (C, "drill150", 8, "Does the drill pull itself in? First with 150 grams of push."),
        (C, "drill1kg", 8, "The same drill, now with [1 kilogram, or 150 g in dug soil]."),
        (T, 7, "At 150 g: [mm deep, measured on ...]\n[Shot E, how]: [mm deep, measured on ...]"),
        (C, "setup", 10, "How much does the soil hold? We pulled [how many] shapes. We wrote down our guess first."),
        (C, "pull", 16, "We pull slowly until the ground lets go. The number that counts is the highest one on the scale. Every pull counts, also the bad ones."),
        (T, 10, "Long screw, settled soil\nour guess, calculated: 6.1 kg, from 1.1 to 11 kg\nmeasured: [measured on ...]"),
        (C, "rod", 8, "How hard is the soil? A thin rod and a kitchen scale tell us.")]),
    ("What failed", [
        (T, 3, "What failed"),
        (C, "fail", 15, "This went wrong. [Say in your own words what you expected and what happened.]"),
        (T, 10, "Why? [the reason, with a number measured on ...]\nWhat we changed: [only if it is changed]")]),
    ("What comes next", [
        (T, 3, "What comes next"),
        (P, "next_ways.jpg", 7, "Three ideas for the next version. None of them is built."),
        (C, "next", 10, "The next test is on [day]. The ground decides, not the computer.")]),
    ("Who did what", [
        (T, 3, "Who did what"),
        (C, "print", 10, "We set the goals, made the choices, printed the parts and built them."),
        (C, "measure", 10, "We did the tests and wrote down every number."),
        (T, 12, "An AI tool made most of the drawings, programs, sums and these computer films.\nWe found mistakes in its work: [your example]"),
        (C, "talk", 14, "What does not work yet: nothing has been fired. No rover has been pulled free. The whole dart has not been tested in soil."),
        (T, 7, "GrappStar\nNext: [your next test]")]),
]
MAP = "what_works.png"                                 # "what works for which rover", drawn by somebody else: comes in when it lies in docs/media
OPTIONAL = [                                           # (chapter, clips it needs, parts); they go to the end of the chapter
    ("What we measured", ("table",), [(C, "table", 10, "A small scoop in a tin of salt. A cup of 50 g pulls at it. Does it hold?"), (T, 7, "Small scoop: held in [number] of 10 tries, [day]\nour guess before: 6 of 10")]),
    ("What we measured", ("locked", "free"), [(C, "locked", 8, "A stuck cart in dry sand. Its wheels are locked."), (C, "free", 8, "The same cart, dug in just as deep. Now the wheels can turn."), (T, 7, "Locked: [highest kg, measured on ...]\nFree: [highest kg, measured on ...]")]),
    ("What we measured", ("scoop",), [(C, "scoop", 8, "This scoop is one idea for the next anchor. Does it dig in?")]),
]
RED = "stuck_rover" if os.path.exists(MED + "film/stuck_rover.mp4") else None      # if somebody makes one. g_home3 is the way home of the dart, no rover is stuck in it
STUCK = (A, RED, 0, 4, "A rover can get stuck. Nobody can push it.") if RED else (P, "rover_hero.jpg", 4, "A rover can get stuck. Nobody can push it.")
THROW = (A, "c_flight2", 0.5, 4, "GrappStar throws an anchor on a rope.")
MODEL, LEG = (C, "hand", 6, "Our model of the anchor, for rovers where nobody can go."), (C, "leg", 6, "It can land wrong. The leg turns it over, here by hand.")
OPENING = dict(                                        # three ways to begin the short film, 8 seconds each: (parts, the reason, what comes at 0:13)
    rover=([STUCK, THROW], "Problem first, answer second. Weak: it begins with a computer picture, and this rover is not really stuck. We have no film of a stuck one.", MODEL),
    hand=([(C, "hand", 4, "This is an anchor for stuck rovers."), THROW], "A real thing in a real hand. It shows at once that something was built. Our pick, as soon as shot A is filmed. Weak: the problem is only one word.", LEG),
    words=([(T, 4, "A rover is stuck.\nWho pulls it out?"), THROW], "A question makes people wait for the answer, also without sound. Weak: four seconds without a picture.", MODEL))
SHORT_REST = [
    ("What we measured", [(C, "drill150", 8, "Does the drill pull itself into real soil? We tried it by hand."), (C, "pull", 7, "How much does the soil hold? We pull until it lets go."),
                          (T, 4, "It held [measured on ...]\nOur guess was [...] kg")]),
    ("What failed", [(C, "fail", 5, "This went wrong, and we learned [why].")]),
    ("What comes next", [(T, 4, "Nothing fired yet.\nNext: [your next test]")]),
    ("Who did what", [(T, 4, "We print and test.\nAn AI tool drew and calculated."), (C, "names", 4, "The team: [names of the members]")]),
]


def short_cut(opening="rover"):
    o, _, model = OPENING[opening]; return [("The problem", [*o, (A, "e_drills", 1.5, 5, "It drills in. A winch pulls the rover out.")]), ("What we built", [model])] + [(t, list(p)) for t, p in SHORT_REST]


def long_cut(clips=()):
    """the long film with the parts of all tests that were filmed, and with the map if it is there"""
    out = [(t, list(p)) for t, p in LONG]
    for ch, keys, parts in OPTIONAL:
        if all(k in clips for k in keys): dict(out)[ch].extend(parts)
    if os.path.exists(MED + MAP): dict(out)["What comes next"].insert(1, (P, MAP, 8, "What works for which rover, in dry sand? This map is calculated, not tested."))
    return out


TEXTS = {}                                             # (chapter, text) -> its number, so that a name stays the same when a part before it is left out
for _cut in (LONG, SHORT_REST):
    for _t, _p in _cut:
        for _s in [s for s in _p if s[0] == T and s[2] != _t]: TEXTS[_t, _s[2]] = 1 + sum(k[0] == _t and k[1] in [s[2] for s in _p if s[0] == T] for k in TEXTS)
MUST = dict(hand="the rules want to see a model", talk="the rules want to hear what does not work yet", names="the rules want the names of the members")
WITH = dict(pull=("Long screw, ", "It held "), fail=("Why? ",))      # the texts that tell the result of a shot go with it


def leave_out(cut, keys):
    """the film without these shots: the picture, its sentence, the text with its result, and a chapter that is empty then. The voice text is made from the same list"""
    gone = tuple(w for k in keys for w in WITH.get(k, ())) + (("At 150 g: ",) if {"drill150", "drill1kg"} <= set(keys) else ()); out = []
    for t, p in cut:
        p = [s for s in p if not (s[0] == C and s[1] in keys or s[0] == T and gone and s[2].startswith(gone))]
        if any(not (s[0] == T and s[2] == t) for s in p): out.append((t, p))
    return out


def sid(cut):
    """a name for every part that stays the same when other parts come in or go out: chapter number + clip, or + t1, t2 for texts"""
    out = []; ch = {t: i for i, (t, _) in enumerate(LONG, 1)}
    for t, p in cut:
        n = 0
        for s in p:
            if s[0] == T and cap(s) != t: n = TEXTS.get((t, cap(s)), n + 1)
            x = ("title" if cap(s) == t else f"t{n}") if s[0] == T else os.path.splitext(s[1])[0]
            if s[0] == T and n and any(s[1:] == q[1:] or q[0] == T and s[1] == q[1] and cap(q).split(":")[0] == cap(s).split(":")[0] for _, _, z in OPTIONAL for q in z): x = "x_" + cap(s).split(":")[0].split()[0].lower()
            out.append(f"{ch[t]}.{x}")
    assert len(set(out)) == len(out), out
    return out


LIMIT = dict(long=(180, 298), short=(30, 58))           # shortest and longest we allow; the rules are 300 and 60 (project notes; check the official pages)


def dur(s): return s[3] if s[0] == A else s[1] if s[0] == T else s[2]
def cap(s): return s[2] if s[0] == T else s[-1]


def seconds(cut): return sum(dur(s) for _, p in cut for s in p)


def too_much(name, cut, whole):
    """in plain words, what is wrong with the length after shots were left out; [] = all good. whole: the same film with nothing left out"""
    t, (lo, hi) = seconds(cut), LIMIT[name]; pc = sum(dur(s) for _, p in cut for s in p if s[0] in (A, P)); have = {s[1] for _, p in cut for s in p if s[0] == C}; out = []; say = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
    back = [f"{chr(65 + list(SHOT).index(k))} ({n} s, {SHOT[k][0]})" for k in SHOT for n in [seconds(whole) - seconds(leave_out(whole, [k]))] if n and k not in have]
    if t < lo: out.append(f"The {name} film would be {say(t)}, it must be at least {say(lo)}. {lo - t} seconds are missing.")
    if t > hi: out.append(f"The {name} film would be {say(t)}, it may be {say(hi)} at most.")
    if pc > t / 4: out.append(f"The {name} film would be mostly computer pictures: {pc} of {t} seconds. A quarter is the most we allow. " + ("Write opening = hand, that begins with the real dart." if name == "short" and any(s[1] == "rover_hero.jpg" or s[1] == RED for s in cut[0][1]) else "It needs more real shots."))
    if out and back: out.append("Film one of these after all, and take its letter out of the line: " + "; ".join(back) + ".")
    return out


def check(name, cut):
    t = seconds(cut); lo, hi = LIMIT[name]; assert lo <= t <= hi, (name, t)
    for _, p in cut:
        for s in p:
            n = len(cap(s).replace("\n", " ").split()); assert n <= WPS * dur(s), (name, cap(s), n, "words in", dur(s))
            assert len(cap(s)) < CPS * dur(s), (name, cap(s), "too many letters a second")
    a = sum(dur(s) for _, p in cut for s in p if s[0] in (A, P)); print(f"{name}: {t} s, computer pictures {a} s ({100 * a / t:.0f} %)"); assert a <= t / 4 + 1e-6
    assert sum(dur(s) for s in cut[0][1]) <= 15


# ------------------------------------------------------------------------------------------------ pictures
def font(z, bold=False):
    for d in ("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular"), "/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if bold else "")):
        if os.path.exists(d): return ImageFont.truetype(d, z)
    sys.exit("Liberation Sans or Arial not found")


def wrap(d, t, f, w):
    out = []
    for par in t.split("\n"):
        l = ""
        for x in par.split():
            if d.textlength((l + " " + x).strip(), font=f) > w: out.append(l); l = x
            else: l = (l + " " + x).strip()
        out.append(l)
    return out


def lines(d, x, y, t, f, w, fill="black", center=False, gap=1.25):
    for l in wrap(d, t, f, w):
        d.text((x + (w - d.textlength(l, font=f)) / 2 if center else x, y), l, font=f, fill=fill); y += int(f.size * gap)
    return y


def caption(im, t):
    """white letters on a dark band, inside the safe area; the band is 170 high"""
    d = ImageDraw.Draw(im, "RGBA"); f = font(46, True); ls = wrap(d, t, f, W - 260); assert len(ls) <= 2, (t, len(ls))
    d.rectangle([0, HH - 170, W, HH], fill=(0, 0, 0, 190)); y = HH - 85 - len(ls) * 29
    for l in ls: d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill="white"); y += 58


def overlay(t, label):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(44, True); w = d.textlength(label, font=f)
    d.rectangle([40, 40, 40 + w + 48, 112], fill=(255, 255, 255, 235)); d.text((64, 50), label, font=f, fill="black"); caption(im, t); return im


def screw(d, x0, y0, x1, y1, r=16, n=9, col="#e8702a"):
    L = math.hypot(x1 - x0, y1 - y0); u = ((x1 - x0) / L, (y1 - y0) / L); v = (-u[1], u[0]); d.line([x0, y0, x1, y1], fill=col, width=int(r * .9))
    for i in range(n):
        a = L * (.25 + .7 * i / n); q = r * (1.5 if i < n - 2 else .9); px, py = x0 + u[0] * a, y0 + u[1] * a
        d.line([px - v[0] * q, py - v[1] * q, px + v[0] * q + u[0] * 14, py + v[1] * q + u[1] * 14], fill=col, width=9)


def hand(d, x, y, r=46): d.ellipse([x - r, y - r, x + r, y + r], fill="#e9c3a0", outline="black", width=4); [d.line([x + r * .5, y - 24 + 16 * k, x + r + 22, y - 24 + 16 * k], fill="black", width=4) for k in range(4)]


def dartpic(d, x, y, s=1.0, leg=False):
    d.rounded_rectangle([x, y, x + 330 * s, y + 92 * s], 30, fill="#555d6b", outline="black", width=4); d.polygon([(x + 330 * s, y + 8), (x + 400 * s, y + 32 * s), (x + 400 * s, y + 60 * s), (x + 330 * s, y + 84 * s)], fill="#e8702a", outline="black")
    screw(d, x + 270 * s, y + 62 * s, x + 30 * s, y + 62 * s, 13)
    if leg: d.line([x + 300 * s, y + 6, x + 380 * s, y - 130 * s], fill="#222222", width=14); d.arc([x + 200 * s, y - 190 * s, x + 470 * s, y + 90 * s], 190, 340, fill="#1f5fbf", width=8)


def ruler(d, x, y0, y1):
    d.rectangle([x, y0, x + 40, y1], fill="#f4d21f", outline="black", width=3); [d.line([x, y, x + (24 if k % 5 == 0 else 13), y], fill="black", width=3) for k, y in enumerate(range(int(y1), int(y0), -14))]


def sketch(kind, w=860, h=484):
    """a small drawing of what the phone sees"""
    im = Image.new("RGB", (w, h), "#eaf2fa"); d = ImageDraw.Draw(im); g = 330
    def ground(y=g): d.rectangle([0, y, w, h], fill="#c9ab84"); d.line([0, y, w, y], fill="#7a5c36", width=5)
    def slip(x=w - 190, y=20, t="date"): d.rectangle([x, y, x + 160, y + 82], fill="white", outline="black", width=3); d.text((x + 16, y + 20), t, font=font(30, True), fill="black")
    def table(): d.rectangle([0, 380, w, h], fill="#d8c3a0"); d.line([0, 380, w, 380], fill="#7a5c36", width=5)
    if kind == "drill": ground(); screw(d, 280, 130, 480, 345); hand(d, 262, 112); ruler(d, 600, 110, g); slip()
    elif kind == "fail": ground(); screw(d, 250, 290, 500, 318); d.line([330, 90, 450, 210], fill="#c0392b", width=16); d.line([450, 90, 330, 210], fill="#c0392b", width=16); ruler(d, 620, 110, g); slip()
    elif kind == "dart": table(); dartpic(d, 210, 200); hand(d, 200, 250, 56); ruler(d, 700, 150, 380); slip()
    elif kind == "leg": ground(); dartpic(d, 180, 236, leg=True); hand(d, 585, 90); slip(20, 20, "BY HAND")
    elif kind == "pull":
        ground(); d.rectangle([150, 270, 186, 450], fill="#3d6ea5", outline="black", width=3); d.line([186, 312, 400, 312], fill="#c0392b", width=6)
        d.rectangle([330, 322, 780, 340], fill="#e8dcc0", outline="black", width=2); [d.line([x, 322, x, 334], fill="black", width=2) for x in range(340, 780, 18)]
        d.rounded_rectangle([400, 268, 560, 320], 10, fill="#2c3440"); d.rectangle([425, 278, 520, 310], fill="#bfe6c8"); d.text((460, 280), "?", font=font(26, True), fill="black"); hand(d, 620, 294, 40); slip()
    elif kind == "setup":
        ground(); screw(d, 380, 190, 380, 430, 20, 8, "#3d6ea5"); d.rectangle([340, 176, 420, 204], fill="#3d6ea5", outline="black", width=3); d.line([380, 176, 380, 90], fill="#aab0b6", width=12); hand(d, 380, 70, 44); slip()
    elif kind in ("cart", "scoop"):
        d.rectangle([0, g, w, h], fill="#ead9a4"); d.line([0, g, w, g], fill="#b89a52", width=5)
        if kind == "cart":
            d.rectangle([90, 270, 370, 300], fill="#e8702a", outline="black", width=3); d.rounded_rectangle([130, 210, 330, 270], 16, fill="#8fc4e6", outline="black", width=3)
            for x in (140, 320): d.ellipse([x - 48, g - 48, x + 48, g + 48], fill="#444444", outline="black", width=3); d.ellipse([x - 10, g - 20, x + 10, g], fill="white"); d.rectangle([x - 50, g + 1, x + 50, g + 50], fill="#ead9a4"); d.line([x - 60, g, x + 60, g], fill="#b89a52", width=5)
        else: d.polygon([(150, 330), (300, 420), (330, 372), (210, 300)], fill="#e8702a", outline="black"); d.line([240, 330, 370, 292], fill="#e8702a", width=14)
        d.line([370, 292, 450, 292], fill="#c0392b", width=6); d.rounded_rectangle([450, 268, 610, 318], 10, fill="#2c3440"); d.rectangle([475, 278, 570, 308], fill="#bfe6c8"); d.text((512, 280), "?", font=font(26, True), fill="black"); hand(d, 670, 292, 40)
        d.rectangle([120, 440, 780, 464], fill="#f4d21f", outline="black", width=2); [d.line([x, 440, x, 453], fill="black", width=2) for x in range(134, 780, 18)]; slip()
    elif kind == "salt":
        table(); d.rectangle([90, 230, 560, 380], fill="#efe4d0", outline="#555555", width=10); d.polygon([(230, 262), (300, 320), (330, 262), (290, 232)], fill="#2a78d6", outline="black"); d.line([320, 270, 410, 236], fill="#2a78d6", width=12); d.line([410, 236, 570, 214, 640, 214, 640, 330], fill="black", width=4)
        d.rectangle([554, 206, 652, 222], fill="#444444"); d.polygon([(606, 330), (674, 330), (662, 420), (618, 420)], fill="#f4722f", outline="black"); d.rectangle([110, 392, 540, 414], fill="#f4d21f", outline="black", width=2); [d.line([x, 392, x, 404], fill="black", width=2) for x in range(124, 540, 18)]; slip()
    elif kind == "rod":
        ground(); d.rectangle([400, 150, 414, 420], fill="#8a9096", outline="black"); [d.line([396, y, 418, y], fill="#c0392b", width=5) for y in (290, 330, 370)]
        d.rounded_rectangle([300, 110, 514, 152], 8, fill="#f5f5f5", outline="black", width=4); d.rectangle([350, 118, 440, 144], fill="#bfe6c8"); hand(d, 400, 66, 40); slip()
    elif kind == "form":
        table(); d.polygon([(240, 120), (560, 120), (600, 420), (200, 420)], fill="white", outline="black"); [d.line([245 - k * 6, 165 + k * 42, 562 + k * 6, 165 + k * 42], fill="#888888", width=3) for k in range(6)]
        d.line([520, 330, 640, 210], fill="#1f5fbf", width=12); hand(d, 660, 200, 50)
    elif kind == "hands": table(); dartpic(d, 250, 240, .8); hand(d, 230, 290, 56); hand(d, 600, 250, 56); d.polygon([(480, 190), (590, 236), (580, 252), (476, 204)], fill="#aab0b6", outline="black")
    elif kind == "parts":
        table()
        for x, r in ((250, 84), (430, 56)):
            [d.ellipse([x + (r + 6) * math.cos(a) - 9, 280 + (r + 6) * math.sin(a) - 9, x + (r + 6) * math.cos(a) + 9, 280 + (r + 6) * math.sin(a) + 9], fill="#3d6ea5") for a in [k * math.pi / 10 for k in range(20)]]
            d.ellipse([x - r, 280 - r, x + r, 280 + r], fill="#3d6ea5", outline="black", width=3); d.ellipse([x - 16, 264, x + 16, 296], fill="white", outline="black", width=3)
        d.rounded_rectangle([560, 230, 780, 330], 10, fill="#d8d0bf", outline="black", width=4); slip()
    elif kind == "talk":
        table(); d.ellipse([350, 60, 470, 190], fill="#e9c3a0", outline="black", width=4); d.rounded_rectangle([300, 200, 520, 392], 40, fill="#5b7f9e", outline="black", width=4); dartpic(d, 540, 330, .6); d.rectangle([90, 270, 250, 384], fill="#2c3440", outline="black", width=3)
    elif kind == "names": d.rectangle([0, 0, w, h], fill="white"); d.text((250, 60), "GrappStar", font=font(76, True), fill="black"); [d.line([250, 220 + 70 * k, 610, 220 + 70 * k], fill="#888888", width=5) for k in range(4)]
    d.rectangle([0, 0, w - 1, h - 1], outline="black", width=6); return im


def card(key, secs, t):
    im = Image.new("RGB", (W, HH), "#ffffff"); d = ImageDraw.Draw(im); title, where, who, phone, see, today, kind = (SHOT.get(key) or EXTRA[key])[:7]; no = chr(65 + [*SHOT, *EXTRA].index(key))
    d.rectangle([0, 0, W, 118], fill="#1f3a5f"); d.text((60, 26), f"YOUR SHOT {no}", font=font(58, True), fill="white"); s = f"{secs} seconds"; d.text((W - 60 - d.textlength(s, font=font(58, True)), 26), s, font=font(58, True), fill="white")
    y = lines(d, 60, 165, title, font(58, True), 860, gap=1.15) + 24
    for a, b in (("Where:", where), ("Phone:", phone), ("Who:", who), ("In the picture:", see)): d.text((60, y), a, font=font(34, True), fill="black"); y = lines(d, 60, y + 40, b, font(38), 860, gap=1.15) + 14
    assert y < HH - 175, (key, y)
    im.paste(sketch(kind), (1000, 190)); d.text((1000, 690), "what the phone sees", font=font(32), fill="black"); caption(im, t); return im


def slate(t):
    im = Image.new("RGB", (W, HH), "#1f3a5f"); d = ImageDraw.Draw(im); one = "\n" not in t and len(t) < 30; f = font(150 if len(t) < 40 and "[" not in t and not one else 110 if one else 62, True); ls = wrap(d, t, f, W - 300); step = int(f.size * (1.25 if one else 1.5)); y = (HH - step * len(ls)) / 2
    for l in ls: d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill="white"); y += step
    return im


# ------------------------------------------------------------------------------------------------ films
def run(a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: sys.exit(" ".join(a) + "\n" + r.stderr[-1500:])


ENC = ["-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-g", "48", "-threads", "2", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]


def segment(a):
    i, s, tmp = a; out = f"{tmp}/{i:03d}.mkv"; png = f"{tmp}/{i:03d}.png"; n = dur(s); fr = round(n * FPS)
    own = FILM.get(s[1]) if s[0] == C else None
    if s[0] == A or own:
        ov = Image.new("RGBA", (W, HH), (0, 0, 0, 0)) if own else None
        if own: caption(ov, cap(s)); ov.save(png); src, at = own, 0
        else: overlay(cap(s), "computer animation, not filmed").save(png); src, at = f"{MED}film/{s[1]}.mp4", s[2]
        snd = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", src]).strip()
        have = f"[0:a]aresample=48000,volume={1 if own else 0.35},afade=t=in:d=0.2,afade=t=out:st={n - .4}:d=0.4,apad[m];[m][2:a]amix=inputs=2:duration=longest:normalize=0[a]" if snd else "[2:a]anull[a]"      # a phone film may be mute
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", src, "-i", png, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
             f"[0:v]fps={FPS},scale={W}:{HH}:force_original_aspect_ratio=decrease,pad={W}:{HH}:-1:-1,setsar=1[v];[v][1:v]overlay=0:0[o];{have}",
             "-map", "[o]", "-map", "[a]", "-frames:v", str(fr), "-t", str(n), *ENC, out])
        return out
    if s[0] == P:
        im = Image.open(MED + s[1]).convert("RGB")
        if s[1] == "next_ways.jpg":                    # three drawings one above the other: put them side by side
            q = im.height // 3; three = Image.new("RGB", (im.width * 3, q)); [three.paste(im.crop((0, k * q, im.width, k * q + q)), (k * im.width, 0)) for k in range(3)]; im = three
        k = min(W / im.width, HH / im.height) if s[1] == "next_ways.jpg" else max(W / im.width, HH / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        bg = Image.new("RGB", (W, HH), im.getpixel((3, 3))); bg.paste(im, ((W - im.width) // 2, (HH - im.height) // 2)); ov = overlay(cap(s), "computer picture, not filmed"); bg.paste(ov, (0, 0), ov); bg.save(png)
    elif s[0] == C: card(s[1], s[2], s[3]).save(png)
    else: slate(s[2]).save(png)
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", png, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-frames:v", str(fr), "-t", str(n), "-tune", "stillimage", *ENC, out]); return out


CACHE = None                                           # put_in.py: a folder where finished parts wait for the next time


def kept(a):
    """segment(), but a part that was made before with the same clip and the same words is taken again"""
    i, s, tmp = a
    if not CACHE: return segment(a)
    h = hashlib.sha256(repr(s).encode() + open(__file__, "rb").read()); src = FILM.get(s[1]) if s[0] == C else f"{MED}film/{s[1]}.mp4" if s[0] == A else MED + s[1] if s[0] == P else None
    if src: h.update(open(src, "rb").read())
    f = f"{CACHE}/{h.hexdigest()[:32]}.mkv"
    if not os.path.exists(f): shutil.copy(segment(a), f + f".{i}.part"); os.replace(f + f".{i}.part", f)
    os.utime(f); return f


def level(fn, chain="anull"):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", fn, "-map", "0:a:0", "-af", chain + ",ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i, p = re.findall(r"I:\s+(-?[\d.]+) LUFS", r), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r); return (float(i[-1]) if i and float(i[-1]) > -69 else None), (float(p[-1]) if p else None)


def master(fn):
    """the filter that makes the whole film LOUD, with a limiter so that nothing clips; None when there is no sound at all"""
    i, _ = level(fn)
    if i is None: return "anull"
    g = LOUD - i
    for _ in range(4):                                 # the limiter takes a little away: measure and correct
        ch = f"volume={g:.2f}dB,aresample=192000,alimiter=limit={10 ** ((PEAK - 0.5) / 20):.4f}:attack=5:release=60:level=false,aresample=48000"; j, _ = level(fn, ch)
        if abs(LOUD - j) < 0.3 or g > 40: break
        g += LOUD - j
    return ch


def srt(cut):
    """subtitles: the same words as in the picture, at most 2 lines of 42 letters at a time"""
    ts = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x // 60 % 60, x % 60, round(x % 1 * 1000) % 1000); out, t, n = [], 0.0, 0
    for _, p in cut:
        for s in p:
            text = cap(s).replace("\n", " "); w = text.split(); k = 1
            while True:                                # as few pieces as possible, all about equally long
                parts, l = [], ""
                for i, x in enumerate(w):
                    l = (l + " " + x).strip()
                    if len(parts) < k - 1 and len(" ".join(w[:i + 1])) >= len(text) * (len(parts) + 1) / k: parts.append(l); l = ""
                parts += [l] if l else []
                if all(len(textwrap.wrap(q, 42)) <= 2 for q in parts): break
                k += 1
            whole = sum(map(len, parts)); at = t
            for q in parts:
                d = dur(s) * len(q) / whole; assert len(q) / d < CPS and d >= 1, (q, d); n += 1; out.append(f"{n}\n{ts(at)} --> {ts(at + d - 0.04)}\n" + "\n".join(textwrap.wrap(q, 42)) + "\n"); at += d
            t += dur(s)
    return "\n".join(out)


def film(name, cut, out, voice=None):
    """out (and the subtitles beside it) is only written when the whole film is good. voice: a recording that lies over everything"""
    check(name, cut); segs = [s for _, p in cut for s in p]; want = sum(map(dur, segs)); sub = srt(cut)
    with tempfile.TemporaryDirectory() as tmp:
        with ThreadPoolExecutor(3) as ex: fs = list(ex.map(kept, [(i, s, tmp) for i, s in enumerate(segs)]))
        open(tmp + "/l.txt", "w").write("".join(f"file '{f}'\n" for f in fs)); raw, new = tmp + "/raw.mkv", tmp + "/film.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp + "/l.txt", "-c", "copy", raw])
        if voice:                                      # everything else goes down as soon as somebody speaks
            i, j = level(voice)[0], level(raw)[0]; mix = tmp + "/voice.wav"
            run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", voice, "-filter_complex", f"[1:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={max(-24, min(30, LOUD - i)):.1f}dB,apad,asplit[v][k];[0:a]volume={max(-24, min(24, LOUD - 6 - j)) if j else 0:.1f}dB[b];"
                 f"[b][k]sidechaincompress=threshold=0.01:ratio=20:attack=15:release=500[q];[q][v]amix=inputs=2:duration=first:normalize=0[a]", "-map", "[a]", "-t", str(want), "-c:a", "pcm_f32le", mix])
        snd = mix if voice else raw
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", snd, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", master(snd), "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", str(want), "-movflags", "+faststart", "-map_metadata", "-1", new])
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", new])); mb = os.path.getsize(new) / 1e6; i, p = level(new)
        assert abs(d - want) < 0.15 and (i is None or abs(i - LOUD) < 1.5) and (p is None or p < -0.5), (name, d, i, p)
        shutil.copy(new, out + ".part"); os.replace(out + ".part", out); open(os.path.splitext(out)[0] + ".srt", "w", encoding="utf-8").write(sub)
    print(f"{os.path.basename(out)}: {d:.2f} s, {mb:.1f} MB, {i if i else 0:.1f} LUFS, peak {p if p else 0:.1f} dB")


# ------------------------------------------------------------------------------------------------ three openings
def openings():
    """OPENINGS.png: 8 seconds of each, one picture every 2 seconds, with the reason"""
    im = Image.new("RGB", (1980, 1290), "white"); d = ImageDraw.Draw(im); d.text((30, 18), "Three openings for the 55 second film, 8 seconds each", font=font(44, True), fill="black")
    with tempfile.TemporaryDirectory() as tmp:
        for k, (nm, (parts, why, _)) in enumerate(OPENING.items()):
            y = 90 + k * 395; lines(d, 30, y, f"{k + 1}. " + dict(rover="The stuck rover", hand="The dart in your hand", words="One question in big letters")[nm], font(34, True), 1900); t = 0; at = []
            for i, s in enumerate(parts): at += [(segment((k * 10 + i, s, tmp)), x, t + x) for x in (0.6, 2.6)]; t += dur(s)
            for i, (f, x, sec) in enumerate(at): run(["ffmpeg", "-v", "error", "-y", "-ss", str(x), "-i", f, "-frames:v", "1", "-vf", "scale=464:-1", f"{tmp}/f.png"]); im.paste(Image.open(f"{tmp}/f.png"), (30 + i * 482, y + 48)); d.text((36 + i * 482, y + 312), f"second {sec:.0f}", font=font(24), fill="black")
            lines(d, 180, y + 312, "", font(26), 1700); lines(d, 30, y + 342, why, font(25), 1920, gap=1.1)
    im.save(H + "/OPENINGS.png", optimize=True); print("OPENINGS.png")


# ------------------------------------------------------------------------------------------------ shot list
def shot_list():
    sys.dont_write_bytecode = True; sys.path.insert(0, R + "/testkit/sled/cad"); import make_pdf as M
    from pypdf import PdfReader
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle
    M.fonts(); at = {k: [] for k in SHOT}
    for nm, cut in (("long", long_cut()), ("short", short_cut())):
        t = 0
        for _, p in cut:
            for s in p:
                if s[0] == C: at[s[1]].append(f"{nm} {int(t) // 60}:{int(t) % 60:02d}, {s[2]} s")
                t += dur(s)
    b = M.style("b", fontSize=8.6, leading=9.9, spaceAfter=0); h = M.style("h", fontName="Sans-Bold", fontSize=8.6, leading=9.9, spaceAfter=0); PG = landscape(M.A4); w = PG[0] - 48
    rows = [[Paragraph(x, h) for x in ("Card", "Your shot", "In the film at, for", "Where", "Phone", "Who has the phone", "Must be in the picture", "Today?")]]; col = []
    for i, (k, v) in enumerate(SHOT.items(), 1):
        yes = v[5].startswith("YES"); rows.append([Paragraph(x, b) for x in (chr(64 + i), f"<b>{v[0]}</b>", "<br/>".join(at[k]), v[1], v[3], v[2], v[4], f"<b>{v[5]}</b>" if yes else v[5])]); assert at[k], k
        if yes: col.append(("BACKGROUND", (7, i), (7, i), colors.HexColor("#dcefdc")))
    for i, (k, v) in enumerate(EXTRA.items(), len(SHOT) + 1): rows.append([Paragraph(x, b) for x in (chr(64 + i), f"<b>{v[0]}</b>", f"extra, film {v[7]} s", v[1], v[3], v[2], v[4], v[5])])
    cw = [27, 150, 88, 82, 122, 88, 150, 92]; t = Table(rows, colWidths=[w * x / sum(cw) for x in cw])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, M.K), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 2)] + col))
    p = M.style("p", fontSize=9.2, leading=11.4, spaceAfter=4)
    st = [Paragraph("Shot list: your shots for the two films", M.style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=3)),
          Paragraph("The letters are the ones on the cards in <b>rough_cut_4_minutes.mp4</b> and <b>rough_cut_55_seconds.mp4</b>. Green = you can film it today with what is printed. Film every shot at least twice as long as it is in the film. Phone sideways, no zoom. Card with the date in the first 3 seconds. <b>The same list for the phone, with a countdown and ticks:</b> docs/report/rough_cut/shots.html (one file, works without internet). <b>Send me the clips and the text from that page in the chat, the film comes back.</b>", p), t,
          Paragraph("<b>Never in the picture:</b> school name or shirt, street, house number, letters, faces without a yes. <b>Glasses on</b> for every pull. Nobody in line with the cord. No battery and no springs in any of these shots. "
                    "<b>F and G are the practice pull before round 1, it does not count.</b> In the pulls that count the piece must not be in the picture: only the scale and the slip with the number. "
                    "<b>[measured on ...]</b> in the films is a gap: only a number from your own form goes in, with its date. All words are a draft, the competition wants your own. O to R come into the long film by themselves when the clip is there. <b>A shot you can not film (C behind door NO, F and G after a week of rain)? Send me the line: leave out = C.</b> A, M and N must stay.", M.style("q", fontSize=9.2, leading=11.4, spaceBefore=6, spaceAfter=0))]
    out = H + "/SHOT_LIST.pdf"; SimpleDocTemplate(out, pagesize=PG, leftMargin=24, rightMargin=24, topMargin=18, bottomMargin=14, title="Shot list", author="", invariant=1).build(st)
    n = len(PdfReader(out).pages); print("SHOT_LIST.pdf", n, "page"); assert n == 1


OUT = dict(long=H + "/rough_cut_4_minutes.mp4", short=H + "/rough_cut_55_seconds.mp4")
if __name__ == "__main__":
    what = sys.argv[1:] or ["pdf", "openings", "long", "short"]
    if "pdf" in what: shot_list()
    if "long" in what: film("long", long_cut(), OUT["long"])
    if "short" in what: film("short", short_cut(), OUT["short"])
    if "openings" in what: openings()
    if "frames" in what:
        os.makedirs(H + "/check", exist_ok=True)
        for k, f in OUT.items(): run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "fps=1/5:start_time=0,scale=640:-1", H + f"/check/{k}_%03d.png"])
