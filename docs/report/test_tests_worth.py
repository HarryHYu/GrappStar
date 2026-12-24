"""The table of WHAT_IS_EACH_TEST_WORTH.md says what tests_worth.txt says."""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(H, f), encoding="utf-8").read(); MD, TX = rd("WHAT_IS_EACH_TEST_WORTH.md"), rd("tests_worth.txt")
def md(): return [[c.strip().strip("*") for c in l.strip().strip("|").split("|")] for l in MD.split("## The table")[1].split("G = the share")[0].splitlines() if l.startswith("|") and "---" not in l][1:]
def tx(): return [re.match(r"(.{50})\s*(\d+)\s+(\d+)\s+([\d.]+)", l).groups() for l in TX.split("\n\n")[0].splitlines()[1:]]
def test_table():
    a, b = md(), tx(); assert len(a) == 21
    assert sorted((int(x[2]), int(x[4].split()[0]), float(x[5].strip("*"))) for x in a) == sorted((int(m), int(c), float(h)) for _, m, c, h in b)
    h = [float(x[5].strip("*")) for x in a]; assert h == sorted(h, reverse=True)
def test_machine():
    for page, name in (("only the small screw", "small screw "), ("only the small cart", "table cart"), ("only the big scoop", "big scoop"), ("only the stuck cart", "sand morning 1 "), ("cart, screw and scoop", "all three")):
        l = next(x for x in MD.splitlines() if x.startswith("|") and page in x); m = re.search(rf"^   {name}\s*.*?(\d+) /\s+(\d+)", TX.split("MACHINE QUESTION")[1], re.M); assert re.findall(r"\d+", l)[-1] == m.group(2)
def test_small_numbers():
    assert "8.3 tries" in MD and "8.3 tries" in TX and "45 or 23 of 100" in MD and "45 / 23 of 100" in TX and "right in 90" in TX and "one pull in 90" in MD
def test_plan_hours():
    import importlib.util as U; s = U.spec_from_file_location("plan_hours", os.path.join(H, "plan_hours.py")); m = U.module_from_spec(s); s.loader.exec_module(m); assert m.table() in rd("PLAN_HOURS.md"), "run plan_hours.py"
