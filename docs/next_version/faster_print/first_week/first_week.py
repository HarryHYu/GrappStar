"""The small download First_week.zip: three prints until 28 December. This file makes its two joined sheets and its first page; which file lies in which zip stands in ONE list, content() in ../print_these_next.py.
   python first_week.py                Drill_test.pdf and Garden_pull.pdf again from their sources. After that: python ../print_these_next.py page (writes both zips)
The two sheets say the same as the long papers. Only the names of papers that are not in the small zip are taken out; every change is written down in DRILL and GARDEN and must fit exactly, else this stops."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.abspath(os.path.join(H, "../..")); W = r"\s*"
sys.path.append(os.path.join(H, "../ten_days")); import play as TD          # the grams that all prints of these ten days need
def swap(t, L):
    for a, b in L: assert len(re.findall(a, t)) == 1 or "STRIP" in a, ("the source has changed", a, len(re.findall(a, t))); t = re.sub(a, lambda m: b, t)
    return t
DRILL = [(r"Page 2: What if\.", "Page 4: What if."), (r"Circle the tries that are a yes\. \*\*NO counts", "Circle the tries that are a yes.\n\n**NO counts"), (r" \*\*Two teams of sums disagree about the first 2 cm\. You decide it\.\*\*", ""), (r"\*\*Want it steadier\?\*\*[^\n]*\n", ""), (r"\*\*`PULL_IT_THERE\.pdf`\*\* \(Drill_test page 2\)", "**page 2 of this sheet**"), (r"Sign `EXPECT\.pdf` first \(Drill_test page 3, First_week\.zip\)", "Read and sign page 3 first")]
PULL = [(r" The thin stick of PULL_WITHOUT_A_SCALE, folder docs/build/HAVE_IT\.", " The thin stick of the sheet PULL_WITHOUT_A_SCALE.")]
EXPECT = [(r"\(`BITE_TEST\.pdf`; 90 turns only in its last row\)", "(page 1; the 90 turns are not in this test)"), (r"## Push 150 g, like the dart with a gentle pull on the rope", "## Push 150 g, more than the dart has at the start")]
GARDEN = [(r"Write on the garden test form \([^)]*\), one sheet each day\.", "Write on the form, page 3. Print page 3 twice, one for each morning."), (r"( The first round in pictures: STRIP\.pdf\.| Only if you like pictures better: \S*STRIP\.pdf\.)", ""), (r" It is the file `ENTER_PULLS\.html`\.", ""),
          (r"PULL_WITHOUT_A_SCALE, folder docs/build/HAVE_IT", "sheet PULL_WITHOUT_A_SCALE"), (r"\*\*safety card\*\* \([^)]*\)", "**safety card**"), (r"\(rod test sheet\)", "(a peg or needle, 3 to 8 mm thick)")]
def join(out, *f): subprocess.run(["pdfunite", *f, out], check=True)
def text(f): return open(os.path.join(N, f), encoding="utf-8").read()
def sheets():
    sys.path.insert(0, N + "/drill_bite"); import sheet
    with tempfile.TemporaryDirectory() as d:
        for q in ("img", "pull_there", "guide", "tricks"): os.symlink(f"{N}/drill_bite/{q}", f"{d}/{q}")
        css = sheet.CSS; sheet.HERE = d
        one, what_if = text("drill_bite/BITE_TEST.md").split('<div class="pb"></div>')[:2]
        # letters and margins as in the long papers, written behind the shared style: a change of that style can not make a page run over unseen
        for n, t, c in (("a", swap(one, DRILL), css + "@page{margin:9mm 12mm}"),
                        ("b", swap(text("drill_bite/PULL_IT_THERE.md"), PULL), css + 'body{font-size:9.6pt;line-height:1.25}td{height:15pt}img[src*="pull.png"]{width:70%}'),
                        ("c", swap(text("drill_bite/expect/EXPECT.md"), EXPECT), css + "@page{margin:9mm 13mm}body{font-size:9pt;line-height:1.2}h1{font-size:16pt}h2{font-size:11pt;margin:5pt 0 1pt}table{font-size:8.6pt;margin:3pt 0}td{height:9.5pt}td,th{padding:.7pt 4pt}p,li{margin:2pt 0}"),
                        ("d", what_if.split("**Printing the drill**")[0], css + "@page{margin:10mm 14mm}")):
            open(f"{d}/{n}.md", "w", encoding="utf-8").write(t.replace("](pull_there/", f"]({d}/pull_there/")); 
            for size in ([11., 10.8, 10.6, 10.4, 10.2, 10., 9.8] if n == "a" else [0]):          # page 1 is read in the garden: the largest letters that still fit on one page
                sheet.CSS = c + (f"body{{font-size:{size}pt}}" if size else ""); sheet.pdf(n)
                if pages(f"{d}/{n}.pdf") == 1: break
            assert pages(f"{d}/{n}.pdf") == 1, (n, "runs over")
        join(H + "/Drill_test.pdf", *[f"{d}/{n}.pdf" for n in "abcd"])
    with tempfile.TemporaryDirectory() as d:
        for q in os.listdir(N + "/test_days"):
            if not q.startswith("GARDEN_DAY") and q != "make_pdf.py": os.symlink(f"{N}/test_days/{q}", f"{d}/{q}")
        t = re.sub(r"(\]\(|src=\")\.\./", lambda m: m[1] + N + "/", swap(text("test_days/GARDEN_DAY.md"), GARDEN))
        shutil.copy(N + "/test_days/make_pdf.py", d)
        for size in (11., 10.8, 10.6, 10.4, 10.2, 10., 9.8, 9.6, 9.4, 9.2):          # the same for the evening page; behind the page break everything stays as it was
            open(d + "/GARDEN_DAY.md", "w", encoding="utf-8").write(t + f'\n\n<style>body{{font-size:{size}pt}}div[style*="page-break"]~*{{font-size:9.2pt}}div[style*="page-break"]~h2{{font-size:11.5pt}}div[style*="page-break"]~table td,div[style*="page-break"]~table th{{font-size:8.7pt}}</style>\n'); subprocess.run([sys.executable, d + "/make_pdf.py", "GARDEN_DAY"], check=True)
            if pages(d + "/GARDEN_DAY.pdf") == 2: print("garden day, page 1:", size, "pt"); break
        assert pages(d + "/GARDEN_DAY.pdf") == 2, "the garden day runs over"
        subprocess.run(["pdfseparate", "-f", "1", "-l", "1", N + "/anchor_tests/PULL_FORM.pdf", d + "/form.pdf"], check=True); join(H + "/Garden_pull.pdf", d + "/GARDEN_DAY.pdf", d + "/form.pdf")
        # only in the big zip: the form for the six pieces of 01b, then the page with their order, stop kilos and safety. No other sheet that the student holds has them
        for q, f in (("2", "PULL_FORM"), ("3", "GARDEN_PULL_TEST")): subprocess.run(["pdfseparate", "-f", "2", "-l", "2", f"{N}/anchor_tests/{f}.pdf", f"{d}/p{q}.pdf"], check=True)
        join(H + "/PULL_FORM_page_2.pdf", d + "/p2.pdf", d + "/p3.pdf")
def sources(): return {f: hashlib.sha256(open(os.path.join(N, f), "rb").read()).hexdigest() for f in ("drill_bite/BITE_TEST.md", "drill_bite/PULL_IT_THERE.md", "drill_bite/expect/EXPECT.md", "test_days/GARDEN_DAY.md", "test_days/make_pdf.py", "anchor_tests/PULL_FORM.pdf", "anchor_tests/GARDEN_PULL_TEST.pdf")}
def pages(f): return int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", f], capture_output=True, text=True, check=True).stdout)[1])
OFF = {"1a": "Three pieces, all straight. Glasses on. Hold the thick end, pull off the thin rim in small bits, do not twist. You see a crack or a step sideways? Print that one again.",
       "2": "A screw and a key. Glasses on. Break the thin stand off the screw, file its point sharp. The head must slide into the key by hand. Too tight? Scrape the slot flat with a knife, away from your fingers.",
       "3": "A flat card with holes. No rim, nothing to cut. All holes open, no corner bent up. Lay it in a book until January: it measures the wiper motor in photos."}
WHAT = {"1a": "To pull out of garden soil. Print it <b>twice</b>: the second set is your spare.", "2": "To turn into garden soil by hand, an hour and a half.", "3": "For photos later. Print it last."}
def first(P, made, rule):
    """the first page of the small zip. P: the plates of print_these_next.py that lie in it, with picture"""
    T = {p["tag"]: p for p in P}; hm = lambda m: f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} minutes"; a, b, c = T["1a"], T["2"], T["3"]
    card = lambda p, nr: f'<div class=c><img src="data:image/png;base64,{p["picture"]}"><div><h2>{nr} <span class=f>{p["file"]}</span></h2><p><b>{p["minutes"]} minutes{"" if p["minutes"] < 60 else " (" + hm(p["minutes"]) + ")"}, {p["grams"]:.0f} g.</b> PLA, {"white is best" if p["tag"] == "3" else "any colour"}. <b>The roll must hold {p["grams"] + 100:.0f} g.</b> Plate: the textured metal plate. {WHAT[p["tag"]]}</p><p><b>When it comes off:</b> {OFF[p["tag"]]}</p></div></div>'
    return f'''<!DOCTYPE html><meta charset=utf-8><title>First week</title><style>@page{{size:A4;margin:9mm 11mm 8mm}}*{{box-sizing:border-box;margin:0}}body{{font:10.4pt/1.25 "Liberation Sans",Arial;color:#000}}h1{{font-size:21pt}}h2{{font-size:13pt}}p,li{{margin-top:1.1mm}}ol{{padding-left:6mm}}.f{{font:bold 11.5pt "Liberation Mono",monospace}}.c{{display:grid;grid-template-columns:34mm 1fr;gap:4mm;align-items:center;border-top:1pt solid #000;padding:1.8mm 0}}.c img{{max-width:34mm;max-height:27mm;margin:auto}}.b{{border:1.5pt solid #000;padding:1.6mm 2.5mm;margin:1.8mm 0}}h3{{font-size:12pt;margin-top:2mm}}</style>
<h1>First week: three prints, nothing else</h1><p>Made {made}. An older folder? Into the bin, what you printed stays good. The big folder "Print these next" is for later. Nothing here has been printed yet, times are calculated.</p>
<h3>Start the printer</h3><ol><li>Unzip the download first. Do not open a file inside the closed zip.</li><li>Drag <span class=f>{a["file"]}</span> into Bambu Studio. It asks? Choose <b>Open as project</b>. <b>After 7 in the evening take {b["file"]} tonight</b>, the first one tomorrow.</li><li>Change nothing. Only this: your roll says Bambu PLA Basic? Choose that. The roll must feed the left nozzle, the main one. <b>Grams left:</b> roll with its spool on the kitchen scale, minus {TD.EMPTY} g (a careful guess; better: weigh an empty spool like it). <b>{TD.rule()}</b></li><li>Press Slice. Look at time and grams. <b>More than a quarter off? Stop, photo into the chat.</b> With PLA Basic up to a third less time is right.</li><li>Is the textured plate clean and empty? Then press Print. It heats and measures first.</li></ol>
<div class=b><b>{rule}</b> Look after 20 minutes, after 1 hour, then every hour. Over 30 degrees in the room: front door open, top glass off. Never reach in while it moves.</div>
{card(a, "1.")}{card(b, "2.")}<div class=c style="grid-template-columns:1fr;padding:1.2mm 0"><p style="margin:0"><b>3. The first file once more:</b> your spares. <b>01a must lie ready on Sunday evening, 27 December.</b> It failed, or you start late? Then it goes before 02. No spares yet? You may go. Then the card:</p></div>{card(c, "4.")}
<h3 style="border-top:1pt solid #000;padding-top:1.5mm">Something is wrong?</h3><p><b>An edge curls up, loose threads, a piece falls over:</b> press Stop. Let the plate get cold, wash it with dish soap, dry it, touch only its edge, start again. Twice the same? Photo into the chat. <b>The roll is empty in the middle:</b> the printer should pause. Same kind of roll in, go on. The white card is fine like that. Sticks, screws and key: print them again, the seam is weak. <b>Take pieces off only when the plate is cold:</b> then they come off by themselves.</p>
<h3>Before you go into the garden</h3><p><b>Today an adult sends a request for your garden at byda.com.au. Nothing goes into the ground before the cable plans are there and an adult has shown the place.</b> While you wait, read the folder <b>sheets</b>:</p>
<p><b>Drill_test:</b> a drill of the dart you have, 20 minutes in the garden, no print needed. Before it <b>Take_the_supports_off</b>, only part 1: the drill must be clean. No cable plans yet? A bucket of garden soil works too. <b>Small_screw:</b> print 2, an hour and a half. <b>Garden_pull:</b> print 1, two mornings, two people. <b>PULL_WITHOUT_A_SCALE:</b> only if you have no luggage scale. For every test in the garden: an adult is there, and the rules of the small tests card count, the one you already have.</p>'''
if __name__ == "__main__": sheets(); json.dump(sources(), open(H + "/sources.json", "w"), indent=1)
