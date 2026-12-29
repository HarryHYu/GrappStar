"""Heap: sand in a tube (60 mm) on a round rough base of 62.8 mm; the tube is lifted slowly, the rest falls off. Angle = atan(height / 31.4 mm), as Kamegaya and Nishioka 2024 did it."""
import sys, math, json, time, numpy as np
from grains import *
from tools import disc
a = dict(q.split("=") for q in sys.argv[1:]); g = lambda k, v: float(a.get(k, v)); t0 = time.time(); d, mu, mur, k, settle = g("d", .003), g("mu", .6), g("mur", .4), g("k", 0), g("settle", .6); name = a.get("name", "heap"); RB, RT, H = .0314, .030, g("H", .045)
s = Sim(d, mu, mur, k, E=g("E", 5e6), seed=int(g("seed", 1)), bound="f f f"); Z = .22; s.c(f"region b block -.05 .05 -.05 .05 -.01 {Z}"); s.c("create_box 2 b"); P = disc(2 * RB, d * .6, d * .6, -d * .6)
for x, y, z in P: s.c(f"create_atoms 2 single {x} {y} {z}")
s.c(f"set type 2 diameter {d * .6}"); s.c("set type 2 density 1000"); n = int(math.pi * RT ** 2 * H * .57 / (math.pi / 6 * d ** 3 * 1.04)); s.mut = mu
s.c(f"region f cylinder z 0 0 {RT - d * .6} {d} {Z - .01}"); s.fill("f", n, .95); s.c("group sand type 1"); s.c("group base type 2"); s.pair(k=0.0); s.c(f"neighbor {.2 * d} bin"); s.c("neigh_modify delay 0 every 5 check yes exclude type 2 2"); s.c(f"timestep {s.dt}")
s.c("fix g sand gravity 9.81 vector 0 0 -1"); s.c("fix i sand nve/sphere"); s.c("variable up equal 0.0"); m = math.pi / 6 * d ** 3 * RHO
s.c(f"region tube cylinder z 0 0 {RT} -.002 {Z} open 1 open 2 move NULL NULL v_up"); s.c("fix w sand wall/gran/region granular " + s.law(.3, 0.0, 0.0) + " region tube"); s.c("thermo 100000"); s.c("thermo_modify lost ignore")
s.c(f"fix v sand viscous {m * 300}"); s.c(f"run {int(.02 / s.dt)}"); s.c(f"fix v sand viscous {m * 4}"); s.c(f"run {int(.45 / s.dt)}"); s.c("unfix v"); s.pair(); s.c(f"run {int(.05 / s.dt)}"); s.c("reset_timestep 0")
s.c(f"variable up equal {g('v', .05)}*step*dt"); s.c(f"run {int(1.6 / s.dt)}")
nl = s.l.extract_global("nlocal"); x = np.array(s.l.numpy.extract_atom("x")[:nl]); ty = np.array(s.l.numpy.extract_atom("type")[:nl]).ravel(); q = x[(ty == 1) & (x[:, 2] > 0) & (np.hypot(x[:, 0], x[:, 1]) < RB)]; r = np.hypot(q[:, 0], q[:, 1])
B = np.linspace(0, RB, 9); top = [np.percentile(q[(r >= u) & (r < v), 2], 97) + d / 2 for u, v in zip(B, B[1:]) if ((r >= u) & (r < v)).sum() > 4]; c = (B[1:] + B[:-1])[:len(top)] / 2; sl = np.polyfit(c[1:-1], top[1:-1], 1)[0]
R = dict(a, angle_height=math.degrees(math.atan(top[0] / RB)), angle=math.degrees(math.atan(-sl)), height_mm=top[0] * 1000, profile_mm=[round(t * 1000, 2) for t in top], left=len(q), minutes=(time.time() - t0) / 60); json.dump(R, open(f"r_{name}.json", "w"), indent=0); print(R)
