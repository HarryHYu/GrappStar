"""python3 site/src/check.py   Looks through the finished site. Prints one line for each fault; the last line says how many there are."""
import builtins,glob,json,re,os,sys
sys.dont_write_bytecode=True
faults=0
def print(*a):                                                             # every line but the last one is a fault
    global faults; faults+=1; builtins.print(*a)
from html.parser import HTMLParser
S=os.path.dirname(os.path.dirname(os.path.realpath(__file__)))+'/'
ids={}
pages=[f for f in os.listdir(S) if f.endswith('.html')]
for f in pages:
    t=open(S+f).read();ids[f]=re.findall(r'\bid="([^"]+)"',t)
    d={i for i in ids[f] if ids[f].count(i)>1}
    if d: print(f,'double id',d)
VOID={'img','br','meta','link','input','hr','source','path','circle'}
class P(HTMLParser):
    def __init__(s): super().__init__();s.st=[];s.h=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if t not in VOID: s.st.append(t)
        if t=='img' and 'alt' not in a: print(s.f,'img no alt',a)
        if re.fullmatch('h[1-6]',t): s.h.append(int(t[1]))
    def handle_startendtag(s,t,a): pass
    def handle_endtag(s,t):
        if t in VOID: return
        if not s.st or s.st[-1]!=t: print(s.f,'nesting',t,s.st[-3:],s.getpos())
        else: s.st.pop()
missing=set()
SHEETS=json.loads(re.search(r'export default (.*);',open(S+'js/data-sheets.js').read(),re.S).group(1));opened=set()
for f in pages:
    t=open(S+f).read();p=P();p.f=f;p.feed(t)
    if p.h.count(1)!=1: print(f,'h1',p.h.count(1))
    for a,b in zip(p.h,p.h[1:]):
        if b>a+1: print(f,'heading jump',a,b)
    for u in re.findall(r'(?:href|src|data-src|data-small|data-still|data-poster|srcset|poster)="([^"]+)"',t):
        if u.startswith(('http','data:')): 
            if u.startswith('http') and not re.search(r'<a href="'+re.escape(u)+r'"[^>]*rel="[^"]*noopener',t): print(f,'outside link without noopener',u)
            continue
        path,_,h=u.partition('#');q=path or f
        if '?' in u or u.startswith('/'): print(f,'address does not work in a frame',u)
        if h.startswith('sheet-') and h[6:] in SHEETS: opened.add(h[6:]);h=''
        if not os.path.exists(S+q): missing.add(q)
        elif h and h not in ids.get(q,[]): print(f,'no anchor',u)
    txt=re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>',' ',t,flags=re.S)
    for w in ('\u2014','\u2013','revolution','first ever','the only','cutting','seamless','N/A','undefined'):
        if w in txt.lower(): print(f,'word',w,txt.lower().split(w)[0][-50:])
    for m in re.findall(r"\b(?:first|only one|tells you)\b.{0,50}",txt): print('  first?',f,m) if '-w' in sys.argv else None
if missing: print('missing',sorted(missing))
# ---- the paper sheets: pictures inside the site, no PDF anywhere
def webp(f):                                                               # width and height out of the file itself
    b=open(f,'rb').read(40)
    if b[12:16]==b'VP8 ': return [int.from_bytes(b[26:28],'little')&16383,int.from_bytes(b[28:30],'little')&16383]
    if b[12:16]==b'VP8X': return [int.from_bytes(b[24:27],'little')+1,int.from_bytes(b[27:30],'little')+1]
    n=int.from_bytes(b[21:25],'little');return [(n&16383)+1,(n>>14&16383)+1]
leaves=set()
for n,d in SHEETS.items():
    if n not in opened: print('sheet that no page opens',n)
    for i in range(0,len(d['pages']),4):
        four=d['pages'][i:i+4];size=[four[0][0],four[0][1]*len(four)];q=f'papers/{n}-{i//4+1:02d}.webp';leaves.add(q)
        if not os.path.exists(S+q): print('sheet page missing',q)
        elif webp(S+q)!=size: print('sheet page has another size',q,webp(S+q),size)
if len(SHEETS)!=9: print('sheets',len(SHEETS))
for q in glob.glob(S+'papers/*'):
    if q[len(S):] not in leaves: print('not a sheet page',q[len(S):])
every=[os.path.join(r,x) for r,_,fs in os.walk(S) for x in fs if '__pycache__' not in r]
for q in every:
    if q.lower().endswith('.pdf'): print('PDF in the site',q[len(S):])
    if q.endswith(('.html','.js','.css')) and re.search(r'\.pdf\b',re.sub(r'https?://[^\s"<]+|docs/[^\s"<,]+|kedge/[^\s"<,]+','',open(q).read()),re.I): print('names a PDF',q[len(S):])
paper=sum(os.path.getsize(q) for q in glob.glob(S+'papers/*'))
if paper>5_600_000: print('sheets too heavy',paper)
if len(every)>=250: print('too many files',len(every))
# ---- what a sandboxed frame refuses
for f in pages:
    t=open(S+f).read()
    for m in re.findall(r'<script[^>]*type="module"[^>]*src="[^"]*"',t): print(f,'a module from a file does not load in a frame',m)
def whole(f):                                                              # a film cut off while it was made has no index ("moov"), or its last block is too long
    b=open(f,'rb').read(); i=0; seen=set()
    while i+8<=len(b):
        n=int.from_bytes(b[i:i+4],'big'); seen.add(b[i+4:i+8])
        if n==1: n=int.from_bytes(b[i+8:i+16],'big')
        if n<8 or i+n>len(b): return False
        i+=n
    return {b'moov',b'mdat'}<=seen and i==len(b)
for q in every:
    if q.endswith('.mp4') and (not whole(q) or '.new' in q): print('film is not whole',q)
for q in glob.glob(S+'js/*.js')+glob.glob(os.path.dirname(S[:-1])+'/site_sources/scene/*.js')+glob.glob(os.path.dirname(S[:-1])+'/site_sources/scene/src/*.js'):
    t=re.sub(r'/\*.*?\*/|//[^\n]*','',open(q).read(),flags=re.S)
    for m in re.findall(r'\b(?:alert|confirm|prompt|print|eval)\(|window\.open|pushState|replaceState|new Worker|document\.cookie|localStorage|sessionStorage|clipboard',t): print(q[len(S):],'not possible in a frame:',m)
for m in re.findall(r'mask[\w-]*:[^;}]*url\((?!["\']?data:)[^)]*\)',open(S+'css/site.css').read()): print('mask from a file does not load in a frame',m)
# ---- the guesses of the first tests are those of the signed list, and a measured value does not stay out of its box
L=os.path.dirname(S[:-1])+'/docs/report/predictions/'
if os.path.exists(L+'predictions.csv'):
    import csv
    G={r['id']:r for r in csv.DictReader(open(L+'predictions.csv'))}; done={r['id'] for r in csv.DictReader(open(L+'measured.csv'))} if os.path.exists(L+'measured.csv') else set()
    t=open(S+'next.html').read(); rows=re.findall(r'<tr data-guess="([^"]+)">.*?<b>([\d.]+) ([\w ]+)</b></td><td>([\d.]+) to ([\d.]+)</td><td class="box">(.*?)</td>',t)
    if len(rows)!=t.count('data-guess=') or not rows: print('next.html: a guess I cannot read')
    for i,b,u,lo,hi,box in rows:
        g=G.get(i)
        if not g or g['unit']!=u or [float(x) for x in (b,lo,hi)]!=[float(g[k]) for k in ('best','low','high')]: print('next.html: not the guess of the list',i)
        if any(r['replaces']==i for r in G.values()): print('next.html: this guess was replaced',i)
        if i in done and 'not measured' in box: print('next.html: measured, but the box is empty',i)
import bundle
for q,t in bundle.files().items():
    if not os.path.exists(S+q) or open(S+q).read()!=t: print('older than its sources, run build.py:',q)
for r,_,fs in os.walk(S):
    for x in fs:
        if x.endswith(('.html','.js','.css','.md','.svg','.txt')) and '/vendor' not in r:
            s=open(os.path.join(r,x),errors='replace').read()
            for w in ('\u2014','\u2013'):
                if w in s.lower(): print('DASH',os.path.join(r,x)[len(S):],repr(w))
builtins.print(f'{len(pages)} pages, {sum(len(d['pages']) for d in SHEETS.values())} sheet pages in {len(leaves)} pictures {paper/1e6:.2f} MB, {len(every)} files {sum(map(os.path.getsize,every))/1e6:.1f} MB; faults: {faults}')
sys.exit(bool(faults))
