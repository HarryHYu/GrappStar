"""Throws the anchor many times with random spin on ground, lets it come to rest, then pulls the line slowly. Counts: point down and right way up?
Ground here is HARD (nothing digs in), so a point that is down stays only by friction. MuJoCo, rigid bodies."""
import mujoco, numpy as np, sys, trimesh
from anchor_cad import *
def model(p, mu=.6, slope=0.0, bumps=False):
    o = assemble(p); mm = mass(o, p); M = sum(mm.values()); c = cog(o)
    allm = [(m, r) for m, r in o.values()]; I = np.zeros((3, 3))
    for m, r in allm: m2 = m.copy(); m2.density = r; I += m2.moment_inertia + m2.volume*r*((m2.center_mass-c)@(m2.center_mass-c)*np.eye(3)-np.outer(m2.center_mass-c, m2.center_mass-c))
    I *= M/sum(m.volume*r for m, r in allm)
    parts = [o["fluke"][0].convex_hull, o["steel nose"][0].convex_hull]
    k = o["shank"][0]; parts += [k.slice_plane([62, 0, 0], [-1, 0, 0], cap=True).convex_hull, k.slice_plane([62, 0, 0], [1, 0, 0], cap=True).convex_hull]
    h = o["hoop"][0]; b = math.radians(p.beta); ang = np.linspace(0, math.pi, 9); hc = h.center_mass
    pts = h.vertices; y = pts[:, 1]; q = np.linspace(y.min(), y.max(), 9)
    for i in range(8): 
        s = pts[(y >= q[i]-2.5) & (y <= q[i+1]+2.5)]
        if len(s) > 4: parts.append(trimesh.convex.convex_hull(s))
    mesh = "".join(f'<mesh name="m{i}" scale=".001 .001 .001" vertex="{" ".join(f"{v:.3f}" for v in m.vertices.ravel())}"/>' for i, m in enumerate(parts))
    geo = "".join(f'<geom type="mesh" mesh="m{i}" friction="{mu} .005 .0005" mass="0" solref=".004 1" condim="4"/>' for i in range(len(parts)))
    f = I*1e-9*1.0
    xml = f'''<mujoco><compiler balanceinertia="true"/><option timestep=".0005" integrator="implicitfast" gravity="{-9.81*math.sin(slope)} 0 {-9.81*math.cos(slope)}"/><asset>{mesh}</asset>
    <worldbody><geom type="plane" size="20 20 .1" friction="{mu} .005 .0005" solref=".004 1"/><body name="a" pos="0 0 .5"><freejoint/>
    <inertial pos="{c[0]/1e3} {c[1]/1e3} {c[2]/1e3}" mass="{M/1e3}" fullinertia="{f[0,0]} {f[1,1]} {f[2,2]} {f[0,1]} {f[0,2]} {f[1,2]}"/>{geo}<site name="eye" pos="{(p.S-7)/1e3} 0 0"/><site name="tip" pos="{(p.L+3)/1e3*math.cos(b)} 0 {-(p.L+3)/1e3*math.sin(b)}"/></body></worldbody></mujoco>'''
    return mujoco.MjModel.from_xml_string(xml), M
def trial(m, rng, pull=.45, v=.10, hold=6.0):
    d = mujoco.MjData(m); q = rng.normal(size=4); d.qpos[3:7] = q/np.linalg.norm(q); d.qpos[:3] = [0, 0, .3]
    d.qvel[:3] = [-4, rng.normal()*.2, 1.0]; d.qvel[3:] = rng.normal(size=3)*6
    a = m.body("a").id; e = m.site("eye").id; t = m.site("tip").id
    for _ in range(4000): mujoco.mj_step(m, d)
    R0 = d.xmat[a].reshape(3, 3).copy(); eye = d.site_xpos[e].copy(); win = np.array([eye[0]+3.0, eye[1], .12]); L = np.linalg.norm(win-eye)
    n = int(pull/v/.0005); best = 0; run_ = 0
    for i in range(n):
        L -= v*.0005; r = win-d.site_xpos[e]; l = np.linalg.norm(r); T = min(max((l-L)*400, 0), hold); d.qfrc_applied[:] = 0
        mujoco.mj_applyFT(m, d, T*r/l, np.zeros(3), d.site_xpos[e], a, d.qfrc_applied); mujoco.mj_step(m, d)
        up = d.xmat[a].reshape(3, 3)[2, 2]                       # biting pose: point and eye low, right way up, for 0.1 s (1 cm of pull)
        run_ = run_+1 if up > .25 and d.site_xpos[t][2] < .008 and d.site_xpos[e][2] < .035 else 0; best = max(best, run_)
        if best > 200: return 1, R0[2, 2], up, i*.0005*v*100
    return 0, R0[2, 2], up, 99
if __name__ == "__main__":
    N = int(sys.argv[1]); seed = int(sys.argv[2])
    for spec in sys.argv[3:]:                                    # e.g. wide:bend=25,eye_g=12:0.5   (head : changes : friction)
        kind, ch, mu = spec.split(":"); k = {a.split("=")[0]: float(a.split("=")[1]) for a in ch.split(",") if a}
        m, M = model(head(kind, **k), float(mu)); rng = np.random.default_rng(seed); r = np.array([trial(m, rng) for _ in range(N)]); g = r[:, 0] > 0
        print(f"{spec:34} {M:.0f} g: lands right way up {np.mean(r[:,1]>.3)*100:3.0f} %, gets into biting pose within 45 cm {np.mean(g)*100:3.0f} % (n={N}), middle {np.median(r[g,3]) if g.any() else 0:.0f} cm; others end at {dict(zip(*np.unique(np.round(r[~g,2],1),return_counts=True)))}", flush=True)
