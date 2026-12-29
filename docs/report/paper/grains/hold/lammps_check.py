"""The same grain mix in LAMMPS (periodic cube, side pressure held, squeezed from the top), to check hold.cpp mode=tri. usage: lammps_check.py mu mur coh s3"""
import sys, numpy as np
from lammps import lammps
mu, mur, coh, s3 = map(float, sys.argv[1:5]); d = 5e-3; E = 2e6; re = d / 4; kn = 4 * E * re; kt = kn / 2; m = 2650 * np.pi / 6 * d ** 3; dt = .09 * np.pi * np.sqrt(m / 2 / kn) * .7; gn = 2 * .35 * np.sqrt(m / 2 * kn)
L = 12 * d; B = 11 * 1.3 * d; n = 1331; S = (n * np.pi / 6 * d ** 3 * 1.04 / .60) ** (1 / 3); rng = np.random.default_rng(1); l = lammps(cmdargs=["-log", "lmp.log", "-screen", "none"]); c = l.commands_string
c(f"""units si
atom_style sphere
comm_modify vel yes
boundary p p p
newton off
region b block 0 {B} 0 {B} 0 {B}
create_box 1 b
""")
g = (np.stack(np.meshgrid(*[np.arange(11)] * 3), -1).reshape(-1, 3) + .5) * 1.3 * d + (rng.random((n, 3)) - .5) * .05 * d
l.create_atoms(n, None, [1] * n, g.ravel().tolist())
c(f"""set group all density 2650
set group all diameter {d}
""")
nat = l.get_natoms()
for a in range(1, int(nat) + 1): c(f"set atom {a} diameter {d*(.8+.4*rng.random()):.6f} density 2650")
def pair(mu, mur, f):   # f = stickiness as a constant pull; LAMMPS "dmt" works with Hertz only, so the check is for dry grains
    c(f"""pair_style granular
pair_coeff * * hooke {kn} {gn} damping velocity tangential linear_history {kt} 0.0 {mu} rolling sds {kt} 0.0 {mur*2} twisting none""")
pair(.3, 0, 0)
c(f"""timestep {dt}
neighbor {d*.3} bin
neigh_modify delay 0 every 1 check yes
fix i all nve/sphere
fix mo all momentum 100 linear 1 1 1
fix v all viscous 1e-3
fix e all deform 1 x final 0 {S} y final 0 {S} z final 0 {S} remap x
thermo 1000
run 12000
unfix e
fix p all press/berendsen iso {s3} {s3} 0.01 modulus {E/8}
thermo 1000
run 14000
""")
P = lambda k: l.extract_compute("thermo_press", 0, 1)[k]
pair(mu, mur, 0); c(f"unfix v\nfix v all viscous 2e-4\nrun 5000\nunfix p\nunfix v\nfix p all press/berendsen x {s3} {s3} 0.004 y {s3} {s3} 0.004 modulus {E/15}\nfix e all deform 1 z erate -0.15 remap none")
c("compute pp all pressure NULL virial\nvariable a equal c_pp[1]\nvariable b equal c_pp[2]\nvariable z equal c_pp[3]\nfix av all ave/time 5 200 1000 v_a v_b v_z\nthermo_style custom step c_pp[1] c_pp[2] c_pp[3] vol")
rows = []
vol = lambda: l.get_thermo("vol"); vs = n * np.pi / 6 * d ** 3 * 1.04; print("grains", nat, "share at start", vs / vol())
for k in range(int(.12 / .15 / dt / 1000)): c("run 1000"); rows.append([l.extract_fix("av", 0, 1, j) for j in range(3)])
r = np.array(rows[1:]); s3m = r[:, :2].mean(1); s1 = r[:, 2]; i = (s1 / s3m).argmax(); h = len(r) * 6 // 10
print(f"LAMMPS mu {mu} mur {mur} s3 {s3:.0f}: peak s1/s3 {np.convolve(s1/s3m,np.ones(3)/3,'valid').max():.2f}, late {(s1[h:]/s3m[h:]).mean():.2f}")
