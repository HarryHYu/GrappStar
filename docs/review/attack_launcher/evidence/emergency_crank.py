"""Emergency shot by hand with the motor side fitted, filament pins out: does the drum let go in time, and what happens to the crank if not?
Angles from D51.md / params (play 36, collar 29.3 deg, release 431.9, ready 411). Inertias from the print meshes."""
from common import *
import math
rho = {"PLA": 1.24e-6, "PPA-CF": 1.25e-6}
def J(name, off=(0, 0)):                               # kg mm2 about the part's own z axis
    m = tm(name); v = model(name); g = v.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts))
    t.density = rho[PART[name]["material"]]; c = t.center_mass; return t.moment_inertia[2, 2] + t.mass * (c[0]**2 + c[1]**2), t.mass
r = 27.0; k = 1.5                                       # pack radius, drum turns per main shaft turn
parts = [("winch_drum", 1), ("winch_collar", 1), ("winch_shaft", 1), ("winch_gear", 1), ("winch_idler_1", 20/26), ("winch_idler_2", 20/26), ("winch_idler_3", 20/26),
         ("drum_coupler", 1/k), ("drum_shaft", 1/k), ("motor_pinion", 44/16/k)]
tot = 0
for n, q in parts:
    j, m = J(n); tot += j * q * q; print(f"  {n:15s} {m*1000:5.0f} g  J {j:7.1f} kg mm2, seen at the drum {j*q*q:7.1f}")
me = tot / r**2; md, ms = 0.252, 0.152
print(f"gear train + drum seen by the line: {me*1000:.0f} g   (drum alone {J('winch_drum')[0]/r**2*1000:.0f} g)")
F = lambda n, x: n * (4.0 + 0.114 * (x + 23.8)); E = lambda n, x: n * (4.0 * x + 0.057 * ((x + 23.8)**2 - 23.8**2)) / 1000
for n in (1, 2, 3):
    W = E(n, 241) * 0.855                               # friction as in the project's shot (2.14 of 14.78 J)
    v0, v1 = math.sqrt(2*W/(md+ms+0.024+0.061)), math.sqrt(2*W/(md+ms+me+0.061))   # 61 g = a third of the springs (3 x ...), 24 g drum
    w = v1 / (r/1000) / k
    print(f"{n} springs: dart {v0:.1f} m/s with a free drum, {v1:.1f} with the train on it; line {F(n,241)*me/(md+ms+me):.0f} N; train {0.5*me*v1**2:.1f} J; main shaft {w*9.55:.0f} rpm ")
    # the train then takes the crank along: sleeve, extension, crank (arm 110) and, through the one-way bearings, both launcher gears
    Jt = me * r**2 * k**2; Jc = sum(q * q * J(a)[0] for a, q in (("launch_sleeve", 1), ("launch_drive_gear", 1), ("launch_big_gear", 26/40)))
    Jh = 55081e-9 * 1240 * 0.5 * 110**2 * 0.65 * 1.0    # crank 68 g, about two thirds of it in the handle half
    w2 = w * (Jt + 0) / (Jt + Jc + Jh); print(f'     if it then takes a loose crank along: handle about {w2*0.11:.0f} m/s, turning energy of crank and gears {0.5*(Jt+Jc+Jh)*1e-6*w2**2:.1f} J (rough)')
print("\nWhen is the drum free? A stroke is 90 deg. After an up stroke the sleeve first leads by 36 deg, then the main shaft turns, then 29.3 deg for the collar:")
print("  drum free only from", 36 + 29.3, "deg of a stroke on: if the shot comes earlier the train hangs on the line. Share of a stroke:", round((36+29.3)/90, 2))
print("  first push from READY: release after", round(431.9-411, 1), "deg: drum NOT free")

# free play and overlap straight from the meshes
cup = model("launch_sleeve").slice(-42.0)              # the six sided cup
hx = model("drum_shaft"); b = hx.bounding_box()
hexs = hx.slice(b[2] + 40.0)
ok = [a for a in np.arange(-60, 60, 0.5) if (cup ^ hexs.rotate(float(a))).area() < 0.05]
runs = np.split(np.array(ok), np.where(np.diff(ok) > 0.6)[0] + 1)
print("free play of the main shaft in the sleeve's cup, measured:", [round(float(q[-1] - q[0]), 1) for q in runs if q[0] > -59.9 and q[-1] < 59.4], "deg")
