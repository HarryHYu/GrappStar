"""Grain simulation (DEM) of the dart's slanted pair of screws pulled level through a box of grains. SIMULATED, nothing measured.
Program underneath: LAMMPS, package GRANULAR (pip install lammps mpich numpy scipy matplotlib).
  python scale_grains.py pack NAME key=value ..     fill a box with grains, let them settle, cut the top flat
  python scale_grains.py pull NAME pack=PACK key=.. put the screw in, let the grains come to rest, pull it level, write NAME.csv + NAME.json
  python scale_grains.py shear NAME pack=.. key=..  shear a small layer between two rough plates: gives friction angle and cohesion of the grain mix
Half of the pair is simulated: a smooth wall in the middle between the two screws stands for the other half (mirror). Forces in the files are for the PAIR.
Axes: x toward the rover (way of the pull), y sideways, z up, ground z = 0. SI units."""
import sys, json, math, os, time, numpy as np
HERE = os.getcwd()
# the drill as drawn (kedge/kedge_v37.py, round 11, 27 Dec 2026), mm at size 1
SHAPE = dict(D=13.0, pitch=12.0, core0=9.6, core1=6.0, taper=14.0, length=65.0, lean=49.75, apart=46.0, above=14.0)
DEF = dict(size=1.0, d=4.0, g=9.81, gamma=0.0, rho=2650.0, E=1e7, nu=0.3, mu=0.6, roll=0.2, mus=0.4, v=0.03, way=12.0, seed=1, front=110.0, back=50.0, side=75.0, deep=100.0, fac=0.15, mupack=0.5, rollpack=0.1, spread=0.2, ropex=83.0, ropez=18.0, tail=79.0, foot=0, lean=49.75, nosew=0.0, free=0, mass_dart=0.258, up=6.0)   # free=1: the whole dart, lying on its belly, free to rise, sink and tip, pulled by its rope
def args(a):
    o = dict(DEF); o["pack"] = ""; [o.__setitem__(k, v if k == "pack" else type(DEF.get(k, 1.0))(float(v))) for k, v in (q.split("=", 1) for q in a)]; return o
def screw(s):
    """balls that make one screw (x, y, z, radius), its entry at x = 0, z = 0; y = 0 is the middle of the pair"""
    S = SHAPE; t = math.radians(S["lean"]); ax = np.array([math.cos(t), 0, -math.sin(t)]); e1 = np.array([math.sin(t), 0, math.cos(t)]); e2 = np.array([0, 1.0, 0]); L = S["length"]; B = []
    env = lambda u: min(1.0, max(0.05, u / S["taper"]))                                        # u = distance from the point
    core = lambda u: (S["core1"] + (S["core0"] - S["core1"]) * max(0, u - S["taper"]) / (L - S["taper"])) / 2 * env(u) if u < S["taper"] else (S["core1"] + (S["core0"] - S["core1"]) * min(1, (u - S["taper"]) / (L - S["taper"]))) / 2
    u = 0.6
    while u < L + S["above"]: r = max(core(u), 0.4); B.append((*(ax * (L - u)), r)); u += max(0.45 * r, 0.4)
    u = 3.0
    while u < L + S["above"]:
        a = 2 * math.pi * u / S["pitch"]; R = S["D"] / 2 * env(u); c = core(u)
        for rr, q in ((R - 0.6, 0.6), (R - 1.5, 1.0), (R - 2.6, 1.6)):
            if rr > c * 0.5: B.append((*(ax * (L - u) + rr * (math.cos(a) * e1 + math.sin(a) * e2)), q))
        u += S["pitch"] / 36
    B = np.array(B); B[:, 1] += S["apart"] / 2; return B * s / 1000
def body(s, o):
    """the dart's round belly (half of it, balls of 3 mm on a round of 21 mm), then its middle of mass and the place of the rope: mm from the entry of the screw, from kedge/soil/dart_hold.py"""
    B = [(x, 18 * math.sin(math.radians(a)), 21.2 - 18 * math.cos(math.radians(a)), 3.0) for x in np.arange(-46, o['tail'], 4.5) for a in range(0, 72, 9)]
    if o["foot"]: B += [(x, y, 2.2, 2.0) for x in np.arange(o["tail"] - 30, o["tail"] + 30.1, 3.5) for y in np.arange(0, 28.1, 3.5)]
    return np.array(B + [(-50.0, 0, 17.8, 1.0), (3.0, 0, 17.8, 1.0), (79.0, 0, 17.8, 1.0), (o["ropex"], 0, o["ropez"], 1.0)]) * s / 1000
def lmp():
    from lammps import lammps
    return lammps(cmdargs=["-log", "none", "-screen", "none"])
def law(o, mu, roll, gamma):
    return f"dmt {o['E']} {o['cn']} {o['nu']} {gamma} tangential mindlin NULL 0.5 {mu} " + (f"rolling sds {o['kr']} {o['cr']} {roll} " if roll > 0 else "") + "damping mass_velocity"
def prep(o):
    s = o["size"]; o["dm"] = o["d"] / 1000; R = o["dm"] / 2; G = o["E"] / 2 / (1 + o["nu"]); o["dt"] = o["fac"] * math.pi * R * (1 - o["spread"]) * math.sqrt(o["rho"] / G) / (0.1631 * o["nu"] + 0.8766)
    m = o["rho"] * math.pi / 6 * o["dm"] ** 3; o["kr"] = o["E"] * o["dm"] * 0.03; o["cn"] = 0.6 * math.sqrt(o["kr"] / (m / 2)); o["cr"] = 0.2 * math.sqrt(o["kr"] * m); o["mass"] = m
    return [-o["back"] * s / 1000, (65 * math.cos(math.radians(49.75)) + o["front"]) * s / 1000, 0.0, (23 + o["side"]) * s / 1000, -o["deep"] * s / 1000]
def start(l, box, top, types=2):
    for c in ("units si", "atom_style sphere", "atom_modify map array", "boundary f f f", "newton off", "comm_modify vel yes", f"region b block {box[0]} {box[1]} {box[2]} {box[3]} {box[4]} {top} units box", f"create_box {types} b"): l.command(c)
def put(l, x, r, ty, rho):
    n = len(x); l.create_atoms(n, np.arange(1, n + 1), ty, x.ravel(), None)
    d = l.numpy.extract_atom("radius"); ids = l.numpy.extract_atom("id"); nl = l.extract_global("nlocal"); d[:nl] = r[ids[:nl] - 1]
    m = l.numpy.extract_atom("rmass"); m[:nl] = rho * 4 / 3 * math.pi * d[:nl] ** 3
def walls(l, o, box, mu, roll, gamma, grp="all"):
    w = "fix {n} {grp} wall/gran granular ".replace("{grp}", grp) + "{w} {p}"
    l.command(w.format(n="wx", w=law(o, mu, roll, 0), p=f"xplane {box[0]} {box[1]}")); l.command(w.format(n="wy", w=law(o, mu, roll, 0), p=f"yplane NULL {box[3]}")); l.command(w.format(n="wz", w=law(o, mu, roll, 0), p=f"zplane {box[4]} NULL"))
    l.command(w.format(n="wm", w=law(o, 0.0, 0, gamma), p=f"yplane {box[2]} NULL"))
def grab(l):
    n = l.extract_global("nlocal"); i = np.argsort(l.numpy.extract_atom("id")[:n]); return l.numpy.extract_atom("x")[:n][i].copy(), l.numpy.extract_atom("radius")[:n][i].copy(), l.numpy.extract_atom("type")[:n][i].copy()
def pack(name, o):
    box = prep(o); rng = np.random.default_rng(o["seed"]); d = o["dm"]; a = d * (1 + o["spread"]) * 1.02; H = -box[4]; V = (box[1] - box[0]) * (box[3] - box[2]) * H * 1.12
    N = int(V * 0.61 / (math.pi / 6 * d ** 3 * (1 + o["spread"] ** 2))); nx, ny = int((box[1] - box[0]) / a), int((box[3] - box[2]) / a); nz = N // (nx * ny) + 1
    g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing="ij"), -1).reshape(-1, 3).astype(float); g = g[np.argsort(g[:, 2])][:N]; r = d / 2 * rng.uniform(1 - o["spread"], 1 + o["spread"], len(g))
    sp = np.array([(box[1] - box[0]) / nx, (box[3] - box[2]) / ny, a]); x = (g + 0.5) * sp + [box[0], box[2], box[4]] + rng.uniform(-1, 1, g.shape) * (sp / 2 - r[:, None]) * 0.95
    top = box[4] + nz * a + 0.02; l = lmp(); start(l, box, top); put(l, x, r, np.ones(len(x), int), o["rho"])
    gs = o["g"]; T = math.sqrt(2 * nz * a * 0.4 / gs)
    for c in (f"pair_style granular", f"pair_coeff * * {law(o, o['mupack'], o['rollpack'], 0)}", f"neighbor {0.25 * d} bin", "neigh_modify delay 0 every 5 check yes", f"timestep {o['dt']}", f"fix gr all gravity {gs} vector 0 0 -1", "fix i all nve/sphere", f"fix v all viscous {o['mass'] * 3 / T}"): l.command(c)
    walls(l, o, box, o["mupack"], o["rollpack"], 0); t0 = time.time(); n = int(2.2 * T / o["dt"]); l.command("compute kk all ke"); l.command("thermo_style custom step c_kk"); l.command("thermo 1000000")
    for k in range(12):
        l.command(f"run {n if k == 0 else n // 4}"); e = l.extract_compute("kk", 0, 0); e /= len(x) * o["mass"] * gs * d
        if e < 2e-6: break
    x, r, _ = grab(l); hold = x[:, 2] < 0; x, r = x[hold], r[hold]
    inn = (x[:, 0] > box[0] + 4 * d) & (x[:, 0] < box[1] - 4 * d) & (x[:, 1] > 4 * d) & (x[:, 1] < box[3] - 4 * d) & (x[:, 2] > box[4] + 4 * d) & (x[:, 2] < -3 * d); vv = (box[1] - box[0] - 8 * d) * (box[3] - 8 * d) * (H - 7 * d); phi = float((4 / 3 * math.pi * r[inn] ** 3).sum() / vv)
    np.savez(name + ".npz", x=x, r=r); o.update(n=len(x), solid=phi, rest_energy=e, seconds=round(time.time() - t0)); json.dump(o, open(name + ".json", "w"), indent=1); print(name, "grains", len(x), "solid share", round(phi, 4), "rest", e, "s", o["seconds"], flush=True)
def pull(name, o):
    P = json.load(open(o["pack"] + ".json")); Z = np.load(o["pack"] + ".npz"); f = o["size"] / P["size"]                      # a pack may be blown up to another size
    for k in ("front", "back", "side", "deep", "spread"): o[k] = P[k]
    o["d"] = P["d"] * f; o["solid"] = P["solid"]; o["packmu"] = P["mupack"]; box = prep(o); x, r = Z["x"] * f, Z["r"] * f; SHAPE["lean"] = o["lean"]; B = screw(o["size"]); d = o["dm"]; o["free"] = int(o["free"]); o["foot"] = int(o["foot"]); nb = len(B)
    if o["free"]: B = np.vstack([B, body(o["size"], o)])
    from scipy.spatial import cKDTree
    near = np.zeros(len(x), bool); t = cKDTree(x)
    for b in B:
        q = t.query_ball_point(b[:3], b[3] + r.max()); near[[i for i in q if np.linalg.norm(x[i] - b[:3]) < b[3] + 0.9 * r[i]]] = True
    x, r = x[~near], r[~near]; X = np.vstack([x, B[:, :3]]); RR = np.r_[r, B[:, 3]]; ty = np.r_[np.ones(len(x), int), np.full(len(B), 2)]; NN = len(X)
    top = 0.06 * o["size"] + 4 * d; l = lmp(); start(l, box, top); put(l, X, RR, ty, o["rho"]); T = math.sqrt(d / o["g"])
    for c in ("group grain type 1", "group screw type 2", "pair_style granular", f"pair_coeff 1 1 {law(o, o['mu'], o['roll'], o['gamma'])}", f"pair_coeff 1 2 {law(o, o['mus'], o['roll'], 0)}", f"pair_coeff 2 2 {law(o, 0.1, 0.01, 0)}", "neigh_modify exclude type 2 2", f"neighbor {0.25 * d} bin", "neigh_modify delay 0 every 5 check yes", f"timestep {o['dt']}", f"fix gr grain gravity {o['g']} vector 0 0 -1", "fix i grain nve/sphere", f"fix v grain viscous {o['mass'] * 3 / T}", "fix s screw move linear 0 0 0 units box"): l.command(c)
    walls(l, o, box, o["mu"], o["roll"], o["gamma"], "grain"); t0 = time.time()
    for c in ("compute fx screw reduce sum fx", "compute fz screw reduce sum fz", "variable my atom z*fx-x*fz", "compute my screw reduce sum v_my", "compute ke grain ke"): l.command(c)
    l.command("thermo_style custom step c_fx c_fz c_my c_ke"); l.command("thermo 1000000"); l.command("thermo_modify lost ignore"); n = int(6 * T / o["dt"]); l.command(f"run {n}"); l.command("unfix v")
    way = o["way"] / 1000 * o["size"]; steps = int(way / o["v"] / o["dt"]); ev = max(1, steps // 4000); av = max(1, steps // 200 // ev)
    l.command(f"fix av all ave/time {ev} {av} {ev * av} c_fx c_fz c_my c_ke file {name}.raw"); s0 = l.extract_global("ntimestep")
    if not o["free"]: l.command("unfix s"); l.command(f"fix s screw move linear {o['v']} 0 0 units box")
    else:
        S = o["size"]; M = o["mass_dart"] / 2 * S ** 3; I = M * (0.16 * S) ** 2 / 12; cx, cz = 0.003 * S, 0.0178 * S; open(name + ".body", "w").write(f"1\n1 {M} {cx} 0.0 {cz} {I} {I} {I} 0 0 0 0 0 0 0 0 0 0 0 0\n"); K = 2 * 10.0 ** 4 * S * o["g"] / 9.81
        for c in ("unfix s", f"group com id {NN - 2}", f"group rope id {NN}", f"group back id {NN - 1}", f"group nose id {NN - 3}", "velocity screw set 0 0 0", f"variable fr equal {K}*((step-{s0})*{o['dt'] * o['v']}-(xcm(rope,x)-{o['ropex'] / 1000 * S}))", f"variable rx equal v_fr*{math.cos(math.radians(o['up']))}", f"variable rz equal v_fr*{math.sin(math.radians(o['up']))}", "fix rp rope addforce v_rx 0 v_rz", f"fix wt com addforce 0 0 {-M * o['g']}",
                  f"fix s screw rigid single force 1 on off on torque 1 off on off infile {name}.body", "variable rxx equal xcm(rope,x)", "variable rzz equal xcm(rope,z)", "variable czz equal xcm(com,z)", "variable bzz equal xcm(back,z)", f"fix wn nose addforce 0 0 {-o['nosew'] / 2 * o['g']}", f"fix av2 all ave/time {ev} {av} {ev * av} v_fr v_rxx v_bzz v_czz file {name}.raw2"): l.command(c)
    for k in range(10): l.command(f"run {steps // 10}")
    a = np.loadtxt(name + ".raw"); u = (a[:, 0] - s0) * o["dt"] * o["v"]; keep = u > 0; a = a[keep]; u = u[keep]; F, Fz, M = -2 * a[:, 1], 2 * a[:, 2], 2 * a[:, 3]
    if o["free"]: b = np.loadtxt(name + ".raw2"); b = b[keep]; F = 2 * b[:, 1]; u = b[:, 2] - o["ropex"] / 1000 * o["size"]; tilt = np.degrees(np.arctan2(b[:, 4] - b[:, 3], 0.076 * o["size"])); rise = (b[:, 4] - 0.0178 * o["size"]) * 1000; Fz, M = rise, tilt
    np.savetxt(name + ".csv", np.c_[u * 1000, F, Fz, M], delimiter=",", header="way_mm,rope_N,rise_of_middle_mm,nose_up_deg" if o["free"] else "way_mm,hold_pair_N,down_pair_N(minus = soil pulls the screws down),moment_about_entry_Nm", comments="", fmt="%.5g")
    o.update(n=len(x), balls=len(B), steps=steps, seconds=round(time.time() - t0)); S = o["size"]; (o.update(tilt=[float(M[np.argmin(abs(u * 1000 - q))]) for q in (3, 6, 10)], rise=[float(Fz[np.argmin(abs(u * 1000 - q))]) for q in (3, 6, 10)]) if o["free"] else 0); dep = SHAPE["length"] * math.sin(math.radians(SHAPE["lean"])) / 1000 * S; o["depth_m"] = dep; bulk = o["rho"] * o["solid"]; o["bulk"] = bulk; sm = np.convolve(F, np.ones(9) / 9, "same"); u_ = u / S * 1000; last = u_ > 0.7 * o["way"]
    o["peak_N"] = float(sm[4:-4].max()); o["peak_way_mm"] = float(u[4 + sm[4:-4].argmax()] * 1000); o["late_N"] = float(F[last].mean()); o["late_sd"] = float(F[last].std()); q = np.abs(u_ - 5) < 1; o["at5_N"] = float(F[q].mean()) if q.any() else None; o["Nf"] = o["late_N"] / (bulk * o["g"] * dep ** 3); json.dump(o, open(name + ".json", "w"), indent=1); os.remove(name + ".raw"); xx, rr_, tt = grab(l); np.savez(name + "_end.npz", x=xx.astype("f4"), r=rr_.astype("f4"), t=tt.astype("i1"), x0=X.astype("f4"))
    print(name, "peak %.2f N at %.1f mm, late %.2f N, N %.2f, %d grains %d steps %d s" % (o["peak_N"], o["peak_way_mm"], o["late_N"], o["Nf"], len(x), steps, o["seconds"]), flush=True)
def shear(name, o):
    """grains between two rough plates (grains frozen in), sides periodic; upper plate carries the pressure p (Pa) and moves sideways"""
    P = json.load(open(o["pack"] + ".json")); Z = np.load(o["pack"] + ".npz"); o["d"] = P["d"]; prep(o); d = o["dm"]; x, r = Z["x"], Z["r"]; L = np.array([14, 9, 13]) * d; c0 = np.array([0.0 if o["seed"] == 1 else 0.07, 0.02, -0.09 if o["seed"] == 1 else -0.08])
    q = ((x > c0) & (x < c0 + L)).all(1); x, r = x[q] - c0, r[q]; l = lmp(); p, v = o["p"], o["vs"]
    for c in ("units si", "atom_style sphere", "atom_modify map array", "boundary p p f", "newton off", "comm_modify vel yes", f"region b block 0 {L[0]} 0 {L[1]} {-2 * d} {L[2] + 5 * d} units box", "create_box 3 b"): l.command(c)
    ty = np.where(x[:, 2] < 1.1 * d, 2, np.where(x[:, 2] > L[2] - 1.1 * d, 3, 1))
    put(l, x, r, ty, o["rho"]); A = L[0] * L[1]; W = p * A; nt = int((ty == 3).sum()); Mp = nt * o["mass"]
    for c in ("group lo type 2", "group up type 3", "group mid type 1", "pair_style granular", f"pair_coeff * * {law(o, o['mu'], o['roll'], o['gamma'])}", "neigh_modify exclude type 2 2", "neigh_modify exclude type 3 3", f"neighbor {0.3 * d} bin", "neigh_modify delay 0 every 5 check yes", f"timestep {o['dt']}", "fix i mid nve/sphere", "fix fl lo setforce 0 0 0",
              "compute fx up reduce sum fx", f"fix rv mid viscous {o['mass'] * 40}", "velocity all set 0 0 0", "compute fz up reduce sum fz"): l.command(c)
    # the plate: rigid, one mass, free up and down, driven along x
    l.command(f"fix rg up rigid single force 1 off off on torque 1 off off off"); l.command(f"fix ad up addforce 0 0 {-W / nt}"); l.command(f"fix dm up viscous {0.3 * math.sqrt(p * A * Mp / d) / nt}"); l.command("compute zz up reduce ave z"); l.command("thermo_style custom step c_fx c_zz"); l.command("thermo 1000000")
    n0 = int(20 * d * math.sqrt(o["rho"] / p) / o["dt"]); l.command(f"run {n0}"); z0 = l.extract_compute("zz", 0, 0); l.command("unfix rv"); l.command(f"velocity up set {v} NULL NULL units box"); l.command("unfix rg"); l.command(f"velocity up set {v} 0 NULL units box"); l.command("fix rg up rigid single force 1 off off on torque 1 off off off")
    way = o["strain"] * 10 * d; steps = int(way / v / o["dt"]); out = []; ev = max(1, steps // 3000); l.command(f"fix av all ave/time {ev} 20 {20 * ev} c_fx c_zz file {name}.raw"); l.command(f"run {steps}"); a = np.loadtxt(name + ".raw"); a = a[a[:, 0] > n0 + 20 * ev]; g = (a[:, 0] - n0) * o["dt"] * v / (10 * d); tau = -a[:, 1] / A; sm = np.convolve(tau, np.ones(5) / 5, "same"); o.update(n=len(x), tau_peak=float(sm[2:-2].max()), tau_late=float(tau[g > 0.6 * o["strain"]].mean()), rise=float((a[-1, 2] - z0) / d)); os.remove(name + ".raw"); json.dump(o, open(name + ".json", "w"), indent=1)
    print(name, "p %g gamma %g: peak %.1f Pa, late %.1f Pa, plate rises %.2f d" % (p, o["gamma"], o["tau_peak"], o["tau_late"], o["rise"]), flush=True)
DEF.update(p=500.0, vs=0.02, strain=0.5)
if __name__ == "__main__": o = args(sys.argv[3:]); dict(pack=pack, pull=pull, shear=shear)[sys.argv[1]](sys.argv[2], o)
