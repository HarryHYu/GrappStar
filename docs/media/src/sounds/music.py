"""The music of the two cuts, made for them: few warm notes of a soft piano, a wide quiet chord under them, a low pulse once a second (24 pictures). It climbs to the shot, is
silent for a moment when the hook lets go, floats while the dart flies, waits while the drills turn, and comes home to D when the launcher is pulled.

The score is written in seconds from the start of the cut, taken from the real cut (cues.cut), so it still fits when the cut changes."""
import numpy as np
from . import lib as L
from .lib import SR, add, body, db, hp, lp, rng, slow, smooth
NOTE = dict(C=0, Cs=1, D=2, E=4, F=5, Fs=6, G=7, Gs=8, A=9, B=11)


def hz(n): return 440.0 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12.0)


def piano(f, v, r, sec=7.0):
    """a soft hammer of thick felt on two strings that are not quite alike; the overtones are a little too high, as in every real piano; v 0..1: harder is brighter"""
    n = int(sec * SR); t = np.arange(n) / SR; y = np.zeros((n, 2)); B = 0.00028 * (f / 220.0) ** 1.4; T = 9.0 * (220.0 / f) ** 0.55
    for k in range(1, 15):
        q = f * k * np.sqrt(1 + B * k * k)
        if q > 7000: break
        a = np.exp(-(k - 1) / (1.35 + 2.6 * v)) * abs(np.sin(np.pi * k * 0.12)) / 0.37 / (1 + (q / 1900.0) ** 2) ** 0.7; d = T / (1 + 0.42 * (k - 1)) / 6.91
        for j, (c, p) in enumerate(((-0.35, 0.40), (0.35, 0.60))): e = 0.72 * np.exp(-t / (0.32 * d)) + 0.28 * np.exp(-t / d); x = a * e * np.sin(2 * np.pi * q * 2 ** (c * r.uniform(0.5, 1.4) / 1200) * t + r.uniform(0, 6.28)); y[:, 0] += x * (1 - p); y[:, 1] += x * p
    rise = 0.007 - 0.003 * v; m = int(rise * SR); y[:m] *= (np.sin(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]; w = 0.020 * v * L.conv(np.r_[L.hit(0.004), np.zeros(int(0.12 * SR))], body([96, 171, 283, 420], [0.09, 0.07, 0.05, 0.04], [1, 0.8, 0.5, 0.3], 0.12)) * 60
    y[:len(w)] += w[:, None] * 0.35; e = int(0.6 * SR); y[-e:] *= (np.cos(np.linspace(0, np.pi / 2, e)) ** 2)[:, None]; return y * v * 0.30


def chord(notes, sec, r, up, down, bright=1.0):
    """a wide soft chord like slow strings: for every note a few voices that drift against each other"""
    n = int((sec + down) * SR); t = np.arange(n) / SR; Y = np.zeros((n, 2))
    for nm in notes:
        f = hz(nm)
        for j in range(5):
            ph = 2 * np.pi * np.cumsum(f * 2 ** ((r.uniform(-5, 5) + 2.2 * slow(n, 0.9, r)) / 1200)) / SR + r.uniform(0, 6.28); x = sum(np.sin(k * ph) * (1 / k ** (2.1 - 0.35 * bright)) / (1 + (k * f / (850.0 * bright)) ** 2) for k in range(1, 7)); p = r.uniform(-0.8, 0.8); Y += L.place(x * (1 + 0.25 * slow(n, 1.1, r)), p) / 5 / (f / 220.0) ** 0.35
    e = np.interp(t, [0, up, sec, sec + down], [0, 1, 1, 0]); return Y * (np.sin(e * np.pi / 2) ** 2)[:, None] / np.sqrt(len(notes))


def pulse(f, r):
    """the slow beat: a felt mallet on something large and soft, more felt than heard"""
    n = int(0.9 * SR); t = np.arange(n) / SR; q = f * (1 + 0.10 * np.exp(-t / 0.018)); y = (np.sin(2 * np.pi * np.cumsum(q) / SR) + 0.42 * np.sin(4 * np.pi * np.cumsum(q) / SR + 0.4) + 0.12 * np.sin(6 * np.pi * np.cumsum(q) / SR)) * np.exp(-t / 0.16) * np.minimum(1, t / 0.009); return L.place(y, 0.0)


def hall(): return L.reverb_ir(2.8, rng("music hall"), [(100, -16), (250, -3), (700, 0), (2000, -6), (5000, -20), (12000, -42)], 0.028)


def play(n, sc):
    """sc: keys (t, note, v), chords (t0, t1, notes, dB, up, down, bright), beats (t, dB, note), hush [(t, gain) ...] -> two channels"""
    r = rng("music"); K, P, B = (np.zeros((n + SR, 2)) for _ in range(3))
    for t, nm, v in sc["keys"]: add(K, t + r.normal(0, 0.006), piano(hz(nm), v * r.uniform(0.94, 1.06), r))          # played by hand: never exactly on the beat
    for a, b, nn, d, up, down, br in sc["chords"]: add(P, a, chord(nn, b - a, r, up, down, br) * db(d))
    for t, d, nm in sc["beats"]: add(B, t, pulse(hz(nm), r) * db(d))
    g = np.interp(np.arange(n + SR) / SR, *np.array(sc["hush"]).T)[:, None]; K, P, B = K * g, P * g, B * g; w = hall(); X = 0.9 * K + P + B; Z = 0.62 * K + 0.45 * P + 0.06 * B; Z = np.stack([L.conv(0.75 * Z[:, h] + 0.25 * Z[:, 1 - h], w[:, h]) for h in (0, 1)], -1) * db(-6)
    gz = np.interp(np.arange(n + SR) / SR, *np.array(sc["tail"]).T)[:, None]; Y = X + Z * gz; return np.stack([hp(L.eq(Y[:, h], [(20, 0), (300, 0), (420, -1), (900, 0), (6000, 0), (14000, -8)]), 38) for h in (0, 1)], -1)[:n]


def score(T):
    """T: moments of the cut in seconds: start, draw, drawn (end of the draw), stop (the dart leaves), sky, ground, drills, pull, home, end, sec -> what play() plays.
    Beats lie on a grid of one second that ends exactly at drawn, so the silence falls where the next beat should be"""
    up = T["drawn"]; long = up > 12; keys, ch, be = [], [], []
    # first half: opening and climb
    if long:
        S, span = T["start"], up - T["start"]; q = lambda i: up - 1.0 * i; k = int(span); harm = [("D3", "A3", "E4", "Fs4"), ("B2", "Fs3", "D4", "A4"), ("G2", "D3", "B3", "Fs4"), ("A2", "E3", "A3", "D4")]; bass = ["D2", "B1", "G1", "A1"]; pat = [("A4", 0.40), ("Fs4", 0.32), ("E4", 0.30), ("D4", 0.34)]
        bars = int(span // 4); a0 = up - 4 * bars
        ch.append((0.2, a0 + 0.8, ("D3", "A3"), -30, 1.8, 1.6, 0.5))
        for b in range(bars):
            h = b % 4 if b < bars - 1 else 3; a = a0 + 4 * b; w = b / max(bars - 1, 1); ch.append((a - (0.8 if b else min(0.8, a)), a + 4.0, harm[h], -28 + 8 * w ** 1.3, 1.6, 1.8, 0.6 + 0.8 * w)); keys.append((a, bass[h][:-1] + str(int(bass[h][-1]) + 1), 0.22 + 0.24 * w))
            mel = [["A4", None, "Fs4", "E4"], ["D4", None, "Fs4", None], ["B4", None, "A4", "Fs4"], ["E4", None, "D4", "E4"]][h]
            for i, m in enumerate(mel):
                if m: keys.append((a + i + (0.5 if i == 3 else 0), m, 0.22 + 0.24 * w - 0.02 * i))
            if w > 0.45:
                for i in range(8): keys.append((a + 0.5 * i, harm[h][[1, 2, 3, 2, 1, 3, 2, 3][i]], 0.10 + 0.15 * (w - 0.45) / 0.55 + 0.012 * i * (b == bars - 1)))
            for i in range(4): be.append((a + i, -29 + 12 * w + (0 if i % 2 == 0 else -4), "D2" if h != 2 else "G1"))
    else:                                                                           # the short cut: straight into the climb
        for i in range(int(up) + 1):
            a = up - i
            if a >= 0.05: be.append((a - 0.0, -16 - 1.2 * i, "D2")) if i else None
        ch += [(0.0, up - 1.8, ("D3", "A3", "E4", "Fs4"), -25, 0.5, 0.8, 0.8), (up - 2.2, up, ("A2", "E3", "A3", "D4", "E4"), -21, 1.0, 0.4, 1.3)]; keys += [(0.12, "D3", 0.36), (0.12, "A4", 0.38)] + [(up - x, m, v) for x, m, v in ((3.0, "Fs4", 0.30), (2.5, "A4", 0.28), (2.0, "E4", 0.32), (1.5, "A4", 0.32), (1.0, "D5", 0.38), (0.5, "E5", 0.44)) if up - x > 0.4]
    # the flight: high, open, nothing under it
    a, g, d = T["sky"], T["ground"], T["drills"]; ch += [(a - 0.3, g + 0.4, ("G3", "D4", "Fs4", "B4"), -21, 0.7, 1.6, 1.1)]; f = [(0.10, "Fs5", 0.42), (0.70, "D5", 0.34), (1.30, "B4", 0.32), (1.90, "A5", 0.38), (2.9, "Fs5", 0.30), (3.7, "D5", 0.27)]; keys += [(a + x, m, v) for x, m, v in f if a + x < g - 0.2]
    # on the ground: waiting; the line of the bass goes down step by step while the leg pushes and the drills turn
    p, h, e = T["pull"], T["home"], T["end"]; ch.append((g + 0.6, d + 0.3, ("E3", "B3", "D4"), -23, 1.0, 1.4, 0.7)); ch.append((d, p + 0.1, ("A2", "E3", "G3", "D4"), -21, 1.0, 1.0, 0.9)); x = g + 1.2
    for m, v in (("B3", 0.32), ("D4", 0.30), ("G4", 0.36), ("Fs4", 0.32)):
        if x < d - 0.5: keys.append((x, m, v)); x += 1.7 if long else 0.8
    x = p - 1.0
    while x > d + 0.2: be.append((x, -21 + 5 * (x - d) / (p - d), "A1")); keys.append((x, "A3" if int(round(p - x)) % 2 else "E4", 0.31)); x -= 1.0
    # home: D, with everything
    r0 = T["tight"]; ch += [(r0 - 0.05, (h if long else e) + (0.5 if long else 1.0), ("D3", "A3", "D4", "Fs4", "A4"), -20, 0.5, 2.2, 1.3)]; keys += [(r0, "D2", 0.52), (r0 + 0.01, "D3", 0.44), (r0 + 0.02, "A4", 0.46), (r0 + 0.03, "Fs4", 0.36), (r0 + 1.0, "D5", 0.42)]; be.append((r0, -14, "D2")); z = T["sec"]
    if long:
        i = 1
        while r0 + i < e - 0.5: be.append((r0 + i, -20 if i % 2 == 0 else -24, "D2")); i += 1
        keys += [(r0 + x, m, v) for x, m, v in ((2.0, "E5", 0.34), (3.0, "Fs5", 0.38), (4.0, "D5", 0.30), (5.0, "A4", 0.28)) if r0 + x < h - 0.2]; ch += [(h - 0.4, e - 0.2, ("G2", "D3", "B3", "D4", "Fs4"), -23, 1.0, 1.4, 1.1)]; keys += [(h + 0.2 + x, m, v) for x, m, v in ((0.0, "G2", 0.40), (0.02, "B4", 0.38), (1.0, "A4", 0.30), (2.0, "Fs4", 0.30), (3.0, "G4", 0.26), (4.0, "E4", 0.28), (5.0, "D4", 0.24)) if h + 0.2 + x < e - 0.4]
    ch.append((e - 0.3, z - 1.0, ("D3", "A3", "E4", "Fs4"), -24, 0.8, 1.2, 0.9)); keys += [(e + 0.05, "D3", 0.36), (e + 0.07, "Fs4", 0.34), (e + 0.60, "A4", 0.26), (e + 1.15, "D5", 0.24)]
    s = T["stop"]; hush = [(0, 1), (up - 0.02, 1), (up + 0.05, 0.0), (s + 0.12, 0.0), (T["sky"] - 0.4, 1), (z, 1)]; tail = [(0, 1), (up, 1), (up + 0.16, 0.16), (s, 0.05), (T["sky"] - 0.4, 0.9), (T["sky"], 1), (z, 1)]; return dict(keys=keys, chords=ch, beats=be, hush=hush, tail=tail)
