#!/usr/bin/env python3
"""Build the figures and the PDF of the GrappStar engineering report.

Run from the repo folder:  kedge/.venv/bin/python docs/report/make_report.py
    --pdf-only   keep the figures, only build the PDF
    --shoot      first take new pictures of the launcher (base/out/d51/assembly.html) and of the dart (kedge/out37);
                 needs node with playwright and Chrome, stays offline. Do this after the drawings changed, then look
                 at fig02: its labels are placed by hand (LAUNCHER_LABELS).
    --filming    also build docs/report/FILMING_PLAN.pdf and its storyboard picture

Needs: reportlab, Pillow, matplotlib (all in kedge/requirements.txt),
Liberation Sans (Linux) or Arial (macOS). The PDF renderer is docs/build/make_guide.py build_pdf (the same plain
black look as the build guide).

Before the PDF is made, check_numbers() reads the main numbers of the text again out of their files and names every difference.

Inputs (repo files, read only)
    present dart v37:       kedge/out37/review/*.png, kedge/pack_v37/pictures, kedge/sim_righting/v37_check
    present launcher D59:   base/stages/*/img, base/out/d51/physics/d51_physics.json, base/out/d51/assembly.html
    old versions (stamped): kedge/out29..out36, render/out/table_a.png, kedge/pack_gs/renders
Outputs: docs/report/fig/*, docs/report/GrappStar_Report.pdf, docs/report/short/SHORT_REPORT.pdf.
A missing input skips that figure (the PDF then says the picture is missing); nothing else stops the build.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FIG = os.path.join(HERE, "fig")
MAXW = 1400          # wider pictures would be turned a quarter turn by build_pdf

FONT_DIRS = ["/usr/share/fonts/truetype/liberation", "/System/Library/Fonts/Supplemental", "/Library/Fonts"]


def p(*parts):
    return os.path.join(ROOT, *parts)


def font_file(bold=False):
    names = ["LiberationSans-Bold.ttf", "Arial Bold.ttf"] if bold else ["LiberationSans-Regular.ttf", "Arial.ttf"]
    for d in FONT_DIRS:
        for n in names:
            if os.path.exists(os.path.join(d, n)):
                return os.path.join(d, n)
    return None


def pil_font(size, bold=True):
    from PIL import ImageFont
    ff = font_file(bold)
    return ImageFont.truetype(ff, size) if ff else ImageFont.load_default()


# ---------------------------------------------------------------------------------------------- pictures
def flat(im):
    """RGB on white."""
    from PIL import Image
    if im.mode == "RGB":
        return im
    im = im.convert("RGBA")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    bg.paste(im, mask=im.split()[-1])
    return bg


def trim(im, pad=16, tol=14):
    """Cut the empty edge away (the colour of the top left corner counts as empty)."""
    from PIL import Image, ImageChops
    im = flat(im)
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > tol else 0)
    box = diff.getbbox()
    if not box:
        return im
    return im.crop((max(0, box[0] - pad), max(0, box[1] - pad),
                    min(im.width, box[2] + pad), min(im.height, box[3] + pad)))


def save_jpg(im, name, maxw=MAXW):
    from PIL import Image
    im = flat(im)
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    out = os.path.join(FIG, name)
    im.save(out, "JPEG", quality=86, optimize=True)
    return out


def copy_pic(src, name, crop=None, maxw=MAXW, cut=False):
    from PIL import Image
    if not os.path.exists(p(src)):
        print(f"skip {name}: {src} missing")
        return None
    im = Image.open(p(src))
    if crop:             # as parts of the width and height (0 to 1), or in pixels
        w, h = (im.width, im.height) if max(crop) <= 1 else (1, 1)
        im = im.crop(tuple(round(v) for v in (crop[0] * w, crop[1] * h, crop[2] * w, crop[3] * h)))
    return save_jpg(trim(im) if cut else im, name, maxw)


def copy_png(src, name):
    from PIL import Image
    if not os.path.exists(p(src)):
        print(f"skip {name}: {src} missing")
        return None
    im = Image.open(p(src)).convert("L")          # black and white, like the rest: the hollow marks still show our own designs
    out = os.path.join(FIG, name)
    im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS).save(out, optimize=True)
    return out


# The launcher as it stands in the present CAD, without the page's buttons. Local file, browser offline.
SHOOT_JS = r"""
const { chromium } = require(process.argv[2]);
(async () => {
  const b = await chromium.launch({ executablePath: process.argv[5], args: ['--use-gl=angle', '--use-angle=swiftshader',
    '--enable-webgl', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--no-sandbox'] });
  const c = await b.newContext({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 2, offline: true });
  const p = await c.newPage();
  await p.goto('file://' + process.argv[3]);
  await p.waitForFunction(() => window.READY, null, { timeout: 120000 });
  await p.addStyleTag({ content: '#card,#nav,#tip{display:none!important} body{background:#fff!important}' });
  await p.evaluate(() => { const V = ASM.viewer; ASM.go(ASM.steps.length - 1, true); V.setGround(false);
    V.renderer.setClearColor(0xffffff, 1); V.scene.background = null; V.scene.fog = null; });
  await p.waitForTimeout(3000);
  for (const [k, v] of [['1', [-52, 24, 0.8]], ['2', [150, 26, 0.95]]]) {
    await p.evaluate(v => { ASM.viewer.view(...v); ASM.viewer.render(); }, v);
    await p.waitForTimeout(800);
    await p.screenshot({ path: process.argv[4] + k + '.png' });
  }
  await b.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
"""


def shoot_launcher():
    from PIL import Image
    page = p("base/out/d51/assembly.html")
    pw = os.environ.get("PLAYWRIGHT", "/opt/node22/lib/node_modules/playwright")
    chrome = os.environ.get("CHROME", "/usr/bin/google-chrome")
    with tempfile.TemporaryDirectory() as tmp:
        js, png = os.path.join(tmp, "shoot.js"), os.path.join(tmp, "a")
        with open(js, "w") as f:
            f.write(SHOOT_JS)
        try:
            subprocess.run(["node", js, pw, page, png, chrome], check=True, timeout=300)
        except Exception as e:
            print(f"skip the new launcher pictures: {e}")
            return
        for k in "12":
            save_jpg(trim(Image.open(png + k + ".png"), pad=30), f"src_launcher_{k}.jpg", 2000)


DART_VIEWS = [["src_dart_1", 0, 0], ["src_dart_2", 95, 0], ["src_dart_3", 0, "D"]]      # name, leg angle, arms


def shoot_dart():
    """Three poses of the present dart with one camera, through the dart's own viewer (kedge/review37.js)."""
    from PIL import Image
    pw = os.environ.get("PLAYWRIGHT", "/opt/node22/lib/node_modules/playwright")
    views = [[n, leg, arm, [66, 0, 38], 430, 2.4, 0.28] for n, leg, arm in DART_VIEWS]
    with tempfile.TemporaryDirectory() as tmp:
        vj = os.path.join(tmp, "views.json")
        with open(vj, "w") as f:
            json.dump(views, f)
        try:
            subprocess.run(["node", p("kedge/review37.js"), p("kedge/out37"), vj, os.path.relpath(tmp, p("kedge/out37"))],
                           check=True, timeout=300, env={**os.environ, "NODE_PATH": os.path.dirname(pw)})
        except Exception as e:
            print(f"skip the new dart pictures: {e}")
            return
        for n, _, _ in DART_VIEWS:
            save_jpg(Image.open(os.path.join(tmp, n + ".png")), n + ".jpg")


def dart_steps():
    from PIL import Image, ImageDraw
    names = ["A  folded, as it flies", "B  the leg turns it upright", "C  drills down, anchored"]
    w, h, gap = 640, 590, 20
    sheet = Image.new("RGB", (3 * w + 2 * gap, h + 70), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (n, _, _) in enumerate(DART_VIEWS):
        src = os.path.join(FIG, n + ".jpg")
        if not os.path.exists(src):
            print(f"skip fig03_dart_steps.jpg: fig/{n}.jpg missing, run with --shoot")
            return None
        sheet.paste(Image.open(src).convert("RGB").crop((230, 60, 230 + w, 60 + h)), (k * (w + gap), 70))
        d.text((k * (w + gap) + 6, 10), names[k], fill=(0, 0, 0), font=pil_font(44))
    return save_jpg(sheet, "fig03_dart_steps.jpg", 1900)


# text, point on the machine, middle of the text; both as a part of the picture's width and height
WINCH_LABELS = [
    ("dart v37", (0.27, 0.18), (0.60, 0.05)),
    ("springs", (0.41, 0.22), (0.72, 0.14)),
    ("yoke", (0.43, 0.345), (0.72, 0.23)),
    ("line", (0.392, 0.41), (0.72, 0.32)),
    ("main gear", (0.65, 0.42), (0.92, 0.40)),
    ("wiper motor", (0.87, 0.56), (1.02, 0.49)),
    ("three\nequal gears", (0.80, 0.70), (1.04, 0.73)),
    ("winch gear", (0.845, 0.80), (1.04, 0.90)),
    ("collar", (0.71, 0.835), (0.90, 0.97)),
    ("drum", (0.667, 0.885), (0.68, 1.01)),
    ("electronics", (0.43, 0.83), (0.10, 0.93)),
    ("place for the\nhand crank", (0.26, 0.545), (0.02, 0.50)),
]
LAUNCHER_LABELS = [
    ("dart v37", (0.60, 0.13), (0.36, 0.05)),
    ("sled", (0.90, 0.10), (1.03, 0.22)),
    ("springs\n(1 to 3)", (0.62, 0.18), (0.30, 0.17)),
    ("yoke", (0.497, 0.315), (0.12, 0.23)),
    ("big gear", (0.71, 0.36), (0.93, 0.42)),
    ("bumpers", (0.55, 0.30), (0.96, 0.32)),
    ("line", (0.33, 0.35), (0.05, 0.32)),
    ("three\nequal gears", (0.14, 0.42), (-0.05, 0.42)),
    ("wiper motor", (0.09, 0.54), (-0.03, 0.62)),
    ("main gear", (0.45, 0.50), (0.93, 0.53)),
    ("side plates", (0.58, 0.68), (0.93, 0.66)),
    ("computer", (0.38, 0.86), (0.72, 0.93)),
]


def draw_labels(im, labels, box, size=34):
    """labels: (text, point, middle of the text), points as parts of the picture area box = (x, y, width, height)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    f = pil_font(size, bold=False)
    x0, y0, w, h = box
    for text, (ax, ay), (tx, ty) in labels:
        a, t = (x0 + ax * w, y0 + ay * h), (x0 + tx * w, y0 + ty * h)
        d.line([a, t], fill=(0, 0, 0), width=3)
        d.ellipse([a[0] - 7, a[1] - 7, a[0] + 7, a[1] + 7], fill=(0, 0, 0))
        bb = d.multiline_textbbox(t, text, font=f, anchor="mm", align="center", spacing=4)
        d.rectangle([bb[0] - 10, bb[1] - 8, bb[2] + 10, bb[3] + 8], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
        d.multiline_text(t, text, fill=(0, 0, 0), font=f, anchor="mm", align="center", spacing=4)


def labelled(src, name, labels, size=40):
    from PIL import Image
    if not os.path.exists(p(src)):
        print(f"skip {name}: {src} missing")
        return None
    im = flat(Image.open(p(src)))
    draw_labels(im, labels, (0, 0, im.width, im.height), size)
    return save_jpg(im, name)


def launcher_labels(src_name, labels, name, size=34):
    from PIL import Image
    src = os.path.join(FIG, src_name)
    if not os.path.exists(src):
        print(f"skip {name}: fig/{src_name} missing, run with --shoot")
        return None
    pic = Image.open(src).convert("RGB")
    pic = pic.resize((1400, round(pic.height * 1400 / pic.width)), Image.LANCZOS)
    mx, my = 190, 60
    im = Image.new("RGB", (pic.width + 2 * mx, pic.height + 2 * my), (255, 255, 255))
    im.paste(pic, (mx, my))
    draw_labels(im, labels, (mx, my, pic.width, pic.height), size)
    return save_jpg(im, name)


def old_darts():
    """Deployed side views of the OLD dart versions, same camera, two columns."""
    from PIL import Image, ImageDraw
    tiles = [("kedge/out29/img_deployed_side.png", "OLD v29: kick leg and a foot drill"),
             ("kedge/out31/img_deployed_side.png", "OLD v31: rounder body, same idea"),
             ("kedge/out32/img_deployed_side.png", "OLD v32: motors inside the drills"),
             ("kedge/out33/img_deployed_side.png", "OLD v33: pointed drills"),
             ("kedge/out34/img_deployed_side.png", "OLD v34: righting leg, tips forward"),
             ("kedge/out35/img_deployed_side.png", "OLD v35: tips turned back")]
    crop = (170, 250, 1330, 790)
    tw, th = crop[2] - crop[0], crop[3] - crop[1]
    sheet = Image.new("RGB", (2 * tw, 3 * th), (255, 255, 255))
    for i, (src, label) in enumerate(tiles):
        if not os.path.exists(p(src)):
            continue
        im = Image.open(p(src)).convert("RGB").crop(crop)
        ImageDraw.Draw(im).text((16, 10), label, fill=(0, 0, 0), font=pil_font(44))
        sheet.paste(im, ((i % 2) * tw, (i // 2) * th))
    d = ImageDraw.Draw(sheet)
    d.line([(tw, 0), (tw, sheet.height)], fill=(0, 0, 0), width=2)
    for r in (1, 2):
        d.line([(0, r * th), (sheet.width, r * th)], fill=(0, 0, 0), width=2)
    return save_jpg(sheet, "fig12_old_darts.jpg")


def old_pic(src, name, label, crop=None):
    """A picture of an old version with the word OLD burnt in."""
    from PIL import Image, ImageDraw
    if not os.path.exists(p(src)):
        print(f"skip {name}: {src} missing")
        return None
    im = flat(Image.open(p(src)))
    if crop:
        im = im.crop(crop)
    im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
    sheet = Image.new("RGB", (im.width, im.height + 66), (255, 255, 255))
    sheet.paste(im, (0, 66))
    ImageDraw.Draw(sheet).text((6, 8), label, fill=(0, 0, 0), font=pil_font(40))
    return save_jpg(sheet, name)


# ---------------------------------------------------------------------------------------------- charts
def mpl_setup():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    ff = font_file()
    if ff:
        font_manager.fontManager.addfont(ff)
        fb = font_file(True)
        if fb:
            font_manager.fontManager.addfont(fb)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=ff).get_name()
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "black", "axes.labelcolor": "black",
                         "xtick.color": "black", "ytick.color": "black", "text.color": "black",
                         "axes.linewidth": 0.8, "grid.color": "#cccccc", "grid.linewidth": 0.5,
                         "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.dpi": 180})
    return plt


def finish(plt, fig, name):
    fig.tight_layout()
    out = os.path.join(FIG, name)
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_range(plt):
    src = p("base/out/d51/physics/d51_physics.json")
    if not os.path.exists(src):
        print("skip fig09_range.png: d51_physics.json missing")
        return None
    d = json.load(open(src))
    mid, rail = d["pads_n"].index(d["pad_n"]), d["pitch_deg"]
    fig, ax = plt.subplots(figsize=(6.9, 3.4))
    for table, lab, dx in ((d["two_springs"]["table"], "2 springs", 0.2), (d["table"], "3 springs", -0.2)):
        x, y = [r["pitch_deg"] for r in table], [r["range_m"][mid] for r in table]
        ax.plot(x, y, "--", color="black", lw=1.4)
        ax.annotate(lab, (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center")
        r = min(table, key=lambda r: abs(r["pitch_deg"] - rail))
        lo, hi, at = min(r["range_m"]), max(r["range_m"]), r["range_m"][mid]
        ax.errorbar([rail + dx], [at], yerr=[[at - lo], [hi - at]], fmt="o", color="black", mfc="white", mew=1.6, ms=8,
                    lw=1.6, capsize=5)
        ax.annotate(f"{at:.1f} m", (rail + 0.2, at), xytext=(10, 7), textcoords="offset points")
    one = d["one_spring"]["at_34"]["range_m"]          # one spring was only worked out at the rail's own angle
    ax.plot([rail], [one], "o", color="black", mfc="white", mew=1.6, ms=8)
    ax.annotate(f"{one:.1f} m, 1 spring (only worked out at this angle)", (rail, one), xytext=(10, 7),
                textcoords="offset points")
    ax.text(rail, 0.15, "the rail stands at 34 degrees", ha="center", va="bottom", fontsize=9)
    ax.set_title("Throw distance, calculated. Nothing has been fired.", loc="left", fontsize=11, fontweight="bold")
    ax.text(x[0] - 0.4, 0.7, "upright bars: a weaker to a stronger brake on the drum (0.25 to 1.5 N)", fontsize=9)
    ax.set_xlabel("angle of the rail (degrees)")
    ax.set_ylabel("distance on level ground (m)")
    ax.set_ylim(0, 7.2)
    ax.set_xlim(x[0] - 0.7, x[-1] + 2.5)
    ax.set_xticks([round(v) for v in x])
    ax.grid(True, axis="y")
    return finish(plt, fig, "fig09_range.png")


def chart_righting(plt):
    src = p("kedge/sim_righting/v37_check/v37_righting_tow.json")
    if not os.path.exists(src):
        print("skip fig10_righting.png: v37_righting_tow.json missing")
        return None
    soils = json.load(open(src))["configs"]["F37_rigid_tie"]["soils"]
    fig, ax = plt.subplots(figsize=(6.9, 3.3))
    for key, m, fc, lab in (("loam", "o", "white", "loam, 80 random landings"),
                            ("sand", "^", "black", "sand, 20 random landings")):
        rows = soils[key]["per_run"]
        ax.plot([r[2] for r in rows], [r[5] for r in rows], m, color="black", mfc=fc, ms=6, mew=1.1, label=lab, ls="none")
    ax.set_xlabel("roll angle at landing (degrees; 0 = belly down, 180 = on its back)")
    ax.set_ylabel("time until upright (s)")
    ax.set_xlim(-185, 185)
    ax.set_xticks([-180, -120, -60, 0, 60, 120, 180])
    ax.set_ylim(0, 21)
    ax.grid(True, axis="y")
    ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=2)
    return finish(plt, fig, "fig10_righting.png")


def chart_soil(plt):
    """What the pull test should show, ground by ground. Numbers: kedge/soil/SOIL_CHECK.md, section 1. The hollow marks are the older numbers that
    the simulation was given as an input; the triangle is a measurement by others [R1]."""
    rows = [("settled, moist\ngarden soil", 20, 38, 60, 49), ("freshly dug\ngarden bed", 10, 17, 28, None), ("damp sand", 8, 14, 25, None), ("dry sand", 3, 6, 14, 17)]
    fig, ax = plt.subplots(figsize=(6.9, 3.1))
    for k, (name, lo, best, hi, old) in enumerate(rows):
        y = -k
        ax.plot([lo, hi], [y, y], color="0.72", lw=9, solid_capstyle="butt", zorder=2)
        ax.plot([best], [y], "o", color="black", ms=9, zorder=4)
        ax.annotate(f"{best} N", (best, y), xytext=(4 if k == 0 else 0, 9), textcoords="offset points", ha="right" if k == 0 else "center", fontsize=10)
        if old:
            ax.plot([old], [y], "s", color="black", mfc="white", mew=1.5, ms=7.5, zorder=3)
    ax.plot([75], [-3], "^", color="black", ms=9, zorder=4)
    ax.annotate("75 N, measured by others,\na plough of the same mass", (75, -3), xytext=(-2, 10), textcoords="offset points", ha="right", fontsize=9)
    ax.axvline(40, color="black", lw=0.9, ls="--", zorder=1)
    ax.text(40.8, 0.62, "normal pull limit of the program, 40 N", fontsize=9, va="center")
    h = [plt.Line2D([], [], color="0.72", lw=9, solid_capstyle="butt"), plt.Line2D([], [], color="black", marker="o", ls="none", ms=8), plt.Line2D([], [], color="black", marker="s", mfc="white", mew=1.5, ls="none", ms=7)]
    ax.legend(h, ["likely range, calculated", "best estimate", "older number, an input"], frameon=False, fontsize=9, loc="center right", bbox_to_anchor=(1.0, 0.56))
    ax.set_yticks([0, -1, -2, -3])
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlabel("sideways pull at which the dart starts to move (N; 10 N is about 1 kg on a luggage scale)")
    ax.set_xlim(0, 80)
    ax.set_ylim(-3.55, 0.9)
    ax.grid(True, axis="x")
    ax.tick_params(axis="y", length=0)
    return finish(plt, fig, "fig11_soil.png")


def chart_ground(plt):
    """Share of simulated landings that ended upright and drilled in, dart program 4.7 against 4.8. Read out of the tables of the ground check."""
    t = open(p("kedge/sim_righting/ground_check/REPORT.md"), encoding="utf-8").read()
    rows = [("level and 5 degrees", "smooth, up to 5 degrees"), ("7 and 8 degrees", "smooth, 7 and 8 degrees"), ("10, 12 and 15 degrees", "smooth, 10 to 15 degrees"), ("20 degrees", "smooth, 20 degrees"),
            ("25 degrees", "smooth, 25 degrees"), ("bumps 20 mm (dug bed)", "bumps of 20 mm"), ("bumps 40 mm (clods)", "clods of 40 mm"), ("furrows 40 to 100 mm deep", "furrows, 40 to 100 mm")]
    fig, ax = plt.subplots(figsize=(6.9, 3.2))
    for k, (key, name) in enumerate(rows):
        a, n, b, m = map(int, re.search(r"^\| " + re.escape(key) + r" \| (\d+) of (\d+)[^|]*\| (\d+) of (\d+)", t, re.M).groups())
        x, y = 100 * a / n, 100 * b / m
        ax.plot([x, y], [-k, -k], color="0.72", lw=2, zorder=1)
        ax.plot([x], [-k], "o", color="black", mfc="white", mew=1.4, ms=7, zorder=3)
        ax.plot([y], [-k], "o", color="black", ms=7, zorder=4)
        ax.text(104, -k, f"{a} of {n}", va="center", fontsize=8.5)
        ax.text(122, -k, f"{b} of {m}", va="center", fontsize=8.5)
    ax.text(104, 0.75, "4.7", fontsize=9, fontweight="bold")
    ax.text(122, 0.75, "4.8", fontsize=9, fontweight="bold")
    h = [plt.Line2D([], [], color="black", marker="o", mfc=c, mew=1.4, ls="none", ms=7) for c in ("white", "black")]
    ax.legend(h, ["dart program 4.7", "dart program 4.8"], frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0, 0.9))
    ax.set_yticks([-k for k in range(len(rows))])
    ax.set_yticklabels([r[1] for r in rows])
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlim(0, 140)
    ax.set_ylim(-len(rows) + 0.4, 1.2)
    ax.spines["bottom"].set_bounds(0, 100)
    ax.set_xlabel("simulated landings that worked (%)", x=100 / 280)
    ax.tick_params(axis="y", length=0)
    return finish(plt, fig, "fig16_ground.png")


R37 = "kedge/out37/review/"


def chart_pulls():
    """our guesses beside pulls that others measured, from docs/report/is_it_normal; our own middle pulls appear by themselves when they are kept there"""
    sys.path.insert(0, p("docs/report/is_it_normal"))
    import picture
    kept = p("docs/report/predictions/my_pulls.csv")
    own, fake = picture.mine(kept) if os.path.exists(kept) else ({}, False)
    picture.draw(own, fake, os.path.join(FIG, "fig18_pulls.png"), rows=1, report=True)
    return os.path.join(FIG, "fig18_pulls.png")   # a full path, so that the "wrote" line names the right place


def build_figures():
    os.makedirs(FIG, exist_ok=True)
    made = [launcher_labels("src_launcher_1.jpg", LAUNCHER_LABELS, "fig02_launcher.jpg", 40),
            launcher_labels("src_launcher_2.jpg", WINCH_LABELS, "fig07_launcher_rear.jpg", 46),
            dart_steps(),
            copy_pic(R37 + "r07_exploded.png", "fig04_dart_exploded.jpg", cut=True),
            labelled(R37 + "r15_horn_stop_section_y16.png", "fig05b_stop.jpg",
                     [("finger on the arm", (0.53, 0.60), (0.40, 0.90)), ("step in the frame", (0.60, 0.62), (0.80, 0.52)),
                      ("axle", (0.43, 0.32), (0.66, 0.10)), ("drill", (0.09, 0.80), (0.12, 0.42))]),
            labelled(R37 + "c24_tie_tunnel_section_z.png", "fig05c_tie.jpg",
                     [("line", (0.66, 0.36), (0.84, 0.14)), ("printed post", (0.60, 0.52), (0.84, 0.80)),
                      ("knot", (0.82, 0.44), (0.92, 0.58))]),
            copy_pic("base/stages/2_motor/img/section.jpg", "fig06_motor.jpg", crop=(0.27, 0, 1, 1)),
            copy_pic("base/stages/3_winch_by_hand/img/explode.jpg", "fig08_winch.jpg"),
            old_darts(),
            old_pic("kedge/pack_gs/renders/01_overview.png", "fig13a_old_station.jpg", "OLD: overnight station, 3 Nov 2026"),
            old_pic("render/out/table_a.png", "fig13b_old_d50.jpg", "OLD: launcher D50"),
            copy_pic("base/stages/4_launcher/img/bar.jpg", "fig14_bar.jpg")]
    plt = mpl_setup()
    made += [chart_range(plt), chart_righting(plt), chart_soil(plt), chart_ground(plt)]
    made.append(copy_png("docs/report/paper/anchors.png", "fig15_anchors.png"))
    made.append(copy_png("docs/next_version/system_sum/map/map_report.png", "fig17_map.png"))
    made.append(chart_pulls())
    if "--filming" in sys.argv:
        made.append(copy_pic("render/out/shots_sheet.png", "fig10_storyboard.jpg", crop=(0, 0, 1920, 540)))
    for m in made:
        if m:
            print(f"wrote {os.path.relpath(m, ROOT)}")


# ---------------------------------------------------------------------------------------------- PDFs
def load_guide():
    spec = importlib.util.spec_from_file_location("make_guide", p("docs/build/make_guide.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def md_to_pdf(guide, md_name, pdf_name, title):
    with open(os.path.join(HERE, md_name), encoding="utf-8") as f:
        md = f.read()
    bad = [n for n, line in enumerate(md.splitlines(), 1) if "\u2014" in line]
    if bad:
        print(f"ERROR: em dash in {md_name} lines {bad[:10]}")
        return False
    # image paths in the Markdown are relative to docs/report (so they show on GitHub); build_pdf wants repo paths
    rel = os.path.relpath(HERE, ROOT)
    md = re.sub(r"!\[([^\]]*)\]\((?!http)([^)]+)\)",
                lambda m: f"![{m.group(1)}]({os.path.normpath(os.path.join(rel, m.group(2)))})", md)
    md = guide.clean(md)
    out = os.path.join(HERE, pdf_name)
    guide.build_pdf(md, out=out, doc_title=title)
    print(f"wrote {os.path.relpath(out, ROOT)}")
    return True


def check_numbers():
    """Every main number of the text is read again out of the file it comes from. A difference stops the build."""
    J = lambda f: json.load(open(p(f)))
    T = lambda f: open(p(f), encoding="utf-8").read()
    def g(f, pattern):
        m = re.search(pattern, T(f), re.S)
        if not m:
            raise SystemExit(f"check_numbers: {f} has no text like {pattern!r} any more")
        return m.group(1) if m.lastindex == 1 else m.groups()
    d, G, SOIL, SUM2 = J("base/out/d51/physics/d51_physics.json"), "kedge/sim_righting/ground_check/REPORT.md", "kedge/soil/SOIL_CHECK.md", "docs/review/second_sums.md"
    a = [d["one_spring"]["at_34"], d["two_springs"]["at_34"], d["at_34"]]
    v, x, tt = ([f"{r[k]:.{n}f}" for r in a] for k, n in (("v_muzzle", 1), ("range_m", 1), ("t_flight_s", 2)))
    pad = [f"{r:.1f}" for r in (a[2]["range_by_pad"]["0.25"], a[2]["range_by_pad"]["1.5"])]
    h, reel = a[2]["hand_check"], d["reel"]
    loam, sand = (g(SOIL, rf"\| {k} \| \*\*(\d+) N\*\* \| (\d+) to (\d+) N") for k in ("Settled moist loam", "Dry sand"))
    need = lambda m, row: re.search(rf"^\| \*?\*?{row}.*?$", T("docs/next_version/which_ground/WHICH_GROUND.md"), re.M).group(0).split("|")[m].replace("*", "").strip()
    ok48 = [g(G, rf"\| {re.escape(k)} \| \d+ of \d+[^|]*\| (\d+) of (\d+)") for k in ("level and 5 degrees", "7 and 8 degrees", "10, 12 and 15 degrees")]
    good, all_ = (sum(int(r[i]) for r in ok48) for i in (0, 1))
    slope = g(G, r"\| 10, 12 and 15 degrees \| (\d+) of (\d+)")
    bump, furrow = (g(G, rf"\| {re.escape(k)} \| \d+ of \d+[^|]*\| (\d+) of (\d+)") for k in ("bumps 20 mm (dug bed)", "furrows 40 to 100 mm deep"))
    false_up = g(G, r"\| rough ground \| (\d+) of \d+ \| \*\*(\d+) of (\d+)")
    F = "docs/next_version/light_launcher/round2/ROUND2.md"
    keel = sorted(int(float(q)) for q in g("docs/next_version/one_scoop/NOSE.md", r"\*\*Keel 1\.5 x thicker\*\* \|[^|]*\|[^|]*\| (\d+) N[^|]*\| (\d+) N"))
    m10, m9 = (J(f"kedge/out3{k}/mass_props.json")["totals"]["folded"]["mass_g"] for k in (9, 7))
    m10, m9 = int(m10 + .5), int(m9 + .5)   # half a gram rounds up, as in the papers
    CAS = "docs/next_version/who_gets_stuck/CASES.md"
    sys.path.insert(0, p("docs/report/is_it_normal"))
    import outliers, picture
    others = picture.others()
    allp = sum(1 for _ in open(p("docs/report/is_it_normal/pulls_of_others.csv"), encoding="utf-8")) - 1
    o = {n: (a_, b_) for n, a_, b_ in outliers.table()}
    ways = g("docs/next_version/which_way/README.md", r"most likely none: (\d+) of 100 imagined places\. A scoop comes next with (\d+), but if it holds 30 % less than we think only (\d+) of them are left\. The small screw has (\d+)")
    RIBS, HOLD = "docs/next_version/wheels_first/RIBS.md", "docs/next_version/drill_bite/hold_there/HOLD_THERE.md"
    plates = [r for v_ in J("base/print_sets/sets.json").values() if isinstance(v_, list) for r in v_ if isinstance(r, dict) and "time_h" in r]
    new = [f"We read {allp} pulls of small things out of 12 open sources", f"{len(others)} of them, from {len({r['who'] for r in others})} sources",
           "falls from %.1f to %.1f kg in damp sand and from %.1f to %.1f kg in lawn" % (*(o[k][0] for k in ("as in our guess", "stickiness gone")), *(o[k][1] for k in ("as in our guess", "stickiness gone"))),
           f"In {ways[0]} of 100 imagined places no machine of ours is worth building, in {ways[1]} it is the scoop", f"and in {ways[3]} the screw [S51]", f"only {ways[2]} of its {ways[1]} are left",
           "a smooth wheel lost %s %% of its way, with 6 low ribs %s %%, with 24 ribs %s %%" % g(RIBS, r"a smooth wheel slipped (\d+) %, with 6 low ribs (\d+) %, with 12 \d+ %, with 24 (\d+) %"), "to about %s (%s to %s)" % g(RIBS, r"from 53 to about (\d+) of 100 crossings with help\. How sure\? \d+ is the middle, the range is \*\*(\d+) to (\d+)"),
           "it slides in %s of 100 dry sands with an edge of 0.5 mm" % g("docs/next_version/which_way/DOES_IT_DIG_IN.md", r"As printed, edge 0\.5 mm \| (\d+) "), "in %s with the new one of 0.32 mm" % g("docs/next_version/which_way/DOES_IT_DIG_IN.md", r"Edge 0\.32 mm, new print file\*\* \| \*\*(\d+)\*\*"),
           "in time in %s cases when the wheel speed was known, and in %s with the webcam alone" % g("jetson_smart/REAL_SLIP.md", r"Warned in time, wheel speed known \| [^|]*\| 1, \*\*(\d of \d)\*\* \|\n\| Warned in time, webcam alone \| [^|]*\| 0, \*\*(\d of \d)"),
           "the middle hold is only %s and %s N" % g(HOLD, r"Settled soil \|.*?\*\*(\d+) \(2 to 26\) / (\d+) \("), f"| about {sum(r['time_h'] for r in plates):.0f} h |", f"| about {sum(r['grams'] for r in plates) / 1000:.1f} kg |",
           "12 rounds, 36 pulls" if "36 pulls on two mornings" in T("docs/next_version/anchor_tests/GARDEN_PULL_TEST.md") else "?", "Our rope test will pull 80 N, not 150" if "Rope test 80 N instead of 150 N" in T("docs/test_runs/2026-12-24_dart_round11.md") else "?"]
    say = new + [f"| How far does it fly? | {x[0]}, {x[1]} and {x[2]} m with 1, 2 and 3 springs |", *(f"| {k + 1} | {v[k]} m/s | {x[k]} m | {tt[k]} s |" for k in range(3)), f"falls from {pad[0]} to {pad[1]} m",
           f"three give {h['spring_j']:.1f} J", f"moves {h['moving_g']:.0f} g", f"= {h['v_mps']} m/s. The full model gives {a[2]['v_muzzle']:.2f}", f"flies {h['range_no_drag_m']:.1f} m in {(h['v_mps'] * 0.5592 + (( h['v_mps'] * 0.5592) ** 2 + 2 * 9.81 * 0.47) ** 0.5) / 9.81:.2f} s", f"pulls at the line with {d['spin_up']['drag_n']} N",
           f"the dart carries {d['dart_kg'] * a[2]['v_muzzle'] ** 2 / 2:.1f} J", f"gives {reel['k_n_per_a_full']:.1f} N for each ampere above 1.5 A, 50 N at {reel['tow_50n']['full']['current_a']:.1f} A", f"about {round(d['stop']['peak_force_n'], -2):.0f} N, perhaps more than {round(d['stop']['stiffest_tpu']['peak_n'], -2):.0f}",
           f"after {'1409 or 1410' if good in (1409, 1410) else good} of {all_} simulated landings", f"{bump[0]} of {bump[1]} on bumps of 20 mm and {furrow[0]} of {furrow[1]} in furrows", f"only {slope[0]} of {slope[1]}, with program 4.7", f"{false_up[1]} of {false_up[2]} landings on rough ground, before {false_up[0]}",
           f"about {loam[0]} N, {loam[1]} to {loam[2]} N is likely", f"about {sand[0]} N, {sand[1]} to {sand[2]} N is likely", f"**{loam[0]} N and {sand[0]} N**, with wide ranges",
           f"| wheels locked | {need(3, 'Loose sand, dug in')} | {need(4, 'Loose sand, dug in')} |", f"| wheels turning slowly | {need(3, 'Same, wheels TURNING')} | {need(4, 'Same, wheels TURNING')} |",
           f"two sums for the small one give {keel[0]} and {keel[1]} N", "throws a scoop of 104 g for %s m" % g(F, r"Lands, line on[^|]*\| \*\*(\d\.\d) m"), "a rover of 2, 3 or 5 kg on the level only if turning wheels need less than %s, %s or %s of the weight" % g("docs/next_version/SYSTEM_SUM.md", r"light, short throw 2\.1 m \| (0\.\d+) \| (0\.\d+) \| (0\.\d+) \|"),
           "we expect %s for free wheels and %s for locked ones" % g("docs/next_version/wheel_test/WHEEL_TEST.md", r"Blocked \| (\d\.\d) .*?Turning freely \| (\d\.\d) ")[::-1], f"| {m10 + 1e-6:.0f} g (round 11); {m9:.0f} g for the version",
           f"and **only {g(CAS, r'. loose soil . (\d+) .')} in loose soil**", f"But {g(CAS, r'hard things: [^|]*. (\d+) .')} were caught on hard things", f"{g(CAS, r'mud or soft wet soil . (\d+) .')} were in mud",
           "| Rover program | more than 700 tests, all pass |", f"logic checks | {g('firmware/base/REPORT.md', r'(\d+ of \d+), the same with a lighter')} |", "| Dart program 4.8 | more than 400 checks, all pass |",
           f"gave {g(SUM2, r'Settled soil . (\d+) N')} N instead of {loam[0]}"]
    md = open(os.path.join(HERE, "GrappStar_Report.md"), encoding="utf-8").read()
    bad = [q for q in say if q not in md]
    for q in bad:
        print(f"ERROR: the files now say this, the report does not: {q}")
    print(f"numbers: {len(say) - len(bad)} of {len(say)} sentences agree with the files")
    return not bad


def main():
    if "--shoot" in sys.argv:
        shoot_launcher()
        shoot_dart()
    if "--pdf-only" not in sys.argv:
        build_figures()
    guide = load_guide()
    ok = check_numbers()
    ok &= md_to_pdf(guide, "GrappStar_Report.md", "GrappStar_Report.pdf", "GrappStar engineering report")
    sys.path.insert(0, os.path.join(HERE, "short"))
    import make_short                                   # the four pages for a reader who has never seen a robot
    ok &= make_short.build(draw="--pdf-only" not in sys.argv)
    sys.path.insert(0, os.path.join(HERE, "paper"))
    import check_paper                                  # the same check for the two small papers and the poster text
    ok &= check_paper.check()
    if "--filming" in sys.argv:
        ok &= md_to_pdf(guide, "FILMING_PLAN.md", "FILMING_PLAN.pdf", "GrappStar filming plan")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
