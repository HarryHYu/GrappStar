"""Read single files out of a large zip on a web server (HTTP range requests), no full download."""
import io, urllib.request, zipfile, time
class Remote(io.RawIOBase):
    def __init__(s, url, chunk=1 << 16):
        s.url, s.pos, s.used = url, 0, 0
        r = s._get("bytes=0-0"); s.size = int(r[1].split("/")[-1]); s.buf = (0, b"")
    def _get(s, rng):
        for k in range(5):
            try:
                q = urllib.request.Request(s.url, headers={"Range": rng, "User-Agent": "ground-eye-fetch"})
                with urllib.request.urlopen(q, timeout=60) as f:
                    d = f.read(); s.used += len(d); return d, f.headers.get("Content-Range")
            except Exception:
                if k == 4: raise
                time.sleep(2 * (k + 1))
    def seekable(s): return True
    def readable(s): return True
    def seek(s, o, w=0): s.pos = o if w == 0 else s.pos + o if w == 1 else s.size + o; return s.pos
    def tell(s): return s.pos
    def read(s, n=-1):
        if n < 0: n = s.size - s.pos
        n = max(0, min(n, s.size - s.pos))
        if not n: return b""
        a, d = s.buf
        if not (a <= s.pos and s.pos + n <= a + len(d)):
            m = max(n, 1 << 16); d = s._get(f"bytes={s.pos}-{min(s.pos + m, s.size) - 1}")[0]; a = s.pos; s.buf = (a, d)
        out = d[s.pos - a:s.pos - a + n]; s.pos += len(out); return out
def open_zip(url): r = Remote(url); return r, zipfile.ZipFile(r)
