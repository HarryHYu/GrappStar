"""The sound of the cuts: the tracks of the films, laid where cut15.py, cut60.py and loop.py put their pictures, one bed of air without a gap under all of them, and the music."""
import numpy as np
from . import cues as C, lib as L, music as M, tracks as T
from .lib import SR, db, smooth
F = SR // C.FPS
SOFT = dict(a_draw=-2.0, b_shot=1.5, c_flight=-2.0, d_righting=-1.0, e_drills=-4.5, f_pull=-0.5, g_home=-4.0, h_build_dart=-2.0, i_build_launcher=-3.0)          # dB against the film on its own: with music under it, and one next to the other


def lay(name):
    """[(film, first frame, frames, fade into the next, place in the cut)], frames"""
    q = C.cut(name); out, at = [], 0
    for f, a, n, x in q[0]: out.append((f, a, n, x, at)); at += n - x
    return out, q[1]


def machine(name, L0, n, cache):
    """all sounds of the machines, without air. A fade in the picture is a fade in the sound; at a hard cut the old picture's sound rings on for a moment, as in every film"""
    Y = np.zeros((n + 2 * SR, 2)); parts = []; was = 0
    for f, a, k, x, at in L0:
        if C.first_of(f) in T.LUFS:
            if f not in cache: p = []; cache[f] = (T.sounds(f, None, p), p)
            X, p = cache[f]; b = min(a * F + k * F + int(0.30 * SR), len(X)); y = X[a * F:b].copy() * db(SOFT.get(C.first_of(f), -2.0)); i = was * F if was else int(0.006 * SR); y[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None]; e = k * F
            if x: y = y[:e]; y[-x * F:] *= np.cos(np.linspace(0, np.pi / 2, x * F))[:, None]
            else: m = len(y) - e; y[e:] *= (0.7 * np.linspace(1, 0, m) ** 2.5)[:, None]
            Y[at * F:at * F + len(y)] += y; parts += [((at - a) / C.FPS + t, w) for t, w in p if a / C.FPS <= t < (a + k) / C.FPS]
        was = x
    return Y, sorted(parts)


def ground(L0, n):
    """air for the pictures outside, the quiet room for those in the studio, sliding into each other; at the end card it goes away slowly"""
    out = np.zeros(n)
    for f, a, k, x, at in L0: out[at * F:(at + k) * F] = 0 if f.startswith(("h_", "i_", "j_", "k_", "turn", "launcher_", "dart_")) else 1
    e = L0[-1][4] / C.FPS if L0[-1][0] == "end" else 1e9; out = smooth(out, 0.10); t = np.arange(n) / SR; gone = np.clip(1 - (t - e - 0.3) / 1.8, 0, 1)[:, None]; g = lambda q: np.sin(q * np.pi / 2)[:, None]; return (T.air(n, 2.0) * g(out) * db(T.AIR + 20) + L.room(n) * g(1 - out) * db(T.ROOM + 20)) * gone


def times(L0, n):
    """the moments the music is written to"""
    at = {C.first_of(q[0]): (q[4], q[1], q[0]) for q in reversed(L0)}; B = C.Film(at["b_shot"][2]); P = C.Film(at["f_pull"][2]); s = lambda f, x: (at[f][0] + x - at[f][1]) / C.FPS; rel, stop = B.at(B.e["release"]) * C.FPS, B.at(B.e["home"]) * C.FPS + 3; end = at["end"][0] / C.FPS
    return dict(start=0.0, drawn=s("b_shot", max(rel, at["b_shot"][1])), stop=s("b_shot", stop), sky=at["c_flight"][0] / C.FPS, ground=at["d_righting"][0] / C.FPS, drills=at["e_drills"][0] / C.FPS, pull=at["f_pull"][0] / C.FPS, tight=s("f_pull", P.at(P.e["tension40"]) * C.FPS), home=at["g_home"][0] / C.FPS if "g_home" in at else end, end=end, sec=n / SR)


MUSIC = -21.5          # LUFS of the music on its own


def make(name, cache=None, stems=None):
    """-> (two channels, dB the limiter held, moments)"""
    cache = {} if cache is None else cache; L0, frames = lay(name); n = frames * F
    if name == "loop_shot":                                                         # runs in a circle: the last half second fades into the first, as in the picture
        x = C.cut(name)[2] * F; Y, p = machine(name, L0, n + x, cache); Y = Y[:n + x] + ground(L0, n + x); u = np.linspace(0, np.pi / 2, x)[:, None]; Z = Y[x:].copy(); Z[-x:] = Y[n:n + x] * np.cos(u) + Y[:x] * np.sin(u); Z = Z * db(-20 - L.loudness(Z)); q, held = T.finish(np.r_[Z, Z, Z]); return q[n:2 * n], held, [(t - x / SR, w) for t, w in p if t * SR > x]
    S, p = machine(name, L0, n, cache); S = S[:n]; tm = times(L0, n); m = M.play(n, M.score(tm)); m *= db(MUSIC - L.loudness(m)); e = np.sqrt(smooth(S.mean(1) ** 2, 0.12)); duck = smooth(db(-np.clip(20 * np.log10(e / db(-27) + 1e-6), 0, 6) * 0.6), 0.10)[:, None]          # the music steps back a little when a machine is loud
    A = ground(L0, n); X = S + m * duck + A
    if stems is not None: stems.update(machine=S, music=m * duck, air=A, times=tm)
    for _ in range(3): X = X * db(-16 - L.loudness(X)); X, held = T.finish(X, -1.8)
    e = n - int(1.4 * SR); X[e:] *= (np.cos(np.linspace(0, np.pi / 2, n - e)) ** 0.8)[:, None]; return L.ends(X, 0.012, 0.10), held, p + [(v, "# " + k) for k, v in tm.items()]
