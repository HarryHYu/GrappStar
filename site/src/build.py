"""Puts the shared head, menu and foot round the pages in src/pages and writes them one folder up.
python3 site/src/build.py [page ...]
Also makes the plain scripts in app/ (bundle.py) and, when a sheet has changed, its page pictures in papers/ (needs pdftoppm
and PIL then). To view the site nothing has to be run. Run it after every change in src/, js/ or site_sources/scene/."""
import base64,glob, hashlib, json, os, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True
W = os.path.dirname(os.path.realpath(__file__)); S = os.path.dirname(W) + '/'; ROOT = os.path.dirname(os.path.dirname(W)) + '/'
import bundle, tables

# the paper sheets: name in the address (#sheet-NAME) : (its PDF in the repository, title, small picture on the build page)
SHEETS = {
    'know-your-machine': ('docs/learn/KNOW_YOUR_MACHINE.pdf', 'Know your machine', 'know'),
    'test-sheets': ('testkit/protocols/ALL_SHEETS.pdf', 'Test sheets', 'tests'),
    'mounting-sheet': ('docs/rover/MOUNTING_SHEET.pdf', 'The launcher on the rover', 'mount'),
    'test-day-card': ('docs/safety/TEST_DAY_CARD_HAND.pdf', 'Test day card', 'day'),
    'table-test': ('docs/next_version/which_way/DOES_IT_DIG_IN.pdf', 'Does the small scoop bite?', 'weekend'),
    'hazards': ('docs/safety/HAZARD_ANALYSIS.pdf', 'What can go wrong', 'hazard'),
    'wheels-in-sand': ('docs/next_version/wheels_first/one_page/WHEELS_IN_SAND.pdf', 'Small wheels in dry sand', ''),      # no small picture: a link in the text opens it
    'how-hard': ('docs/report/HOW_HARD_TO_PULL.pdf', 'How hard must I pull?', ''),
    'is-it-normal': ('docs/report/is_it_normal/IS_IT_NORMAL.pdf', 'Is my number normal?', ''),
}
LONG, QUALITY, STACK = 1500, 52, 4                                                  # height of an upright page in pixels, WebP quality


def sheet_pages():
    """The pages of each sheet as pictures, made again only when its PDF is another one. js/data-sheets.js tells the viewer their sizes."""
    note = S + 'js/data-sheets.js'
    old = json.loads(re.search(r'export default (.*);', open(note).read(), re.S).group(1)) if os.path.exists(note) else {}
    new = {}
    for name, (pdf, title, thumb) in SHEETS.items():
        made = sorted(glob.glob(f'{S}papers/{name}-[0-9][0-9].webp')); was = old.get(name, {})
        if not os.path.exists(ROOT + pdf):                                # the site alone, without the project round it
            new[name] = was; continue
        mark = hashlib.sha256(open(ROOT + pdf, 'rb').read()).hexdigest()[:12]
        if was.get('from') == mark and len(made) == -(-len(was['pages']) // STACK) and (not thumb or os.path.exists(f'{S}media/paper-{thumb}.webp')):
            new[name] = dict(was, title=title); continue
        from PIL import Image
        for f in made: os.remove(f)
        os.makedirs(S + 'papers', exist_ok=True); sizes, leaves = [], []
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['pdftoppm', '-r', '200', '-png', ROOT + pdf, tmp + '/p'], check=True)
            for i, f in enumerate(sorted(glob.glob(tmp + '/p*.png'))):
                im = Image.open(f).convert('RGB')
                k = LONG / im.height if im.height >= im.width else LONG * 1.15 / im.width   # a sheet that lies on its side
                if i == 0 and thumb:
                    t = max(424 / im.width, 600 / im.height)              # the small picture shows its left part
                    im.resize((round(im.width * t), round(im.height * t)), Image.LANCZOS).crop((0, 0, 424, 600)).save(f'{S}media/paper-{thumb}.webp', quality=80, method=6)
                im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
                leaves.append(im); sizes.append(list(im.size))
            for i in range(0, len(leaves), STACK):                         # four pages in one picture: fewer files, and the viewer shows one at a time
                four = leaves[i:i + STACK]; w, h = four[0].size
                assert all(p.size == (w, h) for p in four), name
                sheet = Image.new('RGB', (w, h * len(four)))
                for k, p in enumerate(four): sheet.paste(p, (0, h * k))
                sheet.save(f'{S}papers/{name}-{i // STACK + 1:02d}.webp', quality=QUALITY, method=6)
        new[name] = {'title': title, 'pages': sizes, 'from': mark}
        print(name, len(sizes), 'pages,', sum(os.path.getsize(f) for f in glob.glob(f'{S}papers/{name}-*.webp')) // 1024, 'KB')
    text = '// Made by src/build.py: the pages of the paper sheets, width and height in pixels.\nexport default ' + json.dumps(new, separators=(',', ':')) + ';\n'
    if not os.path.exists(note) or open(note).read() != text: open(note, 'w').write(text)
    return new
SHEET = sheet_pages()
def anchor_sum():
    """js/data-anchor.js: numbers and sum of "Will an anchor free my rover?", word for word out of the project's own page. That one reads every number from its source and has its own tests."""
    src, to = ROOT + 'docs/next_version/which_way/anchor_page/WILL_AN_ANCHOR_HELP.html', S + 'js/data-anchor.js'
    if not os.path.exists(src): return                                    # the site alone, without the project round it
    m = re.search(r'const D = .*?(?=if \(typeof document)', open(src).read(), re.S)
    assert m, 'WILL_AN_ANCHOR_HELP.html is built in another way'
    text = '// Made by src/build.py out of docs/next_version/which_way/anchor_page/WILL_AN_ANCHOR_HELP.html. Do not edit.\n' + m[0].strip() + '\nexport { D, answer };\n'
    if not os.path.exists(to) or open(to).read() != text: open(to, 'w').write(text)
anchor_sum()
def wheel_page():
    """wheels-in-sand.html: the project's own small calculator, with a way back"""
    src, to = ROOT + 'docs/next_version/wheels_first/one_page/WHEELS_IN_SAND_calculator.html', S + 'wheels-in-sand.html'
    if not os.path.exists(src): return
    t = open(src).read(); a = '</style></head><body>'; assert t.count(a) == 1
    t = t.replace(a, a + '\n<p><a href="rescue/index.html" style="display:inline-block;padding:10px 0;color:#111">Back to GrappStar</a></p>').replace('How to test your own rover, and all sources: WHEELS_IN_SAND.pdf.', 'How to test your own rover, and all sources: <a href="next.html#sheet-wheels-in-sand" style="color:#111">the paper</a>.').replace('The sheet WHEELS_IN_SAND.pdf has', 'The paper "Small wheels in dry sand" has')
    t = t.replace('</style></head>', '</style>\n<meta name="description" content="Will a small rover get stuck in dry sand? A calculator from tests that others published.">\n<meta property="og:title" content="Small wheels in dry sand">\n<meta property="og:description" content="A calculator from tests that others published.">\n<meta property="og:image" content="media/press/grappstar-dart-holding.jpg">\n<meta name="twitter:card" content="summary_large_image">\n</head>')
    if not os.path.exists(to) or open(to).read() != t: open(to, 'w').write(t)
# wheel_page(): the small calculator is no page of its own any more, its address leads on (MOVED)
bundle.write()
NAV=[('help','Help us'),('dart','Dart'),('launcher','Launcher'),('proof','Proven?'),('why','Why'),('build','Build'),('next','Next')]
MENU=['dart','launcher','proof','why','help']           # in the bar of the old pages; the rest is at the foot
FLOW=[('index','Home',''),('dart','The dart','160 mm long, 255 g, and it has to stand up by itself.'),('launcher','The launcher','One motor draws, fires and winds in.'),('proof','What is proven','What was checked, what broke, and what nobody has tested yet.'),
('why','Who needs it','The problem, the people who have it, and who came close before.'),('build','Build it','The print files in order, the price of the parts, the safety limits.'),('next','What comes next','Four small tests first, then the machine, and three ways to do better.')]
have=lambda f: os.path.exists(S+f)
FACT=dict(re.findall(r'^(\w+) = (.*?)\s*$',open(f'{W}/facts.txt').read(),re.M))
FILMS=['cut15','cut60','a_draw','b_shot','c_flight','d_righting','e_drills','f_pull','g_home','h_build_dart','i_build_launcher']                # what the page Films can show
film_there=lambda n: have(f'media/films/{n}.mp4')
# Places that stay hidden until a file is there. Drop media/films/NAME.mp4 and NAME.jpg in and run this program again.
#   <!--film NAME|what it shows|how fast it runs-->     a player; nothing is loaded before it is on the screen
#   <!--wide NAME|what it shows|title|text-->            the same film as wide as the window, with a title and a text under it
#   <!--loop NAME-->                                    a silent film behind the head of a page; NAME_small.mp4 is taken on phones.
#   <!--loop NAME once-->                               one that does not run in a circle: it stops on its last picture for a while
#   <!--parts dart|ids of the main ones-->              the buttons with the names of all parts, from site_sources/scene/src/pieces.js
#   <!--loop NAME once wide-->                          not on phones held upright: there the picture alone says it
#   <!--pic file|alt|caption-->                         a picture
#   <!--shot file|alt|id|viewBox|what it shows-->       a picture, or until it is there the drawing with this id (js/next-page.js)
#   <!--if NAME NAME ...--> text <!--fi-->              text for when one of these films is there; <!--unless ...--> for the opposite
#   {{better.webp,older.webp}} the first that exists    {{=name}} a number out of facts.txt
def poster(n): return next((f'media/films/{n}.{e}' for e in ('jpg','webp') if have(f'media/films/{n}.{e}')),'')
def size(f):                                                              # of a WebP picture, so that the page keeps its place free
    b=open(S+f,'rb').read(30); k=b[12:16]; n=lambda i,l: int.from_bytes(b[i:i+l],'little')
    return (n(24,3)+1,n(27,3)+1) if k==b'VP8X' else ((n(21,4)&0x3fff)+1,(n(21,4)>>14&0x3fff)+1) if k==b'VP8L' else (n(26,2)&0x3fff,n(28,2)&0x3fff)
def pic(m):
    f,alt,cap=m.group(1).split('|')
    return f'<figure class="late"><img src="{f}" alt="{alt}" width="{size(f)[0]}" height="{size(f)[1]}" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>' if have(f) else ''
def shot(m):                                                              # a picture, or the drawing with this id until the picture is there
    f,alt,i,box,salt=m.group(1).split('|')
    return pic(re.match('(.*)',f'{f}|{alt}|Computer picture, not a photograph. Nobody has done this test yet.')) if have(f) else f'<svg class="draw" id="{i}" viewBox="{box}" role="img" aria-label="{salt}"></svg>'
MADE={'o_scoop_cut':'Animation from our own calculation, not a test. No second calculation has checked it.',
      'p_drill_cut':'Animation from our own calculation, not a test. It shows a good case: in loose, freshly dug soil the drills get all the way in in 0 to 54 of 100 tries, by our guesses.',
      'r_two_grounds':'Animation from our own calculation, not a test. It follows the kinder of our two sums. All the way in: 0 to 54 of 100 tries in freshly dug soil, 0 to about 16 of 100 in settled garden soil; both rest on a guess about the first 5 cm.'}          # what stands under a film; all others:
made=lambda n: MADE.get(n,'Computer picture from a calculation. Not filmed, not a test.')
def film(m):
    n,alt,note=(m.group(1).split('|')+['',''])[:3]
    if not film_there(n): return ''
    once='' if n in ('cut15','cut60') else ' loop'
    return (f'<figure class="late reel"><video data-play{'="ask"' if n=='cut60' else ''} data-poster="{poster(n)}"{f' poster="{poster(n)}"' if n=='cut15' else ''} muted{once} playsinline controls preload="none" width="1280" height="720" aria-label="{alt}">'
            f'<source src="media/films/{n}.mp4" type="video/mp4"></video><figcaption><b>{made(n)}</b> <span class="dim">{note}</span></figcaption></figure>')
def wide(m):
    n,alt,title,text=(m.group(1).split('|')+['',''])[:4]
    if not film_there(n): return ''
    return (f'<section class="wide plastic"><video data-play data-poster="{poster(n)}"{f' poster="{poster(n)}"' if n=='k_glass' else ''} muted loop playsinline controls preload="none" width="1280" height="720" aria-label="{alt}"><source src="media/films/{n}.mp4" type="video/mp4"></video>'
            f'<div class="say3"><h2>{title}</h2><p>{text} <span class="dim">{made(n)}</span></p></div></section>')
def parts(m):
    of,main=m.group(1).split('|'); main=main.split()
    js=lambda t: re.sub(r"\\(.)",r"\1",t)
    all_={i:(js(n),js(w)) for i,n,w in re.findall(r"^\s*"+of[0].upper()+r"\('(\w+)', '((?:[^'\\]|\\.)*)', '((?:[^'\\]|\\.)*)'",open(bundle.X+'scene/src/pieces.js').read(),re.M)}
    assert all(i in all_ for i in main), (of,main,list(all_))
    b=lambda i:f'<button type="button" data-id="{i}" data-what="{all_[i][1]}" aria-pressed="false"{"" if i in main else " hidden"}>{all_[i][0]}</button>'
    return ''.join(map(b,main+[i for i in all_ if i not in main]))+f'<button class="more" type="button" aria-expanded="false">All {len(all_)} parts</button>'
def loop(m):
    n,end=m.group(1),' data-once' if m.group(2) else ' loop'
    small=' data-wide' if m.group(3) else f' data-small="media/films/{n}_small.mp4"' if film_there(n+'_small') else ''
    return f'<video class="bg" data-src="media/films/{n}.mp4"{small} muted{end} playsinline preload="none" aria-hidden="true" tabindex="-1"></video><button class="btn hush" type="button" hidden>Pause</button>' if film_there(n) else ''
if any(map(film_there,FILMS)):
    NAV.insert(2,('films','Films')); FLOW.insert(3,('films','Watch it work','Every step of a mission as a short film, made by the computer.'))
def quiet(html):
    """What a visitor without JavaScript gets: the film's picture as a link to it, a sentence for each empty drawing, no dead controls."""
    html=re.sub(r'(<video data-play(?:="ask")? data-poster="([^"]+)"[^>]*aria-label="([^"]*)"[^>]*>\s*<source src="([^"]+)"[^>]*></video>)',r'\1<noscript><a href="\4"><img src="\2" alt="Play the film: \3" width="1280" height="720" loading="lazy" style="width:100%"></a></noscript>',html)
    html=re.sub(r'(<svg class="draw[^>]*aria-label="([^"]*)"[^>]*></svg>)',r'\1<noscript><p class="capn">This drawing needs JavaScript. It shows: \2</p></noscript>',html)
    soils=re.findall(r"\bname: '([^']+)'[^}]*?\blo: ([\d.]+)[^}]*?\bhold: ([\d.]+)[^}]*?\bhi: ([\d.]+)",open(S+'js/physics.js').read())
    html=re.sub(r'(<div class="holds[^>]*id="holds">)</div>',lambda m:m.group(1)+'<noscript><ul>'+''.join(f'<li>{n}: about {b} N, somewhere between {a} and {c}</li>' for n,a,b,c in soils if float(b))+'</ul></noscript></div>',html) if soils else html
    return html.replace('</head>',f'<noscript><style>video[data-play],svg.draw:empty,body:not(.p-try) label.c,body:not(.p-try) .seg,.bench .open,.bench .told,.bench .pick,.again,.arrows,.stage,.pick.big,.cap .pick{{display:none!important}}[data-for][hidden]{{display:block!important}}</style></noscript>\n</head>')
FRONT=[('dart','The machine'),('why','Who needs it'),('help','Help us')]
SHORT=dict(dart='Machine',why='Why',help='Help')
# every page ends with the one thing we ask: play, test it on your table, or help
ASK=dict(play=('game/index.html','Play it','and see what stops a rover'),test=('table-test.html','Test it on your table','ten minutes with a toy car, a string and a scale'),help=('help.html','Help us','get it out of the computer and into real sand'))
WANT=dict({'index':'test','table-test':'test','proof':'test','pull-low':'test','films':'play','story':'play','dart':'play','explore':'test'})
def ask(name,up=''):
    u,w,why=ASK[WANT.get(name,'help')]
    if name==u.split('.')[0]: u,w,why=ASK['play' if name=='table-test' else 'test']
    return f'<p class="ask" style="max-width:40em;margin:32px auto;padding:0 20px;font-size:1.125rem"><b>What we want from you:</b> <a href="{up}{u}">{w}</a>, {why}.</p>'
# The picture a shared link shows. Most services want a whole address: write it in facts.txt (site_url = https://.../) once the site is online.
SHARE='media/press/grappstar-dart-holding.jpg'
def share(name,tit,desc,up=''):
    base=FACT.get('site_url','') or up
    return (f'<meta property="og:type" content="website">\n<meta property="og:title" content="{tit}">\n<meta property="og:description" content="{desc}">\n'
            f'<meta property="og:image" content="{base}{SHARE}">\n<meta property="og:image:alt" content="Computer picture: the dart holding in dark soil">\n<meta name="twitter:card" content="summary_large_image">')
def front(name,meta,body,tit):
    """the four pages a stranger meets first: their own light frame, css/front.css and a few lines of script, nothing else"""
    nav=''.join(f'<a href="{n}.html" aria-label="{t}"{" aria-current=\'page\'" if n==name else ""}><span class="long">{t}</span><span class="short">{SHORT[n]}</span></a>' for n,t in FRONT)
    html=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tit}</title>
<meta name="claude:search" content="{meta['search']}">
<meta name="description" content="{meta['desc']}">
<meta name="theme-color" content="#0f0d0c">
<link rel="icon" href="logo.svg" type="image/svg+xml">
{share(name,tit,meta['desc'])}
<link rel="stylesheet" href="css/fonts.css">
<link rel="stylesheet" href="css/front.css">
</head>
<body class="p-{name}">
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><a class="name" href="index.html"><img src="logo.svg" alt="" width="32" height="32">GrappStar</a><nav aria-label="Pages">{nav}</nav></header>
<main id="main">
{body.strip()}
{ask(name)}
</main>
<footer class="foot">
  <nav aria-label="All pages">{''.join(f'<a href="{n if "#" in n else n+".html"}">{t}</a>' for n,t in [('index','Home'),('table-test','Test it on your table'),('dart','The dart'),('launcher','The launcher'),('proof','What is proven'),('why','Who needs it'),('build','Build it'),('next','What comes next'),('data','Open data'),('help.html#press','Press'),('game/index','Play'),('rescue/index','Would it get out?'),('explore/index','Take it apart')])}</nav>
  <p>A student project. No complete machine exists yet, nothing has been fired, and no drill has been in soil. Pictures are rendered from the drawings, not photographs. A student directs and builds; an AI tool made most drawings, programs and sums.</p>
</footer>
<script>{LOOPS}</script>
</body>
</html>
'''
    assert '\u2014' not in html and '\u2013' not in html, name
    open(S+name+'.html','w').write(html); return len(html)
# a loop plays while it is on the screen. With "less motion" set it waits for a tap.
LOOPS="""(function(){var v=[].slice.call(document.querySelectorAll('video[data-loop]'));if(!v.length)return;
var calm=matchMedia('(prefers-reduced-motion: reduce)').matches||(navigator.connection&&navigator.connection.saveData);
if(calm){v.forEach(function(x){x.controls=true});return}
if(!('IntersectionObserver'in window)){v.forEach(function(x){x.autoplay=true;x.play()});return}
var o=new IntersectionObserver(function(es){es.forEach(function(e){var x=e.target;if(e.isIntersecting){var p=x.play();if(p)p.catch(function(){x.controls=true})}else x.pause()})},{threshold:.25});
v.forEach(function(x){o.observe(x)})})();"""
# the long pages: the head, "In short" and the sections named here stay open, every other section lies behind its heading
FOLD=dict(mission=(),dart=(),launcher=(),proof=(),why=(),build=(),next=(),story=(),data=(),films=())
def fold(name,body):
    if name not in FOLD: return body
    out,depth,start,last,n=[],0,0,0,0
    for m in re.finditer(r'<section\b|</section>',body):
        if m.group()!='</section>':
            if depth==0: start=m.start()
            depth+=1; continue
        depth-=1
        if depth: continue
        sec=body[start:m.end()]; out.append(body[last:start]); last=m.end(); n+=1
        tag=sec[:sec.index('>')]; ident=(re.search(r'\bid="([^"]+)"',tag) or [0,''])[1]
        h=re.search(r'<h2([^>]*)>(.*?)</h2>',sec,re.S); words=len(re.sub(r'<svg.*?</svg>|<[^>]+>',' ',sec,flags=re.S).split())
        if n==1 or 'class="inshort' in tag or ('class="bench' in tag and name not in ('dart','launcher')) or ident in FOLD[name] or words<45: out.append(sec); continue
        if h:
            title=re.sub(r'<[^>]+>','',h.group(2)).strip()
            a=h.group(1); a=a.replace('class="','class="vh ') if 'class="' in a else a+' class="vh"'
            sec=sec[:h.start()]+f'<h2{a}>{h.group(2)}</h2>'+sec[h.end():]                     # the heading is in the fold's bar already
        else: title='More'
        out.append(f'<details class="fold"><summary><span>{title}</span></summary>\n{sec}\n</details>')
    out.append(body[last:])
    return ''.join(out)
# a link to a place inside a closed fold opens it; drawings measure themselves again when a fold opens
FOLDS="""<script>(function(){function go(){var i=decodeURIComponent(location.hash.slice(1)),t=i&&document.getElementById(i),d=t&&t.closest('details.fold'),any=0;for(;d;d=d.parentElement.closest('details.fold'))if(!d.open){d.open=true;any=1}if(any)setTimeout(function(){t.scrollIntoView()},60)}
addEventListener('hashchange',go);go();[].forEach.call(document.querySelectorAll('details.fold'),function(d){d.addEventListener('toggle',function(){if(d.open)dispatchEvent(new Event('resize'))})})})();</script>"""
def page(name):
    src=open(f'{W}/pages/{name}.html').read()
    meta=dict(re.findall(r'^@(\w+) (.*)$',src,re.M)); body=re.sub(r'^@\w+ .*\n','',src,flags=re.M)
    body=re.sub(r'<!--(if|unless) ([\w -]+?)-->(.*?)<!--fi-->',lambda m:m.group(3) if any(map(film_there,m.group(2).split()))==(m.group(1)=='if') else '',body,flags=re.S)
    body=re.sub(r'<!--pic (.*?)-->',pic,body); body=re.sub(r'<!--shot (.*?)-->',shot,body); body=re.sub(r'<!--film (.*?)-->',film,body); body=re.sub(r'<!--loop ([\w-]+)( once)?( wide)?-->',loop,body); body=re.sub(r'<!--wide (.*?)-->',wide,body); body=re.sub(r'<!--parts (.*?)-->',parts,body)
    body=re.sub(r'\{\{=(\w+)\}\}',lambda m:FACT[m.group(1)],body)
    body=re.sub(r'\{\{(.*?)\}\}',lambda m:next((f for f in m.group(1).split(',') if have(f)),m.group(1).split(',')[-1]),body)
    body=tables.fill(body)
    if 'front' not in meta: body=fold(name,body)
    cur=lambda n:' aria-current="page"' if n==name else ''
    nav=''.join(f'<li><a href="{n}.html"{cur(n)}>{t}</a></li>' for n,t in NAV if n in MENU)
    at=[f[0] for f in FLOW]; nx=FLOW[(at.index(name)+1)%len(FLOW)] if name in at else FLOW[at.index('proof')]   # a page outside the round leads to Proof
    ftxt=nx[2] or 'Back to the beginning.'
    tit='GrappStar, a student project: an anchor that a stuck rover throws for itself' if name=='index' else meta['title']+', GrappStar'
    if 'front' in meta: return front(name,meta,body,tit)
    html=f'''<!DOCTYPE html>
<html lang="en" class="nojs" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tit}</title>
<meta name="claude:search" content="{meta['search']}">
<meta name="description" content="{meta['desc']}">
<meta name="theme-color" content="#141210">
<link rel="icon" href="logo.svg" type="image/svg+xml">
{share(name,tit,meta['desc'])}
<link rel="stylesheet" href="css/fonts.css">
<link rel="stylesheet" href="css/edges.css">
<link rel="stylesheet" href="css/site.css">
{meta.get('head','')}
</head>
<body class="p-{name}" data-kg="{FACT['launcher_kg']}" data-ready="{FACT['launcher_ready_kg']}">
<a class="skip" href="#main">Skip to the text</a>
<header class="bar">
  <a class="name" href="index.html"{cur('index')}><img src="logo.svg" alt="" width="28" height="28" style="display:inline-block;vertical-align:-6px;margin-right:9px">GrappStar</a>
  <button class="menu" type="button" aria-expanded="false" aria-controls="nav" onclick="var n=document.getElementById('nav'),o=n.classList.toggle('open');this.setAttribute('aria-expanded',o);this.textContent=o?'Close':'Menu'">Menu</button>
  <nav id="nav" aria-label="Pages"><ul>{nav}</ul></nav>
  <div class="tow" aria-hidden="true"></div>
</header>
<main id="main">
{body.strip()}
{ask(name)}
</main>
<footer class="foot sky">
  <a class="nextup" href="{nx[0]}.html"><span class="dim">{ftxt}</span><b>{nx[1]}</b></a>
  <div class="hole" aria-hidden="true"></div>
  <div class="cols">
    <div class="small dim m"><p>State of 29 December 2026. No complete machine exists yet, nothing has ever been fired, and no drill has been in soil. Hollow figures on this site are calculated, solid ones are real.</p><p>Pictures are rendered from the drawings. A student directs and builds; an AI tool made most drawings, programs and sums.</p></div>
    <ul class="small">{''.join(f'<li><a href="{n}.html">{t}</a></li>' for n,t in NAV[:len(NAV)//2])}</ul>
    <ul class="small">{''.join(f'<li><a href="{n}.html">{t}</a></li>' for n,t in NAV[len(NAV)//2:])}<li><a href="proof.html#made">How it was made</a></li><li><a href="story.html">How it got here</a></li><li><a href="data.html">Open data</a></li></ul>
  </div>
</footer>
<script src="app/site.js" data-run="{meta.get('run','')}" defer onerror="document.documentElement.className='broken'"></script>
{meta.get('script','')}
{FOLDS if name in FOLD else ''}
</body>
</html>
'''
    html=quiet(html)
    assert '\u2014' not in html and '\u2013' not in html, name
    open(S+name+'.html','w').write(html); return len(html)
for f in sorted(os.listdir(W+'/pages')):
    if f=='films.html' and not any(map(film_there,FILMS)):              # an empty page would help nobody
        if have(f): os.remove(S+f)
        continue
    if f.endswith('.html') and (len(sys.argv)<2 or f[:-5] in sys.argv[1:]): print(f,page(f[:-5]))

# pages made by other programs or by hand: add what every page needs, so a fresh copy of one cannot lose it
HAND=dict([
 ('game/index.html',('GrappStar: stuck rover, a game','Your rover is stuck. Throw the anchor, drill it in, winch yourself out. A game, not a simulation of the real machine.')),
 ('rescue/index.html',('Would it get out? A stuck rover calculator','Set a rover and the ground and see how many of 100 get out, by our sums. Calculated, not measured.')),
 ('stop_in_time/index.html',('Stop in time: a small rover game','Drive, stop before the wheels dig in, back out. A game, not a simulation of the real machine.')),
 ('explore/index.html',('GrappStar in 3D','Turn the machine and take it apart. A computer model, not a photograph.')),
 ('explore_desk/index.html',('GrappStar desk model in 3D','The desk model, to turn and take apart. A computer model, not a photograph.')),
 ('explore/pull_low.html',('Pull low: how high may the rope leave a stuck rover?','Drag the rope up and down and watch when the rover tips over. Calculated from guesses.')),
 ('explore_rover/index.html',('GrappStar toy rover in 3D','The toy rover, to turn and take apart. A computer model, not a photograph.'))])
# pages that were joined into another: the old address leads on
MOVED={'mission.html':'films.html','machine.html':'dart.html','where.html':'why.html#field','press.html':'help.html#press',
 'drive-back.html':'table-test.html#sand','rescue/teachers.html':'help.html#teachers','where-it-helps/index.html':'pull-low/index.html',
 'pull_low/index.html':'explore/pull_low.html','alarm.html':'proof.html','try.html':'rescue/index.html','wheels-in-sand.html':'rescue/index.html'}
def rem(m): return re.sub(r'([\d.]+)px(?=[/ ;}])',lambda n:f'{float(n[1])/16:.4g}rem',m[0],count=1)
def paper():
    """the short paper, made into one page from its source: drawings inside it, readable on a phone"""
    d='docs/report/paper/where_it_helps/note_2/'
    if not os.path.exists(d+'paper.html'): return
    t=open(d+'paper.html').read()
    t=re.sub(r'<img (?![^>]*alt=)','<img alt="Drawing, explained by the text under it" ',t)
    t=re.sub(r'src="(\w+)\.svg"',lambda m:'src="data:image/svg+xml;base64,'+base64.b64encode(open(d+m[1]+'.svg','rb').read()).decode()+'"',t)
    t=re.sub(r'(?<![/\w.])([\w-]+(\.[\w-]+)+/[\w/.-]+\.pdf)',r'https://\1',t)
    t=t.replace('</body>',ask('pull-low','../')+'</body>') if '</body>' in t else t+ask('pull-low','../')
    t=t.replace('<style>','<meta name="viewport" content="width=device-width,initial-scale=1">\n<meta name="description" content="A draft paper: first lower the line, then strengthen the anchor. A calculation from guesses, nothing tested.">\n<link rel="icon" href="../logo.svg" type="image/svg+xml">\n'+share('','First lower the line, then the anchor','A draft paper about small stuck rovers. Calculated from guesses, nothing tested. For anchors of 20 N or more.','../')+'\n<style>',1)
    t=t.replace('</style>','@media screen{body{font-size:1.0625rem;line-height:1.5;max-width:44rem;margin:0 auto;padding:16px;background:#fff;overflow-wrap:break-word}p{text-align:left}h1{font-size:1.5rem}h2{font-size:1.15rem;margin-top:20px}.by,.cap,figcaption,.ref li{font-size:.9rem}table{display:block;overflow-x:auto;font-size:.85rem}a{text-decoration:underline}}\n</style>\n<p><a href="../index.html">Back to GrappStar</a></p>',1)
    # the limit the paper's own repairs found (note_2/REPAIRS.md), said where the headline is
    lim='<p style="border-left:4px solid #c4481a;padding-left:10px"><b>Read this with it:</b> the line comes before the strength only for an anchor that holds about 20 N or more. At 10 N or less the anchor must first get stronger, and our own dart holds about 6 N in dry sand by our sums. All of it for a rover with a short nose.</p>'
    assert '</h1>' in t
    t=t.replace('</h1>','</h1>\n'+lim,1)
    a='<h2>8. Limits'; assert a in t
    t=t.replace(a,'<p><a href="../table-test.html">Try the tipping part on your kitchen table</a> (ten minutes, a toy car).</p>\n'+a,1)
    os.makedirs(S+'pull-low',exist_ok=True); open(S+'pull-low/index.html','w').write('<main>\n'.join(t.split('<h1>',1)[:1]+['<h1>'+t.split('<h1>',1)[1]])+'\n</main>\n')
def stamp():
    paper()
    for f,(tit,desc) in HAND.items():
        p=S+f
        if not os.path.exists(p): continue
        t=old=open(p).read()
        if FACT.get('site_url'):                                # share pictures need the whole address
            base=FACT['site_url']+(f.rsplit('/',1)[0]+'/' if '/' in f else '')
            t=re.sub(r'(<meta property="og:image" content=")(?!https?:)',lambda m:m[1]+base,t)
        if 'og:title' not in t: t=t.replace('<title>',share('',tit,desc,'../')+'\n<title>',1)
        if '<noscript' not in t:
            t=t.replace('<body>','<body>\n<noscript><p style="position:relative;z-index:99;max-width:32em;margin:0 auto;padding:16px;background:#181513;color:#f4efe8;font:1rem/1.5 system-ui,sans-serif">This page needs JavaScript. <a href="../dart.html" style="color:#E8622C">See the pictures and numbers instead</a>, or go <a href="../index.html" style="color:#E8622C">back to the start</a>.</p></noscript>',1)
        if f!='rescue/index.html' and '<main' not in t:
            t=t.replace('<body>','<body>\n<main style="display:contents">',1)
            i=t.find('<script',t.find('<body>')+6)
            while t[i-1000:i].count('<noscript')>t[i-1000:i].count('</noscript>'): i=t.find('<script',i+1)
            t=t[:i]+'</main>\n'+t[i:]
        if '<h1' not in t: t=t.replace('<body>',f'<body>\n<h1 style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)">{tit}</h1>',1)
        if 'What we want from you' not in t:
            if f=='rescue/index.html': t=t.replace('</main>',ask('rescue','../')+'\n</main>',1)
            elif f.startswith('explore'): t=re.sub(r'(<div id="note">[^<]*)</div>',r'\1 <b>What we want from you:</b> <a href="../table-test.html" style="color:#E8622C">test it on your table</a>.</div>',t,count=1)
        for o,n in MOVED.items():                              # links to a joined page go straight to its new place
            t=t.replace(f'href="../{o}"',f'href="../{n}"').replace(f"'../{o}'",f"'../{n}'")
        t=t.replace('<h3>Stuck for real</h3>','<h3 role="heading" aria-level="2">Stuck for real</h3>')
        if f.split('/')[0] in ('rescue','stop_in_time','pull_low'):      # letters that grow with the reader's own setting
            t=re.sub(r'(?s)<style>.*?</style>',lambda s:re.sub(r'(font-size:|font:\s*(?:\d{3} )?)[\d.]+px[/ ;}]',rem,s[0]),t)
        if t!=old: open(p,'w').write(t); print('stamped',f)
    # no PDF in the site (a framed page cannot open one): the toy rover page names the folder of the lesson sheet
    p=S+'explore_rover/index.html'; g=S+'explore_rover/files/classroom_sheet.pdf'
    if os.path.exists(g):
        t=open(p).read(); t,n=re.subn(r'<a href="files/classroom_sheet\.pdf">[^<]*</a>','<span>Lesson sheet: folder testkit/classroom of the project</span>',t); assert n==1
        open(p,'w').write(t); os.remove(g); print('removed lesson PDF')

def forward():
    for old,new in MOVED.items():
        u='../'*old.count('/')+new; os.makedirs(os.path.dirname(S+old) or S,exist_ok=True)
        open(S+old,'w').write(f'<!DOCTYPE html>\n<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>This page has moved, GrappStar</title><meta http-equiv="refresh" content="0; url={u}"><meta name="description" content="This page is now part of another page."><main><h1>This page has moved</h1><p><a href="{u}">Go on to its new place</a></p></main></html>\n')

stamp()
forward()
