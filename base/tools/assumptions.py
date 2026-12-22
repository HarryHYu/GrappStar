"""Fills the three counted tables of spec/ASSUMPTIONS.md: screws and inserts per stage (cad/parts/hardware.py), filament and time per
plate and what a lighter print of the big quiet parts saves (stages/plates.json, written by tools/stages.py).

    GRAPPSTAR_BUILD=D51 python -m tools.assumptions [--check]        --check: only say whether the page is up to date
"""
from __future__ import annotations

import json
import os
import re
import sys

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]
PAGE = os.path.join(BASE, "spec", "ASSUMPTIONS.md")
NAMES = {"1": "fit test", "2": "motor", "3": "winch by hand", "4": "launcher", "5": "all together"}


def hardware_table(P):
    from cad.parts import hardware as HW
    b, t = HW.by_stage(P), HW.totals(P)
    left = HW.HAVE_INSERTS - t["inserts"] - HW.DART_INSERTS - HW.DART_COUPON_INSERTS
    out = ["| Stage | New screws M3 x 8 | New brass inserts |", "|---|---|---|"]
    out += [f"| {k} {NAMES[str(k)]} | {v['screws']} | {v['inserts']} |" for k, v in b.items()]
    out += [f"| **The whole base** | **{t['screws']}** | **{t['inserts']}** |", f"| The dart | 5 | {HW.DART_INSERTS} |", f"| The dart's own fit test | 0 | {HW.DART_COUPON_INSERTS} |",
            f"| You have | not counted yet | {HW.HAVE_INSERTS} |", "",
            f"Two parts are printed twice, first in PLA to try, then in PPA-CF to stay: the motor's cover ({HW.TRY_INSERTS[2]} inserts) and the yoke ({HW.TRY_INSERTS[4]}). The table counts "
            f"their inserts once: pull them out of the PLA part with the hot iron and use them again. With new ones the base needs {t['inserts_all_new']}. So {left} inserts are left over, or {left - sum(HW.TRY_INSERTS.values())} with new ones. "
            f"The base may never use more than {HW.HAVE_INSERTS_BASE}: the build stops with an error if it does.", "",
            f"If the old screws of the motor's cover are gone, three more M3 x 8 hold it: {t['screws'] + 3} screws."]
    return "\n".join(out)


def plates_table():
    d = json.load(open(os.path.join(BASE, "stages", "plates.json")))
    mats = ("PLA", "PPA-CF", "TPU")
    out = ["| Stage | " + " | ".join(f"{m}" for m in mats) + " | Time on the printer |", "|---|" + "---|" * (len(mats) + 1)]
    tot = {m: 0.0 for m in mats}
    th = 0.0
    for k, pl in sorted(d.items()):
        g = {m: sum(q["grams"] for q in pl.values() if q["material"] == m) for m in mats}
        h = sum(q["time_h"] for q in pl.values())
        th += h
        for m in mats:
            tot[m] += g[m]
        out.append(f"| {k} {NAMES[k]} | " + " | ".join(f"{g[m]:.0f} g" if g[m] else "" for m in mats) + f" | {h:.0f} h, {len(pl)} plates |")
    out.append("| **Everything** | " + " | ".join(f"**{tot[m] / 1000:.1f} kg**" if tot[m] > 1000 else f"**{tot[m]:.0f} g**" for m in mats) + f" | **{th:.0f} h** |")
    return "\n".join(out)


def light_table():
    """The plates that may be printed with less infill (tools/stages.py _low: sliced for real, strength from physics/holds.py)."""
    d = json.load(open(os.path.join(BASE, "stages", "plates.json")))
    def f(h):                                             # as on the sheets: 5 minutes, rounded up
        m = int(-(-h * 60 // 5) * 5)
        return f"{m // 60} h {m % 60:02d} min"
    out = ["| Plate | 100 % infill | 30 % infill, pattern \"cubic\" | Weakest place at 30 % |", "|---|---|---|---|"]
    g = h = 0.0
    for k, pl in sorted(d.items()):
        for n, q in pl.items():
            if "low" in q:
                w = q["low"]
                g += q["grams"] - w["grams"]
                h += q["time_h"] - w["time_h"]
                out.append(f"| {n}{' (only the small deck tile is lighter)' if w['only'] else ''} | {q['grams']:.0f} g, {f(q['time_h'])} | {w['walls']} walls: {w['grams']:.0f} g, {f(w['time_h'])} | holds {w['sf']:.1f} times the load |")
    out += ["", f"Either works; the lower one saves {g / 1000:.1f} kg and {h:.0f} hours."]
    return "\n".join(out)


def put(txt, name, body):
    pat = re.compile(rf"(<!-- {name}:begin -->\n).*?(<!-- {name}:end -->)", re.S)
    assert pat.search(txt), name
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), txt)


def main():
    from tools.params import load_params
    old = open(PAGE).read()
    new = put(put(put(old, "hardware", hardware_table(load_params())), "plates", plates_table()), "light", light_table())
    if "--check" in sys.argv:
        print("up to date" if new == old else "NOT up to date: run python -m tools.assumptions")
        sys.exit(int(new != old))
    open(PAGE, "w").write(new)
    print("written:", PAGE)


if __name__ == "__main__":
    main()
