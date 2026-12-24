"""Makes the sound of the films and puts it into the finished files. Everything is computed here (folder sounds), nothing is recorded or downloaded.

  python sound.py add NAME [FILM.mp4 [NEW.mp4]]   makes the track and puts it into docs/media/film/NAME.mp4 (or FILM.mp4, or a new file); the picture is copied bit by bit and checked
  python sound.py add all                         the same for every film that is there
  python sound.py wav NAME|all                    only the track -> docs/media/film/sound/NAME.wav
  python sound.py look NAME                       level and spectrogram over the picture numbers, with the moments of the frame data -> docs/media/film/sound/NAME.png
  python sound.py compare [NAME]                  the three variants of a_draw, b_shot, e_drills, measured and drawn one under the other
  python sound.py check [NAME ...]                measures the tracks and says what is wrong
  python sound.py page                            the shot in real time for the home page -> site/media/sound/shot.mp3
  NAME2 (f_pull2, g_home2 ...) is the second version of a film: it is made like the first, with the times of its own recipe in films.py if there is one
  g_home3 shows more than g_home (the dart arrives at the rover) and has its own list of sounds in sounds/tracks.py
  python sound.py list                            names, number of pictures, what is there
Python with numpy and scipy (look and compare: matplotlib too), for example kedge/.venv/bin/python; ffmpeg. Start it again after a film was made anew: it may be used on a film that has sound already."""
import os, subprocess, sys, tempfile, wave
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); FILM = os.path.abspath(os.path.join(HERE, "..", "film")); OUT = os.path.join(FILM, "sound")
import numpy as np
from sounds import cues as C, cuts as K, lib as L, measure as M, tracks as T
SAME = dict(r_two_grounds_tall="r_two_grounds", s_lay_scoop_tall="s_lay_scoop", u_turned_pull_tall="u_turned_pull", loop_dart="turn_dart", loop_dart_small="turn_dart", loop_shot_small="loop_shot"); LOOPS = ("turn_dart", "turn_launcher", "loop_shot") + T.CIRCLE; NAMES = list(T.FILMS) + ["cut15", "cut60", "loop_shot"]; SECOND = [n + "2" for n in T.FILMS if not n.startswith("turn")] + list(T.LATER); FILES = NAMES + SECOND + list(SAME)          # NAME2: second version of a film; its times come from its own recipe in films.py if it has one, else from the first
SHARP = {"motor on", "sled moves", "collar in", "drum free", "release", "rubber stop", "second touch", "blow", "leg folded", "arms swing", "arms at the stop", "line tight", "arms folded", "winch pulls", "set down", "gear takes the sled", "gear rests", "tooth", "leg over", "dart at the roller", "dart in the rail", "dart seated", "nose bites", "sand holds", "leans back", "down again", "cord tight", "pin out", "second pin out"}          # moments that must be heard as a beginning


def count(name): name = SAME.get(name, name); return C.cut(name)[1] if name in ("cut15", "cut60", "loop_shot") else C.frames(name)
def goal(name): return -16.0 if name.startswith("cut") else T.LUFS.get(C.first_of(name))


def track(name, kind=None, cache=None, stems=None):
    """-> two channels, exactly 2000 numbers for each picture; dB the limiter held; [(second, what)]"""
    name = SAME.get(name, name)
    if name in ("cut15", "cut60", "loop_shot"): X, held, p = K.make(name, cache, stems)
    else: p = []; X, held = T.film(name, kind, p)
    assert len(X) == count(name) * L.SR // C.FPS, name; return X, held, p


def save(path, X):
    """wav, 24 bit"""
    os.makedirs(os.path.dirname(path), exist_ok=True); q = np.round(np.clip(X, -1, 1) * 8388607).astype("<i4"); b = q.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(3); w.setframerate(L.SR); w.writeframes(b)


def run(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *a], check=True, capture_output=True).stdout
def picture(f): return run("-i", f, "-map", "0:v:0", "-c", "copy", "-f", "framehash", "-hash", "sha256", "-")          # every picture packet with its times
def heard(f): return np.frombuffer(run("-i", f, "-map", "0:a:0", "-f", "f32le", "-ac", "2", "-ar", str(L.SR), "-"), "<f4").reshape(-1, 2).astype(float)
def pictures(f): return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], check=True, capture_output=True, text=True).stdout.strip().strip(","))


def put(name, film, new, X):
    """the track into the film: AAC 192k, picture not touched. The finished file is decoded again and measured before it takes the place of the old one"""
    n = pictures(film); before = picture(film); d = os.path.dirname(os.path.abspath(new)); t = os.path.join(d, f".{name}.sound.mp4"); w = os.path.join(d, f".{name}.sound.wav")
    if n != count(name): raise SystemExit(f"{film}: {n} pictures, the recipe has {count(name)}. Nothing was changed.")
    try:
        for k in range(4):
            save(w, X); run("-y", "-i", film, "-i", w, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "0", "-movflags", "+faststart", t); Y = heard(t); top = L.true_peak(Y)
            if top < -1.0: break
            X = X * L.db(-1.15 - top)                                               # AAC changes the peaks a little: then the whole track goes down by as much
        if picture(t) != before: raise SystemExit(f"{name}: the picture is not the same any more. Nothing was changed.")
        if top >= -1.0: raise SystemExit(f"{name}: peaks at {top:.2f} dB. Nothing was changed.")
        os.replace(t, new)
    finally:
        for f in (t, w):
            if os.path.exists(f): os.remove(f)
    print(f"{new}: {n} pictures, picture the same bit by bit; sound AAC, {len(Y) / L.SR:.3f} s, {L.loudness(Y):.1f} LUFS, peak {top:.2f} dB, {os.path.getsize(new) / 1e6:.2f} MB", flush=True); return Y


def late(X, p):
    """how far (pictures) the beginning that can be heard is from the moment of the frame data, for every sharp event that stands out: list of (moment, what, distance)"""
    m = L.hp(X.mean(1), 700); h = 96; e = np.sqrt(np.mean(m[: len(m) // h * h].reshape(-1, h) ** 2, 1) + 1e-12); s = np.log(e[3:] / np.array([e[max(0, i - 4):i].max() if i else e[0] for i in range(len(e) - 3)])); out = []; q = [t for t, _ in p]
    for t, w in p:
        i = int(t * L.SR / h); a, b = max(0, i - 20), min(len(s), i + 21)
        if a < b and s[a:b].max() > 0.7: g = np.nonzero(s[a:b] > 0.6 * s[a:b].max())[0] + a; j = g[np.argmin(np.abs(g + 2 - i))] + 2; out.append((t, w, (j - i) * h / L.SR * C.FPS))
    return out


def rises(X):
    """how suddenly the sound gets louder, 500 times a second"""
    m = L.hp(X.mean(1), 700); h = 96; e = np.log(np.sqrt(np.mean(m[: len(m) // h * h].reshape(-1, h) ** 2, 1)) + 1e-4); return np.r_[0, np.maximum(np.diff(e), 0)]


def shift(X, p, far=6.0):
    """slides all moments of the frame data together along the track, up to 6 pictures to both sides: at which distance (pictures) do they fit the beginnings in the sound best, and how
    much better than on average. This one can not be fooled by a loud sound that happens to be near. The strokes of the
    motor that draws the springs come every 5.4 pictures, all alike: slid by one stroke they fit again, so they only count when there is little else"""
    s = L.gaussian_filter1d(rises(X), 2.0); p = [v for v in p if v[1] not in ("sled moves", "collar in")]; once = [v for v in p if v[1] != "motor on"]; p = once if len(once) > 4 else p; t = np.array([q for q, _ in p if q > 0.1]) * 500.0; s[:10] = 0; k = np.arange(-int(far / C.FPS * 500), int(far / C.FPS * 500) + 1); v = np.array([np.interp(t + d, np.arange(len(s)), s, 0, 0).mean() for d in k]); return k[v.argmax()] / 500.0 * C.FPS, v.max() / (v.mean() + 1e-9)


def check(names):
    bad = 0; cache = {}; print(f"{'':17}{'LUFS':>7}{'peak':>7}{'held':>6}{'crest':>7}{'middle':>8}{'2-5k':>7}{'>5k':>7}{'const':>9}{'mono':>7}{'alike':>7}{'ends/seam':>11}  events: heard, mean and largest distance (pictures)")
    for name in names:
        st = {}; X, held, p = track(name, None, cache, st); q = M.numbers(X, name in LOOPS); g = goal(name); wrong = []; sharp = [v for v in p if v[1] in SHARP or name[:2] in ("h_", "i_")]; H = st.get("machine", X); l = late(H, sharp); far, clear = shift(H, sharp) if len(sharp) > 2 else (0.0, 0.0); o = np.array([v[2] for v in l] or [0.0])
        if g is not None and abs(q["LUFS"] - g) > 1.0: wrong.append(f"loudness should be {g}")
        if q["peak dB"] > -1: wrong.append("peak")
        if q["cut off"]: wrong.append("cut off")
        if q["constant part"] > 1e-4: wrong.append("constant part")
        if q["mono dB"] < -1.5: wrong.append("loses in mono")
        if q["2-5 kHz dB"] > -7: wrong.append("harsh")
        if held < -4: wrong.append("limiter works too hard")
        if len(l) and np.abs(o).max() > 1: wrong.append("a sound is not on its picture")
        if abs(far) > 0.8: wrong.append("the track is shifted")
        if name in LOOPS: e = q["seam"]; wrong += ["seam"] if e > 1.5 else []
        else: e = q["first/last"]; wrong += ["ends"] if e > 1e-3 else []
        alone = [c for c in M.clicks(X) if not any(abs(c - t) < 0.06 for t, _ in p)]; bad += bool(wrong)
        print(f"{name:17}{q['LUFS']:7.1f}{q['peak dB']:7.1f}{held:6.1f}{q['crest dB']:7.1f}{q['middle Hz']:8.0f}{q['2-5 kHz dB']:7.1f}{q['over 5 kHz dB']:7.1f}{q['constant part']:9.0e}{q['mono dB']:7.2f}{q['sides alike']:7.2f}{e:11.1e}  {len(l)} of {len(sharp)}, {np.abs(o).mean():.2f}, {np.abs(o).max():.2f}; {f'all together fit best at {far:+.2f} ({clear:.1f} times the average)' if len(sharp) > 2 else 'too few to slide'}; hard edges away from any event: {len(alone)}  {'WRONG: ' + ', '.join(wrong) if wrong else 'good'}", flush=True)
    return bad


def tone(X, a, b):
    """how far the strongest single note stands out of the sound round it between two moments (dB): a hum or whine has much, a machine that works has little"""
    from scipy.ndimage import median_filter
    f, P = M.spectrum(X[int(a * L.SR):int(b * L.SR)], 4096); k = (f > 150) & (f < 6000); q = 10 * np.log10(P[k] + 1e-14); return float((q - median_filter(q, 41)).max())


def compare(name):
    seen = []; ev = []
    for kind in "abc":
        p = []; X, held = T.film(name, kind, p); seen.append((kind, X)); ev = p; q = M.numbers(X); m = X.mean(1); F = C.Film(name); s = f"{name} {kind}{' (used)' if T.BEST[name] == kind else '':8} middle {q['middle Hz']:5.0f} Hz  2-5 kHz {q['2-5 kHz dB']:6.1f} dB  crest {q['crest dB']:5.1f} dB"; lev = lambda a, b: 20 * np.log10(L.rms(m[int(a * L.SR):int(b * L.SR)]) + 1e-9)
        if name == "b_shot": r, h = F.at(F.e["release"]), F.at(F.e["home"]); e = np.array([lev(h + i * 0.01, h + i * 0.01 + 0.01) for i in range(60)]); fall = int(np.argmax(e < e.max() - 12)) - int(e.argmax()); s += f"  strongest note while it runs +{tone(X, r + 0.2, h):4.1f} dB  stop over the run-up {e.max() - lev(h - 0.5, h - 0.06):5.1f} dB, falls by 12 dB in {10 * fall} ms"
        if name == "e_drills": s += f"  strongest note +{tone(X, 1.0, 5.5):4.1f} dB  push of each turn {M.beat(X[L.SR: int(5.5 * L.SR)], 1.28):.2f}"
        if name == "a_draw": t = [v for v, w in p if w == "sled moves"]; k = dict(a=8.28, b=1.0, c=8.28 ** 0.5)[kind]; s += f"  motor turns at {37.5 * k:4.0f} Hz, its brushes at {450 * k:4.0f} Hz  strongest note +{tone(X, 0.5, 5.8):4.1f} dB  knock over the pause {np.mean([lev(v, v + 0.05) for v in t]) - np.mean([lev(v - 0.045, v - 0.015) for v in t]):5.1f} dB"
        print(s, flush=True)
    f = os.path.join(OUT, f"compare_{name}.png"); os.makedirs(OUT, exist_ok=True); M.draw(seen[0][1], f, [v for v in ev if v[1] in SHARP and name != "a_draw"], name, more=seen); print(f)


def page():
    from sounds import page as P
    X, held, t = P.shot(); d = os.path.abspath(os.path.join(HERE, "..", "..", "..", "site", "media", "sound")); w = os.path.join(d, ".shot.wav"); save(w, X)
    for f, c in (("shot.mp3", ("libmp3lame", "-b:a", "128k")),): f = os.path.join(d, f); run("-y", "-i", w, "-c:a", *c, "-map_metadata", "-1", f); Y = heard(f); print(f"{f}: {len(Y) / L.SR:.2f} s, {L.loudness(Y):.1f} LUFS, peak {L.true_peak(Y):.1f} dB, {os.path.getsize(f) / 1000:.1f} kB")
    os.remove(w); print("seconds from the start: " + ", ".join(f"{k} {v:.3f}" for k, v in t.items())); return 0


def main(a):
    if not a or a[0] not in ("add", "wav", "look", "compare", "check", "page", "list"): print(__doc__); return 1
    try: os.nice(10)
    except OSError: pass
    what, rest = a[0], a[1:]; there = [n for n in FILES if os.path.exists(os.path.join(FILM, n + ".mp4"))]
    if what == "list":
        for n in [n for n in FILES if n not in SECOND or n in there or n in C._FILMS]: print(f"{n:18} {count(n):5} pictures  {'film there' if n in there else ''}")
        return 0
    if what == "page": return page()
    if what == "check": return check(rest or NAMES)
    if what == "compare":
        for n in rest or list(T.BEST): compare(n)
        return 0
    if not rest or rest[0] != "all" and rest[0] not in FILES: print("which one? " + " ".join(FILES)); return 1
    todo = (there if what == "add" else NAMES) if rest[0] == "all" else [rest[0]]; cache = {}; done = {}
    if what == "add" and not todo: print("no finished film in", FILM); return 1
    for n in todo:
        s = SAME.get(n, n); film = rest[1] if len(rest) > 1 else os.path.join(FILM, n + ".mp4")
        if what == "add" and not os.path.exists(film): print(film, "is not there yet"); return 1
        miss = [q[0] for q in C.cut(n)[0] if not q[0].endswith(".jpg") and q[0] != "end" and not os.path.exists(os.path.join(FILM, q[0] + ".mp4"))] if n in ("cut15", "cut60") else []
        if what == "add" and miss: print(f"{n}: the list already has {', '.join(dict.fromkeys(miss))}, which are not joined yet, so the finished {n} is from an older list and keeps its sound"); continue
        if s not in done: done = {s: track(n, None, cache)}
        X, held, p = done[s]
        if what == "add": put(n, film, rest[2] if len(rest) > 2 else film, X)
        elif what == "wav": f = os.path.join(OUT, n + ".wav"); save(f, X); print(f, f"{L.loudness(X):.1f} LUFS, peak {L.true_peak(X):.1f} dB", flush=True)
        else: f = os.path.join(OUT, n + ".png"); os.makedirs(OUT, exist_ok=True); M.draw(X, f, p, n); print(f)
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
