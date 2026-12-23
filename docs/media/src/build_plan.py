"""How the two machines go together in the films h_build_dart and i_build_launcher: which part comes when, and which way. No Blender here, so that check_build.py can use it too.
The order and the last stretch of every way come from the building page (base/tools/build3d_steps.py, through data/build.json); before that stretch a part comes from outside the picture in the same direction."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get("GS_DATA") or os.path.join(HERE, "data")


def out3(v): v = 1 - min(max(v, 0.0), 1.0); return 1 - v ** 3
def smooth(v): v = min(max(v, 0.0), 1.0); return v * v * (3 - 2 * v)


class Event:
    """parts that move together: pts = places relative to the final place (mm), the last one is 0; between t0 and t0 + dur (film seconds)"""
    def __init__(s, ids, pts, t0, dur, turns=0.0, label=""):
        s.ids, s.pts, s.t0, s.dur, s.turns, s.label = list(ids), [np.array(p, float) for p in pts], t0, dur, turns, label
        L = [np.linalg.norm(b - a) for a, b in zip(s.pts[:-1], s.pts[1:])]; w = np.array([math.sqrt(max(x, 12.0)) for x in L]); w[0] = min(w[0], 1.6 * w[1:].sum()) if len(w) > 1 else w[0]; s.c = np.r_[0.0, np.cumsum(w) / w.sum()]

    def at(s, t):
        u = (t - s.t0) / s.dur
        if u <= 0: return s.pts[0]
        if u >= 1: return s.pts[-1]
        i = min(int(np.searchsorted(s.c, u, side="right")) - 1, len(s.pts) - 2); v = (u - s.c[i]) / (s.c[i + 1] - s.c[i]); v = out3(v) if i == 0 else smooth(v); return s.pts[i] + (s.pts[i + 1] - s.pts[i]) * v

    def angle(s, t): return 0.0 if not s.turns else -360.0 * s.turns * (1 - out3((t - s.t0) / s.dur))


class Plan:
    def __init__(s, far, scale=1.0):
        s.B = json.load(open(os.path.join(DATA, "build.json"))); s.ev, s.grow, s.start, s.far, s.k, s.nod, s.nod_from = [], [], [], far, scale, None, {}

    def way(s, iid, ch=None, nth=0):
        """the way of the group with this part on the building page"""
        g = [g["p"] for c in s.B["ch"] if ch in (None, c["id"]) for st in c["steps"] for g in st["new"] if iid in g["i"]]
        if not g: raise SystemExit(f"{iid} is not on the building page any more")
        return [list(p) for p in g[nth]]

    def add(s, ids, t0, dur, path=None, far=None, turns=0.0, side=None, ch=None, nth=0, label=""):
        """side: comes from this side first, level, because something is in the way of the straight line (the table, the machine)"""
        ids = [ids] if isinstance(ids, str) else list(ids); p = [np.array(q, float) for q in (path or s.way(ids[0], ch, nth))]
        if len(p) > 2 and np.allclose(p[-1], p[-2]): p.pop()
        far = s.far if far is None else far
        if side is not None: p.insert(0, p[0] + np.array(side, float))
        elif far: d = p[0] - p[1]; n = np.linalg.norm(d); p[0] = p[0] + d / n * far
        s.ev.append(Event(ids, p, t0 * s.k, dur * s.k, turns, label)); return s.ev[-1]

    def wires(s, what, t0, dur): s.grow.append((what, t0 * s.k, dur * s.k))

    def done(s):
        s.by = {}
        for e in s.ev:
            for i in e.ids: s.by.setdefault(i, []).append(e)
        for v in s.by.values(): v.sort(key=lambda e: e.t0)
        return s

    def tilt(s, iid, t):
        """a small turn of a whole group round one line (nose up, nose down): (degrees, point, direction) or None. It comes before the offset."""
        if not s.nod or iid not in s.nod[0] or t < s.nod_from.get(iid, 0): return None
        _, point, axis, keys = s.nod
        for (a, x), (b, y) in zip(keys, keys[1:]):
            if a <= t <= b: v = x + (y - x) * smooth((t - a) / (b - a)); return None if abs(v) < 1e-6 else (v, point, axis)
        return None

    def place(s, iid, t):
        """(there already?, offset in mm, turn in degrees, direction of the turn)"""
        E = s.by.get(iid)
        if not E: return iid in s.start, np.zeros(3), 0.0, None
        if t < E[0].t0 and iid not in s.start: return False, np.zeros(3), 0.0, None
        o = sum((e.at(t) for e in E), np.zeros(3)); a = sum(e.angle(t) for e in E if e.turns and t < e.t0 + e.dur); q = next((e for e in E if e.turns), None); return True, o, a, None if q is None else q.pts[-2] - q.pts[-1]


def dart_plan():
    s = Plan(430.0); D = lambda *n: ["d:" + x for x in n]; mid = s.B["mid"]; scr = sorted(k for k in mid if k.startswith("d:screw")); ins = sorted(k for k in mid if k.startswith("d:insert"))
    pod = lambda q: D(*[f"drill_leg_{q}" + x for x in ("", "_auger", "_motor", "_shaft", "_nut", "_wire", "_lead")])
    s.start = D("frame")
    for i, k in enumerate(ins):                                                    # every insert along its own hole
        x, y, z = mid[k]
        if abs(y) > 20: s.add(k, 0.10, 0.75, [(0, math.copysign(35, y), 0), (0, 0, 0)])
        elif x > 140: s.add(k, 0.18 + 0.05 * (y > 0), 0.75, [(35, 0, 0), (0, 0, 0)])
        elif abs(x - 23) < 12 and abs(y) < 10: s.add(k, 0.22, 0.75, [(0, 0, -35), (0, 0, 0)], side=(0, -260, 0))
        else: s.start.append(k)                                                    # the inserts of the drills: part of the drill's nut
    s.add(D("contacts_front_spring"), 0.45, 0.75); s.add(D("contacts_rear_plate"), 0.55, 0.75)
    s.add(D("leg_carrier", "n20_leg", "leg_shaft"), 0.80, 1.05, side=(0, -330, 0))
    foot = min(scr, key=lambda k: abs(mid[k][1]) + abs(mid[k][0] - 23)); s.add(foot, 1.55, 0.75, side=(0, -260, 0), turns=3)
    s.add(D("n20_deploy", "deploy_shaft"), 1.35, 0.85)
    # the battery board goes in before the batteries (run sheet, step 5) and the soft clamps go down beside the battery, then outward (check37.py --slides):
    # straight down, as the building page shows it today, both would go through the frame's long lips
    s.add(D("bms_2s"), 1.80, 0.85, [(0, -3, 45), (0, -3, 0), (0, 0, 0)])
    s.add(D("cell_1"), 2.05, 0.8); s.add(D("cell_2", "contacts_mid_strip"), 2.2, 0.8, s.way("d:cell_2"))
    s.add(D("cell_pad_1"), 2.65, 0.85, [(0, 1, 45), (0, 1, 0), (0, 0, 0)]); s.add(D("cell_pad_2"), 2.75, 0.85, [(0, -1, 45), (0, -1, 0), (0, 0, 0)]); s.wires("low", 3.15, 0.55)
    s.add(D("jst_loop"), 2.95, 0.75); s.add(D("jst_charge"), 3.05, 0.75); s.add(D("capacitor"), 3.1, 0.75)
    s.add(D("deck", "vtx", "ina219", "bno085", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna", "wires_bench"), 3.55, 1.0)
    for w in ("front", "tail", "drill", "cam"): s.wires(w, 4.4, 0.7)
    s.add(D("coupler_L"), 4.35, 0.75); s.add(D("coupler_R"), 4.35, 0.75)
    for q, y in (("L", 1), ("R", -1)):                                             # the drill arms are put together beside the dart, then slide on
        H = 52.0; s.add(pod(q), 4.55, 0.85, [(0, y * 1.0, 0), (0, 0, 0)]); s.add(pod(q), 6.05, 0.75, [(0, y * H, 0), (0, 0, 0)], far=0)
        s.add(D(*[f"drill_leg_{q}_{x}" for x in ("motor", "shaft", "nut")]), 4.85, 0.75, s.way("d:drill_leg_L_motor", "dart")); s.add(D(f"drill_leg_{q}_auger"), 5.15, 0.8, s.way("d:drill_leg_L_auger", "dart")); s.add(D(f"drill_leg_{q}_wire"), 5.6, 0.6, s.way("d:drill_leg_L_wire", "dart"))
        s.wires("arm_" + q, 5.45, 0.5); s.wires("lead_" + q, 6.75, 0.45)
    s.add(D("hatch"), 6.75, 0.9)
    s.add(D("cover_belly"), 7.15, 0.9); s.add(D("cover_top"), 7.35, 0.9)
    s.wires("rope", 7.85, 0.55); s.add(D("tail_plate"), 8.05, 0.75)
    tail = [k for k in scr if mid[k][0] > 140]; s.add(tail, 8.5, 0.65, turns=3); s.wires("knot", 8.85, 0.35); s.add(D("jst_plug"), 8.75, 0.6, [(30, 0, 0), (0, 0, 0)])
    s.add(D("righting_leg"), 7.95, 0.85); s.add(D("leg_coupler_L"), 8.5, 0.7); s.add(D("leg_coupler_R"), 8.5, 0.7); s.add(D("cap_L"), 8.8, 0.7); s.add(D("cap_R"), 8.8, 0.7)
    for k in scr:
        if k != foot and k not in tail: s.add(k, 9.2, 0.6, turns=3)
    s.add(D("camera"), 8.75, 0.7, [(-20, 0, 0), (0, 0, 0)]); s.add(D("nose", "ballast"), 9.15, 0.8)
    s.length, s.down = 10.75, (9.7, 0.85); s.compress(10.0); return s.done()


def launcher_plan():
    """The order of the building page, with one liberty: the springs go on at the very end, after the motor side (the page also takes them off again for that, and tests the motor without them)."""
    s = Plan(950.0); ch = lambda *n: [g for c in s.B["ch"] if c["id"] in n for st in c["steps"] for g in st["new"]]; G = ch("launcher", "motorside"); B = {i for g in ch("launcher", "motorside", "motor") for i in g["i"]}; k_ = lambda *pre: sorted(i for i in B if i.startswith(pre))
    r = np.array(s.way("launch_carriage", "launcher")[0]); r = -r / np.linalg.norm(r); along = lambda d: tuple(r * d); LIFT = 230.0                                    # r: up along the rail
    grp = lambda label: next(g for g in G if g["l"] == label); one = lambda i: next(g["i"] for g in G if i in g["i"] and g["l"] != "launcher"); L = lambda ids, t, d, c="launcher", **kw: s.add(ids, t, d, ch=c, **kw)
    body = grp("launcher"); s.start = ["launch_side_r"]
    w = [(22.2, 0, LIFT), (22.2, 0, 0.65), (0.2, 0, 0.05), (0, 0, 0)]; s.add(body["i"], 6.75, 1.25, w, far=0); e = s.ev[-1]; q = [e.t0 + e.dur * c for c in e.c]
    s.nod = [set(body["i"]), (-37.0, 0.0, -165.0), (0, -1, 0), [(e.t0, 0.0), (e.t0 + 0.7 * (q[1] - e.t0), 2.45), (q[2], 2.45), (q[3], 0.0)]]         # nose up, back under the bridges, nose down: the numbers of build_order.py
                       # everything up to the winch is put together above the deck and then set down on it
    side = lambda y: sorted(i for i in B if i.startswith("s:rail screw") and i.endswith(f"side {y}")); rear, front = one("launch_rail_rear"), one("launch_rail_front")
    ins = [i for i in rear + front if i.startswith("i:rail ")]; far_ = [i for i in ins if float(i[7:]) > 40]                                                             # the inserts at 62 and 90 sit in the front rail
    s.add([i for i in rear if i not in far_], 0.15, 0.85, s.way("launch_rail_rear", "launcher")); s.add(["launch_rail_front"] + far_, 0.35, 0.85, s.way("launch_rail_front", "launcher"))
    for n, i in enumerate(side("-1")): L(i, 0.95 + 0.06 * n, 0.65, turns=3)
    L(["launch_big_gear", "launch_backstop"], 1.10, 1.0); L("launch_gear_stub", 1.72, 0.85); L(k_("s:gear axle"), 2.3, 0.6, turns=3)
    L(["launch_drive_gear", "launch_sprag"], 1.75, 1.0); L("launch_sleeve", 2.40, 0.85); L("launch_spacer_big", 2.70, 0.7); L("launch_spacer_drive", 2.95, 0.7); L("launch_side_l", 3.25, 0.85)
    for n, i in enumerate(side("1")): L(i, 3.85 + 0.06 * n, 0.65, turns=3)
    # the sled gets its yoke behind the rail, slides in, waits for the bumpers and goes to the front
    s.add("launch_carriage", 2.85, 0.85, [(0, 1.0, 0), (0, 0, 0)]); L(one("launch_carriage_yoke"), 3.30, 0.75); L(k_("s:yoke"), 3.80, 0.6, far=200.0, turns=3); sled = grp("sled with yoke")["i"]
    s.add(sled, 4.45, 0.9, [along(-430), (0, 0, 0)], far=0); s.add(sled, 5.80, 0.6, [along(-150), (0, 0, 0)], far=0)
    for q, y in (("l", 1), ("r", -1)): s.add(f"launch_bumper_{q}", 4.95, 0.85, s.way("launch_bumper_l", "launcher"), side=(0, 800 * y, 0))
    for i in k_("s:bumper"): L(i, 5.45, 0.6, turns=3)
    L(["launch_winch_key_l", "launch_winch_key_r"], 5.65, 0.65); L(one("winch_frame"), 5.80, 0.85); L(k_("s:winch frame"), 6.40, 0.55, turns=3)
    s.add(["frame_deck_1"] + k_("i:foot", "i:stand", "i:motor"), 5.00, 0.95, [(0, -1.0, 0), (0, 0, 0)]); s.add("frame_deck_2", 5.40, 0.95, side=(0, 900, 0), ch="launcher")
    L(k_("s:launcher foot"), 7.95, 0.65, side=(900, 0, 0), turns=3)
    m = "motorside"; L("winch_bracket", 7.65, 0.95, m); L(k_("s:gear stand"), 8.40, 0.6, m, side=(0, -700, 0), turns=3)
    d = lambda az, el, n=60.0: tuple(n * np.array([math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))]))
    # two ways that are not the page's: its straight ones touch the rail and the ears (found free with check_build.py)
    s.add(one("launch_sw_seated"), 8.20, 0.8, [d(150, 15), (0, 0, 0)]); s.add(one("launch_sw_home"), 8.30, 0.8, [d(210, 15), (0, 0, 0)])
    L("winch_gear", 8.60, 0.7, m); L("s:winch gear hub", 9.05, 0.55, m, far=260.0, turns=3)
    for n in (1, 2, 3): L(f"winch_idler_{n}", 8.80 + 0.1 * n, 0.7, m)
    L("winch_idler_bar", 9.35, 0.7, m); L(k_("s:gear bar"), 9.80, 0.55, m, turns=3)
    unit = sorted({i for g in ch("motor") for i in g["i"]} | set(grp("motor unit")["i"]) | {"motor_disc_screws"}); gears = ("motor_pinion", "drum_coupler", "drum_shaft"); s.add(unit, 10.05, 0.85, [(0, -1.0, 0), (0, 0, 0)])      # the motor unit gets its gears beside the machine, then slides in
    s.ev[-1].ids = [i for i in unit if i not in gears]
    for i, t in zip(gears, (10.45, 10.55, 10.75)): s.add(i, t, 0.65, s.way(i, m), side=(0, 0, 900))
    s.add(unit, 11.40, 0.9, [(0, -330, 0), (0, 0, 0)], far=0); L(k_("s:motor foot"), 12.05, 0.6, m, side=(773, 207, 0), turns=3); L("motor_shear_pins", 12.25, 0.6, m)
    s.add("winch_sw_index", 12.30, 0.95, [(109.2, -1.3, -64), (9.2, -1.3, -64), (-20.8, -1.3, -12), (0, -1.3, 0), (0, 0, 0)], far=500.0); L(k_("s:third lever"), 13.25, 0.5, m, side=(900, 0, 0), turns=3)      # the way of build_order.py: from the front, low, back, up
    box = grp("electronics box")["i"]; s.add([i for i in box if i == "frame_ebay"], 10.35, 0.8, [(0, 1.0, 0), (0, 0, 0)])
    for i, t in (("frame_pcb_esp32", 10.70), ("frame_ebay_esp_clamp", 10.85), ("frame_pcb_bts7960", 11.05), ("frame_perfboard", 11.10), ("frame_fuse_20a", 11.15)): s.add(i, t, 0.6, [(0, -40, 60), (0, -40, 0), (0, 0, 0)] if i == "frame_ebay_esp_clamp" else [(4, 0, 45), (4, 0, 14), (0, 0, 11), (0, 0, 0)] if i == "frame_pcb_esp32" else s.way(i, m))
    s.add(box, 11.75, 0.85, s.way("frame_ebay", m), far=0); L("s:box tab", 12.40, 0.55, m, turns=3); L("frame_ebay_lid", 12.80, 0.75, m); L("s:box lid", 13.40, 0.5, m, turns=3)
    L("base_jetson", 13.65, 0.95, m)
    for q, y, t in (("r", 195, 12.85), ("l", 165, 12.95), ("m", 195, 13.15)): s.add(grp({"r": "spring", "l": "second spring", "m": "third spring"}[q])["i"] + [f"coil_{q}"], t, 0.8, [d(y, 45), (0, 0, 0)])
    L(["launch_pin_gate_r", "launch_pin_yoke_r"], 13.75, 0.6); L(["launch_pin_gate_l", "launch_pin_yoke_l"], 13.65, 0.6)
    for q in ("-1", "+1"): L([i for i in k_("s:spring pin") if i.endswith(q)], 14.15, 0.5, turns=3)
    s.add("dart", 13.95, 0.95, s.way("dummy", "launcher")); s.wires("rope", 14.75, 0.3); s.length = 15.5; s.compress(12.0); return s.done()


def dart_plan2():
    """dart_plan with the order of the newer building page: battery board, sockets and capacitor first, the batteries after them"""
    s = Plan(430.0); D = lambda *n: ["d:" + x for x in n]; mid = s.B["mid"]; scr = sorted(k for k in mid if k.startswith("d:screw")); ins = sorted(k for k in mid if k.startswith("d:insert"))
    pod = lambda q: D(*[f"drill_leg_{q}" + x for x in ("", "_auger", "_motor", "_shaft", "_nut", "_wire", "_lead")])
    s.start = D("frame")
    for i, k in enumerate(ins):                                                    # every insert along its own hole
        x, y, z = mid[k]
        if abs(y) > 20: s.add(k, 0.10, 0.75, [(0, math.copysign(35, y), 0), (0, 0, 0)])
        elif x > 140: s.add(k, 0.18 + 0.05 * (y > 0), 0.75, [(35, 0, 0), (0, 0, 0)])
        elif abs(x - 23) < 12 and abs(y) < 10: s.add(k, 0.22, 0.75, [(0, 0, -35), (0, 0, 0)], side=(0, -260, 0))
        else: s.start.append(k)                                                    # the inserts of the drills: part of the drill's nut
    s.add(D("contacts_front_spring"), 0.45, 0.75); s.add(D("contacts_rear_plate"), 0.55, 0.75)
    s.add(D("leg_carrier", "n20_leg", "leg_shaft"), 0.80, 1.05, side=(0, -330, 0))
    foot = min(scr, key=lambda k: abs(mid[k][1]) + abs(mid[k][0] - 23)); s.add(foot, 1.55, 0.75, side=(0, -260, 0), turns=3)
    s.add(D("n20_deploy", "deploy_shaft"), 1.35, 0.85)
    # the battery board goes in before the batteries (run sheet, step 5) and the soft clamps go down beside the battery, then outward (check37.py --slides):
    # straight down, as the building page shows it today, both would go through the frame's long lips
    s.add(D("bms_2s"), 1.80, 0.85, [(0, -3, 45), (0, -3, 0), (0, 0, 0)])
    s.add(D("jst_loop"), 2.00, 0.7); s.add(D("jst_charge"), 2.10, 0.7); s.add(D("capacitor"), 2.20, 0.7)
    s.add(D("cell_1"), 2.60, 0.75); s.add(D("cell_2", "contacts_mid_strip"), 2.72, 0.75, s.way("d:cell_2"))
    s.add(D("cell_pad_1"), 3.05, 0.75, [(0, 1, 45), (0, 1, 0), (0, 0, 0)]); s.add(D("cell_pad_2"), 3.13, 0.75, [(0, -1, 45), (0, -1, 0), (0, 0, 0)]); s.wires("low", 3.15, 0.55)
    s.add(D("deck", "vtx", "ina219", "bno085", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna", "wires_bench"), 3.65, 0.95)
    for w in ("front", "tail", "drill", "cam"): s.wires(w, 4.4, 0.7)
    s.add(D("coupler_L"), 4.35, 0.75); s.add(D("coupler_R"), 4.35, 0.75)
    for q, y in (("L", 1), ("R", -1)):                                             # the drill arms are put together beside the dart, then slide on
        H = 52.0; s.add(pod(q), 4.55, 0.85, [(0, y * 1.0, 0), (0, 0, 0)]); s.add(pod(q), 6.05, 0.75, [(0, y * H, 0), (0, 0, 0)], far=0)
        s.add(D(*[f"drill_leg_{q}_{x}" for x in ("motor", "shaft", "nut")]), 4.85, 0.75, s.way("d:drill_leg_L_motor", "dart")); s.add(D(f"drill_leg_{q}_auger"), 5.15, 0.8, s.way("d:drill_leg_L_auger", "dart")); s.add(D(f"drill_leg_{q}_wire"), 5.6, 0.6, s.way("d:drill_leg_L_wire", "dart"))
        s.wires("arm_" + q, 5.45, 0.5); s.wires("lead_" + q, 6.75, 0.45)
    s.add(D("hatch"), 6.75, 0.9)
    s.add(D("cover_belly"), 7.15, 0.9); s.add(D("cover_top"), 7.35, 0.9)
    s.wires("rope", 7.85, 0.55); s.add(D("tail_plate"), 8.05, 0.75)
    tail = [k for k in scr if mid[k][0] > 140]; s.add(tail, 8.5, 0.65, turns=3); s.wires("knot", 8.85, 0.35); s.add(D("jst_plug"), 8.75, 0.6, [(30, 0, 0), (0, 0, 0)])
    s.add(D("righting_leg"), 7.95, 0.85); s.add(D("leg_coupler_L"), 8.5, 0.7); s.add(D("leg_coupler_R"), 8.5, 0.7); s.add(D("cap_L"), 8.8, 0.7); s.add(D("cap_R"), 8.8, 0.7)
    for k in scr:
        if k != foot and k not in tail: s.add(k, 9.2, 0.6, turns=3)
    s.add(D("camera"), 8.75, 0.7, [(-20, 0, 0), (0, 0, 0)]); s.add(D("nose", "ballast"), 9.15, 0.8)
    s.length, s.down = 10.75, (9.7, 0.85); s.compress(10.0); return s.done()


def launcher_plan2():
    """The order of the newer building page: the right side plate stands on the big deck tile and gets its rails and gears there, then the launcher is lifted off, gets bumpers, sled
    and winch, and is set down on both tiles. One liberty: the springs go on at the very end, after the motor side (the page also takes them off again for that)."""
    s = Plan(950.0); ch = lambda *n: [g for c in s.B["ch"] if c["id"] in n for st in c["steps"] for g in st["new"]]; G = ch("launcher", "motorside"); B = {i for g in ch("launcher", "motorside", "motor") for i in g["i"]}; k_ = lambda *pre: sorted(i for i in B if i.startswith(pre))
    r = np.array(s.way("launch_carriage", "launcher")[0]); r = -r / np.linalg.norm(r); along = lambda d: tuple(r * d); LIFT = 230.0                                    # r: up along the rail
    grp = lambda label: next(g for g in G if g["l"] == label); one = lambda i: next(g["i"] for g in G if i in g["i"] and g["l"] != "launcher"); L = lambda ids, t, d, c="launcher", **kw: s.add(ids, t, d, ch=c, **kw)
    body = grp("launcher"); s.start = ["frame_deck_1", "i:foot 1"] + k_("i:stand", "i:motor")
    s.add("launch_side_r", 0.05, 0.95, [(22.2, 0, 950), (22.2, 0, 0.65), (0.2, 0, 0.05), (0, 0, 0)], far=0).c = np.array([0, 0.616, 0.837, 1.0]); foot = one("s:launcher foot y 96"); foot = [x for x in foot if x.endswith("y 96")]
    up, dn = 5.10, 7.80; fork = grp("sled with yoke")["i"]; e = s.add([x for x in body["i"] if x not in fork], up, dn + 1.25 - up, [(0, 0, 0), (0.2, 0, 0.05), (22.2, 0, 0.65), (22.2, 0, LIFT), (22.2, 0, LIFT + 0.001), (22.2, 0, 0.65), (0.2, 0, 0.05), (0, 0, 0)], far=0)      # lifted off the tile, later set down on both
    t_ = [up, up + 0.18, up + 0.45, up + 0.95, dn, dn + 0.77, dn + 1.05, dn + 1.25]; e.c = np.array([(x - up) / e.dur for x in t_]); s.add(fork, dn - 0.05, 1.30, [(22.2, 0, LIFT), (22.2, 0, LIFT + 0.001), (22.2, 0, 0.65), (0.2, 0, 0.05), (0, 0, 0)], far=0).c = np.array([0, 0.05, 0.82, 1.10, 1.30]) / 1.30; s.nod_from = {x: dn - 0.01 for x in fork}; s.nod = [set(body["i"]), (-37.0, 0.0, -165.0), (0, -1, 0), [(0.05, 0.0), (0.45, 2.45), (0.84, 2.45), (1.0, 0.0), (t_[0], 0.0), (t_[1], 2.45), (t_[2], 2.45), (t_[2] + 0.3, 0.0), (t_[4], 0.0), (t_[4] + 0.54, 2.45), (t_[6], 2.45), (t_[7], 0.0)]]
    s.add(foot, 0.60, 0.65, [(0, 0, 50), (0, 0, 0)], side=(900, 0, 0), turns=3); e = s.add(foot, up - 0.60, 5.10, [(0, 0, 0), (0, 0, 50), (900, 0, 50), (900.001, 0, 50), (0, 0, 50), (0, 0, 0)], far=0); e.c = np.array([0, 0.05, 0.11, 0.78, 0.89, 1.0])      # its one screw is taken out before the lift
    side = lambda y: sorted(i for i in B if i.startswith("s:rail screw") and i.endswith(f"side {y}")); rear, front = one("launch_rail_rear"), one("launch_rail_front")
    ins = [i for i in rear + front if i.startswith("i:rail ")]; far_ = [i for i in ins if float(i[7:]) > 40]                                                             # the inserts at 62 and 90 sit in the front rail
    s.add([i for i in rear if i not in far_], 0.75, 0.80, s.way("launch_rail_rear", "launcher")); s.add(["launch_rail_front"] + far_, 0.95, 0.80, s.way("launch_rail_front", "launcher"))
    for n, i in enumerate(side("-1")): L(i, 1.50 + 0.06 * n, 0.60, turns=3)
    L(["launch_big_gear", "launch_backstop"], 1.65, 0.95); L("launch_gear_stub", 2.25, 0.80); L(k_("s:gear axle"), 2.80, 0.55, turns=3)
    L(["launch_drive_gear", "launch_sprag"], 2.30, 0.95); L("launch_sleeve", 2.95, 0.80); L("launch_spacer_big", 3.20, 0.65); L("launch_spacer_drive", 3.42, 0.65); L("launch_side_l", 3.70, 0.80)
    for n, i in enumerate(side("1")): L(i, 4.30 + 0.06 * n, 0.60, turns=3)
    # the sled gets its yoke behind the rail, slides in, waits for the bumpers and goes to the front
    s.add("launch_carriage", 4.65, 0.75, [(0, 1.0, 0), (0, 0, 0)]); L(one("launch_carriage_yoke"), 5.05, 0.70); L(k_("s:yoke"), 5.50, 0.55, far=200.0, turns=3); sled = grp("sled with yoke")["i"]
    s.add(sled, 6.15, 1.20, [along(-560), (0, 0, 0)], far=0)
    for q, y in (("l", 1), ("r", -1)): s.add(f"launch_bumper_{q}", 5.55, 0.80, s.way("launch_bumper_l", "launcher"), side=(0, 800 * y, 0))
    for i in k_("s:bumper"): L(i, 6.05, 0.55, turns=3)
    L(one("winch_frame"), 6.75, 0.80); L(k_("s:winch frame"), 7.35, 0.55, turns=3)
    s.add(["frame_deck_2", "i:foot 0"], 6.60, 0.95, side=(0, 900, 0), ch="launcher")
    L([i for i in k_("s:launcher foot") if i not in foot], 8.95, 0.60, side=(900, 0, 0), turns=3)
    m = "motorside"; L("winch_bracket", 8.60, 0.95, m); L(k_("s:gear stand"), 9.35, 0.6, m, side=(0, -700, 0), turns=3)
    d = lambda az, el, n=60.0: tuple(n * np.array([math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))]))
    L(one("launch_sw_seated"), 9.15, 0.75, m); L(one("launch_sw_home"), 9.25, 0.75, m); L("s:lever seated, foot", 9.70, 0.5, m, turns=3); L("s:lever home, foot", 9.80, 0.5, m, turns=3)
    L("winch_gear", 9.55, 0.7, m); L("s:winch gear hub", 10.00, 0.55, m, far=260.0, turns=3)
    for n in (1, 2, 3): L(f"winch_idler_{n}", 9.75 + 0.1 * n, 0.7, m)
    L("winch_idler_bar", 10.30, 0.7, m); L(k_("s:gear bar"), 10.75, 0.55, m, turns=3)
    unit = sorted({i for g in ch("motor") for i in g["i"]} | set(grp("motor unit")["i"]) | {"motor_disc_screws"}); gears = ("motor_pinion", "drum_coupler", "drum_shaft"); s.add(unit, 11.00, 0.85, [(0, -1.0, 0), (0, 0, 0)])      # the motor unit gets its gears beside the machine, then slides in
    s.ev[-1].ids = [i for i in unit if i not in gears]
    for i, t in zip(gears, (11.40, 11.50, 11.70)): s.add(i, t, 0.65, s.way(i, m), side=(0, 0, 900))
    s.add(unit, 12.35, 0.9, [(0, -330, 0), (0, 0, 0)], far=0); L(k_("s:motor foot"), 13.00, 0.6, m, side=(773, 207, 0), turns=3); L("motor_shear_pins", 13.20, 0.6, m)
    s.add("winch_sw_index", 13.25, 0.95, [(109.2, -1.3, -64), (9.2, -1.3, -64), (-20.8, -1.3, -12), (0, -1.3, 0), (0, 0, 0)], far=500.0); L(k_("s:third lever"), 14.20, 0.5, m, side=(900, 0, 0), turns=3)      # the way of build_order.py: from the front, low, back, up
    box = grp("electronics box")["i"]; s.add([i for i in box if i == "frame_ebay"], 11.30, 0.8, [(0, 1.0, 0), (0, 0, 0)])
    for i, t in (("frame_pcb_esp32", 11.65), ("frame_ebay_esp_clamp", 11.80), ("frame_pcb_bts7960", 12.00), ("frame_perfboard", 12.05), ("frame_fuse_20a", 12.10)): s.add(i, t, 0.6, [(0, -40, 60), (0, -40, 0), (0, 0, 0)] if i == "frame_ebay_esp_clamp" else [(4, 0, 45), (4, 0, 14), (0, 0, 11), (0, 0, 0)] if i == "frame_pcb_esp32" else s.way(i, m))
    s.add(box, 12.70, 0.85, s.way("frame_ebay", m), far=0); L("s:box tab", 13.35, 0.55, m, turns=3); L("frame_ebay_lid", 13.75, 0.75, m); L("s:box lid", 14.35, 0.5, m, turns=3)
    L("base_jetson", 14.60, 0.95, m)
    for q, y, t in (("r", 195, 13.80), ("l", 165, 13.90), ("m", 195, 14.10)): s.add(grp({"r": "spring", "l": "second spring", "m": "third spring"}[q])["i"] + [f"coil_{q}"], t, 0.8, [d(y, 45), (0, 0, 0)])
    L(["launch_pin_gate_r", "launch_pin_yoke_r"], 14.70, 0.6); L(["launch_pin_gate_l", "launch_pin_yoke_l"], 14.60, 0.6)
    for q in ("-1", "+1"): L([i for i in k_("s:spring pin") if i.endswith(q)], 15.10, 0.5, turns=3)
    s.add("dart", 14.90, 0.95, s.way("dummy", "launcher")); s.wires("rope", 15.70, 0.3); s.length = 16.45; s.compress(12.0); return s.done()


def _compress(s, sec):
    k = sec / s.length
    for e in s.ev: e.t0 *= k; e.dur *= k
    s.grow = [(w, a * k, b * k) for w, a, b in s.grow]; s.length = sec
    s.nod_from = {i: a * k for i, a in s.nod_from.items()}
    if s.nod: s.nod[3] = [(a * k, x) for a, x in s.nod[3]]
    if hasattr(s, "down"): s.down = tuple(x * k for x in s.down)
Plan.compress = _compress

if __name__ == "__main__":
    for f in (dart_plan2, launcher_plan2) if '2' in __import__('sys').argv[1:] else (dart_plan, launcher_plan):
        p = f(); print(f.__name__, p.length, "s,", len(p.ev), "moves,", len(p.by), "pieces; not in it but on the page:", sorted({i for c in p.B["ch"] if (c["id"] == "dart") == (f in (dart_plan, dart_plan2)) for st in c["steps"] for g in st["new"] for i in g["i"] if not i.startswith("w:")} - set(p.by) - set(p.start)))
