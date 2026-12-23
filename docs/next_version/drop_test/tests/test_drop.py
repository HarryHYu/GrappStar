"""python -m pytest -q tests"""
import math, os, sys, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..")); import hammer as h, pytest
S = h.shapes(); g = "settled soil, 1.0 MPa"
FLAT = dict(w=lambda s: .01, a=lambda s: 1e-4, p=lambda s: 0.)
def test_same_energy(): assert h.energy_height(1.5) == pytest.approx(.4505, abs=1e-3) and math.sqrt(2 * h.G * h.H) == pytest.approx(7.21, abs=.01)
def test_depth_by_hand():                             # flat 1 cm2 rod, 1 MPa under a soft top, no speed effect, no rubbing: half force at the top, full from 50 mm
    m, E = 1e4, 3.; got = h.depth(g, 1., FLAT, E, m, 0., rate=0, side=0)       # m huge: speed about zero; sl = 0: no weight, always "surface" hardness 0.5 MPa -> 50 N
    assert got == pytest.approx(E / 50, abs=1e-3)
def test_more_is_deeper():
    d = lambda **k: h.depth(g, k.get("q", 1.), S[k.get("s", "spike 10 mm")], k.get("E", 6.6), .255); assert d(E=3.) < d() and d(q=1.7) < d() and d(s="spike 14 mm") < d() < d(s="spike 8 mm")
def test_never_deeper_than_the_spike(): assert h.depth("dry sand", .05, S["spike 8 mm"], 50, .255) <= h.LEN + 1e-9
def test_free_stick_in_sand():                        # by hand: turning point at 0.794 L, pull = 0.389 K g D L^2 (Broms rounds up to 0.5 with a point force at the tip)
    so = dict(c=0., phi=30., g=16e3); assert h.way_b(so, .13, lambda s: .016, 90, 5., up=0, n=400) == pytest.approx(.389 * 3 * 16e3 * .016 * .13 ** 2, rel=.01)
def test_lean_costs_hold(): so = h.soils(g)[0][1]; assert h.hold(so, S["blade 26 x 4.4 mm"], .06, 135) < h.hold(so, S["blade 26 x 4.4 mm"], .06, 90)
def test_numbers_in_the_sheet():
    T = json.load(open(os.path.join(D, "..", "hammer.json")))["test"][g]; assert 55 < 1e3 * T["spike 10 mm"]["depth 90"][1] < 70 and 9 < T["blade 26 x 4.4 mm"]["hold 135"][1] < 14
def test_plate():
    c = json.load(open(os.path.join(D, "..", "checks.json"))); assert c["slicer"]["time"].startswith("2h") and not c["slicer"]["supports"] and all(p["closed"] and p["bodies"] == 1 and p["starts_in_the_air"] == 0 for p in c["parts"].values())
def test_hardness_comes_back():
    import hardness as hd
    for q in (.8, 1.4, 2.5): assert hd.hardness(1e3 * h.depth(g, q, S["spike 10 mm"], .85 * h.M * h.G * h.H, h.M)) == pytest.approx(q, rel=.04)
