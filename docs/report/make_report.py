#!/usr/bin/env python3
"""Build the GrappStar project report figures and PDFs.

Run from the repo folder:  kedge/.venv/bin/python docs/report/make_report.py
Needs: reportlab, Pillow, matplotlib (all in kedge/requirements.txt), graphviz `dot` for the system diagram,
Liberation Sans (Linux) or Arial (macOS). The PDF renderer is docs/build/make_guide.py build_pdf (same plain black
Arial look as the build guide).

Inputs (repo files, read only): render/out, kedge/out29..out35, kedge/out35/review, kedge/reports/fig,
kedge/pack_gs/renders, kedge/phys35/flight35.json, kedge/sim_righting/v35_check/v35_righting_tow.json,
base/out/ballistics.json.
Outputs: docs/report/fig/*, docs/report/GrappStar_Report.pdf, docs/report/FILMING_PLAN.pdf.
A missing input skips that figure (the PDF then says the picture is missing); nothing else stops the build.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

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


# ---------------------------------------------------------------------------------------------- pictures
def save_jpg(im, name, maxw=MAXW):
    from PIL import Image
    if im.mode != "RGB":
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1] if im.mode in ("RGBA", "LA") else None)
        im = bg
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    out = os.path.join(FIG, name)
    im.save(out, "JPEG", quality=86, optimize=True)
    return out


def copy_pic(src, name, crop=None, maxw=MAXW):
    from PIL import Image
    if not os.path.exists(p(src)):
        print(f"skip {name}: {src} missing")
        return None
    im = Image.open(p(src))
    if crop:
        im = im.crop(crop)
    return save_jpg(im, name, maxw)


def dart_montage():
    """Deployed side views of the dart versions, same camera, two columns."""
    from PIL import Image, ImageDraw, ImageFont
    tiles = [("kedge/out29/img_deployed_side.png", "v29 (2 Nov): kick leg and foot auger, radial pods"),
             ("kedge/out31/img_deployed_side.png", "v31: packaging round, radial augers"),
             ("kedge/out32/img_deployed_side.png", "v32c (7 Nov): drill motors inside the augers, tail boom"),
             ("kedge/out33/img_deployed_side.png", "v33 (7 Nov): tapered gimlet drills"),
             ("kedge/out34/img_deployed_side.png", "v34 (9 Nov): righting leg, pods at the tail"),
             ("kedge/out35/img_deployed_side.png", "v35 (11 Nov): pods hinge forward, tips rake back")]
    crop = (170, 250, 1330, 790)
    tw, th = crop[2] - crop[0], crop[3] - crop[1]
    sheet = Image.new("RGB", (2 * tw, 3 * th), (255, 255, 255))
    ff = font_file(True)
    font = ImageFont.truetype(ff, 34) if ff else ImageFont.load_default()
    for i, (src, label) in enumerate(tiles):
        if not os.path.exists(p(src)):
            continue
        im = Image.open(p(src)).convert("RGB").crop(crop)
        d = ImageDraw.Draw(im)
        d.text((16, 10), label, fill=(0, 0, 0), font=font)
        sheet.paste(im, ((i % 2) * tw, (i // 2) * th))
    d = ImageDraw.Draw(sheet)
    for c in range(1, 2):
        d.line([(c * tw, 0), (c * tw, sheet.height)], fill=(0, 0, 0), width=2)
    for r in range(1, 3):
        d.line([(0, r * th), (sheet.width, r * th)], fill=(0, 0, 0), width=2)
    return save_jpg(sheet, "fig03_dart_evolution.jpg")


def system_diagram():
    """D51 system block diagram (graphviz, black on white)."""
    dot = r'''
digraph G {
  graph [rankdir=TB, fontname="Liberation Sans", fontsize=13, nodesep=0.3, ranksep=0.35, bgcolor="white", pad=0.2];
  node  [shape=box, fontname="Liberation Sans", fontsize=11, color=black, fontcolor=black, penwidth=1.0, margin="0.10,0.05"];
  edge  [fontname="Liberation Sans", fontsize=9, color=black, fontcolor=black, arrowsize=0.6];

  subgraph cluster_rover {
    label="Rover and D51 base station"; color=black; style=solid;
    lipo   [label="3S LiPo 5200 mAh\nfused 20 A / 10 A"];
    jetson [label="Jetson Orin Nano Super\nmission, vision, operator page"];
    kiyo   [label="Kiyo X camera\n(targeting)"];
    rx     [label="RC832 5.8 GHz receiver\n+ USB capture"];
    esp    [label="ESP32-S3 DevKitC\nbase firmware"];
    bts    [label="BTS7960 driver\n(current sense = tension)"];
    sw     [label="SW_HOME, SW_SEATED,\nSW_INDEX contacts"];
    wiper  [label="12 V wiper motor\n(self-locking worm)"];
    shear  [label="coupler with\n5 N m shear pin"];
    sprag1 [label="sprag #1 (forward only)\n26T drive gear"];
    big    [label="40T big gear\nbackstop sprag #2"];
    rack   [label="rack and carriage\n2 springs, 12.1 J"];
    rail   [label="rail fixed at 34 deg\npusher, muzzle roller"];
    reel   [label="spincast reel\nrotor 1.47 x wiper\n20 m Dyneema"];
    pul    [label="turn, bottom and\ntop pulleys"];
  }

  subgraph cluster_dart {
    label="KEDGE v35 dart (249.6 g)"; labelloc=b; color=black; style=solid;
    xiao  [label="XIAO ESP32S3\ndart firmware v4.3, WiFi AP"];
    sens  [label="BNO085 IMU\nINA219 current"];
    drv   [label="2 x DRV8833"];
    dep   [label="deploy N20 worm\n(both pods)"];
    drl   [label="2 drill motors\ncounter-rotating"];
    leg   [label="righting leg\nN20 worm"];
    cam   [label="Caddx Ant camera\nZeus VTX 25 mW"];
    batt  [label="2S 18350 + BMS"];
  }

  lipo -> bts; lipo -> jetson;
  jetson -> esp [label="USB serial\n(contract C1)", dir=both];
  kiyo -> jetson; rx -> jetson;
  esp -> bts; sw -> esp;
  bts -> wiper;
  wiper -> shear;
  shear -> sprag1 [label="forward:\ncock, fire"];
  sprag1 -> big -> rack -> rail;
  shear -> reel [label="50T/34T\nboth ways"];
  reel -> pul -> rail [label="line"];
  rail -> xiao [label="tether (no wires)", style=dashed];
  jetson -> xiao [label="2.4 GHz WiFi\n(contract C2)", dir=both, style=dashed];
  cam -> rx [label="5.8 GHz analog video", style=dashed];
  batt -> xiao; xiao -> drv; sens -> xiao;
  drv -> dep; drv -> drl; drv -> leg;
}
'''
    out = os.path.join(FIG, "fig01_system.png")
    try:
        subprocess.run(["dot", "-Tpng", "-Gdpi=130", "-o", out], input=dot.encode(), check=True)
    except Exception as e:     # graphviz missing: keep the old picture if there is one
        print(f"skip fig01_system.png: {e}")
        return None
    from PIL import Image
    im = Image.open(out)
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
        im.save(out)
    return out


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
                         "axes.linewidth": 0.8, "grid.color": "#bbbbbb", "grid.linewidth": 0.5,
                         "savefig.dpi": 150})
    return plt


def chart_range(plt):
    src = p("base/out/ballistics.json")
    if not os.path.exists(src):
        print("skip fig07_range.png: ballistics.json missing")
        return None
    d = json.load(open(src))
    pitch = [r["pitch_deg"] for r in d["table"]]
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    styles = ["-", "--", ":"]
    for j, drag in enumerate(d["drag_n"]):
        rng = [r["range_m"][j] for r in d["table"]]
        ax.plot(pitch, rng, styles[j], color="black", lw=1.6)
        ax.annotate(f"D50 table, {drag} N payout drag", (pitch[-1], rng[-1]), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=8.5)
    ax.axvline(34, color="black", lw=0.8, ls="-.")
    ax.text(34.4, 2.32, "D51 fixed rail 34 deg", fontsize=8.5, rotation=90, va="bottom")
    # D51 spec numbers (base/spec/D51.md section 3): v35 dart, 7.14 m/s, spincast end-pull peel
    pts = [(34, 3.52, "s", "D51, 0.8 N peel: 3.52 m"), (34, 4.12, "^", "D51, 0.5 N peel: 4.12 m"),
           (34, 4.5, "o", "D51, 0.3 N peel: about 4.5 m")]
    for x, y, m, lab in pts:
        ax.plot([x], [y], m, color="black", mfc="white", ms=7, mew=1.3, ls="none", label=lab)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5, title="D51 at 34 deg, spincast peel force",
              title_fontsize=8.5)
    ax.set_xlabel("rail pitch (deg)")
    ax.set_ylabel("range from the pivot ground point (m)")
    ax.set_xlim(4, 64)
    ax.set_xticks([6, 10, 20, 30, 34, 40, 47])
    ax.set_ylim(2.2, 5.0)
    ax.grid(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    out = os.path.join(FIG, "fig07_range.png")
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_flight(plt):
    src = p("kedge/phys35/flight35.json")
    if not os.path.exists(src):
        print("skip fig08_flight.png: flight35.json missing")
        return None
    d = json.load(open(src))
    el = d["elevations"]
    cases = [("v35 putty, bought x1.0 | tail tie x 152 z -2.4", "-", "o", "v35 with the tether (tail tie)"),
             ("v34 putty, bought x1.0 | tail tie x 152 z -2.4", "--", "s", "v34 with the tether"),
             ("v35 putty, bought x1.0 | no tether", ":", "^", "v35 without a tether")]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for key, ls, m, lab in cases:
        c = d["cases"][key]
        y = [c[f"rail {e} deg, tip-off 0.4 rad/s nose up"]["aoa_max_deg"] for e in el]
        ax.plot(el, y, ls, marker=m, color="black", mfc="white", ms=6, lw=1.4)
        ax.annotate(lab, (el[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5)
    ax.axhline(45, color="black", lw=0.8, ls="-.")
    ax.text(27, 38, "45 deg: above this the dart is no longer flying nose first", fontsize=8.5)
    ax.set_xlabel("rail pitch (deg)")
    ax.set_ylabel("peak angle of attack in flight (deg)")
    ax.set_xlim(4, 66)
    ax.set_xticks(el)
    ax.set_ylim(0, 140)
    ax.grid(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    out = os.path.join(FIG, "fig08_flight.png")
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_righting(plt):
    src = p("kedge/sim_righting/v35_check/v35_righting_tow.json")
    if not os.path.exists(src):
        print("skip fig09_righting.png: v35_righting_tow.json missing")
        return None
    d = json.load(open(src))
    soils = d["configs"]["F_rigid_tie"]["soils"]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    for key, m, lab in (("loam", "o", "loam, 80 random landings"), ("sand", "x", "sand, 20 random landings")):
        rows = soils[key]["per_run"]
        ax.plot([r[2] for r in rows], [r[5] for r in rows], m, color="black", mfc="white", ms=6, mew=1.1,
                label=lab, ls="none")
    ax.set_xlabel("roll at landing (deg; 0 = belly down, 180 = on its back)")
    ax.set_ylabel("time to right itself (s)")
    ax.set_xlim(-185, 185)
    ax.set_xticks([-180, -120, -60, 0, 60, 120, 180])
    ax.set_ylim(0, 20)
    ax.grid(True)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    out = os.path.join(FIG, "fig09_righting.png")
    fig.savefig(out)
    plt.close(fig)
    return out


def build_figures():
    os.makedirs(FIG, exist_ok=True)
    made = [system_diagram(),
            copy_pic("render/out/table_a.png", "fig02_render_base.jpg"),
            dart_montage(),
            copy_pic("kedge/out35/review/03_deployed_34_front.png", "fig04_dart_v35.jpg"),
            copy_pic("kedge/reports/fig/sim_tow_front_layout.png", "fig05_tow_sim.jpg"),
            copy_pic("kedge/pack_gs/renders/01_overview.png", "fig06_gs_overnight.jpg"),
            copy_pic("render/out/shots_sheet.png", "fig10_storyboard.jpg", crop=(0, 0, 1920, 540)),
            copy_pic("kedge/out35/audit_sheet.png", "fig11_audit_v35.jpg"),
            copy_pic("render/out/table_dart.png", "fig12_dart_on_rail.jpg")]
    plt = mpl_setup()
    made += [chart_range(plt), chart_flight(plt), chart_righting(plt)]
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


def main():
    if "--pdf-only" not in sys.argv:
        build_figures()
    guide = load_guide()
    ok = md_to_pdf(guide, "GrappStar_Report.md", "GrappStar_Report.pdf", "GrappStar project report (draft)")
    ok &= md_to_pdf(guide, "FILMING_PLAN.md", "FILMING_PLAN.pdf", "GrappStar filming plan")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
