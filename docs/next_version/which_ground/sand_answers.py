"""SAND_ANSWERS.md and SAND_40_MINUTES.md to one A4 page each, after checking the invented examples with the program that judges the real pulls (sand_short.py).
python sand_answers.py   (needs markdown and Chromium)"""
import os, re, statistics as st, subprocess, sys, tempfile          # markdown only where the page is built: the checks run without it
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import sand_short as W
T = open(H+"/SAND_ANSWERS.md", encoding="utf-8").read(); num = lambda s: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
def pulls(t, rounds, kinds, head=""):
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f: f.write(head + ",".join(W.COL) + "\n" + "".join(f"dry sand,{r},{k},{a if a is not None else ''},{b if b is not None else ''},out,\n" for i, r in enumerate(rounds) for k, v in kinds.items() for a, b in [v[i]]))
    try: return " ".join(W.report(W.read(f.name), W.prediction(), "printed"))
    finally: os.unlink(f.name)
def check():
    t = num(re.search(r"Turned, on the scale: ([^M]*)\. Middle", T)[1]); push = float(re.search(r"Helper's push ([\d.]+)\.", T)[1]); both = float(re.search(r"Together \*\*([\d.]+) kg", T)[1]); assert len(t) == 6 and abs(st.median(t) + push - both) < 1e-9 and both < 2.1
    lock, free = (float(x) for x in re.search(r"Locked wheels needed ([\d.]+) in the middle, free ones ([\d.]+)\.", T).groups())
    o = pulls(t, range(1, 7), {"cart locked": [(lock, 4)] * 6, "cart free": [(free, 1)] * 6, "cart turned": [(x, None) for x in t]}, f"# helper_push_kg={push}\n"); assert "stays open" in o, o
    for word, yes in (("holds", True), ("slips", False)):
        m = re.search(rf"the scoop {word}\.\*\* ([^M]*)\. Middle one \*\*([\d.]+) kg", T); v = num(m[1]); assert len(v) == 5 and st.median(v) == float(m[2]) and (st.median(v) >= 4.3) == yes, v
        if yes: assert "YES" not in pulls(t, range(7, 12), {"one scoop": [(None, x) for x in v], "cart locked": [(5.0, 4.5)] * 5})          # a tie with the cart, as the page says
    S = open(H+"/SAND_DAY.md", encoding="utf-8").read(); P5 = open(H+"/make_sand_pdf.py", encoding="utf-8").read(); assert "Between 2.1 and 2.9 it is too close to call" in S and "Six are planned. Four count if the morning ended before the sixth" in S and "Six are planned. Four count if the morning ended before the sixth" in T and "4.3 kg or more</b> = the scoop stays in the race" in P5
    import five_pulls as F; M = open(H+"/SAND_40_MINUTES.md", encoding="utf-8").read(); a, b = ([[round(x) for x in v] for v in F.sides(3, True, q)] for q in (.235, .35)); k = [x for r in (a, b) for x in (r[0][0], r[4][2])]
    assert f"on {min(k)} to {max(k)} of 100 days" in M and f"1.7 kg, on {b[1][0]} to {a[1][0]}, else" in M and f"nothing on {b[2][1]} or {a[2][1]}." in M and max(r[n][w] for r in (a, b) for n, w in ((0, 2), (1, 2), (3, 0), (4, 0))) == 0, (a, b)
def main():
    check(); css = "@page{size:A4;margin:10mm 13mm}body{font:10pt/1.27 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:17pt;margin:0 0 3pt}h2{font-size:12.5pt;margin:7pt 0 2pt}p{margin:3pt 0}ul{margin:1pt 0;padding-left:14pt}li{margin:1.5pt 0}table{border-collapse:collapse;width:100%;margin:3pt 0;font-size:10pt}td,th{border:1px solid #000;padding:2pt 5pt;text-align:left;vertical-align:top}th{background:#eee}td:first-child{white-space:nowrap}code{font:9.2pt 'Liberation Mono',monospace}"
    import markdown
    css40 = css.replace("10pt/1.27", "10pt/1.22").replace("margin:7pt 0 2pt", "margin:5pt 0 1pt").replace("li{margin:1.5pt 0}", "li{margin:1pt 0}").replace("th{background", "ol{margin:1pt 0;padding-left:16pt}tr:has(td:nth-child(6)) td{height:17pt}td:first-child{white-space:normal}th{background")
    for n, c in (("SAND_ANSWERS", css.replace("10pt/1.27", "9.2pt/1.18").replace("font-size:10pt", "font-size:9.3pt").replace("margin:7pt 0 2pt", "margin:5pt 0 1pt")), ("SAND_40_MINUTES", css40)):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f: f.write(f"<!DOCTYPE html><meta charset=utf-8><style>{c}</style>" + markdown.markdown(open(f"{H}/{n}.md", encoding="utf-8").read(), extensions=["tables"]).replace("[ ]", "&#9744;"))
        subprocess.run([W.os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"), "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={H}/{n}.pdf", f.name], check=True, stderr=subprocess.DEVNULL, timeout=60); os.unlink(f.name)
if __name__ == "__main__": main()
