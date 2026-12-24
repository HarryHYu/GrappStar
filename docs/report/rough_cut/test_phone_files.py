"""python -m pytest -q docs/report/rough_cut/test_phone_files.py      about 1 minute. Files that behave like those of a phone, all made up: HDR, slow motion, HEIC, cut off ...
python docs/report/rough_cut/test_phone_files.py                        prints for each file what put_in.py says"""
import io, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pytest
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_films as cf, put_in as p

# eight colours in a row, as they are on a normal screen: grey, white, skin, sand, orange plastic, blue plastic, grass, black plastic
PATCH = [(128, 128, 128), (235, 235, 235), (205, 155, 130), (200, 175, 135), (225, 95, 35), (40, 85, 165), (75, 115, 50), (30, 30, 32)]
X264 = ("-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709")


def ff(*a, **k): return subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, **k)


def card(w=640, h=360):
    im = np.zeros((h, w, 3)); [im.__setitem__((slice(None), slice(i * w // 8, (i + 1) * w // 8)), c) for i, c in enumerate(PATCH)]; return im


def hdr_card(kind, w=640, h=360):
    """the same picture in BT.2020 light, by the formulas of BT.2100 and BT.2408 (white of a screen = 203 cd/m2), not by ffmpeg -> 16 bit RGB"""
    l = np.power(card(w, h) / 255, 2.4)                 # a normal screen
    l = l @ np.array([[.6274, .3293, .0433], [.0691, .9195, .0114], [.0164, .0880, .8956]]).T * 203
    if kind == "pq": y = np.clip(l / 10000, 0, 1) ** 0.1593017578125; e = ((0.8359375 + 18.8515625 * y) / (1 + 18.6875 * y)) ** 78.84375
    else:
        y = np.maximum(l @ [.2627, .6780, .0593], 1e-6)[..., None] / 1000; s = l / 1000 * y ** (1 / 1.2 - 1)      # a screen of 1000 cd/m2, backwards
        e = np.where(s <= 1 / 12, np.sqrt(3 * s), 0.17883277 * np.log(np.maximum(12 * s - 0.28466892, 1e-9)) + 0.55991073)
    return np.round(np.clip(e, 0, 1) * 65535).astype("<u2")


def tone(sec): return ["-f", "lavfi", "-i", f"sine=440:sample_rate=44100:duration={sec}"]


def film(fn, sec=9, fps=30, w=640, h=360, hdr=None, vf=None, codec=X264, sound=("-c:a", "aac"), more=()):
    if hdr:
        t = dict(hlg="arib-std-b67", pq="smpte2084")[hdr]; raw = hdr_card(hdr, w, h).tobytes(); src = ["-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{w}x{h}", "-r", fps, "-i", "-"]
        vf = f"loop=-1:1,trim=duration={sec},scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le"
        codec = ("-c:v", "libx265", "-preset", "ultrafast", "-crf", "12", "-tag:v", "hvc1", "-color_primaries", "bt2020", "-color_trc", t, "-colorspace", "bt2020nc", "-x265-params", f"log-level=error:colorprim=bt2020:transfer={t}:colormatrix=bt2020nc")
    else:
        raw = card(w, h).astype("u1").tobytes(); src = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps, "-i", "-"]
        vf = f"loop=-1:1,trim=duration={sec},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" + ("," + vf if vf else "")
    ff(*src, *(tone(sec) if sound else []), "-vf", vf, *codec, *(sound or ()), *more, "-t", sec, fn, input=raw)


def noise(fn): ff("-f", "lavfi", "-i", "testsrc2=s=3840x2160:r=30:d=9,noise=alls=60:allf=t", *tone(9), "-c:v", "libx264", "-preset", "ultrafast", "-b:v", "95M", "-maxrate", "95M", "-bufsize", "95M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", 9, fn)


def turned(fn):
    film(fn + ".mp4"); ff("-display_rotation", 90, "-i", fn + ".mp4", "-c", "copy", fn); os.remove(fn + ".mp4")


def late(fn):
    film(fn + ".v.mov", sound=None); ff("-i", fn + ".v.mov", "-itsoffset", 2, *tone(7), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", fn); os.remove(fn + ".v.mov")


def slow(fn):
    """240 pictures a second for 1 s, then 1 s stretched to 8 s, then 1 s: a white bar shows the true time"""
    ff("-f", "lavfi", "-i", "color=black:s=640x360:r=240:d=3", *tone(10), "-vf", "drawbox=x=0:y=0:w=iw:h=ih:c=0x202020:t=fill,geq=lum='if(lt(X,T*W/3),235,40)':cb=128:cr=128,settb=1/2400,setpts='if(lt(T,1),T,if(lt(T,2),1+(T-1)*8,9+T-2))/TB'",
       "-fps_mode", "vfr", "-video_track_timescale", 2400, *X264, "-c:a", "aac", fn)


def still(fn, kind):
    im = Image.fromarray(card(1200, 1600 if kind == "exif" else 900).astype("u1"))
    if kind == "exif": im = im.rotate(90, expand=True); e = Image.Exif(); e[274] = 6; im.save(fn, "JPEG", quality=95, exif=e)      # the phone lies in the file, a flag turns it
    elif kind == "heic": import pillow_heif; pillow_heif.register_heif_opener(); im.save(fn, "HEIF", quality=95)
    else: im.save(fn, "JPEG", quality=95)


def cut(fn, part=0.4, front=False):
    q = fn + ".mov"; film(q, more=("-movflags", "+faststart") if front else ()); b = open(q, "rb").read(); os.remove(q); open(fn, "wb").write(b[:int(len(b) * part)])


FILES = {   # name of the file: how it is made
    "hdr_hlg_30/E.MOV": lambda f: film(f, hdr="hlg"), "hdr_hlg_60/E.MOV": lambda f: film(f, hdr="hlg", fps=60), "hdr_pq/E.mp4": lambda f: film(f, hdr="pq"),
    "changing_rate/E.mov": lambda f: film(f, fps="30000/1001", vf="select='not(eq(mod(n,7),3))*not(between(n,60,75))',setpts='PTS+0.008*sin(N)/TB'", more=("-fps_mode", "vfr", "-video_track_timescale", 30000)),
    "slow_motion_240/E.mov": slow, "upright_flag/E.mov": turned, "square/E.mov": lambda f: film(f, w=480, h=480), "4K_100_MB/E.mov": noise,
    "no_sound/E.mov": lambda f: film(f, sound=None), "mono/E.mov": lambda f: film(f, sound=("-c:a", "aac", "-ac", "1")), "late_sound/E.mov": late,
    "odd_name/E (2) 🚙 [good].mov": film, "capitals/E.MOV": film, "two_clips/E.mov": film, "too_short/E.mov": lambda f: film(f, sec=3),
    "photo_heic/E.HEIC": lambda f: still(f, "heic"), "photo_jpg/E.jpeg": lambda f: still(f, "jpg"), "photo_turned_flag/E.JPG": lambda f: still(f, "exif"),
    "empty/E.mov": lambda f: open(f, "wb").close(), "cut_off/E.mov": cut, "cut_off_front/E.mov": lambda f: cut(f, front=True), "full_range/E.mp4": lambda f: film(f, vf="scale=in_range=tv:out_range=pc,format=yuvj420p", codec=(*X264[:6], "-color_range", "pc", *X264[8:]))}


def make(d):
    def go(n):
        f = os.path.join(d, n); os.makedirs(os.path.dirname(f), exist_ok=True); FILES[n](f)
        if n.startswith("two_clips"): film(f.replace("E.mov", "E (1).mov"), sec=9)
    with ThreadPoolExecutor(3) as ex: list(ex.map(go, FILES))


def through(d, n, frm=None):
    """one folder through put_in.py: what it says, and the finished part"""
    f = os.path.dirname(os.path.join(d, n)); pick, say = p.choose(f); out = None
    if "E" in pick:
        x = pick["E"]; x["from"] = frm if frm is not None else x["from"]; tmp = os.path.join(f, "out"); os.makedirs(tmp, exist_ok=True); out, t = p.ready("E", x, tmp); say += t
    return out, say


def frame(fn, at): return np.asarray(Image.open(io.BytesIO(ff("-ss", at, "-i", fn, "-frames:v", 1, "-vf", "scale=in_color_matrix=bt709:out_range=pc", "-f", "image2pipe", "-c:v", "png", "-", capture_output=True).stdout)).convert("RGB")).astype(float)


def colours(fn, at=1.0):
    im = frame(fn, at)[:910]; q = np.abs(im - 48).max(2) > 12; c = np.where(q.mean(0) > .5)[0]; r = np.where(q.mean(1) > .3)[0]; x0, x1 = c[0], c[-1] + 1; y0, y1 = r[0], r[-1] + 1; w = (x1 - x0) / 8; y = (y0 + y1) // 2
    return [tuple(im[y - 9:y + 9, int(x0 + w * (i + .35)):int(x0 + w * (i + .65))].mean((0, 1)).round().astype(int).tolist()) for i in range(8)], (x1 - x0) / (y1 - y0)


@pytest.fixture(scope="module")
def done(tmp_path_factory):
    d = str(tmp_path_factory.mktemp("phone")); make(d)
    with ThreadPoolExecutor(3) as ex: return d, dict(zip(FILES, ex.map(lambda n: through(d, n), FILES)))


SAYS = {"empty/E.mov": "is empty", "cut_off/E.mov": "cannot open", "cut_off_front/E.mov": "the rest did not arrive", "too_short/E.mov": "Film it again, longer", "no_sound/E.mov": "no sound", "two_clips/E.mov": "there are 2 clips"}


@pytest.mark.parametrize("n", FILES)
def test_file(done, n):
    d, res = done; out, say = res[n]; t = " ".join(say); print(t)
    if n in SAYS: assert SAYS[n] in t and (n == "no_sound/E.mov" or "end it again" in t or "ilm it again" in t or "take this one out" in t)
    else: assert len([x for x in say if "No text from" not in x]) == 1, say                       # nothing to complain about
    if n in ("empty/E.mov", "cut_off/E.mov"): assert out is None; return
    q = p.probe(out); assert abs(q["d"] - 8) < 0.1 and q["sound"]
    if n.startswith(("4K", "slow", "upright")): return
    c, shape = colours(out); off = max(max(abs(a - b) for a, b in zip(x, y)) for x, y in zip(c, PATCH)); assert off <= 4, (off, c)
    assert abs(shape - {"square": 1, "photo_heic": 4 / 3, "photo_jpg": 4 / 3, "photo_turned_flag": 3 / 4}.get(n.split("/")[0], 16 / 9)) < 0.03


def test_slow_motion_keeps_its_time(done):
    """the bar shows the true time: 1 s normal, 1 s stretched to 8 s, 1 s normal. The part starts at second 2 of the clip"""
    out = done[1]["slow_motion_240/E.mov"][0]
    for at in (0.5, 3, 5, 6.5):
        x = 2 + at; true = 1 + (x - 1) / 8 if x < 9 else x - 7; im = frame(out, at)[400]; bar = (im.mean(1) > 128).sum() / (910 * 16 / 9) * 3; assert abs(bar - true) < 0.03, (at, bar, true)


def test_late_sound_stays_late(done):
    out, _ = through(done[0], "late_sound/E.mov", 0.0); lv = lambda a, b: p.r.level(out, f"atrim={a}:{b}")[0]; assert lv(0, 1.8) is None and lv(2.2, 5) > -30


def test_bright_light_is_not_burnt_out(tmp_path):
    """HDR has light brighter than white paper: sky, sun on sand. It must stay in steps, and grey must stay grey"""
    for trc in ("arib-std-b67", "smpte2084"):
        n = 33; l = [list(map(float, x.split())) for x in open(p.table(trc, str(tmp_path / "t.cube"))).read().splitlines()[1:]]; g = [l[i * (n * n + n + 1)] for i in range(n)]
        v = [x[0] * 255 for x in g]; assert all(max(x) - min(x) < 0.002 for x in g) and v == sorted(v) and v[0] == 0
        if trc == "arib-std-b67": up = v[25:]; assert all(b - a > 0.5 for a, b in zip(up, up[1:])) and v[-1] > 253 and v[24] < 246


def test_table_against_another_program(tmp_path):
    """the light of our table against the filter zscale, up to 0.7 of white where neither changes anything"""
    if " zscale " not in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout: pytest.skip("this ffmpeg has no zscale")
    film(str(tmp_path / "a.mov"), sec=1, hdr="pq"); raw = ff("-i", tmp_path / "a.mov", "-frames:v", 1, "-vf", "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709:t=linear,format=gbrpf32le", "-f", "rawvideo", "-", capture_output=True).stdout
    a = np.frombuffer(raw, "<f4").reshape(3, 360, 640)[[2, 0, 1]]; got = [np.clip(a[:, 180, i * 80 + 40], 0, 1) ** (1 / 2.4) * 255 for i in range(8)]
    for x, y in zip(got, PATCH): assert max(abs(x - y)) < 4, (x, y)


def test_names_of_a_phone(tmp_path):
    for n in ("IMG_1234.MOV", "IMG_1235.MOV", "E_take2 (1).mov"): film(str(tmp_path / n), sec=1)
    (tmp_path / "names.txt").write_text("IMG_1234.MOV = D take 2\nimg_1235 = f\n"); pick, say = p.choose(str(tmp_path)); assert {k: (x["file"], x["take"]) for k, x in pick.items()} == {"D": ("IMG_1234.MOV", 2), "F": ("IMG_1235.MOV", None), "E": ("E_take2 (1).mov", 2)}


def test_folder_without_its_whole_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path); os.mkdir("clips"); film("clips/E.mov", hdr="hlg"); pick, _ = p.choose("clips"); out, say = p.ready("E", pick["E"], str(tmp_path)); assert out, say


def test_heic_without_a_reader_says_what_to_do(tmp_path): (tmp_path / "N.HEIC").write_bytes(b"x" * 999); pick, say = p.choose(str(tmp_path)); assert not pick and "screenshot" in " ".join(say)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        make(d)
        with ThreadPoolExecutor(3) as ex: res = list(ex.map(lambda n: (n, *through(d, n)), FILES))
        for n, o, s in res:
            print(f"\n{n}  {os.path.getsize(os.path.join(d, n)) / 1e6:.1f} MB  ->", "film part" if o else "NOT USED"); [print("   ", x) for x in s if "No text from" not in x]
            if o and not n.startswith(("4K", "slow", "upright", "cut")):
                c, ra = colours(o); print("    farthest colour off by", max(max(abs(a - b) for a, b in zip(x, y)) for x, y in zip(c, PATCH)), " width/height %.2f" % ra, c if "hdr" in n else "")
