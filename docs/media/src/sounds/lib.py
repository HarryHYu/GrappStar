"""The sound library. Everything is computed here, nothing is recorded or downloaded: 48000 numbers a second, float, one or two channels.

Three building blocks carry nearly everything:
  body()     the ringing of a real part: its own frequencies from size, thickness and material, each dying away by the damping of that material
  pulses     what excites it: teeth, brushes, knocks, at the exact moments of the frame data, never two alike
  tvnoise()  noise whose colour changes with time: air, sliding, wind
Lengths in metres, times in seconds, speeds in turns a second."""
import zlib
import numpy as np
from scipy import signal as sg
from scipy.ndimage import gaussian_filter1d
SR = 48000


# ------------------------------------------------------------------------------------------------ small tools
def rng(*key): return np.random.default_rng(zlib.crc32(repr(key).encode()))           # the same sound every time
def db(x): return 10.0 ** (np.asarray(x, float) / 20.0)
def smooth(x, sec): return gaussian_filter1d(np.asarray(x, float), max(sec * SR, 0.3), mode="nearest", truncate=3.0)
def env(n, pts): p = np.array(pts, float); return np.interp(np.arange(n) / SR, p[:, 0], p[:, 1])
def rms(x): return float(np.sqrt(np.mean(np.square(x)) + 1e-30))
def level(x, d): return x * (db(d) / rms(x))                                            # a steady sound to d dB (root mean square)
def peak(x, d): return x * (db(d) / (np.abs(x).max() + 1e-30))
def loud(x, d, sec=0.02):
    """an uneven sound to d dB: measured where its energy is (every piece of sec counts as much as it is strong), not over the pauses"""
    from scipy.ndimage import uniform_filter1d
    e = np.maximum(uniform_filter1d(np.asarray(x, float) ** 2, int(sec * SR), mode="constant"), 0); return x * (db(d) / np.sqrt(np.sum(e * e) / np.sum(e))) if e.max() > 0 else x
def conv(x, h): return sg.oaconvolve(x, h)[:len(x)]


def slow(x, sec, r):
    """a random wandering line round 0, about 1 high, that changes within sec seconds"""
    n = int(np.ceil(len(x) / SR / sec)) + 4 if not np.isscalar(x) else int(np.ceil(x / SR / sec)) + 4; m = len(x) if not np.isscalar(x) else int(x); from scipy.interpolate import CubicSpline; return CubicSpline(np.arange(n), r.standard_normal(n))(np.arange(m) / SR / sec)


def curve(f, pts):
    """gain at the frequencies f from (Hz, dB) points, straight on a logarithmic scale"""
    p = np.array(pts, float); return db(np.interp(np.log(np.maximum(f, 1.0)), np.log(p[:, 0]), p[:, 1]))


def noise(n, r, pts):
    """steady noise of a given colour; its end fits its beginning exactly, so it can run in a circle"""
    X = np.fft.rfft(r.standard_normal(n)); X *= curve(np.fft.rfftfreq(n, 1 / SR), pts); X[0] = 0; return np.fft.irfft(X, n)


def eq(x, pts):
    """colour of a finished sound, without moving it in time"""
    n = len(x); m = sg.fft_next_fast(n + SR // 4) if hasattr(sg, "fft_next_fast") else n + SR // 4; X = np.fft.rfft(x, m); X *= curve(np.fft.rfftfreq(m, 1 / SR), pts); return np.fft.irfft(X, m)[:n]


def tvnoise(n, r, gain, N=1024):
    """noise with a colour that changes: gain(f, t) for a column of frequencies and a row of times"""
    H = N // 4; k = n // H + 6; f = np.fft.rfftfreq(N, 1 / SR)[:, None]; t = (np.arange(k) * H - N / 2)[None] / SR; X = (r.standard_normal((N // 2 + 1, k)) + 1j * r.standard_normal((N // 2 + 1, k))) * gain(f, np.maximum(t, 0)); X[0] = 0
    F = np.fft.irfft(X, N, axis=0) * np.hanning(N)[:, None] * np.sqrt(N) / 2; y = np.zeros(k * H + N)
    for i in range(4): q = F[:, i::4]; z = q.T.reshape(-1); y[i * H:i * H + len(z)] += z
    return y[N // 2:N // 2 + n]


def hump(f, c, lo, hi, top=0.0):
    """gain of a band round c (may change with time): lo and hi are the slopes to both sides in dB for each octave"""
    o = np.log2(np.maximum(f, 5.0) / c); w = 0.35; return db(top - np.where(o < 0, lo * (np.sqrt(o * o + w * w) - w), hi * (np.sqrt(o * o + w * w) - w)))


def hp(x, f, order=2): return sg.sosfilt(sg.butter(order, f, "high", fs=SR, output="sos"), x)
def lp(x, f, order=2): return sg.sosfilt(sg.butter(order, f, "low", fs=SR, output="sos"), x)


def place(x, p, width=0.0):
    """one channel -> two, p from -1 (left) to 1 (right); only the loudness differs, so nothing is lost when both are added up again"""
    p = np.clip(p, -1, 1) * 0.62; a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], -1) * np.sqrt(1.0)


def add(buf, t, x, gain=1.0):
    """puts x into buf at t seconds"""
    i = int(round(t * SR)); a = max(0, -i); b = min(len(x), len(buf) - i)
    if b > a: buf[i + a:i + b] += x[a:b] * gain


def resample(x, k):
    """plays x k times slower: k times longer and lower, like a tape or a fast camera"""
    n = int(len(x) * k); return np.interp(np.arange(n) / k, np.arange(len(x)), lp(x, min(0.45 * SR, 0.45 * SR / max(1, 1 / k)), 4) if k < 1 else x)


# ------------------------------------------------------------------------------------------------ bodies
MAT = dict(PLA=(1680.0, 0.030), **{"PPA-CF": (2500.0, 0.024)}, PETG=(1450.0, 0.040), TPU=(260.0, 0.30), steel=(5000.0, 0.006), bought=(2900.0, 0.045), board=(3300.0, 0.030))        # speed of sound along a strip (m/s), damping


def plate(a, b, h, mat="PLA", n=16, r=None, lose=0.02, low=70.0, high=11000.0):
    """own frequencies of a part, from its length, width, thickness (metres) and material, held at its edges: Hz, ring time to -60 dB, strength.
    A large plate has far too many to add up: the lowest are all there, of the rest some, spread evenly for the ear. lose: extra damping because it touches other parts"""
    c, eta = MAT[mat]; h = min(h, 0.45 * b); r = r or rng(a, b, h, mat); m = np.arange(1, 60)[:, None]; F = np.sort((0.453 * c * h * ((m / a) ** 2 + (m.T / b) ** 2)).ravel()); f = F[(F > low) & (F < high)]
    if not len(f): f = np.array([np.clip(F[0], low, high)])
    if len(f) > n: k = n // 2; rest = np.exp(np.linspace(np.log(f[k]), np.log(f[-1]), n - k + 1))[1:]; f = np.r_[f[:k], rest]
    f = f * (1 + 0.05 * r.standard_normal(len(f))); return f, 2.2 / ((eta + lose) * f ** 0.92 * 1.7) * (0.8 + 0.4 * r.random(len(f))), (0.5 + 0.8 * r.random(len(f))) * r.choice([-1, 1], len(f)) * np.minimum(1, (f / 260.0) ** 0.5)


def body(f, t60, g, sec=None, r=None):
    """the answer of a part to one tiny knock"""
    f, t60, g = (np.atleast_1d(np.asarray(q, float)) for q in (f, t60, g)); n = int(min(sec or 1.15 * t60.max(), 4.0) * SR) + 8; t = np.arange(n) / SR; y = np.zeros(n)
    for a, b, c in zip(f, t60, g):
        m = min(n, int(1.2 * b * SR) + 8); y[:m] += c * np.sin(2 * np.pi * a * t[:m]) * np.exp(-6.91 * t[:m] / b)
    return y * np.minimum(1, np.linspace(6.0, 0, n) ** 1.0)


def unit(b):
    """makes bodies comparable: the same short knock gives the same energy on each"""
    x = sg.fftconvolve(b, hit(0.0004)); return b / np.sqrt(np.sum(x * x))


def hit(tc, n=None):
    """the push of a knock that lasts tc seconds: short = hard and bright, long = soft and dark"""
    m = max(3, int(round(tc * SR))); y = np.sin(np.pi * (np.arange(m) + 0.5) / m) ** 1.5; return y / y.sum()


def knock(tc, b, r, rough=0.15):
    """a knock of tc seconds on the body b (from body()): with a little of the scratch every real contact has"""
    h = hit(tc); m = len(h); h = h * (1 + rough * r.standard_normal(m)); x = np.zeros(len(b) + m); x[:m] = h; return sg.fftconvolve(x, b)[:len(b) + m]


# ------------------------------------------------------------------------------------------------ motors and gears
def motor(w, r, seg=12, worm=1, ref=100.0, brush=1.0, tone=1.0, hiss=1.0):
    """what the turning part of a small brushed motor does to its case. w: turns a second at every moment; seg: contacts on the commutator (pushes for each turn); worm:
    threads of the worm. No filter yet: the case comes from body()."""
    n = len(w); w = np.maximum(w, 0) * (1 + 0.009 * slow(n, 0.018, r) + 0.010 * slow(n, 0.09, r) + 0.010 * slow(n, 0.5, r)); ph = np.cumsum(w) / SR; u = np.maximum(w / ref, 0); y = np.zeros(n)
    k = np.floor(ph * seg).astype(np.int64); i = np.nonzero(np.diff(k))[0]; pat = 1 + 0.42 * r.standard_normal(seg); a = pat[k[i] % seg] * (1 + 0.20 * r.standard_normal(len(i))) * u[i] ** 0.9; y[i] += brush * a * np.sqrt(ref / 100.0)
    s = sum(q * np.sin(2 * np.pi * (m * worm * ph) + p) * (1 + 0.25 * slow(n, 0.05, r)) for m, q, p in ((1, 0.55, 0.3), (2, 1.0, 1.7), (3, 0.6, 0.2), (4, 0.42, 4.0), (6, 0.24, 2.2), (9, 0.12, 5.0)))
    c = 1 + 0.45 * np.sin(2 * np.pi * ph * 2 + 1.0) + 0.3 * np.sin(2 * np.pi * ph + 0.4); return y + 0.016 * tone * s * u ** 1.1 + 0.05 * hiss * r.standard_normal(n) * c * u ** 1.6


def wiper_case():
    """gearbox and can of a car wiper motor on a printed stand: zinc, thin steel and plastic, all heavily damped"""
    r = rng("wiper case"); f = np.array([92, 148, 205, 268, 342, 431, 560, 705, 880, 1120, 1480, 1890, 2350, 2900, 3700, 4800, 6200.0]); f = f * (1 + 0.02 * r.standard_normal(len(f))); q = np.array([7, 8, 9, 9, 10, 11, 12, 12, 12, 13, 13, 12, 11, 10, 9, 8, 7.0]); g = np.array([0.6, 0.9, 1.0, 1.0, 0.95, 0.9, 0.8, 0.62, 0.5, 0.42, 0.30, 0.22, 0.145, 0.095, 0.06, 0.036, 0.02]); return unit(body(f, 2.2 * q / f, g * r.choice([-1, 1], len(f)) * (f / 500.0) ** 0.5, 0.16))


def n20_case():
    """a finger sized gear motor inside a printed arm: hardly any low notes, the plastic round it takes the top away"""
    r = rng("gear motor case"); f = np.array([310, 470, 690, 930, 1240, 1610, 2080, 2650, 3400, 4500, 6000.0]); f = f * (1 + 0.03 * r.standard_normal(len(f))); q = np.array([5, 6, 7, 8, 9, 9, 9, 8, 7, 6, 5.0]); g = np.array([0.45, 0.8, 1.0, 1.0, 0.85, 0.62, 0.42, 0.25, 0.14, 0.07, 0.03]); return unit(body(f, 2.2 * q / f, g * r.choice([-1, 1], len(f)) * (f / 900.0) ** 0.5, 0.08))


def teeth(angle, z, load, r, wob=0.35, ref=100.0):
    """pushes of a gear with z teeth, one for every tooth that comes into mesh; angle in degrees at every moment, load 0..1. Each gear has its own good and bad teeth."""
    n = len(angle); ph = np.asarray(angle, float) * z / 360.0; k = np.floor(ph).astype(np.int64); i = np.nonzero(np.diff(k))[0]; y = np.zeros(n)
    if not len(i): return y
    v = np.abs(np.gradient(ph))[i] * SR / ref; own = 1 + wob * r.standard_normal(z); y[i] = own[k[i] % z] * (1 + 0.25 * r.standard_normal(len(i))) * np.minimum(v, 3.0) ** 0.8 * (load if np.isscalar(load) else load[i]); return y


def mesh(p, b, r, tc=0.0007, rub=0.25):
    """teeth pushes on a gear body, with the short slide of flank on flank between them"""
    h = hit(tc); y = conv(conv(p, h), b); e = conv(np.abs(p), hit(0.006) * 3); return y + rub * conv(e * r.standard_normal(len(p)), b) * 0.5


def creak(sec, r, f0, f1, b):
    """plastic under load that gives a little: small slips, one after the other, a bit uneven"""
    n = int(sec * SR); f = np.linspace(f0, f1, n) * (1 + 0.22 * slow(n, 0.012, r)); i = np.nonzero(np.diff(np.floor(np.cumsum(np.maximum(f, 5)) / SR)))[0]; p = np.zeros(n); p[i] = r.uniform(0.35, 1, len(i)); return conv(conv(p, hit(0.0005)), b) * np.sin(np.linspace(0, np.pi, n)) ** 0.7


# ------------------------------------------------------------------------------------------------ springs
def coil(sec, r, turns=114, top=1700.0, t60=1.1, pitch=1.0, bright=1.0, other_end=True, start=0.0):
    """a long wound spring that is let go. It is a chain of turns: up to top (Hz, from wire and turn size) every wave runs through it, the high ones slower, which gives the
    sliding "peeow" of every real spring; the lowest wave runs up and down 23 times a second (0.114 N/mm, 52 g)."""
    n = int(sec * SR); t = np.arange(n) / SR; k = np.arange(1, turns); f = pitch * top * np.sin(np.pi * k / 2 / turns) * (1 + 0.0012 * r.standard_normal(len(k))); T = t60 / (1 + (f / (pitch * 520.0)) ** 1.1); a = np.exp(-(f / (pitch * 1150.0 * bright)) ** 2) / k ** 0.42 * ((-1.0) ** k if other_end else 1.0) * (1 + 0.3 * r.standard_normal(len(k))); y = np.zeros(n)
    for fi, Ti, ai, p in zip(f, T, a, r.normal(0, 0.25, len(k))):
        m = min(n, int(1.2 * Ti * SR)); y[:m] += ai * np.sin(2 * np.pi * fi * t[:m] + p) * np.exp(-6.91 * t[:m] / Ti)
    w = np.array([2150, 2780, 3420, 4350, 5200.0]) * pitch ** 0.6 * (1 + 0.03 * r.standard_normal(5)); return y + 0.35 * bright * body(w, 0.35 * t60 * 2200 / w / 2, [0.5, 0.4, 0.3, 0.16, 0.08], sec)[:n] if n > 100 else y


def side_note(T_over_L, mass=0.0516): return 0.5 * np.sqrt(T_over_L / mass)                # Hz: how fast a pulled spring swings sideways like a string


# ------------------------------------------------------------------------------------------------ soil
def grains(r, n=44, wet=0.5):
    """a box of different crumbs: each a very short grain of noise, small ones bright, big ones dark; damp soil has fewer bright ones"""
    out = []
    for i in range(n):
        f = np.exp(r.uniform(np.log(260), np.log(5600 - 2600 * wet))); tau = r.uniform(0.35, 1.0) * 1.9e-3 * (1000 / f) ** 0.55; m = int(7 * tau * SR) + 24; t = np.arange(m) / SR; x = r.standard_normal(m) * np.exp(-t / tau) * np.minimum(1, t / (0.12 * tau)); w = body([f, f * r.uniform(1.35, 1.9), f * r.uniform(2.1, 3.0)], [6.9 * tau] * 3, [1, 0.55, 0.22], 7 * tau); y = sg.fftconvolve(x, w)[:m + len(w) // 2]; y = hp(np.r_[y, np.zeros(64)], max(110, f * 0.35)); out.append(y / np.sqrt(np.sum(y * y)) * (900 / f) ** 0.35)
    return out


def soil(rate, r, wet=0.5, pan=0.0, spread=0.25, big=2.1, rub=0.35, low=0.5, force=None):
    """crumbly soil that is cut, pressed or scraped. rate: crumbs that break in a second, at every moment (0 = nothing happens); big: 1.6 = many hard cracks, 3 = even; rub: how much
    smooth sliding lies under the crumbs; low: the dull push of the ground"""
    n = len(rate); rate = np.maximum(rate, 0); D = grains(rng("box", wet), wet=wet); Y = np.zeros((n, 2)); c = np.cumsum(rate) / SR; N = r.poisson(c[-1]) if c[-1] > 0 else 0; force = np.sqrt(np.minimum(rate / 600.0, 2.0)) if force is None else force
    if N:
        at = np.clip(np.searchsorted(c, np.sort(r.random(N)) * c[-1]), 0, n - 1); a = np.minimum(r.random(N) ** (-1 / big), 9.0) / 2.0 * force[at] ** 0.6; p = np.clip((pan if np.isscalar(pan) else pan[at]) + spread * r.standard_normal(N), -1, 1); which = r.integers(0, len(D), N)
        for i, d in enumerate(D):
            q = which == i; X = np.zeros((n, 2)); s = place(a[q] * r.choice([-1, 1], q.sum()), p[q]); np.add.at(X, at[q], s)
            for h in (0, 1): Y[:, h] += conv(X[:, h], d)
    e = np.sqrt(rate / 800.0) * np.exp(0.55 * slow(n, 0.028, r) + 0.35 * slow(n, 0.11, r)); s = tvnoise(n, r, lambda f, t: hump(f, 620.0 - 180 * wet, 7.0, 7.5 + 2 * wet)) * e; u = tvnoise(n, r, lambda f, t: hump(f, 120.0, 12.0, 14.0)) * smooth(force * np.exp(0.4 * slow(n, 0.06, r)) * (rate > 0), 0.012)
    return Y * 0.30 + place(0.055 * rub * s, pan if np.isscalar(pan) else smooth(pan, 0.02)) + place(0.16 * low * u, 0.0)


def thump(f0, sec, r, dirt=0.4):
    """something soft but heavy meets the ground: a push that sinks in pitch, and the crumbs under it"""
    n = int(sec * SR); t = np.arange(n) / SR; f = f0 * (0.62 + 0.38 * np.exp(-t / (0.22 * sec))); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-6.9 * t / sec) * np.minimum(1, t / 0.0035); return y + dirt * lp(hp(r.standard_normal(n), 150), 900) * np.exp(-t / (0.09 * sec)) * np.minimum(1, t / 0.002)


# ------------------------------------------------------------------------------------------------ air, line, clicks
def rush(v, r, c0=420.0, v0=7.0, up=6.0, down=8.5, low=None):
    """air round a body the size of the dart. v: speed (m/s) at every moment. Twice as fast is about 15 dB louder and brighter; never quite steady"""
    n = len(v); s = np.maximum(smooth(v, 0.015), 1e-3) / v0; S = lambda t: np.interp(t, np.arange(0, n, 256) / SR, s[::256]); g = np.exp(0.33 * slow(n, 0.055, r) + 0.28 * slow(n, 0.21, r)); return tvnoise(n, r, lambda f, t: hump(f, c0 * S(t) ** 0.7, up, down)) * s ** 2.4 * g


def string(f1, kicks, r, n=26, t60=0.7, dull=5.0):
    """the stretched line: its note f1 (Hz at every moment, rises with the pull), excited by kicks (a sound). High overtones die at once: it is woven plastic, not steel"""
    N = len(f1); ph = 2 * np.pi * np.cumsum(f1) / SR; y = np.zeros(N); e0 = np.abs(kicks)
    for k in range(1, n + 1):
        T = t60 / (1 + (k / dull) ** 1.5); a = np.exp(-6.91 / (T * SR)); e = sg.lfilter([1.0], [1, -a], e0) * np.abs(np.sin(np.pi * k * 0.23)) / k ** 0.75; y += e * np.sin(k * ph * (1 + 2e-5 * k * k) + r.uniform(0, 6.28)) * (1 + 0.15 * slow(N, 0.09, r))
    return y


def click(size, mat, base, r, hard=1.0, loose=0.02, snap=True):
    """a part goes home: the last slide (loose seconds), the edge that gives way, then the seat. size: length, width, thickness (m); base: the body it goes into"""
    a, b, h = size; heavy = (a * b * h * 1e6) ** 0.33; tc = np.clip(0.00022 * (1 + 0.35 * heavy) / hard, 0.00016, 0.0022); own = unit(body(*plate(a, b, h, mat, 14, rng(tuple(size), mat)), 0.30) if mat != "TPU" else body([120, 210, 340.0], [0.03, 0.025, 0.02], [1, 0.7, 0.4], 0.05)); base = unit(base); bright = min(1.0, 2600.0 / (0.453 * MAT[mat][0] * min(h, 0.45 * b) * (a ** -2 + b ** -2))); n = int(0.5 * SR); y = np.zeros(n); lag = r.uniform(0.007, 0.013) * (0.8 + 0.12 * heavy); t0 = 0.045
    if loose > 0: m = int((t0 - 0.002) * SR); s = tvnoise(m, r, lambda f, t: hump(f, 1500.0 / (1 + 0.2 * heavy), 8.0, 8.0)); y[:m] += 0.010 * s * np.linspace(0, 1, m) ** 2 * loose / 0.02
    if snap: add(y, t0 - lag, 0.34 * bright * knock(tc * 0.6, own, r)); add(y, t0 - lag, 0.10 * knock(tc * 0.6, base, r))
    add(y, t0, 0.55 * bright * knock(tc, own, r)); add(y, t0, 1.0 * knock(tc * 1.3, base, r)); add(y, t0, 0.055 * hard * hp(r.standard_normal(int(0.003 * SR)), 900) * np.exp(-np.arange(int(0.003 * SR)) / (0.0006 * SR)))
    if r.random() < 0.5: w = t0 + r.uniform(0.018, 0.034); add(y, w, 0.16 * bright * knock(tc * 1.2, own, r)); add(y, w, 0.12 * knock(tc * 1.4, base, r))
    return y, t0                                                                    # t0: where the seat is inside the sound


def screw(sec, turns, base, r, pitch=1.0):
    """an M3 screw that is turned in by hand quickly and gets tight: steel in brass, a little uneven, slower towards the end; the seat is at sec"""
    n = int((sec + 0.35) * SR); t = np.arange(n) / SR; u = np.clip(t / sec, 0, 1); w = 3 * turns / sec * (1 - u) ** 2 * (u < 1); ph = np.cumsum(w) / SR; st = body(np.array([2600, 3900, 5400, 7300.0]) * pitch, [0.012, 0.010, 0.008, 0.006], [0.5, 0.8, 0.6, 0.3], 0.02)
    p = np.zeros(n); k = np.floor(ph * 9).astype(int); i = np.nonzero(np.diff(k))[0]; p[i] = r.uniform(0.3, 1.0, len(i)); s = conv(p * np.minimum(1, w[:n] / 8), st) + 0.10 * conv(r.standard_normal(n) * (w / 16) ** 0.8 * (1 + 0.6 * np.sin(2 * np.pi * ph)), st)
    y = loud(s, -33); end = np.zeros(n); add(end, sec, 0.8 * knock(0.0004, unit(base), r)); add(end, sec, 0.35 * knock(0.0002, unit(body(np.array([4300, 6100, 8800.0]) * pitch, [0.02, 0.015, 0.01], [1, 0.7, 0.3], 0.03)), r)); m = int(0.03 * SR); q = np.arange(m) / SR; add(end, sec - 0.03, 0.03 * lp(np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(520, 760, m)) / SR)) * (0.6 + 0.4 * r.standard_normal(m)), 2600) * np.sin(np.pi * q / 0.03)); return y + peak(end, 0), sec


# ------------------------------------------------------------------------------------------------ places
def wind_bed(n, r, circle=False):
    """light wind over a field: low, slow, wide; a little grass in it. Both sides share the lowest part, so it stays the same in one channel"""
    if n <= 0: return np.zeros((0, 2))
    lo, a, b = (noise(n, r, [(25, -26), (60, -3), (110, 0), (240, -7), (600, -19), (1500, -33), (5000, -52), (16000, -75)]) for _ in range(3)); g = [noise(n, r, [(300, -40), (1200, -10), (2600, -2), (4200, 0), (7000, -5), (11000, -16), (18000, -40)]) for _ in range(2)]
    w = lambda s: np.exp(0.34 * slow(n, 2.6, r) + 0.16 * slow(n, 0.8, r) + s * 0.10 * slow(n, 1.3, r)); W = w(0); Y = np.stack([lo * W + 0.8 * a * W * w(1), lo * W + 0.8 * b * W * w(1)], -1); Y = level(Y, -20); G = np.stack([g[0] * W ** 1.7, g[1] * W ** 1.7], -1); return Y + level(G, -44)


def bird(r, kind):
    """one short call of a small bird far away: a whistle that slides, with the uneven strength of a living thing"""
    out = np.zeros(int(1.6 * SR)); t = 0.02
    note = lambda f0, f1, d, bend=0.0, v=0.0: (lambda q: np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * q + bend * np.sin(np.pi * q) + v * np.sin(2 * np.pi * 38 * q * d)) / SR + 0.10 * np.sin(2 * np.pi * 2 * np.cumsum(f0 + (f1 - f0) * q) / SR)) * np.sin(np.pi * np.minimum(q * 1.0, 1)) ** 0.8 * (1 - 0.35 * q))(np.arange(int(d * SR)) / (d * SR))
    if kind == 0:                                                                   # two notes, again and again
        f = r.uniform(3300, 3900)
        for i in range(int(r.integers(2, 4))): add(out, t, note(f * 1.24, f * 1.20, 0.085, 60)); add(out, t + 0.125 + r.uniform(0, 0.01), 0.8 * note(f, f * 0.97, 0.12, 40)); t += r.uniform(0.30, 0.34)
    elif kind == 1:                                                                 # a falling run
        f = r.uniform(4200, 4900)
        for i in range(int(r.integers(5, 9))): add(out, t, (0.4 + 0.6 * np.sin(np.pi * (i + 1) / 9)) * note(f, f * 0.80, 0.045, 0)); t += r.uniform(0.072, 0.088); f *= 0.965
    else:                                                                           # one long soft whistle and an answer
        f = r.uniform(2100, 2700); add(out, t, note(f, f * 1.06, 0.34, 90, 25)); add(out, t + 0.46, 0.7 * note(f * 1.32, f * 1.18, 0.20, -60, 20))
    return out


def outdoors(n, seed=1):
    """the air of all films in the field: wind, a few birds far away, insects. One and the same bed, every film takes its piece of it"""
    r = rng("outdoors", seed); Y = wind_bed(n, r); T = n / SR; far = reverb_ir(1.1, r, [(200, -3), (1500, 0), (3500, -9), (8000, -34)], pre=0.012); B = np.zeros((n + 2 * SR, 2)); t = 1.1
    while t < T:
        k = int(r.choice(3, p=[0.36, 0.30, 0.34])); d = r.uniform(0.2, 1.0); x = lp(bird(r, k), 6500 - 2500 * d, 1); p = r.uniform(-0.9, 0.9); s = place(x, p) * db(-6 * d - r.uniform(0, 5)); add(B, t, s); t += r.uniform(1.9, 5.2)
    B = B[:n]; W = np.stack([conv(B[:, h], far[:, h]) for h in (0, 1)], -1); Y += (0.45 * B + 1.0 * W) * db(-47)
    for i in range(5):                                                              # insects: thin rows of ticks, each with its own note and rhythm
        f = r.uniform(4600, 7400); q = r.uniform(26, 44); tt = np.arange(n) / SR; am = np.clip(np.sin(2 * np.pi * q * tt + 0.8 * slow(n, 0.5, r)), 0, 1) ** 3 * np.clip(0.5 + slow(n, r.uniform(0.35, 1.4), r), 0, 1.4); x = noise(n, r, [(f * 0.965, -60), (f * 0.985, -8), (f, 0), (f * 1.015, -8), (f * 1.035, -60)]); Y += place(level(x, 0) * am, r.uniform(-1, 1)) * db(-67 - r.uniform(0, 5))
    return Y


def room(n, seed=2):
    """a quiet neutral room; the end fits the beginning, so a film can run in a circle"""
    r = rng("room", seed); P = [(20, -30), (45, -6), (90, 0), (180, -5), (500, -15), (1500, -25), (4000, -34), (9000, -44), (18000, -62)]; m, a, b = (noise(n, r, P) for _ in range(3)); return level(np.stack([0.75 * m + 0.65 * a, 0.75 * m + 0.65 * b], -1), -20)


def reverb_ir(T, r, pts, pre=0.0, shape=1.0):
    """echo of a place: two different noises that die away in T seconds, the high notes sooner"""
    n = int((pre + 1.1 * T) * SR); out = []
    for h in (0, 1):
        x = tvnoise(n, r, lambda f, t: curve(f, pts) * 10 ** (-3 * t / (T / (1 + (f / 5200.0) ** 1.1)))); m = int(0.004 * SR); x[:m] *= np.linspace(0, 1, m); out.append(np.r_[np.zeros(int(pre * SR)), x][:n])
    Y = np.stack(out, -1); return Y / np.sqrt(np.sum(Y * Y) / 2)


def field(r=None):
    """outdoors there is almost no echo: the ground at the feet, and very softly the edge of the trees"""
    r = rng("field echo"); g = reverb_ir(0.10, r, [(150, -6), (500, 0), (1500, -5), (4000, -16), (12000, -40)], 0.0022) * db(-21); w = reverb_ir(0.85, r, [(120, -8), (400, 0), (1200, -6), (3000, -20), (8000, -48)], 0.115) * db(-31); w[:, 0] *= 0.9; n = max(len(g), len(w)); Y = np.zeros((n, 2)); Y[:len(g)] += g; Y[:len(w)] += w; return Y


def studio(r=None): return reverb_ir(0.30, rng("studio echo"), [(120, -10), (300, -1), (900, 0), (2500, -5), (6000, -13), (14000, -30)], 0.004) * db(-15)


def in_place(X, ir):
    """a two channel sound in a place: itself and the echo"""
    m = X.mean(1); return X + np.stack([conv(0.55 * X[:, h] + 0.45 * m, ir[:, h]) for h in (0, 1)], -1)


# ------------------------------------------------------------------------------------------------ loudness
def loudness(X, parts=False):
    """LUFS of a two channel sound (ITU-R BS.1770-4, both gates); the filters are those of the standard at 48000"""
    a = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], X, axis=0); a = sg.lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); p = np.cumsum(np.r_[np.zeros((1, X.shape[1])), a * a], 0); B, H = int(0.4 * SR), int(0.1 * SR)
    i = np.arange(0, max(len(X) - B, 0) + 1, H); q = ((p[np.minimum(i + B, len(X))] - p[i]) / B).sum(1); l = -0.691 + 10 * np.log10(q + 1e-20); k = l > -70
    if not k.any(): return -99.0
    k &= l > -0.691 + 10 * np.log10(q[k].mean()) - 10; v = float(-0.691 + 10 * np.log10(q[k].mean())); return (v, l) if parts else v


def true_peak(X): return float(20 * np.log10(np.abs(sg.resample_poly(X, 4, 1, axis=0)).max() + 1e-12))


def limit(X, top=-1.6, look=0.004, back=0.09):
    """holds the peaks under top (dB, measured between the samples too); looks ahead, so nothing is cut off, both sides together, so nothing moves"""
    from scipy.ndimage import minimum_filter1d
    p = np.abs(sg.resample_poly(X, 4, 1, axis=0)).reshape(len(X), -1).max(1); g = np.minimum(1.0, db(top) / np.maximum(p, 1e-9)); k = int(look * SR); h = minimum_filter1d(g, 2 * k + 1); a = np.exp(-1 / (back * SR)); d = 1 - h
    if d.max() <= 0: return X, 0.0
    e = d.copy(); i = np.nonzero(d > 0)[0]; m = min(len(d), i[-1] + int(1.0 * SR)); c = 0.0; q = d[i[0]:m]; o = np.empty(len(q))
    for j in range(len(q)): c = q[j] if q[j] > c else c * a; o[j] = c
    e[i[0]:m] = o; w = np.hanning(2 * k + 1); s = np.convolve(np.r_[np.full(k, e[0]), e, np.full(k, e[-1])], w / w.sum(), "valid"); return X * (1 - np.maximum(s, 0))[:, None], float(20 * np.log10(1 - s.max()))


def ends(X, a=0.012, b=0.06):
    """no click at either end"""
    n, m = int(a * SR), int(b * SR); Y = X.copy(); Y[:n] *= (np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]; Y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]; return Y
