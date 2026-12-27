"""The build on the Moon: bu1b_dart, bu2b_launcher, bu3b_drop. One take without a cut, so there is one clock for all three: seconds from the beginning of bu1b (bu2b begins at B2, bu3b at B3).
SIZE: the rover is TL.BIG times as big as the old one. Here the ground and the rover stay, and launcher, dart, camera post, rope and lamps hang on one empty ("size") that makes them 1 / BIG as large round the front edge of the deck.
Everything about the machine (camera_at, dart_pose, height ..) is still written in its own true metres; world(p) says where that is among ground and rover. take(t0, S): S = the module with the times, the plan, the camera (film_base.py gives its own).
The dart comes in six groups (GROUPS): the two decks with the boards first hang above the frame, so that one sees every board, then they close and slide in from the tail, as they really do (RIDE).
plan_dart and plan_launcher say what clicks in when, and the way of the last centimetres (from the building page, data/build.json). check_film_build.py looks whether a part goes through another one, over_build.py test looks at the labels."""
import math, json, os, sys
from anim import *
from film import shot
import film, timeline as TL, scenes as Q, worlds as W, shots as SH, films as FI, gs_models as D, gs_mats as G, build_plan as BP, outside2 as O2
B1, B2 = 0.0, TL.SEC["bu1b_dart"]; B3 = B2 + TL.SEC["bu2b_launcher"]; END = B3 + TL.SEC["bu3b_drop"]; V3 = lambda *a: np.array(a, float)
BIG = TL.BIG; SZ = 1 / BIG; PIV = V3(W.ROVER[0] + O2.FRONT / 1000, 0.0, W.ROVER[1] + O2.LIFT / 1000)      # front edge of the deck, middle, top of the deck (m, among ground and rover)
DROP = 1.5                                                              # clock of the drop of the song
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


# the six groups: seconds in which the labels stand (the last click of a group, all gone)
GROUPS = dict(frame=(1.5, 3.5), power=(4.6, 7.0), brain=(9.0, 11.15), eyes=(12.5, 14.5), muscles=(18.0, 20.4), outside=(24.0, 25.9)); SPIN = (25.9, 29.6)      # SPIN: the orientation sensor
CLOSE, IN, PODS = 16.0, 17.0, 22.0                                 # upper deck sits on the lower one; both slid into the frame; the arms with the drills sit at the frame
def _ride(keys): f = path(keys); return lambda t: np.asarray(f(t), float)
_h1, _h2 = 52.0, 141.0
_in = [(CLOSE + 0.10, 0, 0, _h1), (CLOSE + 0.42, 112, 0, _h1 * 0.55), (CLOSE + 0.66, 112, 0, 0), (IN - 0.10, 10, 0, 0), (IN, 0, 0, 0), (IN + 1, 0, 0, 0)]
RIDE = dict(deck1=_ride([(0, 0, 0, 99), (11.45, 0, 0, 99), (12.1, 0, 0, _h1)] + _in),
            deck2=_ride([(0, 0, 0, 58), (7.0, 0, 0, 58), (7.5, 0, 0, _h2), (CLOSE - 0.6, 0, 0, _h2), (CLOSE - 0.12, 0, 0, _h1 + 9), (CLOSE, 0, 0, _h1)] + _in),
            podL=_ride([(0, 0, 24, 0), (PODS - 0.7, 0, 24, 0), (PODS - 0.10, 0, 8, 0), (PODS, 0, 0, 0), (PODS + 1, 0, 0, 0)]), podR=_ride([(0, 0, -21, 0), (PODS - 0.7, 0, -21, 0), (PODS - 0.10, 0, -8, 0), (PODS, 0, 0, 0), (PODS + 1, 0, 0, 0)]))
d_ = lambda *n: ["d:" + x for x in n]
pod = lambda q: d_(*[f"drill_leg_{q}{x}" for x in ("", "_motor", "_shaft", "_wire", "_lead")])
def plan_dart():
    P = Part; ins = [f"d:insert{k}" for k in range(5)]; Z = (0, 0, 1); X = (1, 0, 0); Y = (0, 1, 0); up = lambda h=45: [(0, 0, h)]
    return [P("frame", d_("frame", "contacts_front_spring", "contacts_rear_plate", "jst_loop", "jst_charge", "capacitor") + ins, 1.5, [(0, 0, 25)], 1.4, (0.3, 0.9), ((0.2, 0.3, 1), 110), 12, True),
            # power
            P("batteries", d_("cell_1", "cell_2", "contacts_mid_strip"), 4.5, [(0, 50, 45), (0, 0, 45)], 1.0, (-0.2, 0.9), (Z, -100), big=True), P("deck 2", d_("deck2"), 4.0, up(30), 0.95, (0.9, 0.5), (Z, 60), ride="deck2"),
            P("battery board", d_("bms_2s"), 4.0, [(0, 47, 42), (0, -3, 42), (0, -3, 0)], 0.55, (-0.8, 0.6), (Z, 70), 8), P("converter", d_("mp1584"), 4.5, up(30), 1.0, (0.9, 0.6), (Z, 90), 10, True, ride="deck2"),
            P("clamp 1", d_("cell_pad_1"), 5.0, [(0, 51, 40), (0, 1, 40), (0, 1, 0)], 1.0, (0.2, 0.95), (Z, 60), 8), P("clamp 2", d_("cell_pad_2"), 5.0, [(0, 49, 40), (0, -1, 40), (0, -1, 0)], 1.0, (-0.7, 0.8), (Z, -60), 8),
            # brain
            P("deck 1", d_("deck"), 8.0, [(0, 60, 0)], 0.85, (-0.95, 0.1), (Z, 60), ride="deck1"), P("brain", d_("xiao", "antenna", "xiao_antenna"), 8.0, up(30), 1.0, (-0.9, 0.6), (Z, 90), 10, True, ride="deck2"),
            P("orientation", d_("bno085"), 8.5, [(0, 40, 16), (0, 0, 16)], 1.1, (-0.9, -0.5), (Z, 80), 8, True, ride="deck1"), P("current", d_("ina219"), 9.0, [(0, 40, 16), (0, 0, 16)], 1.1, (0.8, -0.8), (Z, -80), 8, True, ride="deck1"),
            # muscles
            P("driver 1", d_("drv8833_1"), 15.0, up(30), 0.9, (0.6, 0.9), (Z, 80), 10, True, ride="deck2"), P("driver 2", d_("drv8833_2"), 15.5, up(30), 0.9, (-0.6, 0.9), (Z, 80), 10, True, ride="deck2"),
            P("leg motor", d_("leg_carrier", "n20_leg", "leg_shaft", "screw0"), 17.5, [(0, 0, -50)], 1.4, (0.7, -0.7), (Z, 90), big=True), P("arm motor", d_("n20_deploy", "deploy_shaft"), 17.5, [(0, 0, 55)], 1.4, (0.9, 0.5), (Z, -80), big=True),
            P("motor L", pod("L"), 18.0, [(0, 20, 0)], 1.2, (-0.95, -0.15), (X, 100), 12, True, ride="podL"), P("motor R", pod("R"), 18.0, [(0, -20, 0)], 1.2, (0.95, 0.5), (X, -110), 14, ride="podR"),
            # eyes
            P("transmitter", d_("vtx"), 12.0, [(0, 40, 16), (0, 0, 16)], 0.75, (-0.9, -0.4), (Z, 80), 8, True, ride="deck1"), P("camera", d_("camera"), 12.5, [(-20, 0, 0)], 1.1, (0.95, 0.4), (X, 90), 12, True),
            # outside
            P("drill L", d_("drill_leg_L_auger", "drill_leg_L_nut"), 21.0, [(100, 0, 0)], 0.95, (-0.95, -0.4), (X, 200), 14, True, ride="podL"), P("drill R", d_("drill_leg_R_auger", "drill_leg_R_nut"), 21.5, [(100, 0, 0)], 0.95, (-0.9, 0.7), (X, -200), 14, True, ride="podR"),
            P("shaft L", d_("coupler_L"), PODS - 0.5, [(0, 35, 0)], 1.0, (0.6, 0.9), (Y, 120)), P("shaft R", d_("coupler_R"), PODS - 0.5, [(0, -35, 0)], 1.0, (0.5, -0.6), (Y, 120)),
            P("lid", d_("hatch"), 22.0, [(4, 0, 40), (4, 0, 0)], 1.2, (0.6, 0.8), (Z, 80), 8), P("covers", d_("cover_top"), 22.5, [(130, 0, 0)], 1.1, (-0.95, 0.4), (X, 60), 14), P("belly", d_("cover_belly"), 23.0, [(130, 0, 0)], 1.1, (-0.95, -0.5), (X, -60), 14),
            P("leg", d_("righting_leg"), 23.0, [(0, 0, 45)], 1.5, (0.5, 0.95), ((0.2, 0, 1), 130), 14, True), P("hex L", d_("leg_coupler_L"), 23.5, [(0, 50, 0)], 1.1, (0.5, 0.9), (Y, 90)), P("hex R", d_("leg_coupler_R"), 23.5, [(0, -50, 0)], 1.1, (0.8, -0.3), (Y, 90)),
            P("cap L", d_("cap_L"), 24.0, [(0, 50, 0)], 1.1, (0.7, 0.6), (Y, 90)), P("cap R", d_("cap_R"), 24.0, [(0, -50, 0)], 1.1, (0.4, 0.9), (Y, 90)),
            P("tail", d_("tail_plate"), 23.5, [(45, 0, 0)], 1.2, (-0.95, 0.1), (X, 140), 12), P("tail screws", d_("screw3", "screw4", "jst_plug"), 24.0, [(35, 0, 0)], 1.0, (-0.95, -0.2), (X, 30), 12, turns=2),
            P("arm screws", d_("screw1"), 24.5, [(0, 40, 0)], 1.1, (0.2, 0.9), (Y, 60), 12, turns=2), P("arm screw", d_("screw2"), 24.5, [(0, -40, 0)], 1.1, (0.6, -0.5), (Y, 60), 12, turns=2),
            P("nose", d_("nose", "ballast"), 23.5, [(-45, 0, 0)], 1.5, (0.95, -0.2), (X, 160), 16, True)]
def more_clicks(): return [Part("decks close", [], CLOSE, [(0, 0, 1)]), Part("decks in", [], IN, [(1, 0, 0)], big=True), Part("arms on", [], PODS, [(0, 1, 0)], big=True)]


LIFT = 160.0                                                         # mm: so far above the plate the launcher itself is put together, before it is set down (building page: it is lifted on there)
DOWN = B2 + 5.5                                                      # ... at this second
def plan_launcher(ids, group):
    """ids: all pieces of the launcher; group(label) = pieces of that step on the building page"""
    P = Part; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); k = lambda *pre: sorted(i for i in ids if i.startswith(pre)); t = lambda q: B2 + q; side = lambda y: [i for i in k("s:rail screw") if i.endswith(f"side {y}")]; coil = lambda *q: [i for a in q for i in k(f"launch_spring_{a}") + [f"coil_{a}"]]; gear = [i for i in group("motor unit")] + ["motor_disc_screws", "motor_shear_pins"]
    f = np.array(group("launch way")); al = lambda d: tuple(f * d)
    dg = lambda az, el, n=60.0: (n * math.cos(math.radians(az)) * math.cos(math.radians(el)), n * math.sin(math.radians(az)) * math.cos(math.radians(el)), n * math.sin(math.radians(el)))      # free ways found with check_build.py
    return [P("plate", ["frame_deck_1", "frame_deck_2"] + k("i:foot", "i:stand", "i:motor"), t(1.0), [(0, 0, -60)], 1.7, (-0.3, -0.95), (Z, 70), 20, True),
            P("side R", ["launch_side_r"], t(1.5), [(0, -90, 0)], 1.6, (0.9, 0.4), (Y, 80), 25), P("rails", group("rear rail") + group("front rail"), t(2.0), [(0, 110, 0)], 1.6, (0.4, 0.95), (Y, -70), 25, True),
            P("big gear", group("big gear"), t(2.5), [(0, 90, -40), (0, 0, -40)], 1.6, (-0.9, 0.7), (Y, 160), 30), P("gear axle", group("gear axle") + k("s:gear axle"), t(3.0), [(0, -110, 0)], 1.4, (0.8, -0.3), (Y, 200), 25),
            P("drive gear", group("drive gear"), t(3.0), [(0, 90, -40), (0, 0, -40)], 1.6, (0.9, 0.7), (Y, 160), 30), P("sleeve", ["launch_sleeve"], t(3.5), [(0, -130, 0)], 1.4, (-0.8, -0.3), (Y, 90), 25), P("rings", ["launch_spacer_big", "launch_spacer_drive"], t(3.25), [(0, 60, 0)], 1.4, (0.1, 0.95), (Y, 90), 25),
            P("side L", ["launch_side_l"], t(3.5), [(0, 120, 0)], 1.7, (0.6, 0.95), (Y, 80), 25, True), P("rail screws R", side("-1"), t(3.0), [(0, -60, 0)], 1.2, (0.7, 0.1), (Y, 0), 20, turns=2), P("rail screws L", side("1"), t(3.75), [(0, 60, 0)], 1.2, (0.7, 0.9), (Y, 0), 20, turns=2),
            P("bumper L", ["launch_bumper_l"], t(4.5), [(-58, 60, -39.1), (-58, 0, -39.1)], 1.4, (-0.5, 0.9), (Y, 60), 25), P("bumper R", ["launch_bumper_r"], t(4.0), [(-58, -60, -39.1), (-58, 0, -39.1)], 1.5, (-0.7, -0.6), (Y, 60), 25), P("bumper screw L", ["s:bumper side +1"], t(4.75), [(0, 45, 0)], 0.9, (0.6, 0.9), (Y, 0), 20, turns=2), P("bumper screw R", ["s:bumper side -1"], t(4.25), [(0, -45, 0)], 0.9, (0.7, 0.1), (Y, 0), 20, turns=2), P("sled", group("sled with yoke"), t(4.5), [al(-1.7)], 1.8, (-0.95, -0.2), (X, 40), 60, True),
            P("winch", group("winch") + group("square blocks") + ["winch_line_pack"] + k("s:winch frame"), t(5.0), [(-74.6, 0, -50.3)], 1.8, (-0.95, -0.4), (Y, 150), 30, True),
            P("stand", ["winch_bracket"], t(6.0), [(0, -110, 4), (0, 0, 4)], 1.5, (-0.8, -0.8), (Y, 70), 25), P("lever 1", group("left: dart"), t(6.0), [dg(150, 15)], 1.4, (-0.3, 0.9), (Y, 70), 25), P("lever 2", group("right: sled"), t(6.0), [dg(210, 15)], 1.4, (0.4, -0.8), (Y, 70), 25),
            P("winch gear", ["winch_gear", "s:winch gear hub"], t(6.5), [(0, -70, 0)], 1.4, (-0.9, 0.2), (Y, 180), 25), P("gears", [f"winch_idler_{n}" for n in (1, 2, 3)], t(7.0), [(0, -70, 0)], 1.4, (-0.7, 0.8), (Y, 200), 25), P("bar", ["winch_idler_bar"] + k("s:gear bar"), t(7.25), [(0, -80, 0)], 1.4, (-0.9, -0.3), (Y, 60), 25),
            P("motor", gear, t(7.5), [(0, -150, 0)], 1.9, (0.85, -0.6), (Y, 80), 40, True),
            P("lever 3", group("third lever"), t(8.0), [(109.2, -1.3, -64), (9.2, -1.3, -64), (-20.8, -1.3, -12), (0, -1.3, 0)], 1.2, (0.8, -0.8), (Y, 0), 10), P("box", group("electronics box"), t(8.0), [(-6.5, 160, 0), (-6.5, 0, 0)], 1.6, (-0.2, 0.95), (Z, 60), 10), P("box lid", ["frame_ebay_lid"], t(8.75), [(0, 150, 0)], 1.5, (-0.6, 0.95), (Z, 50), 25), P("computer", ["base_jetson"], t(8.25), [(120, 0, 4), (0, 0, 4)], 1.2, (0.95, -0.7), (Z, 80), 10), P("watch", ["watch"], t(8.5), [(20, -150, 0)], 1.4, (0.95, -0.35), (Z, 100), 25, True),
            P("stand screws", k("s:gear stand"), t(6.5), [(0, -60, 45), (0, 0, 45)], 0.9, (-0.6, 0.5), (Z, 0), 20, turns=2), P("motor screws", k("s:motor foot"), t(8.0), [(58, 15, 50), (0, 0, 50)], 1.1, (0.8, 0.3), (Z, 0), 20, turns=2), P("box screws", ["s:box tab", "s:box lid"], t(9.25), [(0, 0, 45)], 0.9, (-0.5, 0.9), (Z, 0), 20, turns=2),
            P("spring 1", coil("r"), t(8.5), [dg(195, 45)], 1.6, (0.8, 0.4), (Y, 50), 25), P("springs", coil("l"), t(8.5), [dg(165, 45)], 1.6, (0.5, 0.95), (Y, -50), 25), P("spring 3", coil("m"), t(9.0), [dg(195, 45)], 1.6, (0.85, 0.7), (Y, 60), 25, True),
            P("pins R", k("launch_pin_gate_r", "launch_pin_yoke_r"), t(9.5), [(0, -110, 0)], 1.3, (0.9, 0.2), (Y, 90), 25), P("pins L", k("launch_pin_gate_l", "launch_pin_yoke_l"), t(9.5), [(0, 110, 0)], 1.3, (0.9, 0.9), (Y, 90), 25),
            P("last screws", k("s:launcher foot"), t(6.5), [(60, 0, 50), (0, 0, 50)], 1.2, (0.5, 0.9), (Z, 0), 20, turns=2), P("pin screws", k("s:spring pin"), t(9.75), [(-25.2, 0, 37.3)], 1.1, (0.8, 0.8), (Z, 0), 15, turns=2)]


def page():
    """the groups of the building page by their label"""
    B = json.load(open(os.path.join(BP.DATA, "build.json"))); G_ = {}
    for c in B["ch"]:
        if c["id"] in ("launcher", "motorside"):
            for st in c["steps"]:
                for g in st["new"]: G_.setdefault(g["l"], g)
    G_["launch way"] = dict(i=[-x for x in G_["sled with yoke"]["p"][0]]); return lambda l: list(G_[l]["i"])


def launcher_ids(): B = json.load(open(os.path.join(SH.DATA, "base.json")))["parts"]; return [k for k in B if k not in ("crank", "ext", "crank_w", "dummy", "launch_dart", "s:crank", "s:ext", "bar")] + ["coil_l", "coil_r", "coil_m", "watch"]
CLICKS_L = plan_launcher(launcher_ids(), page()) + [Part("dart", [], B2 + 10.0, [(-1, 0, -0.67)], big=True)]


def body_off(t):
    """how the launcher itself stands to its plate (mm, degrees nose up round (-37, 0, -165)): first LIFT above it, then down 22 mm too far in front, back under the two bridges, nose down (building page, launcher_plan)"""
    a = DOWN - t
    if a <= 0: return np.zeros(3), 0.0
    k = path([(0.0, 22.2, LIFT, 0.0), (0.55, 22.2, LIFT * 0.93, 1.2), (1.05, 22.2, 0.65, 2.45), (1.28, 0.2, 0.05, 2.45), (1.45, 0.0, 0.0, 0.0)])(1.45 - a); return V3(k[0], 0, k[1]), float(k[2])


# ------------------------------------------------------------------ where things are
OFF = V3(W.ROVER[0] * 1000, -O2.MIDY, W.ROVER[1] * 1000 + O2.LIFT - SH.GZ)     # the launcher's own frame when the machine stands on the rover (mm)
HIGH = 0.2025; FALL = B3 + 0.5; HIT = FALL + 0.5                       # it hangs 20.25 cm above the deck; with 1.62 m/s2 that takes half a second
G0 = 1.62
def height(t):
    """of the machine above the deck (m)"""
    if t < FALL: return HIGH + 0.0
    return max(HIGH - G0 * (t - FALL) ** 2 / 2, 0.0)
def bounce(t):
    """rover after the hit: (wheels up, body against the wheels, nose up in degrees)"""
    a = t - HIT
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
    """how the dart hangs in bu1b: nearly still while it is put together, then over and over (SPIN), a moment belly up, and right again"""
    calm = 1 - soft((t - B2 + 1.2) / 0.9); a, b = SPIN; w = soft((t - a) / 0.5) * (1 - soft((t - a - 1.6) / 0.8)); roll = 540 * soft((t - a - 0.1) / 2.3) + 180 * soft((t - b + 0.95) / 0.95)
    return R("Z", 165 + 26 * w * math.sin((t - a) * 2.3)) @ R("Y", 1.2 * math.sin(t * 0.7) * calm + 26 * w * math.sin((t - a) * 2.0)) @ R("X", -12 + 1.0 * math.sin(t * 0.9 + 1) * calm + roll)
def at_dart(x, y=0, z=0): return np.array(Vector(C1) + (R("Z", 165) @ R("X", -12)) @ (Vector((x, y, z)) / 1000 - MID))      # a point of the hanging dart (mm)
SEAM = (-97, 14, 0.74, 98, 8)                                          # the join bu1b -> bu2b: camera round C1 + 12 mm (degrees round, degrees up, m, lens, f), still from 0.3 s before; the dart hangs still at C1, nose to the right: Z 165, X -12 degrees
def dart_pose(t, seat):
    """4x4 of the dart (m), its middle carried from C1 to the front of the rail and down the rail. seat = its place in the machine"""
    mid = MID; calm = 1 - soft((t - B2 + 1.2) / 0.9); q0 = own_turn(t).to_quaternion(); q1 = seat.to_quaternion() @ R("X", 360 * soft((t - B2 - 2.3) / 5.9)).to_quaternion(); u = soft((t - B2) / 2.7)
    ax = -(seat.to_3x3() @ Vector((1, 0, 0))); s1 = seat @ mid; wait = s1 + ax * far_at(t); a = Vector(C1) + Vector((0, 0, 0.0012 * math.sin(t * 1.3) * calm)); p = a.lerp(wait, u); p.z += 0.10 * 4 * u * (1 - u); p.y += -0.10 * 4 * u * (1 - u)
    c = DART_IN; gap = 0.030
    if t > c - 1.7:
        v = (t - c + 1.7) / (1.7 - 0.23); far = FAR - (FAR - gap) * soft(v) if t < c - 0.23 else gap
        if t > c - 0.16: far = gap * (1 - rush((t - c + 0.16) / 0.16))
        if t >= c: far = 0.0
        p = s1 + ax * far
    q = q0.slerp(q1, soft((t - B2) / 2.4)); M = Matrix.Translation(p) @ q.to_matrix().to_4x4(); return M @ Matrix.Translation(-mid)
DART_IN = B2 + 10.0; FAR = 0.25                                       # it waits so far in front of the rail (m)
def far_at(t): return FAR + 0.12 * (1 - soft((t - DOWN - 0.1) / 1.2))                          # further away while the launcher is still lifted


# from, to, middle of the picture (mm in the dart), degrees round, degrees up, width of the picture (mm), f-number
VIEW = [(1.5, 3.5, (88, 0, -2), -103, 32, 222, 7), (4.0, 7.0, (84, 0, 12), -103, 34, 224, 7), (7.7, 11.4, (107, 0, 124), -103, 32, 182, 9), (12.1, 14.75, (74, 0, 23), -103, 32, 230, 7), (15.0, 15.6, (98, 0, 108), -103, 32, 205, 8), (16.45, 16.5, (125, 0, 25), -103, 34, 300, 9), (17.3, 20.6, (75, 0, 2), -103, 42, 272, 8), (23.0, 25.7, (84, 0, 0), -99, 24, 235, 7)]
TGT = V3(-0.66, 0.0, 0.0)
_w = None
def camera_at(t):
    """place, target, lens, f-number, sharp at"""
    global _w
    if _w is None:
        h, g, l = W.HAND; h, g = own(h), own(g); K_ = [(0.0, *h, *g, l, 9.0 * SZ, *g)]
        def k(t, c, az, el, dist, lens, f=9.0, sharp=None): a, e = math.radians(az), math.radians(el); c = V3(*c); p = c + dist * V3(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); K_.append((t, *p, *c, lens, f, *(sharp if sharp is not None else c)))
        def g(t, p, az, el, wide, f, lens=98): k(t, at_dart(*p), az, el, wide / 1000 * lens / 36, lens, f)                                   # wide: width of the picture at the target (mm)
        def hold(a, b, p, az, el, wide, f, d=3): g(a, p, az, el, wide, f); g(b, p, az + d, el, wide * 0.96, f)                               # hardly moves while one reads
        for q in VIEW: hold(*q)
        c = C1 + V3(0, 0, 0.012); c2 = c - V3(0, 0, 0.024); k(26.2, c2, -100, 14, 0.84, 98, 7); k(28.6, c2, -98, 13, 0.82, 98, 7); k(B2 - 0.3, c, *SEAM); k(B2, c, *SEAM)
        m = lambda x, z: (-0.66 + x, 0, z); k(B2 + 2.0, m(0.05, 0.71), -92, 14, 1.60, 37.5); k(B2 + 5.2, m(0.04, 0.68), -103, 14, 1.50, 35.5); k(B2 + 6.8, m(0.06, 0.572), -106, 14, 1.42, 40); k(B2 + 9.3, m(0.07, 0.566), -111, 13, 1.38, 40); k(B2 + 10.3, m(0.05, 0.57), -114, 11, 1.42, 37)
        k(B3 + 0.7, m(-0.02, 0.36), -114, 4, 1.45, 33); k(B3 + 1.3, m(-0.02, 0.315), -110, 2, 1.40, 33); k(B3 + 2.8, m(0.0, 0.345), -84, -6, 1.24, 30); k(B3 + 4.4, m(0.05, 0.44), -64, -9, 1.40, 30); k(END, m(0.05, 0.455), -53, -9.5, 1.46, 30); _w = path(K_)
    a = _w(t); a[2] += quake(t, HIT, 0.004, 0.45)[2]; return a


# ------------------------------------------------------------------ the world, once for each shot
g_ = lambda k, t: (t, GROUPS[k][1])
# label -> (piece, from, to, point in the dart (mm, at home) the line goes to; without: the middle of the piece)
LABELS = dict(frame=("d:frame", *g_("frame", 1.5), (100, 15.0, 16)), charge=("d:jst_charge", *g_("frame", 1.5), (152, -2, -8)), cap=("d:capacitor", *g_("frame", 1.5), (143, 3, -4)), cells=("d:cell_1", *g_("power", 4.5), (72, 5, -1)), cells2=("d:cell_2", *g_("power", 4.5), (116, 2, 0)), guard=("d:bms_2s", *g_("power", 4.0)), conv=("d:mp1584", *g_("power", 4.5)),
              brain=("d:xiao", *g_("brain", 8.0)), up=("d:bno085", *g_("brain", 8.5)), ant=("d:antenna", *g_("brain", 8.0)), amps=("d:ina219", *g_("brain", 9.0)),
              drv=("d:drv8833_1", *g_("muscles", 18.0)), drv2=("d:drv8833_2", *g_("muscles", 18.0)), legm=("d:n20_leg", *g_("muscles", 17.5), (33, 0, 18)), armm=("d:n20_deploy", *g_("muscles", 17.75), (50, 0, 14.5)), drm=("d:drill_leg_L_motor", *g_("muscles", 18.0), (81, 25, 16)),
              vtx=("d:vtx", *g_("eyes", 12.0)), camera=("d:camera", *g_("eyes", 12.5)),
              drills=("d:drill_leg_L_auger", *g_("outside", PODS), (98, 25, 20)), leg=("d:righting_leg", *g_("outside", 23.0)), nose=("d:nose", *g_("outside", 23.5)), plug=("d:jst_plug", *g_("outside", 24.0), (165, 4, -13)),
              drum=("winch_drum", B2 + 5.0, B2 + 7.75), watch=("watch", B2 + 8.5, B2 + 10.9), motor=("motor_gearbox", B2 + 7.5, B2 + 10.6), springs=("coil_r", B2 + 9.0, B2 + 10.9))      # label -> (piece, from, to)


# parts that whip past right in front of the lens stay hidden until they have left the picture (they come in again from below, further away): name -> first time they are drawn
LENS = {"battery board": 83.6 / FPS, "orientation": 180.6 / FPS, "current": 192.6 / FPS, "transmitter": 271.6 / FPS, "cap L": 553.6 / FPS,
        "gear axle": B2 + 25.6 / FPS, "spring 1": B2 + 73.6 / FPS, "springs": B2 + 73.6 / FPS, "spring 3": B2 + 73.6 / FPS, "receiver": B2 + 294.6 / FPS, "watch": B2 + 371.6 / FPS}      # bu2b


def turning(cam, t):
    """how far the picture slides per picture while the eye turns, as a part of its width"""
    a, b = cam(t - 0.5 / FPS), cam(t + 0.5 / FPS); u, v = a[3:6] - a[:3], b[3:6] - b[:3]; return math.acos(min(1.0, float(u @ v) / float(np.linalg.norm(u) * np.linalg.norm(v)))) * a[6] / 36


def take(t0, S=None):
    S = S or sys.modules[__name__]; camera_at, dart_pose, plan_launcher, body_off, height, bounce, LABELS, DOWN, DART_IN, FALL, HIT = (getattr(S, k) for k in "camera_at dart_pose plan_launcher body_off height bounce LABELS DOWN DART_IN FALL HIT".split())
    m, fl = W.moon_day(rover=False); import film_moon; before = set(bpy.data.objects); film_moon.traces(m); new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]; rv = Q.rover0(*W.ROVER); G.rope(col=SH.CORD); wd = SH.World(); link = bpy.context.scene.collection.objects.link
    # ---- dart
    d = D.Dart(ways=True); mid = json.load(open(os.path.join(BP.DATA, "build.json")))["mid"]; ob, late, scale = {}, [], []; PD = plan_dart()
    for n, o in list(d.O.items()):
        if n.startswith("dart_span"): late.append((o, PODS, 0)); continue
        if n in ("screws", "inserts"): ob.update({k: [q] for k, q in FI.split(o, {k: v for k, v in mid.items() if k.startswith("d:" + n[:-1])}).items()}); continue
        if n == "tow_line": bpy.data.objects.remove(o); continue
        if n.startswith("drill_lead_"): late.append((FI.growing(o, FI.along(o, (61, 13 if n[-1] == "L" else -13, 15))), PODS + 0.05, 0.4)); continue
        ob["d:" + n] = [o]
    p, knot, tail = d._tie(parts=True); v, f = D.braid(p, 1.0); o = D.obj("dart_rope", D.mesh("rope", v * D.MM, f, G.rope(), smooth=80), "DART", d.root); n_ = len(v) // 8; late.append((FI.growing(o, np.tile(np.repeat(np.linspace(0, 1, n_ // 6), 6), 8)), 23.1, 0.4))
    for nm, (v, f) in (("knot", knot), ("ends", tail)): scale.append((D.obj("dart_" + nm, D.mesh(nm, v * D.MM, f, G.rope(), smooth=80), "DART", d.root), 23.8))
    kn = Vector([x * 0.001 for x in np.array(d.P["TIE"]["knot"])])
    for (way, col), L_ in d.ways.items():
        n = 0; V, F, U = [], [], []
        for v, f in L_: V.append(v); F.append(f + n); n += len(v); U.append(np.repeat(np.linspace(0, 1, len(v) // 10), 10))
        o = D.obj(f"dart_wires_{way}_{col}", D.mesh(f"w_{way}_{col}", np.vstack(V) * D.MM, np.vstack(F), G.M("wire_" + col), smooth=80), "DART", d.root); o["print_up"] = [0.0, 0.0, 1.0]
        late.append((FI.growing(o, np.concatenate(U)), {"low": 4.3, "bench": CLOSE - 0.05, "front": IN, "tail": IN + 0.05, "drill": IN + 0.05, "cam": IN + 0.1}.get(way, PODS), 0.35, "deck1" if way == "bench" else None))
    # ---- launcher
    L = D.Launcher(SH.DATA); J = wd.m.joints(1.0); J.pop("rover"); L.set(J); lo = {k: [o] for k, o in L.O.items()}; import film_launch; wt = film_launch.Watch(L.root); lo["watch"] = [wt.o, next(o for o in L.root.children if o.name.startswith("base_watch_post"))]; lo.update({"coil_" + q: [bpy.data.objects["base_coil_" + q]] for q in "lrm"}); pg = page(); lo.update(S.extra(L, lo) if hasattr(S, "extra") else {}); PL = plan_launcher(list(lo), pg); BODY = set(pg("launcher")) | {"winch_line_pack", "launch_pin_gate_r"}; BODY &= set(lo)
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
            a = camera_at(q.click - q.dur); cp, ct = Vector(a[:3]), Vector(a[3:6]); fw = (ct - cp).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up_ = rt.cross(fw); hw = (ct - cp).length * 18.0 / a[6]                                        # half the width of the picture at the target
            home = (Matrix.Translation(Vector((OFF + V3(0, 0, HIGH * 1000)) / 1000)) if big else dart_pose(q.click, seat)); h0 = home @ c; e_ = home.to_3x3() @ Vector(q.way[0] - q.way[1]).normalized(); near = 1.35 if e_.y > 0.4 else 0.85 if q.name in ("covers", "belly", "deck 1", "deck 2", "batteries", "clamp 1", "clamp 2") else 0.30                                    # it appears beside the lens, a little out of the picture
            st = cp + fw * (ct - cp).length * near + rt * hw * near * 1.25 * q.side[0] / max(abs(q.side[0]), abs(q.side[1])) * 1.35 + up_ * hw * near * q.side[1] / max(abs(q.side[0]), abs(q.side[1])) * 1.1; off = home.to_3x3().inverted() @ (st - h0) * 1000; s_ = np.array(off)
            if q.dir @ s_ > 0 and abs(q.dir[1]) < 0.5 and near < 1: s_ = s_ - q.dir * (q.dir @ s_) * 1.2                                    # never from the wrong side
            q.prepare(s_); q.items, q.c = its, c; objs += [o for o, *_ in its]; IT.append(q)
    cam = E.camera((0, 0, 1), (0, 0, 0), 34, 9.0); cam.data.clip_start = 0.002
    # ---- light: the sun of the Moon as before; a soft edge light on the parts only, that comes and goes slowly, and a flash for each click
    DO = [o for v in ob.values() for o in v] + [o for o, *_ in late] + [o for o, _ in scale]; LO = [o for v in lo.values() for o in v]
    rim = E.area("rim_d", (0, 0, 0), (0, 0, 1), 0.35, 1.0, (0.86, 0.92, 1)); FI.only(rim, DO); key = E.area("key_d", (0, 0, 0), (0, 0, 1), 0.55, 1.0, (1.0, 0.98, 0.95)); FI.only(key, DO); key.data.use_shadow = False; rim2 = E.area("rim_l", (0, 0, 0), (0, 0, 1), 0.8, 1.0, (0.86, 0.92, 1)); FI.only(rim2, LO); rim.data.use_shadow = rim2.data.use_shadow = False; fl_ = bpy.data.lights.new("flash", "POINT"); fl_.shadow_soft_size = 0.004; flash = bpy.data.objects.new("flash", fl_); link(flash); FI.only(flash, DO + LO)
    size = bpy.data.objects.new("size", None); link(size); size.matrix_basis = SIZE
    for o in (d.root, L.root, rim, rim2, key, flash): o.parent = size                 # from here on everything of the machine is 1 / BIG as large; places stay in its own metres
    ar = arrow(size); glass = looks(DO); rest = [o for o, *_ in late] + [o for o, _ in scale]
    finer(DO + LO, [bpy.data.objects["moon"], rv.body])
    dim = darker([bpy.data.objects["moon"], *new, bpy.data.objects["rocks"], *bpy.data.objects["rocks"].children_recursive, *[o for o in bpy.data.objects if o.name.startswith("rk")], rv.body, *[o for o, _ in rv.wheels]])
    c_ = bpy.context.scene.cycles; c_.denoising_prefilter = "FAST"; c_.denoising_quality = "BALANCED"; c_.adaptive_min_samples = 4; c_.adaptive_threshold = 0.1          # half the time in full HD, no difference to be seen
    # ---- dust: a ring round the rover, and a spurt under each wheel
    grit = S.dust(fl, HIT) if hasattr(S, "dust") else [Ring("ring", (W.ROVER[0] - 0.078, 0.0), (0.33, 0.25), fl, HIT, 16000, 11, v=(0.30, 0.62), size=(0.0006, 0.0023)), Ring("ring2", (W.ROVER[0] - 0.078, 0.0), (0.31, 0.23), fl, HIT + 0.02, 9000, 12, v=(0.1, 0.45), size=(0.0005, 0.0020))] + [Ring(f"spurt{j}{s}", (W.ROVER[0] + x / 1000, s * 0.208), (0.045, 0.032), fl, HIT, 500, 20 + j * 2 + s, v=(0.12, 0.4)) for j, x in enumerate(O2.AXLES) for s in (-1, 1)]
    wh0 = [(o, Vector(c) / 1000, o.matrix_basis.copy()) for o, c in rv.wheels]; root0 = rv.root.matrix_basis.copy(); boss = bpy.data.objects.new("carrier", None); link(boss)
    def place(o, i, t, at):
        """o goes at(t); blurred when it moves"""
        h = 0.25 / FPS; move(o, i, at(t - h), at(t + h), at(t))
    def shake(t): w, b, n = bounce(t); c = Vector((W.ROVER[0], 0, 0)); return Matrix.Translation(c + Vector((0, 0, w + b))) @ R("Y", -n) @ Matrix.Translation(-c)
    def machine_at(t): return SIZE.inverted() @ shake(t) @ SIZE @ Matrix.Translation((0, 0, height(t)))
    def rover_at(t): return shake(t) @ root0
    hover = lambda t: 0.004 * math.sin(t * 1.1) * soft((FALL - 0.6 - t) / 1.0)
    def L_at(t):
        k = kick(PL, t, 3.2); a = t - DART_IN
        if 0 < a < 0.6: k = k + V3(-0.83, 0, -0.56) * 4.5 * math.exp(-a / 0.085) * math.sin(a * 6.283 / 0.30)
        return machine_at(t) @ Matrix.Translation(Vector(OFF / 1000) + Vector((0, 0, hover(t))) + Vector(k) / 1000)
    def D_at(t):
        if t >= DART_IN: return L_at(t) @ Matrix.Translation(-Vector(OFF / 1000)) @ down
        M_ = dart_pose(t, seat); return M_ @ Matrix.Translation(Vector(kick(PD, t, 1.5)) / 1000)
    def fr(i):
        t = t0 + i / FPS; h = 0.25 / FPS
        # joints first (they set the groups back), then the parts
        u = (t - 24.0) / 1.2; dig = 720 * soft(u) if 0 < u < 1 else 0.0; leg = max([(w * math.sin(math.pi * (t - a) / l) if a < t < a + l else 0.0) for a, l, w in ((28.3, 0.16, 8), (28.5, 0.18, 14))]); d.pose(leg=max(leg, 0), augL=-dig, augR=dig); place(d.root, i, t, D_at); place(L.root, i, t, L_at)
        for q in IT:
            on, o, a = q.off(t); on = on and not t < LENS.get(q.name, -99); mv = t < q.click + h or (q.ride and t < (PODS if q.ride[:3] == "pod" else IN) + 0.1); B_ = t < DOWN + h and any(b for *_, b in q.items)
            for ob_, base, P, Pi, body in q.items:
                ob_.hide_render = not on
                if not on: continue
                def at(s, base=base, P=P, Pi=Pi, body=body):
                    _, o, a = q.off(s if q.cloud and s < q.cloud.end else max(s, q.click - q.dur)); X = Matrix.Translation(Vector(o) / 1000 + q.c) @ Matrix.Rotation(math.radians(q.spin[1]) * a, 4, Vector(q.spin[0]).normalized()) @ Matrix.Translation(-q.c)
                    if q.turns:
                        r = q.turns * 360 * (np.linalg.norm(o) / 60 if np.linalg.norm(o) < 60 else 1.0); c = (P @ base).to_translation() if not ob_.data else q.oc.setdefault(ob_.name, centre(ob_, P @ base)); X = X @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(r), 4, Vector(q.dir)) @ Matrix.Translation(-c)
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
        k = 1 - 0.40 * soft((t - 0.5) / 2.2) * (1 - soft((t - B2 - 9.9) / 1.4)); dim(k)
        x = dart_looks(t, ob, rest, glass)
        e = soft((t - 0.6) / 2.0) * (1 - soft((t - B2 - 0.2) / 2.0)); c = D_at(t) @ Vector((0.08, 0, 0)); rim.location = c + Vector((-0.10, 0.42, 0.34)); E.look_at(rim, c); rim.data.energy = 15.0 * SZ ** 2 * e + 1e-4; key.location = c + Vector((-0.34, -0.50, 0.44)); E.look_at(key, c); key.data.energy = 5.5 * SZ ** 2 * e + 1e-4; e = soft((t - B2 + 0.5) / 2.0) * (1 - soft((t - B3 + 0.2) / 1.6)); c = Vector((-0.66, 0, 0.62)); rim2.location = c + Vector((-0.35, 0.9, 0.75)); E.look_at(rim2, c); rim2.data.energy = 26.0 * SZ ** 2 * e + 1e-4
        if hasattr(S, "aura"): S.aura(t, dim, ob, rim, key)                           # film_rise.py: dark before the first click, only edges of light
        ar.hide_render = x < 0.02
        if x >= 0.02:
            def up_at(q): p = D_at(q) @ Vector((0.1415, 0, 0.0045)); return Matrix.Translation(p) @ Matrix.Diagonal((x, x, x, 1))
            place(ar, i, t, up_at); ar.scale = (x, x, x)            # keyed() sets only place and turn: without this the arrow pops in and out
        fr.glint = None; best = 0.0
        for q in IT + MORE_:
            s = shine(t, q)
            if s > best: best = s; w_ = (L_at(t) @ q.c if q.items and q.items[0][0].name.startswith("base") else D_at(t) @ (q.c + (Vector(RIDE[q.ride](t)) / 1000 if q.ride else Vector()))); fr.glint = w_
        if fr.glint is not None: v = (Vector(camera_at(t)[:3]) - fr.glint); flash.location = fr.glint + v.normalized() * min(0.055, v.length * 0.1) + Vector((0.01, 0, 0.022)); fl_.energy = 0.10 * SZ ** 2 * best * (1 if t < B2 else 1.7)     # close to the part and weak: a glint there, not light on the whole machine
        else: fl_.energy = 0.0
        for o in (rim, rim2, key, flash): o.hide_render = o.data.energy < 0.002                   # a lamp that is off costs no time
    Dart_ = Part("dart", [], DART_IN, [(1, 0, 0)], big=True); Dart_.items, Dart_.c = [], Vector((0.02, 0, 0.0)); MORE_ = [Dart_] + more_clicks()
    for q, c in zip(MORE_[1:], ((110, 0, 70), (150, 0, 12), (50, 20, 11))): q.items, q.c = [], Vector(c) / 1000
    for q in IT: q.oc, q.done = {}, {}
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
        if not ar.hide_render: p = D_at(t) @ Vector((0.1415, 0, 0.0045)); out["arrow0"], out["arrow1"] = tuple(world(p)), tuple(world(p + Vector((0, 0, 0.056))))
        if fr.glint is not None: out["glint"] = tuple(world(fr.glint))
        return out
    fr.marks = marks; fr.IT, fr.PD, fr.PL, fr.seat = IT, PD, PL, seat; return fr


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


SHELL = ("d:frame", "d:tail_plate", "d:cover_top", "d:cover_belly", "d:hatch", "d:nose", "d:cap_L", "d:cap_R", "d:righting_leg", "d:drill_leg_L", "d:drill_leg_R", "d:drill_leg_L_auger", "d:drill_leg_R_auger", "d:leg_carrier")
SOFT_ = ("d:nose", "d:drill_leg_L_auger", "d:drill_leg_R_auger")      # orange: keeps a little of its colour as glass
def fade(t, a, b, w=0.35): return soft((t - a) / w) * (1 - soft((t - b) / w))
DEEP = 0.62                                                          # the lamps on the machine are strong and bleach its colours; this much darker, blue is blue and orange is orange
def deep(t):
    """how much darker than its real colour the machine is painted: the same all through bu1b and bu2b (never with the labels: that looked as if the light was pumping), slowly back to nothing while the eye goes far away in bu3b"""
    return DEEP * (1 - soft((t - B3 - 0.6) / 2.6))


BLACK = ("d:frame", "d:tail_plate", "d:cap_L", "d:cap_R", "d:righting_leg", "d:drill_leg_L", "d:drill_leg_R", "d:leg_carrier")


def dart_looks(t, ob, rest, glass):
    """the colours stay the same all the time; the frame turns to glass where it would hide a part; at the end only the orientation sensor glows"""
    X = fade(t, SPIN[0] + 0.1, SPIN[1] - 0.35, 0.5); G2 = fade(t, 4.05, 7.0); G5 = fade(t, 17.55, 20.75); G1 = fade(t, 1.5, 7.0); dull = deep(t)
    for n, v in ob.items():
        gh = max((0.80 if n in SOFT_ else 0.97) * X if n in SHELL else 0.0, max(0.72 * G1 + 0.20 * G2, 0.75 * G5) if n == "d:frame" else 0.0)
        du = -2.0 if n in ("d:cell_1", "d:cell_2") else dull / 3 if n in BLACK else dull      # black parts would not be readable any more; black cells in a black frame: lighter
        for o in v: look_of(o, ghost=gh, dull=du, glow=3.0 * X if n == "d:bno085" else 0.0)
    for o in rest: look_of(o, ghost=0.0, dull=dull, glow=0.0)
    glass(max(X, G1, G2, G5) > 0)
    return X


def arrow(parent):
    """points up from the orientation sensor, whatever the dart does (mm, foot at 0)"""
    n = 40; a = np.linspace(0, 2 * math.pi, n, endpoint=False); ring = lambda r_, z: np.c_[r_ * np.cos(a), r_ * np.sin(a), np.full(n, z)]; P_ = [ring(0.01, 0), ring(1.3, 0), ring(1.3, 40), ring(5.0, 40), ring(0.01, 56)]; v = np.vstack(P_) * 0.001; i = np.arange(n); j = (i + 1) % n; f = np.vstack([np.c_[i + k * n, j + k * n, j + (k + 1) * n, i + (k + 1) * n] for k in range(4)])
    m = bpy.data.materials.new("up_arrow"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0.0, 0.42, 1.0, 1); e.inputs[1].default_value = 2.0; nt.links.new(e.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0]); o = D.obj("up_arrow", D.mesh("up_arrow", v, f, m, smooth=40), "DART", parent); o.visible_shadow = False; return o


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


@shot("bu1b_dart", spp=8, noise=0.1)
def bu1b_dart(o): return take(B1)


# these two belong to BASE (film_base.py): only a stand-in until his are there
if "bu2b_launcher" not in film.SHOTS:
    @shot("bu2b_launcher", spp=8, noise=0.1)
    def bu2b_launcher(o): return take(B2)
if "bu3b_drop" not in film.SHOTS:
    @shot("bu3b_drop", spp=10, noise=0.1)
    def bu3b_drop(o): return take(B3)
