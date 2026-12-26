"""The voice of the man: a small, throaty, funny man who talks nonsense. Computed like a real voice: vocal folds that open and close (a row of overtones that falls with pitch and
effort, never quite regular), breath between them, and a throat and mouth in front that lift some notes out (formants). No recording, no speech program.

  say(sounds, pitch, r, ...) -> one channel.   sounds: "h:.05 a:.30 m:.12" = sound:seconds, a third number is the strength (a:.3:.7).   pitch: [(second, Hz), ...]
  VOICE[name](r) -> one channel: every sound of his that the film uses

One man all the way: his throat is SMALL times as long as that of a tall man, he always talks a little pressed and rough."""
import numpy as np
import audio_inst as I
from audio_inst import SR, L, add, hp, lp, rng
from scipy.ndimage import gaussian_filter1d as blur
FR = 400                         # pictures of the mouth in a second
SMALL = 1.13                     # his mouth is shorter: all formants this much higher
#        F1    F2    F3   voice breath  (Hz for a tall man, from books on phonetics, by heart)
MOUTH = dict(a=(760, 1180, 2500, 1.0, 0.0), A=(880, 1380, 2650, 1.0, 0.0), o=(480, 860, 2400, 0.9, 0.0), O=(600, 920, 2450, 1.0, 0.0), u=(320, 800, 2250, 0.75, 0.0), e=(500, 1820, 2500, 0.9, 0.0), E=(620, 1720, 2480, 0.95, 0.0),
             i=(290, 2250, 2950, 0.7, 0.0), y=(280, 2150, 2900, 0.5, 0.0), w=(310, 640, 2200, 0.45, 0.0), l=(370, 1050, 2650, 0.5, 0.0), r=(430, 1180, 1620, 0.55, 0.0), at=(500, 1400, 2450, 0.8, 0.0),
             m=(260, 1000, 2150, 0.32, 0.0), n=(270, 1500, 2450, 0.32, 0.0), N=(290, 1950, 2500, 0.34, 0.0), h=(None, None, None, 0.05, 1.0), b=(220, 750, 2150, 0.10, 0.0), d=(230, 1650, 2550, 0.10, 0.0), g=(230, 1900, 2300, 0.10, 0.0), p=(300, 800, 2200, 0.0, 0.0), t=(300, 1700, 2600, 0.0, 0.0), k=(300, 1800, 2300, 0.0, 0.0), _=(None, None, None, 0.0, 0.0))
NOSE = "mnN"
POP = dict(b=(900, 0.25), d=(3200, 0.3), g=(1900, 0.3), p=(1000, 0.7), t=(4200, 0.7), k=(2000, 0.7))          # where the little burst lies when the mouth opens, how strong


def parse(s):
    out = []
    for q in s.split(): a = q.split(":"); out.append((a[0], float(a[1]), float(a[2]) if len(a) > 2 else 1.0))
    return out


def tract(f, F, B):
    """how much the mouth lets through at the frequencies f (rows) for its shapes F, B (columns: time): complex, a chain of resonances"""
    s = 1j * f; H = 1.0
    for i in range(F.shape[0]): H = H * F[i] ** 2 / (F[i] ** 2 + s * B[i] + s * s)
    return H


def say(sounds, pitch, r, effort=0.5, rough=0.25, breath=0.12, vib=(5.5, 0.0), open_=1.0, slur=0.020, tail=0.10, jaw=1.0, wander=0.012):
    """effort 0..1: from talking to shouting (brighter, overtones up to 8 kHz); rough 0..1: the folds stumble, every second swing is weaker, a growl; breath: air between them;
    vib: (times a second, how far); jaw: mouth wider open than normal. pitch, effort, rough, breath, jaw may be numbers or [(second, value), ...]"""
    P = parse(sounds) if isinstance(sounds, str) else sounds; T = sum(q[1] for q in P); n = int((T + tail) * SR); K = int((T + tail) * FR) + 2; tk = np.arange(K) / FR; t = np.arange(n) / SR
    line = lambda v: np.interp(tk, *zip(*v)) if isinstance(v, (list, tuple)) else np.full(K, float(v)); wide = lambda v: np.interp(t, tk, v)
    # the way of the mouth
    F = np.zeros((3, K)); av, ah, nose = np.zeros(K), np.zeros(K), np.zeros(K); known = [q[0] for q in P if MOUTH[q[0]][0]]; last = MOUTH[known[0]][:3] if known else MOUTH["at"][:3]; at = 0.0; pops = []
    for i, (p, d, g) in enumerate(P):
        m = MOUTH[p]; shape = m[:3] if m[0] else next((MOUTH[q[0]][:3] for q in P[i + 1:] if MOUTH[q[0]][0]), last); last = shape; a, b = int(at * FR), int((at + d) * FR) + 1; F[:, a:] = np.array(shape)[:, None]; av[a:b] = m[3] * g; av[b:] = 0; ah[a:b] = m[4] * g; ah[b:] = 0; nose[a:b] = p in NOSE; nose[b:] = 0
        if p in POP: pops.append((at + d, *POP[p], g))
        at += d
    F = np.exp(blur(np.log(F), slur * FR, axis=1, mode="nearest")); av = blur(av, 0.012 * FR); ah = blur(ah, 0.014 * FR); nose = blur(nose, 0.012 * FR); ef, ro, br, ja = line(effort), line(rough), line(breath), line(jaw); wob = lambda s, sec: np.interp(tk, t[::120], I.slow(n, sec, r)[::120]) * s
    F = F * SMALL; F[0] *= ja * (1 + 0.10 * ef); F = F * (1 + np.stack([wob(0.025, 0.09), wob(0.02, 0.11), wob(0.015, 0.13)]))
    f0 = line(pitch); f0 = f0 * (1 + vib[1] * np.sin(2 * np.pi * np.cumsum(vib[0] * (1 + wob(0.10, 0.3))) / FR) * np.clip((tk - 0.25) / 0.35, 0, 1)) * (1 + wob(wander, 0.06) + wob(1.4 * wander, 0.25)); F[0] = np.maximum(F[0], f0 * 0.98)                                      # who shouts high opens the mouth so far that the first resonance stays over the note
    G = np.concatenate([F, [np.full(K, 3500.0 * SMALL), np.full(K, 4500.0 * SMALL), np.full(K, 5700.0 * SMALL), np.full(K, 7000.0 * SMALL)]]); B = np.stack([(75 + 0.06 * F[0]) * (1 + 2.2 * nose + 0.5 * ef), (90 + 0.035 * F[1]) * (1 + 1.6 * nose), (130 + 0.03 * F[2]) * (1 + nose), np.full(K, 260.0), np.full(K, 380.0), np.full(K, 520.0), np.full(K, 750.0)])
    # the folds
    fs = wide(f0) * (1 + 0.006 * I.slow(n, 0.004, r) * (0.5 + 2 * wide(ro))); ph = np.cumsum(fs) / SR; amp = wide(av) * (1 + 0.10 * I.slow(n, 0.012, r) + 0.08 * I.slow(n, 0.07, r)); x = np.zeros(n); kmax = int(min(90, 10500 / f0.min()))
    stumble = np.clip(wide(ro) * (0.75 + 0.6 * I.slow(n, 0.10, r)), 0, 0.95); sub = 1 - stumble * (0.5 + 0.5 * np.cos(np.pi * 2 * (ph / 2 + 0.05 * I.slow(n, 0.03, r)))) * 0.85 - 0.35 * stumble * np.clip(I.slow(n, 0.006, r), -1, 1)              # every second swing weaker: that is a growl
    rat = np.cumsum(78 + 22 * I.slow(n, 0.05, r)) / SR; sub = sub * (1 - 0.55 * wide(ro) * np.clip(0.5 + 0.5 * np.sin(2 * np.pi * rat) + 0.35 * I.slow(n, 0.008, r), 0, 1.3))                       # and a rattle about 80 times a second, uneven: what makes a scream raw
    for k in range(1, kmax + 1):
        f = k * f0
        if f.min() > 10500: break
        fc = 420 + 2300 * ef ** 1.5; src = (f / 300.0) / (1 + (f / fc) ** 2) * np.exp(-f / (5200 + 9000 * ef)) * (f < 10800) / (1 + nose * (f / 1300.0) ** 2); src = src * (1 + 2.2 * ef ** 3 * np.exp(-(np.log2(f / 3300.0) / 0.55) ** 2))          # who shouts makes the throat narrow over the folds: that lifts 2.5 to 4.5 kHz, where we hear best
        H = tract(f, G, B) * src; H = blur(H.real, 1.2) + 1j * blur(H.imag, 1.2); w = 2 * np.pi * k * ph + 0.5 * k ** 0.5 + (0.03 + 0.10 * stumble) * min(k, 12) ** 0.5 * I.slow(n, 0.009, r); x += wide(H.real) * np.cos(w) - wide(H.imag) * np.sin(w)
    x *= amp * sub; ref = np.sqrt(np.mean(x[np.abs(amp) > 0.2] ** 2)) if (amp > 0.2).any() else 1.0
    # the breath, in the rhythm of the folds
    Gt = lambda f, q: np.abs(tract(f, np.stack([np.interp(q[0], tk, g) for g in G])[:, None, :], np.stack([np.interp(q[0], tk, b * 1.7) for b in B])[:, None, :])) * f / (f + 900.0) * np.exp(-f / 9000.0)
    a = L.tvnoise(n, r, Gt); a = a / (L.rms(a) + 1e-9); beat = 0.45 + 0.55 * (0.5 + 0.5 * np.cos(2 * np.pi * ph)) ** 1.5; air = a * (wide(br) * amp * beat * (1 + 0.8 * stumble) + 0.55 * wide(ah)); y = x / (ref + 1e-9) + air
    for s, c, g, q in pops: m = int(0.030 * SR); u = np.arange(m) / SR; z = L.tvnoise(m, r, lambda f, _: L.hump(f, c, 9, 9)) * np.exp(-u / 0.006); add(y, s - 0.004, z / (np.abs(z).max() + 1e-9), g * q * 1.6)
    e = np.minimum(1, t / 0.008) * np.clip((T + tail - t) / 0.05, 0, 1); y = hp(y * e, 85); drive = 0.18 + 0.30 * wide(ef); y = np.tanh(y * drive) / 0.45; return y / (np.abs(y).max() + 1e-9)


# ------------------------------------------------------------------------------------------------ the scream, three ways
def away(x, start, sec, far=0.06):
    """he flies off: softer and duller, and the note sinks a little"""
    n = len(x); u = np.clip((np.arange(n) / SR - start) / sec, 0, 1); d = 1 / (1 + (1 / far - 1) * u ** 1.6); k = u ** 0.8; return x * d * (1 - k) + lp(x, 1500, 1) * d * k * 1.3


def scream_a(r):
    """a: straight and long. Breaks out at once, stands high with a wide wobble, then falls and falls"""
    return away(say("h:.05 A:1.5 a:1.2 a:.75:.9", [(0, 300), (.10, 520), (.28, 655), (.9, 640), (1.7, 520), (2.6, 370), (3.5, 235)], r, effort=[(0, .8), (.2, 1), (1.6, .9), (3.5, .4)], rough=[(0, .75), (.35, .45), (1.4, .22), (2.6, .30), (3.5, .5)], breath=[(0, .30), (1, .22), (3.5, .35)], vib=(6.2, .045), jaw=1.05, slur=.13), 1.0, 2.5)
def scream_b(r):
    """b: he turns over and over in the air: the scream swings up and down, louder when his face is towards us"""
    T = 3.5; P, S, t = [], [], 0.0; turn = 1.9
    pts = np.linspace(0, T, 90); base = np.interp(pts, [0, .12, .3, 1.2, 2.4, 3.5], [310, 540, 640, 590, 430, 270]); spin = np.sin(2 * np.pi * turn * (pts - .3)) * np.clip((pts - .3) / .5, 0, 1); x = say("h:.04 A:.75 a:.30 A:.35 a:.30 A:.35 a:.45 O:.45 o:.5:.9", list(zip(pts, base * (1 + .115 * spin))), r, effort=[(0, .85), (.2, 1), (2, .85), (3.5, .45)], rough=[(0, .8), (.3, .5), (1.5, .3), (3.5, .45)], breath=.24, vib=(6.6, .025), jaw=1.05, slur=.07)
    u = np.arange(len(x)) / SR; s = np.sin(2 * np.pi * turn * (u - .3)) * np.clip((u - .3) / .5, 0, 1); g = 0.72 + 0.28 * s; return away(x * g + lp(x, 1300, 1) * (1 - g) * 0.9, 1.0, 2.5)
def scream_c(r):
    """c: his voice breaks. Hoarse "WAAA", tips over into a thin high squeal, breaks down again and falls"""
    a = say("w:.05 A:.62", [(0, 260), (.12, 470), (.45, 560), (.67, 600)], r, effort=1.0, rough=[(0, .9), (.6, .7)], breath=.30, vib=(6, .02), jaw=1.08, tail=.03); b = say("A:.30 a:.55", [(0, 900), (.12, 985), (.5, 930), (.85, 760)], r, effort=.75, rough=.08, breath=.30, vib=(7.2, .05), jaw=1.0, tail=.03); c = say("A:.65 a:.75 a:.60:.9", [(0, 540), (.3, 520), (1.1, 400), (2.0, 225)], r, effort=[(0, .95), (2, .4)], rough=[(0, .8), (.5, .4), (2, .5)], breath=.26, vib=(6.2, .045), jaw=1.05)
    y = np.zeros(int(3.6 * SR)); add(y, 0, a); add(y, .665, b * .75); add(y, 1.50, c); return away(y, 1.1, 2.4)


# ------------------------------------------------------------------------------------------------ everything else
def hnng(r):
    """he pulls with everything he has: lips shut, the note climbs, it trembles more and more"""
    T = 1.9; x = say("h:.05:.6 at:.10 N:1.75", [(0, 150), (.2, 172), (1.0, 215), (1.6, 285), (1.9, 330)], r, effort=[(0, .5), (1.9, .95)], rough=[(0, .35), (1.0, .55), (1.9, .85)], breath=.10, vib=(9.5, .035), tail=.06, wander=.03); u = np.arange(len(x)) / SR; return x * (0.55 + 0.45 * u / T) * (1 + 0.22 * np.sin(2 * np.pi * 11 * u + I.slow(len(x), .1, r)) * np.clip(u / T, 0, 1))
def noooo(r):
    """Noooo!"""
    return say("n:.10 o:.20 O:.45 o:.70 u:.25:.7", [(0, 190), (.15, 330), (.4, 410), (.9, 370), (1.5, 240), (1.75, 190)], r, effort=[(0, .6), (.3, .9), (1.7, .5)], rough=[(0, .3), (.4, .45), (1.7, .4)], breath=.16, vib=(5.8, .035), jaw=1.05)
def uh_oh(r):
    """Uh oh: two small notes, the second lower, a stop between them"""
    return say("at:.13 _:.09 o:.24 u:.08:.6", [(0, 262), (.13, 250), (.22, 212), (.36, 200), (.54, 172)], r, effort=.35, rough=.22, breath=.14, tail=.05)
def hup(r):
    """Hup!"""
    return say("h:.06 a:.14 p:.03", [(0, 210), (.10, 300), (.20, 260)], r, effort=.75, rough=.4, breath=.2, slur=.012, tail=.05)
def heave(r):
    """Heave.. (long, pulling)"""
    return say("h:.07 i:.42 b:.05:.8", [(0, 170), (.15, 215), (.45, 238), (.54, 200)], r, effort=.65, rough=.45, breath=.16, vib=(6, .015))
def ho(r):
    """.. ho!"""
    return say("h:.06 o:.26 u:.06:.6", [(0, 190), (.10, 185), (.38, 140)], r, effort=.7, rough=.5, breath=.18)
def whoa(r):
    """Whoa!"""
    return say("w:.07 o:.10 O:.26 a:.16 o:.10:.7", [(0, 200), (.18, 420), (.35, 445), (.69, 250)], r, effort=.8, rough=.4, breath=.18, vib=(7, .02))
def ha(r):
    """Ha!"""
    return say("h:.07 a:.20:1 a:.05:.5", [(0, 240), (.12, 290), (.32, 215)], r, effort=.65, rough=.35, breath=.2)
def hm(r):
    """Hm? (a question, lips shut)"""
    return say("h:.04:.5 m:.34", [(0, 150), (.15, 145), (.38, 235)], r, effort=.3, rough=.2, breath=.12, tail=.05)
def oi(r):
    """Oi!"""
    return say("O:.16 e:.05 i:.16", [(0, 230), (.12, 320), (.37, 260)], r, effort=.8, rough=.4, breath=.15)


SYL = ("b a", "m at", "n a", "d o", "w at", "l i", "g u", "m O", "b r E", "y a", "n i", "d at", "h o", "r at", "w O", "m i")
def mumble(r, sec=1.6, mood=0.0, base=165.0):
    """he talks to himself: nonsense with the tune of speech. mood -1 grumbles (low, falling), 0 tells, 1 asks (the end goes up)"""
    S, pit, t = [], [(0, base * 1.12)], 0.0
    while t < sec - 0.12:
        w = int(r.integers(2, 5)); big = int(r.integers(0, w))
        for i in range(w):
            if t > sec - 0.12: break
            q = SYL[int(r.integers(0, len(SYL)))].split(); d = (0.16 if i == big else 0.105) * r.uniform(.85, 1.2)
            for p in q[:-1]: S.append((p, 0.045 * r.uniform(.8, 1.2), .9)); t += S[-1][1]
            S.append((q[-1], d, 1.0 if i == big else .72)); pit.append((t + d / 2, base * (1.25 if i == big else 1.0) * (1.08 - 0.20 * t / sec) * r.uniform(.95, 1.06))); t += d
        S.append((("m", "_")[int(r.integers(0, 2))], .07, .6)); t += .07
    pit.append((t, base * (0.72 if mood < 0 else 1.55 if mood > 0 else 0.82))); return say(S, pit, r, effort=.32 + .1 * abs(mood), rough=.30 + .25 * (mood < 0), breath=.13, slur=.016)


def hum(r, form="1 2", B=1.3, up=-12):
    """he hums our tune, pleased with himself, lips shut, slides into the notes a little"""
    import audio_tune as M
    b = [int(q) for q in form.split()]; e = B / 6; S, pit, t = [], [], 0.0
    for q in b:
        for s, note, k in M.melody(q): d = k * e; f = I.hz(note) * 2 ** (up / 12); pit += [(t + 0.045, f), (t + d - 0.03, f * r.uniform(.992, 1.006))]; S += [("m", 0.05, .55), ("m", max(d - 0.05, .03), 1.0)]; t += d
    return say(S, pit, r, effort=.30, rough=.14, breath=.10, vib=(5.4, .012), slur=.02, wander=.006)


VOICE = dict(scream_a=scream_a, scream_b=scream_b, scream_c=scream_c, hnng=hnng, noooo=noooo, uh_oh=uh_oh, hup=hup, heave=heave, ho=ho, whoa=whoa, ha=ha, hm=hm, oi=oi, mumble=mumble, hum=hum)
def voice(name, r=None, **k): return VOICE[name](r or rng("voice", name), **k)


if __name__ == "__main__":
    import os, sys, wave
    out = sys.argv[1] if len(sys.argv) > 1 else "out/voice"; os.makedirs(out, exist_ok=True)
    for q in sys.argv[2:] or VOICE:
        x = voice(q) * 0.8; w = wave.open(os.path.join(out, q + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.r_[x, np.zeros(2400)] * 32767).astype("<i2").tobytes()); w.close(); print(q, "%.2f s" % (len(x) / SR))
