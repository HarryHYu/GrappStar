#!/usr/bin/env python3
"""Measures the two films against the rules.   python3 docs/report/rough_cut/check_films.py [FILM.mp4 long|short] ...      without words: the newest films
long: 3 to 5 minutes, under 800 MB. short: at most 60 seconds. The rules come from the project's notes: check the official pages before you hand in."""
import json
import os
import re
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
RULE = dict(long=(180.0, 300.0, 800), short=(0.0, 60.0, 800))
OK, NOTE, BAD = "ok  ", "NOTE", "BAD "


def loud(fn, extra=()):
    """loudness (LUFS) and highest peak (dB) of a file; None when it is silent or has no sound"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *extra, "-i", fn, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    i, p = re.findall(r"I:\s+(-?[\d.]+|-inf|nan) LUFS", r.stderr), re.findall(r"Peak:\s+(-?[\d.]+|-inf|nan) dBFS", r.stderr)
    f = lambda q: float(q[-1]) if q and q[-1] not in ("-inf", "nan") else None
    a, b = f(i), f(p); return (None if a is None or a <= -69 else a), b


def measure(fn, kind):
    out = []; add = lambda how, t: out.append((how, t)); lo, hi, mbmax = RULE[kind]
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", fn])); d = float(j["format"]["duration"]); mb = os.path.getsize(fn) / 1e6
    d = max([d] + [float(s["duration"]) for s in j["streams"] if "duration" in s])
    add(OK if lo <= d <= hi else BAD, f"length {int(d // 60)}:{d % 60:05.2f}, allowed {'at most 60 seconds' if kind == 'short' else '3:00 to 5:00'}"); add(OK if mb < mbmax else BAD, f"{mb:.1f} MB, allowed {mbmax}")
    v = [s for s in j["streams"] if s["codec_type"] == "video"]; a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    add(OK if len(v) == 1 and (v[0]["width"], v[0]["height"]) == (1920, 1080) and v[0]["pix_fmt"] == "yuv420p" else BAD, "picture 1920 x 1080, plays everywhere" if v else "no picture")
    tags = {k for s in [j["format"]] + j["streams"] for k in s.get("tags", {}) if re.search("location|gps|make|model|creation", k, re.I)}; add(BAD if tags else OK, "no place, no phone name inside the file" if not tags else f"the file tells {sorted(tags)}")
    if not a: add(BAD, "no sound track")
    else:
        i, p = loud(fn)
        if i is None: add(NOTE, "silent: no sound in it yet")
        else: add(OK if -18 <= i <= -14 else NOTE, f"loudness {i:.1f} LUFS, usual for videos is about -16")
        if p is not None: add(OK if p <= -0.5 else BAD, f"loudest moment {p:.1f} dB, must stay under -0.5")
    sub = os.path.splitext(fn)[0] + ".srt"
    if not os.path.exists(sub): add(NOTE, "no subtitles (.srt) beside the film")
    else:
        q = re.findall(r"(\d+):(\d+):([\d,]+) --> (\d+):(\d+):([\d,]+)\n(.+?)(?:\n\n|\Z)", open(sub, encoding="utf-8").read().strip() + "\n\n", re.S); sec = lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s.replace(",", "."))
        z = [(sec(*x[:3]), sec(*x[3:6]), x[6].replace("\n", " ")) for x in q]; fast = max((len(t) / (b - a) for a, b, t in z), default=0); order = all(p[1] <= n[0] for p, n in zip(z, z[1:])) and z and z[-1][1] <= d
        add(OK if z and fast < 17 and order else BAD, f"{len(z)} subtitles, the fastest {fast:.1f} letters a second, must stay under 17")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", fn, "-an", "-vf", "scale=480:-1,blackdetect=d=0.25:pix_th=0.06:pic_th=0.98", "-f", "null", "-"], capture_output=True, text=True).stderr
    b = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r); add(BAD if b else OK, "no black picture" if not b else "black picture at " + ", ".join(f"{float(x):.1f} to {float(y):.1f} s" for x, y in b)); return out


def show(fn, kind):
    m = measure(fn, kind); print(f"\n{os.path.basename(fn)}"); [print("  " + h + " " + t) for h, t in m]; return not any(h == BAD for h, _ in m)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        for k, n in (("long", "4_minutes"), ("short", "55_seconds")): own = f"{H}/my_films/my_film_{n}.mp4"; a += [own if os.path.exists(own) else f"{H}/rough_cut_{n}.mp4", k]
    if len(a) % 2 or any(k not in RULE for k in a[1::2]): sys.exit(__doc__)
    good = [show(f, k) for f, k in zip(a[::2], a[1::2])]; print("\nThe rules come from the project's notes. Check the official pages before you hand in."); sys.exit(0 if all(good) else 1)
