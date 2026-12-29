#!/usr/bin/env python3
"""The two pages that come first: TODAY (now, no launcher part is printed) and TODAY_2 (after the answer of the police the launcher starts: the short key test, then the first big plate).

    kedge/.venv/bin/python docs/build/make_today.py          writes TODAY.md, TODAY.pdf, TODAY_2.md, TODAY_2.pdf in docs/build

One page each, black Liberation Sans or Arial, one picture for each job. Time and weight of the first plate come from base/print_sets/ready/ready.json,
its picture from base/print_sets/pictures. Needs playwright. The words are here: change them here, never in the four files."""
import hashlib
import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "base"), HERE]
from make_student_set import where          # noqa: E402   how a sheet is named: folder and file
from tools.ready_to_print import RULE          # noqa: E402   the rule for every print, the same words on all sheets
PLATE = "1_launcher_by_hand_PLA_1_of_7_with_brim"
CARD = "base/stages/0_measuring_card/measuring_card.3mf"
GARDEN = "docs/next_version/anchor_tests/GARDEN_PULL_TEST_plate_PLA.3mf"
BITE = "docs/next_version/drill_bite/BITE_TEST.pdf"
GARDEN_MD = "docs/next_version/anchor_tests/GARDEN_PULL_TEST.md"


PLATE_A, PLATE_B = "1_launcher_by_hand_PLA_1a_winch_turning_parts", "1_launcher_by_hand_PLA_1b_winch_frame_and_crank"          # the plate is printed in two halves; its picture is still the whole one
KEYS = "0_try_the_keys_first_PLA_with_brim"


def words():
    ready = json.load(open(os.path.join(ROOT, "base/print_sets/ready/ready.json"), encoding="utf-8"))
    r, ra, rb = (ready[p + ".3mf"] for p in (PLATE, PLATE_A, PLATE_B))
    assert ra["parts"] + rb["parts"] == r["parts"]
    tg = lambda q: (lambda m: f"**{m // 60} h {m % 60:02d} and {q['grams']:.0f} g**")(5 * round(q["time_h"] * 12))
    count = "zero one two three four five six seven eight nine ten eleven twelve".split()[r["parts"]]
    SCREW = "docs/next_version/set_before/machine/FIRST_HOUR_plate_PLA.3mf"
    plates = json.load(open(os.path.join(ROOT, "docs/next_version/faster_print/print_these_next/list.json"), encoding="utf-8"))["plates"]          # names, minutes and grams of the zip move, so they are read
    hm = lambda m: f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} minutes"
    first, rest = [p for p in plates if p["source"].split("#")[0] == GARDEN]
    assert "thick_stick" in first["source"] and "long_screw" in first["source"] and "middle_stick" in first["source"], first["source"]
    zipped = {p["source"]: p["file"] for p in plates}
    small = [p["minutes"] for p in plates if p["source"] == SCREW][0]
    for f in (CARD, GARDEN, BITE, f"base/print_sets/ready/{PLATE_A}.3mf", f"base/print_sets/ready/{PLATE_B}.3mf"):
        assert os.path.exists(os.path.join(ROOT, f)), f
    g_md = open(os.path.join(ROOT, GARDEN_MD), encoding="utf-8").read()                    # settings, time and weight as the guide of the garden test says them
    for w in ("**0.28 mm**", "**4 walls**", "**15 % grid**", "**brim 5 mm**", "**no supports**", "**4.0 hours and 132 g**"):
        assert w in g_md, ("the guide of the garden test has changed", w)
    now = dict(
        title="Today: one drill, one print, five photos",
        lead="First: one printed drill in the garden, 20 minutes, by hand. Then start a print.",
        lead2=f"First read 03_Small_tests_card (safety) and sign Drill_test page 3. No battery, no springs, no soldering. **The launcher waits: {where('3')}.**",
        jobs=[("Now: does one drill bite?", ("bite.png", "Which way to turn the drill"),
               ["Take one of the two big pointed screws of the plastic dart you printed, a kitchen scale, cardboard, a ruler, a phone. **Where? An adult shows a spot without cables or pipes, or use a bucket of garden soil. No cable plans yet: at 5 cm stop, that is enough and a yes.**",
                "Point on the ground, drill leaning about 45 degrees. Push a little (150 g) and turn slowly, up to 40 turns (two dents on the thick end: turn right, one: left). Film it. **Past 2 cm and still going: ONE yes of 3.** Never push harder than 1 kg. Form: 05_Does_one_drill_bite."]),
              ("Print the garden plate", ("garden_pieces.png", "The nine pieces for the garden test"),
               [f"File: `{first['file']}` in `docs/next_version/faster_print/Print_these_next.zip` (its list: 00_READ_THIS_FIRST). PLA, {hm(first['minutes'])}, {first['grams']:.0f} g. **Open as project**, change nothing, slice, print.",
                f"Next: the same file once more, spares for the garden. Then `{zipped[SCREW]}`, {small} minutes: its test, sheet Small_screw, is for a free hour. `{rest['file']}` can wait."]),
              ("While it prints: one photo, five things, one ruler", ("five_things.svg", "Five things and a ruler on white paper"),
               [["White paper on the table. Lay on it: the steel ring bearing, two screws, two brass inserts, the small computer board, the motor driver. **One is missing? Photo without it, and write which.**",
                 "Put a ruler beside them.", "Phone straight above, 40 cm high. One photo. You measure nothing."]]),
              ("After the plate: white card, four motor photos", ("motor_in_card.jpg", "The motor lies in the card"),
               [f"File: `{zipped[CARD]}` in the same zip. White PLA, 1 hour. More: 07_Photos.", ["Unplug the wiper motor. Steel cover off, keep its screws. Wipe the grease off the top edge and off the white wheel.",
                 "Lay the motor in the card, open side up. The four big corner holes stay free.",
                 "Photos from 40 cm, no flash, the whole card in the picture: from above, from the left, from the front. Do not move anything in between.",
                 "Then steel cover and screws in the card, the fourth photo, from above. If the white wheel lifts out easily, a fifth: the wheel upside down in the card."]])],
        done=["Drill test", "Garden plate", "Photo of five things", "White card", "Four photos"],
        end=["**Send the film and all photos in the chat. Then stop.** Job 4 can wait until tomorrow.",
             f"Drill test done? Your plan: {where('2')}. For an adult today: 01_For_a_parent."],
        small="Printing times are calculated. The pictures are drawn by a computer.")
    f = json.load(open(os.path.join(ROOT, "base/print_sets/ready/ready.json"), encoding="utf-8"))[KEYS + ".3mf"]
    t1, g1 = f"{10 * round(f['time_h'] * 6)} minutes", f"{f['grams']:.0f} g"
    two = dict(
        title="The launcher starts: 50 minutes first",
        lead="Only after a written yes from the police and when both competitions are handed in. First a very small print, then the winch, two big ones.",
        lead2=f"Drill test said NO? Then not yet: read your plan, {where('2')}. **Launcher files from before 24 December (evening) are wrong: throw them away.**",
        jobs=[("First: try the keys", ("try_keys.jpg", "The four pieces of the key test"),
               [f"File: `base/print_sets/ready/{KEYS}.3mf`. Drag it into Bambu Studio, **Open as project**, change nothing, slice, print. PLA, about **{t1} and {g1}**.",
                "Then the sheet `Try_the_keys` with one steel bearing (47 mm wide, 20 mm hole). **All three good? Go on.** Not: stop, send a photo."]),
              ("What the two small keys are for", ("keys.jpg", "Turn the key until one nose fits the slot of the steel bearing"),
               ["Each one joins a steel bearing to its gear. Without it the gear does not turn along. One nose is wide, one is narrow: use the one that fits the slot. Tiny, so do not lose them."]),
              ("All three good? Then the winch", ("first_plate.jpg", f"The {count} parts of the first plate"),
               [f"First: `base/print_sets/ready/{PLATE_A}.3mf`, about {tg(ra)}. Then `{PLATE_B}.3mf`, about {tg(rb)}. **Open as project**, change nothing, slice.",
                "PLA. **Stop only when it is more than a quarter off,** then send a photo. (Roll says Bambu PLA Basic? Choose that: up to a third less time.) Is there 100 g more than that on the roll? Print.", f"**{RULE}**"]),
              ("The day after: the winch in your hand", ("winch_test.jpg", "The finished winch lifts a bottle. That is the goal"),
               ["Let the plate get cold. Take the sheet `The_winch_evening`: clean, build, try, first pull. You turn a crank and the drum turns along. Turn back, and the drum is free."])],
        done=["Keys printed", "All three good", "Winch, both prints"],
        end=["**Then stop.** Nothing on this page is printed before both hand-ins **and a written yes from the police,** also not the keys. No spring goes on before BOOK_1 says so, and an adult is there."],
        small="Times and weights are calculated. The pictures are drawn by a computer.")
    return {"TODAY": now, "TODAY_2": two}


def md(d):
    o = [f"# {d['title']}", "", f"**{d['lead']}**", "", d["lead2"], ""]
    for i, (h, pic, body) in enumerate(d["jobs"], 1):
        o += [f"### {i}. {h}", ""] + ([f"![{pic[1]}](today/{pic[0]})", ""] if pic else [])
        for b in body:
            o += [f"{k}. {x}" for k, x in enumerate(b, 1)] if isinstance(b, list) else [b]
            o += [""]
    o += ["### Done?", ""] + [f"- [ ] {x}" for x in d["done"]] + [""] + [y for x in d["end"] for y in (x, "")] + [d["small"], ""]
    return "\n".join(o)


CSS = """@page{size:A4;margin:10mm 14mm}*{box-sizing:border-box}body{font:11pt/1.26 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}
h1{font-size:22pt;line-height:1.15;margin:0 0 2mm}.lead{font-size:13.5pt;font-weight:bold;margin:0 0 1mm}.l2{font-size:12pt;margin:0 0 3mm}
.s{display:grid;grid-template-columns:1fr 56mm;gap:5mm;border-top:1.5pt solid #000;padding:2.4mm 0}.w{grid-template-columns:1fr}.big{grid-template-columns:1fr 78mm}
h2{font-size:14pt;margin:0 0 1mm}p,ol{margin:0 0 1.4mm}ol{padding-left:5.5mm}.s img{width:100%;max-height:36mm;object-fit:contain;align-self:center}.big img{max-height:75mm}
code{font:bold 10.5pt "Liberation Sans",Arial;overflow-wrap:anywhere}.b{border-top:1.5pt solid #000;padding-top:2.6mm}.t span{margin-right:7mm;white-space:nowrap}
.k{display:inline-block;width:3.6mm;height:3.6mm;border:1.2pt solid #000;margin-right:2mm;vertical-align:-.4mm}small{font-size:9.5pt}"""


def page(d):
    def x(t):
        t = html.escape(t, quote=False).replace("    ", " &nbsp;&nbsp; ")
        t = re.sub(r"`([^`]+)`", lambda m: "<code>" + m[1].replace("/", "/<wbr>") + "</code>", t)
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    big = len(d["jobs"]) < 4
    o = [f"<!DOCTYPE html><html lang=en><meta charset=utf-8><title>{d['title']}</title><style>{CSS}</style><h1>{d['title']}</h1><p class=lead>{x(d['lead'])}</p><p class=l2>{x(d['lead2'])}</p>"]
    for i, (h, pic, body) in enumerate(d["jobs"], 1):
        o.append(f"<div class='s {'' if pic else 'w'} {'big' if big and pic else ''}'><div><h2>{i}. {h}</h2>")
        for b in body:
            o.append("<ol>" + "".join(f"<li>{x(q)}" for q in b) + "</ol>" if isinstance(b, list) else f"<p>{x(b)}</p>")
        o.append("</div>" + (f"<img src='today/{pic[0]}'>" if pic else "") + "</div>")
    o.append("<div class=b><p class=t>" + "".join(f"<span><i class=k></i>{q}</span>" for q in d["done"]) + "</p>" + "".join(f"<p>{x(q)}</p>" for q in d["end"]) + f"<small>{d['small']}</small></div>")
    return "".join(o)


def keys():
    """The two noses of the small key, big: both halves of the sheet's picture, without its small labels."""
    from PIL import Image, ImageDraw, ImageFont
    k = Image.open(os.path.join(ROOT, "base/stages/4_launcher/img/key.jpg")).convert("RGB")
    f = next(p for p in ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf") if os.path.exists(p))
    o = Image.new("RGB", (620, 310), "white")
    d = ImageDraw.Draw(o)
    for x, cx, t in ((0, 408, "wide nose"), (315, 924, "narrow nose")):
        o.paste(k.crop((cx - 150, 262, cx + 150, 530)), (x, 0))
        d.text((x + 150, 288), t, font=ImageFont.truetype(f, 32), fill="black", anchor="mm")
    o.save(os.path.join(HERE, "today", "keys.jpg"), quality=90)


def main():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    from PIL import Image
    im = Image.open(os.path.join(ROOT, "base/print_sets/pictures", PLATE + ".jpg")).convert("RGB")      # the picture follows the drawing
    im.thumbnail((900, 900))
    im.save(os.path.join(HERE, "today", "first_plate.jpg"), quality=88)
    shutil.copy(os.path.join(ROOT, "base/print_sets/pictures/try_the_keys_parts.jpg"), os.path.join(HERE, "today", "try_keys.jpg"))
    keys()
    shutil.copy(os.path.join(ROOT, "base/stages/3_winch_by_hand/img/bench.jpg"), os.path.join(HERE, "today", "winch_test.jpg"))
    with sync_playwright() as p:
        exe = "/opt/pw-browsers/chromium"
        b = p.chromium.launch(**({"executable_path": exe} if os.path.exists(exe) else {}))
        for n, d in words().items():
            with open(os.path.join(HERE, n + ".md"), "w", encoding="utf-8") as f:
                f.write(md(d))
            tmp = os.path.join(HERE, f".{n}.html")
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(page(d))
            q = b.new_page()
            q.goto("file://" + tmp)
            q.pdf(path=os.path.join(HERE, n + ".pdf"), prefer_css_page_size=True, print_background=True)
            with open(os.path.join(HERE, n + ".pdf"), "r+b") as h:       # no build time in the file: the same text makes the same file
                t = re.sub(rb"(/(?:CreationDate|ModDate) \(D:)\d{14}", rb"\g<1>20260101000000", h.read()); h.seek(0); h.write(t)
            os.remove(tmp)
            k = len(PdfReader(os.path.join(HERE, n + ".pdf")).pages)
            assert k == 1, (n, "must be one page, is", k)
            print("written", n)
        b.close()


if __name__ == "__main__":
    main()
