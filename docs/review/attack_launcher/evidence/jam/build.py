"""Copies the repository's own test bench to a temporary folder, adds a collar that does not let go to the plant (not to the program) and builds jam.cpp.
    python3 build.py [folder]       the program under test is firmware/base/grappstar_base, untouched"""
import os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, "../../../../..")); W = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
os.makedirs(W + "/test", exist_ok=True)
shutil.copytree(R + "/firmware/base/grappstar_base", W + "/grappstar_base", dirs_exist_ok=True)
s = open(R + "/firmware/base/test/sim.h").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("  double dogGap = 0; ", "  bool jam = false, hung = false, met = false; double hang = 0, fall = 0; int falls = 0, lockedShots = 0;   // ADDED: the collar stays in the drum; the sled hangs on the line at `hang` m\n"
    "  double springAt(double m) const { return preloadN + (springFullN - preloadN) * fmin(m, 0.2409) / 0.2409; }\n  double dogGap = 0; ")
rep("    if (dartIn) return slack < 0 ? -slack * seatK : 0;", "    if (hung) return springAt(hang);\n    if (dartIn) return slack < 0 ? -slack * seatK : 0;")
rep("  bool carriageHome() const {\n", "  bool carriageHome() const {\n    if (hung) return hang < 0.007;\n")
rep("    if (dartIn) { slack -= wound; return; } ", "    if (hung) { hang += wound; return; }\n    if (dartIn) { slack -= wound; return; } ")
rep("      double c1 = fmax(0.0, clutch - d / c.clutchDeg);",
    "      bool held = jam && clutch >= 1;\n"
    "      if (held) { double pay = d / 360.0 * c.rotorRatio * 2 * M_PI * rPack(); onSpool -= pay;\n"
    "        if (hung) { hang -= pay; if (hang <= 0) { slack = -hang; hang = 0; hung = false; fired = cockPh > c.releaseDeg - 1; releaseT = t - 1000; } }\n"
    "        else if (dartIn) slack += pay; else { lineOut += pay; loose += pay; } }\n"
    "      if (hung && cockPh > 2 && cockPh < 400 && !fired) met = true;              // the big gear's teeth come round to a sled that is not at the front\n"
    "      double c1 = held ? 1.0 : fmax(0.0, clutch - d / c.clutchDeg);")
rep("          fired = true; shots++; releaseT = t;\n", "          if (held && slack < 0.2409) { fired = true; hung = true; falls++; fall = fmax(0.0, slack); hang = 0.2409 - fall; slack = 0; releaseT = t; }\n          else {\n          if (held) lockedShots++;\n          fired = true; shots++; releaseT = t;\n")
rep("onSpool -= lineOut + fmax(0.0, slack); slack = 0; }\n        }", "onSpool -= lineOut + fmax(0.0, slack); slack = 0; }\n          } }")
rep("        if (dartIn) slack += carriageTravel() - travel0;      //", "        if (dartIn && !hung) slack += carriageTravel() - travel0;      //")
open(W + "/test/sim.h", "w").write(s)
shutil.copy(R + "/firmware/base/test/test_base.cpp", W + "/test/")
shutil.copy(H + "/jam.cpp", W + "/test/")
subprocess.run(["g++", "-std=c++17", "-O2", "-w", "-o", W + "/jam", W + "/test/jam.cpp"], check=True); print(W + "/jam")
