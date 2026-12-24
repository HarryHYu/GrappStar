"""The 140 g scoop thrown underarm on a cord: how far, how does it lie, how far until it stands on its nose?   python by_hand.py > by_hand.txt   MuJoCo, HARD flat ground (as ../one_scoop/land.py), 100 throws a line.
Bite here = nose and line end on the ground, right way up, for 1 cm of way. Whether the edge then cuts in: dig_in.py, blunt.py. Real sand is softer and stops the tumbling sooner."""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../one_scoop"); sys.path.insert(0, H+"/../light_launcher/round2"); sys.dont_write_bytecode = True
import numpy as np, trimesh, mujoco, land, scoop_cad as SC; from multiprocessing import Pool; from throw import fly
P0, M0 = land.parts, land.masses
def two(p):
    """a second blade, mirrored at the arm; no hoop. The arm's line runs through the hinge at p['ang']"""
    b, a, h = P0(p); t = math.radians(p["ang"]); n = np.array([-math.sin(t), 0, math.cos(t)]); T = np.eye(4); T[:3, :3] -= 2*np.outer(n, n); T[:3, 3] = 2*n*(n@np.array([p["hinge"], 0, 0])); c = b.copy(); c.apply_transform(T); c = trimesh.convex.convex_hull(c.vertices); return b, a, [c]
def mass2(p):
    b, a, h = two(p); m = trimesh.boolean.union([b, a, *h], engine="manifold"); g = m.volume*SC.RHO; W = [(g, m.center_mass), (p["eye_g"], SC.eye(p)-[8*p["s"], 0, 0])]; M = sum(w for w, _ in W); return m, g, M, sum(w*np.array(c) for w, c in W)/M, W
def setup(two_): land.parts, land.masses = (two, mass2) if two_ else (P0, M0)
def job(x):
    s, tw, mu, v, spin, seed, n = x; setup(tw); p = SC.par(s, edge=.3); m = land.model(p, mu); rng = np.random.default_rng(seed); o = []; r_ = p["h1"]/2000; b = m.body("a").id; e, t = m.site("eye").id, m.site("tip").id
    for _ in range(n):
        d = mujoco.MjData(m); q = rng.normal(size=4); d.qpos[3:7] = q/np.linalg.norm(q); d.qpos[:3] = [0, 0, .8]; u = math.radians(rng.normal(35, 6)); w = v*rng.normal(1, .08); d.qvel[:3] = [w*math.cos(u), rng.normal(0, .3), w*math.sin(u)]; d.qvel[3:] = rng.normal(size=3)*spin; first = None
        for i in range(9000):
            V = d.qvel[:3]; sp = np.linalg.norm(V); d.qfrc_applied[:] = 0
            if d.qpos[0] > .3 and sp > .3: r = np.array([0, 0, .9])-d.site_xpos[e]; mujoco.mj_applyFT(m, d, (.15+.0007*sp*sp)*r/np.linalg.norm(r), np.zeros(3), d.site_xpos[e], b, d.qfrc_applied)
            mujoco.mj_step(m, d)
            if first is None and d.ncon: first = d.qpos[0]
        U = d.xmat[b].reshape(3, 3)[2, 2]; pose = 0 if U > .5 else 1 if U < -.5 else 2; x0 = d.site_xpos[e].copy(); L = np.linalg.norm(np.array([0, 0, .5])-x0); run = 0; way = lean = np.nan
        for i in range(20000):                                            # 2 m at 20 cm/s, hand 50 cm high
            L -= .2*.0005; r = np.array([0, 0, .5])-d.site_xpos[e]; l = np.linalg.norm(r); T = min(max((l-L)*400, 0), 4.); d.qfrc_applied[:] = 0; mujoco.mj_applyFT(m, d, T*r/l, np.zeros(3), d.site_xpos[e], b, d.qfrc_applied); mujoco.mj_step(m, d)
            U = abs(d.xmat[b].reshape(3, 3)[2, 2]) if tw else d.xmat[b].reshape(3, 3)[2, 2]
            if tw:                                                        # either blade may be the lower one
                low = min(d.site_xpos[t][2], (d.xpos[b]+d.xmat[b].reshape(3, 3)@TIP2)[2]) if (TIP2 := tip2(p)) is not None else 1
            else: low = d.site_xpos[t][2]
            run = run+1 if U > .25 and low < .008 and d.site_xpos[e][2] < r_+.015 else 0
            if run > 100: way = i*.0005*20; lean = math.degrees(math.asin(min(1, abs(d.xmat[b].reshape(3, 3)[2, 1])))); break
        o.append((first, pose, way, x0[0], lean))
    return o
def tip2(p): t = math.radians(p["ang"]); n = np.array([-math.sin(t), 0, math.cos(t)]); a = np.array([p["L"], 0, 0]); h = np.array([p["hinge"], 0, 0]); return (a-2*n*(n@(a-h)))/1e3
if __name__ == "__main__":
    print("throw of a point mass on a 1 mm line, underarm, let go at 0.8 m, 35 degrees up (throw.py gives 27):")
    for g in (104, 140): print(f"  {g} g: " + ", ".join(f"{v} m/s {fly(v, g/1e3, h=.8)[0]:.1f} m" for v in (5, 6, 7, 8, 9, 10)))
    with Pool(4) as pool:
        for nm, tw in (("one blade, hoop", False), ("two blades, no hoop", True)):
            setup(tw); q = SC.par(.8125, edge=.3); print(nm, f"weighs {land.masses(q)[2]:.0f} g")
            for mu in (.4, .6):
                for spin in (2., 10.):
                    r = np.array(sum(pool.map(job, [(.8125, tw, mu, 7.5, spin, k, 5) for k in range(20)], chunksize=1), [])); w = r[:, 2]; ok = ~np.isnan(w); f = lambda z: 100*np.mean(ok & (np.nan_to_num(w, nan=9e9) <= z))
                    print(f"  friction {mu}, tumbling {spin:.0f} rad/s: lands {np.median(r[:,0]):.1f} m, stops {np.median(r[:,3]):.1f} m; right way up {np.mean(r[:,1]==0)*100:.0f}, upside down {np.mean(r[:,1]==1)*100:.0f}, on its side {np.mean(r[:,1]==2)*100:.0f}; on its nose after 0.25 / 0.5 / 1 / 2 m of pulling: {f(25):.0f} / {f(50):.0f} / {f(100):.0f} / {f(200):.0f}; leans sideways by {np.nanmedian(r[:,4]):.0f} degrees, over 30 in {np.mean(r[:,4]>30)*100:.0f}", flush=True)
