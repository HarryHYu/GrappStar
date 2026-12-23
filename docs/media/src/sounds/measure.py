"""Nobody has to believe that a track is good: this measures it and draws it next to the frames of its film."""
import numpy as np
from . import lib as L
from .lib import SR
BANDS = ((20, 60), (60, 125), (125, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 5000), (5000, 10000), (10000, 20000))


def spectrum(X, N=8192):
    f = np.fft.rfftfreq(N, 1 / SR); w = np.hanning(N); m = max(1, (len(X) - N) // (N // 2) + 1); P = np.zeros(len(f)); Y = X if len(X) >= N else np.r_[X, np.zeros((N - len(X), X.shape[1]))]
    for i in range(m): P += (np.abs(np.fft.rfft(Y[i * N // 2:i * N // 2 + N] * w[:, None], axis=0)) ** 2).sum(1)
    return f, P / m


def bands(X): f, P = spectrum(X); T = P.sum(); return [10 * np.log10(P[(f >= a) & (f < b)].sum() / T + 1e-12) for a, b in BANDS]


def clicks(X, lim=9.0):
    """jumps from one number to the next that do not belong to the sound round them: size of the jump against the same measure 5 ms before and after"""
    d = np.abs(np.diff(X, 3, axis=0)).max(1); k = int(0.005 * SR); from scipy.ndimage import maximum_filter1d, uniform_filter1d; m = uniform_filter1d(d, 2 * k + 1) + 1e-5; i = np.nonzero((d / m > lim * 3) & (d > 0.02) & (d == maximum_filter1d(d, 2 * k + 1)))[0]; return i / SR


def beat(X, f0, lo=300, hi=6000):
    """how clearly the loudness goes up and down f0 times a second (0: not at all, 1: completely)"""
    from scipy import signal as sg; x = sg.sosfilt(sg.butter(2, (lo, hi), "band", fs=SR, output="sos"), X.mean(1)); e = np.abs(x)[: len(x) // 480 * 480].reshape(-1, 480).mean(1); t = np.arange(len(e)) / 100; return float(2 * abs(np.mean(e * np.exp(-2j * np.pi * f0 * t))) / e.mean())


def numbers(X, loop=False):
    """everything that is asked of a track"""
    m = X.mean(1); f, P = spectrum(X); T = P.sum(); a = np.sqrt(np.mean(X ** 2)); lp = L.loudness(X); mono = L.loudness(np.stack([m, m], -1)); q = {}
    q["LUFS"] = lp; q["peak dB"] = L.true_peak(X); q["crest dB"] = q["peak dB"] - 20 * np.log10(a + 1e-12); q["middle Hz"] = float((f * P).sum() / T); q["2-5 kHz dB"] = 10 * np.log10(P[(f >= 2000) & (f < 5000)].sum() / T); q["over 5 kHz dB"] = 10 * np.log10(P[f >= 5000].sum() / T); q["constant part"] = float(np.abs(X.mean(0)).max()); q["cut off"] = int((np.abs(X) >= 0.999).sum()); q["clicks"] = len(clicks(X)); q["mono dB"] = mono - lp; q["sides alike"] = float(np.corrcoef(X[:, 0], X[:, 1])[0, 1])
    if loop: j = np.abs(X[0] - X[-1]).max(); q["seam"] = float(j / (np.abs(np.diff(X, axis=0)).mean() * 4 + 1e-12)); e = lambda a, b: 20 * np.log10(L.rms(np.r_[X, X][a:b]) + 1e-12); n = len(X); q["seam level dB"] = e(n - 4800, n + 4800) - 20 * np.log10(a)
    else: q["first/last"] = float(max(np.abs(X[0]).max(), np.abs(X[-1]).max()))
    return q


def draw(X, out, marks=(), title="", fps=24, top=16000, floor=-85, more=None, strip=None):
    """level, spectrogram (each side on its own if they differ), frames as the scale, the moments of the frame data as lines"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from scipy import signal as sg
    more = more or [("", X)]; T = max(len(q) for _, q in more) / SR; R = len(more); fig, ax = plt.subplots(R + 1, 1, figsize=(max(11, min(22, 2.2 * T)), 2.6 + 3.3 * R), gridspec_kw=dict(height_ratios=[1.1] + [2.4] * R), constrained_layout=True, sharex=True); a = ax[0]
    for i, (nm, q) in enumerate(more): m = q.mean(1); k = 240; e = np.sqrt(np.mean(m[: len(m) // k * k].reshape(-1, k) ** 2, 1) + 1e-12); a.plot(np.arange(len(e)) * k / SR * fps, 20 * np.log10(e), lw=0.8, label=nm or "level, 5 ms");
    a.set_ylim(-75, 0); a.set_ylabel("dB"); a.legend(loc="upper right", fontsize=7); a.set_title(title, fontsize=9); a.grid(alpha=0.3)
    for i, (nm, q) in enumerate(more):
        b = ax[i + 1]; f, t, S = sg.spectrogram(q.mean(1), SR, "hann", 1024, 1024 - 192, mode="psd", scaling="spectrum"); S = 10 * np.log10(S + 1e-14); b.pcolormesh(t * fps, f[1:], S[1:], vmin=floor - 20, vmax=-25, cmap="magma", shading="auto", rasterized=True); b.set_yscale("log"); b.set_ylim(45, top); b.set_yticks([60, 125, 250, 500, 1000, 2000, 4000, 8000]); b.set_yticklabels(["60", "125", "250", "500", "1k", "2k", "4k", "8k"]); b.set_ylabel((nm + "  " if nm else "") + "Hz")
    for x in ax:
        for s, w in marks: x.axvline(s * fps, color="#35c9ff", lw=0.6, alpha=0.75)
    for j, (s, w) in enumerate(marks[:60]): ax[0].text(s * fps, -4 - 9 * (j % 6), " " + w, fontsize=6, color="#0a5a80")
    st = 5 if T < 5 else 10 if T < 14 else 48; ax[-1].set_xticks(np.arange(0, T * fps + 1, st)); ax[-1].set_xlim(0, T * fps); ax[-1].set_xlabel("frame"); fig.savefig(out, dpi=80); plt.close(fig)
