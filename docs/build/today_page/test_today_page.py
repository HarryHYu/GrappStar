"""Is today.html still true? Fails when a paper, a print, a sheet number, a picture or the help page has changed: then run  python3 make.py  in this folder and look at the page."""
import datetime, json, os, re, shutil, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
if not (shutil.which("pdftotext") and shutil.which("pdfimages")): pytest.skip("needs poppler-utils", allow_module_level=True)
pytest.importorskip("PIL")
import make
PAGE = open(H + "/today.html", encoding="utf-8").read(); D = json.loads(re.search(r'id="data">(.*?)</script>', PAGE, re.S)[1])

def bare(x):
    """without the pictures themselves (another machine packs them differently), with the fingerprints of their files"""
    if isinstance(x, dict): return {k: bare(v) for k, v in x.items() if k not in ("pic", "made", "base")}
    return [bare(v) for v in x] if isinstance(x, list) else x

def test_every_fact_is_still_in_its_paper_and_on_the_page():
    new, old = bare(make.build_page(False)), bare(D)
    for k in new: assert new[k] == old[k], f"{k} on today.html is old: run python3 make.py in docs/build/today_page and look at the page"
    assert set(new) == set(old)
def test_the_page_was_made_from_this_template():
    t = make.with_remember(open(H + "/template.html", encoding="utf-8").read()).split("/*DATA*/"); assert PAGE.startswith(t[0]) and PAGE.endswith(t[1])
def test_small_offline_no_names():
    assert len(PAGE.encode()) < 4e5 and D["base"] == "../../../"
    DATA = re.sub(r"data:image/webp;base64,[\w+/=]+", "", PAGE).lower(); assert not re.search(r"\w@\w", DATA)
    for w in ("http:", "https:", "github", "claude.ai", "\u2013", "\u2014"): assert w not in DATA, w
def test_dates():
    A = [datetime.datetime.fromisoformat(d["at"]) for d in D["dates"]]; assert A == sorted(A) and all(a.utcoffset() == datetime.timedelta(hours=11) for a in A)
def test_a_changed_paper_is_noticed(monkeypatch):
    import facts
    monkeypatch.setitem(facts.DRILL, "src", [(facts.T, "one printed drill in the garden, 21 minutes, by hand")])
    with pytest.raises(SystemExit, match="does not say"): make.build_page(False)
def test_a_new_dart_print_is_noticed(monkeypatch):
    real = make.glob.glob; monkeypatch.setattr(make.glob, "glob", lambda p: real(p) + (["x/new_piece.3mf"] if "print_now" in p else []))
    with pytest.raises(SystemExit, match="new_piece"): make.dart_prints()
def test_a_print_with_new_pieces_takes_the_newer_file():
    P = {p["id"]: p for p in D["prints"]}; old = make.dart_prints()
    for k in ("small_dart_plate_hard", "small_dart_plate_soft"): assert bool(P[k].get("newer")) == (k in old) and os.path.exists(f"{make.R}/{P[k]['path']}")
def test_every_job_says_take_stop_write_and_a_pull_has_its_adult():
    for t in [D["drill"], *D["tasks"]]:
        assert t["take"] and t["do"] and t["stop"] and t["put"], t["id"]
        if t["id"] in ("garden1", "garden2", "sand1", "screw", "oneleg", "onehour"): assert t["gate"] and t["alone"], t["id"] + " without its adult"
def test_a_copy_online_has_no_dead_link(tmp_path):
    import subprocess
    out = tmp_path / "x.html"; subprocess.run([sys.executable, H + "/make.py", "--base", "https://example.org/r", str(out)], check=True, capture_output=True)
    d = json.loads(re.search(r'id="data">(.*?)</script>', out.read_text(encoding="utf-8"), re.S)[1]); assert d["pages"] == dict(pull="", measure="")
