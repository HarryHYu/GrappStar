"""Build the test stages (base/stages/*): prints, real slices, pictures and the build sheets.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.stages 0 [1 2 ...]
"""
from __future__ import annotations

import json
import math
import os
import sys

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                       # noqa: E402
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
              "card does the measuring: you lay the open motor in it and take three photos. The round holes in the card are "
              "at known places, so all the sizes can be worked out from the photos. You do not have to measure anything."),
        ("h", "Print"),
        ("t", [["File", "Material", "Settings", "Time and weight"],
               ["measuring_card.3mf", "any PLA, one colour, best white or another light colour", "0.2 mm layers, no support, as it lies",
                f"about {hm(sl['time_h'])}, {sl['grams']:.0f} g"]], [42, 52, 48, 32]),
        ("p", "No time to print? measuring_card_paper.pdf has the same dots for a normal paper printer. Print it on A4 at "
              "100 percent (not \"fit to page\") and check the 100 mm line on it with a ruler."),
        ("h", "Get the motor ready"),
        ("n", ["Unplug the motor from everything.",
               "Take off the flat round steel cover (the small screws round its edge). Keep the cover and the screws.",
               "Wipe the grease off the top edge of the gearbox and off the top of the white wheel, so the edges can be seen. "
               "Leave the grease in the teeth.",
               "Lay the card on a table that has another colour than the card: a white card on a dark table, a dark card on "
               "white paper.",
               "Lay the motor in the big opening of the card, open side up, with the long round can pointing out through the "
               "open end. The motor may not cover the four big holes in the corners."]),
        ("h", "Take the photos"),
        ("p", "Normal camera (1x), no zoom, no flash, about 40 cm away. The whole card must be in every photo, sharp, with no "
              "bright reflections on the wheel. **Do not move the card or the motor between photos 1, 2 and 3.**"),
        ("imgs", [(img("photo_top.jpg"), "Photo 1: from straight above."), (img("photo_left.jpg"), "Photo 2: from the left, about half way down."),
                  (img("photo_front.jpg"), "Photo 3: from the front, about half way down.")], 174),
        ("n", ["From straight above.", "From the left side, leaning about half way down.", "From the front (the closed end of the card), about half way down.",
               "Now lay the steel cover (inside facing up) and its screws in the opening. One photo from straight above.",
               "Hold the white wheel with two fingers and try to lift it straight up, turning it a little. If it comes out "
               "easily, lay it upside down in the opening and take one photo from straight above, then put it back. If it "
               "does not come out easily, leave it in."]),
        ("p", "The pictures above are drawn by a computer to show the idea. Your motor will look a bit different."),
        ("h", "One small test"),
        ("n", ["Put a dot on the white wheel with a marker pen, near its edge.",
               "Hold the motor down, keep fingers, hair and sleeves away from the wheel, and connect it to the 12 V battery (through "
               "the fuse). Count how often the dot comes round in 30 seconds.",
               "Swap the two wires and do it again."]),
        ("h", "Send back"),
        ("b", ["The photos (as they come from the phone, not screenshots).",
               "The two counts from the small test.",
               "Did the wheel lift out easily: yes or no.",
               "Does anything stick up from the wheel besides the pin in its middle? If yes, does it wobble or is it firm?"]),
        ("p", "Then the cover and the disc that touch your motor are made to fit, and stage 2 can be printed."),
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
}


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
            for r in rs:
                ok = (r in ("Low bed adhesion", "Thin fragile part") and brim) or (r == "Floating bridge anchors" and nm in BRIDGES)
                print(f"    slicer about {nm}: {r}" + (" (accepted: " + (BRIDGES[nm] if r == "Floating bridge anchors" else "brim") + ")" if ok else ""))
                assert ok, (pl.name, nm, r)
        num = K.plate_picture(pl, os.path.join(d, "img", pl.name + ".jpg"))
        out[pl.name] = dict(slice=sl, numbers=num, plate=pl, support=sup, brim=brim)
        print(f"  {pl.name}: {sl['time_h']} h, {sl['grams']} g, supports {sup}")
    return out


def _plate_rows(res, words):
    rows = [["File", "Material", "What is on it", "Settings", "Time, weight"]]
    for n, r in res.items():
        pl = r["plate"]
        what = "; ".join(f"{k} = {words[nm]}" + (f" (x{next(i.qty for i in pl.items if i.name == nm)})" if next(i.qty for i in pl.items if i.name == nm) > 1 else "")
                         for nm, k in r["numbers"].items())
        rows.append([n + ".3mf", pl.material, what,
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
    plug, stub, holes, seats = C.plug_solid(), C.stub_solid(), C.hole_bar_solid(), C.seats_solid()
    block, strap, track, runner = C.screw_block_solid(), C.screw_strap_solid(), C.track_solid(P), C.runner_solid(P)
    plates = [
        K.Plate("1a_fit_test_PLA", "PLA", [it("holes", holes), it("seats", seats), it("plug", plug), it("stub", stub), it("block", block), it("strap", strap),
                                           it("track", track, C.R_TRACK), it("runner", runner, C.R_RUNNER, brim=True)], infill="20 %"),
        K.Plate("1b_fit_test_PPACF", "PPA-CF", [it("seats", seats), it("plug", plug), it("stub", stub), it("runner", runner, C.R_RUNNER, brim=True)], infill="40 %"),
    ]
    res = _build(d, plates)
    words = dict(holes="the bar with round and six sided holes", seats="the three thin rings", plug="the plug with a six sided end",
                 stub="the short plug with a rib", block="the block with a square lug", strap="the strap with a square hole",
                 track="a short piece of the rail", runner="a short piece of the sled with teeth")
    # pictures: what goes into what
    from cad.lib import bearings as BR
    brg = prim.tube(23.5, 10.0, 14.0) - prim.box(23.5 - BR.CSK20_OKEY_D, 25, -3, 3, -1, 15) - prim.box(5, 10 + BR.CSK20_IKEY_D, -3, 3, -1, 15)
    ms = [("holes", holes, "#c9ccd1"), ("plug", prim.place(plug, tf.mul(tf.T(0, 14.0, 52), tf.Rx(180))), "#d98a3a"),
          ("seats", seats.translate((150, 0, 0)), "#c9ccd1"), ("brg", brg.translate((150, 0, 26)), "#777c84"),
          ("stub", prim.place(stub, tf.mul(tf.T(150, 0, 82), tf.Rx(180))), "#d98a3a"),
          ("track", prim.place(track, tf.mul(tf.T(255, 0, 0), tf.T(0, 0, -20))), "#c9ccd1"),
          ("runner", prim.place(runner, tf.mul(tf.T(285, 0, 0), tf.T(0, 0, -20))), "#4c86c6")]
    vw = K.view(img("tests.jpg"), (140, 0, 10), 900, -62, 34, w=1500, h=820, fov=24)
    K.shots(ms, [vw])
    K.label_view(vw, [("1 and 2: plug in the holes", (260, 60), (0, 14, 45)), ("4 and 5: bearing and rings", (800, 60), (150, 0, 60)),
                      ("8: sled in the rail", (1290, 60), (300, 0, 40))])
    bl = [
        ("p", "This small print shows how exact your printer really prints, before the big parts are made. Every joint of the base is on it, most "
              "of them in three sizes: one dot is tight, two dots is what the base uses now, three dots is loose. You only push things "
              "together and write down which one feels right."),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
        ("p", "Print 1a now, with the PLA profile you want to use for the big parts. 1b is the same test for the black PPA-CF: print it before the first real "
              "PPA-CF part (dry the filament first: 70 C for 8 hours, or what the bag says; hardened nozzle). The parts of 1a and 1b can be mixed: the "
              "machine has PPA-CF shafts in PLA holes."),
        ("imgs", [(img(p.name + ".jpg"), p.name) for p in plates], 150),
        ("h", "You need as well"),
        ("b", ["One of the two one-way bearings (the steel ring 47 mm wide, 20 mm hole).", "2 screws M3 x 8 and 1 brass insert M3.",
               "A short piece of 1.75 mm filament.", "Nothing else, no glue. Do not file anything: a tight fit is a result too."]),
        ("h", "Test"),
        ("img", img("tests.jpg"), 165),
        ("n", [
            "**Round holes.** Push the round part of the plug into the three round holes. It should turn easily with two fingers and wobble as little as possible.",
            "**Six sided holes.** The end of the plug should slide in by hand without force and turn the bar without much play.",
            "**Small holes.** A piece of 1.75 filament should go through by hand and not fall out by itself.",
            "**Bearing, outside.** First look: the steel ring should have a slot on its outside and one in its hole. If one of them is missing, stop and send a photo. "
            "Then push the bearing into the three rings, the rib of the ring in the slot. It should go in by hand and come out again by hand.",
            "**Bearing, inside.** Push the short plug with the rib into the bearing's hole. Then hold the ring and turn the plug: one way it turns, the other way it grips. "
            "It has to grip at once and hold as hard as you can twist it by hand.",
            "**Screws.** Melt the insert into the wider hole of the block (soldering iron 220 C, slowly, level with the surface). The narrow hole stays empty: there the screw cuts its "
            "own thread in the plastic, like at most places of the base. Put the strap on, the square lug in the square hole, and drive in 2 screws M3 x 8, slowly, only until the head touches. "
            "The heads must disappear in the strap and the strap must sit tight. Then take the screw in the plastic out and put it in again three times: it must still hold.",
            "**Count your M3 x 8 screws.** " + f"The whole base needs {HW.totals(P)['screws']}, the dart 5. Of your 40 brass inserts the base uses {HW.totals(P)['inserts']}, the dart 7 to 9.",
            "**Rail and sled.** Push the piece with the teeth through the piece of rail, teeth down. It must fall through by its own weight.",
        ]),
        ("h", "Write down and send"),
        ("t", [["Test", "one dot", "two dots", "three dots", "best one"],
               ["1  round holes", "", "", "", ""], ["2  six sided holes", "", "", "", ""], ["3  small holes for filament", "", "", "", ""],
               ["4  bearing in the rings", "", "", "", ""], ["5  plug in the bearing", "fits / too tight / too loose", "", "", ""],
               ["6  square lug in the strap", "fits / too tight / too loose", "", "", ""], ["6  screw straight in plastic", "holds / slips / will not go in", "", "", ""],
               ["8  sled in the rail", "falls / slides / sticks", "", "", ""],
               ["Number of M3 x 8 screws you have", "", "", "", ""]], [58, 44, 24, 24, 24]),
        ("p", "**Passed** when two dots is right everywhere, or when one dot also works. Then print the next stage. If another size is better, one table is changed and "
              "all parts are made again with it, so please do not print the big parts before that."),
    ]
    K.sheet(os.path.join(d, "1_fit_test.pdf"), "Stage 1: the fit test", bl)
    return res


def stage2():
    from cad.parts import motor as MO, rig as RG, drum as DR
    P = _P()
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
    note = ("" if measured else "2c, 2d and 2e are still drawn from guesses. Wait with them until the photos of stage 0 have been worked in; "
            "2a and 2b do not depend on the photos and can be printed now.")
    bl = [
        ("p", "This stage joins your wiper motor to the printed parts through the white wheel, and measures how strong the motor is. "
              "No springs and no launcher yet. The printed cover takes the place of the steel cover. Under it a disc sits on the white "
              "wheel and turns with it; a loose ring passes the turning on to the shaft, so nothing jams when the wheel does not sit "
              "exactly in the middle."),
        ("img", img("explode.jpg"), 128, "All the parts in the order they go on. The numbers are used in the steps; the letters below only show where each part lies on its plate."),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
    ]
    if note:
        bl.append(("p", note))
    bl += [
        ("p", "Print 2a to 2d in PLA first. If everything fits and the test is passed, print 2e (the same parts in PPA-CF) and swap them in. "
              "2e: dry the filament first (70 C for 8 hours, or what the bag says)."),
        ("imgs", [(img(p.name + ".jpg"), p.name) for p in plates[:3]], 174),
        ("imgs", [(img(p.name + ".jpg"), p.name) for p in plates[3:]], 116),
        ("h", "You need as well"),
        ("b", ["3 screws M3 x 8 (4 more if the disc is screwed on as well) and 3 brass inserts M3.",
               "The small screws that held the steel cover.",
               "A few short pieces of PLA filament (1.75 mm), cut 37 mm long.",
               "A wooden board about 40 x 20 cm (a shelf, a chopping board) and 4 wood screws 3 mm thick.",
               "A kitchen scale, some books, the 12 V battery with its fuse, vaseline or the old grease, a soldering iron."]),
        ("h", "Put it together"),
        ("n", [
            "**Check sheet first.** Lay the thin sheet on the open gearbox, the word UP on top, its small notch at the long can. All screw "
            "holes must line up and the white wheel must be free inside the big hole. If not, stop and send a photo from straight above.",
            "Melt the 3 inserts into the front face of the new cover (1), the face without the big round hollow. They sit flush with the face.",
            "Grease the teeth of the white wheel and the worm again.",
            "Put the drive disc (2) on the white wheel. The pin in the middle of the wheel goes into the middle hole" +
            (", the second pin of the wheel goes into the slot beside it. The disc must lie flat on the wheel." if crank else ". The disc must lie flat on the wheel."),
            ("If the second pin is loose, or if you want to be sure: " if crank else "The wheel has no second pin, so the disc is screwed on: ") +
            "push the drill guide into one of the four screw holes of the disc and drill 6 mm deep with a 2.5 mm drill (tape round the drill "
            "as a mark). Screw in an M3 x 8. Do the other three the same way. Clean out all the chips.",
            "Lay the loose ring (3) on the disc: the two blocks of the disc go into its two slots. Then the shaft (4), its two slots over the "
            "two blocks of the ring. A little vaseline on all the faces that slide.",
            "Slide the new cover over the shaft down onto the gearbox and put the old cover screws back. Turn the shaft by hand while you tighten "
            "them: it must stay as easy as before.",
            "Pull the shaft up and push it down. It should move between 0.3 and 1.2 mm. More: take the cover off and put a thin ring on the shaft (0.4 "
            "or 0.8 mm). None at all: write that down, the cover then has to be a little thicker.",
            "Slide the motor plate (5) over the shaft onto the cover, flat side to the cover, foot down with the long can pointing away to the side. 3 screws M3 x 8. (A plate from the older file has 6 holes: it is just as good, use every second one.)",
            "Screw the foot of the plate onto the board with the 4 wood screws, about in the middle of the board.",
        ]),
        ("img", img("section.jpg"), 96, "Cut through the middle: the wheel (white) turns the disc (blue), the ring (yellow) and the shaft (dark)."),
        ("box", "**Safety.** This motor does not stop for a finger. While the battery is connected nobody touches the shaft, the arm or the "
                "wheel, sleeves and hair tied back. Connect the battery last and take it off before you touch anything. Always through the fuse."),
        ("h", "Test 1: does it turn"),
        ("n", ["Nothing on the shaft yet. Hands away. Connect the battery for five seconds.",
               "The shaft turns evenly, no clicking, no scraping, and the cover does not get warm. Swap the two wires: it turns the other way.",
               "Put a piece of tape on the shaft as a flag and count the turns in 30 seconds."]),
        ("h", "Test 2: how strong is it"),
        ("img", img("test.jpg"), 96, "The arm is level when it touches the scale."),
        ("n", ["Test 1 showed which way the shaft turns with which wires. Choose the wires so that the arm will turn DOWN onto the scale "
               "on the side shown in the picture (the other way it bumps into the thick pin of the plate).",
               "Slide the test arm onto the shaft and push THREE pieces of filament through the holes of its round part and the shaft.",
               "Touch the battery for a blink, again and again, until the arm points to the scale's side and is about level.",
               "Build up books and the kitchen scale on the board until the scale is just under the end of the arm. A few centimetres above or below "
               "level make no difference.",
               "Set the scale to zero. Hands away. Connect the battery for ONE to TWO seconds, read the scale, disconnect. The motor stops "
               "against the scale; more than two seconds makes it hot.",
               "Do this three times with a minute between. Write down the highest number each time."]),
        ("t", [["The scale shows", "What it means"],
               ["2.6 kg or more, or the three pieces of filament snap", "Strong enough for three springs with plenty to spare."],
               ["1.8 to 2.6 kg", "Good for two springs. For three, the small gear has to be changed first (send the number)."],
               ["less than 1.8 kg", "Send the number. The small gear gets fewer teeth: slower, but stronger."]], [70, 104]),
        ("p", "The filament is the fuse of the whole machine: if something jams, it snaps before a gear or the motor breaks. Push the old pieces "
              "out with a new one. In normal use there are two pieces, not three."),
        ("h", "Test 3: does it hold"),
        ("p", "With the battery off, press on the end of the arm by hand. It must not turn, only move a few millimetres. That is the worm in the motor "
              "holding. The whole machine relies on this."),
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
        K.Plate("3c_soft_fingers", "TPU", [K.Item("soft_finger", parts["winch_finger_drum"].solid, parts["winch_finger_drum"].print_tf, 2)]),
        K.Plate("3d_winch_final", "PPA-CF", core() + [it("winch_gear")]),
    ]
    res = _build(d, plates)
    words = dict(winch_frame="the frame with three walls", hand_crank="the hand crank", winch_shaft="the shaft with the coarse screw",
                 winch_collar="the collar with six teeth", winch_drum="the drum", winch_bushing="the round bearing plate",
                 soft_finger="the soft rubbing fingers", winch_gear="the winch gear (for stage 5)")
    _stage3_pictures(P, img)
    y = W.N(P)["y"]
    free = 360.0 * W.TRAVEL / W.LEAD
    grams = P.D51["reel"]["peel_n"] / 9.81 * 1000.0 * W.R_FULL / 21.0      # 1 m of line on the drum: it leaves at r 21
    bl = [
        ("p", "The winch pulls the line in and also has to let it go in an instant when the dart flies. A collar on a coarse screw does both: turn the "
              "shaft one way and the collar walks into the drum's six teeth and takes it along, turn it the other way and the collar walks out again "
              "and the drum spins freely. This stage shows by hand that it works, without motor and without springs."),
        ("img", img("explode.jpg"), 150, "All the parts in the order they go together. The numbers are used in the steps; the letters below only show where each part "
                                        "lies on its plate."),
        ("h", "Print"),
        ("t", _plate_rows(res, words), [43, 18, 55, 32, 26]),
        ("p", "Print 3a, 3b and 3c first and do all the tests with them. 3a and 3c are final parts. When everything works, print 3d (the same parts in PPA-CF, dry "
              "the filament first) and do tests 1 and 2 once more with them: these are the ones that stay in the machine."),
        ("imgs", [(img(p.name + ".jpg"), p.name) for p in plates], 174),
        ("h", "You need as well"),
        ("b", ["1 screw M3 x 8. No brass insert.",
               "The line of the dart (braided, about 1 mm thick), 6 m or more.",
               "A piece of board about 18 mm thick, 30 cm or longer, and 2 wood screws 3 mm thick and 20 to 30 mm long.",
               "A kitchen scale and two small bags with rice or coins, one weighing 30 g and one 120 g.",
               "A full 2 litre bottle, a thick glove, vaseline."]),
        ("h", "Put it together"),
        ("n", [
            "Push the two soft fingers (1) onto their pegs inside the frame (2), right down to the wall. They look the same and are the same.",
            "Push the end of the line from the groove of the drum (3) through the small hole into its big hole. Tie a thick knot (a figure of eight, twice) and pull it back "
            "until it sits in its pocket. Nothing may stick into the big hole.",
            "A thin film of vaseline on the screw and on the round parts of the shaft. None on the soft fingers and where they rub: they need the friction.",
            "Hold the drum in the wide space of the frame, its six teeth towards the narrow space, and the collar (4) in the narrow space, teeth to teeth.",
            "Push the shaft (5) in from the wide side, six sided end first: through the drum, then turn it so that the collar climbs onto the coarse screw, "
            "then through both walls until the six sided end sticks out on the other side.",
            "Round bearing plate (6) over the thick end of the shaft, its small peg into the hole in the wall, 1 screw M3 x 8 straight into the plastic. Stop when the head touches.",
            "Hand crank (7) onto the six sided end. Turn it slowly: nothing may scrape.",
        ]),
        ("h", "Test 1: in and out"),
        ("p", f"Look at the crank from its side. Turn it counter-clockwise: after at most {free / 360:.2f} of a turn (about a seventh) the collar has walked into the drum and the drum turns "
              "along. Turn it clockwise: after the same bit of turning the collar has walked out and the drum stands still. Do it 30 times, slowly and fast. "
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
        ("img", img("bench.jpg"), 108, "The line leaves the TOP of the drum and runs over the board."),
        ("p", "Lay the board flat on the table and screw the frame with its front wall to the end of the board: 2 wood screws through the two holes in the front wall. The side with the crank "
              "must be level with the side of the board and of the table, so that the crank can swing past them. Weigh the board down with books. Lead the line over the far end of the board (stick a piece of tape on "
              "the edge) and tie it to the full 2 litre bottle on the floor. Lift it half a metre with the crank and let it down again slowly, three times. No cracking, no jumping teeth, the frame does not bend. **Keep your feet away from under the bottle and never let the crank go "
              "while the bottle hangs: it spins back.** (Later the motor holds it.)"),
        ("h", "Send back"),
        ("t", [["Test", "Result"], ["1  30 times in and out", "all / failed how often"], ["2  120 g pulls the line off", "yes / no"], ["2  30 g stays", "yes / no"],
               ["2  after a jerk", "tidy / loose loops"], ["3  5 m wound on", "tidy / jumps over the rim"], ["4  2 kg up and down", "yes / what happened"],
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
    crank = prim.place(D.crank_solid(P), tf.mul(tf.T(W.U_D, W.GEAR_HUB_Y0 - 0.5 + 12.5 - Y0, w_d), tf.Rx(90), tf.Rz(-55)))
    off = {"winch_frame": (0, 0, 0), "winch_finger_drum": (120, -10, 60), "winch_finger_collar": (120, -10, 60), "winch_collar": (0, -6, 72), "winch_drum": (0, 12, 72),
           "winch_shaft": (0, 175, 0), "winch_bushing": (0, 62, 0)}
    ms = [(k, A[k].translate(o), col[k]) for k, o in off.items()] + [("crank", crank.translate((0, -45, 0)), "#d97a00")]
    vw = K.view(img("explode.jpg"), (-215, 28, 62), 1000, -128, 28, w=1500, h=950, fov=25)
    K.shots(ms, [vw])
    c = lambda k: [0.5 * (a + b) + o for a, b, o in zip(*prim.bbox(A[k]), off[k])]
    K.label_view(vw, [("1  soft fingers", (1010, 60), c("winch_finger_collar")), ("2  frame", (760, 880), (-222, 0, 22)), ("3  drum", (420, 60), c("winch_drum")),
                      ("4  collar", (740, 40), c("winch_collar")), ("5  shaft", (130, 240), c("winch_shaft")), ("6  bearing plate", (330, 700), c("winch_bushing")),
                      ("7  hand crank", (1330, 420), (W.U_D + 60, -160, w_d - 86))])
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


def _rod(a, b, r):
    a, b = [float(x) for x in a], [float(x) for x in b]
    v = [q - p for p, q in zip(a, b)]
    L = math.sqrt(sum(x * x for x in v))
    from cad.parts import launch_d54 as D
    import numpy as np
    return prim.place(prim.cyl(r, L), tf.mul(tf.T(*a), D._z_to(np.array(v) / L)))


def main(argv=None):
    a = argv or sys.argv[1:]
    for k in a:
        globals()[f"stage{k}"]()


if __name__ == "__main__":
    main()
