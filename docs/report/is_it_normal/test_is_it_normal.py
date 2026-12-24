"""Do the table, the picture's sums and the texts still agree?"""
import csv, os, re, pypdf, pytest, picture as X, make_page as M
H = os.path.dirname(os.path.abspath(__file__)); R = list(csv.DictReader(open(H + "/pulls_of_others.csv", encoding="utf-8"))); T = open(H + "/README.md", encoding="utf-8").read()
PRE = X.ROOT + "/docs/next_version/anchor_tests/first_numbers/pretend/PRETEND_garden_clear_yes.csv"
def test_enough_and_every_line_has_its_place():
    S = [r for r in R if r["scaled"]]; assert (len(R), len({r["who"] for r in R}), len(S), len({r["who"] for r in S})) == (126, 12, 96, 9)
    for r in R: assert r["place"] and r["link"].startswith("https://") and r["link"] in T and bool(r["scaled"]) != bool(r["not_in_picture"]), r
def test_scale_worked_out_again():
    for r in R:
        if r["scaled"]: assert float(r["scaled"]) == pytest.approx(float(r["force_n"]) / (float(r["weight_kn_m3"]) * float(r["depth_mm"]) ** 2 * float(r["width_mm"]) * 1e-6), rel=.01), r["thing"]
def test_what_the_readme_says_about_our_guesses():
    G = {(w, p, s): X.scaled(b, p, s) for w, p, s, b, _, _ in X.guesses()}; q = lambda s, w="level": (min(v for k, v in G.items() if k[2] == s and k[0] == w), max(v for k, v in G.items() if k[2] == s and k[0] == w))
    O = [r["y"] for r in X.others() if r["direction"] == "level" and r["soil_class"] == "sticky soil"]; assert (round(min(O)), round(max(O))) == (12, 46)
    assert q("firm lawn")[0] > max(O) and min(O) < q("settled soil")[0] and q("settled soil")[1] < max(O)
    for s, a, b in (("firm lawn", 56, 87), ("settled soil", 23, 35), ("dug bed", 10, 14), ("damp sand", 7, 11)): assert q(s)[0] == pytest.approx(a, abs=.6) and q(s)[1] == pytest.approx(b, abs=.6), s
def test_own_pulls_are_read_and_invented_ones_marked():
    own, fake = X.mine(PRE); assert fake and len(own) == 3 and all(3 < kg < 10 for kg, _ in own.values())
def test_page():
    p = pypdf.PdfReader(H + "/IS_IT_NORMAL.pdf"); t = re.sub(r"\s+", " ", p.pages[0].extract_text()); assert len(p.pages) == 1 and "INVENTED" not in t
    for r in M.rows():
        for c in r: assert re.sub("<.*?>", "", c) in t, c
    for x in (t, T): assert "\u2014" not in x and "\u2013" not in x
def test_two_outliers():
    import outliers as Z; t = open(H + "/TWO_OUTLIERS.md", encoding="utf-8").read(); q = {n: (a, b) for n, a, b in Z.table()}; r = lambda v: f"{v:.1f}" if v < 11 else f"{v:.0f}"
    assert f"**{q['as in our guess'][0]:.1f} kg** | **{q['as in our guess'][1]:.1f} kg**" in t and f"**{r(q['stickiness gone'][0])}** | **{r(q['stickiness gone'][1])}**" in t
    a, b = q["stickiness half"], q["stickiness double"]; assert f"{r(a[0])} / {r(b[0])} | {r(a[1])} / {r(b[1])}" in t; assert f"{r(q['top 2 cm hold nothing'][0])} | {r(q['top 2 cm hold nothing'][1])}" in t
    s = Z.spike(); assert s[-1] < 4 and round(s[len(s) // 2], 1) == .8; v = Z.fields().values(); assert (round(min(v)), round(max(v))) == (24, 66); assert "\u2014" not in t
def test_block_pull():
    import make_block as K; p = pypdf.PdfReader(H + "/BLOCK_PULL.pdf"); t = re.sub(r"\s+", " ", p.pages[0].extract_text()); assert len(p.pages) == 1 and "\u2014" not in t
    L = {r["id"]: r for r in csv.DictReader(open(X.PRED + "predictions.csv", encoding="utf-8"))}
    for s in K.CLASS: g = K.guess(s); r = L["BLOCK-" + s.replace(" ", "_")]; assert tuple(float(r[k]) for k in ("best", "low", "high")) == g and f"{s} {g[0]:g} ({g[1]:g} to {g[2]:g}" in t
    for c in (1.25, 5.5, 13): assert abs(K.kg(c) * 2 - c) < .6                                                    # the rule "kg x 2" is good enough
