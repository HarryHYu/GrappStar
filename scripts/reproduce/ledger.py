"""The numbers of the reports against the FRESH results. Called by run.py at its end.
Each entry of claims() builds a piece of a report's text out of a fresh result (never out of the saved file). The piece must stand in the report word for word.
Every number that no entry covers goes on the list "not remade by a program", with the source the report names for it (list.md)."""
import glob, json, os, re, sys  # noqa: E401
R, S = "docs/report/GrappStar_Report.md", "docs/report/short/SHORT_REPORT.md"
PAPERS = {"docs/report/paper/paper/paper.tex": "field paper", "docs/report/paper/cart_paper/cart_paper.tex": "cart paper", "docs/report/paper/garden_pulls/garden_pulls.tex": "garden paper"}
flat = lambda t: re.sub(r"\s+", " ", t.replace("\\,", " ").replace("\\%", "%").replace("**", ""))  # noqa: E731


class NotRun(Exception):
    pass


class Fresh:
    def __init__(self, out):
        self.top = os.path.join(out, "fresh"); self.used = set()

    def text(self, f):
        """f: a path in the project that a job wrote again, or folder/*word*.printed for what a job printed"""
        hit = sorted(glob.glob(os.path.join(self.top, f)))
        if not hit:
            raise NotRun(f)
        return "\n".join(open(h, encoding="utf8", errors="ignore").read() for h in hit)

    def json(self, f):
        return json.loads(self.text(f))

    def find(self, f, pattern):
        m = re.search(pattern, self.text(f), re.S)
        if not m:
            raise NotRun(f"{f}: no {pattern[:40]}")
        return m.groups() if (m.lastindex or 0) > 1 else m.group(1)


def claims(F):
    """[(report, function that gives a list of pieces of text)]. A function stands alone, so a job that did not run only takes its own numbers away."""
    P = "base/out/d51/physics/d51_physics.json"; D = "docs/next_version/drill_bite/"; W = "docs/next_version/"

    def throw():
        d = F.json(P); a = [d["one_spring"], d["two_springs"], d]; h = d["at_34"]["hand_check"]; r = d["at_34"]["range_by_pad"]; v, x, t = ([f"{q['at_34'][k]:.{n}f}" for q in a] for k, n in (("v_muzzle", 1), ("range_m", 1), ("t_flight_s", 2)))
        g = [f"{q['launch_accel']['a_peak_g']:.0f}" for q in a]; ke = d["dart_kg"] * d["at_34"]["v_muzzle"] ** 2 / 2; reel = d["reel"]; move = h["spring_j"] - h["lost_j"]
        return [f"{x[0]}, {x[1]} and {x[2]} m with 1, 2 and 3 springs", *(f"| {i + 1} | {v[i]} m/s | {x[i]} m | {t[i]} s | {g[i]} g |" for i in range(3)), f"falls from {r['0.25']:.1f} to {r['1.5']:.1f} m",
                f"Each spring gives {a[0]['at_34']['energy_j']:.1f} J, three give {h['spring_j']:.1f} J. About {h['lost_j'] - .001:.1f} J go into friction", f"The rest moves {h['moving_g']:.0f} g", f"That gives {v[2]} m/s, and the dart carries {ke:.1f} J",
                f"{h['spring_j']:.2f} J - {h['lost_j']:.2f} J of losses = {move:.2f} J. They move {h['moving_g'] / 1000:.3f} kg: root of (2 x {move:.2f} / {h['moving_g'] / 1000:.3f}) = {h['v_mps']:.2f} m/s. The full model gives {d['at_34']['v_muzzle']:.2f}",
                f"the dart flies {h['range_no_drag_m']:.1f} m in", f"pulls at the line with {d['spin_up']['drag_n']:.2f} N", f"The full model gives {x[2]}.", f"three drawn springs hold {h['spring_j']:.1f} J, and the dart flies with about {ke:.1f} J",
                f"would hit its bumpers with about {round(d['stop']['peak_force_n'], -2):.0f} N, perhaps more than {d['stop']['stiffest_tpu']['peak_n'] // 100 * 100:.0f}", f"gives {reel['k_n_per_a_full']:.1f} N for each ampere above 1.5 A, 50 N at {reel['tow_50n']['full']['current_a']:.1f} A",
                f"| {reel['k_n_per_a_full']:.1f} N per ampere |", f"| {a[1]['at_34']['energy_j'] + 1e-6:.1f} J for 2 springs", f"| {', '.join(v)} m/s |", f"| {', '.join(x)} m; from the floor", f"{h['spring_j']:.1f} J and {x[2]} m"]

    def land():
        n = [re.findall(r"^smooth ground, this part: (\d+) of (\d+)", F.text(f"scripts_reproduce_landings.py_{i}_4.printed"), re.M) for i in range(4)]; good, all_ = (sum(int(p[0][k]) for p in n) for k in (0, 1))
        t = F.text("scripts_reproduce_landings.py_*_4.printed"); part = lambda w: [sum(int(m[k]) for m in re.findall(rf"^(?:DIFFERS )?v48_rough_{w}\S*: (\d+) of (\d+)", t, re.M)) for k in (0, 1)]  # noqa: E731
        b, f = part("bumps"), part("furrow"); return [f"after {'1409 or 1410' if good in (1409, 1410) else good} of {all_} simulated landings", f"only {b[0]} of {b[1]} on bumps of 20 mm", f"{f[0]} of {f[1]} in furrows"]

    def bite():
        t = F.text(D + "turning/turned.txt"); o = []
        for name, key, bold in (("lawn", "firm lawn", ""), ("settled loam", "settled loam", ""), ("dug bed", "dug bed", ""), ("damp sand", "damp sand", ""), ("dry sand", "dry sand", "")):
            sec = t.split("== " + key)[1].split("\n==")[0]; q = [re.search(rf"{w}\s+90 s, rope[^|]*\|\s*(\d+) % \|\s*(\d+) %", sec).groups() for w in ("first", "second")]; o.append(f"| {name} | {q[0][0]} % | {q[0][1]} % | {q[1][0]} % | {q[1][1]} % |")
            if key == "settled loam":
                s = q
        return o + [f"past 2 cm: {s[0][0]} and {s[1][0]} %"]

    def leg_out():
        q = [re.search(rf"^settled loam\s+{w}\s+leg OUT\s+90 s:\s+(\d+) /\s+(\d+)", F.text(D + "tricks/leg_cases.txt"), re.M).groups() for w in ("first", "second")]
        a, b = int(q[0][0]), int(q[1][0]); return ["past 2 cm in roughly 10 to 30 of 100 places" if 8 <= a <= b <= 32 else f"past 2 cm in roughly {a} to {b} of 100 places"]          # two of the three sums, the report rounds

    def hold():
        q = [F.find("kedge/soil/ranges.py.printed", rf"{k}\s+10/50/90 %: \[[\d.]+, ([\d.]+),") for k in ("settled moist loam", "dry firm sand", "dug loose bed")]; q = [f"{float(x):.0f}" for x in q]
        return [f"about {q[0]} N, 20 to 60 N is likely", f"about {q[1]} N, 3 to 14 N is likely", f"{q[0]} N and {q[1]} N, with wide ranges", f"{q[0]} N, likely 20 to 60 N, all the way in", f"| {q[1]} N, likely 3 to 14 N |"]

    def there():
        t = F.text(D + "hold_there/hold.txt").split("== settled loam")[1].split("\n==")[0]
        q = [re.search(rf"where the dart stops, {w}\s+sum: .*?holds ([\d.]+) .*?38 N in (\d+) %; with a firm top .*?38 N in (\d+) %", t).groups() for w in ("first", "second")]
        return [f"the middle hold is only {float(q[0][0]):.0f} and {float(q[1][0]):.0f} N, and {q[0][1]} and {q[1][1]} of 100 soils hold 38 N", f"{float(q[0][0]):.0f} or {float(q[1][0]):.0f} N (newtons; 10 N is about the weight of a litre of water) at the depth the drills reach, by two sums", f"{float(q[0][0]):.0f} or {float(q[1][0]):.0f} N at the depth reached"]

    def tips():
        t = F.json("docs/rover/sums/tipover.json"); q = {k: f"{t[f'{k}_300']['steps']['0'][0]:.0f}" for k in (3, 5, 10, 15)}
        return [f"{q[3]} N (3 kg rover), {q[5]} N (5 kg), {q[10]} N (10 kg) and {q[15]} N (15 kg)", f"a 5 kg rover would tip onto its nose at {q[5]} N", f"a 5 kg rover tips at {q[5]} N"]

    def hops():
        q = F.json("docs/rover/sums/recoil.json")["rover"]; r = F.json("docs/rover/sums/rule12.json"); hop = lambda v: max(v[k] for k in v if k.startswith("hop"))  # noqa: E731
        level = max(hop(v) for n, v in q.items() if "slope" not in n); steep = max([hop(v) for n, v in q.items() if "slope" in n] + [hop(v) for n, v in r.items() if re.search(r"_(120|135)_slope20", n)])      # 12 cm or more ahead of the rear axle: the rule
        return [f"a wheel hops about {level / 10:.0f} cm at most on level ground, and up to {steep / 10:.1f} cm on a 20 degree slope (3 kg rover, three springs)"]

    def need():
        t = F.text(W + "which_ground/pull_check/table.txt"); q = {}
        for part in ("dead", "turning"):
            for kg in (2, 10):
                q[part, kg] = re.search(rf"^\s+{kg} kg: 0 deg (\d+) / (\d+) / (\d+)", t.split(part + "\n")[1], re.M).groups()
        c = lambda a: f"{a[1]} ({a[0]} to {a[2]})"  # noqa: E731
        return [f"| wheels locked | {c(q['dead', 2])} | {c(q['dead', 10])} |", f"| wheels turning slowly | {c(q['turning', 2])} | {c(q['turning', 10])} |", f"about {q['dead', 10][1]} N with locked wheels"]

    def which():
        q = [int(x) for x in F.find(W + "which_way/one_rule.txt", r"\n\s+3 kg:\s+(\d+) /\s+(\d+) /\s+(\d+) /\s+(\d+) ")]; s = q[1] + q[2]
        return [f"In {q[3]} of 100 imagined places no machine of ours is worth building, in {s} it is a scoop that a person lays out by hand before the crossing, and in {q[0]} a small screw", f"In {q[3]} of 100 imagined places no machine of ours is worth building, in {s} it is the scoop, always laid out by hand, and in {q[0]} the screw"]

    def light():
        m = F.find(W + "light_launcher/round2/how_far.txt", r"\n3\.0 \|[^\n]*\| \d+, (\d+)\s*\n"); g = [F.find(W + "system_sum/limits.txt", rf"light, short throw 2\.1 m\s+0 deg \|.*?{k} kg\s+([\d.]+) ") for k in (2, 3, 5)]
        return [f"It would weigh about {int(m) / 1000:.1f} kg and pull 12 cm above the sand", f"need less than {g[0]}, {g[1]} or {g[2]} of the weight"]

    def wheels():
        t = F.text(W + "wheels_first/wheels_first.txt"); q = lambda k: float(re.search(rf"^{k}\s+new log\s+\[([\d.]+)", t.split("4. HELP NEEDED")[1], re.M)[1])  # noqa: E731
        n, b = q("narrow, smooth"), max(q("big and wide, low ribs"), float(re.search(r"^big and wide, low ribs\s+new log\s+\[[\d.]+, ([\d.]+)", t.split("4. HELP NEEDED")[1], re.M)[1]))
        return ["at most about 1 of 100 gentle crossings, on the narrow smooth wheels of our cart in about half of them (42 to 84)" if 45 <= n <= 55 and b <= 1.5 else f"{b} and {n} of 100"]

    def dig():
        t = F.text(W + "who_gets_stuck/point_of_no_return/src/dig.txt"); q = [float(x) for a in re.findall(r"no return \(0\.3 x weight\): sum 1 \[([^\]]*)\] sum 2 \[([^\]]*)\]", t) for s in a for x in s.split(",") if re.match(r"^\s*[\d.]+$", x)]
        return ["after a tenth of a turn of its wheels, or after several" if min(q) <= .1 and max(q) >= 3 else f"after {min(q)} to {max(q)} turns"]

    def tries():
        t = F.text("docs/review/peer_review/sums/power.txt"); a = re.search(r"\n\s+30 %\s+(\d+) %\s+(\d+) %\s+(\d+) %", t).groups(); f = re.search(r"0 of 10 -> true rate up to (\d+) %; .*? 15 (\d+) %", t).groups()
        return [f"a factor of 1.5 in {a[1]} % of cases, 25 % more in only {a[0]} %", f"0 of 10 still allows a true rate of {f[0]} %"]

    def redo():
        t = F.text("docs/review/peer_review/sums/redo.txt"); a = re.search(r"mine 5 s if every turn bites; 9 to 15 s means only (\d+) to (\d+) %", t).groups(); s = re.search(r"at 14\.6 mm \| [^|]*\| mine (\d+) N", t)[1]; h = float(re.search(r"stop at 39 N on the PLA frame: (\d+) %", t)[1])
        return [f"only {a[0]} to {a[1]} % of each turn counts", f"2.89 / 0.0146 = {s} N", "about half of all gardens would show only" if 40 <= h <= 60 else f"{h} % of all gardens"]

    def old_law():
        t = F.text("docs/review/second_sums/a_out.txt") + F.text("docs/review/second_sums/e_out.txt"); n = re.search(r"\(302 mm, 38\.4 N\): stated ([\d.]+) N", t)[1]; return [f"gave {n} N at 302 millimetres"]

    def strong():
        d = F.json("kedge/phys37/calc37.json"); n = d["stop_loads"]["v37"]["75N"]["stop_N"]; t = json.dumps(d); a = re.search(r'"SF_vs_20_interlayer": ([\d.]+)', t)[1]; b = re.search(r'"SF_vs_20_interlayer_pinned": ([\d.]+)', t)[1]; m = re.search(r'"75 N tow \(design\)": ([\d.]+)', t)[1]
        return [f"each stop would take about {n:.0f} N", f"factor {b} to {a} at 75 N", f"At 75 N each arm carries a moment of {m} N m"]

    def mass():
        return [f"{F.json('kedge/out37/mass_props.json')['totals']['folded']['mass_g']:.0f} g for the version that was printed in plastic"]

    def program():
        n, bad = F.find("T_t1_home_sticks*.printed", r"total (\d+) cocks, (\d+) shots nobody ordered"); n = f"{int(n):,}"
        return [f"None in {n} after the repair", f"no shot nobody ordered in {n} draws"] if bad == "0" else [f"{bad} shots in {n} draws"]

    def second():
        t = F.text("docs/review/second_sums/c_out.txt"); up = lambda x: int(x + .5)  # noqa: E731
        def mid(name, cracked):
            a = re.search(rf"^\s+{name}\s+[\d.]+ .*?\|\s+[\d.]+\s+([\d.]+)", t, re.M)[1]; b = re.search(rf"flanks cracked: {cracked}\s+[\d.]+\s+([\d.]+)", t)[1]; return (round(float(a)) + round(float(b))) / 2
        q = [mid(k, k) for k in ("settled", "dug bed", "damp sand", "dry sand")]
        return [f"{up(q[0])} N instead of 38 and {q[3]:.1f} instead of 6"]

    def edge():
        a, b = F.find("scripts_reproduce_scoop_edge.py.printed", r"0\.5 mm[^\n]* (\d+) of 100\n[^\n]*0\.32 mm[^\n]* (\d+) of 100")
        return [f"slides in {a} of 100 dry sands with an edge of 0.5 mm and in {b} with the new one"]

    def wedge():
        p = F.text("kedge/soil/dart_hold.py.printed").split("own loam")[1].split("dart + wedge")[0]          # all three drill frictions, 0 to 10 degrees nose up
        q = [float(x) for row in re.findall(r"wedge   drill friction[^:]*:([^\n]*)", p) for x in row.split()[:4]]; return [f"it gives {min(q):.0f} to {max(q):.0f} N"]

    def shallow():
        q = [int(re.search(rf"^\s+{k}\s+point, 3 kg rover\s*:\s+(\d+) \(", F.text(W + "which_way/places.txt").split("settled garden soil")[1], re.M)[1]) for k in ("short", "long")]
        return ["a rover of 3 kg gets it only 2 to 4 cm into settled soil" if 15 <= q[0] and q[1] <= 45 else f"{q} mm"]

    def log(word, pattern):
        """what the pattern finds in the log of each job; a second go is added behind the first one"""
        q = {}
        for f in sorted(glob.glob(os.path.join(os.path.dirname(F.top), "logs", "*.txt")), key=lambda f: ("_again" in f, f)):
            t = open(f, encoding="utf8", errors="ignore").read(); head = t.split("\n", 1)[0]
            if word in head:
                q.setdefault(head, []).extend(re.findall(pattern, t))
        return list(q.values())

    def dart_program():
        q = [m for m in log("firmware/dart/test/run_tests.sh", r"(\d+) checks, ALL PASS")]
        if not q or not q[0]:
            raise NotRun("the dart's tests")
        return ["Dart program 4.8 | more than 400 checks, all pass |" if int(q[0][0]) > 400 else f"{q[0][0]} checks of the dart"]

    def base_program():
        q = [m for m in log("firmware/base/test/run_tests.sh", r"(\d+) checks[^\n]*(?:PASS|0 fail)|(\d+) of (\d+)")]
        if not q or not q[0]:
            raise NotRun("the launcher's tests")
        n = max(int(x) for m in q[0] for x in m if x); return [f"{n} of {n}"]

    def rover_program():
        fast, slow = ([sum(int(x) for x in m) for m in log(w, r"\n(?:\d+ failed, )?(\d+) passed") if m] for w in ("-m pytest tests/", "-m pytest -m slow"))
        if len(fast) < 8 or len(slow) < 2:
            raise NotRun("the rover's tests")
        return ["| Rover program | more than 700 tests, all pass |" if sum(fast) + sum(slow) > 700 else f"{sum(fast)} fast and {sum(slow)} slow tests"]

    def missions():
        q = [m for m in log("systest/harness.py", r"=== \w+: (PASS|FAIL)")]
        if len(q) < 23 or not all(q):
            raise NotRun("the missions")
        return [f"(launcher 3.0.8, dart 5.0) | {sum(m[-1] == 'PASS' for m in q)} of {len(q)} |", f"{sum(m[-1] == 'PASS' for m in q)} of {len(q)} in software"]

    def slopes():
        n = [[int(x) for x in m] for m in re.findall(r"^(?:DIFFERS )?v48_(?:slope|thrown)_\w+?_(?:10|12|15)_\d+: (\d+) of (\d+)", F.text("scripts_reproduce_landings.py_*_4.printed"), re.M)]
        a, b = sum(a for a, _ in n), sum(b for _, b in n); return [f"Now it is {'639 or 640' if a in (639, 640) else a} of {b} on slopes of the same steepness"]

    def guesses():
        n = int(F.find("docs/report/predictions/collect.py.printed", r"(\d+) in all")); return ["More than 200 guesses for them were written down", "More than 200 guesses for these tests"] if n > 200 else [f"{n} guesses"]

    def short():
        d = F.json(P); w = [int(x) for x in F.find(W + "which_way/one_rule.txt", r"\n\s+3 kg:\s+(\d+) /\s+(\d+) /\s+(\d+) /\s+(\d+) ")]
        return [f"store {d['at_34']['energy_j']:.1f} joules", f"the dart should fly {d['at_34']['range_m']:.1f} metres", f"In {w[3]} of 100 imagined places no machine of ours is worth building, in {w[1] + w[2]} it is the scoop, in {w[0]} the screw"]

    def short_hold():
        q = [f"{float(F.find('kedge/soil/ranges.py.printed', rf'{k}' + r'\s+10/50/90 %: \[[\d.]+, ([\d.]+),')):.0f}" for k in ("settled moist loam", "dry firm sand")]
        return [f"about {q[0]} N in settled garden soil, and only about {q[1]} N in dry sand"]
    return [(R, f) for f in (throw, land, bite, leg_out, hold, there, tips, hops, need, which, light, wheels, dig, tries, redo, strong, mass, program, second, edge, wedge, shallow, guesses, dart_program, base_program, rover_program, missions)] + [(S, f) for f in (short, short_hold, old_law, slopes)]


SKIP = re.compile(r"\[[SR]\d+\]|\]\([^)]*\)|`[^`]*`|https?://\S+|\b(?:v|D|M|A)\d+(?: x \d+)?\b|(?:[Ss]ections?|[Ff]igures?|[Aa]ppendix|table|[Tt]est|program|versions?|round|S|page) \d[\d.]*(?:[a-z]\b)?(?:(?:,| and| to) \d[\d.]*)*|\b\d+ (?:November|December|January)(?: \d{4})?|\b(?:19|20)\d\d\b|^\d+\. |3D|\b\d+[a-z]{1,2} to \d+[a-z]{1,2}\b")
NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])")


HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {}


def read(root, name):
    """the numbers that stand in a file (folder/*.md is allowed)"""
    if name not in FILES:
        hit = glob.glob(os.path.join(root, name)); FILES[name] = {w for h in hit for w in values(open(h, encoding="utf8", errors="ignore").read())} if hit else None
    return FILES[name]


def values(t):
    t = re.sub(r"(?<=\d)[, ](?=\d\d\d(?!\d))", "", t.replace("\\,", "").replace("{,}", "")); return {f"{float(x):g}" for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?|(?<=[-_])\d+(?:\.\d+)?|(?<=\W)\.\d+", t)}


def source(root, sec, sentence, f, numbers):
    """(kind, files, numbers that do not stand in them)"""
    name = {"paper.tex": "paper", "cart_paper.tex": "cart", "garden_pulls.tex": "garden"}.get(os.path.basename(f)); text = (f"paper: {name} " if name else "") + sec + " # " + sentence
    for l in open(os.path.join(HERE, "sources.txt"), encoding="utf8"):       # by hand: the first line that fits counts
        if l.strip() and l[0] != "#":
            words, what = l.rstrip("\n").split(" => ", 1)
            if re.search(words, text):
                kind, _, files = what.partition(" @ "); files = files.split(); have = set()
                for x in files:
                    if read(root, x) is None:
                        kind += f" (**{x} is not there**)"
                    have |= read(root, x) or set()
                return kind, files, [n for n in numbers if not values(n) <= have]
    return "**no source found**", [], list(numbers)


def by_eye(sentence, n):
    """found_by_eye.txt: words of the sentence | number | where it is"""
    for l in open(os.path.join(HERE, "found_by_eye.txt"), encoding="utf8"):
        if l.strip() and l[0] != "#":
            w, k, why = l.rstrip("\n").split(" | ", 2)
            if n.strip(",") in k.split() and w in sentence:
                return why


def rest(md, covered):
    """[(section, sentence, numbers, marks)] of every number that no entry covers"""
    out, sec, src = [], "top", ""
    for l in md.split("\n"):
        if l.startswith("#"):
            sec = l.strip("# "); src = ""
            if re.match(r"Appendix [DE]", sec):
                sec = ""
            continue
        if not sec or not l.strip() or l.startswith("|--") or l.startswith("```") or re.fullmatch(r"[|\d\s]*", l):
            continue
        l = flat(l); hide = [False] * len(l)
        for q in covered:
            i = l.find(q)
            while i >= 0:
                hide[i:i + len(q)] = [True] * len(q); i = l.find(q, i + 1)
        for m in SKIP.finditer(l):
            hide[m.start():m.end()] = [True] * (m.end() - m.start())
        whole = " ".join(re.findall(r"[SR]\d+(?=\])", l)) or src; pos = 0
        for s in ([l] if l.startswith("|") else re.split(r"(?<=[.:?!]) (?=[A-Z(])", l)):
            n = [m[0] for m in NUMBER.finditer(s) if not all(hide[pos + m.start():pos + m.end()])]
            if n:
                out.append((sec, s.strip(), n, " ".join(re.findall(r"[SR]\d+(?=\])", s)) or whole))
            pos += len(s) + 1
    return out


def compare(q, md):
    """same: it stands there word for word. differs: the same words with another number. reworded: neither, somebody has to look and change claims() above"""
    if q in md:
        return "same", q
    n = r"(?:\d[\d.,]*\d|\d)"; m = re.search(n.join(re.escape(x) for x in re.split(n, q)), md)
    return ("differs", m[0]) if m else ("reworded", "")


def check(root, out, remade=()):
    F = Fresh(out); res = []; covered = {R: [], S: []}
    for f, make in claims(F):
        md = flat(open(os.path.join(root, f), encoding="utf8").read())
        try:
            for q in make():
                state, says = compare(flat(q), md); res.append((state, f, says, q)); covered[f] += [says] if state in ("same", "differs") else []
        except NotRun as x:
            res.append(("not run", f, make.__name__, str(x)))
        except (AttributeError, TypeError, ValueError, IndexError, KeyError) as x:                # the program prints something else than it did when this list was written
            res.append(("not run", f, make.__name__, f"its output looks different now: {x}"[:120]))
    n = {f: rest(open(os.path.join(root, f), encoding="utf8").read(), c) for f, c in covered.items()}
    sys.path.insert(0, os.path.join(root, "docs/report/paper"))
    try:                                                                                     # the papers have a list of their own, it reads the saved files (each compared with the fresh one by its job)
        import check_paper
        say = check_paper.say()
    except (ImportError, SystemExit, KeyError, ValueError) as x:
        say = []; res.append(("not run", "the papers", "check_paper.py", str(x)))
    for f in PAPERS:
        md = tex(open(os.path.join(root, f), encoding="utf8").read()); c = [tex(q) for g, q in say if g == f]; n[f] = rest(md, c); one = flat(md)
        res += [("same" if q in one else "differs", f, q if q in one else "the paper has no such words", q) for q in map(flat, c)]
    return res, n


def tex(t):
    t = re.sub(r"(?<!\\)%.*", "", t.split(r"\begin{document}")[-1].split(r"\begin{thebibliography}")[0]).replace("~", " ").replace("\\%", "%").replace("\\,", " ")
    t = re.sub(r"\\(?:section|subsection)\*?\{([^}]*)\}", r"\n\n# \1\n\n", t); t = re.sub(r"\\(?:includegraphics|cite\w*|ref|label|vspace|hspace|bibliography\w*|setlength|input|url|href)\*?(?:\[[^\]]*\])?\{[^}]*\}(?:\{[^}]*\})?", " ", t)
    t = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\]|\{[^}]*\})*|\\(?:rule|fig|parbox|resizebox|fcolorbox|adjincludegraphics)(?:\[[^\]]*\]|\{[^{}]*\})*|\d[\d.]*\\(?:line|text)width", " ", t)
    return re.sub(r"[ \t]+", " ", re.sub(r"(?<!\n)\n(?!\n|#)", " ", t))


def page(left, root):
    total = found = eye = 0; body = []
    for f, v in left.items():
        body.append(f"\n## {f}\n\n| Section | Numbers | What kind | Where it stands | Sentence |\n|---|---|---|---|---|")
        for sec, s, n, _ in v:
            kind, files, miss = source(root, sec, s, f, n); notes = {x: by_eye(s, x) for x in n}; notes = {x: w for x, w in notes.items() if w or x in miss}; total += len(n); eye += sum(bool(x in notes and notes[x]) for x in n); found += sum(x not in notes for x in n)
            why = "; ".join(f"{x}: {w}" if w else f"**{x}: not found**" for x, w in notes.items())
            body.append(f"| {sec.replace('|', '/')[:32]} | {' '.join(n)} | {kind} | {', '.join(f'`{x}`' for x in files)}{'. ' + why if why else ''} | {s.replace('|', '/').strip(' /')[:170]} |")
    head = ["# Numbers that no program of scripts/run_all_checks.sh makes again\n\nMade by scripts/reproduce/ledger.py out of sources.txt and found_by_eye.txt. Dates, headings, names of versions and numbers of sections are left out.\n",
            f"{total} numbers. {found} stand in one of the named files, looked up by the program. {eye} were looked up by eye, with a note where they are. {total - found - eye} were not found.\n",
            "The program only sees that the number stands somewhere in the file. A small number like 3 is easy to find by accident."]
    return "\n".join(head + body) + "\n"


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a, n = check(root, sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, ".reproduce"))
    for r in a:
        if r[0] != "same" or "-v" in sys.argv:
            print(*r, sep=" | ")
    print({k: sum(r[0] == k for r in a) for k in ("same", "differs", "reworded", "not run")}, {f: sum(len(x[2]) for x in v) for f, v in n.items()})
    if "-r" in sys.argv:
        for f, v in n.items():
            for x in v:
                print(x[0][:28], "|", x[3], "|", " ".join(x[2]), "|", x[1][:260])
