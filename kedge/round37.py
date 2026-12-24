"""What the dart's sheets say differently for print round 10 (the pack folder pack_v38). For every other folder the sheets keep their words,
so round 9's sheets come out the same when they are made again. The scripts keep "37" in their names, the CAD does too."""
import os, re
WARN_DRILLS = "The new drills only fit the new body. Do not put them on the first plastic body."
WARN_WAIT = "Do not print the black parts and the covers before the five measurements are in."
WAIT = "WAIT_for_the_five_sizes"                                   # the folder in pack_v38 for the three files of this round: only there, so nobody prints them too early
PRINT_NOW = {"A_PPA-CF_real": "round10_strong_black_parts_PPA-CF", "C_PETG_case": "round10_covers_PETG", "E_PLA_augers": "round10_drills_PLA"}
MEASURE = [["Measure on the first plastic dart", "Drawn size (mm)", "Yours"], ["Small six-sided piece, from flat side to flat side", "5.50", ""], ["Thick round shaft, across the round part", "9.00", ""],
           ["Top cover (the one with the long groove), width at the end that stood on the bed", "26.20", ""], ["Lower tray, width", "22.00", ""], ["Body, between the two long walls", "22.30", ""]]
MEASURE_ALSO = "Write down two more things: how much you had to file out of the leg's six-sided hole until the small piece went in (measure flat to flat before and after), and whether a drill caught at the tail corner when the arm swung out."
NEW = ("New in round 10: the thread of the drills is thinner (13 mm across, it was 16) and the drills are 4 mm longer. The body has a slope on both tail corners, so the drills swing out freely. "
       "The covers, the lower tray and the leg's six-sided holes have a little more room. The ceilings over the motors are raised, so less support has to come out. All other parts are the same as before.")
SAY = dict(frame="big body (frame)", tail_plate="tail cover", deck="lower tray", deck2="upper tray", leg_carrier="holder of the leg motor", cover_top="top cover", cover_belly="belly cover", hatch="lid", nose="soft nose",
           cell_pad_1="battery clamp 1", cell_pad_2="battery clamp 2", cap_L="left hinge cap", cap_R="right hinge cap", drill_leg_L="left drill arm", drill_leg_R="right drill arm", coupler_L="round shaft", coupler_R="round shaft",
           leg_coupler_L="small six-sided piece", leg_coupler_R="small six-sided piece", drill_leg_L_auger="left drill", drill_leg_R_auger="right drill", righting_leg="righting leg")     # plain names, no part codes
# The printed handle of the ON plug, which cannot enter the wide socket: one sentence, one place. Empty = no guide speaks of it. It is printed by runsheet37 (step 4.5),
# wireguide37 (page "Sockets, motors and capacitor") and docs/build/make_electronics.py (step D6), right after the try with no cells in.
PLUG_HANDLE = ("Now put the loop plug into its small printed key (file on_key_x3_PLA.3mf and the fix sheet, in the folder docs/review/attack_wiring/plug_key) and try again, also turned over: it must stop before it goes in. "
               "From now on use the loop plug only in its key. The key fills the charge socket: key in, the dart is ON and the cap is off; key out, the cap is on.")
# The repairs of the attack on the wiring (docs/review/attack_wiring), for round 10's sheets only: (old words, new words), each old one stands exactly once in the sheet's text
RUN = [
    ("The thin metal strip with wire 2 waits beside them. ", "The thin metal strip waits beside them: wire 2 on the outer end of its tab, then Kapton tape over the tab's face that will look at cell 1. "),
    ("until then hold a socket with two fingers when you pull its plug.", "until then hold a socket with two fingers when you pull its plug. <b>Now, with NO cell in: push the loop plug gently at the 3-pin socket, both ways round, at both ends. It must not go in: later it would short a bare cell there.</b> "
     "It goes in even a little? No cells before that socket has a cap that cannot fall off. " + (PLUG_HANDLE + " " if PLUG_HANDLE else "") + "Paint the loop plug and the 2-pin socket the same bright colour. From now on a cap of tape or heat shrink sits on the 3-pin socket, except for charging and measuring."),
    ("Then the bench supply OFF, its clips OFF,", "Set the video sender to its lowest power (25 mW) and to your channel now: later you cannot reach its button. Then the bench supply OFF, its clips OFF,"),
    ("the bare ends of 8 and 12 taped. Lay wires 3 and 4 aside. Cell 1 from above, base", "the bare ends of 8 and 12 taped, the cap on the 3-pin socket. <b>First a ring of Kapton tape round the button of each cell, over the whole rim, only the button free: the rim is minus, and the strip and the rear plate reach across it.</b> Two layers; the fix sheet has the ring to cut out in its true size. "
     "Bare metal beside a button: do not use that cell. Lay wires 3 and 4 aside. Cell 1 (the one with the better skin) from above, base"),
    ("VOLTAGE CHECK, meter on volts, 20 V range, one probe after the other:", "VOLTAGE CHECK, heat shrink on the probe tips, red lead in the meter's V socket, 20 V range, one probe after the other:"),
    ("Then tape over the 3-pin socket and over the battery board's pads. From now on both are live,", "Then the cap back on the 3-pin socket, tape over the battery board's pads. Wait 5 minutes: both cells stay cold. One gets warm: take it out at once. From now on both are live,"),
    ("Both decks slide in from the tail TOGETHER (loop plug OUT, the tape still over the 3-pin socket and the battery board's pads):", "One layer of Kapton tape over wires 3, 4 and 6 on the cells, and a finger along deck 1's underside: no sharp point. Both decks slide in from the tail TOGETHER, never by force (loop plug OUT, the cap on the 3-pin socket, tape over the battery board's pads):"),
    ("the cover never pushes it.", "the cover never pushes it. Then measure pin 3 to pin 1 once more: the same volts, the cells cold."),
    ("solder them to the XIAO's 5V and GND pads. ", "solder them to the XIAO's 5V and GND pads. Kapton tape over 8 and 12 onto the deck, 10 mm from their pads, and over the four motor wires at the front. "),
]
PICTURES = [
    ("until 1 mm still stands out.", "until 1 mm still stands out. **Now, with no cell in:** the loop plug must not go into the 3-pin socket. Try it as the run sheet says, then put the cap on that socket."),
    ("**7:** cell 1 (front), flat end to the spring.", "**7:** first a ring of Kapton tape round the button of each cell, over the whole rim: the rim is minus. Cell 1 (front), flat end to the spring."),
    ("Third build: both together, wired. Tape over the 3-pin socket and the battery board's pads first.", "Third build: both together, wired. First the cap on the 3-pin socket, tape over the battery board's pads, and a layer of Kapton tape over the wires that lie on the cells. Never push hard."),
]
def swap(texts, pairs):
    """the sheet's text (any nesting of tuples, lists and strings) with every pair exchanged; stops when an old sentence is gone or stands there twice"""
    n = [0] * len(pairs)
    def go(x):
        if isinstance(x, str):
            for i, (a, b) in enumerate(pairs): n[i] += x.count(a); x = x.replace(a, b)
            return x
        return type(x)(go(y) for y in x) if isinstance(x, (list, tuple)) else x
    out = go(texts); assert n == [1] * len(pairs), ("round37: a sentence of the sheet has changed", n); return out
def recut():
    """the wires that got longer since round 9's list: whoever cut from that list cuts these again"""
    import csv
    L = [{int(r["#"]): int(r["cut length mm"]) for r in csv.DictReader(open(f"{os.path.dirname(os.path.abspath(__file__))}/{p}/wire_cut_list.csv", encoding="utf-8"))} for p in ("pack_v37", "pack_v38")]
    return [n for n in L[1] if L[1][n] > L[0][n]]
def recut_words(): *a, b = map(str, recut()); return ", ".join(a) + " and " + b
def supports(r):
    """what to set for one part, in words. The areas behind it stay in print_report.json (plate_reachable_mm2, inside_bridges_mm2, inside_unsupported_mm2)"""
    return "tree supports, build plate only" if r["plate_reachable_mm2"] > 25 else "none"
def plain(t):
    """a note without the version history in it"""
    t = re.sub(r"\b(v37|round \d+b?): ", "", t); t = re.sub(r",? as v\d+\b", "", t); return re.sub(r" since round \d+b?", "", t)
def ten(pk): return os.path.basename(os.path.abspath(pk)) == "pack_v38"
def name(pk, stem): return ("KEDGE_round10_" if ten(pk) else "KEDGE_v37_") + stem                     # a sheet's name without .pdf
def pdf(pk, stem): return f"{pk}/{name(pk, stem)}.pdf"
