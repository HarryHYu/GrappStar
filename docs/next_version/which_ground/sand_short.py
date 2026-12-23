"""The short sand test: one 5 kg cart from the house, one scoop, ten pulls.
python sand_short.py                          prediction for wheels of 5, 10 and 15 cm (prediction_sand_short.json, written once)
python sand_short.py sand_short.csv 10        your ten numbers against it; 10 = your wheel size in cm.  Makes sand_short.png       --selftest"""
import json, math, os, statistics as st, sys
import sand_day as D
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "prediction_sand_short.json"); D.ANCH = ("one scoop", "light scoop")
WIDTH = {5: 2.0, 10: 3.0, 15: 4.0}                           # usual width of such a wheel in cm, GUESSED
def need(d_cm, m=5.0, wheels=4):
    """kg on the scale, wheels tied, dug in to the axle"""
    kp = math.tan(math.radians(45+17))**2; r = d_cm/200; b = WIDTH[d_cm]/100
    return .57*m, .6*m+wheels*3*.5*kp*15000*r*r*b/D.G        # way 1: the one measured car, knows no wheel size. way 2: friction + sand in front of each wheel
def prediction():
    P = {"note": "[best, low, high] in kg on the scale, dry loose sand, calculated before any pull. 5 kg cart, 4 tied wheels, dug in to the axle"}
    s = json.load(open(os.path.join(H, "../one_scoop/prediction_one_scoop.json"))); P["one scoop"] = s["from_60_to_120cm"]["dry sand"]; P["scoop stop"] = s["stop_at_kg"]
    for d in WIDTH:
        a, b = need(d); P[f"wheel {d} cm"] = c = [round((a+b)/2, 1), 1.5, round(1.3*b+1, 1)]; P[f"ratio {d} cm"] = [round(P["one scoop"][0]/c[0], 1), round(P["one scoop"][1]/c[2], 1), round(P["one scoop"][2]/c[1], 1)]
    return P
def report(rows, P, d):
    cart = [p["kg"] for p in rows if p["piece"] == "cart 5 kg"]; o = [f"cart: {len(cart)} pulls, middle {st.median(cart):.1f} kg, predicted {P[f'wheel {d} cm']}"] if cart else []
    for n in D.ANCH:
        a = [p["kg"] for p in rows if p["piece"] == n and p["soil"] == "dry sand"]
        if a: v, lost = D.ratios(rows, "dry sand", n, 5); o += [f"{n}: {len(a)} pulls, middle {st.median(a):.1f} kg" + (f", predicted {P[n]}" if n in P else ""), "scoop / cart: "+D.verdict(v)+(f" ({lost} rounds at the limit left out)" if lost else "")]
    return o
def picture(rows, P, d, fn):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 14, "font.family": ["Liberation Sans", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(9, 3.4), dpi=150)
    for y, (n, lab, b) in enumerate((("cart 5 kg", "stuck cart needs", P[f"wheel {d} cm"]), ("one scoop", "scoop holds", P["one scoop"]))):
        ax.plot(b[1:], [y, y], color="#d5d3cc", lw=26, solid_capstyle="butt"); ax.plot([b[0]]*2, [y-.22, y+.22], color="#444", lw=2.5); v = [p for p in rows if p["piece"] == n]
        ax.plot([p["kg"] for p in v], [y]*len(v), "o", color=("#c46a1f", "#1f6fc4")[y], ms=10)
        ax.text(-.15, y, lab, ha="right", va="center")
    ax.set_yticks([]); ax.set_ylim(1.55, -.55); ax.set_xlim(0, 16); ax.set_xlabel("kg on the scale. Grey: predicted before, line: best guess" + (". Dots: pulls" if rows else ""))
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(fn); plt.close(fig)
if __name__ == "__main__":
    if "--selftest" in sys.argv:
        import tempfile; t = ",".join(D.COL)+"\n"+"".join(f"dry sand,{r},cart 5 kg,3,,out,\ndry sand,{r},one scoop,.3,{k},out,\n" for r, k in enumerate((6, 5, 4.5, 5, 7), 1)); f = tempfile.mktemp(".csv"); open(f, "w").write(t); R = D.read(f); os.unlink(f)
        o = report(R, prediction(), 10); assert "YES" in o[-1] and "1.67" in o[-1], o; print("selftest ok"); sys.exit()
    if not os.path.exists(F): json.dump(prediction(), open(F, "w"), indent=1)
    P = json.load(open(F)); a = [x for x in sys.argv[1:] if not x.startswith("-")]
    if a:
        d = min(WIDTH, key=lambda w: abs(w-float(a[1]))) if len(a) > 1 else 10; rows = D.read(a[0]); print("\n".join(report(rows, P, d))); picture(rows, P, d, "sand_short.png")
    else:
        for d in WIDTH: print(d, "cm wheel: two ways", [round(x, 1) for x in need(d)])
        print(json.dumps(P)); picture([], P, 10, os.path.join(H, "img/prediction_short.png"))
