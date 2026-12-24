#!/usr/bin/env python3
"""The same pulls through the dart's REAL program, with the proposed switch off (today) and on.   python3 real_program.py [pulls]  -> real_program.txt
Copies the program, puts feel_turn.patch on the copy, builds it and plays the pulls. The program in firmware/dart is not touched."""
import os, shutil, subprocess, sys, tempfile
import numpy as np
import feel
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def build(d):
    """a copy of the program with the patch (or as it is, when the switch is already in it)"""
    os.makedirs(os.path.join(d, "firmware/dart")); shutil.copytree(os.path.join(ROOT, "firmware/dart/kedge_dart"), os.path.join(d, "firmware/dart/kedge_dart")); shutil.copytree(os.path.join(ROOT, "firmware/dart/test"), os.path.join(d, "firmware/dart/test"), ignore=shutil.ignore_patterns("out", "*_logic"))
    h = os.path.join(d, "firmware/dart/kedge_dart/kedge_logic.h")
    if "KEDGE_FEEL_TURN" not in open(h, encoding="utf-8").read(): subprocess.run(["patch", "-s", "-p1", "-i", os.path.join(HERE, "feel_turn.patch")], cwd=d, check=True)
    out = os.path.join(d, "replay"); subprocess.run(["g++", "-std=c++17", "-O2", "-I" + os.path.dirname(h), "-o", out, os.path.join(HERE, "replay.cpp")], check=True); return out


def trace(rng, kind):
    t, a, tl, hd, t0 = feel.world(rng, kind, 60 if kind == "holds" else 30); ax, ay, az, qt, qh = feel.sensor(rng, t, a, tl, hd); T, H = qt * feel.R / 2, qh * feel.R / 2
    q = [np.cos(H) * np.cos(T), np.sin(H) * np.sin(T), -np.cos(H) * np.sin(T), np.sin(H) * np.cos(T)]           # heading round "up", then the nose up
    return np.column_stack([ax, ay, az, *q]).astype("f4"), -1. if t0 is None else t0


def run(n, seed=7):
    with tempfile.TemporaryDirectory() as d:
        exe = build(d); f = os.path.join(d, "traces.bin")
        with open(f, "wb") as o:
            for i, kind in enumerate(["holds", *feel.SLIDES]):
                rng = np.random.default_rng([seed, i])
                for _ in range(n): x, t0 = trace(rng, kind); o.write(np.array([i, len(x)], "i4").tobytes() + np.array([t0], "f4").tobytes() + x.tobytes())
        r = np.array([l.split() for l in subprocess.run([exe, f], capture_output=True, text=True, check=True).stdout.splitlines()], float)
    lim = .05 / feel.V; res = {}
    for j, name in ((1, "off"), (2, "on")):
        g = r[r[:, 0] == 0, j]; res[name] = {"false": 100 * np.mean(g != -1)}
        for i, kind in enumerate(feel.SLIDES, 1): s = r[r[:, 0] == i, j]; ok = (s >= 0) & (s <= lim); m = np.where(s >= 0, s, np.inf); res[name][kind] = (100 * np.mean(ok), float(np.median(m)))
    return res


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000; r = run(n); feel.QUIET_START = True; q = run(n); feel.QUIET_START = False; r["still"] = q["off"]; r["still_on"] = q["on"]; L = [f"The dart's real program, {n} pulls of each kind. In time = before 5 cm, {.05 / feel.V:.1f} s. All calculated, soil and rope guessed", f"{'switch':40}{'false, of 100 good pulls':>26}" + "".join(f"{v:>22}" for v in feel.SLIDES.values())]
    for k, w in (("off", "off (today)"), ("still", "off, rope still for the first 1.5 s"), ("on", "on (proposal)"), ("still_on", "on, rope still for the first 1.5 s")): L.append(f"{w:40}{r[k]['false']:26.1f}" + "".join(f"{f'{r[k][q][0]:.0f} in time, ' + ('never' if np.isinf(r[k][q][1]) else f'{r[k][q][1]:.1f} s'):>22}" for q in feel.SLIDES))
    print("\n".join(L)); open(os.path.join(HERE, "real_program.txt"), "w").write("\n".join(L) + "\n")
