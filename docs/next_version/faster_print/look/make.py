"""WHAT_IT_SHOULD_LOOK_LIKE.pdf: the state of prints 01a to 10 after 20 minutes, 1 hour, half way and at the end, drawn from the real program's own G-code.
   python make.py          slices the files again (BAMBU_STUDIO, BAMBU_WORK as in ../print_these_next.py), draws, writes look.json and the PDF. After that: python ../print_these_next.py page
   python make.py check    compares pictures with the ORIGINAL shape cut off at the same height (another way to the same outline), writes check.json"""
import sys, os, json, base64, io, shutil, subprocess, tempfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
import numpy as np, state as T, print_these_next as B; from attack import R
PDF = H + "/WHAT_IT_SHOULD_LOOK_LIKE.pdf"
# tag: normal, not normal
SAY = {"1a": ("After 20 minutes each piece has a round valley. It becomes the hole for the rope. The rims are wide and very thin.", "A piece lies on its side. The rim or a foot curls up. A step sideways in all three pieces."),
 "1b": ("Small gaps in the first layers: that is writing on the underside. One plough stands on a thin foot, you cut it off later. The flat plough has a post in the middle.", "The two thin sticks shake when the nozzle passes, or lean. A corner of the plate curls up."),
 "2": ("The screw lies on its back and looks like a saw at first. A thin stand under it holds it, you break it off later. The key has a slot in front.", "The narrow tip of the screw comes off the plate. Threads hang in the slot of the key."),
 "3": ("After 20 minutes only the first layer, one corner is still open. The card stays very thin: 1.2 mm at the end. It has no rim.", "A corner curls up: the photos need a flat card. Holes that are closed or full of threads."),
 "4": ("You can look into the wheels and see a grid. The top closes it later. The scoops have thin arms that lean over the air. Wheels, plates and cart have no rim.", "An arm of a scoop is missing or hangs down. A scoop moves with the nozzle. Skip it, the cart is still good."),
 "5": ("Three arms grow out of the tube and lean over the air. Their underside is a little rough. The numbers on the rod stand on their head.", "The rod leans or shakes. An arm hangs down in loops."),
 "6": ("Only the key and the dummy battery have a rim. The tail cover has cut-outs and steps on one side. In the last part only the box and the dummy battery grow.", "The small key is gone from its place. A corner of the box curls up."),
 "7": ("Fine hairs between the pieces: soft plastic does that. The two bridges stand on edge, on a very small foot. The three flat rings and the small collar are finished early.", "A bridge lies down or is bent. A thick lump hangs on the nozzle."),
 "8": ("The nose gets wider towards the top, its underside is a little rough. It has a notch on one side. Fine hairs. No rims.", "The nose moves with the nozzle. Holes in its wall. The two flat clamps slide away."),
 "9": ("Fine hairs, also inside the rings. The roof over the hole in a block hangs a little. The two fingers are finished half way. No rims.", "Walls with holes or missing layers: the roll may be damp. A foot comes off the plate."),
 "10": ("Two very small pieces with a wide rim: they are the keys. The big ring is hollow. The holes in the middle are open to the plate.", "A small key is gone or sticks to the nozzle. The ring is no longer round.")}
def times(tot): return [t for t in sorted({20, 60, round(tot / 2)}) if t < tot - 5 and not (t == round(tot / 2) and t not in (20, 60) and min(abs(t - 20), abs(t - 60)) < 8)] + [None]
def name(t, tot): return "At the end" if t is None else "After 20 minutes" if t == 20 else "After 1 hour" if t == 60 else "Half way"
def one(p):
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        shutil.copy(B.file(p), d + "/a.3mf"); R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, d + "/a.3mf"); S = T.load(d + "/plate_1.gcode")
    b = T.box(S); tot = p["minutes"]; r = dict(tag=p["tag"], file=p["file"], sha256=p["sha256"], first_line_min=S["first_line"], states=[]); im = []
    for t in times(tot):
        i, _ = T.picture(S, 1e9 if t is None else t, b, px=5 if b[1] - b[0] < 190 else 4, colour=(200, 150, 60) if p["plastic"] == "TPU" else (80, 125, 180)); q = io.BytesIO(); i.quantize(96).save(q, "PNG", optimize=True); im.append(base64.b64encode(q.getvalue()).decode())
        r["states"].append(dict(name=name(t, tot), minute=tot if t is None else t, mm=round(float(T.height(S, t or 1e9)), 1), layer=sum(m <= (t or 1e9) for m, _ in S["tops"]), layers=len(S["tops"])))
    return r, im
def page(D):
    css = '''@page{size:A4;margin:8mm 9mm 7mm}*{box-sizing:border-box;margin:0}body{font-family:"Liberation Sans",Arial;color:#000;font-size:10pt;line-height:1.25}.p{break-after:page}.p:last-child{break-after:auto}h1{font-size:16pt}h2{font-size:13pt;border-top:1pt solid #000;padding-top:1.5mm;margin-top:2.5mm}
    .i{font-size:9.4pt;margin-top:1mm}.r{display:grid;gap:3mm;margin:2mm 0;align-items:end}.r img{width:100%;max-height:50mm;object-fit:contain;object-position:bottom;display:block;border:.5pt solid #bbb}.k{font-size:9.6pt;margin-top:1mm}.n{margin-top:1mm}.f{font:8pt "Liberation Mono",monospace}'''
    top = '<h1>What it should look like</h1><p class=i>Seen through the front door, a little from above. Grey is the rim. <b>Compare the height or the layer number on the screen, not the clock:</b> your printer may be faster or slower than the calculation. In the first 5 minutes or more it only heats and measures. A short line of plastic at the front edge of the plate is normal. Drawn by a program from the sliced files, nothing here has been printed yet. Something wrong? "If a print goes wrong" is page 3 of 00_READ_THIS_FIRST.</p>'
    h = f"<!DOCTYPE html><meta charset=utf-8><title>What it should look like</title><style>{css}</style>"
    for a in range(0, len(D), 3):
        h += f"<div class=p>{top}"
        for r, im in D[a:a + 3]:
            title = B.L[B.TAG.index(r["tag"])][3].format(n=B.WORD[next(p for p in P if p["tag"] == r["tag"])["parts"]]); title = title[0].upper() + title[1:]; k = len(im)
            h += f'<h2>{r["tag"]}. {title} <span class=f>{r["file"]}</span></h2><div class=r style="grid-template-columns:repeat({k},1fr){";width:75%" if k == 2 else ""}">' + "".join(f'<div><img src="data:image/png;base64,{i}"><p class=k><b>{s["name"]}</b><br>minute {s["minute"]}, <b>{s["mm"]:g} mm</b> high<br>layer {s["layer"]} of {s["layers"]}</p></div>' for i, s in zip(im, r["states"])) + f'</div><p class=n><b>Normal:</b> {SAY[r["tag"]][0]}</p><p class=n><b>Not normal:</b> {SAY[r["tag"]][1]}</p>'
        h += "</div>"
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(h); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", d + "/a.html"], check=True, capture_output=True)
    n = subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout; assert f"Pages:           {(len(D) + 2) // 3}\n" in n, n
def check():
    import manifold3d as m3, trimesh; from PIL import Image, ImageDraw; out = {}
    for tag, ts in (("1a", (20, 60, 1e9)), ("5", (20, 60, 1e9))):
        p = next(q for q in P if q["tag"] == tag)
        with tempfile.TemporaryDirectory(dir=R.workdir()) as d: shutil.copy(B.file(p), d + "/a.3mf"); R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, d + "/a.3mf"); S = T.load(d + "/plate_1.gcode")
        S["p"] = S["p"][S["p"][:, 6] == 0]; b = T.box(S)
        for t in ts:
            z = T.height(S, t); im, _ = T.picture(S, t, b); q = np.asarray(im).astype(int); laid = (q[..., 2] - q[..., 0]) > 20; W, Hh = im.size; u0 = b[2] * T.N
            m = Image.new("1", im.size); d = ImageDraw.Draw(m)
            for n, v, f in R.read(B.file(p)):
                X = trimesh.Trimesh(v, f, process=True); M = m3.Manifold(m3.Mesh(np.asarray(X.vertices, np.float32), np.asarray(X.faces, np.uint32))); M = M.trim_by_plane((0, 0, -1), -(float(v[:, 2].min()) + z)); G = M.to_mesh(); V = np.asarray(G.vert_properties)[:, :3]
                s = np.c_[(V[:, 0] - b[0]) * 6, Hh - (V[:, 2] * T.C + V[:, 1] * T.N - u0) * 6]
                for a in s[np.asarray(G.tri_verts)]: d.polygon([tuple(c) for c in a], fill=1)
            m = np.asarray(m); out[f'{tag} {"end" if t > 1e8 else str(t) + " min"}'] = dict(height_mm=round(float(z), 1), same_outline_percent=round(100 * float((m & laid).sum() / (m | laid).sum()), 1))
    json.dump(out, open(H + "/check.json", "w"), indent=1); print(out); assert min(q["same_outline_percent"] for q in out.values()) > 95
P = [p for p in json.load(open(B.OUT + "/list.json"))["plates"] if not p["folder"]]
if __name__ == "__main__":
    if sys.argv[1:] == ["check"]: check(); sys.exit()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: D = list(ex.map(one, P))
    json.dump([r for r, _ in D], open(H + "/look.json", "w"), indent=1); page(D)
    for r, _ in D: print(r["tag"], r["first_line_min"], [(s["name"], s["minute"], s["mm"], f'{s["layer"]}/{s["layers"]}') for s in r["states"]])
    print(os.path.getsize(PDF) // 1000, "kB")
