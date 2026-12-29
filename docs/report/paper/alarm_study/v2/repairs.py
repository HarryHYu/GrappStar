"""REPAIRS.md, repairs 1 to 12 and 15, applied to the finished page by paper2.py. Numbers: check3*.json, check4.json."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def apply(T, R, K, L):
    Q = json.load(open(os.path.join(HERE, "check4.json")))

    def sub(old, new, count=1):
        nonlocal T
        assert T.count(old) == count, (T.count(old), old[:70])
        T = T.replace(old, new)

    def cut(start, end, new):
        nonlocal T
        a, b = T.index(start), T.index(end, T.index(start))
        T = T[:a] + new + T[b:]

    one = K["one at a time"].values()
    sh = [100 * x["in_time"] / x["events"] for x in one]
    md = [x["median_from_half"] for x in one]
    lim, mr, cp = Q["limit"], Q["median_range"], Q["cp_5_of_12"]

    # 1 headline, 5 title
    cut('<div class="abs">', "<h2>1.",
        f'<div class="abs"><b>In short: an alarm that waits until half of the way is lost leaves about one second, in most events under two.</b> We timed 12 events in which a robot slipped until at least 85 % of its way was lost: '
        f'eight of a 1.6 m robot on tracks and three of the same robot on tyres, in a Canadian forest, and one of a six-wheeled rover held by an elastic cord. The middle was 1.1 s (0.6 to 13.7 s). With so few events the true middle may be '
        f'{mr[0]:.1f} to {mr[1] + 1e-6:.1f} s. <b>How many events an alarm catches hangs on our own choices.</b> The rule of the plan called 10 to 1 s ahead in 5 of 12, and 13.5 s ahead in one more. Tried afterwards: a limit of 0.3 in place of 0.5 gave '
        f'{lim["0.3"]["in_time"]}, a look back of 0.3 s in place of 1 s gave 10, each with about twice as many calls beside the events. Counted from the moment when the robot really stood, these are {lim["0.5"]["real"]}, {lim["0.3"]["real"]} and '
        f'{Q["look03_real"][0]} (of 11 calls). We did not measure whether one second is enough to stop a robot, and nothing here is about a small rover in dry sand.</div>\n\n')
    T = T.replace("warn a robot that digs in? Public records, mostly of a robot on tracks</title>", "warn a robot that loses its grip? Twelve events in public recordings</title>")
    cut("<h1>", '<p class="by">', "<h1>How early can a simple slip alarm warn a robot that loses its grip?<br>Twelve events in public recordings</h1>\n")

    # 4 who did what, at the top
    cut('<p class="by">', '<div class="abs">',
        '<p class="by">Draft of 29 December 2026. An AI tool (Claude) wrote the plan, looked for the recordings, wrote and ran the programs, made the tables and figures and wrote this draft. The student: [what, with dates]. '
        'Nothing was built or driven for this paper: every number comes from recordings that others made of their own robots. A person still has to check the numbers and the sources.</p>\n')
    cut("<h2>Who did what</h2>", "<h2>Sources</h2>", "")

    # 3 not blind
    sub("One honest limit: the first recording [1] had been used in this project before. Only the second [2] is a fresh test.",
        "We were not blind. By 24 December this project had counted the rule \"half lost\" alone on [1], with a looser event and a shorter look back: it came at least 1 s ahead in 11 of 18. So we knew that the stops are fast. The plan fixes how we count; "
        "it is no test of a guess. It was saved at 05:01 UTC on 29 December (93bb23441), the results at 05:24 (57f82b31a). [2] gave one event.</p>\n"
        f"<p>The plan had fixed the headline \"a simple alarm mostly comes too late\" for a result like this one. We do not use it: 5 of 12 can mean {cp[0]} to {cp[1]} of 100, and with other ways to define an event, changed one at a time (Table 7), "
        f"the share in time went from {min(sh):.0f} to {max(sh):.0f} % and the middle time from {min(md):.2f} to {max(md):.2f} s.")
    sub("This was a search of one morning,", "This was a short search on one day,")
    sub("the same winter and spring drives give 18", "all 51 drives give 18")
    cut("<p><b>Why the project once said 11 of 18.</b>", "<p><b>Slow sensors.</b>", "")

    # 9, 10 signals
    sub("<b>Signals</b>, ten times a second and only from the past: speed of the wheel rim,", "<b>Signals</b>, put on ten steps a second, always the last value that had arrived (current came once a second, wheel speed four times, position five or ten times): speed of the wheel rim or the track,")
    sub("<b>Lost</b> is one minus", "The position in [1] was worked out afterwards, from three satellite receivers and later measurements. No small robot has that, so these are best cases. The clocks of robot and satellite were shifted to the best fit for each drive "
        "(18 s in both March events, 2.4 s in the drive of T5 to T7) and the wheel size was fitted. Times are good to a few tenths of a second.</p>\n<p><b>Lost</b> is one minus")
    sub("yes, 15 + 36 drives", "yes, 51 of 60 drives (6 have no position, in 3 the clocks do not fit), 15 + 36")
    left = Q["artemis_left"]
    sub(f'{left["no RTK position"]} runs without it left out', f'{sum(left.values())} left out: {left["no RTK position"]} without RTK, {left["a file is missing"]} with a missing file, {left["marked INVALID by its makers"]} marked invalid by the makers')

    # 13 one word
    sub("<b>Standstill</b> is the first of those moments; read it as <b>nearly standing (85 % lost)</b>. It is not always a dig-in.", "We call the first of those moments <b>nearly standing</b>.")

    # 6 A1, torque, cord
    sub("The ARTEMIS wheel radius (0.138 m) was taken from its straight drives.",
        f"The ARTEMIS wheel radius (0.138 m) was taken from its straight drives, as if nothing slipped there. Its makers give soft wheels of 30 cm, so 0.15 m without load. A1 counts as an event only because the robot lost {Q['a1']['lost_before']:.2f} "
        "for two seconds before, and the limit is 0.2. From a radius of 0.140 m on it is no event.")
    sub("wheel speed, motor effort, RTK position", "wheel speed, wheel torque, RTK position")
    T = T.replace("ARTEMIS pulls, fresh", "ARTEMIS pull (wheel torque in place of current)")
    cut("<p>These are pulls against a rope,", "<h2>4b.", "<p>The rover pulls on an elastic cord, so the pull grows with every step forward. These 0.7 to 3.2 s belong to the cord and the speed as much as to the soil.</p>\n")
    lo, hi = min(Q["pull_loss"]), max(Q["pull_loss"])
    sub("Most of them lose a little more than 0.2 of their way", f"Five of them lose {lo:.2f} to {hi:.2f} of their way")
    sub("so the plan does not count them, although they end at a standstill.", "so the plan does not count them, although five of the six end nearly standing.")

    # 7 one column of calls
    head = "<tr><th>Rule and setting</th><th>Recordings</th><th class=n>In time</th><th class=n>Late</th><th class=n>Missed</th><th class=n>of these: also older</th><th class=n>Calls beside the events, in 10 minutes</th><th class=n>Middle warning</th></tr>"
    a = T.index("<table><tr><th>Rule and setting</th>")
    b = T.index("</table>", a)
    rows = ["<table>" + head]
    for label, r in R["rules"].items():
        setting = ", ".join(f"{k} = {v}" for k, v in r["setting"].items()) + (" *" if r["inside_budget"] is False else "")
        for n, (k, name) in enumerate((("tune", "FoMo, tuned on"), ("count", "FoMo, counted on"), ("artemis", "ARTEMIS pull (wheel torque in place of current)"))):
            j = r[k]
            first = f"<td rowspan=3><b>{label}</b><br>{setting}</td>" if n == 0 else ""
            total = j["false_slip"] + j["false_nothing"]
            calls = f"{round(total * j['minutes'] / 10)} call{'' if round(total * j['minutes'] / 10) == 1 else 's'} in {j['minutes']:.0f} minute" if k == "artemis" else f"{total:.1f}"
            warn = "" if j["seconds"] is None else f'{j["seconds"]} s, {j["rim_m"]} m'
            rows.append(f'<tr>{first}<td>{name}</td><td class=n>{j["in_time"]} of {j["events"]}</td><td class=n>{j["late"]}</td><td class=n>{j["missed"]}</td><td class=n>{L["older"][label][k]}</td><td class=n>{calls}</td><td class=n>{warn}</td></tr>')
    T = T[:a] + "".join(rows) + T[b:]
    sub("Events caught, and false calls in 10 minutes of forward driving.", "Events caught, and calls beside the events per 10 minutes of forward driving.")
    sub("the one with the fewest was taken.</p>", "the one with the fewest was taken. All four tuned settings are the quietest ones we offered.</p>")

    # 7, 9 the text under Table 5
    f = Q["fate"]
    tune, count = R["rules"]["Half lost, 50 % as it stands"]["tune"], R["rules"]["Half lost, 50 % as it stands"]["count"]
    n_t = round((tune["false_slip"] + tune["false_nothing"]) * tune["minutes"] / 10)
    n_c = round((count["false_slip"] + count["false_nothing"]) * count["minutes"] / 10)
    cut("<p><b>Half lost</b> at 50 %", '<p class="cap"><b>Table 6.</b>',
        f"<p><b>Half lost</b> at 50 % called {n_t} times beside the events in {tune['minutes']:.0f} minutes from November to January and {n_c} times in {count['minutes']:.0f} minutes from March to November. We do not call these false. "
        f"In the 5 s after them another stop that the plan does not count came {f['beside_uncounted_stop']} times; else the driver stopped or went back {f['stopped_or_back']} times; else the robot came along again (lost under 0.2 for 1 s) {f['came_along']} times; "
        f"and it went on slipping {f['went_on_slipping']} times.</p>\n<p><b>Which rule catches more, these events cannot say:</b> \"half lost\" called in time in five, current in four, and none of them is the same. \"Both\" at the same limit can never call before "
        "\"half lost\" alone; that is logic, not a finding. What ten hours of driving do show is the price: current called 21 to 29 times in 10 minutes beside the events, half lost 1.6 to 7.4 times.</p>\n\n")
    cut('<p><b>"Other calls" are not all false.</b>', "<p><b>A lower limit.</b>", "")

    # 12 the limit beside the look back
    rows = "".join(f'<tr><td>{a_}</td><td class=n>{lim[a_.split()[0]]["in_time"]}</td><td class=n>{real}</td><td class=n>{lim[a_.split()[0]]["tune"]} / {lim[a_.split()[0]]["count"]}</td></tr>'
                   for a_, real in (("0.3", lim["0.3"]["real"]), ("0.4", lim["0.4"]["real"]), ("0.5 (the plan)", lim["0.5"]["real"]), ("0.7 (tuned)", "not counted")))
    cut("<p><b>A lower limit.</b>", "<p><b>This study cannot judge motor current",
        '<p class="cap"><b>Table 9.</b> "Half lost" at other limits, looked at after the data were seen. Look back 1 s.</p>\n'
        "<table><tr><th>Limit</th><th class=n>In time, of 12 (C2 is older, so not in)</th><th class=n>At least 1 s before the real stop, of 12 (with C2)</th><th class=n>Calls beside the events in 10 minutes: Nov to Jan / Mar to Nov</th></tr>"
        f"{rows}</table>\n")
    sub("<b>In these events the ground is often faster than the alarm.</b> ", "")

    # 11 and 13, section 3 and below Table 5
    sub("The two events of the spring to autumn drives are slow ones and would flatter any rule. All events of the fastest kind are in the winter half.",
        "Both events of the second half are from one day, 14 March.</p>\n<p>Our clock looks back one second, so it is late. With a speed worked out afterwards, 85 % was lost 0.4 to 0.9 s earlier in nine of the eleven events of [1]. Counted from there, "
        "the rule of the plan called at that moment or within 0.3 s of it in T1, T2, T7 and T8, and at least 1 s ahead in T3, T5, C1, C2 and A1.")
    sub('<p><b>Half lost</b> at 50 % called', f"<p>T3 came free by itself: under half lost again after {Q['t3_under_half_after_s']} s, 54 m of way in the next 45 s. C2 crept on at 0.2 m/s. In the nine other events of [1] the driver stopped or went back after 0.7 to 2.3 s.</p>\n<p><b>Half lost</b> at 50 % called")

    # 8 section 5
    sub("In an earlier count on [1], the drivers, who went back about 1 s after the robot stood, got out at the first try in 23 of 26 places; one time the robot never came out. That says that backing out often works after a standstill on that robot and that ground, not that an alarm would have saved anything.",
        "In an earlier count on [1], after hard slipping (at least half of the way lost) the drivers got out at the first try in 23 of 26 places. Once, on 15 April on tyres, the robot never came out. That place is <b>not</b> among our 12 events, because the driver "
        "went back before 85 % was lost: our definition misses the worst case. Backing out often worked on that robot and that ground; that is not to say an alarm would have saved anything.")

    # 11 section 6
    sub("and the plan asked for a lead of more than one event in both halves and in the fresh recordings, which no rule has.", "and the plan's own test for a better rule could not be passed at all, because the fresh recordings gave only one event.")
    sub("They say nothing about small rovers, dry sand,", "They come from robots far heavier than a small rover, in snow and on farm soil. They are no forecast for a light rover in sand, neither longer nor shorter, and they say nothing about small rovers, dry sand,")
    sub("and five dig-ins would tell more", "and twenty dig-ins would tell more")

    # 2 earlier work
    sub("report a warning on average 2.9 s and 1.8 m before it was fully stuck. Their method uses models of the robot, ours a single threshold; we have only read their abstract.",
        "timed 17 stops: on average 2.9 s and 1.8 m from the start of a stop to zero speed. Their detector called on average 2.2 s and 1.0 m before zero speed in 11 of them (0.7 to 6.6 s), and before the stop had even begun in the other 6. "
        "On Mars a slip check with \"more than 50%\" as the example stopped several drives before they dug in (Maimone and others 2007 [9]), and Curiosity stops by default at 60 % once or 40 % twice in a row [6].")
    sub("doi.org/10.1115/1.4056408.</li></ol>", "doi.org/10.1115/1.4056408; full text par.nsf.gov/servlets/purl/10387711.</li>\n<li>M. Maimone, Y. Cheng, L. Matthies, \"Two years of visual odometry on the Mars Exploration Rovers\", J. Field Robotics, 2007. robotics.jpl.nasa.gov/media/documents/rob-06-0081.R4.pdf.</li></ol>")

    # 5 words
    sub("They can show that", "They can show that") if "They can show that" in T else None
    for old, new in (("We wanted a wheeled robot that digs in,", "We wanted a wheeled robot that digs in,"),
                     ("T3 was no dig-in: the robot was", "T3 was no dig-in: the robot was"), (", then came free with turning wheels", ", then drove off with turning wheels"), ("T3 was no dig-in:", "T3 came free by itself:"), ("An AI tool did the search (see the end).", "An AI tool did the search."),
                     ("These are pulls against a rope, not dig-ins in sand", "These are pulls against a rope"),
                     ("how often a given ground leads to a dig-in", "how often a given ground makes a robot lose its grip"),
                     ("twenty dig-ins would tell more", "twenty stops of your own would tell more"),
                     ("Time until standstill, for every event.", "Time until nearly standing, for every event."),
                     ("Ten seconds before and three after the standstill of two events.", "Ten seconds before and three after two events turn to nearly standing."),
                     ("until standstill.", "until nearly standing."), ("to standstill?", "to nearly standing?"), ("up to the standstill.", "up to that moment."),
                     ("before the plan's standstill", "before the plan's moment"), ("Orange: current, times the usual. Red: standstill.", "Orange: current, times the usual. Red: nearly standing.")):
        T = T.replace(old, new)
    T = re.sub(r"\bstandstill\b", "moment of nearly standing", T)
    return T


def figure2(R, Q):
    """as paper.py's Figure 2, with T9 above, the axis to 3 and the line at which the current rule calls"""
    W, H = 640, 170
    traces = {"FoMo, a winter drive (T9, tyres)": Q["trace_T9"], "ARTEMIS, a pull (current = wheel torque)": R["traces"]["ARTEMIS, a pull"]}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H * 2 + 14}" font-family="Arial" font-size="10">']
    for k, (name, t) in enumerate(traces.items()):
        top = k * H
        x = lambda i: 40 + i * 580 / 130
        y = lambda v: top + 140 - max(0.0, min(v, 3.0)) * 40
        s.append(f'<text x="40" y="{top + 12}" font-weight="bold">{name}</text>')
        for v in (0, .5, 1, 2, 3):
            s.append(f'<line x1="40" y1="{y(v)}" x2="620" y2="{y(v)}" stroke="#ddd"/><text x="34" y="{y(v) + 3}" text-anchor="end">{v}</text>')
        s.append(f'<line x1="40" y1="{y(2.2)}" x2="620" y2="{y(2.2)}" stroke="#d9822b" stroke-dasharray="4 3"/><text x="618" y="{y(2.2) - 3}" text-anchor="end">current rule: 2.2</text>')
        s.append(f'<line x1="{x(100)}" y1="{top + 18}" x2="{x(100)}" y2="{y(0)}" stroke="#c00"/>')
        for sec in range(-10, 4, 2):
            s.append(f'<text x="{x(100 + 10 * sec)}" y="{top + 154}" text-anchor="middle">{sec} s</text>')
        peak = max([v for v in t["wheel"] if v is not None] or [1])
        for key, colour, scale, width in (("lost", "#1f4e79", 1.0, 2.2), ("wheel", "#888", 1 / peak, 1.2), ("current", "#d9822b", 1.0, 1.2)):
            pts, lines = [], []
            for i, v in enumerate(t[key]):
                if v is None:
                    lines.append(pts)
                    pts = []
                else:
                    pts.append(f"{x(i):.1f},{y(v * scale):.1f}")
            for p in lines + [pts]:
                if len(p) > 1:
                    s.append(f'<polyline fill="none" stroke="{colour}" stroke-width="{width}" points="{" ".join(p)}"/>')
    s.append(f'<text x="40" y="{H * 2 + 10}">Dark blue: share of the way lost. Grey: wheel speed (1 = its largest). Orange: current, times the usual. Red: nearly standing.</text></svg>')
    open(os.path.join(HERE, "traces.svg"), "w").write("".join(s))
    p = os.path.join(HERE, "margins.svg")
    m = open(p).read()
    assert "Red: the 1 s needed to stop." in m
    m = m.replace("Red: the 1 s needed to stop.", "Red: our guess of 1 s to stop.").replace("seconds before the standstill.", "s before nearly standing.")
    open(p, "w").write(m)
    p = os.path.join(HERE, "curve.svg")
    c = open(p).read().replace("at least 1 s before the standstill.", "at least 1 s before nearly standing.")
    open(p, "w").write(c)
