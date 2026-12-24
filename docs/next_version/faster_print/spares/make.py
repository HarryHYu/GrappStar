"""Spare pieces for the plastic dart that is printed (version 37): one ready file for each piece that breaks or gets lost, one plate with all small ones, one page.
   python make.py        writes ready/*.3mf, slices them (BAMBU_STUDIO, BAMBU_WORK as in ../print_these_next.py), spares.json, SPARE_PIECES.pdf. After that: python ../print_these_next.py page
   python make.py page   only the page"""
import sys, os, json, base64, io, subprocess, tempfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../attack"), os.path.join(H, "../supports")]
import numpy as np, draw as D; from attack import R, ROOT, cut; from sign import sign
SRC = "kedge/pack_v37/3_dart_test_build_PLA.3mf"; OUT = H + "/ready"; PDF = H + "/SPARE_PIECES.pdf"
SMALL = ["hatch", "leg_coupler_L", "leg_coupler_R", "leg_coupler_spare_1", "leg_coupler_spare_2", "coupler_L", "coupler_R", "deck2", "deck", "leg_carrier", "cap_L", "cap_R", "tail_plate"]
HELD = {"leg_carrier", "cap_L", "cap_R", "cover_top", "cover_belly", "righting_leg", "drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger"}          # these keep their support: it carries a seat of a screw, a hook in the air, a tube
WIDE = {"cover_top", "cover_belly"}          # 94 and 136 mm high on a thin edge: rim 12 mm instead of 8, it is cut off anyway
RIM = {"cover_top", "cover_belly", "righting_leg", "drill_leg_L_auger", "drill_leg_R_auger"}          # as on the big plate
# file, pieces, title, what to do when it broke, look
L = [("lid", ["hatch"], "Lid", "A thin tongue gone: <b>tape over the lid, build on.</b> New one only if it falls off."),
     ("six_sided_pieces", ["leg_coupler_L", "leg_coupler_R", "leg_coupler_spare_1", "leg_coupler_spare_2"], "Six-sided pieces, four", "The big plate has two spares. <b>Look there first.</b>"),
     ("round_shafts", ["coupler_L", "coupler_R"], "Both round shafts", "No spare on the big plate. <b>Print it.</b> Until then build the other side."),
     ("upper_tray", ["deck2"], "Upper tray", "A tongue gone: <b>leave both trays out tonight.</b> Print it before the electronics."),
     ("lower_tray", ["deck"], "Lower tray, broad tongue in front", "The same as the upper tray."),
     ("holder_of_the_leg_motor", ["leg_carrier"], "Holder of the leg motor", "<b>Leave it out,</b> arms and leg still swing by hand. Print it before the motor goes in."),
     ("hinge_caps", ["cap_L", "cap_R"], "Both hinge caps", "<b>Tape over that side,</b> move gently. Then print."),
     ("tail_cover", ["tail_plate"], "Tail cover", "<b>Print it.</b> It holds the two long covers."),
     ("top_cover", ["cover_top"], "Top cover, the shorter one", "<b>Leave it out,</b> the rest holds without it. Bent is not broken."),
     ("belly_cover", ["cover_belly"], "Belly cover, the longer one", "<b>Leave it out,</b> the rest holds without it."),
     ("leg", ["righting_leg"], "Long leg", "<b>Print it.</b> The rest can be built and swung without it."),
     ("left_drill_and_arm", ["drill_leg_L_auger", "drill_leg_L"], "Left drill and left arm", "Build the other side first. The good drill can still do the drill test."),
     ("right_drill_and_arm", ["drill_leg_R_auger", "drill_leg_R"], "Right drill and right arm", "The same as the left one."),
     ("all_small_pieces", SMALL, "All small ones on one plate", "For a day when the printer is free: lid, six-sided pieces, shafts, trays, holder, caps, tail cover.")]
def put(P, names):
    """turned as on the big plate, only moved: rows in the middle of the bed"""
    x = y = row = 0.; q = []; wide = 150 if len(names) > 6 else 60
    for n in sorted(names, key=lambda n: -np.ptp(P[n][0][:, 1])):
        v, t = P[n]; s = np.ptp(v, axis=0); g = 20 if RIM & set(names) else 6
        if x and x + s[0] > wide: x = 0; y += row + g; row = 0
        q.append((n, v - v.min(0) + [x, y, 0], t)); x += s[0] + g; row = max(row, s[1])
    a = np.min([v.min(0) for _, v, _ in q], 0); b = np.max([v.max(0) for _, v, _ in q], 0); m = [128 - (a[0] + b[0]) / 2, 128 - (a[1] + b[1]) / 2, 0]; q = [(n, v + m, t) for n, v, t in q]; return sorted(q, key=lambda p: names.index(p[0]))
def one(l):
    k, names, *_ = l; P = {n: (v, t) for n, v, t in R.read(os.path.join(ROOT, SRC))}; q = put(P, names); held = [n for n in names if n in HELD]; f = f"{OUT}/{k}.3mf"
    old = (sign(f), open(f, "rb").read()) if os.path.exists(f) else None
    R.write(f, q, R.Job(f, "PLA", [n for n in names if n in RIM] or None, supports="tree" if held else "", support_only=held or None, brim_mm=12. if set(names) <= WIDE else 8.), R.picture(q, R.COLOUR["PLA"]))
    if old and old[0] == sign(f): open(f, "wb").write(old[1])
    r = cut(f); assert not r.get("stopped") and not r["warnings"] and r["outside"] == "false" and r["support"] == bool(held), (k, r); return dict(file=k + ".3mf", pieces=names, minutes=round(r["h"] * 60), grams=r["g"], support=held, sign=sign(f), longest_bridge_mm=r["longest_bridge"])
def page(J):
    P = {n: (v, t) for n, v, t in R.read(os.path.join(ROOT, SRC))}; c = ""
    for l, r in zip(L, J["files"]):
        q = put(P, l[1]); v = np.concatenate([a for _, a, _ in q]); o = np.cumsum([0] + [len(a) for _, a, _ in q]); t = np.concatenate([b + s for (_, _, b), s in zip(q, o)]); big = max(np.ptp(v, axis=0)); im, _ = D.draw(v, t, None, D.camera(25, 32), px=min(14, 620 / big), pad=2); b = io.BytesIO(); im.quantize(48).save(b, "PNG", optimize=True)
        s = "Support: see Take_the_supports_off, folder sheets." if r["support"] else "No support in this file."; s = "Support only in the holder and the caps." if l[0].startswith("all") else s
        g = f'{r["grams"]:.0f}' if r["grams"] >= 1 else f'{r["grams"]:.1f}'; c += f'<div class=c><img src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"><div><h2>{l[2]}</h2><p class=n>{l[0]}, {r["minutes"]} minutes, {g} g</p><p>{l[3]}</p><p class=s>{s}</p></div></div>'
    h = f'''<!DOCTYPE html><meta charset=utf-8><title>Spare pieces for the plastic dart</title><style>@page{{size:A4;margin:9mm 10mm 7mm}}*{{box-sizing:border-box;margin:0}}body{{font-family:Arial,"Liberation Sans";color:#000;font-size:9.4pt;line-height:1.22}}h1{{font-size:18pt}}.g{{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;margin-top:2mm}}.c{{display:grid;grid-template-columns:30mm 1fr;gap:2.5mm;border-top:.8pt solid #000;padding:1.6mm 0;min-height:29.5mm;align-items:center}}.c img{{width:30mm;max-height:26mm;object-fit:contain}}h2{{font-size:11.5pt;line-height:1.1}}.n{{font-weight:bold;margin:.4mm 0}}.s{{font-size:8.6pt}}.b{{border:1.2pt solid #000;padding:1.5mm 2.5mm;margin-top:2mm}}.t{{font-size:10pt;margin-top:1mm}}</style>
<h1>This broke? Print this file</h1><p class=t>For the big plate with all pieces of the plastic dart, the one you have printed. The files lie in the folder <b>spare_dart_pieces</b>. Drag one into Bambu Studio, <b>Open as project</b>, change nothing, slice, print. Normal plastic (PLA). <b>Most breaks need no new print:</b> read the line first.</p>
<div class=g>{c}</div><div class=b><p><b>No new print needed:</b> one small tab under the belly gone, build on. A crack in the body, in a long lip or in the front block: stop, photo of the broken face, keep the piece.</p><p><b>One piece of a pair?</b> Click the piece you do not need, press Delete, then slice.</p><p><b>Can they be made stronger?</b> Not without a new drawing: they are solid already, and the thin tongues already lie the strong way. Another plastic shrinks another way and may not fit. Broken in the same place twice? Tell us, then the next dart gets it thicker.</p><p>{J["rule"]}</p></div>'''
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(h); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", d + "/a.html"], check=True, capture_output=True)
    assert "Pages:           1\n" in subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout, "more than one page"
if __name__ == "__main__":
    if sys.argv[1:] != ["page"]:
        from concurrent.futures import ProcessPoolExecutor
        os.makedirs(OUT, exist_ok=True)
        with ProcessPoolExecutor(3) as ex: F = list(ex.map(one, L))
        J = dict(source=SRC, source_sign=sign(os.path.join(ROOT, SRC)), rule=R.RULE, files=F); json.dump(J, open(H + "/spares.json", "w"), indent=1)
    J = json.load(open(H + "/spares.json")); page(J)
    for r in J["files"]: print(r["file"], r["minutes"], "min", r["grams"], "g", "support:", r["support"], r["longest_bridge_mm"])
