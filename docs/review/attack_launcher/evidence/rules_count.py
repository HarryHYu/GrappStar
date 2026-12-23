"""How many orders does the student have to keep in mind? Counts sentences with an order or a ban in the papers for the first hand shot."""
import re, subprocess, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
pdf = lambda f: subprocess.run(["pdftotext", "-layout", os.path.join(R, f), "-"], capture_output=True, text=True).stdout
A = pdf("base/print_sets/HOW_TO_BUILD_1_by_hand.pdf"); B = pdf("base/print_sets/HOW_TO_BUILD_2_motor_side.pdf")
md = lambda f: open(os.path.join(R, "docs/safety", f)).read()
S = {"sheet 1 (hand)": A, "sheet 1, only springs and shots": A[A.index("The first spring\n"):], "sheet 2 (motor)": B, "test day card": md("TEST_DAY_CARD.md"), "emergency card": md("EMERGENCY_CARD.md"),
     "risk assessment": md("RISK_ASSESSMENT.md"), "battery card": md("BATTERY_CARD.md"), "hazard analysis": md("HAZARD_ANALYSIS.md")}
for n, t in S.items():
    s = re.split(r"(?<=[.!?:])\s+|<br>|\|", re.sub(r"\s+", " ", t))
    ban = [q for q in s if re.search(r"\b(never|nobody|no hand|do not|don't|not more|must|always|only when|only with|stop:|stop and)\b", q, re.I)]
    print(f"{n:34s} {len(t.split()):5d} words, {len(ban):3d} sentences with a ban or a must, {t.count('[ ]'):2d} boxes to tick")
