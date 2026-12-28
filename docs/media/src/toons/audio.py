"""The sound of the project film: music, effects and the mix. Everything is computed here (audio_inst.py: instruments, audio_tune.py: our tune, audio_fx.py: effects); nothing is
recorded or downloaded. What sounds when stands in cues.json, how long the shots are only in timeline.py. Python with numpy and scipy (pictures: matplotlib), ffmpeg. No Blender.

  python audio.py mix [voice=VOICE.wav]     the whole film -> out/mix.wav (full music), effects.wav, music.wav, mix_final.m4a; and the same with room for
                                            the student under every line of say.py: ready.wav, ready_effects.wav, ready_music.wav, mix_for_voice.m4a.
                                            With voice=: the voice lies on top, the music goes at least 12 dB under it while somebody speaks -> out/mix_voice.wav
  python audio.py shot ID [film=FILM.mp4]   only this shot -> out/ID.wav; with film=: its preview with sound -> out/ID_sound.mp4. For trying out times quickly
  python audio.py check                     measures out/*.wav: loudness, peaks, clicks, silence, hits on their second, clicks of the build on the beat, music under the voice
  python audio.py look [ID ...]             level and spectrogram -> out/look_ID.png (without ID: the whole film)
  python audio.py beats [ID]                the seconds and pictures on which the beats of the music lie in a shot: let parts click in there
  python audio.py events                    every sound with its time and picture -> SOUND_TIMES.md
  python audio.py fx | instruments          all effects with what they are for | the instruments against what is known of the real ones

True times: change the seconds in cues.json (the second inside the shot; "p38" means picture 38), then mix, then check. Nothing else has to be touched: beds and music stretch along."""
import re, json, os, subprocess, sys, wave
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]; OUT = os.path.join(HERE, "out")
import numpy as np                                                                  # noqa: E402
from scipy.ndimage import minimum_filter1d                                          # noqa: E402
import timeline as TL                                                               # noqa: E402
import audio_fx as F                                                                # noqa: E402
import audio_tune as M                                                              # noqa: E402
from audio_inst import L, SR, add, db, hp, rng                                      # noqa: E402
END = TL.start(TL.ORDER[-1][0]) + TL.SEC[TL.ORDER[-1][0]]; N = int(round(END * SR))
WHOLE, READY, TOP, UNDER = -16.0, -17.0, -1.65, 13.5                                               # loudness of the whole (LUFS), highest true peak (dB; the m4a adds up to 1.2), music under the voice (dB)
MUSIC = dict(piano=-22.0, shanty=-21.0, banjo=-21.5, beat=-20.5, mission=-22.0, organ=-22.5, far=-28.0)   # loudness of every dress on the desk, before the whole is made louder
HALL = dict(piano=0.75, shanty=0.16, banjo=0.14, beat=0.30, mission=0.40, organ=0.45, far=1.5)          # how much room the music has
MOON = ("mo1b_noair", "mo2_throw", "mo3c_yank", "mo4c_orbit", "mo4_empty", "mo5b_far", "mo6b_whack", "en6_wall")            # here only sounds inside his helmet
PLACE = dict(ca="field", ea="field", bu="studio", en1="studio", ma="field", sp="near", pi="near", en2="near", in1="near")                  # the echo of a place; near: a very small room; nothing: inside his helmet


def cues():
    """cues.json with every mark replaced by its time. "marks" gives moments of a shot a name; "thud", "thud+0.1", "thud-0.1" may stand wherever a second does, and "sec": ["go", "thud"] lasts from one to the other"""
    C = json.load(open(os.path.join(HERE, "cues.json"), encoding="utf-8")); K = C.get("marks", {})
    def when(s, t):
        m = re.fullmatch(r"([a-z_]+\d*)([+-][\d.]+)?", t) if isinstance(t, str) else None
        if not m or m[1] not in K.get(s, {}): return t
        return round(inside(s, K[s][m[1]]) + float(m[2] or 0), 4)
    for s, L_ in C["shots"].items():
        for q in L_:
            q[0] = when(s, q[0]); o = q[4] if len(q) > 4 else {}
            if isinstance(o.get("sec"), list): a, b = (inside(s, when(s, u)) for u in o["sec"]); assert b > a, (s, q); o["sec"] = round(b - a, 4)
            if "until" in o: o["until"][1] = when(*o["until"])
    ZERO = TL.start("bu1c_dart")                                                             # the clicks of the build: punch.py writes them out of the plan of the scenes
    for k, (t, w) in enumerate(json.load(open(os.path.join(HERE, "build_clicks.json")))):
        s = next(s for s in ("bu1c_dart", "bu2c_launcher", "bu3c_drop") if t < TL.start(s) + TL.SEC[s] - ZERO); u = round(t + ZERO - TL.start(s), 4)
        C["shots"][s].append([u, "click", {1.0: 1.0, 0.45: 0.72}.get(w, 0.40), 0.0 if w == 1 else (-0.28, 0.25, -0.12)[k % 3], {"size": 3 if w == 1 else 2 if w > 0.3 else 1}])
        if w == 1 and u > 0.2: C["shots"][s].append([round(u - 0.2, 4), "whoosh", 0.3, 0.2 * (-1) ** k, {"sec": 0.5}])
    for q in C["music"]: q["from"][1], q["to"][1] = when(*q["from"]), when(*q["to"])
    for h in C["silence"] + C.get("lower", []): h[1], h[2] = when(h[0], h[1]), when(h[0], h[2])
    return C
def inside(shot, t): return float(t[1:]) / TL.FPS if isinstance(t, str) else float(t) + (TL.SEC[shot] if t < 0 or str(t) == "-0.0" else 0.0)
def at(shot, t): return TL.start(shot) + inside(shot, t)
def moon(shot, t): return shot in MOON and not (shot == "mo5b_far" and t < 1.6)
def silent_from(C): return sorted((at(s, a), at(s, b)) for s, a, b, w in C["silence"])


# ------------------------------------------------------------------------------------------------ every cue on its own
def effect(job):
    """one line of the cue list -> (sample at which it begins, two channels)"""
    shot, k, (t, name, strength, side, *o), hush = job; o = dict(o[0]) if o else {}; t0 = at(shot, t); sec = o.pop("sec", None); fade = o.pop("fade", None); until = o.pop("until", None); to = o.pop("to", None); glide = o.pop("glide", None)          # to: it moves from `side` to there, glide: [from, till] seconds after its moment
    if until: sec = at(*until) - t0
    if fade: sec = (sec or F.FX[name][2]) + 0.02
    if name == "man": o.update({"helmet": True} if shot in MOON else {}); o.update({"long": sec} if sec else {})          # how long he speaks is his own business
    X, lead = F.make(name, strength, sec, rng("cue", shot, name, k), **o)
    if to is not None: u = np.arange(len(X)) / SR - lead; a, b = glide or (-lead, len(X) / SR - lead); X = L.place(X.mean(1), np.interp(u, [a, b], [side, to])) * 2 ** 0.5
    elif side: m = X.mean(1); p = np.clip(side, -1, 1); w = max(0.0, 1 - 2.0 * abs(p)); X = X * w + (1 - w) * L.place(m, p) * 2 ** 0.5          # from half way on it is one point in the picture
    if fade: n = min(len(X), int(sec * SR)); X = X[:n]; e = np.minimum(1, np.minimum(np.arange(n) / (fade[0] * SR), np.arange(n)[::-1] / (fade[1] * SR))); X = X * (np.sin(e * np.pi / 2) ** 2)[:, None]
    i = int(round((t0 - lead) * SR)); stop = min([h for h, _ in hush if h > t0 and not until] + [END])                # where silence is asked for, nothing from before rings into it; a background (until) comes back after it
    for a, b in hush if until else ():
        q = np.arange(len(X)) / SR + i / SR; X = X * (np.clip(np.maximum((a - q) / 0.05, (q - b) / 0.25), 0, 1) ** 2)[:, None] if t0 < b and a < t0 + sec else X
    n = int(stop * SR) - i
    if n < len(X): X = X[:max(n, 1)].copy(); m = min(int(0.14 * SR), len(X)); X[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]
    return i, X.astype(np.float32)


def bar(q): return (at(*q["to"]) - at(*q["from"])) / len(q["form"].split())
def music(q):
    """one music cue: the bars are stretched so that the last bar line lies on `to`"""
    d, B, a, b = q["dress"], bar(q), at(*q["from"]), at(*q["to"]); X = M.play(d, q["form"], B, **{k: v for k, v in q.items() if k not in ("dress", "form", "from", "to", "gain", "ring", "to_gain")})
    X = L.in_place(X, _near() * db(3)); w = _hall(); Z = np.stack([L.conv(0.7 * X[:, h] + 0.3 * X[:, 1 - h], w[:, h]) for h in (0, 1)], -1); Y = X + HALL[d] * Z * L.rms(X) / (L.rms(Z) + 1e-9) * 0.7; Y = np.stack([L.eq(hp(Y[:, h], 36), [(40, -7), (90, -4), (180, 0), (20000, 0)]) for h in (0, 1)], -1)         # the low end stays slim: a voice comes on top
    n = int((b - a + q.get("ring", 0.8)) * SR); Y = Y[:n] if len(Y) >= n else np.r_[Y, np.zeros((n - len(Y), 2))]; m = int(q.get("ring", 0.8) * SR); m = max(m, 960); Y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]; m = 96; Y[:m] *= np.linspace(0, 1, m)[:, None]
    long = Y if len(Y) > SR else np.r_[Y, np.zeros((SR, 2))]; return int(round(a * SR)), (Y * db(MUSIC[d] + q.get("gain", 0) - L.loudness(long))).astype(np.float32)


def _hall(): return L.reverb_ir(1.9, rng("film hall"), [(100, -18), (250, -4), (700, 0), (2000, -5), (5000, -18), (12000, -40)], 0.022)
def _near(): return L.reverb_ir(0.22, rng("small room"), [(150, -8), (400, 0), (1500, -3), (4000, -11), (12000, -30)], 0.003) * db(-17)                  # a small room, hardly more than a warmth
def _echo(kind): return dict(field=L.field, studio=L.studio, near=_near)[kind]()


def desk(shots=None):
    """-> hits, long background sounds, the man's own voice and breath, music: the whole length, at desk loudness. shots: only the cues of these"""
    from multiprocessing import Pool
    C = cues(); hush = silent_from(C); jobs = [(s, k, q, hush) for s, L_ in C["shots"].items() if not shots or s in shots or s in _before(C, shots) for k, q in enumerate(L_)]
    def hits(q): a, b = at(*q["from"]), at(*q["to"]); return not shots or any(a < TL.start(s) + TL.SEC[s] and b > TL.start(s) for s in shots)
    Q = [q for q in C["music"] if hits(q)]
    with Pool(int(os.environ.get("GS_WORKERS", min(4, os.cpu_count() or 1)))) as P: e = P.map_async(effect, jobs, 1); tunes = P.map(music, Q, 1); e = e.get()
    Y, W, H = (np.zeros((N, 2)) for _ in range(3)); by = {}                                        # long background sounds give way where somebody will speak, hits and his voice do not
    for (s, k, q, _), (i, X) in zip(jobs, e):
        p = next((v for h, v in PLACE.items() if s.startswith(h)), None) if not F.FX[q[1]][2] or F.FX[q[1]][2] < 5 else None; _put(by.setdefault((p, 2 if HIS(q) else int(long_one(q))), np.zeros((N, 2), np.float32)), i, X)
    del e
    for p, bed in list(by):                                                          # one after the other out of the memory: each is the length of the film
        X = by.pop((p, bed)).astype(float)
        if p: X = L.in_place(X, _echo(p))
        [Y, W, H][bed][:] += X
    for h in C["silence"]:                                                           # and no echo either
        a, b = int(at(h[0], h[1]) * SR), int(at(h[0], h[2]) * SR); m = int(0.05 * SR); u = 240; g = np.ones(b - a + m + u); g[:m] = np.cos(np.linspace(0, np.pi / 2, m)) ** 2; g[m:] = 0; g[-u:] = np.linspace(0, 1, u); Y[a - m:b + u] *= g[:, None]; W[a - m:b + u] *= g[:, None]; H[a - m:b + u] *= g[:, None]
    Z = np.zeros((N, 2))
    for i, X in tunes: _put(Z, i, X)
    return Y, W, H, Z


TUNES, BEDS = 8.0, 6.0                                                               # dB that music and long sounds step back under every line of say.py
CLOSE = 1.1                                                                          # lines nearer together than this: the music stays down between them
def spoken():
    """1 where the student will speak (say.py), 0 elsewhere: down within 0.25 s before the line, up again within 0.4 s after it, but it stays down where the next line follows soon. A shot that is played softly anyway (level) steps back less, one under "deeper" that many times as far"""
    import say
    t = np.arange(int(END * 100) + 1) / 100; g = np.zeros(len(t)); C = cues(); lv, more = C.get("level", {}), C.get("deeper", {}); last = None
    for a, b, v in sorted((TL.start(k) + a, TL.start(k) + a + d, (1 - np.clip((-lv.get(k, 0) - 3) / 10, 0, 0.7)) * more.get(k, 1)) for k, a, d, _ in say.SAY):
        g = np.maximum(g, v * np.clip(np.minimum((t - a + 0.25) / 0.25, (b + 0.4 - t) / 0.4), 0, 1))
        if last and a - last[0] < CLOSE: g = np.maximum(g, np.interp(t, [last[0], max(a, last[0] + 0.01)], [last[1], v], 0, 0))
        last = (b, v)
    w = np.hanning(17); return np.interp(np.arange(N) / SR, t, np.convolve(np.pad(g, 8, "edge"), w / w.sum(), "valid"))
def long_one(q):
    """a background: goes on for more than a second and is not made by him"""
    f = F.FX[q[1]]; o = q[4] if len(q) > 4 else {}; return bool(f[2]) and not f[3] and q[1] not in ("dots", "sweep", "fields", "squeak", "whoosh", "brake") and ("until" in o or (o.get("sec") or f[2]) >= 1.0)
def _before(C, shots): return {s for s, L_ in C["shots"].items() for q in L_ if len(q) > 4 and "until" in q[4]}
def _put(B, i, X):
    a, b = max(0, -i), min(len(X), len(B) - i)
    if b > a: B[i + a:i + b] += X[a:b]


# ------------------------------------------------------------------------------------------------ the mix
def follow(X, up=0.02, down=0.35):
    """how loud it is at every hundredth of a second (dB, weighted like the ear), quick to rise and slow to fall"""
    from scipy import signal as sg
    a = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], X, axis=0); a = sg.lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); H = SR // 100; n = len(X) // H; p = (a[: n * H] ** 2).sum(1).reshape(n, H).mean(1); k, l = np.exp(-0.01 / up), np.exp(-0.01 / down); o = np.empty(n); c = 0.0
    for i, v in enumerate(p.tolist()): c = v + (c - v) * (k if v > c else l); o[i] = c
    return -0.691 + 10 * np.log10(o + 1e-12)
def stretch(g, n): return np.interp(np.arange(n) / (SR / 100), np.arange(len(g)) + 0.5, g)
def breathe(C):
    """the big curve: how much louder or softer every shot is played (dB, "level" in cues.json), one gain for music and effects; it glides over the cuts within half a second"""
    lv = C.get("level", {}); g = np.zeros(int(END * 100) + 1)
    for k, s in TL.ORDER: a, b = int(TL.start(k) * 100), int((TL.start(k) + s) * 100); g[a:b + 1] = lv.get(k, 0.0)
    w = np.hanning(51); g = np.convolve(np.pad(g, 25, "edge"), w / w.sum(), "valid"); return db(stretch(g, N))[:, None]
def lower(n):
    """cues.json, "lower": [shot, from, to, dB]: the music a little softer round one important moment, with slow ramps (0.25 s) outside of it"""
    t = np.arange(int(n / SR * 100) + 2) / 100; d = np.zeros(len(t))
    for s, a, b, k in cues().get("lower", []): a, b = at(s, a), at(s, b); u = np.clip(np.minimum((t - a + 0.25) / 0.25, (b + 0.25 - t) / 0.25), 0, 1); d = np.maximum(d, k * np.sin(np.pi / 2 * u) ** 2)
    return db(-np.interp(np.arange(n) / SR, t, d))


def make_room(Z, Y, most=5.0): """the music steps back a little (at most `most` dB) where effects are loud"""; d = np.clip((follow(Y) + 25.0) * 0.55, 0, most); d = np.convolve(d, np.hanning(15) / 7.0, "same"); return Z * db(-stretch(d, len(Z)))[:, None] * lower(len(Z))[:, None]


def peaks(X):
    """the highest value round every sample, also between the samples, of both sides"""
    from scipy import signal as sg
    p = np.zeros(len(X))
    for h in (0, 1): p = np.maximum(p, np.abs(sg.resample_poly(X[:, h].astype(np.float32), 4, 1)).reshape(len(X), 4).max(1))
    p[1:] = np.maximum(p[1:], p[:-1].copy()); return p


def limiter(p, top):
    """from peaks(): a gain (one line for both sides) that keeps every peak under top dB; soft: it begins 8 ms before and lets go within 60 ms"""
    from scipy import signal as sg
    g = np.minimum(1, db(top) / np.maximum(p, 1e-9)); k = int(0.008 * SR); q = minimum_filter1d(g, 2 * k + 1); w = np.hanning(2 * k + 1); s = sg.oaconvolve(np.r_[np.ones(k), q, np.ones(k)], w / w.sum(), "valid"); w = np.hanning(int(0.12 * SR) | 1); j = len(w) // 2; r = minimum_filter1d(g, int(0.05 * SR)); r = sg.oaconvolve(np.r_[np.ones(j), r, np.ones(j)], w / w.sum(), "valid"); return np.minimum(s, np.clip(r, 0, 1))


HIM = 7.5                                                                            # and the man's own noises (6 dB in the two shots of the pirate)
def HIS(q): return q[1] in ("man", "puff", "pant", "inhale", "breath", "huff", "sigh", "strain")
def step_back(Y, W, H, Z):
    """where the student will speak: -> effects, music"""
    g = spoken(); return Y + W * db(-BEDS * g)[:, None] + H * db(-HIM * g)[:, None], Z * db(-TUNES * g)[:, None]
def finish(parts, whole=WHOLE):
    """[parts that add up to the mix] -> the same parts, so loud that together they have `whole` LUFS, peaks held, in the mix and in every part alone. The parts still add up exactly"""
    X = sum(parts); p = peaks(X); g = whole - L.loudness(X)
    for q in parts: p = np.maximum(p, peaks(q))
    for _ in range(3):
        q = limiter(p * db(g), TOP); l = L.loudness(X * (db(g) * q)[:, None])
        if abs(l - whole) < 0.1: break
        g += whole - l
    print("the desk is raised by %.1f dB; the limiter holds back at most %.1f dB, more than 1 dB in %.1f %% of the time" % (g, -20 * np.log10(q.min()), 100 * np.mean(q < db(-1)))); return [x * (db(g) * q)[:, None] for x in parts]


def save(X, name):
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, name + ".wav"); d = np.random.default_rng(1).triangular(-1, 0, 1, X.shape) if np.abs(X).max() else 0; q = np.round(np.clip(X * 32767 + np.where(np.abs(X) > 1e-6, d, 0), -32768, 32767)).astype("<i2")
    with wave.open(f, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes())
    print("%s  %.1f s, %.1f LUFS, true peak %.1f dB" % (os.path.relpath(f), len(X) / SR, L.loudness(X), L.true_peak(X))); return f
def save_all(*Q):
    from multiprocessing.pool import ThreadPool
    with ThreadPool(3) as P: return P.starmap(save, Q)
def load(f, n=None):
    """any sound file -> two channels at 48000"""
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout; X = np.frombuffer(b, "<f4").reshape(-1, 2).astype(float); return X if n is None else np.r_[X, np.zeros((max(0, n - len(X)), 2))][:n]
def m4a(f, out, rate="192k"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-c:a", "aac", "-aac_coder", "fast", "-b:a", rate, "-movflags", "+faststart", out], check=True); print(os.path.relpath(out), "%.1f MB" % (os.path.getsize(out) / 1e6))


def with_voice(Y, Z, V):
    """voice at -16.5 LUFS; while somebody speaks the music lies UNDER dB below it, also in its loudest moments, and comes back in the pauses; effects give way by 4 dB"""
    V = V * db(-16.5 - L.loudness(V)); v = follow(V, 0.01, 0.25); on = (v > -34).astype(float); on = np.array([on[max(0, i - 25):i + 60].max() for i in range(len(on))]); on = np.convolve(on, np.hanning(31) / 15.0, "same").clip(0, 1); z = follow(Z, 0.05, 0.4); need = np.minimum(0, -16.5 - UNDER - 1.0 - z); rest = np.minimum(0, -21.0 - z)
    w = np.hanning(61) / 30.0; need = minimum_filter1d(need, 61); need = np.convolve(np.pad(need, 30, "edge"), w, "valid"); g = need * on + rest * (1 - on); return Y * db(-4 * stretch(on, len(Y)))[:, None], Z * db(stretch(g, len(Z)))[:, None], V


def mix(voice=None):
    Y, W, H, Z = desk(); Z = make_room(Z, Y + W + H); g = breathe(cues()); Y, W, H, Z = Y * g, W * g, H * g, Z * g; full = (Y + W + H, Z); Y, Z = step_back(Y, W, H, Z)
    if voice:
        y, z, V = with_voice(Y, Z, load(voice, N)); y, z, V = finish([y, z, V], READY); save_all((y + z + V, "mix_voice"), (z, "music_voice"), (V, "voice_voice")); return
    y, z = finish(list(full)); m4a(save_all((y + z, "mix"), (y, "effects"), (z, "music"))[0], os.path.join(OUT, "mix_final.m4a"), "320k")             # the film as it is: full music
    y, z = finish([Y, Z], READY); m4a(save_all((y + z, "ready"), (y, "ready_effects"), (z, "ready_music"))[0], os.path.join(OUT, "mix_for_voice.m4a"), "320k")   # empty places for the student


def shot(k, film=None):
    Y, W, H, Z = desk([k]); Z = make_room(Z, Y + W + H); Y = Y + W + H; X = (Y + Z) * breathe(cues()); a, n = int(TL.start(k) * SR), int(TL.SEC[k] * SR); X = L.ends(X[a:a + n] * db(5.0), 0.005, 0.02); X = X * limiter(peaks(X), TOP)[:, None]; f = save(X, k)
    if film: o = os.path.join(OUT, k + "_sound.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-i", f, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", o], check=True); print(o)


def beat_times():
    """every beat (two in a bar) of every music cue: [(second of the film, bar line or not, dress)]"""
    out = []
    for q in cues()["music"]:
        B = bar(q); a = at(*q["from"]); out += [(a + i * B / 2, i % 2 == 0, q["dress"]) for i in range(2 * len(q["form"].split()) + 1)]
    return out
def beats(only=None):
    for k, s in TL.ORDER:
        if only and k != only: continue
        a = TL.start(k); L_ = [(t - a, b, d) for t, b, d in beat_times() if a - 1e-6 <= t < a + s]
        if L_: print("%-13s %s" % (k, "  ".join("%.2f%s(%d)" % (t, "|" if b else "", round(t * TL.FPS)) for t, b, d in L_)))
    print("second in the shot, | = bar line, (picture)")


def events():
    """every sound of the film with its time, for comparing with the pictures -> SOUND_TIMES.md"""
    C = cues(); out = ["# Every sound and when it comes", "", "Made by `python audio.py events` out of cues.json. The time is the hit itself, or the beginning of something that goes on.", "", "| Shot | Second in the shot | Film | Picture | Sound |", "|---|---|---|---|---|"]
    E = sorted([(at(s, q[0]), s, inside(s, q[0]), q[1] + (": " + q[4]["say"] if q[1] == "man" else "") + (", until %.2f s" % (at(*q[4]["until"])) if len(q) > 4 and "until" in q[4] else ", %.2f s long" % q[4]["sec"] if len(q) > 4 and "sec" in q[4] else "")) for s, L_ in C["shots"].items() for q in L_] + [(at(*q["from"]), q["from"][0], inside(*q["from"]), "MUSIC %s, last bar line at %.2f s" % (q["dress"], at(*q["to"]))) for q in C["music"]] + [(at(q[0], q[1]), q[0], q[1], "SILENCE until %.2f s: %s" % (at(q[0], q[2]), q[3])) for q in C["silence"]])
    out += ["| %s | %.2f | %d:%05.2f | %d | %s |" % (s, u, t // 60, t % 60, round(t * TL.FPS), n) for t, s, u, n in E]; open(os.path.join(HERE, "SOUND_TIMES.md"), "w").write("\n".join(out) + "\n"); print(len(E), "lines")


if __name__ == "__main__":
    A = sys.argv[1:] or ["help"]; O = dict(q.split("=", 1) for q in A if "=" in q); W = [q for q in A[1:] if "=" not in q]
    if A[0] == "mix": mix(O.get("voice"))
    elif A[0] == "shot": shot(W[0], O.get("film"))
    elif A[0] == "beats": beats(*W[:1])
    elif A[0] == "events": events()
    elif A[0] == "fx": [print("%-13s %s  %s" % (k, "in his helmet" if v[3] else "             ", v[4])) for k, v in F.FX.items()]
    elif A[0] == "instruments": import audio_check as K; os.makedirs(OUT, exist_ok=True); sys.exit(not K.instruments(os.path.join(OUT, "instruments.png")))
    elif A[0] == "check": import audio_check as K; a = K.film(); b = K.film("ready"); sys.exit(not (a and b))
    elif A[0] == "look": import audio_check as K; K.look(W)
    else: print(__doc__)
