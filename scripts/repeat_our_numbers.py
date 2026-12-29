#!/usr/bin/env python3
"""Recomputes twelve public numbers with the project's own programs and prints each beside what the pages say.

    python3 -m pip install -r scripts/requirements_repeat.txt      (in a virtual environment)
    python3 scripts/repeat_our_numbers.py                          about 7 minutes on 4 cores
    python3 scripts/repeat_our_numbers.py --quick                  about 2 minutes: the two alarm numbers are read from the saved file, not recomputed

The programs write their results beside themselves, so they run on a copy in a temporary folder. The project's files stay as they are.
pass: the new number rounds to the one on the page. differs: it does not. Nothing is measured: these are sums and simulations."""
import json, math, os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEEDS = ["base/physics", "base/spec", "base/tools", "base/cad", "base/out/d51", "kedge/out37", "kedge/soil", "docs/next_version", "jetson_smart/stuck_alarm"]


def copy(to):
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", "*.mp4", "*.stl", "*.3mf", "*.pdf")
    for d in NEEDS:
        if not os.path.isdir(os.path.join(ROOT, d)):
            sys.exit(f"missing folder {d}. In a short copy run: git sparse-checkout add {' '.join(NEEDS)} kedge")
        shutil.copytree(os.path.join(ROOT, d), os.path.join(to, d), ignore=skip)
    for f in os.listdir(os.path.join(ROOT, "kedge")):
        if f.endswith(".py"): shutil.copy(os.path.join(ROOT, "kedge", f), os.path.join(to, "kedge", f))


def run(to, folder, script):
    t = time.time(); print(f"  running {folder}/{script} ...", end="", flush=True)
    p = subprocess.run([sys.executable, "-B", script], cwd=os.path.join(to, folder), capture_output=True, text=True)
    print(f" {time.time() - t:.0f} s", flush=True)
    if p.returncode: print("    it failed:", p.stderr.strip().split("\n")[-1])
    return None if p.returncode else p.stdout


def load(to, f): return json.load(open(os.path.join(to, f), encoding="utf-8"))


def main():
    quick = "--quick" in sys.argv
    rows = []   # (what, unit, new value or None, page value, half a step of the last printed digit, page, how)

    def row(what, unit, get, page_value, half, page, how="recomputed"):
        try: v = get()
        except Exception as e: v = None; how = f"no result ({type(e).__name__})"
        rows.append((what, unit, v, page_value, half, page, how))

    with tempfile.TemporaryDirectory() as to:
        copy(to)
        ok = {"launch": run(to, "base/physics", "d51.py"), "hold": run(to, "kedge/soil", "ranges.py"),
              "space": run(to, "docs/next_version/moon_mars/src", "flight.py"), "ways": run(to, "docs/next_version/which_way", "one_rule.py")}
        if not quick: ok["alarm"] = run(to, "jetson_smart/stuck_alarm", "study.py")

        def launch(*k):
            assert ok["launch"] is not None
            d = load(to, "base/out/d51/physics/d51_physics.json")
            for x in k: d = d[x]
            return d

        def hold(ground):
            assert ok["hold"] is not None
            return load(to, "kedge/soil/ranges.json")[ground][1]

        def space(world):
            assert ok["space"] is not None
            return load(to, "docs/next_version/moon_mars/src/flight.json")["throw " + world][0]

        def nothing_of_100():
            line = next(l for l in ok["ways"].split("\n") if l.strip().startswith("3 kg:") and l.count("/") >= 3)
            return float(line.split("|")[0].split("/")[3])

        def alarm(k):
            assert quick or ok["alarm"] is not None
            return 100 * load(to, "jetson_smart/stuck_alarm/results.json")["decision"]["test"]["with_half_lost"][k]

        N, A = "docs/NUMBERS.md", "jetson_smart/stuck_alarm/README.md"
        row("Throw on Earth, from the rover, 3 springs", "m", lambda: launch("at_34", "range_m"), 4.8, .05, N)
        row("Throw on Mars", "m", lambda: space("Mars"), 14, .5, "docs/next_version/moon_mars/MOON_MARS.md")
        row("Throw on the Moon", "m", lambda: space("Moon"), 32, .5, "docs/next_version/moon_mars/MOON_MARS.md")
        row("Hold, settled moist soil, drills all the way in", "N", lambda: hold("settled moist loam"), 38, .5, N)
        row("Hold, freshly dug garden bed, all the way in", "N", lambda: hold("dug loose bed"), 17, .5, N)
        row("Hold, dry firm sand, all the way in", "N", lambda: hold("dry firm sand"), 6, .5, N)
        row("Energy in three springs", "J", lambda: launch("at_34", "energy_j"), 14.8, .05, N)
        g, R = 1.62, 1737.4e3
        row("One lap round the Moon at ground height", "min", lambda: 2 * math.pi * math.sqrt(R / g) / 60, 108, .5, "docs/media/src/toons/over_end.py (film)", "worked out here")
        row("Stuck rovers saved by the alarm", "%", lambda: alarm("reverse_frees"), 78, .5, A, "read from saved file" if quick else "recomputed (simulation)")
        row("Saved by the alarm and then the anchor", "%", lambda: alarm("reverse_then_anchor"), 91, .5, A, "read from saved file" if quick else "recomputed (simulation)")
        row("Speed of the dart, 3 springs", "m/s", lambda: launch("at_34", "v_muzzle"), 7.2, .05, N)
        row("Places of 100 where no machine of ours is worth building, 3 kg", "of 100", nothing_of_100, 58, .5, N)

    print(f"\n{'what':62} {'new':>8} {'pages':>7} {'unit':7} {'':8} page")
    bad = 0
    for what, unit, v, p, half, page, how in rows:
        good = v is not None and abs(v - p) <= half + 1e-9; bad += not good
        print(f"{what:62} {'-' if v is None else format(v, '8.2f'):>8} {p:>7} {unit:7} {'pass' if good else 'differs':8} {page}  [{how}]")
    print(f"\n{len(rows) - bad} of {len(rows)} pass. Nothing of this was measured.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
