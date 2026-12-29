"""The entrance. Whatever goes wrong ends in one plain sentence that says what to do. Kept simple, so that an old Python can read it."""
import os
import signal
import sys
import time
import traceback

START = "python3 ~/GrappStar/jetson_smart/start.py"               # works from any folder; "python3 -m smart_rover" only from one
HELP = """The warning "digging in" is NOT to be relied on. On real recordings of a big robot that got stuck, with pictures, it came in time in 1 of 8 cases.
(On made-up dig-ins it looks much better. Details: REAL_SLIP.md)

python3 -m smart_rover check     what can this machine do?
python3 -m smart_rover health    every eye and judge: GREEN the real one, YELLOW a weaker one, GREY not plugged in
python3 -m smart_rover demo      the desk demo: MOVING, STUCK, CANNOT TELL
python3 -m smart_rover scan      the ground scanner: green, yellow, red squares lying on the ground, r records (ground_scanner/README.md)
python3 -m smart_rover box       the black box: keeps the last 30 seconds of the camera, SPACE saves them
python3 -m smart_rover rescue    the same, and what it would tell the motors: OFF, then slowly back
python3 -m smart_rover probe     try the ground: 15 cm asked, how far did it come?
python3 -m smart_rover ruler     the camera as a ruler: push it 30 cm, how far did it see it come? (sheet EYE_TEST)
python3 -m smart_rover slip      wheel against camera: a stick turns, the cart comes or not. The slip in percent (sheet SLIP_EVENING)
python3 -m smart_rover result    everything that ruler and slip gave, on one screen: one photo of it is for the chat
python3 -m smart_rover watch     a person with one button: when would you set the screw? It writes down the times
python3 -m smart_rover digin --film x.mp4     how fast does a wheel dig in? Read from a film from the side
python3 -m smart_rover --camera 0 --slope 2     what does it say about a spot on the lawn? (all choices: --help)""".replace("python3 -m smart_rover", START)


def say(text):
    print(text)
    sys.stdout.flush()


def _stopped(*_):
    say("Stopped.")
    os._exit(130)


def load(name):
    """None when the part loads, else the error. A numpy that is too new writes 40 lines of English to the Terminal: they are kept away."""
    if sys.modules.get(name) is not None:
        return None
    sys.stderr.flush()
    keep, null = os.dup(2), os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 2)
    try:
        __import__(name)
        return None
    except Exception as e:
        return e
    finally:
        sys.stderr.flush()
        os.dup2(keep, 2)
        os.close(keep)
        os.close(null)


def without_opencv(error, own="/usr/bin/python3"):
    """OpenCV does not load: the sentence with the thing to do. own = the Python that came with the computer"""
    if os.path.realpath(sys.executable) != os.path.realpath(own) and os.path.exists(own):
        code = "import os\nd=os.open(os.devnull,2)\nos.dup2(d,1);os.dup2(d,2)\nimport numpy, cv2\ncv2.VideoCapture"
        pid, p, st, t0 = os.spawnv(os.P_NOWAIT, own, [own, "-c", code]), 0, 1, time.time()
        while not p and time.time() - t0 < 60:
            p, st = os.waitpid(pid, os.WNOHANG)
            time.sleep(.05)
        if not p:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
        elif st == 0:
            return "This is not the Jetson's own Python. Type %s in place of python3, the rest stays." % own
    import numpy
    if int(numpy.__version__.split(".")[0]) >= 2 and "No module named 'cv2'" not in str(error):
        return ("The part numpy is too new for this OpenCV (%s). Type: python3 -m pip uninstall -y numpy   Then start me again. "
                "Still this line? Type: bash ~/GrappStar/jetson/setup/install.sh" % numpy.__version__)
    return ("The part OpenCV is missing or broken. On the Jetson, with internet, type: bash ~/GrappStar/jetson/setup/install.sh   Then start me again. "
            "(Another computer: python3 -m pip install opencv-python)")


def missing():
    """None, or the sentence that says which part is missing and how to get it."""
    if sys.version_info < (3, 8):
        return "This Python is too old (%d.%d). Type python3.8 or python3.10 in place of python3." % sys.version_info[:2]
    if load("numpy"):
        return "The part numpy is missing. Type: sudo apt install python3-numpy"
    bad = load("cv2")
    if bad or not hasattr(sys.modules["cv2"], "VideoCapture"):
        return without_opencv(bad)
    try:
        import smart_rover  # noqa: F401
        from grappstar.vision.target import CameraModel  # noqa: F401
    except Exception:
        return "The folder jetson is missing next to jetson_smart. Type: cd ~/GrappStar && git sparse-checkout add jetson"
    return None


def _quiet(u):
    if u.exc_type is not None and issubclass(u.exc_type, KeyboardInterrupt):
        _stopped()
    sys.__unraisablehook__(u)


def main(argv):
    signal.signal(signal.SIGINT, _stopped)                       # Ctrl+C while the big parts load
    os.environ.setdefault("OPENCV_LOG_LEVEL", "SILENT")          # OpenCV's own warnings only confuse
    os.environ.setdefault("OPENCV_VIDEOIO_V4L_SELECT_TIMEOUT", "2")
    what = argv[0] if argv else ""
    if not argv or what in ("help", "-h"):
        say(HELP)
        return 0
    if what not in ("health", "scan", "check", "demo", "rescue", "probe", "ruler", "slip", "watch", "digin", "box", "result") and not what.startswith("-"):
        say("I don't know the word \"%s\". These work:\n%s" % (what, HELP))
        return 2
    try:
        if what == "health":
            m = missing()
            if m:
                say("YELLOW  " + m)
                return 1
            from smart_rover.health import main as go
        elif what == "scan":
            m = missing()
            if m:
                say(m)
                return 2
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ground_scanner"))
            from scanner import main as run

            def go(a):
                return run(a)
        elif what == "check":
            from smart_rover.check import main as go
        elif what == "result":
            from smart_rover.result import main as go
        else:
            if what in ("demo", "rescue", "probe", "ruler", "slip", "watch") and not {"--read", "--help", "-h"} & set(argv):
                say("One moment, the picture comes in up to 20 seconds. To end it: click into the picture, then press q.")
            m = missing()
            if m:
                say(m)
                return 2
            if what == "digin" and not {"--film", "--help", "-h"} & {q.split("=")[0] for q in argv}:
                say("Say which film: %s digin --film x.mp4   How to make that film: DIG_IN.md" % START)
                return 2
            if what == "box":
                from smart_rover.box import main as go
            elif what == "digin":
                from smart_rover.digin import main as go
            elif what in ("demo", "rescue", "probe", "ruler", "slip", "watch"):
                from smart_rover.demo import main as show

                def go(a):
                    return show(a, show=what)
            else:
                from smart_rover.desk import main as go
        signal.signal(signal.SIGINT, signal.default_int_handler)
        sys.unraisablehook = _quiet                              # Ctrl+C in a moment where Python can only print it: start the stop again
        r = go(argv[1:] if what in ("health", "scan", "check", "demo", "rescue", "probe", "ruler", "slip", "watch", "digin", "box", "result") else argv)
        return r if isinstance(r, int) else 0
    except KeyboardInterrupt:
        say("Stopped.")
        return 130
    except SystemExit:
        raise
    except MemoryError:
        say("The memory is full. Close other programs (the web browser first) and start again.")
        return 1
    except Exception as e:
        f = os.path.join(os.path.expanduser("~"), "smart_rover_problem.txt")
        try:
            with open(f, "w") as out:
                out.write(traceback.format_exc())
            where = "The details are in %s: send that file. " % f
        except OSError:
            where = ""
        say("Something went wrong that I did not expect (%s). %sThen start me again." % (type(e).__name__, where))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
