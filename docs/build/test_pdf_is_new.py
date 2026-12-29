"""Was every printed sheet built from its text of today?   python -m pytest docs/build/test_pdf_is_new.py     About a minute, most of it for the sheets that are built again.

On 24 December 2026 two safety sheets were old: the text had a new sentence, the PDF did not. SMALL_TESTS_CARD had lost "Nothing printed, no battery in a closed car", THROWN_POINTS the 8.5 J.
Here the words of X.md are counted against the words of X.pdf beside it. Order and layout do not matter, a missing or an extra word does. It does not see pictures, bold letters or two words that changed places."""
import html, importlib.util, os, re, shutil, subprocess, sys
from collections import Counter

import pytest

R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../.."); W = "docs/next_version/which_ground/"
if not shutil.which("pdftotext"): pytest.skip("needs poppler-utils", allow_module_level=True)
if subprocess.run(["git", "-C", R, "config", "core.sparseCheckout"], capture_output=True, text=True).stdout.strip() == "true": pytest.skip("this copy holds only some folders (GitHub): it needs the whole project", allow_module_level=True)
FIVE = ("docs/safety", "docs/next_version/test_days", "docs/next_version/which_ground", "docs/next_version/drill_bite", "docs/next_version/anchor_tests")          # only these: elsewhere many a PDF is a short page with its own text, and its .md is the long paper behind it
OTHER = {"docs/report/paper/second_method/FORECAST_ONE_DRILL.pdf": "the short page and the longer .md come from one program; test_forecast_one_drill.py compares every cell", "docs/build/started_late/STARTED_LATE.pdf": "page and .md come from one program, the .md names its sums in two more lines; test_started_late.py compares every cell", W + "SAND_DAY.pdf": "its text stands in make_sand_pdf.py, see the last test", "base/pack/coupons/COUPON_TEST.pdf": "a short sheet with its own words, made by base/tools/risk_coupon.py; its drying numbers are read by test_black_plastic.py",
         "docs/next_version/faster_print/good_piece/GOOD_PIECE.pdf": "one page for the hand, made by page.py; the .md also says where the numbers come from. test_good_piece.py compares the sentences"}                 # a PDF that is NOT the print of the .md beside it: with its reason
NO_TEXT = {W + "LONG_TEST.pdf": "the last test", "docs/next_version/drill_bite/print/PRINT_CHECK.pdf": "docs/build/test_hand_test_print.py; made by make.py page beside it"}                 # no .md beside it, and who looks at it. The sheets in BUILT are built again below
N = "docs/next_version/"          # sheets whose program writes its own words: built again in a mirror of the repository, then the words are compared. (program, arguments, folder it writes in, sheets)
BUILT = [(N + "test_days/ten_minutes.py", ("page",), N + "test_days", ("TEN_MINUTES.pdf",)), (N + "anchor_tests/evening_chart.py", (), N + "anchor_tests", ("EVENING_CHART.pdf",)), (N + "anchor_tests/strip/make_strip.py", (), N + "anchor_tests", ("strip/STRIP.pdf",)),
         (N + "anchor_tests/first_numbers/make_sentences.py", (), N + "anchor_tests", ("first_numbers/SENTENCES.pdf",)), (N + "anchor_tests/make_guide.py", (), N + "anchor_tests", ("PULL_FORM.pdf", "GARDEN_PULL_TEST.pdf")), (N + "scoop_edge/edge_page.py", (), N + "scoop_edge", ("EDGE.pdf",)),
         (N + "which_way/make_decide.py", (), N + "which_way", ("DECIDE.pdf",)), (N + "which_way/dig_page.py", (), N + "which_way", ("DOES_IT_DIG_IN.pdf",)), (N + "wheels_first/ribs_page.py", (), N + "wheels_first", ("RIBS.pdf",)), (N + "wheels_first/page.py", (), N + "wheels_first", ("WHEELS_FIRST.pdf",)),
         (N + "use_the_scoop/make_pdf.py", (), N + "use_the_scoop", ("USE_THE_SCOOP.pdf",)), (N + "set_before/machine/make_pdf.py", (), N + "set_before/machine", ("FIRST_HOUR.pdf",)), (N + "one_scoop/make_sheet.py", (), N + "one_scoop", ("TEST_SHEET.pdf",)), ("docs/report/paper/is_it_new_page.py", (), "docs/report/paper", ("IS_IT_NEW.pdf",)),
         ("docs/report/paper/one_morning_page.py", (), "docs/report/paper", ("ONE_MORNING.pdf",)), ("docs/business/src/print.js", (), "docs/business", ("WHO_TO_ASK_FIRST.pdf", "AFTER_THE_FINDINGS.pdf")), ("docs/report/how_we_worked/make_pdf.py", (), "docs/report/how_we_worked", ("HOW_WE_WORKED.pdf",)),
         ("docs/report/logbook/make_logbook.py", (), "docs/report/logbook", ("LOGBOOK.pdf", "QUESTIONS.pdf")), ("testkit/tools/make_sheets.py", (), "testkit", tuple(f"protocols/{n}.pdf" for n in ("T0_check_tools", "T1_drill_bite", "T2_pull_out", "T3_righting", "T4_distance", "T5_speed", "T6_winch", "T7_soil", "T8_springs", "T9_stick")))]
MADE = {f"{d}/{p}" for _, _, d, ps in BUILT for p in ps}
SKIP = {}          # a sheet that is known to be old: file and reason. Empty is good


def words(t): return Counter(re.findall(r"[a-z]+|[0-9]+", t.lower().replace("\u00ad", "").replace("\ufb01", "fi").replace("\ufb02", "fl")))
def plain(t):
    for a, b in ((r"<!--.*?-->|<style.*?</style>|!\[[^\]]*\]\([^)]*\)|<img[^>]*>", " "), (r"\[([^\]]*)\]\([^)]*\)", r"\1"), (r"<[^>]+>", " ")): t = re.sub(a, b, t, flags=re.S)
    return html.unescape(t)
def printed(f): return re.sub("[\u2010\u00ad]\n", "", subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True, check=True).stdout)          # a word that the print broke with a hyphen is one word
def tracked():
    """every PDF of the repository that has a text beside it: not the copies in docs/student, not the packed print sheets of base/out, whose tables break inside words"""
    a = subprocess.run(["git", "ls-files", "*.pdf"], cwd=R, capture_output=True, text=True).stdout.split("\n"); return [(f, e) for f in a if f and not f.startswith(("docs/student/", "base/out/")) for e in (".md", ".html") if os.path.exists(os.path.join(R, f[:-4] + e))]
def pdfs(dirs): return sorted(os.path.relpath(os.path.join(p, f), R) for d in dirs for p, _, fs in os.walk(os.path.join(R, d)) for f in fs if f.endswith(".pdf"))
PAIRS = [f for f in pdfs(FIVE) if os.path.exists(os.path.join(R, f[:-4] + ".md")) and f not in OTHER and f not in MADE]


def differs(text, pdf, title=""):
    """(words the print has lost, words the text has no more). A footer may repeat the title and count pages, a long table may repeat its first row"""
    a, b = words(text), words(pdf); return dict(a - b), {k: n for k, n in (b - a).items() if k not in words(title) and not k.isdigit() and k != "page"}


@pytest.mark.parametrize("f", PAIRS)
def test_the_print_has_the_words_of_the_text(f):
    t = open(os.path.join(R, f[:-4] + ".md"), encoding="utf-8").read(); lost, old = differs(plain(t), printed(os.path.join(R, f)), t.lstrip().split("\n")[0] + " " + " ".join(re.findall(r"^(\|.*)\n\|[ :|-]+$", t, re.M)))
    assert not lost and not old, f"{f} is old: build it again from its .md. Only in the text: {list(lost)[:12]}. Only in the print: {list(old)[:12]}"


FAR = [(f, e) for f, e in tracked() if f not in PAIRS and f not in OTHER and f not in MADE and f not in SKIP]


@pytest.mark.parametrize("f, e", FAR)
def test_no_word_of_the_text_is_missing_elsewhere(f, e):
    """all other folders. Many a paper there has a title page, a list of contents or words in pictures: so only words that the print has lost are counted"""
    t = open(os.path.join(R, f[:-4] + e), encoding="utf-8").read(); t = re.sub(r"<(script|title|head)\b.*?</\1>", " ", t, flags=re.S) if e == ".html" else re.sub(r"https?://\S+|^\s*```\w+|^@@\w+|<!--.*?-->|^### Done\?$", " ", t, flags=re.M)
    p = printed(os.path.join(R, f)); lost = differs(plain(t), p)[0]; n = words(plain(t)); lost = [k for k in lost if k.isdigit() or len(k) < 3 or p.lower().count(k) < n[k]]          # "OUT- takes" at the end of a line comes out as "OUTtakes": a word of letters may stick to another
    assert not lost, f"{f} is old: build it again. Only in the text: {lost[:15]}"


@pytest.mark.parametrize("prog, args, folder, sheets", BUILT, ids=[b[0].split("/")[-2] + "/" + b[0].split("/")[-1] for b in BUILT])
def test_built_again_it_has_the_same_words(prog, args, folder, sheets, tmp_path):
    """a mirror of links to the repository, only the folder of the program is a real copy: so nothing here is written over"""
    at = R; to = str(tmp_path)
    for part in folder.split("/"):
        for n in os.listdir(at):
            if n not in (part, ".git"): os.symlink(os.path.join(at, n), os.path.join(to, n))
        at, to = os.path.join(at, part), os.path.join(to, part)
        if at != os.path.join(R, folder): os.mkdir(to)
    shutil.copytree(at, to, ignore=shutil.ignore_patterns("__pycache__")); [os.remove(os.path.join(to, p)) for p in sheets]
    run = subprocess.run([sys.executable if prog.endswith(".py") else "node", os.path.join(str(tmp_path), prog), *args], cwd=os.path.dirname(os.path.join(str(tmp_path), prog)), capture_output=True, text=True, timeout=120, env={**os.environ, "PATH": os.path.dirname(sys.executable) + ":" + os.environ["PATH"]})
    if any(w in run.stderr for w in ("No module named", "FileNotFoundError: [Errno 2] No such file or directory: 'google-chrome'", "Cannot find module")): pytest.skip("this computer cannot build it: " + run.stderr.strip().split("\n")[-1][:120])
    assert run.returncode == 0, run.stderr[-600:]
    for p in sheets:
        lost, old = differs(printed(os.path.join(to, p)), printed(os.path.join(R, folder, p))); assert words(printed(os.path.join(to, p))) and not lost and not old, f"{folder}/{p} is old: run {prog}. New words: {list(lost)[:12]}. Gone: {list(old)[:12]}"


def test_no_sheet_slips_through():
    assert len(PAIRS) >= 20 and {f for f in pdfs(FIVE) if not os.path.exists(os.path.join(R, f[:-4] + ".md"))} <= MADE | set(NO_TEXT), "a new PDF without a .md beside it: add its program to BUILT, or it to NO_TEXT and say who checks it"
    assert all(os.path.exists(os.path.join(R, f)) for f in [*OTHER, *NO_TEXT, *MADE, *SKIP])


def test_a_lost_sentence_is_seen():
    t = "# Card\n\nStop at **15 kg**. [Nothing printed](x.md) in a closed car.\n"; p = "Card\nStop at 15 kg. Nothing printed in a closed car.\nCard page 1"
    assert differs(plain(t), p, "# Card") == ({}, {}) and differs(plain(t), p.replace("15", "10"), "# Card")[0] == {"15": 1}
    assert set(differs(plain(t), p.replace(" Nothing printed in a closed car.", ""), "# Card")[0]) == {"nothing", "printed", "in", "a", "closed", "car"} and differs(plain(t.replace("closed ", "")), p, "# Card")[1] == {"closed": 1}


def test_the_two_sand_sheets_made_by_a_program():
    s = importlib.util.spec_from_file_location("sand_pdf_text", os.path.join(R, W, "make_sand_pdf.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    a = open(os.path.join(R, W, "SAND_ANSWERS.md"), encoding="utf-8").read()
    for f, t in ((W + "SAND_DAY.pdf", " ".join((m.SHORT, a, m.TURN, m.ADULT, m.SUMS, m.MORN2))), (W + "LONG_TEST.pdf", m.LONG)):
        assert differs(plain(t), printed(os.path.join(R, f))) == ({}, {}), f"{f} is old: run {W}make_sand_pdf.py"
