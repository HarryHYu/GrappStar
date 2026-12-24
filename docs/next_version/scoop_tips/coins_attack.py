"""Attack on COINS.md: what brings the 140 g scoop with its 120 g of coins under 70 of 100?   python coins_attack.py [part of a name] > coins_attack.txt; python coins_attack.py all let_go > coins_attack_let_go.txt     CALCULATED
The sum of tip3d.py, with three things added here: a cord that goes up, sand with ripples, coins that go lost on the way. 100 sands, 50 cm of pulling, "holds" as in coins.py. test_coins.py holds the copy against the original."""
import re, sys; import tip3d; from thrown import *; from coins import tray, KIND
SRC = open(tip3d.__file__, encoding="utf-8").read(); SRC = SRC[SRC.index("@njit(cache=True, fastmath=True)\ndef soil"):SRC.index("def body(p")]


def swap(a, b):
    global SRC
    assert SRC.count(a) == 1, a; SRC = SRC.replace(a, b)


swap("shape, F, lam=0.):", "shape, F, lam, RA, RK, RP):"); swap("z = -(X[2]+r2)\n", "z = RA*math.cos((X[0]+r0)*RK+RP)-(X[2]+r2)\n"); swap("F, sp[8])", "F, sp[8], sp[9], sp[10], sp[11])")
swap("hand = np.array([e[0]+dist, e[1], .01, 9.])", "hand = np.array([e[0]+dist, e[1], HZ, 9.])"); swap("hand[3] = math.sqrt(dist**2+(e[2]-.01)**2)", "hand[3] = math.sqrt(dist**2+(e[2]-HZ)**2)"); swap("dist, tip, y0=np.zeros(6)):", "dist, tip, HZ, y0=np.zeros(6)):")
W = dict(np=np, math=math, G=tip3d.G, njit=tip3d.njit); exec(compile(SRC.replace("cache=True", "cache=False"), "tip3d with ripples", "exec"), W); PULL = W["pull"]
COIN = tray(38, 60, 60); HIGH = lambda deg: .01 + 2 * math.tan(math.radians(deg))
#   ex: coins, lost: (after so many m, coins that are left), yaw: cord sideways, up: cord upward, wave: (half height m, length m), edge, roll
C_ = {"as it should be": {}, "one heap 1 cm further out": dict(ex=((60, (38., 48., 2.5)), (60, (38., -38., 2.5)))), "one heap 1 cm forward": dict(ex=((60, (48., 38., 2.5)), (60, (38., -38., 2.5)))), "both heaps 1 cm forward": dict(ex=tray(48, 60, 60)),
      "one stack (18 g) lost after 5 cm": dict(lost=(.05, tray(38, 42, 60))), "one stack lost before the pull": dict(ex=tray(38, 42, 60)), "one whole heap lost after 5 cm": dict(lost=(.05, ((60, (38., -38., 2.5)),))), "tape gone, all coins lost after 5 cm": dict(lost=(.05, ())), "tape gone, all coins lost after 20 cm": dict(lost=(.20, ())),
      "cord 5 degrees sideways": dict(yaw=5), "cord 10 degrees sideways": dict(yaw=10), "cord 20 degrees sideways": dict(yaw=20), "cord 5 degrees up": dict(up=5), "cord 10 degrees up": dict(up=10), "cord 15 degrees up": dict(up=15),
      "cord 10 deg to the other side": dict(yaw=-10),       "ripples 2 cm high, 15 cm long, across": dict(wave=(.01, .15)), "ripples 2 cm high, 30 cm long, across": dict(wave=(.01, .30)), "ripples 1 cm high, 8 cm long, across": dict(wave=(.005, .08)),
      "NO COINS, as it should be": dict(ex=()), "NO COINS, cord 10 degrees sideways": dict(ex=(), yaw=10), "NO COINS, cord 15 degrees up": dict(ex=(), up=15), "NO COINS, ripples 2 cm high, 15 cm long": dict(ex=(), wave=(.01, .15))}
B4 = {}; REST = 3. if "let_go" in sys.argv else .2          # as in coins.py: with coins the scoop falls back within about half a second. let_go: nobody holds it, it lies back before the pull


def bod(ex, e):
    if (ex, e) not in B4: B4[ex, e] = body(SC.par(.8125, edge=e), extra=ex)
    return B4[ex, e]


def pull2(b, so, st, cut, mu, X, R, n0, way, hz, wave, dt=.002, U=.2):
    sp = np.array([st, so[0], .5, mu, so[3], so[4], cut, 1., 0., *wave]); return PULL(b["C"], b["N"], b["A"], b["E"], b["EN"], X, R, b["eye"], b["M"], b["IB"], sp, dt, U, n0, int(way / U / dt), 2., b["tip"], hz)


def job(a):
    q, e, k, kind = a; ex = q.get("ex", COIN); b = bod(ex, e); so, cut, st, mu = sand(k, kind); r = np.random.default_rng(k); X, R = tip3d.start(b, r.uniform(-5, 5)); A, L = q.get("wave", (0., 1.)); w = (A, 2 * math.pi / L, r.uniform(0, 2 * math.pi) if A else 0.); X = X + np.array([0, 0, A])
    if q.get("yaw"): R = trimesh.transformations.rotation_matrix(math.radians(q["yaw"]), [0, 0, 1])[:3, :3] @ R
    R = np.ascontiguousarray(R); hz = HIGH(q["up"]) if q.get("up") else .01; go2 = lambda b, X, R, n0, way: pull2(b, so, st, cut, mu, X, R, n0, way, hz, w); n0 = int(REST / .002) + (200 if A else 0)
    if q.get("lost"): at, left = q["lost"]; _, X, R = go2(b, X, R, n0, at); b2 = bod(left, e); X = X + R @ ((b2["com"] - b["com"]) / 1e3); l, X, R = go2(b2, X, np.ascontiguousarray(R), 1, .5 - at); b = b2
    else: l, X, R = go2(b, X, R, n0, .5)
    return l[-25:, 1].mean(), l[-25:, 3].mean() / b["L"]


if __name__ == "__main__":
    if REST > 1: C_ = {k: q for k, q in C_.items() if not k.startswith("NO") and not any(w in k for w in ("forward", "20 ", "30 cm", "8 cm", "18 g", "other side"))}          # let go: only the rows that can matter
    print("holds, of 100: loosened / skin, kind count / skin, strict count, with edge 0.32 mm | the same with edge 0.40 mm | middle pull in loosened sand against 'as it should be, no coins'")
    with Pool(4) as p:
        run = lambda q, e, kind: np.array(p.map(job, [(q, e, k, kind) for k in range(N)], chunksize=5)); goal = {kind: np.median(run(dict(ex=()), .32, kind)[:, 0]) for kind in KIND}
        for nm, q in C_.items():
            if len(sys.argv) > 1 and sys.argv[1] not in ("all", nm) and sys.argv[1] not in nm: continue
            o = []
            for e in (.32, .40):
                R_ = [run(q, e, kind) for kind in KIND]; o.append(" / ".join(f"{100 * np.mean((r[:, 0] >= .5 * max(goal[kind], .25 * goal['stirred'])) & (r[:, 1] > 1 / 3)):3.0f}" for r, kind in zip(R_, KIND))); pu = np.median(R_[0][:, 0]) if e == .32 else pu
            print(f"   {nm:44s} {o[0]} | {o[1]} | {pu / goal['stirred']:.2f}", flush=True)
