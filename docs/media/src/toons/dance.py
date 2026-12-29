"""The machine dances to the student's song; the picture itself stands still (the student: shake the objects, not the whole screen). Needs no Blender. Clock: film_build.py (0 = the drop, beat.py).
On every beat the drum hits: every part that is at home jumps out the way it came in and springs back, it trembles between the beats, wheels and drills jerk round, two coloured lamps hit in turn from left and right behind.
On the half beats, where the tune plays, only the small things move. When the song stops, everything stands dead still.
All lengths are given as parts of the width of the picture (wide), so that a jump looks the same whether the eye is near or far."""
import math, functools
import beat
B = beat.BEAT; LAND = beat.at(beat.LAND); QUIET = LAND + beat.SILENT; EARLY = 0.012                # the hits of the song lie so much before the grid
def hard(n):
    """how hard beat n is hit: the fourth of a bar hardest, then the first"""
    return 1.5 if n in (0, beat.LAND) else 1.35 if n % 4 == 3 else 1.0 if n % 4 == 0 else 0.85
HITS = [(beat.at(n) - EARLY, hard(n), n) for n in range(0, beat.LAND + 16)]
HALF = [(beat.at(n + 0.5) - EARLY, 0.45, n) for n in range(0, beat.LAND + 15) if n != beat.LAND - 1]                    # the song holds its breath before the landing
PRE = [(beat.at(n) - EARLY, 0.22 + 0.10 * (n + 4), n) for n in range(-4, 0)]; PREH = [(beat.at(n + 0.5) - EARLY, 0.5 + 0.12 * (n + 4), n) for n in range(-4, -1)]      # while the song winds up: soft drums on the beats, bright ones between them (measured); only the light and the dust follow them
def spring(a, die=0.150, turn=0.36):
    """1 at the hit, back in, a little out again: gone after half a beat"""
    if a < 0 or a > 0.62: return 0.0
    v = math.exp(-a / die) * math.cos(6.2832 * a / turn); return v if v > 0 else 0.45 * v
def near(hits, t): return [h for h in hits if -0.001 <= t - h[0] < 0.62]
@functools.lru_cache(4096)
def swing(t, home=-9.0, k=0):
    """how far a part is out at the second t (about -0.4 .. 1.4). home: when it came home: it joins in with the next hit. k: its number: on the plain beats the even and the odd ones take turns, on the hard ones all go"""
    s = sum(w * (1.0 if w > 0.99 or (n + k) % 2 == 0 else 0.45) * spring(t - h) for h, w, n in near(HITS, t) if h > home + 0.10)
    return s + sum(w * (1.0 if k % 3 == 0 else 0.25) * spring(t - h, 0.09, 0.22) for h, w, n in near(HALF, t) if h > home + 0.10)
def loud(t):
    """how strong the drum still sounds (0 .. 1.5): for lamps, trembling, glow"""
    return max([w * math.exp(-(t - h) / 0.17) for h, w, n in near(HITS, t)] or [0.0]) if t < QUIET else 0.0
def leap(t):
    """1 on a hit, sinks back until the next one: the whole machine jumps at the eye"""
    return sum(w * math.exp(-(t - h) / 0.125) for h, w, n in near(HITS, t)) if t < QUIET else 0.0
def side(t, s):
    """the lamp of side s (0, 1): hit on every second beat, a little on the half beats"""
    return 0.0 if t > QUIET else sum(w * math.exp(-(t - h) / 0.13) for h, w, n in near(HITS if t > -0.1 else PRE, t) if n % 2 == s or w > 1.3) + 0.45 * sum(w * math.exp(-(t - h) / 0.08) for h, w, n in near(HALF if t > -0.1 else PREH, t) if n % 2 != s)
def tremble(t, k):
    """three numbers, each about -1..1: a fast tremble, strong after a hit, weak before the next one; before the drop it grows while the song winds up"""
    if t > QUIET: return 0.0, 0.0, 0.0
    e = 1.3 * max(0.0, (t + 1.6) / 1.6) ** 2 if t < 0 else 0.25 + 1.1 * loud(t)
    return tuple(e * (0.62 * math.sin(6.2832 * (9.7 + 0.31 * ((k * 7 + j * 3) % 5)) * t + 1.7 * k + 2.1 * j) + 0.38 * math.sin(6.2832 * 6.9 * t + 0.9 * k * (j + 1))) for j in range(3))
def nod(t):
    """the whole thing nods: (up and down, tilt) about -1..1, left on one beat, right on the next"""
    u = v = 0.0
    for h, w, n in near(HITS, t): a = t - h; e = w * math.exp(-a / 0.15) * math.sin(6.2832 * a / 0.42); u -= e; v += e * (1 if n % 2 else -1)
    return u, v
def whirl(t, home, turn=360.0):
    """degrees: a drill whirls round once on every beat and stands again"""
    s = 0.0
    for h, w, n in near(HITS, t):
        if h > home + 0.10: u = min((t - h) / 0.40, 1.0); s += turn * (1 - (1 - u) ** 2.2)
    return s % 360.0
def jerk(t, k): return sum(w * (1 if (n + k) % 2 else -1) * spring(t - h, 0.16, 0.40) for h, w, n in near(HITS, t))       # a toothed wheel is thrown to and fro
POP, SHIVER, TILT = 0.0320, 0.0024, 0.0150                            # out on a hit, tremble, how far the ends of a part go when it tilts: parts of the width
def sting(t, last=47): return [(n, t - h, w) for h, w, n in HITS if (n % 4 == 3 or n == 0) and n <= last and 0 <= t - h < 0.55]     # rings of light: on the drop and on every fourth beat of the build
if __name__ == "__main__":
    for i in range(0, 40): t = i / 24; print("%.3f  part %+.2f %+.2f  lamp %.2f %.2f  nod %+.2f %+.2f  drill %3.0f  wheel %+.2f" % (t, swing(t, -9, 0), swing(t, -9, 1), side(t, 0), side(t, 1), *nod(t), whirl(t, -9), jerk(t, 0)))
