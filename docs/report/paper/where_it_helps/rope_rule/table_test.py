"""The kitchen table test in a physics program (MuJoCo): a toy car of 300 g, wheels taped, a pencil in front, a string at 3, 6 and 12 cm. At which pull do the rear wheels lift? SIMULATED, NOT TESTED.
python table_test.py -> table_test.txt   (needs mujoco, numpy)"""
import math, os, numpy as np, mujoco
H = os.path.dirname(os.path.abspath(__file__)); G = 9.81; R, BASE, PENCIL = .012, .10, .0035      # wheel radius, wheelbase, pencil radius (7 mm thick)
def world(h, mast_k=None, tape=None, rub=.5, pencil_rub=.4, free=False, back=.05, mass=.30, up=.02, wheel=R):
    """mast_k: stiffness of the mast's foot, N m/rad; None = rigid. tape: force in N at which the tape lets the pencil slide; None = holds"""
    joint = lambda n: f'<joint name="{n}" type="hinge" axis="0 1 0" damping="1e-5"/>' if free else ""
    w = lambda n, x, y: f'<body pos="{x} {y} 0">{joint(n)}<geom type="cylinder" size="{wheel} .004" euler="90 0 0" mass=".002" friction="{rub} .001 .0001"/></body>'
    mast = f'<body name="mast" pos="{-.005} 0 .012">{f"""<joint name="bend" type="hinge" axis="0 1 0" stiffness="{mast_k}" damping="{max(mast_k*.02, 1e-5)}"/>""" if mast_k else ""}<geom type="box" size=".001 .01 .06" pos="0 0 .06" mass=".003" contype="0" conaffinity="0"/><site name="hole" pos="0 0 {h-wheel-.012}"/></body>'
    m = mass-.011
    return mujoco.MjModel.from_xml_string(f"""<mujoco><compiler angle="degree"/><option timestep="0.0002" integrator="implicitfast" cone="elliptic" impratio="20"/><default><geom solref="0.002 1" solimp=".99 .999 .0001"/></default><worldbody>
      <geom type="plane" size="1 1 .1" friction="{rub} .001 .0001"/><body name="pencil" pos="0 0 0">{f"""<joint name="slide" type="slide" axis="1 0 0" frictionloss="{tape}" damping=".5"/><inertial pos="0 0 0" mass=".005" diaginertia="1e-6 1e-6 1e-6"/>""" if tape else ""}<geom name="pencil" type="capsule" size="{PENCIL} .06" pos="{math.sqrt((wheel+PENCIL)**2-(wheel-PENCIL)**2)} 0 {PENCIL}" euler="90 0 0" friction="{pencil_rub} .001 .0001"/></body>
      <body name="car" pos="0 0 {wheel}"><freejoint/><geom type="box" size=".02 .02 .005" pos="{-back} 0 {up-wheel}" mass="{m}" contype="0" conaffinity="0"/>{w('fl', 0, .03)}{w('fr', 0, -.03)}{w('rl', -BASE, .03)}{w('rr', -BASE, -.03)}{mast}</body></worldbody></mujoco>""")


def pull(h, down=0., rate=.6, end=14., **o):
    """pull slowly harder until the rear axle is 1.5 mm up or the car has moved 8 mm -> (grams, what happened, bend of the mast in degrees)"""
    m = world(h, **o); d = mujoco.MjData(m); s = m.site("hole").id; b = m.body("car").id; mast = m.body("mast").id; a = math.radians(down)
    for _ in range(1500): mujoco.mj_step(m, d)
    x0 = d.xpos[b].copy(); r0 = d.xpos[b]+d.xmat[b].reshape(3, 3)@np.array([-BASE, 0, 0])
    F = 0.
    while F < end:
        F += rate*m.opt.timestep; d.qfrc_applied[:] = 0; mujoco.mj_applyFT(m, d, np.array([F*math.cos(a), 0, -F*math.sin(a)]), np.zeros(3), d.site_xpos[s], mast, d.qfrc_applied); mujoco.mj_step(m, d)
        r = d.xpos[b]+d.xmat[b].reshape(3, 3)@np.array([-BASE, 0, 0]); pitch = r[2]-d.xpos[b][2]; bend = math.degrees(d.qpos[m.joint("bend").qposadr[0]]) if o.get("mast_k") else 0.
        if r[2]-r0[2] > .0015 and r[2]-r0[2] > d.xpos[b][2]-x0[2]+.001: return F/G*1000, "tips", bend
        if d.xpos[b][2]-x0[2] > .002 or d.xpos[b][0]-x0[0] > .008: return F/G*1000, ("PENCIL slides" if o.get("tape") and d.qpos[m.joint("slide").qposadr[0]] > .004 else "CLIMBS over the pencil"), bend
        if bend > 60: return F/G*1000, "mast folds", bend
    return F/G*1000, "nothing", bend


def hand(h, a=.05, p=2*PENCIL, w=R):
    """by hand, over the point where the wheel touches a round pencil"""
    t = math.sqrt((w+PENCIL)**2-(w-PENCIL)**2); q = w/(w+PENCIL); return 300*(a+t*q)/(h-(w-(w-PENCIL)*q)), 300*(a+math.sqrt(2*w*p-p*p))/(h-p), 300*a/h


def good_test(n=200000):
    """a careful test with the usual small errors, all at once: string +-5 degrees, heights and balance point +-2 mm, weight +-5 g, scale +-10 g, mast bends the hole up to 5 degrees forward"""
    r = np.random.default_rng(1); u = lambda x: r.uniform(-x, x, n); out = []; t = math.sqrt((R+PENCIL)**2-(R-PENCIL)**2); q = R/(R+PENCIL); X, Z = t*q, R-(R-PENCIL)*q
    for h in (.03, .06, .12): a, b = np.radians(u(5)), np.radians(r.uniform(0, 5, n)); top = Z+(h+u(.002)-Z)*np.cos(b)-Z; back = X+.005-(h-.012)*np.sin(b); F = (300+u(5))*(.05+u(.002)+X)/(top*np.cos(a)-back*np.sin(a))+u(10); out.append((np.percentile(F, 5), np.percentile(F, 95), hand(h)[0]))
    return out


if __name__ == "__main__":
    o = ["SIMULATED, NOT TESTED. Pull in grams at which the rear wheels lift. String at 3, 6, 12 cm", "by hand, over the touching point of a round pencil:  "+"  ".join(f"{hand(h)[0]:5.0f}" for h in (.03, .06, .12)), "by hand, as if the pencil were a square strip 7 mm:  "+"  ".join(f"{hand(h)[1]:5.0f}" for h in (.03, .06, .12)), "by hand, over the table (no strip):                  "+"  ".join(f"{hand(h)[2]:5.0f}" for h in (.03, .06, .12)), ""]
    for n, k in (("wheels taped, stiff mast", {}), ("string 5 degrees down", dict(down=5)), ("string 5 degrees up", dict(down=-5)), ("mast foot soft, 0.5 N m/rad", dict(mast_k=.5)), ("mast foot very soft, 0.15 N m/rad", dict(mast_k=.15)), ("slippery table and pencil, 0.2", dict(rub=.2, pencil_rub=.2)), ("rough table and pencil, 0.8", dict(rub=.8, pencil_rub=.8)), ("tape lets the pencil go at 3 N", dict(tape=3.)), ("wheels NOT taped", dict(free=True)), ("balance point 5 mm further back", dict(back=.055)), ("balance point 5 mm further front", dict(back=.045)), ("car 330 g", dict(mass=.33))):
        r = [pull(h, **k) for h in (.03, .06, .12)]; o.append(f"{n:38s}"+"  ".join(f"{q[0]:5.0f} {q[1]:7.7s}"+(f" {q[2]:3.0f} deg" if k.get('mast_k') else "") for q in r)); print(o[-1], flush=True)
    o.append("\nA CAREFUL TEST, all small errors at once, 90 of 100 readings lie between: "+",  ".join(f"{a:.0f} and {b:.0f} (forecast {c:.0f}: {100*(a/c-1):+.0f} to {100*(b/c-1):+.0f} %)" for a, b, c in good_test())); print(o[-1])
    open(H+"/table_test.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o[:4]))
