"""Measures and draws what nobody has listened to yet. Used by audio.py (instruments, look, check)."""
import numpy as np
import audio_inst as I
from audio_inst import SR, hz, rng
from sounds import lib as L, measure as Z
from sounds.measure import spectrum


def level(x, sec=0.005): k = int(sec * SR); m = x[: len(x) // k * k].reshape(-1, k); return 20 * np.log10(np.sqrt((m ** 2).mean(1)) + 1e-9)
def rise(x):
    """ms from a tenth to seven tenths of the level that the note reaches: the loudest moment of a plucked one, the middle of a held one (two reeds that beat have no single loudest moment)"""
    e = 10 ** (level(x, 0.001) / 20); e = np.convolve(e, np.ones(3) / 3, "same"); top = max(np.median(e[: len(e) * 3 // 4]), 0.5 * e.max()); j = int(np.argmax(e > 0.7 * top)); i = np.nonzero(e[: j + 1] < 0.1 * top)[0]; return float(j - (i[-1] if len(i) else 0))
def fall(x, d=20):
    """seconds from the loudest moment until it is d dB down for good"""
    e = level(x, 0.010); j = int(np.argmax(e)); q = np.nonzero(e > e[j] - d)[0]; return float((q[-1] - j) * 0.010)
def centre(x): f, P = Z.spectrum(x[:, None]); return float((f * P).sum() / P.sum())
def partials(x, f0, n=12):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), 1 / SR); a = [X[(f > k * f0 * 0.98) & (f < k * f0 * 1.02)].max() for k in range(1, n + 1)]; return np.round(20 * np.log10(np.array(a) / max(a))).astype(int).tolist()
def beats(x, f0, lo=0.3, hi=9.0):
    """how fast and how deep the first overtone swells (reeds against each other, wobble)"""
    from scipy import signal as sg
    y = sg.sosfiltfilt(sg.butter(2, (f0 * 1.94, f0 * 2.06), "band", fs=SR, output="sos"), x)[int(0.4 * SR): int(2.6 * SR)]; e = np.abs(sg.hilbert(y))[::480]; q = (e - e.mean()) * np.hanning(len(e)); X = np.abs(np.fft.rfft(q, 4096)); f = np.fft.rfftfreq(4096, 0.01); k = (f > lo) & (f < hi); return float(f[k][np.argmax(X[k])]), float((e.max() - e.min()) / (e.max() + e.min()))


def instruments(out):
    """what is known of the real ones (books on the physics of instruments, from memory, no recording was compared): the band each number should lie in"""
    r = rng("check"); one = lambda y: y.mean(1); A = one(I.accordion(hz("A4"), 3.0, 0.8, r)); B = one(I.banjo(hz("D4"), 2.0, 0.8, r)); P = one(I.piano(hz("D4"), 4.0, 0.4, r)); O = one(I.organ(hz("D5"), 3.0, 0.8, r)); C = one(I.bass(hz("D2"), 1.0, 0.8, r)); D = one(I.drone(hz("D2"), 6.0, 0.8, r))
    ok = True
    def say(what, v, a, b, unit=""): nonlocal ok; good = a <= v <= b; ok &= good; print("  %-46s %8.2f %-4s real: %g to %g %s" % (what, v, unit, a, b, "" if good else "   <-- NO"))
    print("accordion", partials(A[SR // 2: 2 * SR], hz("A4"))); say("swings in", rise(A), 30, 60, "ms"); say("the two reeds are apart by", 1200 * np.log2(1 + beats(A, hz("A4"))[0] / (2 * hz("A4"))), 8, 15, "cent"); q = beats(A, hz("A4")); say("two reeds beat (first overtone)", q[0], 2, 8, "Hz"); say("middle of the spectrum", centre(A), 700, 2500, "Hz"); say("held: level after 2 s against 0.5 s", level(A[2 * SR:2 * SR + 9600], .2)[0] - level(A[SR // 2:SR // 2 + 9600], .2)[0], -3, 3, "dB")
    print("banjo", partials(B[:SR], hz("D4"))); say("start", rise(B), 0, 6, "ms"); say("20 dB down after", fall(B), 0.15, 0.7, "s"); say("middle of the spectrum", centre(B), 700, 2500, "Hz")
    F0 = lambda k: (lambda f, X: f[(f > k * hz("D4") * 0.985) & (f < k * hz("D4") * 1.03)][np.argmax(X[(f > k * hz("D4") * 0.985) & (f < k * hz("D4") * 1.03)])])(np.fft.rfftfreq(1 << 18, 1 / SR), np.abs(np.fft.rfft(B[:SR // 2] * np.hanning(SR // 2), 1 << 18))); say("8th overtone too high by", 1200 * np.log2(F0(8) / 8 / F0(1)), 1, 20, "cent"); hi = lambda a: 10 * np.log10((lambda P_: P_[1][P_[0] > 2500].sum() / P_[1].sum())(Z.spectrum(B[int(a * SR): int((a + 0.12) * SR)][:, None], 4096))); say("over 2.5 kHz it falls faster by (after 0.2 s)", hi(0.005) - hi(0.2), 6, 40, "dB"); B2 = one(I.banjo(hz("D4"), 2.0, 0.8, r)); m = min(len(B), len(B2)); say("two equal notes: alike (1 = the same)", np.corrcoef(B[:m], B2[:m])[0, 1], 0.3, 0.985); print("felt piano", partials(P[:SR], hz("D4"))); say("start", rise(P), 3, 25, "ms"); say("20 dB down after", fall(P), 1.5, 6, "s"); say("middle of the spectrum", centre(P), 250, 700, "Hz")
    print("space organ", partials(O[SR // 2: 2 * SR], hz("D5"), 6)); q = beats(O, hz("D5")); say("wobble", q[0], 5, 7, "Hz"); say("depth of the wobble", q[1], 0.15, 0.9)
    print("bass"); say("start", rise(C), 2, 25, "ms"); say("20 dB down after", fall(C), 0.3, 1.2, "s"); print("drone"); say("middle of the spectrum", centre(D), 60, 220, "Hz")
    draw([("accordion A4", A), ("banjo D4", B), ("felt piano D4", P), ("space organ D5", O), ("bass D2", C), ("drone D2", D)], out); return ok


def draw(L_, out, cols=3, top=12000, wide=5.2):
    """many short sounds on one sheet: level above, spectrogram below"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from scipy import signal as sg
    R = -(-len(L_) // cols); fig, ax = plt.subplots(2 * R, cols, figsize=(wide * cols, 3.6 * R), gridspec_kw=dict(height_ratios=[1, 2.4] * R), constrained_layout=True, squeeze=False)
    for i in range(R * cols):
        a, b = ax[2 * (i // cols), i % cols], ax[2 * (i // cols) + 1, i % cols]
        if i >= len(L_): a.axis("off"); b.axis("off"); continue
        nm, x = L_[i]; x = x if x.ndim == 1 else x.mean(1); x = np.r_[x, np.zeros(max(0, 2400 - len(x)))]; e = level(x, 0.003); a.plot(np.arange(len(e)) * 0.003, e, lw=0.8); a.set_ylim(-80, 2); a.set_xlim(0, len(x) / SR); a.set_title(nm, fontsize=9); a.grid(alpha=0.3); f, t, S = sg.spectrogram(x, SR, "hann", 1024, 1024 - 256, scaling="spectrum"); S = 10 * np.log10(S + 1e-14); b.pcolormesh(t, f[1:], S[1:], vmin=S.max() - 75, vmax=S.max(), cmap="magma", rasterized=True); b.set_yscale("log"); b.set_ylim(45, top); b.set_xlim(0, len(x) / SR)
    fig.savefig(out, dpi=70); plt.close(fig)


# ------------------------------------------------------------------------------------------------ the finished film
def rows(X, sec=0.4, hop=0.1):
    """loudness of short pieces, weighted like the ear (LUFS)"""
    return L.loudness(X, True)[1] if len(X) > SR else np.array([-99.0])


def film(which="mix"):
    """everything that can be asked of out/*.wav without ears. -> True if nothing is wrong"""
    import os
    import audio as A
    C = A.cues(); bad = []; f = lambda n: os.path.join(A.OUT, n + ".wav"); X, Y, Z = (A.load(f(n)) for n in (("mix", "effects", "music") if which == "mix" else ("ready", "ready_effects", "ready_music")))
    ready = which == "ready"; whole = A.READY if ready else A.WHOLE; print("================ " + ("with room for the student's voice (mix_for_voice)" if ready else "the film as it is, full music (mix_final)"))
    def say(ok, text): print(("  ok   " if ok else "  NO   ") + text); None if ok else bad.append(text)
    say(abs(len(X) / SR - A.END) < 0.001, "length %.3f s, the film has %.3f s" % (len(X) / SR, A.END)); l = L.loudness(X); say(abs(l - whole) < 0.3, "loudness of the whole %.1f LUFS" % l); p = L.true_peak(X); say(p < -1.0, "highest true peak %.1f dB" % p); d = np.abs(X - Y - Z).max(); say(d < 2e-4, "music and effects add up to the mix (difference %.0f dB)" % (20 * np.log10(d + 1e-9))); say(np.abs(X.mean(0)).max() < 1e-3, "no constant part")
    q = L.true_peak(A.load(os.path.join(A.OUT, "mix_for_voice.m4a" if ready else "mix_final.m4a"))); say(q < -1.0, "the m4a, which rounds a little: true peak %.1f dB" % q)
    m = L.loudness(np.repeat(X.mean(1)[:, None], 2, 1)); say(m - l > -2.5, "in one channel (a phone) it is only %.1f dB softer" % (l - m)); say(abs(L.loudness(np.c_[X[:, 0], X[:, 0]]) - L.loudness(np.c_[X[:, 1], X[:, 1]])) < 1.0, "left and right are equally loud")
    print("silence where the story needs it")
    for s, a, b, why in C["silence"]: i, j = int(A.at(s, a) * SR), int(A.at(s, b) * SR); e = level(X[i:j].mean(1), 0.02).max(); say(e < -60, "%-11s %.2f to %.2f s: at most %.0f dB (%s)" % (s, a, b, e, why))
    print("cuts, and the ends of the music")
    from scipy.ndimage import maximum_filter1d
    h = np.abs(np.diff(X.mean(1), 2)); r = maximum_filter1d(h, int(0.004 * SR)); cut = [(k, A.TL.start(k)) for k, _ in A.TL.ORDER[1:]] + [("end of " + q["dress"], A.at(*q["to"]) + q.get("ring", 0.8)) for q in C["music"]]; hits = np.array([A.at(s, q[0]) for s, L_ in C["shots"].items() for q in L_] + [t + k * A.bar(q) / 6 for q in C["music"] for t in (A.at(*q["from"]),) for k in range(6 * len(q["form"].split()) + 1)])
    for k, t in cut:
        i = int(t * SR); n = 24
        if i + 2000 > len(X): continue
        near = np.abs(hits - t).min() < 0.03; j = h[i - n:i + n].max(); around = max(np.median(r[i - 2400:i - 240]), np.median(r[i + 240:i + 2400]), 2e-4)
        if j > 12 * around and not near: say(False, "a click at %s (%.2f s): %.0f times the sound round it" % (k, t, j / around))
    say(True, "%d places looked at" % len(cut))
    print("music")
    for q in C["music"]:
        lo, hi = A.M.RANGE[q["dress"]]; B = A.bar(q); w = "%-8s %-11s %5.2f s to %-11s %5.2f s: %2d bars of %.2f s" % (q["dress"], q["from"][0], A.inside(*q["from"]), q["to"][0], A.inside(*q["to"]), len(q["form"].split()), B); say(lo * 0.93 <= B <= hi * 1.07, w + ("" if lo * 0.93 <= B <= hi * 1.07 else "  (sounds right from %.1f to %.1f: take away or add bars)" % (lo, hi)))
    T = np.array([t for t, b, d in A.beat_times() if d == "beat"]); T = np.sort(np.r_[T, T + 0.25])
    print("clicks of the build on the beat or half way between two"); off = [(s, q[0], np.abs(T - A.at(s, q[0])).min()) for s in ("bu1b_dart", "bu2b_launcher") for q in C["shots"][s] if q[1] == "click" and q[2] >= 0.5]; late = [o for o in off if o[2] > 0.045]; say(not late, "%d of %d are nearer than 45 ms" % (len(off) - len(late), len(off)) + "".join("; %s %s s is %.0f ms off" % (s, t, 1000 * o) for s, t, o in late))
    print("hits come at their second")          # every hit is made again alone, looked for in the finished effects, and compared with all the rest at that moment
    from scipy import signal as sg
    H = [(s, k, q) for s, L_ in C["shots"].items() for k, q in enumerate(L_) if not A.F.FX[q[1]][2]]; hush = A.silent_from(C); early, far, weak = [], [], []; K = int(0.10 * SR)
    for s, k, q in H:
        i, x = A.effect((s, k, q, hush)); x = x.mean(1).astype(float); t0 = int(round(A.at(s, q[0]) * SR)); w = "%s %s %s" % (s, q[0], q[1]); y = Y[max(i - K, 0): i + len(x) + K].mean(1)
        if i >= K: c = np.abs(sg.correlate(y, x, "valid")); lag = (int(np.argmax(c)) - K) / SR * 1000; lag = 0.0 if c[K - 24:K + 25].max() > 0.7 * c.max() else lag; far += [w + " %.0f ms" % lag] if abs(lag) > 5 else []
        e = np.convolve(np.abs(np.r_[np.zeros(96), x]), np.ones(96) / 96, "same")[96:]; on = int(np.argmax(e > 0.35 * e.max())); early += [w + " %.0f ms" % ((i + on - t0) / 48.0)] if q[1] not in ("lid", "sigh", "gull", "past") and abs(i + on - t0) > 0.045 * SR else []
        n = int(0.08 * SR); j = i + on; seg = x[on:on + n] * np.hanning(2 * n)[n:][: len(x[on:on + n])]; full = X[j:j + len(seg)].mean(1); g = float(np.dot(Y[j:j + len(seg)].mean(1), seg) / (np.dot(seg, seg) + 1e-12)); S, R_ = (np.abs(np.fft.rfft(v, 8192)) ** 2 for v in (g * seg, (full - g * x[on:on + len(seg)]) * np.hanning(2 * n)[n:][: len(seg)])); F_ = np.fft.rfftfreq(8192, 1 / SR); best = max(10 * np.log10((S[(F_ >= c / 1.3) & (F_ < c * 1.3)].sum() + 1e-9) / (R_[(F_ >= c / 1.3) & (F_ < c * 1.3)].sum() + 1e-9)) for c in (125, 220, 390, 680, 1200, 2100, 3700, 6500))
        if best < 0: weak.append(w + " %.0f dB" % best)
    say(not far, "%d hits lie where cues.json says (nearer than 5 ms)" % len(H) + "".join("; " + q for q in far)); say(not early, "each of them begins at its moment (45 ms)" + "".join("; " + q for q in early)); say(len(weak) <= 0.05 * len(H), "%d of them are covered by something louder in every part of the spectrum" % len(weak) + "".join("; " + q for q in weak))
    print("a phone plays nothing under about 200 Hz"); o = []
    for k, v in A.F.FX.items():
        if not v[2]: F_, P = spectrum(A.F.make(k)[0]); g = 10 * np.log10(P[F_ > 200].sum() / P.sum()); o += ["%s %.0f dB" % (k, g)] if g < -13 else []
    say(not o, "every hit has enough above that" if not o else "too little is left of: " + ", ".join(o))
    print("on the Moon only what he hears in his helmet"); o = [(s, q[0], q[1]) for s, L_ in C["shots"].items() for q in L_ if A.moon(s, A.inside(s, q[0])) and not A.F.FX[q[1]][3]]; say(not o, "nothing else" if not o else str(o))
    if ready and os.path.exists(f("voice_voice")):
        print("under the voice"); V, W = A.load(f("voice_voice")), A.load(f("music_voice")); v, z = rows(V), rows(W); k = v > L.loudness(V) - 6; q = v[k] - z[k]; say(np.percentile(q, 1) >= 11.9, "while somebody speaks the music is %.1f dB softer in the middle, at least %.1f dB (99 of 100 pieces of 0.4 s)" % (np.median(q), np.percentile(q, 1))); g = L.loudness(V) - L.loudness(W); say(g >= 12, "over the whole film %.1f dB" % g)
    print("room for the student's voice (say.py)"); import say as SAID; rows_ = []
    for k, a, d_, w in SAID.SAY: i, j = int(A.at(k, a) * SR), int((A.at(k, a) + d_) * SR); rows_.append((round(L.loudness(X[i:j]), 1), round(max(L.loudness(Z[i:j]), -99), 1), "%s %.1f" % (k, a)))
    loud_ = [q for q in rows_ if q[1] > -23.0]; say_ = sorted(rows_)[::-1]; not ready or say(not loud_, "under %d lines the music lies at %.1f LUFS in the middle, at most %.1f; everything together at most %s" % (len(rows_), np.median([q[1] for q in rows_ if q[1] > -90]), max(q[1] for q in rows_), "; ".join("%s: %.1f" % (q[2], q[0]) for q in say_[:5])) + "".join("; music too loud at %s: %.1f" % (q[2], q[1]) for q in loud_))
    if ready:                                                                        # the same film with full music lies beside it: what was taken away, and where?
        F_, M_ = A.load(f("mix")), A.load(f("music")); g = A.spoken(); T_ = sorted((A.at(k, a), A.at(k, a) + d_) for k, a, d_, _ in SAID.SAY); gain = lambda P, Q, a, b: [20 * np.log10(np.sqrt((P[i:i + SR // 10] ** 2).mean()) / np.sqrt((Q[i:i + SR // 10] ** 2).mean())) for i in range(int(a * SR), int(b * SR) - SR // 10, SR // 20) if (Q[i:i + SR // 10] ** 2).mean() > 1e-7]
        gaps = [(b0, a1) for (_, b0), (a1, _) in zip(T_, T_[1:]) if a1 - b0 < A.CLOSE]; up = []
        for b0, a1 in gaps:
            q, r_ = gain(Z, M_, b0 - 0.3, a1 + 0.3), min(np.median(gain(Z, M_, b0 - 1.2, b0 - 0.2) or [99]), 99)
            if q and r_ < 99 and max(q) - max(r_, np.median(q)) > 3: up.append("%.1f s +%.1f dB" % (b0, max(q) - max(r_, np.median(q))))
        say(not up, "%d short pauses between two lines: the music stays down in all of them%s" % (len(gaps), "".join("; NOT at " + q for q in up)))
        for w, k, t0, t1 in (("the scream at the yank", "mo3b_yank", 3.8, 8.0), ("the blow", "mo6_whack", 7.42, 8.4), ("the anchor hits", "en4b_anchor", 8.08, 9.6)): i, j = int(A.at(k, t0) * SR), int(A.at(k, t1) * SR); q = L.loudness(X[i:j]) - L.loudness(F_[i:j]); say(g[i:j].max() < 1e-6 and q > 0, "%s is not lowered: no line near it, %.1f dB louder than in the other mix" % (w, q))
    print("the film breathes"); mo = L.loudness(X, True)[1]; tm = np.arange(len(mo)) * 0.1 + 0.2; mx = {k: float(mo[(tm >= A.TL.start(k)) & (tm < A.TL.start(k) + s)].max()) for k, s in A.TL.ORDER}; top = sorted(mx, key=mx.get)[::-1]; t_ = float(tm[int(np.argmax(mo))]); b_ = A.at("mo6_whack", next(q[0] for q in C["shots"]["mo6_whack"] if q[1] == "blow")); say(abs(t_ - b_ - 0.2) < 0.4, "the loudest 0.4 s of the film lie at %.1f s, the blow in mo6 at %.1f s; loudest shots: %s" % (t_, b_, ", ".join("%s %.1f" % (k, mx[k]) for k in top[:5])))
    print("loudness of every shot (LUFS): all, music, effects")
    for k, s in A.TL.ORDER: i = int(A.TL.start(k) * SR); j = i + int(s * SR); print("  %-13s %6.1f %6.1f %6.1f" % (k, *(max(L.loudness(q[i:j]), -99) for q in (X, Z, Y))))
    print("all right" if not bad else "%d things are wrong" % len(bad)); return not bad


def look(only=()):
    """level and spectrogram with the cues written on it; for the whole film and for single shots"""
    import os
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from scipy import signal as sg
    import audio as A
    X = A.load(os.path.join(A.OUT, "mix.wav")); Y = A.load(os.path.join(A.OUT, "effects.wav")); Z = A.load(os.path.join(A.OUT, "music.wav")); C = A.cues()
    def one(name, a, b, marks, w):
        fig, ax = plt.subplots(3, 1, figsize=(w, 9), gridspec_kw=dict(height_ratios=[1.4, 2, 2]), constrained_layout=True, sharex=True); i, j = int(a * SR), int(b * SR); h = 0.02 if b - a < 40 else 0.1
        for q, n, c in ((Z, "music", "#2f7fd1"), (Y, "effects", "#d1662f")): e = level(q[i:j].mean(1), h); ax[0].plot(np.arange(len(e)) * h, e, lw=0.9, color=c, label=n)
        ax[0].set_ylim(-75, 0); ax[0].legend(loc="lower right", fontsize=8); ax[0].set_ylabel("dB"); ax[0].grid(alpha=0.3)
        for k, (q, n) in enumerate(((Y, "effects"), (Z, "music"))):
            f, t, S = sg.spectrogram(q[i:j].mean(1), SR, "hann", 2048, 0 if b - a > 40 else 1536, scaling="spectrum"); S = 10 * np.log10(S + 1e-13); ax[k + 1].pcolormesh(t, f[1:], S[1:], vmin=-105, vmax=-30, cmap="magma", rasterized=True); ax[k + 1].set_yscale("log"); ax[k + 1].set_ylim(45, 14000); ax[k + 1].set_ylabel(n + "  Hz")
        for n, (t, s) in enumerate(marks):
            for x in ax: x.axvline(t - a, color="#19b5d8", lw=0.5, alpha=0.8)
            ax[0].text(t - a, -5 - 8 * (n % 5), " " + s, fontsize=7)
        ax[0].set_title(name); ax[-1].set_xlim(0, b - a); ax[-1].set_xlabel("second"); o = os.path.join(A.OUT, "look_%s.png" % name); fig.savefig(o, dpi=70); plt.close(fig); print(o)
    if not only: one("film", 0, A.END, [(A.TL.start(k), k) for k, _ in A.TL.ORDER], 26)
    for k in only: a = A.TL.start(k); one(k, a, a + A.TL.SEC[k], [(A.at(k, q[0]), q[1]) for q in C["shots"][k]], 16)
