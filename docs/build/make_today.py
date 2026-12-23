#!/usr/bin/env python3
"""The two pages that come first: TODAY (now, no launcher part is printed) and TODAY_2 (goes out when the new launcher files are there).

    kedge/.venv/bin/python docs/build/make_today.py          writes TODAY.md, TODAY.pdf, TODAY_2.md, TODAY_2.pdf in docs/build

One page each, black Liberation Sans or Arial, one picture for each job. Time and weight of the first plate come from base/print_sets/ready/ready.json,
its picture from base/print_sets/pictures. Needs playwright. The words are here: change them here, never in the four files."""
import html
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PLATE = "1_launcher_by_hand_PLA_1_of_7_with_brim"
CARD = "base/stages/0_measuring_card/measuring_card.3mf"


def words():
    r = json.load(open(os.path.join(ROOT, "base/print_sets/ready/ready.json"), encoding="utf-8"))[PLATE + ".3mf"]
    m = 5 * round(r["time_h"] * 12)
    t, g = f"{m // 60} h {m % 60:02d}", f"{r['grams']:.0f} g"
    for f in (CARD, f"base/print_sets/ready/{PLATE}.3mf", "testkit/protocols/T9_stick.pdf"):
        assert os.path.exists(os.path.join(ROOT, f)), f
    now = dict(
        title="Today: one small print, four photos, one stick",
        lead="First: print the white card (1 hour). Then do jobs 2, 3 and 4.",
        lead2="No battery, no springs, no soldering. **Print no launcher part yet:** some files are being repaired.",
        jobs=[("Now: print the white card", None, [f"File: `{CARD}`", "Open it in Bambu Studio. Choose the printer X2D with the 0.4 nozzle, white PLA and 0.2 mm layers. No supports. Print."]),
              ("While it prints: measure one brass insert", ("insert.svg", "A brass insert: how wide, how long"),
               ["An insert is a small brass ring with a thread inside. Hold one to a ruler. Write it here:", "**wide: ............ mm    long: ............ mm**",
                "About 4 wide: good. About 5 wide: the holes in the plans are too small. Melt nothing in."]),
              ("The card is ready: four photos of the wiper motor", ("motor_in_card.jpg", "The motor lies in the card"),
               [["Unplug the motor. Take the round steel cover off, keep its screws. Wipe the grease off the top edge and off the top of the white wheel.",
                 "Lay the motor in the card, open side up. The four big corner holes stay free.",
                 "Photos from 40 cm, no flash, the whole card in the picture: from above, from the left, from the front. Do not move anything in between.",
                 "Now lay the steel cover and its screws in the card. One photo from above."]]),
              ("In the garden: pull a stick", ("stick.svg", "The stick in the ground, the scale pulls level"),
               ["You need a round stick 20 mm thick, a luggage scale, a cord, a ruler and glasses. Nobody stands behind you.",
                "Push the stick 100 mm deep. Loop the cord round it right at the ground. Pull level and slowly until it tips. Write the highest number. Ten times, each in a fresh spot. Still stands at 20 kg: stop.",
                "Sheet with the table: `testkit/protocols/T9_stick.pdf`"])],
        done=["Card printed", "Insert measured", "Four photos", "Ten pulls"],
        end=["**Send the photos and all numbers in the chat. Then stop.**", "Ask an adult to send the letter to the police now, the answer takes time: `docs/safety/LETTER_FIREARMS_REGISTRY.md`"],
        small="The pictures of the motor and the stick are made by a computer.")
    two = dict(
        title="Today: start the first big plate",
        lead="Start one print. It runs all night.",
        lead2="**Only when somebody told you in the chat: the new launcher files are there.** Do not use older files, they are wrong.",
        jobs=[("Before bed: start the plate", ("first_plate.jpg", "The seven parts of the first plate"),
               [f"File: `base/print_sets/ready/{PLATE}.3mf`", f"Drag it into Bambu Studio. Choose **Open as project**. Change nothing. Slice. It must say about **{t} and {g}**. Print.",
                "Another number: do not print, send a photo of the screen."]),
              ("Put these on the table for tomorrow", None,
               ["A sharp knife, the key for the small screws, 3 small screws (M3 x 8), vaseline, a ruler, a bank card, the kitchen scale, and the two steel rings (47 mm wide, 20 mm hole)."]),
              ("Tomorrow: the winch in your hand", ("winch_test.jpg", "The finished winch lifts a bottle. That is the goal of this week"),
               ["Let the plate get cold. Then open `BOOK_1_launcher_by_hand` at page 4: clean, check, build, test.", "At the end you turn a crank and the drum turns along. Turn back, and the drum is free."])],
        done=["Plate is printing", "Tools on the table"],
        end=["**Then stop.** The next plate starts only when all checks of this one are ticked."],
        small="Time and weight are calculated. The pictures are made by a computer.")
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


CSS = """@page{size:A4;margin:11mm 14mm}*{box-sizing:border-box}body{font:11.5pt/1.34 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}
h1{font-size:22pt;line-height:1.15;margin:0 0 2mm}.lead{font-size:13.5pt;font-weight:bold;margin:0 0 1mm}.l2{font-size:12pt;margin:0 0 3mm}
.s{display:grid;grid-template-columns:1fr 56mm;gap:5mm;border-top:1.5pt solid #000;padding:2.4mm 0}.w{grid-template-columns:1fr}.big{grid-template-columns:1fr 78mm}
h2{font-size:14pt;margin:0 0 1mm}p,ol{margin:0 0 1.4mm}ol{padding-left:5.5mm}.s img{width:100%;max-height:44mm;object-fit:contain;align-self:center}.big img{max-height:75mm}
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


def main():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    from PIL import Image
    im = Image.open(os.path.join(ROOT, "base/print_sets/pictures", PLATE + ".jpg")).convert("RGB")      # the picture follows the drawing
    im.thumbnail((900, 900))
    im.save(os.path.join(HERE, "today", "first_plate.jpg"), quality=88)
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
            os.remove(tmp)
            k = len(PdfReader(os.path.join(HERE, n + ".pdf")).pages)
            assert k == 1, (n, "must be one page, is", k)
            print("written", n)
        b.close()


if __name__ == "__main__":
    main()
