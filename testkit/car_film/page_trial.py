"""car_film.html against car_film.py on the same drawn films, within LIMITS_page.md. Needs ffmpeg, node and Playwright.

    python page_trial.py [films] [first seed]"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2
import car_film as C
import made_car_films as M

HERE = os.path.dirname(os.path.abspath(__file__))


def one(job):
    seed, hard, folder = job
    cv2.setNumThreads(1)
    raw, path = os.path.join(folder, "raw_%d.mp4" % seed), os.path.join(folder, "car_%03d.mp4" % seed)
    M.make(raw, seed, hard)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-c:v", "libx264", "-crf", "20", "-g", "30", "-pix_fmt", "yuv420p", path], check=True)
    os.remove(raw)
    seen, fps = C.watch(path, 50)
    out = path + ".csv"
    C.write(C.numbers(seen, fps, 50), out)
    return path


def first_stop(replay, path):
    return next((t for t, s, *_ in replay.replay(replay.read(path), radius=0.025) if s == "stop now"), None)


def compare(films):
    import csv
    replay = M.kit()
    total = {k: [0, 0, 0, 0] for k in ("wheel_mm_s", "ground_mm_s", "way_mm", "sink_mm")}   # both, agree, unsure program, unsure page
    lines, stops, n_stop = 0, 0, 0
    tol = dict(wheel_mm_s=lambda a: max(10, .08 * abs(a)), ground_mm_s=lambda a: max(10, .08 * abs(a)), way_mm=lambda a: 4, sink_mm=lambda a: 2)
    for path in films:
        a, b = (list(csv.DictReader(open(path + e))) for e in (".csv", ".page.csv"))
        lines += max(len(a), len(b))
        for i in range(max(len(a), len(b))):
            x, y = (r[i] if i < len(r) else {} for r in (a, b))
            for k, t in total.items():
                val = lambda r: None if not r or (k == "wheel_mm_s" and r["wheel_known"] == "0") or r[k] == "" else float(r[k])
                p, q = val(x), val(y)
                t[2] += p is None; t[3] += q is None
                if p is not None and q is not None:
                    t[0] += 1; t[1] += abs(p - q) <= tol[k](p) + 1e-9
        if replay:
            s, u = first_stop(replay, path + ".csv"), first_stop(replay, path + ".page.csv")
            n_stop += 1; stops += (s is None and u is None) or (s is not None and u is not None and abs(s - u) <= 0.3 + 1e-9)
    ok = True
    print("%d films, %d lines" % (len(films), lines))
    for k, (both, agree, up, uq) in total.items():
        share, more = 100 * agree / max(1, both), 100 * (uq - up) / lines
        ok &= share >= 95 and more <= 5
        print("%-12s agree %.1f %% of %d; not sure: program %.1f %%, page %.1f %%" % (k, share, both, 100 * up / lines, 100 * uq / lines))
    if n_stop:
        ok &= stops >= n_stop * 57 / 60
        print("'stop now' the same in %d of %d" % (stops, n_stop))
    print("PASSED" if ok else "NOT PASSED")
    return ok


if __name__ == "__main__":
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    jobs = int(os.environ.get("JOBS", "3"))                        # browsers at the same time
    with tempfile.TemporaryDirectory() as tmp:
        d = os.environ.get("KEEP") or tmp
        os.makedirs(d, exist_ok=True)
        with ProcessPoolExecutor() as ex:
            films = list(ex.map(one, [(first + i, i % 2 == 1, d) for i in range(many)]))
        runs = [subprocess.Popen(["node", os.path.join(HERE, "page_trial.js"), *films[j::jobs]]) for j in range(jobs)]
        failed = [r.wait() for r in runs]
        ok = compare(films)
        if any(failed): print("THE PAGE HAD ERRORS")
        sys.exit(0 if ok and not any(failed) else 1)
