"""After a shot that nobody saw, the launcher stays locked until a person has looked.

Why (docs/review/attack_launcher/ATTACK_LAUNCHER_2.md, section 1): when the winch's collar jams, the sled is let go at the shot and
hangs on the tight line, still about 20 cm drawn. The base then ends the fire with a fault. After "clear" and "cock" it says COCKED and
READY, ok, while the sled hangs there. So from the moment "fire" is sent until the base says RESET with ok, every command that
clears or moves something is refused here. Only a typed sentence opens it. stop, estop, status, ping, get and set always go through.

The lock is a small file, so it is still there after the program was closed, or the Jetson restarted. It works for this program's
console and its single commands. The operator page uses the same lock and file through guard(): there it opens after two answers
(mission._ask_look), never with one tap.
"""
from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Optional

from .base import BaseError

FREE = ("ping", "status", "stop", "estop", "get", "set")
FRONT = "i looked, the sled is at the front"
LEVER = "i looked, the sled is at the front, the lever is broken"
GEAR = "i looked, the sled is on the gear, the line is soft"
HARD = "the line is hard"
UNSEEN = ("no release seen", "fire cycle took too long")        # reasons of the base that say it plainly, also for a shot of another program
HARD_HELP = """The sled hangs on the line. No button, no filament, no crank frees it. It can shoot at any moment.
Everybody back, nobody in front. Yellow plug out.
Dart gone? Do not cut. Everybody out, ask for help.
Red bar in, and the sled's cross piece leans on it? Nobody pulls the bar, nobody cuts. Everybody back, ask for help.
It does not lean on it: the adult takes the bar out BEFORE the cut, from behind, on the left. The dart stays in.
Then: one adult, glasses on, behind the board, cuts the line BETWEEN DRUM AND RAIL, from behind, with side cutters.
IT SHOOTS AT THAT MOMENT. Nobody else is near. This is the only tight line that is ever cut."""
HELP = f"""NO SHOT SEEN. The sled may hang on the line, still drawn. Everybody behind the launcher, nobody in front.
Touch nothing. Look from 2 m, from behind. Then type what you SAW, one of these:
  {FRONT}
  {GEAR}
  {HARD}
Hard means: tight like a guitar string. Soft means: it gives way 1 cm under one finger.
Not sure? Then it is loaded. stop, estop and status always work."""


def default_path() -> str:
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.environ.get("GRAPPSTAR_SHOT_LOCK") or os.path.join(here, "shot_not_seen.json")


def plain(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split())


class Locked(Exception):
    """The command was not sent: somebody has to look first."""


class ShotLock:
    """Stands between the typed commands and BaseClient.cmd. c: the client (cmd, tel, add_evt_callback)."""

    def __init__(self, c: Any, path: Optional[str] = None):
        self.c, self.path, self.why, self.seen = c, default_path() if path is None else path, "", False
        # why: locked, and the reason. seen: a person has looked, but the base still shows the old fault until "clear"
        if os.path.exists(self.path):
            self.why = "fire was sent and no shot was seen"
            try:
                with open(self.path) as f:
                    d = json.load(f)
                self.seen = d.get("seen") is True
                self.why = "" if self.seen else str(d.get("why") or self.why)
            except Exception:
                pass                            # a file that cannot be read locks as well
        c.add_evt_callback(self.on_evt)

    def on_evt(self, e: dict) -> None:
        """Only RESET with ok says that the launcher is empty (PROTOCOL.md section 6). FIRED alone proves nothing."""
        if e.get("evt") == "RESET" and e.get("ok") is True:
            self.open()
        elif e.get("evt") == "FAULT" and str(e.get("why") or "").startswith(UNSEEN):
            self.shut(str(e["why"]))

    def shut(self, why: str) -> None:
        self.why, self.seen = why, False
        self._write({"why": why})

    def _write(self, d: dict) -> None:
        if not self.path:                       # the simulator: only as long as the program runs
            return
        try:
            tmp = f"{self.path}.{os.getpid()}.tmp"
            with open(tmp, "w") as f:
                json.dump(dict(d, time=time.strftime("%Y-%m-%d %H:%M:%S")), f)
            os.replace(tmp, self.path)
        except OSError as e:
            print(f"WARNING: could not write {self.path} ({e}): do not close this program before the launcher is empty", flush=True)

    def open(self) -> None:
        self.why, self.seen = "", False
        try:
            os.remove(self.path)
        except FileNotFoundError:
            pass

    def cmd(self, name: str, **kw: Any) -> dict:
        """BaseClient.cmd, or Locked."""
        if name.lower() in FREE:
            return self.c.cmd(name, **kw)
        if not self.why:                        # a shot of another program, or of the page?
            st = self.c.cmd("status", check=False, timeout=2.0)
            if not str(st.get("why") or "").startswith(UNSEEN):
                if self.seen:
                    self.open()                 # cleared: the next missing shot locks again
            elif not self.seen:
                self.shut(str(st["why"]))
        if self.why:
            if (self.c.tel or {}).get("state") == "FIRE":
                raise Locked("the shot is still running. Wait, nobody moves. Only stop works now")
            raise Locked(f"{name} was NOT sent ({self.why}).\n{HELP}")
        if name.lower() != "fire":
            return self.c.cmd(name, **kw)
        self.shut("fire was sent and no shot was seen")         # before it goes out: a lost answer must lock as well
        kw["check"] = False
        r = self.c.cmd(name, **kw)
        if r.get("ok") is False:
            self.open()                         # refused: nothing moved
        return r

    def guard(self) -> "ShotLock":
        """For the operator page: every command of this client, from a button or from the mission, goes through the lock. A refused one
        raises BaseError NO_SHOT_SEEN and is not sent."""
        raw = self.c.cmd

        def cmd(name: str, *a: Any, **kw: Any) -> dict:
            if name in FREE:
                return raw(name, *a, **kw)
            if self.why:
                raise BaseError(name, "NO_SHOT_SEEN", {"why": self.why})
            if name != "fire":
                r = raw(name, *a, **kw)
                if name == "clear" and self.seen and r.get("ok"):
                    self.open()
                return r
            self.shut("fire was sent and no shot was seen")
            try:
                r = raw(name, *a, **kw)
            except BaseError as e:
                if e.err != "BASE_RESET":
                    self.open()                 # refused: nothing moved
                raise
            if r.get("ok") is False:
                self.open()
            return r
        self.c.cmd, self.c.shot_lock = cmd, self
        return self

    def saw_front(self) -> None:
        """The page: a person said twice that the sled is at the front."""
        self.why, self.seen = "", True
        self._write({"seen": True, "said": FRONT})

    def looked(self, line: str) -> Optional[str]:
        """What to say to a typed sentence, None when the line is no such sentence. Opens the lock when the sentence is a right one."""
        s = plain(line)
        if s == plain(HARD):
            if not self.why:
                self.shut("somebody saw the line hard like a string")
            return HARD_HELP
        if not s.startswith(("i looked", "i have looked")) and "sled is" not in s:
            return None
        if not self.why:
            return "Nothing is locked: no shot is missing."
        if s not in (plain(FRONT), plain(LEVER), plain(GEAR)):
            return "Not opened. Type one of the sentences exactly.\n" + HELP
        if (self.c.tel or {}).get("state") == "FIRE":
            return "Not opened: the shot is still running. Nobody goes near. stop works."
        if not self.c.tel:
            return "Not opened: no data from the launcher yet. Look at the USB cable, then type it again."
        home = bool(((self.c.tel or {}).get("sw") or {}).get("H"))
        if s == plain(FRONT) and not home:
            return ("Not opened. The lever at the front says that the sled is NOT there. Look again, from 2 m, from behind: a sled that hangs on "
                    f"the line stands about 20 cm back. Only if you clearly see it touch the two soft rings, type:\n  {LEVER}")
        if s == plain(GEAR) and home:
            return "Not opened. The lever at the front says that the sled IS at the front. Look again. One of the two is wrong."
        self.why, self.seen = "", True
        self._write({"seen": True, "said": s})
        if s == plain(GEAR):
            return ("Opened. It is still LOADED. Dart in and tied on, front clear, everybody behind. Then: clear, cock, cal seated, arm, fire.\n"
                    "If the line gets hard at any time: type  " + HARD)
        return ("Opened. Now: cal rest, then clear. Then springs off before a hand goes in." if s == plain(FRONT) else
                "Opened. Springs off first, then repair the lever. After that: cal rest, clear.")
