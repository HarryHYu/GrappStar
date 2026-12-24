"""PC test for make_guide.py: python3 -m pytest -q docs/build/test_make_guide.py"""
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("make_guide", os.path.join(HERE, "make_guide.py"))
mg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mg)


def test_clean_removes_em_dashes():
    assert "\u2014" not in mg.clean("a \u2014 b\u2014c \u2013 d")


def test_demote_pushes_headings_down_and_keeps_code():
    md = "# Top\n## Sub\n```\n# not a heading\n```\n"
    out = mg.demote(md, 3, mg.ROOT)
    assert "### Top" in out and "#### Sub" in out and "\n# not a heading" in out


def test_missing_include_gives_placeholder():
    out = mg.d_include(["no/such/file.md"], 2)
    assert "NOT IN THE REPO YET" in out and "no/such/file.md" in out
    assert mg.d_include(["no/such/file.md", "optional"], 2) == ""


def test_dart_printlist_lists_plates():
    """the dart's files are those of its newest print folder, with the warning that the strong black body waits for the measurements"""
    out = mg.printlist_dart()
    for must in ("round11_black_1_leg", "round11_black_3_LAST_the_body", "round11_soft_parts_TPU", ".3mf", "not yet"):
        assert must in out, must
    assert "4_dart_real_black_parts" not in out and "strong_black_parts" not in out, "the file of the round before"


def test_parts_section_has_no_codes():
    t = re.search(r"(?ms)^# 3\. .*?(?=^# 4\. )", mg.build_markdown())[0]
    assert not re.findall(r"\(D\d+\)|\bm2\.5\b|FOLLOWS", t)


def test_protocol_has_the_close_tow_numbers_of_the_program():
    """PROTOCOL.md gives the cap by the length of the line; about 0.3 m of the line lies inside the launcher"""
    t = open(os.path.join(mg.ROOT, "firmware/base/PROTOCOL.md"), encoding="utf-8").read()
    p = re.search(r"\*\*Close-tow cap\.\*\*.*?(?=\n- )", t, re.S)[0]
    m = re.search(r"(\d+) N with `line_m` unknown", p)
    assert int(m[1]) == round(mg.tow_cap(3, None))
    pairs = re.findall(r"(\d+) N (?:at|from) ([\d.]+) m\b", p)
    assert len(pairs) >= 5
    for n, line in pairs:
        assert abs(int(n) - mg.tow_cap(3, float(line) - 0.3)) <= 1.0, (n, line)


def test_full_build_has_every_section_and_no_em_dash():
    md = mg.build_markdown()
    assert "\u2014" not in md
    heads = re.findall(r"^# (\d+)\.", md, re.M)
    assert heads == [str(i) for i in range(1, 17)], heads
    for must in ("battery unplugged", "safety glasses", "20 A fuse", "9.9 V"):
        assert must.lower() in md.lower(), must


def test_base_print_list_and_stages(tmp_path, monkeypatch):
    """The base's chapters come from base/stages: every plate that exists is in the print list and each stage's sheet is in the guide."""
    import glob
    out = mg.printlist_base()
    md = mg.build_markdown()
    plates = [os.path.basename(p) for p in glob.glob(os.path.join(mg.ROOT, "base/stages/*/*.3mf"))]
    assert len(plates) >= 24
    for p in plates:
        assert p in out, p
    for title in ("Stage 0: the measuring card", "Stage 1: the fit test", "Stage 2: the motor", "Stage 3: the winch by hand", "Stage 4: the launcher", "Stage 5: all together"):
        assert f"\n## {title}\n" in md, title
    assert "NOT IN THE REPO YET: `base" not in md
    monkeypatch.setattr(mg, "ROOT", str(tmp_path))
    assert "NOT IN THE REPO YET" in mg.printlist_base()
    assert "NOT IN THE REPO YET" in mg.d_stage(["4_launcher"], 1)


def test_stage_pictures_exist():
    md = mg.d_stage(["4_launcher"], 1) + mg.d_stage(["5_all_together"], 1)
    pics = re.findall(r'\]\((\S+?) "\d+ mm"\)', md)
    assert len(pics) >= 15
    for p in pics:
        assert os.path.exists(os.path.join(mg.ROOT, p)), p


AVOIDED = {0, 3, 45, 46, 19, 20, 26, 27, 28, 29, 30, 31, 32, 43, 44, 38, 48}


def test_every_gpio_in_the_guide_matches_pins_h():
    """Every 'GPIO n' / 'GPIOn' in the built guide and the diagram is a pin pins.h uses (or one it avoids on purpose)."""
    pins = set(mg.read_pins().values())
    assert pins, "pins.h not found"
    md = mg.build_markdown()
    # section 6 is the dart (XIAO ESP32S3, its own pin map in firmware/dart/WIRING.md), not the base's pins.h
    md = re.sub(r"(?ms)^# 6\. .*?(?=^# 7\. )", "", md)
    used = {int(n) for n in re.findall(r"\bGPIO ?(\d+)\b", md)}
    bad = sorted(n for n in used if n not in pins | AVOIDED)
    assert not bad, f"GPIO numbers not in pins.h: {bad}"
    dot = open(os.path.join(HERE, "system_electrical.dot")).read()
    assert not re.search(r"(RPWM|LPWM|R_EN|L_EN|AIN1|AIN2|SDA|SCL|DT|SCK) \d", dot), "hard-coded GPIO in the diagram"
    for name in re.findall(r"\{(PIN_\w+)\}", dot):
        assert name in mg.read_pins(), name


def test_no_personal_names_and_only_embedded_fonts():
    md = mg.build_markdown()
    assert not re.search(r"\bHarry\b(?!HYu)", md), "a personal name in the guide"
    import subprocess
    def helv(path):
        out = subprocess.run(["pdffonts", path], capture_output=True, text=True).stdout
        return sum(1 for line in out.splitlines() if line.startswith("Helvetica"))
    for pdf in ("Wiring_Cheat_Sheet_Base.pdf", "Wiring_Cheat_Sheet_Dart.pdf", "Commands_Cheat_Sheet.pdf",
                "MEASURE_RESULTS.pdf"):
        path = os.path.join(HERE, pdf)
        if os.path.exists(path):
            assert helv(path) == 0, f"non-embedded Helvetica in {pdf}"
    guide = os.path.join(HERE, "GrappStar_Build_Guide.pdf")
    if os.path.exists(guide):
        assert helv(guide) == 0, "non-embedded Helvetica in the build guide"


def test_a_table_with_links_stays_on_the_paper(tmp_path):
    """the address of a link is not printed, so it must not make its column wider (pages 2 and 3 of the guide were cut off)"""
    import subprocess
    far = "../../" + "a_long_folder_name/" * 8 + "file.3mf"
    out = str(tmp_path / "t.pdf")
    mg.build_pdf(f"# T\n\n| # | File | What it is for |\n|---|---|---|\n| 1 | [`file.3mf`]({far}) | the whole launcher and its winch |\n", out=out, doc_title="t")
    box = subprocess.run(["pdftotext", "-bbox", out, "-"], capture_output=True, text=True).stdout
    width = float(re.search(r'<page width="([\d.]+)"', box)[1])
    x = [(float(a), float(b)) for a, b in re.findall(r'<word xMin="(-?[\d.]+)".*?xMax="(-?[\d.]+)"', box)]
    assert len(x) > 8 and min(a for a, _ in x) > 40 and max(b for _, b in x) < width - 40


def _words(md, tmp_path):
    import subprocess
    out = str(tmp_path / "t.pdf")
    mg.build_pdf(md, out=out, doc_title="t")
    box = subprocess.run(["pdftotext", "-bbox", out, "-"], capture_output=True, text=True).stdout
    return float(re.search(r'<page width="([\d.]+)"', box)[1]), [(*map(float, q[:4]), q[4]) for q in re.findall(r'<word xMin="(-?[\d.]+)" yMin="(-?[\d.]+)" xMax="(-?[\d.]+)" yMax="(-?[\d.]+)">(.*?)</word>', box)]


def test_a_long_command_in_a_table_stays_on_the_paper(tmp_path):
    cmd = '{"id":1,"cmd":"reel","until":"tension","duty":0.27,"max_n":10,"until_line_m":0.5,"slack_m":1.5}'
    width, w = _words(f"# T\n\n| Step | Type | You see |\n|---|---|---|\n| 1 | `{cmd}` | the line goes tight and the motor stops |\n", tmp_path)
    assert min(q[0] for q in w) > 40 and max(q[2] for q in w) < width - 40
    assert '{"id":1,' in " ".join(q[4] for q in w).replace("&quot;", '"')


def test_rows_to_write_in_are_high_enough_for_a_pen(tmp_path):
    _, w = _words("# T\n\n| Date | Distance |\n|---|---|\n| | |\n| | |\n| | |\n\nafterword\n", tmp_path)
    y = {q[4]: q[1] for q in w}
    assert y["afterword"] - y["Distance"] > 3 * 18, y
