"""The one page for the table -> classroom_sheet.pdf.   python sheet.py     (needs reportlab, pillow, Liberation Sans)"""
import io, os
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__)); F = "/usr/share/fonts/truetype/liberation"
pdfmetrics.registerFont(TTFont("LS", f"{F}/LiberationSans-Regular.ttf")); pdfmetrics.registerFont(TTFont("LSB", f"{F}/LiberationSans-Bold.ttf"))
W, H = A4; M = 40

def main():
    c = canvas.Canvas(os.path.join(HERE, "classroom_sheet.pdf"), pagesize=A4, initialFontName="LS"); c.setTitle("20 minutes, 4 people")
    y = [H - M - 16]
    def text(t, size=10, bold=False, gap=13.5, x=M, width=W - 2 * M):
        font = "LSB" if bold else "LS"; assert c.stringWidth(t, font, size) <= width + 0.5, t
        c.setFont(font, size); c.drawString(x, y[0], t); y[0] -= gap
    def head(t): y[0] -= 5; text(t, 12, True, 16)
    text("20 minutes, 4 people: what holds, and where to pull", 17, True, 19)
    text("A small rover pulls itself towards an anchor in sand. No spring, no motor: your hand is the motor.", gap=10)
    im = Image.open(os.path.join(HERE, "pictures", "rover_high.png")).convert("RGB").crop((150, 60, 1450, 1000)); b = io.BytesIO(); im.save(b, "JPEG", quality=90); b.seek(0)
    ph = 150; y[0] -= ph; c.drawImage(ImageReader(b), M, y[0], W - 2 * M, ph, preserveAspectRatio=True, anchor="c"); y[0] -= 12
    head("You need")
    text("A lunch box with at least 6 cm of dry sand (or rice) · 1 m of sewing thread · a thick closed book · a paper cup · coins,")
    text("all the same kind · tape. From the printer: the rover and the three anchors: round peg, screw, flat plate.")
    head("Who does what")
    text("Pusher: sets the anchors.  Turner: turns the wheel.  Watcher: says what moves first.  Writer: writes."); text("Change places after step 1.")
    head("Before you start: everybody writes a guess")
    text("Which anchor holds most?  ______________      Which line, high or low, tips the rover first?  ______________")
    head("Step 1: which anchor holds?  (10 minutes)")
    for t in ("1.  Push one anchor straight down to the third ring from the knob. The plate shows its flat side to the pull.",
              "2.  Tie the thread to the hole under the knob. Lead it over the edge of the box, down. Tape the cup on.",
              "3.  Put coins into the cup one by one, slowly, until the anchor leans more than one ring's width. Count the coins.",
              "4.  Smooth the sand. Same for the next anchor, in a fresh place. Each anchor three times."):
        text(t)
    y[0] -= 4; cols = [M, M + 190, M + 280, M + 370, M + 460]
    for row in (("coins it held", "try 1", "try 2", "try 3"), ("round peg", "", "", ""), ("screw", "", "", ""), ("flat plate", "", "", "")):
        for x, t in zip(cols, row): c.setFont("LSB" if row[0] == "coins it held" else "LS", 10); c.drawString(x + 4, y[0] - 11, t)
        for x0, x1 in zip(cols, cols[1:]): c.rect(x0, y[0] - 16, x1 - x0, 17, stroke=1, fill=0)
        y[0] -= 17
    y[0] -= 14
    head("Step 2: high line or low line?  (7 minutes)")
    for t in ("1.  The best anchor stays in the sand. Thread: from the drum, over the LOW bar at the front, to the anchor.",
              "2.  A closed book stands against the front wheels: the rover cannot roll. Turn the wheel. (Lift the yellow catch: undo.)",
              "3.  What happens first: the anchor moves, or the back of the rover lifts?  Low line: ______________",
              "4.  The same with the thread over the HIGH bar.  High line: ______________"):
        text(t)
    head("What most people guess wrong (read only now)")
    for t in ("The high line does not pull harder. The winch is the same. It only has a longer lever: by our sums the back",
              "lifts at about 20 g with the high line, and only above 150 g with the low line. So a rover should pull low.",
              "A screw does not hold best just because it is a screw. Pulled sideways, the width that faces the pull counts most:",
              "we expect the flat plate, then the screw, then the peg. These are sums and guesses, not tested. Your coins decide."):
        text(t)
    head("Why it matters")
    text("A stuck rover can throw an anchor ahead and pull itself out, if the anchor holds and the line is low.")
    assert y[0] > M - 10, y[0]
    c.showPage(); c.save()

if __name__ == "__main__": main()
