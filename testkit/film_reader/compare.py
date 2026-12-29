"""Before and after: the reader with the printed board (read_film.py) and the reader without (any_film.py), on the SAME films.
The films are those of made_films.py (display in the printed frame, sheet with marks). NOTHING HERE IS A MEASUREMENT.

    python compare.py [displays] [first number] [folder to keep the films]

read_film.py gets its learning film, the board and the slips. any_film.py gets nothing: no learning, it must not use the marks.
read_film gives the highest value of the first 5 cm. any_film gives the highest of the whole film and a value for each picture;
both are held against the numbers that the drawn display really showed."""
import collections, json, os, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2
import made_films as M, read_film as R, any_film as A


def make(folder, seed):
    """the films of one display, and for each picture what the display showed"""
    if os.path.exists(os.path.join(folder, "shown.json")):
        return json.load(open(os.path.join(folder, "shown.json")))
    seen, old_film, old_draw = {}, M.film, M.Display.draw
    def draw(self, now, old=None, mix=0.0):
        seen[at].append((float(now), float(old or now) if mix > 0 else float(now)))
        return old_draw(self, now, old, mix)
    def film(path, *a, **k):
        nonlocal at
        at = os.path.basename(path); seen[at] = []
        return old_film(path, *a, **k)
    at, M.film, M.Display.draw = None, film, draw
    try: rows = M.make(folder, len(M.KINDS), seed)
    finally: M.film, M.Display.draw = old_film, old_draw
    data = dict(rows=rows, seen=seen)
    json.dump(data, open(os.path.join(folder, "shown.json"), "w"))
    return data


def old_reader(folder, rows):
    try:
        R.learn(os.path.join(folder, "learn.mp4"), "0.00", os.path.join(folder, "scale.json"))
        L = R.load_scale(os.path.join(folder, "scale.json"))
    except SystemExit:
        return ["not sure"] * len(rows)
    out = []
    for f, slip, kind, true in rows:
        r = R.read(os.path.join(folder, f), L)
        out.append("not sure" if not r["sure"] else "right" if true and abs(r["kg"] - float(true)) <= R.SAME + 1e-6 else "wrong")
    return out


def display(job):
    seed, keep = job
    cv2.setNumThreads(1)
    folder = os.path.join(keep, str(seed)) if keep else tempfile.mkdtemp(prefix="cmp_")
    try:
        data = make(folder, seed)
        rows, out = data["rows"], []
        olds = old_reader(folder, rows)
        for (f, slip, kind, _), old in zip(rows, olds):
            got = A.run(os.path.join(folder, f), out=os.path.join(folder, "res"), quiet=True)
            seen, s = data["seen"][f], got["summary"]
            pictures = collections.Counter()
            wrong = []
            for i, v in enumerate(got["values"]):
                if v is None: pictures["not sure"] += 1
                elif i < len(seen) and min(abs(v - x) for x in seen[i]) < 0.005: pictures["right"] += 1
                else: pictures["wrong"] += 1; wrong.append((i, v, seen[min(i, len(seen) - 1)][0]))
            if not s: new = "not sure"
            else:
                top = max(a for a, _ in seen)
                warned = bool(s["doubt_near_peak"]) or s["blind"] > 0.5 or got["unit"] is None
                if abs(s["peak"] - top) <= 0.05: new = "right"
                elif s["peak"] < top and any(abs(s["peak"] - a) < 0.005 for a, _ in seen): new = "too low"
                else: new = "a number never shown"
                if warned and new != "right": new += ", warned"
            table = None                                          # what the folder command would write into its table
            if A.surely_highest(got) is not None: table = "right" if abs(s["peak"] - max(a for a, _ in seen)) <= 0.05 else "wrong"
            out.append(dict(seed=seed, film=f, kind=kind, old=old, new=new, pictures=dict(pictures), wrong=wrong, table=table))
        return out
    finally:
        if not keep: shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    many, first = int(sys.argv[1]) if len(sys.argv) > 1 else 3, int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    keep = sys.argv[3] if len(sys.argv) > 3 else None
    with ProcessPoolExecutor() as ex: rows = [r for part in ex.map(display, [(s, keep) for s in range(first, first + many)]) for r in part]
    print("%d films of %d displays" % (len(rows), many))
    c = collections.Counter(r["old"] for r in rows)
    print("read_film.py, highest value of the first 5 cm: right %d, wrong %d, not sure %d" % (c["right"], c["wrong"], c["not sure"]))
    print("any_film.py, highest value of the film:", dict(collections.Counter(r["new"] for r in rows)))
    t = collections.Counter(r["table"] for r in rows)
    print("any_film.py on a folder: a number in the table for %d films (right %d, wrong %d), %d left to the eye" % (t["right"] + t["wrong"], t["right"], t["wrong"], t[None]))
    p = sum((collections.Counter(r["pictures"]) for r in rows), collections.Counter()); n = sum(p.values())
    print("any_film.py, single pictures: right %.1f %%, wrong %.2f %%, not sure %.1f %%  (of %d)" % (100 * p["right"] / n, 100 * p["wrong"] / n, 100 * p["not sure"] / n, n))
    for r in rows:
        if r["wrong"]: print("  wrong:", r["seed"], r["film"], r["kind"], r["new"], len(r["wrong"]), r["wrong"][:5])
