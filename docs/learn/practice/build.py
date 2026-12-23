#!/usr/bin/env python3
"""Builds docs/learn/practice/index.html: one file, nothing from outside. Needs Pillow. Run: python3 docs/learn/practice/build.py"""
import base64, io, json, pathlib
from PIL import Image

here = pathlib.Path(__file__).resolve().parent
root = here.parents[2]
# name: file, cut out (left, top, right, bottom as shares), width in pixels
PICTURES = {
    'field': ('docs/media/hero.jpg', (0.10, 0.10, 1, 0.86), 1000),
    'cut': ('docs/media/dart_cut.jpg', (0.06, 0.16, 0.94, 0.80), 1000),
    'parts': ('docs/media/dart_exploded.jpg', (0.14, 0, 0.80, 0.98), 900),
    'steps': ('docs/report/fig/fig03_dart_steps.jpg', (0, 0, 1, 1), 1000),
    'tie': ('docs/report/fig/fig05c_tie.jpg', (0, 0.05, 1, 0.92), 900),
    'launcher': ('docs/media/launcher_studio.jpg', (0.24, 0.08, 0.82, 1), 900),
    'winch': ('docs/media/winch.jpg', (0.10, 0.10, 0.98, 0.95), 900),
    'bar': ('docs/learn/fig/bar.jpg', (0, 0, 1, 1), 900),
    'old': ('docs/report/fig/fig13b_old_d50.jpg', (0.04, 0.24, 0.96, 0.98), 900),
}


def picture(path, cut, width):
    im = Image.open(root / path).convert('RGB')
    w, h = im.size
    im = im.crop((round(cut[0] * w), round(cut[1] * h), round(cut[2] * w), round(cut[3] * h)))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, 'WEBP', quality=74, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(out.getvalue()).decode()


page = (here / 'page.html').read_text()
parts = {n: (here / n).read_text() for n in ('style.css', 'content.js', 'sums.js', 'shapes.js', 'draw.js', 'app.js')}
parts['fonts.css'] = '/* Special Gothic and Special Gothic Expanded One, SIL Open Font License 1.1, text in site/css/fonts-licence.txt */\n' + (root / 'site/css/fonts.css').read_text()
parts['pictures'] = 'const PIX = ' + json.dumps({k: picture(*v) for k, v in PICTURES.items()}, indent=1) + ';'
for name, text in parts.items():
    mark = '/*{{' + name + '}}*/'
    assert page.count(mark) == 1, name
    assert name.endswith('.css') or '</script' not in text, name
    page = page.replace(mark, text)
(here / 'index.html').write_text(page)
print(f'index.html {len(page.encode()) / 1e6:.2f} MB')
