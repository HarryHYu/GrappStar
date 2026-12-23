import re,os,sys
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
for f in pages:
    t=open(S+f).read();p=P();p.f=f;p.feed(t)
    if p.h.count(1)!=1: print(f,'h1',p.h.count(1))
    for a,b in zip(p.h,p.h[1:]):
        if b>a+1: print(f,'heading jump',a,b)
    for u in re.findall(r'(?:href|src|data-src|data-small|data-still|data-poster|srcset|poster)="([^"]+)"',t):
        if u.startswith(('http','data:')): 
            if u.startswith('http'): print('OUT',f,u) if '-o' in sys.argv else None
            continue
        path,_,h=u.partition('#');q=path or f
        if not os.path.exists(S+q): missing.add(q)
        elif h and h not in ids.get(q,[]): print(f,'no anchor',u)
    txt=re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>',' ',t,flags=re.S)
    for w in ('\u2014','\u2013','revolution','first ever','the only','cutting','seamless','N/A','undefined'):
        if w in txt.lower(): print(f,'word',w,txt.lower().split(w)[0][-50:])
    for m in re.findall(r"\b(?:first|only one|tells you)\b.{0,50}",txt): print('  first?',f,m) if '-w' in sys.argv else None
print('missing',sorted(missing))
for r,_,fs in os.walk(S):
    for x in fs:
        if x.endswith(('.html','.js','.css','.md','.svg','.txt')) and '/vendor' not in r:
            s=open(os.path.join(r,x),errors='replace').read()
            for w in ('\u2014','\u2013'):
                if w in s.lower(): print('DASH',os.path.join(r,x)[len(S):],repr(w))
