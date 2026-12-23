#!/usr/bin/env python3
"""Rough cut of both competition films, and the shot list, all from the lists below.

    kedge/.venv/bin/python docs/report/rough_cut/rough_cut.py            both films and SHOT_LIST.pdf (about 1 minute)
    ... rough_cut.py pdf | long | short | frames                         only one of them; frames: one picture every 5 seconds into FOLDER/check

Needs ffmpeg, Pillow, reportlab, pypdf. Real shots go in with put_in.py, nobody has to change anything here.
Everything that moves is one of our own computer films (docs/media/film). Nothing is downloaded. The only sound is the computed sound of these films, quiet."""
import hashlib
import math
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../..")
MED = R + "/docs/media/"
W, HH, FPS = 1920, 1080, 24
WPS = 2.5                                              # words a second that can be read
FILM = {}                                              # own shots: key of a card -> file

# the student's shots: key -> (title, where, who has the phone, phone, what must be in the picture, today?, drawing)
SHOT = dict(
    hand=("the plastic dart in your hand, turned slowly", "table, window light", "helper holds it", "50 cm in front, a little above", "whole dart, both drills, the leg, a ruler", "YES", "dart"),
    leg=("the leg turns the dart over, moved by hand", "short grass or towel", "on a stand", "as high as the dart, 80 cm to the side", "whole dart, your hand, card MOVED BY HAND", "YES, if it is cleaned and put together dry", "leg"),
    parts=("launcher parts that are really printed by then", "table", "helper holds it", "from above, 60 cm", "only real parts, card with the date", "no, first the new files", "parts"),
    drill150=("drill turned into the ground by hand, push 150 g", "garden, not dug", "on a stand, helper starts it", "level with the ground, 40 cm to the side", "drill, ruler standing beside it, card with date, soil and push", "YES", "drill"),
    drill1kg=("the same drill, the same way, push 1 kg", "garden, not dug", "on a stand, helper starts it", "level with the ground, 40 cm to the side", "drill, ruler, card with the new push", "YES", "drill"),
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
# the sand day: worth filming, but without a place in the rough cuts yet. The letters go on after SHOT; key -> (as above, seconds)
SAND = dict(
    locked=("stuck cart, wheels LOCKED, one whole pull", "dry sand", "helper walks beside it", "50 cm from the scale, not in line with the cord", "scale, wheels, ruler, slip with LOCKED, round and date", "no: cart, sand and an adult", "cart", 40),
    free=("the same cart, wheels FREE, one whole pull", "dry sand", "helper walks beside it", "50 cm from the scale, not in line with the cord", "scale, wheels, ruler, slip with FREE, round and date", "no: cart, sand and an adult", "cart", 40),
    scoop=("the scoop digs in, one whole pull of 120 cm", "dry sand", "helper walks beside it", "50 cm from the scale, not in line with the cord", "scoop, scale, ruler, smooth sand before, hole after, date", "no: scoop (4.4 h), sand and an adult", "scoop", 120),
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
        (C, "drill1kg", 8, "The same drill with 1 kilogram."),
        (T, 7, "At 150 g: [mm deep, measured on ...]\nAt 1 kg: [mm deep, measured on ...]"),
        (C, "setup", 10, "How much does the soil hold? We made five shapes and wrote down our guess first."),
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
        (T, 7, "GrappStar\nDesigned and calculated. Now we measure.")]),
]
SHORT = [
    ("The problem", [(P, "rover_hero.jpg", 5, "A rover can get stuck far away. Nobody can push it."),
                     (A, "c_flight2", 0.5, 4, "GrappStar throws an anchor on a rope."), (A, "e_drills", 2, 4, "It drills in. A winch pulls the rover out.")]),
    ("What we built", [(C, "hand", 6, "Our model of the anchor, for rovers where nobody can go.")]),
    ("What we measured", [(C, "drill150", 8, "Does the drill pull itself into real soil? We tried it by hand."), (C, "pull", 7, "How much does the soil hold? We pull until it lets go."),
                          (T, 4, "It held [measured on ...]\nOur guess was [...] kg")]),
    ("What failed", [(C, "fail", 5, "This went wrong, and we learned [why].")]),
    ("What comes next", [(T, 4, "Nothing fired yet.\nNext: the whole anchor in soil.")]),
    ("Who did what", [(T, 4, "We built and tested.\nAn AI tool drew and calculated."), (C, "names", 4, "The team: [names of the members]")]),
]
LIMIT = dict(long=(240, 180, 300), short=(55, 0, 60))   # wanted, shortest and longest allowed (project notes; check the official pages)


def dur(s): return s[3] if s[0] == A else s[1] if s[0] == T else s[2]
def cap(s): return s[2] if s[0] == T else s[-1]


def check(name, cut):
    t = sum(dur(s) for _, p in cut for s in p); want, lo, hi = LIMIT[name]; assert t == want and lo <= t <= hi, (name, t)
    for _, p in cut:
        for s in p:
            n = len(cap(s).replace("\n", " ").split()); assert n <= WPS * dur(s), (name, cap(s), n, "words in", dur(s))
    a = sum(dur(s) for _, p in cut for s in p if s[0] in (A, P)); print(f"{name}: {t} s, computer pictures {a} s ({100 * a / t:.0f} %)"); assert a <= t / 4 + 1e-6 or name == "short"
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
    im = Image.new("RGB", (W, HH), "#ffffff"); d = ImageDraw.Draw(im); title, where, who, phone, see, today, kind = SHOT[key]; no = chr(65 + list(SHOT).index(key))
    d.rectangle([0, 0, W, 118], fill="#1f3a5f"); d.text((60, 26), f"YOUR SHOT {no}", font=font(58, True), fill="white"); s = f"{secs} seconds"; d.text((W - 60 - d.textlength(s, font=font(58, True)), 26), s, font=font(58, True), fill="white")
    y = lines(d, 60, 165, title, font(58, True), 860, gap=1.15) + 24
    for a, b in (("Where:", where), ("Phone:", phone), ("Who:", who), ("In the picture:", see)): d.text((60, y), a, font=font(34, True), fill="black"); y = lines(d, 60, y + 40, b, font(38), 860, gap=1.15) + 14
    assert y < HH - 175, (key, y)
    im.paste(sketch(kind), (1000, 190)); d.text((1000, 690), "what the phone sees", font=font(32), fill="black"); caption(im, t); return im


def slate(t):
    im = Image.new("RGB", (W, HH), "#1f3a5f"); d = ImageDraw.Draw(im); one = "\n" not in t and len(t) < 30; f = font(110 if one else 62, True); ls = wrap(d, t, f, W - 300); step = int(f.size * (1.25 if one else 1.5)); y = (HH - step * len(ls)) / 2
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


def film(name, cut, out):
    """out is only written when the whole film is good"""
    check(name, cut); segs = [s for _, p in cut for s in p]
    with tempfile.TemporaryDirectory() as tmp:
        with ThreadPoolExecutor(3) as ex: fs = list(ex.map(kept, [(i, s, tmp) for i, s in enumerate(segs)]))
        open(tmp + "/l.txt", "w").write("".join(f"file '{f}'\n" for f in fs))
        new = tmp + "/film.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp + "/l.txt", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-map_metadata", "-1", new])
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", new])); mb = os.path.getsize(new) / 1e6
        assert abs(d - LIMIT[name][0]) < 0.15 and d <= LIMIT[name][2], (name, d)
        shutil.copy(new, out + ".part"); os.replace(out + ".part", out)
    print(f"{os.path.basename(out)}: {d:.2f} s, {mb:.1f} MB")


# ------------------------------------------------------------------------------------------------ shot list
def shot_list():
    sys.dont_write_bytecode = True; sys.path.insert(0, R + "/testkit/sled/cad"); import make_pdf as M
    from pypdf import PdfReader
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle
    M.fonts(); at = {k: [] for k in SHOT}
    for nm, cut in (("long", LONG), ("short", SHORT)):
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
    for i, (k, v) in enumerate(SAND.items(), len(SHOT) + 1): rows.append([Paragraph(x, b) for x in (chr(64 + i), f"<b>{v[0]}</b>", f"not in the films yet, {v[7]} s", v[1], v[3], v[2], v[4], v[5])])
    cw = [27, 150, 88, 82, 122, 88, 150, 92]; t = Table(rows, colWidths=[w * x / sum(cw) for x in cw])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, M.K), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 2)] + col))
    p = M.style("p", fontSize=9.2, leading=11.4, spaceAfter=4)
    st = [Paragraph("Shot list: your shots for the two films", M.style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=3)),
          Paragraph("The letters are the ones on the cards in <b>rough_cut_4_minutes.mp4</b> and <b>rough_cut_55_seconds.mp4</b>. Green = you can film it today with what is printed. Film every shot at least twice as long as it is in the film. Phone sideways, no zoom. Card with the date in the first 3 seconds. <b>The same list for the phone, with a countdown and ticks:</b> docs/report/rough_cut/shots.html (one file, works without internet).", p), t,
          Paragraph("<b>Never in the picture:</b> school name or shirt, street, house number, letters, faces without a yes. <b>Glasses on</b> for every pull. Nobody in line with the cord. No battery and no springs in any of these shots. "
                    "<b>F and G are the practice pull before round 1, it does not count.</b> In the pulls that count the piece must not be in the picture: only the scale and the slip with the number. "
                    "<b>[measured on ...]</b> in the films is a gap: only a number from your own form goes in, with its date. All words are a draft, the competition wants your own.", M.style("q", fontSize=9.2, leading=11.4, spaceBefore=6, spaceAfter=0))]
    out = H + "/SHOT_LIST.pdf"; SimpleDocTemplate(out, pagesize=PG, leftMargin=24, rightMargin=24, topMargin=18, bottomMargin=14, title="Shot list", author="", invariant=1).build(st)
    n = len(PdfReader(out).pages); print("SHOT_LIST.pdf", n, "page"); assert n == 1


OUT = dict(long=H + "/rough_cut_4_minutes.mp4", short=H + "/rough_cut_55_seconds.mp4")
if __name__ == "__main__":
    what = sys.argv[1:] or ["pdf", "long", "short"]
    if "pdf" in what: shot_list()
    if "long" in what: film("long", LONG, OUT["long"])
    if "short" in what: film("short", SHORT, OUT["short"])
    if "frames" in what:
        os.makedirs(H + "/check", exist_ok=True)
        for k, f in OUT.items(): run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "fps=1/5:start_time=0,scale=640:-1", H + f"/check/{k}_%03d.png"])
