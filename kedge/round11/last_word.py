"""The last step of the chain: says in plain words what the green checks do not say, with limits, and what to change.   python round11/last_word.py out39 phys39
Needs FIVE_SIZES (the line that five_sizes.py prints), else it can only speak about the drawing. Ends with 1 when a limit is passed.
Limits: gap left on a side after the print error: 0.10 good, 0.03 to 0.10 filing, under 0.03 it does not go in. Leg's ring: 2 times safe with equal load, 1.2 times with 70 % on one
side (the project's own targets, calc37.py). Righting: every run ends upright."""
import sys, os, json, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from five_sizes import D, look
def gaps(m, F):
    """gap on each side: the drawing's gap minus half of (part too wide + body too narrow). Upper tray and lid have no number of their own: they get the lower tray's and the cover's print error"""
    e = {k: m[k]-D[k] for k in D}; b = -e["body"]
    return [(n, round(g, 3), k, l) for n, g, k, l in (("top and belly cover", F["cover_side"]-(e["cover"]+b)/2, "cover_side", .40), ("lower tray", F["deck1_side"]-(e["tray"]+b)/2, "deck1_side", .25), ("upper tray (its error is taken from the lower one)", .30-(e["tray"]+b)/2, None, None))]
def main(O, R):
    P = json.load(open(f"{O}/parts.json"))["P"]; F = P["FIT"]; bad, warn = [], []; say = print; fs = os.environ.get("FIVE_SIZES", "")
    say("THE LAST WORD\n")
    if fs:
        ask, _, m = look(["sure"]+fs.split())
        if ask: say("FIVE_SIZES is not complete:", *ask, sep="\n - "); return 1
        for n, g, k, lim in gaps(m, F):
            if g >= .10: say(f"  good      {n}: {g:.2f} mm free on each side"); continue
            need = (F[k] if k else .30)+(.10-g); t = f"{n}: " + (f"still {-g:.2f} mm a side too wide, it does not go in" if g < -.004 else f"only {abs(max(g, 0)):.2f} mm free on each side, " + ("it does not go in by hand" if g < .03 else "it will need filing"))
            fix = "" if not k else f" Change: {k} from {F[k]:.2f} to {need:.2f}, then the chain again." if need <= lim else f" {k} may not go over {lim:.2f} (it would need {need:.2f}): the printer must get better first."
            if k is None: fix = " No number in the table for it: ask the dart session."
            (bad if g < .03 else warn).append(t); say(f"  {'STOP' if g < .03 else 'look':9s} {t}.{fix}")
    elif os.environ.get("KOV_FIT", "{}").strip() not in ("", "{}"): bad.append("sizes missing"); say("  STOP      new gaps are set (KOV_FIT), but FIVE_SIZES is missing: nobody can say whether the parts go in. Run five_sizes.py again and copy both lines.")
    else: say("  look      no five sizes given: this speaks only about the drawing, not about your printer")
    old = [n for n in (f"{R}/calc37.json", f"{O}.righting.log") if os.path.exists(n) and os.path.getmtime(n) < os.path.getmtime(f"{O}/parts.json")-60]
    if old: bad.append("old results"); say(f"  STOP      {' and '.join(old)}: older than the drawing. Run steps 3 and 4 again")
    L = json.load(open(f"{R}/calc37.json"))["stresses_75N_and_landing"]; ch = next(v for k, v in L.items() if k.startswith("leg drive chain"))["links"]; r = next(v for k, v in ch.items() if k.startswith("4 cheek ring")); eq, s7 = r["SF_equal_vs_30"], r["SF_70pc"]
    t = f"the leg's ring is {s7:.2f} times safe with 70 % on one side (1.61 in the drawing), {eq:.2f} times with equal load (2.26)"
    if eq < 2 or s7 < 1.2: bad.append(t); say(f"  STOP      {t}. Limits 1.2 and 2. Change: leg_hex from {F['leg_hex']:.2f} to {MAXHEX:.2f} at most, then the chain again; what is still too tight is taken off with a file.")
    else: say(f"  good      {t}")
    post = next(v for k, v in L.items() if k.startswith("line tie post, the range"))["sigma_pinned_MPa"]; say(f"  look      the line's post sees {post:.1f} MPa between its layers at 75 N. Good black layers hold 20 or more, badly dried ones perhaps 12: the line pull test in the run sheet, section 9, decides it")
    f = f"{O}.righting.log"; T = open(f).read() if os.path.exists(f) else ""; q = [(int(a), int(b), int(c)) for a, b, c in re.findall(r"righted (\d+)/(\d+) stuck (\d+)", T)]
    if len(q) < 5: bad.append("righting not run"); say("  STOP      the righting simulation has no result (step 3)")
    elif any(a < b or c for a, b, c in q): bad.append("righting"); say(f"  STOP      the dart gets upright in only {sum(a for a, _, _ in q)} of {sum(b for _, b, _ in q)} runs, all were right in round 11. Is the simulator version 0.14.0? Then ask the dart session")
    else: say(f"  good      gets upright in {sum(a for a, _, _ in q)} of {sum(b for _, b, _ in q)} runs")
    say(); say("STOPPED: "+"; ".join(bad) if bad else "NOTHING STOPS THIS"+(", but look at: "+"; ".join(warn) if warn else "")+". Next: the small black piece, not the big plate."); return 1 if bad else 0
MAXHEX = .10
if __name__ == "__main__": sys.exit(main(*(sys.argv[1:3] if len(sys.argv) > 2 else ("out39", "phys39"))))
