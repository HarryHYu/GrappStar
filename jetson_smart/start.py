"""Works from any folder:   python3 ~/GrappStar/jetson_smart/start.py demo     (or: check)"""
import os
import signal
import sys


def _stopped(*_):
    print("Stopped.")
    sys.stdout.flush()
    os._exit(130)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, _stopped)                       # Ctrl+C in the first moment, before anything is loaded
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smart_rover.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
