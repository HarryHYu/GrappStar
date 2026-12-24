"""Energy and energy per area of what hits first. python thrown_points.py   CALCULATED.  python thrown_points.py --pdf  builds THROWN_POINTS.pdf from its .md (needs markdown and Chromium). Areas of points are GUESSED (contact in the first moment), the nose is measured in the drawing."""
TOY, SKIN = .25, 33.                    # J/cm2: toy limit 2500 J/m2 [TIA letter quoting ASTM F963-16]; skin, lowest region mean, rubber rounds [skin study]
ROWS = [("Today's dart, soft nose first", .255, 7.2, 4.2), ("Today's dart, one drill point first", .255, 7.2, .01), ("Fork, both points first", .133, 8.0, .02), ("Scoop, tip as printed (area: team C)", .121, 7.0, .02), ("Scoop, tip filed sharp (area: team C)", .121, 7.0, .008), ("Printed spike, wedge edge 1 x 10 mm", .255, 7.2, .10), ("The same, flat 40 mm soft cap", .255, 7.2, 12.6)]
def row(m, v, a): e = .5 * m * v * v; return e, e / a
def pdf():
    import markdown, os, subprocess, tempfile
    h = os.path.splitext(os.path.join(os.path.dirname(os.path.abspath(__file__)), "THROWN_POINTS.md"))[0]
    css = "@page{size:A4;margin:9mm 12mm}body{font:8.6pt/1.17 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:16pt;margin:0 0 3pt}h2{font-size:11.5pt;margin:6pt 0 2pt}p{margin:3pt 0}ul,ol{margin:1pt 0;padding-left:15pt}li{margin:1pt 0}table{border-collapse:collapse;width:100%;font-size:8.2pt;margin:2pt 0}td,th{border:.6pt solid #888;padding:1pt 4pt;text-align:left;vertical-align:top}th{background:#eee}"
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f: f.write("<!DOCTYPE html><meta charset=utf-8><style>" + css + "</style>" + markdown.markdown(open(h + ".md", encoding="utf-8").read(), extensions=["tables"]))
    subprocess.run([os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"), "--headless", "--no-sandbox", "--no-pdf-header-footer", "--print-to-pdf=" + h + ".pdf", f.name], check=True, stderr=subprocess.DEVNULL, timeout=60); os.unlink(f.name)
if __name__ == "__main__":
    import sys
    if "--pdf" in sys.argv: pdf(); sys.exit()
    for n, m, v, a in ROWS: e, d = row(m, v, a); print("%-40s %.0f g %.1f m/s %4.1f J  %6.2f cm2  %7.1f J/cm2  = %.0f x toy limit, %.2f x skin" % (n, m * 1e3, v, e, a, d, d / TOY, d / SKIN))
    e = row(*ROWS[0][1:])[0]; print("6.6 J is %.0f times the 0.08 J of the toy rules; area to stay under the skin value %.2f cm2, under the toy limit %.0f cm2 (disc of %.0f mm)" % (e / .08, e / SKIN, e / TOY, (e / TOY * 4 / 3.1416) ** .5 * 10))
