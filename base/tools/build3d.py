"""The building steps in 3D, one web page for a phone: base/print_sets/BUILD_IN_3D.html (offline file) and out of the same data
the published page. Every step shows what is already there, the new parts slide in along the way a hand takes, and the page moves
the machine where a step is a test.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.build3d [OUT.html]
    ... -m tools.build3d --look [OUT.html]     only buttons, words or looks have changed: takes the model out of the finished file

Shapes: the launcher from the CAD (tools.assembly), the dart from kedge/out37. The words are here, in the same order as the
sheets of tools/stages.py and kedge/buildsheet37.py; when a step changes there, change it here (tests/test_build3d.py compares the
screw counts with cad/parts/hardware.py)."""
from __future__ import annotations

import base64
import fnmatch
import hashlib
import json
import math
import os
import re
import sys
import tempfile

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                                          # noqa: E402

KEDGE = os.path.join(os.path.dirname(BASE), "kedge")
MAX_TRI, TOL = 9000, (0.02, 0.04, 0.07, 0.11)                         # a mesh over MAX_TRI is thinned with the first tolerance that brings it under


# ------------------------------------------------------------------------------------------------ shapes
class Store:
    """Meshes once each, as int16 on a grid; items = one placed copy of a mesh."""

    def __init__(self):
        self.mesh, self.items, self._by = [], {}, {}

    def geom(self, solid=None, vf=None):
        v, f = prim.mesh_of(solid) if vf is None else vf
        v, f = np.asarray(v, float), np.asarray(f, np.uint32)
        key = hashlib.sha1(np.round(v, 3).tobytes() + f.tobytes()).hexdigest()
        if key in self._by:
            return self._by[key]
        if len(f) > MAX_TRI:
            import manifold3d as m3
            m = solid if solid is not None and hasattr(solid, "simplify") else m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=f))
            if m.num_tri() > 0:
                for t in TOL:
                    s = m.simplify(t).to_mesh()
                    if len(s.tri_verts) < len(f):
                        v, f = np.asarray(s.vert_properties)[:, :3].astype(float), np.asarray(s.tri_verts, np.uint32)
                    if len(f) <= MAX_TRI:
                        break
        lo, hi = v.min(0), v.max(0)
        s = max(float((hi - lo).max()), 1e-6) / 65000.0
        q = np.round((v - lo) / s - 32500.0).astype("<i2")
        wide = len(v) > 65535
        self.mesh.append(dict(o=[round(float(x), 4) for x in lo], s=float(f"{s:.7g}"), v=base64.b64encode(q.tobytes()).decode(),
                              f=base64.b64encode(f.astype("<u4" if wide else "<u2").tobytes()).decode(), w=int(wide), n=int(len(f))))
        self._by[key] = len(self.mesh) - 1
        return self._by[key]

    def add(self, iid, name, color, M, solid=None, vf=None):
        self.items[iid] = dict(g=self.geom(solid, vf), n=name, c=color, m=mat(M))
        return iid


def mat(M):
    return [round(float(x), 4) for x in np.asarray(M, float)[:3, :4].reshape(-1)]


def screw_solid(L=8.0):
    """M3 screw with a round head, origin under the head, the head along +z."""
    hexa = prim.cyl(1.45, 2.0, z=1.3, fn=6) if "fn" in prim.cyl.__code__.co_varnames else prim.cyl(1.45, 2.0, z=1.3)
    return prim.cyl(1.45, L + 0.01, z=-L) + (prim.cyl(2.75, 3.0) - hexa)


def insert_solid(L=5.0):
    return prim.tube(2.1, 1.3, L, z=-L) + prim.tube(2.3, 1.3, 1.2, z=-1.4) + prim.tube(2.3, 1.3, 1.2, z=-4.2)


# ------------------------------------------------------------------------------------------------ the launcher
class Memo:
    """Slow little searches (where a screw's head sits), remembered in the temp folder as long as cad/ and spec/ stay the same."""
    def __init__(self):
        from tools import print_sets
        self.fn = os.path.join(tempfile.gettempdir(), f"grappstar_seats_{print_sets._stamp()}.json")
        self.d = json.load(open(self.fn)) if os.path.exists(self.fn) else {}

    def __call__(self, key, f):
        if key not in self.d:
            self.d[key] = f()
        return self.d[key]

    def save(self):
        with open(self.fn, "w") as fh:
            json.dump(self.d, fh)


def launcher(St):
    from cad.parts import launch_d54 as D, winch as W, motor as MO, drum as DR, rig as RG, _frame_ebay_d51 as EB, hardware as HW
    from tools.params import load_params
    from tools.assembly import Assembly
    from tools import build_order as BO
    from tools.stages import _tools, _dart_place
    P = load_params()
    A = Assembly.load(P)
    n = D.L(P)
    R = D._LA()._rail_to_world(P, D.pitch(P))
    Rr = np.asarray(R)[:3, :3]
    r = lambda *v: [float(x) for x in Rr @ np.asarray(v, float)]                    # rail direction -> world
    rp = lambda p: tuple(tf.apply(R, np.array([p], float))[0])
    dz = float(P.LAYOUT["deck_top_z"])
    W0 = A.world(dict(cock=0.0, clutch=0.0))
    NAMES = dict(frame_deck_1="big deck tile", frame_deck_2="small deck tile", launch_side_l="left side plate", launch_side_r="right side plate", launch_rail_rear="rear rail",
                 launch_rail_front="front rail", launch_carriage="sled", launch_carriage_yoke="yoke", launch_big_gear="big gear", launch_drive_gear="drive gear", launch_sprag="one-way bearing",
                 launch_backstop="one-way bearing", launch_key_sprag="loose key", launch_key_backstop="loose key", launch_sleeve="launch sleeve", launch_gear_stub="gear axle", launch_spacer_drive="ring with a nose", launch_spacer_big="plain ring",
                 launch_winch_key_l="square block", launch_winch_key_r="square block", launch_bumper_l="soft bumper", launch_bumper_r="soft bumper", launch_sw_seated="contact lever (dart)",
                 launch_sw_home="contact lever (sled)", winch_shaft="winch shaft", winch_gear="winch gear", winch_collar="collar", winch_drum="drum", winch_idler_1="gear", winch_idler_2="gear",
                 winch_idler_3="gear", winch_idler_bar="long bar", winch_bushing="round bearing plate", winch_frame="winch frame", winch_finger_collar="soft finger", winch_finger_drum="soft finger",
                 winch_bracket="gear stand", winch_sw_index="contact lever (bumps)", motor_cover="printed cover", motor_disc="drive disc", motor_puck="loose ring", motor_shaft="motor shaft",
                 motor_pinion="small gear", motor_shear_pins="two bits of filament", motor_plate="motor plate", motor_gearbox="your motor", motor_white_wheel="white wheel", motor_wheel_pin="pin of the wheel",
                 drum_coupler="main gear", drum_shaft="main shaft", frame_ebay="electronics box", frame_ebay_lid="lid", frame_ebay_esp_clamp="small bar", frame_pcb_esp32="computer board",
                 frame_pcb_bts7960="motor driver", frame_perfboard="small hole board", frame_fuse_20a="20 A fuse", base_jetson="Jetson", launch_dart="dart")
    COL = {"winch_shaft": "#59616a", "launch_sleeve": "#59616a", "launch_gear_stub": "#59616a", "motor_shaft": "#59616a", "drum_shaft": "#59616a", "winch_bushing": "#59616a",
           "launch_spacer_drive": "#7b828a", "launch_spacer_big": "#7b828a", "winch_idler_bar": "#7b828a", "launch_bumper_l": "#5a5a5a", "launch_bumper_r": "#5a5a5a"}
    skip = ("launch_line", "launch_stop", "winch_line")
    solid, place = {}, {}
    for k, p in A.parts.items():
        if k.startswith(skip):
            continue
        nm = NAMES.get(k) or ("spring pin" if k.startswith("launch_pin") else "spring" if k.startswith("launch_spring") else "disc screws" if k == "motor_disc_screws" else k)
        St.add(k, nm, COL.get(k, p.color), W0[k], p.solid)
        solid[k], place[k] = p.solid, W0[k]
    X = _tools(P)
    CR, EX = lambda th: tf.mul(R, D.crank_place(P, th)), lambda th: tf.mul(R, D.ext_place(P, th))
    th0 = -70.0
    St.add("crank", "hand crank", "#e08a1e", CR(th0), X["hand_crank"][0])
    St.add("ext", "extension", "#e0a040", EX(0.0), X["crank_extension"][0])
    Mw = tf.mul(R, tf.T(W.U_D, W.GEAR_HUB_Y0 - 0.5 + 12.5, W.N(P)["w_d"]), tf.Rx(90), tf.Rz(-55))        # on the winch's own shaft
    St.add("crank_w", "hand crank", "#e08a1e", Mw, X["hand_crank"][0])
    St.add("bar", "red safety bar", "#d01818", R, X["safety_bar"][0])
    St.add("dummy", "dummy dart", "#e8c040", _dart_place(P), X["dummy_dart"][0])
    # ---- screws and inserts: head seat and direction out, from the lists the parts are cut with
    sc, ins = screw_solid(), insert_solid()
    wsol = {k: prim.place(s, place[k]) for k, s in solid.items() if A.parts[k].printed}
    seats = {}
    memo = Memo()

    def seat(at, d, there):
        """Slide a ring the size of the screw's head in along -d: where it first touches one of `there` is the head's seat."""
        at, d = np.asarray(at, float), np.asarray(d, float) / np.linalg.norm(d)
        ring = prim.tube(2.7, 1.8, 0.2)
        M0 = D._z_to(d)
        tool = prim.place(prim.tube(2.7, 1.8, 26.0, z=-13.0), tf.mul(tf.T(*at), M0))
        near = [x for x in (tool ^ wsol[k] for k in there) if x.volume() > 0.05]                  # only what the head can touch
        hit = lambda h: sum((prim.place(ring, tf.mul(tf.T(*(at + h * d)), M0)) ^ x).volume() for x in near) > 0.25
        for i in range(0, 52):
            h = 13.0 - 0.5 * i
            if hit(h):
                while h < 13.0 and hit(h + 0.1):
                    h += 0.1
                return at + (h + 0.2) * d
        raise SystemExit(f"no seat for the screw at {at}")

    def screw(iid, at, d, there=None):
        d = np.asarray(d, float) / np.linalg.norm(d)
        p = np.asarray(at, float) if there is None else np.array(memo("seat " + iid, lambda: [float(x) for x in seat(at, d, there)]))
        St.add(iid, "screw M3 x 8", "#c9ced4", tf.mul(tf.T(*p), D._z_to(d)), sc)
        seats[iid] = ([round(float(x), 2) for x in p], [round(float(x), 3) for x in d])
        return iid

    def insert(iid, at, d):
        St.add(iid, "brass insert", "#d9a531", tf.mul(tf.T(*at), D._z_to(np.asarray(d, float))), ins)
        seats[iid] = ([round(float(x), 2) for x in at], [round(float(x), 3) for x in d])
        return iid
    HOLD = [("rail screw", ["launch_side_*"]), ("gear axle", ["launch_gear_stub"]), ("bumper", ["launch_bumper_*"]), ("spring pin", ["launch_rail_front", "launch_carriage_yoke"]), ("lever", ["launch_sw_*"]),
            ("launcher foot", ["launch_side_*"]), ("winch frame", ["winch_frame"]), ("winch gear hub", ["winch_gear"]), ("gear bar", ["winch_idler_bar"]), ("soft finger", ["winch_finger_*"]),
            ("box tab", ["frame_ebay"]), ("box lid", ["frame_ebay_lid"]), ("gear stand", ["winch_bracket"]), ("motor foot", ["motor_plate"]), ("third lever", ["winch_sw_index"])]
    S = {}
    for nm, at, d, _ in BO.screws(P, W0):
        pat = next(v for k, v in HOLD if nm.startswith(k))
        S[nm] = screw("s:" + nm, at, d, [k for k in wsol if any(fnmatch.fnmatch(k, q) for q in pat)])
    Q = place["launch_carriage"]
    q = lambda M, p: tf.apply(M, np.array([p], float))[0]
    v = lambda M, d: np.asarray(M)[:3, :3] @ np.asarray(d, float)
    for i, s_ in enumerate(D.YK_SCR_S):
        for sg in (1, -1):
            S[f"yoke {i}{sg:+d}"] = screw(f"s:yoke {i}{sg:+d}", q(Q, (s_, sg * D.YK_SCR_Y, 48.0)), v(Q, (0, 0, -1)), ["launch_carriage"])
            S[f"i yoke {i}{sg:+d}"] = insert(f"i:yoke {i}{sg:+d}", q(place["launch_carriage_yoke"], (s_, sg * D.YK_SCR_Y, 59.75)), v(Q, (0, 0, -1)))
    Q = place["winch_bushing"]
    a = math.radians(W.BUSH_SCREW_DEG[0])
    lo, hi = prim.bbox(solid["winch_bushing"])
    S["bushing"] = screw("s:bushing", q(Q, (20.2 * math.cos(a), 20.2 * math.sin(a), hi[2])), v(Q, (0, 0, 1)), ["winch_bushing"])
    for i, (x, z) in enumerate(MO.bolt_xz(P)):
        S[f"plate {i}"] = screw(f"s:plate {i}", (x, MO.PLATE_Y[1], z), (0, 1, 0), ["motor_plate"])
        S[f"i cover {i}"] = insert(f"i:cover {i}", (x, MO.PLATE_Y[0], z), (0, 1, 0))
    for us in D.SCR_U:
        for u in us:
            S[f"i rail {u:g}"] = insert(f"i:rail {u:g}", rp((u, D.Y1W, D.W_SCR)), r(0, 1, 0))
    for i, (y, w) in enumerate(D.WINCH_SCREWS):
        S[f"i rear {i}"] = insert(f"i:rear {i}", rp((D.U_REAR, y, w)), r(-1, 0, 0))
    for tag, xy in (("foot", D.deck_holes(P)), ("stand", W.bracket_deck_holes(P)), ("motor", MO.DECK_SCREWS)):
        for i, (x, y) in enumerate(xy):
            S[f"i {tag} {i}"] = insert(f"i:{tag} {i}", (x, y, dz), (0, 0, 1))
    # screws through the cups of the extension and of the crank: found in the shapes themselves
    for tag, iid, sol in (("ext", "ext", X["crank_extension"][0]), ("crank", "crank", X["hand_crank"][0])):
        M = EX(0.0) if tag == "ext" else CR(th0)
        got = memo("side hole " + iid, lambda: side_hole(prim.place(sol, tf.mul(tf.inv(R), M))))
        assert got, iid                                                    # a screw that the text names must be in the picture
        p, d = got
        wsol[iid] = prim.place(sol, M)
        S[tag + " screw"] = screw(f"s:{tag}", tf.apply(R, np.array([p]))[0], Rr @ np.asarray(d, float), [iid])
    memo.save()
    # electronics box: bar over the computer board 1, motor driver 2 (straight down)
    return dict(P=P, A=A, D=D, W=W, MO=MO, R=R, r=r, dz=dz, S=S, n=n, W0=W0, CR=CR, EX=EX, th0=th0, HW=HW, seats=seats, RG=RG, DR=DR, dart=_dart_place)


def side_hole(s):
    """The 3.4 mm screw hole through the side of a cup that sits on the main axis (y): (a point on its axis outside, direction out)."""
    lo, hi = prim.bbox(s)
    best = None
    for y in np.arange(lo[1] + 2.0, hi[1] - 2.0, 0.4):                # the pin has 0.3 of play in the hole
        for a in range(0, 360, 15):
            d = np.array([math.cos(math.radians(a)), 0.0, math.sin(math.radians(a))])
            from cad.parts import launch_d54 as D
            pin = prim.place(prim.cyl(1.4, 30.0, z=4.0), tf.mul(tf.T(0, y, 0), D._z_to(d)))
            free = (pin ^ s).volume()
            ring = prim.place(prim.tube(3.4, 2.0, 30.0, z=4.0), tf.mul(tf.T(0, y, 0), D._z_to(d)))
            wall = (ring ^ s).volume()
            if free < 0.05 and wall > 30.0 and (best is None or wall > best[0]):
                best = (wall, (float(20 * d[0]), float(y), float(20 * d[2])), [float(x) for x in d])
    return best and best[1:]


# ------------------------------------------------------------------------------------------------ the dart
def dart(St):
    import trimesh
    out = os.path.join(KEDGE, "out37")
    PJ = {p["name"]: p for p in json.load(open(os.path.join(out, "parts.json")))["parts"]}
    COL = dict(frame="#8b9199", deck="#c5ccd4", deck2="#c5ccd4", leg_carrier="#aab2bb", cell_1="#7fb685", cell_2="#7fb685", bms_2s="#90be6d", tail_plate="#6f767e", nose="#767d86",
               righting_leg="#a5adb6", hatch="#cfe3f2", cover_top="#dceaf5", cover_belly="#dceaf5", tow_line="#f3f3f3", camera="#4f8fd0")
    NAMES = dict(frame="frame", contacts_front_spring="spring contact", contacts_rear_plate="plate contact", leg_carrier="motor holder", n20_leg="right-angle motor", n20_deploy="right-angle motor", cell_1="battery 1",
                 cell_2="battery 2", cell_pad_1="soft clamp", cell_pad_2="soft clamp", bms_2s="battery board", jst_loop="2-pin socket", jst_charge="3-pin socket", capacitor="capacitor", deck="lower tray", deck2="upper tray",
                 coupler_L="round shaft", coupler_R="round shaft", cap_L="cap", cap_R="cap", hatch="lid", cover_top="top cover", cover_belly="belly cover", tow_line="rope", tail_plate="tail cover",
                 righting_leg="leg", leg_coupler_L="six-sided piece", leg_coupler_R="six-sided piece", nose="soft nose", camera="camera", xiao="computer board", jst_plug="ON plug", bno085="tilt sensor",
                 ina219="current sensor", vtx="video sender", mp1584="5 V converter", drv8833_1="motor driver", drv8833_2="motor driver")
    drop = ("ballast", "antenna", "drill_lead_L_span", "drill_lead_R_span", "contacts_mid_strip")

    def vf(n):
        p = PJ[n]
        d = np.load(os.path.join(out, n + ".npz"))
        q = PJ[p["parent"]] if p.get("parent") else p
        return np.asarray(d["v"], float) + np.array(q.get("pos") or (0, 0, 0)), np.asarray(d["f"], np.uint32)
    have = {}
    for n in PJ:
        if n in drop or not os.path.exists(os.path.join(out, n + ".npz")):
            continue
        v, f = vf(n)
        m = trimesh.Trimesh(v, f, process=False)
        nm = NAMES.get(n) or ("drill arm" if n in ("drill_leg_L", "drill_leg_R") else "drill" if n.endswith("auger") else "drill motor" if n.endswith("_motor") else
                              "bent paperclip" if n.endswith("_wire") else "nut and insert" if n.endswith("_nut") else "drill wires" if "lead" in n else n)
        if n in ("screws", "inserts"):
            for i, c in enumerate(sorted(m.split(only_watertight=False), key=lambda m: tuple(m.centroid))):
                have["d:%s%d" % (n[:-1], i)] = c.centroid
                St.add("d:%s%d" % (n[:-1], i), "screw M3 x 8" if n == "screws" else "brass insert", "#c9ced4" if n == "screws" else "#d9a531", np.eye(4), vf=(np.asarray(c.vertices), np.asarray(c.faces)))
            continue
        St.add("d:" + n, nm, COL.get(n, "#4f8fd0" if n in ("xiao", "vtx", "ina219", "bno085", "mp1584", "drv8833_1", "drv8833_2") else "#b9c0c8"), np.eye(4), vf=(v, f))
        have["d:" + n] = m.centroid
    near = lambda k, p: min((q for q in have if q.startswith("d:" + k) and q[len("d:" + k):].isdigit()), key=lambda q: np.linalg.norm(have[q] - np.array(p, float)))
    return dict(PJ=PJ, have=have, near=near)


# ------------------------------------------------------------------------------------------------ the steps
def grp(*ids, path, label=None):
    """New parts of a step that move together: path = offsets from far to near (mm, in the chapter's frame); (0, 0, 0) is added."""
    flat = [x for i in ids for x in (i if isinstance(i, (list, tuple)) else [i])]
    return dict(i=flat, p=[[round(float(x), 2) for x in q] for q in path] + [[0, 0, 0]], l=label)


def chapters(L, T, St):
    from tools import build3d_steps as X
    return X.chapters(L, T, St, grp, mat)


def page(data, out):
    web = os.path.join(BASE, "tools", "web")
    t = open(os.path.join(web, "build3d.html")).read()
    js = open(os.path.join(web, "build3d.js")).read()
    note = open(os.path.join(os.path.dirname(BASE), "scripts", "copy_note.html")).read().strip()
    # words and buttons first, so that they work within seconds on a slow line; then the shapes in the order in which the steps need them, then the moving tests
    J = lambda x: json.dumps(x, separators=(",", ":"))
    order, seen, moves = [], set(), []
    for c, q in enumerate(data["ch"]):
        for k, st in enumerate(q["steps"]):
            ids = list(st.get("on", [])) + [i for g in st.get("new", []) for i in g["i"]] + list(st.get("only") or [])
            for i in ids:
                g = data["items"][i]["g"]
                if g not in seen: seen.add(g); order.append(f"B3D.mesh[{g}]={J(data['mesh'][g])};")
            if st.get("anim"): order.append(f"B3D.ch[{c}].steps[{k}].anim.m={J(st['anim']['m'])};")
    order += [f"B3D.mesh[{g}]={J(m)};" for g, m in enumerate(data["mesh"]) if g not in seen]
    bare = dict(data, mesh=[], ch=[dict(q, steps=[dict(st, anim=dict(st["anim"], m=None)) if st.get("anim") else st for st in q["steps"]]) for q in data["ch"]])
    shapes, now = [], ""
    for x in order:                                                    # pieces of about 200 kB: each one can be used as soon as it is there
        now += x
        if len(now) > 200_000: shapes.append(now); now = ""
    tags = "\n".join(f"<script>{x}B3DMORE()</script>" for x in shapes + [now])
    s = t.replace("<!--COPY NOTE-->", note).replace("/*DATA*/", "window.B3D=" + J(bare) + ";").replace("/*APP*/", js).replace("<!--SHAPES-->", tags)
    with open(out, "w") as f:
        f.write(s)
    return len(s)


def data_of(s):
    """The model out of a finished page, whatever order it stands in there."""
    read, i = json.JSONDecoder().raw_decode, s.index("window.B3D=") + len("window.B3D=")
    d, i = read(s, i)
    d["mesh"] = dict(enumerate(d["mesh"]))
    for m in re.finditer(r"(?:<script>|;)B3D\.(?:mesh\[(\d+)\]|ch\[(\d+)\]\.steps\[(\d+)\]\.anim\.m)=", s[i:]):
        x = read(s, i + m.end())[0]
        if m[1]: d["mesh"][int(m[1])] = x
        else: d["ch"][int(m[2])]["steps"][int(m[3])]["anim"]["m"] = x
    d["mesh"] = [d["mesh"][k] for k in range(len(d["mesh"]))]
    return d


def build():
    St = Store()
    L, T = launcher(St), dart(St)
    ch = chapters(L, T, St)
    used = {i for c in ch for s in c["steps"] for g in s.get("new", []) for i in g["i"]} | {i for c in ch for s in c["steps"] for i in list(s.get("on", [])) + list(s.get("shift", {})) + list(s.get("anim", {}).get("m", {}))}
    unknown = sorted(used - set(St.items))
    assert not unknown, unknown
    items = {k: v for k, v in St.items.items() if k in used}
    keep = sorted({v["g"] for v in items.values()})
    for v in items.values():
        v["g"] = keep.index(v["g"])
    return dict(mesh=[St.mesh[k] for k in keep], items=items, ch=ch), L


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if a[:1] == ["--look"]:                                            # only the page round the model has changed: keep the model of the finished file, to the letter
        out = a[1] if a[1:] else os.path.join(BASE, "print_sets", "BUILD_IN_3D.html")
        print(out, page(data_of(open(out).read()), out))
        return
    out = a[0] if a else os.path.join(BASE, "print_sets", "BUILD_IN_3D.html")
    data, L = build()
    size = page(data, out)
    print(f"{out}: {size / 1e6:.1f} MB, {len(data['mesh'])} shapes, {sum(m['n'] for m in data['mesh'])} triangles, {len(data['items'])} pieces, "
          + ", ".join(f"{c['t']} {len(c['steps'])}" for c in data["ch"]))


if __name__ == "__main__":
    main()
