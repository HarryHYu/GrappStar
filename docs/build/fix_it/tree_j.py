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
