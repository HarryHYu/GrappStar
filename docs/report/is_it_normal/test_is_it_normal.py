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
