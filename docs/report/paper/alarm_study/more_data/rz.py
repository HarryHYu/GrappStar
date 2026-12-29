import io, zipfile, urllib.request, sys
UA={"User-Agent":"generic-research-client/1.0"}
class Remote(io.RawIOBase):
    def __init__(s,url):
        s.url=url; s.pos=0
        r=urllib.request.urlopen(urllib.request.Request(url,headers={**UA,"Range":"bytes=0-0"}),timeout=60); s.size=int(r.headers["Content-Range"].split("/")[1])
        s.cache=(0,b"")
    def seek(s,o,w=0): s.pos = o if w==0 else (s.pos+o if w==1 else s.size+o); return s.pos
    def tell(s): return s.pos
    def seekable(s): return True
    def readable(s): return True
    def read(s,n=-1):
        if n<0: n=s.size-s.pos
        a,b=s.cache
        if not (a<=s.pos and s.pos+n<=a+len(b)):
            m=min(max(n,1<<18),s.size-s.pos)
            for k in range(3):
                try:
                    r=urllib.request.urlopen(urllib.request.Request(s.url,headers={**UA,"Range":f"bytes={s.pos}-{s.pos+m-1}"}),timeout=60); s.cache=(s.pos,r.read()); break
                except Exception as e: err=e
            else: raise err
            a,b=s.cache
        out=b[s.pos-a:s.pos-a+n]; s.pos+=len(out); return out
