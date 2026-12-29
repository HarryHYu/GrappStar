"""Makes paper.html and every table and figure in it from the numbers of study.py. Then: node make.js"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = (("tune", "FoMo, tuned on"), ("count", "FoMo, counted on"), ("artemis", "ARTEMIS pulls, fresh"))


def figure(R):
    """one line per event: seconds from half lost, and from 0.2 lost, to standstill"""
    rows = [(("T" if k == "tune" else "C" if k == "count" else "A") + str(n + 1), m) for k in ("tune", "count", "artemis") for n, m in enumerate(R["margins"][k])]
    rows.sort(key=lambda r: r[1]["from_05"])
    W, left, top, step, scale = 640, 46, 16, 15, 25.0
    H = top + step * len(rows) + 34
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial" font-size="10">']
    for sec in range(0, 23, 2):
        x = left + sec * scale
        s.append(f'<line x1="{x}" y1="{top - 8}" x2="{x}" y2="{H - 30}" stroke="#ddd"/><text x="{x}" y="{H - 18}" text-anchor="middle">{sec}</text>')
    x = left + 1 * scale
    s.append(f'<line x1="{x}" y1="{top - 8}" x2="{x}" y2="{H - 30}" stroke="#c00" stroke-dasharray="3 2"/>')
    for i, (g, m) in enumerate(rows):
        y = top + step * i
        s.append(f'<text x="{left - 8}" y="{y + 3}" text-anchor="end">{g}</text><line x1="{left}" y1="{y}" x2="{left + min(m["from_02"], 22) * scale}" y2="{y}" stroke="#9bb7d4" stroke-width="3"/>')
        s.append(f'<line x1="{left}" y1="{y}" x2="{left + min(m["from_05"], 22) * scale}" y2="{y}" stroke="#1f4e79" stroke-width="7"/>')
    s.append(f'<text x="{left}" y="{H - 4}">seconds before the standstill. Dark: since half of the way was lost. Light: since a fifth was lost. Red: the 1 s needed to stop.</text></svg>')
    open(os.path.join(HERE, "margins.svg"), "w").write("".join(s))


def rules_table(R):
    s = ["<table><tr><th>Rule and setting</th><th>Recordings</th><th class=n>In time</th><th class=n>Late</th><th class=n>Missed</th><th class=n>False, with slip</th><th class=n>False, for nothing</th><th class=n>Middle warning</th></tr>"]
    for label, r in R["rules"].items():
        setting = ", ".join(f"{k} = {v}" for k, v in r["setting"].items())
        mark = " *" if r["inside_budget"] is False else ""
        for n, (k, name) in enumerate(SETS):
            j = r[k]
            head = f"<td rowspan=3><b>{label}</b><br>{setting}{mark}</td>" if n == 0 else ""
            warn = "" if j["seconds"] is None else f'{j["seconds"]} s, {j["rim_m"]} m'
            s.append(f'<tr>{head}<td>{name}</td><td class=n>{j["in_time"]} of {j["events"]}</td><td class=n>{j["late"]}</td><td class=n>{j["missed"]}</td><td class=n>{j["false_slip"]}</td><td class=n>{j["false_nothing"]}</td><td class=n>{warn}</td></tr>')
    return "".join(s) + "</table>"


def margin_table(R):
    s = ["<table><tr><th>Recordings</th><th class=n>Events</th><th class=n>From a fifth lost: middle (range)</th><th class=n>under 2 s</th><th class=n>From half lost: middle (range)</th><th class=n>under 2 s</th><th class=n>under 1 s</th></tr>"]
    all_ = []
    for k, name in SETS + (("all", "All together"),):
        m = all_ if k == "all" else R["margins"][k]
        if k != "all":
            all_ += m
        a, b = np.array([x["from_02"] for x in m]), np.array([x["from_05"] for x in m])
        s.append(f"<tr><td>{name}</td><td class=n>{len(m)}</td><td class=n>{np.median(a):.1f} s ({a.min():.1f} to {a.max():.1f})</td><td class=n>{(a < 2).sum()}</td><td class=n>{np.median(b):.1f} s ({b.min():.1f} to {b.max():.1f})</td><td class=n>{(b < 2).sum()}</td><td class=n>{(b < 1).sum()}</td></tr>")
    return "".join(s) + "</table>", all_


def pulling_table(R):
    s = ["<table><tr><th>Pulling run (ground)</th><th>Counted as event?</th><th class=n>'Half lost' calls at</th><th class=n>85 % lost at</th><th class=n>Between</th></tr>"]
    for x in R["pulling"]:
        f = lambda v: "never" if v is None else f"{v:.1f} s"
        s.append(f'<tr><td>{x["run"]}</td><td>{"yes" if x["scored"] else "no"}</td><td class=n>{f(x["call"])}</td><td class=n>{f(x["standstill"])}</td><td class=n>{"" if x["seconds"] is None else f(x["seconds"])}</td></tr>')
    return "".join(s) + "</table>"


def trace_figure(R):
    W, H = 640, 150
    names = list(R["traces"])
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H * len(names) + 14}" font-family="Arial" font-size="10">']
    for k, name in enumerate(names):
        t, top = R["traces"][name], k * H
        x = lambda i: 40 + i * 580 / 130
        y = lambda v: top + 120 - max(0.0, min(v, 2.0)) * 50
        s.append(f'<text x="40" y="{top + 12}" font-weight="bold">{name}</text>')
        for v in (0, .5, 1, 2):
            s.append(f'<line x1="40" y1="{y(v)}" x2="620" y2="{y(v)}" stroke="#ddd"/><text x="34" y="{y(v) + 3}" text-anchor="end">{v}</text>')
        s.append(f'<line x1="{x(100)}" y1="{top + 16}" x2="{x(100)}" y2="{y(0)}" stroke="#c00"/>')
        for sec in range(-10, 4, 2):
            s.append(f'<text x="{x(100 + 10 * sec)}" y="{top + 134}" text-anchor="middle">{sec} s</text>')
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
    s.append(f'<text x="40" y="{H * len(names) + 10}">Dark blue: share of the way lost. Grey: wheel speed (1 = its largest). Orange: current, times the usual. Red: standstill.</text></svg>')
    open(os.path.join(HERE, "traces.svg"), "w").write("".join(s))


def event_table(R):
    s = ["<table><tr><th>Event</th><th class=n>From a fifth lost</th><th class=n>From half lost</th><th>'Half lost' at 50 %</th><th>Current, tuned</th></tr>"]
    i = 0
    for key, mark in (("tune", "T"), ("count", "C"), ("artemis", "A")):
        for n, m in enumerate(R["margins"][key]):
            i += 1
            def say(label):
                e = R["rules"][label][key]["each"][n]
                return f'in time, {e["seconds"]} s before' if e["result"] == "in time" else e["result"]
            s.append(f'<tr><td>{mark}{n + 1}</td><td class=n>{m["from_02"]} s</td><td class=n>{m["from_05"]} s</td><td>{say("Half lost, 50 % as it stands")}</td><td>{say("Motor current, tuned")}</td></tr>')
    return "".join(s) + "</table>"


def build(R):
    figure(R)
    trace_figure(R)
    mt, all_ = margin_table(R)
    b = np.array([x["from_05"] for x in all_])
    half = R["rules"]["Half lost, 50 % as it stands"]
    it = sum(half[k]["in_time"] for k, _ in SETS)
    ev = sum(half[k]["events"] for k, _ in SETS)
    template = open(os.path.join(HERE, "template.html")).read()
    fill = dict(N=len(b), UNDER2=int((b < 2).sum()), UNDER1=int((b < 1).sum()), MED=f"{np.median(b):.1f}", IT=it, EV=ev, MARGINS=mt, RULES=rules_table(R), PULLING=pulling_table(R), EVENTS=event_table(R),
                HS_T=half["tune"]["false_slip"], HS_C=half["count"]["false_slip"], MIN_T=R["sets"]["tune"]["minutes"], MIN_C=R["sets"]["count"]["minutes"],
                RUNS_T=R["sets"]["tune"]["runs"], RUNS_C=R["sets"]["count"]["runs"], RADIUS=R["artemis_radius_m"],
                NORTK=R["artemis_left_out"].get("no RTK position", 0), PULLS=R["sets"]["artemis"]["runs"], STRAIGHT=R["sets"]["artemis_straight"]["runs"])
    for k, v in fill.items():
        template = template.replace("{{" + k + "}}", str(v))
    open(os.path.join(HERE, "paper.html"), "w").write(template)


if __name__ == "__main__":
    build(json.load(open(os.path.join(HERE, "numbers.json"))))
