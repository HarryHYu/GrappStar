"""EVERY part of the build with its name (the student's wish): what it is called, what it is made of, when its label stands there.
Materials: docs/build/GrappStar_Build_Guide.md (parts list), kedge/pack37.py, docs/build/SYSTEM_ELECTRICAL.md. Beats: film_build.plan_dart, film_base.plan_launcher.
  python build_places.py dump bu1c_dart | bu2c_launcher | bu3c_drop      (once: where every piece is; no rendering)
  python build_labels.py                                                 finds a place for every label and writes build_labels.json, which over_build.py draws"""
import os, sys, json, math, glob
import numpy as np
import timeline as TL, beat
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "build_labels.json"); FPS = 24
B2 = TL.SEC["bu1c_dart"]; B3 = B2 + TL.SEC["bu2c_launcher"]; T0 = dict(bu1c_dart=0.0, bu2c_launcher=B2, bu3c_drop=B3); HEAD, LINE = 44 / 1080, 34 / 1080
BLACK, PLA, TPU, PETG = "3D printed, PPA-CF", "3D printed, PLA", "3D printed, soft TPU", "3D printed, clear PETG"
b_, d_ = lambda *n: ["base_" + x for x in n], lambda *n: ["dart_" + x for x in n]
# name: (what it is, which one, [pieces the lines go to], first beat, last beat, {piece: beat from which its line is there})
P = dict(
    frame=("Frame", BLACK, d_("frame"), 0.15, 3.9), inserts=("Threaded inserts", "brass, M3", d_("insert1"), 0.3, 3.4), contacts=("Battery contacts", None, d_("contacts_front_spring", "contacts_rear_plate"), 0.4, 3.2),
    cap=("Capacitor", "470 to 1000 \u00b5F", d_("capacitor"), 1, 4.4), charge=("Charge socket", "JST-XH", d_("jst_charge"), 1, 4.4), loop=("Power socket", "JST-XH", d_("jst_loop"), 1, 4.4), guard=("Protection board", "OTOTEC 2S 8A", d_("bms_2s"), 2, 6.0),
    cells=("Batteries", "2x HIBATT IMR 18350", d_("cell_1", "cell_2"), 3, 6.4), camera=("Camera", "Caddx Ant", d_("camera"), 4, 6.7), clamps=("Battery clamps", TPU, d_("cell_pad_1", "cell_pad_2"), 5, 6.8, {"dart_cell_pad_2": 6}),
    tray1=("Lower tray", BLACK, d_("deck"), 7, 10.4), vtx=("Video transmitter", "HGLRC Zeus nano, 5.8 GHz", d_("vtx"), 8, 12.4), up=("Orientation sensor", "BNO085", d_("bno085"), 9, 13), amps=("Current sensor", "INA219", d_("ina219"), 10, 13.4),
    tray2=("Upper tray", BLACK, d_("deck2"), 11, 13.9), conv=("Voltage converter", "MP1584, 5 V", d_("mp1584"), 12, 16), brain=("Brain and radio", "Seeed XIAO ESP32S3", d_("xiao"), 13, 16.3), wifi=("Radio antenna", "flat, 2.4 GHz", d_("xiao_antenna"), 13.2, 16),
    ant=("Video antenna", "BetaFPV 5.8 GHz", d_("antenna"), 13.4, 16.2), drv=("Motor drivers", "2x DRV8833", d_("drv8833_1", "drv8833_2"), 14, 16.5), wires=("Wires", "soldered by hand", ["WIRES"], 16.4, 19),
    legm=("Leg motor", "N20 worm gear, 12 V", d_("n20_leg"), 17, 20), hold=("Motor holder", BLACK, d_("leg_carrier"), 17.1, 19.6), armm=("Arm motor", "N20 worm gear, 12 V", d_("n20_deploy"), 18, 20.4), shafts=("Arm shafts", BLACK, d_("coupler_L", "coupler_R"), 18.5, 20.6),
    arms=("Arms", BLACK, d_("drill_leg_L"), 19, 21.2), drm=("Drill motors", "2x N20, 12 V, 100 rpm", d_("drill_leg_L_motor"), 19, 21), drills=("Drills", BLACK, d_("drill_leg_L_auger"), 20, 23.2),
    lid=("Lid", PETG, d_("hatch"), 20, 22), covers=("Covers", PETG, d_("cover_top"), 20.6, 22.8), leg=("Leg", BLACK, d_("righting_leg"), 21, 23.9), legax=("Leg axles", BLACK, d_("leg_coupler_R"), 21.5, 23), dline=("Rope", "1 mm Dyneema", ["ROPE1"], 22, 24),
    nose=("Nose", TPU, d_("nose"), 22, 24), caps=("Side caps", BLACK, d_("cap_R"), 22.5, 24), tail=("Tail plate", BLACK, d_("tail_plate"), 23, 24.15), plug=("Power plug", "JST-XH", d_("jst_plug"), 23, 24.15), dscrews=("Screws", "5x M3 x 8", ["DSCREW"], 23, 24.1), nuts=("Nuts", "2x M3", d_("drill_leg_L_nut"), 20.2, 21.4), strip=("Battery bridge", None, d_("contacts_mid_strip"), 3, 5.4),
    # ---- launcher
    deck=("Deck", PLA + ", two tiles", b_("frame_deck_1"), 25, 28.4), linserts=("Threaded inserts", "brass, M3", ["LINSERT"], 25.2, 28.2), base=("Base plate", "the top of the rover", ["el_base"], 25, 27.4), side=("Side plate, right", PLA, b_("launch_side_r"), 26, 28.9), side2=("Side plate, left", PLA, b_("launch_side_l"), 29, 31), screws=("Screws", "M3 x 8, 57 in all", ["LSCREW"], 29.6, 31.4), rail=("Rail", PLA + ", two pieces", b_("launch_rail_front"), 27, 30.6),
    big=("Big gear", BLACK, b_("launch_big_gear"), 28, 31), drive=("Drive gear", BLACK, b_("launch_drive_gear"), 28.5, 31.2), bearings=("One-way bearings", "in both gears, CSK20PP", b_("launch_sprag"), 28.6, 31.3), rings=("Spacer rings", PLA, b_("launch_spacer_drive"), 28.8, 31.3),
    axle=("Gear axle", BLACK, b_("launch_gear_stub"), 29, 31.7), sleeve=("Launch sleeve", BLACK, b_("launch_sleeve"), 29.5, 32), bumpers=("Bumpers", TPU, b_("launch_bumper_r"), 29.6, 32.3),
    sled=("Sled", BLACK, b_("launch_carriage"), 30, 32.5), yoke=("Pusher", BLACK, b_("launch_carriage_yoke"), 30.2, 32.7), springs=("Springs", "3x, 14.8 J by our sums", b_("coil_l", "coil_m", "coil_r"), 31, 32.95), pins=("Spring pins", BLACK, b_("launch_pin_yoke_l"), 31.1, 32.95),
    wframe=("Winch frame", PLA, b_("winch_frame"), 33, 34.95), keys=("Locking blocks", PLA, b_("launch_winch_key_r"), 33, 34.9), drum=("Rope drum", BLACK, b_("winch_drum"), 33, 36), rope=("Rope", "9 m of 1 mm Dyneema", b_("winch_line_pack"), 33, 36), wshaft=("Winch shaft", BLACK, b_("winch_shaft"), 33.1, 34.95),
    collar=("Screw collar", BLACK, b_("winch_collar"), 33.1, 34.95), fingers=("Soft fingers", TPU, b_("winch_finger_drum"), 33.2, 34.95), bush=("Winch bushing", BLACK, b_("winch_bushing"), 33.2, 34.95), stand=("Gear stand", PLA, b_("winch_bracket"), 33, 34.95),
    wgear=("Winch gear", BLACK, b_("winch_gear"), 34, 36.05), three=("Three gears", PLA, b_("winch_idler_1", "winch_idler_2", "winch_idler_3"), 34, 36.05), gbar=("Gear bar", PLA, b_("winch_idler_bar"), 34.6, 36.05),
    motor=("Motor", "12 V car wiper motor", b_("motor_gearbox"), 34.7, 36.3), mplate=("Motor plate", PLA, b_("motor_plate"), 34.7, 36.3), mcover=("Motor cover", BLACK, b_("motor_cover"), 34.7, 36.3), main=("Main gear", PLA, b_("drum_coupler"), 34.7, 36.3), mgear=("Motor gear", BLACK, b_("motor_pinion"), 34.8, 36.3), mshaft=("Main shaft", BLACK, b_("drum_shaft"), 34.8, 36.3), inner=("Inside the motor", "white wheel, disc, puck, shaft", b_("motor_white_wheel"), 34.8, 36.3), safety=("Safety pins", "1.75 mm filament", b_("motor_shear_pins"), 34.8, 36.3),
    # ---- electronics
    ebox=("Electronics box", PLA, b_("frame_ebay"), 37, 40), fuse=("Fuse", "20 A", b_("frame_fuse_20a"), 37, 40.1), sensor=("Sensor board", "made by hand", b_("frame_perfboard"), 37, 40.1), clamp=("Board clamp", PLA, b_("frame_ebay_esp_clamp"), 37.2, 39.9),
    control=("Control board", "ESP32-S3 DevKitC-1", ["el_control"], 38, 40.3), driver=("Motor driver", "BTS7960", ["el_driver"], 38, 40.3), computer=("Main computer", "NVIDIA Jetson Orin Nano Super", ["el_computer"], 39, 42), receiver=("Video receiver", "RC832, 5.8 GHz", ["el_receiver"], 40, 43.4), cable=("Video cable", None, ["el_av"], 40.4, 43.4),
    watch=("Camera", "Logitech MX Brio, 4K", ["base_watch"], 41, 44), post=("Camera post", None, ["base_watch_post"], 41, 44), battery=("Battery", "Zeee 3S LiPo, 5200 mAh", ["el_battery"], 42, 44.2), leads=("Battery cable", "XT60 plug", ["el_red"], 42.2, 44.2), blid=("Box lid", PLA, b_("frame_ebay_lid"), 43, 44.3),
    # ---- the whole machine from the other side: a second look at what went by quickly
    c_big=("Big gear", BLACK, b_("launch_big_gear"), 44.5, 48.9), c_drive=("Drive gear", BLACK, b_("launch_drive_gear"), 44.5, 48.9), c_sleeve=("Launch sleeve", BLACK, b_("launch_sleeve"), 44.6, 48.9), c_rail=("Rail", PLA, b_("launch_rail_front"), 44.7, 48.9),
    c_bump=("Bumpers", TPU, b_("launch_bumper_l"), 44.7, 48.9), c_spr=("Springs", "3x Century C-243", b_("coil_l"), 44.8, 48.9), c_main=("Main gear", PLA, b_("drum_coupler"), 44.8, 48.9), c_wgear=("Winch gear", BLACK, b_("winch_gear"), 44.9, 48.9), c_mot=("Motor", "12 V car wiper motor", b_("motor_gearbox"), 44.9, 48.9), c_lev=("Contact levers", PLA + ", 3 pieces", b_("launch_sw_seated"), 45, 48.9), c_axle=("Gear axle", BLACK, b_("launch_gear_stub"), 45, 48.9), c_sled=("Sled", BLACK, b_("launch_carriage"), 45, 48.9), c_push=("Pusher", BLACK, b_("launch_carriage_yoke"), 45.1, 48.9), c_drum=("Rope drum", BLACK, b_("winch_drum"), 45.1, 48.9), c_inner=("Inside the motor", "white wheel, disc, puck, shaft", b_("motor_white_wheel"), 45.2, 48.9), c_safety=("Safety pins", "1.75 mm filament", b_("motor_shear_pins"), 45.2, 48.9), c_dart=("The dart", "16 cm long", ["DART"], 47, 48.9))
GROUP = dict(WIRES=("dart_wires",), ROPE1=("dart_rope", "rope"), DSCREW=("dart_screw",), LSCREW=("base_s:rail screw",), LINSERT=("base_i:foot", "base_i:motor", "base_i:stand"), DART=("dart_nose", "dart_drill_leg_L_auger", "dart_cover_top"))


def data(at_=None):
    """{picture on the clock: (camera matrix, lens, {piece: 4x4}, hidden)}, points, what is seen"""
    D = os.path.join(at_ or os.environ.get("GS_FRAMES") or os.path.expanduser("~/gs_render/frames"), "toons", "places"); fr, pts, vis = {}, {}, {}
    for s, t0 in T0.items():
        for q in sorted(glob.glob(os.path.join(D, s + "_[0-9]*.npz"))):
            z = np.load(q); nm = [str(x) for x in z["names"]]; v = json.loads(str(z["vis"])); MW, HI = z["MW"], z["HI"]
            for k in nm:
                if "p:" + k in z.files: pts.setdefault(k, z["p:" + k])
            for j, i in enumerate(z["I"]): fr[(s, int(i))] = (z["CM"][j], float(z["LE"][j]), nm, MW[j], HI[j])
            for k, m in v.items(): i, p = k.split("|", 1); vis[(s, int(i), p)] = m
    return fr, pts, vis


def project(cm, lens, w):
    q = (w - cm[:3, 3]) @ cm[:3, :3]; z = -q[..., 2]; return np.stack([0.5 + q[..., 0] / z * lens / 36, 0.5 - q[..., 1] / z * lens / 36 * 16 / 9, z], -1)


def main():
    from PIL import ImageFont
    FD = "/usr/share/fonts/truetype/liberation/LiberationSans-"; f, g = ImageFont.truetype(FD + "Bold.ttf", HEAD * 1080), ImageFont.truetype(FD + "Regular.ttf", LINE * 1080)
    fr, pts, vis = data(); keys_ = sorted(fr, key=lambda k: T0[k[0]] + k[1] / FPS); print(len(fr), "pictures,", len(pts), "pieces"); time = {k: T0[k[0]] + k[1] / FPS for k in keys_}
    LB = {}
    for k, (h, s, pc, a, b, *late) in P.items():
        a, b = beat.at(a), beat.at(b); late = {p: beat.at(x) for p, x in (late[0] if late else {}).items()}; on = [q for q in keys_ if a - 0.05 <= time[q] <= b + 0.30]
        if not on: print("no picture for", k); continue
        ends = []
        for p in pc:
            cand = [n for n in pts if n.startswith(GROUP[p])] if p in GROUP else [p]; best = None
            for n in cand:
                if n not in pts: print("not there:", n); continue
                cnt = np.zeros(len(pts[n])); pos = []; look = [q for q in on if (q[0], q[1], n) in vis]
                for q in look: cnt[vis[(q[0], q[1], n)]] += 1
                mid = on[len(on) // 2]; cm, le, nm, MW, HI = fr[mid]; w = pts[n] @ MW[nm.index(n)][:3, :3].T + MW[nm.index(n)][:3, 3]; xy = project(cm, le, w)[:, :2]; top = cnt >= max(cnt.max() * 0.9, 0.5) if cnt.max() > 0 else np.ones(len(cnt), bool); c = np.median(xy[top], 0)
                A_ = xy * [16 / 9, 1]; D_ = np.hypot(*(A_[:, None] - A_[None]).transpose(2, 0, 1)); big = max(np.ptp(A_[top], axis=0).max(), 0.02); near_ = D_ < 0.12 * big; free = (near_ & top).sum(1) / near_.sum(1); mid_ = (A_[top].min(0) + A_[top].max(0)) / 2; m = int(np.argmax(np.where(top, 0.6 * free - 1.6 * np.hypot(*(A_ - mid_).T) / big, -9))); m = int(np.argmin(np.where(top, xy[:, 0], 9))) if k == "dline" else m; score = cnt.max() / max(len(look), 1)      # the rope: where it comes out
                tr = np.array([project(fr[q][0], fr[q][1], (pts[n][m] @ fr[q][3][fr[q][2].index(n)][:3, :3].T + fr[q][3][fr[q][2].index(n)][:3, 3]))[:2] for q in on[3:-3:3]] or [[0.5, 0.5]]); inside = float(((tr > 0.02) & (tr < 0.98)).all(1).mean())
                if best is None or score * top.sum() * inside > best[0]: best = (score * top.sum() * inside, n, m, score, inside)
            if best: ends.append((best[1], best[2], best[3], late.get(p, a), best[4]))
        if len(ends) > 1 and any(e[4] > 0.8 for e in ends): ends = [e for e in ends if e[4] > 0.8]      # a second line that would leave the picture
        if min(e[4] for e in ends) < 0.8: print("  leaves the picture:", k, [e[4] for e in ends])
        way = {}
        for q in on:
            cm, le, nm, MW, HI = fr[q]; way[q] = [(*(project(cm, le, (pts[n][m] @ MW[nm.index(n)][:3, :3].T + MW[nm.index(n)][:3, 3]))[:2]),) for n, m, *_ in ends if n in nm]
        out_ = [time[q] for q in on if time[q] > a + 0.3 and any(not (0.015 < x < 0.985 and 0.015 < y < 0.985) for x, y in way[q])]      # its part leaves the picture: the label goes just before
        if out_ and out_[0] - 0.26 < b: b = max(a + 0.3, out_[0] - 0.26); b - a < 0.8 and print("  short: %s %.2f s" % (k, b - a))
        way = {q: w for q, w in way.items() if time[q] <= b + 0.30}
        LB[k] = dict(h=h, s=s, a=a, b=b, w=(max(f.getlength(h), g.getlength(s) if s else 0) + 12) / 1920, t=(0.82 * HEAD * 1080 + 4) / 1080, d=(0.02 if not s else 1.42 * LINE), way=way, late=[e[3] for e in ends], seen=[round(float(e[2]), 2) for e in ends])
        LB[k]["n"] = [e[0] for e in ends]
    if len(sys.argv) > 1 and sys.argv[1] == "follow": return follow(LB, fr, pts)
    # ---- where they stand: few columns and rows, found by trying
    N = list(LB); X = [0.030, 0.215, 0.400, 0.585, 0.770]; Y = [0.075, 0.170, 0.265, 0.360, 0.455, 0.550, 0.645, 0.740, 0.835, 0.925]; S = [(x, y) for x in X for y in Y] + [(-1, y) for y in Y]      # x = -1: ends at the right edge
    S = [q for q in S if not (q[0] == 0.030 and q[1] > 0.90)]
    grid = {}                                                         # points of the machine in the picture: a label keeps off them
    samp = [q for j, q in enumerate(keys_) if j % 4 == 0]
    for q in samp:
        cm, le, nm, MW, HI = fr[q]; A = []
        for j, n in enumerate(nm):
            if HI[j] or n not in pts or n == "el_base": continue
            p = pts[n][::3]; A.append(project(cm, le, p @ MW[j][:3, :3].T + MW[j][:3, 3])[:, :2])
        A = np.vstack(A) if A else np.zeros((0, 2)); grid[q] = np.histogram2d(A[:, 1], A[:, 0], bins=(54, 96), range=((0, 1), (0, 1)))[0].cumsum(0).cumsum(1)
    def cover(q, x0, y0, x1, y1):
        G = grid[q]; a, b, c, d = [int(np.clip(round(v), 0, m)) for v, m in ((y0 * 54, 53), (x0 * 96, 95), (y1 * 54, 53), (x1 * 96, 95))]; return G[c, d] - G[a, d] - G[c, b] + G[a, b]
    def box(k, s): L = LB[k]; x = s[0] if s[0] >= 0 else 0.972 - L["w"]; return x, s[1] - L["t"], x + L["w"], s[1] + L["d"]
    def start(k, s, p):
        x0, y0, x1, y1 = box(k, s); return (min(max(p[0], x0), x1), (y0 if p[1] < s[1] else y1) if x0 < p[0] < x1 else s[1] + 0.012)
    own = np.zeros((len(N), len(S))); smp = {k: [q for q in samp if q in LB[k]["way"]] for k in N}; BX = {k: [box(k, s) for s in S] for k in N}; LN = {}
    for a, k in enumerate(N):
        for b, s in enumerate(S):
            x0, y0, x1, y1 = BX[k][b]; c = 0.0
            if x1 > 0.975 or y1 > 0.968: own[a, b] = 1e6; continue
            for q in smp[k]:
                n = cover(q, x0, y0, x1, y1); c += min(n, 90) * 0.7
                for p in LB[k]["way"][q]:
                    L_ = math.hypot((p[0] - min(max(p[0], x0), x1)) * 1.78, p[1] - min(max(p[1], y0), y1)); c += 26 * L_ + (90 if L_ < 0.012 else 0) + 14 * max(0, L_ - 0.45)
            own[a, b] = c / max(len(smp[k]), 1)
    def seg(k, b, q): return [(*start(k, S[b], p), *p) for p in LB[k]["way"][q]]
    def cross(a, b):
        d = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); A, B, C, D = a[:2], a[2:], b[:2], b[2:]; return d(A, B, C) * d(A, B, D) < 0 and d(C, D, A) * d(C, D, B) < 0
    def through(l, x):
        if max(l[0], l[2]) < x[0] or min(l[0], l[2]) > x[2] or max(l[1], l[3]) < x[1] or min(l[1], l[3]) > x[3]: return False
        u = np.linspace(0, 1, 24); px, py = l[0] + (l[2] - l[0]) * u, l[1] + (l[3] - l[1]) * u; return bool(((px > x[0]) & (px < x[2]) & (py > x[1]) & (py < x[3])).any())
    mem = {}
    def pair(i, bi, j, bj):
        if i > j: i, bi, j, bj = j, bj, i, bi
        key = (i, bi, j, bj)
        if key in mem: return mem[key]
        k, l = N[i], N[j]; Q = [q for q in smp[k] if q in LB[l]["way"]]; c = 0.0
        if Q:
            A, B = BX[k][bi], BX[l][bj]; gap = 0.006
            if A[0] < B[2] + gap and B[0] < A[2] + gap and A[1] < B[3] + gap and B[1] < A[3] + gap: c = 900.0
            else:
                R = Q[:: max(1, len(Q) // 4)]
                for q in R:
                    U, V = seg(k, bi, q), seg(l, bj, q); c += (22 * sum(cross(u, v) for u in U for v in V) + 45 * sum(through(u, B) for u in U) + 45 * sum(through(v, A) for v in V)) / len(R)
        mem[key] = c; return c
    near = [[j for j in range(len(N)) if j != i and LB[N[i]]["a"] < LB[N[j]]["b"] + 0.3 and LB[N[j]]["a"] < LB[N[i]]["b"] + 0.3] for i in range(len(N))]; r = np.random.default_rng(int(os.environ.get("SEED", 4))); st = [int(np.argmin(own[i])) for i in range(len(N))]
    cost = lambda i, b: own[i, b] + sum(pair(i, b, j, st[j]) for j in near[i]); import time as tm; t0 = tm.time(); T_ = 60.0; best, bs = None, 1e18; lim = float(os.environ.get("SEC", 45)); n = 0
    while tm.time() - t0 < lim:
        u = (tm.time() - t0) / lim; T_ = 40 * (1 - u) ** 2 + 0.05; i = int(r.integers(len(N))); b = int(r.integers(len(S))); n += 1
        if own[i, b] >= 1e6 or b == st[i]: continue
        d = cost(i, b) - cost(i, st[i])
        if d < 0 or r.random() < math.exp(-d / T_): st[i] = b
        if n % 400 == 0 or u > 0.98:
            tot = sum(own[i, st[i]] for i in range(len(N))) + sum(pair(i, st[i], j, st[j]) for i in range(len(N)) for j in near[i] if j > i)
            if tot < bs: bs, best = tot, list(st)
    st = best; print(n, "tries, cost", round(bs)); out = {}
    for i, k in enumerate(N):
        L = LB[k]; bad = [N[j] for j in near[i] if pair(i, st[i], j, st[j]) >= 900]; own_ = own[i, st[i]]
        if bad or own_ > 45 or min(L["seen"] or [0]) < 0.3: print("  %-9s place %s own %.0f seen %s %s" % (k, S[st[i]], own_, L["seen"], "ON " + str(bad) if bad else ""))
        out[k] = dict(h=L["h"], s=L["s"], a=round(L["a"], 3), b=round(L["b"], 3), x=round(BX[k][st[i]][0] + 6 / 1920, 4), y=S[st[i]][1], late=[round(v, 3) for v in L["late"]], ring=[int(v < 0.3) for v in L["seen"]], way={f"{q[0]}|{q[1]}": [[round(float(c), 4) for c in p] for p in w] for q, w in L["way"].items()})
    json.dump(out, open(os.environ.get("OUT", OUT), "w"), separators=(",", ":")); print(OUT, os.path.getsize(OUT) // 1000, "kB,", len(out), "labels")


def follow(LB, fr, pts):
    """python build_labels.py follow DIR: the writing stays where it is, but the end of every line jumps with its part (dance.py). fr: the calm places, as when the labels were set; DIR: the places of the dance (build_places.py dump with GS_FRAMES somewhere else)"""
    new, _, _ = data(sys.argv[2]); old = json.load(open(OUT)); far = 0.0; n_ = miss = 0
    mid = lambda f, n: project(f[0], f[1], (pts[n].mean(0) @ f[3][f[2].index(n)][:3, :3].T + f[3][f[2].index(n)][:3, 3]))[:2]
    for k, L in LB.items():
        for q, w in L["way"].items():
            key = f"{q[0]}|{q[1]}"; o = old[k]["way"].get(key)
            if o is None: continue
            assert np.abs(np.array(o) - np.array(w)).max() < 2e-4, ("not the calm places the labels were made with", k, key)
            if q not in new: miss += 1; continue
            d = [mid(new[q], n) - mid(fr[q], n) for n in L["n"] if n in fr[q][2] and n in new[q][2]]; far = max(far, max(float(np.hypot(*(x * [16 / 9, 1]))) for x in d)); n_ += 1
            old[k]["way"][key] = [[round(float(c + e if not 0.006 < c < 0.994 else min(max(c + e, 0.006), 0.994)), 4) for c, e in zip(p, x)] for p, x in zip(o, d)]      # a line never leaves the picture
    json.dump(old, open(os.environ.get("OUT", OUT), "w"), separators=(",", ":")); print(n_, "places follow the dance,", miss, "without a new place, furthest", round(far, 3), "of the height")


if __name__ == "__main__": main()
