"""Do all five places say the same about a NO in dry ground?   python check_five.py [folder of the repository]
Names every place where a word is missing. When all five are in, it becomes a test (test_five.py)."""
import os, re, sys; sys.dont_write_bytecode = True
RT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
RULE, SAY = "NO counts only if the drill was also tried in moist or watered ground", "Too dry to say. Water one spot (one can, two evenings before) and try again"
R = lambda f: open(os.path.join(RT, f), encoding="utf-8").read()
flat = lambda t: " ".join(re.sub(r"</?(?:b|i|u|br|p|td|th|tr|li|small)\b[^<>]{0,60}>|\*\*|~", "", t.replace("&nbsp;", " ").replace("\\n", " ")).split()).lower()
def page5(): t = R("docs/build/thin/pages.py"); i = t.index('P("Which door?'); return t[i:t.index("\nP(", i + 5)] if "\nP(" in t[i + 5:] else t[i:]
PLACES = {"drill form": (lambda: R("docs/next_version/drill_bite/BITE_TEST.md"), (RULE, SAY)), "sheet of the three doors": (lambda: R("docs/report/after_the_drill_test/make_plans.py"), (RULE, SAY)), "thin folder, page 5": (page5, (RULE, SAY)),
          "after_a_test.py": (lambda: R("scripts/after_a_test.py") + R("docs/next_version/anchor_tests/first_numbers/small_tests.py"), (SAY,)), "phone page": (lambda: R("docs/build/today_page/facts.py"), (SAY,)), "test kit page": (lambda: R("testkit/tools/enter_app.js"), (SAY,))}
def row(g, wet): return [dict(part="first", ground=g, push_g=1000, lean_deg=45, turned="right", mm10=2, mm20=3, mm40=4, going="no", left_out="", wet=wet)] * 3
def doors():
    """the program behind the test kit: which door for 1 kg, all under 1 cm, by the word dry / moist"""
    sys.path.insert(0, os.path.join(RT, "testkit")); import analyse as A; more = [dict(row("ordinary", "x")[0], push_g=p, lean_deg=l, turned=w) for p, l, w in ((150, 45, "right"), (150, 45, "wrong"), (150, 20, "right")) for _ in range(3)]
    return {n: A.do_s2([dict(r, wet=o) for r in more] + row("ordinary", o) + row("bed", b))["door"] for n, o, b in (("both dry", "dry", "dry"), ("bed moist", "dry", "moist"), ("both moist", "moist", "moist"))}
def missing():
    out = [f"{n}: missing \"{w}\"" for n, (get, words) in PLACES.items() for w in words if w.lower() not in flat(get())]; d = doors()
    if d["both dry"] == "no": out.append("analyse.py: two dry grounds still give door NO")
    for k in ("bed moist", "both moist"):
        if d[k] != "no": out.append(f"analyse.py: {k} should give door NO, gives {d[k]}")
    return out
if __name__ == "__main__":
    m = missing(); print("\n".join(m) or "ALL FIVE SAY THE SAME"); sys.exit(bool(m))
