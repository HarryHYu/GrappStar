import csv, glob, os, sys, numpy as np
def one(f):
    r = np.genfromtxt(f, delimiter=",", names=True)
    if r.size < 20: return None
    w, T = r["way_mm"], r["rope_N"]; k = 5; Ts = np.convolve(T, np.ones(2*k+1)/(2*k+1), "same"); Ts[:k] = T[:k]; ok = w < w.max() - .6      # mean over 1 mm of way
    i = np.argmax(np.where(ok, Ts, 0)); m = (w > 18.5) & (w < 21.5); f2 = lambda c, a, b: float(r[c][(w >= a) & (w < b)].mean()) if ((w >= a) & (w < b)).any() else float("nan")
    e = w <= 5; j = np.argmax(np.where(e, Ts, 0))
    k3 = 15; T3 = np.convolve(T, np.ones(2*k3+1)/(2*k3+1), 'valid'); w3 = w[k3:-k3]; i3 = int(np.argmax(T3)); e10 = w3 <= 10
    return dict(high3=T3[i3], at3=w3[i3], high10=T3[e10].max(), peak=Ts[i], at=w[i], peak5=Ts[j], left20=T[m].mean() if m.any() else float("nan"), end=w.max(), pitch5=f2("pitch_deg", 4.5, 5.5), pitch20=f2("pitch_deg", 18.5, 21.5), lift20=f2("lift_mm", 18.5, 21.5), body20=f2("body_z_N", 18.5, 21.5), turn=np.abs(r["turn_Nm_per_drill"]).max())
if __name__ == "__main__":
    for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else "runs/*.csv")):
        if not os.path.exists(f[:-4] + ".log"): continue
        o = one(f); print(f"{os.path.basename(f)[:-4]:30s}", " ".join(f"{k} {v:.2f}" for k, v in o.items()) if o else "short", open(f[:-4]+".log").read().split("\n")[-2] if o else "")
