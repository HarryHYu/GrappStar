"""Part J: second ways to a page, after fresh helpers had tried to find 30 described faults by tapping (see README, "Can a stranger find it?")."""
from tree_i import *
def item(menu, t, pic, go, at=None, fault=True):
    L = N[menu]["items"]; d = {k: v for k, v in dict(t=t, pic=pic, go=go).items() if v}; d.setdefault("pic", None); L.insert(len(L) if at is None else at, d)
    if fault: FAULTS.append((t, go, N[menu]["t"]))
def rename(menu, old, new):
    x = next(x for x in N[menu]["items"] if x["t"] == old); x["t"] = new
    for k, (t, g, m) in enumerate(FAULTS):
        if t == old and m == N[menu]["t"]: FAULTS[k] = (new, g, m)
# never "by hand" before the question whether a motor is inside
Q("ev_d0", "Is a motor already inside the dart?", ["A motor holds its shaft: turning it by hand breaks the small gears.", "Rolls of card in place of the motors: answer No."], "f_lid", "ev_d1", "f_lid", [("P10", "**Do not swing them by hand any more, that breaks the gears.**")], pic="v_08")
Q("ev_g0", "Is a motor already inside the dart?", ["With a motor inside never move the leg by hand: it breaks the small gears.", "Rolls of card in place of the motors: answer No."], "ml2", "ev_g1", "ml2", [("P10", "**Do not swing them by hand any more, that breaks the gears.**")], pic="v_12")
for a, b in (("ev_d1", "ev_d0"), ("ev_g1", "ev_g0")):
    for x in N["m_eve"]["items"]:
        if x["go"] == a: x["go"] = b
    FAULTS[:] = [(t, b if g == a and m == N["m_eve"]["t"] else g, m) for t, g, m in FAULTS]
# printing
item("m_print", "The thin rim (brim) does not come off", "s_plate", "sr_brim", 1)
item("m_print", "Launcher: the steel ring does not go in", "w_brake", "pg3", 5)
item("m_print", "The small red screw does not fit its key", "v_key", "fs_s", 6, False)
# dart
item("m_mech", "A part does not fit, or the lid does not go down", "d16", "m_fit", 0, False)
item("m_mech", "An arm wobbles sideways on its shaft", "v_12", "e2_ar", 4)
item("m_eve", "A drill comes off its arm", "d14c", "mo1")
N["e2_dr"].update(still="mo1", sl="The bent wire hangs out")
item("m_gard", "Its page shows a word in capitals", "t_wifi", "m_word", None, False)
rename("m_dart", "First ten minutes with its battery", "The new black dart: first ten minutes with its battery")
# garden
item("m_spull", "It is the small red screw with the hand key", "v_key", "fs_s", 0, False)
rename("m_small", "The small screw and its key, first hour", "The small red screw and its hand key")
N["sd_br"]["do"][1] = "Take the other drill, in a second place. It turns the other way: two dents right, one dent left."
# launcher
for x in N["m_base"]["items"]:
    if x["go"] == "m_ref": x["t"] = "It refuses a command and shows a word in capitals"
    if x["go"] == "m_flt": x["t"] = "It stopped and shows a word in capitals (DART_STUCK, STALL ...)"
FAULTS[:] = [({"The launcher refuses: a word in capitals": "It refuses a command and shows a word in capitals", "The launcher stopped with FAULT": "It stopped and shows a word in capitals (DART_STUCK, STALL ...)"}.get(t, t), g, m) for t, g, m in FAULTS]
rename("m_base", "The computer does not find the launcher over USB", "The computer does not find the launcher, or its text window stays empty")
N["m_ref"]["note"] = "Your word is not here? Look in the other list: the launcher stopped."; N["m_flt"]["note"] += " Your word is not here? Look in the other list: the launcher refuses a command."

# after the second round of walks (faults 31 to 60); no walk has tested these yet
# our papers do not say if a loaded launcher may shoot while a loop hangs over the drum's rim: so no shot, no hand
N["L9_f"].update(no="ask_s", dk="ask_s")
N["ld_shoot"]["do"].insert(2, "Look from 2 m at the drum: a loop of rope hangs over its rim? <b>Do not shoot, no hand goes in.</b> Everybody back, ask for help.")
rename("home", "Small tests: drill, garden, table, sand, webcam", "Small tests: drill, garden, sand, webcam, electronics evening")
item("m_om", "The fuse in the battery lead is blown", "t_fuse", "ee_fu")
rename("m_dart", "Garden test: the dart did not do its job", "Garden test: trouble with the dart or its rope")
item("m_laun", "The rope is caught on a root or a stone", "t_field", "gr_s")
N["pw1y"]["do"][2] = "Dummy dart too light: print it again, else the distances are wrong. A launcher part too light: do not use it, print it again."
# the student's morning page shows this page for a burning printer too
N["x_fire"]["do"][1] = "<b>Call 000.</b> Say what burns: a lithium battery, or the 3D printer."

# two things that look alike: only the six dangerous pairs of the list, on one page
E("alike", "Two things look alike: mark these six today", [
    "<b>Plastic body or strong black body?</b> All parts fit both. Battery cells go only into the strong black one. Write TEST on the plastic one.",
    "<b>Socket with 2 pins or 3 pins?</b> The ON plug goes only into the one with 2. Bright paint on the plug and on that socket.",
    "<b>Dummy battery or real cell?</b> Same size. The dummy is printed and light, 10 g. Write DUMMY on it. No real cell in the open box.",
    "<b>Two small boards the same?</b> Perhaps the voltage converters. One gives 8.0 volts, the one for the dart 5.04. Not sure which? Measure each one alone, before you join it. Tape on both, with the number: 8 volts kill the small computer.",
    "<b>Launcher parts, plain or strong black?</b> Yoke, sled, pins, axle, sleeve, keys. Plain ones can break with the first spring. A big S by pen on each black one.",
    "<b>Charger: LiPo 3S or LiIo 2S?</b> Flat pack: LiPo 3S. Round cells: LiIo 2S. The wrong one can start a fire. A second person reads it aloud.",
    "<b>Your two are not here?</b> Do not guess. Tap Still wrong and send a photo of both side by side."],
    [("LK", "**Plastic dart body / strong black body**"), ("LK", "every part of one fits the other"), ("LK", "**ON plug's socket (2 pins) / charge socket (3 pins)**"), ("LK", "dummy is printed plastic, light (10 g)"), ("LK", "**Small converter set to 8.0 V / the dart's one set to 5.04 V**"), ("LK", "8 V on the 5 V line kills the small computer"), ("LK", "plain yoke at its limit already with one spring: can break while drawn"), ("LK", "pen: a big S on each black one."), ("LK", "round cells overcharged, fire"), ("LK", "read aloud by the second person")])
item("m_dart", "Two things look alike: which is which?", "d_lr", "alike")
item("m_lr", "Two things look alike: which is which?", "d_lr", "alike", None, False)

# a print that stopped before its end
E("rp_stop", "The print stopped before the end", [
    "Let the plate cool, then take everything off.",
    "<b>A piece with its full height is good.</b> Keep it. The half ones are waste: no glue, do not use them.",
    "Print only what is missing: open the file again, click each piece you do not need, press Delete, slice.",
    "File 01a: nothing is whole before the last minutes, print it again. File 01b: the small plate and the flat plough can be good.",
    "Why? Look at the printer's screen and send a photo of it. Next time: start in the morning, somebody at home and awake until it ends."],
    [("RF", "a print that stops before leaves nothing whole"), ("RF", "The small plate is whole after 45"), ("RF", "Print only what is missing: open the file again, click each piece you do not need, press Delete, slice."), ("SFW", "**Somebody is at home and awake until the print ends.** Big plates start at 7 in the morning.")], pic="s_plate", still="sr_lay2")
item("m_print", "The print stopped half way, or in the night", "s_plate", "rp_stop", 2)
item("m_sprt", "The print stopped half way, or in the night", "s_plate", "rp_stop", None, False)
# the drills turn the wrong way: one tap from the list of the dart, not hidden behind wires and battery
item("m_mech", "The drills screw out, not in", "d15b", "m_wrong2", 1)

# the day after a failure (three tired readers of another team): the drill's no, and a part that broke while its supports came off
E("sd_no", "This is a NO. That is a result", [
    "The number counts. Write the mm, also 0. Photo of the page into the chat.",
    "Look once. Two dents: turn right. One dent: turn left. Turned the other way, or the point broken? Then nothing is decided yet.", "All the ground dry, also the bed? <b>Too dry to say. Water one spot (one can, two evenings before) and try again.</b>",
    "Enough for today. Another day: <b>the other drill, a second place, 1 kg, 5 tries.</b> Page 6 of the thin folder.",
    "Never push harder than 1 kg to get a yes. Print no strong black parts and no launcher now."],
    [("EW", "In mm along the drill. Not in at all is 0."), ("PN", "right way round (two dents: right, one dent: left)? Point not broken? Then the other drill, in a second place."), ("PN", "**At 1 kg: 5 tries beside the bed, 5 in it.**"), ("DG", "Too dry to say. Water one spot (one can, two evenings before) and try again."), ("BI", "Never push harder than 1 kg."), ("PN", "**the strong black dart parts**"), ("PN", "**all launcher plates, also the key test:**")], risk="dig", kind="ok", pic="d_bite", still="sd1")
N["sd_no"].update(ol="Written down. Back to the start", sl="Check it step by step")
item("m_sdrill", "The drill did not go in at all", "d_bite", "sd_no", 1)
N["gbt3"].update(still="ask", ol="Understood. Back to the start", sl="We did all that")
E("sup_br", "That happens. Keep both bits", [
    "<b>A thin tongue</b> of the lid or a tray: tape it, build on.",
    "<b>Body, arm, leg, shaft, cap or drill:</b> it carries load. Do not glue it, print that one again. The files lie in the print folder, in <b>spare_dart_pieces</b>.",
    "Look at the sheet <b>00_THIS_BROKE</b> there first: most breaks need no new print.",
    "Next time: glasses on, pull the support sideways, in small pieces."],
    [("ON", "tape over the lid, build on"), ("PH", "If something snaps, keep the piece and photograph the broken face."), ("RF", "most breaks need no new print."), ("PH", "its wide ends are only 2 mm thick, snap supports off sideways")], pic="d16", still="ev_k")
N["sup_br"].update(sl="Which part was it?")
item("m_print", "It broke when I took the supports off", "d16", "sup_br", 3)
N["ev_k"]["t"] = "What broke?"

# six days with only the phone page: two accidents that had no page
E("no_scale", "What works without a scale", [
    "<b>Kitchen scale broken:</b> no drill, no nail. Without it nobody knows the push.",
    "<b>Luggage scale broken:</b> build one from a round stick, thread and water bottles. Sheet <b>PULL_WITHOUT_A_SCALE</b>, in First_week.zip, folder sheets. It needs a kitchen scale and an hour.",
    "Both broken: today a print, photos, or put the plastic dart together."],
    [("BI", "one drill, a kitchen scale"), ("PWS", "Pull on the middle of a stick and it bends"), ("PWS", "30 minutes to build, 30 to mark.")], pic="s_screw", still="ask")
E("no_adult", "Stop now. No pull and no dig without the adult", [
    "Cord slack, then off. Hands away. A piece in the ground stays there.",
    "Write down what you have and <b>stopped</b> beside the round.",
    "Another day, with the adult: the <b>whole round</b> again, new number. Both rounds stay on paper."],
    [("GY", "**Only one person came?** No pulls today."), ("GY", "do the whole round again with a new number. **Both rounds go to the reader.**")], kind="stop", pic="s_cord", still="ask")
item("m_small", "The scale is broken", "s_screw", "no_scale")
item("m_small", "The adult has to go", "s_cord", "no_adult")
