"""The five short sounds of the film on the home page -> scene/sound/*.mp3. Everything is computed, nothing is recorded, with the parts of docs/media/src/sounds.
Real speed: bang starts a quarter of a second before the last tooth lets go and ends when the dart is away; land is the blow on the soil; drill, winch and dig are three seconds of a steady sound, js/sound.js lets them run in a circle.

    python sound.py        (numpy, scipy and ffmpeg, for example kedge/.venv/bin/python)"""
import os
import subprocess
import sys
import tempfile
import wave

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../docs/media/src"))
import numpy as np
from sounds.lib import SR, add, body, coil, conv, creak, db, field, hp, hump, in_place, knock, limit, loud, lp, mesh, motor, n20_case, rng, rush, slow, soil, teeth, thump, tvnoise, unit, wiper_case
from sounds.tracks import big_bodies, hull, mix

OUT = os.path.join(HERE, "../sound")
B, H = big_bodies(), hull()
line = lambda n, p: np.interp(np.arange(n) / SR, *zip(*p))
wide = lambda y, p=0.0: np.stack([y * (1 - .4 * p), y * (1 + .4 * p)], -1)


def bang():
    n, r = int(2.0 * SR), rng("bang, home page"); X = np.zeros((n, 2)); REL, HOME, SEP = .25, .305, .328
    put = lambda t, y, d, p=0.0: add(X, t, wide(y / (np.abs(y).max() + 1e-9) * db(d), p))
    low = mix((B["wall"], 1.0), (B["whole"], .8), (B["rail"], .6))
    for a in (.03, .11, .17, .22): put(a, creak(.05, r, 60, 120, B["wall"]), -27)                                          # the springs are drawn, plastic gives a little
    y = np.zeros(int(.5 * SR)); add(y, 0, knock(.00020, mix((B["gear"], 1.0), (B["sled"], 1.0), (B["wall"], .6)), r, .4), 1.0); add(y, .0021, knock(.00055, low, r, .3), 1.5); put(REL, y, -9, -.1)
    for j, dt in enumerate((0, .004, .007)): y = coil(1.2, r, t60=.6, pitch=1 + .013 * (j - 1)); put(REL + dt, hp(y, 95) * np.minimum(1, np.arange(len(y)) / (.004 * SR)), -16, .2 * (j - 1))
    rub = unit(body([150, 225, 320, 440, 600, 840], [.10, .085, .07, .05, .035, .025], [1, -.9, .8, -.6, .4, .25], .12))
    for a, d in ((HOME, 0), (HOME + .068, -9)):                                                                             # the sled meets its two rubber rings, and once more
        put(a, knock(.0009, mix((B["sled"], 1.0), (B["rail"], .7), (rub, .5)), r, .3), -4 + d); put(a + .001, knock(.0042, mix((rub, 1.0), (B["whole"], 1.2)), r, .05), -2 + d); put(a, thump(88, .16, r, .15), -3 + d); put(a + .003, hp(coil(.9, r, t60=.5), 95), -17 + d)
        y = np.zeros(int(.3 * SR)); j = .010
        while j < .15: add(y, j, knock(.0003, mix((B["lever"], 1), (B["small"], .8)), r), (1 - j / .17) * r.uniform(.3, 1)); j += r.uniform(.010, .026)
        put(a, y, -21 + d)
    t = np.arange(n) / SR; go = np.interp(t, [REL, HOME, SEP, .60, 1.0, 1.7], [0, .8, 1, .55, .25, 0]); y = rush(7.24 * go, r, c0=430.0); X += wide(y / np.abs(y).max() * db(-15), .5)                                  # air round the dart
    ln = np.interp(t, [REL, HOME, 1.2, 1.9], [0, 1, .6, 0]); ph = 2 * np.pi * np.cumsum(ln * 43) / SR; A = 1 + .42 * np.sin(ph) + .16 * np.sin(2 * ph + 1.1); y = tvnoise(n, r, lambda f, q: hump(f, 900 + 1100 * np.interp(q, t[::200], ln[::200]), 6.5, 9.0)) * ln ** 1.3 * A; X += wide(y / np.abs(y).max() * db(-22), -.4)         # the line runs off the drum
    y = soil(160 * np.exp(-np.maximum(t - HOME, 0) / .16) * (t > HOME), r, .4); X += y / np.abs(y).max() * db(-25)                                     # crumbs jump off the plate
    return in_place(X, field())


def land():
    n, r = int(1.1 * SR), rng("land, home page"); X = np.zeros((n, 2)); put = lambda t, y, d, p=0.0: add(X, t, wide(y / (np.abs(y).max() + 1e-9) * db(d), p)); t = np.arange(n) / SR
    put(.01, knock(.0022, H, r, .3), -7); put(.01, thump(98, .20, r, .5), -2); put(.13, knock(.0014, H, r, .3), -12, .2); put(.13, thump(120, .10, r, .4), -11, .2)
    y = soil(1500 * np.exp(-np.maximum(t - .01, 0) / .07) * (t > .01) + 420 * np.exp(-np.maximum(t - .14, 0) / .16) * (t > .14), r, .4, 0, .35, 1.7, .4, .8); X += y / np.abs(y).max() * db(-6)
    return in_place(X, field())


def drill():
    n, r = int(3.35 * SR), rng("drill, home page"); w = 95 * (1 + .03 * slow(n, .4, r)); y = lp(conv(motor(w, r, 12, 1, 95.0, tone=1.2, hiss=.5), n20_case()), 2800, 1); y2 = lp(conv(motor(w * 1.017, r, 12, 1, 95.0, tone=1.2, hiss=.5), n20_case()), 2800, 1)
    s = soil(np.clip(120 + 110 * slow(n, .22, r), 10, 500), r, .5, 0, .3, 1.9, .6, .5); return np.stack([y + .5 * y2, .5 * y + y2], -1) / np.abs(y).max() * db(-23) + s / np.abs(s).max() * db(-10)


def winch():
    n, r = int(3.35 * SR), rng("winch, home page"); w = 26 * (1 + .02 * slow(n, .5, r)); ang = np.cumsum(w / 50 * 360) / SR; y = loud(conv(motor(w, r, 12, 1, 25.0, tone=1.8, hiss=.5), wiper_case()), 0) + .5 * loud(mesh(teeth(ang, 16, .8, r, ref=12.0), mix((B["gear"], 1.0), (B["stand"], 1.0)), r, .0006), 0)
    X = wide(lp(y, 3400, 1)) / np.abs(y).max() * db(-12)
    for a in np.arange(.3, 2.9, .55) + r.uniform(-.15, .15, 5): add(X, a, wide(creak(r.uniform(.05, .11), r, 45, 85, B["wall"]) * db(-24), r.uniform(-.4, .4)))
    s = soil(np.clip(50 + 45 * slow(n, .3, r), 2, 300), r, .6, 0, .3, 2.2, .8, .7); return X + s / np.abs(s).max() * db(-20)


def dig():
    n, r = int(2.35 * SR), rng("dig, home page"); w = 60 * (1 + .05 * slow(n, .3, r)); y = lp(conv(motor(w, r, 12, 1, 60.0, tone=1.4, hiss=.5), wiper_case()), 2200, 1); beat = 1 + .55 * np.sin(2 * np.pi * np.cumsum(np.full(n, 30.0)) / SR)
    s = soil(np.clip(520 * beat + 240 * slow(n, .12, r), 20, 1600), r, .45, 0, .35, 1.9, .5, .8); return wide(y / np.abs(y).max() * db(-22)) + s / np.abs(s).max() * db(-9)


def save(name, X, kbit, top):
    X = X * db(top) / np.abs(X).max(); X = limit(X, top)[0]; q = np.round(np.clip(X, -1, 1) * 32767).astype("<i2"); f = os.path.join(OUT, name + ".mp3")
    with tempfile.TemporaryDirectory() as d:
        w = wave.open(d + "/a.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes()); w.close()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-nostdin", "-y", "-i", d + "/a.wav", "-ar", "44100", "-ac", "1" if name not in ("bang", "land") else "2", "-b:a", f"{kbit}k", "-map_metadata", "-1", f], check=True)
    print(f"{name}: {len(X) / SR:.2f} s, {os.path.getsize(f)} bytes, rms {20 * np.log10(np.sqrt((X ** 2).mean())):.1f} dB")


os.makedirs(OUT, exist_ok=True)
save("bang", bang(), 96, -1.5); save("land", land(), 80, -3)
for f in (drill, winch, dig): save(f.__name__, f(), 56, -8)
