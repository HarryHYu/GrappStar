"""INVENTED result files, only to try after_a_test.py. Three for each test: a clear yes, a clear no, a muddle.   python3 scripts/after_a_test_invented.py FOLDER
The formats are the ones of the two phone pages: the text file of testkit/enter.html, and the tables of ENTER_PULLS.html. Every line carries the word INVENTED.
FOLDER must lie outside this project, so that no invented number can ever be taken for a real one. Nothing here was measured."""
import importlib.util, json, os, random, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MARK = "INVENTED MADE UP"; KINDS = ("yes", "no", "muddle"); TESTS = ("drill", "first_hour", "garden", "sand1", "sand2"); HEAD = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"
def kit(rows, day, mark=MARK):
    """one text file as the button "Send all results" of testkit/enter.html writes it"""
    s = importlib.util.spec_from_file_location("kit_for_invented", os.path.join(ROOT, "testkit/analyse.py")); T = importlib.util.module_from_spec(s); s.loader.exec_module(T)      # by its path: another program of the project has the same name
    rows = {t: [{**{k: str(v) for k, v in r.items()}, "date": day, "guess": str(r.get("guess", 1)), "note": mark, "left_out": "no", "row_id": f"inv{t}{i}{day}", "entered": day + " 09:00"} for i, r in enumerate(v)] for t, v in rows.items()}
    d = dict(kit="grappstar_testkit", rows=rows); d["check"] = T.check_code(rows); return f"GrappStar garden tests, {day} 10:00\n{sum(map(len, rows.values()))} tries, 0 spoiled\n" + (mark + "\n" if mark else "") + "\n" + json.dumps(d, indent=0) + "\n"
def drill(k):
    """depth in mm after 40 turns for: 150 g, flat, wrong way, 1 kg, and the dug bed at 150 g, flat, 1 kg"""
    d = dict(yes=(34, 28, 5, 55, 45, 40, 60), no=(4, 3, 3, 5, 5, 4, 6), muddle=(14, 9, 5, 48, 26, 12, 60))[k]
    L = (("ordinary", 150, 45, "right"), ("ordinary", 150, 20, "right"), ("ordinary", 150, 45, "wrong"), ("ordinary", 1000, 45, "right"), ("bed", 150, 45, "right"), ("bed", 150, 20, "right"), ("bed", 1000, 45, "right"))
    return {"S2": [dict(part="first", wet="moist", dents="two", ground=g, turned=w, push_g=p, lean_deg=l, nr=i + 1, mm10=(m + i) // 3, mm20=(m + i) * 2 // 3, mm40=m + i, going="yes" if m > 20 else "no") for (g, p, l, w), m in zip(L, d) for i in range(3)]}
def first_hour(k):
    kg = dict(yes={.6: (1.6, 1.9, 1.5), .9: (2.9, 2.6, 3.0), 1.5: (3.0, 3.0, 3.0), "hole": (3.0, 2.9, 3.0)}, no={.6: (.4, .3, .6), .9: (.9, 1.1, .7), 1.5: (1.6, 1.4, 2.0), "hole": (1.2, 1.8, 1.5)}, muddle={.6: (.9, 1.2, .8), .9: (2.6, 1.9, 1.6), 1.5: (2.4, 3.0, 2.2), "hole": (2.7, 2.6, 1.9)})[k]; o = []
    for i in range(12):
        hole = i > 8; p = .9 if hole else (.6, .9, 1.5)[i % 3]; x = kg["hole" if hole else p][i % 3 if hole else i // 3]
        o.append(dict(soil_no=1, soil_kind="loam_settled", press_kg=p, hole="yes" if hole else "no", nr=i % 3 + 1 if hole else i // 3 + 1, depth_cm=round(2 + 2 * x, 1), line="loose", turning_g=80 + 5 * i, key="off", peak_kg=x, ended="limit" if x >= 3 else "moved"))
    return {"S5": o}
def garden(k, seed=7, mark=MARK):
    r = random.Random(seed); s = dict(yes=7.6, no=4.0, muddle=5.5)[k]; w = .38 if k == "muddle" else .15; o = ["# typed on 2026-12-28 rounds 1 2 3 4 5 6; 2026-12-29 rounds 7 8 9 10 11 12", HEAD]
    for i in range(1, 13):
        g = 1.05 if i > 6 else 1.
        for n, v in (("thick stick", 6.), ("long screw", s), ("middle stick", 5.)): o.append(f"settled soil,{i},{n},{v * g * r.uniform(1 - w, 1 + w * 1.2):.2f},0,out,{mark}")
    return "\n".join(o) + "\n"
def sand(k, morning, seed=5, mark=MARK):
    r = random.Random(seed); z = lambda v: round(v * r.uniform(.9, 1.1), 1); o = ["# two litres showed: 2.0 kg", "# helper_push_kg=0.7", "# cart and load kg: 5", "# dry and loose down to cm: 20", "# every cut ran flat: yes", HEAD]
    if morning == 1:
        free, turned = dict(yes=(2.5, .6), no=(5.6, 4.6), muddle=(3.9, 1.8))[k]
        for i in range(1, 7): o += [f"dry sand,{i},cart locked,{z(5)},{round(z(4) * .9, 1)},out,{mark}"] * (i in (1, 6)) + [f"dry sand,{i},cart turned,{z(turned)},,out,{mark}"]
        o += [f"dry sand,{i},cart free,{z(free)},{round(free * .7, 1)},out,{mark}" for i in (1, 2, 3)]          # the extra pulls at the end
    else:
        s = dict(yes=6.6, no=2.4, muddle=5.6)[k]; c = dict(yes=3.6, no=5.2, muddle=4.8)[k]
        for i in range(7, 12): o += [f"dry sand,{i},one scoop,0.5,{min(z(s), 6.9)},out,{mark}", f"dry sand,{i},cart locked,{z(c)},{round(c * .8, 1)},out,{mark}"]
    return "\n".join(o) + "\n"
DAY = dict(drill="2026-12-26", first_hour="2026-12-27", garden="2026-12-29", sand1="2027-01-03", sand2="2027-01-10")
def one(test, k, mark=MARK):
    """(name that the phone gives the file, text)"""
    if test in ("drill", "first_hour"): return f"GrappStar_tests_{DAY[test]}.txt", kit(globals()[test](k), DAY[test], mark)
    return ("my_pulls.csv", garden(k, mark=mark)) if test == "garden" else ("sand_short.csv", sand(k, int(test[-1]), mark=mark))
def write(folder):
    folder = os.path.abspath(folder)
    if os.path.commonpath([os.path.realpath(folder), os.path.realpath(ROOT)]) == os.path.realpath(ROOT): sys.exit("Not inside the project: invented numbers must never lie beside real ones. Take a folder outside.")
    out = {}
    for t in TESTS:
        for k in KINDS: n, x = one(t, k); d = os.path.join(folder, f"{t}_{k}"); os.makedirs(d, exist_ok=True); f = os.path.join(d, "INVENTED_" + n); open(f, "w", encoding="utf-8").write(x); out[t, k] = f
    return out
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    print("\n".join(write(sys.argv[1]).values()))
