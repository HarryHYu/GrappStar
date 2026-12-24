"""Angle of repose: a level bed of balls, 28 balls deep, endless to the sides, is tilted slowly until it runs, then turned back until it stands again. python repose.py"""
from run import *
from concurrent.futures import ThreadPoolExecutor
K = 2e6; os.environ["OMP_NUM_THREADS"] = "1"
def angle(mu, mr, d=.0032, solid=.6, mu0=.3):
    b = bed(f"rep{solid}", d, .055, .035, .075, solid, mu0); n = f"tilt_{mu}_{mr}_{solid}"; t0, rate, up = 8., 24., 1.3
    r = go(n, **{"in": b}, Lx=.055, Ly=.035, perx=1, pery=1, mu=mu, mur=mr, k=K, dt=step(d * .9, K), T=2.4, tilt=t0, tilt_rate=rate, tilt_up=up, out=n, every=.01); t = r["t"]; a = np.where(t < up, t0 + rate * t, t0 + rate * up - rate * (t - up)); e = r["ekin"]; i = np.argmax(e > 3e-4); return a[i], a[np.argmax(e)], a.max()                    # starts to run; on the way back the flow stops gaining speed = slope and inner friction are equal = angle of repose of moving balls
if __name__ == "__main__":
    P = ((.2, 0), (.3, 0), (.5, 0), (.5, .1), (.5, .2), (.5, .4), (.7, .4)); bed("rep0.6", .0032, .055, .035, .075, .6, .3); f = lambda p: (p, angle(*p))
    with ThreadPoolExecutor(4) as ex:
        for (mu, mr), s in ex.map(f, P): print(f"sliding {mu} rolling {mr}: runs from {s[0]:.1f}, slows down again below {s[1]:.1f} degrees (tilted up to {s[2]:.0f})", flush=True)
