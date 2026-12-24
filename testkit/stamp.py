"""A picture with made-up numbers says so all over itself, pale and large, so that no cut gives a finished test.
   stamp(path)          after a program has saved a PNG or JPG. Twice does nothing."""
from PIL import Image, ImageDraw, ImageFont

MARK = "stamped all over"


def stamped(path):
    with Image.open(path) as im:
        return MARK in (str(im.info.get("Stamp", "")) + str(im.info.get("comment", b"")))


def stamp(path, word="INVENTED"):
    if stamped(path): return
    im = Image.open(path).convert("RGBA"); w, h = im.size; size = max(14, min(w, h) // 11)
    try: font = ImageFont.truetype("LiberationSans-Bold.ttf", size)
    except OSError:
        try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
        except OSError: font = ImageFont.load_default(size)
    d = int((w * w + h * h) ** .5) + 2 * size; layer = Image.new("RGBA", (d, d), (0, 0, 0, 0)); draw = ImageDraw.Draw(layer)
    step = int(draw.textlength(word, font=font) + 2 * size)
    for row, y in enumerate(range(0, d, 3 * size)):
        for x in range(-(row % 2) * step // 2, d, step): draw.text((x, y), word, font=font, fill=(179, 38, 30, 55))
    layer = layer.rotate(24, resample=Image.BICUBIC).crop(((d - w) // 2, (d - h) // 2, (d - w) // 2 + w, (d - h) // 2 + h))
    out = Image.alpha_composite(im, layer).convert("RGB")
    if path.lower().endswith(".png"):
        from PIL.PngImagePlugin import PngInfo
        t = PngInfo(); t.add_text("Stamp", MARK); out.save(path, pnginfo=t, optimize=True)
    else: out.save(path, quality=80, comment=MARK.encode())
