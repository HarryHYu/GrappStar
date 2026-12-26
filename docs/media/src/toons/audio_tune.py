"""One tune of our own, 8 bars of 6/8, and its dresses. It was written for this film: a call of four bars, then an answer that begins high like a long "heave!". It uses the flat
seventh (the chord a whole step under the home chord), which gives the feeling of the sea. No known tune is quoted on purpose.

A dress is played by play(name, form, bar seconds, options). form: which bars, "1 2 3 4 5 6 7 8"; i = a bar of accompaniment only, r = a bar of silence. The caller chooses the bar
length so that the last bar ends where the picture wants it, so music always ends on a bar line."""
import numpy as np
import audio_inst as I
from audio_inst import SR, add, db, hz, rng
#      (note, eighths) six eighths in every bar
TUNE = {1: [("D4", 1), ("E4", 1), ("F#4", 1), ("A4", 2), ("F#4", 1)],
        2: [("G4", 2), ("E4", 1), ("C4", 3)],
        3: [("D4", 1), ("E4", 1), ("F#4", 1), ("B4", 2), ("A4", 1)],
        4: [("G4", 2), ("F#4", 1), ("E4", 3)],
        5: [("D5", 3), ("B4", 2), ("G4", 1)],
        6: [("A4", 2), ("F#4", 1), ("A4", 3)],
        7: [("G4", 1), ("F#4", 1), ("E4", 1), ("C4", 2), ("E4", 1)],
        8: [("D4", 3), ("D4", 3)]}
#      chord of each half bar: (bass, three notes)
_D, _C, _G, _E, _A = ("D2", "D3 F#3 A3"), ("C2", "C3 E3 G3"), ("G2", "D3 G3 B3"), ("E2", "E3 G3 B3"), ("A2", "C#3 E3 A3")
CHORDS = {1: (_D, _D), 2: (_C, _C), 3: (_D, _G), 4: (_E, _A), 5: (_G, _G), 6: (_D, _D), 7: (_C, _C), 8: (_D, _D), "i": (_D, _D)}
_d, _c, _b, _g, _a = ("D2", "D3 F3 A3"), ("C2", "C3 E3 G3"), ("Bb2", "D3 F3 Bb3"), ("G2", "D3 G3 Bb3"), ("A2", "C3 E3 A3")
MINOR = {1: (_d, _d), 2: (_c, _c), 3: (_d, _b), 4: (_c, _a), 5: (_g, _g), 6: (_d, _d), 7: (_c, _c), 8: (_d, _d), "i": (_d, _d)}
RANGE = dict(piano=(1.4, 4.0), shanty=(1.0, 1.7), banjo=(0.9, 1.5), beat=(1.3, 1.8), mission=(1.2, 2.6), organ=(1.2, 2.2))            # bar lengths (s) that still sound right


def bars(form): return [q if q in "ir" else int(q) for q in form.split()]
def moll(n): return {"F#": "F", "B": "Bb"}.get(n[:-1], n[:-1]) + n[-1]


def melody(b, minor=False):
    """[(eighth at which it starts, note, eighths)]"""
    out, at = [], 0
    for n, k in TUNE.get(b, []): out.append((at, moll(n) if minor else n, k)); at += k
    return out


class Band:
    """a buffer, a hand that plays (never exactly on the beat, never twice alike) and a key to play in"""
    def __init__(s, sec, up, seed): s.X = np.zeros((int((sec + 7) * SR), 2)); s.k = 2 ** (up / 12.0); s.r = rng("band", seed)
    def f(s, n, oct=0): return hz(n) * s.k * 2.0 ** oct
    def put(s, t, y, g=1.0, late=0.004): add(s.X, max(0, t + abs(s.r.normal(0, late))), y, g)


def piano(form, B, minor=True, busy=0.5, up=0, **k):
    """for Spirit: melody and a broken chord under it. busy 0: a few lonely notes, 1: rolling along"""
    b = Band(len(form) * B, up, ("piano", str(form))); e = B / 6; r = b.r; H = MINOR if minor else CHORDS
    for j, q in enumerate(form):
        if q == "r": continue
        a = j * B; last = j == len(form) - 1
        for h, (lo, ch) in enumerate(H[q]):
            c = ch.split(); s = a + 3 * h * e
            if h == 0 or H[q][1] != H[q][0]: b.put(s, I.piano(b.f(lo), 3 * e * (2 if h == 0 else 1), 0.34, r, -0.3), 0.55)
            if busy >= 0.3 and not (last and h):
                for i, n in enumerate(c if busy > 0.7 else c[1:]): b.put(s + (i + (busy <= 0.7)) * e, I.piano(b.f(n), 2 * e, 0.17 + 0.10 * busy, r, -0.2), 0.75, 0.007)
        for s, n, m in melody(q, minor):
            if last and q == 8 and s: break                                               # the last note simply rings
            v = (0.44 if s in (0, 3) else 0.36) * (1 + 0.12 * (n[-1] == "5")); b.put(a + s * e, I.piano(b.f(n, 1), m * e, v, r, 0.25), 1.0, 0.008)
            if busy > 0.7 and s in (0,): b.put(a + s * e, I.piano(b.f(n), m * e, 0.25, r, 0.1), 0.6, 0.008)
    return b.X


def shanty(form, B, up=5, crew=1.0, thin=False, **k):
    """accordion: tune, a second voice under it in the answer, bass and short chords; boots on the planks and hands"""
    b = Band(len(form) * B, up, ("shanty", str(form))); e = B / 6; r = b.r; T = len(form) * B
    for j, q in enumerate(form):
        if q == "r": continue
        a = j * B; last = j == len(form) - 1; end = last and q == 8
        for h, (lo, ch) in enumerate(CHORDS[q]):
            s = a + 3 * h * e
            if not thin: b.put(s, I.accordion(b.f(lo), 1.5 * e, 0.55, r, low=True), 0.62)
            if crew: b.put(s, I.stomp((0.9 if h == 0 else 0.6) * crew, r), 0.75)
            if crew and h == 1: b.put(s, I.clap(0.8 * crew, r), 0.8)
            if not end:
                for n in ch.split(): b.put(s + 2 * e, I.accordion(b.f(n), 0.55 * e, 0.42, r), 0.34)
        for s, n, m in melody(q):
            sec = m * e * (0.62 if end else 0.90); f = b.f(n); b.put(a + s * e, I.accordion(f, sec, 0.80 if s in (0, 3) else 0.68, r), 1.0)
            if q >= 5 and not thin:
                c = [hz(x) * b.k * o for x in CHORDS[q][s >= 3][1].split() for o in (1, 2)]; below = [x for x in c if f / 1.70 < x < f / 1.15]          # the second voice: the next note of the chord below
                if below: b.put(a + s * e, I.accordion(max(below), sec, 0.55, r), 0.55)
    n = len(b.X); t = np.arange(n) / SR; return b.X * (1 + 0.10 * np.sin(2 * np.pi * t / (2 * B)))[:, None]                                    # the bellows open and close, two bars each


def banjo(form, B, up=5, **k):
    """the tune picked, the free places filled with a roll over the chord and the short high string"""
    b = Band(len(form) * B, up, ("banjo", str(form))); e = B / 6; r = b.r
    for j, q in enumerate(form):
        if q == "r": continue
        a = j * B; end = j == len(form) - 1 and q == 8; mel = {s: (n, m) for s, n, m in melody(q)}
        for h, (lo, ch) in enumerate(CHORDS[q]): b.put(a + 3 * h * e, I.bass(b.f(lo), 2.2 * e, 0.62 - 0.12 * h, r), 0.75); b.put(a + 3 * h * e, I.stomp(0.45 - 0.15 * h, r), 0.7)
        for i in range(6):
            c = [n for n in CHORDS[q][i // 3][1].split()]; s = a + (i + (0.10 if i % 3 == 1 else 0)) * e
            if i in mel: b.put(s, I.banjo(b.f(mel[i][0]), mel[i][1] * e, 0.85 if i in (0, 3) else 0.72, r, 0.0, 0.1), 1.0, 0.003)
            elif not end: b.put(s, I.banjo(b.f("D5") if i % 3 == 2 else b.f(c[i % 3], 1) if i % 2 else b.f(c[2]), e, 0.40, r, 0.15, -0.25), 0.8, 0.003)
        if end:
            for i, n in enumerate(("D3", "A3", "D4", "F#4")): b.put(a + 3 * e + 0.018 * i, I.banjo(b.f(n), 3 * e, 0.6, r), 0.8, 0.001)
    return b.X


def beat(form, B, up=0, tune=True, full=True, **k):
    """warm and slow, two beats in a bar, each in three: drum, wooden click, bass, shaker, a soft chord; the tune on the felt piano. The clicks of the parts fall on its beats"""
    b = Band(len(form) * B, up, ("beat", str(form))); e = B / 6; r = b.r
    for j, q in enumerate(form):
        if q == "r": continue
        a = j * B; H = CHORDS[q]; last = j == len(form) - 1 and q == 8
        for h, (lo, ch) in enumerate(H):
            s = a + 3 * h * e; b.put(s, I.kick(0.95 if h == 0 else 0.55, r), 1.0, 0.001)
            if h: b.put(s, I.tick(0.9, r), 0.9, 0.001); b.put(s, I.clap(0.35, r), 0.6, 0.003)
            b.put(s, I.bass(b.f(lo), 2.0 * e, 0.85, r), 0.95, 0.002)
            if not last:
                b.put(s + 2 * e, I.bass(b.f(lo, 1 if j % 2 else 0), 0.8 * e, 0.45, r), 0.8, 0.002); b.put(s + 2 * e, I.tick(0.35, r, -0.3, 1.25), 0.8, 0.002)
                for i in range(3): b.put(s + i * e, I.shaker((0.55, 0.28, 0.8)[i], r), 1.0, 0.002)
        if full:
            if H[0] == H[1]: b.put(a, I.pad(H[0][1].split(), B * 0.98, 1.0, r, 0.15, 0.5), 0.34)
            else:
                for h in (0, 1): b.put(a + 3 * h * e, I.pad(H[h][1].split(), B * 0.49, 1.0, r, 0.10, 0.4), 0.34)
        if tune:
            for s, n, m in melody(q):
                if last and s: break
                b.put(a + s * e, I.piano(b.f(n, 1), m * e, 0.55, r, 0.2), 0.9); b.put(a + s * e, I.banjo(b.f(n), m * e, 0.35, r, 0.75, -0.2), 0.35)
    return b.X


def mission(form, B, up=0, mood="tense", **k):
    """light and tense: a palm-muted string that keeps walking, a clock, a low floor, now and then a few notes of the tune.
    mood tense: minor, only pieces of the tune; float: no beat, long notes; lift: major, the whole tune, warm bass and bellows"""
    b = Band(len(form) * B, up, ("mission", mood, str(form))); e = B / 6; r = b.r; T = len(form) * B; H = CHORDS if mood == "lift" else MINOR
    if mood != "lift": b.put(0, I.drone(b.f("D2"), T - 0.3, 0.85 if mood == "tense" else 0.7, r, 0.8, 1.4), 0.75)
    for j, q in enumerate(form):
        if q == "r": continue
        a = j * B; last = j == len(form) - 1; end = last and q == 8; w = j / max(len(form) - 1, 1); mel = melody(q, mood != "lift")
        if mood == "float":
            for s, n, m in mel:
                if m > 1 or s == 0: b.put(a + s * e, I.piano(b.f(n, 1), m * e, 0.42, r, 0.2), 1.0, 0.01); b.put(a + s * e, I.organ(b.f(n, 1), m * e, 0.16, r, 0.15), 0.6)
            for h, (lo, ch) in enumerate(H[q]): b.put(a + 3 * h * e, I.pad(ch.split(), B * 0.55, 1.0, r, 0.5, 1.0), 0.5)
            continue
        for h, (lo, ch) in enumerate(H[q]):
            c = ch.split(); s = a + 3 * h * e; walk = (c[0], c[2], c[1])
            if end and h: break
            for i in range(1 if end else 3): b.put(s + i * e, I.banjo(b.f(walk[i], 1), e, (0.62, 0.42, 0.50)[i] * (0.8 + 0.35 * w), r, 0.85, (-0.3, 0.3, 0.0)[i]), 1.1, 0.002)
            b.put(s, I.bass(b.f(lo), 1.6 * e, 0.55 + 0.25 * w, r), 0.8, 0.002); b.put(s, I.tick(0.5 if h else 0.3, r, 0.35, 0.8 if h else 1.0), 0.7, 0.001)
            if mood == "lift": b.put(s, I.kick(0.5 if h else 0.75, r), 0.8, 0.001); b.put(s, I.pad(c, B * 0.49, 1.0, r, 0.12, 0.6), 0.38); [b.put(s + i * e, I.shaker((0.4, 0.2, 0.55)[i], r)) for i in range(3)]
        for s, n, m in mel:
            if end and s: break
            if mood == "lift": b.put(a + s * e, I.accordion(b.f(n), m * e * 0.9, 0.42, r), 0.75); b.put(a + s * e, I.piano(b.f(n, 1), m * e, 0.45, r, 0.2), 0.8)
            elif q in (1, 2, 5, 6, 8) and j % 4 < 2 or end: b.put(a + s * e, I.piano(b.f(n, 1), m * e, 0.36, r, 0.2), 0.9)
    return b.X


def organ(form, B, up=5, **k):
    """Mars: one wobbling voice that slides from note to note, short low notes on the beat, something that blinks high up"""
    b = Band(len(form) * B, up, ("organ", str(form))); e = B / 6; r = b.r; old = None
    for j, q in enumerate(form):
        if q == "r": old = None; continue
        a = j * B; end = j == len(form) - 1 and q == 8
        for h, (lo, ch) in enumerate(CHORDS[q]):
            s = a + 3 * h * e; c = ch.split(); b.put(s, I.organ(b.f(lo, 1), 0.7 * e, 0.62, r, 0.3), 0.9, 0.002)
            if end and h: break
            for n in c[1:]: b.put(s + 1 * e, I.organ(b.f(n), 0.35 * e, 0.30, r, 0.3), 0.7, 0.002); b.put(s + 2 * e, I.organ(b.f(n), 0.35 * e, 0.24, r, 0.3), 0.7, 0.002)
            if not end: b.put(s + 1.5 * e, I.organ(b.f(c[(j + h) % 3], 3), 0.05, 0.10, r, 0.0), 1.0)
        for s, n, m in melody(q):
            if end and s: break
            f = b.f(n, 1); b.put(a + s * e, I.organ(f, m * e * (1.6 if end else 0.96), 0.80, r, 1.3 if m > 1 else 0.7, old), 0.95, 0.002); old = f
    return b.X


DRESS = dict(piano=piano, shanty=shanty, banjo=banjo, beat=beat, mission=mission, organ=organ)
BUTTON = dict(shanty=lambda f, r: I.accordion(f * 2, 0.10, 0.9, r) + 0, banjo=lambda f, r: I.banjo(f * 2, 0.2, 0.9, r, 0.6), beat=lambda f, r: I.kick(0.9, r), mission=lambda f, r: I.bass(f / 2, 0.3, 0.9, r), organ=lambda f, r: I.organ(f, 0.10, 0.9, r, 0.2), piano=lambda f, r: I.piano(f / 2, 1.5, 0.5, r))


def play(dress, form, B, button=False, **k):
    """-> two channels, dry; button: one short last note on the bar line where the music stops"""
    form = bars(form); X = DRESS[dress](form, B, **k); up = k.get("up", dict(shanty=5, banjo=5, organ=5).get(dress, 0))
    if button: add(X, len(form) * B, BUTTON[dress](hz("D3") * 2 ** (up / 12), rng("button", dress)))
    return X
