"""start.py health: for each eye and each judge, in under a minute:
    GREEN   the real one runs
    YELLOW  a weaker one would run, or a part is broken (the reason is in the line)
    GREY    not plugged in
Every part is asked DIRECTLY, never through the code that falls back, so a stand-in can't answer for it. It moves nothing."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCANNER = os.path.join(HERE, "..", "ground_scanner")


def why(e):
    return (str(e).strip().split("\n")[0] or type(e).__name__)[:110]


def eye():
    import glob

    from scanner import open_camera
    got = open_camera(None)
    if got:
        got[0].release()
        return "GREEN", "camera %d, %d x %d" % (got[2], got[1].shape[1], got[1].shape[0])
    if glob.glob("/dev/video*"):
        return "YELLOW", "a camera is listed but gives no picture: close other programs, plug it in again"
    return "GREY", "no webcam plugged in: plug it into a blue USB socket"


def lens():
    import io
    from contextlib import redirect_stdout

    from . import desk
    desk.LENS_NOTE = ""
    with redirect_stdout(io.StringIO()):
        desk.camera(0.2, 20, (1280, 720))
    if desk.LENS_NOTE:
        return "YELLOW", "standard lens numbers, because jetson/calib/intrinsics.json is missing or broken"
    return "GREEN", "the calibrated lens of the project's webcam (another webcam: calibrate it)"


def people():
    import numpy as np

    from .seeing import Watcher
    w = Watcher()
    if w.net is None:
        return "YELLOW", "no spot is ever suggested, because " + w.why[:100]
    look = w.look(np.random.default_rng(0).integers(0, 255, (480, 640, 3), dtype=np.uint8))
    return ("GREEN", "the model runs (it can still miss somebody)") if look.ok else ("YELLOW", look.why[:110])


def scanner_judge(name, instead):
    def ask():
        import numpy as np

        from ground import COLS, ROWS
        from judge import load_network
        net = load_network(os.path.join(SCANNER, name))             # no fallback here
        trial = np.random.default_rng(0).integers(60, 120, (ROWS * net.px, COLS * net.px, 3), dtype=np.uint8)
        net(trial, np.full(trial.shape[:2], 255, np.uint8), [100.0] * ROWS)
        return "GREEN", "the learned judge runs"
    ask.instead = instead
    return ask


def settings():
    from ground import Camera
    from scanner import SETTINGS
    c = Camera.load(SETTINGS)
    if c.problem:
        return "YELLOW", c.problem + ": press h and t once to write them anew"
    set_up = os.path.exists(SETTINGS)
    return "GREEN", "camera %.2f m high, looks down %.0f degrees%s" % (c.height, c.tilt, "" if set_up else " (standard, not set yet: keys h and t)")


PARTS = (("eye: webcam", eye), ("lens numbers", lens), ("judge: people and animals", people),
         ("judge: ground (scan)", scanner_judge("tiny_net.py", "the colour rules would run")),
         ("judge: ground (scan --fine)", scanner_judge("ground_net.py", "the start judge would run")),
         ("scanner settings", settings))


def report():
    sys.path.insert(0, SCANNER)
    out = []
    for name, ask in PARTS:
        try:
            colour, words = ask()
        except (Exception, SystemExit) as e:
            colour, words = "YELLOW", "%s, because: %s" % (getattr(ask, "instead", "this part does not run"), why(e))
        out.append((colour, name, words))
    return out


def main(argv=()):
    t = time.monotonic()
    lines = report()
    for colour, name, words in lines:
        print("%-6s  %-28s %s" % (colour, name, words))
    bad = sum(c == "YELLOW" for c, _, _ in lines)
    print("%s  (%.0f s)" % ("All that is plugged in runs as it should." if not bad else
                            "%d line%s YELLOW. Get the files again with the usual download line, then type this word again." % (bad, "" if bad == 1 else "s"),
                            time.monotonic() - t))
    return 1 if bad else 0
