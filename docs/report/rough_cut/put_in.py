#!/usr/bin/env python3
"""Puts your phone clips into both films.

    python3 docs/report/rough_cut/put_in.py FOLDER

FOLDER   all your clips together, named by the letter of the shot: A.mov, D_take2.mp4, k 3.MOV. Any size, sideways or upright.
         Names of the phone work too, if a .txt file in FOLDER says which is which, one line for each:  IMG_1234.MOV = D take 2
         A still picture works too, for example N.png, the card with the names.
         The text you copied from the page shots.html, saved as a .txt file: it says which take is good.
         voice_long.m4a and voice_short.m4a: you answer the questions of NARRATION.pdf in your own words, one recording for each film, started together with the film.
In a note on that page:   from 12  (or from 0:12) = the good part starts at second 12.   turn 180 = the picture stands on its head (also 90 and 270).
         Without "from" the film takes the clip from second 3 on, after the date card.
WORDS.txt is made in FOLDER by the first run: there you fill the gaps like [measured on ...] and choose the opening of the short film.
         leave out = C, F, G   in WORDS.txt: these shots go, with their sentence, their result and their voice text. The films stay inside the rules, or you are told what is missing.

The films come out in docs/report/rough_cut/my_films, each with its subtitles (.srt) and with SAY_....txt, the facts and questions for each second. The film before is kept beside them. If something is wrong, the last good film stays as it is.
Your clips are only read, never changed, and nothing goes to the internet. Needs ffmpeg and Pillow (Mac: brew install ffmpeg, pip3 install pillow)."""
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    import rough_cut as r
    import narration as na
    import check_films as cf
except ImportError as e:
    sys.exit(f"Stop: {e.name} is missing. Type: pip3 install pillow")

H = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/my_films"; NAME = dict(long="my_film_4_minutes.mp4", short="my_film_55_seconds.mp4")
KEYS = [*r.SHOT, *r.EXTRA]; LET = {chr(65 + i): k for i, k in enumerate(KEYS)}; PIC = (".png", ".jpg", ".jpeg", ".heic", ".heif")
EXT = PIC + (".mov", ".mp4", ".m4v", ".mkv", ".webm", ".avi", ".3gp")
BOX = (1920, 910)                                      # the picture ends above the words, so that no ruler and no scale is hidden
LOUD = -18.0


def name_of(fn):
    """'D_take2.mov' -> ('D', 2, 0). Not one of ours: None"""
    s = re.sub(r"\[[^]]*\]|[^\x20-\x7e]", " ", os.path.splitext(fn)[0]).strip(); s = re.sub(r"(?<=\d)\s*\(\d+\)$", "", s); t = re.search(r"[ _-]*turn[ _-]*(90|180|270)", s, re.I); turn = int(t[1]) if t else 0
    s = s[:t.start()] + s[t.end():] if t else s
    s = s.strip(); m = re.fullmatch(r"(?:shot[ _-]*)?([A-Ra-r])(?:[ _-]*\(?(?:take|t)?[ _-]*(\d{1,2})\)?)?", s, re.I); return (m[1].upper(), int(m[2]) if m[2] else None, turn) if m else None


def voice_of(f):
    m = re.fullmatch(r"voice[ _-]*(long|short)\.\w+", f, re.I); return m[1].lower() if m else None


def marks(folder):
    """what the copied text says: letter -> (good take or None, note)"""
    out, seen = {}, False
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(".txt") or f == "WORDS.txt" or f.startswith("."): continue
        for l in open(os.path.join(folder, f), encoding="utf-8-sig", errors="replace").read().splitlines():
            m = re.match(r"\s*Shot ([A-R]),", l)
            if m: seen = True; g = re.search(r": done, take (\d+)", l); n = re.search(r"\. Note: (.*)", l); out[m[1]] = (int(g[1]) if g else None, n[1] if n else "")
    return out, seen


def called(folder):
    """lines like  IMG_1234.MOV = D take 2  in a .txt file: a phone gives its own names"""
    out = {}
    for f in sorted(os.listdir(folder)):
        if f.lower().endswith(".txt") and f != "WORDS.txt" and not f.startswith("."):
            for l in open(os.path.join(folder, f), encoding="utf-8-sig", errors="replace").read().splitlines():
                m = re.fullmatch(r"\s*(\S.*?)\s*=\s*([A-R])(?:[ ,]+(?:take[ ]*)?(\d{1,2}))?[ .]*", l, re.I)
                if m: q = (m[2].upper(), int(m[3]) if m[3] else None, 0); out[m[1].lower()] = q; out[os.path.splitext(m[1].lower())[0]] = q
    return out


def second(note):
    m = re.search(r"\bfrom\s+(?:second\s+)?(?:(\d{1,2}):)?(\d{1,3}(?:\.\d+)?)\b", note, re.I); return int(m[1] or 0) * 60 + float(m[2]) if m else None


def photo(fn):
    """a still picture, turned the right way and in the colours of a normal screen; None if it cannot be read"""
    from PIL import Image, ImageCms, ImageOps
    try: import pillow_heif; pillow_heif.register_heif_opener()
    except ImportError: pass
    with tempfile.TemporaryDirectory() as t:
        try:
            if fn.lower().endswith((".heic", ".heif")) and ".heic" not in Image.registered_extensions() and shutil.which("sips"):      # a Mac can do it by itself
                subprocess.run(["sips", "-s", "format", "jpeg", fn, "--out", t + "/a.jpg"], capture_output=True); fn = t + "/a.jpg"
            im = Image.open(fn); icc = im.info.get("icc_profile"); im = ImageOps.exif_transpose(im).convert("RGB")
        except (OSError, ValueError, SyntaxError): return None
        if icc:
            try: im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"))
            except (ImageCms.PyCMSError, OSError): pass
        im.thumbnail((3840, 3840)); return im


def broken(fn):
    """why a file cannot be used and what to do, in one sentence"""
    if not os.path.getsize(fn): return "the file is empty, it did not arrive. Send it again."
    if fn.lower().endswith((".heic", ".heif")): return "I cannot read this photo. Make a screenshot of it on the phone and send that."
    return "I cannot open it, it was probably cut off on the way. Send it again."


def probe(fn):
    if fn.lower().endswith(PIC): return dict(d=1e6, sound=False, trc="", idx=0, still=True) if photo(fn) else None
    p = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", fn], capture_output=True, text=True)
    try: j = json.loads(p.stdout)
    except ValueError: return None
    v = [s for s in j.get("streams", []) if s["codec_type"] == "video" and s.get("width") and not s.get("disposition", {}).get("attached_pic")]
    try: d = float(v[0].get("duration") or j["format"]["duration"])
    except (IndexError, KeyError, ValueError): return None
    l = subprocess.run(["ffprobe", "-v", "quiet", "-select_streams", str(v[0]["index"]), "-show_entries", "packet=pts_time", "-of", "csv=p=0", fn], capture_output=True, text=True).stdout.replace(",", " ").split()
    real = max([float(q) for q in l if q != "N/A"], default=0) - float(v[0].get("start_time") or 0)      # a film that was cut off on the way still says its old length
    cut = real < d - 1.5; d = real if cut else d
    return dict(d=d, cut=cut, sound=any(s["codec_type"] == "audio" for s in j["streams"]), trc=v[0].get("color_transfer", ""), idx=v[0]["index"]) if d >= 0.5 else None


def choose(folder):
    """-> chosen {letter: dict}, what to tell"""
    mk, text = marks(folder); names = called(folder); have, say = {}, []
    for d in sorted(os.listdir(folder)):               # a cable copies the phone's own folder, 100APPLE or Camera: the clips lie one step deeper
        q = os.path.join(folder, d); n = sum(f.lower().endswith(EXT) and not f.startswith(".") for f in os.listdir(q)) if os.path.isdir(q) and not d.startswith(".") else 0
        if n: say.append(f"{d}: a folder with {n} films or pictures in it. I only read the folder that you name. Move them one step up, or give me {d} itself.")
    for f in sorted(os.listdir(folder)):
        if f.startswith(".") or not os.path.isfile(os.path.join(folder, f)): continue
        if not f.lower().endswith(EXT):
            if not f.lower().endswith(".txt") and not voice_of(f): say.append(f"{f}: not a film, left out.")
            continue
        if voice_of(f): continue
        n = names.get(f.lower()) or names.get(os.path.splitext(f)[0].lower()) or name_of(f)
        if not n: say.append(f"{f}: I do not know which shot this is. Name it by its letter, for example D_take2.mov."); continue
        p = probe(os.path.join(folder, f))
        if not p: say.append(f"{f}: " + broken(os.path.join(folder, f))); continue
        have.setdefault(n[0], []).append(dict(file=f, path=os.path.abspath(os.path.join(folder, f)), take=n[1], turn=n[2], **p))
    if not text: say.append("No text from the page shots.html found: I took the highest take of each shot.")
    out = {}
    for k, c in sorted(have.items()):
        good, note = mk.get(k, (None, "")); pick = [x for x in c if x["take"] == good] if good else []
        if good and not pick and len(c) == 1 and c[0]["take"] is None: pick = c      # only one clip and no number: that is it
        if good and not pick: say.append(f"Shot {k}: you marked take {good}, but that clip is not in the folder. The card stays."); continue
        if not good:
            top = max(x["take"] or 0 for x in c); pick = [x for x in c if (x["take"] or 0) == top]
            if text: say.append(f"Shot {k}: no take is marked good, I took {pick[-1]['file']}.")
            if not text and len(c) > 1 and len(pick) == 1: say.append(f"Shot {k}: there are {len(c)} clips, I took {pick[0]['file']}. If another one is better, take this one out of the folder.")
        if len(pick) > 1: say.append(f"Shot {k}: two files with the same take, I took {pick[-1]['file']}.")
        x = pick[-1]; t = re.search(r"\bturn\s*(90|180|270)\b", note, re.I); x["turn"] = int(t[1]) if t else x["turn"]; x["from"] = second(note); out[k] = x
    return out, say


def need(key): return max(s[2] for cut in (r.long_cut(r.EXTRA), *map(r.short_cut, r.OPENING)) for _, p in cut for s in p if s[0] == r.C and s[1] == key)


def table(trc, fn, n=33):
    """HDR of a phone -> colours of a normal screen, as a table that every ffmpeg can read (many have no filter for it).
    By the formulas of BT.2100; white of a screen is 203 cd/m2 (BT.2408). Up to 0.75 of white nothing changes, everything brighter is pressed together softly"""
    def light(e):                                      # signal -> cd/m2 of a screen of 1000 cd/m2
        if trc == "smpte2084": q = [x ** (1 / 78.84375) for x in e]; return [10000 * (max(x - 0.8359375, 0) / (18.8515625 - 18.6875 * x)) ** (1 / 0.1593017578125) for x in q]
        s = [x * x / 3 if x <= 0.5 else (math.exp((x - 0.55991073) / 0.17883277) + 0.28466892) / 12 for x in e]; y = 0.2627 * s[0] + 0.6780 * s[1] + 0.0593 * s[2]; return [1000 * y ** 0.2 * x for x in s]
    top = 1000 / 203; k = 0.75; l = [f"LUT_3D_SIZE {n}"]
    for b in range(n):
        for g in range(n):
            for r_ in range(n):
                R, G, B = (x / 203 for x in light([r_ / (n - 1), g / (n - 1), b / (n - 1)]))
                c = [max(0, x) for x in (1.6605 * R - 0.5876 * G - 0.0728 * B, -0.1246 * R + 1.1329 * G - 0.0083 * B, -0.0182 * R - 0.1006 * G + 1.1187 * B)]; m = max(c)
                if m > k: u = (m - k) / (1 - k); w = (top - k) / (1 - k); c = [x / m * min(1, k + (1 - k) * u * (1 + u / w ** 2) / (1 + u)) for x in c]      # the brightest light becomes 1
                l.append(" ".join(f"{x ** (1 / 2.4):.5f}" for x in c))
    open(fn, "w").write("\n".join(l) + "\n"); return fn


def r_loud(fn, extra): return cf.loud(fn, extra)


def ready(k, x, tmp):
    """one clip -> 1920 x 1080, 24 pictures a second, the right length, even sound"""
    n = need(LET[k]); say = []; st = 0.0 if x.get("still") else x["from"]
    if st is not None and st > x["d"] - 0.5: say.append(f"Shot {k}: the clip is only {x['d']:.0f} s long, 'from {st:g}' is behind its end. I took the end of it."); st = None; end = True
    else: end = False
    if st is None: st = max(0.0, min(3.0, x["d"] - n)) if not end else max(0.0, x["d"] - n)
    left = x["d"] - st
    if x.get("cut"): say.append(f"Shot {k}: {x['file']} stops at second {x['d']:.0f}, the rest did not arrive. Send it again.")
    if left < n - 0.1: say.append(f"Shot {k}: only {left:.1f} s of {n} s. The last picture stands still for the rest. Film it again, longer.")
    turn = {0: "", 90: "transpose=1,", 180: "hflip,vflip,", 270: "transpose=2,"}[x["turn"]]
    src = x["path"]
    if x.get("still"): src = f"{tmp}/{k}.png"; photo(x["path"]).save(src)
    hdr = f"scale=in_color_matrix=bt2020,format=gbrp10le,lut3d=file={os.path.basename(table(x['trc'], f'{tmp}/{k}.cube'))}:interp=tetrahedral," if x["trc"] in ("arib-std-b67", "smpte2084") else ""
    vf = (f"[0:{x['idx']}]{hdr}{turn}fps={r.FPS},scale=iw*sar:ih,setsar=1,scale={BOX[0]}:{BOX[1]}:force_original_aspect_ratio=decrease:force_divisible_by=2:out_color_matrix=bt709:out_range=tv,format=yuv420p,"
          f"pad={r.W}:{r.HH}:(ow-iw)/2:({BOX[1]}-ih)/2:color=0x303030,tpad=stop_mode=clone:stop_duration={n}[v]")
    gain = 0.0
    if x["sound"]:
        i, _ = r_loud(x["path"], ["-ss", str(st), "-t", str(n)])
        if i is not None and i > -50: gain = max(-24.0, min(24.0, LOUD - i))      # quieter than that is only hiss: leave it
        else: say.append(f"Shot {k}: hardly any sound in the clip. You can leave it so, your voice comes over it.")
        af = f"[0:a:0]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,volume={gain:.1f}dB,alimiter=limit=0.7:level=false,apad[a]"
    else: af = "anullsrc=r=48000:cl=stereo[a]"; say += [] if x.get("still") else [f"Shot {k}: the clip has no sound. You can leave it so, your voice comes over it."]
    out = f"{tmp}/{k}.mkv"
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-loop", "1", "-framerate", str(r.FPS)] if x.get("still") else ["-ss", f"{st:.3f}"]), "-i", src, "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]", "-frames:v", str(n * r.FPS), "-t", str(n), "-map_metadata", "-1",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-fflags", "+bitexact", out], capture_output=True, text=True, cwd=tmp)
    q = probe(out) if p.returncode == 0 and os.path.exists(out) else None
    if not q or q["d"] < n - 0.2: return None, [f"Shot {k}: {x['file']} breaks off in the middle, it was probably cut off on the way. Send it again."]
    say.insert(0, f"Shot {k}: {x['file']}, from second {st:g}, {n} s."); return out, say


def gaps(cuts):
    """every line with a [gap] -> (its name, film, chapter, place in it, second, text). The name stays the same when other shots come in"""
    out = []
    for nm, cut in cuts.items():
        t, ids = 0, iter(r.sid(cut))
        for a, (_, p) in enumerate(cut):
            for b, s in enumerate(p):
                q = next(ids)
                if "[" in r.cap(s): out.append((f"{nm}.{q}", nm, a, b, t, r.cap(s)))
                t += r.dur(s)
    return out


def read_words(folder):
    fn = os.path.join(folder, "WORDS.txt"); got = {}
    if os.path.exists(fn):
        for l in open(fn, encoding="utf-8-sig", errors="replace").read().splitlines():
            m = re.match(r"\s*(leave[ _]?out|[\w.]+)\s*=\s*(.*\S)", l, re.I)
            if m: got["leave out" if re.fullmatch(r"leave[ _]?out", m[1], re.I) else m[1].lower()] = m[2]
    return got


def left_out(folder):
    """the line  leave out = C, F  in WORDS.txt -> keys of the shots, what to tell"""
    keys, say = [], []
    for x in re.split(r"[\s,;.+]+|\band\b", read_words(folder).get("leave out", "").strip(), flags=re.I):
        for a in ([x] if len(x) == 1 or not re.fullmatch(r"[A-R]+", x) else x):      # C F G, C,F,G and CFG
            k = LET.get(a.upper()) if a else None
            if not a: continue
            if not k: say.append(f"WORDS.txt, leave out: I do not know {a}. Write letters, for example  leave out = C, F")
            elif k in r.MUST: say.append(f"WORDS.txt, leave out: shot {a.upper()} stays, {r.MUST[k]}.")
            elif k in r.EXTRA: say.append(f"WORDS.txt, leave out: {a.upper()} only comes in when its clip is there. Take the clip out of the folder.")
            elif k not in keys: keys.append(k)
    return keys, say


def words(folder, cuts):
    """fills the gaps from WORDS.txt; new gaps are added at its end, nothing in it is ever changed; -> what to tell, how many are open"""
    fn = os.path.join(folder, "WORDS.txt"); g = gaps(cuts); say = []; got = read_words(folder); new = not os.path.exists(fn); old = "" if new else open(fn, encoding="utf-8-sig", errors="replace").read(); l = []
    if new: l += ["Write your own words behind the = sign. / starts a new line. Only numbers you measured, with the day. Empty: the gap stays.", "", "# how the short film begins: rover, hand or words, see OPENINGS.png", "opening = ", "",
                   "# what is true? Door YES: one drill, turned by hand, went in __ of 10 times. Not: the anchor works",
                   "# door HALF: it went in here, __ of __ times, and not there, __ of __. Always both. Shot E shows the way that worked: more push, or dug soil",
                   "# door NO: it did not go in, 0 of __ times. Not: we changed it", "",
                   "# shots you can not film, for example: C, F. They go with their sentence. A, M and N must stay", "leave out = ", "",
                   "# your next test: what do we not know yet, and which test answers it? Only one you really plan. Your door (YES, HALF, NO) names it", ""]
    for key, nm, _, _, t, x in g:
        if not re.search(rf"^\s*{re.escape(key)}\s*=", old, re.M): l += [f"# {nm} film, {int(t) // 60}:{int(t) % 60:02d}: " + x.replace("\n", " / "), f"{key} = ", ""]
    if l:
        try: open(fn, "a", encoding="utf-8").write(("" if new or old.endswith("\n") else "\n") + "\n".join(l)); say.append("I made WORDS.txt in your folder. Fill the gaps there and run this again." if new else "New gaps stand at the end of WORDS.txt.")
        except OSError: say.append("I cannot write WORDS.txt into this folder.")
    left = 0; d = r.ImageDraw.Draw(r.Image.new("RGB", (8, 8)))
    for key, nm, a, b, _, _ in g:
        t = got.get(key)
        if not t: left += 1; continue
        t = "\n".join(q.strip() for q in t.split(" / ")); s = cuts[nm][a][1][b]; many = int(r.WPS * r.dur(s)); short = t.replace("\n", " ")
        if len(short.split()) > many or len(short) >= r.CPS * r.dur(s): say.append(f"WORDS.txt, {key}: too much to read in {r.dur(s)} seconds, at most {many} short words. The gap stays."); left += 1; continue
        if s[0] != r.T and len(r.wrap(d, short, r.font(46, True), r.W - 260)) > 2: say.append(f"WORDS.txt, {key}: too long for two lines. The gap stays."); left += 1; continue
        cuts[nm][a][1][b] = (s[0], s[1], t) if s[0] == r.T else s[:-1] + (short,); left += "[" in t
    return say, left


def voice(folder, nm, want):
    """-> the recording for this film or None, what to tell"""
    v = [f for f in sorted(os.listdir(folder)) if voice_of(f) == nm and not f.startswith(".")]
    if not v: return None, []
    src = os.path.join(folder, v[-1]); i, _ = r.level(src)
    if i is None or i < -50: return None, [f"{v[-1]}: I hear nothing in it, left out."]
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip(); say = [f"Voice: {v[-1]}."]
    if float(p or 0) > want + 0.5: say.append(f"{v[-1]} is {float(p):.0f} s long, the film {want} s: the end of what you say is cut off. Speak shorter.")
    return src, say


def main(folder):
    if not os.path.isdir(folder): print(f"Stop: there is no folder {folder}."); return 2
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): print("Stop: the program ffmpeg is missing. On a Mac: brew install ffmpeg"); return 2
    pick, say = choose(folder); kept = "Nothing was changed, the last good film is still there."; out, t = left_out(folder); say += t
    for k in [k for k in pick if LET[k] in out]: say.append(f"Shot {k}: you left it out, so {pick.pop(k)['file']} is not used.")
    [print(t) for t in say]
    if not pick: print("\nNo clip I can use in this folder. " + kept); return 1
    parts = OUT + "/parts"; os.makedirs(parts, exist_ok=True); r.CACHE = parts; used = []
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        for k, x in pick.items():
            f, t = ready(k, x, tmp); [print(q) for q in t]
            if f: r.FILM[LET[k]] = f; used.append(k)
        if not used: print("\nNot one clip could be read to its end. " + kept); return 1
        keys = [LET[k] for k in used]; begin = read_words(folder).get("opening", "rover").lower()
        if begin not in r.OPENING: print(f"WORDS.txt: opening can be rover, hand or words, not {begin}. I take rover."); begin = "rover"
        for _, ks, _ in r.OPTIONAL:
            if any(k in keys for k in ks) and not all(k in keys for k in ks): print("Shots " + " and ".join(k for k in LET if LET[k] in ks) + " only work together, one of them is missing.")
        full = dict(long=r.long_cut(keys), short=r.short_cut(begin)); cuts = {nm: r.leave_out(c, out) for nm, c in full.items()}; bad = [q for nm in cuts for q in r.too_much(nm, cuts[nm], full[nm])]
        if bad: print("\nToo much is left out. " + kept); [print("  " + q) for q in bad]; return 1
        ids = {nm: r.sid(c) for nm, c in cuts.items()}; t, left = words(folder, cuts); [print(q) for q in t]
        try:
            quiet = []
            for nm, cut in cuts.items():
                v, q = voice(folder, nm, sum(r.dur(s) for _, p in cut for s in p)); [print(z) for z in q]
                r.film(nm, cut, f"{tmp}/{nm}.mp4", voice=v); open(f"{tmp}/{nm}.txt", "w", encoding="utf-8").write(na.say(cut, nm, ids[nm]))
                if not v: quiet.append(nm)
            good = all([cf.show(f"{tmp}/{nm}.mp4", nm) for nm in ("long", "short")])
        except (SystemExit, AssertionError, OSError, subprocess.SubprocessError) as e: print("\nThe film could not be built. " + kept + "\n" + str(e)[-400:]); return 1
        if not good: print("\nThe new film breaks a rule, see BAD above. " + kept); return 1
        for nm in ("long", "short"):
            o = f"{OUT}/{NAME[nm]}"
            if os.path.exists(o): os.replace(o, o.replace(".mp4", "_before.mp4"))
            for x, b in ((".mp4", o), (".srt", o.replace(".mp4", ".srt")), (".txt", f"{OUT}/SAY_{nm}.txt")): os.replace(f"{tmp}/{nm}{x}", b)
    for f in sorted(os.scandir(parts), key=lambda e: -e.stat().st_mtime)[80:]: os.remove(f.path)      # only our own parts, the oldest
    miss = [k for k in LET if k not in used and LET[k] in r.SHOT and LET[k] not in out]; more = [k for k in LET if k not in used and LET[k] in r.EXTRA]
    print(f"\nDone: {len(used)} shots are in ({', '.join(used)}). Your films: docs/report/rough_cut/my_films")
    if out: print("Left out, with their words: " + ", ".join(k for k in LET if LET[k] in out) + ".")
    if miss: print("Still a card, still to film:"); [print(f"  {k}  {r.SHOT[LET[k]][0]}, {need(LET[k])} s") for k in miss]
    else: print("No card is left.")
    if more: print("Extra, only if you do these tests: " + ", ".join(more) + ".")
    if left: print(f"{left} gaps in the words are still open, see WORDS.txt.")
    if quiet: print("No voice yet in: " + ", ".join(quiet) + ". Answer the questions of my_films/SAY_....txt in your own words and save it as " + " and ".join(f"voice_{q}.m4a" for q in quiet) + ".")
    print("Now watch both films to the end with sound. Does anybody say a name? Is a school, a street or a face in it that should not be?"); return 0


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
