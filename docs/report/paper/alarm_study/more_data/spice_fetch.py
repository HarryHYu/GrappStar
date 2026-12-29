import sys, zipfile, re, os, hashlib
sys.path.insert(0, sys.argv[1])
from rz import Remote
for t in sys.argv[3:]:
    z = zipfile.ZipFile(Remote("https://zenodo.org/records/13970078/files/trajectory_%s.zip?download=1" % t))
    for i in z.infolist():
        if re.search(r"(wodo|mocap)_data\.csv$", i.filename) and "spad" in i.filename:
            b = z.read(i)
            name = t + "_" + i.filename.replace("/", "_")
            open(os.path.join(sys.argv[2], name), "wb").write(b)
            print(hashlib.sha256(b).hexdigest(), "trajectory_%s.zip" % t, i.filename, len(b), flush=True)
    print("done", t, flush=True)
