"""One morning on sand: prediction and result.
python sand_day.py                 writes prediction_sand.json (only if it does not exist yet) and img/prediction.png
python sand_day.py sand_day.csv    compares your pulls with it, writes sand_day.png       python sand_day.py --selftest
Columns as in ../anchor_tests: soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"""
import csv, json, math, os, statistics as st, sys
G = 9.81; H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "prediction_sand.json"); MASS = (2, 5, 10); ENOUGH = 5
COL = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note".split(","); ANCH = ("light scoop", "flat plough"); SOIL = ("dry sand", "firm sand")
def need(m):
    """kg on the scale for the cart dug in to its axles, wheels locked.  Two ways."""
    a = .57*m                                                            # way 1: the one measured car (pull.py)
    phi = math.radians(34); kp = math.tan(math.pi/4+phi/2)**2            # way 2: sand friction under the weight + a small wall of sand in front of 4 wheels
    b = .6*m+4*3*.5*kp*15000*.035**2*.016/G                              # 3: a narrow wall moves about 3 times its own width of sand (textbook, Broms)
    return a, b
def prediction():
    P = {}
    for m in MASS: a, b = need(m); P[f"cart {m} kg"] = [round((a+b)/2, 1), round(.3*m, 1), round(1.0*m+1, 1)]
    s = json.load(open(os.path.join(H, "../anchor_c/prediction_scoop.json")))["from_60_to_120cm"]["dry sand"]
    q = json.load(open(os.path.join(H, "../anchor_tests/prediction.json")))["pieces"]["flat_plough"]["sand_dry"]
    P["light scoop"] = s; P["flat plough"] = [round(q[k]/G, 2) for k in ("best", "low", "high")]
    P["ratio"] = {f"{n} / {m} kg": [round(P[n][0]/P[f"cart {m} kg"][0], 2), round(P[n][1]/P[f"cart {m} kg"][2], 2), round(P[n][2]/P[f"cart {m} kg"][1], 2)] for n in ANCH for m in MASS}
    P["note"] = "[best, low, high] in kg on the scale, loose dry sand. Calculated or guessed, made before any pull. Firm sand: no prediction, the sums say it either bites or skates."
    return P
def read(fn):
    rows = []
    for i, r in enumerate(csv.DictReader(l for l in open(fn, encoding="utf-8-sig") if l.strip() and not l.startswith("#")), 2):
        r = {k: (r.get(k) or "").strip().lower() for k in COL}
        if not (r["kg_first_5cm"] or r["kg_60_to_120cm"] or r["end"]): continue
        cart = r["piece"].startswith("cart"); bad = lambda w: ValueError(f"line {i}: {w}")
        if r["piece"] not in ANCH and r["piece"] not in [f"cart {m} kg" for m in MASS]: raise bad("unknown piece "+r["piece"])
        if r["soil"] not in SOIL: raise bad("soil must be dry sand or firm sand")
        if r["end"] not in ("out", "limit", "broke", "stone"): raise bad("end must be out, limit, broke or stone")
        if r["end"] in ("broke", "stone"): continue
        x = r["kg_first_5cm"] if cart or (r["end"] == "limit" and not r["kg_60_to_120cm"]) else r["kg_60_to_120cm"]
        try: kg = float(x.replace(",", "."))
        except ValueError: raise bad("the number is missing: carts need the first one, anchors the one for 60 to 120 cm (0 if it skated)")
        if not 0 <= kg <= 20 or (cart and kg == 0): raise bad("kg out of range")
        if any(p["round"] == r["round"] and p["piece"] == r["piece"] and p["soil"] == r["soil"] for p in rows): raise bad("there twice in this round")
        rows.append(dict(soil=r["soil"], round=r["round"], piece=r["piece"], kg=kg, end=r["end"]))
    return rows
def ratios(rows, soil, n, m):
    """anchor / cart, round by round.  The cart is always the one in loose dry sand. Rounds with a stop at the limit are left out and counted"""
    A = {p["round"]: p for p in rows if p["soil"] == soil and p["piece"] == n}; C = {p["round"]: p for p in rows if p["soil"] == "dry sand" and p["piece"] == f"cart {m} kg"}
    both = [r for r in A if r in C]; good = [r for r in both if A[r]["end"] == C[r]["end"] == "out"]
    return [A[r]["kg"]/C[r]["kg"] for r in good], len(both)-len(good)
def verdict(v):
    if len(v) < ENOUGH: return f"only {len(v)} complete rounds, no verdict"
    won = sum(x > 1 for x in v); mid = st.median(v)
    return f"middle {mid:.2f}, held more than was needed in {won} of {len(v)}: " + ("YES, with something to spare" if won == len(v) and mid >= 1.5 else "NO" if won <= len(v)//2 else "just about, not enough to rely on")
def picture(P, rows, fn, title):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 12, "font.family": ["Liberation Sans", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(9, 3.9), dpi=150)
    ax.set_xscale("log"); ax.set_xlim(.015, 25); y = 0; ticks = []
    for n, c in zip(ANCH, ("#1f6fc4", "#c46a1f")):
        for m in MASS:
            b, lo, hi = P["ratio"][f"{n} / {m} kg"]; ax.plot([max(lo, .016), hi], [y, y], color="#d5d3cc", lw=15, solid_capstyle="butt"); ax.plot([b], [y], "|", color="#444", ms=17, mew=2.5)
            for soil, mk, dy in (("dry sand", "o", -.13), ("firm sand", "D", .17)):
                v, _ = ratios(rows, soil, n, m); ax.plot([max(x, .017) for x in v], [y+dy]*len(v), mk, color=c, mfc=c if mk == "o" else "white", ms=6)
            ticks.append((y, f"{n}, {m} kg cart")); y += 1
        y += .5
    ax.axvline(1, color="#b00020", lw=2); ax.set_yticks([t[0] for t in ticks], [t[1] for t in ticks]); ax.set_ylim(y-.6, -1.05)
    ax.text(1.12, -.62, "anchor wins", color="#b00020"); ax.text(.9, -.62, "cart stays stuck", color="#b00020", ha="right")
    ax.set_xticks([.02, .05, .1, .2, .5, 1, 2, 5, 10, 20], ["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2", "5", "10", "20"]); ax.minorticks_off(); ax.set_xlabel("anchor hold divided by pull needed"); ax.set_title(title, fontsize=12.5, loc="left")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(fn); plt.close(fig)
def report(rows, P):
    o = []
    for n in [f"cart {m} kg" for m in MASS]+list(ANCH):
        for soil in SOIL:
            v = [p["kg"] for p in rows if p["piece"] == n and p["soil"] == soil]
            if v: o.append(f"{n}, {soil}: middle {st.median(v):.2f} kg ({min(v):.2f} to {max(v):.2f}), {len(v)} pulls" + (f", predicted {P[n][0]} ({P[n][1]} to {P[n][2]})" + ("" if len(v) < ENOUGH or P[n][1] <= st.median(v) <= P[n][2] else ": SUMS WRONG") if soil == "dry sand" else ""))
    for soil in SOIL:
        for n in ANCH:
            for m in MASS: v, lost = ratios(rows, soil, n, m); o.append(f"{n} in {soil} against the {m} kg cart: {verdict(v)}" + (f" ({lost} rounds at the limit left out)" if lost else ""))
    return o
def selftest():
    import tempfile
    mk = lambda sc: "# INVENTED\n"+",".join(COL)+"\n"+"".join(f"dry sand,{r},cart {m} kg,{m*.6:.2f},,out,\n" for r in range(1, 6) for m in MASS)+"".join(f"{s},{r},{n},0.1,{k},out,\n" for r in range(1, 6) for s, n, k in (("dry sand", "light scoop", sc), ("firm sand", "light scoop", 0), ("dry sand", "flat plough", .4)))
    def go(t):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f: f.write(t)
        try: return read(f.name)
        finally: os.unlink(f.name)
    R = go(mk(3.6)); assert abs(st.median(ratios(R, "dry sand", "light scoop", 2)[0])-3) < 1e-6 and "YES" in verdict(ratios(R, "dry sand", "light scoop", 2)[0])
    assert "just about" in verdict(ratios(R, "dry sand", "light scoop", 5)[0]) and "NO" in verdict(ratios(R, "dry sand", "light scoop", 10)[0]) and "NO" in verdict(ratios(R, "firm sand", "light scoop", 2)[0])
    assert "no verdict" in verdict(ratios([p for p in R if p["round"] != "5"], "dry sand", "light scoop", 2)[0]) and len(report(R, prediction())) == 18
    for bad in (mk(3.6).replace("cart 2 kg", "cart 3 kg", 1), mk(3.6)+"dry sand,1,cart 2 kg,1,,out,\n", mk(3.6)+"dry sand,9,light scoop,1,,out,\n", mk(99)):
        try: go(bad); raise SystemExit("a wrong table was taken")
        except ValueError: pass
    print("selftest ok")
if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    if not os.path.exists(F): json.dump(prediction(), open(F, "w"), indent=1)
    P = json.load(open(F))
    if len(sys.argv) > 1:
        rows = read(sys.argv[1]); print("\n".join(report(rows, P))); picture(P, rows, os.path.splitext(sys.argv[1])[0]+".png", "Does the anchor hold more than the stuck cart needs?  Grey: predicted. Filled: loose sand, open: firm")
    else:
        for m in MASS: print(m, "kg: two ways", [round(x, 1) for x in need(m)])
        print(json.dumps(P, indent=0)); picture(P, [], os.path.join(H, "img/prediction.png"), "Prediction, made before any pull: grey = likely range, line = best guess (dry loose sand)")
