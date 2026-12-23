"""v37 round 3 (review S11): fail if a retired word or number is still in what Harry reads: the parts' notes and print orientations
(OUT/parts.json), the print report, the wire list and the run sheet PDF. Each entry says what replaced it.
HARDWARE (Harry, 21 Dec: "no buying anything"): also fail if any bought fastener other than M3 x 8 screws, M3 x 4 x 5 inserts, two M3
nuts and paperclips appears, or if the run sheet's parts list does not give the CAD's counts (OUT/parts.json P.HARDWARE, PACK/hardware.json).
  python3 retired37.py OUT PACK      (exit 1 and a list if any is found)"""
import json, os, re, subprocess, sys
OUT, PK = sys.argv[1], sys.argv[2]
RETIRED = [
    (r"line screw", "the printed tie bar in the frame (round 3, Harry: no screw)"), (r"T-slot", "no T-slots: the tail cover has two screws"),
    (r"\btwo jammed\b|jammed nuts|jammed together|two (M3 )?nuts (per|on each|jammed)|4 M3 nuts|run the second nut", "one nut + a brass insert as its jam nut"),
    (r"tail cover's two holes|its two Ø2\.6 holes", "the tail cover's window"), (r"looped round", "tied round the tie bar"),
    (r"\bØ7 D\b|\bØ7\b", "the deploy couplers are Ø9"), (r"\(CA\)|, CA\b|press fit, CA|\bCA glue", "no glue anywhere"),
    (r"skin plug|soft plug|leg plug|TPU plug|plug_L|plug_R", "the finger on the pod cap"), (r"deck's ribs|cells? .{0,20}ribs", "TPU cell clamps"), (r"peg into", "the clamps sit on the rail face under deck 1"),
    (r"four TPU cell clamps", "two clamps"), (r"held (in its well )?by the belly cover", "one M3 x 8 through the holder's foot"),
    (r"its two tongues close", "no tongues on the holder"), (r"blind Ø7\.2", "the cap's bore is Ø8.4"), (r"11\.65\.\.13\.15", "rails 11.15..13.15"),
    (r"head's outer face", "arms print on the head's inner (horn) face"), (r"x 59\.5, z 1[25]", "the lead slot x 60.45..61.45, z 13.5..15.9"),
    (r"service loop outside", "the service loop is inside the bay"), (r"countersunk, flush in the pusher face", "tail cover: cap screws in counterbores"),
    (r"M3 nut A pressed|nut pressed into", "one nut + a jam insert"), (r"of Harry's 40|= 4 of|= 6\b", "seven inserts"), (r"trimmed to 10\.8", "leg stubs 10.0"),
    (r"screw the auger on", "the auger slides on over the nut"), (r"self-tap", None), (r"tight holes?", "the lead slot"),
    (r"in the frame's tie bar bosses", "in the tail blocks"), (r"push the old wire out", "one mouth"),
    (r"tie bar|over the bar|round the bar|Ø4 bar|the bar.s (front|roots)|polish the bar|across a slot|channel round (its|the bar)|bar takes it", "round 4: the U tunnel round the post"),
    (r"0\.2 / 0\.3 clearance", "deck 2 rides on the ledges, its tongues run through the cover"),
    (r"two tail tongues go into the tail cover's pockets|pockets take its tail tongues", "deck 2's tongues run through slots in the tail cover"),
    (r"after the deploy N20 and the couplers", "the lid goes on at step 10, before the couplers"),
    (r"countersunk M3 x 8 \(flush\)|countersunk \(flush\)|one countersunk M3 x 8 into", "the cap's seat takes either head"),
    (r"stops on the front block", "the top cover stops on the deploy lid's rear tabs"), (r"locked by the tail plate", "the tail cover"),
    (r"3\.2 x 6\.4 window|its window \(3\.2", "round 4: the 11.0 x 3.2 window (horizontal)"),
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
import round37
pdf = round37.pdf(PK, "run_sheet")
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
# ---- hardware: only what Harry has
ALLOWED = {"M3 x 8 screw", "M3 x 4 x 5 insert", "M3 nut", "paperclip"}
FORBID = [(r"\bM3 x (?!8\b)(?!4 x 5\b)\d+(\.\d+)?\b(?! ?mm)", "an M3 screw other than M3 x 8"), (r"\bM(2|2\.5|4|5|6)( x \d+| screw| nut| bolt)", "a screw size other than M3"),
          (r"nyloc", "no nylocs"), (r"washer", "no washers"), (r"\bbolts?\b", "no bolts"), (r"\bBUY\b|\bbuy (this|one|\d)|to buy\b|bought hardware", "nothing to buy"),
          (r"F693|ball bearing", "no bearings"), (r"threadlocker(?! anywhere)", "no threadlocker"), (r"\bpins? \(steel|dowel", "no steel pins")]
hw_bad = []
for where, t in texts.items():
    flat = re.sub(r"\s+", " ", t)
    for pat, why in FORBID:
        for m in re.finditer(pat, flat, flags=re.I):
            hw_bad.append("%s: '%s' (%s) ... %s ..." % (where, m.group(0), why, flat[max(0, m.start() - 50): m.end() + 50]))
HW = J["P"].get("HARDWARE", {})
if set(HW) - ALLOWED: hw_bad.append("parts.json HARDWARE has %s" % sorted(set(HW) - ALLOWED))
if HW.get("M3 nut") != 2: hw_bad.append("M3 nuts: %s, Harry has 2" % HW.get("M3 nut"))
if HW.get("M3 x 4 x 5 insert", 0) + 6 > 40: hw_bad.append("inserts: %s + 6 for the coupon > Harry's 40" % HW.get("M3 x 4 x 5 insert"))
hj = os.path.join(PK, "hardware.json")
if os.path.exists(hj):
    H2 = {k: v for k, v in json.load(open(hj)).items() if k in ALLOWED}
    if H2 != HW: hw_bad.append("pack hardware.json %s != the CAD's %s" % (H2, HW))
rs = re.sub(r"\s+", " ", texts.get("run sheet", ""))
for name, pat in (("M3 x 8 screw", r"M3 x 8 screws (\d+)"), ("M3 nut", r"M3 nuts \(steel, 5\.5 across the flats\) (\d+)"),
                  ("M3 x 4 x 5 insert", r"M3 x 4 x 5 brass inserts \(you have 40\) (\d+)"), ("paperclip", r"Standard paperclips \(0\.9 to 1\.0 wire\) (\d+)")):
    m = re.search(pat, rs)
    if not m: hw_bad.append("run sheet parts list: no '%s' row with a count" % name)
    elif int(m.group(1)) != HW.get(name): hw_bad.append("run sheet says %s x %s, the CAD %s" % (m.group(1), name, HW.get(name)))
for b in hw_bad: print("HARDWARE", b)
print("hardware:", HW, "OK" if not hw_bad else "%d problems" % len(hw_bad))
sys.exit(1 if bad or hw_bad else 0)
