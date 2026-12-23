"""Puts the shared head, menu and foot round the pages in src/pages and writes them one folder up.
python3 site/src/build.py [page ...]   Nothing else is needed: the site itself has no build step to view."""
import os, re, sys
W = os.path.dirname(os.path.realpath(__file__)); S = os.path.dirname(W) + '/'
NAV=[('dart','Dart'),('launcher','Launcher'),('proof','Proof'),('why','Why'),('build','Build'),('next','Next'),('try','Try it')]
FLOW=[('index','Home',''),('dart','The dart','160 mm long, 255 g, and it has to stand up by itself.'),('launcher','The launcher','One motor draws, fires and winds in.'),('proof','What is proven','What was checked, what broke, and what nobody has tested yet.'),
('why','Who needs it','The problem, the people who have it, and who came close before.'),('build','Build it','The print files in order, the price of the parts, the safety limits.'),('next','What comes next','Six tests, a next version that may not throw at all, and the points where we would stop.'),('try','Try the numbers','Pick springs, soil, weight and slope. The project\'s own formulas answer.')]
have=lambda f: os.path.exists(S+f)
FACT=dict(re.findall(r'^(\w+) = (.*?)\s*$',open(f'{W}/facts.txt').read(),re.M))
FILMS=['cut15','a_draw','b_shot','c_flight','d_righting','e_drills','f_pull','g_home','h_build_dart','i_build_launcher']                # what the page Films can show
film_there=lambda n: have(f'media/films/{n}.mp4')
# Places that stay hidden until a file is there. Drop media/films/NAME.mp4 and NAME.jpg in and run this program again.
#   <!--film NAME|what it shows|how fast it runs-->     a player; nothing is loaded before it is on the screen
#   <!--loop NAME-->                                    a silent loop behind the head of a page; NAME_small.mp4 is taken on phones
#   <!--pic file|alt|caption-->                         a picture
#   <!--if NAME NAME ...--> text <!--fi-->              text for when one of these films is there; <!--unless ...--> for the opposite
#   {{better.webp,older.webp}} the first that exists    {{=name}} a number out of facts.txt
def poster(n): return next((f'media/films/{n}.{e}' for e in ('jpg','webp') if have(f'media/films/{n}.{e}')),'')
def pic(m):
    f,alt,cap=m.group(1).split('|')
    return f'<figure class="late"><img src="{f}" alt="{alt}" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>' if have(f) else ''
def film(m):
    n,alt,note=(m.group(1).split('|')+['',''])[:3]
    if not film_there(n): return ''
    once='' if n=='cut15' else ' loop'
    return (f'<figure class="late reel"><video data-play data-poster="{poster(n)}" muted{once} playsinline controls preload="none" width="1280" height="720" aria-label="{alt}">'
            f'<source src="media/films/{n}.mp4" type="video/mp4"></video><figcaption><b>Computer picture, calculated, not filmed.</b> <span class="dim">{note}</span></figcaption></figure>')
def loop(m):
    n=m.group(1)
    small=f' data-small="media/films/{n}_small.mp4"' if film_there(n+'_small') else ''
    return f'<video class="bg" data-src="media/films/{n}.mp4"{small} muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video><button class="btn hush" type="button" hidden>Pause</button>' if film_there(n) else ''
if any(map(film_there,FILMS)):
    NAV.insert(2,('films','Films')); FLOW.insert(3,('films','Watch it work','Every step of a mission as a short film, made by the computer.'))
def page(name):
    src=open(f'{W}/pages/{name}.html').read()
    meta=dict(re.findall(r'^@(\w+) (.*)$',src,re.M)); body=re.sub(r'^@\w+ .*\n','',src,flags=re.M)
    body=re.sub(r'<!--(if|unless) ([\w ]+)-->(.*?)<!--fi-->',lambda m:m.group(3) if any(map(film_there,m.group(2).split()))==(m.group(1)=='if') else '',body,flags=re.S)
    body=re.sub(r'<!--pic (.*?)-->',pic,body); body=re.sub(r'<!--film (.*?)-->',film,body); body=re.sub(r'<!--loop (\w+)-->',loop,body)
    body=re.sub(r'\{\{=(\w+)\}\}',lambda m:FACT[m.group(1)],body)
    body=re.sub(r'\{\{(.*?)\}\}',lambda m:next((f for f in m.group(1).split(',') if have(f)),m.group(1).split(',')[-1]),body)
    cur=lambda n:' aria-current="page"' if n==name else ''
    nav=''.join(f'<li><a href="{n}.html"{cur(n)}>{t}</a></li>' for n,t in NAV)
    i=[f[0] for f in FLOW].index(name); nx=FLOW[(i+1)%len(FLOW)]
    ftxt=nx[2] or 'Back to the beginning.'
    tit='GrappStar' if name=='index' else meta['title']+', GrappStar'
    html=f'''<!DOCTYPE html>
<html lang="en" class="nojs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tit}</title>
<meta name="claude:search" content="{meta['search']}">
<meta name="description" content="{meta['desc']}">
<meta name="theme-color" content="#141210">
<link rel="icon" href="media/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/fonts.css">
<link rel="stylesheet" href="css/site.css">
{meta.get('head','')}
</head>
<body class="p-{name}" data-kg="{FACT['launcher_kg']}" data-ready="{FACT['launcher_ready_kg']}">
<a class="skip" href="#main">Skip to the text</a>
<header class="bar">
  <a class="name" href="index.html"{cur('index')}>GrappStar</a>
  <button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav id="nav" aria-label="Pages"><ul>{nav}</ul></nav>
  <div class="tow" aria-hidden="true"></div>
</header>
<main id="main">
{body.strip()}
</main>
<footer class="foot sky">
  <a class="nextup" href="{nx[0]}.html"><span class="dim">{ftxt}</span><b>{nx[1]}</b></a>
  <div class="hole" aria-hidden="true"></div>
  <div class="cols">
    <div class="small dim m"><p>State of 23 December 2026. No complete machine exists yet, nothing of this version has been fired, and no drill of it has been in soil. Hollow figures on this site are calculated, solid ones are real.</p><p>Pictures are rendered from the drawings. Built with the help of AI.</p></div>
    <ul class="small">{''.join(f'<li><a href="{n}.html">{t}</a></li>' for n,t in NAV[:len(NAV)//2])}</ul>
    <ul class="small">{''.join(f'<li><a href="{n}.html">{t}</a></li>' for n,t in NAV[len(NAV)//2:])}<li><a href="proof.html#made">How it was made</a></li></ul>
  </div>
</footer>
<script type="module" src="js/site.js"></script>
{meta.get('script','')}
</body>
</html>
'''
    assert '\u2014' not in html and '\u2013' not in html, name
    open(S+name+'.html','w').write(html); return len(html)
for f in sorted(os.listdir(W+'/pages')):
    if f=='films.html' and not any(map(film_there,FILMS)):              # an empty page would help nobody
        if have(f): os.remove(S+f)
        continue
    if f.endswith('.html') and (len(sys.argv)<2 or f[:-5] in sys.argv[1:]): print(f,page(f[:-5]))
