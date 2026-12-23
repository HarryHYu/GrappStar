"""What a person types in the base console (comms/console_words.py): both spellings, and the right spelling for a wrong one."""
import json
import os
import re

import pytest

from grappstar.comms import console_words as W

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAME = [("cal seated", "cal what=seated", {"cmd": "cal", "what": "seated"}), ("cal rest", "cal what=rest", {"cmd": "cal", "what": "rest"}),
        ("cal free", "cal what free", {"cmd": "cal", "what": "free"}), ("cal rest force=true", "cal what=rest force=true", {"cmd": "cal", "what": "rest", "force": True}),
        ("set springs 0", "set key=springs val=0", {"cmd": "set", "key": "springs", "val": 0}), ("set springs = 2", "set springs=2", {"cmd": "set", "key": "springs", "val": 2}),
        ("set require_seated false", "set key=require_seated val=false", {"cmd": "set", "key": "require_seated", "val": False}),
        ("get free_a", "get key=free_a", {"cmd": "get", "key": "free_a"}), ("get tension_cal", "get key=tension_cal", {"cmd": "get", "key": "tension_cal"}),
        ("jog dir=-1 ms=500", "jog dir -1 ms 500", {"cmd": "jog", "dir": -1, "ms": 500}), ("tow max_n 15", "tow max_n=15", {"cmd": "tow", "max_n": 15}),
        ("fire 123456", "fire token=123456", {"cmd": "fire", "token": 123456}), ("creep slack_m 1.0", "creep slack_m=1.0", {"cmd": "creep", "slack_m": 1.0}),
        ("reel duty=0.3 until=stop", "reel duty 0.3 until stop", {"cmd": "reel", "duty": 0.3, "until": "stop"})]


@pytest.mark.parametrize("short,long,want", SAME)
def test_both_spellings_mean_the_same(short, long, want):
    assert W.parse(short) == W.parse(long) == W.parse(json.dumps(want)) == want


@pytest.mark.parametrize("typed,right", [
    ("cal seatd", "seated"), ("cal", "cal seated"), ("cal what=", "seated"), ("cal seated now", "cal seated"), ("set spring 0", "springs"), ("set springs", "set springs 1"),
    ("set springs off", "needs a number"), ("set springs true", "needs a number"), ("set require_seated 0", "true or false"), ("set require_seated", "set require_seated false"),
    ("set springs 1 2", "too many"), ("set", "set springs 1"), ("set key=springs", "set springs 1"), ("set k_now 3", "only be read"), ("get sprngs", "springs"),
    ("cok", "cock"), ("claer", "clear"), ("bogus 1", "Commands:"), ("Cock", "cock"), ("clear now", "clear"), ("reel 0.3", "reel duty=0.3"), ("reel max=20", "max_n"),
    ("reel duty=fast", "needs a number"), ("jog", "jog dir=-1"), ("jog ms=500", "jog dir=-1"), ("jog -1 500", "jog dir=-1"), ("fire", "number that arm gave"), ("fire 12", "six digit"),
    ("tow max_n", "tow max_n=15"), ("tow max_n=5 max_n=50", "twice"), ('{"cmd": "tow", "maxn": 5}', "max_n"), ('{"cmd": "cal"}', "cal seated"), ('{"key": "x"}', '"cmd"'),
    ('{"cmd": "clear"', "not complete"), ('{"cmd": "cook"}', "cock"), ('{"cmd": 3}', '"cmd"')])
def test_a_wrong_command_answers_with_the_right_one(typed, right):
    with pytest.raises(ValueError) as e:
        W.parse(typed)
    assert right in str(e.value), str(e.value)


@pytest.mark.parametrize("typed", ["stop", "STOP", "stop!", "Stop now", "pls stop", '{"cmd": "stop"', '{"cmd":"STOP"}', "stopp"])
def test_any_hurried_stop_stops(typed):
    assert W.parse(typed) == {"cmd": "stop"}


def test_estop_curly_quotes_and_blank():
    assert W.parse("ESTOP!!") == {"cmd": "estop"} and W.parse("   ") is None
    assert W.parse("{\u201ccmd\u201d: \u201cclear\u201d}") == {"cmd": "clear"}
    with pytest.raises(ValueError):                         # the name of a setting has the word stop in it
        W.parse("set cock_stop_deg")
    assert W.parse("set cock_stop_deg 395")["val"] == 395


def test_the_lists_are_those_of_the_real_program():
    fw = open(os.path.join(ROOT, "firmware/base/grappstar_base/base_logic.h"), encoding="utf-8").read()
    cmds = set(re.findall(r'!strcmp\(cmd, "(\w+)"\)', fw))
    assert cmds == set(W.COMMANDS), cmds ^ set(W.COMMANDS)
    keys = set(re.findall(r'out\[n\+\+\] = \{"(\w+)"', fw)) | set(re.findall(r'if \(!strcmp\(k, "(\w+)"\)\) \{ c\.\w+ = v != 0', fw))
    assert keys == set(W.SETTINGS), keys ^ set(W.SETTINGS)
    assert set(re.findall(r'!strcmp\(what, "(\w+)"\)', fw)) == set(W.CAL)
    got = set(re.findall(r'if \(!strcmp\(k, "(\w+)"\)\) \{ r\.', fw))
    assert got - set(W.FLAGS) == set(W.ONLY_GET)
