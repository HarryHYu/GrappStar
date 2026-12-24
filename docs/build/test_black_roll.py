"""The black plastic plan can not go stale: the grams come out of the sliced files, and every page that names them says the same.   python3 -m pytest -q docs/build/test_black_roll.py
A print file has changed and this is red? docs/next_version/faster_print/black_roll/slice_all.py, then which_black.py there, ../black/card.py and kedge/round11/black_roll.py."""
import hashlib, json, os, re, subprocess, sys, zipfile
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = R + "/docs/next_version/faster_print/"
sys.path.insert(0, F + "black_roll")
import plan as P
LIST = json.load(open(F + "black_roll/sliced/list.json"))
read = lambda f: open(os.path.join(R, f), encoding="utf-8").read()


def test_the_print_files_are_the_ones_that_were_sliced():
    old = [q["file"] for q in LIST.values() if hashlib.sha256(open(f"{R}/{q['file']}", "rb").read()).hexdigest() != q["sha256"]]
    assert not old, f"changed since they were sliced, run slice_all.py again: {old}"


def test_every_black_print_is_100_percent_full():
    for n, q in LIST.items():
        assert q["infill"] == "100%", n
        with zipfile.ZipFile(f"{R}/{q['file']}") as z:
            assert json.loads(z.read("Metadata/project_settings.config"))["sparse_infill_density"] == "100%", q["file"]
            parts = z.read("Metadata/model_settings.config").decode() if "Metadata/model_settings.config" in z.namelist() else ""
        assert set(re.findall(r'key="sparse_infill_density" value="([^"]+)"', parts)) <= {"100%"}, q["file"]


def test_the_grams_add_up_and_agree_with_the_ready_files():
    for n, q in LIST.items():          # weight of the program against the lines counted in the G-code: parts, supports, rim
        assert abs(P.grams(n) - q["parts"] - q["supports"] - q["rim"] - q["start_and_end"]) < 0.5, n
    ready = json.load(open(R + "/base/print_sets/ready/ready.json"))
    for n in ("sled", "yoke", "shaft", "motor", "wiper"):
        assert abs(ready[os.path.basename(LIST[n]["file"])]["grams"] - P.grams(n)) < 0.5, n


def test_every_black_file_of_dart_and_launcher_is_in_the_plan():
    there = {f for f in subprocess.run(["git", "-C", R, "ls-files", "base/print_sets/ready/*PPACF*.3mf", "kedge/pack_v39/WAIT_for_the_five_sizes/ready/*PPA-CF*.3mf"], capture_output=True, text=True).stdout.splitlines() if "/long_plates_only_if_you_want/" not in f}          # there: the same parts on one plate
    assert len(there) >= 8 and there <= {q["file"] for q in LIST.values()}, there - {q["file"] for q in LIST.values()}


def test_what_the_papers_promise_is_true():
    assert P.hand <= P.use < P.every                                # one roll: launcher by hand yes, everything no
    short = [n for n, _, g in P.ORDER if g != "motor" and P.fails(n) < 0]
    assert short == [], "one roll carries the loss of any single plate, since the tall parts are printed in two goes"
    assert min(P.fails(n) for n, _, g in P.ORDER if g != "motor") == P.fails("yoke") > 0


def test_which_black_says_the_sums():
    t, s = read("docs/next_version/faster_print/black_roll/WHICH_BLACK.md"), 0
    for n, w, g in P.ORDER:
        s += P.need(n)
        assert re.search(rf"\| \**{re.escape(w)}\** \| {P.need(n):.0f} g \| {s:.0f} g, {re.escape(P.left(s))} \|", t), w
        if g != "motor":
            assert P.fits(n) in t, w
    assert f"worked by hand ({P.hand + P.reserve:.0f} g)" in t and f"it is {P.hand:.0f} g, {P.use - P.hand:.0f} g left" in t


def test_the_card_says_the_same():
    import pypdf
    r = pypdf.PdfReader(F + "black/BLACK_CARD.pdf")
    t = re.sub(r"\s+", " ", r.pages[0].extract_text())
    assert len(r.pages) == 1 and f"worked by hand, {P.hand:.0f} g." in t
    order = list(dict.fromkeys((n, g) for n, _, g in P.ORDER))          # the two pairs of drills are one column
    assert "Roll must hold " + " ".join(f"{P.grams(n) + 20:.0f} g" for n, _ in order) in t
    assert " ".join(f"{P.fails(n):.0f} g" if P.fails(n) >= 0 else f"{-P.fails(n):.0f} g short" for n, g in order if g != "motor") in t


def test_the_other_papers_say_the_same():
    a, b = read("kedge/round11/BLACK_ROLL.md"), read("docs/review/attack_launcher/WHICH_BLACK_ANSWER.md")
    assert f"| Dart, nothing goes wrong | {P.dart:.0f} g |" in a and f"| **Dart, with the three reprints** | {P.dart + P.reserve:.0f} g |" in a
    assert f"| {P.every + P.reserve:.0f} g |" in a and f"**{P.every + P.reserve:.0f} g**" in b
    assert f"**{P.every + P.reserve - P.use:.0f} g short.**" in b and f"worked by hand ({P.hand + P.reserve:.0f} g)" in b
