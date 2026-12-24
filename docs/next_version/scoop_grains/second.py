"""The plate of validate.py in LIGGGHTS, same balls at the same places. python second.py down|90|30|-30 [mu] [mu_plate] [seed] [cores]"""
from run import *; from validate import A, BB, TT, Lx, Ly, Z, MEAS
def main(what="down", mu=.1, mp=.27, seed=1, cores=4, E=1e8, v=.1):
    down = what == "down"; ang = 0. if down else float(what); src = f"cp{'' if down else '2'}3.2_{seed}.txt"; src = "bed_" + src if down else src; a = grains(src); one = grains(f"bed_cp3.2_{seed}.txt"); top = np.percentile(one[:, 2], 99.5) + .0016; X = Lx if down else 2 * Lx
    P = np.array([Lx / 2, Ly / 2, top + TT / 2e3 + .001] if down else [.05, Ly / 2, top - Z]); t = np.radians(ang)
    if not down:                                                                                                                       # take out the balls inside the plate
        q = a[:, :3] - P; u = np.c_[q[:, 0] * np.cos(t) + q[:, 2] * np.sin(t), q[:, 1], -q[:, 0] * np.sin(t) + q[:, 2] * np.cos(t)]; w = np.maximum(abs(u) - np.array([A, BB, TT]) / 2e3, 0); a = a[np.linalg.norm(w, axis=1) > .95 * a[:, 3]]
    n = f"L_{what}_{mu}_{mp}_{seed}_{E:g}"; p = f"{DEM}/{n}"; stl = plate("q" + n, A, BB, TT, ang)
    with open(p + ".data", "w") as f:
        f.write(f"balls\n\n{len(a)} atoms\n2 atom types\n\n0 {X} xlo xhi\n0 {Ly} ylo yhi\n-0.001 {top + .05:.4f} zlo zhi\n\nAtoms\n\n"); [f.write(f"{i+1} 1 {2*r:.7g} 2600 {x % X:.8g} {y % Ly:.8g} {z:.8g}\n") for i, (x, y, z, r) in enumerate(a)]
    dt = 9e-6; T = (.066 if down else .075) / v; mv = f"0. 0. {-v}" if down else f"{v} 0. 0."
    open(p + ".in", "w").write(f"""atom_style granular
atom_modify map array
boundary p p f
newton off
communicate single vel yes
units si
read_data {n}.data
neighbor 0.0008 bin
neigh_modify delay 0
fix m1 all property/global youngsModulus peratomtype {E} {E}
fix m2 all property/global poissonsRatio peratomtype 0.3 0.3
fix m3 all property/global coefficientRestitution peratomtypepair 2 0.4 0.4 0.4 0.4
fix m4 all property/global coefficientFriction peratomtypepair 2 {mu} {mp} {mp} {mu}
pair_style gran model hertz tangential history
pair_coeff * *
timestep {dt}
fix gr all gravity 9.81 vector 0.0 0.0 -1.0
fix floor all wall/gran model hertz tangential history primitive type 1 zplane 0.0
fix pl all mesh/surface/stress file q{n}.stl type 2 scale 0.001 move {P[0]:.8g} {P[1]:.8g} {P[2]:.8g}
fix w all wall/gran model hertz tangential history mesh n_meshes 1 meshes pl
fix ii all nve/sphere
fix mo all move/mesh mesh pl linear {mv}
variable t equal time
variable fx equal f_pl[1]
variable fz equal f_pl[3]
fix av all ave/time 10 110 1100 v_t v_fx v_fz file {n}.out
thermo 5000
thermo_style custom step atoms ke cpu
run {int(T / dt)}
""")
    if not os.path.exists(p + ".ok"):
        r = subprocess.run(["mpirun", "--allow-run-as-root", "--oversubscribe", "-np", str(cores), "liggghts", "-in", n + ".in"], cwd=DEM, capture_output=True, text=True); open(p + ".scr", "w").write(r.stdout + r.stderr)
        if r.returncode or "ERROR" in r.stdout + r.stderr: raise SystemExit(n + " failed\n" + (r.stdout + r.stderr)[-900:])
        open(p + ".ok", "w").write("")
    o = np.loadtxt(p + ".out"); t, fx, fz = o[:, 1], o[:, 2], o[:, 3]; area = A * BB / 100
    if down: z = (v * t - .001) * 100; q = (z > 2.5) & (z < 5.6); print(f"LIGGGHTS friction {mu} seed {seed}: down {(fz[q] / area / z[q]).mean():.3f}, measured 0.293", flush=True)
    else: q = v * t > .035; f = area * Z * 100; print(f"LIGGGHTS friction {mu} seed {seed}: drag {what}: up {fz[q].mean()/f:+.3f} back {-fx[q].mean()/f:.3f}, measured " + {"90": "+0.006 0.069", "30": "+0.099 0.073", "-30": "-0.022 0.033"}[what], flush=True)
if __name__ == "__main__": a = sys.argv[1:]; main(a[0], *map(float, a[1:3]), *map(int, a[3:5]))
