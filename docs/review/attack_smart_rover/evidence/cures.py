"""The two bad conditions again, each time with one simple change.   python cures.py > nothing; results in out/cure_*.json, counted by table.py"""
import json, sys, multiprocessing as mp
import hard_clips as h
WIND = h.COND["grass in wind"]; BUZZ = h.COND["rolling shutter shake"]
C = {"grass in wind, light breeze (a third)": dict(WIND, wind=.33), "grass in wind, looks 30 deg down": dict(WIND, pitch=30.), "grass in wind, 30 deg down, 25 cm high": dict(WIND, pitch=30., height=.25), "grass in wind, 0.10 m/s": dict(WIND, v=.10), "grass in wind, 0.30 m/s": dict(WIND, v=.30),
     "rolling shutter shake, looks 30 deg down": dict(BUZZ, pitch=30.), "rolling shutter shake, half the buzz": dict(BUZZ, buzz=.5), "rolling shutter shake, 0.30 m/s": dict(BUZZ, v=.30)}
h.COND.update(C)
if __name__ == "__main__":
    for c in C:
        if sys.argv[1:] and not any(a in c for a in sys.argv[1:]): continue
        J = [(c, s, None) for s in range(12)]+[(c, 500+s, (1.5, 3, 5, 7)[s % 4]) for s in range(24)]
        with mp.Pool(4) as q: R = q.map(h.one, J, chunksize=1)
        json.dump(R, open(f"{h.H_}/out/cure_{c.replace('m/s', 'm a second').replace(' ', '_').replace(',', '').replace('(', '').replace(')', '')}.json", "w")); print(c, "done", flush=True)
