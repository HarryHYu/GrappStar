"""Tools in a box of sand: plate pulled up, cone or flat plate pushed in, screw turned in and pulled out, heap from a lifted tube.
Run: mpiexec -n 4 python tools.py case=plate key=value ...   The tool is a body of small balls (type 2) that moves as told; the force on it is the sum of the contact forces."""
import sys, math, time, json, os, numpy as np
from grains import *
def disc(D, t, a, z0=0.0):
    """flat round plate: balls of size a inside the outline"""
    P = []; r = np.arange(-D, D + a, 0.6 * a); n = max(int(math.ceil((t - a) / (0.6 * a))) + 1, 1)
    for z in np.linspace(z0 + a / 2, z0 + max(t - a / 2, a / 2), n):
        for x in r:
            for y in r:
                if math.hypot(x, y) <= D / 2 - a / 2 + 1e-9: P.append((x, y, z))
        for q in np.arange(0, 2 * math.pi, 0.6 * a / (D / 2)): P.append(((D / 2 - a / 2) * math.cos(q), (D / 2 - a / 2) * math.sin(q), z))
    return np.array(P)
def cone(D, apex, a, shaft=0.0, ds=None):
    """cone with the point down at z = 0, then a shaft"""
    P = [(0, 0, a / 2)]; h = D / 2 / math.tan(math.radians(apex / 2)); s = 0.6 * a; z = a / 2; ds = ds or D
    while z < h + shaft:
        r = (z / h * D / 2 if z < h else ds / 2) - a / 2
        if r > 0: P += [(r * math.cos(q), r * math.sin(q), z) for q in np.linspace(0, 2 * math.pi, max(int(2 * math.pi * r / s), 6), endpoint=False)]
        z += s * (math.cos(math.radians(apex / 2)) if z < h else 1)
    return np.array(P)
def screw(D, core, pitch, blade, turns, a, rod, up):
    """one screw blade round a core, then a rod upward. Lowest edge at z = 0, right handed"""
    P = []; s = 0.6 * a; L = pitch * turns
    for r in np.arange(core / 2, D / 2 - a / 2 + 1e-9, s).tolist() + [D / 2 - a / 2]:
        n = int(2 * math.pi * turns * r / s) + 1
        for q in np.linspace(0, 2 * math.pi * turns, n):
            for dz in np.linspace(0, max(blade - a, 0), max(int(math.ceil((blade - a) / s)) + 1, 1)): P.append((r * math.cos(q), r * math.sin(q), a / 2 + pitch * q / 2 / math.pi + dz))
    z = 0.0
    while z < up:
        r = (core if z < L + blade else rod) / 2 - a / 2; P += [(r * math.cos(q), r * math.sin(q), z + a / 2) for q in np.linspace(0, 2 * math.pi, max(int(2 * math.pi * r / s), 6), endpoint=False)]; z += s
    return np.array(P)
class Box(Sim):
    def build(s, W, H, fill, tool=None, ab=0.002, settle=0.4, top=None, periodic=True, seed=1, L=None):
        """W wide box, sand up to H after settling, cut flat there"""
        L = L or W; s.W, s.H, s.L = W, H, L; n = int(1.12 * fill * L * W * H / (math.pi / 6 * s.d ** 3 * (1 + s.spread ** 2))); T = 1.12 * H * fill / 0.30 + 4 * s.d; Z = T + 0.02 if top is None else max(T, top)
        s.c(f"region b block {-L / 2} {L / 2} {-W / 2} {W / 2} 0 {Z}"); s.c("create_box 2 b"); s.c("group tool type 2"); s.tool = tool
        if tool is not None:
            for x, y, z in tool: s.c(f"create_atoms 2 single {x} {y} {z}")
            s.c(f"set type 2 diameter {ab}"); s.c("set type 2 density 1000")
        s.c("group tool type 2")
        s.c(f"region f block {-L / 2} {L / 2} {-W / 2} {W / 2} {s.d * .6} {T}"); s.fill("f", n, 1.0); s.c("group sand type 1"); s.pair(mu=settle, mur=0.0 if settle < s.mu else None, k=0.0)
        s.c(f"neighbor {0.2 * s.d} bin"); s.c("neigh_modify delay 0 every 5 check yes exclude type 2 2"); s.c(f"timestep {s.dt}"); s.c("comm_style tiled"); s.c("fix bal all balance 4000 1.1 rcb")
        s.c("fix g sand gravity 9.81 vector 0 0 -1"); s.c("fix i sand nve/sphere"); s.wall(settle if settle < s.mu else s.mu)
        s.c("thermo 100000"); s.c("thermo_modify lost ignore"); m = math.pi / 6 * s.d ** 3 * RHO;
        s.c(f"fix v sand viscous {m * 300}"); s.c(f"run {int(0.02 / s.dt)}"); s.c(f"fix v sand viscous {m * 4}"); s.c(f"run {int(1.5 * math.sqrt(2 * Z / G) / s.dt)}"); s.c("compute KE sand ke"); s.c("variable KE equal c_KE"); s.c("variable NS equal count(sand)")
        for j in range(12):
            s.c(f"run {int(0.04 / s.dt)}"); ke = s.x("KE") / max(s.x("NS"), 1)
            if ke < 5e-3 * m * G * s.d: break
        s.pair(); s.wall(s.mu); s.c(f"run {int(0.05 / s.dt)}")
        s.c(f"region cut block INF INF INF INF {H} INF"); s.c("group _c region cut"); s.c("group cutsand intersect _c sand"); s.c("delete_atoms group cutsand compress no"); s.c(f"run {int(0.05 / s.dt)}"); s.c("unfix v")
        s.c("variable vv atom 4/3*PI*radius^3"); s.c(f"region mid block INF INF INF INF {0.15 * H} {0.8 * H}"); s.c("compute VM all reduce/region mid sum v_vv"); 
    def wall(s, mu):
        s.c("fix w sand wall/gran granular " + s.law(mu, s.mur, 0.0) + " zplane 0 NULL")
    def top(s):
        s.c("compute hz sand reduce max z"); s.c("variable hz equal c_hz"); 
    def solid(s):
        s.c("variable VM equal c_VM"); s.c("run 0"); return s.x("VM") / (s.L * s.W * 0.65 * s.H - 0.0)
    def meter(s, every):
        for a in "xyz": s.c(f"variable f{a} atom f{a}")
        s.c("compute TQ all property/atom tqz"); s.c("variable tz atom x*fy-y*fx+c_TQ"); s.c("compute F tool reduce sum fx fy fz v_tz"); s.c(f"fix A tool ave/time 10 {every // 10} {every} c_F[1] c_F[2] c_F[3] c_F[4]")
    def force(s): return [s.l.extract_fix("A", 0, 1, i) for i in range(4)]

def tilted(wide, long, angle, a):
    """flat plate, lower edge at (0, y, 0), leaning back and up: angle to the line of pull (level, +x)"""
    q = math.radians(angle); s = 0.6 * a; U = np.linspace(0, long - a, int(math.ceil((long - a) / s)) + 1); V = np.linspace(-(wide - a) / 2, (wide - a) / 2, int(math.ceil((wide - a) / s)) + 1)
    return np.array([(-u * math.cos(q), v, u * math.sin(q) + a / 2) for u in U for v in V])
def main():
    a = dict(q.split("=") for q in sys.argv[1:]); g = lambda k, v: float(a.get(k, v)); case = a["case"]; t0 = time.time(); me = int(os.environ.get("PMI_RANK", 0))
    d, mu, mur, k, settle, E, seed = g("d", .004), g("mu", .7), g("mur", .6), g("k", 0), g("settle", .4), g("E", 1e7), int(g("seed", 1)); mut = g("mut", .4); ab = g("ab", d / 2); name = a.get("name", case)
    s = Box(d, mu, mur, k, E=E, mut=mut, seed=seed, bound="p p f" if case != "heap" else "f f f"); s.c("comm_modify mode single vel yes"); W, H = g("W", .3), g("H", .1); info = dict(a); rows = []
    def say(**q):
        info.update(q)
        if me == 0: json.dump(info, open(f"r_{name}.json", "w"), indent=0)
    def push(steps_total, nout, read):
        ev = max(int(steps_total / nout) // 10 * 10, 10); s.c("reset_timestep 0"); s.meter(ev)
        for j in range(nout): s.c(f"run {ev}"); rows.append(read((j + 0.5) * ev * s.dt)); 
        s.c("unfix A")
    def save(head):
        if me == 0: np.savetxt(f"r_{name}.csv", np.array(rows), delimiter=",", header=head, comments="", fmt="%.6g")
    if case == "plate":                                            # B wide disc, H deep, box 6 B
        B = g("B", .0508); HB = g("HB", 2); H = HB * B; base = 0.6 * B; P = disc(B, g("t", .003) if g("t", .003) > ab else ab, ab, base); s.build(W if "W" in a else 6 * B, base + ab + H, g("fill", .58), P, ab, settle, seed=seed); sol = s.solid(); v = g("v", .01); top = 0.0
        say(solid=sol, grains=s.l.get_natoms() - len(P), tool_balls=len(P)); s.c(f"fix m tool move linear 0 0 {v}"); gam = sol * RHO * G; A = math.pi * B * B / 4
        push(g("up", .12) * H / v / s.dt, 60, lambda t: (t * v * 1000, -s.force()[2], -s.force()[2] / (gam * A * H))); save("way_mm,force_N,N"); R = np.array(rows); q = np.convolve(R[:, 1], np.ones(3) / 3, "valid"); say(peak_N=float(q.max()), N=float(q.max() / (gam * A * H)), way_at_peak_mm=float(R[int(q.argmax()) + 1, 0]), end_N=float(q[-5:].mean()), minutes=(time.time() - t0) / 60)
    if case in ("cone", "flat"):
        D = g("D", .0127); P = cone(D, g("apex", 30), ab, 0.7 * H) if case == "cone" else disc(D, 2 * ab, ab); P = P + [0, 0, H + 0.5 * d]; s.build(W, H, g("fill", .58), P, ab, settle, seed=seed, top=H * 1.9 + .03); sol = s.solid(); v = g("v", .03); A = math.pi * D * D / 4; deep = g("deep", .06)
        say(solid=sol, grains=s.l.get_natoms() - len(P)); s.c(f"fix m tool move linear 0 0 {-v}"); push((deep + 0.5 * d) / v / s.dt, 50, lambda t: (t * v * 1000 - 500 * d, s.force()[2], s.force()[2] / A / 1000)); save("depth_mm,force_N,kPa"); say(minutes=(time.time() - t0) / 60)
    if case == "screw":                                            # turned in from the top, at its own pitch, then pulled
        D, core, pitch, blade, rod = g("D", .05), g("core", .018), g("pitch", .015), g("blade", .0025), g("rod", .012); deep = g("deep", .1); P = screw(D, core, pitch, max(blade, ab), g("turns", 1), ab, rod, deep + .03) + [0, 0, H + 0.3 * d]; s.build(W, H, g("fill", .58), P, ab, settle, seed=seed, top=H + deep + .05); sol = s.solid(); say(solid=sol, grains=s.l.get_natoms() - len(P), tool_balls=len(P))
        w = 2 * math.pi * g("rps", 1.5); vz = -pitch * w / 2 / math.pi; s.c("reset_timestep 0"); s.c("fix ST tool store/state 0 x y"); s.c(f"variable an equal {-w}*step*dt"); s.c("variable dx atom f_ST[1]*(cos(v_an)-1)-f_ST[2]*sin(v_an)"); s.c("variable dy atom f_ST[1]*sin(v_an)+f_ST[2]*(cos(v_an)-1)"); s.c(f"variable dz atom {vz}*step*dt"); s.c(f"variable ux atom {w}*(f_ST[1]*sin(v_an)+f_ST[2]*cos(v_an))"); s.c(f"variable uy atom {-w}*(f_ST[1]*cos(v_an)-f_ST[2]*sin(v_an))"); s.c(f"variable uz atom {vz}")
        s.c("fix m tool move variable v_dx v_dy v_dz v_ux v_uy v_uz"); T = (deep + 0.3 * d) / abs(vz); push(T / s.dt, 60, lambda t: (t * abs(vz) * 1000 - 300 * d, s.force()[2], s.force()[3])); save("depth_mm,push_up_N,torque_Nm"); say(torque_end_Nm=float(np.mean([r[2] for r in rows[-5:]])), press_N=float(np.mean([r[1] for r in rows[-5:]]))); s.c("unfix m"); s.c(f"run {int(.03 / s.dt)}") ; rows.clear()
        v = g("v", .02); s.c(f"fix m tool move linear 0 0 {v}"); push(g("up", .15) * deep / v / s.dt, 50, lambda t: (t * v * 1000, -s.force()[2])); name += "_pull"; save("way_mm,force_N"); say(pull_peak_N=float(np.convolve([r[1] for r in rows], np.ones(3) / 3, "valid").max()), minutes=(time.time() - t0) / 60)
    if case == "drag":                                            # dragged level at a fixed depth of the nose, or free to go up and down (mass=kg) with a fixed angle
        nose, L = g("nose", .085), g("L", .5); W = g("W", .3); H = nose + g("under", .045); P = tilted(g("wide", .039), g("long", .11), g("angle", 90), ab) + [0, 0, H - nose]; M = g("mass", 0); s.build(W, H, g("fill", .58), P, ab, settle, seed=seed, top=H + .13, L=L); sol = s.solid(); v = g("v", .1); s.top(); say(solid=sol, grains=s.l.get_natoms() - len(P), tool_balls=len(P), minutes_settle=(time.time() - t0) / 60)
        s.c("compute XU tool property/atom xu"); 
        if M: s.c("unfix bal")
        if M:
            s.c(f"set type 2 density {M / len(P) / (math.pi / 6 * ab ** 3)}"); s.c("fix gt tool gravity 9.81 vector 0 0 -1"); s.c(f"velocity tool set {v} 0 0"); s.c("fix m tool rigid single force 1 off off on torque 1 off off off"); s.c("fix bal all balance 4000 1.1 rcb")
        else: s.c(f"fix m tool move linear {v} 0 0")
        s.c("reset_timestep 0"); s.c("compute ZT tool reduce ave z"); s.c("variable ZT equal c_ZT"); z0 = float(P[:, 2].mean()); 
        for q in "xyz": s.c(f"variable f{q} atom f{q}")
        s.c(f"variable my atom (z-{H - nose})*fx-(c_XU-{v}*step*dt)*fz+c_TQ"); s.c("compute TQ all property/atom tqy"); s.c("compute F tool reduce sum fx fy fz v_my"); 
        way = g("way", .3); nout = int(way / .005); ev = int(way / v / s.dt / nout) // 10 * 10; s.c(f"fix A tool ave/time 10 {ev // 10} {ev} c_F[1] c_F[2] c_F[3] c_F[4]"); s.c("thermo_style custom step c_ZT"); s.c(f"thermo {ev}"); s.c("thermo_modify lost ignore")
        for j in range(nout):
            s.c(f"run {ev}"); F = s.force(); z = s.x("ZT"); rows.append(((j + .5) * ev * s.dt * v * 1000, -F[0], F[2] + M * G, F[3], 1000 * (nose - (z - z0))))
            if (j + 1) % 10 == 0: save("way_mm,line_N,up_N,turn_Nm,nose_depth_mm")
        R = np.array(rows); q = R[len(R) // 2:]; say(line_N=float(q[:, 1].mean()), line_min=float(q[:, 1].min()), line_max=float(q[:, 1].max()), up_N=float(q[:, 2].mean()), turn_Nm=float(q[:, 3].mean()), nose_end_mm=float(R[-1, 4]), minutes=(time.time() - t0) / 60)
if __name__ == "__main__": main()
