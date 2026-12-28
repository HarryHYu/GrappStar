"""The effects of the project film. Everything is computed; how a thing sounds comes from its size, its material and what pushes it (../sounds/lib.py).

  make(name, strength, sec, r, **options) -> two channels, the second inside the sound at which the thing itself happens (a hit has a little before it)
strength 1 is the normal loudness of that effect, 0.5 is 6 dB softer and a little darker, 1.4 is 3 dB louder. sec: length of effects that go on; hits have their own length.
python audio.py fx lists them all with what they are for."""
import numpy as np
import audio_inst as I
from audio_inst import SR, L, add, body, db, hp, lp, rng, slow, smooth
from sounds.lib import conv, creak, env, hump, knock, motor, plate, thump, tvnoise, unit
FX = {}                          # name -> (function, loudness in dB, normal length in seconds or 0, kind, text)


def fx(level, sec=0.0, inside=False):
    """level: a hit: its peak (dB); something that goes on: its loud parts (dB). inside: may be heard on the Moon, because it happens inside his helmet or in his head"""
    def d(f): FX[f.__name__] = (f, level, sec, inside, " ".join((f.__doc__ or "").split())); return f
    return d


def T(sec): n = int(sec * SR); return n, np.arange(n) / SR
def tone(f, amp=1.0): return amp * np.sin(2 * np.pi * np.cumsum(f) / SR)
def bell(n, points): return env(n, points)
def wide(a, b): return np.stack([a, b], -1)
def bed(f, n, r): return wide(f(r), f(r))                                                  # both sides different: it surrounds
def glide(n, pts): p = np.array(pts, float); return np.exp(np.interp(np.arange(n) / SR, p[:, 0], np.log(p[:, 1])))
def soft_ends(x, a, b): n = len(x); e = np.minimum(1, np.minimum(np.arange(n) / (a * SR + 1), np.arange(n)[::-1] / (b * SR + 1))); e = np.sin(e * np.pi / 2) ** 2; return x * (e if x.ndim == 1 else e[:, None])
def one(*parts):
    """several (sound, second, gain) in one buffer; sounds are first brought to peak 1"""
    n = max(int(t * SR) + len(x) for x, t, _ in parts); y = np.zeros(n)
    for x, t, g in parts: add(y, t, x / (np.abs(x).max() + 1e-12), g)
    return y


WOOD = lambda a, b, h, n=18, lose=0.06: unit(body(*plate(a, b, h, "PLA", n, rng("wood", a, b, h), lose, 60, 6000)))
PLAST = lambda a, b, h, n=14, lose=0.05: unit(body(*plate(a, b, h, "PPA-CF", n, rng("plast", a, b, h), lose)))
VISOR = unit(body([212, 388, 610, 905, 1310, 1820.0], [0.13, 0.10, 0.075, 0.055, 0.035, 0.025], [1, -0.8, 0.6, -0.4, 0.2, 0.12]))
def in_helmet(x):
    """a small hard bowl round the ears: boxy, short, nothing above 5 kHz"""
    y = lp(x, 4800, 2)
    for ms, g in ((0.62, 0.42), (0.97, -0.30), (1.45, 0.22)): k = int(ms * SR / 1000); z = np.zeros(len(x)); z[k:] = y[:-k]; y = y + g * z
    return y + 0.35 * conv(y, VISOR)


def light_helmet(x):
    """the same bowl, but most of the sound comes straight: real voices sounded like a robot through the whole bowl"""
    y = in_helmet(x); q = lambda z: z / (np.sqrt((z ** 2).mean()) + 1e-12); return .7 * q(lp(x, 7000)) + .3 * q(y)


# ------------------------------------------------------------------------------------------------ places that go on
@fx(-31, 8.0)
def wind_mars(sec, v, r, cold=0.0):
    """thin wind on Mars: low, hollow, a faint whistle that comes and goes, fine dust. cold 0..1: thinner and higher, winter"""
    n, t = T(sec); g = np.exp(0.45 * slow(n, 1.9, r) + 0.2 * slow(n, 0.5, r)); c = np.exp(0.20 * slow(n, 1.5, r)); q = t[::512]; C = lambda x: np.interp(x, q, c[::512])
    a = lambda r: tvnoise(n, r, lambda f, x: hump(f, (190 + 170 * cold) * C(x), 9, 7)) * g; w = lambda r: tvnoise(n, r, lambda f, x: db(-(np.log2(np.maximum(f, 9) / ((690 + 420 * cold) * C(x) ** 2)) / 0.045) ** 2)) * np.maximum(g - 0.75, 0) ** 1.5; s = lambda r: tvnoise(n, r, lambda f, x: hump(f, 4300, 9, 10)) * g ** 2
    return bed(lambda r: a(r) + (5.5 + 5 * cold) * w(r) + 0.05 * s(r), n, r), 0.0


@fx(-33, 8.0)
def sea(sec, v, r, calm=1.0):
    """open water: slow swells, small waves that lap at the planks. calm 0..1: 1 is no wind at all"""
    n, t = T(sec); Y = np.zeros((n, 2))
    for h in (0, 1): s = np.exp(0.7 * np.sin(2 * np.pi * t / 4.1 + 0.9 * h + 0.6 * slow(n, 2.5, r))); q = t[::512]; S = s[::512]; Y[:, h] = tvnoise(n, r, lambda f, x: hump(f, 420 * np.interp(x, q, S) ** 0.5, 6, 5.5)) * s * (1.25 - 0.55 * calm)
    x = r.uniform(0.1, 0.6)
    while x < sec - 0.4:                                                           # water that slaps softly under the boat: a few bubbles, each a tone that rises
        for j in range(int(r.integers(3, 9))): m, u = T(r.uniform(0.03, 0.09)); f = r.uniform(280, 1100); add(Y, x + r.uniform(0, 0.22), L.place(tone(f * (1 + 0.35 * u / u[-1])) * np.exp(-u / (0.25 * u[-1])) * np.minimum(1, u / 0.003), r.uniform(-0.5, 0.5)), r.uniform(0.2, 1.0) * 1.1)
        x += r.uniform(0.7, 1.7)
    return Y, 0.0


@fx(-44, 8.0)
def field(sec, v, r):
    """a paddock in the evening: light wind, a few birds far away, insects (the same air as in our own films)"""
    from scipy.fft import next_fast_len
    n = int(sec * SR); return L.outdoors(next_fast_len(n), int(r.integers(1, 99)))[:n], 0.0                       # a length that is quick to compute


@fx(-52, 8.0)
def room(sec, v, r):
    """a quiet studio"""
    return L.room(int(sec * SR), int(r.integers(1, 99))), 0.0


# ------------------------------------------------------------------------------------------------ Spirit
@fx(-27)
def lid(sec, v, r, open=True):
    """its eyelid: a small soft shutter, opening (the tone goes up) or closing"""
    n, t = T(0.42); u = t / 0.42; f = glide(n, [(0, 190), (0.42, 420)] if open else [(0, 400), (0.42, 170)]); x = tvnoise(n, r, lambda F, q: hump(F, 900 if open else 600, 7, 9)) * np.sin(np.pi * u) ** 1.5; return L.place(one((x, 0, 0.6), (tone(f) * np.sin(np.pi * u) ** 2, 0, 0.35), (knock(0.0012, PLAST(0.05, 0.05, 0.003), r), 0.36, 0.8)), 0), 0.36


@fx(-29, 0.7)
def servo(sec, v, r, up=True, squeak=0.6):
    """the neck of a camera turns: a tiny motor with a gearbox, starts and stops softly, a dry squeak at the end"""
    n, t = T(sec + 0.25); w = np.interp(t, [0, min(0.09, 0.3 * sec), sec - min(0.10, 0.3 * sec), sec, sec + 0.25], [0, 1, 0.93, 0, 0]); w = smooth(w, 0.012); m = conv(motor(130 * w, r, 10, 1, 100.0, tone=2.2, hiss=0.35), L.n20_case()); f = (560 + 130 * up) * (0.4 + 0.6 * w) * (1 + 0.012 * slow(n, 0.03, r)); y = lp(tone(f) + 0.5 * tone(2 * f) + 0.3 * tone(3.02 * f), 4000) * w ** 2; k, u = T(0.13); q = tone(glide(k, [(0, 1500), (0.05, 2150), (0.13, 1750)]) * (1 + 0.03 * slow(k, 0.006, r))) * np.sin(np.pi * u / 0.13) ** 0.8
    return L.place(one((m, 0, 1.0), (y, 0, 0.28), (q, max(sec - 0.13, 0), 0.30 * squeak), (knock(0.0006, PLAST(0.04, 0.03, 0.003), r), sec, 0.35)), 0), 0.0


@fx(-24)
def beep(sec, v, r, f=880.0, twice=True):
    """soft beep of a radio, two notes far away"""
    n, t = T(0.62); y = np.zeros(n)
    for i, (a, q) in enumerate(((0.0, f), (0.17, f * 1.335))[:1 + twice]): k, u = T(0.13); add(y, a, (tone(np.full(k, q)) + 0.12 * tone(np.full(k, 2 * q))) * np.sin(np.pi * np.minimum(u / 0.13, 1)) ** 0.6, 1.0); add(y, a + 0.16, (tone(np.full(k, q))) * np.sin(np.pi * u / 0.13), 0.14)
    return L.place(y, 0), 0.0


@fx(-30, 5.0)
def radio(sec, v, r, calls=((0.0, 0.75),), beeps=True):
    """somebody calls and nobody answers. calls: (from, how long) the line is open: click, hiss with a hum behind it (no voice), click; then the silence in which the answer should come"""
    n, t = T(sec); y = np.zeros(n)
    for i, (a, d) in enumerate(calls):
        m, u = T(d); q = 1 + 0.35 * slow(m, 0.05, r); h = tvnoise(m, r, lambda F, x: hump(F, 1700, 13, 13)) * q + 0.25 * tvnoise(m, r, lambda F, x: hump(F, 3100, 20, 14)); h = soft_ends(h, 0.004, 0.012); h = h / np.abs(h).max(); add(y, a, h, 0.55 * (1 - 0.13 * i)); c = knock(0.0003, body([900, 1700, 2600], [0.012, 0.01, 0.008], [1, 0.8, 0.5]), r); c /= np.abs(c).max(); add(y, a, c, 0.8); add(y, a + d, c, 0.7); k, u = T(0.05); add(y, a + d, soft_ends(tvnoise(k, r, lambda F, x: hump(F, 2300, 12, 12)), 0.002, 0.02) * 6, 0.05)
        if beeps: k, u = T(0.10); add(y, a + d + 0.05, tone(np.full(k, 1240.0)) * np.sin(np.pi * u / 0.10) ** 0.5, 0.22 * (1 - 0.13 * i))
    return L.place(y, 0), 0.0


@fx(-13)
def slide(sec, v, r):
    """an old slide projector: the picture falls out, the next one falls in, clack-CLACK, a small fan breath"""
    A, B = PLAST(0.09, 0.07, 0.004), WOOD(0.26, 0.20, 0.006); n, t = T(0.22); w = tvnoise(n, r, lambda F, q: hump(F, 1500, 7, 8)) * np.sin(np.pi * t / 0.22) ** 2; return L.place(one((knock(0.0005, A, r), 0.0, 0.42), (w, 0.02, 0.10), (knock(0.0011, B, r), 0.105, 0.8), (knock(0.0004, A, r), 0.107, 0.7), (knock(0.0005, A, r), 0.150, 0.18)), 0), 0.105


@fx(-23)
def ping(sec, v, r, f=1568.0):
    """a tiny bright bell: something was reached"""
    return L.place(body([f, f * 2.0, f * 2.76, f * 5.4], [1.1, 0.7, 0.35, 0.12], [1, 0.30, 0.22, 0.08], 1.3) * np.minimum(1, np.arange(int(1.3 * SR) + 8) / (0.0015 * SR)), 0), 0.0


@fx(-18)
def ding(sec, v, r):
    """ready: two warm bells, the second a fifth higher"""
    a, b = ping(0, v, r, 988.0)[0][:, 0], ping(0, v, r, 1480.0)[0][:, 0]; return L.place(one((a, 0, 0.7), (b, 0.13, 1.0)), 0), 0.0


@fx(-34, 3.0)
def counter(sec, v, r, a=18.0, b=18.0):
    """days run past: small soft ticks, a a second at the beginning, b at the end (0 = it stops)"""
    n, t = T(sec + 0.1); f = np.interp(t, [0, sec], [a, max(b, 0.01)]) if b > 0 else a * np.clip(1 - t / sec, 0, 1) ** 1.3; k = np.nonzero(np.diff(np.floor(np.cumsum(f) / SR)))[0]; y = np.zeros(n + SR // 5); q = PLAST(0.025, 0.012, 0.002)
    for i in k: x = knock(0.0003, q, r); add(y, i / SR, x / np.abs(x).max(), r.uniform(0.7, 1.0))
    return L.place(y, 0), 0.0


@fx(-27, 3.0)
def rocket(sec, v, r):
    """a rocket far away and heavy: a deep roar that crackles"""
    n, t = T(sec); e = np.interp(t, [0, 0.25 * sec, 0.8 * sec, sec], [0.15, 1, 0.9, 0]); c = np.maximum(slow(n, 0.004, r), 0) ** 3; f = lambda r: tvnoise(n, r, lambda F, q: hump(F, 85, 9, 5.5)) + 0.5 * tvnoise(n, r, lambda F, q: hump(F, 700, 6, 7)) * np.clip(c, 0, 2.5); return bed(f, n, r) * e[:, None], 0.0


@fx(-11)
def jolt(sec, v, r):
    """it hits the ground, everything on it rattles"""
    y = one((np.tanh(2.0 * thump(70, 0.26, r, 0.5)), 0, 0.55), (thump(290, 0.16, r, 0.4), 0, 0.55), (hp(knock(0.0012, WOOD(0.6, 0.4, 0.008), r), 180), 0.002, 0.8)); y = np.r_[y, np.zeros(SR // 3)]; at = 0.03; q = PLAST(0.05, 0.03, 0.002)
    while at < 0.30: x = knock(0.0004, q, r); add(y, at, x / np.abs(x).max(), 0.22 * (1 - at / 0.32) * r.uniform(0.4, 1)); at += r.uniform(0.015, 0.04)
    return L.place(y, 0), 0.0


# ------------------------------------------------------------------------------------------------ driving, ground
@fx(-31, 4.0)
def wheels(sec, v, r, slip=0.0, stop=True, stones=1.0):
    """a small rover drives: six small motors, crumbs under the wheels. slip 0..1: the wheels spin and the motors sing higher. stop: it runs down at the end"""
    n, t = T(sec + 0.15); w = smooth(np.interp(t, [0, min(0.25, 0.3 * sec), sec - (min(0.30, 0.3 * sec) if stop else 0), sec, sec + 0.15], [0.15, 1, 1, 0.1 if stop else 1, 0]), 0.03) * (1 + 0.06 * slow(n, 0.35, r)) * (1 + 0.45 * slip); y = sum(conv(motor(62 * w * r.uniform(0.95, 1.05), r, 10, 1, 95.0, tone=1.4, hiss=0.4), L.n20_case()) for _ in range(3)); y = lp(y, 3000, 1)
    S = L.soil(260 * stones * w * (1 + 0.5 * slow(n, 0.10, r)), r, 0.2, 0.0, 0.5, rub=0.3); return L.place(y / np.abs(y).max(), 0) * 0.55 + S / np.abs(S).max() * (0.55 + 0.4 * slip), 0.0


@fx(-26, 1.5)
def sand_spray(sec, v, r):
    """wheels spin and throw sand against the glass: dense grains, a hiss with many small ticks"""
    n, t = T(sec + 0.3); e = np.interp(t, [0, min(0.12, 0.3 * sec), sec, sec + 0.3], [0, 1, 0.8, 0]) * np.exp(0.4 * slow(n, 0.06, r)); S = L.soil(2600 * e, r, 0.0, 0.0, 0.7, big=2.4, rub=0.9); h = bed(lambda r: tvnoise(n, r, lambda F, q: hump(F, 3600, 7, 8)) * e, n, r); return S / np.abs(S).max() + 0.4 * h / np.abs(h).max(), 0.0


@fx(-24, 1.0)
def soil(sec, v, r, wet=0.5, rate=700.0):
    """crumbs of earth: something scrapes, digs or slides"""
    n, t = T(sec + 0.2); e = np.interp(t, [0, 0.10, 0.8 * sec, sec + 0.2], [0, 1, 0.75, 0]) * np.exp(0.35 * slow(n, 0.08, r)); return L.soil(rate * e, r, wet, 0.0, 0.35), 0.0


@fx(-23, 1.2)
def mud(sec, v, r):
    """wood slides through mud: wet, bubbling, sucking"""
    n, t = T(sec + 0.2); e = np.interp(t, [0, min(0.06, 0.3 * sec), 0.8 * sec, sec, sec + 0.2], [0, 1, 0.7, 0.2, 0]); y = tvnoise(n, r, lambda F, q: hump(F, 330, 8, 8)) * e * np.exp(0.8 * slow(n, 0.05, r)); y /= np.abs(y).max(); k = 0.03
    while k < sec: m, u = T(r.uniform(0.03, 0.10)); f = r.uniform(130, 520); add(y, k, tone(f * (1 + r.uniform(0.3, 1.0) * u / u[-1])) * np.abs(np.sin(np.pi * u / u[-1])) ** 0.7, r.uniform(0.15, 0.6)); k += r.exponential(0.035)
    return L.place(lp(y, 2600), 0), 0.0


# ------------------------------------------------------------------------------------------------ sea
@fx(-27)
def gull(sec, v, r, cries=3):
    """a gull a little way off: a few falling cries, hoarse"""
    y = np.zeros(int((0.42 * cries + 0.6) * SR)); at = 0.02
    for i in range(cries): d = r.uniform(0.22, 0.34); n, t = T(d); u = t / d; f = (1050 + 480 * np.sin(np.pi * np.minimum(u * 1.25, 1)) ** 0.8 - 330 * u) * (1.07 - 0.05 * i) * (1 + 0.012 * np.sin(2 * np.pi * 55 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(g * np.sin(k * ph) for k, g in ((1, 0.6), (2, 1.0), (3, 0.7), (4, 0.4), (5, 0.2))) * (1 + 0.5 * lp(r.standard_normal(n), 300) * 6) * np.sin(np.pi * u) ** 0.6; add(y, at, x, 1 - 0.18 * i); at += d + r.uniform(0.06, 0.13)
    return L.place(lp(y, 4500, 1), 0), 0.0


@fx(-24, 1.0)
def puff(sec, v, r):
    """he blows with full cheeks: breath and flapping lips, no voice"""
    n, t = T(sec + 0.15); e = np.interp(t, [0, 0.10, 0.7 * sec, sec, sec + 0.15], [0, 1, 0.8, 0.1, 0]); f = np.clip(np.sin(2 * np.pi * np.cumsum(23 + 5 * slow(n, 0.1, r)) / SR), 0, 1); return L.place(tvnoise(n, r, lambda F, q: hump(F, 1300, 6, 6)) * e * (0.6 + 0.5 * f), 0), 0.0


@fx(-26, 2.0)
def swing(sec, v, r, a=1.4, b=2.6):
    """the anchor on its rope goes round and round: one whoosh for every turn, a turns a second at first, b at the end"""
    n, t = T(sec); w = np.interp(t, [0, sec], [a, b]); ph = np.cumsum(w) / SR; g = np.clip(0.5 + 0.5 * np.cos(2 * np.pi * ph), 0, 1) ** 2.5; q = t[::256]; G = (w * (0.5 + 0.5 * g) / b)[::256]; x = tvnoise(n, r, lambda F, s: hump(F, 520 * np.interp(s, q, G), 7, 8)) * g * (w / b) ** 1.6; p = 0.6 * np.sin(2 * np.pi * ph); return soft_ends(L.place(x, p), 0.05, 0.03), 0.0


@fx(-19, 0.7)
def whoosh(sec, v, r, up=False):
    """something flies past. The moment is where it is nearest"""
    n, t = T(sec * 1.7); m = 0.95 * sec if up else 0.62 * sec; e = np.exp(-((t - m) / (0.24 * sec)) ** 2 * np.where(t < m, 1.0, 0.8)); q = t[::256]; E = e[::256]; x = tvnoise(n, r, lambda F, s: hump(F, 300 + 950 * np.interp(s, q, E), 7, 7)) * e; return soft_ends(L.place(x, np.clip((t - m) / sec * 1.2, -0.7, 0.7)), 0.02, 0.05), m


@fx(-11)
def splash(sec, v, r):
    """the anchor falls into the sea: a slap, a deep gulp, drops that fall back"""
    n, t = T(1.9); y = one((tvnoise(n, r, lambda F, q: hump(F, 900, 5, 5)) * np.exp(-t / 0.11) * np.minimum(1, t / 0.004), 0, 1.0), (thump(95, 0.22, r, 0.1), 0.01, 0.55), (tvnoise(n, r, lambda F, q: hump(F, 2600, 7, 7)) * np.interp(t, [0, 0.10, 0.35, 1.3, 1.9], [0, 0.4, 1, 0.2, 0]), 0, 0.22)); k, u = T(0.24); add(y, 0.10, tone(glide(k, [(0, 150), (0.24, 420)])) * np.sin(np.pi * u / 0.24), 0.45)
    for i in range(46): m, u = T(r.uniform(0.012, 0.045)); f = r.uniform(700, 3000); add(y, 0.18 + r.gamma(2.2, 0.20), tone(f * (1 + 0.3 * u / u[-1])) * np.exp(-u / (0.3 * u[-1])) * np.minimum(1, u / 0.001), r.uniform(0.03, 0.17))
    return soft_ends(L.place(y[:n], 0), 0.0005, 0.3), 0.0


@fx(-29, 1.2)
def rope_run(sec, v, r, turns=58.0, deep=1.0):
    """a rope runs out over an edge, faster, then slower. turns: loops a second (in slow motion fewer), deep: 0.4 = darker"""
    n, t = T(sec + 0.1); e = np.interp(t, [0, 0.12, 0.6 * sec, sec, sec + 0.1], [0, 1, 0.7, 0.15, 0]); f = turns * e; ph = 2 * np.pi * np.cumsum(f) / SR; return L.place(tvnoise(n, r, lambda F, q: hump(F, 1500 * deep, 7, 8)) * e * (0.55 + 0.45 * np.sin(ph)) * np.exp(0.3 * slow(n, 0.03, r)), 0), 0.0


@fx(-24, 0.8)
def rope_creak(sec, v, r, f=34.0):
    """a rope under load: many little slips, slower and faster, like a dry door"""
    n = int(sec * SR); b = one((WOOD(0.5, 0.12, 0.02), 0, 1.0), (body([420, 730, 1130, 1700], [0.03, 0.025, 0.02, 0.012], [1, 0.9, 0.6, 0.3]), 0, 0.8)); return L.place(creak(sec, r, f * 0.8, f * 1.7, b), 0), 0.0


@fx(-13)
def rope_snap(sec, v, r):
    """a slack rope is suddenly tight: a slap and a short low note that rises"""
    n, t = T(0.6); f = 74 * (1 + 0.5 * (1 - np.exp(-t / 0.05))); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph) / k * np.exp(-t * (4 + 2.8 * k)) for k in range(1, 14)) * np.minimum(1, t / 0.002); h = hp(r.standard_normal(n), 500) * np.exp(-t / 0.007); return L.place(one((x, 0.0, 1.0), (lp(h, 5000), 0, 0.7), (thump(80, 0.14, r, 0.2), 0, 0.5)), 0), 0.0


# ------------------------------------------------------------------------------------------------ inside the helmet
@fx(-10, inside=True)
def plop(sec, v, r):
    """the helmet goes on, like a cork the wrong way round: a round "plop", then the world is small and close"""
    n, t = T(0.20); f = glide(n, [(0, 260), (0.035, 560), (0.20, 640)]); x = tone(f) * np.exp(-t / 0.035) * np.minimum(1, t / 0.004) + 0.35 * tone(2.01 * f) * np.exp(-t / 0.02) * np.minimum(1, t / 0.004); m, u = T(0.35); a = tvnoise(m, r, lambda F, q: hump(F, 700, 7, 9)) * np.exp(-u / 0.06); return L.place(in_helmet(np.r_[one((x, 0.02, 1.0), (thump(120, 0.09, r, 0.2), 0.015, 0.45), (a, 0.05, 0.12)), np.zeros(4800)]), 0), 0.04


@fx(-31, 2.6, True)
def breath(sec, v, r, inn=0.42, hard=0.0, out=True):
    """one breath inside a helmet: in (thin, higher), a moment, out (warm, lower, it rustles on the glass). inn: part of the time that he breathes in; hard 0..1: effort. No voice"""
    n, t = T(sec); a, b = inn * sec, (inn + 0.07) * sec; e1 = np.where(t < a, np.sin(np.pi * np.clip(t / a, 0, 1)) ** 1.2, 0); e2 = np.where(t > b, np.clip((t - b) / (0.10 * sec), 0, 1) * np.exp(-np.maximum(t - b, 0) / (0.26 * sec)), 0) * out
    x = tvnoise(n, r, lambda F, q: hump(F, 1750 + 500 * hard, 9, 9) + 0.5 * hump(F, 620, 12, 12)) * e1 * 0.55; y = tvnoise(n, r, lambda F, q: hump(F, 640 + 250 * hard, 7, 7) + 0.4 * hump(F, 1500, 14, 12)) * e2 * (1 + 0.25 * slow(n, 0.02, r)); return soft_ends(L.place(in_helmet(x + y), 0), 0.03, 0.15), 0.0


@fx(-28, 1.1, True)
def sigh(sec, v, r):
    """a long breath out against the glass"""
    return breath(sec * 1.4, v, r, 0.25)[0], 0.25 * 1.4 * sec


@fx(-24, 0.8, True)
def scratch(sec, v, r, rate=4.2):
    """thick gloves scratch or brush over his helmet: dull, close, rough"""
    n, t = T(sec); g = np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 0.7; return soft_ends(L.place(in_helmet(tvnoise(n, r, lambda F, q: hump(F, 520, 7, 9)) * g * np.exp(0.5 * slow(n, 0.012, r))), 0), 0.02, 0.05), 0.0


@fx(-32, 1.0, True)
def strain(sec, v, r):
    """he pulls and holds his breath: the suit creaks, blood beats low in his ears. Heard through his own body"""
    n, t = T(sec); x = conv(creak(sec, r, 26, 60, body([180, 310, 520, 800], [0.04, 0.03, 0.02, 0.015], [1, 0.8, 0.5, 0.25])), VISOR)[:n]; x = x / np.abs(x).max() * 0.6; k = 0.05
    while k < sec - 0.2: h = thump(48, 0.13, r, 0.05); add(x, k, h / np.abs(h).max(), 0.9); add(x, k + 0.17, h / np.abs(h).max(), 0.5); k += 0.62
    return soft_ends(L.place(lp(x, 1600), 0), 0.05, 0.1), 0.0


@fx(-8, inside=True)
def bonk(sec, v, r):
    """a soft nose on a glass visor, heard from inside: dull, round, a little hollow, no ring"""
    x = L.knock(0.0065, VISOR, r, 0.03); n, t = T(0.30); y = tone(218 + 90 * np.exp(-t / 0.02)) * np.exp(-t / 0.055) * np.minimum(1, t / 0.003); return L.place(lp(one((y, 0, 0.8), (x, 0, 1.0), (np.r_[x, np.zeros(9000)], 0.145, 0.14)), 2400), 0), 0.0


@fx(-27, 2.6, True)
def stars(sec, v, r):
    """little stars turn round his head: tiny bells, high, in a circle from left to right and back"""
    n, _ = T(sec + 0.6); Y = np.zeros((n, 2)); s = np.array([0, 4, 7, 12, 16, 19]); at, i = 0.0, 0
    while at < sec: f = 1175 * 2 ** (s[(i * 5 + i // 6) % 6] / 12); b = body([f, 2.76 * f], [0.5, 0.18], [1, 0.25], 0.55); b *= np.minimum(1, np.arange(len(b)) / 60); add(Y, at, L.place(b, np.sin(2 * np.pi * at / 1.15)), (1 - 0.65 * at / sec) * r.uniform(0.6, 1)); at += 0.115 * r.uniform(0.92, 1.08); i += 1
    return soft_ends(Y, 0.001, 0.4), 0.0


@fx(-7, inside=True)
def whack(sec, v, r):
    """the last joke: an iron anchor meets a helmet. Heard from inside: a heavy knock, the bowl rings for a moment, then somebody pulled the plug"""
    x = L.knock(0.0022, VISOR, r, 0.1); n, t = T(0.5); y = tone(66 + 95 * np.exp(-t / 0.028)) * np.exp(-t / 0.10) * np.minimum(1, t / 0.0015); i = body([318, 846, 1507, 2290], [0.30, 0.22, 0.15, 0.09], [1, 0.7, 0.4, 0.2]); i *= np.minimum(1, np.arange(len(i)) / 40); return L.place(lp(one((np.tanh(3.0 * y) * np.exp(-t / 0.15), 0, 0.6), (hp(x, 180), 0, 0.9), (tone(265 + 120 * np.exp(-t / 0.015)) * np.exp(-t / 0.06) * np.minimum(1, t / 0.0015), 0, 0.7), (i, 0.001, 0.6)), 4200), 0), 0.0


# ------------------------------------------------------------------------------------------------ the machine
@fx(-10)
def click(sec, v, r, size=2):
    """a part snaps home like a magnet. size 1: small and bright, 2: middle, 3: large with a low knock under it"""
    A = {1: (0.040, 0.025, 0.004), 2: (0.090, 0.050, 0.006), 3: (0.170, 0.100, 0.008)}[size]; B = {1: PLAST(0.14, 0.05, 0.003, 18), 2: WOOD(0.16, 0.11, 0.007), 3: WOOD(0.26, 0.22, 0.010, 24)}[size]; y, t0 = L.click(A, "PPA-CF", B, r, hard=1.25, loose=0.02); y /= np.abs(y).max(); low, t = T(0.16); k = tone({1: 330, 2: 190, 3: 98}[size] * (1 + 0.6 * np.exp(-t / 0.010))) * np.exp(-t / {1: 0.014, 2: 0.026, 3: 0.050}[size]) * np.minimum(1, t / 0.0015); add(y, t0, k, {1: 0.35, 2: 0.55, 3: 0.95}[size]); return L.place(y, 0), t0


@fx(-12)
def snap(sec, v, r):
    """a steel letter locks into its place: short and dry, all of it above the bass and gone after a twentieth of a second, so that the beat of the song stays free"""
    n, t = T(0.07); a = hp(r.standard_normal(n), 2600) * np.exp(-t / 0.0045); b = hp(lp(r.standard_normal(n), 2600), 750) * np.exp(-t / 0.010); c = tone(1850 * (1 + 0.5 * np.exp(-t / 0.003))) * np.exp(-t / 0.007)
    y = hp(one((a, 0, 1.0), (b, 0, 0.55), (c, 0, 0.45)), 600); return soft_ends(wide(y, y), 0.0002, 0.02), 0.0


@fx(-16)
def crunch(sec, v, r):
    """the letters bite into the ground: grit and small stones only, no boom; the hit itself is the drop of the song"""
    n, t = T(0.42)
    def side(r): g = hp(r.standard_normal(n), 900) * (r.uniform(0, 1, n) ** 6) * np.exp(-t / 0.085); return hp(lp(one((g, 0, 1.0), (hp(r.standard_normal(n), 1500) * np.exp(-t / 0.022), 0, 0.5)), 9000), 500)
    return soft_ends(bed(side, n, r), 0.0004, 0.15), 0.0


@fx(-6)
def thunk(sec, v, r):
    """the whole machine lands on the rover: heavy and low, then the wheels rattle and come to rest"""
    n, t = T(0.7); y = tone(43 + 52 * np.exp(-t / 0.035)) * np.exp(-t / 0.15) * np.minimum(1, t / 0.002); y = one((np.tanh(3.0 * y) * np.exp(-t / 0.20), 0, 0.55), (hp(knock(0.0012, WOOD(0.42, 0.30, 0.012, 26), r), 150), 0, 0.75), (tone(228 + 90 * np.exp(-t / 0.02)) * np.exp(-t / 0.075) * np.minimum(1, t / 0.002), 0, 0.75), (knock(0.0006, WOOD(0.24, 0.22, 0.008), r), 0.004, 0.6)); y = np.r_[y, np.zeros(SR)]; q = [PLAST(0.09, 0.05, 0.004), PLAST(0.05, 0.04, 0.003), WOOD(0.12, 0.12, 0.03)]; Y = L.place(y, 0); at, g = 0.16, 0.34
    for hop, h in ((0.31, 0.42), (0.40, 0.26), (0.45, 0.14)): x = one((thump(70, 0.14, r, 0.3), 0, 1), (knock(0.002, q[2], r), 0, 0.7)); add(Y, hop, L.place(x, r.uniform(-0.4, 0.4)), h)
    while at < 0.95: x = knock(0.0005, q[int(r.integers(0, 2))], r); add(Y, at, L.place(x / np.abs(x).max(), r.uniform(-0.7, 0.7)), g * r.uniform(0.3, 1) * np.exp(-(at - 0.16) / 0.30)); at += r.uniform(0.020, 0.055)
    return soft_ends(Y, 0.0003, 0.2), 0.0


@fx(-27, 4.0)
def crank(sec, v, r, teeth=24):
    """the springs are pulled back tooth by tooth: a motor that has to work harder and harder, and a click for every tooth, each a little higher"""
    n, t = T(sec + 0.2); on = np.interp(t, [0, 0.08, sec, sec + 0.05], [0, 1, 1, 0]); u = np.clip(t / sec, 0, 1); y = conv(motor(on * (52 - 14 * u), r, 12, 1, 40.0, tone=1.2, hiss=0.5), L.wiper_case()); y = y / np.abs(y).max() * 0.40; q = one((PLAST(0.045, 0.045, 0.020, 8), 0, 1), (WOOD(0.254, 0.227, 0.009), 0, 0.7))
    for i in range(teeth): x = knock(0.0005, q, r); add(y, (i + 0.8) * sec / teeth, L.resample(x, 1.12 - 0.24 * i / teeth) / np.abs(x).max(), 0.45 + 0.5 * i / teeth)
    return L.place(y, 0), 0.0


@fx(-25, 1.2)
def spring_creak(sec, v, r):
    """long springs under load: they groan and hum a little higher the longer they get"""
    n, t = T(sec); f = np.linspace(105, 190, n) * (1 + 0.01 * slow(n, 0.05, r)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph * (1 + 0.004 * k)) / k ** 0.7 for k in range(1, 9)) * np.maximum(0.4 + 0.5 * slow(n, 0.06, r), 0); b = one((WOOD(0.254, 0.227, 0.009), 0, 1.0), (body([610, 1120, 1690], [0.05, 0.04, 0.03], [1, 0.7, 0.4]), 0, 0.6)); c = creak(sec, r, 30, 85, b); return soft_ends(L.place(x / np.abs(x).max() * 0.30 + c / np.abs(c).max(), 0), 0.05, 0.1), 0.0


@fx(-5)
def twang(sec, v, r, slow_=1.7):
    """the hook lets go: crack, three springs shoot together (their waves slide down in pitch), the sled meets the rubber"""
    z = slow_ / 1.7; y = np.zeros(int(1.8 * z * SR)); add(y, 0, L.peak(knock(0.0004, WOOD(0.42, 0.10, 0.010, 24), r, 0.4), 0), 0.75)
    for d in (0.0, 0.009, 0.016): add(y, d, L.peak(hp(L.coil(1.6, r, t60=0.95 * slow_ / 1.7, pitch=(1 + r.uniform(-0.02, 0.02)) / slow_, bright=1.9), 260, 3), 0), 0.75)
    n, t = T(1.3 * z); f = 172 / z ** 0.5 * (1 + 0.30 * np.exp(-t / 0.05)) * (1 + 0.035 * np.exp(-t / 0.35) * np.sin(2 * np.pi * 15 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; b = sum(np.sin(k * ph + 0.7 * k) / k ** 0.55 * np.exp(-t * 6.91 / (1.15 * z ** 1.5 / (1 + 0.10 * k))) for k in range(1, 15)) * np.minimum(1, t / 0.002); add(y, 0.004, L.peak(b, 0), 0.62)          # and the pulled steel swings on, like a ruler on the edge of a table
    add(y, 0.055, L.peak(thump(105, 0.14, r, 0.2), 0), 0.40); add(y, 0.055, L.peak(knock(0.0030, WOOD(0.42, 0.10, 0.010, 24), r), 0), 0.55); return soft_ends(L.place(y, 0), 0.0002, 0.3), 0.0


@fx(-29, 2.0)
def flight(sec, v, r, a=1.0, b=0.7):
    """air round the flying dart and the line that flutters behind it. a, b: speed at the beginning and end (1 = as it leaves the rail)"""
    n, t = T(sec); s = 7.2 * np.interp(t, [0, 0.06 * sec, sec], [0.5 * a, a, b]); x = L.rush(s, r, 470.0); y = L.rush(s, r, 470.0); f = np.clip(np.sin(2 * np.pi * np.cumsum(11 + 2 * slow(n, 0.4, r)) / SR), 0, 1) ** 1.5; q = tvnoise(n, r, lambda F, u: hump(F, 1900, 8, 9)) * f * 0.10; return soft_ends(wide(x + q, 0.6 * x + 0.6 * y + q), 0.03, 0.08), 0.0


@fx(-10)
def flop(sec, v, r, hops=((0.23, 0.32), (0.35, 0.12))):
    """a quarter kilo falls on grass: soft body, blades that rustle, small hops after it (second, strength)"""
    n, t = T(0.5); g = tvnoise(n, r, lambda F, q: hump(F, 2700, 7, 7)) * np.exp(-t / 0.07) * np.minimum(1, t / 0.003); h = one((thump(104, 0.15, r, 0.5), 0, 1.0), (knock(0.0022, PLAST(0.141, 0.052, 0.003, 20, 0.12), r), 0, 0.35), (g, 0, 0.6)); return L.place(one((h, 0, 1.0), *((h, t_, g_) for t_, g_ in hops)), 0), 0.0


@fx(-15)
def tap_ground(sec, v, r):
    """a small part touches the earth"""
    return L.place(one((thump(125, 0.09, r, 0.5), 0, 1.0), (L.soil(1500 * np.exp(-np.arange(9600) / 1800.0), r, 0.5).mean(1), 0, 0.5)), 0), 0.0


@fx(-26, 1.0)
def legwhirr(sec, v, r):
    """the leg swings out: a small servo, strong for its size, pitch sinks when it has to push"""
    n, t = T(sec + 0.12); w = np.interp(t, [0, min(0.07, 0.3 * sec), 0.4 * sec, 0.6 * sec, sec, sec + 0.12], [0, 1, 1, 0.72, 0.95, 0]); y = conv(motor(150 * w, r, 6, 1, 100.0, tone=2.0, hiss=0.5), L.n20_case()); h = tone(410 * w * (1 + 0.01 * slow(n, 0.03, r))) * w; return L.place(one((y, 0, 1.0), (h + 0.5 * tone(820 * w) * w, 0, 0.30), (knock(0.0006, PLAST(0.08, 0.02, 0.004), r), sec, 0.5)), 0), 0.0


@fx(-27, 5.0)
def drill(sec, v, r, bite=(0.15, 1.0), back=False, wet=0.6, down=0.0):
    """two small gear motors turn drills in earth. bite: how hard they work at the beginning and end (0: free in the air, 1: deep). back: they unscrew, lighter, higher. down: in the last seconds they get slower and stop"""
    n, t = T(sec + 0.25); on = np.interp(t, [0, min(0.12, 0.3 * sec), sec - down, sec, sec + 0.18], [0, 1, 1, 0.12 if down else 1, 0]); b = np.interp(t, [0, sec], bite) * on; w = 100 * on * (1 - 0.35 * b) * (1.12 if back else 1.0); g = np.exp(0.35 * slow(n, 0.11, r)); Y = np.zeros((n, 2))
    for p, d in ((-0.35, 0.985), (0.35, 1.02)): q = conv(motor(w * d * (1 - 0.05 * b * g), r, 6, 1, 95.0, tone=1.4, hiss=0.5), L.n20_case()); Y += L.place(q / np.abs(q).max(), p) * 0.42
    turn = 1 + 0.45 * np.sin(2 * np.pi * np.cumsum(1.7 * on * (1 - 0.35 * b)) / SR); S = L.soil((60 + 700 * b) * on * g * turn, r, wet, 0.0, 0.35, big=2.0, rub=0.5); k = tvnoise(n, r, lambda F, q: hump(F, 230, 9, 9)) * b * g * turn; k /= np.abs(k).max() + 1e-9; return Y + S / np.abs(S).max() * 0.85 * (0.6 if back else 1) + L.place(k, 0) * 0.35, 0.0


@fx(-19)
def tug(sec, v, r):
    """the line pulls once, gently: it hums for a moment, the ground gives a little"""
    n, t = T(0.42); f = np.interp(t, [0, 0.05, 0.42], [96, 142, 104]); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph + k) / k ** 0.9 * np.exp(-t * (5 + 2.2 * k)) for k in range(1, 10)) * np.minimum(1, t / 0.012); return L.place(one((x, 0, 1.0), (thump(82, 0.12, r, 0.6), 0.02, 0.6)), 0), 0.02


@fx(-31, 4.0)
def winch(sec, v, r, load=0.5, stop=True):
    """the motor of the launcher winds up the line: a worm gear that growls, gear teeth, the line creeps onto the drum. load 0..1: lower and rougher"""
    n, t = T(sec + 0.15); on = smooth(np.interp(t, [0, 0.10, sec, sec + (0.08 if stop else 0.15)], [0, 1, 1, 0]), 0.015); w = on * (50 - 14 * load) * (1 + 0.02 * slow(n, 0.4, r)); y = conv(motor(w, r, 12, 1, 40.0, tone=1.1, hiss=0.6), L.wiper_case()); a = 360 * np.cumsum(w / 9.0) / SR; m = L.mesh(L.teeth(a, 16, 0.4 + 0.6 * load, r, ref=60.0), WOOD(0.115, 0.115, 0.012), r, 0.0004); l = tvnoise(n, r, lambda F, q: hump(F, 1500, 8, 9)) * on * (1 + 0.4 * np.sin(2 * np.pi * np.cumsum(w / 45.0) / SR)); return L.place(one((y, 0, 1.0), (m, 0, 0.45), (l, 0, 0.10)), 0), 0.0


@fx(-24)
def tap(sec, v, r):
    """a finger on a glass screen, and the soft answer of the screen"""
    k, u = T(0.09); return L.place(one((knock(0.0035, body([240, 420, 700], [0.03, 0.025, 0.02], [1, 0.8, 0.4]), r), 0, 0.8), (tone(np.full(k, 1318.0)) * np.sin(np.pi * u / 0.09) ** 0.7, 0.03, 0.35)), 0), 0.0


@fx(-25)
def row(sec, v, r, good=True):
    """one strip of ground is checked on the screen: a small high tick, or a low double one where a stone lies"""
    k, u = T(0.05); x = tone(np.full(k, 1568.0 if good else 415.0)) * np.exp(-u / (0.010 if good else 0.016)) * np.minimum(1, u / 0.0015); return L.place(x if good else one((x, 0, 1.0), (x, 0.045, 0.7)), 0), 0.0


@fx(-31, 1.2)
def line(sec, v, r, up=True):
    """a thin line grows on the screen: small ticks that climb"""
    y = np.zeros(int((sec + 0.2) * SR)); m = max(3, int(sec / 0.075)); k, u = T(0.045)
    for i in range(m): f = 620 * 2 ** ((i if up else m - i) / m * 1.0); add(y, i * sec / m, tone(np.full(k, f)) * np.exp(-u / 0.012) * np.minimum(1, u / 0.002))
    return L.place(y, 0), 0.0


@fx(-32, 3.0)
def dots(sec, v, r, a=4.0, b=16.0, map=False):
    """points appear on a map: soft drops, more and more, everywhere. map: exactly the points of flight_map.json (the cue stands at 4.045 s, the first of them)"""
    Y = np.zeros((int((sec + 0.3) * SR), 2)); at = 0.03; s = np.array([0, 2, 4, 7, 9, 12, 14, 16])
    if map:
        import json, os
        S = sorted(p["s"] for p in json.load(open(os.path.join(I.HERE, "flight_map.json")))["points"]); S = [q - S[0] for q in S]; last = -1.0
        for q in S:
            if q - last < 0.045: continue                                                       # what comes closer together is heard as one
            last = q; k, u = T(0.07); f = 1047 * 2 ** (r.choice(s) / 12); add(Y, q, L.place(tone(f * (1 + 0.10 * u / 0.07)) * np.exp(-u / 0.016) * np.minimum(1, u / 0.002), r.uniform(-0.8, 0.8)), r.uniform(0.5, 1))
        return Y, 0.0
    while at < sec: k, u = T(0.07); f = 1047 * 2 ** (r.choice(s) / 12); add(Y, at, L.place(tone(f * (1 + 0.10 * u / 0.07)) * np.exp(-u / 0.016) * np.minimum(1, u / 0.002), r.uniform(-0.8, 0.8)), r.uniform(0.4, 1)); at += r.uniform(0.6, 1.4) / np.interp(at, [0, sec], [a, b])
    return Y, 0.0


# ------------------------------------------------------------------------------------------------ Mars, the Martian, change
@fx(-23, 2.0)
def morph(sec, v, r):
    """one world turns into another: a wave rolls from left to right, a chord of glass bends into another one"""
    n, t = T(sec + 0.5); u = np.clip(t / sec, 0, 1); e = np.sin(np.pi * np.minimum(t / (sec + 0.5), 1)) ** 1.5; q = t[::256]; U = u[::256]; x = tvnoise(n, r, lambda F, s: hump(F, 220 * 2 ** (3.2 * np.sin(np.pi * np.interp(s, q, U)) ** 1.3), 7, 9)) * e; g = np.zeros(n)
    for a, b in ((294, 262), (440, 466), (587, 622), (880, 784)): g += tone(np.exp(np.interp(u, [0.25, 0.75], np.log([a, b]))) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))) * (440 / a) ** 0.5
    return L.place(x / np.abs(x).max() + 0.35 * g / np.abs(g).max() * e, np.interp(u, [0, 1], [-0.9, 0.9])), 0.0


@fx(-18)
def squeak(sec, v, r, mood="oh"):
    """the little Martian: oh = surprised (up), eek = frightened (high, trembling), hello = two friendly notes, hm = asks. No words"""
    P = dict(oh=[(0, 520), (0.05, 700), (0.16, 1250), (0.21, 1180)], eek=[(0, 1100), (0.04, 1700), (0.26, 1900), (0.32, 1500)], hello=[(0, 640), (0.10, 960), (0.15, 900), (0.19, 700), (0.23, 760), (0.33, 1230), (0.42, 1100)], hm=[(0, 520), (0.10, 480), (0.24, 760), (0.27, 750)])[mood]; d = P[-1][0]; n, t = T(d); f = glide(n, P) * (1 + (0.05 if mood == "eek" else 0.012) * np.sin(2 * np.pi * (28 if mood == "eek" else 7) * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph + 0.9 * np.sin(ph) * np.exp(-t / 0.2)) + 0.30 * np.sin(2 * ph + 0.5) + 0.10 * np.sin(3 * ph); e = np.interp(t, [0, 0.018, 0.8 * d, d], [0, 1, 0.85, 0])
    if mood == "hello": e = e * (1 - 0.95 * np.exp(-((t - 0.205) / 0.018) ** 2))
    return L.place(np.r_[x * e, np.zeros(480)], 0), 0.0


@fx(-19, 1.2)
def steps(sec, v, r, a=7.0, b=11.0, away=0.6):
    """small bare feet run through sand: pat pat pat, faster (a to b steps a second), away 0..1: softer and softer"""
    y = np.zeros(int((sec + 0.2) * SR)); at, i = 0.0, 0
    while at < sec: x = one((thump(215 + 40 * (i % 2), 0.05, r, 0.6), 0, 1.0), (L.soil(1200 * np.exp(-np.arange(3600) / 700.0), r, 0.1).mean(1), 0, 0.5)); add(y, at, x, r.uniform(0.8, 1.0) * (1 - away * at / sec)); at += r.uniform(0.93, 1.07) / np.interp(at, [0, sec], [a, b]); i += 1
    return L.place(y, 0), 0.0


@fx(-24, 0.45)
def wipe(sec, v, r, up=True):
    """a cloth on dusty glass: rub and a squeak"""
    n, t = T(sec); e = np.sin(np.pi * t / sec); f = glide(n, [(0, 900), (sec * 0.6, 1500), (sec, 1250)] if up else [(0, 1350), (sec, 820)]) * (1 + 0.03 * slow(n, 0.012, r)); g = np.clip(0.3 + 0.8 * slow(n, 0.05, r), 0, 1) * e ** 2; x = tone(f) + 0.45 * tone(2 * f) + 0.2 * tone(3 * f); c = tvnoise(n, r, lambda F, q: hump(F, 1500, 7, 8)) * e; return soft_ends(L.place(0.45 * smooth(g, 0.004) * x + c / np.abs(c).max() * 0.8, np.linspace(-0.4, 0.4, n) * (1 if up else -1)), 0.01, 0.02), 0.0


# ------------------------------------------------------------------------------------------------ asked for by the finished pictures
@fx(-29, 0.6, True)
def huff(sec, v, r, out=True, hard=0.3):
    """half a breath inside the helmet: out (puffing, working) or in (gasping)"""
    n, t = T(sec); e = np.minimum(1, t / (0.12 * sec)) * np.exp(-np.maximum(t - 0.12 * sec, 0) / (0.36 * sec)) if out else np.sin(np.pi * t / sec) ** 1.1 * (0.5 + 0.5 * t / sec); c = 600 + 330 * hard if out else 1700 + 500 * hard; return soft_ends(L.place(in_helmet(tvnoise(n, r, lambda F, q: hump(F, c, 7, 7) + 0.35 * hump(F, 2.3 * c, 13, 12)) * e * (1 + 0.2 * slow(n, 0.02, r))), 0), 0.004, 0.25 * sec), 0.0


@fx(-22, 0.35, True)
def grunt(sec, v, r, mood="hng"):
    """his throat behind closed lips, heard through helmet and bones. No words. hng = effort, shout = with everything, oh = tiny surprise, groan = getting up"""
    P = dict(hng=[(0, 118), (0.3, 142), (1, 96)], shout=[(0, 150), (0.45, 232), (1, 205)], oh=[(0, 235), (0.3, 262), (1, 178)], groan=[(0, 98), (0.35, 128), (0.7, 112), (1, 82)])[mood]; F1, F2 = dict(hng=(330, 1050), shout=(620, 1180), oh=(450, 830), groan=(400, 980))[mood]
    n, t = T(sec); f = np.interp(t / sec, *zip(*P)) * (1 + 0.012 * slow(n, 0.02, r) + 0.02 * slow(n, 0.09, r)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(n)
    for k in range(1, 26): q = k * f; x += np.sin(k * ph + 0.3 * k) / k ** 0.9 * (np.exp(-((q - F1) / 130) ** 2) + 0.5 * np.exp(-((q - F2) / 190) ** 2) + 0.16 * np.exp(-((q - 2500) / 420) ** 2) + 0.10)
    e = np.minimum(1, t / min(0.035, 0.2 * sec)) * np.minimum(1, (sec - t) / (0.04 if mood == "shout" else 0.4 * sec)); a = tvnoise(n, r, lambda F, q: hump(F, F2, 8, 8)); return L.place(in_helmet((x / np.abs(x).max() + 0.22 * a / np.abs(a).max()) * np.clip(e, 0, 1) ** 1.2), 0), 0.0


@fx(-17, inside=True)
def pat(sec, v, r):
    """a glove pats the suit: dull and close, felt more than heard"""
    n, t = T(0.12); return L.place(in_helmet(one((thump(170, 0.07, r, 0.3), 0, 1.0), (tvnoise(n, r, lambda F, q: hump(F, 700, 8, 8)) * np.exp(-t / 0.016) * np.minimum(1, t / 0.002), 0, 0.7))), 0), 0.0


@fx(-16, inside=True)
def land(sec, v, r):
    """he comes down on the ground: through his legs into the helmet, no air outside"""
    x = lp(one((thump(92, 0.18, r, 0.2), 0, 0.7), (tone(np.full(int(0.2 * SR), 215.0)) * np.exp(-np.arange(int(0.2 * SR)) / (0.035 * SR)), 0, 0.6), (L.knock(0.004, VISOR, r), 0.012, 0.35)), 1500); return L.place(x * np.minimum(1, np.arange(len(x)) / 120), 0), 0.0


@fx(-25, 0.6)
def inhale(sec, v, r):
    """breath in through the mouth, outdoors"""
    n, t = T(sec); u = t / sec; return L.place(tvnoise(n, r, lambda F, q: hump(F, 1500 + 900 * np.minimum(q / sec, 1), 9, 9)) * np.sin(np.pi * np.minimum(u, 1)) ** 0.9 * (0.4 + 0.6 * u), 0), 0.0


@fx(-24, 0.5)
def pant(sec, v, r, times=3):
    """out of breath: short puffs"""
    n, t = T(sec); p = t / sec * times; return L.place(tvnoise(n, r, lambda F, q: hump(F, 1250, 7, 8)) * np.abs(np.sin(np.pi * p)) ** 1.4 * np.where(p.astype(int) % 2, 0.75, 1.0), 0), 0.0


@fx(-21, 0.5)
def flutter(sec, v, r):
    """a small sail flaps in a puff of air: heavy cloth, about 13 beats a second"""
    n, t = T(sec + 0.1); ph = np.cumsum(13 + 3 * slow(n, 0.1, r)) / SR; g = np.exp(-(ph % 1) / 0.22); e = np.interp(t, [0, 0.2 * sec, 0.7 * sec, sec + 0.1], [0, 1, 0.8, 0]); return L.place((tvnoise(n, r, lambda F, q: hump(F, 520, 6, 7)) * g + 0.4 * tone(np.full(n, 120.0)) * g) * smooth(e, 0.005), 0), 0.0


@fx(-15)
def cloth(sec, v, r):
    """cloth, straw or a rag falls against something: soft flop"""
    n, t = T(0.22); return L.place(one((tvnoise(n, r, lambda F, q: hump(F, 800, 6, 7)) * np.exp(-t / 0.035) * np.minimum(1, t / 0.004), 0, 1.0), (thump(210, 0.08, r, 0.3), 0, 0.6)), 0), 0.0


@fx(-19, 0.9)
def jet(sec, v, r):
    """a column of water rises and falls back in drops"""
    n, t = T(sec + 0.4); e = np.interp(t, [0, 0.25 * sec, sec, sec + 0.4], [0, 1, 0.45, 0]); y = tvnoise(n, r, lambda F, q: hump(F, 1700, 6, 6)) * e; y /= np.abs(y).max()
    for i in range(int(60 * sec)): m, u = T(r.uniform(0.012, 0.05)); f = r.uniform(600, 2600); add(y, r.uniform(0.15, 1) * sec, tone(f * (1 + 0.3 * u / u[-1])) * np.exp(-u / (0.3 * u[-1])) * np.minimum(1, u / 0.001), r.uniform(0.05, 0.35))
    return L.place(y, 0), 0.0


@fx(-28, 0.4)
def buzz(sec, v, r):
    """a small camera wakes up or loses the picture: electric noise with a hum"""
    n, t = T(sec); g = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 100 * t)); return soft_ends(L.place(tvnoise(n, r, lambda F, q: hump(F, 2400, 9, 9)) * smooth(g, 0.0006) * (1 + 0.4 * slow(n, 0.015, r)), 0), 0.003, 0.02), 0.0


@fx(-16)
def nudge(sec, v, r):
    """six wheels push once with all they have, and it moves by three centimetres: a short groan of the motors, grit, a small jerk"""
    n, t = T(0.2); e = np.minimum(1, t / 0.02) * np.minimum(1, (0.2 - t) / 0.06); m = conv(motor(90 * e, r, 10, 1, 95.0, tone=1.8, hiss=0.4), L.n20_case()); S = L.soil(1500 * e, r, 0.1).mean(1); return L.place(one((m, 0, 0.6), (S, 0, 0.7), (thump(125, 0.10, r, 0.4), 0.0, 0.6)), 0), 0.0


@fx(-18)
def table(sec, v, r):
    """something small and hard is put on a table, or a fingertip taps on it"""
    return L.place(one((knock(0.0009, WOOD(0.22, 0.16, 0.018, 24), r), 0, 1.0), (knock(0.0004, WOOD(0.12, 0.03, 0.004), r), 0, 0.4)), 0), 0.0


@fx(-19, 1.5)
def slab(sec, v, r):
    """a slice of ground sinks away: low rumble and crumbs"""
    n, t = T(sec + 0.2); e = np.interp(t, [0, 0.15 * sec, 0.85 * sec, sec, sec + 0.2], [0, 1, 0.9, 0.3, 0]); a = tvnoise(n, r, lambda F, q: hump(F, 170, 8, 7)) * e * np.exp(0.3 * slow(n, 0.05, r)); S = L.soil(900 * e, r, 0.6); return L.place(a / np.abs(a).max(), 0) + 0.5 * S / np.abs(S).max(), 0.0


# ------------------------------------------------------------------------------------------------ second version of the film
@fx(-21, 1.0, True)
def man(sec, v, r, say="hm", helmet=False, long=None, **k):
    """his voice (audio_voice.py): say = which sound. On the Moon it always comes from inside his helmet"""
    import audio_voice as V
    if long: k["sec"] = long
    x = V.VOICE[say](r, **k); x = (light_helmet if say in ("real", "whistle", "whistle_ok") else in_helmet)(np.r_[x, np.zeros(1500)]) if helmet else x
    if say == "hum": e = np.sqrt(np.maximum(smooth(x ** 2, 0.09), 1e-12)); m = np.median(e[e > 0.2 * e.max()]); x = x * (m / np.maximum(e, 0.3 * m)) ** 0.85          # the bowl swallows some notes and lifts others by 10 dB; a tune needs them all
    return L.place(x, 0), 0.0


@fx(-4, inside=True)
def blow(sec, v, r):
    """the hardest blow of the film: glass and iron, a deep thump, and a low boom that stays. Put 40 ms of silence before it"""
    n, t = T(1.5); a = np.tanh(3.5 * tone(52 + 120 * np.exp(-t / 0.022)) * np.exp(-t / 0.16)); b = tone(38 + 8 * np.exp(-t / 0.3)) * np.exp(-t / 0.50) * np.minimum(1, t / 0.05); c = tone(235 + 160 * np.exp(-t / 0.012)) * np.exp(-t / 0.17); d = L.knock(0.0011, VISOR, r, 0.2); e = lp(r.standard_normal(n), 2600) * np.exp(-t / 0.085); f = body([412, 1030, 1790, 2680], [0.35, 0.25, 0.16, 0.10], [1, 0.8, 0.5, 0.3]); f *= np.minimum(1, np.arange(len(f)) / 30)
    y = one((a, 0, 0.60), (c, 0, 0.95), (hp(d, 200), 0, 0.9), (e, 0, 0.75), (f, 0.001, 0.40), (b, 0.03, 0.38)); y = np.tanh(5.0 * y / np.abs(y).max()) ; return L.place(y, 0), 0.0                    # pressed together: loud for longer, not only for a moment


@fx(-50, 4.0, True)
def faint(sec, v, r):
    """almost nothing: a very low hum that comes and goes. Only so that nobody thinks the sound broke"""
    n, t = T(sec); return bed(lambda r: L.noise(n, r, [(30, -40), (70, -6), (130, 0), (260, -6), (600, -20), (2000, -44), (9000, -70)]) * np.exp(0.35 * slow(n, 1.6, r)), n, r), 0.0


@fx(-19, inside=True)
def bell(sec, v, r):
    """one small dry bell, like the one on a hotel desk. A joke for us, not a sound of the Moon"""
    f = 1865.0; return L.place(body([f, f * 1.505, f * 2.44, f * 3.9], [0.55, 0.30, 0.16, 0.08], [1, 0.45, 0.35, 0.2], 0.7), 0), 0.0


@fx(-20, 0.7)
def brake(sec, v, r):
    """time is slowed down: every note sinks, like a record that somebody holds"""
    n, t = T(sec); u = t / sec; f = 190 * 2 ** (-2.1 * u ** 0.7); y = tone(f) + 0.6 * tone(1.5 * f) + 0.4 * tone(2.02 * f) + 0.25 * tone(3.0 * f); x = tvnoise(n, r, lambda F, q: hump(F, 1600 * 2 ** (-3.0 * np.minimum(q / sec, 1) ** 0.7), 8, 9)); return soft_ends(L.place(0.45 * y + x, 0) * (np.exp(-u * 1.2))[:, None], 0.02, 0.25), 0.0


@fx(-12, inside=True)
def past(sec, v, r):
    """we are the camera: he and the anchor rush past us, a dull whoosh, and we get a bump. The bump is the moment"""
    X, m = whoosh(0.42, v, r); x = lp(X.mean(1), 520, 3); b = one((thump(96, 0.22, r, 0.3), 0, 1.0), (tone(np.full(9600, 235.0)) * np.exp(-np.arange(9600) / 2200.0), 0, 0.6)); return L.place(one((x, 0, 0.55), (b, m, 1.0)), 0), m


@fx(-24, 1.8, True)
def rise(sec, v, r):
    """something comes: a low tone swells and climbs until it breaks off"""
    n, t = T(sec); u = t / sec; f = 55 * 2 ** (1.3 * u ** 1.6); y = sum(tone(f * k * m, 1 / k ** 0.8) for k in (1, 2, 3, 4, 6) for m in (1.0, 1.006)); x = tvnoise(n, r, lambda F, q: hump(F, 180 * 2 ** (3.0 * np.minimum(q / sec, 1) ** 1.6), 9, 9)); return soft_ends(L.place((y / 6 + 1.2 * x) * u ** 2.2, 0), 0.02, 0.006), 0.0


@fx(-15)
def pulse(sec, v, r, f=98.0, way=1.1):
    """the rope is plucked at the rover, one wave runs along it for `way` seconds, its hum climbs; when it arrives the dart is held back with a small jerk"""
    n, t = T(way + 0.7); u = np.minimum(t / way, 1); q = f * (1 + 0.6 * u ** 1.5) * (1 + 0.02 * np.sin(2 * np.pi * 21 * t) * np.exp(-t / 0.3)); ph = 2 * np.pi * np.cumsum(q) / SR; e = (0.30 + 0.70 * np.exp(-t / 0.22)) * np.where(t < way, 1, np.exp(-(t - way) / 0.05)); x = sum(np.sin(k * ph + 0.6 * k) / k ** 0.75 * np.exp(-t * 0.35 * k) for k in range(1, 15)) * np.minimum(1, t / 0.003) * e; w = tvnoise(n, r, lambda F, s: hump(F, 500 + 1500 * np.minimum(s / way, 1), 10, 10)) * u ** 1.5 * np.where(t < way, 1, np.exp(-(t - way) / 0.04))
    h, a = T(0.55); ph = 2 * np.pi * np.cumsum(1.6 * f * (1 + 0.35 * np.exp(-a / 0.05))) / SR; y = sum(np.sin(k * ph) / k ** 0.65 * np.exp(-a * (5 + 1.6 * k)) for k in range(1, 13)) * np.minimum(1, a / 0.002); return L.place(one((x, 0, 0.85), (w, 0, 0.22), (thump(120, 0.10, r, 0.2), 0, 0.25), (y, way, 1.0), (thump(150, 0.12, r, 0.3), way, 0.45)), np.interp(np.arange(max(n, int(way * SR) + h)) / SR, [0, way], [-0.7, 0.6])), 0.0


@fx(-27, 2.5)
def sweep(sec, v, r):
    """a soft line of light runs over the ground from near to far"""
    n, t = T(sec); u = t / sec; f = 330 * 2 ** (1.6 * u); y = tone(f) + 0.5 * tone(1.5 * f) + 0.3 * tone(2.01 * f); y *= 0.8 + 0.2 * np.sin(2 * np.pi * 8 * t); x = tvnoise(n, r, lambda F, q: hump(F, 900 * 2 ** (2 * np.minimum(q / sec, 1)), 13, 13)); return soft_ends(L.place(y + 1.5 * x, np.linspace(-0.3, 0.3, n)), 0.12, 0.25), 0.0


@fx(-32, 2.5)
def fields(sec, v, r, a=10.0, b=30.0, bad=0.25):
    """the ground is divided into fields, every one gets its colour with a tiny click: high = good, low = bad"""
    Y = np.zeros((int((sec + 0.2) * SR), 2)); at = 0.0
    while at < sec: X = row(0, v, r, r.random() > bad)[0]; add(Y, at, L.place(X[:, 0], r.uniform(-0.8, 0.8)), r.uniform(0.4, 1)); at += r.uniform(0.7, 1.3) / np.interp(at, [0, sec], [a, b])
    return Y, 0.0


@fx(-17)
def chosen(sec, v, r):
    """this spot it is: one warm good tone, a fifth and an octave that open"""
    n, t = T(1.3); return L.place(sum(g * tone(np.full(n, f)) * np.exp(-np.maximum(t - d, 0) / 0.33) * np.clip((t - d) / 0.012, 0, 1) for f, d, g in ((587.3, 0, 1.0), (880.0, 0.05, 0.7), (1174.7, 0.10, 0.55), (1762.0, 0.10, 0.12))), 0), 0.0


def make(name, strength=1.0, sec=None, r=None, **k):
    """-> two channels at their loudness, the moment inside the sound"""
    if name not in FX: raise SystemExit(f"no effect called {name}: python audio.py fx lists them")
    f, level, normal, inside, _ = FX[name]; r = r or rng(name); X, at = f(float(sec or normal), strength, r, **k); X = X if X.ndim == 2 else L.place(X, 0)
    X = np.stack([hp(X[:, h], 32) for h in (0, 1)], -1)                                          # nothing below what a loudspeaker can do
    if normal:
        q = np.abs(X.mean(1)).max(); g = np.abs(L.loud(X.mean(1), level, 0.05)).max() / q if q > 0 else 0; X = X * g; top = db(level + 15)
        X = np.where(np.abs(X) > 0.6 * top, np.sign(X) * top * (0.6 + 0.4 * np.tanh((np.abs(X) / top - 0.6) / 0.4)), X)                   # single hard crumbs and ticks do not stick out more than 15 dB
    else: X = X * db(level) / (np.abs(X).max() + 1e-12)
    if strength < 0.8: c = 2500 + 15000 * strength; X = np.stack([lp(X[:, h], c, 1) for h in (0, 1)], -1)             # softer is also darker
    m = min(int(0.025 * SR), len(X)); X[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]; return X * strength, at                  # no hit stops with a click


# ------------------------------------------------------------------------------------------------ third version: the close shot, the slow flip, the leg of Mars, his finger
@fx(-20)
def tick(sec, v, r):
    """the latch gives way by one tooth: one dry small tick of steel on plastic"""
    y = one((hp(knock(0.0003, PLAST(0.045, 0.030, 0.005), r), 700), 0, 1.0), (body([2350, 4120, 6300], [0.05, 0.03, 0.02], [1, 0.6, 0.35]), 0.0005, 0.45)); return L.place(y, 0), 0.0


@fx(-12)
def springs(sec, v, r):
    """three steel springs snap shut, from very near: bright clatter, coil on coil, then they ring out"""
    parts = []
    for d, p in ((0.0, 1.0), (0.007, 1.09), (0.013, 0.93)): parts.append((body([1480 * p, 2310 * p, 3720 * p, 5230 * p, 7100 * p], [0.30, 0.22, 0.15, 0.10, 0.06], [1, 0.9, 0.7, 0.5, 0.3]), d, 0.6))
    for i in range(9): parts.append((hp(knock(0.0003, PLAST(0.03, 0.02, 0.003), r), 1200), 0.018 * i ** 0.85, 0.7 * 0.78 ** i))
    return soft_ends(L.place(one(*parts), 0), 0.0002, 0.1), 0.0


@fx(-19, 0.5)
def sledge(sec, v, r):
    """the sledge races along the rail: a scrape that climbs as it gets faster, over the joints of the rail"""
    n, t = T(sec); u = t / sec; x = tvnoise(n, r, lambda F, q: hump(F, 420 * 2 ** (2.4 * np.minimum(q / sec, 1) ** 0.8), 7, 8)) * (0.35 + 0.65 * u); x /= np.abs(x).max(); y = np.zeros(n + int(0.3 * SR)); y[:n] = 0.8 * soft_ends(x, 0.01, 0.008); w = WOOD(0.42, 0.10, 0.010, 24)
    for k in range(1, 7): z = knock(0.0007, w, r); add(y, sec * (k / 7) ** 0.62, z / np.abs(z).max(), 0.28 + 0.05 * k)          # evenly spaced joints, passed faster and faster
    return L.place(y, 0), 0.0


@fx(-22, 0.5)
def wobble(sec, v, r):
    """something long stands in the soil with its nose and swings to rest, like a ruler on the edge of a table"""
    n, t = T(sec + 0.1); u = np.clip(t / sec, 0, 1); a = (1 - u) ** 1.3; swing_ = np.sin(2 * np.pi * np.cumsum(9 + 5 * u) / SR); f = 205 * (1 + 0.10 * a * swing_); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9)) * a * (0.35 + 0.65 * np.abs(swing_)); return soft_ends(L.place(y, 0), 0.004, 0.05), 0.0


@fx(-23, 1.4)
def heavy(sec, v, r):
    """a small servo in slow motion lifts the whole dart: it hums low, sinks under the load, trembles, and gets free at the end"""
    n, t = T(sec + 0.12); u = np.clip(t / sec, 0, 1); w = np.interp(u, [0, 0.07, 0.35, 0.70, 0.90, 1], [0, 0.72, 0.50, 0.40, 0.80, 0.95]) * (1 + 0.05 * np.sin(2 * np.pi * 11 * t) * np.sin(np.pi * u)); w = smooth(w, 0.01); w[t > sec] = 0; y = conv(motor(118 * w, r, 6, 1, 100.0, tone=2.4, hiss=0.35), L.n20_case())
    h = tone(430 * w * (1 + 0.012 * slow(n, 0.03, r))) * (t < sec); return soft_ends(L.place(one((y, 0, 1.0), (h + 0.5 * tone(860 * w) * (t < sec), 0, 0.4)), 0), 0.03, 0.12), 0.0


@fx(-18)
def servo_zip(sec, v, r, up=True):
    """a leg shoots out, cheeky: a servo that runs up in no time and stops with a click. up=False: it swings back to rest, softly downwards"""
    d = 0.17 if up else 0.24; n, t = T(d + 0.04); u = np.clip(t / d, 0, 1); f = (520 * 2 ** (1.7 * u ** 1.2)) if up else (1050 * 2 ** (-1.1 * u)); e = np.minimum(1, t / 0.008) * np.clip((d + 0.012 - t) / 0.012, 0, 1); y = (tone(f) + 0.55 * tone(2 * f) + 0.35 * tone(3.01 * f)) * e; m = conv(motor(np.where(t < d, f / 4.2, 0), r, 6, 1, 100.0, tone=2.0, hiss=0.4), L.n20_case())[:n] * e
    return L.place(one((y, 0, 0.55), (m, 0, 1.0), (knock(0.0005, PLAST(0.08, 0.02, 0.004), r), d, 0.65 if up else 0.4)), 0), 0.0


@fx(-24, inside=True)
def tiny_ding(sec, v, r):
    """an idea: one very small high bell. A sign for us, like the stars round his head, not a sound of the Moon"""
    b = body([2093.0, 5776.0], [0.55, 0.16], [1, 0.22], 0.9); b = b * np.minimum(1, np.arange(len(b)) / 48); return soft_ends(L.place(b, 0), 0.0003, 0.2), 0.0


@fx(-21, 0.6)
def tremble(sec, v, r):
    """drawn springs shake more and more: thin steel that rattles in its guides, faster and louder until something has to give"""
    n, t = T(sec); u = t / sec; f = np.linspace(17, 34, n); ph = 2 * np.pi * np.cumsum(f) / SR; e = (0.12 + 0.88 * u ** 1.6) * (0.45 + 0.55 * np.sin(ph) ** 2); g = 150 * 2 ** (0.6 * u); y = sum(tone(g * k * (1 + 0.002 * k)) / k ** 0.6 for k in range(1, 12)) * e; q = body([1480, 2310, 3720], [0.06, 0.04, 0.03], [1, 0.8, 0.5]); y = np.r_[y / np.abs(y).max(), np.zeros(2400)]
    for i in range(int(ph[-1] / np.pi)): k = int(np.searchsorted(ph, (i + 0.5) * np.pi)); add(y, k / SR, q / np.abs(q).max(), 0.55 * e[min(k, n - 1)] * r.uniform(0.6, 1))
    return soft_ends(L.place(y, 0), 0.02, 0.05), 0.0


@fx(-11)
def rubber(sec, v, r):
    """in slow motion the sledge meets its rubber stop: a dull knock without an edge, then the empty springs swing out, slower and slower"""
    n, t = T(0.9); w = 1 + 0.05 * np.exp(-t / 0.3) * np.sin(2 * np.pi * 13 * t); y = sum(tone(f * w) * a * np.exp(-t / d) for f, a, d in ((410, 1, 0.26), (655, 0.8, 0.22), (1090, 0.6, 0.17), (1710, 0.35, 0.11))) * (0.6 + 0.4 * np.cos(2 * np.pi * 13 * t)) * np.minimum(1, t / 0.006)
    return soft_ends(L.place(one((thump(118, 0.16, r, 0.3), 0, 1.0), (lp(knock(0.0045, WOOD(0.42, 0.10, 0.010, 24), r), 1400), 0, 0.7), (y, 0.004, 0.42)), 0), 0.0003, 0.2), 0.0


@fx(-17)
def loose(sec, v, r):
    """the nose of the dart goes into loose soil on a slope: a short soft thump without a hop, crumbs jump up and trickle down for a third of a second"""
    n, t = T(0.42); s = L.soil(1500 * np.exp(-t / 0.10) * np.minimum(1, t / 0.006), r, 0.25).mean(1); g = tvnoise(n, r, lambda F, q: hump(F, 620, 9, 9)) * np.exp(-t / 0.060) * np.minimum(1, t / 0.002); f = 128 + 50 * np.exp(-t / 0.02); w = (tone(f) + 0.5 * tone(1.9 * f) + 0.25 * tone(3.1 * f)) * np.exp(-t / 0.075) * np.minimum(1, t / 0.0015)
    x = one((w, 0, 1.0), (g, 0, 0.75), (s, 0.004, 0.40)); return soft_ends(L.place(np.tanh(2.2 * x), 0), 0.0003, 0.12), 0.0          # rounded: full, without a sharp top


# ------------------------------------------------------------------------------------------------ fourth version: the calculated tumble, the anchor from the right
@fx(-10)
def tumble(sec, v, r, slap=0.0):
    """the dart knocks on loose soil as it tumbles: a dull hollow plastic body, a little soil under it, every time a little different. slap: its tail smacks flat on the ground"""
    n, t = T(0.34); a, b = r.uniform(0.120, 0.155), r.uniform(0.045, 0.060); p = r.uniform(0.86, 1.18); f0 = 138 * p * (1 + 0.45 * np.exp(-t / 0.012)); w = (tone(f0) + 0.45 * tone(2.3 * f0) + 0.22 * tone(3.7 * f0)) * np.exp(-t / (0.036 + 0.022 * slap)) * np.minimum(1, t / 0.0012)
    k = lp(knock(r.uniform(0.0016, 0.0030), PLAST(round(a, 3), round(b, 3), 0.003, 20, 0.10), r), 3400); g = tvnoise(n, r, lambda F, q: hump(F, 900 * p, 8, 9)) * np.exp(-t / 0.030) * np.minimum(1, t / 0.0015); s = L.soil(1300 * np.exp(-t / 0.06), r, 0.2).mean(1); y = one((w, 0, 1.0), (k, 0, 0.75), (g, 0, 0.45 + 0.35 * slap), (s, 0.006, 0.22))
    if slap: y = one((y, 0, 1.0), (tvnoise(n, r, lambda F, q: hump(F, 1500, 9, 9)) * np.exp(-t / 0.016), 0, 0.55 * slap))
    return soft_ends(L.place(np.tanh(1.8 * y), r.uniform(-0.15, 0.15)), 0.0002, 0.10), 0.0


@fx(-25, 1.4)
def rock(sec, v, r):
    """it lies on its side and rocks to and fro, each time slower, lower and softer: a small round funny tone"""
    n, t = T(sec); u = t / sec; ph = 2 * np.pi * np.cumsum(3.6 - 1.7 * u) / SR; sw = np.sin(ph); f = 330 * 2 ** (-0.95 * u) * (1 + 0.13 * sw); y = (tone(f) + 0.38 * tone(2 * f) + 0.20 * tone(3 * f)) * (0.25 + 0.75 * np.abs(sw)) * (1 - 0.65 * u); return soft_ends(L.place(y, 0.25 * sw), 0.03, 0.15), 0.0


@fx(-14, inside=True)
def stone(sec, v, r, big=1.0):
    """a block of Moon stone comes down on dust and stones: short, dull and heavy, a bit of grit. big: 0.6 a light one, 1 a heavy one"""
    n, t = T(0.42); p = r.uniform(0.92, 1.10) / big ** 0.6; f = 122 * p * (1 + 0.55 * np.exp(-t / 0.014)); w = (tone(f) + 0.35 * tone(2.6 * f)) * np.exp(-t / (0.060 * big ** 0.5)) * np.minimum(1, t / 0.0015)
    k = body([410 * p, 690 * p, 1130 * p], [0.020, 0.014, 0.009], [1, 0.7, 0.4]); g = tvnoise(n, r, lambda F, q: hump(F, 640 * p, 8, 9)) * np.exp(-t / 0.045) * np.minimum(1, t / 0.002); s = L.soil(1500 * np.exp(-t / 0.09), r, 0.25).mean(1)
    return soft_ends(L.place(np.tanh(1.7 * one((w, 0, 1.0), (k, 0, 0.75), (g, 0, 0.60), (s, 0.008, 0.25))), 0), 0.0002, 0.12), 0.0


@fx(-17)
def skip(sec, v, r):
    """the nose knocks on dry ground and jumps off again: a short full knock, a handful of dry crumbs sprays up and patters down, nothing scrapes"""
    n, t = T(0.40); f0 = 150 + 70 * np.exp(-t / 0.014); w = (tone(f0) + 0.5 * tone(2.1 * f0) + 0.25 * tone(3.4 * f0)) * np.exp(-t / 0.055) * np.minimum(1, t / 0.0012); k = lp(knock(0.0022, PLAST(0.141, 0.052, 0.003, 20, 0.12), r), 3600); g = tvnoise(n, r, lambda F, q: hump(F, 800, 8, 9)) * np.exp(-t / 0.035) * np.minimum(1, t / 0.0015); x = np.tanh(2.2 * one((w, 0, 1.0), (k, 0, 0.6), (g, 0, 0.5))); c, at = np.zeros(n), 0.03
    while at < 0.30: z = tvnoise(240, r, lambda F, q: hump(F, r.uniform(1800, 4200), 7, 7)) * np.exp(-np.arange(240) / 45.0); add(c, at, z / np.abs(z).max(), r.uniform(0.3, 1) * np.exp(-at / 0.13)); at += r.uniform(0.004, 0.016)
    return soft_ends(L.place(one((x, 0, 1.0), (c, 0, 0.30)), 0), 0.0003, 0.12), 0.0


@fx(-20, 0.55, True)
def coming(sec, v, r):
    """slow motion: the heavy anchor comes nearer. A dull, deep, slowed-down whoosh that grows until it is there. In his head, like the other sounds of the Moon"""
    n, t = T(sec); u = t / sec; e = (0.10 + 0.90 * u ** 2.0) * (0.80 + 0.20 * np.sin(2 * np.pi * np.cumsum(5 + 9 * u) / SR)); x = tvnoise(n, r, lambda F, q: hump(F, 210 * 2 ** (1.7 * np.minimum(q / sec, 1) ** 1.5), 8, 9)) * e; return soft_ends(L.place(x + 0.25 * np.abs(x).max() * tone(75 * 2 ** (0.8 * u)) * e, 0), 0.06, 0.006), 0.0


@fx(-5, inside=True)
def clonk(sec, v, r):
    """a cast iron anchor on a helmet: hard, metal, unmistakable. CLONK, and a short ring; the bowl round his ears answers"""
    n, t = T(0.75); i = body([523, 1187, 1874, 2790, 3960, 5210], [0.26, 0.21, 0.15, 0.11, 0.07, 0.045], [1, 0.95, 0.75, 0.55, 0.40, 0.25]); i = i * np.minimum(1, np.arange(len(i)) / 12); k = L.knock(0.0007, VISOR, r, 0.2); h = tone(300 + 190 * np.exp(-t / 0.008)) * np.exp(-t / 0.060)
    y = one((i, 0, 1.0), (hp(k, 250), 0, 0.85), (h, 0, 0.70), (hp(r.standard_normal(480), 1500) * np.exp(-np.arange(480) / 60.0), 0, 0.45)); return soft_ends(L.place(np.tanh(2.6 * y / np.abs(y).max()), 0), 0.0001, 0.2), 0.0


@fx(-14, 2.5)
def boom(sec, v, r):
    """the end: one deep, calm hit that dies away. Nothing rattles, nothing rings"""
    n, t = T(2.6); f = 44 + 26 * np.exp(-t / 0.06); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(k * ph) / k ** 1.5 * np.exp(-t * (1.3 + 0.9 * k)) for k in (1, 2, 3, 4)) * np.minimum(1, t / 0.006); x = lp(r.standard_normal(n), 260) * np.exp(-t / 0.10); return soft_ends(L.place(np.tanh(1.5 * one((y, 0, 1.0), (x, 0, 0.35))), 0), 0.001, 0.6), 0.0
