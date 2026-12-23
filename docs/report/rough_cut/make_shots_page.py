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
         dict(key="rod", text="8 mm steel rod found", reason="You need the 8 mm steel rod."),
         dict(key="drill", text="Drill test done", reason="Do the drill test first."),
         dict(key="plate", text="Garden plate printed", reason="The garden plate has to be printed first, about 5 hours."),
         dict(key="parts", text="Launcher parts printed", reason="No launcher part is printed yet. Wait for the new files.")]
NEEDS = dict(hand=["dart"], leg=["dart", "dry"], parts=["parts"], drill150=["dart"], drill1kg=["dart"], setup=["plate"], pull=["plate"], rod=["rod"], fail=["drill"],
             next=["drill"], print=["dart"], measure=["dart"], talk=["drill"], names=[])
NOTE = dict(measure="Film it during the drill test.", drill150="Up to 40 slow turns. Film the whole try.", drill1kg="Never push harder than 1 kg.", fail="It went well? Then wait for the next test.", setup="Hammer: glasses on.", pull="Stop at the number on the piece.", print="Cut away from your hand.")
PLACES = [("At the table", ["print", "hand", "parts", "talk", "names"]), ("In the garden", ["drill150", "drill1kg", "measure", "fail", "rod", "leg", "setup", "pull", "next"])]


def shots():
    secs = {}
    for cut in (r.LONG, r.SHORT):
        for _, p in cut:
            for s in p:
                if s[0] == r.C: secs[s[1]] = max(secs.get(s[1], 0), s[2])
    out = []
    for place, keys in PLACES:
        for k in keys:
            title, where, who, phone, see, _, kind = r.SHOT[k]; b = io.BytesIO(); r.sketch(kind).quantize(48).save(b, "PNG", optimize=True)
            out.append(dict(id=chr(65 + list(r.SHOT).index(k)), place=place, title=title[0].upper() + title[1:], where=where, who=who, phone=phone, see=see, secs=secs[k], needs=NEEDS[k], note=NOTE.get(k, ""), film=k != "names",
                            img="data:image/png;base64," + base64.b64encode(b.getvalue()).decode()))
    assert sorted(x["id"] for x in out) == [chr(65 + i) for i in range(len(r.SHOT))]
    return out


if __name__ == "__main__":
    t = open(H + "/shots_page.html", encoding="utf-8").read(); j = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    assert t.count("/*SHOTS*/[]") == 1 and t.count("/*FLAGS*/[]") == 1
    t = t.replace("/*SHOTS*/[]", j(shots())).replace("/*FLAGS*/[]", j(FLAGS)); assert "\u2014" not in t and "http" not in t
    open(H + "/shots.html", "w", encoding="utf-8").write(t); print("shots.html", round(len(t) / 1000), "kB")
