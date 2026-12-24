"""python -m pytest -q docs/report/rough_cut/test_put_in.py       about 1 minute. All clips are made up with ffmpeg: four coloured corners and a tone."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import pytest
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_films as cf, narration as na, put_in as p, rough_cut as r

RED, GREEN, BLUE, WHITE = (200, 30, 30), (30, 170, 30), (30, 30, 200), (235, 235, 235)


def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def clip(fn, w=640, h=360, sec=6, fps=30, sound=0.3, codec=("-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"), rot=None, corners=(RED, GREEN, BLUE, WHITE)):
    im = Image.new("RGB", (w, h)); [im.paste(c, (x, y, x + w // 2, y + h // 2)) for c, (x, y) in zip(corners, ((0, 0), (w // 2, 0), (0, h // 2), (w // 2, h // 2)))]
    fn = str(fn); im.save(fn + ".png"); raw = fn if rot is None else fn + ".raw.mp4"
    a = ["-f", "lavfi", "-i", f"sine=440:sample_rate=44100:duration={sec}", "-af", f"volume={sound}", "-c:a", "aac", "-shortest"] if sound else []
    ff("-loop", 1, "-framerate", fps, "-t", sec, "-i", fn + ".png", *a, *codec, "-t", sec, *(["-f", "mp4"] if raw != fn else []), raw)
    if rot is not None: ff("-display_rotation", rot, "-i", raw, "-c", "copy", fn); os.remove(raw)
    os.remove(fn + ".png"); return fn


def look(mkv, at=1.0):
    """the four corner colours of the picture inside the grey frame, and its box"""
    png = mkv + ".png"; ff("-ss", at, "-i", mkv, "-frames:v", 1, png); im = Image.open(png).convert("RGB").crop((0, 0, 1920, 910)); q = ImageChops.difference(im, Image.new("RGB", im.size, (48, 48, 48))).point(lambda v: 255 if v > 40 else 0); b = q.getbbox(); x0, y0, x1, y1 = b
    near = lambda c: min((RED, GREEN, BLUE, WHITE), key=lambda k: sum((a - z) ** 2 for a, z in zip(c, k))); dx, dy = (x1 - x0) // 4, (y1 - y0) // 4
    return [near(im.getpixel(z)) for z in ((x0 + dx, y0 + dy), (x1 - dx, y0 + dy), (x0 + dx, y1 - dy), (x1 - dx, y1 - dy))], (x1 - x0) / (y1 - y0), Image.open(png).size


STRAIGHT, HEAD = [RED, GREEN, BLUE, WHITE], [WHITE, BLUE, GREEN, RED]
HEVC = ("-c:v", "libx265", "-preset", "ultrafast", "-tag:v", "hvc1", "-x265-params", "log-level=error", "-pix_fmt", "yuv420p")
HDR = ("-c:v", "libx265", "-preset", "ultrafast", "-tag:v", "hvc1", "-pix_fmt", "yuv420p10le", "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc")
SHAPES = {   # name: (how it is made, corners expected, width / height expected)
    "sideways_hevc_60": (dict(w=1280, h=720, fps=60, codec=HEVC), STRAIGHT, 16 / 9), "upright": (dict(w=360, h=640), STRAIGHT, 9 / 16), "square": (dict(w=400, h=400), STRAIGHT, 1), "very_wide": (dict(w=960, h=270), STRAIGHT, 960 / 270),
    "odd_size": (dict(w=642, h=362, fps="30000/1001"), STRAIGHT, 642 / 362), "small_4_3": (dict(w=320, h=240, fps=15), STRAIGHT, 4 / 3), "four_k": (dict(w=3840, h=2160, sec=4), STRAIGHT, 16 / 9), "hdr_10_bit": (dict(codec=HDR), STRAIGHT, 16 / 9),
    "phone_upright_turned_in_file": (dict(rot=90), [GREEN, WHITE, RED, BLUE], 9 / 16), "phone_upside_down_turned_in_file": (dict(rot=180), HEAD, 16 / 9), "no_sound": (dict(sound=0), STRAIGHT, 16 / 9), "very_quiet": (dict(sound=0.1), STRAIGHT, 16 / 9)}


def one(fn, letter="E", tmp=None, note="", **k):
    x = dict(file=os.path.basename(fn), path=str(fn), take=None, turn=k.get("turn", 0), **p.probe(str(fn))); x["from"] = p.second(note); return p.ready(letter, x, str(tmp))


@pytest.fixture(scope="module")
def shaped(tmp_path_factory):
    d = tmp_path_factory.mktemp("shapes")
    def go(n):
        t = d / n; t.mkdir(); fn = clip(t / (n + ".mov"), **{"sec": 5, **SHAPES[n][0]}); return n, one(fn, tmp=t)
    with ThreadPoolExecutor(3) as ex: return dict(ex.map(go, SHAPES))


@pytest.mark.parametrize("n", SHAPES)
def test_every_shape(shaped, n):
    out, say = shaped[n]; assert out, say; q = p.probe(out); assert abs(q["d"] - 8) < 0.1 and q["sound"]          # shot E is 8 seconds
    c, ratio, size = look(out); assert size == (1920, 1080) and c == SHAPES[n][1] and abs(ratio / SHAPES[n][2] - 1) < 0.02
    assert any("stands still" in s for s in say)                                                                      # all are shorter than 8 s
    i, peak = cf.loud(out); print(n, i, peak)
    if n == "no_sound": assert i is None and any("no sound" in s for s in say)
    else: assert -21 < i < -15 and peak < -1


def test_the_right_seconds(tmp_path):
    a, b = clip(tmp_path / "a.mp4", sec=6), clip(tmp_path / "b.mp4", sec=14, corners=(BLUE, BLUE, BLUE, BLUE)); ff("-i", a, "-i", b, "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1", "-preset", "ultrafast", tmp_path / "E.mp4")
    o, _ = one(tmp_path / "E.mp4", tmp=tmp_path); assert look(o, 1)[0] == STRAIGHT and look(o, 4)[0] == [BLUE] * 4                    # starts at 3: the change comes after 3 s
    o, _ = one(tmp_path / "E.mp4", tmp=tmp_path, note="good, from 0:07"); assert look(o, 0.2)[0] == [BLUE] * 4
    o, s = one(tmp_path / "E.mp4", tmp=tmp_path, note="from 99"); assert o and "behind its end" in s[1]
    o, _ = one(tmp_path / "E.mp4", tmp=tmp_path, turn=180); assert look(o, 1)[0] == HEAD


def test_names(): 
    for n, w in {"A.mov": ("A", None, 0), "K_take2.mp4": ("K", 2, 0), "k 3.MOV": ("K", 3, 0), "shot D take 1.mov": ("D", 1, 0), "B (2).mov": ("B", 2, 0), "C-t4_turn180.mov": ("C", 4, 180), "IMG_1234.MOV": None, "best.mov": None, "S.mov": None, "P_take2.mov": ("P", 2, 0), "A_take123.mov": None}.items(): assert p.name_of(n) == w, n


TEXT = "My shots, 2 of 14 done\n\nDONE\nShot D, Drill turned: done, take 1. Note: from 5\nShot E, The same: done, take 3\nShot A, The plastic dart: 2 takes, none good yet\n"


def test_takes(tmp_path):
    for n in ("D_take1", "D_take2", "E_take1", "A_take1", "A_take2", "G", "O"): clip(tmp_path / (n + ".mp4"), sec=1)
    (tmp_path / "H.mov").write_bytes(b"not a film"); (tmp_path / "._D.mov").write_bytes(b"x"); (tmp_path / "IMG_1.mov").write_bytes(b"x")
    pick, say = p.choose(str(tmp_path)); assert pick["D"]["file"] == "D_take2.mp4" and any("No text" in s for s in say)      # no text: the highest take
    (tmp_path / "shots.txt").write_text(TEXT); pick, say = p.choose(str(tmp_path)); t = " ".join(say)
    assert pick["D"]["file"] == "D_take1.mp4" and pick["D"]["from"] == 5 and pick["A"]["file"] == "A_take2.mp4" and set(pick) == {"A", "D", "G", "O"} and "marked take 3" in t and "H.mov" in t and "IMG_1" in t and "._D" not in t


@pytest.fixture
def quick(tmp_path, monkeypatch):
    """the whole way with a stand-in for the slow building of the film"""
    out, inn = tmp_path / "films", tmp_path / "in"; inn.mkdir(); monkeypatch.setattr(p, "OUT", str(out)); monkeypatch.setattr(r, "FILM", {});
    def fake(n, c, o, voice=None): r.check(n, c); open(o, "w").write(n + str(sorted(r.FILM)) + str(c)); open(o.replace(".mp4", ".srt"), "w").write(r.srt(c))
    monkeypatch.setattr(r, "film", fake); monkeypatch.setattr(cf, "show", lambda f, k: True); return out, inn, monkeypatch


def test_bad_folders_do_not_touch_the_last_film(quick, capsys):
    out, inn, mp = quick; clip(inn / "D.mp4", sec=9); assert p.main(str(inn)) == 0; f = out / p.NAME["long"]; old = f.read_text(); assert "drill150" in old
    t = capsys.readouterr().out; assert "1 shots are in" in t and "still to film" in t and "\n  A " in t and "\n  D " not in t
    e = inn / "empty"; e.mkdir(); assert p.main(str(e)) == 1; (e / "A.mov").write_bytes(os.urandom(5000)); (e / "notes.docx").write_text("x"); assert p.main(str(e)) == 1 and p.main(str(e / "nothing")) == 2 and f.read_text() == old
    mp.setattr(cf, "show", lambda *a: False); assert p.main(str(inn)) == 1 and f.read_text() == old                               # breaks a rule
    mp.setattr(r, "film", lambda *a, **k: sys.exit("ffmpeg died")); assert p.main(str(inn)) == 1 and f.read_text() == old; assert "last good film is still there" in capsys.readouterr().out
    assert sorted(x.name for x in out.iterdir()) == sorted([*p.NAME.values(), "parts", "SAY_long.txt", "SAY_short.txt", *[x.replace(".mp4", ".srt") for x in p.NAME.values()]])                                                          # nothing half made is left


def test_cut_off_clip_is_not_taken(quick):
    out, inn, _ = quick; b = open(clip(inn / "x.mkv", sec=9), "rb").read(); os.remove(inn / "x.mkv"); (inn / "D.mkv").write_bytes(b[:len(b) // 3]); clip(inn / "E.mp4", sec=9); assert p.main(str(inn)) == 0 and "drill1kg" in (out / p.NAME["long"]).read_text()


def test_film_before_is_kept_and_picture_works(quick):
    out, inn, _ = quick; clip(inn / "D.mp4", sec=9); p.main(str(inn)); Image.new("RGB", (800, 600), RED).save(inn / "N.png"); r.FILM.clear(); assert p.main(str(inn)) == 0
    assert "'names'" in (out / p.NAME["short"]).read_text().split("]")[0] and "'names'" not in (out / p.NAME["short"].replace(".mp4", "_before.mp4")).read_text().split("]")[0]


def test_words(quick):
    out, inn, _ = quick; new = lambda ks=(): dict(long=r.long_cut(ks), short=r.short_cut()); c = new(); g = p.gaps(c); assert p.words(str(inn), c)[1] == len(g); w = inn / "WORDS.txt"; t = w.read_text(); assert sum(l.endswith(" = ") for l in t.splitlines()) == len(g) + 2
    w.write_text(t.replace("long.3.t1 = ", "long.3.t1 = At 150 g: 4 mm, 27 December / At 1 kg: 31 mm, 27 December").replace("long.3.t2 = ", "long.3.t2 = " + "word " * 90)); c = new(); say, left = p.words(str(inn), c)
    has = lambda c: any(r.cap(s) == "At 150 g: 4 mm, 27 December\nAt 1 kg: 31 mm, 27 December" for _, q in c["long"] for s in q); assert left == len(g) - 1 and "too much to read" in say[0] and has(c)
    before = w.read_text(); c = new(("table", "locked", "free")); say, left = p.words(str(inn), c); assert w.read_text().startswith(before) and "long.3.x_small = " in w.read_text() and "New gaps" in say[0] and has(c)      # other shots came in: his words stay where they belong


def test_extra_shots_and_opening(quick, capsys):
    out, inn, _ = quick; f = lambda n: (out / p.NAME[n]).read_text(); clip(inn / "A.mp4", sec=9); clip(inn / "O.mp4", sec=9); (inn / "WORDS.txt").write_text("opening = hand\n"); assert p.main(str(inn)) == 0
    assert "only work together" in capsys.readouterr().out and "stuck cart in dry sand" not in f("long") and "an anchor for stuck rovers" in f("short")
    clip(inn / "P.mp4", sec=9); clip(inn / "R.mp4", sec=9); r.FILM.clear(); assert p.main(str(inn)) == 0 and "stuck cart in dry sand" in f("long") and "tin of salt" in f("long") and "tin of salt" in (out / "SAY_long.txt").read_text()


def test_left_out(quick, capsys):
    out, inn, _ = quick; f = lambda n: (out / p.NAME[n]).read_text(); clip(inn / "A.mp4", sec=9); clip(inn / "C.mp4", sec=9); w = inn / "WORDS.txt"; go = lambda t: (w.write_text(t), r.FILM.clear(), p.main(str(inn)), capsys.readouterr().out)[2:]
    code, t = go("leave out = \n"); assert code == 0 and "'parts'" in f("long") and "Left out" not in t                                          # an empty line changes nothing
    code, t = go("leave out = c and F\n"); say = (out / "SAY_long.txt").read_text(); assert code == 0 and "C.mp4 is not used" in t and "Left out, with their words: C, F." in t and "\n  C " not in t and "\n  F " not in t
    for a in ("these test pieces", "how many"): assert a not in f("long")
    assert "these test pieces" not in say and "Shapes" not in say and "Pulled slowly" in say and "[number] kg, on [day]" in say
    old = f("long"); code, t = go("leave out = CFG\n"); assert code == 1 and "opening = hand" in t and "last good film" in t and f("long") == old          # the short film: too many computer pictures
    code, t = go("Leave_out = C, F, G\nopening = hand\n"); assert code == 0 and "Long screw" not in f("long") and "It held" not in f("short") and "kg, on" not in (out / "SAY_short.txt").read_text() and "Measured: [number] kg" not in (out / "SAY_long.txt").read_text()
    code, t = go("leave out = B C D E F G I\nopening = hand\n"); assert code == 1 and "at least 3:00" in t and "seconds are missing" in t and "G (26 s, one whole pull" in t
    code, t = go("leave out = A, M, N, O, S, C\n"); assert code == 0 and "A stays" in t and "M stays" in t and "N stays" in t and "O only comes in" in t and "do not know S" in t and "'hand'" in f("long")


def test_words_stay_with_their_place_when_shots_go(quick):
    out, inn, _ = quick; (inn / "WORDS.txt").write_text("long.3.t2 = Long screw / measured: 5 kg, 28 December\nlong.3.t1 = WRONG\n"); c = dict(long=r.leave_out(r.long_cut(), ["drill150", "drill1kg"]), short=r.short_cut()); p.words(str(inn), c)
    assert "5 kg, 28 December" in str(c["long"]) and "WRONG" not in str(c["long"]) and "What failed" not in str(r.leave_out(r.long_cut(), ["fail"]))      # a chapter without a shot goes too


def test_no_film_promises_what_a_door_does_not_have():
    t = str([r.LONG, r.SHORT_REST, na.LONG, na.SHORT]); assert "whole anchor in soil" not in t and "five shapes" not in t and t.count("[your next test]") == 4


def band(fn, hz, at, n): return r.level(fn, f"atrim={at}:{at + n},bandpass=f={hz}:width_type=q:w=8")[0]


def test_loud_and_voice_on_top(tmp_path, monkeypatch):
    own = clip(tmp_path / "D.mp4", sec=6); monkeypatch.setattr(r, "FILM", {"drill150": own}); monkeypatch.setattr(r, "check", lambda *a: None); cut = [("What we measured", [(r.C, "drill150", 6, "One."), (r.T, 5, "Two."), (r.C, "drill150", 6, "Three.")])]
    o = tmp_path / "a.mp4"; r.film("short", cut, str(o)); i, peak = r.level(str(o)); assert abs(i + 16) < 1 and peak < -0.5 and o.with_suffix(".srt").read_text().count("-->") == 3
    v = tmp_path / "voice_short.m4a"; ff("-f", "lavfi", "-i", "sine=1500:duration=8", "-af", "volume=0.05", v); assert p.voice(str(tmp_path), "short", 17)[0] == str(v); r.film("short", cut, str(o), voice=str(v)); i, peak = r.level(str(o)); assert abs(i + 16) < 1.5 and peak < -0.5
    assert band(str(o), 1500, 1, 4) - band(str(o), 440, 1, 4) > 10 and band(str(o), 440, 12, 4) - band(str(o), 440, 1, 4) > 8                      # the voice is on top; the rest comes back when nobody speaks
    assert "cut off" in p.voice(str(tmp_path), "short", 5)[1][1]; v.write_bytes(b"x"); assert p.voice(str(tmp_path), "short", 17)[0] is None


def test_every_film_we_can_build():
    for n, c in [("long", r.long_cut()), ("long", r.long_cut(r.EXTRA)), *(("short", r.short_cut(k)) for k in r.OPENING)]: r.check(n, c); r.srt(c); assert na.say(c, n).count("\n") > 10
    assert all(sum(r.dur(s) for s in q) == 8 for q, _, _ in r.OPENING.values()) and r.seconds(r.short_cut()) == 55


def test_check_finds_what_is_wrong(tmp_path):
    a = tmp_path / "a.mp4"; ff("-f", "lavfi", "-i", "color=red:s=1920x1080:r=24:d=61", "-f", "lavfi", "-i", "sine=440:duration=61", "-vf", "drawbox=t=fill:c=black:enable='between(t,5,6)'", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-af", "volume=20dB", "-c:a", "aac", "-shortest", a)
    bad = " ".join(t for h, t in cf.measure(str(a), "short") if h == cf.BAD); assert "length" in bad and "black picture at 5.0" in bad and "loudest" in bad
    assert any(h == cf.BAD and "length" in t for h, t in cf.measure(str(a), "long"))


def test_facts_and_questions_no_text_to_read_aloud():
    for cut, w in ((r.long_cut(), na.LONG), (r.short_cut(), na.SHORT)):
        q = na.plan(cut, w); assert all(a[0] + a[1] <= b[0] for a, b in zip(q, q[1:]))
    with pytest.raises(AssertionError): na.plan(r.short_cut(), {**na.SHORT, "2.hand": ("We have built an anchor.", "What is it?")})


def test_clips_in_the_folder_of_the_phone_are_not_passed_over(tmp_path):
    (tmp_path / "100APPLE").mkdir(); (tmp_path / "100APPLE" / "A.mov").write_bytes(b"x"); (tmp_path / "100APPLE" / "._A.mov").write_bytes(b"x"); (tmp_path / "empty").mkdir()
    pick, say = p.choose(str(tmp_path)); assert not pick and any("100APPLE: a folder with 1 films" in x and "one step up" in x for x in say) and not any("empty" in x for x in say)


def test_the_room_on_the_phone_and_the_evening_rule():
    import phone_space as ps, subprocess
    assert ps.gb("1080p") == (1.1, 4.7) and ps.gb("4K") == (3.1, 12.6) and ps.FREE >= 2 * ps.gb("1080p")[1] > 5 / 2
    t = " ".join(subprocess.run(["pdftotext", os.path.join(os.path.dirname(os.path.abspath(p.__file__)), "PHONE_TO_FILM.pdf"), "-"], capture_output=True, text=True).stdout.split())
    for w in ("1080p at 30", "Not 4K.", "10 GB free", "1 to 5 GB, in 4K 3 to 13 GB", "The numbers as text into the chat", "Delete nothing on the phone before the Sunday copy"): assert w in t, w
