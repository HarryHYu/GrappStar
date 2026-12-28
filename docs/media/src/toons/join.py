"""Puts the project film together. Needs no Blender.
  python join.py fetch                  brings the finished parts of all helpers (branches film/*) into docs/media/film/parts/toons
  python join.py have                   which pictures of which shot are there, which are missing
  python join.py rough OUT.mp4 [SOUND]  the whole film small: finished shots, else their previews; a shot that is not there yet is a grey card with its name
  python join.py shot ID [..]           full HD: parts -> writing on it -> OUT/ID.mp4
  python join.py cut OUT.mp4 [SOUND]    full HD: all shots one after the other, eye flights blended, sound under it"""
import os, sys, glob, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import timeline as TL, punch
REPO = os.path.abspath(os.path.join(HERE, "../../../..")); PARTS = os.path.join(REPO, "docs/media/film/parts/toons"); OUT = os.path.join(os.path.expanduser("~"), "gs_render", "join"); FPS = TL.FPS
HELPERS = ("spirit", "pirate", "moon", "build", "launch", "flight", "drill", "far", "end", "sound") + tuple("render%d" % i for i in range(20)); EYES = (("sp7b_still", "pi1b_stuck"), ("pi3_pull", "ca1_cart"), ("ca1_cart", "mo1b_noair")); HALF = 5       # pictures on each side of a cut that are blended
NOTE = "Computer animation"; NOTED = tuple(k for k, _ in TL.ORDER if k[:2] in ("bu", "ea", "ma") or k[:3] in ("mo5", "mo6", "en5"))
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]


HELD = {"bu4_title": 206, "mo4_empty": 96, "en6_wall": 250}                                                # from this picture on the last drawn one stands (punch.py moves in on it): nobody has to draw them
drawn = lambda k: min(HELD.get(k, 10 ** 6), TL.pictures(k))
RECUT = {"in1_wipe": [("en2_back", 12, 137)], "sp1b_wake": [("sp1_wake", 0, 131)], "sp3b_happy": [("sp3_happy", 0, 50), ("sp3_happy", 80, 97), ("sp3_happy", 120, 188)], "sp4b_stuck": [("sp4_stuck", 9, 104)], "sp5b_alone": [("sp5_alone", 48, 167)], "mo6b_whack": [("mo6_whack", 0, 119), ("mo6b_whack", 120, 311)]}      # the short start: these pictures of finished shots, one after the other (film/spirit has them)
def recut(k): return [(q, i) for q, a, b in RECUT[k] for i in range(a, b + 1)]


def parts(k):
    """[(first, last, file)] of a shot, first to last; a picture that two parts hold comes from the newer file"""
    r = []
    for p in glob.glob(os.path.join(PARTS, k + "_*.mp4")):
        m = re.fullmatch(re.escape(k) + r"_(\d+)_(\d+)\.mp4", os.path.basename(p))
        if m: r.append((int(m[1]), int(m[2]), p))
    return sorted(r)


def missing(k):
    if k in RECUT: s = recut(k); assert len(s) == TL.pictures(k), (k, len(s), TL.pictures(k)); have = {q: {i for a, b, _ in parts(q) for i in range(a, b + 1)} for q, _ in s}; return [n for n, (q, i) in enumerate(s) if i not in have[q]]
    have = {i for a, b, _ in parts(k) for i in range(a, b + 1)}; return [i for i in range(drawn(k)) if i not in have]


def spans(q):
    r = []
    for i in q:
        if r and r[-1][1] == i - 1: r[-1][1] = i
        else: r.append([i, i])
    return ", ".join(f"{a}-{b}" for a, b in r)


def read(p, w=1920, h=1080, small=False):
    f = subprocess.Popen(FF[:-1] + ["-i", p] + (["-vf", f"scale={w}:{h}:flags=area"] if small else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    try:
        while True:
            b = f.stdout.read(w * h * 3)
            if len(b) < w * h * 3: break
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally: f.stdout.close(); f.wait()                                    # also when the reader stops early


def write(p, w=1920, h=1080, crf=12, preset="fast"):
    """rgb pictures in, a film with the right colours for HD out"""
    return subprocess.Popen(FF + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p], stdin=subprocess.PIPE)


def note(im, a=0.62):
    """the small honest line, bottom left"""
    h = im.height; f = ImageFont.truetype(FONT, int(h * 0.028)); d = ImageDraw.Draw(im, "RGBA"); d.text((int(h * 0.035), int(h * 0.952)), NOTE, font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=max(1, h // 700), stroke_fill=(0, 0, 0, int(200 * a))); return im


def shot(k):
    import film as F
    F.load_over(); miss = missing(k)
    if miss: sys.exit(f"{k}: missing {spans(miss)}")
    os.makedirs(OUT, exist_ok=True); w = write(os.path.join(OUT, k + ".mp4")); f = F.OVER.get(k); n = 0; todo = parts(k)
    own = [] if k in RECUT else [max((q for q in todo if q[0] <= i <= q[1]), key=lambda q: os.path.getmtime(q[2])) for i in range(drawn(k))]      # every single picture comes from the newest piece that holds it
    def put(n, x, m):
        im = Image.fromarray(x); t = TL.start(k) + n / FPS
        if f: im = f(n / FPS, im, m)
        if punch.START <= t < punch.END: im = punch.shake(im.convert("RGB"), t - punch.ZERO)              # the build jumps with the song
        if k in NOTED: im = note(im.convert("RGB"))
        w.stdin.write(np.asarray(im.convert("RGB")).tobytes())
    if k in RECUT:
        src = recut(k); n = 0
        while n < len(src):
            q, i = src[n]; best = lambda q, i: max((z for z in parts(q) if z[0] <= i <= z[1]), key=lambda z: os.path.getmtime(z[2])); a, b, p = best(q, i); m = json.load(open(p[:-4] + ".json")) if os.path.exists(p[:-4] + ".json") else {}; n0 = n
            for j, x in enumerate(read(p)):
                if n < len(src) and n > n0 and (src[n][0] != q or best(*src[n])[2] != p): break
                if n < len(src) and src[n] == (q, a + j): put(n, x, m.get(str(a + j), {})); n += 1
            if n == n0: sys.exit(f"{k}: {p} is shorter than its name says")
        w.stdin.close(); w.wait(); print(k, n, "pictures, out of", ", ".join(q for q, _, _ in RECUT[k])); return
    while n < len(own):
        a, b, p = own[n]; m = json.load(open(p[:-4] + ".json")) if os.path.exists(p[:-4] + ".json") else {}; n0 = n
        for j, x in enumerate(read(p)):
            if a + j != n: continue
            if n >= len(own) or own[n][2] != p: break
            last = (x, m.get(str(n), {})); put(n, *last); n += 1
        if n == n0 or (n <= b and n < len(own) and own[n][2] == p): sys.exit(f"{k}: {p} is shorter than its name says")
    for n in range(len(own), TL.pictures(k)): put(n, *last)
    w.stdin.close(); w.wait(); print(k, TL.pictures(k), "pictures")


def ends(k):
    x = list(read(os.path.join(OUT, k + ".mp4"))) ; return x[0], x[-1]


def cut(out, sound=None, crf=17):
    first = {}; last = {}
    for a, b in EYES: last[a] = ends(a)[1].astype(float); first[b] = ends(b)[0].astype(float)
    w = write(out + ".v.mp4", crf=crf, preset="slow"); n = 0
    for k, _ in TL.ORDER:
        N = TL.pictures(k); nx = next((b for a, b in EYES if a == k), None); pv = next((a for a, b in EYES if b == k), None); c = 0
        for i, x in enumerate(read(os.path.join(OUT, k + ".mp4"))):
            if nx and i >= N - HALF: u = (i - (N - HALF) + 1) / (2 * HALF + 1); x = (x * (1 - u) + first[nx] * u).astype(np.uint8)
            if pv and i < HALF: u = (HALF + i + 1) / (2 * HALF + 1); x = (last[pv] * (1 - u) + x * u).astype(np.uint8)
            w.stdin.write(x.tobytes()); c += 1
        assert c == N, (k, c, N); n += c; print(k, c, flush=True)
    w.stdin.close(); w.wait(); finish(out, sound); print(out, n, "pictures", round(n / FPS, 2), "s", os.path.getsize(out) // 1000000, "MB")


def finish(out, sound):
    if sound: subprocess.run(FF + ["-i", out + ".v.mp4", "-i", sound, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True); os.remove(out + ".v.mp4")
    else: os.replace(out + ".v.mp4", out)


def rough(out, sound=None, w=640, h=360):
    v = write(out + ".v.mp4", w, h, 22, "veryfast"); f = ImageFont.truetype(FONT, 22); s = ImageFont.truetype(FONT, 12); last = None; eye = {b: a for a, b in EYES}
    for k, sec in TL.ORDER:
        p = os.path.join(PARTS, f"preview_{k}.mp4"); d = os.path.join(OUT, k + ".mp4"); N = TL.pictures(k); q = [np.array(x) for x in read(d, w, h, True)] if os.path.exists(d) else []; done = len(q) == N      # the finished shot, or else its preview
        if not done: q = [np.array(x) for x in read(p, w, h, True)] if os.path.exists(p) else []
        if not q: im = Image.new("RGB", (w, h), (70, 70, 74)); ImageDraw.Draw(im).text((w / 2, h / 2), k + "  is not there yet", font=f, anchor="mm", fill=(230, 230, 230)); q = [np.asarray(im)]
        q = (q + [q[-1]] * N)[:N]
        for i, x in enumerate(q):
            if k in eye and last is not None and i < 2 * HALF: u = (i + 1) / (2 * HALF + 1); x = (last * (1 - u) + x * u).astype(np.uint8)
            im = Image.fromarray(np.ascontiguousarray(x)); t = TL.start(k) + i / FPS
            if k in NOTED and not done: note(im)
            ImageDraw.Draw(im).text((w - 6, 4), "%s  %d:%04.1f" % (k, t // 60, t % 60), font=s, anchor="ra", fill=(255, 230, 90), stroke_width=1, stroke_fill=(0, 0, 0)); v.stdin.write(np.asarray(im).tobytes())
        last = q[-1].astype(float)
    v.stdin.close(); v.wait(); finish(out, sound); print(out, os.path.getsize(out) // 1000, "kB")


def fetch():
    """only the files of the film are taken out of each branch, nothing is merged. A piece that lies on several branches comes from the newest commit, and every file gets the date of its commit, so that repaired pictures win over old ones (dates from GitHub, through gh; kept in .dates)"""
    from concurrent.futures import ThreadPoolExecutor as X
    import calendar, time
    os.makedirs(PARTS, exist_ok=True); g = ["git", "-C", REPO]; rel = "docs/media/film/parts/toons/"; load = lambda n: json.load(open(os.path.join(PARTS, n))) if os.path.exists(os.path.join(PARTS, n)) else {}
    heads = [l.split("refs/heads/")[1] for l in subprocess.run(g + ["ls-remote", "--heads", "origin", "film/*"], capture_output=True, text=True, check=True).stdout.splitlines()]; subprocess.run(g + ["fetch", "-q", "--depth", "1", "origin"] + [f"+refs/heads/{b}:refs/remotes/origin/{b}" for b in heads], check=True)
    ids, dates = load(".ids"), load(".dates"); slug = re.search(r"([^/:]+/[^/]+?)(?:\.git)?/?$", subprocess.run(g + ["remote", "get-url", "origin"], capture_output=True, text=True, check=True).stdout.strip())[1]; todo = []
    for b in heads:
        for l in subprocess.run(g + ["ls-tree", "-r", "origin/" + b, rel], capture_output=True, text=True, check=True).stdout.splitlines(): todo.append((b, l.split("\t")[1], l.split()[2]))
    def when(q):
        r = subprocess.run(["gh", "api", f"repos/{slug}/commits?sha={q[0]}&path={q[1]}&per_page=1", "--jq", ".[0].commit.committer.date"], capture_output=True, text=True).stdout.strip(); return calendar.timegm(time.strptime(r, "%Y-%m-%dT%H:%M:%SZ")) if r else None
    ask = list({(os.path.basename(q[1]), q[2]): q for q in todo if f"{os.path.basename(q[1])} {q[2]}" not in dates}.values())
    with X(12) as x:
        for q, d in zip(ask, x.map(when, ask)):
            if d: dates[f"{os.path.basename(q[1])} {q[2]}"] = d
    json.dump(dates, open(os.path.join(PARTS, ".dates"), "w")); best = {}; c = {}
    for b, p, sha in todo:
        n = os.path.basename(p); d = dates.get(f"{n} {sha}", 0)
        if n not in best or d > best[n][0]: best[n] = (d, sha, b)
    for n, (d, sha, b) in best.items():
        q = os.path.join(PARTS, n)
        if ids.get(n) == sha and os.path.exists(q): continue                  # also a piece made on this machine keeps its own date
        open(q, "wb").write(subprocess.run(g + ["cat-file", "blob", sha], capture_output=True, check=True).stdout); ids[n] = sha; c.setdefault(b, []).append(n)
        if d: os.utime(q, (d, d))
    json.dump(ids, open(os.path.join(PARTS, ".ids"), "w"))
    for b in c: print(b, "new:", " ".join(sorted(n for n in c[b] if not n.endswith(".json"))))


if __name__ == "__main__":
    a = sys.argv[1:] or ["have"]
    if a[0] == "have":
        for k, _ in TL.ORDER: m = missing(k); print("%-14s %4d pictures  %s%s" % (k, TL.pictures(k), "complete" if not m else "missing " + spans(m), "  (preview)" if os.path.exists(os.path.join(PARTS, f"preview_{k}.mp4")) else ""))
    elif a[0] == "fetch": fetch()
    elif a[0] == "rough": rough(*a[1:3])
    elif a[0] == "shot":
        for k in a[1:]: shot(k)
    elif a[0] == "cut": cut(*a[1:3])
