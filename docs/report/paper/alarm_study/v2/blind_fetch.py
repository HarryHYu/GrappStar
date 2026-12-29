import sys, zipfile, os, hashlib
sys.path.insert(0, sys.argv[1])
from rz import Remote
z = zipfile.ZipFile(Remote("https://zenodo.org/records/12547116/files/data.zip?download=1"))
for i in z.infolist():
    p = i.filename.split("/")
    if len(p) == 5 and p[1] in ("sill_crossing", "turn_around", "obstacle_avoidance") and p[2] == "artemis" and p[4] in ("gnss.solution.csv", "bogie_dispatcher.motion_status.csv"):
        out = os.path.join(sys.argv[2], *p[1:])
        if os.path.exists(out) and os.path.getsize(out) == i.file_size:
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        b = z.read(i)
        open(out + ".part", "wb").write(b)
        os.replace(out + ".part", out)
        print(hashlib.sha256(b).hexdigest(), "/".join(p[1:]), flush=True)
print("done", flush=True)
