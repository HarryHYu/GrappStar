"""The instruments of the project film. Every one is computed from how the real thing makes its sound; nothing is recorded or downloaded.
Each function gives one note as two channels: (frequency Hz, length in seconds, strength 0..1, random generator, ...). The note may ring on longer than its length.
How a note was checked against the real instrument: audio.py instruments."""
import os, sys
import numpy as np
from scipy import signal as sg
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
from sounds import lib as L, music as M                                             # noqa: E402
from sounds.lib import SR, add, body, db, hp, lp, rng, slow, smooth                 # noqa: E402
M.NOTE.setdefault("Bb", 10)                                                          # the minor dress needs it
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def hz(n):
    """D4, F#4, Bb3 -> Hz"""
    return 440.0 * 2 ** ((SEMI[n[0]] + n.count("#") - n[1:].count("b") + 12 * (int(n[-1]) + 1) - 69) / 12.0)


def two(x, p=0.0): return L.place(x, p)
def fade_out(y, sec): m = min(int(sec * SR), len(y)); y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None] if y.ndim > 1 else np.cos(np.linspace(0, np.pi / 2, m)) ** 2; return y


def accordion(f, sec, v, r, wide=11.5, low=False):
    """two steel reeds for every key, one tuned a little too high: they beat against each other (8 to 15 cents apart). A reed cuts the air stream into pulses, so it has many overtones; it needs 30 to 60 ms
    to swing in, low ones longer, and starts a little flat; the bellows never push quite evenly. low: a bass reed pair an octave apart"""
    ring = 0.09; n = int((sec + ring) * SR); t = np.arange(n) / SR; Y = np.zeros((n, 2)); wide = np.clip(wide + r.normal(0, 1.3), 8, 15); up = (0.055 + 0.03 * min(1, 200 / f)) * (1.3 - 0.5 * v) * r.uniform(0.9, 1.15); press = np.minimum(1, t / up) ** 1.5 * np.interp(t, [0, sec, sec + ring], [1, 1, 0]) ** 1.5
    push = press * (0.80 + 0.20 * np.minimum(1, t / 0.35)) * (1 + 0.045 * slow(n, 0.13, r) + 0.06 * slow(n, 0.45, r)); voices = ((f, 0.5, 1.0, 0.0), (2 * f, 0.6, 0.55, 0.0)) if low else ((f, 0.36, 1.0, -0.5 * wide), (f, 0.64, 0.92, 0.5 * wide))
    for q, p, g, c in voices:
        c += r.uniform(-0.3, 0.3); bend = 2 ** ((c - 14 * np.exp(-t / (0.5 * up)) + 1.6 * slow(n, 0.25, r) - 4 * push) / 1200); ph = 2 * np.pi * np.cumsum(q * bend) / SR; x = np.zeros(n)
        for k in range(1, 40):
            if k * q > 9000: break
            # pulse of a free reed: slow fall of the overtones, every other one a bit weaker; the wood box lifts 600 to 1800 Hz and takes the top off. High overtones come later and only under pressure
            a = k ** -0.75 * (1.0 if k % 2 else 0.72) * (1 + 0.9 * np.exp(-(np.log2(k * q / 1100.0) / 0.9) ** 2)) / (1 + (k * q / 3300.0) ** 2.2); x += a * np.sin(k * ph + 0.35 * k * k) * push ** (1 + 0.10 * k * (1.2 - v))
        Y[:, 0] += g * x * (1 - p); Y[:, 1] += g * x * p
    air = L.tvnoise(n, r, lambda F, q: L.hump(F, 2300.0, 6, 7)) * press * 0.030; Y += air[:, None]
    tap = L.knock(0.0009, body([310, 520, 890, 1500], [0.03, 0.025, 0.018, 0.012], [1, 0.8, 0.5, 0.3]), r); add(Y, 0.0, two(tap / np.abs(tap).max() * 0.035))                    # the key, on wood
    return Y * v * 0.16


def banjo(f, sec, v, r, mute=0.0, p=0.0):
    """a thin steel string over a drum skin, plucked with a metal pick close to the bridge: sharp start, very bright, half gone after about 0.15 s. The skin and the pot answer best at 250 to 400 and 700 to 900 Hz. mute 0..1: palm on the bridge"""
    T = 1.25 * (330.0 / f) ** 0.35 * (1 - 0.72 * mute); n = int(min(sec + 0.6, T * 1.2) * SR); t = np.arange(n) / SR; x = np.zeros(n); v = v * r.uniform(0.88, 1.12); B = 1.1e-4 * (f / 300.0) ** 1.2; pick = 0.085 + 0.02 * r.random()
    for k in range(1, 60):
        q = f * k * np.sqrt(1 + B * k * k)
        if q > 11000: break
        skin = 0.40 + 0.35 * np.exp(-(np.log2(q / 320.0) / 0.38) ** 2) + 1.3 * np.exp(-(np.log2(q / 800.0) / 0.30) ** 2) + 1.2 * np.exp(-(np.log2(q / 2300.0) / 0.7) ** 2); d = T / (1 + 0.10 * (k - 1) + (q / 2900.0) ** 1.6) / (1 + 0.4 * np.exp(-(np.log2(q / 800.0) / 0.35) ** 2)) / 6.91          # where the skin answers best the string loses its strength soonest
        a = r.uniform(0.85, 1.15) * np.sin(np.pi * k * pick) / k ** 0.85 * skin * np.exp(-q / (2600.0 + 5200 * v) * (1 + 2 * mute)); ph = r.uniform(-0.3, 0.3); w = 2 * np.pi * q * t; x += a * (0.75 * np.exp(-t / (0.45 * d)) + 0.25 * np.exp(-t / (1.35 * d))) * np.sin(w * (1 + 0.0) + 2 * np.pi * q * 0.0016 * 0.004 * (1 - np.exp(-t / 0.004)) + ph)
    x *= np.minimum(1, t / 0.0007); skin = L.knock(0.0004, body([265, 385, 730, 880, 1320, 1900], [0.10, 0.08, 0.06, 0.045, 0.03, 0.02], [0.8, 1, 0.9, 0.6, 0.4, 0.25]), r); add(x, 0, skin / np.abs(skin).max() * 0.35 * (1 + mute)); nail = hp(r.standard_normal(int(0.004 * SR)), 2500) * np.exp(-np.arange(int(0.004 * SR)) / (0.0009 * SR)); add(x, 0, nail * 0.12)
    return fade_out(two(hp(x, 110), p) * v * 0.34, 0.08)


def piano(f, sec, v, r, p=0.0):
    """a piano with a strip of felt between hammer and strings: two strings that are not quite alike, overtones a little too high, a quick first fall and a long second one, hardly any
    brightness, and one hears the wood of the key. After sec the damper comes down"""
    n = int(min(max(sec + 1.6, 2.4), 8.0) * SR); t = np.arange(n) / SR; Y = np.zeros((n, 2)); B = 0.00028 * (f / 220.0) ** 1.4; T = 15.0 * (220.0 / f) ** 0.6 / 6.91
    for k in range(1, 13):
        q = f * k * np.sqrt(1 + B * k * k)
        if q > 5000: break
        a = np.exp(-(k - 1) / (1.0 + 1.5 * v)) * abs(np.sin(np.pi * k * 0.12)) / 0.37 * (2.0 if k == 1 else 1.0) / (1 + (q / 1300.0) ** 2) ** 0.8; d = T / (1 + 0.45 * (k - 1)); e = a * (0.55 * np.exp(-t / (0.40 * d)) + 0.45 * np.exp(-t / d))
        for c, side in ((-0.3, 0.42), (0.3, 0.58)): x = e * np.sin(2 * np.pi * q * 2 ** (c * r.uniform(0.5, 1.4) / 1200) * t + r.uniform(-0.5, 0.5)); Y[:, 0] += x * (1 - side); Y[:, 1] += x * side
    m = int((0.009 - 0.004 * v) * SR); Y[:m] *= (np.sin(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]; k = int(0.06 * SR); q = np.arange(k) / SR
    w = lp(r.standard_normal(k), 900) * np.exp(-q / 0.011) * np.minimum(1, q / 0.003); add(Y, 0.0, two(w * 0.10 * (0.4 + v), -0.1)); held = np.exp(-np.maximum(t - sec - 0.05, 0) / 0.30)
    return fade_out(Y * held[:, None] * (0.25 + v) * 0.30 * np.array([1 - 0.3 * p, 1 + 0.3 * p]), 0.2)


def drone(f, sec, v, r, up=1.2, down=1.5):
    """a low floor: root, fifth and octave as slow bowed strings that beat against each other every few seconds"""
    n = int((sec + down) * SR); t = np.arange(n) / SR; Y = np.zeros((n, 2))
    for m, g in ((1, 1.0), (1.5, 0.45), (2, 0.6), (3, 0.16)):
        for c, p in ((-3.0, 0.3), (2.6, 0.7), (0.3, 0.5)):
            ph = 2 * np.pi * np.cumsum(f * m * 2 ** ((c + 1.5 * slow(n, 1.3, r)) / 1200)) / SR + r.uniform(0, 6.28); x = g * sum(np.sin(k * ph) / k ** 1.5 / (1 + (k * f * m / 420.0) ** 2) for k in range(1, 9)) * (1 + 0.18 * slow(n, 0.7, r)); Y[:, 0] += x * (1 - p); Y[:, 1] += x * p
    e = np.sin(np.clip(np.interp(t, [0, up, sec, sec + down], [0, 1, 1, 0]), 0, 1) * np.pi / 2) ** 2; return Y * e[:, None] * v * 0.16


def organ(f, sec, v, r, wob=1.0, f0=None):
    """an electric organ on a planet with loose springs: a few pure tones, all wobbling six times a second in height and strength; it slides into every note. f0: the note before it"""
    ring = 0.28; n = int((sec + ring) * SR); t = np.arange(n) / SR; slide = (np.log2(f0 / f) if f0 else -0.16) * np.exp(-t / 0.045); late = np.minimum(1, t / 0.30); rate = 5.7 + 0.25 * slow(n, 0.6, r); w = 2 * np.pi * np.cumsum(rate) / SR
    ph = 2 * np.pi * np.cumsum(f * 2 ** (slide + wob * late * 38 / 1200 * np.sin(w))) / SR; e = np.minimum(1, t / 0.022) * np.interp(t, [0, sec, sec + 0.10, sec + ring], [1, 1, 0.22, 0]); Y = np.zeros((n, 2))
    for k, g, q in ((0.5, 0.22, 0.0), (1, 1.0, 0.0), (2, 0.42, 1.0), (3, 0.26, 2.0), (4, 0.10, 2.6), (6, 0.05, 4.0)): Y += np.stack([g * np.sin(k * ph + q) * (1 + 0.30 * wob * late * np.sin(w + s)) for s in (0.0, 1.7)], -1)
    return Y * e[:, None] * v * 0.16


def bass(f, sec, v, r):
    """a thick plucked string on a big wooden body: warm, short"""
    T = 1.1 * (60 / f) ** 0.3; n = int(min(sec + 0.15, T * 1.3) * SR); t = np.arange(n) / SR; x = sum(np.sin(np.pi * k * 0.22) / k ** 1.15 * np.exp(-t * 6.91 / (T / (1 + 0.55 * (k - 1)))) * np.sin(2 * np.pi * f * k * np.sqrt(1 + 1e-4 * k * k) * t) for k in range(1, 13)) * np.sin(np.pi / 2 * np.minimum(1, t / 0.014)) ** 2
    x = np.tanh(1.3 * x) + 0.02 * lp(r.standard_normal(n), 1500) * np.exp(-t / 0.006); return fade_out(two(x) * v * 0.42, 0.06)


def kick(v, r):
    """a soft big drum"""
    n = int(0.42 * SR); t = np.arange(n) / SR; f = 50 + 62 * np.exp(-t / 0.022); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.105) * np.minimum(1, t / 0.002); x += 0.10 * lp(r.standard_normal(n), 1800) * np.exp(-t / 0.004); return fade_out(two(np.tanh(1.4 * x)) * v * 0.6, 0.05)


def tick(v, r, p=0.3, high=1.0):
    """a small wooden click, as if a part snaps in"""
    x = L.knock(0.00025, body(np.array([1350, 2250, 3300, 4700.0]) * high * r.uniform(0.98, 1.02), [0.035, 0.028, 0.018, 0.010], [1, 0.7, 0.45, 0.25]), r); return two(x / np.abs(x).max() * v * 0.22, p)


def shaker(v, r, p=-0.35, sec=0.07):
    n = int(sec * SR); t = np.arange(n) / SR; return two(L.tvnoise(n, r, lambda F, q: L.hump(F, 6200.0, 10, 9)) * np.sin(np.pi * np.minimum(t / sec, 1)) ** 2 * v * 0.09, p)


_deck = None
def stomp(v, r):
    """a boot on ship's planks"""
    global _deck
    if _deck is None: _deck = L.unit(body(*L.plate(1.9, 0.24, 0.028, "PLA", 22, rng("deck"), 0.09, 55, 3000)))
    x = L.knock(0.004, _deck, r); y = L.thump(74, 0.16, r, 0.25); z = np.zeros(max(len(x), len(y))); z[:len(x)] += 0.6 * x / np.abs(x).max(); z[:len(y)] += 0.7 * y / np.abs(y).max(); return two(z * v * 0.4)


def clap(v, r, p=0.25):
    """three or four hands, never together"""
    n = int(0.16 * SR); x = np.zeros(n)
    for i in range(4): m = int(0.06 * SR); add(x, r.uniform(0, 0.017), L.tvnoise(m, r, lambda F, q, c=r.uniform(1000, 1700): L.hump(F, c, 9, 7)) * np.exp(-np.arange(m) / (0.010 * SR)) * r.uniform(0.6, 1))
    return two(x * v * 0.16, p)


def pad(notes, sec, v, r, up=0.8, down=1.4): return M.chord([n.replace("#", "s") for n in notes], sec, r, up, down, 0.9) * v * 0.5
