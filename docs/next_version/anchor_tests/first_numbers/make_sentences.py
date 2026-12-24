"""SENTENCES.pdf, one A4 page: for each kind of garden five sentences the numbers may support and five they never support. python make_sentences.py (needs google-chrome)
The gaps are filled by from_phone.py with your numbers. No number stands here, so none can be copied by mistake."""
import html, json, os, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); N = json.load(open(H + "/never.json", encoding="utf-8")); G = "____"
FIRST = f"In one garden we pulled three printed pieces level out of the ground, {G} usable pulls, {G} rounds with all three pieces."
KG = f"The middle pull of the long screw was {G} kg on day one and {G} kg on day two. Calculated before the test: {G} ({G} to {G})."
OUT = f"We left out {G} pulls (stone, jerk, broken or unreadable), and {G} ended at the 15 kg stop."
wide, core = (f"The long screw, turned in, held {G} times as much as a stick as {w}, hammered in (97 % range {G} to {G}, {G} rounds)." for w in ("wide as the whole screw", "thick as its core"))
CLEAR, OPEN = " That is a clear difference.", " So we could not decide which one holds more."
MAY = {"yes": ("Clear yes", "The long screw held clearly more than the middle stick.", [FIRST, core + CLEAR, wide + " <i>Then the program's words: clear, or not decided.</i>", KG, OUT]),
       "no": ("Clear no", "The long screw held clearly less than the thick stick, and not clearly more than the middle one.", [FIRST, wide + CLEAR, core + OPEN, KG, OUT]),
       "muddle": ("Muddle", "Neither comparison is clear.", [FIRST, wide + OPEN, core + OPEN, KG, OUT + " <i>Rain or a broken piece: say it here.</i>"])}
def page():
    col = "".join(f"<td><h2>{t}</h2><p class=s>{s}</p><h3>You may write</h3><ol>{''.join(f'<li>{x}</li>' for x in m)}</ol><h3 class=n>Never write</h3><ol>{''.join(f'<li>{html.escape(x)}</li>' for x in N[k])}</ol></td>" for k, (t, s, m) in MAY.items())
    return f"""<!DOCTYPE html><meta charset=utf-8><title>What the first garden numbers may say</title><style>@page{{size:A4 landscape;margin:9mm 10mm}}body{{font:9.6pt/1.27 "Liberation Sans",Arial,sans-serif;margin:0}}h1{{font-size:17pt;margin:0 0 2pt}}h2{{font-size:14pt;margin:0}}h3{{font-size:10.5pt;margin:5pt 0 1pt}}p{{margin:2pt 0}}.s{{min-height:25pt;color:#444}}table{{border-collapse:collapse;width:100%;table-layout:fixed;margin:4pt 0}}td{{border:.7pt solid #555;padding:5pt 8pt;vertical-align:top}}ol{{margin:0;padding-left:14pt}}li{{margin:2.2pt 0}}.n{{color:#a01010}}</style>
<h1>What the first garden numbers may say</h1><p>For the logbook and for the Conrad answer. The program <b>from_phone.py</b> says which column is yours and fills the gaps. Nothing has been pulled yet.</p><table><tr>{col}</tr></table>
<p><b>Between the first two?</b> More than the middle stick and less than the thick one: take the sentences of "clear yes", both comparisons with "clear difference", and never write "the whole thread counts" or "only the core counts".</p>
<p><b>Always:</b> give the range and the number of rounds beside the ratio. Say who read the films, and that an AI tool wrote the program and these sentences. Say them in your own words. Leave the numbers as they are. Conrad and the logbook get the same numbers, also in a muddle.</p>"""
if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d: open(d + "/a.html", "w", encoding="utf-8").write(page()); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/SENTENCES.pdf", d + "/a.html"], capture_output=True, check=True)
    print("SENTENCES.pdf", subprocess.run(["pdfinfo", H + "/SENTENCES.pdf"], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "page")
