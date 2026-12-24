"""What can this machine do? Ten lines in plain words.   python3 -m smart_rover check"""
import os
import platform
import sys
import time


def memory_gb(path="/proc/meminfo"):
    try:
        d = {s.split(":")[0]: int(s.split()[1]) for s in open(path) if ":" in s}
        return d["MemAvailable"] / 1048576.0, d["MemTotal"] / 1048576.0
    except (OSError, KeyError, ValueError, IndexError):
        return None


# The maker's limits for this Jetson (NVIDIA, Jetson Linux Developer Guide 36.5, Thermal Specifications, Orin NX / Nano): from 99.0 degrees it
# makes itself slower, at 104.5 it switches itself off. We speak up sooner.
WARM, HOT = 85, 95


def chip_c(root="/sys/class/thermal"):
    """the hottest sensor of the chip, degrees C, or None (another computer, no sensor)"""
    import glob
    v = []
    for d in glob.glob(root + "/thermal_zone*"):
        try:
            with open(d + "/type") as f:
                if not f.read().strip().endswith("-thermal"):
                    continue
            with open(d + "/temp") as f:
                v.append(int(f.read()) / 1000.0)
        except (OSError, ValueError):                            # a part that sleeps gives no answer
            continue
    v = [x for x in v if 0 < x < 130]
    return max(v) if v else None


def look_ms():
    """Time for one look at the motion, on a made-up picture"""
    import numpy as np

    from .camera_motion import MotionEye
    from .desk import camera
    r = np.random.default_rng(0)
    import cv2
    a = cv2.resize(r.integers(0, 255, (90, 160, 3), dtype=np.uint8), (1280, 720), interpolation=cv2.INTER_CUBIC)
    eye, t = MotionEye(camera(.2, 20, (1280, 720))), []
    for i in range(9):
        b = np.roll(a, i, 0)
        t0 = time.monotonic()
        eye.update(b, i / 10.0)
        t.append(time.monotonic() - t0)
    return 1000 * sorted(t[1:])[4]


def try_camera(want=None, seconds=2.0):
    """(number, width, height, pictures a second, brightness) or the reason in words"""
    from . import demo
    s = demo.Source.__new__(demo.Source)
    s.want, s.note = want, ""
    cap, img = s._open()
    if cap is None:
        word, lines = demo.why_none(want)
        return " ".join(s.replace("q ends. Then type", "Type") + ("  " if "sudo " in s else "") for s in lines if not s.startswith("I keep looking") and s != "q ends.")
    try:
        n, t0 = 0, time.monotonic()
        while time.monotonic() - t0 < seconds:
            ok, q = cap.read()
            if ok:
                n, img = n + 1, q
            elif time.monotonic() - t0 > 1 and not n:
                return "It opens but sends no pictures. USB plug out and in again."
        return s.note, img.shape[1], img.shape[0], n / (time.monotonic() - t0), float(img.mean())
    finally:
        cap.release()


def report(want=None):
    """list of (good: True, False or None for "so so", name, words)"""
    from .__main__ import START, load, missing, without_opencv
    L = []
    v = sys.version_info
    L.append((v >= (3, 8), "Python", "%d.%d%s" % (v[0], v[1], "" if v >= (3, 8) else ", too old: 3.8 or newer is needed")))
    try:
        import numpy
        L.append((True, "numpy", numpy.__version__))
    except Exception:
        L.append((False, "numpy", "missing. Type: sudo apt install python3-numpy"))
    bad = load("cv2")
    if not bad and hasattr(sys.modules["cv2"], "VideoCapture"):
        L.append((True, "OpenCV", sys.modules["cv2"].__version__))
    else:
        L.append((False, "OpenCV", without_opencv(bad) if L[-1][0] else "can't be tried before numpy is there"))
    m = missing()
    if m:
        names = ["Screen", "Camera", "Pictures", "Light", "Speed"]
        if all(q[0] for q in L):                                 # Python, numpy and OpenCV are fine: it must be the folder
            L.append((False, "Folder", m))
            names.pop(0)
        L += [(None, n, "can't be tried before the part above is there") for n in names]
    else:
        from .demo import screen_problem
        p = screen_problem()
        L.append((not p, "Screen", p or "a window opens"))
        c = try_camera(want)
        if isinstance(c, str):
            L += [(False, "Camera", c), (None, "Pictures", "not known without a camera"), (None, "Light", "not known without a camera")]
        else:
            note, w, h, fps, light = c
            L.append((True, "Camera", "works, %d x %d points%s" % (w, h, ". " + note if note else "")))
            L.append((True if fps >= 10 else None if fps >= 4 else False, "Pictures", "%.0f a second%s" % (fps, "" if fps >= 10 else ", few: switch more light on")))
            L.append((True if 40 <= light <= 210 else None, "Light", "good" if 40 <= light <= 210 else "dark: switch a lamp on" if light < 40 else "very bright: turn away from the window"))
        ms = look_ms()
        c = chip_c()
        hot = "" if c is None else ". The chip has %.0f degrees%s" % (c, "" if c < WARM else ", hot: out of the sun, nothing on it or in front of its fan, the room under 35 degrees")
        L.append((False if ms >= 300 else None if ms >= 100 or c is not None and c >= WARM else True, "Speed", "one look takes %.0f thousandths of a second%s%s" % (ms, "" if ms < 100 else ", slow: close other programs", hot)))
    g = memory_gb()
    L.append((None, "Memory", "not known") if g is None else (True if g[0] > 1 else None, "Memory", "%.1f of %.1f GB free%s" % (g[0], g[1], "" if g[0] > 1 else ", little: close the web browser")))
    bad = [n for ok, n, _ in L if ok is False]
    L.append((not bad, "Answer", "READY. Now type: %s demo" % START if not bad else "NOT READY yet. Look at the line%s with NO: %s" % ("s" if len(bad) > 1 else "", ", ".join(bad))))
    return L


def main(argv):
    want = None
    if argv and argv[0] == "--camera" and len(argv) > 1:
        want = argv[1]
    elif argv:
        from .__main__ import START
        print("check needs nothing more, or --camera and a number, like: %s check --camera 1" % START)
        return 2
    print("One moment, this takes about 5 seconds. The first time up to 20. Computer: %s" % platform.machine())
    L = report(want)
    for ok, name, words in L:
        print("%-4s %-9s %s" % ({True: "ok", False: "NO", None: "?"}[ok], name, words))
    return 0 if L[-1][0] else 1
