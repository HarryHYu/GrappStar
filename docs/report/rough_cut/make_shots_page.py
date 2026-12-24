#!/usr/bin/env python3
"""shots.html: the shot list for the phone, one file without anything from outside. The shots come from rough_cut.py, the page itself is shots_page.html.
    kedge/.venv/bin/python docs/report/rough_cut/make_shots_page.py        then:  node docs/report/rough_cut/test_shots.js"""
import base64
import io
import json
import os

import rough_cut as r

H = os.path.dirname(os.path.abspath(__file__))
FLAGS = [dict(key="dart", text="Dart printed", reason="The dart has to be printed first."),
         dict(key="dry", text="Dart cleaned and put together, no battery", reason="The dart has to be cleaned and put together first."),
         dict(key="rod", text="8 mm steel rod found", reason="Only if you like. The nail is not in the plan any more."),
         dict(key="drill", text="Drill test done", reason="Do the drill test first."),
         dict(key="plate", text="Garden plate printed", reason="The garden plate has to be printed first, about 5 hours."),
         dict(key="cart", text="Cart ready: from home, or printed (8 hours)", reason="You need a cart with four wheels, from home or printed (8 hours)."),
         dict(key="scoop", text="Scoop printed (4.4 hours)", reason="The scoop has to be printed first, 4.4 hours."),
         dict(key="salt", text="Small sharp scoop printed (42 minutes), tin and salt there", reason="You need the small sharp scoop (42 minutes), a tin and 2.5 kg of salt."),
         dict(key="sand", text="Dry sand to go to, with an adult", reason="You need a place with deep dry sand, an owner who says yes, and an adult."),
         dict(key="parts", text="Launcher parts printed", reason="No launcher part is printed yet. Print the repaired parts first.")]
NEEDS = dict(hand=["dart"], leg=["dart", "dry"], parts=["parts"], drill150=["dart"], drill1kg=["dart"], setup=["plate"], pull=["plate"], rod=["rod"], fail=["drill"],
             next=["drill"], print=["dart"], measure=["dart"], talk=["drill"], names=[], locked=["cart", "sand"], free=["cart", "sand"], scoop=["scoop", "sand"], table=["salt"])
SPARE = "It comes into the long film by itself when the clip is there."
PRACTICE = "This is the practice pull before round 1. It does not count. In the pulls that count the piece must NOT be in the picture."
NOTE = dict(parts="No launcher part printed, or door NO? Leave this one out. Write with your clips: leave out = C", measure="At the drill test, or after round 5 of the garden test.", next="At the end of the test day.", drill150="Up to 40 slow turns. Film the whole try.", drill1kg="Never push harder than 1 kg.", fail="It went well? Then wait for the next test.", setup=PRACTICE + " Hammer: glasses on.", pull=PRACTICE + " 5 cm take 10 seconds: film on to its end. Stop at the number on the piece.", print="Cut away from your hand.",
            locked="Pull 40 cm or more, 1 cm a second. Stop at 15 kg. " + SPARE, free="Dig in just as deep as before. Stop at 15 kg. O and P only work together. " + SPARE, table="Lay it down by hand, pull the thread, hang the cup on. No salt in the eyes. " + SPARE, scoop="Pull 1 cm a second. Stop at 7 kg. Lay it down, never throw it. " + SPARE)
PLACES = [("At the table", ["print", "hand", "parts", "talk", "names", "table"]), ("In the garden", ["drill150", "drill1kg", "rod", "leg", "setup", "pull", "measure", "fail", "next"]), ("On the sand", ["locked", "free", "scoop"])]


def shots():
    secs = {}
    for cut in (r.LONG, r.short_cut()):
        for _, p in cut:
            for s in p:
                if s[0] == r.C: secs[s[1]] = max(secs.get(s[1], 0), s[2])
    every = {**r.SHOT, **{k: v[:7] for k, v in r.EXTRA.items()}}; secs.update({k: v[7] for k, v in r.EXTRA.items()}); out = []
    for place, keys in PLACES:
        for k in keys:
            title, where, who, phone, see, _, kind = every[k]; b = io.BytesIO(); r.sketch(kind).quantize(48).save(b, "PNG", optimize=True)
            out.append(dict(id=chr(65 + list(every).index(k)), place=place, title=title[0].upper() + title[1:], where=where, who=who, phone=phone, see=see, secs=secs[k], needs=NEEDS[k], note=NOTE.get(k, ""), film=k != "names",
                            img="data:image/png;base64," + base64.b64encode(b.getvalue()).decode()))
    assert sorted(x["id"] for x in out) == [chr(65 + i) for i in range(len(every))]
    return out


if __name__ == "__main__":
    t = open(H + "/shots_page.html", encoding="utf-8").read().replace("<!--COPY NOTE-->", open(H + "/../../../scripts/copy_note.html", encoding="utf-8").read().strip()); j = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    assert t.count("/*SHOTS*/[]") == 1 and t.count("/*FLAGS*/[]") == 1
    t = t.replace("/*SHOTS*/[]", j(shots())).replace("/*FLAGS*/[]", j(FLAGS)); assert "\u2014" not in t and "http" not in t
    open(H + "/shots.html", "w", encoding="utf-8").write(t); print("shots.html", round(len(t) / 1000), "kB")
