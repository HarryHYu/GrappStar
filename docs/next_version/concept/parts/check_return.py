"""The way back, tried out with the real shapes. The robot comes back 3 cm off to the side and 10 degrees turned, and the screw leans up to
10 degrees wrong in any direction. Nothing here knows forces: at every small step the script only asks 'is there a free place to go to?'
The side slide may move +-42 mm, the robot may roll up to 28 mm forward, the cup may turn. python check_return.py [cache folder]"""
import sys, os, math, itertools, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
import check_collisions as cc
from check_collisions import *
PIV = np.array([0, 0, FORK_Z0 + 4, 1.])
_full = cc.load
def load(k):
    """lighter meshes (at most 0.12 mm off) for speed"""
    if k not in L: L[k] = _full(k).simplify(.12)
    return L[k]
L = {}
def put(k, m): return load(k).transform(m[:3, :4])
def free(A, B): return all(lap(a, b) < 1.5 for a in A for b in B)
def screw_at(tilt, az):
    """the set screw: 15 degrees lean plus an error, turned about the point where the fork meets the neck: the 3 cm are measured there"""
    return about(Rz(az) @ Ry(tilt) @ Rz(-az), (MAST @ PIV)[:3]) @ MAST
def one(c):
    y0, yaw, tilt, az, phase = c
    SM = screw_at(tilt, az) @ Rz(phase); pin = [put(k, SM) for k in ("screw__neck", "screw__pins")]
    rob = lambda x, sl: T(x, y0) @ Rz(yaw) @ T(0, sl) @ MAST
    # A: robot backs up, the V pushes the slide
    x, sl, used = 110., 0., 0.; best = x; grid = np.arange(0, 2*SLIDE + 1, 1.5)
    body = ("slide__foot", "slide__switch")          # only these can meet the neck
    def fits(x, sl): return free([put(k, rob(x, sl)) for k in body], pin)
    if not fits(x, sl): return c, "blocked at start", 0, 0, 0
    while x > -40:
        ok = None
        for d in grid:
            for q in ((sl + d, sl - d) if d else (sl,)):
                if abs(q) <= SLIDE and fits(x - 2, q): ok = q; break
            if ok is not None: break
            if d > 9: break                                              # it can't jump sideways, only be pushed
        if ok is None: break
        x -= 2; sl = ok
    xs = x
    # B: the robot rolls 1 cm forward, so that the neck stands in the middle of the fork, then the cup comes down. It may turn (slowly, by the motor); slide and robot give way a little. If it jams: lift, turn 40 degrees, again
    P = pin; still = [put(k, np.eye(4)) for k in ("carriage__funnel", "carriage__steel_ring")]; still = still[0] + still[1]
    def body_free(seat, dx, s):
        M = rob(xs + dx, s); return -1 <= dx <= 28 and abs(s) <= SLIDE and free([put("slide__foot", M), still.transform((M @ T(0, 0, seat))[:3, :4])], P)
    def turn_free(seat, dx, s, turn): return free([put("carriage__cup", rob(xs + dx, s) @ T(0, 0, seat) @ Rz(turn))], P)
    moves = sorted(itertools.product((0, 1.5, -1.5, 3, -3), (0, 1.5, -1.5, 3, -3)), key=lambda m: abs(m[0]) + abs(m[1]))
    for tries in range(1, 5):
        st = (10., sl, -40.*(tries - 1)); seat = 190.; turned = 0
        while seat > SEAT_LOW:
            ok = None; go = {}
            for t in range(0, 360, 12):
                for m in moves:
                    x, s = st[0] + m[0], st[1] + m[1]
                    if m not in go: go[m] = body_free(seat - 1.5, x, s)
                    if go[m] and turn_free(seat - 1.5, x, s, st[2] - t): ok = (x, s, st[2] - t); break
                if ok: break
            if ok is None: break
            turned += st[2] - ok[2]; st = ok; seat -= 1.5
        if seat < SEAT_DOCK + 6: break
    # how deep are the pins between the dogs: pin height seen from the cup
    rel = np.linalg.inv(rob(xs + st[0], st[1]) @ T(0, 0, seat)) @ SM
    deep = min(-(CUP_BOT) + (rel @ np.array([19*math.cos(math.radians(a)), 19*math.sin(math.radians(a)), PIN_Z, 1]))[2] for a in PIN_ANG)
    # C: one slow turn of cup and screw together (outwards). A free place for the cup must exist at each angle, inside its play
    hit = 0
    if deep > 6:
        for w in range(0, 360, 30):
            S2 = screw_at(tilt, az) @ Rz(phase - w); P = [put(k, S2) for k in ("screw__neck", "screw__pins")]
            hit += not any(body_free(seat + u, st[0] + a, st[1] + b) and any(turn_free(seat + u, st[0] + a, st[1] + b, st[2] - w + t) for t in (0, 5, -5, 10, -10, 15, -15, 20, -20)) for u in (0, 1.5, 3) for a, b in moves)
    return c, "ok" if deep > 6 and not hit else "FAILS", round(xs, 1), round(sl, 1), (round(seat, 1), round(float(deep), 1), int(turned), hit, st[0], tries)
if __name__ == "__main__":
    t = time.time(); C = [(y, w, 0., 0., 100.) for y in (-30, 0, 30) for w in (-10, 0, 10)]
    C += [(y, w, 10., az, ph) for (y, w), ph in (((30, 10), 40.), ((-30, 10), 200.)) for az in range(0, 360, 45)]
    if "--more" in sys.argv: C = [(y, w, 12.5, az, 300.) for y, w in ((30, -10), (40, 0)) for az in range(0, 360, 45)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, C))
    print("side mm, yaw, lean error, its direction, screw angle | result | robot stops at x, slide | seat, pins deep mm, cup turned to find, stuck angles of 12, robot rolled mm, tries")
    for r in R: print(*r)
    print(sum(r[1] == "ok" for r in R), "of", len(R), "ok;", round(time.time() - t), "s")
