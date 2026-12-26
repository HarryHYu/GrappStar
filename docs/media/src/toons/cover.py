# The cover picture for YouTube (1280 x 720): the man screams, the anchor flies past him, one line of text.
# Use: python cover.py PICTURE.png OUT.jpg   (PICTURE = film.py test mo3b_yank from=139 to=141 n=2 w=1920 h=1080 spp=40 blur=0, the one with 0141)
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
im = Image.open(sys.argv[1]).convert("RGB"); w = 1700; h = w * 9 // 16; x0, y0 = 40, 20
im = im.crop((x0, y0, x0 + w, y0 + h)).resize((1280, 720), Image.LANCZOS)
for f, k in ((ImageEnhance.Brightness, 1.13), (ImageEnhance.Contrast, 1.10), (ImageEnhance.Color, 1.18)): im = f(im).enhance(k)
d = ImageDraw.Draw(im); B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
for t, y, s, c in (("DON'T THROW", 455, 80, (255, 255, 255)), ("ANCHORS", 529, 104, (255, 122, 40)), ("ON THE MOON", 626, 66, (255, 255, 255))):
    d.text((36, y), t, font=ImageFont.truetype(B, s), fill=c, stroke_width=8, stroke_fill=(0, 0, 0))
d.text((1262, 12), "Computer animation", font=ImageFont.truetype(B, 20), fill=(215, 215, 215), stroke_width=2, stroke_fill=(0, 0, 0), anchor="ra")
im.save(sys.argv[2], quality=93)
