"""What changes the answer?  Each line changes ONE thing, for the toy that stands in for the rover and for the rover itself, wheels 0.4 deep, 40 fillings.   python sens.py"""
import json
from multiprocessing import Pool
import toysim as T

CASES = {"as in the table": {}, "no extra drag (sand law alone)": dict(chi=1.0), "spinning throws little sand back": dict(layer=.25),
         "pressed in by hand, no spinning": dict(pressed=True), "only the rear wheels driven": dict(drive4=False),
         "belly high (1 radius above the wheel bottom)": dict(clear=1.0), "backwards twice as fast": dict(vd=.2)}


def one(job):
    mass, D, seed, kw = job
    T.CHI = kw.get("chi", 1.9)
    c = T.Car(mass, D, 1, seed, clear=kw.get("clear"), drive4=kw.get("drive4", True))
    if kw.get("pressed"):
        c.run(.4, "free"); x0 = float(c.d.qpos[0]); ln = 2 * c.a + 2 * c.r
        c.run(ln / .1 * 2, "drive", v_rim=.1, stop=lambda c: c.d.qpos[0] > x0 + ln)
        T.bury(c, .4); c.run(.5, "free")
    else:
        full = c.layer
        if "layer" in kw: c.layer = full * kw["layer"]
        T.prepare(c, .4); c.layer = full
    return T.drive_back(c, kw.get("vd", .10))[0]


if __name__ == "__main__":
    out = {}
    with Pool(4) as P:
        for name, kw in CASES.items():
            out[name] = [sum(P.map(one, [(m, D, s, kw) for s in range(1, 41)])) for m, D in ((1.2, .075), (5.0, .12))]
            print(name, "toy %d/40, rover %d/40" % tuple(out[name]), flush=True)
    json.dump(out, open("sens.json", "w"))
