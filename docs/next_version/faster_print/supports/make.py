"""TAKE_THE_SUPPORTS_OFF.pdf: where the support plastic sits on every piece of the dart plate, what to hold, which way to pull, what is thin.
   python make.py        slices the files again (BAMBU_STUDIO, BAMBU_WORK as in ../print_these_next.py), measures, draws, writes supports.json and the PDF
   python make.py page   only draws again from the G-code kept in $BAMBU_WORK/supports"""
import sys, os, json, base64, io, shutil, subprocess, tempfile, zipfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../attack")]
import numpy as np, measure as M, draw as D; from attack import R, ROOT; from turned import grams; from sign import sign; import xml.etree.ElementTree as ET
PDF = H + "/TAKE_THE_SUPPORTS_OFF.pdf"; V = "kedge/pack_v39/"; W = V + "WAIT_for_the_five_sizes/ready/"
MAIN = "kedge/pack_v37/3_dart_test_build_PLA.3mf"          # README and START_HERE: this is the dart that is printed and lies there
OTHER = [V + "3_dart_test_build_PLA.3mf", V + "1_dart_fit_test_PLA.3mf", W + "round11_drills_PLA_only_for_dry_tries.3mf", W + "round11_drills_PPA-CF.3mf", W + "round11_black_1_leg_and_small_pieces_PPA-CF.3mf", W + "round11_black_2_arms_caps_trays_PPA-CF.3mf", W + "LAST_only_when_1_and_2_fit/round11_black_3_LAST_the_body_PPA-CF.3mf", W + "round11_covers_PETG.3mf"]
KEEP = os.path.join(R.workdir(), "supports")
def slice_(f):
    """a file without settings is printed as its sheet says: PLA, tree supports from the plate only, rim 8 mm on the six parts"""
    o = os.path.join(KEEP, f.replace("/", "_")); os.makedirs(o, exist_ok=True)
    with zipfile.ZipFile(os.path.join(ROOT, f)) as z: own = "Metadata/project_settings.config" in z.namelist()
    if own: shutil.copy(os.path.join(ROOT, f), o + "/a.3mf")
    else: q = R.read(os.path.join(ROOT, f)); R.write(o + "/a.3mf", q, R.Job(f, "PLA", R.SIX if any(n == "frame" for n, *_ in q) else None, supports="tree"))
    R.studio(o, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", o, o + "/a.3mf")
    with zipfile.ZipFile(o + "/s.3mf") as z: N = {int(q.get("identify_id")): q.get("name") for q in ET.fromstring(z.read("Metadata/slice_info.config")).find("plate").findall("object")}
    json.dump(N, open(o + "/names.json", "w")); return f, round(grams(o + "/plate_1.gcode")[0], 1), sorted(n for n, l in M.lines(o + "/plate_1.gcode", {**N, None: next(iter(N.values()))} if len(N) == 1 else N).items() if (l[:, 6] > 1).any())
# view: (from, above, cut, box width in mm of the picture or None, marks). Marks in mm from the corner of the piece: ("pull", from, direction, mm), ("hold", at, dx, dy), ("thin", at, words, dx, dy), ("say", at, words, dx, dy); dx dy: where the words stand, in parts of the picture
half = lambda p, lo, hi: p[:, 1] > (lo[1] + hi[1]) / 2
low = lambda mm: (lambda p, lo, hi: p[:, 2] < lo[2] + mm)
CARDS = [
 ("The two drills", "drill_leg_L_auger", "They print standing on the thick end. The thick end is full of support.",
  [(25, -38, low(48), [("pull", (9.3, 9.3, -1), (0, 0, -1), 15), ("hold", (9.3, 0, 22), -.25, .3), ("thin", (3.5, 1.5, 0), "wall only {thin} mm", -.25, .8)]),
   (0, 8, lambda p, lo, hi: half(p, lo, hi) & low(48)(p, lo, hi), [("say", (9.3, 12, 18), "cut open: all red is support, take it out", .5, .04), ("pull", (9.3, 12, -1), (0, 0, -1), 12)])],
  "<b>Hold</b> the thick part in your fist, not the thread. <b>Do:</b> break the red disc at the end into bits with tweezers. Never lever against the wall, never squeeze the end with pliers. Then pull the sticks out one by one, straight. <b>Look in with a torch:</b> 27 mm deep there is a flat ring. You must see it all round. The groove just inside the end must be empty too."),
 ("The long leg", "righting_leg", "It snaps in the thin part when you hold the wrong end.",
  [(25, -42, None, [("pull", (127, 3, 0), (.5, -1, 0), 16), ("hold", (108, 18, 1), .5, .1), ("thin", (94, 18, 0), "thin part, {neck} mm", .5, .9)]),
   (25, 35, None, [("pull", (10, 3, 0), (-.5, -1, 0), 16), ("hold", (32, 18, 5), .4, .08), ("thin", (19, 8, 5), "forks {thin} mm", .14, .7)])],
  "<b>Hold</b> it right beside the red you work on, two fingers on the leg. <b>Do:</b> cut the red pads with side cutters, then push each pad off sideways. Pushed at the far end, the thin part breaks at about {N} (calculated, a guess of the plastic's strength)."),
 ("The body", "frame", "The red sheet under the belly also sticks to eight small tabs. Pull the sheet off in one go and they snap.",
  [(0, -89.9, None, [("thin", (x, y, 1), "8 small tabs, {tab} mm thick" if (x, y) == (115.5, 19.8) else "", .75, .95) for x in (55.5, 75.5, 94.5, 115.5) for y in (19.8, 33.5)] + [("hold", (90, 42, 12), .45, .95), ("hold", (90, 11, 12), .45, .05)]),
   (0, 12, half, [("say", (18, 35, 20), "1 deep hole, {deep} mm: all red is support", .12, .04), ("say", (50, 35, 14), "2 tree behind the wall", .45, .04), ("say", (85, 35, 4), "3 row under the lip", .62, .96), ("say", (141, 35, 5), "4 two holes in the tail", .85, .04), ("pull", (18, 35, -1), (0, 0, -1), 9)])],
  "<b>Hold</b> it by the two long side walls, belly up. <b>Do:</b> first cut the red sheet on all four sides of every small tab, so that nothing pulls on the tab any more. Then cut the rest into small pieces and take them out. A piece still sticks? <b>Cut it smaller. Never lift it, never pull.</b> Then empty the places 1 to 4 in the second picture (the body cut open): 1 from the belly, 2 and 3 from the open top, 4 from behind. Last the red trees outside, at the nose and at the tail."),
 ("The two long covers", "cover_belly", "Only the end that stood on the plate has support, behind the thin edges.",
  [(25, -30, low(30), [("pull", (8, 3, 0), (1, 0, -.4), 10), ("hold", (3, 13, 20), .4, .1), ("thin", (5.8, .4, 0), "edge {thin} mm", .5, .92)]),
   ("cover_top", 25, 25, low(30), [("pull", (8, 24, 1), (1, 0, 0), 9), ("hold", (4, 13, 20), .5, .1), ("thin", (4.8, 2.7, 3.6), "edge {thin} mm", .3, .92)])],
  "<b>Hold</b> it at this end, not in the middle. <b>Do:</b> cut through the two thin red posts with side cutters, then lift them out of the hollow side. <b>Mark this end with a pen: it goes into the dart last.</b> Cut the thin rim off with side cutters, but do not file the edge yet: photo 3 of the dart evening shows how it fits as printed. Belly cover left, top cover right."),
 ("The lid", "hatch", "The red strip sits under one end, between two short arms.",
  [(25, -45, None, [("pull", (20, -1, 0), (.2, -1, 0), 8), ("hold", (6, 11, 0), .25, .15), ("thin", (21, 19, 2), "arms {thin} mm", .8, .9)]), (25, 35, None, [("say", (20, 11, 1), "red strip under this end", .6, .05)])],
  "<b>Hold</b> the flat plate. <b>Do:</b> slide a thin knife between plate and red strip, away from your fingers, and peel it off. The two thin tongues at the other end have no support: leave them alone."),
 ("The two drill arms", "drill_leg_L", "Red under the tube, and a small tree inside its open end.",
  [(25, -35, None, [("pull", (30, 9, 0), (.2, 0, -1), 9), ("hold", (8, 12, 6), .15, .15), ("thin", (33.8, 12.8, 2.4), "tube wall {thin} mm", .7, .06)]), (62, 12, None, [("say", (35, 9, 9), "support inside the tube: take it out", .5, .05), ("pull", (38, 9, 6), (1, 0, 0), 9)])],
  "<b>Hold</b> the thick block. <b>Do:</b> cut the red pad off the tube, then pull the small tree out of the open end. The flat side inside must be smooth."),
 ("The holder of the leg motor", "leg_carrier", "One small pad under the foot.",
  [(205, -40, None, [("pull", (-1, 7, 0), (-1, 0, -.3), 8), ("hold", (12, 14, 14), .3, .15), ("thin", (1, 7, 2.6), "foot {thin} mm", .8, .9)]), (335, 15, None, [("say", (0, 7, 1), "red also in the round hollow of the screw", .5, .05)])],
  "<b>Hold</b> the tall part. <b>Do:</b> push the pad off sideways, pick the round hollow clean."),
 ("The two hinge caps", "cap_L", "A round red plug, 1 mm deep. It looks like a part of the cap.",
  [(25, -45, None, [("say", (9.8, 5, 0), "this is support: take it out", .5, .06), ("hold", (22, 8, 1), .85, .85)]), (0, 5, half, [("say", (9.8, 9, .5), "cut open: the red plug", .5, .95)])],
  "<b>Hold</b> the plate. <b>Do:</b> lift the plug out with the tip of a knife. The head of a screw goes in there."),
]
SOFT = "base/print_sets/ready/3_dart_soft_parts_TPU.3mf"     # the nose: only read, for its picture
# page 5. The old dart (version 36, December): the lid's tabs snapped, the small box was "cooked" inside (kedge/V36_TEST_NOTES.md, points 1 and 10). What does the new one look like there?
INSIDE = [
 ("Small box: holder of the leg motor", "leg_carrier", (0, 10, lambda p, lo, hi: half(p, lo, hi), [("hold", (12, 15, 13), .5, .3), ("say", (12, 13, 5), "empty down to the floor", .78, .55), ("thin", (15, 7.5, .7), "floor {floor} mm", .85, .97), ("say", (3, 9, 1), "red: only here", .14, .6)]),
  "Cut open. <b>Nothing has to be cleared out inside</b>, it is open at the top, front and back. Last time it was printed badly in there. Now: fuzz or a drop? Scrape with a wooden skewer, from the top down. Never spread the two walls with a screwdriver. A motor or card roll goes in to the floor: good."),
 ("Soft nose", "nose", (0, 12, half, [("say", (18, 25, 2), "hole for the camera, right through", .5, .97), ("say", (33, 25, 17.6), "ring that clicks", .84, .06), ("say", (18, 27, 10), "empty box", .47, .4)]),
  "Cut open. <b>No support at all</b>, and no ceiling that could fall in. Only hairs: pluck them with tweezers. It bends, it does not snap. Do not cut the ring inside the edge, it holds the nose on."),
 ("Lid", "hatch", (25, 50, None, [("thin", (1.5, 4.7, 1.6), "tongue {tongue} mm", .2, .95), ("thin", (1.5, 17.2, 1.6), "", .1, .1), ("hold", (13, 11, 2), .55, .1)]),
  "The two tongues are the new form of the tabs that snapped. They carry no support: <b>never hold the lid there, never lever there.</b> One is gone? Tape over the lid, build on."),
]
FORCE = [("The drills' thick end", "wall {drill} mm", "0.3", "tweezers or pliers against the wall"), ("Both trays", "{tray} mm, bent in the middle", "0.5", "pulled up from the plate at one end. Slide a thin knife under, all along"), ("Long leg", "{leg} mm", "0.9", "held at the wrong end"),
         ("Long covers", "edge {cover} mm", "1", "pliers on the edge"), ("The body's eight small tabs", "{tab} mm", "1.2", "red sheet pulled off in one go"), ("The lid's tongues", "{tongue} mm", "1.4", "held or levered there"),
         ("Small box", "walls {wall} mm", "3", "spread apart at the top"), ("Hinge caps, long finger", "{cap} mm", "3", "held at the finger")]
def last(P, L, num):
    """page 5: three insides, what snaps at how much, free ceilings"""
    v = {**num, "leg_carrier": {**num["leg_carrier"], **ROOM}, "nose": {}, "hatch": {**num["hatch"], **ROOM}}; d = dict(drill=num["drill_leg_L_auger"]["thin"], leg=num["righting_leg"]["neck"], cover=num["cover_belly"]["thin"], tab=num["frame"]["tab"], **ROOM)
    h = '<div style="break-before:page;font-size:10.5pt"><h1 style="font-size:16pt">Look inside, and what snaps at how much</h1><p>On your old dart the lid\'s small tabs snapped and the small box was badly printed inside. Both are drawn new. This is how they look now.</p>'
    h += "".join(f'<div style="display:flex;gap:4mm;align-items:center;border-top:1.2pt solid #000;margin-top:1mm;padding-top:1mm"><div style="flex:none">{view(P, L, n, w, v).replace("<svg ", "<svg style=width:60mm;height:auto ", 1)}</div><div><b style="font-size:13pt">{t}</b><br>{do}</div></div>' for t, n, w, do in INSIDE)
    h += '<h2 style="margin-top:1.5mm;padding-top:1mm">How much is too much?</h2><p>Press on the kitchen scale with one finger until it shows 1 kg. That little breaks the first four.</p><table style="border-collapse:collapse;width:100%;font-size:9.5pt;line-height:1.15;margin:1mm 0">' + "".join("<tr>" + "".join(f'<{c} style="border:.6pt solid #000;padding:.35mm 2mm;text-align:left">{q}</{c}>' for q in r) + "</tr>" for c, r in [("th", ("Piece", "Thin place", "Breaks at about, kg", "What does it"))] + [("td", (a, b.format(**d), k, w)) for a, b, k, w in FORCE])
    return h + '</table><p><b>No side cutters?</b> Old nail clippers cut the red as well. For holes: tweezers, a wooden skewer, a torch. <b>Loose lines under a roof are not support:</b> the body has short roofs up to 9 mm wide, the thick block of each drill arm one of 7 mm, printed into the air. A few hanging lines there: cut them off flat. You cannot see through a hole any more, or a wall is missing: photo with a ruler, do not cut.</p><p><b>It snapped?</b> Keep the piece, photo of the broken face, into the chat: we say which small file to print. Most breaks need no new print today.</p><p class=e>Thickness and roofs are measured in the drawing. The kilos are calculated by hand sums with a guessed strength of the plastic (25 N per mm² between two layers, 50 along the lines), good only for comparing. Nobody has tried it.</p></div>'
ROOM = dict(floor=1.2, tongue=1.6, tray=1.2, wall=2.2, cap=4.8)
def view(P, L, name, v, num):
    if isinstance(v[0], str): name, *v = v
    az, el, cut, marks = v; vv, t = P[name]; lo, hi = vv.min(0), vv.max(0); im, to = D.draw(vv, t, L.get(name), D.camera(az, el), px=12 if name == "frame" else 8 if name == "righting_leg" else 14, cut=(lambda p: cut(p, lo, hi)) if cut else None, pad=6)
    W_, wide = im.size[0], name == "frame"; w, h = im.size; k = min((188 if wide else 78) / w, (62 if wide else 58) / h); mm = lambda a: a / k; full = mm(189 if wide else 93); off = (full - w) / 2; x0 = -off; q = io.BytesIO(); im.quantize(64).save(q, "PNG", optimize=True); s = f'<svg width="{full * k:.1f}mm" height="{h * k:.1f}mm" viewBox="{x0:.0f} 0 {full:.0f} {h}"><image href="data:image/png;base64,{base64.b64encode(q.getvalue()).decode()}" width="{w}" height="{h}"/>'; n = num[name]
    def words(x, y, tx, a, b, bold=False):
        f = mm(3.1); tw = len(tx) * f * (.7 if bold else .53) + mm(1.6); x = min(max(x, x0 + tw / 2 + 2), x0 + full - tw / 2 - 2); y = min(max(y, f), h - f); return (f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{a:.0f}" y2="{b:.0f}" stroke="#000" stroke-width="{mm(.3):.1f}"/>' if a is not None else "") + f'<rect x="{x - tw / 2:.0f}" y="{y - f * .75:.0f}" width="{tw:.0f}" height="{f * 1.45:.0f}" fill="{"#000" if bold else "#fff"}" stroke="#000" stroke-width="{mm(.25):.1f}"/><text x="{x:.0f}" y="{y + f * .33:.0f}" font-size="{f:.1f}" text-anchor="middle" {"fill=#fff font-weight=bold".replace("=#fff", "=" + chr(34) + "#fff" + chr(34)).replace("=bold", "=" + chr(34) + "bold" + chr(34)) if bold else ""}>{tx}</text>'
    for m in marks:
        a, b = to(np.add(m[1], lo))
        if m[0] == "pull":
            c, d = to(np.add(np.add(m[1], lo), np.multiply(m[2], m[3] / np.linalg.norm(m[2])))); u = np.array([c - a, d - b]); u = u / max(np.linalg.norm(u), 1e-6); r = np.array([-u[1], u[0]]); g = mm(3.2); tip = np.array([c, d]); s += "".join(f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{c - u[0] * g * .8:.0f}" y2="{d - u[1] * g * .8:.0f}" stroke="{o}" stroke-width="{mm(z):.1f}"/><polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in (tip + u * e, tip - u * (g + e) + r * (g * .55 + e), tip - u * (g + e) - r * (g * .55 + e)))}" fill="{o}"/>' for o, z, e in (("#fff", 2.4, mm(.6)), ("#000", 1.2, 0)))
        elif m[0] == "hold": s += words(m[2] * w, m[3] * h, "HOLD HERE", a, b, True)
        elif m[0] == "thin": s += f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{mm(2.6):.0f}" fill="none" stroke="#000" stroke-width="{mm(.6):.1f}"/>' + (words(m[3] * w, m[4] * h, m[2].format(**n), a, b) if m[2] else "")
        else: s += words(m[3] * w, m[4] * h, m[2].format(**n), a, b)
    return s + "</svg>"
def numbers(P, L):
    def of(n):
        S, U, _ = M.grid(*P[n], L[n]); t = M.thin(S, U); big = n in ("frame", "righting_leg"); s = M.snap(S, U, 2 if big else 1, 1.2 if n == "frame" else .6) if big else []; c = max(M.piece(*P[n], L[n]), key=lambda q: q["mm3"]); o = dict(thin=float(np.median([a for a, _ in t[:6 if "auger" in n else 3]])), support_g=round(sum(q["mm3"] for q in M.piece(*P[n], L[n])) * 1.24e-3, 2))
        if n == "righting_leg": o.update(neck=s[0]["thick"], N=f'{s[0]["N"] / 9.81:.1f} kg'); o["thin"] = min(a for a, p in t if p[2] > 1.5 or a >= 1.2)
        if n == "frame": o.update(tab=next(q["thick"] for q in s if q["neck_mm2"] < 4), tab_N=s[0]["N"], deep=round(float(L[n][L[n][:, 6] > 1][:, 4].max())))
        return o
    return {n: of(n) for n in ("drill_leg_L_auger", "righting_leg", "frame", "cover_belly", "cover_top", "hatch", "drill_leg_L", "leg_carrier", "cap_L")}
def page(P, L, num):
    css = '''@page{size:A4;margin:9mm 10mm}*{box-sizing:border-box;margin:0}body{font-family:Arial,"Liberation Sans";color:#000;font-size:11pt;line-height:1.28}h1{font-size:19pt}.big{font-size:14pt;font-weight:bold;margin-top:1.5mm;line-height:1.2}h2{font-size:14pt;border-top:1.2pt solid #000;padding-top:2mm;margin-top:3mm}.v{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;margin:1.5mm 0}.c{break-inside:avoid}.s{font-size:11pt;font-weight:bold}.b{border:1.4pt solid #000;padding:2mm 3mm;margin-top:2mm}.e{font-size:9pt;margin-top:3mm;border-top:.6pt solid #000;padding-top:1.5mm}svg text{font-family:Arial,"Liberation Sans"}'''
    h = f"<!DOCTYPE html><meta charset=utf-8><title>Take the supports off</title><style>{css}</style><h1>Take the supports off, break nothing</h1><p>For the big dart plate that is already printed. <b>Blue is the piece. Red is support: it all goes away.</b> The most dangerous piece comes first.</p><p class=big>On your table the support has the same colour as the piece. Red is only in the pictures.</p>"
    h += '<div class=b><b>Glasses on, all the time: pieces fly.</b> Work with warm hands in a warm room: cold plastic breaks sooner. <b>Cut first, then pull.</b> Side cutters cut the red into small pieces, tweezers take them out. Cut and push away from your hand. Hold the piece <b>right beside</b> the red, never at the far end. It does not come off? Cut it smaller, do not pull harder.<br><b>Before you start:</b> a photo of each piece from below. <b>Not sure if it is support?</b> Look at the red in the picture. Still not sure: photo into the chat, do not cut.</div>'
    for i, (title, n, say, vs, do) in enumerate(CARDS, 1): h += f'<div class=c><h2>{i}. {title}</h2><p class=s>{say}</p><div class=v>{"".join(view(P, L, n, v, num) for v in vs)}</div><p>{do.format(**num[n])}</p></div>'
    h += '<p class=e>The pictures are drawn from the sliced file of the dart plate, version 37, with tree supports. Yours can look a little different. The rim is not drawn. Thickness is measured in the drawing of the piece. <b>No support at all:</b> the small dart plate, the four drill ends, all parts of the launcher. If something hangs in a hole there, it is a mistake of the print: send a photo.</p>' + last(P, L, num)
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(h); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", d + "/a.html"], check=True, capture_output=True)
def none():
    """the files that must have no support: small dart plate, drill ends, the launcher. Read out of the files"""
    import glob; o = {}
    for f in sorted(glob.glob(ROOT + "/base/print_sets/ready/**/*.3mf", recursive=True) + glob.glob(ROOT + "/kedge/pack_v39/print_now/ready/*.3mf") + glob.glob(ROOT + "/docs/next_version/drill_bite/plate/*.3mf") + glob.glob(ROOT + "/docs/next_version/faster_print/print_these_next/**/*.3mf", recursive=True)):
        with zipfile.ZipFile(f) as z: c = json.loads(z.read("Metadata/project_settings.config")); m = z.read("Metadata/model_settings.config").decode()
        o[os.path.relpath(f, ROOT)] = c["enable_support"] == "0" and 'key="enable_support" value="1"' not in m
    return o
if __name__ == "__main__":
    if sys.argv[1:] != ["page"]:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as ex: F = list(ex.map(slice_, [MAIN] + OTHER))
        J = dict(files={f: dict(sign=sign(os.path.join(ROOT, f)), support_g=g, pieces=p) for f, g, p in F})
    else: J = json.load(open(H + "/supports.json"))
    o = os.path.join(KEEP, MAIN.replace("/", "_")); L = M.lines(o + "/plate_1.gcode", {int(k): v for k, v in json.load(open(o + "/names.json")).items()}); P = {n: (v, t) for n, v, t in R.read(os.path.join(ROOT, MAIN)) + [q for q in R.read(os.path.join(ROOT, SOFT)) if q[0] == "nose"]}
    if sys.argv[1:] != ["page"]: J["numbers"] = numbers(P, L); json.dump(J, open(H + "/supports.json", "w"), indent=1)
    shown = {n for _, n, _, vs, _ in CARDS} | {v[0] for c in CARDS for v in c[3] if isinstance(v[0], str)}; left = {n for n in J["files"][MAIN]["pieces"]} - shown - {"drill_leg_R_auger", "drill_leg_R", "cap_R"}; assert not left, left
    bad = [f for f, ok in none().items() if not ok]; assert not bad, bad
    page(P, L, J["numbers"]); print(json.dumps(J["numbers"])); print({f.split("/")[-1]: (q["support_g"], len(q["pieces"])) for f, q in J["files"].items()})
