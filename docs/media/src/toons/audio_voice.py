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
def push(r, sec, a, b, hard, crack=False):
    """one push with shut lips from a to b Hz; crack: at the top the voice tips over and the mouth opens"""
    k = f"h:.03:.5 at:.05:.45 N:{sec:.2f}" + (" E:.09:.42 _:.03:.3" if crack else ""); T = sec + .08; pit = [(0, a), (.10, a * 1.06), (.6 * T, .4 * a + .6 * b), (T, b)] + ([(T + .03, b * 1.75), (T + .12, b * 1.45)] if crack else []); x = say(k, pit, r, effort=[(0, .45 * hard), (T, hard)], rough=[(0, .25), (T, .35 + .5 * hard)], breath=.12, vib=(r.uniform(8, 11), .03), tail=.05, wander=.035); n = len(x); u = np.arange(n) / SR; tr = 10 + 2.5 * I.slow(n, .15, r); return x * (.5 + .5 * np.clip(u / T, 0, 1) ** 1.3) * (1 + .30 * hard * np.sin(2 * np.pi * np.cumsum(tr) / SR) * np.clip(u / T, 0, 1))
def gasp(r, sec=.22): return say(f"h:{sec:.2f}", [(0, 200), (sec, 260)], r, effort=.3, breath=.5, tail=.03)
def join(*q):
    """[(second, sound, strength)]"""
    n = max(int(t * SR) + len(x) for t, x, _ in q); y = np.zeros(n); [add(y, t, x, g) for t, x, g in q]; return y / (np.abs(y).max() + 1e-9)
def hnng(r, sec=2.3):
    """he pulls with everything he has: three pushes, every one stronger, a quick breath between them; at the top his voice cracks"""
    k = sec / 2.3; return join((0, push(r, .42 * k, 140, 168, .5), .45), (.52 * k, gasp(r, .16), .16), (.70 * k, push(r, .50 * k, 150, 205, .72), .68), (1.30 * k, gasp(r, .14), .20), (1.46 * k, push(r, .62 * k, 165, 290, 1.0, True), 1.0))
def hn(r, up=1.0):
    """one short pull"""
    return push(r, .17, 165 * up, 205 * up, .6)
def mm(r, f=230.0, sec=.20):
    """lips shut, cheeks full: a tiny pressed squeak"""
    return say(f"m:{sec:.2f}", [(0, f), (.4 * sec, f * 1.35), (sec, f * 1.12)], r, effort=.5, rough=.35, breath=.04, vib=(12, .03), tail=.04)
def heave_ho(r):
    """Heave - ho, through his teeth, pleased with himself"""
    return join((0, say("m:.10 N:.24 m:.08", [(0, 175), (.2, 218), (.42, 205)], r, effort=.45, rough=.4, breath=.12), .8), (.60, say("m:.08 N:.18", [(0, 180), (.26, 138)], r, effort=.5, rough=.5, breath=.14), 1.0))
def oof(r, big=1.0):
    """the air is knocked out of him"""
    return say(f"at:.03 u:{.10 * big:.2f} h:{.10 * big:.2f}:.8", [(0, 230 * big), (.05, 190), (.2, 120)], r, effort=.7 * big, rough=.7, breath=.55, tail=.05)
def rattle(r, sec=.55):
    """ah-ah-ah, shaken by the ground"""
    P, S, t = [], [], 0.0
    while t < sec: d = r.uniform(.045, .07); S += [("a", d, 1 - .4 * t / sec), ("h", .025, .5)]; P += [(t, 260 - 90 * t / sec), (t + d, 215 - 80 * t / sec)]; t += d + .025
    return say(S, P, r, effort=.6, rough=.5, breath=.25, slur=.008, tail=.05)
def moan(r, sec=.60): return say(f"o:{.45 * sec:.2f} u:{.35 * sec:.2f} o:{.2 * sec:.2f}:.6", [(0, 150), (.3 * sec, 205), (.6 * sec, 165), (sec, 130)], r, effort=.3, rough=.3, breath=.22, vib=(5, .05))
def groan(r, sec=.55): return say(f"N:{.3 * sec:.2f} at:{.4 * sec:.2f} o:{.3 * sec:.2f}:.7", [(0, 105), (.4 * sec, 142), (sec, 92)], r, effort=.4, rough=.75, breath=.2)
def hup_long(r): return join((0, hup(r), 1.0), (.30, push(r, .18, 170, 150, .5), .45))
def uh_oh_slow(r):
    """Uh oh, while time gets slower: lower and longer"""
    return say("at:.14 _:.10 o:.42 u:.10:.6", [(0, 265), (.14, 250), (.23, 205), (.40, 185), (.66, 92), (.78, 80)], r, effort=.45, rough=[(0, .2), (.7, .55)], breath=.16, tail=.04)
def visor(r): return say("i:.20", [(0, 420), (.12, 700), (.2, 790)], r, effort=.5, rough=.15, breath=.2, slur=.01, tail=.02)
def waaah(r, sec=1.4):
    """the start of scream c, and off he goes, turning over"""
    t = np.linspace(0, sec, 40); base = np.interp(t, [0, .10, .30, .45, sec], [280, 480, 590, 760, 300]); sp = np.sin(2 * np.pi * 3.1 * t) * np.clip(t / .4, 0, 1); x = say(f"w:.05 A:.40 a:{sec - .70:.2f} a:.25:.8", list(zip(t, base * (1 + .13 * sp))), r, effort=[(0, 1), (sec, .5)], rough=[(0, .9), (.5, .4), (sec, .5)], breath=.28, vib=(7, .02), jaw=1.05, slur=.06); u = np.arange(len(x)) / SR; g = .75 + .25 * np.sin(2 * np.pi * 3.1 * u) * np.clip(u / .4, 0, 1); return away(x * g, .45, sec - .4, .10)
def heh(r):
    """a small ashamed laugh"""
    return say("h:.05:.6 E:.08 h:.05:.6 E:.09 h:.05:.5 at:.08:.7", [(0, 225), (.10, 240), (.24, 215), (.38, 178)], r, effort=.35, rough=.3, breath=.25, slur=.01)
def cut(x, sec, fade=.012): n = min(int(sec * SR), len(x)); m = int(fade * SR); y = x[:n].copy(); y[-m:] *= np.linspace(1, 0, m); return y
def aaah(r):
    """very pleased"""
    return say("h:.04:.5 a:.26 a:.15:.7", [(0, 205), (.12, 232), (.45, 150)], r, effort=.3, rough=.25, breath=.25, vib=(5, .01))
def hng_q(r): return say("N:.07 E:.05", [(0, 270), (.12, 330)], r, effort=.6, rough=.4, breath=.15, tail=.02)
def noo_cut(r):
    """Noooo! with everything, broken off dead"""
    return cut(say("n:.07 o:.13 O:.48", [(0, 240), (.12, 390), (.35, 470), (.68, 500)], r, effort=[(0, .7), (.3, 1)], rough=[(0, .4), (.6, .6)], breath=.2, vib=(6.5, .02), jaw=1.05), .58)
def noo_slow(r):
    """the same, while time nearly stands still: deep and long"""
    return cut(L.resample(noo_cut(r), 2.6)[int(.25 * SR):], .42, .03)
def ooh_slow(r, sec=2.0):
    """slow motion: a very deep stretched Oooohhh that slides up"""
    x = say(f"u:{.3 * sec / 2.6:.2f} o:{.4 * sec / 2.6:.2f} O:{.3 * sec / 2.6:.2f}", [(0, 170), (.4 * sec / 2.6, 190), (sec / 2.6, 330)], r, effort=[(0, .5), (sec / 2.6, .9)], rough=.5, breath=.25, vib=(9, .03), tail=.03); return cut(L.resample(x, 2.6), sec, .05)
def scream_past(r, sec=1.3, at=.21):
    """he comes at us screaming, passes at `at` seconds, then the note drops and he gets small behind us"""
    t = np.linspace(0, sec + .1, 60); f = np.interp(t, [0, .10, .5, sec], [560, 640, 590, 420]); d = 1.16 - .34 / (1 + np.exp(-(t - at) / .035)); x = say(f"A:.55 a:{sec - .55:.2f}", list(zip(t, f * d)), r, effort=[(0, 1), (sec, .7)], rough=[(0, .7), (.4, .45), (sec, .4)], breath=.25, vib=(7, .025), jaw=1.05, slur=.10); u = np.arange(len(x)) / SR; g = np.where(u < at, .45 + .55 * (u / at) ** 2, 1 / (1 + (np.maximum(u - at, 0) / .20) ** 1.7)); return x * g
def scream_slow(r, sec=2.717, mouth=1.09, wide=1.38, by=2.6):
    """mo3b: the yank in slow motion, one long sound: a deep Ooooh, from `mouth` on his mouth opens, at `wide` it is wide open and the deep scream climbs and grows until time snaps back at `sec`"""
    q = lambda t: t / by; T, m, w = q(sec), q(mouth), q(wide); x = say(f"u:{.6 * m:.3f} o:{.4 * m:.3f} O:{w - m:.3f} A:{T - w + .06:.3f}", [(0, 175), (.5 * m, 160), (m, 215), (w, 380), (T, 900)], r, effort=[(0, .45), (m, .6), (w, .9), (T, 1)], rough=[(0, .4), (w, .65), (T, .4)], breath=[(0, .22), (T, .28)], vib=(12, .035), jaw=[(0, 1), (w, 1.08)], slur=.03, tail=.03)
    x = cut(L.resample(x, by), sec, .012); t = np.arange(len(x)) / SR; p = np.arange(.15, sec - .14, .1)          # his helmet booms at some notes: how loud he comes out of it, every tenth of a second, is made to grow evenly
    from audio_fx import in_helmet
    for _ in range(2): h = in_helmet(x); l = [L.loudness(np.c_[h, h][int((a - .15) * SR):int((a + .15) * SR)]) for a in p]; x = x * 10 ** ((np.interp(t, [0, mouth, wide, sec], [-9, -6.5, -4, 0]) - np.interp(t, p, blur(np.array(l), .6, mode="nearest"))) / 20)
    return x / np.abs(x).max()
def scream_fly(r, sec=2.2, at=.13):
    """mo3b: time runs at full speed again. The scream snaps up, passes our ear at `at` seconds, its note drops, and he is a small voice far away"""
    t = np.linspace(0, sec + .1, 90); f = np.interp(t, [0, .06, .5, 1.3, sec], [600, 690, 650, 540, 400]); d = 1.14 - .30 / (1 + np.exp(-(t - at) / .03)); x = say(f"A:.70 a:{sec - .70:.2f}", list(zip(t, f * d)), r, effort=[(0, 1), (sec, .7)], rough=[(0, .65), (.4, .4), (sec, .35)], breath=.25, vib=(6.5, .035), jaw=1.05, slur=.10)
    u = np.arange(len(x)) / SR; g = np.where(u < at, .75 + .25 * u / at, 1 / (1 + 3.6 * np.maximum(u - at, 0) ** 1.15))* 10 ** (-5.5 * np.clip((u - .85) / .7, 0, 1) / 20); k = np.clip((u - at) / .5, 0, 1); x = x * g * (1 - .75 * k) + lp(x, 1500, 1) * g * .75 * k; return x / np.abs(x).max()
def noooo_c(r):
    """en4b: Noooo! and then scream c, all the way out"""
    a = say("n:.08 o:.15 O:.55", [(0, 210), (.15, 350), (.5, 430), (.78, 480)], r, effort=[(0, .6), (.4, 1)], rough=[(0, .3), (.7, .6)], breath=.18, vib=(6, .025), tail=.03); return join((0, a, .8), (.80, scream_c(r), 1.0))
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


def hum(r, form="1 2", B=1.75, up=-12, stop=None):
    """he hums our tune, pleased with himself, and hums it right: every note of the melody, in time, in the key of the piano (Harry, 27 Dec: the old one missed a note in every bar on purpose, ran twice as fast as the music and put pom pom between, nobody knew the tune again).
    He slides a little into every note and takes a breath between the bars. B: seconds a bar. stop: something stops him, in the middle of a note"""
    import audio_tune as M
    b = [int(q) for q in form.split()]; e = B / 6; Q = []
    for z, q in enumerate(b):
        S, pit = [], []; notes = M.melody(q)
        for i, (s, note, k) in enumerate(notes):
            u = s * e; last = i == len(notes) - 1; d = k * e - (.17 if last and z < len(b) - 1 else 0); f = I.hz(note) * 2 ** (up / 12)
            S += [("m", .05, .30), ("m" if i % 2 else "n", d - .05, r.uniform(.9, 1.0))] + ([("_", .17, 0)] if last and z < len(b) - 1 else []); pit += [(u + .005, f * .972), (u + .05, f), (u + d - .012, f)]
        Q.append((z * B, say(S, pit, r, effort=.30, rough=.10, breath=.11, vib=(5.2, .007), slur=.018, wander=.003, tail=.04), r.uniform(.93, 1.0)))
        if z < len(b) - 1: Q.append(((z + 1) * B - .16, gasp(r, .13), .10))
    x = join(*Q); return x if stop is None else cut(x, stop)


def whistle(r, form="1 2 3 4 1 2", B=.92, up=24, stop=None, off=-1.05):
    """he whistles our tune instead of humming it, without thinking about it (Harry, 27 Dec: "more swingy like unintentional whistling vibrato between and on notes", and the high one has to be heard off).
    One pure tone with much breath round it. The short notes come late (swing), he slides from note to note, a loose uneven shake runs through notes and slides alike. The highest note of the tune is a
    stretch for him: he starts well under it, pushes, and never gets there. off: how far under it he ends, in half tones"""
    import audio_tune as M
    from scipy.signal import butter, sosfiltfilt
    b = [int(q) for q in form.split()]; e = B / 6; N = []; stop = stop or len(b) * B
    late = {1: .16, 2: .30, 4: .16, 5: .34}                                                                                                   # parts of an eighth that the light notes come late
    for z, q in enumerate(b):
        m = M.melody(q)
        for i, (s, note, k) in enumerate(m):
            u = z * B + (s + late.get(s, 0)) * e + r.uniform(-.010, .016); end = z % 2 == 1 and i == len(m) - 1
            if u < stop - .1: N.append([max(0, u), 0, 12 * np.log2(I.hz(note) / 440) + 69 + up, k, end, (z * B + (s + k) * e)])
    for i, q in enumerate(N): q[1] = min(q[5] - .13 if q[4] else N[i + 1][0] if i + 1 < len(N) else q[5], stop); q[4] = q[4] or q[1] >= stop
    soft = lambda x, f: sosfiltfilt(butter(1, f, "lp", fs=SR, output="sos"), x); rnd = lambda f: (lambda d: d / d.std())(soft(r.standard_normal(n), f))
    hi = max(q[2] for q in N); n = int(stop * SR); t = np.arange(n) / SR; p = np.full(n, N[0][2]); w = np.zeros(n); puff = np.zeros(n); deep = np.zeros(n)
    for i, (u, v, m, k, end, _) in enumerate(N):
        first = i == 0 or N[i - 1][4]; s = np.maximum(t - u, 0); on = (t >= u) & (t <= v); high = m == hi and len(N) > 3; step = 0 if first else m - N[i - 1][2]; L = .15 if high else r.uniform(.075, .11) + .004 * abs(step)
        g = np.clip((t - u + .050) / L, 0, 1); g = g * g * (3 - 2 * g); lap = .16 * step * np.exp(-((s - L * .75) / .035) ** 2) * on * (not high)       # slides, and shoots a little past the note
        p = np.where(t >= u - .02, m - 4.0 * np.exp(-np.maximum(t - u, 0) / .026), p) if first else p * (1 - g) + m * g + lap
        if high: x = np.clip(s / max(v - u, .1), 0, 1); p = p + (t > u - .055) * g * (off - .45 * np.clip(1 - x / .55, 0, 1)) * np.clip((v + .05 - t) / .05, 0, 1)
        if end: p = p - 2.6 * np.clip((t - v + .13) / .13, 0, 1) ** 2 * (t <= v + .02)
        deep = np.maximum(deep, np.clip((t - u + .02) / .06, 0, 1) * (t <= v + .03) * ((.34 if high else .46 if k > 1 else .17) * r.uniform(.8, 1.2)))
        q = np.clip(s / .03, 0, 1) * np.clip((v - t) / (.09 if end else .012), 0, 1) * on * r.uniform(.78, 1.0) * (1 if first else 1 - .22 * np.exp(-s / .04)); w = np.maximum(w, q)
        if first: puff += np.exp(-((t - u - .004) / .022) ** 2)
    rate = 6.1 + .55 * rnd(1.2); shake = np.sin(2 * np.pi * np.cumsum(rate) / SR + r.uniform(0, 6)); deep = soft(deep, 12) * np.clip(1 + .30 * rnd(2.0), .35, 1.7)
    p = p + deep * shake + .08 * rnd(3); w = soft(w, 45) * (1 + .20 * deep / .5 * np.roll(shake, int(.02 * SR))) * (1 + .10 * rnd(14)); w = np.maximum(w, 0)
    ph = 2 * np.pi * np.cumsum(440 * 2 ** ((p - 69) / 12)) / SR; near = soft(r.standard_normal(n), 230) * np.cos(ph) + soft(r.standard_normal(n), 230) * np.sin(ph); near /= near.std()
    air = sosfiltfilt(butter(2, [1400, 7500], "bp", fs=SR, output="sos"), r.standard_normal(n)); air /= air.std(); blow_ = np.clip(soft(w, 9), 0, 1)
    return w * (np.sin(ph) + .035 * np.sin(2 * ph) + .012 * np.sin(3 * ph)) + .15 * (.25 * blow_ + .75 * w) * near + (.055 * (.4 * blow_ + .6 * w) + .12 * puff) * air


def whistle_ok(r=None, a=0.0, b=5.12):
    """the whistling Harry liked (27 Dec, "whistle is good"), always the same take; a, b: which seconds of it. A bar lasts 0.92 s"""
    x = whistle(rng("cue", "en4b_anchor", "man", 7), stop=5.12)[int(a * SR):int(b * SR)].copy(); m = int(.012 * SR); x[-m:] *= np.linspace(1, 0, m); x[:240] *= np.linspace(0, 1, 240); return x


REAL = {}
def real(r=None, cut=None):
    """a sound of a real man, not computed: voice/man_real.flac, all cut from one free recording (who and where: voice/README.md). cut: its name in voice/man_real.json"""
    import json, os, soundfile
    if not REAL: d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "voice", "man_real"); REAL["t"] = json.load(open(d + ".json")); REAL["x"] = soundfile.read(d + ".flac")[0]
    a, b = REAL["t"][cut]; return REAL["x"][a:b].astype(float)


VOICE = dict(whistle=whistle, whistle_ok=whistle_ok, real=real, hn=hn, mm=mm, heave_ho=heave_ho, oof=oof, rattle=rattle, moan=moan, groan=groan, hup_long=hup_long, uh_oh_slow=uh_oh_slow, visor=visor, waaah=waaah, heh=heh, noooo_c=noooo_c, aaah=aaah, hng_q=hng_q, noo_cut=noo_cut, noo_slow=noo_slow, ooh_slow=ooh_slow, scream_past=scream_past, scream_slow=scream_slow, scream_fly=scream_fly, push=push, gasp=gasp, scream_a=scream_a, scream_b=scream_b, scream_c=scream_c, hnng=hnng, noooo=noooo, uh_oh=uh_oh, hup=hup, heave=heave, ho=ho, whoa=whoa, ha=ha, hm=hm, oi=oi, mumble=mumble, hum=hum)
def voice(name, r=None, **k): return VOICE[name](r or rng("voice", name), **k)


if __name__ == "__main__":
    import os, sys, wave
    out = sys.argv[1] if len(sys.argv) > 1 else "out/voice"; os.makedirs(out, exist_ok=True)
    for q in sys.argv[2:] or VOICE:
        x = voice(q) * 0.8; w = wave.open(os.path.join(out, q + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.r_[x, np.zeros(2400)] * 32767).astype("<i2").tobytes()); w.close(); print(q, "%.2f s" % (len(x) / SR))
