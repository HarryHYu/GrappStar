#!/usr/bin/env python3
"""Puts your phone clips into both films.

    python3 docs/report/rough_cut/put_in.py FOLDER

FOLDER   all your clips together, named by the letter of the shot: A.mov, D_take2.mp4, k 3.MOV. Any size, sideways or upright.
         A still picture works too, for example N.png, the card with the names.
         The text you copied from the page shots.html, saved as a .txt file: it says which take is good.
         voice_long.m4a and voice_short.m4a: you speak the text of NARRATION.pdf, one recording for each film, started together with the film.
In a note on that page:   from 12  (or from 0:12) = the good part starts at second 12.   turn 180 = the picture stands on its head (also 90 and 270).
         Without "from" the film takes the clip from second 3 on, after the date card.
WORDS.txt is made in FOLDER by the first run: there you fill the gaps like [measured on ...].

The films come out in docs/report/rough_cut/my_films. The film before is kept beside them. If something is wrong, the last good film stays as it is.
Your clips are only read, never changed, and nothing goes to the internet. Needs ffmpeg and Pillow (Mac: brew install ffmpeg, pip3 install pillow)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    import rough_cut as r
    import check_films as cf
except ImportError as e:
    sys.exit(f"Stop: {e.name} is missing. Type: pip3 install pillow")

H = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/my_films"; NAME = dict(long="my_film_4_minutes.mp4", short="my_film_55_seconds.mp4")
KEYS = list(r.SHOT); LET = {chr(65 + i): k for i, k in enumerate(KEYS)}; PIC = (".png", ".jpg", ".jpeg")
SPARE = {chr(65 + len(KEYS) + i): k for i, k in enumerate(r.SAND)}
EXT = PIC + (".mov", ".mp4", ".m4v", ".mkv", ".webm", ".avi", ".3gp")
BOX = (1920, 910)                                      # the picture ends above the words, so that no ruler and no scale is hidden
LOUD = -18.0


def name_of(fn):
    """'D_take2.mov' -> ('D', 2, 0). Not one of ours: None"""
    s = os.path.splitext(fn)[0].strip(); t = re.search(r"[ _-]*turn[ _-]*(90|180|270)", s, re.I); turn = int(t[1]) if t else 0
    s = s[:t.start()] + s[t.end():] if t else s
    m = re.fullmatch(r"(?:shot[ _-]*)?([A-Qa-q])(?:[ _-]*\(?(?:take|t)?[ _-]*(\d{1,2})\)?)?", s, re.I); return (m[1].upper(), int(m[2]) if m[2] else None, turn) if m else None


def voice_of(f):
    m = re.fullmatch(r"voice[ _-]*(long|short)\.\w+", f, re.I); return m[1].lower() if m else None


def marks(folder):
    """what the copied text says: letter -> (good take or None, note)"""
    out, seen = {}, False
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(".txt") or f == "WORDS.txt" or f.startswith("."): continue
        for l in open(os.path.join(folder, f), encoding="utf-8-sig", errors="replace").read().splitlines():
            m = re.match(r"\s*Shot ([A-Q]),", l)
            if m: seen = True; g = re.search(r": done, take (\d+)", l); n = re.search(r"\. Note: (.*)", l); out[m[1]] = (int(g[1]) if g else None, n[1] if n else "")
    return out, seen


def second(note):
    m = re.search(r"\bfrom\s+(?:second\s+)?(?:(\d{1,2}):)?(\d{1,3}(?:\.\d+)?)\b", note, re.I); return int(m[1] or 0) * 60 + float(m[2]) if m else None


def probe(fn):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", fn], capture_output=True, text=True)
    try: j = json.loads(p.stdout)
    except ValueError: return None
    if fn.lower().endswith(PIC): return dict(d=1e6, sound=False, trc="", idx=0, still=True) if any(s.get("width") for s in j.get("streams", [])) else None
    v = [s for s in j.get("streams", []) if s["codec_type"] == "video" and s.get("width") and not s.get("disposition", {}).get("attached_pic")]
    try: d = float(v[0].get("duration") or j["format"]["duration"])
    except (IndexError, KeyError, ValueError): return None
    return dict(d=d, sound=any(s["codec_type"] == "audio" for s in j["streams"]), trc=v[0].get("color_transfer", ""), idx=v[0]["index"]) if d >= 0.5 else None


def choose(folder):
    """-> chosen {letter: dict}, what to tell"""
    mk, text = marks(folder); have, say = {}, []
    for f in sorted(os.listdir(folder)):
        if f.startswith(".") or not os.path.isfile(os.path.join(folder, f)): continue
        if not f.lower().endswith(EXT):
            if not f.lower().endswith(".txt") and not voice_of(f): say.append(f"{f}: not a film, left out.")
            continue
        if voice_of(f): continue
        n = name_of(f)
        if not n: say.append(f"{f}: I do not know which shot this is. Name it by its letter, for example D_take2.mov."); continue
        if n[0] in SPARE: say.append(f"{f}: shot {n[0]} has no place in the films yet. To use it, name it like the card it replaces, for example J."); continue
        p = probe(os.path.join(folder, f))
        if not p: say.append(f"{f}: cannot be opened as a film or is shorter than half a second, left out."); continue
        have.setdefault(n[0], []).append(dict(file=f, path=os.path.join(folder, f), take=n[1], turn=n[2], **p))
    if not text: say.append("No text from the page shots.html found: I took the highest take of each shot.")
    out = {}
    for k, c in sorted(have.items()):
        good, note = mk.get(k, (None, "")); pick = [x for x in c if x["take"] == good] if good else []
        if good and not pick and len(c) == 1 and c[0]["take"] is None: pick = c      # only one clip and no number: that is it
        if good and not pick: say.append(f"Shot {k}: you marked take {good}, but that clip is not in the folder. The card stays."); continue
        if not good:
            top = max(x["take"] or 0 for x in c); pick = [x for x in c if (x["take"] or 0) == top]
            if text: say.append(f"Shot {k}: no take is marked good, I took {pick[-1]['file']}.")
        if len(pick) > 1: say.append(f"Shot {k}: two files with the same take, I took {pick[-1]['file']}.")
        x = pick[-1]; t = re.search(r"\bturn\s*(90|180|270)\b", note, re.I); x["turn"] = int(t[1]) if t else x["turn"]; x["from"] = second(note); out[k] = x
    return out, say


def need(key): return max([s[2] for cut in (r.LONG, r.SHORT) for _, p in cut for s in p if s[0] == r.C and s[1] == key])


def filters():
    t = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout; return "zscale" in t and "tonemap" in t


def ready(k, x, tmp, tone):
    """one clip -> 1920 x 1080, 24 pictures a second, the right length, even sound"""
    n = need(LET[k]); say = []; st = 0.0 if x.get("still") else x["from"]
    if st is not None and st > x["d"] - 0.5: say.append(f"Shot {k}: the clip is only {x['d']:.0f} s long, 'from {st:g}' is behind its end. I took the end of it."); st = None; end = True
    else: end = False
    if st is None: st = max(0.0, min(3.0, x["d"] - n)) if not end else max(0.0, x["d"] - n)
    left = x["d"] - st
    if left < n - 0.1: say.append(f"Shot {k}: only {left:.1f} s of {n} s. The last picture stands still for the rest. Better film it again, longer.")
    turn = {0: "", 90: "transpose=1,", 180: "hflip,vflip,", 270: "transpose=2,"}[x["turn"]]
    hdr = "zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv," if x["trc"] in ("arib-std-b67", "smpte2084") and tone else ""
    vf = (f"[0:{x['idx']}]{hdr}{turn}fps={r.FPS},scale=iw*sar:ih,setsar=1,scale={BOX[0]}:{BOX[1]}:force_original_aspect_ratio=decrease:force_divisible_by=2,format=yuv420p,"
          f"pad={r.W}:{r.HH}:(ow-iw)/2:({BOX[1]}-ih)/2:color=0x303030,tpad=stop_mode=clone:stop_duration={n}[v]")
    gain = 0.0
    if x["sound"]:
        i, _ = cf.loud(x["path"], ["-ss", str(st), "-t", str(n)])
        if i is not None and i > -50: gain = max(-24.0, min(24.0, LOUD - i))      # quieter than that is only hiss: leave it
        else: say.append(f"Shot {k}: hardly any sound in the clip.")
        af = f"[0:a:0]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,volume={gain:.1f}dB,alimiter=limit=0.7:level=false,apad[a]"
    else: af = "anullsrc=r=48000:cl=stereo[a]"; say += [] if x.get("still") else [f"Shot {k}: the clip has no sound."]
    out = f"{tmp}/{k}.mkv"
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-loop", "1", "-framerate", str(r.FPS)] if x.get("still") else ["-ss", f"{st:.3f}"]), "-i", x["path"], "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]", "-frames:v", str(n * r.FPS), "-t", str(n), "-map_metadata", "-1",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-fflags", "+bitexact", out], capture_output=True, text=True)
    q = probe(out) if p.returncode == 0 and os.path.exists(out) else None
    if not q or q["d"] < n - 0.2: return None, [f"Shot {k}: {x['file']} breaks off when it is read. The card stays."]
    say.insert(0, f"Shot {k}: {x['file']}, from second {st:g}, {n} s."); return out, say


def gaps():
    """every line with a [gap]: number -> (film, part, place in it, second, text)"""
    out = []
    for nm, cut in (("long", r.LONG), ("short", r.SHORT)):
        t = 0
        for a, (_, p) in enumerate(cut):
            for b, s in enumerate(p):
                if "[" in r.cap(s): out.append((nm, a, b, t, r.cap(s)))
                t += r.dur(s)
    return out


def words(folder):
    """fills the gaps from WORDS.txt, makes the file if it is not there; -> what to tell, how many are open"""
    fn = os.path.join(folder, "WORDS.txt"); g = gaps(); say, got = [], {}
    if not os.path.exists(fn):
        l = ["Write your own words behind the = sign. / starts a new line. Only numbers you measured, with the day. Empty: the gap stays.", ""]
        for i, (nm, _, _, t, x) in enumerate(g, 1): l += [f"# {nm} film, {int(t) // 60}:{int(t) % 60:02d}: " + x.replace("\n", " / "), f"{i} = ", ""]
        try: open(fn, "w", encoding="utf-8").write("\n".join(l)); say.append("I made WORDS.txt in your folder. Fill the gaps there and run this again.")
        except OSError: say.append("I cannot write WORDS.txt into this folder.")
        return say, len(g)
    for l in open(fn, encoding="utf-8-sig", errors="replace").read().splitlines():
        m = re.match(r"\s*(\d+)\s*=\s*(.*\S)", l)
        if m: got[int(m[1])] = "\n".join(q.strip() for q in m[2].split("/")) if " / " in m[2] else m[2]
    left = 0; d = r.ImageDraw.Draw(r.Image.new("RGB", (8, 8)))
    for i, (nm, a, b, _, old) in enumerate(g, 1):
        t = got.get(i)
        if not t: left += 1; continue
        cut = r.LONG if nm == "long" else r.SHORT; s = cut[a][1][b]; many = int(r.WPS * r.dur(s))
        if len(t.split()) > many: say.append(f"WORDS.txt, line {i}: {len(t.split())} words, nobody can read more than {many} in {r.dur(s)} seconds. The gap stays."); left += 1; continue
        if s[0] != r.T and len(r.wrap(d, t.replace("\n", " "), r.font(46, True), r.W - 260)) > 2: say.append(f"WORDS.txt, line {i}: too long for two lines. The gap stays."); left += 1; continue
        cut[a][1][b] = (s[0], s[1], t) if s[0] == r.T else s[:-1] + (t.replace("\n", " "),); left += "[" in t
    return say, left


def speak(folder, nm, fn):
    """lays the recorded voice over the finished film, everything else gets quieter; the film keeps its length"""
    v = [f for f in sorted(os.listdir(folder)) if voice_of(f) == nm and not f.startswith(".")]
    if not v: return [], False
    src = os.path.join(folder, v[-1]); i, _ = cf.loud(src); want = r.LIMIT[nm][0]
    if i is None or i < -50: return [f"{v[-1]}: I hear nothing in it, left out."], False
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip(); say = [f"Voice: {v[-1]}."]
    if float(p or 0) > want + 0.5: say.append(f"{v[-1]} is {float(p):.0f} s long, the film {want} s: the end of what you say is cut off. Speak shorter.")
    q = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fn, "-i", src, "-filter_complex", f"[0:a]volume=0.3[b];[1:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={max(-24, min(24, -17 - i)):.1f}dB,apad[v];[b][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.7:level=false[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-t", str(want), "-movflags", "+faststart", "-map_metadata", "-1", fn + ".v.mp4"], capture_output=True, text=True)
    if q.returncode: return [f"{v[-1]} cannot be read, the film has no voice."], False
    os.replace(fn + ".v.mp4", fn); return say, True


def main(folder):
    if not os.path.isdir(folder): print(f"Stop: there is no folder {folder}."); return 2
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): print("Stop: the program ffmpeg is missing. On a Mac: brew install ffmpeg"); return 2
    pick, say = choose(folder); [print(t) for t in say]; kept = "Nothing was changed, the last good film is still there."
    if not pick: print("\nNo clip I can use in this folder. " + kept); return 1
    parts = OUT + "/parts"; os.makedirs(parts, exist_ok=True); r.CACHE = parts; tone = filters(); used = []
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        for k, x in pick.items():
            f, t = ready(k, x, tmp, tone); [print(q) for q in t]
            if f: r.FILM[LET[k]] = f; used.append(k)
        if not used: print("\nNot one clip could be read to its end. " + kept); return 1
        t, left = words(folder); [print(q) for q in t]
        try:
            quiet = []
            for nm, cut in (("long", r.LONG), ("short", r.SHORT)):
                r.film(nm, cut, f"{tmp}/{nm}.mp4"); q, has = speak(folder, nm, f"{tmp}/{nm}.mp4"); [print(z) for z in q]
                if not has: quiet.append(nm)
            good = all([cf.show(f"{tmp}/{nm}.mp4", nm) for nm in ("long", "short")])
        except (SystemExit, AssertionError, OSError, subprocess.SubprocessError) as e: print("\nThe film could not be built. " + kept + "\n" + str(e)[-400:]); return 1
        if not good: print("\nThe new film breaks a rule, see BAD above. " + kept); return 1
        for nm in ("long", "short"):
            o = f"{OUT}/{NAME[nm]}"
            if os.path.exists(o): os.replace(o, o.replace(".mp4", "_before.mp4"))
            os.replace(f"{tmp}/{nm}.mp4", o)
    for f in sorted(os.scandir(parts), key=lambda e: -e.stat().st_mtime)[80:]: os.remove(f.path)      # only our own parts, the oldest
    miss = [k for k in LET if k not in used]
    print(f"\nDone: {len(used)} of {len(LET)} shots are in ({', '.join(used)}). Your films: docs/report/rough_cut/my_films")
    if miss: print("Still a card, still to film:"); [print(f"  {k}  {r.SHOT[LET[k]][0]}, {need(LET[k])} s") for k in miss]
    else: print("No card is left.")
    if left: print(f"{left} gaps in the words are still open, see WORDS.txt.")
    if quiet: print("No voice yet in: " + ", ".join(quiet) + ". Speak the text of NARRATION.pdf in your own words and save it as " + " and ".join(f"voice_{q}.m4a" for q in quiet) + ".")
    print("Now watch both films to the end with sound. Does anybody say a name? Is a school, a street or a face in it that should not be?"); return 0


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
