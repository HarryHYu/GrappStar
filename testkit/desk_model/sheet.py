"""The one page that lies beside the printer -> desk_model_sheet.pdf.   python sheet.py     (needs reportlab, pillow, Liberation Sans)"""
import io, os
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/usr/share/fonts/truetype/liberation"
pdfmetrics.registerFont(TTFont("LS", f"{FONTS}/LiberationSans-Regular.ttf")); pdfmetrics.registerFont(TTFont("LSB", f"{FONTS}/LiberationSans-Bold.ttf"))
W, H = A4; M = 42

SETTINGS = [("Printer", "Bambu X2D, 0.4 mm nozzle, PLA"), ("Layers", "0.2 mm, 2 walls, 15 % infill"), ("Support", "none. Brim 3 mm, outside only"),
            ("Time and weight", "about 4 and a half hours, 75 g (four plates)"), ("All in one colour", "plate_all_one_colour.3mf: about 4 hours, 75 g")]
PLATES = "Plates: black, grey, blue, orange. Each file is one plate_....3mf."
STEPS = ["Press the letters into the front edge of the deck until they click.",
         "Slide the blue frame into the deck's groove from its open end, up to the stop. It clicks.",
         "Push the motor's foot down into the square hole until it clicks.",
         "Rail between the two sides of the frame. Gears on the front: small peg in the small hole.",
         "Push the long pin through gears, frame, rail and frame until its two hooks snap out.",
         "Dart: push the nose into the body. Lay the leg into the slot on its back.",
         "Hold one drill on each side. Push the thin pin through drill, body, leg and drill until it snaps.",
         "Set the dart on the rail: its small hole goes over the peg. Press until it clicks."]

def picture(c, name, x, y, w, h):
    im = Image.open(os.path.join(HERE, "pictures", name)).convert("RGB")
    im = im.crop(crop[name]); im.thumbnail((1500, 1500)); b = io.BytesIO(); im.save(b, "JPEG", quality=90); b.seek(0)
    c.drawImage(ImageReader(b), x, y, w, h, preserveAspectRatio=True, anchor="c")

crop = {"hero.png": (180, 40, 1420, 1140), "exploded.png": (330, 100, 1210, 1340)}

def main():
    c = canvas.Canvas(os.path.join(HERE, "desk_model_sheet.pdf"), pagesize=A4, initialFontName="LS"); c.setTitle("GrappStar desk model")
    c.setFont("LSB", 20); c.drawString(M, H - M - 14, "GrappStar desk model")
    c.setFont("LS", 10); c.drawString(M, H - M - 31, "A small model to look at and to hold. It throws nothing: no spring, no motor. 13 parts, no glue.")
    picture(c, "hero.png", M, H - 310, 250, 222); picture(c, "exploded.png", M + 270, H - 310, W - 2 * M - 270, 222)
    y = H - 338; c.setFont("LSB", 12); c.drawString(M, y, "Print settings")
    for k, v in SETTINGS:
        y -= 15; c.setFont("LSB", 10); c.drawString(M, y, k); c.setFont("LS", 10); c.drawString(M + 105, y, v)
    y -= 15; c.drawString(M, y, PLATES)
    y -= 28; c.setFont("LSB", 12); c.drawString(M, y, "Put it together")
    for i, t in enumerate(STEPS, 1):
        y -= 18; c.setFont("LSB", 10); c.drawString(M, y, f"{i}."); c.setFont("LS", 10); c.drawString(M + 18, y, t)
        assert c.stringWidth(t, "LS", 10) < W - 2 * M - 18, t
    y -= 28; c.setFont("LSB", 12); c.drawString(M, y, "Moving it")
    for t in ("The dart lifts off. Its drills swing down, its leg opens up. The rail tilts and clicks in three places.",
              "Too tight: scale the part with the hole up by 1 %. Too loose: scale the pin by 101 %.",
              "Times and weights come from PrusaSlicer. Nothing has been printed yet."):
        y -= 15; c.setFont("LS", 10); c.drawString(M, y, t)
    assert y > M, y
    c.showPage(); c.save()

if __name__ == "__main__": main()
