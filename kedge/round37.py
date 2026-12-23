"""What the dart's sheets say differently for print round 10 (the pack folder pack_v38). For every other folder the sheets keep their words,
so round 9's sheets come out the same when they are made again. The scripts keep "37" in their names, the CAD does too."""
import os, re
WARN_DRILLS = "The new drills only fit the new body. Do not put them on the first plastic body."
WARN_WAIT = "Do not print the black parts and the covers before the five measurements are in."
PRINT_NOW = {"A_PPA-CF_real": "round10_strong_black_parts_PPA-CF", "C_PETG_case": "round10_covers_PETG", "E_PLA_augers": "round10_drills_PLA"}   # the three files of this round (folder WAIT_for_the_five_sizes)
MEASURE = [["Measure on the first plastic dart", "Drawn size (mm)", "Yours"], ["Small six-sided piece, from flat side to flat side", "5.50", ""], ["Thick round shaft, across the round part", "9.00", ""],
           ["Top cover (the one with the long groove), width at the end that stood on the bed", "26.20", ""], ["Lower tray, width", "22.00", ""], ["Body, between the two long walls", "22.30", ""]]
MEASURE_ALSO = "Write down two more things: how much you had to file out of the leg's six-sided hole until the small piece went in (measure flat to flat before and after), and whether a drill caught at the tail corner when the arm swung out."
NEW = ("New in round 10: the thread of the drills is thinner (13 mm across, it was 16) and the drills are 4 mm longer. The body has a slope on both tail corners, so the drills swing out freely. "
       "The covers, the lower tray and the leg's six-sided holes have a little more room. The ceilings over the motors are raised, so less support has to come out. All other parts are the same as before.")
SAY = dict(frame="big body (frame)", tail_plate="tail cover", deck="lower tray", deck2="upper tray", leg_carrier="holder of the leg motor", cover_top="top cover", cover_belly="belly cover", hatch="lid", nose="soft nose",
           cell_pad_1="battery clamp 1", cell_pad_2="battery clamp 2", cap_L="left hinge cap", cap_R="right hinge cap", drill_leg_L="left drill arm", drill_leg_R="right drill arm", coupler_L="round shaft", coupler_R="round shaft",
           leg_coupler_L="small six-sided piece", leg_coupler_R="small six-sided piece", drill_leg_L_auger="left drill", drill_leg_R_auger="right drill", righting_leg="righting leg")     # plain names, no part codes
def plain(t):
    """a note without the version history in it"""
    t = re.sub(r"\b(v37|round \d+b?): ", "", t); t = re.sub(r",? as v\d+\b", "", t); return re.sub(r" since round \d+b?", "", t)
def ten(pk): return os.path.basename(os.path.abspath(pk)) == "pack_v38"
def name(pk, stem): return ("KEDGE_round10_" if ten(pk) else "KEDGE_v37_") + stem                     # a sheet's name without .pdf
def pdf(pk, stem): return f"{pk}/{name(pk, stem)}.pdf"
