"""v37 round 3 (review S11): fail if a retired word or number is still in what Harry reads: the parts' notes and print orientations
(OUT/parts.json), the print report, the wire list and the run sheet PDF. Each entry says what replaced it.
  python3 retired37.py OUT PACK      (exit 1 and a list if any is found)"""
import json, os, re, subprocess, sys
OUT, PK = sys.argv[1], sys.argv[2]
RETIRED = [
    (r"tie bar", "the line screw (round 3)"), (r"T-slot", "no T-slots: the tail cover has two screws"),
    (r"\bØ7 D\b|\bØ7\b", "the deploy couplers are Ø9"), (r"\(CA\)|, CA\b|press fit, CA|\bCA glue", "no glue anywhere"),
    (r"skin plug", "TPU leg plug"), (r"deck's ribs|cells? .{0,20}ribs", "TPU cell clamps"), (r"peg into", "the clamps sit on the rail face under deck 1"),
    (r"four TPU cell clamps", "two clamps"), (r"held (in its well )?by the belly cover", "one M3 x 8 through the holder's foot"),
    (r"its two tongues close", "no tongues on the holder"), (r"blind Ø7\.2", "the cap's bore is Ø8.4"), (r"11\.65\.\.13\.15", "rails 11.15..13.15"),
    (r"head's outer face", "arms print on the head's inner (horn) face"), (r"x 59\.5, z 1[25]", "the lead slot x 60.6..63.2, z 14..15.4"),
    (r"service loop outside", "the service loop is inside the bay"), (r"countersunk, flush in the pusher face", "tail cover: cap screws in counterbores"),
    (r"M3 nut A pressed|nut pressed into", "two jammed nuts"), (r"of Harry's 40|= 4 of", "six inserts"), (r"trimmed to 10\.8", "leg stubs 10.0"),
    (r"screw the auger on", "the auger slides on over the jammed nuts"), (r"self-tap", None), (r"tight holes?", "the lead slot"),
    (r"in the frame's tie bar bosses", "in the tail blocks"), (r"push the old wire out", "one mouth"),
]
SKIP_SELF_TAP_OK = ("pull hole", "self-taps 1.35")          # self-tap is right for the M3 pull holes
texts = {}
J = json.load(open(os.path.join(OUT, "parts.json")))
for p in J["parts"]:
    texts["parts.json:%s:note" % p["name"]] = p.get("note") or ""
    texts["parts.json:%s:orient" % p["name"]] = p.get("orient") or ""
for f in ("print_report.json", "wires.json"):
    fp = os.path.join(PK, f)
    if os.path.exists(fp): texts[f] = open(fp).read()
pdf = os.path.join(PK, "KEDGE_v37_run_sheet.pdf")
if os.path.exists(pdf):
    texts["run sheet"] = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
bad = []
for where, t in texts.items():
    flat = re.sub(r"\s+", " ", t)
    for pat, now in RETIRED:
        for m in re.finditer(pat, flat, flags=re.I):
            ctx = flat[max(0, m.start() - 50): m.end() + 50]
            if pat == r"self-tap" and any(k in ctx for k in SKIP_SELF_TAP_OK): continue
            bad.append((where, m.group(0), now, ctx))
for b in bad: print("RETIRED %-34s '%s' (now: %s) ... %s ..." % b)
print("retired words:", "NONE" if not bad else "%d found" % len(bad))
sys.exit(1 if bad else 0)
