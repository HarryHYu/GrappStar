"""What the dart's sheets say differently for print round 10 (the pack folder pack_v38). For every other folder the sheets keep their words,
so round 9's sheets come out the same when they are made again. The scripts keep "37" in their names, the CAD does too."""
import os, re
WARN_DRILLS = "The new drills only fit the new body. Do not put them on the first plastic body."
WARN_WAIT = "Do not print the black parts and the covers before the five measurements are in."
WAIT = "WAIT_for_the_five_sizes"                                   # the folder in pack_v38 for the three files of this round: only there, so nobody prints them too early
PRINT_NOW = {"A_PPA-CF_real": "round10_strong_black_parts_PPA-CF", "C_PETG_case": "round10_covers_PETG", "E_PLA_augers": "round10_drills_PLA"}
MEASURE = [["Measure on the first plastic dart", "Drawn size (mm)", "Yours"], ["Small six-sided piece, from flat side to flat side", "5.50", ""], ["Thick round shaft, across the round part", "9.00", ""],
           ["Top cover (the one with the long groove), width at the end that stood on the bed", "26.20", ""], ["Lower tray, width", "22.00", ""], ["Body, between the two long walls", "22.30", ""]]
CHANGES11 = ["What it changes", "only a check of the printer", "holes for it in arms, hinge caps, body and motor holder", "both covers", "lower tray", "both covers and lower tray"]
MISSING11 = "<b>One size is missing, or you have no caliper?</b> Leave it empty, do not guess and do not use a ruler. Send how that part went in instead (by thumb, stiff, filed), or a photo. We make the files only when all five are answered one way or the other. What you filed out of the leg's hole changes the hole in the black leg. The drills, the key and the soft parts depend on none of them."
MEASURE_ALSO = "Write down two more things: how much you had to file out of the leg's six-sided hole until the small piece went in (measure flat to flat before and after), and whether a drill caught at the tail corner when the arm swung out."
NEW = ("New in round 10: the thread of the drills is thinner (13 mm across, it was 16) and the drills are 4 mm longer. The body has a slope on both tail corners, so the drills swing out freely. "
       "The covers, the lower tray and the leg's six-sided holes have a little more room. The ceilings over the motors are raised, so less support has to come out. All other parts are the same as before.")
SAY = dict(frame="big body (frame)", tail_plate="tail cover", deck="lower tray", deck2="upper tray", leg_carrier="holder of the leg motor", cover_top="top cover", cover_belly="belly cover", hatch="lid", nose="soft nose",
           cell_pad_1="battery clamp 1", cell_pad_2="battery clamp 2", cap_L="left hinge cap", cap_R="right hinge cap", drill_leg_L="left drill arm", drill_leg_R="right drill arm", coupler_L="round shaft", coupler_R="round shaft",
           leg_coupler_L="small six-sided piece", leg_coupler_R="small six-sided piece", drill_leg_L_auger="left drill", drill_leg_R_auger="right drill", righting_leg="righting leg",
           contact_bridge="soft bridge behind the battery plate", spring_collar="soft collar for the battery spring", cell_ring_1="soft ring for a battery cell", cell_ring_2="soft ring for a battery cell", on_key="key of the ON plug", camera_dummy="soft dummy for the camera's place")     # plain names, no part codes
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
# Print round 11 (folder pack_v39): on top of round 10's words. Same rule: each old sentence stands exactly once.
NEW11 = ("New in round 11: the battery cells sit against a hard wall at the nose end, and a <b>soft bridge</b> behind the rear metal plate pushes it after them, so a landing can not open the contact. A <b>soft ring</b> on each cell's button covers its rim, and a <b>soft collar</b> over the battery spring lets only the spring's thin end through: a cell put in backwards can not short on the spring. "
         "The ON plug has a <b>key</b> that fits only its own socket and covers the charge socket. A <b>soft dummy</b> closes the camera's place for the first throws. The drills are printed in the black plastic too, their sleeve has a bevel inside. The tail cover has a slot beside the 2-pin socket. All calculated, nothing tested.")
PRINT_11 = {"A_PPA-CF_real": "round11_strong_black_parts_PPA-CF", "C_PETG_case": "round11_covers_PETG", "D_TPU_nose_clamps": "round11_soft_parts_TPU", "E_PLA_augers": "round11_drills_black_PPA-CF_or_PLA", "K_PLA_key": "round11_key_PLA"}
PULL80 = "80 N (8 kg) on the PPA-CF frame; hold 5 s. Glasses on, nobody in line with the rope, a towel over it. This is the test of how well the black layers stick: the post sees up to 13 MPa between its layers here. Good layers hold 20 or more, badly dried ones perhaps 12. It may give way: better here than at the first shot. Why not more: the post is not made for more. At 150 N it would see up to 24 MPa, 20 is allowed (calculated). The winch itself could pull harder: only its program stops it, at 40 N, never over 50 N."
FIRST11 = "<b>IN THIS ORDER, all before the first shot:</b> peel test of the small black piece. Then with the dart built DRY, no motor, wire or cell in it: each drill with the bucket (3.0 kg, below; have a second drill printed first), the line (8 kg, step 6), the first drops (docs/build/first_drops/FIRST_DROPS.pdf). Last, with the motors in and the leg on, this leg check (0.25 kg). One gives way: stop, photo, dry the roll, print that part again. The leg check shows only about a third of the worst load a leg can get when the dart rocks back on it: so look at the leg's slots with a torch after every landing too, a white line means a new leg. "      # the order of the pulls, in front of the leg check
RUN11 = [
    # 24 December: the look BEFORE the cut stands in the same step as the cut
    ("BOTH small right-angle motors, their back ends first (this is what makes them fit):", "<b>Look first: each motor has turned for one second</b> (ELECTRONICS_BUILD, D5), and a pen dot marks the tab of its old red wire. Then BOTH small right-angle motors, their back ends first (this is what makes them fit):"),
    ("Leg motor: trim its two shaft ends", "<b>This cut can not be undone. Look first: this motor turned, it hung right in the gauge (step 4.2), and it is the LEG motor. Tape round the shaft of the other one: it is never cut.</b> Pen marks, measure twice. Leg motor: trim its two shaft ends"),
    ("BEFORE the capacitor goes in, solder wire 47 (orange) to its long leg", "BEFORE the capacitor goes in, find its stripe (with short legs that is the only mark left), then solder wire 47 (orange) to its long leg"),
    ("WHICH IS WHICH: the drill with ONE", "<b>Look first: were both drills in the bucket (section 9, four short tests, number 2)? That goes only while no motor is in the arm.</b> WHICH IS WHICH: the drill with ONE"),
    ("MOTOR LEADS: cut the motor's two solder tabs", "MOTOR LEADS: each motor has turned for one second (D5), a pen dot on its red tab. Then cut the motor's two solder tabs"),
    ("Cut it 3 mm outside the hole and bend that end", "<b>Look before you cut and bend:</b> right drill on the right arm (count the dimples), about 40 mm of wire are in, the drill turns freely and does not come off when you pull. Then cut it 3 mm outside the hole and bend that end"),
    ("cut them to length and solder them: 43", "<b>look once more: pen marks at the slot, the loop of 35 mm lies there,</b> then cut them to length and solder them: 43"),
    ("saw back and forth 20 times:", "saw back and forth 20 times, not more (it takes plastic off the post):"),
    ("Belly cover: slide it on from the tail until it stops at the nose.", "Belly cover: slide it on from the tail until it stops at the nose; the end that stood on the printer's bed stays at the tail (the other way round it goes in too)."),
    ("Drop the spring's plate into the U rim on the front bulkhead and the contact plate into the U rim on the rear bulkhead (the rims hold them; the cells press them later).",
     "The spring goes from above into the round pocket in the front wall, its flat side first, its wire up and out to the LEFT, the SOFT COLLAR over its thin end first: the spring's end stands through the round hole, the collar's higher side points up, its longer corner to the LEFT. Does the end not fit through the 6 mm hole? Stop and tell me, do not cut it. The SOFT BRIDGE goes into the pocket in the rear wall, its two legs to the wall, the open side of its raised edge up; the flat contact plate lies on it between the raised edges (the cells press both later). <b>Wire 3 must not hold the plate back:</b> solder only its last 3 mm to the plate and leave a loose bow in it; push the plate to the tail with a finger, it must come back by itself."),
    ("(the one with the better skin) from above, base to the front spring; then", "(the one with the better skin) from above. <b>Only in the strong black body. Never a battery cell in a plastic (PLA) body, also not with the new tail cover.</b> <b>Flat end to the spring, always. The other way round the spring itself can short the cell;</b> the soft collar is there to stop that. Flat end to the nose: push it forward until the flat end touches the hard wall round the spring. <b>A soft ring over the button of each cell, on top of the tape ring (no Kapton? ONE layer of black tape, never two, else the button no longer stands out):</b> its corner points up and to the LEFT, and the button stands a little above it. Then"),
    ("then cell 2, button to the rear plate: it presses the strip against cell 1.", "then cell 2, button to the rear plate: push the plate back with the button and press the front end down behind the strip. Hard to get in? A strip of clear packaging in front of the plate works like a shoehorn: cell down, strip out. <b>Never metal, never foil, no tweezers in the battery bay. Only warm: out, onto concrete, with a wooden stick. Hot, hissing or smelling: do not touch, everybody out, call 000.</b> <b>Right when</b> cell 1 touches the wall, and both cells come back by themselves when you push them 0.5 mm to the tail and let go. Do they stay away or rattle? Put a slip of card (0.3 to 0.5 mm) under the bridge's two legs: the bridge must stay squeezed. <b>Cell 2 does not go down with the push of a thumb?</b> Stop, no force, no tool: your cells are longer than ours (both 0.5 mm longer do not fit). Send the length, measured on paper beside a ruler: a caliper of steel across both ends of a cell is a short. <b>A tired bridge you can not feel:</b> after every 10 changes of the cells measure the bridge alone, out of the dart, from its feet to the ridge in its middle: new 3.5 mm. Under 3.1 mm: a new bridge."),
    (PLUG_HANDLE, "<b>THE KEY:</b> before you cut: the plug clicks into its own socket, and the key and its finger are whole. Then, with the plug in no socket, cut its wire loop once. Lead one end under the crossbar in the middle of the printed key and the other over it, slide on heat shrink, solder the two ends together behind the crossbar and shrink the tube over the joint; then the key can not come off, without glue. With the tail cover on, it goes in only at its own socket: its finger needs the slot there. Key in: the dart is ON and the charge socket is covered. Key out: the cap goes on the charge socket. Never use an ON plug without this key (the older small key from the wiring sheet does not belong to this round). <b>Look at the key's thin finger every time before you plug in. Bent, cracked or broken off: throw it away and take the spare: the print file has two keys.</b> Without its finger it still goes into its own socket as if nothing were wrong, but it also goes into the charge socket, turned over, and shorts a bare cell. Print the key twice, 5 minutes each."),
    ("Camera in its pocket if fitted (the TPU nose's sleeve holds its front, the frame's tube its back), then", "First throws: the SOFT DUMMY in the camera's place, round knob into the hole of the nose, open end to the body; the camera stays at home (it would hit the ground first). Later the camera instead of the dummy. Then"),
    ("150 N (15 kg) on the PPA-CF frame; hold 5 s.", PULL80),
    ("minus at pin 1: 7.4 to 8.4 V (under 7.4 V: charge first, see the box after section 8).", "minus at pin 1: 7.4 to 8.4 V (under 7.4 V: charge first, see the box after section 8). <b>Close to 0 V, or a minus sign in front: a cell is in backwards, or the spring does not come through the hole of its collar and touches nothing.</b> With collar, rings and tape in place nothing gets warm then. Do not plug the key in, cells out, look at both. Both cells right and still 0 V: is the spring's end in front of the collar?"),
    ("touch only the pads named here:", "<b>cover the cells with a piece of card while you solder and cut, and shake the dart out afterwards</b> (no crumb of solder or wire may stay inside); touch only the pads named here:"),
    ("the METER CHECK, then the FIRST POWER", "the METER CHECK. <b>Ask the wires: firmware/dart/harness_check/HARNESS_CHECK.pdf (power only from USB, ON plug out). No LOOK HERE and all ticks, else no battery. Then load the dart's own program again.</b> Then the FIRST POWER"),
    ("Section 8. Then the DIRECTION TEST", "<b>Before the ON plug goes in for the first time: Ask the wires: firmware/dart/harness_check/HARNESS_CHECK.pdf (power only from USB, ON plug out). No LOOK HERE and all ticks, else no battery. Then load the dart's own program again.</b> Then section 8. Then the DIRECTION TEST"),
    ("Then the yard tests with the whole dart: DART_PULLTEST.md", "<b>THE DIRECTION OF THE ROPE:</b> after it stands up and before it drills, look at the dart: its tail must point to the rover within about 20°. A rope from 30° to the side leaves only about 57 to 65 % of the hold (calculated). Not in line: let go and throw again, or move the rover.</li><li>"
     "<b>Four short tests, 10 minutes each.</b> (1) CELLS: before the trays go in, cells and clamps in place, plug out, the cap on the 3-pin socket. Push the rear cell 0.5 mm to the tail with a plastic stick and let go, ten times: it comes back by itself every time. Only look and feel, no meter and no metal near the cells. Later, with the dart closed: plug in and drop the dart nose first from 1 m, five times, over the dug bed or on a towel folded at least 3 cm thick (a thin towel on a hard floor is as hard as a lawn): the web page is still there. Do it once more after an hour in the fridge, in a closed bag. "
     "(2) DRILL: <b>only with a second drill printed, before any motor is in the arm</b> (its steel shaft would hide a weak sleeve). One drill on its arm, paperclip in, the arm's head in a vice, never its round neck. A bucket on a cord 78 mm from the hinge (29 mm from the drill's tip), just above the floor. Weights with the bucket: first 1.5 kg, look, then <b>3.0 kg</b> (plain PLA: 2.0 kg) for 10 seconds. Turn the drill a quarter, again: four sides. Never more: 3.8 kg would be over what the sleeve may take. Good layers pass, badly dried ones should break at about 1.8 kg (calculated). Look for white lines all round the sleeve, 17 mm from its open end first, then 1 to 3 mm from it. It breaks: dry the roll 12 hours, print again, and do not trust any black part from that roll, first the rope's post and the leg. "
     "(3) SIDE PULL: garden bed, drills in, the scale pulls straight back; new spot, 30° to the side; three times each. Write down both. "
     "(4) ARMS: after the fifth landing, do both arms still lie at the body? If not, new round shafts (1.5 g each).</li><li>"
     "<b>The first real pull of the winch is never on the dart:</b> a strong post, the luggage scale in the rope, nobody in line with the rope.</li><li>"
     "Then the yard tests with the whole dart: DART_PULLTEST.md"),
]
SAFE11 = [                                                              # said outside the building steps (docs/safety/EVERY_BATTERY_MOMENT.md, rows 25 to 34)
    ("Wake it with a 1 k resistor:", "Two people for this. Tape over pins 2 and 3 first. Only the end of the resistor's leg is bare, the rest in heat shrink. Wake it with a 1 k resistor:"),
    ("Then the soft clamps and the cells come out upward.", "Then the soft clamps. <b>Cells out only with a wooden stick and fingers. Rings and watch off. Cell 2 first, tape over its button at once, then cell 1. No metal tool in the bay.</b>"),
    ("<b>Charging the dart.</b> ", "<b>Charging the dart.</b> Loose cells in their own charger: button to the plus sign of the charger. Look twice, then let go. In the dart: "),
]
def safe(pk, t):
    """a text with the battery sentences of round 11 in it; stops when an old sentence is gone"""
    if elf(pk):
        q = [(a, b) for a, b in SAFE11 if a in t]; assert len(q) == 1, ("round37: a battery sentence has lost its place", t[:80])
        for a, b in q: t = t.replace(a, b)
    return t
PICTURES11 = [
    ("The upper one jams at the very end: that is right, it is a wedge.", "The upper one has two long thin ears: they point to the tail (it goes in the wrong way round too). It jams at the very end: that is right, it is a wedge."),
    ("**7:** first a ring of Kapton tape", "**Only in the strong black body, never a battery cell in a plastic (PLA) one.** **7:** first a ring of Kapton tape"),
    ("The spring goes to the front, the flat plate to the back, each drops into its rim from above.", "The spring goes into the round pocket in the front wall, the soft collar over its thin end. The soft bridge goes into the pocket in the rear wall, legs to the wall, and the flat plate lies on it, between its raised edges."),
    ("Then the thin metal strip. Cell 2, button to the rear plate.", "Then a soft ring on each button, its corner up and to the left. Then the thin metal strip. Cell 2, button to the rear plate: push the plate back with it, then press the front end down."),
    ("Print the soft parts first (3_dart_soft_parts_TPU,", "First throws: put the soft dummy into the camera's place, round knob into the hole of the nose. Print the soft parts first (round11_soft_parts_TPU in the folder print_now,"),
]
DRILL11 = "<b>One is wrong? Count the dimples first:</b> one = left, two = right. The drills fit on the wrong arm too, then BOTH turn wrong: change the drills, not the wires, else drilling turns each nut loose. Dimples right and one is wrong: swap that motor's two wires on DRV#2 only."
JERK11 = " <b>Did the rope once stop the dart in the air with a jerk</b> (a knot, a loop on the drum)? By our sums that is 150 to 450 N, more than the post is made for: look at the post, then this test again before the next shot."
def swap(texts, pairs):
    """the sheet's text (any nesting of tuples, lists and strings) with every pair exchanged; stops when an old sentence is gone or stands there twice"""
    n = [0] * len(pairs)
    def go(x):
        if isinstance(x, str):
            for i, (a, b) in enumerate(pairs): n[i] += x.count(a); x = x.replace(a, b)
            return x
        return type(x)(go(y) for y in x) if isinstance(x, (list, tuple)) else x
    out = go(texts); assert n == [1] * len(pairs), ("round37: a sentence of the sheet has changed", n); return out
def recut(pk="pack_v38"):
    """the wires that got longer since round 9's list: whoever cut from that list cuts these again"""
    import csv
    L = [{int(r["#"]): int(r["cut length mm"]) for r in csv.DictReader(open(f"{os.path.dirname(os.path.abspath(__file__))}/{p}/wire_cut_list.csv", encoding="utf-8"))} for p in ("pack_v37", "pack_v39" if elf(pk) else "pack_v38")]
    return [n for n in L[1] if L[1][n] > L[0][n]]
def recut_words(pk="pack_v38"): *a, b = map(str, recut(pk)); return ", ".join(a) + " and " + b
def supports(r):
    """what to set for one part, in words. The areas behind it stay in print_report.json (plate_reachable_mm2, inside_bridges_mm2, inside_unsupported_mm2)"""
    return "tree supports, build plate only" if r["plate_reachable_mm2"] > 25 else "none"
def plain(t):
    """a note without the version history in it"""
    t = re.sub(r"\b(v37|round \d+b?): ", "", t); t = re.sub(r",? as v\d+\b", "", t); return re.sub(r" since round \d+b?", "", t)
def elf(pk): return os.path.basename(os.path.abspath(pk)) == "pack_v39"                                # print round 11
def ten(pk): return elf(pk) or os.path.basename(os.path.abspath(pk)) == "pack_v38"                     # round 10's words (round 11 adds its own to them)
def rnd(pk): return "11" if elf(pk) else "10"
def new(pk): return NEW11 + " Since round 10: " + NEW.replace("New in round 10: ", "") if elf(pk) else NEW
def files(pk): return PRINT_11 if elf(pk) else PRINT_NOW
def place(pk, key): return "print_now" if elf(pk) and key[0] in "DK" else WAIT                        # round 11: the soft parts and the key do not wait for the five sizes
def run_words(pk): return RUN11 if elf(pk) else []
def picture_words(pk): return [(a, b.replace("<b>", "**").replace("</b>", "**")) for a, b in PICTURES11] if elf(pk) else []
def name(pk, stem): return ("KEDGE_round%s_" % rnd(pk) if ten(pk) else "KEDGE_v37_") + stem                     # a sheet's name without .pdf
def pdf(pk, stem): return f"{pk}/{name(pk, stem)}.pdf"
