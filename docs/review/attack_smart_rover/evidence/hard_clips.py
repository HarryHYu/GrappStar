"""Harder made-up videos for the webcam warning, drawn by an own program (nothing of smart_rover.sim is used except numbers of the lens).
Every row of every picture gets its own time (rolling shutter) and every picture is the sum of several moments (motion blur).
    python hard_clips.py CONDITION [--clips 8] [--digs 24]          conditions: see COND;  "all" runs all of them, one after the other
    python hard_clips.py CONDITION --show FILE.jpg                  two pictures of it"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(k, "1")
import sys, json, math, argparse, multiprocessing as mp
import numpy as np, cv2
H_ = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get("REPO") or os.path.abspath(H_+"/../../../..")
sys.path[:0] = [REPO+"/jetson_smart", REPO+"/jetson"]
import smart_rover                                                                    # noqa
from grappstar.vision.target import CameraModel
from smart_rover.camera_motion import MotionEye
from smart_rover.early import DigInWatch
from smart_rover.stuck import StuckJudge
W, H, CELL, N = 640, 360, .0025, 2048
D = dict(hz=10., exp=.004, read=.0, shake=.05, buzz=0., noise=3., gain=1., wind=0., shadow=0., sun=0., wheel=0., told_pitch=0., drops=0., sand=0., sink=0., jpg=85, height=.415, pitch=10., v=None, hood=0)
COND = {"clean": {}, "motion blur": dict(exp=.033, shake=.6), "grass in wind": dict(wind=1.), "own shadow": dict(shadow=.55), "sun into the lens": dict(sun=1.),
        "rolling shutter shake": dict(read=.028, buzz=1., shake=.4), "wheel in the picture": dict(wheel=1.), "low light": dict(noise=16., gain=.35, exp=.06, shake=.3),
        "plain sand": dict(sand=1.), "camera 10 deg off": dict(told_pitch=1.), "frame drops": dict(drops=1.), "rover sinks as it digs": dict(sink=1.),
        "30 pictures a second": dict(hz=30.), "garden afternoon": dict(exp=.012, shake=.5, read=.02, buzz=.4, wind=.6, shadow=.5, wheel=.6, drops=.3, sink=1.)}
def noise(r, lo, hi):
    """periodic noise, waves between lo and hi metres long"""
    f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None])/CELL; a = np.fft.irfft2(np.fft.rfft2(r.normal(0, 1, (N, N)))*((f > 1/hi) & (f < 1/lo)), s=(N, N)); return (a/a.std()).astype(np.float32)
def texture(r, kind):
    if kind == "sand": return np.float32([150, 185, 205])+(noise(r, .006, .03)*1.6+noise(r, .1, .6)*3)[..., None]
    if kind == "soil": return np.float32([55, 80, 105])+(noise(r, .008, .03)*11+noise(r, .03, .12)*11+noise(r, .3, 2)*8)[..., None]
    if kind == "gravel": a = noise(r, .015, .05); return np.float32([135, 140, 145])+(np.tanh(2*a)*24+noise(r, .006, .015)*8+noise(r, .3, 2)*8)[..., None]
    g = np.zeros((N+80, N+80, 3), np.float32)+np.float32([35, 70, 60]); n = 60000; x, y = r.uniform(0, N+80, (2, n)); L, a = r.uniform(8, 26, n), r.uniform(0, 2*math.pi, n); c = r.uniform(.5, 1.5, n); b = r.uniform(0, 1, n)
    for i in range(n): cv2.line(g, (int(x[i]), int(y[i])), (int(x[i]+L[i]*math.cos(a[i])), int(y[i]+L[i]*math.sin(a[i]))), tuple(float(q) for q in c[i]*(np.array([45, 115, 85])*(1-b[i])+np.array([85, 140, 150])*b[i])), 1)
    g[:80] = g[N:N+80]*np.linspace(1, 0, 80)[:, None, None]+g[:80]*np.linspace(0, 1, 80)[:, None, None]; g[:, :80] = g[:, N:N+80]*np.linspace(1, 0, 80)[None, :, None]+g[:, :80]*np.linspace(0, 1, 80)[None, :, None]
    return cv2.GaussianBlur(g[:N, :N], (0, 0), .7)+(noise(r, .3, 2)*8)[..., None]
class Film:
    def __init__(self, seed, c, dig=None):
        self.c = c = {**D, **c}; r = self.r = np.random.default_rng(seed); self.dig = dig
        self.kind = "sand" if c["sand"] else ("grass", "soil", "gravel")[seed % 3]
        if c["wind"] and not c["sand"]: self.kind = "grass" if seed % 3 else "soil"          # wind needs something that moves; soil then has weeds
        t = np.clip(texture(r, self.kind), 0, 255).astype(np.float32); self.mip = [t]
        for _ in range(4): self.mip.append(cv2.resize(self.mip[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        self.v = c["v"] or float(r.uniform(.15, .30)); self.base = float(r.uniform(0, .30)); self.scale = float(r.uniform(.85, 1.15)); self.T0 = float(r.uniform(4.5, 6))
        self.cam = CameraModel(861.1, 859.1, 641.3, 362.2, c["height"], c["pitch"], calib_size=(1280, 720)).for_size(W, H)
        self.R0 = self.cam.rotation(); K = self.cam.K(); self.mx = ((np.arange(W)-K[0, 2])/K[0, 0]).astype(np.float32); self.my = ((np.arange(H)-K[1, 2])/K[1, 1]).astype(np.float32)
        self.told = CameraModel(861.1, 859.1, 641.3, 362.2, c["height"], c["pitch"]+(10. if seed % 2 else -10.)*c["told_pitch"], calib_size=(1280, 720)).for_size(W, H)
        # shake: slow sway plus a buzz from wheels and motor, as sums of waves (deg)
        def waves(n, f0, f1, s): f, p, a = r.uniform(f0, f1, n), r.uniform(0, 6.28, n), r.normal(0, 1, n); return f, p, a*s/math.sqrt(n/2)/max(.3, np.std(a)+1e-6)
        self.wv = [(waves(6, .5, 6, c["shake"]*k), waves(4, 9, 24, .35*c["buzz"]*k)) for k in (1., .7, .6)]
        self.ph = r.uniform(0, 6.28, 8); self.skyn = cv2.resize(r.normal(0, 1, (12, 60)).astype(np.float32), (2000, 400), interpolation=cv2.INTER_CUBIC); self.sx = float(r.uniform(.2, .8)); self.side = 1 if seed % 2 else -1; self.wr = .05
        tt = np.arange(0, 90, .002); left = np.full(len(tt), 1-self.base)
        d = np.zeros(len(tt)) if dig is None else np.clip((tt-self.T0)/dig, 0, 1); self.tt, self.dd = tt, d
        self.yy = np.cumsum(self.v*self.scale*left*(1-d)*np.minimum(1, tt/.5))*.002
    def pose(self, t):
        a = [sum((w[2][:, None]*np.sin(2*math.pi*w[0][:, None]*t[None]+w[1][:, None])).sum(0) for w in q) for q in self.wv]; d = np.interp(t, self.tt, self.dd)*self.c["sink"]
        return np.interp(t, self.tt, self.yy), np.radians(a[0]+6*d), np.radians(a[1]), np.radians(a[2]), self.c["height"]-.012*d     # way, nose up, roll, yaw, height
    def moment(self, t0):
        c = self.c; t = t0+c["read"]*np.arange(H)/H; y, p, ro, ya, hh = self.pose(t); cp, sp, cr, sr, cy, sy = np.cos(p), np.sin(p), np.cos(ro), np.sin(ro), np.cos(ya), np.sin(ya); o, e = np.zeros(H), np.ones(H)
        X = np.array([[e, o, o], [o, cp, -sp], [o, sp, cp]]).transpose(2, 0, 1); Y = np.array([[cr, o, sr], [o, e, o], [-sr, o, cr]]).transpose(2, 0, 1); Z = np.array([[cy, -sy, o], [sy, cy, o], [o, o, e]]).transpose(2, 0, 1)
        R = (Z @ X @ Y @ self.R0).astype(np.float32); my = self.my[:, None]
        d = [R[:, i, 0:1]*self.mx[None]+(R[:, i, 1:2]*my+R[:, i, 2:3]) for i in range(3)]; g = d[2] < -.004; s = np.where(g, hh[:, None]/np.maximum(-d[2], .004), 0).astype(np.float32); gx, gr = d[0]*s, d[1]*s; gy = gr+y[:, None].astype(np.float32)
        u, w = gx, gy
        if c["wind"]:                                                             # waves of bent blades run over the lawn, stronger in gusts
            q = self.ph; gust = .45+.55*math.sin(2*math.pi*.13*t0+q[0]); am = .014*c["wind"]*max(.15, gust); a1 = np.sin(2*math.pi*(.9*t0-gx*1.1-gy*.7)+q[1]); a2 = np.sin(2*math.pi*(1.7*t0+gx*2.3-gy*3.1)+q[2]); a3 = np.sin(2*math.pi*(2.6*t0+gx*7.-gy*5.)+q[3])
            u = gx+am*(a1+.5*a2+.4*a3); w = gy+am*(.6*a1+.7*a2-.4*a3)
        foot = np.maximum(s*s/np.maximum(hh[:, None], .05)/430/CELL, 1e-3); lev = np.clip(np.log2(foot), 0, 4); f = np.zeros((H, W, 3), np.float32); L = np.round(lev).astype(np.int8); L[~g] = 9
        rows = [np.flatnonzero((L == k).any(1)) for k in range(5)]
        for k in range(5):
            if not len(rows[k]): continue
            a, b = rows[k][0], rows[k][-1]+1; m = N >> k; q = cv2.remap(self.mip[k], ((u[a:b]/CELL/(1 << k)) % m).astype(np.float32), ((-w[a:b]/CELL/(1 << k)) % m).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); z = L[a:b] == k; f[a:b][z] = q[z]
        far = np.clip((s-5)/15, 0, 1)[..., None]; f = f*(1-far)+f[g].mean(0)*far if g.any() else f
        if c["shadow"]:                                                           # rover and camera post, sun from behind: goes along with the camera
            a = .22-.0*gr; body = np.clip((a-np.abs(gx+.05*gr))/.012, 0, 1)*np.clip((1.15-gr)/.02, 0, 1); post = np.clip((.035-np.abs(gx+.05*gr))/.008, 0, 1)*np.clip((1.75-gr)/.02, 0, 1); f *= (1-c["shadow"]*np.maximum(body, post))[..., None]
        if (~g).any():
            i, j = np.where(~g); az = np.arctan2(d[0][i, j], d[1][i, j]); el = d[2][i, j]; q = self.skyn[np.clip((el*400).astype(int), 0, 399), ((az+1.2)*800).astype(int) % 2000]; tree = el < .10+.03*q; f[i, j] = np.where(tree[:, None], np.float32([50, 85, 70])+18*q[:, None], np.float32([225, 205, 190]))
        if c["wheel"]:                                                            # front wheel with ribs in one lower corner, turns with the ORDER, not with the way
            cx, cy_, ra = (W*.03 if self.side < 0 else W*.97), H*1.02, 150*c["wheel"]**.5; yy, xx = np.mgrid[int(H*1.02-ra-2):H, 0:W]; dx, dy = xx-cx, yy-cy_; rr = np.hypot(dx, dy); an = np.arctan2(dy, dx)+self.side*self.v/self.wr*t0; on = rr < ra
            col = np.where(np.sin(12*an) > .5, 95, 35)*np.where(rr > ra*.55, 1, .6); f[yy[on], xx[on]] = col[on][:, None]
        return f
    def picture(self, t):
        c = self.c; n = max(1, min(6, int(round(c["exp"]/.0055)))); f = sum(self.moment(t+c["exp"]*(i+.5)/n) for i in range(n))/n
        if c["sun"]:                                                              # sun low in front: the exposure goes down, a veil and ghosts lie over it
            x0, y0 = W*self.sx, -10-15*math.sin(.7*t); yy, xx = np.mgrid[0:H, 0:W]; r_ = np.hypot(xx-x0, yy-y0); f = f*.38+(200*np.exp(-r_/90)+70*np.exp(-r_/330)+22)[..., None]
            for k, rad in ((.45, 26), (.75, 14), (1.15, 40)): f += 26*np.clip((rad-np.hypot(xx-(x0+(W-2*x0)*k), yy-(y0+(H-2*y0)*k)))/3, 0, 1)[..., None]
        f = f*c["gain"]; f += self.r.normal(0, c["noise"], (H, W, 1)).astype(np.float32)*.8+self.r.normal(0, c["noise"]*.6, (H, W, 3)).astype(np.float32)
        if c["gain"] < 1: f = cv2.GaussianBlur(f, (0, 0), .8)*1.6                  # a webcam smears its own noise away and brightens
        return cv2.imdecode(cv2.imencode(".jpg", np.clip(f, 0, 255).astype(np.uint8), [1, c["jpg"]])[1], 1)
    def times(self, T):
        t, out = 0., []
        while t < T: out.append(t); t += 1/self.c["hz"]; t += float(self.r.uniform(.1, .8)) if self.r.random() < .18*self.c["drops"] else 0
        return out
def one(a):
    cond, seed, dig = a; cv2.setNumThreads(1); f = Film(seed, COND[cond], dig); T = 60. if dig is None else f.T0+dig+4.5; eye, w, j = MotionEye(f.told), DigInWatch(), StuckJudge()
    warns, was, ok, n, stuck, seen, fstuck, wass = [], False, 0, 0, None, [], 0, False; stop = None if dig is None else f.T0+.95*dig
    for t in f.times(T):
        ts = t+(float(f.r.normal(0, .015)) if f.c["drops"] else 0.); m = eye.update(f.picture(t), ts); e = w.update(ts, f.v, 0., m); s = j.update(ts, f.v, 0., None, None, m).state == "stuck"
        n += 1; ok += m.ok
        if m.ok and t > 1 and (dig is None or t < f.T0): seen.append(m.v/f.v)
        if e.warn and not was: warns.append(round(t, 2))
        if s and not wass: fstuck += 1; stuck = t if stuck is None else stuck
        was, wass = e.warn, s
    true = f.scale*(1-f.base)
    return dict(cond=cond, seed=seed, ground=f.kind, dig=dig, v=round(f.v, 3), T0=round(f.T0, 2), stop=stop, warns=warns, stuck=stuck, stuck_times=fstuck, saw=round(ok/n, 3), seen=round(float(np.median(seen))/true, 2) if seen else None, scatter=round(float(np.std(seen))/true, 2) if seen else None)
def main():
    p = argparse.ArgumentParser(); p.add_argument("cond"); p.add_argument("--clips", type=int, default=8); p.add_argument("--digs", type=int, default=24); p.add_argument("--show"); p.add_argument("--first", type=int, default=0); a = p.parse_args()
    if a.show: f = Film(1, COND[a.cond]); cv2.imwrite(a.show, np.hstack([f.picture(3.), f.picture(3.1)])); return
    for c in (COND if a.cond == "all" else [a.cond]):
        J = [(c, a.first+s, None) for s in range(a.clips)]+[(c, a.first+500+s, (1.5, 3, 5, 7)[s % 4]) for s in range(a.digs)]
        with mp.Pool(4) as q: R = q.map(one, J, chunksize=1)
        json.dump(R, open(f"{H_}/out/{c.replace(' ', '_')}{'_'+str(a.first) if a.first else ''}.json", "w")); print(c, "done", flush=True)
if __name__ == "__main__": main()
