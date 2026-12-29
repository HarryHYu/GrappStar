"""PNG renders -> the small .webp files in pictures/ (each under 200 KB).   python pictures.py TMPDIR"""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "pictures"); SRC = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PARTS = [("side_wheel_side", "side with the bars"), ("side_pawl_side", "other side"), ("pawl", "catch"), ("winch", "winch"), ("wheels_rear", "wheels (print 2)"),
         ("anchor_peg", "anchor: round peg"), ("anchor_screw", "anchor: screw"), ("anchor_plate", "anchor: flat plate"), ("anchor_yours_example", "anchor: your own")]

def save(im, name):
    path = os.path.join(OUT, name + ".webp")
    for q in (88, 82, 75, 68, 60):
        im.convert("RGB").save(path, "WEBP", quality=q, method=6)
        if os.path.getsize(path) < 200_000: break
    assert os.path.getsize(path) < 200_000, name
    print(name, os.path.getsize(path))

for f in sorted(glob.glob(os.path.join(SRC, "*.png"))):
    n = os.path.basename(f)[:-4]
    if not n.startswith("_"): save(Image.open(f), n)
tiles = [(os.path.join(SRC, f"_part_{n}.png"), t) for n, t in PARTS]
if all(os.path.exists(f) for f, _ in tiles):
    sheet = Image.new("RGB", (520 * 3, 450 * 3), "white"); d = ImageDraw.Draw(sheet); font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 26)
    for i, (f, t) in enumerate(tiles):
        x, y = (i % 3) * 520, (i // 3) * 450; sheet.paste(Image.open(f).convert("RGB"), (x, y)); d.text((x + 260, y + 420), t, font=font, fill="#222222", anchor="ma")
    save(sheet, "every_part")
