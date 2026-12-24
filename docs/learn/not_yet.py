#!/usr/bin/env python3
"""The picture and the PDF of NOT_YET.md, "What the machine cannot do yet". The text is the .md, the numbers come from systest/results/KNOWN_GAPS.json.

    python3 docs/learn/not_yet.py            checks the numbers in the text, draws the picture, makes the PDF
    python3 docs/learn/not_yet.py --check    only the check (docs/learn/test_not_yet.py does the same)
After a new run of systest/known_gaps.py: run this. It stops and names the sentence that is behind."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
K, A, GREY = "#000000", "#c8420a", "#d9d9d9"


def gaps(): return json.load(open(os.path.join(ROOT, "systest", "results", "KNOWN_GAPS.json"), encoding="utf-8"))


def wrong():
    """sentences of the page that the newest run does not say any more"""
    g = gaps(); m = g["missions"]; d, s, p = m["known_drag20"], m["known_sag"], m["known_power_creep"]; t = " ".join(open(os.path.join(HERE, "NOT_YET.md"), encoding="utf-8").read().split())
    must = [f"after about {round(d['got'], -1)} seconds", f"slid {d['also']['slid_m']:.1f} m", f"about {d['need']:.0f} seconds", f"only {p['got']:.0f} N", f"about {p['need']} N", f"{p['also']['rope_out_m']:.1f} m of rope", f"with {s['got']:.0f} N",
            f"dart program {g['what']['dart']}", f"launcher program {g['what']['launcher']}"]
    bad = [f"NOT_YET.md does not say: {x}" for x in must if x not in t]
    if d["ok"] or p["ok"] or not s["ok"]: bad.append("a gap was closed or a new one opened: write the page again")
    if d["also"]["says_dart_is_coming"]: bad.append("the screen now says that the dart is coming")
    return bad


def picture():
    import make_learn as L
    plt = L.setup(); m = gaps()["missions"]; d, s, p = m["known_drag20"], m["known_sag"], m["known_power_creep"]
    fig, axs = plt.subplots(1, 3, figsize=(170 / 25.4, 62 / 25.4))
    for ax, title, got, need, unit, words, ok in ((axs[0], "The soil lets the dart slide", d["also"]["slid_m"] * 100, d["also"]["need_slid_m"] * 100, "cm", ("slid before the\nscreen speaks", "allowed: depth\nof the drills"), False),
                                                  (axs[1], "Power cut while winding in", p["got"], p["need"], "N", ("pull that is left", "needed by a small\nstuck rover"), p["ok"]),
                                                  (axs[2], "Battery dips for 3 seconds", s["got"], s["need"], "N", ("pull after Retry", "needed by a small\nstuck rover"), s["ok"])):
        ax.bar([0], [got], .62, color=GREY if ok else A, edgecolor=K, lw=.8); ax.bar([1], [need], .62, color="white", edgecolor=K, lw=.8)
        top = max(got, need)
        for x, v in ((0, got), (1, need)): ax.text(x, v + top * .03, f"{v:.0f} {unit}", ha="center", va="bottom", fontsize=10, weight="bold")
        ax.set_xticks([0, 1], words, fontsize=7.5); ax.set_yticks([]); ax.set_ylim(0, top * 1.2); ax.set_xlim(-.6, 1.6); ax.tick_params(length=0)
        for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
        ax.set_title(title + ("\nworks" if ok else "\nnot yet"), fontsize=9, weight="bold", color=K if ok else A)
    fig.tight_layout(w_pad=2.2); L.save(plt, fig, "not_yet.png")


def pdf():
    import make_learn as L
    ms = L.module("ms", os.path.join(ROOT, "docs", "safety", "make_safety.py")); ms.HERE = HERE; ms.fonts(); ms.make("NOT_YET", False, 11.5, 10, True)


if __name__ == "__main__":
    bad = wrong(); print("\n".join(bad) or "the page says what the newest run says")
    if bad: sys.exit(1)
    if "--check" not in sys.argv: picture(); pdf()
