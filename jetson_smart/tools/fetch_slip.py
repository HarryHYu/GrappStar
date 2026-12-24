"""Gets the small files of real slipping wheels for tools/real_slip.py.   python3 tools/fetch_slip.py FOLDER [--pictures]

Without pictures 160 MB, with the pictures of eleven dig-ins 1.9 GB more to load (290 MB stay). Never put them into git.
Data: "FoMo: A Multi-Season Dataset for Robot Navigation in Foret Montmorency", Boxan et al. 2026, Norlab, Universite Laval, https://arxiv.org/abs/2603.08433
Licence CC BY 4.0. An open store made for programs, no account: https://registry.opendata.aws/fomo-norlab/"""
import os
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

STORE = "https://fomo-dataset.s3.us-west-2.amazonaws.com/"
FILES = ("gt.txt", "metadata/velocity_left.csv", "metadata/velocity_right.csv", "metadata/current_left.csv", "metadata/current_right.csv", "metadata/cmd_velocity.csv")
#        drive, seconds since 1970 of the stop (robot's clock)
STOPS = (("magenta_2024-11-28-12-31", 1732815538.7), ("yellow_2024-11-28-09-44", 1732807050.7), ("magenta_2025-01-10-11-05", 1736525467.0), ("magenta_2025-01-10-11-05", 1736525730.5),
         ("magenta_2025-01-30-15-03", 1738267875.6), ("magenta_2025-01-30-15-03", 1738268115.8), ("magenta_2025-03-14-10-27", 1741963006.5), ("orange_2025-03-14-09-07", 1741958748.5),
         ("magenta_2025-10-14-14-15", 1760466209.5), ("blue_2025-03-10-16-59", 1741640472.4), ("magenta_2025-11-03-20-32", 1762220393.5))


def ask(url):
    err = None
    for _ in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "generic-research-client/1.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except OSError as e:
            err = e
    raise SystemExit(f"The store does not answer ({err}). Try again later.")


def listing(prefix, **more):
    q = {"list-type": "2", "prefix": prefix, **more}
    s = ask(STORE + "?" + urllib.parse.urlencode(q)).decode()
    return re.findall(r"<CommonPrefixes><Prefix>(.*?)</Prefix>", s), re.findall(r"<Key>(.*?)</Key>", s)


def keep(a):
    key, out = a
    if os.path.exists(out):
        return 0
    b = ask(STORE + urllib.parse.quote(key))
    if b is None:
        return 0                                          # six drives have no satellite path
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(b)
    return len(b)


def picture(a):
    import cv2
    out = a[1][:-3] + "jpg"
    if os.path.exists(out):
        return 0
    n = keep(a)
    if n:
        cv2.imwrite(out, cv2.resize(cv2.imread(a[1]), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [1, 93])
        os.remove(a[1])
    return n


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    drives = {d.strip("/").split("/")[-1]: d for day in listing("data/", delimiter="/")[0] for d in listing(day, delimiter="/")[0]}
    jobs = [(d + f, os.path.join(argv[0], "drives", n, f.split("/")[-1])) for n, d in drives.items() for f in FILES]
    with ThreadPoolExecutor(6) as e:
        print(len(drives), "drives,", round(sum(e.map(keep, jobs)) / 1e6), "MB loaded")
        if "--pictures" in argv:
            jobs = []
            for n, stop in STOPS:
                p, last = drives[n] + "zedx_left/", 0
                for k in listing(p, **{"start-after": f"{p}{int((stop - 9) * 1e6)}", "max-keys": "200"})[1]:
                    t = int(k.split("/")[-1][:-4]) / 1e6
                    if t <= stop + 3 and t - last >= .17:
                        jobs.append((k, os.path.join(argv[0], "pictures", f"{n}_{stop:.1f}", k.split("/")[-1])))
                        last = t
            print(len(jobs), "pictures,", round(sum(e.map(picture, jobs)) / 1e6), "MB loaded")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
