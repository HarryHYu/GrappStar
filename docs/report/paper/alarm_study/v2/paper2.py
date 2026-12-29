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


def group_table():
    s = ["<table><tr><th>Rule</th><th class=n>Tracks, 8 events</th><th class=n>Other calls /10 min</th><th class=n>Tyres, 3 events</th><th class=n>Other calls /10 min</th><th class=n>Rope pull, 1 event</th></tr>"]
    for label, r in N["rules"].items():
        s.append(f'<tr><td>{label}</td><td class=n>{cell(r["tracks"])}</td><td class=n>{r["tracks"]["per10"]}</td><td class=n>{cell(r["tyres"])}</td><td class=n>{r["tyres"]["per10"]}</td><td class=n>{cell(r["rope"])}</td></tr>')
    return "".join(s) + "</table>"


def window_table():
    a, b, real = N["window"]["one_second"], N["window"]["short_calls_same_stop"], N["real_stop"]
    n = lambda v: f'{sum(x is not None and x >= 1 for x in v)} of {sum(x is not None for x in v)}'
    s = ["<table><tr><th>Look-back</th><th class=n>Calls at least 1 s before the standstill of the plan</th><th class=n>... before the earlier 'real stop'</th><th class=n>Other calls /10 min: tracks</th><th class=n>tyres</th><th class=n>all</th></tr>"]
    for label, key, v, w in (("1.0 s (the plan)", "1.0 s", a, real["one_second"]), ("0.3 s (added after)", "0.3 s", b, real["short"])):
        r = N["window_rates"][key]
        s.append(f'<tr><td>{label}</td><td class=n>{n(v)}</td><td class=n>{n(w)}</td><td class=n>{r["tracks"]["per10"]}</td><td class=n>{r["tyres"]["per10"]}</td><td class=n>{r["all"]["per10"]}</td></tr>')
    return "".join(s) + "</table>"


mt, all_ = P.margin_table(R)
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
                 f'{w3["in_time"]} of {w3["events"]} (tracks 7, tyres 2, rope 1), with about twice as many other calls ({w3["per10"]} instead of {w1["per10"]} in 10 minutes). The idea is not new [8]. No rule can be called the best with so few events.</div>\n\n') + T[end:]
sub("a person or a program still needs that second to stop the wheels.", "we <b>chose</b> that second as the time to stop the wheels; we have no source for it. With 0.5 s instead, "
    f'{N["need"]["0.5"]["in_time"]} of 12 calls of "half lost" count as in time, with 2 s only {N["need"]["2.0"]["in_time"]}.')
sub("We wanted a wheeled robot that digs in,", "We wanted a wheeled robot that digs in,")
sub("This was a search of one morning, not a systematic review.", "This was a search of one morning, not a systematic review. An AI tool did the search (see the end).")
sub("<p>We found no time series from the Moon,", "<p>A second search ran two more open sets with the unchanged plan: a skid-steer rover on firm concrete slopes (12.2 minutes forward, Zenodo 24167489) and a small rover in a lunar analogue (2.5 minutes, "
    "SPICE-HL3, Zenodo 13970077). <b>Neither has an event.</b> \"Half lost\" called 7 and 4 times there.</p>\n<p>Earlier work already warns this way: Lines, Elliott and Ray [8] used the sensors of a four-wheeled rover in compressible snow and report a warning "
    "on average 2.9 s and 1.8 m before it was fully stuck. Their method uses models of the robot, ours a single threshold; we have only read their abstract.</p>\n<p>We found no time series from the Moon,")
sub("<h2>5. Would driving back", '<p class="cap"><b>Table 7.</b> The same rules, separately for what the robot moved on: in time / late / missed. FoMo ran on tracks from January to April and on tyres otherwise [1]; two event days (30 January, 14 March) are not in that paper\'s table of deployments and are counted as tracks by the months.</p>\n'
    f'{group_table()}\n<p><b>On tyres no "half lost" call came in time with the plan\'s look-back</b> (three events). The rope rate rests on one minute.</p>\n'
    '<h2>4b. The look-back decides the headline</h2>\n<p>"Lost" over the last 1.0 s reacts late: half a second after a sudden stop it still says about half. The readers asked for 0.3 s. '
    'This was <b>not in the plan</b> and was tried after the results were known.</p>\n'
    f'<p class="cap"><b>Table 8.</b> "Half lost, 50 %" with two look-backs, the same {len(b)} events. The standstill of the plan is found with the 1 s signal and so comes late: the 0.3 s signal says standing up to {max(N["real_stop"]["earlier_by"])} s earlier (the "real stop").</p>\n'
    f'{window_table()}\n<p><b>Why the project once said 11 of 18.</b> An older count of this project on the same robot (file <i>WHEEL_COUNT.md</i>: "half lost and current 1.3 times usual", wheel speed made 20 % wrong) differs in four ways: it counted a call at <b>any</b> time before the stop, not 1 s before; '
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
sub("<i>node make.js</i> makes this PDF.", "<i>node make.js</i> makes this PDF. For this draft: <i>v2/study2.py</i> (Tables 7 and 8), <i>v2/paper2.py</i>, <i>v2/make.js</i>.")

fill = dict(N=len(b), UNDER2=int((b < 2).sum()), UNDER1=int((b < 1).sum()), MED=f"{np.median(b):.1f}", MARGINS=mt, RULES=P.rules_table(R), PULLING=P.pulling_table(R), EVENTS=events,
            HS_T=half["tune"]["false_slip"], HS_C=half["count"]["false_slip"], RUNS_T=R["sets"]["tune"]["runs"], RUNS_C=R["sets"]["count"]["runs"], MIN_T=R["sets"]["tune"]["minutes"], MIN_C=R["sets"]["count"]["minutes"],
            RADIUS=R["artemis_radius_m"], NORTK=R["artemis_left_out"].get("no RTK position", 0), PULLS=R["sets"]["artemis"]["runs"], STRAIGHT=R["sets"]["artemis_straight"]["runs"])
for k, v in fill.items():
    T = T.replace("{{" + k + "}}", str(v))
assert "{{" not in T
for f in ("margins.svg", "traces.svg"):
    shutil.copy(os.path.join(UP, f), os.path.join(HERE, f))
open(os.path.join(HERE, "paper.html"), "w").write(T)
