"""A cube of grains without walls: pressed together with p, then squeezed from above while the sides keep p (triaxial test). Gives the friction angle at the peak and later, and the density."""
import sys, math, numpy as np, time
from grains import *
def triax(d, mu, mur, k, p, dense, n=3000, seed=1, E=2e7, I=2e-3, eps=0.25):
    s = Sim(d, mu, mur, k, E=E, bound="p p p", seed=seed, types=1); L = (n * math.pi / 6 * d ** 3 / 0.42) ** (1 / 3)
    s.c(f"region b block 0 {L} 0 {L} 0 {L}"); s.c("create_box 1 b"); s.fill("NULL", n, 0.82); N = s.l.get_natoms(); s.pair(mu=dense, mur=0.0 if dense < mu else None, k=0.0)
    s.c(f"neighbor {0.25 * d} bin"); s.c("neigh_modify delay 0 every 5 check yes"); s.c(f"timestep {s.dt}"); s.c("fix i all nve/sphere"); s.c("fix v all viscous 0"); s.c("unfix v")
    s.c("compute T all temp"); s.c("compute P all pressure NULL virial"); K = E * 0.02
    for a in "xyz": s.c(f"variable p{a} equal c_P[{'xyz'.index(a) + 1}]"); s.c(f"variable l{a} equal l{a}")
    m = math.pi / 6 * d ** 3 * RHO; T = d * math.sqrt(RHO / p); tau = 0.35 * T
    s.c("thermo 1000000"); s.c("thermo_modify lost error")
    s.c(f"fix d all viscous {m / (3 * T)}")
    s.c(f"fix b all press/berendsen aniso {p} {p} {T * 2} modulus {p * 40}"); s.c(f"run {int(60 * T / s.dt)}")
    s.pair(); s.c(f"run {int(30 * T / s.dt)}"); s.c("unfix d"); s.c("unfix b"); s.c(f"run {int(5 * T / s.dt)}")
    V0 = s.x("lx") * s.x("ly") * s.x("lz"); vs = sum_vol(s); phi0 = vs / V0; rate = I / T; z0 = s.x("lz"); s.c("reset_timestep 0")
    s.c(f"fix e all deform 1 z erate {-rate} remap x"); s.c(f"fix b all press/berendsen x {p} {p} {T * 1.0} y {p} {p} {T * 1.0} modulus {p * 40}")
    R = []; st = max(int(eps / rate / s.dt / 60), 1); s.c("fix ax all ave/time 5 %d %d c_P[1] c_P[2] c_P[3]" % (st // 5, st // 5 * 5)); st = st // 5 * 5
    for j in range(60):
        s.c(f"run {st}"); q = [s.l.extract_fix("ax", 0, 1, i) for i in range(3)]; h = (q[0] + q[1]) / 2; V = s.x("lx") * s.x("ly") * s.x("lz"); R.append((1 - s.x("lz") / z0, q[2], h, vs / V))
    R = np.array(R); return phi0, R, N
def sum_vol(s):
    s.c("variable vv atom 4/3*PI*radius^3"); s.c("compute VV all reduce sum v_vv"); s.c("variable VS equal c_VV"); s.c("run 0"); return s.x("VS")
def angle(a, b): return math.degrees(math.asin((a - b) / (a + b)))
if __name__ == "__main__":
    a = dict(q.split("=") for q in sys.argv[1:]); g = lambda k, v: float(a.get(k, v)); t0 = time.time(); mu, mur, k, p, dn, d = g("mu", .5), g("mur", .1), g("k", 0), g("p", 5000), g("settle", .5), g("d", .003)
    f0, R, N = triax(d, mu, mur, k, p, dn, int(g("n", 3000)), int(g("seed", 1)), g("E", 2e7), g("I", 2e-3), g("eps", .25)); s1 = np.convolve(R[:, 1], np.ones(3) / 3, "valid"); s3 = np.convolve(R[:, 2], np.ones(3) / 3, "valid"); q = [angle(x, y) for x, y in zip(s1, s3)]; i = int(np.argmax(q))
    l = f"{mu},{mur},{k:g},{p:g},{dn},{d},{N},{int(g('seed', 1))},{f0:.4f},{q[i]:.2f},{np.mean(q[-15:]):.2f},{s1[i]:.0f},{s3[i]:.0f},{np.mean(s1[-15:]):.0f},{np.mean(s3[-15:]):.0f},{R[-1, 3]:.4f},{time.time() - t0:.0f}"; print(l, flush=True); open(a.get("out", "element.csv"), "a").write(l + "\n")
