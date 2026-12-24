"""Every launcher command that is printed in the papers must be one that works: in the console (comms/console_words.py), and the long
lines also in the real program of the launcher (basesim). A person types them beside a loaded launcher.

One spelling in the papers: `cal seated`, `set springs 0`, `get free_a`, everything else `name=value` (`jog dir=-1 ms=500`)."""
import json
import os
import re
import shlex
import subprocess

import pytest

from basesim_transport import find_basesim, start_basesim
from grappstar import cli
from grappstar.comms import console_words as W

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# old papers that tell what once was: nobody types from them
HISTORY = ("docs/review/", "docs/test_runs/", "docs/LOG.md", "docs/README_", "docs/build/REPORT.md", "firmware/base/REPORT.md", "base/spec/BASE_SPEC.md",
           "base/spec/DECISIONS.md", "firmware/set_before/",            # another small machine with its own program and its own words
           "docs/build/fix_it/SOURCES.md", "docs/build/fix_it/NO_ANSWER.md")
BAD = ("BAD_JSON", "UNKNOWN_CMD", "BAD_KEY", "BAD_ID", "NO_CMD", "TOO_LONG", "BAD_ARG")


def papers():
    out = []
    for top in ("docs", "base", "firmware"):
        for d, sub, files in os.walk(os.path.join(ROOT, top)):
            sub[:] = [s for s in sub if s not in ("node_modules", ".venv", "out", "build_out", "__pycache__")]
            for f in files:
                p = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/")
                if f.endswith((".md", ".html")) and not p.startswith(HISTORY):
                    out.append(p)
    return sorted(out + ["jetson/README.md"])


def printed():
    """(paper, line number, "json" | "short" | "shell", text)"""
    out, words = [], "|".join(W.COMMANDS)
    for p in papers():
        for i, l in enumerate(open(os.path.join(ROOT, p), encoding="utf-8", errors="replace"), 1):
            l = l.replace('\\"', '"').replace("&quot;", '"')
            for m in re.finditer(r'\{(?:\s*"id"\s*:\s*[^,{}]+,)?\s*"cmd"\s*:[^{}]*\}', l):
                out.append((p, i, "json", m.group()))
            for m in re.finditer(r"(?:`|<code>)((?:%s) [^`<]+)(?:`|</code>)" % words, l):
                if " / " not in m.group(1) and " --" not in m.group(1) and not m.group(1).startswith("arm "):       # the dart's button, shell words
                    out.append((p, i, "short", m.group(1)))
            for m in re.finditer(r"^-> ([^<(]+)", l if p.endswith("PROTOCOL.md") else ""):
                for c in m.group(1).replace("{token}", "123456").split(";"):
                    out.append((p, i, "protocol", c.split("...")[0].strip().rstrip(",")))
            for m in re.finditer(r"python3 -m grappstar (base [^`<|]+)", l):
                out.append((p, i, "shell", m.group(1)))
    return out


ALL = printed()


def test_there_is_something_to_test():
    kinds = {k: sum(1 for x in ALL if x[2] == k) for k in ("json", "short", "protocol", "shell")}
    assert kinds["json"] > 40 and kinds["short"] > 20 and kinds["protocol"] > 8 and kinds["shell"] > 10, kinds


def test_every_printed_command_is_understood():
    wrong = []
    for p, i, k, t in ALL:
        if k == "shell":
            continue
        for c in ([t] if k != "protocol" else [x.strip() for x in t.split(",")] if not t.startswith("{") else [t]):
            try:
                got = W.parse(c)
                assert got["cmd"] in ("stop", "estop") or c.lstrip().startswith("{") or c.split()[0] == got["cmd"]
            except (ValueError, AssertionError) as e:
                wrong.append(f"{p}:{i}  {c}  ->  {e}")
    assert not wrong, "\n".join(wrong)


def test_one_spelling():
    wrong = [f"{p}:{i}  {t}" for p, i, k, t in ALL if k == "short" and re.search(r"\b(what|key|val|token)=", t)]
    assert not wrong, "\n".join(wrong) + "\nwrite: cal seated, set springs 0, fire 123456"


def test_every_printed_shell_line_has_a_command_that_exists():
    src = open(cli.__file__, encoding="utf-8").read()
    known = set(re.findall(r'"([a-z]+)"', re.search(r'"base", help=.*?choices=\[(.*?)\]', src, re.S).group(1)))
    wrong = []
    for p, i, k, t in ALL:
        if k == "shell":
            w = re.split(r"\s", t)[1].strip("`.,;:)")
            if w and w not in known and not w.startswith("<"):
                wrong.append(f"{p}:{i}  {t}")
            m = re.match(r"base cmd ('.*?')", t)
            if m:
                W.check(json.loads(shlex.split(m.group(1))[0]))
    assert not wrong, "\n".join(wrong)


@pytest.mark.slow
@pytest.mark.skipif(find_basesim() is None, reason="basesim not built")
def test_the_real_program_understands_every_printed_command():
    proc, b = start_basesim(speed=20)
    wrong, n = [], 0
    try:
        for c in sorted({json.dumps({a: v for a, v in W.parse(t).items() if a != "id"}, sort_keys=True)
                         for p, i, k, t in ALL if k in ("json", "short")}):
            o = json.loads(c)
            r = b.cmd(o.pop("cmd"), check=False, timeout=5.0, **o)
            n += 1
            if r.get("err") in BAD:
                wrong.append(f"{c} -> {r['err']}")
            b.cmd("stop", check=False, timeout=5.0)
    finally:
        b.close()
    assert n > 30 and not wrong, "\n".join(wrong)
