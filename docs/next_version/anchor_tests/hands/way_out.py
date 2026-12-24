"""Getting a garden piece out that still holds, and hammering it in: what does the soil ask for, what does the plastic stand?
    python -B docs/next_version/anchor_tests/hands/way_out.py > way_out.txt       (about 4 minutes)
CALCULATED from the real shapes: a small finite element sum of head, groove and the first 5 mm under the ground, cubes of 0.75 mm.
How sure: the cubes put half a millimetre to the side, or 0.5 and 1 mm wide, move the breaking twist by up to a third. Read "about 2" as "between 1 and 3".
GUESSED and never tried: PLA stands 25 MPa pull and 15 MPa sliding between two layers (printed upright, 100 % full), 60 MPa pressing; how sticky each soil is; how much of the 15 kg stays locked in when the cord is off."""
import math, os, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from matplotlib.path import Path
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); import pieces as Q
sys.path.insert(0, H); import hands as HA
E, NU, PULL, SLIDE, PRESS, h = 2800., .35, 25., 15., 60., .75
SOILS = {"dug bed": (2, 28, 13, 5), "settled soil": (8, 30, 17, 15), "firm lawn": (12, 32, 17, 40), "dry hard loam": (18, 32, 17, 60)}     # cohesion kPa, friction angle, weight kN/m3 (kedge/soil/drill_in.py), and the unkind stickiness kPa (GUESS, the first three as in hands.py)
def need(n, k):
    """N m to turn it: kind (0.8 x cohesion + friction of the soil's own weight) and unkind (stickiness), each with the push that a pull of 15 kg may leave behind (none / all of it)"""
    p = Q.UP[n]; L, w = p["deep"], p["w"]; c, ph, g, st = SOILS[k]; r = w / 2; A = math.pi * w * L * 1e-6; t = math.tan(math.radians(ph)); own = .8 * c * 1e3 + g * 1e3 * L / 2e3 * t
    z = np.linspace(0, L, 400); mid = .69 * L; s = np.where(z < mid, 1, -1); squeeze = 400 / abs(s.sum())                   # all side forces together for one unit of pull, even push
    lock = p["kg"] * 9.81 * squeeze * .5 * r / 1e3; return own * A * r / 1e3, st * 1e3 * A * r / 1e3 + lock, own * A, st * 1e3 * A
def element():
    g = 1 / math.sqrt(3); X = np.array([(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], float); la, mu = E * NU / (1 + NU) / (1 - 2 * NU), E / 2 / (1 + NU); D = np.diag([mu * 2] * 3 + [mu] * 3); D[:3, :3] += la; K = np.zeros((24, 24))
    def B(q):
        d = np.array([[X[i, 0] * (1 + X[i, 1] * q[1]) * (1 + X[i, 2] * q[2]), X[i, 1] * (1 + X[i, 0] * q[0]) * (1 + X[i, 2] * q[2]), X[i, 2] * (1 + X[i, 0] * q[0]) * (1 + X[i, 1] * q[1])] for i in range(8)]) / 8 * 2 / h; b = np.zeros((6, 24))
        for i, (a, c, e) in enumerate(d): b[:, 3 * i:3 * i + 3] = [[a, 0, 0], [0, c, 0], [0, 0, e], [0, e, c], [e, 0, a], [c, a, 0]]
        return b
    for a in (-g, g):
        for b in (-g, g):
            for c in (-g, g): q = B((a, b, c)); K += q.T @ D @ q * (h / 2) ** 3
    return K, D @ B((0, 0, 0))
KE, SB = element()
class Head:
    """head, groove and 5 mm below the ground line, held fast at the lower end. z = height in the print, 0 = the flat top of the head in the garden"""
    def __init__(self, s, r):
        self.n = m = int(2 * r / h) + 2; self.x = (np.arange(m) - (m - 1) / 2) * h; X, Y = np.meshgrid(self.x, self.x, indexing="ij"); self.nz = int((Q.GROUND + 5) / h); V = np.zeros((m, m, self.nz), bool)
        for k in range(self.nz):
            q = np.zeros(m * m, int)
            for p in s.slice((k + .5) * h).to_polygons(): a = p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]; q += Path(p).contains_points(np.c_[X.ravel(), Y.ravel()]) * (1 if a.sum() > 0 else -1)
            V[:, :, k] = q.reshape(m, m) > 0
        self.V = V; self.e = np.argwhere(V); N = m + 1; no = lambda i, j, k: (k * N + j) * N + i; e = self.e; self.con = np.stack([no(e[:, 0] + a, e[:, 1] + b, e[:, 2] + c) for c in (0, 1) for b in (0, 1) for a in (0, 1)], 1); self.N = N; self.no = no
        dof = (self.con[:, :, None] * 3 + np.arange(3)).reshape(len(e), 24); self.dof = dof; I = np.repeat(dof, 24, 1).ravel(); J = np.tile(dof, (1, 24)).ravel(); size = 3 * N * N * (self.nz + 1); K = sp.csr_matrix((np.tile(KE.ravel(), len(e)), (I, J)), (size, size)); used = np.unique(dof); self.free = used[used < 3 * N * N * self.nz]; self.K = K[self.free][:, self.free]; self.size = size
        d = 1 / self.K.diagonal(); self.M = sp.diags(d)
    def solve(self, F):
        u = np.zeros(self.size); u[self.free], i = sl.cg(self.K, F[self.free], M=self.M, rtol=1e-6, maxiter=20000); assert i == 0; s = u[self.dof] @ SB.T; G = np.zeros(self.V.shape + (6,)); G[tuple(self.e.T)] = s; W = self.V.astype(float); m = 1                       # mean over 3 x 3 x 1 cubes: a point is no crack yet
        def mean(a): return sum(np.roll(np.roll(a, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))
        c = mean(W); return np.stack([np.where(self.V, mean(G[..., q] * W) / np.maximum(c, 1), 0) for q in range(6)], -1)
    def wall(self, side, end):
        """surface nodes of the hole's side wall, where a round bar 8 mm thick lies on it, 3 mm long at one end. side, end = +1 or -1. The hole runs along y"""
        R = max(abs(self.x[self.V[:, :, int(7 / h)].any(1)])); o = []
        for i, j, k in self.e:
            if abs((k + .5) * h - 7) > 1.6: continue
            i2 = i - side
            if 0 <= i2 < self.n and not self.V[i2, j, k] and self.x[i] * side > 0 and abs(self.x[i]) < 6: o.append((self.x[j] * end, i + (side < 0), j, k))
        top = max(q[0] for q in o); o = [q for q in o if q[0] > top - 3]; P = [self.no(q[1], q[2] + b, q[3] + c) for q in o for b in (0, 1) for c in (0, 1)]; return P, np.mean([q[0] for q in o])
    def twist(self):
        F = np.zeros(self.size); a = 0
        for side in (1, -1):
            P, y = self.wall(side, side); a += y
            for q in P: F[3 * q] += side / len(P)
        return self.solve(F * 1e3 / a), a                                  # for 1 N m
    def lift(self):
        """pull up on the bar: it presses the part of the head above the hole. 1 N"""
        o = [(i, j, k) for i, j, k in self.e if 0 < k < 8 and not self.V[i, j, k + 1] and abs(self.x[i]) < 3 and (k + 1) * h < 5 and abs(self.x[j]) < 7]; F = np.zeros(self.size); P = [self.no(i + a, j + b, k + 1) for i, j, k in o for a in (0, 1) for b in (0, 1)]
        for q in P: F[3 * q + 2] -= 1 / len(P)
        return self.solve(F)
    def blow(self):
        o = [(i, j) for i, j, k in self.e if k == 0]; F = np.zeros(self.size); P = [self.no(i + a, j + b, 0) for i, j in o for a in (0, 1) for b in (0, 1)]
        for q in P: F[3 * q + 2] += 1 / len(P)
        return self.solve(F), len(o) * h * h
def worst(s, z0=1.5):
    """how much of the strength between the layers is used (1 = breaks), and where in the print's height"""
    a = np.sqrt((np.maximum(s[..., 2], 0) / PULL) ** 2 + (s[..., 3] ** 2 + s[..., 4] ** 2) / SLIDE ** 2); a[:, :, :int(z0 / h)] = 0; a[:, :, -4:] = 0; k = np.unravel_index(a.argmax(), a.shape); return a.max(), (k[2] + .5) * h
def main():
    P = Q.make(); T = {}
    print("CALCULATED, nothing was tried. Strength and soil numbers are GUESSES, see the head of way_out.py\n\n1. TURNING IT OUT, N m. A hand on a screwdriver, 10 cm from the middle: 1 N m = 1 kg of push, 5 N m = 5 kg")
    for n in ("thick_stick", "long_screw", "middle_stick", "wide_screw", "thin_stick", "dart_drill"):
        R = []
        for r in (12., 12.6): e = Head(P[n], r); s, arm = e.twist(); u, z = worst(s); l, _ = worst(e.lift()); (b, A) = e.blow(); R.append((u, z, arm, l, float((-b[..., 2]).max()), worst(b)[0]))        # two places of the cubes: the weaker one counts
        u, z, arm = max(R)[:3]; l, c, g = (max(q[i] for q in R) for i in (3, 4, 5)); shaft, q = HA.turn(P[n], Q.GROUND - 6, Q.GROUND + Q.UP[n]["deep"] - 16); T[n] = 1 / u, shaft, 1 / l, PRESS / c, 1 / max(g, 1e-9), A, len(e.e)
        where = "in the hole's wall" if z < 14 else "in the groove"; print(f"   {n:<13} head breaks at {1/u:4.1f} ({where}, {z:.0f} mm under the top; the bar presses with {1000/arm*1/u:.0f} N a side), the rest twists off at {shaft:4.1f}   |   the soil asks: " + "; ".join(f"{k} {need(n, k)[0]:.1f} to {need(n, k)[1]:.1f}" for k in SOILS))
    print("\n2. LIFTING IT STRAIGHT UP with the bar through the head, kg")
    for n, v in T.items(): print(f"   {n:<13} the head stands {v[2]/9.81:4.0f}   |   the soil holds, if it was not turned before: " + "; ".join(f"{k} {need(n, k)[2]/9.81:.0f} to {need(n, k)[3]/9.81:.0f}" for k in SOILS))
    print("\n3. HAMMER, wood on top. The wood gives way first: soft wood presses with about 10 MPa at most (GUESS), so no blow gets through that is harder than 10 MPa x the face of the head")
    for n in ("thick_stick", "middle_stick", "thin_stick"):
        v = T[n]; cap = 10 * v[5]; area = math.pi * Q.UP[n]["w"] ** 2 / 4; print(f"   {n:<13} most that gets through the wood {cap/1e3:.1f} kN; the head is crushed at {v[3]/1e3:.1f} kN, a layer opens beside the hole at {v[4]/1e3:.1f} kN. " + "Blows, 300 g hammer, half of the energy lost: " + "; ".join(f"{k} {q1 * area * .055 / (.15 * vv ** 2 * .5):.0f}" + f" ({w})" for k, q1, vv, w in (("settled soil", 1., 3., "1 MPa, taps of 3 m/s"), ("settled soil", 1., 5., "good blows, 5 m/s"), ("dry hard loam", 3., 5., "3 MPa, good blows"))))
        bare = 3. * math.sqrt(.3 * 1 / (1 / (E * area / 100 * 1e3) + 0)); print(f"      without wood, steel on plastic, 3 m/s: about {bare/1e3:.1f} kN")
if __name__ == "__main__": main()
