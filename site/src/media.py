"""Takes the finished pictures and films from docs/media, makes them small enough for the web and puts them into site/media.
Also copies the papers of the build page into site/papers when their source is newer, and makes their small pictures.
python site/src/media.py          needs PIL and pypdf (kedge/.venv has both), ffmpeg and pdftoppm. Then run site/src/build.py: the pages take what is there.
Files that do not exist yet are left out, and the pages then show the older picture or nothing."""
import os, subprocess, tempfile
from PIL import Image
from pypdf import PdfWriter

HERE = os.path.dirname(os.path.realpath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'media')
IN = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'docs', 'media')
# picture in docs/media : (name on the site, width, quality)
PICTURES = {
    'hero': ('photo-hero', 1920, 80), 'hero_tall': ('photo-hero-tall', 1080, 78), 'dart_studio': ('photo-dart', 1920, 90), 'dart_exploded': ('photo-parts', 1800, 82), 'dart_cut': ('photo-cut', 1920, 86), 'flight': ('photo-flight', 1920, 82),
    'drills': ('photo-drills', 1600, 80), 'launcher': ('photo-launcher', 1920, 80), 'launcher_studio': ('photo-launcher-studio', 1600, 84), 'launcher_motor': ('photo-motor', 1600, 80),
    'winch': ('photo-winch', 1600, 80), 'next_concept': ('next-concept', 1800, 82),
}
FILMS = ['cut15', 'turn_dart', 'turn_launcher', 'a_draw', 'b_shot', 'c_flight', 'd_righting', 'e_drills', 'f_pull', 'g_home', 'h_build_dart', 'i_build_launcher', 'loop_dart', 'loop_dart_small']
LIMIT = 2_600_000                                     # bytes for one film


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

# a film that somebody has put into site/media/films by hand stays as it is
os.makedirs(f'{OUT}/films', exist_ok=True)
for name in FILMS:
    a, b = f'{IN}/film/{name}.mp4', f'{OUT}/films/{name}.mp4'
    if os.path.exists(a) and not os.path.exists(b):
        for crf in (23, 26, 29, 32):
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', a, '-an', '-vf', "scale='min(1280,iw)':-2", '-c:v', 'libx264',
                            '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', b], check=True)
            if os.path.getsize(b) < LIMIT:
                break
        print(b, os.path.getsize(b) // 1024, 'KB')
    j, k = f'{IN}/film/{name}.jpg', f'{OUT}/films/{name}.jpg'
    if os.path.exists(j) and not os.path.exists(k):
        im = Image.open(j).convert('RGB')
        im.thumbnail((1280, 1280), Image.LANCZOS)
        im.save(k, quality=80, optimize=True, progressive=True)
        print(k, im.size, os.path.getsize(k) // 1024, 'KB')

# paper on the site : (its source, name of the small picture)
ROOT = os.path.dirname(os.path.dirname(HERE))
PAPERS = {
    'know-your-machine': ('docs/learn/KNOW_YOUR_MACHINE.pdf', 'know', 'GrappStar: know your machine'),
    'test-sheets': ('testkit/protocols/ALL_SHEETS.pdf', 'tests', 'GrappStar: test sheets'),
    'mounting-sheet': ('docs/rover/MOUNTING_SHEET.pdf', 'mount', 'GrappStar: the launcher on the rover'),
    'test-day-card': ('docs/safety/TEST_DAY_CARD.pdf', 'day', 'GrappStar: test day card'),
    'hazards': ('docs/safety/HAZARD_ANALYSIS.pdf', 'hazard', 'GrappStar: what can go wrong'),
    'weekend-test': ('docs/next_version/tests/WEEKEND_TEST.pdf', 'weekend', 'GrappStar: three weekend tests for the next version'),
}
for name, (src, thumb, title) in PAPERS.items():
    a, b = os.path.join(ROOT, src), os.path.join(os.path.dirname(HERE), 'papers', name + '.pdf')
    if not newer(a, b):
        continue
    w = PdfWriter(clone_from=a)                                       # the same pages, with a title a browser tab can show
    w.metadata = {'/Title': title}
    w.write(b)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '110', '-png', '-singlefile', b, tmp + '/p'], check=True)
        im = Image.open(tmp + '/p.png').convert('RGB')
        k = max(424 / im.width, 600 / im.height)                    # a sheet that lies on its side shows its left part
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).crop((0, 0, 424, 600))
        im.save(f'{OUT}/paper-{thumb}.webp', quality=80, method=6)
    print(b, os.path.getsize(b) // 1024, 'KB')
