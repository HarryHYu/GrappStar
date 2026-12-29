#!/usr/bin/env python3
"""Gets the few small tables of the ARTEMIS rover from the RoBivaL data corpus (13 GB; only what is used is loaded, about 5 MB).
    python3 fetch_robival.py FOLDER            checks every file against robival.sha256
    python3 fetch_robival.py FOLDER --write    writes that list anew
RoBivaL data corpus, Backe et al. (DFKI and Hochschule Osnabrueck), Zenodo 2024, https://doi.org/10.5281/zenodo.12547116 , CC BY 4.0.
Never put the files into git."""
import hashlib
import io
import os
import sys
import urllib.request
import zipfile

URL = "https://zenodo.org/records/12547116/files/data.zip?download=1"
UA = {"User-Agent": "generic-research-client/1.0"}
FILES = ("bogie_dispatcher.motion_status.csv", "gnss.solution.csv")
HERE = os.path.dirname(os.path.abspath(__file__))


class Remote(io.RawIOBase):
    """a zip on a server, read in pieces"""

    def __init__(self, url):
        self.url, self.pos, self.got = url, 0, (0, b"")
        self.size = int(self.ask(0, 0).headers["Content-Range"].split("/")[1])

    def ask(self, a, b):
        for k in range(4):
            try:
                return urllib.request.urlopen(urllib.request.Request(self.url, headers={**UA, "Range": f"bytes={a}-{b}"}), timeout=90)
            except OSError as e:
                err = e
        raise SystemExit(f"Zenodo does not answer: {err}")

    def seek(self, o, w=0):
        self.pos = o if w == 0 else self.pos + o if w == 1 else self.size + o
        return self.pos

    def tell(self):
        return self.pos

    def seekable(self):
        return True

    def readable(self):
        return True

    def read(self, n=-1):
        n = self.size - self.pos if n < 0 else n
        a, b = self.got
        if not (a <= self.pos and self.pos + n <= a + len(b)):
            m = min(max(n, 1 << 18), self.size - self.pos)
            self.got = (self.pos, self.ask(self.pos, self.pos + m - 1).read())
            a, b = self.got
        out = b[self.pos - a:self.pos - a + n]
        self.pos += len(out)
        return out


def main(folder, write=False):
    z = zipfile.ZipFile(Remote(URL))
    want = sorted((i for i in z.infolist() if not i.is_dir() and i.filename.split("/")[-1] in FILES and "/artemis/" in i.filename
                   and i.filename.split("/")[-4] in ("tensile_force", "straight_travel")), key=lambda i: i.filename)
    sums = {}
    for i in want:
        name = "/".join(i.filename.split("/")[-4:])
        out = os.path.join(folder, name)
        if not os.path.exists(out) or os.path.getsize(out) != i.file_size:     # also repairs a half-written file
            os.makedirs(os.path.dirname(out), exist_ok=True)
            data = z.read(i)
            with open(out + ".part", "wb") as f:
                f.write(data)
            os.replace(out + ".part", out)
        with open(out, "rb") as f:
            sums[name] = hashlib.sha256(f.read()).hexdigest()
    lst = os.path.join(HERE, "robival.sha256")
    if write:
        open(lst, "w").write("".join(f"{h}  {n}\n" for n, h in sums.items()))
    else:
        known = dict(reversed(line.split(None, 1)) for line in open(lst).read().splitlines())
        bad = [n for n, h in sums.items() if known.get(n) != h]
        if bad or len(known) != len(sums):
            raise SystemExit(f"Not the files this study used: {len(bad)} differ, {len(sums)} here, {len(known)} expected.")
    print(len(sums), "files, checked")


if __name__ == "__main__":
    main(sys.argv[1], "--write" in sys.argv)
