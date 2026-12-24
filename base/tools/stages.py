"""Build the test stages (base/stages/*): prints, real slices, pictures and the build sheets.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.stages 0 [1 2 ...]
"""
from __future__ import annotations

import subprocess
import json
import math
import os
import sys
import tempfile

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf, fits                 # noqa: E402
from tools import stage_kit as K                   # noqa: E402

STAGES = K.STAGES


def dirs(name):
    d = os.path.join(STAGES, name)
    os.makedirs(os.path.join(d, "img"), exist_ok=True)
    return d


def hm(h):
    """Hours as plain words, rounded up to 5 minutes."""
    m = int(math.ceil(h * 60 / 5.0) * 5)
    return f"{m} min" if m < 60 else (f"{m // 60} h" + (f" {m % 60} min" if m % 60 else ""))


BURN = "**The iron burns:** hold only its handle, put it back in its stand each time, open a window."


WHICH = ("p", "The folder base/print_sets has the same launcher in the fewest files. **To build it, follow base/print_sets** (BOOK_1 first). This sheet is for testing one piece at a time, or for printing one part again.")


def _pics(img, plates, cap=None, per=2, width=174):
    """The plates' pictures, `per` in a row: the letters on them must be readable on paper."""
    return [("imgs", [(img(p.name + ".jpg"), (cap or {}).get(p.name, p.name)) for p in plates[i:i + per]], width * len(plates[i:i + per]) / per) for i in range(0, len(plates), per)]


# ------------------------------------------------------------------------------------------------ stage 0
def stage0():
    from tools import measure_card as MC
    d = dirs("0_measuring_card")
    MC.main(["--out", d])
    it = K.Item("measuring_card", MC.card_solid(), tf.I4)
    rep = K.print_checks(it)
    sl = K.slice_3mf(os.path.join(d, "measuring_card.3mf"), "PLA", "100 %")
    print(json.dumps(rep), json.dumps(sl))
    assert not rep["fails"] and sl["ok"], (rep, sl)
    img = lambda n: os.path.join(d, "img", n)
    K.sheet(os.path.join(d, "0_measuring_card.pdf"), "Stage 0: the measuring card", [
        ("p", "The gearbox of your wiper motor has never been measured, and two printed parts have to fit it exactly. This "
              "card does the measuring: you lay the open motor in it and take four photos. If the white wheel lifts out easily, a fifth. The round holes in the card are "
              "at known places, so all the sizes can be worked out from the photos. You do not have to measure anything."),
        ("h", "Print"),
        ("t", [["File", "Material", "Settings", "Time and weight"],
               ["measuring_card.3mf", "any PLA, one colour, best white or another light colour", "0.2 mm layers, no support, as it lies",
                f"about {hm(sl['time_h'])}, {sl['grams']:.0f} g"]], [42, 52, 48, 32]),
        ("p", "No time to print? measuring_card_paper.pdf has the same dots for a normal paper printer. Print it on A4 at "
              "100 percent (not \"fit to page\") and check the 100 mm line on it with a ruler."),
        ("h", "Get the motor ready"),
        ("n", ["Unplug the motor from everything.",
               "Take off the flat round steel cover, if it is still on. Keep it, and the small screws that held it, if you still have them.",
               "Wipe the grease off the top edge of the gearbox and off the top of the white wheel, so the edges can be seen. "
               "Leave the grease in the teeth.",
               "Lay the card on a table that has another colour than the card: a white card on a dark table, a dark card on "
               "white paper.",
               "Lay the motor in the big opening of the card, open side up, with the long round can pointing out through the "
               "open end. The motor must not cover the four big holes in the corners."]),
        ("h", "Take the photos"),
        ("p", "Normal camera (1x), no zoom, no flash, about 40 cm away. The whole card must be in every photo, sharp, with no "
              "bright reflections on the wheel. **Do not move the card or the motor between photos 1, 2 and 3.**"),
        ("imgs", [(img("photo_top.jpg"), "Photo 1: from straight above."), (img("photo_left.jpg"), "Photo 2: from the left, about half way down."),
                  (img("photo_front.jpg"), "Photo 3: from the front, about half way down.")], 174),
        ("n", ["From straight above.", "From the left side, leaning about half way down.", "From the front (the closed end of the card), about half way down.",
               "Now lay the steel cover (inside facing up) and its screws, if there are any, in the opening. One photo from straight above.",
               "Hold the white wheel with two fingers and try to lift it straight up, turning it a little. If it comes out "
               "easily, lay it upside down in the opening and take one photo from straight above, then put it back. If it "
               "does not come out easily, leave it in."]),
        ("p", "The pictures above are drawn by a computer to show the idea. Your motor will look a bit different."),
        ("h", "Send back"),
        ("b", ["The photos (as they come from the phone, not screenshots), in the chat.",
               "Did the wheel lift out easily: yes or no.",
               "Is the top of the white wheel flat, or does its middle or its edge stand up? Does a second pin stick up from it, and is that firm or loose?",
               "**The screws of the steel cover:** do you still have them? How many, and how long is the thread?",
               "**The two or three holes round the gearbox's edge:** hold one of your M3 x 8 screws to them. Does it screw in, drop through, or not go in? And how thick is the metal there? "
               "(Without the old screws the new cover is held by three of your M3 x 8, from above or from below. The answer decides which.)",
               "If you have a caliper: lay a ruler across the open gearbox and measure from the ruler's lower edge down to the flat top of the white wheel, "
               "and to its middle if that stands up. The photos give the same depths; two ways are better than one."]),
        ("p", "Then the cover and the disc that touch your motor are made to fit. The motor stays unplugged until the sheet of stage 2 (base/stages/2_motor/2_motor.pdf) says so."),
    ])
    return rep, sl


# ------------------------------------------------------------------------------------------------ stage 2: the motor
def _P():
    from tools.params import load_params
    return load_params()


BRIDGES = {      # parts with short bridges the slicer remarks on, looked at layer by layer (floating islands are checked for every part)
    "launch_carriage": "the upper edge strip spans 13 mm from bar to bar of the lattice, nothing runs on that side",
    "runner": "the same strip as on the sled",
    "winch_frame": "flat ceilings 9 and 13 mm wide over the bearing holes, held on both sides and 0.8 above the round part: a little sag touches nothing",
    "frame_deck_1": "the ceiling of the tunnel for the foot, 22 mm from wall to wall, 0.5 above the foot's tab: a normal sag of 0.3 touches nothing",
    "frame_deck_2": "the same tunnel as on the big tile",
}
SHORT = ("Floating bridge anchors", "Long bridging extrusions")
OTHER = {("frame_deck_2", "Collapsing overhang"): "the tunnel for the foot again, same shape as on the big tile (layer check 24 Dec: only its ceiling and the 3 mm relief in front, a bridge held on both walls)"}


def _build(d, plates, prefix=""):
    """Check every part, write, slice and picture every plate. Returns {plate name: dict(slice, numbers, plate)}."""
    out = {}
    for pl in plates:
        for it in pl.items:
            r = K.print_checks(it)
            print(f"  {pl.name:28s} {it.name:22s} x{it.qty} {r['size']} overhang {r['overhang_layer_mm2']} islands {len(r['islands'])} {r['fails']}")
            assert not r["fails"], (it.name, r["fails"])
        fn = K.write_plate(pl, d)
        sup, brim = any(i.support for i in pl.items), any(i.brim for i in pl.items)
        sl = K.slice_3mf(fn, pl.material, pl.infill, supports=sup, brim=brim)
        assert sl["ok"] and not sl["warnings"], (pl.name, sl)
        for nm, rs in sl["remarks"].items():                # the slicer's remarks: each kind is only accepted with a reason
            nm = pl.items[0].name if len(pl.items) == 1 and pl.items[0].qty == 1 else nm  # one part alone: the slicer uses the file's name (from the slice cache, maybe another file's)
            for r in rs:
                ok = (r in ("Low bed adhesion", "Thin fragile part") and brim) or (r in SHORT and nm in BRIDGES) or (nm, r) in OTHER
                print(f"    slicer about {nm}: {r}" + (" (accepted: " + (BRIDGES[nm] if r in SHORT else OTHER.get((nm, r), "brim")) + ")" if ok else ""))
                assert ok, (pl.name, nm, r)
        num = K.plate_picture(pl, os.path.join(d, "img", pl.name + ".jpg"))
        out[pl.name] = dict(slice=sl, numbers=num, plate=pl, support=sup, brim=brim)
        print(f"  {pl.name}: {sl['time_h']} h, {sl['grams']} g, supports {sup}")
    return out


def _low(res):
    """Lighter print of the plates that carry little: sliced for real with the infill, pattern and walls of physics/holds.py (its rows
    prove the strength). NOT USED since D69b: a finite element sum gave a light deck tile only a factor of 1.1 to 1.3. Returns {plate: dict(time_h, grams, walls, infill, pattern, only, sf)} and remembers it in res[plate]["low"]."""
    from physics import holds
    sf = {}
    for q in holds.rows(_P(), **holds.inputs()):
        for k in (q["plate"] or "").split("/"):
            sf[k] = min(sf.get(k, 99.0), q["sf_low"] or 99.0)
    out = {}
    for name, r in res.items():
        k = holds.LOW.get(name.split("_")[0])
        if not k:
            continue
        pl, d = r["plate"], tempfile.mkdtemp()
        light = [i for i in pl.items if i.name in k["parts"]]
        kw = dict(brim=r["brim"], supports=r["support"])
        if len(light) == len(pl.items):
            a, b = r["slice"], K.slice_3mf(K.write_plate(pl, d), pl.material, holds.LOW_INFILL, walls=k["walls"], pattern=holds.LOW_PATTERN, **kw)
            t, g = b["time_h"], b["grams"]
        else:                                             # only some parts of the plate: what they save alone
            one = K.write_plate(K.Plate(name + "_part", pl.material, light), d)
            a, b = K.slice_3mf(one, pl.material, pl.infill), K.slice_3mf(one, pl.material, holds.LOW_INFILL, walls=k["walls"], pattern=holds.LOW_PATTERN)
            t, g = r["slice"]["time_h"] - a["time_h"] + b["time_h"], r["slice"]["grams"] - a["grams"] + b["grams"]
        assert b["ok"] and not b["warnings"], (name, b)
        r["low"] = out[name] = dict(time_h=round(t, 2), grams=round(g, 1), walls=k["walls"], infill=holds.LOW_INFILL, pattern=holds.LOW_PATTERN,
                                    only=[i.name for i in light] if len(light) < len(pl.items) else None, sf=sf.get(name.split("_")[0]))
        print(f"  {name}: light print {t:.2f} h, {g:.0f} g, factor {sf.get(name.split('_')[0])}")
    return out


def _plate_rows(res, words, short=None):
    rows = [["File", "Material", "What is on it", "Settings", "Time, weight"]]
    for n, r in res.items():
        pl = r["plate"]
        what = "; ".join(f"{k} = {words[nm]}" + (f" (x{next(i.qty for i in pl.items if i.name == nm)})" if next(i.qty for i in pl.items if i.name == nm) > 1 else "")
                         for nm, k in r["numbers"].items())
        rows.append([n + ".3mf", pl.material, (short or {}).get(n, what),
                     f"0.2 mm, {pl.infill} infill, " + ("tree support" if r["support"] else "no support") + (", brim 5 mm" if r["brim"] else ""),
                     f"{hm(r['slice']['time_h'])}, {r['slice']['grams']:.0f} g"])
    return rows


# ------------------------------------------------------------------------------------------------ stage 1: the fit coupon
def stage1():
    from cad.parts import coupon_base as C
    from cad.parts import hardware as HW
    P = _P()
    d = dirs("1_fit_test")
    img = lambda n: os.path.join(d, "img", n)
    I = tf.I4
    it = lambda n, s, R=I, q=1, **kw: K.Item(n, s, R, q, **kw)
    plug, stub, holes, seats, insb = C.plug_solid(), C.stub_solid(), C.hole_bar_solid(), C.seats_solid(), C.insert_bar_solid()
    tot = HW.totals(P)
    block, strap, track, runner = C.screw_block_solid(), C.screw_strap_solid(), C.track_solid(P), C.runner_solid(P)
    plates = [
        K.Plate("1a_fit_test_PLA", "PLA", [it("holes", holes), it("seats", seats), it("plug", plug), it("stub", stub), it("block", block), it("strap", strap), it("insert_bar", insb), it("bearing_key", C.key_solid(), q=2, brim=True),
                                           it("track", track, C.R_TRACK), it("runner", runner, C.R_RUNNER, brim=True)]),
        K.Plate("1b_fit_test_PPACF", "PPA-CF", [it("seats", seats), it("plug", plug), it("stub", stub), it("bearing_key", C.key_solid(), q=2, brim=True), it("runner", runner, C.R_RUNNER, brim=True)]),
    ]
    res = _build(d, plates)
    words = dict(bearing_key="the small keys", holes="the bar with round and six sided holes", seats="the three thin rings", plug="the plug with a six sided end",
                 stub="the short plug with a rib", block="the block with a square lug", strap="the strap with a square hole", insert_bar="the small bar with three wide holes",
                 track="a short piece of the rail", runner="a short piece of the sled with teeth")
    # pictures: what goes into what
    from cad.lib import bearings as BR
    (ow, od), (iw, id_) = BR.CSK20_OSLOTS[0], BR.CSK20_ISLOTS[0]
    brg = prim.place(prim.tube(23.5, 10.0, 14.0) - prim.box(23.5 - od, 25, -ow / 2, ow / 2, -1, 15) - prim.box(5, 10 + id_, -iw / 2, iw / 2, -1, 15), tf.Rz(90))
    ms = [("holes", holes, "#c9ccd1"), ("plug", prim.place(plug, tf.mul(tf.T(0, 14.0, 52), tf.Rx(180))), "#d98a3a"),
          ("seats", seats.translate((150, 0, 0)), "#c9ccd1"), ("brg", brg.translate((150, 0, 26)), "#777c84"), ("key", prim.place(C.key_solid(), tf.Rz(90)).translate((98, 0, 0)), "#d01818"),
          ("stub", prim.place(stub, tf.mul(tf.T(150, 0, 82), tf.Rx(180))), "#d98a3a"),
          ("track", prim.place(track, tf.mul(tf.T(255, 0, 0), tf.T(0, 0, -20))), "#c9ccd1"),
          ("runner", prim.place(runner, tf.mul(tf.T(285, 0, 0), tf.T(0, 0, -20))), "#4c86c6")]
    vw = K.view(img("tests.jpg"), (140, 0, 10), 900, -62, 34, w=1500, h=820, fov=24)
    K.shots(ms, [vw])
    K.label_view(vw, [("1 and 2: plug in the holes", (260, 60), (0, 14, 45)), ("4 and 5: bearing, red key, rings", (800, 60), (150, 0, 60)),
                      ("8: sled in the rail", (1290, 60), (300, 0, 40))])
    _key_picture(img("key.jpg"))
    bl = [
        ("p", "This small print shows how exact your printer really prints, before the big parts are made. Every joint of the base is on it, most "
              "of them in three sizes: one dot is tight, two dots is what the base uses now, three dots is loose. You only push things "
              "together and write down which one feels right. The fit test belongs to both sets of files, base/print_sets and base/stages."),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
        ("p", "Print 1a now, with the PLA profile you want to use for the big parts. 1b is the same test for the black PPA-CF: print it before the first real "
              "PPA-CF part (dry the roll first, on the printer's own heatbed at 110 to 120 C for 12 hours under its cardboard box, turned over once with gloves; look first whether the spool can take that heat; never in the kitchen oven. Hardened nozzle, a thin coat of glue stick on the plate, door closed). The parts of 1a and 1b can be mixed: the "
              "machine has PPA-CF shafts in PLA holes."),
        *_pics(img, plates),
        ("h", "You need as well"),
        ("b", ["One of the two one-way bearings (the steel ring 47 mm wide, 20 mm hole).", "2 screws M3 x 8 and 1 brass insert M3.",
               "A short piece of 1.75 mm filament.", "Tools: soldering iron, the key or screwdriver for the M3 screws, a caliper or a ruler.", "Nothing else, no glue. Do not file anything: a tight fit is a result too."]),
        ("h", "Test"),
        ("img", img("tests.jpg"), 165),
        ("img", img("key.jpg"), 120, "Test 4: the same small key (red) for both kinds of bearing. Only the side that looks at the steel ring changes."),
        ("n", [
            "**Round holes.** Push the round part of the plug into the three round holes. It should turn easily with two fingers and wobble as little as possible.",
            "**Six sided holes.** The end of the plug should slide in by hand without force and turn the bar without much play.",
            "**Small holes.** A piece of 1.75 filament should go through by hand and not fall out by itself.",
            "**Bearing, outside.** First look: the steel ring should have a slot on its outside and one in its hole. If one of them is missing, stop and send a photo. "
            "Hold the wide nose of a small key to the outer slot. It goes in: use that side. It does not go in: turn the key round, the narrow nose fits. **Write down which one: wide or narrow.** "
            "Now lay a ring flat on the table, put the key into its pocket from inside, the right nose to the middle, and push the bearing in from above, its slot over the nose. It should go in by hand (the last bit a little harder, "
            "two small bumps press the key into the slot) and come out again by hand. The key sticks in its pocket: file its two broad sides, never a nose.",
            "**Bearing, inside.** Push the short plug with the rib into the bearing's hole. Then hold the ring and turn the plug: one way it turns, the other way it grips. The rib does not go in: scrape its two sides, never its top. "
            "It has to grip at once and hold as hard as you can twist it by hand.",
            "**Brass insert.** First measure one: how thick outside, how long. Then stand it, cold, on the three holes of the small bar. The right hole is the widest one it does NOT drop into. "
            "Melt it into that hole (soldering iron at about 220 °C, slowly, straight, level with the surface), let it cool and turn a screw in: the insert must not turn along or come up. " + BURN,
            "**Screws in plastic.** The two holes of the block are narrow on purpose: the screw cuts its own thread, like at most places of the base. Put the strap on, the square lug in the square hole, and "
            "drive in 2 screws M3 x 8, slowly, only until the head touches. The heads must disappear in the strap and the strap must sit tight. Take one screw out and put it in again three times: it must still hold.",
            "**Rail and sled.** Push the piece with the teeth through the piece of rail, teeth down. It must fall through by its own weight.",
            f"**Count your M3 x 8 screws and your inserts.** The base needs {tot['screws']} screws (3 more if the old screws of the motor's cover are gone), the dart 5. Inserts: {tot['inserts'] - HW.COUPON_INSERTS} stay in the finished base, {HW.COUPON_INSERTS} stays in this fit test, "
            f"and {sum(HW.TRY_INSERTS.values())} go into PLA parts that are only for trying. That is {tot['inserts_all_new']} in all, or only {tot['inserts']} when you pull those {sum(HW.TRY_INSERTS.values())} out again and use them in the black parts. The dart needs 7, and 6 for its fit test.",
        ]),
        ("h", "Write down and send"),
        ("t", [["Test", "one dot", "two dots", "three dots", "best one"],
               ["1  round holes", "", "", "", ""], ["2  six sided holes", "", "", "", ""], ["3  small holes for filament", "", "", "", ""],
               ["4  bearing in the rings", "", "", "", ""], ["6  brass insert, cold (the three holes: narrow, middle, wide)", "", "", "", ""]], [70, 26, 26, 26, 26]),
        ("t", [["Test", "Choose one, or fill in", "Your answer"],
               ["4  nose of the key that fits", "wide / narrow", ""], ["5  plug in the bearing", "fits / too tight / too loose", ""],
               ["6  the insert: thick, long", "mm thick, mm long", ""],
               ["7  square lug in the strap", "fits / too tight / too loose", ""], ["7  screw straight in plastic", "holds / slips / will not go in", ""],
               ["8  sled in the rail", "falls / slides / sticks", ""],
               ["9  M3 x 8 screws and inserts you have", "number of screws, number of inserts", ""]], [66, 60, 48]),
        ("p", "**Passed** when two dots is right everywhere, or when one dot also works. Then print the next stage. If another size is better, one table is changed and "
              "all parts are made again with it, so please do not print the big parts before that."),
    ]
    K.sheet(os.path.join(d, "1_fit_test.pdf"), "Stage 1: the fit test", bl)
    return res


def _key_picture(fn):
    """The loose key in front of the two kinds of bearing."""
    from cad.parts import launch_d54 as D
    from cad.lib import bearings as BR
    ms, P = [], _P()
    for x, slot in ((0.0, 1), (62.0, 0)):
        k = BR.csk20_key(slot == 0).translate((11.0, 0, 0.2))
        ms += [(f"ring_{slot}", prim.place(D.sprag_solid(P, slot), tf.mul(tf.T(x, 0, 0), tf.Rz(-90))), "#9aa0a8"), (f"key_{slot}", prim.place(k, tf.mul(tf.T(x, 0, 0), tf.Rz(-90))), "#d01818")]
    vw = K.view(fn, (31, -9, 5), 300, -90, 52, w=1500, h=640, fov=15.5)
    K.shots(ms, [vw])
    K.label_view(vw, [("wide slot: wide nose", (300, 44), (0, -21, 14)), ("narrow slot: narrow nose", (1170, 44), (62, -21, 14))], size=50)


def _tape_picture(fn):
    """The axle's rib in the slot of the bearing's inner ring, cut through, seen from the crank (from the left): which side stays bare."""
    from cad.parts import launch_d54 as D
    from cad.lib import bearings as BR
    P = _P()
    (w, d), a = BR.CSK20_ISLOTS[0], BR.RIB_W / 2
    ring = prim.tube(15.0, 10.0, 6.0) - prim.box(5.0, 10.0 + d, -w / 2, w / 2, -1, 7)
    M = tf.mul(tf.Ry(-D.pitch(P)), tf.Rx(-90))                                      # local z = rail y, the rib along the rail to the front
    stub = D.gear_stub_solid(P) ^ prim.box(-9.86, 12.0, -9.86, 9.86, -1.0, 5.0)
    play = (w - BR.RIB_W) / 2 / 10.5
    ring = prim.place(ring, tf.Rz(math.degrees(play)))                              # the springs turn the ring until its upper side touches the rib (local +y is down)
    assert (ring.rotate((0, 0, 0.6)) ^ stub).volume() > 1e-3
    tape = prim.box(9.5, 11.2, a, a + 0.42, -1.0, 6.4)
    ms = [("ring", prim.place(ring.translate((0, 0, -0.5)), M), "#9aa0a8"), ("stub", prim.place(stub.translate((0, 0, 0.6)), M), "#4a5058"), ("tape", prim.place(tape, M), "#ff7a00")]
    pt = lambda x, y: tuple(float(q) for q in tf.apply(M, np.array([[x, y, 6.0]]))[0])
    vw = K.view(fn, (6.0, 0, 3.5), 300, 90, 0, w=1200, h=760, fov=5.2)
    K.shots(ms, [vw])
    K.label_view(vw, [("bare: the steel presses here", (330, 50), pt(10.8, -a)), ("tape here, underneath", (250, 700), pt(10.4, a + 0.2)), ("this way is the FRONT", (190, 330), pt(14.6, 0.0)), ("axle", (1050, 120), pt(-1.0, -3.0)), ("ring of the bearing", (1040, 660), pt(-11.0, -6.0))])


def stage2():
    from cad.parts import motor as MO, rig as RG, drum as DR, hardware as HW
    P = _P()
    MO.must_fit(P)
    d = dirs("2_motor")
    img = lambda n: os.path.join(d, "img", n)
    parts = {p.name: p for p in MO.parts(P)}
    it = lambda n, q=1, **kw: K.Item(n, parts[n].solid, parts[n].print_tf, q, **kw)
    I = tf.I4
    plates = [
        K.Plate("2a_shaft_and_arm", "PLA", [it("motor_shaft"), it("motor_puck"), it("motor_pinion"), K.Item("test_arm", RG.arm_solid(), I),
                                            K.Item("drill_guide", RG.drill_guide(), I), K.Item("ring_04", RG.shim(0.4), I),
                                            K.Item("ring_08", RG.shim(0.8), I)]),
        K.Plate("2b_motor_plate", "PLA", [it("motor_plate")]),
        K.Plate("2c_check_sheet", "PLA", [K.Item("check_sheet", RG.check_sheet(P), I)]),
        K.Plate("2d_cover_and_disc", "PLA", [it("motor_cover"), it("motor_disc")]),
        K.Plate("2e_final_set", "PPA-CF", [it("motor_cover"), it("motor_disc"), it("motor_puck"), it("motor_shaft"), it("motor_pinion")]),
    ]
    res = _build(d, plates)
    _stage2_pictures(P, parts, img)
    words = dict(motor_shaft="the shaft with the flat round foot", motor_puck="the loose ring between disc and shaft",
                 motor_pinion="the small gear", test_arm="the test arm", drill_guide="the drill guide", ring_04="thin ring 0.4 mm",
                 ring_08="thin ring 0.8 mm", motor_plate="the motor plate", check_sheet="the check sheet",
                 motor_cover="the new cover", motor_disc="the drive disc")
    measured = bool(P.MOTOR.get("measured"))
    crank = bool(P.MOTOR.get("crank"))
    note = "Print 2a and 2b when stage 1 has passed (they use its gaps); they do not depend on the photos of stage 0. " + (
        "" if measured else "**2c, 2d and 2e are still drawn from guesses: wait with them until the photos have been worked in.**")
    old_n = HW.TRY_INSERTS[2]
    ear = {"own": "put the old cover screws back",
           "m3": "put M3 x 8 screws through its ears into the threads of the gearbox",
           "from below": "hold it down and put M3 x 8 screws from below through the gearbox's ears into the plastic"}[P.MOTOR["ears_fixed"]]
    bl = [
        WHICH,
        ("p", "This stage joins your wiper motor to the printed parts through the white wheel, and measures how strong the motor is. "
              "No springs and no launcher yet. The printed cover takes the place of the steel cover. Under it a disc sits on the white "
              "wheel and turns with it; a loose ring passes the turning on to the shaft, so nothing jams when the wheel does not sit "
              "exactly in the middle."),
        ("img", img("explode.jpg"), 128, "All the parts in the order they go on. The numbers are used in the steps; the letters below only show where each part lies on its plate."),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
    ]
    bl.append(("p", note))
    bl += [
        ("p", "Print 2a to 2d in PLA first. If everything fits and the test is passed, print 2e (the same parts in PPA-CF) and swap them in. "
              f"2e: dry the roll first, on the printer's own heatbed at 110 to 120 C for 12 hours under its cardboard box, turned over once with gloves; look first whether the spool can take that heat; never in the kitchen oven. A thin coat of glue stick on the plate. Take the {old_n} brass inserts out of the PLA cover for it: a screw half way in, the hot iron on the brass, pull the screw with pliers."),
        *_pics(img, plates, per=3),
        ("h", "You need as well"),
        ("b", ["3 screws M3 x 8 (4 more if the disc is screwed on as well) and 3 brass inserts M3.",
               "The small screws that held the steel cover." if P.MOTOR["ears_fixed"] == "own" else f"{len(P.MOTOR['ears'])} more screws M3 x 8 for the cover.",
               "Pieces of plain PLA filament (1.75 mm), cut 40 mm long.",
               "A wooden board about 40 x 20 cm (a shelf, a chopping board) and 4 wood screws 3 mm thick; or two screw clamps that hold the foot of the plate on the edge of a table.",
               "A kitchen scale, some books, sticky tape, the 12 V battery and its wire with the 20 A fuse, vaseline or the old grease.",
               "Tools: soldering iron, the key or screwdriver for the M3 screws, a screwdriver for the wood screws, side cutters; perhaps a drill with a 2.5 mm bit, and then safety glasses."]),
        ("box", "**Safety.** This motor does not stop for a finger. While the battery is connected nobody touches the shaft, the arm or the "
                "wheel, sleeves and hair tied back. Connect the battery last and take it off before you touch anything. Always through the fuse."
                " **How to join the wires:** battery out. Twist 2 cm of bare wire of the battery wire (the one with the 20 A fuse) and of the motor together, tape round each joint by itself, and over every bare end that stays free. No thin clip leads: this motor can take over 10 A, they get hot. The yellow battery plug is the switch: battery out before any hand goes near. One person holds it and does nothing else."),
        ("h", "Put it together"),
        ("n", [
            "**Check sheet first.** Lay the thin sheet on the open gearbox, the word UP on top, its small notch at the long can. All screw "
            f"holes must line up. Look from straight above: the white wheel shows in the big hole with the same narrow gap all round (about {RG.sheet_hole_r(P) - P.MOTOR['wheel_d'] / 2:.0f} mm). If not, stop and send a photo from straight above.",
            "Melt the 3 inserts into the front face of the new cover (1), the face without the big round hollow. Iron at about 220 °C for PLA, 280 °C for PPA-CF. They sit flush with the face. " + BURN,
            "Grease the teeth of the white wheel and the worm again.",
            "Put the drive disc (2) on the white wheel. The pin in the middle of the wheel goes into the middle hole" +
            (", the second pin of the wheel goes into the slot beside it. The disc must lie flat on the wheel." if crank else ". The disc must lie flat on the wheel."),
            ("If the second pin is loose, or if you want to be sure: " if crank else "The wheel has no second pin, so the disc is screwed on: ") +
            f"**safety glasses on**, push the drill guide into one of the four screw holes of the disc and drill with a 2.5 mm drill through it into the white wheel. Tape round the drill {RG.drill_mark(P):.0f} mm from its tip: stop when the tape "
            "touches the guide, the hole in the wheel is then 6 mm deep. Screw in an M3 x 8. Do the other three the same way. Clean out all the chips.",
            "Lay the loose ring (3) on the disc: the two blocks of the disc go into its two slots. Then the shaft (4), its two slots over the "
            "two blocks of the ring. A little vaseline on all the faces that slide.",
            f"Slide the new cover over the shaft down onto the gearbox. It must lie on the gearbox's edge all round without being pressed. If it stands off, something under it is too high: stop and send a photo. Then {ear}, a little at a time, all round. The holes are deep, no finger gets in there: stick each screw on the tool with a dab of vaseline.",
            "You cannot turn the shaft by hand now: the motor's gearbox holds it, and that is right. But it must still wobble a little, and move up and down when you pull and push it: between 0.3 and 1 mm. More: take the cover off and put "
            "a thin ring on the shaft (0.4 or 0.8 mm). Nothing moves: do not switch on, loosen the screws and write it down, the cover then has to be thicker.",
            "Red and black wire, a green one taped off. Hands away, battery on for ONE second: the shaft turns evenly. It stops or grinds: battery off, cover off, look.",
            "**Vaseline on the shaft and into the round hole of the motor plate:** dry, this hole gets hot when the winch pulls. Slide the motor plate (5) over the shaft onto the cover, flat side to the cover, foot down. Look at the end of the shaft: the long can must point to the RIGHT. (The screws also fit turned by a third, that is wrong.) 3 screws M3 x 8. (A plate from the older file has 6 holes: it is just as good, use every second one.)",
            "Screw the foot of the plate onto the board with the 4 wood screws, about in the middle of the board.",
        ]),
        ("img", img("section.jpg"), 96, "Cut through the middle: the wheel (white) turns the disc (blue), the ring (yellow) and the shaft (dark)."),
        ("h", "Test 1: does it turn"),
        ("n", ["Nothing on the shaft yet. Hands away. Connect the battery for five seconds.",
               "The shaft turns evenly, no clicking, no scraping, and the cover does not get warm. Swap the two wires: it turns the other way.",
               "Put a piece of tape on the shaft as a flag and count the turns in 30 seconds."]),
        ("h", "Test 2: how strong is it"),
        ("img", img("test.jpg"), 96, "The arm is level when it touches the scale."),
        ("n", ["Test 1 showed which way the shaft turns with which wires. Choose the wires so that the arm will turn DOWN onto the scale "
               "on the side shown in the picture (on the other side is the thick pin of the plate).",
               "Battery off. Hold the arm so that it points to the scale's side, a little above level, and slide it onto the shaft. Its round part has holes all round at three heights: turn it a little to and fro until you can look "
               "straight through at each height (that happens every 30 degrees). Push THREE pieces of filament through, one at each height.",
               "Build up books and the kitchen scale on the board until the scale is just under the end of the arm. A few centimetres above or below "
               "level make no difference.",
               "Set the scale to zero. Hands away. Connect the battery for ONE to TWO seconds, read the scale, disconnect. The motor stops "
               "against the scale; more than two seconds makes it hot.",
               "Do this three times with a minute between. Write down the highest number each time."]),
        ("t", [["The scale shows", "What it means"],
               ["2.2 kg or more, or the three pieces of filament snap", "Strong enough for three springs with plenty to spare."],
               ["1.5 to 2.2 kg", "Good for two springs. For three, the small gear has to be changed first (send the number)."],
               ["less than 1.5 kg", "Send the number. The small gear gets fewer teeth: slower, but stronger."]], [70, 104]),
        ("p", "The filament is the fuse of the whole machine: if something jams, it snaps before a gear or the motor breaks. Push the old pieces "
              "out with a new one. In normal use there are two pieces, not three, and always plain PLA."),
        ("h", "Test 3: does it hold"),
        ("p", "With the battery off, press on the end of the arm by hand. It must not turn, only move a few millimetres. That is the worm in the motor "
              "holding. The whole machine relies on this."),
        ("h", "Before the motor goes into the launcher"),
        ("p", "The electronics are tested with the bare motor on this board, never for the first time in the launcher. Put the program on the small computer board (`firmware/base/README.md`, A to C), wire it on the table (`docs/build/ELECTRONICS_BUILD.pdf`, B1 to B12), then `firmware/base/BENCH_TEST.md` part 1 and `firmware/base/CALIBRATION.md`, sections 1 and 2. No springs before that."),
        ("h", "Send back"),
        ("b", ["The three numbers from the scale, and whether filament snapped.",
               "Turns in 30 seconds, both directions.",
               "How far the end of the arm moves by hand with the battery off.",
               "Which joints were too tight or too loose, and a photo of it all."]),
    ]
    K.sheet(os.path.join(d, "2_motor.pdf"), "Stage 2: the motor", bl)
    return res


def _stage2_pictures(P, parts, img):
    from cad.parts import motor as MO, rig as RG
    m = MO.cfg(P)
    MM = MO.M_motor(P)
    js = {j.name: j for j in MO.joints(P)}
    v = MO.kin(P, {"wiper_deg": 0.0})
    W = {}
    for n, p in parts.items():
        M = p.place if p.joint is None else js[p.joint].local(v[p.joint]) @ p.place
        W[n] = prim.place(p.solid, M)
    iv = tf.inv(MM)
    A = {n: prim.place(s, iv) for n, s in W.items()}            # gearbox lying open side up
    col = {n: p.color for n, p in parts.items()}
    up = dict(motor_gearbox=0, motor_wheel_pin=0, motor_white_wheel=0, motor_disc=20, motor_puck=40, motor_shaft=60, motor_cover=105, motor_plate=150)
    ms = [(n, A[n].translate((0, 0, z)), col[n]) for n, z in up.items()]
    vw = K.view(img("explode.jpg"), (-10, 0, 82), 800, 62, 16, w=1000, h=1150, fov=25)
    K.shots(ms, [vw])
    zz = lambda n, k=0.5: (lambda b: b[0][2] * (1 - k) + b[1][2] * k)(prim.bbox(A[n])) + up[n]
    q = lambda r, a, z: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
    pc = prim.bbox(A["motor_plate"])
    K.label_view(vw, [("5  motor plate", (840, 330), q(36, 90, up["motor_plate"] + m["z_front"] + 4)),
                      ("1  new cover", (840, 520), q(37, 100, up["motor_cover"] + 12)), ("4  shaft", (840, 640), q(10, 100, up["motor_shaft"] + 30)),
                      ("3  loose ring", (840, 760), q(23, 110, up["motor_puck"] + 5)), ("2  drive disc", (840, 850), q(23, 110, up["motor_disc"] - 2)),
                      ("white wheel", (840, 950), q(9, 60, m["z_wheel"])), ("open gearbox", (840, 1040), q(34, 100, -14))])
    cut = [(n, s, col[n]) for n, s in A.items() if n not in ("motor_pinion", "motor_shear_pins", "motor_disc_screws")]
    vw = K.view(img("section.jpg"), (0, 0, 16), 300, -90, 4, w=1200, h=760, fov=25, clip=(0, 1, 0, 0.0))
    K.shots(cut, [vw])
    K.label_view(vw, [("shaft", (820, 90), (6, 0, 45)), ("motor plate", (1080, 170), (45, 0, m["z_front"] + 4)), ("new cover", (1080, 330), (33, 0, 10)),
                      ("loose ring", (1080, 420), (22, 0, m["z_puck"] + 3)), ("drive disc", (1080, 510), (20, 0, m["z_disc"] - 3)),
                      ("white wheel", (1080, 600), (22, 0, m["z_wheel"] - 6)), ("gearbox", (1080, 690), (28, 0, -21.5))])
    # the strength test: arm level to the +x side, a scale on books on a board
    dz = float(P.LAYOUT["deck_top_z"])
    th = -v["motor_pinion"]
    arm = prim.place(RG.arm_solid(), tf.mul(tf.T(m["xp"], 0, m["zp"]), tf.Rx(-90)))
    zc = m["zp"] - 12.0
    ms = [(n, W[n], col[n]) for n in ("motor_gearbox", "motor_cover", "motor_plate", "motor_shaft")]
    ms += [("arm", arm, "#d97a00"), ("board", prim.box(-190, 190, -110, 110, dz - 18, dz), "#d8b98a"),
           ("b1", prim.box(30, 160, -30, 100, dz, dz + 28), "#7f98b5"), ("b2", prim.box(38, 156, -25, 92, dz + 28, zc - 26), "#b57f7f"),
           ("scale", prim.box(32, 152, -28, 72, zc - 26, zc - 4), "#e8e8e8"), ("pan", prim.box(40, 144, -10, 64, zc - 4, zc), "#c4c8cc")]
    K.shots(ms, [K.view(img("test.jpg"), (0, 0, m["zp"] - 40), 1050, 62, 18, w=1300, h=900, fov=25)])


# ------------------------------------------------------------------------------------------------ stage 3: the winch by hand
_ASM = {}


def asm(P):
    from tools.assembly import Assembly
    if "a" not in _ASM:
        _ASM["a"] = Assembly.load(P)
    return _ASM["a"]


def placed(P, names, S=None, W=None):
    """{part: solid} as in the machine (or in the frame whose placement in the world is W, e.g. the rail's)."""
    import fnmatch
    a = asm(P)
    w = a.world(S or {})
    iv = tf.I4 if W is None else tf.inv(W)
    return {n: prim.place(p.solid, tf.mul(iv, w[n])) for n, p in a.parts.items() if any(fnmatch.fnmatch(n, k) for k in names)}


def stage3():
    from cad.parts import winch as W, launch_d54 as D, hardware as HW
    P = _P()
    d = dirs("3_winch_by_hand")
    img = lambda n: os.path.join(d, "img", n)
    parts = asm(P).parts
    it = lambda n, q=1, **kw: K.Item(n, parts[n].solid, parts[n].print_tf, q, **kw)
    core = lambda: [it("winch_shaft", brim=True), it("winch_collar"), it("winch_drum"), it("winch_bushing")]
    plates = [
        K.Plate("3a_frame_and_crank", "PLA", [it("winch_frame"), K.Item("hand_crank", D.crank_solid(P), tf.I4)]),
        K.Plate("3b_winch_try", "PLA", core()),
        K.Plate("3c_soft_fingers", "TPU", [K.Item("soft_finger", parts["winch_finger_drum"].solid, parts["winch_finger_drum"].print_tf, 2, model=("winch_finger_drum", "winch_finger_collar"))]),
        K.Plate("3d_winch_final", "PPA-CF", core() + [it("winch_gear")]),
    ]
    res = _build(d, plates)
    words = dict(winch_frame="the frame with three walls", hand_crank="the hand crank", winch_shaft="the shaft with the coarse screw",
                 winch_collar="the collar with six teeth", winch_drum="the drum", winch_bushing="the round bearing plate",
                 soft_finger="the soft rubbing fingers", winch_gear="the winch gear (for stage 5)")
    _stage3_pictures(P, img)
    y = W.N(P)["y"]
    free = 360.0 * W.TRAVEL / W.LEAD
    most = math.ceil(10.0 * (free + 2.0 * W.DOG_DEG) / 360.0) / 10.0          # the teeth meet tip on tip: they first have to slide past each other
    grams = P.D51["reel"]["peel_n"] / 9.81 * 1000.0 * P.D51["reel"]["spool_r_full"] / 21.0      # 1 m of line on the drum: it leaves at r 21
    bl = [
        WHICH,
        ("p", "The winch pulls the line in and also has to let it go in an instant when the dart flies. A collar on a coarse screw does both: turn the "
              "shaft one way and the collar walks into the drum's six teeth and takes it along, turn it the other way and the collar walks out again "
              "and the drum spins freely. This stage shows by hand that it works, without motor and without springs."),
        ("img", img("explode.jpg"), 114, "All the parts in the order they go together. The numbers are used in the steps; the letters below only show where each part "
                                        "lies on its plate."),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
        ("p", "Print 3a, 3b and 3c first and do all the tests with them. 3a and 3c are final parts. When everything works, print 3d (the same parts in PPA-CF, dry "
              "the filament first) and do tests 1 and 2 once more with them: these are the ones that stay in the machine."),
        *_pics(img, plates),
        ("h", "You need as well"),
        ("b", ["3 screws M3 x 8. No brass insert.",
               "The line of the dart (braided, about 1 mm thick): 9 m, the length it has later in the machine (6 m do for these tests).",
               "A piece of board about 18 mm thick, 12 cm wide or wider, 30 cm or longer, and 2 wood screws 3 mm thick and 20 to 30 mm long (or strong string through the two holes, tied round the board).",
               "A kitchen scale and two small bags with rice or coins, one weighing 30 g and one 120 g.",
               "A full 2 litre bottle, a thick glove, vaseline, sticky tape, some heavy books. Tools: the key or screwdriver for the M3 screw, one for the wood screws, scissors."]),
        ("h", "Put it together"),
        ("n", [
            "The two soft fingers (1) onto the front wall inside the frame (2), 1 screw through the foot of each, straight into the plastic. They look the same and are the same. One will rub on the rim of the drum, the other on the outside of the collar: they stop both from turning by themselves. A finger does not get to the screws everywhere: stick them on the key with a dab of vaseline.",
            "Push the end of the line from the groove of the drum (3) through the small hole into its big hole. Tie ONE figure of eight, pull it tight, and pull it back until it sits in its pocket. Nothing may stick into the big hole: the shaft must turn freely past the knot.",
            "A thin film of vaseline on the coarse screw, on the ring at the end of that screw where the collar will stop, and on the round parts of the shaft. **That ring matters: dry, the collar can jam against it under a hard pull and the drum does not come free again.** None on the soft fingers and where they rub: they need the friction.",
            "Hold the drum and the collar (4) side by side in the WIDE space of the frame, teeth to teeth: the drum next to the wall with the big round opening, the collar on the side where the crank will be. (The narrow space between the other two walls stays empty.)",
            "Push the shaft (5) in through the big round opening, six sided end first: through the drum, then turn it so that the collar climbs onto the coarse screw, "
            "then through both walls until the six sided end sticks out on the other side.",
            "Round bearing plate (6) over the thick end of the shaft, its small peg into the hole in the wall, 1 screw M3 x 8 straight into the plastic. Stop when the head touches.",
            "Push the hand crank (7), handle outward, onto the six sided end until its tongue clicks: any of the six sides. Off again: pull the round end of the tongue away from the crank. Turn it slowly: nothing may scrape.",
        ]),
        ("h", "Test 1: in and out"),
        ("p", f"Look at the crank from its side. Turn it counter-clockwise: after a seventh of a turn, at most {most:.1f} of a turn when two teeth meet tip on tip, the collar has walked into the drum and the drum turns "
              "along. Turn it clockwise: after about a seventh of a turn the collar has walked out and the drum stands still. Do it 30 times, slowly and fast. "
              "It must work every time."),
        ("h", "Test 2: the free drum"),
        ("p", "Collar out. Wind 1 m of line onto the drum by hand. Hold the frame up in the air, its front wall (the one with the two screw holes) pointing DOWN, so that the line "
              "hangs straight down from the drum and touches nothing."),
        ("t", [["Tie to the line", "Should", "If not"],
               ["120 g", "pull the line off, slowly", "The soft fingers press too hard: write it down"],
               ["30 g", "not move", "The drum runs too easily: write it down"]], [52, 50, 72]),
        ("p", "Then pull half a metre off with a quick jerk and stop dead. The drum may run on a little, but no loose loops may jump off it."),
        ("h", "Test 3: winding"),
        ("p", "Wind 5 m of line on with the crank, holding the line lightly tight with the glove and leading it slowly from side to side. The turns stay inside the two rims."),
        ("h", "Test 4: pulling"),
        ("img", img("bench.jpg"), 90, "The line leaves the TOP of the drum and runs over the board."),
        ("p", "**Keep your feet away from under the bottle and never let the crank go while the bottle hangs: it spins back.** (Later the motor holds it.) Lay the board flat on the table and screw the frame with its front wall to the end of the board: 2 wood screws through the two holes in the front wall. The side with the crank "
              "must be level with the side of the board and of the table, so that the crank can swing past them. Weigh the board down with books. Lead the line over the far end of the board (stick a piece of tape on "
              "the edge) and tie it to the full 2 litre bottle on the floor. Lift it 20 cm with the crank and let it down again slowly, three times. No cracking, no jumping teeth, the frame does not bend. "
              "**Then the most important one, ten times:** lift the bottle a little, put it down so that the line is loose, turn the crank clockwise by about a seventh of a turn, and spin the drum with a finger. It must turn freely every time. It stays locked: more vaseline on the coarse screw and on the ring at its end."),
        ("h", "Send back"),
        ("t", [["Test", "Result"], ["1  30 times in and out", "all / failed how often"], ["2  120 g pulls the line off", "yes / no"], ["2  30 g stays", "yes / no"],
               ["2  after a jerk", "tidy / loose loops"], ["3  5 m wound on", "tidy / jumps over the rim"], ["4  2 kg up and down", "yes / what happened"], ["4  drum free again after each lift", "10 of 10 / how often not"],
               ["Anything too tight or too loose", ""]], [70, 104]),
        ("p", f"**Passed** when all lines are good. A photo of the drum with the line on it helps. (The free drum should start to turn at about {grams:.0f} g.)"),
    ]
    K.sheet(os.path.join(d, "3_winch_by_hand.pdf"), "Stage 3: the winch by hand", bl)
    return res


def _stage3_pictures(P, img):
    from cad.parts import winch as W, launch_d54 as D
    n = W.N(P)
    RW = n["W"]
    S = dict(clutch=0.0)
    A = placed(P, ["winch_*"], S, RW)
    col = {k: asm(P).parts[k].color for k in A}
    w_d = n["w_d"]
    Y0 = n["Y0"]
    crank = prim.place(D.crank_solid(P), tf.mul(tf.T(W.U_D, W.CRANK_FACE - Y0, w_d), tf.Rx(90), tf.Rz(-60)))
    off = {"winch_frame": (0, 0, 0), "winch_finger_drum": (120, -10, 60), "winch_finger_collar": (120, -10, 60), "winch_collar": (0, -6, 72), "winch_drum": (0, 12, 72),
           "winch_shaft": (0, 175, 0), "winch_bushing": (0, 62, 0)}
    ms = [(k, A[k].translate(o), col[k]) for k, o in off.items()] + [("crank", crank.translate((0, -45, 0)), "#d97a00")]
    vw = K.view(img("explode.jpg"), (-215, 28, 62), 1000, -128, 28, w=1500, h=950, fov=25)
    K.shots(ms, [vw])
    c = lambda k: [0.5 * (a + b) + o for a, b, o in zip(*prim.bbox(A[k]), off[k])]
    K.label_view(vw, [("1  soft fingers", (1010, 60), c("winch_finger_collar")), ("2  frame", (760, 880), (-222, 0, 22)), ("3  drum", (420, 60), c("winch_drum")),
                      ("4  collar", (740, 40), c("winch_collar")), ("5  shaft", (130, 240), c("winch_shaft")), ("6  bearing plate", (330, 700), c("winch_bushing")),
                      ("7  hand crank", (1330, 420), (W.U_D + 34, -160, w_d - 49))])
    # on the board, the line over it to the bottle
    f0 = W.FR_W0
    u0, y0 = -178.0, prim.bbox(A["winch_frame"])[0][1]
    L = 340.0
    rt = 0.5 * (W.R0 + W.R_MID) + 4.0
    board = prim.box(u0, u0 + L, y0, y0 + 200.0, f0, f0 + 18.0)
    table = prim.box(u0 - 150, u0 + L - 4, y0 - 0.0, y0 + 330.0, f0 - 26.0, f0 - 0.1)
    yl = n["y"]["line"] - Y0
    ue = u0 + L
    line = prim.union([_rod((W.U_D, yl, w_d + rt), (ue + 1.0, yl, f0 + 19.0), 1.0), _rod((ue + 1.0, yl, f0 + 19.0), (ue + 2.0, yl, f0 - 85.0), 1.0)])
    bottle = prim.cyl(42.0, 150.0, x=ue + 2.0, y=yl, z=f0 - 295.0) + prim.cyl(42.0, 40.0, x=ue + 2.0, y=yl, z=f0 - 145.01, r2=14.0) + prim.cyl(14.0, 24.0, x=ue + 2.0, y=yl, z=f0 - 105.5)
    pack = prim.tube(rt, W.R0, W.WG - 1.0, z=0.0)
    pack = prim.place(pack, tf.mul(tf.T(W.U_D, yl + W.WG / 2 - 0.5, w_d), tf.Rx(90)))
    B = {k: v for k, v in placed(P, ["winch_*"], dict(clutch=1.0), RW).items() if k in off}
    ms = [(k, v, col[k]) for k, v in B.items()] + [("crank", crank, "#d97a00"), ("board", board, "#d8b98a"), ("table", table, "#e9e6df"), ("line", line, "#d02020"),
          ("pack", pack, "#d02020"), ("bottle", bottle, "#7fb0d8")]
    for k in range(2):
        ms.append((f"book{k}", prim.box(u0 + 120, u0 + 300, 16 + 4 * k, 104 + 2 * k, f0 + 18.1 + 24 * k, f0 + 42.0 + 24 * k), ("#b57f7f", "#7f98b5")[k]))
    vw = K.view(img("bench.jpg"), (u0 + 95, y0 + 70, f0 - 55), 1650, -62, 24, w=1500, h=1000, fov=25)
    K.shots(ms, [vw])


# ------------------------------------------------------------------------------------------------ stage 4: the launcher
RANGE_FLOOR = {1: (1.6, 1.8), 2: (3.4, 3.9), 3: (4.7, 5.4)}      # m, standing on the floor: with the winch's line, without (physics d51, pivot 0.19 m)


def _tools(P):
    """Things that are no part of the machine: {name: (solid, print pose)}."""
    from cad.parts import launch_d54 as D
    return dict(hand_crank=(D.crank_solid(P), tf.I4), crank_extension=(D.crank_ext_solid(P), tf.I4), safety_bar=(D.safety_bar_solid(P), tf.I4),
                dummy_dart=(D.dummy_dart_solid(P), tf.Ry(90)))


def stage4():
    from cad.parts import launch_d54 as D, hardware as HW
    P = _P()
    d = dirs("4_launcher")
    img = lambda n: os.path.join(d, "img", n)
    parts, X = asm(P).parts, _tools(P)
    it = lambda n, q=1, **kw: K.Item(n, parts[n].solid, parts[n].print_tf, q, **kw)
    t = lambda n: K.Item(n, *X[n])
    pin = lambda: K.Item("spring_pin", parts["launch_pin_yoke_l"].solid, parts["launch_pin_yoke_l"].print_tf, 4, model=("launch_pin_yoke_l", "launch_pin_yoke_r", "launch_pin_gate_l", "launch_pin_gate_r"))
    key = lambda: K.Item("bearing_key", parts["launch_key_sprag"].solid, parts["launch_key_sprag"].print_tf, 2, brim=True, model=("launch_key_sprag", "launch_key_backstop"))
    moving = lambda: [it(n, brim=n == "launch_carriage") for n in ("launch_carriage", "launch_carriage_yoke", "launch_big_gear", "launch_drive_gear", "launch_sleeve", "launch_gear_stub")] + [pin(), key()]
    plates = [
        K.Plate("4a_deck_big", "PLA", [it("frame_deck_1")]),
        K.Plate("4b_rails", "PLA", [it("launch_rail_rear", brim=True), it("launch_rail_front", brim=True)]),
        K.Plate("4c_deck_small_and_tools", "PLA", [it("frame_deck_2"), it("launch_spacer_big"), it("launch_spacer_drive"),
                K.Item("square_block", parts["launch_winch_key_l"].solid, parts["launch_winch_key_l"].print_tf, 2, model=("launch_winch_key_l", "launch_winch_key_r")), t("safety_bar"), t("crank_extension"), t("dummy_dart")], nest=True),
        K.Plate("4d_side_left", "PLA", [it("launch_side_l")]),
        K.Plate("4e_side_right", "PLA", [it("launch_side_r")]),
        K.Plate("4f_moving_try", "PLA", moving(), nest=True),
        K.Plate("4g_bumpers", "TPU", [K.Item("bumper", parts["launch_bumper_l"].solid, parts["launch_bumper_l"].print_tf, 2, model=("launch_bumper_l", "launch_bumper_r"))]),
        K.Plate("4h_moving_final", "PPA-CF", moving(), nest=True),
    ]
    res = _build(d, plates)
    words = dict(frame_deck_1="the big deck tile", frame_deck_2="the small deck tile", launch_rail_rear="the rear rail", launch_rail_front="the front rail (with the two ears)",
                 launch_spacer_big="the plain loose ring", launch_spacer_drive="the loose ring with a nose", square_block="the square blocks", safety_bar="the safety bar (print it in red if you can)",
                 crank_extension="the extension for the hand crank", dummy_dart="the dummy dart", launch_side_l="the left side plate", launch_side_r="the right side plate",
                 launch_carriage="the sled (long, with teeth)", launch_carriage_yoke="the yoke (the wide fork)", launch_big_gear="the big gear", launch_drive_gear="the drive gear",
                 launch_sleeve="the launch sleeve (with the six sided cup)", launch_gear_stub="the gear axle (with the square)", spring_pin="the spring pins", bearing_key="the small keys for the bearings", bumper="the soft bumpers")
    _key_picture(img("key.jpg"))
    _tape_picture(img("tape.jpg"))
    _stage4_pictures(P, img)
    st, n = HW.by_stage(P)[4], D.L(P)
    a, b = RANGE_FLOOR, HW.STAGE_NAMES
    bl = [
        WHICH,
        ("p", "The launcher throws the dart. Two or three long springs pull a sled forward along a rail; a yoke on the sled pushes the dart. To draw the springs, a gear pulls the "
              "sled back tooth by tooth. The gear has a gap without teeth: when the gap comes round, the sled is free and shoots forward by itself. In this stage you "
              "turn that gear by hand with the crank. No motor, no electronics. **Left, right, front and rear** are always meant as you see them when you stand behind the launcher and look the way the dart flies; "
              "the crank is on the left."),
        ("box", "**Springs hurt.** Three springs hold about as much energy as a hammer blow. Safety glasses on, always, for everybody in the room, from the moment the first spring is on. "
                "Nobody and nothing in front of the launcher, ever, **also not when the red bar is in**: it goes in only for the last part of the draw, and it stops the sled, not the dart. "
                "Fingers never on the rail, between yoke and ears, or on the springs while the sled is drawn back. Never shoot with an empty half pipe. In this stage only the dummy flies, never the real dart. By hand the dummy flies **without a line**: that is right here. Later, with the motor, it is tied to the line for every shot, and the real dart never flies without the line. An adult is with you for every shot."),
        ("img", img("ready.jpg"), 96, "Finished, with one spring on, the crank on its extension and the winch from stage 3 on the rear end."),
        ("h", "You need as well"),
        ("b", [f"{st['screws']} screws M3 x 8 and {st['inserts']} brass inserts M3.",
               "The two one-way bearings (47 mm wide steel rings, 20 mm hole).",
               "The winch and the hand crank from stage 3. Tape the line's end to the drum: this stage works without the line.",
               "The springs, a thick glove, vaseline, and 2.5 m of the thin line of the dart (three pieces of 70 cm, one for each spring: it catches a spring that breaks).",
               "A luggage scale that goes to 15 kg, thin packing tape, a full 2 litre bottle and a full 1 litre bottle in a strong bag (3 kg), a thick board or strong box as a shield and something heavy to lean it on.",
               "Tools: soldering iron, the key or screwdriver for the M3 screws, a screwdriver for the wood screws, pliers, side cutters.",
               "A board about 60 x 40 cm, 11 wood screws 3 mm thick and 20 to 25 mm long, a crate of water or something else heavy to stand on the board. Or none of that: see **No board, no screws** below.",
               "A big cardboard box with a blanket in it, a tape measure, sticky tape (red if you have it: once round the handle of the red bar), safety glasses for everybody."]),
        ("h", "Print"),
        ("t", _plate_rows(res, words, {"4h_moving_final": "the same parts as on 4f, with the same letters"}), [43, 18, 55, 32, 26]),
        ("p", "Order: 4a to 4g first. With the PLA parts of 4f do every test WITHOUT springs. Then print 4h (the same parts in PPA-CF, dry the filament first), "
              f"swap them in (take the launcher apart in the reverse order of the steps) and only then hang in the first spring. **No spring on the PLA parts of 4f**: the plain yoke could crack when the bumpers stop it. The new yoke needs {HW.TRY_INSERTS[4]} brass inserts: pull them "
              "out of the PLA yoke (a screw half way in, the hot iron on the brass, pull the screw with pliers) or take new ones."),
        ("p", "**Everything at 100 % infill**, also the big flat parts. An older sheet allowed 30 % for some: that sum was too good, do not use it."),
        *_pics(img, plates[:7], {"4f_moving_try": "4f_moving_try, 4h"}),
        ("h", "Put it together"),
        ("img", img("key.jpg"), 105, "Step 2: the same small key (red) for both kinds of bearing. Only the side that looks at the steel ring changes."),
        ("img", img("explode.jpg"), 170, "The launcher without the deck. The numbers are used in the steps."),
        ("p", "**Every part has its screw.** Nothing in the launcher stays in place by a tight fit alone. A hole in the plan with no screw in it at the end means that one was forgotten."),
        ("n", [
            f"**Inserts.** 2 into the deck (the two {fits.M3_INSERT_D:g} mm holes just behind the two low steps at the front edge), 2 into the rear end of the rear rail (2), 4 into the LEFT flanks of the two rails (2 and 3; the right flanks have smaller holes, the screws go straight in there), 4 into the underside of the yoke (12). Iron at about 220 °C for PLA, 280 °C for PPA-CF; slowly, straight, level with the surface. " + BURN,
            "**Bearings into the gears.** A small loose key joins each bearing to its gear. Hold the wide nose of a key to the slot on the bearing's outside. It goes in: that side looks at the bearing. It does not go in: turn the key round, the narrow nose fits. Never the narrow nose in a wide slot. "
            "Lay the big gear (4) down with its open seat up, put the key into the pocket from inside, the right nose to the middle, and push the bearing in with your thumbs, its slot over the nose. The last bit goes a little harder: two small bumps press the key into the slot. The same with the drive gear (6). "
            "The bearing now keeps the key in. For the springs the keys must be the strong black ones. "
            "**Now look with a torch along the slot of each bearing:** plastic must fill it from side to side. A gap of more than half a millimetre means: no key, or the wrong nose. "
            "Each bearing grips in one direction only. Look at the open side with the bearing and hold the gear still. DRIVE GEAR: the inner ring must grip when you turn it clockwise. "
            "BIG GEAR: the inner ring must slip when you turn it clockwise and grip counter-clockwise. Wrong way round? Drive gear: push the bearing out from behind with your thumbs. Big gear: push it out from behind with a pencil through its two holes, a little at each in turn. Then the other way up.",
            "**Rails.** The big deck tile alone, without the small one, is your stand. Slide the foot of the right side plate (1, the one with the big SQUARE hole) back under the bridge on the tile until it stops, lower its front: the foot drops behind the low step. 1 screw at the front of the foot, and the plate stands by itself. "
            "Hold the rear rail (2) against the flat inner face of the plate, its square lugs in the square holes, 2 screws from outside. Then the front rail (3) in the same way, 2 screws. Turn each screw slowly and stop when the head touches: it cuts its thread in the plastic.",
            "**Big gear.** Hold it in the slot under the rail, bearing towards the right side plate. Push the gear axle (5) in from outside: its square goes into the plate, its rib into the slot in the bearing. "
            "2 screws through its round flange into the plate: **never leave these out, this axle carries the brake that holds the drawn springs.** Seen from the left, the gear must now turn clockwise only. "
            "**Against play in the brake:** the axle goes in with its rib to the FRONT. Take it out again and stick thin packing tape on the UNDERSIDE of the rib only (picture), one strip on the other, until the axle just still goes in by hand. The top side stays bare: there the steel presses when springs are drawn. Hold the axle and rock the gear: it moves less than before.",
            "**Drive gear.** Its slot is just behind the big gear, bearing towards the right side plate again. Bring it up a little further back than its place, then push it forward into the teeth of the big gear. Hold it there and push the launch sleeve (7) in from outside, its rib in the slot of the bearing, until the cup is close to the plate. "
            "Turn the big gear until its long gap without teeth looks up into the rail.",
            "**Left side.** Plain ring (8) onto the axle, ring with the nose (9) onto the sleeve, nose first. Left side plate (10) over both ends, 4 screws into the brass. "
            "The sleeve must turn freely one way and take the gears along the other way. If it is stiff, loosen all 8 screws and tighten them evenly. Now take the screw out of the foot, slide the launcher forward and lift it off the tile: it stands on its own two feet.",
            "**Sled.** Yoke (12) onto the sled (11), its tongue into the slot, 4 screws from below. A thin film of vaseline on the sled's two running strips. **Before the sled goes in:** push the two soft bumpers (13) onto the square pegs of the two ears of the front rail, 1 screw into each from outside. Then slide the sled into the rail from the REAR end, round nose first, "
            "teeth down, all the way to the front. The bumpers press it back by about 3 mm: that is on purpose, so that the first tooth of the big gear always finds its gap. A strip of strong tape from the yoke to one of the ears holds the sled there until the winch is on, or it slides out at the rear.",
            "**Winch.** The two square blocks (14) go into the two pockets of the WINCH, not of the rail (there they fall out), each with a dab of vaseline. Hold the winch with these pockets looking up, its six sided shaft end to the RIGHT, and push it onto the rail's rear end. 2 screws from behind, the long arm of the key in the screw; the holes are deep, so stick each screw on the key with a dab of vaseline. The holes do not line up: it is upside down. From now on the sled cannot slide out at the back. Take the tape off.",
            "**Deck.** Slide the two deck tiles together from above: the big one is the right side (the motor stands there later), the small one the left, and the two low steps are at the front. Screw them to the board, the four holes round the two bridges first. Lift the launcher's nose a finger's width, slide both feet back under the two "
            "bridges until they stop, lower the nose: the feet drop behind the two low steps. Now press the nose down hard with your hand: the rear end must not lift at all. It does: take the launcher off, stick a layer of packing tape on top of each foot's rear tab, and try again, layer by layer, until the feet only just go under the bridges. (Every shot kicks the rear up. Without this play the bridges hold it; with play the gears would.) 1 screw at the front of each foot.",
            "**Crank.** Extension (15) onto the six sided end on the left, 1 screw from the side through its cup, then the crank (16) onto the extension, 1 screw from the side as well. Turn the parts until the two holes stand in line.",
        ]),
        ("img", img("tape.jpg"), 92, "Step 4: the axle in its bearing, cut through, seen from the crank. Tape (orange, drawn too thick) only on the underside of the rib."),
        ("img", img("feet.jpg"), 110, "One foot: its rear tab is under the bridge, its front edge behind the low step, one screw."),
        ("p", "**No board, no screws?** Leave them out in step 9 and stand the launcher on the floor with weight on the deck: at least **2 kg for one spring, 4 kg for two, 6 kg for three.** A full 2 litre bottle is 2 kg. The first one stands in the right rear "
              "corner of the deck, close to the right edge; the next 2 kg (sugar, flour, sand in a flat bag) lie under the rail at the rear; the last bottle stands in front of the first. Nothing may touch the yoke or the springs when the sled goes back. Two screw clamps, or a belt pulled tight over the rear of "
              "the deck and round a table, hold just as well. Without weight the rear end jumps up by 2 cm with one spring and by 7 cm with three, just after the dart has gone. **By hand always weigh it down**, also with one spring. (With the motor side on it the launcher is heavier: then other words hold, on the sheet of the motor side.)"),
        ("h", "Test 1: without springs"),
        ("n", ["Push the sled up and down in the rail with a finger. Let it go: it must slide down to the rear by its own weight, over the whole length. Tight in the middle, where the two rails meet: the two rails are not quite in line. Put the sled across that joint, loosen all 8 screws of the two side plates by half a turn, move the sled to and fro, and tighten them evenly. Any other tight spot: write it down.",
               "Hold the yoke at the front against the bumpers with one finger from behind. Look at the launcher from its left side and turn the crank COUNTER-CLOCKWISE. After a moment the teeth take the sled: let it go. "
               "The gear pulls it back.",
               "Stop half way and let go of the crank: nothing moves. Turn the crank back: it turns free and the sled stays. (This is the backstop. It must never slip.)",
               "Turn on. After a little more than one full turn from the start the sled comes free. Without springs it just stays at the rear. Push it to the front by hand.",
               "Do this ten times. Then once more, slowly, with the red bar (18). At the rear end two lines are cut into the left edge of the rail, with the word BAR between them. When the front edge of the yoke stands between the lines, stop and push the "
               "bar from the left through the REAR window of the rail and out on the other side, right in front of the yoke. Hold it against the front edge of the window while it goes in, then let go: it slides back 3 mm and its hook sits behind the far wall. Now it cannot be knocked out. To take it out, push it forward and pull. Pull at the yoke: it cannot come forward any more.",
               "Try the bar in the FRONT window too. It is for a draw that ends early, as the motor does it later with one spring. Rule: **the window just in front of the yoke, never one behind it. None free: no hand goes near.**"]),
        ("img", img("mark.jpg"), 130, "Seen from the left and from above. The second line is still under the yoke: when the yoke's front edge reaches it, the sled flies."),
        ("img", img("bar.jpg"), 130, "There the red bar goes through both walls of the rail, in front of the yoke. The front window is the free one."),
        ("p", f"**What the bar cannot do.** It goes in only for the last part of the draw: into the front window from {n['u_c_home'] - D.SAFE_U2[0]:.0f} mm on, into the rear one from {n['u_c_home'] - D.bar_marks(P)[0]:.0f} mm on, and at {n['stroke']:.0f} mm the sled flies. "
              "One push of the crank moves the yoke 50 mm. Before that nothing but the gears holds the springs: hands on the crank only. The bar stops the sled, not the dart. And it is made to hold the sled, not to catch a shot: if the sled ever hit it, look for cracks."),
        ("h", "Changing to the strong black parts"),
        ("p", f"When: the tests without springs are passed, and **before the first spring goes on**. A calculation of the shot says why: when the bumpers stop the sled, the plain yoke is loaded up to its limit in the corner beside its middle block, already with one spring. The black one holds that more than twice over. Print the parts for the launcher in the strong black plastic (PPA-CF; dry the filament first). They are: the sled, the yoke, the four spring pins, the gear axle, the launch sleeve, **the two small keys**, "
              "and the winch's shaft and collar. The files: 4h and 3d; the black parts of the motor side are 2e and 5e, for later. The two big gears, the two rings and the drum stay as they are."),
        ("n", ["Springs off (sled at the front), crank off. Take the launcher off the deck, then apart in the reverse order of the steps. Nothing is glued. **Something sticks? First look for a screw you forgot,** then wiggle it. No hammer. A square block, a pin: small pliers.",
               f"The new yoke needs {HW.TRY_INSERTS[4]} brass inserts: pull the old ones out of the plain yoke (a screw half way in, the hot iron on the brass, pull the screw with pliers). New ones only when that fails: with new ones everywhere none of the 40 is left. Iron at about 280 °C for the black plastic. " + BURN,
               "The two small black keys: the steel bearings have to come out of the two gears. First a pencil cross on the side of the steel that you see. Drive gear: push from behind with your thumbs. Big gear: push it out from behind with a pencil through its two holes, a little at each in turn. The old key: small pliers on its nose, pull it to the middle. New key in, the cross looks at you again, then the grip test (BOOK_1, page 9).",
               "Put everything together again with the black parts, fresh vaseline where it was before.",
               "Do tests 1 and 2 of the winch and test 1 of the launcher once more. Then the first spring, see below."]),
        ("h", "The first spring"),
        ("box", "**No spring on the plain plastic parts.** The sled, the yoke, the gear axle and the launch sleeve in plain PLA are only for the tests without springs. The first spring too "
                "goes on only when the strong black parts are in (see **Changing to the strong black parts** above)."),
        ("p", "**Not yet?** In New South Wales nobody has checked yet whether this launcher needs a licence or a permit. An adult asks the police Firearms Registry in writing and waits for the answer. Everything up to here works without springs."),
        ("p", "**1. Before any spring: hang each one.** Nobody has measured these springs. Glasses on, the thin line through the spring and tied to bag and hook. Hang the spring on a strong hook, let the bag with 3 kg down slowly by hand, 5 cm over a cushion, face and feet away. Measure the spring with its hooks. **We counted on 39 cm. 36 to 42 cm: go on. Shorter than 36 cm: it is stronger than we counted. Nobody draws, send the number.** (30 cm would be half as strong again.) Longer than 42 cm: do not use this spring."),
        ("p", "**2. Before any spring: the pull test.** No spring is on, not even one: later too, take them off for it. Draw the sled half way with the crank and take the crank off. Hook a luggage scale to the yoke and pull it forward, along the rail, slowly, standing beside the rail and not in front of it: 5 kg before you use one spring, 10 kg before two, 15 kg before three. The sled may give up to 4 mm at the start, then it stands still. It slides: no springs, take the big gear out and look at the key and the rib. It gives more than 4 mm: the tape on the UNDERSIDE of the axle\'s rib is missing or worn, put on new tape (step 4). **Then the sled back to the front:** crank on, draw on until the sled comes free, push it to the front by hand."),
        ("p", "**3. The spring.** Put it on at the marked place of \"A shot\", in daylight, not the evening before. Three people: one at the crank, the adult, one who only watches the way in. One is missing: no spring goes on."),
        ("n", ["**Safety glasses on, everybody.** Springs go on and come off only with the sled at the FRONT. Without a spring the sled slides back by itself: a second person holds the yoke against the bumpers, or a strip of strong tape does. **On the table, before the spring goes on:** the thin line through the whole spring, a small loop tied at each end, **48 cm from loop to loop.** Shorter, and it stops the sled in the middle of the draw.",
               "The first spring goes on the RIGHT, away from the person at the crank. Its loop into the slot at the very front of the rail, the slot nearer to the rail. Push a pin (17) through from outside, **the small hole in the pin looking up**, through the line's loop too, until its flat plate touches.",
               "Now lock the pin: 1 screw from above, right behind the pin's flat plate, down into the pin.",
               "Glove on. **Face beside the launcher, never over the spring or in front of it:** if it slips out of the pliers it snaps to the front. First hang the line's loop in the fork with a bit of tape. Then pull the spring's loop back to the fork with pliers (about 1 kg), no finger in the fork. Pin through both loops, screw, the same way. The line hangs loose: if the steel ever breaks, the line catches the pieces.",
               "**Stop here. Nobody draws yet.** Read \"A shot\" aloud, then do the 10 minute test (the next part), once. ** Only when it is good go on to \"A shot\".** When five shots with one spring are good: the second spring goes on the left side in the same way. **Two springs are the normal case.** A third one not before 20 good shots with two, and only for a counted series of 5 to 10 shots: it loads the plastic above the rear feet the most. **Do the 10 minute test again with every spring you add.** The third one goes on the right again, outside the first one and on the same two pins: take the pins out, hang both loops into their slots, and push each pin through both."]),
        ("img", img("spring.jpg"), 130, "One spring on the right side: a pin at each end, a screw from above right behind each flat plate."),
        ("h", "The 10 minute test, once, before the first shot"),
        ("p", "By hand only one thing holds the drawn spring: the one-way bearing in the big gear. So let it show that it holds, with nobody near."),
        ("n", ["Everything as for a shot (steps 1 to 4 of \"A shot\" say how to draw): free space, glasses, dummy in the half pipe, one spring.",
               "Draw until the front edge of the yoke is just past the first line. Handle light? One hand stays on the crank until the red bar is in: into the rear window, from the left, only by its handle, no finger in the window. Only now let go. Mark the yoke's front edge on the rail with a thin pencil line.",
               "Everybody goes back 3 m, behind the launcher, for 10 minutes. The adult and the one at the way in watch that nobody walks in front.",
               "Come back from behind and look at the pencil line. **The yoke has moved less than 1 mm: good.** Bar out and shoot the dummy. **It has moved more, or it creaks: the brake is bad, and the yoke may lean on the red bar. Then only the bar holds the springs. Never pull the bar out first.** Now the adult takes the crank, everybody else stays behind: brings the handle up at the front and pushes it down slowly until the yoke comes off the bar, and KEEPS PUSHING. The other hand takes the bar out (a little forward, then pull). Push on: it shoots. Springs off, send a photo, do not draw it again."]),
        ("h", "A shot"),
        ("p", "Print the two cards from `docs/safety` first and keep them beside you: `TEST_DAY_CARD_HAND` and `EMERGENCY_CARD` (an adult fills in the address and the phone numbers)."),
        ("p", "Where: outside on grass, or a hall, in daylight. Free space in front: **20 m long and 10 m wide** (5 m to each side), nobody in it. 15 m is enough only in front of a solid end: a brick wall, an earth bank or a closed fence, 2 m high, over the whole width, no window in it, nobody behind it. Launcher on its board on the ground, the heavy crate on the rear of the board. Put the box with the blanket where the "
              "dummy should land (table below), then look at the real distance and move it."),
        ("n", ["Glasses on. Look round: nobody in front. Look at the spring pins: every flat plate tight, every screw in. Stand a thick board or the side of a strong box upright between the springs and your face, leaned on something heavy, nobody holds it; your arm reaches round it and you still see the first line.",
               "Sled at the front. Lay the dummy in the half pipe from above, its flat end against the yoke, its two side bumps over the edges.",
               "Stand on the LEFT, behind the crank, everybody else behind you. Now use the crank like a ratchet: handle to the front (it runs free that way), **push it DOWN** to its lowest point, bring it up at the front again, push it down again. Never push it over the top: "
               "there it would tip the launcher. **Never let go of the crank while springs are drawn.** Bring the handle up slowly with your hand until it turns light: now the brake holds. **It does not turn light?** The brake does not hold. Keep holding, do not bring it up. Push on, over the top and right round, until it shoots (the heavy crate must be on the board for that), then springs off. If you let go, the springs fall back 4 mm and hit the brake about three times as hard as they pull, and that is nearly all the brake can take. It slipped out of your hand once? Finish that shot with slow hands, springs off, take the gears out and look at the teeth, the two keys and the axle's rib before you draw again. With every push the dummy goes back by about 5 cm, together with the yoke.",
               "Count the pushes from the moment the dummy moves. The fourth push ends close to the first line, and in the fifth it flies, so go slowly now. Want to stop here? Front edge of the yoke just past the first line, red bar into the rear window. There is "
               "only ONE way to relax the springs: shoot the dummy. So never draw them when you could not shoot, and never leave them drawn for more than 10 minutes or in hot sun: the plastic gets soft.",
               "The adult looks once more: nobody in front, and says \"Clear\". Red bar out. Call \"Shot\". Push on: it flies before this push is over. Your hand is low and far from the springs. **It does not fly, the crank breaks, the dummy falls out?** Handle up until it is light, then hands off: emergency card, box 4.",
               "Bar in, or sled at the front, before anybody goes near. Then measure from the front edge of the deck to where it first touched the ground."]),
        ("t", [["Springs", "Moving parts", "Should fly (no line)", "Good if between", "Shots"],
               ["1 (right)", "PPA-CF (4h)", f"{a[1][1]:.1f} m", "1.3 and 2.6 m", "5"],
               ["2", "PPA-CF (4h)", f"{a[2][1]:.1f} m", "3.0 and 5.2 m", "5"],
               ["3, if you have a third one", "PPA-CF (4h)", f"{a[3][1]:.1f} m", "4.2 and 7.0 m", "5"]], [46, 32, 34, 38, 24]),
        ("p", "These distances are calculated, nobody has measured them yet: the dummy without a line, the launcher on the ground. Later, tied to the line, it flies a little less far, because the drum brakes it."),
        ("p", "After every shot look at: **the inner corner above each rear foot** of the two side plates, the yoke's fork and lugs, the two ears of the front rail, the bumpers, the bridges on the deck, the screws, and the teeth of the sled. White lines, cracks or a gap that was not there before: stop and send "
              "a photo. **The thin line in each spring:** a bit of it hangs out at an end or between the turns? Sled at the front, pull it straight and push it back in before the next draw. A film from the side in slow motion with a ruler in the picture shows the speed (" + "about 4, 6 and 7 m a second for 1, 2 and 3 springs)."),
        ("h", "A day in the garden"),
        ("b", ["**The adult keeps the four spring pins**, at home or in a pocket. No pins, no springs, no shot. So nobody can load it alone.",
               "**Ground:** launcher on its board, never on bare soil. Short grass, or cardboard behind the board. Press each corner: the board must not rock.",
               "**Sand:** before every draw look at the gears. One grain can lock them. After the day brush them, wipe the old grease off the coarse screw, new vaseline.",
               "**Rain:** at the first drop shoot, or do not draw. Then a sheet over it. Never cover or carry a drawn launcher.",
               "**Wet line:** wind it in slowly through a dry cloth, held with a glove, not near the drum. No shot before the test with 120 g and 30 g is good again.",
               "**On the way:** springs and crank off, tape on line and gears. On arrival check all 8 screws of the side plates, both screws of the gear axle, and do the tests without springs.",
               "**Crank:** everybody uses the right hand, the face stays away from the rail. Three people while a spring is on: one at the crank, the adult, one at the way in."]),
        ("h", "Send back"),
        ("t", [["Test", "Result"], ["1  sled slides by its own weight", "everywhere / tight at"], ["1  ten turns without springs", "all / what happened"], ["1  backstop holds", "always / slipped"],
               ["1  red bar goes in and holds", "yes / no"], ["Number of springs you have", ""], ["Hang test, 3 kg: length of each spring", ""], ["Distances, 5 shots each: with 1 spring", ""], ["with 2 springs", ""], ["with 3 springs", ""], ["Cracks, loose screws, worn places", ""]], [80, 94]),
        ("p", "**Passed** when every shot is in the range of the table, nothing cracked and nothing came loose. **Springs off before you put the launcher away:** sled at the front, glasses, glove, face beside it. Hold the rear loop with the pliers, rear screw and pin out, let the loop go slowly to the front, then the front pin. Never leave it in a car in the sun: the plastic gets soft and warps without looking broken. It happened? No spring goes on, all tests without springs once more."),
    ]
    K.sheet(os.path.join(d, "4_launcher.pdf"), "Stage 4: the launcher", bl)
    return res


def _stage4_pictures(P, img):
    from cad.parts import launch_d54 as D
    R = D._LA()._rail_to_world(P, D.pitch(P))
    X = _tools(P)
    col = {n: p.color for n, p in asm(P).parts.items()}
    # 1 the parts apart: spread along y
    A = placed(P, ["launch_*"], dict(cock=0.0))
    A = {k: v for k, v in A.items() if not k.startswith(("launch_spring", "launch_line", "launch_dart", "launch_sw"))}
    off = {k: (0, 0, 0) for k in A}
    off.update(launch_side_r=(0, -150, 0), launch_gear_stub=(0, -300, 0), launch_sleeve=(0, -300, 0), launch_big_gear=(0, -75, -60), launch_backstop=(0, -100, -60), launch_key_backstop=(0, -75, -60), launch_key_sprag=(0, -75, -60), launch_drive_gear=(0, -75, -60),
               launch_sprag=(0, -100, -60), launch_spacer_big=(0, 95, 0), launch_spacer_drive=(0, 95, 0), launch_side_l=(0, 190, 0), launch_carriage=(60, 0, 150), launch_carriage_yoke=(60, 0, 235),
               launch_bumper_l=(110, 0, 70), launch_bumper_r=(110, 0, 70), launch_winch_key_l=(-70, 0, -45), launch_winch_key_r=(-70, 0, -45), launch_rail_front=(60, 0, 40))
    drop = [k for k in off if k.startswith("launch_pin")]
    ms = [(k, A[k].translate(off[k]), col[k]) for k in A if k not in drop]
    th = 0.0
    ext = prim.place(X["crank_extension"][0], tf.mul(R, D.ext_place(P, th)))
    crk = prim.place(X["hand_crank"][0], tf.mul(R, D.crank_place(P, -70.0)))
    ms += [("ext", ext.translate((0, 260, 0)), "#d97a00"), ("crank", crk.translate((0, 300, 0)), "#d97a00")]
    vw = K.view(img("explode.jpg"), (60, 170, 60), 2050, 28, 17, w=1900, h=1150, fov=24)
    K.shots(ms, [vw])
    c = lambda k, f=(0.5, 0.5, 0.5): [q0 + (q1 - q0) * w + o for q0, q1, w, o in zip(*prim.bbox(A[k]), f, off[k])]
    K.label_view(vw, [("1  right side plate", (330, 60), c("launch_side_r", (0.5, 0.5, 0.75))), ("2  rear rail", (560, 1110), c("launch_rail_rear", (0.62, 1.0, 0.72))),
                      ("3  front rail", (1250, 70), c("launch_rail_front", (0.9, 0.5, 0.9))), ("4  big gear", (700, 1060), c("launch_big_gear", (1, 0.5, 0.5))),
                      ("5  gear axle", (140, 330), c("launch_gear_stub")), ("6  drive gear", (330, 1000), c("launch_drive_gear")), ("7  launch sleeve", (150, 900), c("launch_sleeve")),
                      ("8  plain ring", (1110, 1010), c("launch_spacer_big")), ("9  ring with a nose", (1330, 1080), c("launch_spacer_drive")), ("10  left side plate", (1560, 60), c("launch_side_l", (0.6, 0.5, 0.8))),
                      ("11  sled", (700, 60), c("launch_carriage", (0.3, 0.5, 0.35))), ("12  yoke", (900, 40), c("launch_carriage_yoke", (0.5, 0.3, 0.8))), ("13  bumpers", (1060, 140), c("launch_bumper_l")),
                      ("14  square blocks", (930, 1110), c("launch_winch_key_l")), ("15  extension", (1500, 1000), [0, 140 + 260 + 70, 0]), ("16  hand crank", (1760, 900), [-8, 140 + 300 + 88, 60])], size=24)
    # 2 ready for one spring
    deck = ["frame_deck_*"]
    lch = [k for k in A if k not in ("launch_pin_gate_l", "launch_pin_yoke_l")]
    dz = float(P.LAYOUT["deck_top_z"])
    board = prim.box(-330, 200, -60, 330, dz - 26, dz - 8.05)
    F = placed(P, deck + lch + ["winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "winch_gear", "winch_finger_*", "launch_spring_r_*"], dict(cock=0.0))
    dm = prim.place(X["dummy_dart"][0], _dart_place(P))
    extra = [("board", board, "#d8b98a"), ("ext", ext, "#d97a00"), ("crank", prim.place(X["hand_crank"][0], tf.mul(R, D.crank_place(P, 60.0))), "#d97a00")]
    crate = prim.box(-320, -215, 200, 320, dz - 8, dz + 120)
    K.shots([(k, v, col.get(k, "#999999")) for k, v in F.items()] + extra + [("dummy", dm, "#e8c040"), ("crate", crate, "#7f98b5")],
            [K.view(img("ready.jpg"), (0, 150, 0), 1700, 48, 22, w=1500, h=1000, fov=25)])
    K.shots([(k, v, col.get(k, "#999999")) for k, v in F.items() if not k.startswith(("launch_dart", "winch"))] + extra[:1],
            [vf := K.view(img("feet.jpg"), (0, 190, dz + 30), 430, 62, 20, w=1200, h=760, fov=25)])
    bx, by = 0.5 * (D.BRG_X[0] + D.BRG_X[1]), 140.0 + D.FOOT_Y1 + 3.0
    K.label_view(vf, [("bridge", (1080, 220), (bx, by, dz + 18)), ("low step", (140, 640), (0.5 * (D.STEP_X[0] + D.STEP_X[1]), 185, dz + 2)),
                      ("screw", (330, 90), (D.FOOT_SCREWS_X[0], 184, dz + 6))], size=50)                # large: the same picture is small in BOOK_1
    K.shots([(k, v, col.get(k, "#999999")) for k, v in F.items() if not k.startswith(("winch",))], [vs := K.view(img("spring.jpg"), (90, 95, 110), 820, -62, 24, w=1300, h=850, fov=25)])
    K.label_view(vs, [("pin", (900, 60), _mid(F, "launch_pin_gate_r")), ("pin", (170, 330), _mid(F, "launch_pin_yoke_r")), ("spring", (560, 90), _mid(F, "launch_spring_r_2")),
                      ("bumper", (980, 700), _mid(F, "launch_bumper_r")), ("fork of the yoke", (210, 130), [q + o for q, o in zip(_mid(F, "launch_pin_yoke_r"), (0, 22, 0))])], size=24)
    G = placed(P, deck + lch + ["winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "winch_finger_*"], dict(cock=0.955))
    bar = prim.place(X["safety_bar"][0], R)
    K.shots([(k, v, col.get(k, "#999999")) for k, v in G.items() if k != "launch_dart"] + [("bar", bar, "#d01818")], [vb := K.view(img("bar.jpg"), (-90, 160, -10), 900, 80, 32, w=1300, h=850, fov=25)])
    G2 = placed(P, ["launch_rail_rear", "launch_carriage", "launch_carriage_yoke"], dict(cock=0.985))
    ink = prim.place(prim.union(D._bar_mark_cut(P)) ^ prim.box(-300, 0, 0, 60, D.W_LIP[1] - 1.0, D.W_LIP[1] - 0.1), R)               # the cut lines dark, or they do not show
    um, w = D.bar_marks(P), D.W_LIP[1]
    at = lambda u, y, z=w: tf.apply(R, [[u, y, z]])[0]
    K.shots([(k, v, col.get(k, "#999999")) for k, v in G2.items()] + [("bar", bar, "#d01818"), ("ink", ink, "#202020")],
            [vm := K.view(img("mark.jpg"), at(um[0] - 2.0, 24.0), 235, 96, 52, w=1300, h=640, fov=25)])
    K.label_view(vm, [("front window", (180, 410), at(0.5 * sum(D.SAFE_U2), D.Y1W, 41.0)), ("line 1", (645, 600), at(um[0] + 0.4, D.Y1W - 1.0)), ("front edge\nof the yoke", (1130, 80), at(D.L(P)["u_c_home"] - 0.985 * D.L(P)["stroke"], 24.0, w + 8.0)),
                      ("red bar in the\nrear window", (200, 560), at(0.5 * sum(D.SAFE_U), D.Y1W + 22.0, 46.0))], size=48)
    K.label_view(vb, [("red safety bar", (900, 790), tf.apply(R, [[-140.0, 90.0, 42.0]])[0]), ("yoke, drawn back", (1080, 200), _mid(G, "launch_carriage_yoke")), ("front window", (900, 110), tf.apply(R, [[0.5 * sum(D.SAFE_U2), D.Y1W, 41.0]])[0])], size=24)


def _mid(A, k):
    return [0.5 * (q0 + q1) for q0, q1 in zip(*prim.bbox(A[k]))]


def _dart_place(P, S=None):
    a = asm(P)
    return a.world(S or dict(cock=0.0))["launch_dart"]


# ------------------------------------------------------------------------------------------------ stage 5: all together
def stage5():
    from cad.parts import launch_d54 as D, hardware as HW
    P = _P()
    d = dirs("5_all_together")
    img = lambda n: os.path.join(d, "img", n)
    parts = asm(P).parts
    it = lambda n, q=1, **kw: K.Item(n, parts[n].solid, parts[n].print_tf, q, **kw)
    lever = K.Item("lever", parts["launch_sw_home"].solid, parts["launch_sw_home"].print_tf, 3, model=("launch_sw_home", "launch_sw_seated", "winch_sw_index"))
    plates = [
        K.Plate("5a_gear_stand", "PLA", [it("winch_bracket")]),
        K.Plate("5b_three_gears", "PLA", [K.Item("winch_idler", parts["winch_idler_1"].solid, parts["winch_idler_1"].print_tf, 3, model=("winch_idler_1", "winch_idler_2", "winch_idler_3")), it("winch_idler_bar"), lever, it("frame_ebay_esp_clamp")], nest=True),
        K.Plate("5c_main_gear_lid", "PLA", [it("drum_coupler"), it("frame_ebay_lid")]),
        K.Plate("5d_box", "PLA", [it("frame_ebay")]),
        K.Plate("5e_main_shaft", "PPA-CF", [it("drum_shaft", brim=True)]),
    ]
    res = _build(d, plates)
    words = dict(winch_bracket="the gear stand", winch_idler="the three equal gears", winch_idler_bar="the long bar with a big ring at one end", lever="the contact levers (print them in green if you can)",
                 frame_ebay_esp_clamp="the small bar for the computer board", drum_coupler="the main gear (two rings of teeth)", frame_ebay_lid="the lid of the electronics box", frame_ebay="the electronics box",
                 drum_shaft="the main shaft (six sided)")
    _stage5_pictures(P, img)
    st, a = HW.by_stage(P)[5], RANGE_FLOOR
    bl = [
        WHICH,
        ("p", "Everything comes together. The motor now does what your hand did in stages 3 and 4: turning one way it draws the launcher and lets it go, turning the other way it winds the line. "
              "It never does both, because of the one-way bearings and the collar on the coarse screw. First the parts, then every test again from the harmless one to the full one. **Left, right, front and rear** "
              "are meant as you see them when you stand behind the launcher and look the way the dart flies."),
        ("box", "**Rules.** Battery unplugged whenever a hand, a wire or a tool is in the machine. The emergency switch is **the yellow plug in the motor's battery wire, outside the box** (not the fuse inside it): know where it is. "
                "Safety glasses from the first spring on. Nobody in front. Free zone 20 x 10 m (15 m only in front of a solid end, see the test day card); only the adult who gives the command is near it, behind the launcher and behind a board. From the moment the draw begins the launcher counts as loaded, and only a shot empties it. "
                "Red safety bar in before a hand comes near a drawn sled, into the window just in front of the yoke; if it does not go in, nobody goes near. With springs on, no shot without the dart or the dummy **tied to the line**; nobody holds the line or stands on it. An adult is with you for every shot."),
        ("img", img("right.jpg"), 128, "Everything in its place, seen from the right."),
        ("h", "Before you start"),
        ("b", ["Stages 1 to 4 are passed, and the final parts are in the machine: 2e, 3d and 4h, all in PPA-CF.",
               "The springs are OFF. The sled is at the front. The hand crank is off."]),
        ("h", "You need as well"),
        ("b", [f"{st['screws']} screws M3 x 8 and {st['inserts']} brass inserts M3.", "The motor with its printed cover and shaft, the motor plate and the small gear from stage 2.",
               "Pieces of 1.75 mm filament, two cable ties, wire, vaseline. The computer board, the motor driver, the small hole board with the resistors, the fuse: how they are wired is in "
               "docs/build/ELECTRONICS_BUILD.pdf (with pictures) and firmware/base/WIRING.md (the short one).", "Two strong rubber bands, the springs, the dummy dart and the box with the blanket from stage 4. For the pulling test a luggage scale, a tree or a post, and a bungee cord or more rubber bands.",
               "Tools: soldering iron, multimeter, the key or screwdriver for the M3 screws, side cutters, pliers, a small file, a lighter, sticky tape, a strap for the Jetson, a thick glove, safety glasses for everybody."]),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
        *_pics(img, plates, per=3),
        ("p", "All of this stays at 100 % infill: the gear stand, the gears and the shaft carry the motor's full force, and the box, the lid and the levers have such thin walls that less infill would save only 26 g."),
        ("h", "Gear stand and its three gears"),
        ("img", img("stand.jpg"), 128, "Seen from the right rear, the motor unit not in yet."),
        ("n", [f"4 inserts into the deck: 2 for the gear stand, 2 for the foot of the motor plate (the four {fits.M3_INSERT_D:g} mm holes on the right half; the others are 3.4).",
               "Gear stand (1) into its place between the low ridges on the deck, 2 screws. **Do this now, you cannot reach it later:** wind the bare end of a thin wire (about 60 cm long) once round one more screw and turn it right down into the small step on the front tower of the stand. The wire must be caught under the head. This is screw A of the third contact lever.",
               "Winch gear from stage 3 onto the six sided end of the winch's shaft, its smooth hub pointing outward, away from the launcher, 1 screw from the side through its hub into the shaft.",
               "Plenty of vaseline on the three round posts and in the three gears: dry, they eat nearly half of the motor's force. One gear (2) onto each post, teeth between teeth; the three are the same. Then the long bar (3) over the ends of all three posts and round the hub of the winch gear, and 2 "
               "screws into the first and the last post. The bar does not want to go on? Never force it. The rear rail with the winch can stand a millimetre too high or too low: loosen the 2 screws of the stand AND the 4 screws that hold the rear rail to the two side plates (2 on each side), put the bar on, then tighten first the rail, then the stand. (Do this now: with the motor in its place you cannot reach the right-hand ones any more.) Turn one gear by hand: all three turn, and the winch gear with them.",
               "Feel every pair of gears: hold one, the other must rattle a tiny bit. No rattle or it runs stiffly: file the teeth lightly where they shine. Do not go on with tight gears. Then turn the whole row ten full turns: it must run evenly all the way."]),
        ("h", "The contact levers"),
        ("img", img("lever.jpg"), 104, "The left lever. The right one is the same part, on the other wall."),
        ("n", ["Take the bare end of a thin wire (about 60 cm long), wind it once round screw A and turn the screw right down into the step on the wall. The wire must be caught under the head.",
               "The same with a second wire and screw B, down through the end of the lever, right down.",
               "The LEFT lever goes in from ABOVE, from the side the ear is in the way: flat along the wall, down behind the ear, then its foot onto the square lug. Hold it with screw C. Screws A and B now stand a little less than 1 mm apart. Press the lever: they touch. Let go: they part. Nothing to adjust.",
               "The RIGHT lever on the other wall has the same three screws, but it goes on straight from the side. **Tape the wires of each lever at three places:** below the lever, at the foot of the side plate, at the box. Pull at each wire: it may reach no spring and no gear. Both levers sit on the OUTSIDE of the front rail, just in front of its two ears with the soft bumpers. When the sled is at the front it presses the RIGHT lever; a dart lying in the half pipe presses the LEFT one."]),
        ("h", "The motor unit"),
        ("img", img("unit.jpg"), 160, "Pulled apart, seen from the left rear."),
        ("n", ["The motor is still on its plate from stage 2: pull the three bits of filament out, take the test arm off and unscrew the foot from the board.",
               "Small gear onto the shaft, its teeth towards the plate, its smooth hub outward. The two bits of filament do NOT go in yet: the small gear must slip on the shaft for test 1.",
               "Vaseline on the thick round stub of the motor plate. Main gear (6) onto it, the big ring of teeth towards the plate. Main shaft (7) into its six sided hole, thin end out.",
               "Stand the unit on the deck on the right of the launcher and slide it to the left between the two ridges. The main shaft goes into the cup of the launch sleeve, the teeth go between each other. If it stops, "
               "turn the three gears a little. Never push hard. Keep a hand on it until the 2 screws through the foot are in: alone it falls over. The main gear and the first of the three must rattle a tiny bit too; if not, loosen, push the motor unit forward, tighten.",
               "Third lever (5), before the small computer (the Jetson) goes in: its screw A is in the gear stand already. Put its second wire and screw B in now. Then in from the front, low, 2 cm further back than its place, then up under the main gear and forward onto its lug, screw C from the motor's side. It stands slanted, its point against the main gear from below."]),
        ("h", "Test 1: by hand, no battery, no springs"),
        ("img", img("left.jpg"), 112, "From the left rear: the crank with its extension goes on the six sided end."),
        ("n", ["Crank with the extension on. Counter-clockwise, seen from the left: the sled goes back as in stage 4, but now all gears turn along, and the drum stands still and free. Nothing may scrape. "
               "The third lever clicks 6 times in one turn of the main gear.",
               "Turn on until the sled comes free, push it to the front.",
               "Clockwise: after a fifth to a quarter of a turn (first the play of the crank, then the collar) the drum begins to turn, and the big gear under the rail stands still.",
               "Wind the line onto the drum this way, 9 m (not more: it would climb over the rim), held lightly tight with a glove, the turns side by side. Stick its end to the drum with a bit of tape. (Test 2 needs 2 m of it for a moment; then tape it back.)",
               "Turn counter-clockwise by about a fifth of a turn: the drum is free again."]),
        ("h", "The two bits of filament"),
        ("p", "The small gear and the motor's shaft have three pairs of small holes. Turn the gear until you can look through all of them. Use the two pairs nearest the teeth: a 40 mm piece of 1.75 filament straight through each, one end melted to a head, "
              "the other end left as it is, then one turn of tape round the hub over their ends, so that they cannot shake out. Do NOT cut them shorter: about 4 mm must stand out, so that you can get them out if the motor ever dies while the launcher is drawn. They are the "
              "fuse of the whole machine: if anything jams, they break first. **Always plain PLA filament, never a screw or a nail.** With three springs a draw takes up to 70 percent of what they hold, so then put two new ones in every 10 shots. Now the crank only moves by about a tenth of a turn: the motor holds everything. Crank and extension off: they stay off when the motor runs."),
        ("h", "Electronics"),
        ("img", img("box.jpg"), 114, "The box from above, lid off, no wires drawn."),
        ("n", ["Fill the box on the table. Computer board into its place, plugs to the outside, the small bar (8) over its end: one end in the slot, 1 screw at the other. "
               "The computer board does not go straight down: hold it about 6 mm away from the wall with the opening, lower it, slide its plugs into the opening, then press it down. "
               "Motor driver on its two pins, 2 screws in the other two corners. "
               "Small hole board down into its two grooves. Fuse with a cable tie.",
               "Box onto the deck from the LEFT, about 1 cm behind its place (the winch hangs in the way from behind). Then push it forward: its two tongues go under the two bridges. 1 screw through the tab on its left.",
               "Wires as in docs/build/ELECTRONICS_BUILD.pdf, chapter 5, with its meter checks. The contacts: right lever to pin 21, left lever to pin 41, lever for the bumps to pin 40; the second wire of each to GND.",
               "Lid in from the left in its two grooves, 1 screw.", "The Jetson into its rim on the front of the deck, a strap through the two slots. It is not needed for the tests below."]),
        ("h", "Tests 2 to 6: with the motor"),
        ("p", "The commands and what the screen must show are in firmware/base/BENCH_TEST.md. Do them in this order. Go on only when a test is good."),
        ("p", "**Where to type a command:** in the Serial Monitor of the Arduino program, on the computer that is plugged into the box with the USB cable (line ending \"Newline\"). One line, then Enter. It wants the long form with the brackets, as in BENCH_TEST.md. On the rover computer use its console instead (`python3 -m grappstar base console`): there the short words `clear`, `cock`, `arm`, `fire`, `stop` are enough."),
        ("t", [["Test", "BENCH_TEST.md", "Good when"],
               ["0  Was the motor tested on the table with its electronics?", "part 1, and CALIBRATION.md, 1 and 2", "both done. **Not done: no spring goes on.** Before that the current limit could act anywhere between 3 and 13 A"],
               ["2  Contacts, direction, friction", "part 2, A (its step 2 was test 1), then CALIBRATION.md, 3b", "every lever shows on the screen when you press it. FORWARD: the top of the main gear moves to the front of the launcher. BACKWARD: the drum winds. If not: battery out, swap the two motor wires"],
               ["3  Draw and shot with two rubber bands on the spring pins, no line, nothing in the half pipe", "part 2, B", "5 times drawn and let go, stop works, pulling the yellow plug stops everything and nothing moves by itself"],
               ["4  One spring, dummy on the line", "part 2, C", f"flies {a[1][0]:.1f} m (1.1 to 2.3), highest current about 3 A, 5 shots"],
               ["5  Two springs (the normal case), three only after 20 good shots with two, and only for 5 to 10 counted shots", "part 2, C", f"{a[2][0]:.1f} m (2.6 to 4.6) with about 4 A; {a[3][0]:.1f} m (3.7 to 6.2) with about 5 A; 5 shots each"],
               ["6  Pulling", "CALIBRATION.md, 4", "the scale shows what the screen says; the frame of the winch does not bend"]], [52, 34, 88]),
        ("p", "**Does it stand still?** Now, with the motor side on, it weighs about 6 kg: with one or two springs it stands by itself. (Only now. By hand, without the motor side, it always needs weight on the deck.) With three springs the rear end hops about 2 cm just after the dart has gone. That does no harm; screwed to a board it stays down."),
        ("p", "**Before test 3: a string on the yellow plug.** Tie the half of the yellow plug that comes from the battery to the deck, and a string of 3 m or more to the other half; leave that wire a little loose. Test it with the springs off: motor running, one pull at the string, the motor stops. (If the motor driver itself breaks, it can start the motor and shoot, and the program cannot stop that.) From now on: after every shot and before anybody walks up, pull the string first."),
        ("p", "**Nothing flies after `fire`? Nobody moves for 2 minutes.** It can still come. Then stop, pull the string, and look from behind, from 3 m. **Sled not at the front: press no button any more, not `clear`, not `cock`, not `fire`.** The screen can say READY although the sled only hangs on the line. Go on with \"It is drawn and the motor does not run any more\", step 1. The same when it flew but the screen does not say so: no new command before you have looked. Stop during the shot locks the screen as well. It opens only when somebody has looked and says so twice: the sled is at the front."),
        ("p", "**Before test 4:** same place, same free space (20 m long, 10 m wide) and same box with the blanket as in stage 4. Take the tape off the line, lead its end forward through the hole in the yoke and tie it to the dummy: through the hole in the "
              "flat end, a thick knot in the window; pull hard at it once. Before every shot the line must lie straight from the drum to the dummy, no loops. (The line keeps the dart straight in the air, so the real dart never flies without it.)"),
        ("p", "**A look before every shot:** the spring pins, flat plate tight and every screw in. The LEFT contact lever stands free as long as the half pipe is empty (stuck closed, the base believes a dart is there and shoots empty). "
              "**The drum must run free. Test it before the first draw of a day and after every pull:** sled at the front, dart in, then type `{\"id\":4,\"cmd\":\"jog\",\"dir\":1,\"ms\":800}`. **Once. Not longer and never a second time, or the gear takes the sled.** The sled must still stand at the front. STOP, yellow plug out. Now pull 10 cm of line off the drum by hand: it must run off easily. It does not: **no shot.** Grease the coarse screw and the ring at its end. **And before you wind in:** no loop of line hangs over the rim of the drum. If one does, yellow plug out, lay it back by hand."),
        ("p", "**When the winch pulls: 1 minute at most, then 3 minutes rest.** The shaft rubs in the hole of the motor plate, and plain plastic gets soft from about 54 degrees (calculated, never measured). Over 30 degrees in the shade: no pulls."),
        ("p", "**After 5 shots with springs the motor rests 30 minutes**, yellow plug out, in the shade (calculated: it warms by about 33 degrees and needs that long to lose two thirds)."),
        ("p", "Stop and send a photo when: the two bits of filament break (they should not, but see the 10 shots above), the current goes over 7 A, the motor gets too hot to touch, a gear "
              "jumps a tooth, or anything turns white or cracks. When the dummy flies well every time, use the real dart, first with one spring."),
        ("pb",),                                                   # the emergency list with its table stands on one page
        ("h", "It is drawn and the motor does not run any more"),
        ("p", "It happens: empty battery, broken wire, a fault, or no shot after `fire`. Mostly the one-way bearing holds the sled. Sometimes only the line does."),
        ("n", ["**First nobody touches anything: no button, no hand.** Then only with the adult, and only in this order. (Worked out and tried in the simulation, never on a real machine.) Yellow plug out, everybody back, nobody in front, glasses on, two people. Only the adult goes on, from behind.",
               "**Is the line hard like a guitar string?** The adult puts one finger on it from behind, between drum and rail. **It gives way about 1 cm:** normal, go to step 3. **It is hard: the sled hangs on the line, not on the gear.** Do nothing of this list, go to the table **The line is hard**, right below it.",
               "The line gives way: red bar in from the left, into the window just in front of the yoke. No window is free there: no hand goes near. Everybody out, ask for help in the chat.",
               "Try to find the fault. If the motor runs again, and you had sent `fire` before: the rover computer is locked, and only its console opens it. Type two lines while the bar is still IN: `i looked, the sled is on the gear, the line is soft`, then `i looked from 2 m, the red bar is in`. Then bar out, everybody away, shoot. (The yoke leans on the bar? Never pull it out: leave it, everybody back, ask for help.) Nothing flew again: no second try with `clear` and `cock`. Plug out, wait 2 minutes, then **feel the line again first, as in step 2.** Hard: the table **The line is hard** below, no crank. It gives way: bar in again as in step 3, then go on with step 5.",
               "If not: tape off, and the two bits of filament out of the small gear: push the plain end in with the pliers, the head comes out on the other side, grip it there and pull. No room on that side: cut the head off and pull the plain end. It may click once.",
               "**Free the drum.** Turn the small gear by hand, about a quarter turn, so that the top of the big main gear moves to the FRONT, until it stops. Never push on past the stop: behind it are the springs. Now pull lightly at the line between drum and rail: **the drum must turn.** It does not: no crank, everybody back, ask for help in the chat.",
               "Extension onto the six sided end on the left, with its screw. Crank on, handle to the front, **without its screw**. Something must lie in the half pipe: dart or dummy.",
               "Everybody behind the launcher. Bar out. (The yoke leans on the bar? Push the crank first until it comes off, keep pushing, then the bar out.) Push the handle down: it shoots. **Not shot? Read step 9 before you touch the handle again.**",
               "Not shot yet? **Never bring the handle up again:** that locks the drum, and the shot then throws the crank round. Pull the crank off, put it on again with the handle to the front, push down."]),
        ("p", "**The line is hard.** No button helps. The bits of filament and the crank stay as they are. **Line, winch, gears and motor hold the springs now: if one gives way it shoots by itself, at any moment.** So: everybody else back, nobody in front, the adult behind the board, glasses on, near only to do the next step. One question after the other, from the top:"),
        ("t", [["Question", "Yes", "No"],
               ["A  Does the dart or the dummy still lie in the half pipe?", "go to B", "Do not cut. Everybody out, ask for help in the chat."],
               ["B  Is the red bar in?", "go to C", "go to D"],
               ["C  Does the yoke lean on the red bar?", "Never pull the bar, never cut the line. Everybody back, ask for help in the chat.", "The adult takes the bar out, from behind, on the left. With the bar in, the springs would stay loaded after the cut. Go to D."],
               ["D  Is everybody else back, is nobody in front, has the adult glasses on and a board in front of the face?", "The adult cuts the line between drum and rail, from behind, with side cutters. It shoots at that moment.", "Do that first."]], [58, 58, 58]),
        ("h", "Taking apart"),
        ("p", "Everything comes apart in the reverse order of the steps. These five wear out first, and you can change each of them without taking the rest apart. **Before you start: sled at the front, nothing drawn, battery unplugged.** Glasses on when a spring comes off."),
        ("t", [["Part", "How"],
               ["A spring", "1 screw from above at each end, pull both pins out to the side, pliers on the flat plate. The screw does not bite any more? A new pin."],
               ["A soft bumper", "Springs off. Push the sled back by a hand's width. 1 screw from outside, pull the bumper to the rear and off."],
               ["A contact lever", "Left: screw C out, then up and out. Right: first the springs on that side off, screw C out, off to the side. Third: first the Jetson out, screw C out, then the way it came."],
               ["The two bits of filament", "Tape off, push the plain end in, pull at the head. The new ones do not go in? Something is in front of the hole: springs off, let the motor turn for a moment, unplug it, try again."],
               ["The line", "Its knot sits inside the drum. Springs off. Take out the screw in the hub of the winch gear, then the screw of the round bearing plate. Push the winch's shaft out to the left and turn the collar with your other hand meanwhile: the shaft pushes that plate out. Lift the drum out. New line and knot as when you built the winch, vaseline on the screw, everything back in the same way."]], [40, 134]),
        ("h", "Send back"),
        ("t", [["Test", "Result"], ["1  by hand: scraping, tight places", ""], ["1  the third lever clicks 6 times", "yes / no"], ["2  levers on the screen, direction", "right at once / wires swapped"], ["3  rubber bands, 5 times", "all / what happened"],
               ["4  one spring: 5 distances, highest current", ""], ["5  two springs: 5 distances, highest current", ""], ["5  three springs: 5 distances, highest current", ""], ["How long a draw takes", "about ... s"],
               ["6  scale against screen", ""], ["How warm the motor gets after 5 shots", "cold / warm / too hot to touch"], ["Broken bits of filament, cracks, loose screws", ""]], [80, 94]),
        ("p", "**Passed** when all six tests are good. Then the base is ready for the rover: `docs/rover/MOUNTING_SHEET.pdf`. Take the electronics box off first, 4 of the 11 holes for the rover are under it. And no pull with the winch before the tipping test on that sheet."),
    ]
    K.sheet(os.path.join(d, "5_all_together.pdf"), "Stage 5: all together", bl)
    return res


def _stage5_pictures(P, img):
    from cad.parts import launch_d54 as D, winch as W
    col = {n: p.color for n, p in asm(P).parts.items()}
    col["motor_shear_pins"] = "#ff3030"
    F = placed(P, ["*"], dict(cock=0.0))
    nz = ("launch_line", "launch_dart", "winch_line", "launch_spring", "launch_pin")
    M = {k: v for k, v in F.items() if not k.startswith(nz)}
    crop = lambda k, f=(0.5, 0.5, 0.5), o=(0, 0, 0): [q0 + (q1 - q0) * w + d for q0, q1, w, d in zip(*prim.bbox(F[k]), f, o)]
    # 1 the motor unit pulled apart
    off = dict(motor_gearbox=(0, -110, 0), motor_cover=(0, -110, 0), motor_shaft=(0, -110, 0), motor_plate=(0, 0, 0), motor_pinion=(0, 60, 0), motor_shear_pins=(-55, 60, 45), drum_coupler=(0, 110, 0), drum_shaft=(0, 230, 0))
    vw = K.view(img("unit.jpg"), (-30, 45, -50), 1050, 128, 20, w=1700, h=900, fov=24)
    K.shots([(k, F[k].translate(o), col[k]) for k, o in off.items()], [vw])
    c = lambda k, f=(0.5, 0.5, 0.5): crop(k, f, off[k])
    K.label_view(vw, [("motor with cover and shaft", (1440, 60), c("motor_cover", (0.2, 0.9, 0.7))), ("motor plate", (1450, 820), c("motor_plate", (0.2, 0.5, 0.25))),
                      ("small gear", (760, 850), c("motor_pinion", (0.1, 0.8, 0.4))), ("two bits of filament, LATER", (900, 60), c("motor_shear_pins")),
                      ("6  main gear", (560, 60), c("drum_coupler", (0.5, 0.9, 0.95))), ("7  main shaft", (250, 700), c("drum_shaft"))], size=26)
    # 2 the gear stand side
    g = {k: v for k, v in M.items() if not k.startswith(("motor", "drum_", "frame_ebay", "frame_pcb", "frame_perf", "frame_fuse", "base_jetson"))}
    o2 = dict(**{f"winch_idler_{k}": (0, -95, 0) for k in (1, 2, 3)}, winch_idler_bar=(0, -165, 0), winch_gear=(0, -60, 0))
    vg = K.view(img("stand.jpg"), (-100, 20, -70), 950, -132, 26, w=1500, h=900, fov=25)
    K.shots([(k, v.translate(o2.get(k, (0, 0, 0))), col[k]) for k, v in g.items()], [vg])
    c = lambda k, f=(0.5, 0.5, 0.5): crop(k, f, o2.get(k, (0, 0, 0)))
    K.label_view(vg, [("1  gear stand", (650, 60), [q + d for q, d in zip(crop("winch_idler_2", (0.5, 0.0, 0.5)), (0, -11, 0))]), ("2  three equal gears", (1250, 120), c("winch_idler_1", (0.7, 0.0, 0.9))), ("3  long bar", (1250, 640), c("winch_idler_bar", (0.9, 0.0, 0.6))),
                      ("winch gear", (190, 800), c("winch_gear", (0.5, 0, 0.5)))], size=26)
    # 3 everything in its place, from the right and from the left
    va = K.view(img("right.jpg"), (-50, 70, -50), 1150, -62, 24, w=1500, h=950, fov=25)
    vl = K.view(img("left.jpg"), (-80, 130, -60), 1100, 140, 34, w=1500, h=950, fov=25)
    K.shots([(k, v, col[k]) for k, v in M.items() if k != "frame_ebay_lid"], [va, vl])
    K.label_view(va, [("motor unit", (150, 780), crop("motor_gearbox", (0.75, 0.0, 0.45))), ("Jetson, in its rim", (1250, 850), crop("base_jetson", (0.9, 0.2, 1.0))), ("5  lever for the bumps", (1300, 430), tf.apply(W.idx_place(P), [[0, 0, 2]])[0]),
                      ("4  right lever", (1330, 270), crop("launch_sw_home", (0.5, 0.0, 0.5))), ("three gears", (160, 200), crop("winch_idler_3", (0.3, 0.0, 0.8)))], size=26)
    K.label_view(vl, [("electronics box, lid off", (1250, 860), crop("frame_ebay", (0.1, 0.9, 0.3))), ("drum", (1300, 300), crop("winch_drum", (0.2, 0.5, 0.9))), ("4  left lever", (160, 120), crop("launch_sw_seated", (0.5, 1.0, 0.5))),
                      ("six sided end for the crank", (170, 860), crop("launch_sleeve", (0.5, 1.0, 0.5)))], size=26)
    # 4 the box from above
    b = {k: v for k, v in M.items() if k.startswith(("frame_ebay", "frame_pcb", "frame_perf", "frame_fuse", "frame_deck")) and k != "frame_ebay_lid"}
    at = crop("frame_ebay")
    vb = K.view(img("box.jpg"), at, 400, 180, 68, w=1300, h=900, fov=25)
    K.shots([(k, v, col[k]) for k, v in b.items()], [vb])
    K.label_view(vb, [("computer board (ESP32-S3)", (190, 60), crop("frame_pcb_esp32", (0.6, 0.5, 1))), ("8  bar over it", (640, 60), crop("frame_ebay_esp_clamp", (0.5, 0.4, 1))), ("motor driver (BTS7960)", (1110, 60), crop("frame_pcb_bts7960", (0.5, 0.5, 1))),
                      ("small hole board", (240, 850), crop("frame_perfboard", (0.5, 0.8, 1.0))), ("20 A fuse", (1130, 850), crop("frame_fuse_20a", (0.5, 0.3, 1)))], size=24)
    # 5 one lever close up
    n = "launch_sw_seated"
    A = tf.mul(D._LA()._rail_to_world(P, D.pitch(P)), D.lever_place(P, "seated"))
    q = lambda x, y, z: tf.apply(A, [[x, y, z]])[0]
    vv = K.view(img("lever.jpg"), crop(n), 200, 70, 25, w=1100, h=720, fov=25)
    K.shots([(k, v, col[k]) for k, v in F.items() if k in (n, "launch_rail_front")], [vv])
    wt = D._ledge_top(0.0)
    K.label_view(vv, [("screw A into this step, wire under its head", (260, 660), q(D.SW_XC - 5, 0, wt - 1)), ("screw B down through here, wire under its head", (760, 60), q(D.SW_XC, 4, wt + 9)),
                      ("screw C holds the foot", (170, 100), q(0, 0, 2)), ("the dart presses here", (930, 400), q(D.SW_X, 4, D.SW_H - 1))], size=22)


def _rod(a, b, r):
    a, b = [float(x) for x in a], [float(x) for x in b]
    v = [q - p for p, q in zip(a, b)]
    L = math.sqrt(sum(x * x for x in v))
    from cad.parts import launch_d54 as D
    import numpy as np
    return prim.place(prim.cyl(r, L), tf.mul(tf.T(*a), D._z_to(np.array(v) / L)))


def main(argv=None):
    """stages.py 3 4: these stages (every plate is written, checked and sliced again, also when only a text changed)."""
    a = argv or sys.argv[1:]
    fn = os.path.join(STAGES, "plates.json")                  # what is on every plate, time, weight: read by tools/assumptions.py and tools/pack.py
    for k in a:
        r = globals()[f"stage{k}"]()
        if k == "0":
            continue
        d = json.load(open(fn)) if os.path.exists(fn) else {}
        d[k] = {n: dict(material=q["plate"].material, time_h=q["slice"]["time_h"], grams=q["slice"]["grams"], infill=q["plate"].infill,
                        layer=q["plate"].layer, brim=any(i.brim for i in q["plate"].items), supports=any(i.support for i in q["plate"].items),
                        **({"low": q["low"]} if q.get("low") else {}),
                        items=[dict(name=i.name, qty=i.qty, volume_mm3=round(i.solid.volume(), 1), model=list(i.model or (i.name,))) for i in q["plate"].items]) for n, q in r.items()}
        with open(fn, "w") as fh:
            json.dump(dict(sorted(d.items())), fh, indent=1)
        # write_plate writes bare shapes; this puts plastic, 100 % and brim back INTO the files (24 Dec: a run only for the text had taken them out)
        old = os.path.join(STAGES, "../../docs/next_version/faster_print/old_files.py")
        subprocess.run([sys.executable, old, "make", f"stages/{k}_"], check=True)


if __name__ == "__main__":
    main()
