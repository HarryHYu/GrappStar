"""Writes the MuJoCo models of the thrown dart (one per variant and kind of ground) from the shapes and weights of the CAD.
  python model.py KEDGE_FOLDER OUT_FOLDER      KEDGE_FOLDER = kedge/ of branch dart-v1 (reads sim_righting/ground_check/geometry.json, dart 37, 255 g)
Axes of the dart here: x to the nose, z up, y left; the origin lies on the long axis at the hull's centre of mass."""
import json, os, sys
import numpy as np
K, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); G = json.load(open(K + "/sim_righting/ground_check/geometry.json")); X0 = G["mass"]["hull"]["cg"][0]
B = lambda p: np.array([X0 - p[0], -p[1], p[2]]) / 1e3; BD = lambda p: np.array([-p[0], -p[1], p[2]]) / 1e3; s = lambda v: " ".join("%.6g" % q for q in np.ravel(v))
LINKS, LL, STONES = 20, 0.025, 10; _r = np.random.default_rng(7)
SIZE = [[a, a * _r.uniform(0.7, 1), a * _r.uniform(0.5, 0.9)] for a in np.linspace(0.010, 0.030, STONES)]          # half axes of the loose stones: 20 to 60 mm long
# leg: length of the righting leg in parts of today's 125 mm. square: the two round rings (dia 42) get flat sides. eye: height of the rope's eye over the axis, mm (today -3)
VARIANTS = {"today": {}, "leg105": dict(leg=105 / 125), "leg145": dict(leg=145 / 125), "leg90": dict(leg=90 / 125), "leg105_top": dict(leg=105 / 125, eye=15), "square": dict(square=1), "eye_top": dict(eye=15), "eye_belly": dict(eye=-17)}


def mesh(name, pts): return f'<mesh name="{name}" vertex="{s(pts)}"/>'


def model(leg=1.0, square=0, eye=None, rough=0, stones=0):
    M = G["mass"]; A, H = [], []
    for k, v in G["hull"].items():
        n = k.replace(" ", "_")
        if k in ("front block", "tail ring"):
            a, b = {"front block": (20, 44), "tail ring": (152, 160)}[k]; at = s([(X0 - (a + b) / 2) / 1e3, 0, 0]); h = (b - a) / 2e3
            H.append(f'<geom name="{n}" class="dart" condim="6" type="box" size="{h} 0.021 0.0205" pos="{at}"/>' if square else f'<geom name="{n}" class="dart" condim="6" type="cylinder" size="0.021 {h}" pos="{at}" euler="0 90 0"/>'); continue
        A.append(mesh(n, [B(p) for p in v])); H.append(f'<geom name="{n}" class="dart" type="mesh" mesh="{n}"/>')
    for k, v in G["pods"].items(): A.append(mesh("pod" + k, [BD(p) for p in v]))
    L = {k: [BD([p[0] * leg, p[1], p[2]]) if k == "blade" else BD([p[0] + 125 * (leg - 1), p[1], p[2]]) for p in v] for k, v in G["leg"].items()}
    for k, v in L.items(): A.append(mesh("leg_" + k, v))
    tie = list(G["tie"]); tie[2] = tie[2] if eye is None else eye; c = M["hull"]["cg"]; m = lambda g: "%.6g" % (g / 1e3)
    rope = "".join(f'<body name="r{i}" pos="{s([0 if i == 0 else -LL, 0, 0]) if i else s(B(tie))}"><joint class="rope" axis="0 1 0"/><joint class="rope" axis="0 0 1"/><geom name="r{i}" class="rope" fromto="0 0 0 {-LL} 0 0"/><geom class="ropeball" pos="{-LL} 0 0"/>' for i in range(LINKS)) + "</body>" * LINKS
    st = "".join(f'<body name="s{i}" pos="{i * 0.2} 5 0.1"><freejoint/><geom name="s{i}" class="stone" type="ellipsoid" size="{s(SIZE[i])}"/></body>' for i in range(STONES)) if stones else ""
    gr = '<geom name="ground" class="ground" type="hfield" hfield="hf" pos="0 0 -0.1"/>' if rough else '<geom name="ground" class="ground" type="plane" size="50 50 1"/>'
    lg = M["leg"]; I = np.array(lg["I"]); I = np.array([I[0] * leg, I[1] * leg ** 3, I[2] * leg ** 3])
    return f'''<mujoco><compiler angle="degree" autolimits="true"/><option timestep="0.001" cone="elliptic" impratio="5" integrator="implicitfast" solver="Newton" iterations="12" ls_iterations="12" sleep_tolerance="0.02"><flag sleep="enable"/></option><size memory="40M"/>
<default><default class="dart"><geom contype="2" conaffinity="13" friction="0.01 0.0001 0.0001" condim="3" solmix="0.001"/></default><default class="ground"><geom contype="1" conaffinity="0" solmix="1000" condim="3" group="1"/></default>
<default class="stone"><geom contype="4" conaffinity="5" friction="0.5 0.002 0.0005" density="2600" group="1" solref="0.004 0.7"/></default>
<default class="rope"><geom type="capsule" size="0.001" contype="8" conaffinity="0" mass="0.0001" friction="0.2 0.0001 0.0001" condim="3" solmix="0.01"/><joint type="hinge" armature="1e-6" damping="2e-5"/></default>
<default class="ropeball"><geom type="sphere" size="0.001" contype="16" conaffinity="1" mass="0" friction="0.2 0.0001 0.0001" condim="3" solmix="0.01"/></default></default>
<asset>{"".join(A)}{f'<hfield name="hf" nrow="121" ncol="197" size="1.95 1.2 0.2 0.1" elevation="{" ".join("01"[i % 2] for i in range(121 * 197))}"/>' if rough else ''}</asset>
<worldbody>{gr}{st}<body name="hull" pos="0 0 1" sleep="never"><freejoint/><inertial pos="{s(B(c))}" mass="{m(M['hull']['g'])}" diaginertia="{s(M['hull']['I'])}"/>{"".join(H)}
<body name="pods" pos="{s(B(G['pivot']))}"><inertial pos="{s(BD(M['pods']['cg']))}" mass="{m(M['pods']['g'])}" diaginertia="{s(M['pods']['I'])}"/><joint name="pods" axis="0 -1 0"/><geom name="podL" class="dart" type="mesh" mesh="podL"/><geom name="podR" class="dart" type="mesh" mesh="podR"/></body>
<body name="leg" pos="{s(B(G['hinge']))}"><inertial pos="{s(BD([lg['cg'][0] * leg, 0, lg['cg'][2]]))}" mass="{m(lg['g'] * leg)}" diaginertia="{s(I)}"/><joint name="leg" axis="0 1 0" armature="2e-5"/><geom name="leg_blade" class="dart" type="mesh" mesh="leg_blade"/><geom name="leg_pad" class="dart" type="mesh" mesh="leg_pad"/></body>
{rope}</body></worldbody><contact><exclude body1="hull" body2="r0"/><exclude body1="hull" body2="r1"/></contact></mujoco>'''


for n, v in VARIANTS.items():
    for r in (0, 1):
        for q in (0, 1): open(f"{OUT}/{n}_{r}{q}.xml", "w").write(model(rough=r, stones=q, **v))
json.dump(dict(pivot=B(G["pivot"]).tolist(), tip=[G["pod_tip"] / 1e3, G["pod_y"] / 1e3], deploy=G["deploy_deg"]), open(OUT + "/facts.json", "w")); print("models:", len(VARIANTS) * 4, "in", OUT)
