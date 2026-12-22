#!/usr/bin/env python3
"""Generate firmware/base/grappstar_base/params_gen.h from base/spec/params.py.

After ANY change of base/spec/params.py (or of the physics results it feeds) run this one command, from anywhere:

    python3 firmware/base/tools/gen_params.py

then run the tests (scripts/check_all.sh) and upload the base firmware again. Optional: gen_params.py params.py out.h

Every top-level UPPER_CASE value in params.py becomes C macros, flattened with underscores:
  WIPER = dict(stall_a=18.0)        ->  #define P_WIPER_STALL_A 18.0f
  BED = (256.0, 256.0, 260.0)       ->  static const float P_BED[] = {...};  #define P_BED_N 3
  lists of dicts with numbers       ->  one array per key (P_NAME_KEY[]) plus P_NAME_N
  None                              ->  a comment
Strings are emitted as string macros when short and plain ASCII. Booleans become 1 / 0.

params.py is run with GRAPPSTAR_BUILD=D51 (the one-motor base; its D52 winch lives in the same block) and only the
blocks the firmware reads are written (BLOCKS). A few physics results (base/out/d51/physics/d51_physics.json, PHYS
below) follow as P_PHYS_*: the PC simulation and the load checks use them.

P_MAIN_*: the motor as the MAIN SHAFT feels it (the shaft with the index cam, all firmware angles are its angles). With a
MOTOR block in params.py (D53: the motor's white wheel drives the main shaft through a gear pair) speed and torque go
through that gear pair, its losses from base/out/d51/physics/motor_chain.json; without one the WIPER block is used as it is.

The firmware has NO second copy of these numbers. The names it reads are found by scanning its sources, so a name that
was renamed or removed in params.py is an ERROR here (exit 1), not a silent old default.
"""
import json
import math
import os
import re
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DEF_IN = os.path.join(REPO, "base", "spec", "params.py")
DEF_OUT = os.path.join(REPO, "firmware", "base", "grappstar_base", "params_gen.h")

DEF_PHYS = os.path.join(REPO, "base", "out", "d51", "physics", "d51_physics.json")
DEF_CHAIN = os.path.join(REPO, "base", "out", "d51", "physics", "motor_chain.json")
FW_DIR = os.path.join(REPO, "firmware", "base", "grappstar_base")
# physics results: macro name -> path in d51_physics.json
PHYS = {
    "P_PHYS_RANGE_M": ("at_34", "range_m"), "P_PHYS_T_FLIGHT_S": ("at_34", "t_flight_s"),
    "P_PHYS_LOOSE_AFTER_LANDING_M": ("at_34", "overrun_after_landing_m"),
    "P_PHYS_COCK_NM_FULL": ("cock", "torque_nm_full"), "P_PHYS_PRELOAD_N": ("tow_push", "preload_n"),
    "P_PHYS_SPRING_FULL_N": ("launch_accel", "f_carriage_full_n"), "P_PHYS_SPRINGS": ("n_springs",),
    "P_PHYS_DRIVE_EFF": ("reel", "drive_efficiency"),
    "P_PHYS_LINE_GAIN": ("reel", "path_gain_tow"),           # the line's turn over the sled's nose: drum side / dart side
}
# top-level params.py blocks the D51 firmware reads (None = every block, used by the generator tests)
BLOCKS = ["WIPER", "BATTERY", "LINE", "D51"]
BUILD = "D51"


def firmware_names(fw_dir=FW_DIR):
    """Every P_* name the firmware sources use (params_gen.h itself excluded)."""
    names = set()
    for f in sorted(os.listdir(fw_dir)):
        if f.endswith((".h", ".ino")) and f != "params_gen.h":
            with open(os.path.join(fw_dir, f)) as fh:
                names |= set(re.findall(r"\bP_[A-Z][A-Z0-9_]*\b", fh.read()))
    return names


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


def main_shaft(P, chain, warn, reel_phys=None):
    """{name: value} of the motor at the main shaft (P_MAIN_*), and a check of the tension law against it."""
    M = P.get("MOTOR") or {}
    W = P["WIPER"]
    if not M:
        r = dict(n0=W["n0_rpm"], nm=W["stall_nm"], a=W["stall_a"], free=W["free_a"], ratio=1.0, meas=bool(W.get("measured")))
        gain = 1.0
    else:
        gain = float(M["ratio"]) * 0.85                      # no physics file: 15 percent lost
        try:
            with open(chain) as f:
                c = json.load(f)["cases"]["three springs"]
            gain = c["T_main"] / c["T_wheel"]
        except (OSError, KeyError, ValueError):
            warn.append("no usable %s: the motor gear pair counts as 85 percent efficient" % os.path.basename(chain))
        r = dict(n0=M["n0_rpm"] / M["ratio"], nm=M["stall_nm"] * gain, a=M["stall_a"], free=M["free_a"], ratio=M["ratio"], meas=bool(M.get("measured")))
    if not r["meas"]:
        warn.append("the motor is not measured yet: P_MAIN_* (speed, torque, currents) are guesses")
    # the tension law k = (N m per A at the main shaft) x drive / (drum ratio x pack radius) / path (physics d51.py)
    reel, t, rp = P["D51"]["reel"], P["D51"]["tension"], reel_phys or {}
    k = r["nm"] / (r["a"] - r["free"]) * rp.get("drive_efficiency", 0.9) / (reel["rotor_ratio"] * reel["spool_r_full"] / 1000.0) / rp.get("path_gain_tow", 1.0)
    if abs(k / t["k_n_per_a"] - 1) > 0.10:
        warn.append("D51 tension.k_n_per_a is %.2f, but this motor and drum give about %.1f: check params.py (the tow limit leans on it)"
                    % (t["k_n_per_a"], k))
    return {"P_MAIN_N0_RPM": round(r["n0"], 3), "P_MAIN_STALL_NM": round(r["nm"], 3), "P_MAIN_STALL_A": r["a"], "P_MAIN_FREE_A": r["free"],
            "P_MAIN_RATIO": r["ratio"], "P_MAIN_MEASURED": int(r["meas"])}


def generate(inp, out, blocks=None, build=None, phys=None, chain=DEF_CHAIN):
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
    if blocks is not None and "D51" in P:
        lines.append("// the motor at the main shaft (all firmware angles are main shaft angles)")
        rp = None
        if phys:
            with open(phys) as f:
                rp = json.load(f).get("reel")
        for name, v in main_shaft(P, chain, warn, rp).items():
            lines.append("#define %s %s" % (name, fnum(v)))
    if phys:
        with open(phys) as f:
            J = json.load(f)
        lines.append("// physics results (base/out/d51/physics/d51_physics.json)")
        for name, path in PHYS.items():
            v = J
            for k in path:
                v = v.get(k) if isinstance(v, dict) else None
            if is_num(v):
                lines.append("#define %s %s" % (name, fnum(float(v))))
            else:
                warn.append("no %s in %s" % (".".join(path), os.path.basename(phys)))
        # the close-tow cap: how far the line's last turn on the base (the sled's nose) stands above the dart's line knot, and
        # the push the springs hold with margin. push per N = line gain - cos(bend); checked against every row of the physics
        rows, gain = J["tow_push"]["rows"], float(J["reel"]["path_gain_tow"])
        r = rows[1]
        drop = r["dart_m"] * math.tan(math.radians(r["bend_deg"] - P["D51"]["rail_deg"]))
        push = r["t_max_with_margin_n"] * (gain - math.cos(math.radians(r["bend_deg"])))
        for q in rows:
            bend = math.radians(P["D51"]["rail_deg"]) + math.atan(drop / q["dart_m"])
            cap = push / (gain - math.cos(bend))
            if abs(cap / q["t_max_with_margin_n"] - 1) > 0.03:
                warn.append("ERROR: the close-tow cap law gives %.1f N at %.1f m, the physics says %.1f" % (cap, q["dart_m"], q["t_max_with_margin_n"]))
        used = J["tow_push"].get("preload_used_n", J["tow_push"]["preload_n"])
        lines.append("#define P_PHYS_LIP_DROP_M %s" % fnum(round(drop, 3)))
        lines.append("#define P_PHYS_TOW_PUSH_MAX_N %s" % fnum(round(push, 2)))
        lines.append("#define P_PHYS_TOW_PUSH_SPRINGS %s" % fnum(round(used / J["tow_push"]["preload_n"] * J["n_springs"])))
    lines.append("")
    defined = {"P_VERSION"} | {l.split()[1] for l in lines if l.startswith("#define ")}
    defined |= {l.split()[3].split("[")[0] for l in lines if l.startswith("static const")}
    if blocks is not None and phys:
        for e in sorted(firmware_names() - defined):
            warn.append("ERROR: the firmware reads %s but params.py does not define it" % e)
    body = "\n".join(head + ['#define P_VERSION %s' % cstr(str(P.get("VERSION", "?")))] + lines) + "\n"
    with open(out, "w") as f:
        f.write(body)
    return warn, len([l for l in lines if l.startswith(("#define", "static const"))])


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else DEF_IN
    out = sys.argv[2] if len(sys.argv) > 2 else DEF_OUT
    warn, n = generate(inp, out, BLOCKS, BUILD, DEF_PHYS)
    for w in warn:
        print(w if w.startswith("ERROR") else "WARNING: " + w)
    print("wrote %s (%d values) from %s" % (os.path.relpath(out, REPO), n, os.path.relpath(inp, REPO)))
    if any(w.startswith("ERROR") for w in warn):
        sys.exit(1)
