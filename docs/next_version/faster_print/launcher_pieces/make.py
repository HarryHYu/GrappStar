"""LAUNCHER_PIECES.pdf: every piece of the launcher with a picture, and what to do when it broke or when the print stopped.
   python make.py        slices every plate and every piece alone (BAMBU_STUDIO, BAMBU_WORK as in ../print_these_next.py), writes pieces.json, ready/*.3mf (five pieces), the PDF
   python make.py page   only the PDF again
Names, plates, minutes, heights: from base/tools/print_only.py and the program's own G-code. Typed here: only what to do when it broke (BROKEN) and which five pieces lie ready."""
import sys, os, re, io, json, base64, subprocess, tempfile; H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../../.."); sys.path[:0] = [H + "/../supports", ROOT + "/base"]
import numpy as np, draw as D; from tools import print_only as O, ready_to_print as R; from sign import sign
PDF, STOP = H + "/LAUNCHER_PIECES.pdf", 60
ORDER = ["0_try", "PLA_1a", "PLA_1b", "2_launcher_soft", "hand_PLA_6a", "hand_PLA_6b", "hand_PLA_4_", "hand_PLA_3_", "hand_PLA_7a", "hand_PLA_7b", "hand_PLA_5a", "hand_PLA_5b", "hand_PLA_5c", "hand_PLA_2_", "side_PLA_2_", "side_PLA_4a", "side_PLA_4b", "side_PLA_1_", "side_PLA_3_", "4_launcher", "PPACF_a", "PPACF_b1", "PPACF_b2", "PPACF_c", "6_motor"]          # as in BOOK_1, then the motor side, then black
again = "Print it again."
BROKEN = {"bearing_key": "Lost or broken: " + again, "soft_finger": "Torn: " + again, "bumper": "Torn or flat: " + again + " No shot without it.", "hand_crank": "Handle off: " + again, "spring_pin": "Never a nail or a cracked pin. " + again,
 "safety_bar": "Never tape it. " + again, "dummy_dart": "A chip is fine, go on. Cracked: print again.", "frame_deck_2": "A chipped edge: go on. A hook or bridge off: print again.", "frame_deck_1": "A chipped edge: go on. A hook or bridge off: print again.",
 "frame_ebay": "Crack in a wall: tape it outside, go on. A hook off: print again.", "frame_ebay_lid": "Tape it, go on.", "check_sheet": "Check done? Not needed any more.", "drill_guide": "Holes drilled? Not needed any more.",
 "key_try_ring": "Tried? Not needed any more.", "key_try_plug": "Tried? Not needed any more.", "ring_04": "Bent is fine. Torn: print again.", "ring_08": "Bent is fine. Torn: print again."}
READY = [("winch_shaft", ["winch_shaft"], "tall and narrow, falls over first"), ("yoke", ["launch_carriage_yoke"], "two thin arms, they move most while it prints"), ("hand_crank", ["hand_crank"], "the handle breaks first when the winch falls"),
 ("main_shaft", ["drum_shaft"], "tall and narrow"), ("small_ones_that_get_lost", ["bearing_key_1", "bearing_key_2", "spring_pin_1", "spring_pin_2", "spring_pin_3", "spring_pin_4", "square_block_1", "square_block_2"], "tiny, and the pins and blocks print without a rim")]
def plates(): P = O.plates(); return [next(q for q in P if o in os.path.basename(R.outer(q[0]))) for o in ORDER]
def label(j):
    """plate name as the student sees it: short, from the file name"""
    n = os.path.basename(R.outer(j))[:-4]; n = re.sub(r"_with_brim|_of_[47]|^\d_launcher_|launcher_", "", n); return n.replace("_", " ").replace("PPACF", "black").replace("PLA ", "")
def equal(j, names):
    """equal pieces of one plate together: {kind: [names]}"""
    k = {}; [k.setdefault(O.kind(n), []).append(n) for n in names]; return k
def alone(q):
    j, n = q
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d: O.make([(j, n)], d + "/x.3mf"); r = O.sliced(d + "/x.3mf")
    assert not r["warnings"] and not r["outside"], (n, r); return dict(minutes=r["minutes"], grams=r["grams"])
def ends(q):
    """for one plate: at which percent of the printer's own count (M73 P) and which height every piece is whole, how high all stands at STOP percent, what is missing then"""
    j, names = q
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        r = O.sliced(R.outer(j), d + "/g"); lab = None; one = next(iter(r["names"].values())) if len(r["names"]) == 1 else None; p = z = 0; feat = ""; on = False; last, at = {}, {}; high = 0.
        for l in open(d + "/g", errors="replace"):
            if l.startswith("M73 P"): p = int(re.match(r"M73 P(\d+)", l)[1])
            elif l.startswith("; Z_HEIGHT"): z = float(l.split(":")[1]); on = True; high = z if p <= STOP else high
            elif l.startswith("; FEATURE"): feat = l[11:].strip()
            elif "start printing object, unique label id" in l: lab = int(l.rsplit(":", 1)[1])
            elif l.startswith("; MACHINE_END"): on = False
            elif on and l[:3] in ("G1 ", "G2 ", "G3 ") and feat != "Brim" and re.search(r" E\.?\d", l) and re.search("[XY]", l): n = one or r["names"].get(lab); last[n] = min(100, p + 1); at[n] = z
        miss = [n for n in names if last[n] > STOP]; m = None
        if len(miss) < len(names): O.make([(j, n) for n in miss], d + "/m.3mf"); m = O.sliced(d + "/m.3mf")
    return dict(plate=os.path.basename(R.outer(j)), label=label(j), sign=sign(R.outer(j)), plastic=j.plastic, minutes=r["minutes"], grams=r["grams"], whole={n: [last[n], round(at[n], 1)] for n in names}, high_at_stop=round(high, 1), missing=miss, again=(m or r)["minutes"])
def png(j, names, px=9):
    v, t = next((v, t) for n, v, t in O._read(R.outer(j)) if n == names[0]); s = float(np.ptp(v, axis=0).max()); im, _ = D.draw(v, t, None, D.camera(28, 32), px=min(px, 330 / s), pad=.02 * s); b = io.BytesIO(); im.quantize(32).save(b, "PNG", optimize=True); return base64.b64encode(b.getvalue()).decode()
def hm(m): return f"{m} min" if m < 100 else f"{m // 60} h {m % 60:02d}"
def names_of(ns):
    k = equal(None, ns); return ", ".join((f"{len(v)} " + O.PLAIN[a][0] + "s" if len(v) > 1 else O.PLAIN[a][0]) for a, v in k.items())
def page(J):
    c = ""; seen = set(); black = {O.kind(n) for q in J["plates"] if q["plastic"] == "PPA-CF" for n in q["whole"]}; Q = {q["plate"]: q for q in J["plates"]}; five = {n: f for f, ns, _ in READY for n in ns}
    for j, ps in plates():
        if j.plastic == "PPA-CF": continue
        for k, ns in equal(j, ps).items():
            if k in seen: continue
            seen.add(k); a = J["alone"][k]; many = sum(O.kind(n) == k for g in {O.kind(n) for q in J["plates"] if q["plastic"] != "PPA-CF" and not q["plate"].startswith("0_") for n in q["whole"]} if g == k for q in J["plates"] if q["plastic"] != "PPA-CF" and not q["plate"].startswith("0_") for n in q["whole"]) or len(ns)
            nm, does = O.PLAIN[k]; g = f'{a["grams"]:.0f}' if a["grams"] >= 1 else "under 1"
            c += f'<div class=c><img src="data:image/png;base64,{png(j, ns)}"><div><h2>{nm[0].upper() + nm[1:]}{f", {many} of them" if many > 1 else ""}</h2><p>{does[0].upper() + does[1:]}</p><p class=n>{hm(a["minutes"])}{" each" if many > 1 else ""}, {g} g{", soft" if j.plastic == "TPU" else ""}</p><p>{BROKEN.get(k, again)}</p><p class=f>plate: {label(j)}{", ready file" if ns[0] in five else ""}{", later black" if k in black else ""}</p></div></div>'
    rows = ""
    for q in J["plates"]:
        w = {}
        for n, (p, z) in sorted(q["whole"].items(), key=lambda a: a[1][0]): w.setdefault(p, []).append(n)
        w = "; ".join(f"<b>{p} %</b> {names_of(ns)}" for p, ns in w.items()); all_ = len(q["missing"]) == len(q["whole"])
        rows += f'<tr><td>{q["label"]}</td><td>{hm(q["minutes"])}</td><td>{q["high_at_stop"]:.0f} mm</td><td>{w}</td><td>{("all, " if all_ and len(q["whole"]) > 1 else "") + ("the same print, " if all_ else names_of(q["missing"]) + ", ") if q["missing"] else "nothing, "}{hm(q["again"])}</td></tr>'
    css = '''@page{size:A4;margin:8mm 9mm 7mm}*{box-sizing:border-box;margin:0}body{font-family:Arial,"Liberation Sans";color:#000;font-size:8.2pt;line-height:1.18}h1{font-size:17pt}h2{font-size:9.6pt;line-height:1.1}.t{font-size:9.4pt;margin-top:1mm}.g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:0 4mm;margin-top:2mm}.c{display:grid;grid-template-columns:23mm 1fr;gap:2mm;border-top:.7pt solid #000;padding:1.2mm 0;min-height:27.4mm;align-items:center;break-inside:avoid}.c img{width:23mm;max-height:24mm;object-fit:contain}.n{font-weight:bold}.f{font-size:7pt}
    table{border-collapse:collapse;width:100%;margin-top:2mm}td,th{border:.6pt solid #000;padding:.9mm 1.3mm;text-align:left;vertical-align:top;font-size:8.3pt}th{background:#eee}.p{break-before:page}.b{border:1.2pt solid #000;padding:1.5mm 2.5mm;margin-top:2mm;font-size:9.4pt}li{margin-left:4mm}'''
    h = f'''<!DOCTYPE html><meta charset=utf-8><title>The pieces of the launcher</title><style>{css}</style><h1>The pieces of the launcher</h1><p class=t>Find the picture, that is its name. The order is that of BOOK 1, then the motor side. <b>Print one piece alone:</b> open the plate's file (its name is under the piece), click every piece you do not need, press Delete, slice, print. Do not turn anything. Minutes are for one piece alone, calculated. <b>Ready file:</b> five that break or get lost most easily already lie in the folder launcher_pieces, ready.</p>
<p class=b><b>White, cracked or bent, and it holds a rope, a spring, the sled, a gear or the motor? Never glue it, never tape it: it can fly. Print it again.</b> Springs off and battery out before you take it apart. Photo of the broken face into the chat. <b>Later black:</b> the strong piece has the same shape. Write a big S on it with a light pen, and never use one without S with springs.</p><div class=g>{c}</div>
<div class=p><h1>The print stopped</h1><p class=t><b>It only paused?</b> Do not cancel. Look for the reason on the screen, then press Resume. <b>It really stopped?</b> Read the percent on the screen and find your plate. A piece is whole when its percent is reached.</p><table><tr><th style="width:33mm">Plate</th><th style="width:15mm">Whole print</th><th style="width:15mm">Height at {STOP} %</th><th>Whole at this percent</th><th style="width:47mm">Stopped at {STOP} %: print these again</th></tr>{rows}</table>
<div class=b><ul><li><b>A half piece is waste,</b> also when it looks nearly ready: the last layers hold screws and closed walls.</li><li><b>A whole piece from a stopped print is good</b> when it stands straight, has no step sideways and no gap between layers. Cut its rim off as always.</li><li>Print only what is missing: open the file, delete what you have, slice.</li><li>The same spot failed twice? Do not print a third time. Photo into the chat.</li></ul></div><p class=t>{R.RULE}</p></div>'''
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(h); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", d + "/a.html"], check=True, capture_output=True)
if __name__ == "__main__":
    if sys.argv[1:] != ["page"]:
        from concurrent.futures import ProcessPoolExecutor
        P = plates(); assert len({id(j) for j, _ in P}) == len(O.plates()), "a plate is missing in ORDER"
        one = {}; [one.setdefault(O.kind(n), (j, n)) for j, ps in P if j.plastic != "PPA-CF" for n in ps]; os.makedirs(H + "/ready", exist_ok=True); F = []
        with ProcessPoolExecutor(3) as ex: E, A = ex.map(ends, P), ex.map(alone, one.values()); J = dict(stop=STOP, plates=list(E), alone=dict(zip(one, A)))
        for f, ns, why in READY:
            fn = f"{H}/ready/{f}.3mf"; old = (sign(fn), open(fn, "rb").read()) if os.path.exists(fn) else None; O.make([next((j, n) for j, ps in P[1:] for m in ps if m == n) for n in ns], fn)
            if old and old[0] == sign(fn): open(fn, "wb").write(old[1])
            r = O.sliced(fn); assert not r["warnings"] and not r["outside"], (f, r); F.append(dict(file=f + ".3mf", pieces=ns, why=why, minutes=r["minutes"], grams=r["grams"], sign=sign(fn)))
        J["ready"] = F; json.dump(J, open(H + "/pieces.json", "w"), indent=1)
    J = json.load(open(H + "/pieces.json")); page(J); print({q["file"]: (q["minutes"], q["grams"]) for q in J["ready"]}); print(len(J["alone"]), "pieces,", len(J["plates"]), "plates"); [print(q["label"], q["minutes"], q["high_at_stop"], q["whole"], q["missing"], q["again"]) for q in J["plates"]]
