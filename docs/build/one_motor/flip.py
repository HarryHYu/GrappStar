"""Can the leg alone turn the plastic test dart from its back to its belly?  CALCULATED: mujoco with the real shapes (kedge/out37), every part cut into convex slices.
python flip.py        table of surfaces, motor strengths, arms on and off, pull of the cable  -> flip.txt, flip.json
Motor: a worm. It turns the leg out with w = W0 (1 - load / STALL) and never runs backwards. W0 = 178 degrees in 3.8 s at 8 V (the program's own number, not measured).
STALL = 0.21 N m at 8 V is an old working value of the project, NOT measured. Therefore it is varied."""
import sys, os, math, json, numpy as np, mujoco
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dart_one_evening")); from paths import M, J, SCR
HERE = os.path.dirname(os.path.abspath(__file__)); RHO = 1.24e-3; W0 = math.radians(178)/3.8; HX, HZ = 33., 14.5; import trimesh
BODY = ["frame", "leg_carrier", "deck", "deck2", "hatch", "cover_top", "tail_plate", "cap_L", "cap_R", "coupler_L", "coupler_R", "leg_coupler_L", "leg_coupler_R"]; ARMS = [f"drill_leg_{s}{k}" for s in "LR" for k in ("", "_auger")]
def slices(names, step=9.):
    """convex hulls of the parts, cut along x: close to the outside shape the ground feels"""
    o = []
    for n in names:
        v = M(n); lo, hi = v.bounds[:, 0]; k = max(1, int(math.ceil((hi-lo)/step))); e = np.linspace(lo, hi, k+1); f = v
        for a, b in zip(e[:-1], e[1:]):
            q = trimesh.intersections.slice_mesh_plane(f, [1, 0, 0], [a-1e-6, 0, 0]); q = trimesh.intersections.slice_mesh_plane(q, [-1, 0, 0], [b+1e-6, 0, 0])
            if len(q.vertices) < 5 or np.ptp(q.vertices, axis=0).min() < .05: continue
            o.append(q.convex_hull)
    return o
CACHE = {}
def shapes(arms, belly):
    if (arms, belly) not in CACHE: CACHE[arms, belly] = (slices(BODY+(["cover_belly"] if belly else [])+(ARMS if arms else [])), slices(["righting_leg"], 7.))
    return CACHE[arms, belly]
def weigh(arms, belly):
    P = [(abs(M(n).volume)*RHO, M(n).center_mass) for n in BODY+(["cover_belly"] if belly else [])+(ARMS if arms else [])]+[(13., np.array([33., 0, -1.])), (4., M("screws").centroid), (1.7, M("inserts").centroid), (2.5, np.array([50., 0, 6.])), (1., np.array([90, 0, 0.]))]      # leg motor 13 g, screws, brass, card roll, tape
    m = sum(p for p, _ in P); return m, sum(p*c for p, c in P)/m
def run(mu=.5, stall=.21, volt=1., arms=True, belly=False, roll=0., slope=0., cable=0., soft=.004, T=16., film=None, extra=0.):
    H, L = shapes(arms, belly); m, c = weigh(arms, belly); m += extra; ml = abs(M("righting_leg").volume)*RHO; cl = M("righting_leg").center_mass
    a = "".join(f'<mesh name="{p}{i}" vertex="{" ".join(f"{x:.5f}" for x in ((q.vertices-o)/1000).ravel())}"/>' for p, S, o in (("h", H, np.zeros(3)), ("l", L, np.array([HX, 0, HZ]))) for i, q in enumerate(S))
    g = lambda p, S, ct: "".join(f'<geom type="mesh" mesh="{p}{i}" mass="0" friction="{mu} .003 .0001" contype="1" conaffinity="2" solref="{soft} 1"/>' for i in range(len(S)))
    I = lambda mm, ext: " ".join(f"{mm/1000*x/12*1e-6:.3e}" for x in (ext[1]**2+ext[2]**2, ext[0]**2+ext[2]**2, ext[0]**2+ext[1]**2))
    x = f"""<mujoco><compiler angle="radian" inertiafromgeom="false" balanceinertia="true"/><option timestep=".0005" gravity="{9.81*math.sin(math.radians(slope))} 0 {-9.81*math.cos(math.radians(slope))}" cone="elliptic" impratio="5"/><asset>{a}</asset><worldbody><geom type="plane" size="2 2 .1" friction="{mu} .003 .0001" contype="2" conaffinity="1" solref="{soft} 1"/>
<body name="d" pos="0 0 .04"><freejoint/><inertial pos="{c[0]/1000:.5f} {c[1]/1000:.5f} {c[2]/1000:.5f}" mass="{m/1000:.5f}" diaginertia="{I(m, (120, 40, 35))}"/>{g('h', H, 0)}<site name="tail" pos=".156 0 -.005"/>
<body name="leg" pos="{HX/1000} 0 {HZ/1000}"><joint name="j" axis="0 1 0" damping=".0005" armature="2e-5"/><inertial pos="{(cl[0]-HX)/1000:.5f} 0 {(cl[2]-HZ)/1000:.5f}" mass="{ml/1000:.5f}" diaginertia="{I(ml, (120, 30, 8))}"/>{g('l', L, 0)}</body></body></worldbody>
<actuator><position joint="j" kp="25" kv=".12"/></actuator></mujoco>"""
    mod = mujoco.MjModel.from_xml_string(x); d = mujoco.MjData(mod); r = math.pi+math.radians(roll); d.qpos[:7] = [0, 0, .035, math.cos(r/2), math.sin(r/2), 0, 0]; th = 0.; peak = hold = 0.; up = None; tail = mod.site("tail").id; bd = mod.body("d").id; stand = 0.; tr = []; dt = mod.opt.timestep; sg = -1; stuck = 0.; lf = 0.; al = dt/.05; ah = dt/.01; hf = 0.
    for k in range(int(T/dt)):
        t = k*dt; load = float(d.actuator_force[0])*sg; lf += al*(load-lf); hf += ah*(load-hf); R = d.xmat[bd].reshape(3, 3); upz = R[2, 2]; done = up is not None
        if t > .6 and th < math.radians(178) and not done:
            w = W0*volt*max(0., 1-max(load, 0)/(stall*volt)); th += w*dt; peak = max(peak, lf); stuck = stuck+dt if w < .05*W0*volt else 0.
        hold = max(hold, abs(hf)) if t > .6 else 0.; d.ctrl[0] = sg*th
        if cable: v = np.array([d.site_xpos[tail][0], d.site_xpos[tail][1], 0])-np.array([.8, 0, 0]); f = -v/np.linalg.norm(v)*cable; d.xfrc_applied[bd][:3] = f; d.xfrc_applied[bd][3:] = np.cross(d.site_xpos[tail]-d.xipos[bd], f)
        mujoco.mj_step(mod, d)
        if upz > .94 and up is None: stand += dt; up = t if stand > .3 else None
        elif up is None: stand = 0.
        if film is not None and k % 100 == 0: film.append((t, d.qpos.copy(), math.degrees(th), load))
        if k % 40 == 0: tr.append((t, math.degrees(th), load, upz))
        if up and t > up+.8 or stuck > 3.: break
    return dict(ok=up is not None, t=round(up or t, 1), leg=round(math.degrees(th)), need=round(peak, 3), held=round(hold, 3), upz=round(float(d.xmat[bd].reshape(3, 3)[2, 2]), 2)), tr
def job(a): n, k = a; return n, k, run(**k)[0]
if __name__ == "__main__":
    from multiprocessing import Pool
    o = []; say = lambda t: (o.append(t), print(t, flush=True)); m, c = weigh(True, False); m2, c2 = weigh(False, False); ml = abs(M("righting_leg").volume)*RHO
    say(f"plastic dart with the leg motor, no belly cover: {m+ml:.0f} g with drills, {m2+ml:.0f} g without; middle of the weight {c[0]:.0f} mm behind the nose end")
    F = (m+ml)/1000*9.81*(c[0]-18)/(156-18); say(f"by hand, first moment: the leg's end must push {F:.2f} N = {F/9.81*1000:.0f} g, that is {F*.123:.3f} N m at the motor")
    T = []
    for ar in (True, False):
        for mu, n in ((.2, "smooth table"), (.35, "wood"), (.6, "carpet"), (.9, "rough mat")): T += [(f"{n}, drills {'on' if ar else 'off'}", dict(mu=mu, arms=ar, roll=q, soft=.004 if mu < .5 else .012)) for q in (0, 10, -20)]
    for st in (.15, .12, .10, .08, .06, .05): T += [(f"motor only {st} N m strong", dict(mu=.6, stall=st, roll=q)) for q in (0, 10)]
    for v in (.75, .6): T += [(f"{8*v:.1f} V instead of 8", dict(mu=.6, volt=v, roll=q)) for q in (0, 10)]
    for f in (.1, .2, .4, .8): T += [(f"cable pulls back with {f*102:.0f} g", dict(mu=.6, cable=f, roll=q)) for q in (0, 10)]
    for z in (-5, 5, 10): T += [(f"slope {z} degrees (plus = tail downhill)", dict(mu=.6, slope=z, roll=q)) for q in (0, 10)]
    T += [("soft grass", dict(mu=.7, soft=.03, roll=q)) for q in (0, 10, -20)]+[("belly cover on", dict(mu=.6, belly=True, roll=q)) for q in (0, 10)]+[("lies on its side", dict(mu=.6, roll=q)) for q in (60, 90, -90)]
    with Pool(4) as p: R = p.map(job, T, chunksize=1)
    G = {}; [G.setdefault(n, []).append(r) for n, _, r in R]
    for n, v in G.items(): say(f"{n:44s} upright {sum(r['ok'] for r in v)} of {len(v)}; needs {max(r['need'] for r in v):.3f} N m, held after the fall {max(r['held'] for r in v):.2f}; {min(r['t'] for r in v)} to {max(r['t'] for r in v)} s; leg at {[r['leg'] for r in v]}")
    open(HERE+"/flip.txt", "w").write("\n".join(o)+"\n"); json.dump([dict(name=n, set=k, **r) for n, k, r in R], open(HERE+"/flip.json", "w"), indent=0)
