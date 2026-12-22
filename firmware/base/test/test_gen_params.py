#!/usr/bin/env python3
"""Tests for tools/gen_params.py: value shapes, the D51 block filter, and that the output compiles as C++."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import gen_params  # noqa: E402

passed = failed = 0
def check(cond, msg):
    global passed, failed
    if cond: passed += 1
    else: failed += 1; print("  FAIL", msg)

def gen(name, blocks=None):
    out = tempfile.mktemp(suffix=".h")
    warn, n = gen_params.generate(os.path.join(HERE, "fixtures", name), out, blocks)
    return open(out).read(), warn, out

def compiles(header):
    src = tempfile.mktemp(suffix=".cpp")
    open(src, "w").write('#include "%s"\nint main(){return 0;}\n' % header)
    r = subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", "-Wno-unused-variable", "-c", src, "-o", os.devnull], capture_output=True, text=True)
    if r.returncode: print(r.stderr[:2000])
    return r.returncode == 0

print("gen_params: sample shapes")
h, warn, path = gen("params_sample.py")
check("#define P_WIPER_STALL_A 18.0f" in h, "dict float")
check("#define P_WIPER_MEASURED 0" in h, "bool")
check('#define P_WIPER_NOTE "12 V"' in h, "string")
check("// P_WIPER_HOLES: not set" in h, "None")
check("static const float P_BED[] = {256.0f, 256.0f, 260.0f};" in h and "#define P_BED_N 3" in h, "tuple")
check('#define P_SPRAG_ROLES_1 "cock"' in h, "int-keyed dict")
check('static const char* const P_NAMES[] = {"a", "b"};' in h, "string list")
check("static const float P_STEPS_T[] = {0.0f, 1.5f};" in h and "#define P_STEPS_N 2" in h, "list of dicts")
check("static const float P_GRID[][2]" in h, "2-D list")
check(any("P_MIXED" in w for w in warn), "mixed list warned")
check("HELPER" not in h, "functions skipped")
check("P_AIMTAB" not in h, "no derived aim table (D51 has no aim train)")
check(compiles(path), "sample header compiles")
print("gen_params: block filter")
h2, w2, p2 = gen("params_sample.py", ["WIPER"])
check("#define P_WIPER_STALL_A 18.0f" in h2 and "P_BED" not in h2 and "P_SPRAG" not in h2, "only the listed blocks")
check(compiles(p2), "filtered header compiles")
print("gen_params: the real params.py (D51 build, firmware blocks)")
real = os.path.join(HERE, "..", "..", "..", "base", "spec", "params.py")
out = tempfile.mktemp(suffix=".h")
wr, nr = gen_params.generate(real, out, gen_params.BLOCKS, gen_params.BUILD, gen_params.DEF_PHYS)
hr = open(out).read()
check(nr > 10 and compiles(out), "real params.py generates a header that compiles")
check("P_DRUM_" not in hr and "P_AIM_" not in hr and "P_REEL_CAPSTAN" not in hr, "no D50 drum, aim or capstan values in the D51 header")
check("-D51" in hr.split("\n")[1], "params run with the D51 overlay")
missing = [w for w in wr if w.startswith("ERROR") or w.startswith("no ")]
check(not missing, "params.py and the physics file define every name the firmware reads (%s)" % "; ".join(missing))
names = gen_params.firmware_names()
check(len(names) > 25 and "P_D51_COCK_STEPS_PLAY_DEG" in names and "P_PHYS_LIP_DROP_M" in names, "the firmware's names are found by scanning its sources")
committed = open(gen_params.DEF_OUT).read()
check(committed == hr, "the committed params_gen.h is up to date (run: python3 firmware/base/tools/gen_params.py)")
print("\n%d checks, %d passed, %d failed: %s" % (passed + failed, passed, failed, "FAILURES" if failed else "ALL PASS"))
sys.exit(1 if failed else 0)
