"""python3 -m pytest -q scripts/clean_copy     Plants private things on purpose and looks whether the check shouts. All names here are invented. Half a minute.
The bad words are put together from pieces, so that this file does not set off the check itself."""
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_clean_copy as cc  # noqa: E402
import make_clean_copy as mk  # noqa: E402
import wifi_outside  # noqa: E402

NAME = "Zebedee"


def found(root, *words):
    return {(k, f) for k, f, _ in cc.Check(str(root), words or [NAME]).run()}


def put(root, f, data):
    p = root / f; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf8"))


def pdf(words, link=None):
    from pypdf import PdfWriter
    from pypdf.annotations import Link
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    w = PdfWriter(); p = w.add_blank_page(300, 200)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
    p[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
    s = DecodedStreamObject(); s.set_data(f"BT /F1 12 Tf 20 100 Td ({words}) Tj ET".encode()); p[NameObject("/Contents")] = w._add_object(s.flate_encode())
    if link:
        w.add_annotation(0, Link(rect=(0, 0, 50, 50), url=link))
    b = io.BytesIO(); w.write(b); return b.getvalue()


def zipped(name, data):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name, data)
    return b.getvalue()


def test_a_clean_folder_is_clean(tmp_path):
    put(tmp_path, "README.md", "# Hello\n[part](sub/a.md#two-words) and [top](#hello)\n"); put(tmp_path, "sub/a.md", "## Two words\n[back](../README.md)\n")
    put(tmp_path, "p.pdf", pdf("nothing private", "https://example.org/x"))
    assert found(tmp_path) == set()


BAD = {
    "mail address": "write to anna" + "@" + "example.org",
    "home path": "open /ho" + "me/anna/x",
    "private page": "https://claude" + ".ai/artifact/abc",
    "chat text": 'owner' + ': "make it bigger mate"',
    "swear word": "this is bull" + "shit",
    "competition draft": "our answer for Con" + "rad",
    "patent note": "ask a patent " + "attorney",
    "key or token": "gh" + "p_" + "a" * 36,
    "WiFi password": 'WiFi.soft' + 'AP("X", "abcdefgh");',
    "personal name or account": f"thanks {NAME}!",
}


@pytest.mark.parametrize("kind", BAD)
def test_every_kind_is_found_in_a_text_in_a_zip_and_in_a_pdf(tmp_path, kind):
    put(tmp_path, "a.md", BAD[kind] + "\n"); put(tmp_path, "b.3mf", zipped("Metadata/model.config", BAD[kind])); put(tmp_path, "c.zip", zipped("in.zip", zipped("x.txt", BAD[kind])))
    if "(" not in BAD[kind]:
        put(tmp_path, "d.pdf", pdf(BAD[kind].replace("(", "[")))
    f = found(tmp_path)
    for n in ("a.md", "b.3mf", "c.zip") + (("d.pdf",) if (tmp_path / "d.pdf").exists() else ()):
        assert (kind, n) in f, (kind, n)


def test_private_link_behind_harmless_words_in_a_pdf(tmp_path):
    put(tmp_path, "a.pdf", pdf("open it", "https://claude" + ".ai/artifact/abc"))
    assert ("private page", "a.pdf") in found(tmp_path)


def test_place_and_camera_in_a_picture(tmp_path):
    from PIL import Image
    im = Image.new("RGB", (8, 8)); e = im.getexif(); e.get_ifd(0x8825)[1] = "S"; e[0x0110] = "Phone"; im.save(tmp_path / "a.jpg", exif=e)
    assert {("place in a picture", "a.jpg"), ("camera or author in a picture", "a.jpg")} <= found(tmp_path)


def test_links_size_names_of_files_and_large_file_stand_ins(tmp_path):
    put(tmp_path, "a.md", "[gone](x.pdf) ![no](y.png) [h](b.md#nowhere)\n"); put(tmp_path, "b.md", "# Here\n"); put(tmp_path, "c.html", '<img src="z.png"><a href="a.md">')
    put(tmp_path, "big.stl", b"\1" * (cc.LIMIT + 1)); put(tmp_path, "docs/VEN" + "UES.md", "x"); put(tmp_path, f"{NAME}.txt", "x"); put(tmp_path, "l.step", "version https://git-lfs.github.com/spec/v1\n")
    c = cc.Check(str(tmp_path), [NAME]); bad = c.run()
    assert sum(k == "broken link" for k, *_ in bad) == 4
    assert {"over 20 MB", "file that must stay out", "personal name or account", "empty stand-in for a large file"} <= {k for k, *_ in bad}


def test_what_cannot_be_opened_is_not_clean(tmp_path):
    put(tmp_path, "a.pdf", b"%PDF-1.4 broken"); put(tmp_path, "b.3mf", b"PK\3\4 broken")
    assert {("cannot be opened", "a.pdf"), ("cannot be opened", "b.3mf")} <= found(tmp_path)


def test_without_any_name_it_does_not_say_clean(tmp_path, monkeypatch):
    monkeypatch.setattr(cc, "PRIVATE_WORDS", str(tmp_path / "none")); put(tmp_path, "a.md", "x")
    assert cc.Check(str(tmp_path)).run()


def test_the_report_never_repeats_the_private_words(tmp_path):
    for i, v in enumerate(BAD.values()):
        put(tmp_path, f"{i}.md", v)
    out = []; cc.report(cc.Check(str(tmp_path), [NAME]).run(), out.append); t = "\n".join(out)
    assert "NOT CLEAN" in t and NAME not in t and "anna" not in t and "abcdefgh" not in t


def test_wifi_password_goes_out_and_the_project_name_stays(tmp_path):
    src = os.path.join(mk.ROOT, "firmware/dart"); pw = "blueberry"
    for f in ("firmware/dart/kedge_dart/kedge_dart.ino", "firmware/dart/sim/Makefile", "jetson/setup/field.sh", "jetson/setup/hotspot.sh"):
        t = open(os.path.join(mk.ROOT, f), encoding="utf8").read(); old = wifi_outside.old_password(mk.ROOT)
        if not old:
            pytest.skip("the project itself keeps the password outside now")
        put(tmp_path, f, t.replace(f'"{old}"', f'"{pw}"').replace(f":-{old}}}", f":-{pw}}}"))
    put(tmp_path, "a.md", f"Join, password `{pw}`. Password **{pw}**.\nsudo nmcli wifi connect X password {pw} ifname w\nThe project {pw} is fine: cd {pw}\n")
    assert wifi_outside.apply(str(tmp_path)) >= 5 and os.path.isdir(src)
    a = (tmp_path / "a.md").read_text()
    assert a.count(pw) == 2 and "password YOUR_OWN ifname" in a
    assert pw not in (tmp_path / "firmware/dart/kedge_dart/kedge_dart.ino").read_text()
    c = cc.Check(str(tmp_path), [NAME]); c.rules.append(wifi_outside.rule(pw))
    assert not [b for b in c.run() if b[0] == "WiFi password"]
    for f in ("field.sh", "hotspot.sh"):
        subprocess.run(["bash", "-n", str(tmp_path / "jetson/setup" / f)], check=True)


# ---------------------------------------------------------------- the whole program on a small invented project
@pytest.fixture
def project(tmp_path):
    r = tmp_path / "project"; shutil.copytree(HERE, r / "scripts/clean_copy", ignore=shutil.ignore_patterns("__pycache__", "seen.txt"))
    put(r, "scripts/clean_copy/allow.txt", "text | docs/*.md | pages\n"); put(r, "scripts/clean_copy/README_for_strangers.md", "# Hello {DAY}\n{TABLE}\n")
    put(r, "docs/a.md", "# A\nSee [the other](b.md) and [the notes](../private/n.md).\n"); put(r, "docs/b.md", "# B\n"); put(r, "private/n.md", "secret")
    g = lambda *a: subprocess.run(("git", "-C", str(r), "-c", f"user.name={NAME}Quark", "-c", "user.email=x@example.invalid") + a, check=True, capture_output=True)  # noqa: E731
    g("init", "-q"); g("remote", "add", "origin", "https://example.org/quarkzeb/p.git"); g("add", "-A"); g("commit", "-qm", "x")
    return r, g


def run(r, *a):
    p = subprocess.run([sys.executable, str(r / "scripts/clean_copy/make_clean_copy.py"), *map(str, a), "--ref", "HEAD"], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def test_only_the_allowed_files_and_links_become_words(project, tmp_path):
    r, g = project; d = tmp_path / "out"
    code, t = run(r, d); assert code and "new since" in t and not d.exists()
    code, t = run(r, d, "--accept"); assert code == 0, t
    assert sorted(cc.files_of(d)) == ["README.md", "docs/a.md", "docs/b.md"]
    assert (d / "docs/a.md").read_text() == "# A\nSee [the other](b.md) and the notes.\n"


def test_it_stops_for_a_full_folder_a_folder_inside_a_dead_line_and_a_new_file(project, tmp_path):
    r, g = project; d = tmp_path / "out"; put(d, "mine.txt", "keep me")
    code, t = run(r, d, "--accept"); assert code and "not an empty folder" in t and (d / "mine.txt").read_text() == "keep me"
    code, t = run(r, r / "out", "--accept"); assert code and "inside the project" in t
    assert run(r, tmp_path / "o1", "--accept")[0] == 0
    put(r, "docs/new.md", "# New\n"); g("add", "-A"); g("commit", "-qm", "y")
    code, t = run(r, tmp_path / "o2"); assert code and "docs/new.md" in t
    put(r, "scripts/clean_copy/allow.txt", "text | docs/*.md | pages\ntext | docs/gone.pdf | was moved\n")
    code, t = run(r, tmp_path / "o3", "--accept"); assert code and "docs/gone.pdf" in t
    put(r, "scripts/clean_copy/allow.txt", "text | !private/* | no deny lists\n"); assert run(r, tmp_path / "o4", "--accept")[0]


def test_names_come_from_the_history_and_make_it_fail(project, tmp_path):
    r, g = project; put(r, "docs/b.md", f"# B\nmade by {NAME}\nmail quark" + "zeb\n"); g("add", "-A"); g("commit", "-qm", "y")
    code, t = run(r, tmp_path / "out", "--accept"); assert code and "FOUND 2: personal name or account" in t and NAME not in t


def test_the_real_allow_list():
    rules = mk.allow_list(os.path.join(HERE, "allow.txt")); assert len(rules) > 50
    for _, p, _ in rules:
        assert not re.match(r"(knowledge|originals|review|render|docs/(next_version|student|learn|LOG))", p), p
    assert mk.rx("a/**").match("a/b/c") and mk.rx("a/*").match("a/b") and not mk.rx("a/*").match("a/b/c") and mk.rx("a/**/*.py").match("a/x.py")
