"""The short sand test: one 5 kg cart from the house, wheels TURNED by a helper with sticks (morning 1, rounds 1 to 6), LOCKED as the first and the last pull, then one pull with a plain stick if there is time (a line above the table), and one scoop beside the locked cart (morning 2, rounds 7 to 11). 18 pulls and the stick. HALF SPEED is for another day, the program still reads it.
Yes = over 1 in 5 of 6 rounds (in all of them, when only 4 or 5 can be used; the scoop needs its 5) and 1.5 or more in the middle one. No = over 1 in 2 or fewer.
python sand_short.py                          the prediction (prediction_sand_short.json, written once)
python sand_short.py sand_short.csv           your numbers against it, printed cart (its wheels are read from ../test_cart/cart.json).  Makes sand_short.png       --selftest
python sand_short.py sand_short.csv 10        the same for a cart from the house; 10 = its wheel size in cm
Table: soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note.  Pieces: cart locked, cart free, cart turned, cart half speed, one scoop.
cart half speed (added 24 Dec 2026): first number = highest up to 4 cm, second = highest up to 10 cm, never lower than the first. Compared with cart turned only by the first, after 0.5 kg is taken off because the hands hold back.
cart turned: first number = highest kg in the first 4 cm (0 is allowed), second number empty. The helper's own push from the dry run stands in a line above the table:  # helper_push_kg=0.7
It is added to every cart turned, because the scale does not see it. Tables without cart turned still work.
For the cart the first number is the HIGHEST pull and the second the pull AT THE END (40 cm). For the scoop the second number counts."""
# The printed order in each round, for every sand paper, since 24 December, before any pull: L locked, T turned; S scoop, C cart. It is not drawn on the day: paper slips blew away in both rehearsals.
# A round is one TURNED pull. LOCKED is only the first and the last pull of the morning: was the cart really stuck, and is the sand still the same? The sticks stay on all morning. FREE is no part of the morning any more. Were some pulled at the end all the same (piece "cart free", rounds 1 to 3), they are only a hint.
# Tables with the older order (L, F, T in every round) are read as before.
ORDER = {1: "LT", 2: "T", 3: "T", 4: "T", 5: "T", 6: "TL", 7: "SC", 8: "CS", 9: "CS", 10: "SC", 11: "SC"}
import csv, json, math, os, statistics as st, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../anchor_tests")); import number_limits as limits          # what is possible at all, the same for paper, phone and laptop
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "prediction_sand_short.json"); G = 9.81
PUSH = .7; HOLD = .5; PIECES = ("cart locked", "cart free", "cart turned", "cart half speed", "one scoop"); COL = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note".split(","); PRINTED = json.load(open(os.path.join(H, "../test_cart/cart.json"))); WIDTH = {5: 2.0, 10: 3.0, 15: 4.0}   # wheel widths in cm, GUESSED
def wall(d_cm, b_cm, wheels=4):
    """kg of extra push for the sand in front of wheels dug in to the axle (textbook wedge, 3 wide)"""
    kp = math.tan(math.radians(45+17))**2; return wheels*3*.5*kp*15000*(d_cm/200)**2*(b_cm/100)/G
def locked(d_cm, b_cm, m):
    """best guess, highest pull.  0.76 x weight: mean of three laboratories, one locked wheel each, 2 to 4.5 cm deep, 0.90 / 0.77 / 0.61 (locked_from_half.py; until 24 Dec 2026 only the first, 0.9). It already holds some of the wall, so only half of the wall is added"""
    return .76*m+wall(d_cm, b_cm)/2
def prediction():
    P = {"note": "[best, low, high] in kg on the scale, dry loose sand, before any pull. 5 kg cart, 4 wheels, dug in to the axle", "made": "24 Dec 2026, fourth version, before any pull",
         "withdrawn": "first version of 24 Dec, cart with locked wheels 5 / 10 / 15 cm: 3.1 / 4.1 / 6.6. Too low: it rested on one jerked car", "one scoop": [5.5, 3.0, 7.0], "scoop stop": 7, "changed": "scoop stop and upper end 8 -> 7 kg, for strength, before any pull",
         "cart free": [2.8, 1.3, 5.5], "cart free, first guess": [2.5, 1.0, 5.0], "end locked": [3.8, 2.5, 6.0], "end free": [2.0, .5, 4.0], "why free changed": "24 Dec 2026, before any pull: the newer sum of ../wheel_test/predict.txt is for the printed cart", "free wheels": "judgement, no measurement", "cart turned": [1.7, .7, 4.2], "helper push": PUSH, "turned": "added 23 Dec 2026, before any pull. With the helper's push added; on the scale 1.0 (0 to 3.5)",
         "cart half speed": [3.5, 2.0, 7.0], "half speed to 10 cm": [4.5, 2.5, 8.0], "half speed": "added 24 Dec 2026, before any pull. On the scale, highest up to 4 cm and up to 10 cm. The hands hold back: about 0.3 kg too much (0 to 0.5)", "half speed / turned": 1.8}
    for d, b in WIDTH.items(): P[f"cart locked {d} cm"] = [round(locked(d, b, 5), 1), 2.5, 11.5]
    d, b = PRINTED["wheel_cm"], PRINTED["wheel_width_cm"]; old, c = P["cart locked 10 cm"], [round(locked(d, b, 5), 1), 2.5, 11.5]; P["cart locked printed"] = c
    P["why two numbers"] = f"24 Dec 2026, before any pull: for {WIDTH[10]:g} cm wide wheels we said {old[0]} kg; the printed cart has {b:g} cm wide wheels, so the guess is about {c[0]} kg ({c[1]:g} to {c[2]:g})"
    P["why locked changed"] = "24 Dec 2026, before any pull and before anybody signed: until then 5.0 and 5.7 (4 to 11.5), end 4.5 (3.5 to 6), from one laboratory (0.84 to 0.97 of the weight). Two others measured 0.71 to 0.82 and 0.51 to 0.68: ../../report/pull_to_weight, locked_from_half.py"
    f = P["cart free"]; s = P["one scoop"]; q = lambda a, b: [round(a[0]/b[0], 1), round(a[1]/b[2], 1), round(a[2]/b[1], 1)]
    P["locked / free"], P["scoop / locked"], P["scoop / free"] = q(c, f), q(s, c), q(s, f); return P
def push(fn):
    """kg the helper pushes himself, from the dry run; None = not written down"""
    for l in open(fn, encoding="utf-8-sig"):
        if l.startswith("#") and "helper_push_kg=" in l:
            t = l.split("helper_push_kg=")[1].split()[0].strip(",")
            if w := limits.why("helper_push", t): raise ValueError(f"helper_push_kg: {w}")
            return limits.number(t)
def read(fn):
    rows = []; extra = push(fn); extra = PUSH if extra is None else extra
    for i, r in enumerate(csv.DictReader(l for l in open(fn, encoding="utf-8-sig") if l.strip() and not l.startswith("#")), 2):
        r = {k: (r.get(k) or "").strip().lower() for k in COL}; bad = lambda w: ValueError(f"line {i}: {w}")
        if not (r["kg_first_5cm"] or r["kg_60_to_120cm"] or r["end"]): continue
        if r["piece"] not in PIECES: raise bad("piece must be cart locked, cart free, cart turned, cart half speed or one scoop")
        if r["soil"] != "dry sand": raise bad("this test is for dry sand. Rounds in damp or firm sand are another test: take them out here and write above the table which rounds they were")
        if r["end"] not in ("out", "limit", "broke", "stone"): raise bad("end must be out, limit, broke or stone")
        if r["end"] in ("broke", "stone"): continue
        if w := limits.why("round", r["round"]): raise bad(w)
        lim = "scoop_kg" if r["piece"] == "one scoop" else "sand_kg"; n = lambda k: limits.number(r[k]) if r[k] else None
        for k in ("kg_first_5cm", "kg_60_to_120cm"):
            if r[k] and (w := limits.why(lim, r[k])): raise bad(w)
        a, b = n("kg_first_5cm"), n("kg_60_to_120cm")
        kg = a if r["piece"] != "one scoop" else b if b is not None else a if r["end"] == "limit" else None
        if kg is None or (kg == 0 and r["piece"] not in ("one scoop", "cart turned")): raise bad("number missing or impossible (scoop skated: second number 0)")
        if r["piece"] == "cart half speed":
            if b is not None and b < a: raise bad("cart half speed: the highest up to 10 cm cannot be lower than the highest up to 4 cm")
        elif r["piece"] != "one scoop" and b is not None and b > a: raise bad("the end value cannot be higher than the highest value")
        if r["piece"] == "cart turned":
            if b is not None: raise bad("cart turned has only one number, the highest")
            kg += extra
        if any(p["round"] == r["round"] and p["piece"] == r["piece"] for p in rows): raise bad("there twice in this round")
        rows.append(dict(round=r["round"], piece=r["piece"], kg=kg, end_kg=b, end=r["end"]))
    return rows
def ratio(rows, a, b):
    A, B = ({p["round"]: p for p in rows if p["piece"] == n} for n in (a, b)); both = [r for r in A if r in B]
    v = [A[r]["kg"]/B[r]["kg"] for r in both if A[r]["end"] == B[r]["end"] == "out"]; return v, len(both)-len(v)
def enough(n):
    """in how many of n rounds a must be over b: one round may go the other way, but only from 6 rounds on"""
    return n if n < 6 else n-1
OLD_ORDER = {1: "LFT", 2: "TFL", 3: "FLT", 4: "TLF", 5: "LFT", 6: "TFL"}          # page 12 until the morning of 24 December, FREE in every round
def plan(there):
    """which kinds make a round of the first morning whole. there = {piece: rounds}. TURNED alone: LOCKED in one or two rounds only is the first and the last pull, free wheels in rounds 1 to 3 only are the extra pulls at the end. Older tables with LOCKED or FREE in other rounds too, or without TURNED, keep their own rule"""
    k = [n for n in PIECES[:3] if there.get(n)]
    if "cart turned" not in k: return k
    at = lambda n: {int(r) for r in there.get(n, ())}; return [n for n in k if not (n == "cart free" and at(n) <= {1, 2, 3} or n == "cart locked" and len(at(n)) < 3 and at("cart free") <= {1, 2, 3})]
STUCK = 2.1          # kg. A LOCKED pull under this: the cart was hardly stuck, the morning says nothing about the machine (a guess, the same number as in SAND_40_MINUTES)
def few(n):
    """over 1 in so many rounds or fewer = a no. Half of four rounds would be a wrong no too often"""
    return 1 if n == 4 else 2
CART4 = 4                                       # so many whole rounds of the cart count when the morning ended before the sixth: four_rounds.py
def says(v, yes, need, least=5):
    if len(v) < least: return f"only {len(v)} complete rounds, no verdict"
    w = sum(x > 1 for x in v); m = st.median(v); return f"middle {m:.2f}, over 1 in {w} of {len(v)}: "+(f"YES, {yes}" if w >= enough(len(v)) and m >= need else "NO" if w <= few(len(v)) else "a little, not enough to rely on")
KEY = lambda d: f"cart locked {d}"+(" cm" if d != "printed" else "")
def report(rows, P, d):
    o = []
    for n in PIECES:
        v = [p["kg"] for p in rows if p["piece"] == n]; q = P[KEY(d)] if n == "cart locked" else P[n]
        if v: m = st.median(v); o.append(f"{n}: middle {m:.1f} kg, {len(v)} pulls, predicted {q[0]} ({q[1]:g} to {q[2]:g})"+("" if len(v) < (5 if n == "one scoop" else CART4) or q[1] <= m <= q[2] else ": OUR SUMS ARE WRONG"))
        e = [p["end_kg"] for p in rows if p["piece"] == n and p["end_kg"] is not None]
        if e and n == "cart half speed": o.append(f"   up to 10 cm: middle {st.median(e):.1f} kg, predicted {P['half speed to 10 cm'][0]}")
        elif e and n != "one scoop": o.append(f"   at the end of the way: middle {st.median(e):.1f} kg = {st.median(e)/5:.2f} times the weight of the cart")
    t5 = [p["kg"] for p in rows if p["piece"] == "cart turned"]
    if len(t5) >= CART4: m = st.median(t5)/5; o.append(f"wheels turned by hand: {m:.2f} of the weight (helper's push added). "+("Under half: the door stays open for a 3 kg rover" if m < .5 else "Half or more: no machine of ours for a 3 kg rover")); v, lost = ratio(rows, "cart free", "cart turned"); o.append(f"cart free / cart turned: {says(v, 'wheels turned slowly need less than wheels that only roll', 1.5)}. We expect 1.6") if v else None
    A, B = ({p["round"]: p for p in rows if p["piece"] == n} for n in ("cart half speed", "cart turned")); v = [max(A[r]["kg"]-HOLD, 0)/B[r]["kg"] for r in A if r in B and B[r]["end"] == "out" and B[r]["kg"] > 0]
    if v: o.append(f"half speed / turned, both up to 4 cm, {HOLD} kg taken off for the hands: {says(v, 'the wheels must run faster than the line comes in', 1.5)}. We expect {P['half speed / turned']}")
    for a, b, t, k in (("cart locked", "cart free", "wheels that turn help at least as much as an anchor half as strong again", 1.5), ("one scoop", "cart locked", "the scoop frees it even with dead wheels", 1.5), ("one scoop", "cart free", "the scoop frees it with free wheels", 1.5)):
        if (a, b) == ("one scoop", "cart free") and {p["piece"] for p in rows} >= {a, b} and not {p["round"] for p in rows if p["piece"] == a} & {p["round"] for p in rows if p["piece"] == b}: o.append("one scoop / cart free: pulled on two mornings, never in one round, so not compared"); continue
        v, lost = ratio(rows, a, b); o.append(f"{a} / {b}: {says(v, t, k, 5 if a == 'one scoop' else CART4)}"+(f" ({lost} rounds at the limit left out)" if lost else ""))
    return o
def picture(rows, P, d, fn):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    S = [("cart locked", "cart needs,\nwheels locked", P[KEY(d)]), ("cart free", "cart needs,\nwheels free", P["cart free"]), ("cart turned", "wheels turned,\nhelper's push added", P["cart turned"]), ("cart half speed", "cart needs,\nhalf speed", P["cart half speed"]), ("one scoop", "scoop holds", P["one scoop"])]; S = [s for s in S if s[0] != "cart half speed" or any(p["piece"] == s[0] for p in rows)]
    plt.rcParams.update({"font.size": 14, "font.family": ["Liberation Sans", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(9, 4.1), dpi=150)
    for y, (n, lab, b) in enumerate(S):
        ax.plot(b[1:], [y, y], color="#d5d3cc", lw=24, solid_capstyle="butt"); ax.plot([b[0]]*2, [y-.24, y+.24], color="#444", lw=2.5); v = [p["kg"] for p in rows if p["piece"] == n]
        ax.plot(v, [y]*len(v), "o", color="#1f6fc4" if n == "one scoop" else "#c46a1f", ms=9); ax.text(-.2, y, lab, ha="right", va="center")
    ax.set_yticks([]); ax.set_ylim(len(S)-.5, -.5); ax.set_xlim(0, 14); ax.set_xlabel("kg on the scale. Grey: predicted before, line: best guess"+(". Dots: pulls" if rows else ""))
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(fn); plt.close(fig)
def selftest():
    import tempfile
    def go(t):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f: f.write(",".join(COL)+"\n"+t)
        try: return read(f.name)
        finally: os.unlink(f.name)
    ok = "".join(f"dry sand,{r},cart locked,6,4.5,out,\ndry sand,{r},cart free,2,1,out,\ndry sand,{r},one scoop,.3,5,out,\n" for r in range(1, 6)); o = report(go(ok), prediction(), "printed"); assert report(go(ok), prediction(), 10)[0] != o[0]
    assert "YES" in o[-3] and "NO" in o[-2] and "YES" in o[-1] and "0.90 times" in o[1], o
    assert "no verdict" in report(go(ok.replace("dry sand,5,cart free,2,1,out,\n", "")), prediction(), 10)[-1]
    for b in (ok+"dry sand,1,cart free,2,1,out,\n", ok+"dry sand,9,one scoop,1,,out,\n", ok+"dry sand,9,cart free,2,3,out,\n", ok+"dug bed,9,cart free,2,1,out,\n", ok+"dry sand,9,cart,2,1,out,\n"):
        try: go(b); raise SystemExit("a wrong table was taken")
        except ValueError: pass
    new = "# helper_push_kg=0.5\n"; body = ok+"".join(f"dry sand,{r},cart turned,{k},,out,\n" for r, k in zip(range(1, 6), (0, .8, 1, 1.2, 3)))
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f: f.write(new+",".join(COL)+"\n"+body)
    q = read(f.name); os.unlink(f.name); assert sorted(p["kg"] for p in q if p["piece"] == "cart turned") == [.5, 1.3, 1.5, 1.7, 3.5]; o = report(q, prediction(), "printed"); assert any("0.30 of the weight" in x and "stays open" in x for x in o), o
    assert "OUR SUMS" not in " ".join(x for x in o if x.startswith("cart turned")); assert [p["kg"] for p in go(ok+"dry sand,1,cart turned,4,,out,\n") if p["piece"] == "cart turned"] == [4.7]
    try: go(ok+"dry sand,1,cart turned,4,2,out,\n"); raise SystemExit("a wrong table was taken")
    except ValueError: pass
    two = "".join(f"dry sand,{r},cart half speed,{a},{b},{e},\ndry sand,{r},cart turned,1,,out,\n" for r, a, b, e in ((1, 3.5, 4.5, "out"), (2, 4, 4, "out"), (3, 6, 6, "limit"), (4, 3.6, 5, "out"), (5, 3.4, 4, "out"))); o = report(go(two), prediction(), "printed"); assert any(x.startswith("half speed / turned") and "YES" in x for x in o), o
    late = "".join(f"dry sand,{r},cart free,2,1,out,\ndry sand,{r+5},one scoop,,5,out,\ndry sand,{r+5},cart locked,3,2,out,\n" for r in range(1, 6)); o = report(go(late), prediction(), "printed"); assert any("not compared" in x for x in o) and any("one scoop / cart locked" in x and "YES" in x for x in o), o
    try: go("dry sand,1,cart half speed,4,3,out,\n"); raise SystemExit("a wrong table was taken")
    except ValueError: pass
    six = "".join(f"dry sand,{r},cart locked,{a},2,out,\ndry sand,{r},cart free,2.5,1,out,\n" for r, a in zip(range(1, 7), (5, 5, 5, 5, 5, 2.4))); f = lambda t: [x for x in report(go(t), prediction(), "printed") if x.startswith("cart locked / cart free")][0]; assert "over 1 in 5 of 6: YES" in f(six) and "a little" in f("".join(six.splitlines(True)[2:])) and "a little" in f(six.replace("cart locked,5,2", "cart locked,2.4,2", 1))
    print("selftest ok")
if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    if not os.path.exists(F): json.dump(prediction(), open(F, "w"), indent=1)
    P = json.load(open(F)); a = [x for x in sys.argv[1:] if not x.startswith("-")]
    if a:
        d = min(WIDTH, key=lambda w: abs(w-float(a[1]))) if len(a) > 1 else "printed"; rows = read(a[0]); print("\n".join(report(rows, P, d))); picture(rows, P, d, "sand_short.png")
    else: print(json.dumps(P, indent=0)); picture([], P, "printed", os.path.join(H, "img/prediction_short.png"))
