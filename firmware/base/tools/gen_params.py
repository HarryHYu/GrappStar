#!/usr/bin/env python3
"""Generate firmware/base/grappstar_base/params_gen.h from base/spec/params.py.

Usage (from anywhere):  python3 firmware/base/tools/gen_params.py [path/to/params.py] [out.h]
Defaults: <repo>/base/spec/params.py and <repo>/firmware/base/grappstar_base/params_gen.h.

Every top-level UPPER_CASE value in params.py becomes C macros, flattened with underscores:
  WIPER = dict(stall_a=18.0)        ->  #define P_WIPER_STALL_A 18.0f
  BED = (256.0, 256.0, 260.0)       ->  static const float P_BED[] = {...};  #define P_BED_N 3
  lists of dicts with numbers       ->  one array per key (P_NAME_KEY[]) plus P_NAME_N
  None                              ->  a comment (the firmware then uses its own default, see config.h)
Strings are emitted as string macros when short and plain ASCII. Booleans become 1 / 0.
The firmware only ever uses P_* names behind #ifdef, so a missing or renamed value falls back to the firmware
default (config.h) instead of breaking the build; EXPECTED below lists the names the firmware expects so a rename
shows up as a WARNING here.

D51 (fire-and-reel MVP, base/spec/D51.md): params.py is run with GRAPPSTAR_BUILD=D51 (its D51 overlay; the version
string becomes "1.6.0-D51") and only the blocks the D51 firmware reads are written (BLOCKS). The D50 drum, aim and
reel blocks stay in params.py for the archived D50 build (branch archive/d50-final), not in the firmware.
"""
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DEF_IN = os.path.join(REPO, "base", "spec", "params.py")
DEF_OUT = os.path.join(REPO, "firmware", "base", "grappstar_base", "params_gen.h")

# names the firmware reads (config.h / base_logic.h). Missing ones only warn: config.h has a default for each (the
# test test_gen_params.py fails when the real params.py lacks one, so a rename in params cannot pass unnoticed).
EXPECTED = [
    "P_WIPER_STALL_A", "P_WIPER_FREE_A", "P_WIPER_N0_RPM",
    "P_D51_RAIL_DEG", "P_D51_SHOT_CYCLE_DEG", "P_D51_SHOT_HOME_OPEN_DEG", "P_D51_SHOT_COCK_STOP_DEG",
    "P_D51_SHOT_RELEASE_DEG", "P_D51_INDEX_BUMP_DEG",
    "P_D51_REEL_ROTOR_RATIO", "P_D51_REEL_SPOOL_R_EMPTY", "P_D51_REEL_SPOOL_R_FULL", "P_D51_REEL_LINE_M",
    "P_D51_TENSION_K_N_PER_A", "P_D51_TENSION_OFFSET_N", "P_D51_TENSION_TAKEUP_N", "P_D51_TENSION_APPROACH_N",
    "P_D51_TENSION_TOW_LIMIT_N", "P_D51_TENSION_TOW_LIMIT_MAX_N",
    "P_D51_TRIPS_A_COCK", "P_D51_TRIPS_A_TAKE_UP", "P_D51_TRIPS_A_TOW", "P_D51_TRIPS_A_REEL_IN",
    "P_D51_TRIPS_A_APPROACH", "P_D51_TRIPS_A_BLANK_MS", "P_D51_TRIPS_A_HOLD_MS", "P_D51_TRIPS_A_TOW_AVG_MS",
]
# top-level params.py blocks the D51 firmware reads (None = every block, used by the generator tests)
BLOCKS = ["WIPER", "BATTERY", "LINE", "D51"]
BUILD = "D51"


def cname(parts):
    s = "_".join(str(p) for p in parts)
    out = []
    for ch in s:
        out.append(ch.upper() if ch.isalnum() else "_")
    name = "".join(out)
    while "__" in name:
        name = name.replace("__", "_")
    return "P_" + name.strip("_")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))


def fnum(v):
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    r = repr(float(v))
    if "e" in r or "E" in r:
        return "%.9gf" % v if "." in ("%.9g" % v) or "e" in ("%.9g" % v) else "%.9g.0f" % v
    return r + "f"


def cstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def emit(lines, parts, v, warn):
    name = cname(parts)
    if v is None:
        lines.append("// %s: not set in params.py (firmware default used)" % name)
    elif isinstance(v, bool) or is_num(v):
        lines.append("#define %s %s" % (name, fnum(v)))
    elif isinstance(v, str):
        if len(v) <= 80 and all(32 <= ord(c) < 127 for c in v):
            lines.append("#define %s %s" % (name, cstr(v)))
    elif isinstance(v, dict):
        for k, x in v.items():
            emit(lines, parts + [k], x, warn)
    elif isinstance(v, (list, tuple)):
        if len(v) == 0:
            lines.append("#define %s_N 0" % name)
        elif all(is_num(x) or isinstance(x, bool) for x in v):
            lines.append("static const float %s[] = {%s};" % (name, ", ".join(fnum(float(x)) for x in v)))
            lines.append("#define %s_N %d" % (name, len(v)))
        elif all(isinstance(x, str) for x in v):
            lines.append("static const char* const %s[] = {%s};" % (name, ", ".join(cstr(x) for x in v)))
            lines.append("#define %s_N %d" % (name, len(v)))
        elif all(isinstance(x, dict) for x in v):
            keys = []
            for x in v:
                for k in x:
                    if k not in keys:
                        keys.append(k)
            lines.append("#define %s_N %d" % (name, len(v)))
            for k in keys:
                col = [x.get(k) for x in v]
                if all(is_num(c) or isinstance(c, bool) for c in col):
                    lines.append("static const float %s[] = {%s};" % (cname(parts + [k]), ", ".join(fnum(float(c)) for c in col)))
                elif all(isinstance(c, str) for c in col):
                    lines.append("static const char* const %s[] = {%s};" % (cname(parts + [k]), ", ".join(cstr(c) for c in col)))
        elif all(isinstance(x, (list, tuple)) and all(is_num(y) for y in x) for x in v) and len({len(x) for x in v}) == 1:
            w = len(v[0])
            lines.append("static const float %s[][%d] = {%s};" % (name, w, ", ".join("{" + ", ".join(fnum(float(y)) for y in x) + "}" for x in v)))
            lines.append("#define %s_N %d" % (name, len(v)))
        else:
            warn.append("skipped %s (mixed list)" % name)
    else:
        pass  # functions, modules, classes: not data


def generate(inp, out, blocks=None, build=None):
    if build:
        os.environ["GRAPPSTAR_BUILD"] = build
    P = runpy.run_path(inp)
    lines, warn = [], []
    head = [
        "// GENERATED by firmware/base/tools/gen_params.py from base/spec/params.py. Do not edit: edit params.py and rerun.",
        "// params.py VERSION: %s" % P.get("VERSION", "?"),
        "#pragma once",
        "",
    ]
    for k, v in P.items():
        if not k.isupper() or k.startswith("_") or callable(v) or k in ("VERSION", "BUILD"):
            continue
        if blocks is not None and k not in blocks:
            continue
        emit(lines, [k], v, warn)
    lines.append("")
    defined = {l.split()[1] for l in lines if l.startswith("#define ")}
    defined |= {l.split()[3].split("[")[0] for l in lines if l.startswith("static const")}
    for e in EXPECTED:
        if e not in defined:
            warn.append("firmware expects %s (default used)" % e)
    body = "\n".join(head + ['#define P_VERSION %s' % cstr(str(P.get("VERSION", "?")))] + lines) + "\n"
    with open(out, "w") as f:
        f.write(body)
    return warn, len([l for l in lines if l.startswith(("#define", "static const"))])


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else DEF_IN
    out = sys.argv[2] if len(sys.argv) > 2 else DEF_OUT
    warn, n = generate(inp, out, BLOCKS, BUILD)
    for w in warn:
        print("WARNING:", w)
    print("wrote %s (%d values) from %s" % (os.path.relpath(out, REPO), n, os.path.relpath(inp, REPO)))
