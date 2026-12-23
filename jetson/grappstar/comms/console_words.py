"""What a person types for the launcher, turned into one C1 command (firmware/base/PROTOCOL.md section 2).

The papers write the short form, and these mean the same:
    cal seated            cal what=seated            {"cmd": "cal", "what": "seated"}
    set springs 0         set springs=0              set key=springs val=0
    jog dir=-1 ms=500     jog dir -1 ms 500
Anything that is not a whole, right command raises ValueError with the right spelling. Nothing is ever dropped silently: the base
itself ignores words that it does not know, and a pull with a misspelled limit would then run with the default one.
A line that is no command but has the word stop in it is a stop, as on the base.
"""
from __future__ import annotations

import difflib
import json
import re
from typing import Any, Dict, Optional, Tuple

NUM, WORD, FLAG, TOKEN = "number", "word", "true or false", "the six digits"
CAL = ("current", "free", "factory", "rest", "seated")
UNTIL = ("stop", "tension", "seated")
# command: ({argument: kind}, what must be there, one right example)
COMMANDS: Dict[str, Tuple[Dict[str, Any], Tuple[str, ...], str]] = {
    "ping": ({}, (), "ping"), "status": ({}, (), "status"), "stop": ({}, (), "stop"), "estop": ({}, (), "estop"),
    "clear": ({}, (), "clear"), "cock": ({}, (), "cock"), "arm": ({}, (), "arm"),
    "fire": ({"token": TOKEN}, ("token",), "fire 123456   (the number that arm gave you)"),
    "reel": ({"duty": NUM, "max_n": NUM, "until": UNTIL, "max_s": NUM}, (), "reel duty=0.3 max_n=20 until=stop"),
    "tow": ({"max_n": NUM, "duty": NUM}, (), "tow max_n=15"),
    "retrieve": ({"duty": NUM, "max_n": NUM, "max_s": NUM}, (), "retrieve duty=0.3"),
    "creep": ({"slack_m": NUM, "max_n": NUM}, (), "creep slack_m=0.5"),
    "jog": ({"dir": NUM, "ms": NUM, "motor": ("wiper",)}, ("dir",), "jog dir=-1 ms=500"),
    "cal": ({"what": CAL, "force": FLAG}, ("what",), "cal seated   (or: cal " + ", cal ".join(CAL[:4]) + ")"),
    "set": ({"key": WORD, "val": NUM}, ("key", "val"), "set springs 1"),
    "get": ({"key": WORD}, ("key",), "get springs"),
}
FLAGS = ("require_seated", "require_taut", "vbat_wired")
SETTINGS = ("springs", "k_n_per_a", "tension_offset_n", "free_a", "amps_per_volt", "offset_a", "limit_n", "line_m", "trip_a",
            "cock_trip_a", "tow_trip_a", "vbat_low", "cock_stop_deg", "takeup_n", "host_timeout_s") + FLAGS
ONLY_GET = ("fw", "params", "tension_cal", "rail_deg", "k_now", "tow_cap_n")


def _near(w: str, words) -> str:
    m = difflib.get_close_matches(str(w).lower(), list(words), 1, 0.6)
    return m[0] if m else ""


def _right(cmd: str) -> str:
    return "Right is, for example:  " + COMMANDS[cmd][2]


def _value(text: Any) -> Any:
    if not isinstance(text, str):
        return text
    try:
        return json.loads(text)             # 0.3, true, "in quotes"
    except ValueError:
        return text


def check(obj: dict) -> dict:
    """A command as {"cmd": ..., arguments}: returned when the base would understand all of it, else ValueError."""
    cmd = obj.get("cmd")
    if not isinstance(cmd, str) or not cmd:
        raise ValueError('a JSON line needs "cmd", like {"cmd": "status"}')
    if cmd not in COMMANDS:
        n = _near(cmd, COMMANDS)
        raise ValueError(f'"{cmd}" is not a command.' + (f" Did you mean {n}? {_right(n)}" if n else " Commands: " + ", ".join(COMMANDS)))
    args, must, _ = COMMANDS[cmd]
    for k, v in obj.items():
        if k in ("cmd", "id"):
            continue
        if k not in args:
            n = _near(k, args)
            raise ValueError(f'{cmd} does not know "{k}".' + (f" Did you mean {n}?" if n else "") + " " + _right(cmd))
        kind, number = args[k], isinstance(v, (int, float)) and not isinstance(v, bool)
        if isinstance(kind, tuple) and v not in kind:
            n = _near(v, kind)
            raise ValueError(f'{cmd} {k}: "{v}" is not one of {", ".join(kind)}.' + (f" Did you mean {n}?" if n else ""))
        if kind == TOKEN and not re.fullmatch(r"\d{6}", str(v)):
            raise ValueError(f'"{v}" is not the six digit number of arm. {_right(cmd)}')
        if kind == FLAG and not isinstance(v, bool):
            raise ValueError(f"{cmd} {k} must be true or false")
        if kind == NUM and not number and not (cmd == "set" and k == "val"):
            raise ValueError(f'{cmd} {k} needs a number, not "{v}". {_right(cmd)}')
    if cmd in ("set", "get") and "key" in obj:
        key, known = obj["key"], SETTINGS + (ONLY_GET if cmd == "get" else ())
        if key not in known:
            n = _near(key, known)
            why = f'"{key}" can only be read: get {key}' if key in ONLY_GET else f'"{key}" is not a setting.'
            raise ValueError(why + (f" Did you mean {n}?" if n else ""))
        if cmd == "set" and "val" in obj:
            v, b = obj["val"], isinstance(obj["val"], bool)
            if key in FLAGS and not b:
                raise ValueError(f"set {key} needs true or false:  set {key} false")
            if key not in FLAGS and (b or not isinstance(v, (int, float))):
                raise ValueError(f'set {key} needs a number, not "{v}":  set {key} 1')
    miss = [m for m in must if m not in obj]
    if miss:
        if cmd == "set" and "key" in obj:
            raise ValueError(f"set {obj['key']} to what?  set {obj['key']} {'false' if obj['key'] in FLAGS else 1}")
        raise ValueError(f"{cmd} is not complete. {_right(cmd)}")
    return obj


def _words(line: str) -> dict:
    w = re.sub(r"\s*=\s*", "=", line).split()
    cmd, rest = w[0], w[1:]
    obj: Dict[str, Any] = {"cmd": cmd}
    if cmd not in COMMANDS:
        return check(obj)
    args = COMMANDS[cmd][0]

    def put(k: str, v: Any) -> None:
        if k in obj:
            raise ValueError(f"{k} stands there twice. {_right(cmd)}")
        obj[k] = _value(v)
    if cmd in ("set", "get") and rest and rest[0].split("=", 1)[0] not in args:         # set springs 0, set springs=0, get springs
        k, eq, v = rest[0].partition("=")
        put("key", k)
        more = ([v] if eq else []) + rest[1:]
        if len(more) > (1 if cmd == "set" else 0):
            raise ValueError(f"too many words. {_right(cmd)}")
        if more:
            put("val", more[0])
        return check(obj)
    if cmd in ("cal", "fire") and rest and "=" not in rest[0] and rest[0] not in args:  # cal seated, fire 123456
        put("what" if cmd == "cal" else "token", rest[0])
        rest = rest[1:]
    i = 0
    while i < len(rest):                                                                # name=value, or name value
        k, eq, v = rest[i].partition("=")
        if not eq:
            if k not in args or i + 1 >= len(rest):
                raise ValueError(f'I do not understand "{rest[i]}". {_right(cmd)}')
            i += 1
            v = rest[i]
        put(k, v)
        i += 1
    return check(obj)


def parse(line: str) -> Optional[dict]:
    """One typed line. None for an empty one."""
    line = line.strip().translate({0x201C: '"', 0x201D: '"', 0x2212: "-"})              # curly quotes of a phone, a long minus
    if not line:
        return None
    try:
        if line.startswith("{"):
            try:
                obj = json.loads(line)
            except ValueError:
                raise ValueError('this JSON line is not complete. It must look like {"cmd": "status"}') from None
            return check(obj)
        return _words(line)
    except ValueError:
        if re.search(r"stop", line, re.I) and not re.match(r'\s*(set|get)\b|.*"(set|get)"', line):       # in a hurry: any stop stops
            return {"cmd": "estop" if re.search(r"estop", line, re.I) else "stop"}
        raise
