"""Version 2 of the paper: version 1's text and tables (../template.html, ../paper.py) with the readers' repairs.
    python3 paper2.py && node make.js          (numbers: ../numbers.json and numbers2.json from study2.py)"""
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.join(HERE, "..")
sys.path.insert(0, UP)
import paper as P  # noqa: E402

R = json.load(open(os.path.join(UP, "numbers.json")))
N = json.load(open(os.path.join(HERE, "numbers2.json")))
T = open(os.path.join(UP, "template.html")).read()
HALF = "Half lost, 50 % as it stands"


def sub(old, new):
    global T
    assert T.count(old) == 1, old[:60]
    T = T.replace(old, new)


def cell(x):
    return f'{x["in_time"]} / {x["late"]} / {x["missed"]}'


mt, all_ = P.margin_table(R)
mt = mt.replace(" (3.8 to 3.8)", "").replace(" (2.3 to 2.3)", "")
b = np.array([x["from_05"] for x in all_])
half = R["rules"][HALF]
w1, w3 = N["window_rates"]["1.0 s"]["all"], N["window_rates"]["0.3 s"]["all"]
short = N["window"]["short_calls_same_stop"]
events = P.event_table(R).replace("<th>Event</th>", "<th>Event</th><th>Moved on</th>")
import study2  # noqa: E402
for key, mark in (("tune", "T"), ("count", "C"), ("artemis", "A")):
    for i, m in enumerate(R["margins"][key]):
        old = f"<tr><td>{mark}{i + 1}</td>"
        assert events.count(old) == 1
        events = events.replace(old, f"{old}<td>{study2.group(m['run'])}</td>")

sub("font:9.3pt/1.28", "font:9.1pt/1.26")
sub("<title>How early can a simple slip alarm warn a wheeled robot? Tested on public records</title>",
    "<title>How early can a simple slip alarm warn a robot that digs in? Public records, mostly of a robot on tracks</title>")
sub("<h1>How early can a simple slip alarm warn a wheeled robot?<br>Tested on public records</h1>",
    "<h1>How early can a simple slip alarm warn a robot that digs in?<br>Public records: 8 events on tracks, 4 on wheels</h1>")
sub("Draft of 29 December 2026, a school project.", "Second draft of 29 December 2026, a school project.")
start, end = T.index('<div class="abs">'), T.index("<h2>1.")
T = T[:start] + (f'<div class="abs"><b>In short: how much warning a simple alarm gives depends on how long it looks back.</b> We wanted wheeled robots and got mostly a tracked one: of {len(b)} dig-ins in two public recordings, '
                 f'<b>8 are a robot on tracks in winter</b>, 3 the same robot on tyres and 1 a six-wheeled rover pulling a rope. With the plan\'s look-back of 1 s, "half of the way lost" called at least 1 s before the standstill in '
                 f'{w1["in_time"]} of {w1["events"]} (tracks 4 of 8, tyres 0 of 3, rope 1 of 1), and from half lost to standstill took {np.median(b):.1f} s in the middle. With a look-back of 0.3 s, tried after seeing that, it was '
                 f'{w3["in_time"]} of {w3["events"]} (tracks 7, tyres 2, rope 1), with about twice as many other calls ({w3["per10"]} instead of {w1["per10"]} in 10 minutes). One blind run of 72 s with the rule then fixed: one event, called late, and more other calls than the old rule. The idea is not new [8]. No rule can be called the best with so few events.</div>\n\n') + T[end:]
sub("a person or a program still needs that second to stop the wheels.", "we <b>chose</b> that second as the time to stop the wheels; we have no source for it. With 0.5 s instead, "
    f'{N["need"]["0.5"]["in_time"]} of 12 calls of "half lost" count as in time, with 2 s only {N["need"]["2.0"]["in_time"]}.')
sub("We wanted a wheeled robot that digs in,", "We wanted a wheeled robot that digs in,")
sub("This was a search of one morning, not a systematic review.", "This was a search of one morning, not a systematic review. An AI tool did the search (see the end).")
sub("<p>We found no time series from the Moon,", "<p>A second search ran two more open sets with the unchanged plan: a skid-steer rover on firm concrete slopes (12.2 minutes forward, Zenodo 24167489) and a small rover in a lunar analogue (2.5 minutes, "
    "SPICE-HL3, Zenodo 13970077). <b>Neither has an event.</b> \"Half lost\" called 7 and 4 times there.</p>\n<p>Earlier work already warns this way: Lines, Elliott and Ray [8] used the sensors of a four-wheeled rover in compressible snow and report a warning "
    "on average 2.9 s and 1.8 m before it was fully stuck. Their method uses models of the robot, ours a single threshold; we have only read their abstract.</p>\n<p>We found no time series from the Moon,")
C = json.load(open(os.path.join(HERE, "curve.json")))
at = lambda g, v: next(x for x in C[g] if x["look"] == v)
s1, s3 = sum(at(g, 1.0)["in_time"] for g in ("tracks", "tyres", "rope")), sum(at(g, .3)["in_time"] for g in ("tracks", "tyres", "rope"))
fr = C["fixed rule, quiet 3 s"]
sub("<h2>5. Would driving back", '<h2>4b. The look-back, on tracks and on tyres</h2>\n'
    '<p><b>Everything in this part was chosen after seeing the data.</b> "Lost" over the last second reacts late. Figure 3 shows "half lost" for look-backs from 0.1 to 2 s. '
    f'Here the way over ground is the straight distance between two positions, so at 1.0 s it gives {s1} of 12, not the 5 of the plan: the plan\'s ground speed was itself smoothed over 0.3 s, which adds delay. At 0.3 s both ways give {s3} of 12. '
    f'Against the earlier "real stop" of the 0.3 s signal (up to {max(N["real_stop"]["earlier_by"])} s before the plan\'s standstill) the counts fall to 7 of 11 calls, from 4 at 1 s.</p>\n'
    '<figure><img src="curve.svg"><figcaption><b>Figure 3.</b> Events called in time against other calls. One event on a rope is left out (always in time). With three events on tyres the bars say almost nothing.</figcaption></figure>\n'
    f'<p><b>For a small rover:</b> look back as briefly as your ground-speed sensor stays quiet, here 0.2 to 0.3 s, and count its own false calls first: a camera on a small rover is noisier than the satellite receiver used here.</p>\n'
    f'<p><b>The one rule fixed for the next recordings:</b> more than half lost over the last 0.3 s, three samples in a row, no call in the first 3 s after the wheels begin. On the recordings above (chosen on them) it gives {fr["in_time"]} of {fr["events"]} in time and {fr["other_per10"]} other calls in 10 minutes.</p>\n'
    '<p><b>One blind run.</b> Rule and forecast were committed before 17 unopened runs of the ARTEMIS rover were read (sill crossings and turns; file <i>v2/BLIND.md</i>). 13 had no usable position or were marked invalid. In the 4 left (72 s of driving) there was one event: called <b>late</b>. '
    'The fixed rule made <b>4 other calls</b>, the old 1 s rule 1. So the first blind look does not speak for the new rule, and it is far too short to speak against it.</p>\n'
    '<p><b>Why the project once said 11 of 18.</b> An older count of this project on the same robot (file <i>WHEEL_COUNT.md</i>: "half lost and current 1.3 times usual", wheel speed made 20 % wrong) differs in four ways: it counted a call at <b>any</b> time before the stop, not 1 s before; '
    'its events were looser (18); it took the ground speed over 0.3 s, not 1 s; and it asked for motor current too. It is not comparable with the tables here.</p>\n'
    '<p><b>Slow sensors.</b> In [1] the motor current was logged once a second and the wheel speed four times; a value is held until the next one. So a rule with current sees values up to 1 s old, and "3 samples in a row" can be one single reading. '
    'As a test we let the current run 0.5 s and 1.0 s ahead, which no real alarm can: "current alone" stayed at 4 of 12 in time, "half lost and current" gave 1 and 2 of 12. Faster logging of the same current may still behave differently; this cannot be tested here.</p>\n'
    "\n<h2>5. Would driving back")
sub('<p class="cap"><b>Table 5.</b> Event by event, two of the rules.</p>', '<p class="cap"><b>Table 5.</b> Event by event, two of the rules. <b>"Missed" can mean called too early:</b> before C2, "half lost" called 13.5 s ahead, outside the 10 s of the plan (counted as in time it would be 6 of 12, not 5); current alone did the same 12.5 s before C1.</p>')
sub("that warning times of about a second occur often, on a large robot in snow and on a rover held by a rope,", "that with a 1 s look-back warning times of about a second occur often, mostly on a tracked robot in snow,")
sub("Do not count on an alarm to leave you time to think.", "Do not count on an alarm to leave you time to think, and look back a short time if you can bear the extra calls.")
sub('<h2>Sources</h2>', '<h2>Who did what</h2>\n<p>An AI tool did the search for recordings, wrote the programs and wrote the first draft and this one. The repairs of this draft answer comments of readers. A person still has to check the numbers and the sources before it is handed in.</p>\n<h2>Sources</h2>')
sub("<li>This project: docs/next_version/who_gets_stuck/point_of_no_return and jetson_smart/HOW_LONG_SPIN.md.</li></ol>",
    "<li>This project: docs/next_version/who_gets_stuck/point_of_no_return and jetson_smart/HOW_LONG_SPIN.md.</li>\n<li>A. P. Lines, J. Elliott, L. E. Ray, \"Incipient immobilization detection for lightweight rovers operating in deformable terrain\", J. Autonomous Vehicles and Systems 2(3), 031001, 2022. doi.org/10.1115/1.4056408.</li></ol>")
sub("<i>node make.js</i> makes this PDF.", "<i>node make.js</i> makes this PDF. For this draft: <i>v2/study2.py</i>, <i>v2/curve.py</i> (Figure 3), <i>v2/blind.py</i>, <i>v2/check3.py</i>, <i>v2/check3b.py</i>, <i>v2/paper2.py</i>, <i>v2/make.js</i>.")


K = json.load(open(os.path.join(HERE, "check3.json")))
L = json.load(open(os.path.join(HERE, "check3b.json")))
one = K["one at a time"]
shares = [100 * x["in_time"] / x["events"] for x in one.values()]
meds = [x["median_from_half"] for x in one.values()]
ok05 = [e["mark"] for e in L["events"] if e["lead"] is not None and e["lead"] >= .5]
ok10 = [e["mark"] for e in L["events"] if e["lead"] is not None and e["lead"] >= 1.0]


def definitions_table():
    s = ["<table><tr><th>What was changed (one thing at a time)</th><th class=n>Events</th><th class=n>In time</th><th class=n>Half lost to nearly standing, middle</th></tr>"]
    for label, x in [("nothing: the plan", K["plan"])] + list(one.items()):
        s.append(f'<tr><td>{label}</td><td class=n>{x["events"]}</td><td class=n>{x["in_time"]}</td><td class=n>{x["median_from_half"]:.2f} s</td></tr>')
    return "".join(s) + "</table>"


def moments_table():
    s = ["<table><tr><th>Event</th>" + "".join(f"<th class=n>{e['mark']}</th>" for e in L["events"]) + "</tr>"]
    for label, f in (("call before nearly standing, s", lambda e: "" if e["lead"] is None else e["lead"]), ("our moment is late by, s", lambda e: "" if e["clock_late"] is None else e["clock_late"])):
        s.append(f"<tr><td>{label}</td>" + "".join(f"<td class=n>{f(e)}</td>" for e in L["events"]) + "</tr>")
    return "".join(s) + "</table>"


# "also older" as its own column of Table 4
rules = P.rules_table(R)
parts = rules.replace("<th class=n>Missed</th>", "<th class=n>Missed</th><th class=n>of these: also older</th>").split("</tr>")
older = [L["older"][label][k] for label in R["rules"] for k, _ in P.SETS]
for i, n in enumerate(older):
    row = parts[i + 1]
    cells = row.split("<td class=n>")                 # in time, late, missed, false with slip, ...
    cells.insert(4, f"{n}</td>")
    parts[i + 1] = "<td class=n>".join(cells)
rules = "</tr>".join(parts)

t3 = one and L["events"][2]
o = L["other_calls"]
lim = K["limit 0.3"]
a = T.index('<div class="abs">')
b_ = T.index("<h2>1.")
T = T[:a] + (f'<div class="abs"><b>In short: a simple alarm gives about one second.</b> Of {len(b)} moments in two public recordings where a robot nearly stood with turning wheels, <b>8 are a robot on tracks in winter</b>, 3 the same robot on tyres and 1 a six-wheeled rover pulling a rope. '
             f'From "half of the way lost" to nearly standing took {np.median(b):.1f} s in the middle ({min(meds):.1f} to {max(meds):.1f} s when one definition is changed). How often a call came at least 1 s ahead is <b>not</b> a firm number: '
             f'{w1["in_time"]} of {w1["events"]} with the plan\'s definitions, between {min(shares):.0f} and {max(shares):.0f} % with other fair ones, {w3["in_time"]} of {w3["events"]} with a look-back of 0.3 s at about twice the other calls. '
             f'The idea is not new [8]. Motor current was logged too slowly to be judged. No rule can be called the best.</div>\n\n') + T[b_:]

sub(f'With 0.5 s instead, {N["need"]["0.5"]["in_time"]} of 12 calls of "half lost" count as in time, with 2 s only {N["need"]["2.0"]["in_time"]}.',
    f'Timed by the speed around each moment, which no alarm can know, only {len(ok05)} of 12 calls came even 0.5 s before the robot nearly stood (part 4c).')
sub("<b>Standstill</b> is the first of those moments.", "<b>Standstill</b> is the first of those moments; read it as <b>nearly standing (85 % lost)</b>. It is not always a dig-in.")

new = (f'<h2>4c. Looked at afterwards, not in the plan</h2>\n<p>A reader recomputed the results from the raw recordings and asked for these. Each was checked again here (<i>v2/check3.py</i>, <i>check3b.py</i>).</p>\n'
       f'<p class="cap"><b>Table 7.</b> "Half lost, 50 %" with other fair definitions. With all of them changed together ({K["all together"]["cases"]} combinations) the share in time runs from {K["all together"]["share_lo"]:.0f} to {K["all together"]["share_hi"]:.0f} %, on anything from {K["all together"]["events_lo"]} to {K["all together"]["events_hi"]} events.</p>\n'
       f'{definitions_table()}\n'
       f'<p><b>Two events are weak.</b> T3 was no dig-in: the robot was under 0.1 m/s for {L["events"][2]["under_01_s"]} s, then came free with turning wheels and drove {L["events"][2]["way_after_m"]:.0f} m. In C2 it crept on at about 0.2 m/s for some 3 s. Without T3, "half lost" was in time in 4 of 11.</p>\n'
       f'<p><b>Our moment is late.</b> A 1 s window that looks only backwards notes the stop after it happened. With the speed from 0.25 s before to 0.25 s after each moment:</p>\n'
       f'<p class="cap"><b>Table 8.</b> Seconds from the "half lost" call of the plan to nearly standing, timed this way (C2: the call that counted as missed). At least 0.5 s ahead: {len(ok05)} of 12; at least 1 s: {len(ok10)} of 12.</p>\n{moments_table()}\n'
       f'<p><b>"Other calls" are not all false.</b> Of {o["all"]} calls of "half lost" away from any event, within 3 s the robot nearly stood (under 0.1 m/s for half a second) after {o["nearly_stood"]}, the driver stopped the wheels after {o["driver_stopped"]} more, and neither happened after {o["neither"]}.</p>\n'
       f'<p><b>A lower limit.</b> "More than 0.3 lost" in place of 0.5 is in time in {lim["in_time"]} of {lim["events"]}, with {lim["other"]} other calls in place of {K["plan"]["other"]}.</p>\n'
       f'<p><b>This study cannot judge motor current:</b> it was recorded once a second.</p>\n')
sub("<p><b>One blind run.</b>", new + "<p><b>One blind run.</b>")
sub("that with a 1 s look-back warning times of about a second occur often, mostly on a tracked robot in snow,", "that a simple alarm gives about a second, mostly seen on a tracked robot in snow,")

sub("and that a current threshold alone cries on ordinary drives.", "and that a current threshold on this once-a-second log called often on ordinary drives, which says little about a faster one.")

fill = dict(N=len(b), UNDER2=int((b < 2).sum()), UNDER1=int((b < 1).sum()), MED=f"{np.median(b):.1f}", MARGINS=mt, RULES=rules, PULLING=P.pulling_table(R), EVENTS=events,
            HS_T=half["tune"]["false_slip"], HS_C=half["count"]["false_slip"], RUNS_T=R["sets"]["tune"]["runs"], RUNS_C=R["sets"]["count"]["runs"], MIN_T=R["sets"]["tune"]["minutes"], MIN_C=R["sets"]["count"]["minutes"],
            RADIUS=R["artemis_radius_m"], NORTK=R["artemis_left_out"].get("no RTK position", 0), PULLS=R["sets"]["artemis"]["runs"], STRAIGHT=R["sets"]["artemis_straight"]["runs"])
for k, v in fill.items():
    T = T.replace("{{" + k + "}}", str(v))
assert "{{" not in T
for f in ("margins.svg", "traces.svg"):
    shutil.copy(os.path.join(UP, f), os.path.join(HERE, f))
import repairs  # noqa: E402
repairs.figure2(R, json.load(open(os.path.join(HERE, "check4.json"))))
T = repairs.apply(T, R, K, L)
open(os.path.join(HERE, "paper.html"), "w").write(T)
