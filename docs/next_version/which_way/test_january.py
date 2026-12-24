"""python3 -m pytest -q docs/next_version/which_way/test_january.py      does the page say what the program says, and does the game keep the rules?"""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import january as J
O = json.load(open(H + "/january.json")); M = " ".join(open(H + "/JANUARY.md", encoding="utf-8").read().replace("**", "").split()); f = lambda x: f"{x:.0f}"
three = lambda v: f"{v[0]:.0f} / {v[1]:.0f} / {100 - v[0] - v[1]:.0f}"
def test_the_page_says_what_the_program_says():
    b, s, x = O["base"], O["sandfirst"], O["three_best0"]; names = dict(machine="Which machine, or none? (all tests together)", drill="Does the drill get in? Plan YES, HALF or NO", screw="Can a 3 kg rover set the small screw?", thread="Does the thread count? (garden)", wheels="Do free wheels help? (sand 1)", turned="Do turned wheels need under half of the weight? (sand 1)", scoop="Does the scoop hold more than the locked cart needs? (sand 2)")
    for k, w in names.items(): assert f"| {w} | {three(b['J'][k])} | {three(s['J'][k])} |" in M, k
    assert f"| Right answers of the last six | {b['right']:.1f} | {s['right']:.1f} |" in M and f"in {f(b['any_wrong'])} to {f(s['any_wrong'])} of 100 months" in M
    assert O["three_plan0"] == [["drill", "hour"], ["sand1"], ["sand2"]] and f"| Drill and first hour, sand 1, sand 2 | {three(x['J']['machine'])} | {x['right']:.1f} |" in M and f"| Calendar order | {three(O['three']['J']['machine'])} | {O['three']['right']:.1f} |" in M
    C = O["calendars"]; assert f"on 10 January the machine question ends {three(C['both competitions']['J']['machine'])} (right, wrong, open), with only Diamond" in M and f"on 9 or 10 January {three(C['only Diamond']['J']['machine'])}." in M
    K = O["kinds"]; assert f"\"No machine\" is wrong in {f(K['none'][1])} of {f(K['none'][0])}" in M and f"nearly never wrong ({f(K['screw'][1] + K['scoop'][1])} of {f(K['screw'][0] + K['scoop'][0])})" in M
    w = O["wrong1"]["J"]["machine"]; assert f"{f(w[0])} right, {f(w[1])} wrong (calendar)" in M; assert f"answered right in {f(O['many']['6'][1][2])} of 100" in M
    S = O["sens"]; assert len(S) == 10 and all(b[0] > a[0] for a, b in S.values()); assert f"{f(S['no rain at all'][1][0])} instead of {f(S['no rain at all'][0][0])}" in M
    A = O["alone"]; assert all(f"{f(A[k][0])} / {f(A[k][1])}" in M for k in A if k != "sand morning 1" and "3rd" not in k and "bed" not in k) and max(A, key=lambda k: A[k][3]).startswith("drill") and max(A, key=lambda k: A[k][5]).startswith("small screw, first hour")
    q = O["sand1"]; assert " and ".join(f"{f(a)} / {f(b)}" for a, b in q.values()) in M
    D = O["drop"]; assert all(v[2] > 4 for v in D["bed and ten more tries of the drill"]) and all(abs(v[2]) < .5 for v in D["garden, third morning"]); c = [-v[2] for k in ("small screw", "sand morning 1", "sand morning 2") for v in D[k]]; assert f"each costs {f(min(c))} to {f(max(c))} right machine answers" in M
def test_garden_and_screw_agree_with_the_older_programs():
    t = J.truth(60000, 5, wrong=0.); o = J.tests(t)
    for sd in (.2, .28, .4): m = (t["q"] == J.TS.THICK) & (t["sd"] == sd); x = np.where(o["half", 12], o["garden", 12, 3], o["garden", 12])[m]; v = J.TS.play(J.TS.THICK, sd, tries=40000); assert abs(100 * np.mean(x == J.YES) - v[0]) < 2.5 and abs(100 * o["half", 12][m].mean() - v[4]) < 2.5
    assert abs(100 * o["needs ten"].mean() - 20) < 2 and abs(100 * np.mean(o["hour+ten"] == J.YES) - 15) < 2
    assert abs(np.mean(t["need"] < 150) - (.29 + .62) / 2) < .015 and abs(np.mean(t["need"] * t["bed"] < 150) - (.70 + .95) / 2) < .015                      # EXPECT.md, half sum A, half sum B
def test_the_calendar_of_the_game():
    t = J.truth(4000, 6, rain=0., rain_sand=0., skip=0., broke=0., short=0., scoop_broke=0.); o = J.tests(t); a, h, u, d = J.play(t, o, mornings=6); assert all(d[k].all() for k in ("drill", "hour", "bed", "garden1", "garden2", "sand1", "sand2")) and not d["garden3"].any() and (d["ten"] == o["needs ten"]).all()
    d = J.play(t, o, mornings=7)[3]; assert (d["garden3"] == o["half", 12]).all(); d = J.play(t, o, mornings=2)[3]; assert not d["garden1"].any()
    t = J.truth(4000, 6, rain=1., rain_sand=1.); a, h, u, d = J.play(t, J.tests(t)); assert all((a[k] == 0).all() for k in a) and h.max() == 0
