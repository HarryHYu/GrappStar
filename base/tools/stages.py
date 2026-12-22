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
                      ("7: sled in the rail", (1290, 60), (300, 0, 40))])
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
        ("b", ["One of the two one-way bearings (the steel ring 47 mm wide, 20 mm hole).", "2 screws M3 x 8 and 2 brass inserts M3.",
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
            "**Screws.** Melt the 2 inserts into the block (soldering iron 220 C, slowly, level with the surface). Put the strap on it, the square lug in the square hole, and "
            "drive in 2 screws M3 x 8. The heads must disappear in the strap and the strap must sit tight. Count your M3 x 8 screws: the whole base needs about 85, the dart 5.",
            "**Rail and sled.** Push the piece with the teeth through the piece of rail, teeth down. It must fall through by its own weight.",
        ]),
        ("h", "Write down and send"),
        ("t", [["Test", "one dot", "two dots", "three dots", "best one"],
               ["1  round holes", "", "", "", ""], ["2  six sided holes", "", "", "", ""], ["3  small holes for filament", "", "", "", ""],
               ["4  bearing in the rings", "", "", "", ""], ["5  plug in the bearing", "fits / too tight / too loose", "", "", ""],
               ["6  screws and lug", "fits / too tight / too loose", "", "", ""], ["7  sled in the rail", "falls / slides / sticks", "", "", ""],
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
    words = dict(motor_shaft="the black shaft with the flat round foot", motor_puck="the loose ring between disc and shaft",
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
        ("img", img("explode.jpg"), 128, "All the parts in the order they go on. The numbers are used in the steps."),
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
        ("b", ["6 screws M3 x 8 (4 more if the disc is screwed on as well) and 6 brass inserts M3.",
               "The small screws that held the steel cover.",
               "A few short pieces of PLA filament (1.75 mm), cut 37 mm long.",
               "A wooden board about 40 x 20 cm (a shelf, a chopping board) and 4 wood screws 3 mm thick.",
               "A kitchen scale, some books, the 12 V battery with its fuse, vaseline or the old grease, a soldering iron."]),
        ("h", "Put it together"),
        ("n", [
            "**Check sheet first.** Lay the thin sheet on the open gearbox, the word UP on top, its small notch at the long can. All screw "
            "holes must line up and the white wheel must be free inside the big hole. If not, stop and send a photo from straight above.",
            "Melt the 6 inserts into the front face of the new cover (1), the face without the big round hollow. They sit flush with the face.",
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
            "Slide the motor plate (5) over the shaft onto the cover, flat side to the cover, foot down with the long can pointing away to the side. 6 screws M3 x 8.",
            "Screw the foot of the plate onto the board with the 4 wood screws, about in the middle of the board.",
        ]),
        ("img", img("section.jpg"), 105, "Cut through the middle: the wheel (white) turns the disc (blue), the ring (yellow) and the shaft (dark)."),
        ("box", "**Safety.** This motor does not stop for a finger. While the battery is connected nobody touches the shaft, the arm or the "
                "wheel, sleeves and hair tied back. Connect the battery last and take it off before you touch anything. Always through the fuse."),
        ("h", "Test 1: does it turn"),
        ("n", ["Nothing on the shaft yet. Hands away. Connect the battery for five seconds.",
               "The shaft turns evenly, no clicking, no scraping, and the cover does not get warm. Swap the two wires: it turns the other way.",
               "Put a piece of tape on the shaft as a flag and count the turns in 30 seconds."]),
        ("h", "Test 2: how strong is it"),
        ("img", img("test.jpg"), 105, "The arm is level when it touches the scale."),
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


def main(argv=None):
    a = argv or sys.argv[1:]
    for k in a:
        globals()[f"stage{k}"]()


if __name__ == "__main__":
    main()
