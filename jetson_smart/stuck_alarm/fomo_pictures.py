"""Gets the camera pictures around EVERY real dig-in (not only the eleven of ../tools/fetch_slip.py).   python3 fomo_pictures.py FOLDER
FOLDER as filled by ../tools/fetch_slip.py. About 4 MB to load for a picture, kept at half size. Never put them into git.
FoMo, Norlab, Universite Laval, CC BY 4.0, https://registry.opendata.aws/fomo-norlab/"""
import http.client
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "tools"), os.path.join(HERE, "..")]
import fetch_slip as F  # noqa: E402
import real_slip as RS  # noqa: E402

BEFORE, AFTER, STEP = 10.0, 3.0, .17


def events(folder):
    """[(drive, stop in seconds since 1970 on the robot's clock)]"""
    root, out = os.path.join(folder, "drives"), []
    for n in sorted(os.listdir(root)):
        q = RS.load(os.path.join(root, n))
        if q:
            out += [(n, q["abs0"] + float(q["t"][s])) for _, s in RS.digs(q)[0]]
    return out


def main(folder):
    drives = {d.strip("/").split("/")[-1]: d for day in F.listing("data/", delimiter="/")[0] for d in F.listing(day, delimiter="/")[0]}
    jobs = []
    for n, stop in events(folder):
        p, last = drives[n] + "zedx_left/", 0.0
        for k in F.listing(p, **{"start-after": f"{p}{int((stop - BEFORE) * 1e6)}", "max-keys": "300"})[1]:
            t = int(k.split("/")[-1][:-4]) / 1e6
            if t <= stop + AFTER and t - last >= STEP:
                jobs.append((k, os.path.join(folder, "digs", f"{n}_{stop:.1f}", k.split("/")[-1])))
                last = t
    print(len(events(folder)), "dig-ins,", len(jobs), "pictures", flush=True)
    def one(job):
        for _ in range(4):
            try:
                return F.picture(job)
            except (http.client.HTTPException, SystemExit, OSError) as e:          # a cut connection: try again
                err = e
        print("not loaded:", job[0], err, flush=True)
        return 0
    with ThreadPoolExecutor(5) as e:
        print(round(sum(e.map(one, jobs)) / 1e6), "MB loaded")


if __name__ == "__main__":
    main(sys.argv[1])
