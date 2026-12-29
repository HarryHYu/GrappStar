"""Six rovers, wheels 0 / 0.4 / 1.0 radii deep, line at 8, 18, 30, 55 cm, wheels free / turning slowly / locked.   python six.py
A SIMULATION; nothing is measured."""
import json, math
from multiprocessing import Pool
import numpy as np
import gen, toysim as T

# name: axle distance, nose ahead of front axle, nose height above ground, wheel diameter (cm), mass kg
ROVERS = {"Husky A200": (51.2, 23.9, 13, 33, 50), "TRX-4 toy car": (32.4, 13.1, 8, 11.5, 3.4), "Sojourner": (55, 6.5, 17, 13, 11.5), "Open Source Rover": (45, 8, 12, 15, 11),
          "Leo Rover": (29.5, 6.45, 10.8, 12.5, 7), "Student rover, arm folded": (80, 5, 30, 25, 50)}
HEIGHTS, DEPTHS, MODES = (8, 18, 30, 55), (0.0, 0.4, 1.0), ("free", "drive", "block")


def jobs(rovers):
    out = []
    for name, (b, n, c, w, kg) in rovers.items():
        for h in HEIGHTS:
            for dep in DEPTHS:
                for mode in MODES:
                    for s in (1, 2, 3):
                        out.append(dict(name=name, cm=h, h=h / b, n=n / b, c=c / b, rw=w / 2 / b, a=.5, dep=dep, mode=mode, seed=s))
    return out


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(gen.run, jobs(ROVERS), chunksize=3)
    json.dump(R, open("six.json", "w"))
    print("done", len(R))
