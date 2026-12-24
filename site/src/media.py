"""Takes the finished pictures and films from docs/media, makes them small enough for the web and puts them into site/media.
python site/src/media.py          needs PIL (kedge/.venv has it) and ffmpeg. Then run site/src/build.py: the pages take what is there.
Files that do not exist yet are left out, and the pages then show the older picture or nothing."""
import os, re, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.realpath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'media')
IN = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'docs', 'media')
# picture in docs/media : (name on the site, width, quality)
PICTURES = {
    'hero': ('photo-hero', 2560, 78), 'hero_tall': ('photo-hero-tall', 1080, 78), 'hero_settled': ('photo-hero-settled', 2560, 76), 'hero_settled_tall': ('photo-hero-settled-tall', 1080, 78), 'dart_cut': ('photo-cut', 1920, 86), 'flight': ('photo-flight', 1920, 82),
    'launcher_tall': ('photo-launcher-tall', 1080, 80), 'dart_table': ('photo-parts', 1920, 82), 'ribs': ('photo-ribs', 1240, 74), 'launcher_night': ('photo-night', 1800, 84), 'sticks': ('photo-sticks', 1920, 80), 'drill_tip': ('photo-earth', 1800, 80), 'scoop_edge': ('photo-scoop', 1600, 80),
    'winch': ('photo-winch', 1600, 80), 'next_ways': ('next-ways', 1200, 84),
    'garden_pull': ('first-garden', 1200, 78), 'scoop_salt': ('first-scoop', 1200, 78), 'cart_sand': ('first-cart', 1200, 78),      # the first tests, page Next: a drawing stands there until they come
}
# pictures without a background, cut to what is in them: they lie on any colour
CUTOUTS = {'dart_cutout': ('cut-dart', 1400, 82)}
# film : its pictures at 24 a second (docs/media/src/farm.sh list)
FILMS = {'cut15': 360, 'cut60': 1584, 'turn_dart': 168, 'turn_launcher': 168, 'a_draw': 144, 'b_shot': 144, 'c_flight': 120, 'd_righting': 192, 'e_drills': 144, 'f_pull': 168, 'g_home': 180, 'h_build_dart': 240,
         'i_build_launcher': 288, 'j_gears': 168, 'k_glass': 192, 'm_glass_launcher': 192, 'o_scoop_cut': 144, 'p_drill_cut': 144, 'r_two_grounds': 192,
         's_lay_scoop': 336, 's_lay_scoop_tall': 336}      # the tall one is for phones: the pages take it as soon as it is there
# second versions (the launcher on a stand-in rover, finer ground): as soon as docs/media/film/NAME2.mp4 is there it takes the place of NAME
# g_home2 (made again on 24 December) is not used: the dart is tiny in it and hardly anything moves for 5 s; g_home3 (close camera) takes its place
SECOND = {n: n + '2' for n in ('a_draw', 'd_righting', 'e_drills', 'b_shot', 'c_flight', 'f_pull', 'h_build_dart', 'i_build_launcher') if os.path.exists(f'{IN}/film/{n}2.mp4')}
if os.path.exists(f'{IN}/film/g_home3.mp4'): SECOND['g_home'] = 'g_home3'; FILMS['g_home'] = 192
SHOWN = [n for n in FILMS if n not in ('turn_dart',)]       # turn_dart is only used as a head
POSTER = {'d_righting': 120, 'g_home': 60 if 'g_home' not in SECOND else 150, 'h_build_dart': 239, 'i_build_launcher': 287, 'j_gears': 96, 'k_glass': 70, 'p_drill_cut': 143, 'r_two_grounds': 184, 'm_glass_launcher': 0}     # which picture stands there before the film runs
LIMIT = 1_300_000                                     # bytes for one film
# the moving head of a page: name on the site : (film, its first picture, does it run in a circle).
# Makes films/NAME.mp4, films/NAME_small.mp4 for phones, and NAME.webp, a still of the picture on which the film ends (or begins, if it runs in a circle).
HEADS = {
    'head-dart': ('turn_dart', 0, True), 'head-launcher': ('a_draw', 0, False), 'head-build': ('i_build_launcher', 0, False),
    'head-proof': ('e_drills', 36, False),               # from here on the second version shows the drill from close by
}


def newer(a, b):
    return os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b))


for name, (to, width, q) in PICTURES.items():
    a = next((p for p in (f'{IN}/{name}.jpg', f'{IN}/{name}.png') if os.path.exists(p)), '')
    b = f'{OUT}/{to}.webp'
    if a and newer(a, b):
        im = Image.open(a).convert('RGB')
        if im.width > width:
            im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
        im.save(b, quality=q, method=6)
        print(b, im.size, os.path.getsize(b) // 1024, 'KB')

for name, (to, width, q) in CUTOUTS.items():
    a, b = f'{IN}/{name}.png', f'{OUT}/{to}.webp'
    if newer(a, b):
        im = Image.open(a).convert('RGBA')
        im = im.crop(im.getbbox())
        im.resize((width, round(width * im.height / im.width)), Image.LANCZOS).save(b, quality=q, method=6)
        print(b, os.path.getsize(b) // 1024, 'KB')

def source(name):
    """The finished film, or its pieces if they are all there and newer: [files], or []."""
    if name in SECOND:
        return [f'{IN}/film/{SECOND[name]}.mp4']
    whole, at, out = f'{IN}/film/{name}.mp4', 0, []
    parts = {}
    for f in os.listdir(f'{IN}/film/parts') if os.path.isdir(f'{IN}/film/parts') else []:
        m = re.fullmatch(re.escape(name) + r'_(\d{4})_(\d{4})\.mp4', f)
        if m:
            parts.setdefault(int(m[1]), []).append((int(m[2]), f'{IN}/film/parts/{f}'))
    while at in parts:
        end, f = max(parts[at])
        out.append(f)
        at = end + 1
    if at == FILMS[name] and (not os.path.exists(whole) or any(newer(f, whole) for f in out)):
        return out
    return [whole] if os.path.exists(whole) else []


def ffmpeg(files, filters, out, *more):
    n = len(files)
    chain = ''.join(f'[{i}:v]' for i in range(n)) + f'concat=n={n}:v=1:a=0[a];[a]{filters}[v]'
    subprocess.run(['nice', '-n', '10', 'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *[x for f in files for x in ('-i', f)], '-filter_complex', chain, '-map', '[v]', *more, out], check=True)


def h264(files, filters, out, limit, sound=False, first=26):
    new = out + '.new.mp4'                             # the old film stays until the new one is whole
    for crf in (c for c in (26, 27, 28, 30, 32) if c >= first):
        ffmpeg(files, filters, new, *(['-map', '0:a?', '-c:a', 'aac', '-b:a', '80k'] if sound and len(files) == 1 else []), '-c:v', 'libx264', '-preset', 'veryslow', '-threads', '4', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart')
        if os.path.getsize(new) < limit:
            break
    os.replace(new, out)
    print(out, os.path.getsize(out) // 1024, 'KB, crf', crf, flush=True)


os.makedirs(f'{OUT}/films', exist_ok=True)
for name in FILMS:
    src, b = source(name), f'{OUT}/films/{name}.mp4'
    if src and any(newer(f, b) for f in src) and name in SHOWN:
        h264(src, "scale=960:-2" if name == 'cut60' or name.startswith('s_lay') else "scale=854:-2" if name == 'turn_launcher' else "scale=1280:-2", b, 2_900_000 if name == 'cut60' else 1_900_000 if name == 'cut15' else 600_000 if name == 'turn_launcher' else LIMIT, sound=True)      # the long one a little smaller: a host advises to stay under 50 MB in all

# the still picture of each film, as WebP: about a third lighter than JPEG at the same size, and on a slow line the page is there sooner
for name in SHOWN:
    src, k = source(name), f'{OUT}/films/{name}.webp'
    if name == 'turn_launcher' or not src:                  # the launcher page shows media/launcher.webp first, so no still here (the site has a limit of 250 files)
        continue
    j = f'{IN}/film/{SECOND.get(name, name)}.jpg'
    if not any(newer(f, k) for f in ([j] if os.path.exists(j) else []) + src):
        continue
    wide = 960 if name.startswith('s_lay') else 1280
    if os.path.exists(j):
        im = Image.open(j).convert('RGB')
    else:
        png = f'{OUT}/films/{name}.still.png'
        ffmpeg(src, f"select=eq(n\\,{POSTER.get(name, 0)}),scale=1280:-2", png, '-frames:v', '1'); im = Image.open(png).convert('RGB'); os.remove(png)
    im.thumbnail((wide, wide), Image.LANCZOS)
    im.save(k, quality=64 if name.startswith('s_lay') else 76, method=6)      # sand is grain: a heavy picture
    print(k, os.path.getsize(k) // 1024, 'KB', flush=True)

for name, (film, start, circle) in HEADS.items():
    src, b = source(film), f'{OUT}/films/{name}.mp4'
    if not src or not any(newer(f, b) for f in src):
        continue
    cut = f'trim=start_frame={start},setpts=PTS-STARTPTS,' if start else ''
    h264(src, cut + "scale=1600:-2", b, 2_300_000, first=28)           # behind words and a shade
    if name != 'head-launcher': h264(src, cut + "scale=960:-2", b.replace('.mp4', '_small.mp4'), 800_000)
    at, png = 0 if circle else FILMS[film] - 1 - start, f'{OUT}/films/{name}.png'
    ffmpeg(src, f"{cut}select=eq(n\\,{at})", png, '-frames:v', '1')
    im = Image.open(png).convert('RGB')
    if im.width < 1600:
        im = im.resize((1600, 900), Image.LANCZOS)
    for q in range(82, 58, -4):                                             # the first picture of a page: at most 100 KB, so that it is there within 3 s on a slow line
        im.save(f'{OUT}/{name}.webp', quality=q, method=6)
        if os.path.getsize(f'{OUT}/{name}.webp') < 100_000: break
    os.remove(png)
    print(f'{OUT}/{name}.webp', im.size, os.path.getsize(f'{OUT}/{name}.webp') // 1024, 'KB', flush=True)
