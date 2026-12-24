"""WHICH_PIECE.pdf, four pages in TRUE SIZE: lay the printed piece on its picture, read its name.   python make.py       writes the PDF and sizes.json. Google Chrome, numba, trimesh; the support of the big plate out of $BAMBU_WORK/supports (../supports/make.py).
Seen straight from above, never mirrored, 1 mm on the paper = 1 mm of the piece. The shapes come from the print files that lie in the student's folders, the dart from the plate that was printed (kedge/pack_v37)."""
import base64, glob, io, json, math, os, subprocess, sys, tempfile
import numpy as np, trimesh
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../../.."); sys.dont_write_bytecode = True; sys.path[:0] = [ROOT + "/docs/build/dart_one_evening", H + "/../attack", H + "/../supports"]
PX, PAD = 12, 1.                              # pixels for one mm, white rim around every picture in mm
PLATE, SOFT = ROOT + "/kedge/pack_v37/3_dart_test_build_PLA.3mf", ROOT + "/kedge/pack_v37/3_dart_soft_parts_TPU.3mf"
FILE = lambda t: glob.glob(f"{H}/../print_these_next/**/{t}_*.3mf", recursive=True)[0]
def rot(deg, ax): return trimesh.transformations.rotation_matrix(math.radians(deg), ax)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); LIE = [(90, Y)]          # what stands in the printer lies down, thick end left
# piece: (how it is turned to lie on the paper). Not named: as it lies in the printer
TURN = dict(cover_top=[(-90, Y)], cover_belly=[(90, Y)], drill_leg_L_auger=LIE, drill_leg_R_auger=LIE, tail_plate=[], coupler_L=[(90, Z)], coupler_R=[(90, Z)], leg_coupler_L=[], motor_gauge=LIE, leg_carrier=LIE, cap_L=[], cap_R=[],
            thick_stick=LIE, long_screw=LIE, middle_stick=LIE, red_screw=[(90, Z)], today_knob=LIE, thin_knob=LIE, lips_knob=LIE, wire_knob=LIE, winding_tool=LIE, wide_screw=LIE, thin_stick=LIE, dart_drill=LIE, folded_plough=[(90, X)])
def meshes():
    from attack import R
    o = {}
    for k, f in (("dart", PLATE), ("soft", SOFT)) + tuple((t, FILE(t)) for t in ("01a", "02", "12", "01b")):
        for n, v, t in R.read(f):
            m = trimesh.Trimesh(v, t, process=True)
            for d, a in TURN.get(n, []): m.apply_transform(rot(d, a))
            m.apply_translation(-np.r_[m.bounds.mean(0)[:2], m.bounds[0][2]]); o[n] = m
    return o
def picture(m):
    """from straight above. Returns (png, width, height in mm with the white rim)"""
    import pictures as P
    W, Hh = np.ptp(m.vertices[:, 0]) + 2 * PAD, np.ptp(m.vertices[:, 1]) + 2 * PAD; w, h = round(W * PX), round(Hh * PX); C, _ = P.view([(m, "#dfe7ef")], -90, 90, w, h, PAD); k = min(w / W, h / Hh)
    return png(C, 24), w / k, h / k
def slant(m, wide, az=-60, el=38, roll=0, cut=None):
    """the same piece seen at a slant, to know which side is up. Not in true size: wide = mm on the paper. cut: only this much of its left end"""
    import pictures as P
    m = m.copy(); lo = m.bounds[0][0]; m.apply_translation((0, 0, -m.bounds[1][2] / 2)); m.apply_transform(rot(roll, X)); m = m.slice_plane((lo + cut, 0, 0), (-1, 0, 0)) if cut else m
    a, e = math.radians(az), math.radians(el); q = np.array([-math.sin(a), math.cos(a), 0]); f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); W, Hh = np.ptp(m.vertices @ q) + 1, np.ptp(m.vertices @ np.cross(f, q)) + 1; k = wide * PX / W
    return png(P.view([(m, "#dfe7ef")], az, el, round(W * k), round(Hh * k), .5)[0], 24), wide, wide * Hh / W
def png(C, n):
    q = io.BytesIO(); Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8)).quantize(n).save(q, "PNG", optimize=True); return base64.b64encode(q.getvalue()).decode()
def rubbish(n, kind, side=False):
    """rim (1) or support (2) of one piece as the real program lays it, from above or from the side, as one SVG in mm"""
    import make_supports as S; L = S.L[n]; L = L[L[:, 6] == 1] if kind == 1 else L[L[:, 6] > 1]; j = [0, 4, 2, 4] if side else [0, 1, 2, 3]; q = L[:, j].copy(); q[:, [1, 3]] *= -1
    if side: q = q[(np.round(L[:, 4] / .2) % 2 == 0)]
    q[:, [0, 2]] -= min(q[:, 0].min(), q[:, 2].min()) - PAD; q[:, [1, 3]] -= min(q[:, 1].min(), q[:, 3].min()) - PAD; w, h = q[:, [0, 2]].max() + PAD, q[:, [1, 3]].max() + PAD
    return f'<svg width="{w:.2f}mm" height="{h:.2f}mm" viewBox="0 0 {w:.2f} {h:.2f}"><path d="' + "".join(f"M{a:.1f} {b:.1f}L{c:.1f} {d:.1f}" for a, b, c, d in q) + f'" stroke="#c33" stroke-width="{.35 if kind == 1 else .25}" fill="none"/></svg>', w, h
CSS = '''@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0}body{font-family:"Liberation Sans",Arial;color:#000}.p{position:relative;width:210mm;height:296.8mm;overflow:hidden;break-after:page}.p:last-child{break-after:auto}.a{position:absolute}.t{font-size:8.6pt;line-height:1.18}.t b{font-size:10pt}.e{font-size:7.4pt;color:#333}
h1{font-size:15pt}h2{font-size:10.5pt;border-top:1pt solid #000;padding-top:.8mm}.k{border:1.2pt solid #000;padding:.8mm 1.4mm;font-size:8.6pt;line-height:1.2}.c{background:#000;color:#fff;font:bold 8pt "Liberation Mono",monospace;padding:0 1mm}'''
KEEP = "<b style='font-size:8.6pt'>Keep it, it is no rubbish.</b> "
exec(open(H + "/layout.py", encoding="utf-8").read())
def html(M):
    o = []; sizes = {}
    for i, (title, items) in enumerate(PAGES, 1):
        h = [f'<div class="a" style="left:10mm;top:6.5mm;width:128mm"><h1>{title}</h1><p class=t>{TOP}</p></div><div class="a" style="right:10mm;top:7mm;width:56mm"><svg width="56mm" height="7mm" viewBox="0 0 56 7"><path d="M3 4.5H53M3 2V7M53 2V7" stroke="#000" stroke-width=".35" fill="none"/><text x="28" y="3.4" font-size="3" text-anchor="middle" font-family="Liberation Sans">this line: 50 mm</text></svg><p class=e style="text-align:right">page {i} of {len(PAGES)}</p></div>']
        for it in items:
            if it[0] == "pic":
                _, n, x, y, tx, ty, tw, t = it; b, w, hh = picture(M[n]); sizes[n] = dict(page=i, x=round(x, 1), y=round(y, 1), mm=[round(w - 2 * PAD, 1), round(hh - 2 * PAD, 1)]); h.append(f'<img class=a style="left:{x}mm;top:{y}mm;width:{w:.3f}mm;height:{hh:.3f}mm" src="data:image/png;base64,{b}"><div class="a t" style="left:{tx}mm;top:{ty}mm;width:{tw}mm">{t}</div>')
            elif it[0] == "slant": _, n, x, y, wide, more, t = it; b, w, hh = slant(M[n], wide, **more); h.append(f'<img class=a style="left:{x}mm;top:{y}mm;width:{w:.2f}mm" src="data:image/png;base64,{b}"><div class="a e" style="left:{x}mm;top:{y + hh + .3:.1f}mm;width:{max(w, 26):.0f}mm">{t}</div>')
            elif it[0] == "bin": _, n, kind, side, x, y, tx, ty, tw, t = it; s, w, hh = rubbish(n, kind, side); h.append(f'<div class=a style="left:{x}mm;top:{y}mm">{s}</div><div class="a t" style="left:{tx}mm;top:{ty}mm;width:{tw}mm">{t}</div>')
            else: _, cls, x, y, w, t = it; h.append(f'<div class="a {cls}" style="left:{x}mm;top:{y}mm;width:{w}mm">{t}</div>')
        o.append("<div class=p>" + "".join(h) + "</div>")
    return f"<!DOCTYPE html><meta charset=utf-8><title>Which piece is this?</title><style>{CSS}</style>" + "".join(o), sizes
if __name__ == "__main__":
    M = meshes(); h, s = html(M); assert set(s) | SAME >= set(M), set(M) - set(s) - SAME
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(h); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/WHICH_PIECE.pdf", d + "/a.html"], check=True, capture_output=True)
    n = subprocess.run(["pdfinfo", H + "/WHICH_PIECE.pdf"], capture_output=True, text=True).stdout; assert f"Pages:           {len(PAGES)}\n" in n and "(A4)" in n, n
    json.dump(s, open(H + "/sizes.json", "w"), indent=0); print(os.path.getsize(H + "/WHICH_PIECE.pdf") // 1000, "kB")
