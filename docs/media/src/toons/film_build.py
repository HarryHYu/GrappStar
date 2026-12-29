"""The build on the Moon, on the beat of the student's song: bu1c_dart, bu2c_launcher, bu3c_drop. One take without a cut, one clock for all: 0 = the drop of the song (bu1c begins there, bu2c at B2, bu3c at B3). at(n) = second of beat n (beat.py); SHOTLIST3.md has the plan.
SIZE: the rover is TL.BIG times as big as the old one. Here the ground and the rover stay, and launcher, dart, camera post, rope and lamps hang on one empty ("size") that makes them 1 / BIG as large round the front edge of the deck.
Everything about the machine (camera_at, dart_pose, height ..) is still written in its own true metres; world(p) says where that is among ground and rover. Here: the clock, the camera, the dart. film_base.py: the plan of the launcher, its electronics, the fall. take(t0, S): S = a module that may have its own of all that (film_rise.py: the opening).
The dart comes in bars of four beats, small parts on 1, 2, 3, a big one on 4: the two trays with the boards first hang above the frame, so that one sees every board, then they close and slide in from the tail, as they really do (RIDE).
plan_dart says what clicks in when, and the way of the last centimetres (from the building page, data/build.json). check_film_build.py looks whether a part goes through another one, over_build.py test looks at the labels."""
import math, json, os, sys
from anim import *
from film import shot
import party as PT, dance as DN, film, beat, timeline as TL, scenes as Q, worlds as W, shots as SH, films as FI, gs_models as D, gs_mats as G, build_plan as BP, outside2 as O2
at = beat.at; B1, B2 = 0.0, TL.SEC["bu1c_dart"]; B3 = B2 + TL.SEC["bu2c_launcher"]; END = B3 + TL.SEC["bu3c_drop"]; V3 = lambda *a: np.array(a, float)
BIG = TL.BIG; SZ = 1 / BIG; PIV = V3(W.ROVER[0] + O2.FRONT / 1000, 0.0, W.ROVER[1] + O2.LIFT / 1000)      # front edge of the deck, middle, top of the deck (m, among ground and rover)
DROP = 0.0; LAND = at(beat.LAND)                                       # the first hit of the song: the frame is home; its second one: the launcher hits the rover
def world(p): return PIV + (np.array(p, float) - PIV) * SZ              # place on the machine -> place among ground and rover
def own(p): return PIV + (np.array(p, float) - PIV) * BIG               # the other way round
SIZE = Matrix.Translation(Vector(PIV)) @ Matrix.Diagonal((SZ, SZ, SZ, 1)) @ Matrix.Translation(-Vector(PIV))


# ------------------------------------------------------------------ what comes when
class Part:
    """things that come together. click: second at which they are home; way: places on the last stretch (mm in the frame of dart or launcher, relative to the final place, the last one is 0);
    dur: seconds from the dark to the click; side: from which side of the picture (right, up; about -1..1) it comes; spin: (axis, degrees) it still has to turn when it appears; gap: the last mm, done with a snap"""
    def __init__(s, name, ids, click, way, dur=1.6, side=(0.8, 0.5), spin=((0, 0, 1), 60), gap=12.0, big=False, turns=0.0, ride=None): s.ride = ride; s.name, s.ids, s.click, s.dur, s.side, s.spin, s.gap, s.big, s.turns = name, ids, click, dur, side, spin, gap, big, turns; s.way = [V3(*p) for p in way] + [V3(0, 0, 0)]; q = s.way[-2] if np.linalg.norm(s.way[-2]) > 3 else s.way[0]; s.dir = -q / np.linalg.norm(q)
    HOLD, SNAP = 0.07, 0.16
    def prepare(s, start):
        """start: where it comes from (mm, relative to its place). A bow that runs into the last stretch"""
        a, h = np.array(start, float), s.way[0]; d = h - s.way[1]; d /= np.linalg.norm(d); c = h + d * np.linalg.norm(a - h) * 0.45; u = np.linspace(0, 1, 61)[:, None]; bow = (1 - u) ** 2 * a + 2 * u * (1 - u) * c + u * u * h; s.pts = np.vstack([bow, s.way[1:]]); s.len = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.pts, axis=0), axis=1))]; s.bow = s.len[60]; s.gap = min(s.gap, s.len[-1] - s.bow if len(s.way) == 2 else s.gap)
    def off(s, t):
        """(there?, place in mm, part of the turn that is still to do)"""
        if s.cloud and t < s.cloud.end: return s.cloud(t)                       # film_rise.py: it floats in before the first click
        on, o, a = s._off(t); return on, (o + RIDE[s.ride](t) if s.ride else o), a
    cloud = None
    def _off(s, t):
        a = t - (s.click - s.dur)
        if a < 0: return False, s.pts[0], 1.0
        L = s.len[-1]; T1 = s.dur - s.HOLD - s.SNAP
        if t >= s.click: return True, np.zeros(3), 0.0
        q = (L - s.gap) * (1 - (1 - min(a / T1, 1)) ** 2.7) if a < T1 else L - s.gap
        if a > s.dur - s.SNAP: q = L - s.gap * (1 - rush((a - s.dur + s.SNAP) / s.SNAP))
        return True, np.array([np.interp(q, s.len, s.pts[:, c]) for c in range(3)]), (1 - min(q / s.bow, 1)) ** 1.35


CLOSE, IN, PODS = at(15), at(16), at(19)                           # upper tray sits on the lower one; both slid into the frame; the arms with the drill motors sit at the frame
def _ride(keys): f = path(keys); return lambda t: np.asarray(f(t), float)
_h0, _h1, _h2 = 99.0, 58.0, 141.0                                   # the lower tray waits so high above its place, comes down to there; the upper one waits higher
_in = [(CLOSE + 0.04, 0, 0, _h1), (CLOSE + 0.30, 112, 0, _h1 * 0.50), (CLOSE + 0.46, 112, 0, 0), (IN - 0.07, 10, 0, 0), (IN, 0, 0, 0), (IN + 1, 0, 0, 0)]
RIDE = dict(deck1=_ride([(0, 0, 0, _h0), (at(14.25), 0, 0, _h0), (at(14.8), 0, 0, _h1)] + _in),
            deck2=_ride([(0, 0, 0, _h2), (at(14.25), 0, 0, _h2), (CLOSE - 0.12, 0, 0, _h1 + 9), (CLOSE, 0, 0, _h1)] + _in))
d_ = lambda *n: ["d:" + x for x in n]
pod = lambda q: d_(*[f"drill_leg_{q}{x}" for x in ("", "_motor", "_shaft", "_wire", "_lead")])
def plan_dart():
    """beats 0 to 23, four to a bar. The heavy thing of a bar (big) comes on its last beat; tiny things that belong to a part (screws, clips) come with it or half a beat later"""
    P = Part; ins = [f"d:insert{k}" for k in range(5)]; Z = (0, 0, 1); X = (1, 0, 0); Y = (0, 1, 0); up = lambda h=45: [(0, 0, h)]
    return [P("frame", d_("frame", "contacts_front_spring", "contacts_rear_plate") + ins, at(0), [(0, 0, 25)], 1.4, (0.3, 0.9), ((0.2, 0.3, 1), 110), 12, True),
            # 1 body and power
            P("capacitor", d_("capacitor"), at(1), up(35), 0.62, (0.5, 0.9), (Z, 90), 10), P("sockets", d_("jst_loop", "jst_charge"), at(1), [(35, 0, 0)], 0.9, (-0.95, 0.3), (X, 90), 10), P("battery board", d_("bms_2s"), at(2), [(0, -3, 42), (0, -3, 0)], 0.9, (-0.8, 0.8), (Z, 70), 8), P("batteries", d_("cell_1", "cell_2", "contacts_mid_strip"), at(3), [(0, 0, 45)], 1.1, (-0.1, 0.95), (Z, -100), 16, True),
            # 2: nose and clamps, then the first tray
            P("clamp 1", d_("cell_pad_1"), at(5), [(0, 1, 40), (0, 1, 0)], 0.9, (0.6, 0.95), (Z, 60), 8), P("clamp 2", d_("cell_pad_2"), at(6), [(0, -1, 40), (0, -1, 0)], 0.9, (-0.5, 0.95), (Z, -60), 8),
            P("camera", d_("camera"), at(4), [(-22, 0, 0)], 0.95, (0.95, 0.3), (X, 90), 12), P("deck 1", d_("deck"), at(7), [(60, 0, 0)], 1.0, (-0.95, 0.5), (X, -50), 22, True, ride="deck1"),
            # 3 the lower tray
            P("transmitter", d_("vtx"), at(8), [(0, -50, 8), (0, 0, 8)], 0.95, (0.9, -0.6), (Z, 80), 8, ride="deck1"), P("orientation", d_("bno085"), at(9), [(0, -50, 8), (0, 0, 8)], 0.95, (-0.9, -0.7), (Z, 80), 8, ride="deck1"), P("current", d_("ina219"), at(10), [(0, -50, 8), (0, 0, 8)], 0.95, (0.4, -0.95), (Z, -80), 8, ride="deck1"),
            P("deck 2", d_("deck2"), at(11), [(60, 0, 0)], 1.0, (-0.95, 0.6), (X, 50), 22, True, ride="deck2"),
            # 4 the upper tray; on 4 the two clap together
            P("converter", d_("mp1584"), at(12), up(30), 0.95, (0.7, 0.9), (Z, 90), 10, ride="deck2"), P("brain", d_("xiao", "antenna", "xiao_antenna"), at(13), up(30), 0.95, (-0.8, 0.9), (Z, 90), 10, ride="deck2"),
            P("driver 1", d_("drv8833_1"), at(14), up(30), 0.95, (0.95, 0.45), (Z, 80), 10, ride="deck2"), P("driver 2", d_("drv8833_2"), at(14), up(30), 0.95, (0.95, 0.75), (Z, -80), 10, ride="deck2"),
            # 5 the trays slide home on 1; motors
            P("leg motor", d_("leg_carrier", "n20_leg", "leg_shaft", "screw0"), at(17), [(0, 0, -50)], 0.95, (0.7, -0.8), (Z, 90), 12), P("arm motor", d_("n20_deploy", "deploy_shaft"), at(18), up(55), 0.95, (0.6, 0.95), (Z, -80), 12),
            P("shaft L", d_("coupler_L"), at(18.5), [(0, 35, 0)], 0.8, (0.6, 0.9), (Y, 120)), P("shaft R", d_("coupler_R"), at(18.5), [(0, -35, 0)], 0.8, (0.5, -0.6), (Y, 120)), P("motor L", pod("L"), PODS, [(0, 45, 0)], 1.1, (-0.7, 0.8), (X, 100), 16, True), P("motor R", pod("R"), PODS, [(0, -45, 0)], 1.1, (-0.8, -0.8), (X, -110), 16, True),
            # 6 outside
            P("drill L", d_("drill_leg_L_auger", "drill_leg_L_nut"), at(20), [(100, 0, 0)], 0.95, (-0.95, 0.6), (X, 0), 16), P("drill R", d_("drill_leg_R_auger", "drill_leg_R_nut"), at(20), [(100, 0, 0)], 0.95, (-0.5, -0.95), (X, 0), 16), P("lid", d_("hatch"), at(20), [(4, 0, 40), (4, 0, 0)], 0.95, (0.6, 0.9), (Z, 80), 8),
            P("covers", d_("cover_top"), at(20.5), [(130, 0, 0)], 0.95, (-0.95, 0.4), (X, 60), 14), P("belly", d_("cover_belly"), at(20.5), [(130, 0, 0)], 0.95, (-0.95, -0.5), (X, -60), 14), P("leg", d_("righting_leg"), at(21), up(45), 1.0, (0.5, 0.95), ((0.2, 0, 1), 130), 14),
            P("hex L", d_("leg_coupler_L"), at(21.5), [(0, 50, 0)], 0.8, (0.5, 0.9), (Y, 90)), P("hex R", d_("leg_coupler_R"), at(21.5), [(0, -50, 0)], 0.8, (0.8, -0.6), (Y, 90)), P("nose", d_("nose", "ballast"), at(22), [(-45, 0, 0)], 1.0, (0.95, -0.2), (X, 160), 16), P("cap L", d_("cap_L"), at(22.5), [(0, 50, 0)], 0.8, (0.7, 0.8), (Y, 90)), P("cap R", d_("cap_R"), at(22.5), [(0, -50, 0)], 0.8, (0.7, -0.8), (Y, 90)),
            P("tail", d_("tail_plate", "screw3", "screw4", "jst_plug"), at(23), [(45, 0, 0)], 1.0, (-0.95, 0.1), (X, 140), 16, True), P("arm screws", d_("screw1"), at(23), [(0, 40, 0)], 0.7, (0.5, 0.9), (Y, 60), 12, turns=2), P("arm screw", d_("screw2"), at(23), [(0, -40, 0)], 0.7, (0.6, -0.8), (Y, 60), 12, turns=2)]
def more_clicks(): return [Part("decks close", [], CLOSE, [(0, 0, 1)], big=True), Part("decks in", [], IN, [(1, 0, 0)], big=True)]


LIFT = 90.0                                                         # mm: so far above the plate the launcher itself is put together, before it is set down (building page: it is lifted on there)


def page():
    """the groups of the building page by their label"""
    B = json.load(open(os.path.join(BP.DATA, "build.json"))); G_ = {}
    for c in B["ch"]:
        if c["id"] in ("launcher", "motorside"):
            for st in c["steps"]:
                for g in st["new"]: G_.setdefault(g["l"], g)
    G_["launch way"] = dict(i=[-x for x in G_["sled with yoke"]["p"][0]]); return lambda l: list(G_[l]["i"])


def launcher_ids(): B = json.load(open(os.path.join(SH.DATA, "base.json")))["parts"]; return [k for k in B if k not in ("crank", "ext", "crank_w", "dummy", "launch_dart", "s:crank", "s:ext", "bar")] + ["coil_l", "coil_r", "coil_m", "watch"]


# ------------------------------------------------------------------ where things are
OFF = V3(W.ROVER[0] * 1000, -O2.MIDY, W.ROVER[1] * 1000 + O2.LIFT - SH.GZ)     # the launcher's own frame when the machine stands on the rover (mm)
HIGH = 0.2025                                                        # so high it hangs above the deck (m); with 1.62 m/s2 it falls that in half a second
G0 = 1.62
def bounce(t):
    """rover after the hit: (wheels up, body against the wheels, nose up in degrees)"""
    a = t - LAND
    if a < 0: return 0.0, 0.0, 0.0
    hop = lambda a, t0, v: max(v * (a - t0) - G0 * (a - t0) ** 2 / 2, 0.0) if a > t0 else 0.0
    return 0.0, -0.0016 * math.exp(-a / 0.20) * math.cos((a - 0.03) * 6.283 / 0.34) * min(a / 0.03, 1), -0.16 * math.exp(-a / 0.26) * math.sin(a * 6.283 / 0.50)      # the rover is big and heavy: its springs give way 1.6 mm, the nose dips a little


def kick(plan, t, size):
    """every click pushes the whole thing a little in the direction of the part, and it swings back (mm)"""
    o = np.zeros(3)
    for p in plan:
        a = t - p.click
        if 0 < a < 0.6: o += p.dir * size * (1.0 if p.big else 0.45) * math.exp(-a / 0.085) * math.sin(a * 6.283 / 0.30)
    return o


def shine(t, q): a = t - q.click; return (1.0 if q.big else 0.45) * (1 - max(a, 0) / 0.32) ** 2 if -0.01 <= a < 0.32 else 0.0      # glint of a click, 0..1


C1 = own((0.25, -0.62, 0.42))                                             # the dart is put together round this point
def rq(m): return Matrix(m).to_quaternion()
SEAT = None
MID = Vector((0.080, 0, 0))
def own_turn(t):
    """how the dart hangs while it is put together: nearly still. When it is done it whirls round its long axis on its way to the rail (dart_pose)"""
    calm = 1 - soft((t - at(23.6)) / 0.6); return R("Z", 165) @ R("Y", 1.2 * math.sin(t * 0.7) * calm) @ R("X", -12 + 1.0 * math.sin(t * 0.9 + 1) * calm)
def at_dart(x, y=0, z=0): return np.array(Vector(C1) + (R("Z", 165) @ R("X", -12)) @ (Vector((x, y, z)) / 1000 - MID))      # a point of the hanging dart (mm)
FAR = 0.25; DART_IN = at(47); GO = at(23.9)                          # it waits so far in front of the rail (m); it is home in the rail; it leaves the place where it was put together
def far_at(t): return FAR + 1.05 * (1 - soft((t - at(44.3)) / 0.95))                              # right out of the picture until the machine is whole, then back in front of the rail
def dart_pose(t, seat):
    """4x4 of the dart (m): hangs round C1 (at_dart), whirls over to the front of the rail, waits there turning slowly, goes in. seat = its place in the machine"""
    mid = MID; calm = 1 - soft((t - at(23.6)) / 0.6); u = soft((t - GO) / 1.75); q0 = own_turn(t).to_quaternion(); q1 = seat.to_quaternion() @ R("X", 360 * soft((t - at(27)) / 8.0)).to_quaternion()
    ax = -(seat.to_3x3() @ Vector((1, 0, 0))); s1 = seat @ mid; wait = s1 + ax * far_at(t); a = Vector(C1) + Vector((0, 0, 0.0012 * math.sin((t + 0.5) * 1.3) * calm)); p = a.lerp(wait, u); p.z += 0.10 * 4 * u * (1 - u); p.y += -0.10 * 4 * u * (1 - u); c = DART_IN; gap = 0.030; w = 1.05
    if t > c - w:
        far = FAR - (FAR - gap) * soft((t - c + w) / (w - 0.23)) if t < c - 0.23 else gap
        if t > c - 0.16: far = gap * (1 - rush((t - c + 0.16) / 0.16))
        if t >= c: far = 0.0
        p = s1 + ax * far
    q = q0.slerp(q1, soft((t - GO) / 1.75)); M = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ R("X", 720 * soft((t - GO) / 1.75)); return M @ Matrix.Translation(-mid)


TGT = V3(-0.66, 0.0, 0.0)
def P_(x, y, z):
    """a place in the launcher's frame (mm) while the machine hangs -> the frame of the machine (m)"""
    return V3(OFF[0] + x, OFF[1] + y, OFF[2] + z + HIGH * 1000) / 1000
def keys():
    """the one camera of the whole build: (second, what it looks at, degrees round it, degrees up, how far away, lens, f-number)"""
    K_ = []; k = lambda n, c, az, el, dist, lens, f=7.5: K_.append((at(n), *c, az, el, dist, lens, f))
    g = lambda n, p, az, el, wide, f, lens=98: k(n, at_dart(*p), az, el, wide / 1000 * lens / 36, lens, f)      # p: mm in the dart, wide: width of the picture there (mm)
    g(0, (88, 0, -2), -103, 32, 222, 7); g(3.3, (84, 0, 4), -101, 33, 216, 7); g(6.2, (82, 0, 8), -98, 34, 212, 7)
    g(7.3, (107, 0, 112), -101, 31, 188, 9); g(10.3, (107, 0, 114), -104, 32, 180, 9); g(11.2, (107, 0, 124), -105, 32, 184, 9); g(14.3, (107, 0, 121), -107, 32, 178, 9)
    g(15.0, (126, 0, 70), -105, 32, 298, 9); g(16.05, (118, 0, 14), -103, 35, 296, 9); g(16.9, (80, 0, 2), -102, 40, 258, 8); g(19.2, (75, 0, 2), -99, 42, 246, 8)
    g(20.3, (84, 0, 0), -98, 27, 240, 7); g(23.6, (84, 0, 0), -93, 23, 226, 7)
    k(24.15, C1 + V3(-0.03, 0.02, 0.03), -94, 18, 0.85, 72); k(25.15, P_(-4, 0, 50), -96, 16, 1.46, 45); k(26.5, P_(-4, 0, 66), -98, 16, 1.52, 45); k(29.0, P_(-2, 0, 66), -101, 16, 1.48, 45); k(31.2, P_(-6, 0, 56), -106, 17, 1.40, 45)
    k(32.5, P_(-30, -10, 32), -112, 18, 1.24, 45); k(34.0, P_(-56, -20, -22), -119, 20, 0.94, 45); k(35.6, P_(-60, -20, -28), -123, 20, 0.88, 45)
    k(37.0, P_(12, 20, -148), 52, 50, 0.93, 52, 9); k(38.4, P_(10, 18, -150), 59, 50, 0.88, 52, 9); k(39.5, P_(4, 6, -152), 63, 47, 0.78, 52, 9)
    k(40.9, P_(-40, 45, -112), 65, 27, 1.06, 47); k(43.1, P_(-62, 48, -88), 66, 20, 1.14, 45); k(45.3, P_(38, 14, 80), 55, 14, 1.36, 43)
    mid = own((-1.02, 0.0, 0.11))                                    # the middle of the big rover, a little above its deck
    k(47.15, P_(24, 12, 70), 47, 13, 1.24, 43); k(49.3, mid * 0.35 + P_(-30, 0, 0) * 0.65, 29, 8, 2.05, 36, 10); k(50.7, mid * 0.35 + P_(-30, 0, -10) * 0.65, 25, 6, 2.15, 36, 11); k(52, mid * 0.35 + P_(-30, 0, -10) * 0.65, 24.5, 6, 2.15, 36, 11); return K_
_cam = None
def camera_at(t):
    """place, target, lens, f-number, sharp at. The keys go round a target, so that the camera goes round the machine and not through it"""
    global _cam
    if _cam is None: _cam = path(keys())
    v = _cam(t); c, az, el, d, lens, f = v[:3], math.radians(v[3]), math.radians(v[4]), v[5], v[6], v[7]; p = c + d * V3(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)); return np.r_[p, c, lens, f, c]                     # it never shakes: only the machine does (dance.py)


# ------------------------------------------------------------------ the world, once for each shot
# label -> (piece, first beat, last beat, point in the dart (mm, at home) the line goes to; without: the middle of the piece). The words: over_build.py. A label comes with the click of its part and stays until its bar is done; the one of the fourth beat a beat longer
LABELS = {k: (v[0], at(v[1]), at(v[2]), *v[3:]) for k, v in dict(
    frame=("d:frame", 0.15, 3.5, (100, 15.0, 16)), cap=("d:capacitor", 1, 3.9), charge=("d:jst_charge", 1, 3.9), guard=("d:bms_2s", 2, 4.0), cells=("d:cell_1", 3, 5.6, (72, 5, -1)), cells2=("d:cell_2", 3, 5.6, (116, 2, 0)),
    camera=("d:camera", 4, 6.5), clamps=("d:cell_pad_1", 5, 6.6), clamps2=("d:cell_pad_2", 6, 6.6),
    vtx=("d:vtx", 8, 11.6), up=("d:bno085", 9, 12.0), amps=("d:ina219", 10, 12.2),
    conv=("d:mp1584", 12, 16.0), brain=("d:xiao", 13, 16.3), ant=("d:antenna", 13.3, 16.0), drv=("d:drv8833_1", 14, 16.4), drv2=("d:drv8833_2", 14, 16.4),
    legm=("d:n20_leg", 17, 19.9, (33, 0, 18)), armm=("d:n20_deploy", 18, 20.1, (50, 0, 14.5)), drm=("d:drill_leg_L_motor", 19, 21.0, (81, 25, 16)),
    drills=("d:drill_leg_L_auger", 20, 22.7, (98, 25, 20)), leg=("d:righting_leg", 21, 23.4), nose=("d:nose", 22, 23.7), plug=("d:jst_plug", 23, 24.1, (165, 4, -13))).items()}


def turning(cam, t):
    """how far the picture slides per picture while the eye turns, as a part of its width"""
    a, b = cam(t - 0.5 / FPS), cam(t + 0.5 / FPS); u, v = a[3:6] - a[:3], b[3:6] - b[:3]; return math.acos(min(1.0, float(u @ v) / float(np.linalg.norm(u) * np.linalg.norm(v)))) * a[6] / 36


def take(t0, S=None):
    import film_base; camera_at, dart_pose, plan_launcher, body_off, height, bounce, LABELS, DOWN, DART_IN, FALL, HIT, plan_dart = (getattr(S, k, None) or getattr(film_base, k) for k in "camera_at dart_pose plan_launcher body_off height bounce LABELS DOWN DART_IN FALL HIT plan_dart".split())
    m, fl = W.moon_day(rover=False); import film_moon; before = set(bpy.data.objects); film_moon.traces(m); new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]; rv = Q.rover0(*W.ROVER); G.rope(col=SH.CORD); wd = SH.World(); link = bpy.context.scene.collection.objects.link
    # ---- dart
    d = D.Dart(ways=True); mid = json.load(open(os.path.join(BP.DATA, "build.json")))["mid"]; ob, late, scale = {}, [], []; PD = plan_dart()
    for n, o in list(d.O.items()):
        if n.startswith("dart_span"): late.append((o, PODS, 0)); continue
        if n in ("screws", "inserts"): ob.update({k: [q] for k, q in FI.split(o, {k: v for k, v in mid.items() if k.startswith("d:" + n[:-1])}).items()}); continue
        if n == "tow_line": bpy.data.objects.remove(o); continue
        if n.startswith("drill_lead_"): late.append((FI.growing(o, FI.along(o, (61, 13 if n[-1] == "L" else -13, 15))), PODS + 0.05, 0.35)); continue
        ob["d:" + n] = [o]
    p, knot, tail = d._tie(parts=True); v, f = D.braid(p, 1.0); o = D.obj("dart_rope", D.mesh("rope", v * D.MM, f, G.rope(), smooth=80), "DART", d.root); n_ = len(v) // 8; late.append((FI.growing(o, np.tile(np.repeat(np.linspace(0, 1, n_ // 6), 6), 8)), beat.at(21.6), 0.4))
    for nm, (v, f) in (("knot", knot), ("ends", tail)): scale.append((D.obj("dart_" + nm, D.mesh(nm, v * D.MM, f, G.rope(), smooth=80), "DART", d.root), beat.at(22.6)))
    kn = Vector([x * 0.001 for x in np.array(d.P["TIE"]["knot"])])
    for (way, col), L_ in d.ways.items():
        n = 0; V, F, U = [], [], []
        for v, f in L_: V.append(v); F.append(f + n); n += len(v); U.append(np.repeat(np.linspace(0, 1, len(v) // 10), 10))
        o = D.obj(f"dart_wires_{way}_{col}", D.mesh(f"w_{way}_{col}", np.vstack(V) * D.MM, np.vstack(F), G.M("wire_" + col), smooth=80), "DART", d.root); o["print_up"] = [0.0, 0.0, 1.0]
        late.append((FI.growing(o, np.concatenate(U)), {"low": beat.at(3.3), "bench": CLOSE - 0.05, "front": IN, "tail": IN + 0.05, "drill": IN + 0.05, "cam": IN + 0.1}.get(way, PODS), 0.35, "deck1" if way == "bench" else None))
    # ---- launcher
    L = D.Launcher(SH.DATA); J = wd.m.joints(1.0); J.pop("rover"); L.set(J); lo = {k: [o] for k, o in L.O.items()}; import film_launch; wt = film_launch.Watch(L.root); lo["watch"] = [wt.o, next(o for o in L.root.children if o.name.startswith("base_watch_post"))]; lo.update({"coil_" + q: [bpy.data.objects["base_coil_" + q]] for q in "lrm"}); pg = page(); lo.update(film_base.extra(L, lo)); PL = plan_launcher(list(lo), pg); BODY = {i for q in PL if q.click < DOWN and q.name != "plate" for i in q.ids}      # what is put together above the plate and set down with the rest
    seat = D.mat(D.T(OFF + V3(0, 0, HIGH * 1000)) @ wd.m.dart(1.0)); down = Matrix.Translation((0, 0, -HIGH)) @ seat
    rq_ = FI.clean_rope(wd.m.rope(1.0)); ro = D.line_obj("rope", rq_, "LINE", 1.0); FI.growing(ro, FI.along(ro, rq_[0])); ro.parent = L.root
    for nm, plan, have in (("dart", PD, ob), ("launcher", PL, lo)):
        ids = [i for q in plan for i in q.ids]; bad = sorted(set(have) - set(ids)), sorted(set(ids) - set(have)), sorted(i for i in set(ids) if ids.count(i) > 1)
        if any(bad): raise SystemExit(f"{nm}: without a move {bad[0]}, unknown {bad[1]}, twice {bad[2]}")
    d.pose(root=np.eye(4)); L.root.matrix_basis = Matrix(); bpy.context.view_layer.update(); IT = []; objs = []
    for plan, have, big in ((PD, ob, False), (PL, lo, True)):
        for q in plan:
            its = []
            for i in q.ids:
                for o in have[i]: P = o.parent.matrix_world.copy(); its.append((o, o.matrix_basis.copy(), P, P.inverted(), i in BODY))
            bb = np.vstack([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o, *_ in its]); c = Vector((bb.min(0) + bb.max(0)) / 2)
            a = camera_at(q.click - q.dur * 0.75); cp, ct = Vector(a[:3]), Vector(a[3:6]); fw = (ct - cp).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up_ = rt.cross(fw); hw = (ct - cp).length * 18.0 / a[6]                                        # half the width of the picture at the target
            home = (Matrix.Translation(Vector((OFF + V3(0, 0, HIGH * 1000)) / 1000)) if big else dart_pose(q.click, seat)); h0 = home @ c; e_ = home.to_3x3() @ Vector(q.way[0] - q.way[1]).normalized(); near = 1.30 if e_.y > 0.4 else 0.86                                    # it comes in from beside the picture, about as far away as its place: never right in front of the lens
            st = cp + fw * (ct - cp).length * near + rt * hw * near * 1.25 * q.side[0] / max(abs(q.side[0]), abs(q.side[1])) * 1.35 + up_ * hw * near * q.side[1] / max(abs(q.side[0]), abs(q.side[1])) * 1.1; off = home.to_3x3().inverted() @ (st - h0) * 1000; s_ = np.array(off)
            if q.dir @ s_ > 0 and abs(q.dir[1]) < 0.5 and near < 1: s_ = s_ - q.dir * (q.dir @ s_) * 1.2                                    # never from the wrong side
            q.prepare(s_); q.items, q.c = its, c; objs += [o for o, *_ in its]; IT.append(q)
    cam = E.camera((0, 0, 1), (0, 0, 0), 34, 9.0); cam.data.clip_start = 0.002
    # ---- light: the sun of the Moon as before; a soft edge light on the parts only, that comes and goes slowly, and a flash for each click
    DO = [o for v in ob.values() for o in v] + [o for o, *_ in late] + [o for o, _ in scale]; LO = [o for v in lo.values() for o in v]
    rim = E.area("rim_d", (0, 0, 0), (0, 0, 1), 0.35, 1.0, (0.86, 0.92, 1)); FI.only(rim, DO); key = E.area("key_d", (0, 0, 0), (0, 0, 1), 0.55, 1.0, (1.0, 0.98, 0.95)); FI.only(key, DO); key.data.use_shadow = False; rim2 = E.area("rim_l", (0, 0, 0), (0, 0, 1), 0.8, 1.0, (0.86, 0.92, 1)); FI.only(rim2, LO); rim.data.use_shadow = rim2.data.use_shadow = False; fl_ = bpy.data.lights.new("flash", "POINT"); fl_.shadow_soft_size = 0.004; flash = bpy.data.objects.new("flash", fl_); link(flash); FI.only(flash, DO + LO)
    size = bpy.data.objects.new("size", None); link(size); size.matrix_basis = SIZE
    for o in (d.root, L.root, rim, rim2, key, flash): o.parent = size                 # from here on everything of the machine is 1 / BIG as large; places stay in its own metres
    glass = looks(DO); rest = [o for o, *_ in late] + [o for o, _ in scale]
    finer(DO + LO, [bpy.data.objects["moon"], rv.body])
    dim = darker([bpy.data.objects["moon"], *new, bpy.data.objects["rocks"], *bpy.data.objects["rocks"].children_recursive, *[o for o in bpy.data.objects if o.name.startswith("rk")], rv.body, *[o for o, _ in rv.wheels]])
    c_ = bpy.context.scene.cycles; c_.denoising_prefilter = "FAST"; c_.denoising_quality = "BALANCED"; c_.adaptive_min_samples = 4; c_.adaptive_threshold = 0.1          # half the time in full HD, no difference to be seen
    # ---- what dances with the song (party.py)
    def half(q): b = [np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o, *_ in q.items]; b = np.vstack(b); return float((b.max(0) - b.min(0)).max()) * BIG / 2
    bpy.context.view_layer.update(); PT.ways(PD, 0.26, 0.085); PT.ways(PL, 0.9, 0.10, 0.045); wheel = {o.name: (centre(o, P @ b), max(o.dimensions[0], o.dimensions[2]) / 2) for q in PL for o, b, P, *_ in q.items if o.name in PT.GEARS}
    ground = [o for o in [bpy.data.objects["moon"], *new, *bpy.data.objects["rocks"].children_recursive, *[o for o in bpy.data.objects if o.name.startswith("rk")], rv.body, *[o for o, _ in rv.wheels]] if o.type == "MESH"]; lamps = PT.Lamps(DO + LO, ground, size); sparks = PT.Sparks(size); waves = PT.Wave("wave", PT.BLUE, size)
    motes = [PT.Motes("mote_d", C1, V3(0.150, 0.120, 0.085), 0.222, 260, DROP - 2.6, at(23.9), size, 5), PT.Motes("mote_l", P_(-20, 20, -10), V3(0.70, 0.60, 0.36), 1.17, 420, at(23.9), at(46.6), size, 6)]
    # ---- dust: a ring round the rover, and a spurt under each wheel
    grit = film_base.dust(fl, HIT)
    wh0 = [(o, Vector(c) / 1000, o.matrix_basis.copy()) for o, c in rv.wheels]; root0 = rv.root.matrix_basis.copy(); boss = bpy.data.objects.new("carrier", None); link(boss)
    def place(o, i, t, at):
        """o goes at(t); blurred when it moves"""
        h = 0.25 / FPS; move(o, i, at(t - h), at(t + h), at(t))
    def shake(t): w, b, n = bounce(t); c = Vector((W.ROVER[0], 0, 0)); return Matrix.Translation(c + Vector((0, 0, w + b))) @ R("Y", -n) @ Matrix.Translation(-c)
    def machine_at(t): return SIZE.inverted() @ shake(t) @ SIZE @ Matrix.Translation((0, 0, height(t)))
    def rover_at(t): return shake(t) @ root0
    hover = lambda t: 0.004 * math.sin(t * 1.1) * soft((FALL - 0.6 - t) / 1.0)
    def at_eye(t, p, k): return (Vector(camera_at(t)[:3]) - p) * (k * DN.leap(t))             # on every hit it jumps at the eye: a part of the way, so that it looks 5 per cent bigger for a moment
    def eye_axes(t): q = V3(*camera_at(t)[3:6]) - V3(*camera_at(t)[:3]); q /= np.linalg.norm(q); x = np.cross(q, (0, 0, 1)); x /= np.linalg.norm(x); return x, np.cross(x, q), q      # right, up and away in the picture
    def L_at(t):
        k = kick(PL, t, 3.2); a = t - DART_IN
        if 0 < a < 0.6: k = k + V3(-0.83, 0, -0.56) * 4.5 * math.exp(-a / 0.085) * math.sin(a * 6.283 / 0.30)
        x = Matrix.Translation(Vector(OFF / 1000) + Vector((0, 0, hover(t))) + Vector(k) / 1000)
        if B2 - 0.5 < t < FALL: g = min((FALL - t) / 0.25, 1.0); wd = g * min(PT.wide(camera_at(t)), 2.2); n = PT.nod(t, wd, 0.0, 1.3 * g)[1]; v, y = PT.rattle(t, wd, eye_axes(t), 0.022, 0.006, 2.0 * g); c = Vector((-0.04, 0.02, 0.0)); x = Matrix.Translation(at_eye(t, Vector(OFF / 1000), 0.040 * g) + v + Vector((0, 0, (0.021 * DN.hop(t) if t > 0 else 0.0) * wd))) @ x @ Matrix.Translation(c) @ y @ n @ Matrix.Translation(-c)      # while it hangs in the air every beat throws it up and rattles it
        return machine_at(t) @ x
    def D_at(t):
        if t >= DART_IN: return L_at(t) @ Matrix.Translation(-Vector(OFF / 1000)) @ down
        M_ = dart_pose(t, seat); wd = min(PT.wide(camera_at(t)), 0.26); u, n = PT.nod(t, wd); v, y = PT.rattle(t, wd, eye_axes(t), 0.015, 0.006, 1.2); return Matrix.Translation(u + v + at_eye(t, M_ @ MID, 0.055)) @ Matrix.Translation(M_ @ MID) @ y @ Matrix.Translation(-(M_ @ MID)) @ M_ @ Matrix.Translation(MID + Vector(kick(PD, t, 1.5)) / 1000) @ n @ Matrix.Translation(-MID)
    def fr(i):
        t = t0 + i / FPS; h = 0.25 / FPS
        # joints first (they set the groups back), then the parts
        wd = PT.wide(camera_at(t)); dig = DN.whirl(t, beat.at(20)); d.pose(leg=0, augL=-dig, augR=dig); place(d.root, i, t, D_at); place(L.root, i, t, L_at)
        for q in IT:
            on, o, a = q.off(t); mv = t < DN.QUIET + 0.1 or t < q.click + h or (q.ride and t < IN + 0.1); B_ = t < DOWN + h and any(b for *_, b in q.items)
            for ob_, base, P, Pi, body in q.items:
                ob_.hide_render = not on
                if not on: continue
                def at(s, base=base, P=P, Pi=Pi, body=body):
                    _, o, a = q.off(s if q.cloud and s < q.cloud.end else max(s, q.click - q.dur)); jo, jr = PT.part(q, s, wd); X = Matrix.Translation(Vector(o) / 1000 + q.c + jo) @ (jr or Matrix()) @ Matrix.Rotation(math.radians(q.spin[1]) * a, 4, Vector(q.spin[0]).normalized()) @ Matrix.Translation(-q.c)
                    if q.turns:
                        r = q.turns * 360 * (np.linalg.norm(o) / 60 if np.linalg.norm(o) < 60 else 1.0); c = (P @ base).to_translation() if not ob_.data else q.oc.setdefault(ob_.name, centre(ob_, P @ base)); X = X @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(r), 4, Vector(q.dir)) @ Matrix.Translation(-c)
                    if ob_.name in wheel: g_ = PT.gear(ob_.name, s, q.click, wheel[ob_.name][1], wd); c = wheel[ob_.name][0]; X = X @ Matrix.Translation(c) @ (g_ or Matrix()) @ Matrix.Translation(-c)
                    if body:
                        bo, n = body_off(s)
                        if n or bo.any(): c = Vector((-0.037, 0, -0.165)); X = Matrix.Translation(Vector(bo) / 1000 + c) @ Matrix.Rotation(math.radians(n), 4, (0, -1, 0)) @ Matrix.Translation(-c) @ X
                    return Pi @ X @ P @ base
                if mv or (body and t < DOWN + h): move(ob_, i, at(t - h), at(t + h), at(t))
                elif ob_.animation_data or not q.done.get(ob_.name): ob_.animation_data_clear(); ob_.rotation_mode = "XYZ"; ob_.matrix_basis = base
                q.done[ob_.name] = not mv
        for o, a, s, *rd in late:
            if rd and rd[0]: place(o, i, t, lambda q: Matrix.Translation(Vector(RIDE[rd[0]](q)) / 1000))
            g = soft((t - a) / s) if s else float(t >= a)
            if s: FI.grown(o, g)
            else: o.hide_render = g < 0.5
        for o, a in scale: k = soft((t - a) / 0.25); o.hide_render = k <= 0; k = max(k, 0.01); o.matrix_basis = Matrix.Translation(kn) @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-kn)
        FI.grown(ro, soft((t - DART_IN - 0.1) / 0.5))
        # rover, wheels: the body gives way, the wheels hop a moment later
        place(rv.root, i, t, rover_at)
        for o, c, b in wh0: z = -bounce(t)[1]; o.matrix_basis = Matrix.Translation((0, 0, z)) @ b
        for g in grit: g.set(t)
        def eye(q): a = camera_at(q); put(cam, Vector(world(a[:3])), Vector(world(a[3:6])), a[6], a[7] * BIG, Vector(world(a[8:11]))); return cam.matrix_basis.copy()
        w = soft((turning(camera_at, t) - 0.02) / 0.03); cam.animation_data_clear()                  # a quick swing of the eye blurs the picture, a slow one leaves it sharp
        if w > 0: A_, B_ = eye(t - h * w), eye(t + h * w); move(cam, i, A_, B_, eye(t))
        else: eye(t)
        # light: the Moon goes dark slowly, the parts stay in the sun; before the drop the light comes back
        k = 1 - 0.40 * soft((t + 1.0) / 2.2) * (1 - soft((t - beat.at(45.5)) / 2.0)); dim(k * (0.86 + 0.40 * DN.loud(t)) if 0 <= t < FALL else k)
        dart_looks(t, ob, rest, glass)
        e = soft((t + 0.9) / 2.0) * (1 - soft((t - B2 - 0.2) / 2.0)); c = D_at(t) @ Vector((0.08, 0, 0)); rim.location = c + Vector((-0.10, 0.42, 0.34)); E.look_at(rim, c); rim.data.energy = 15.0 * SZ ** 2 * e + 1e-4; key.location = c + Vector((-0.34, -0.50, 0.44)); E.look_at(key, c); key.data.energy = 5.5 * SZ ** 2 * e + 1e-4; e = soft((t - B2 + 0.5) / 2.0) * (1 - soft((t - beat.at(49)) / 1.6)); c = Vector((-0.66, 0, 0.62)); rim2.location = c + Vector((-0.35, 0.9, 0.75)); E.look_at(rim2, c); rim2.data.energy = 26.0 * SZ ** 2 * e + 1e-4
        g_ = 0.75 + 1.1 * DN.loud(t) if t >= 0 else 1.0; rim.data.energy *= g_; rim2.data.energy *= g_; key.data.energy *= 0.92 + 0.22 * DN.loud(t) if t >= 0 else 1.0
        eye_ = camera_at(t); lamps.set(t, eye_, world, 1 - soft((t - beat.at(49.5)) / 0.8)); [m_.set(t) for m_ in motes]
        sparks.set(t, [(q.click, 1.0 if q.big else 0.45, n) for n, q in enumerate(IT + MORE_) if abs(2 * q.click / beat.BEAT - round(2 * q.click / beat.BEAT)) < 0.05 and (q.big or abs(q.click / beat.BEAT - round(q.click / beat.BEAT)) < 0.02) and q.click < LAND], where, eye_[:3], min(wd, 1.2)); st = DN.sting(t)
        if st: n, a, w = st[0]; hot = n < 24; c = camera_at(t - a)[3:6] if hot else P_(-66, 55, -170) if n < 36 or n > 43 else P_(-40, 10, -168); u = 1 - (1 - a / 0.55) ** 2.2; r_ = (0.20 + 0.75 * u) * (wd if hot else min(wd, 1.3)); waves.set(c, r_, 0.10 * (wd if hot else min(wd, 1.3)), 2.6 * w * (1 - a / 0.55) ** 1.8)
        else: waves.set((0, 0, 0), 1, 1, 0)
        if hasattr(S, "aura"): S.aura(t, dim, ob, rim, key)                           # film_rise.py: dark before the first click, only edges of light
        fr.glint = None; best = 0.0
        for q in IT + MORE_:
            s = shine(t, q)
            if s > best: best = s; w_ = (L_at(t) @ q.c if q in PL else D_at(t) @ (q.c + (Vector(RIDE[q.ride](t)) / 1000 if q.ride else Vector()))); fr.glint = w_
        if fr.glint is not None: v = (Vector(camera_at(t)[:3]) - fr.glint); flash.location = fr.glint + v.normalized() * min(0.055, v.length * 0.1) + Vector((0.01, 0, 0.022)); fl_.energy = 0.045 * SZ ** 2 * best * (1 if t < B2 else 1.7)     # close to the part and very weak: a glint there, not light on the whole machine
        else: fl_.energy = 0.0
        for o in (rim, rim2, key, flash): o.hide_render = o.data.energy < 0.002                   # a lamp that is off costs no time
    Dart_ = Part("dart", [], DART_IN, [(1, 0, 0)], big=True); Dart_.items, Dart_.c = [], Vector((0.02, 0, 0.0)); MORE_ = [Dart_] + more_clicks()
    for q, c in zip(MORE_[1:], ((110, 0, 70), (150, 0, 12))): q.items, q.c = [], Vector(c) / 1000
    for q in IT: q.oc, q.done = {}, {}
    def where(n, s): q = (IT + MORE_)[n]; return L_at(s) @ q.c if q in PL else D_at(s) @ (q.c + (Vector(RIDE[q.ride](s)) / 1000 if q.ride else Vector()))      # where click number n happens
    rides = {i: q.ride for q in PD for i in q.ids}
    def marks(i):
        """for every label that is to be seen: the middle of its part and its four outermost points in the picture; the same for the whole dart and the whole machine"""
        t = t0 + i / FPS; out = {}; bpy.context.view_layer.update(); allp = {**ob, **lo}
        def ends(name, pts):
            q = np.array([seen(cam, p) for p in pts]); q = np.where(q[:, 2:] > 0.01, q, np.nan)
            if np.isnan(q[:, 0]).all(): return
            for k, j in (("l", np.nanargmin(q[:, 0])), ("r", np.nanargmax(q[:, 0])), ("t", np.nanargmin(q[:, 1])), ("b", np.nanargmax(q[:, 1]))): out[f"{name}.{k}"] = tuple(pts[int(j)])
        def cloud(o, n=160): v = FI.verts(o); v = v[:: max(1, len(v) // n)]; M_ = np.array(o.matrix_world); return v @ M_[:3, :3].T + M_[:3, 3]
        def tip(o): v = FI.verts(o); w_ = v[v[:, 0] > v[:, 0].max() - 0.010]; return np.array(o.matrix_world @ Vector(w_.mean(0)))
        for k, (p, a, b, *at_) in LABELS.items():
            if a - 0.01 <= t <= b + 0.5: pts = cloud(allp[p][0], 500); out[k] = tuple(world(D_at(t) @ (Vector(np.array(at_[0]) + (RIDE[rides[p]](t) if rides.get(p) else 0)) / 1000))) if at_ else tuple(pts.mean(0)) if k not in ("drum", "leg", "springs") else tuple(pts[np.argsort(np.linalg.norm(pts - pts.mean(0), axis=1))[0]]); ends(k, pts)
        if t < B2 + 0.5: ends("dart", np.vstack([cloud(o, 40) for q in PD if t >= q.click - 0.02 for o, *_ in q.items] or [np.zeros((1, 3))]))
        elif t > B2 + 1: ends("machine", np.vstack([cloud(o, 40) for q in PL if t >= q.click - 0.02 for o, *_ in q.items] + ([cloud(o, 40) for v in ob.values() for o in v] if t >= DART_IN else []) + ([cloud(rv.body, 100)] if t > B3 else [])))
        if fr.glint is not None: out["glint"] = tuple(world(fr.glint))
        return out
    fr.marks = marks; fr.IT, fr.PD, fr.PL, fr.seat, fr.body = IT, PD, PL, seat, BODY; return fr


def darker(objs):
    """dim(k): the colours of these things times k. The ground can go dark while the parts stay in the same sun"""
    knobs = []
    for m in {m for o in objs if o.type == "MESH" for m in o.data.materials if m} | {m for m in bpy.data.materials if m.name.startswith("moonrock")}:
        nt = m.node_tree
        for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
            q = b.inputs["Base Color"]; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1.0; A_, B_ = [i for i in x.inputs if i.type == "RGBA"]
            if q.links: nt.links.new(q.links[0].from_socket, A_)
            else: A_.default_value = q.default_value[:]
            nt.links.new([i for i in x.outputs if i.type == "RGBA"][0], q); knobs.append((B_, b.inputs["Specular IOR Level"], b.inputs["Specular IOR Level"].default_value))
    print("things that go dark:", sorted({m.name for o in objs if o.type == "MESH" for m in o.data.materials if m}))
    def dim(k):
        for a, sp, v in knobs:
            if abs(a.default_value[0] - k) > 1e-4: a.default_value = (k, k, k, 1); sp.default_value = v * k
    return dim


def looks(objs):
    """three numbers on each object: dull (0..1 darker), ghost (0..1 like glass, only its edges stay), glow (light of its own). glass(True) switches the ghost part on: it costs time"""
    links = []
    for m in {m for o in objs if o.type in ("MESH", "CURVE") for m in o.data.materials if m}:
        nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
        def att(k): a = N("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = k; return a.outputs["Fac"]
        def ma(op, a, b, c=None):
            x = N("ShaderNodeMath"); x.operation = op
            for i, v in enumerate((a, b, c)):
                if v is None: continue
                if isinstance(v, (int, float)): x.inputs[i].default_value = v
                else: L(v, x.inputs[i])
            return x.outputs[0]
        k = ma("SUBTRACT", 1.0, att("dull")); glow = att("glow")
        for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
            q = b.inputs["Base Color"]; x = N("ShaderNodeVectorMath"); x.operation = "SCALE"; L(k, x.inputs["Scale"])
            if q.links: L(q.links[0].from_socket, x.inputs[0])
            else: x.inputs[0].default_value = q.default_value[:3]
            L(x.outputs[0], q); w = b.inputs["Specular IOR Level"]
            if w.links: L(ma("MULTIPLY", w.links[0].from_socket, k), w)
            else: L(ma("MULTIPLY", w.default_value, k), w)
            if not b.inputs["Emission Strength"].links and b.inputs["Emission Strength"].default_value in (0.0, 1.0) and not b.inputs["Emission Color"].links: b.inputs["Emission Color"].default_value = (0.0, 0.42, 1.0, 1); L(glow, b.inputs["Emission Strength"])
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if out is None or not out.inputs["Surface"].links: continue
        src = out.inputs["Surface"].links[0].from_socket; f = N("ShaderNodeLayerWeight"); f.inputs["Blend"].default_value = 0.35; mix = N("ShaderNodeMixShader"); tr = N("ShaderNodeBsdfTransparent"); edge = ma("MULTIPLY_ADD", ma("POWER", f.outputs["Facing"], 2.6), 0.62, 0.03); em = N("ShaderNodeEmission"); em.inputs[0].default_value = (0.62, 0.80, 1.0, 1); em.inputs[1].default_value = 0.55; gl = N("ShaderNodeMixShader"); L(edge, gl.inputs[0]); L(tr.outputs[0], gl.inputs[1]); L(em.outputs[0], gl.inputs[2]); L(att("ghost"), mix.inputs[0]); L(src, mix.inputs[1]); L(gl.outputs[0], mix.inputs[2]); links.append((nt, src, mix.outputs[0], out.inputs["Surface"]))
    state = [None]
    def glass(on):
        if on == state[0]: return
        state[0] = on
        for nt, a, b, c in links: nt.links.new(b if on else a, c)
    return glass


def look_of(o, **k):
    for n, v in k.items():
        v = round(float(v), 4)
        if o.get(n) != v: o[n] = v; o.update_tag()


def fade(t, a, b, w=0.35): return soft((t - a) / w) * (1 - soft((t - b) / w))
DEEP = 0.62                                                          # the lamps on the machine are strong and bleach its colours; this much darker, blue is blue and orange is orange
def deep(t):
    """how much darker than its real colour the machine is painted: the same all through bu1b and bu2b (never with the labels: that looked as if the light was pumping), slowly back to nothing while the eye goes far away before the fall"""
    return DEEP * (1 - soft((t - at(46.5)) / 2.4))


BLACK = ("d:frame", "d:tail_plate", "d:cap_L", "d:cap_R", "d:righting_leg", "d:drill_leg_L", "d:drill_leg_R", "d:leg_carrier")


def dart_looks(t, ob, rest, glass):
    """the colours stay the same all the time; the frame turns to glass where it would hide a part. On the drop it is solid black, it opens in the beat after it"""
    G1 = fade(t, at(0.55), at(7.4), 0.45); G2 = fade(t, at(2.6), at(7.4)); G5 = fade(t, at(16.3), at(20.2)); dull = deep(t)
    for n, v in ob.items():
        gh = max(0.72 * G1 + 0.20 * G2, 0.75 * G5) if n == "d:frame" else 0.0; du = -2.0 if n in ("d:cell_1", "d:cell_2") else dull / 3 if n in BLACK else dull      # black parts would not be readable any more; black cells in a black frame: lighter
        for o in v: look_of(o, ghost=gh, dull=du, glow=0.0)
    for o in rest: look_of(o, ghost=0.0, dull=dull, glow=0.0)
    glass(max(G1, G2, G5) > 0)


def finer(objs, keep):
    """bevel and bump of the materials are lengths in the world: smaller by the same factor, so that the parts look exactly as before"""
    no = {m for o in keep for m in o.data.materials}; seen_ = set()
    for m in {m for o in objs if o.type in ("MESH", "CURVE") for m in o.data.materials if m} - no:
        for n in m.node_tree.nodes:
            q = n.inputs["Radius"] if n.type == "BEVEL" else n.inputs["Distance"] if n.type == "BUMP" else None
            if q is None: continue
            if q.links: x = m.node_tree.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY"; x.inputs[1].default_value = SZ; m.node_tree.links.new(q.links[0].from_socket, x.inputs[0]); m.node_tree.links.new(x.outputs[0], q)
            else: q.default_value *= SZ


def centre(o, M_): b = np.array(o.bound_box); return M_ @ Vector((b.min(0) + b.max(0)) / 2)


class Ring(Grit):
    """dust that is pushed out all round by the hit: every grain on its own free arc"""
    def __init__(s, name, c, half, floor, t0, n, seed, v=(0.15, 0.95), size=(0.0007, 0.0030)):
        Grit.__init__(s, name, (*c, 0.004), n=n, g=G0 * SZ, t0=t0, long=0.05, size=size, seed=seed, col="#98948d"); q = np.random.default_rng(seed + 100); a = q.uniform(0, 6.283, n); e = np.c_[np.cos(a), np.sin(a)]; r = q.uniform(0.85, 1.1, n)[:, None]; s.p[:, :2] = np.array(c) + e * np.array(half) * r; s.p[:, 2] = floor(s.p[:, 0], s.p[:, 1]) + 0.001; w = v[0] + (v[1] - v[0]) * q.random(n) ** 1.7; k = np.radians(q.normal(38, 7, n)); s.v = np.c_[e * (w * np.cos(k))[:, None], np.abs(w * np.sin(k))]; s.end[:] = 1e9
        for a in np.arange(1 / 60, 6, 1 / 60):
            x = s._free(np.full(n, a)); hit = (s.end > 1e8) & (x[:, 2] < floor(x[:, 0], x[:, 1]) + s.z * 0.4); s.end[hit] = a
