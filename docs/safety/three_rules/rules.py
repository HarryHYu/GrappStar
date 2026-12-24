"""Three rules that must read the same on every paper: cable plans, stop numbers, a battery that swells.   python docs/safety/three_rules/rules.py [folder of the repository]
It only compares words. A few cards are read from their .md, because a PDF table mixes its columns. "zip!name" = the sheet inside a zip. docs/student holds copies: they follow when make_student_set.py runs, test_student_set.py watches them."""
import glob, io, os, re, subprocess, sys, zipfile
sys.dont_write_bytecode = True
RT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../..")
N, B, S, A, T, F = "docs/next_version/", "docs/build/", "docs/safety/", "docs/report/after_the_drill_test/", "testkit/protocols/", "docs/next_version/faster_print/"
WEEK, NEXT = F + "First_week.zip!", F + "Print_these_next.zip!"
THIN, PHONE, HELP, KIT = B + "thin/THIN_FOLDER.pdf", B + "today_page/today.html", B + "fix_it/fix_it.html", "testkit/enter.html"
RUN, POWER, EVEN = "kedge/pack_v39/KEDGE_round11_run_sheet.pdf", "firmware/dart/power/FIRST_TEN_MINUTES.pdf", B + "black_dart_evenings/BLACK_DART_EVENINGS.pdf"
STOP5, PLANS = r"(no cable plans yet|nothing (goes )?deeper than|until then nothing deeper|not deeper than)[^.]{0,60}\b5 cm", r"cable plans (are )?there|gets the (free )?plans"
SWELL = r"(swells|swelling|getting bigger|bigger)"
BATTERY = r"[^|]{0,130}(do not touch|nobody reaches)[^|]{0,120}everybody out[^|]{0,60}door closed[^|]{0,12}000"
BATTERY2 = r"[^|]{0,130}do not touch it[^|]{0,60}everybody out[^|]{0,40}close the door[^|]{0,40}000"
ALL4 = r"(?=.{0,130}hiss)(?=.{0,130}smell)(?=.{0,130}smok)"
RULES = {
    # a drill by hand may go 5 cm deep without the plans; everything deeper waits for them
    "cables": [(f, STOP5) for f in (N + "drill_bite/BITE_TEST.pdf", N + "drill_bite/PULL_IT_THERE.pdf", N + "drill_bite/plate/DRILL_ENDS_TEST.pdf", N + "test_days/TEN_MINUTES.pdf", N + "dry_ground/DRY_GROUND.md", B + "TODAY.pdf",
                                    T + "T1_drill_bite.pdf", S + "SAFE_THIS_WEEK.pdf", S + "SMALL_TESTS_CARD.pdf", S + "FOR_A_PARENT.pdf", THIN, PHONE, HELP, KIT, WEEK + "Drill_test.pdf", NEXT + "Drill_test.pdf", NEXT + "Drill_guide.pdf", NEXT + "PULL_IT_THERE.pdf")]
            + [(f, PLANS) for f in (N + "set_before/machine/FIRST_HOUR.pdf", N + "set_before/TEST_SHEET.pdf", N + "soil_hardness/NAIL_TEST.pdf", N + "test_days/GARDEN_DAY.pdf", N + "anchor_tests/GARDEN_PULL_TEST.pdf", N + "anchor_tests/strip/STRIP.pdf",
                                    N + "drop_test/DROP_TEST.pdf", N + "tests/WEEKEND_TEST.pdf", A + "PLAN_HALF.pdf", A + "PLAN_NO.pdf", T + "T2_pull_out.pdf", T + "T9_stick.pdf", S + "SAFE_THIS_WEEK.md", S + "RISK_ASSESSMENT.pdf", B + "first_drops/FIRST_DROPS.pdf", EVEN,
                                    "docs/classpack/TRIAL_WITH_FRIENDS.pdf", "kedge/round11/first_pull/FIRST_REAL_PULL.pdf", THIN, HELP, WEEK + "Small_screw.pdf", WEEK + "Garden_pull.pdf", NEXT + "Small_screw.pdf", NEXT + "Garden_pull.pdf")]
            + [(f, r"no pipe, no cable where we dig: the owner or byda\.com\.au says so\. no answer yet: no pulls") for f in (N + "which_ground/SAND_DAY.pdf", N + "which_ground/SAND_40_MINUTES.pdf", N + "test_days/SAND_DAY_PLAN.pdf", N + "winch_rescue/WINCH_RESCUE.pdf", N + "one_scoop/TEST_SHEET.pdf")],
    "stops": [(f, r"never (push harder|harder|more) than 1 kg") for f in (N + "drill_bite/BITE_TEST.pdf", B + "TODAY.pdf", N + "drill_bite/plate/DRILL_ENDS_TEST.pdf", THIN, PHONE, HELP, WEEK + "Drill_test.pdf", NEXT + "Drill_test.pdf", NEXT + "Drill_guide.pdf")]
           + [(KIT, r"stop at 1 kg of push"), (S + "SMALL_TESTS_CARD.pdf", r"push 1 kg"), (S + "RISK_ASSESSMENT.pdf", r"push 1 kg at most"), (THIN, r"drill, your push 1 kg")]
           + [(f, r"stop at 3 kg\W*(the plastic|</b>, the plastic)") for f in (N + "set_before/machine/FIRST_HOUR.pdf", WEEK + "Small_screw.pdf", NEXT + "Small_screw.pdf", PHONE)] + [(THIN, r"small red screw 3 kg"), (S + "SMALL_TESTS_CARD.pdf", r"small red screw \(10 cm\) 3 kg"), (HELP, r"stop number: 3 kg")]
           + [(THIN, r"sand: scoop 7 kg"), (S + "SMALL_TESTS_CARD.pdf", r"scoop 7 kg"), (HELP, r"scoop 7 kg"), (N + "which_ground/SAND_DAY.pdf", r"stop at 7 kg"), (N + "one_scoop/TEST_SHEET.pdf", r"stop at 7 kg"), (T + "T2_pull_out.pdf", r"never over 7 kg"), (B + "thin/ONLY_DIAMOND.pdf", r"stop at 7 kg")]
           + [(THIN, r"the three big pieces 15 kg"), (S + "SMALL_TESTS_CARD.md", r"ploughs \| 15 kg"), (N + "anchor_tests/PULL_FORM.pdf", r"stop 15 kg"), (N + "anchor_tests/strip/STRIP.pdf", r"stop at 15 kg"), (N + "test_days/GARDEN_DAY.pdf", r"still in at 15 kg"), (PHONE, r"at (<b>)?15 kg"), (WEEK + "Garden_pull.pdf", r"15 kg"), (NEXT + "Garden_pull.pdf", r"15 kg")]
           + [(f, r"(adult|parent)[^.]{0,40}(over|above) 5 kg|(over|above) 5 kg[^.]{0,30}adult") for f in (THIN, S + "SAFE_THIS_WEEK.pdf", S + "SMALL_TESTS_CARD.pdf", S + "FOR_A_PARENT.pdf", S + "RISK_ASSESSMENT.pdf", N + "anchor_tests/GARDEN_PULL_TEST.pdf", T + "T2_pull_out.pdf", T + "T9_stick.pdf")],
    "battery": [(f, ALL4 + SWELL + "|" + ALL4 + "hot") for f in (S + "BATTERY_CARD.pdf", S + "EMERGENCY_CARD.md", S + "FOR_A_PARENT.pdf", S + "SAFE_THIS_WEEK.pdf", S + "RISK_ASSESSMENT.pdf", THIN, B + "ELECTRONICS_BENCH.pdf", B + "ELECTRONICS_BUILD.pdf", B + "GrappStar_Build_Guide.pdf", B + "MOTOR_LEAD.pdf", EVEN, RUN, POWER, HELP)]
             + [(f, r"(swell|hiss|smok)" + BATTERY) for f in (S + "SAFE_THIS_WEEK.pdf", S + "RISK_ASSESSMENT.pdf", THIN, B + "ELECTRONICS_BENCH.pdf", B + "ELECTRONICS_BUILD.pdf", B + "GrappStar_Build_Guide.pdf", B + "MOTOR_LEAD.pdf", EVEN, RUN, POWER)]
             + [(f, r"(swell|hiss|smok)" + BATTERY2) for f in (S + "BATTERY_CARD.pdf", S + "FOR_A_PARENT.pdf", THIN, HELP)] + [(S + "EMERGENCY_CARD.md", r"do not touch it and do not fight the fire\W+everybody out[^|]{0,60}close the door behind you, call 000")],
}
# words that say less, or something else. Looked for in every student paper, both zips and the three pages
NEVER = {
    "cables": r"has opened byda|opens byda\S* and shows|looks up pipes|has looked at byda|not where (cables or pipes|pipes or cables) lie|knows: no (pipe|cable)",
    "stops": r"never push harder than (?!1 kg)[\d.]+ kg|small red screw (?!3 kg|\(10 cm\) 3 kg)[\d.]+ kg|scoop[^.|]{0,30}never over (?!7 kg)[\d.]+ kg|the three big pieces (?!15 kg)[\d.]+ kg|(over|above) (?!5 kg)[\d.]+ kg:? an adult",
    "battery": r"warm, a dent, a smell|smell[^.|]{0,40}(thick glove|carry it onto|onto concrete)|puffed up: outside|dented or hot pack",
}
SCAN = ["docs/safety/*.pdf", B + "*.pdf", B + "*/*.pdf", N + "**/*.pdf", A + "*.pdf", "testkit/**/*.pdf", "kedge/pack_v39/**/*.pdf", "kedge/round11/first_pull/*.pdf", "firmware/dart/power/*.pdf", "docs/classpack/*.pdf"]
EXCUSED = {S + "HAZARD_ANALYSIS.pdf": "a record of what the sheets said before, no paper for the student"}
_seen = {}


def pdf(data): return subprocess.run(["pdftotext", "-", "-"], input=data, capture_output=True, check=True).stdout.decode()
def flat(t): return re.sub(r"[\s*]+", " ", t.replace("\\/", "/").replace("&nbsp;", " "))
def tags(t): return re.sub(r"</?(b|i|u|br|small|p|li)\b[^<>]{0,40}>", "", t)


def text(f):
    if f not in _seen:
        if "!" in f:
            z, n = f.split("!")
            with zipfile.ZipFile(os.path.join(RT, z)) as q: _seen[f] = flat(pdf(q.read(next(x for x in q.namelist() if x.endswith("/" + n)))))
        elif f.endswith(".pdf"): _seen[f] = flat(pdf(open(os.path.join(RT, f), "rb").read()))
        else: t = open(os.path.join(RT, f), encoding="utf-8").read(); _seen[f] = flat(tags(re.sub(r"data:[a-z/+-]+;base64,[A-Za-z0-9+/=]+", "", t)))
    return _seen[f]


def papers():
    out = {os.path.relpath(x, RT) for p in SCAN for x in glob.glob(os.path.join(RT, p), recursive=True)}
    for z in (WEEK, NEXT):
        with zipfile.ZipFile(os.path.join(RT, z[:-1])) as q: out |= {z + x.split("/")[-1] for x in q.namelist() if x.endswith(".pdf")}
    return sorted(out) + [PHONE, HELP, KIT]


def missing(rule):
    """places that no longer say the rule"""
    return [f"{f}: does not say {rx[:90]}" for f, rx in RULES[rule] if not re.search(rx, text(f), re.I)]


def wrong(rule):
    """places that say something else"""
    return [f"{f}: ...{text(f)[max(0, m.start() - 40):m.end() + 40]}..." for f in papers() if f not in EXCUSED for m in [re.search(NEVER[rule], text(f), re.I)] if m]


if __name__ == "__main__":
    if len(sys.argv) > 1: RT = sys.argv[1]
    bad = [f"{r}: {x}" for r in RULES for x in missing(r) + wrong(r)]; print("\n".join(bad) or "all places say the same"); sys.exit(bool(bad))
