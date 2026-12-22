// Motor drive logic. Plain C++ (no Arduino calls): the sketch passes the hardware in through the callbacks.
//  WiperDrive: BTS7960 on the 3S, the only motor. Soft start ramp (wiper inrush blew a 10 A fuse), a stopped gap before
//    any direction change, current from the IS pins scaled by the duty, over-current trip. (A stalled shaft is found by
//    the logic from the current and the index cam: base_logic.h.)
#pragma once
#include <stdint.h>
#include <math.h>

namespace gb {

struct WiperCfg {
  uint32_t rampMs = 300;          // 0 -> 255 duty
  uint32_t reverseGapMs = 300;    // stopped this long before the direction may change (the index cam cannot tell
                                  // direction, so the coast must be over before the drive reverses)
  float ampsPerVolt = 12.5f;      // BTS7960 IS: 8500 x 1680 / (1680 x 680) with no onboard IS resistor. CALIBRATION.md
  float offsetA = 0;              // learned with "cal current" (motor stopped)
  float tripA = 18; int tripSamples = 6;      // over-current: 6 ticks (30 ms) in a row over tripA (D8)
  uint32_t ignoreMs = 50;         // inrush: no trip in the first 50 ms after a start (D8)
  float hardA = 17;               // except this: never ignored
};

struct WiperDrive {
  WiperCfg c;
  int wantDir = 0, wantDuty = 0;  // what the logic asks for
  int outDir = 0, lastDir = 0;    // what the bridge gets
  float outDuty = 0;
  uint32_t stopT = 0, startT = 0, dutyT = 0;     // dutyT: the output duty last changed here (steady current after it)
  float ampsRaw = 0, amps = 0, zeroA = 0; int tripN = 0;
  float inertA = 0;               // the part of the current that only speeds the shaft up (the logic works it out): no reason to trip
  bool overcurrent = false;       // latched until clearLatches()

  void want(int dir, int duty) { wantDir = dir; wantDuty = dir ? (duty < 0 ? 0 : duty > 255 ? 255 : duty) : 0; }
  bool running() const { return outDir != 0; }
  // stop at once: both PWM low = both low-side FETs on = brake; the worm then self-locks
  void halt(uint32_t now, void (*hw)(int, int)) {
    wantDir = 0; wantDuty = 0;
    if (outDir) stopT = now;
    outDir = 0; outDuty = 0;
    if (hw) hw(0, 0);
  }
  // isVolts: IS pin volts. allowStart false: a stopped motor stays stopped this tick (a running one carries on)
  void tick(uint32_t now, uint32_t dt, float isVolts, void (*hw)(int, int), bool allowStart = true) {
    // current: the IS pin only reports while the high side conducts, so its average is I x duty. Scale back.
    float a = isVolts * c.ampsPerVolt;
    if (!outDir) zeroA += (a - zeroA) * 0.1f;     // what the pin shows with the motor stopped, before the offset ("cal current")
    a -= c.offsetA; if (a < 0) a = 0;
    if (outDir && outDuty > 0) a *= 255.f / (float)(outDuty < 16 ? 16 : outDuty);   // every driven sample (below duty 16 the floor makes it read low, inside the start blanking)
    ampsRaw = a;
    amps += (a - amps) * 0.3f;
    if (outDir) {
      bool over = (ampsRaw - inertA > c.tripA && now - startT >= c.ignoreMs) || ampsRaw > c.hardA;
      if (over) { if (++tripN >= c.tripSamples) overcurrent = true; } else tripN = 0;
    } else tripN = 0;

    if (outDir && (wantDir != outDir || wantDuty == 0)) {   // stop first; a new direction waits for the gap
      int wd = wantDir, wu = wantDuty; halt(now, hw); wantDir = wd; wantDuty = wu;
    }
    if (!outDir && wantDir && wantDuty > 0 && !overcurrent && allowStart &&
        (lastDir == 0 || wantDir == lastDir || now - stopT >= c.reverseGapMs)) {
      outDir = lastDir = wantDir; outDuty = 0; startT = dutyT = now;
    }
    if (outDir) {
      float was = outDuty;
      if (wantDuty > outDuty) { outDuty += 255.f * dt / c.rampMs; if (outDuty > wantDuty) outDuty = (float)wantDuty; }
      else outDuty = (float)wantDuty;
      if (fabsf(outDuty - was) > 3) dutyT = now;
    }
    if (overcurrent) { if (outDir) stopT = now; outDir = 0; outDuty = 0; wantDir = 0; wantDuty = 0; }
    if (hw) hw(outDir, (int)outDuty);
  }
  void clearLatches() { overcurrent = false; tripN = 0; }
};

}  // namespace gb
