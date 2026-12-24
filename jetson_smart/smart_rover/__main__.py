"""The entrance. Whatever goes wrong ends in one plain sentence that says what to do. Kept simple, so that an old Python can read it."""
import os
import signal
import sys
import traceback

START = "python3 ~/GrappStar/jetson_smart/start.py"               # works from any folder; "python3 -m smart_rover" only from one
HELP = """The warning "digging in" is NOT to be relied on. On real recordings of a big robot that got stuck, with pictures, it came in time in 1 of 8 cases.
(On made-up dig-ins it looks much better. Details: REAL_SLIP.md)

python3 -m smart_rover check     what can this machine do?
python3 -m smart_rover demo      the desk demo: MOVING, STUCK, CANNOT TELL
python3 -m smart_rover box       the black box: keeps the last 30 seconds of the camera, SPACE saves them
python3 -m smart_rover rescue    the same, and what it would tell the motors: OFF, then slowly back
python3 -m smart_rover probe     try the ground: 15 cm asked, how far did it come?
python3 -m smart_rover watch     a person with one button: when would you set the screw? It writes down the times
python3 -m smart_rover digin --film x.mp4     how fast does a wheel dig in? Read from a film from the side
python3 -m smart_rover --camera 0 --slope 2     what does it say about a spot on the lawn? (all choices: --help)""".replace("python3 -m smart_rover", START)


def say(text):
    print(text)
    sys.stdout.flush()


def _stopped(*_):
    say("Stopped.")
    os._exit(130)


def missing():
    """None, or the sentence that says which part is missing and how to get it."""
    if sys.version_info < (3, 8):
        return "This Python is too old (%d.%d). Type python3.8 or python3.10 in place of python3." % sys.version_info[:2]
    try:
        import numpy  # noqa: F401
    except Exception:
        return "The part numpy is missing. Type: sudo apt install python3-numpy"
    try:
        import cv2
        cv2.VideoCapture
    except Exception:
        return ("The part OpenCV is missing or does not fit to numpy. On the Jetson type: bash ~/GrappStar/jetson/setup/install.sh "
                "(another computer: python3 -m pip install opencv-python)")
    try:
        import smart_rover  # noqa: F401
        from grappstar.vision.target import CameraModel  # noqa: F401
    except Exception:
        return "The folder jetson is missing next to jetson_smart. Type: cd ~/GrappStar && git sparse-checkout add jetson"
    return None


def main(argv):
    old = signal.signal(signal.SIGINT, _stopped)                 # Ctrl+C while the big parts load
    os.environ.setdefault("OPENCV_LOG_LEVEL", "SILENT")          # OpenCV's own warnings only confuse
    os.environ.setdefault("OPENCV_VIDEOIO_V4L_SELECT_TIMEOUT", "2")
    what = argv[0] if argv else ""
    if not argv or what in ("help", "-h"):
        say(HELP)
        return 0
    if what not in ("check", "demo", "rescue", "probe", "watch", "digin", "box") and not what.startswith("-"):
        say("I don't know the word \"%s\". These work:\n%s" % (what, HELP))
        return 2
    try:
        if what == "check":
            from smart_rover.check import main as go
        else:
            if what in ("demo", "rescue", "probe", "watch") and not {"--read", "--help", "-h"} & set(argv):
                say("One moment, the picture comes in up to 20 seconds. To end it: click into the picture, then press q.")
            m = missing()
            if m:
                say(m)
                return 2
            if what == "box":
                from smart_rover.box import main as go
            elif what == "digin":
                from smart_rover.digin import main as go
            elif what in ("demo", "rescue", "probe", "watch"):
                from smart_rover.demo import main as show

                def go(a):
                    return show(a, show=what)
            else:
                from smart_rover.desk import main as go
        signal.signal(signal.SIGINT, old if callable(old) else signal.default_int_handler)
        r = go(argv[1:] if what in ("check", "demo", "rescue", "probe", "watch", "digin", "box") else argv)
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
