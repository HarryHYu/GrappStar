// PC simulation of the base station hardware for the firmware tests (base/spec/D51.md v3, D52 winch): the wiper motor (DC
// motor with inertia, self-locking worm), the BTS7960 current output, the launch train (36 deg of lost motion, one-way
// clutch #1 forward, the backstop on backward turns, the rack draws the carriage against the springs, the plateau at full
// draw, the last tooth lets it go), the self-clutching winch (the collar screws in on backward turns and out on forward
// ones, the drum is free with the collar out), the line (loose line from every bit of draw, the dart in the carriage,
// flight, loose line after the landing, a free or anchored dart, a snag), the contacts SW_HOME, SW_SEATED, SW_INDEX
// (6-bump cam) and the battery. Faults and building tolerances can be injected. One global instance (the firmware Io
// uses plain function pointers).
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <string>
#include <vector>
#include "../grappstar_base/base_logic.h"

struct Sim {
  gb::Cfg c;                       // copy of the firmware config (geometry as built)
  // ---- truth
  double wiperDeg = 0;             // wiper output angle
  double cockPh = 0;               // big gear phase (forward sleeve deg from rest)
  double lead = 0;                 // the wiper is this far ahead of the launch sleeve (0 .. playDeg + lockDeg)
  double clutch = 1;               // winch collar: 1 in the drum's dogs, 0 out
  double dogGap = 0;               // wiper deg the collar still turns before its dogs push the drum
  bool fired = false; int shots = 0;
  bool dartIn = true;              // the dart sits in the carriage (seated when the carriage is home)
  double slack = 0;                // loose line behind the dart while it is in the carriage (m); negative: stretched
  double lineOut = 0.0;            // m of line off the drum beyond the carriage while the dart is out
  double loose = 0;                // ... of it lying loose (the drum overran at the landing)
  double onSpool = 0;              // line on the drum (m); set to the full drum in the constructor
  double anchorTautAt = -1;        // anchored dart: the line goes taut when lineOut reaches this (-1 = free dart)
  double anchorK = 40;             // N per m of line wound in after taut
  double snagAt = -1;              // a free dart snags when lineOut drops to this (-1 = never)
  double dragN = 1.5;              // a free dart dragged over the ground
  bool looseEnd = false;           // no dart tied on: the line end is loose (no tension, it just winds)
  double seatK = 4000;             // N per m once the dart presses the pusher (line straight in the carriage)
  double lineOutAfterShot = 3.5;   // flight
  double looseAfterShot = 0;       // the drum's overrun at the landing (physics: 0.57 m)
  double peakTension = 0;          // highest dart-side tension (tests)
  double slackAtShot = -1, maxSlack = 0; int collarAtShot = 0; int dryFires = 0;   // shot checks (a collar still in the dogs would hold the drum)
  // ---- building tolerances and wear (the firmware does not know them)
  double playDeg = 36;             // the real lost motion of the hex ring
  double lockDeg = 0;              // one-way clutch #1 turns this far before it grips
  double backDeg = 0;              // the backstop lets the big gear roll back this far at every reversal
  double dogMax = 0;               // the collar's dogs meet the drum's this late (0 .. dogMax wiper deg, changing)
  double landDeg = 24;             // the real width of the cam lands
  double seatOpenDeg = 13.5;       // SW_SEATED opens here in a draw (its lever is a separate printed part; in the model it opens later, about 55)
  // ---- drive inputs
  int wDir = 0, wDuty = 0;
  // ---- motor model: 0.909 N m per amp above free (physics D51), so the firmware's default tension law is right
  double n0rpm = P_MAIN_N0_RPM, stallNm = P_MAIN_STALL_NM, stallA = P_MAIN_STALL_A, freeA = P_MAIN_FREE_A, vbat0 = 12.4, rint = 0.05;
  double amps = 0;
  double inertiaMs = 30;           // time constant of the shaft: speeding up, running down (braked)
  double vel = 0;                  // wiper speed, deg/s, signed
  double noiseA = 0;               // current reading noise (A, +-)
  double cockMaxNm = P_PHYS_COCK_NM_FULL, preloadN = P_PHYS_PRELOAD_N, springFullN = P_PHYS_SPRING_FULL_N;   // physics
  double plateauNm = 0.5;          // friction on the last tooth's flat top at full draw. GUESS
  // the winch: drag pad and collar finger while winding (N m at the wiper) and the drum-side / dart-side tension ratio.
  // 0 = derived from the firmware config, so the plant is a bench calibrated to the params tension law
  double rotorDragNm = 0;
  double pathGain = 0;
  double mesh = P_PHYS_DRIVE_EFF;  // drive efficiency (two spur meshes, the idler pin, the bushings)
  // the push of the line on the carriage per N of tension: gain - cos(rail + atan(lipDropM / d)) for the dart at d m. The drop
  // is the physics one (P_PHYS_LIP_DROP_M). pushFrac >= 0 overrides it with a constant
  double pushFrac = -1, lipDropM = P_PHYS_LIP_DROP_M, lineInBaseM = 0.3;
  // ---- sensors
  double camOff = 17;              // where bump 0 of the index cam sits on the shaft (deg)
  bool camBroken = false;          // SW_INDEX never closes
  double isAmpsPerVolt = 12.5;     // the real current scale (the firmware has its own: WiperCfg)
  bool isDead = false;             // the current wire is off (reads 0)
  double isIdleV = 0;              // ... or floats: volts read with the motor stopped (a bare board)
  bool vbatWired = true; double vbatOverride = -1;
  uint32_t flightHomeMs = 45;      // SW_HOME closes this long after the release (the carriage flies home)
  uint32_t reboundMs = 0;          // SW_HOME bounces open this long after a release (D45: the PLA stop)
  // ---- fault injection
  uint16_t swStuckClosed = 0, swStuckOpen = 0;   // physical bits
  uint16_t swChatter = 0; uint32_t chatterSeed = 1;
  double extraLoadNm = 0;          // stall injection
  bool searBroken = false;         // the last tooth never lets go (no release)
  bool springGone = false;         // the drive pin sheared: the wiper turns nothing
  // ---- log
  std::vector<std::string> out;
  gb::Saved nvs; bool nvsHas = false; int saves = 0; uint32_t saveSeq = 0, saveT = 0;
  uint32_t t = 0, releaseT = 0;
  uint32_t rnd = 7;
  double rand01() { rnd = rnd * 1664525u + 1013904223u; return (rnd >> 8) / 16777216.0; }

  // SIM_SPRING=1.17 in the environment: the plant's springs are that much stronger than the program believes (they were never weighed)
  Sim() { onSpool = c.lineTotalM; if (getenv("SIM_SPRING")) { sprK = atof(getenv("SIM_SPRING")); setSprings(P_PHYS_SPRINGS); } }
  // fit n springs (a fraction: rubber bands for the first bench test)
  double sprK = 1;
  void setSprings(double n) { double f = sprK * n / P_PHYS_SPRINGS; cockMaxNm = P_PHYS_COCK_NM_FULL * f; preloadN = P_PHYS_PRELOAD_N * f; springFullN = P_PHYS_SPRING_FULL_N * f; }
  double kSim() const { return (stallA - freeA) / stallNm; }                     // A per N m at the wiper
  double dragNm() const { return rotorDragNm > 0 ? rotorDragNm : fmax(0.0, -c.tensOffsetN / (c.kNperA * kSim())); }
  double gain() const { return pathGain > 0 ? pathGain : mesh / (kSim() * c.kNperA * c.rotorRatio * c.spoolRFull / 1000.0); }
  double rPack() const {           // pack radius (m), same packing as the firmware model
    double on = onSpool < 0 ? 0 : onSpool > c.lineTotalM ? c.lineTotalM : onSpool;
    double re = c.spoolREmpty, rf = c.spoolRFull;
    return sqrt(re * re + (rf * rf - re * re) * on / c.lineTotalM) / 1000.0;
  }
  bool engaged() const { return !fired && cockPh > 2; }
  double carriageTravel() const {  // m drawn back from the front stop: linear up to full draw, then the plateau
    if (!engaged()) return 0;
    return c.mmPerDeg * (fmin(cockPh, c.fullDrawDeg) - 2) / 1000.0;
  }
  double cockLoad() const {        // N m at the wiper while the sleeve drives the big gear
    if (!engaged()) return 0.05;
    if (cockPh >= c.fullDrawDeg) return plateauNm;
    double f = cockPh / c.fullDrawDeg;
    return cockMaxNm * (preloadN + (springFullN - preloadN) * f) / springFullN;
  }
  double tension() const {         // dart side, N
    if (dartIn) return slack < 0 ? -slack * seatK : 0;
    if (!looseEnd && anchorTautAt >= 0 && lineOut < anchorTautAt) return (anchorTautAt - lineOut) * anchorK;   // (loose line is part of the slack in front of the anchor)
    if (looseEnd || loose > 0) return 0;
    if (lineOut < 0) return -lineOut * seatK;                 // jammed against a drawn carriage
    if (anchorTautAt >= 0) return 0;
    if (snagAt >= 0 && lineOut < snagAt) return (snagAt - lineOut) * anchorK + dragN;
    return lineOut > 0 ? dragN : 0;
  }
  bool carriageHome() const {
    if (fired && t - releaseT < flightHomeMs) return false;
    if (fired && reboundMs && t - releaseT > flightHomeMs + 30 && t - releaseT < flightHomeMs + 30 + reboundMs) return false;   // D45 rebound
    if (pushed()) return false;
    return fired || cockPh < c.homeOpenDeg;
  }
  double pushPerN() const {
    if (pushFrac >= 0) return pushFrac;
    double d = fmax(0.01, lineOut - lineInBaseM);
    return P_PHYS_LINE_GAIN - cos(c.railDeg * M_PI / 180 + atan(lipDropM / d));
  }
  bool pushed() const { return !dartIn && tension() * pushPerN() > preloadN && (fired || cockPh < c.homeOpenDeg); }
  bool seated() const { return dartIn && (fired ? carriageHome() : cockPh < seatOpenDeg); }

  uint16_t contactsRaw() {
    uint16_t b = 0;
    auto setb = [&](int id, bool v) { int bit = c.swBit[id]; if (bit >= 0 && v) b |= (1 << bit); };
    setb(gb::SW_HOME, carriageHome());
    setb(gb::SW_SEATED, seated());
    { double m = fmod(wiperDeg - camOff, 60.0); if (m < 0) m += 60; setb(gb::SW_INDEX, !camBroken && m < landDeg); }
    b |= swStuckClosed; b &= ~swStuckOpen;
    if (swChatter) { chatterSeed = chatterSeed * 1103515245u + 12345u; if ((chatterSeed >> 16) & 1) b ^= swChatter; }
    return b;
  }

  void wind(double wiperBack) {    // the drum winds
    double wound = wiperBack / 360.0 * c.rotorRatio * 2 * M_PI * rPack();
    onSpool += wound;
    if (dartIn) { slack -= wound; return; }                   // straight line: the tension rises fast (seatK)
    lineOut -= wound; loose = fmax(0.0, loose - wound);
    if (lineOut <= 0 && (fired || cockPh < c.homeOpenDeg)) { dartIn = true; slack = lineOut; lineOut = 0; }   // tail first into the carriage
    // (carriage drawn: the dart jams at the carriage, lineOut goes negative and the tension rises)
  }
  void freeDrum() {                // the collar is out: a tight line turns the drum back until only the drag pad holds
    if (dartIn && slack < -0.5 / seatK) { onSpool += slack + 0.5 / seatK; slack = -0.5 / seatK; }
    if (!dartIn && anchorTautAt >= 0 && lineOut < anchorTautAt) { onSpool -= anchorTautAt - lineOut; lineOut = anchorTautAt; }
  }

  // advance the truth by dt ms
  void step(uint32_t dt) { for (uint32_t i = 0; i < dt; i++) step1(); }
  void step1() {
    const double s = 0.001;
    int dir = wDir && wDuty > 0 ? wDir : 0, way = dir ? dir : vel > 0 ? 1 : vel < 0 ? -1 : 0;
    // ---- load at the wiper
    double load = extraLoadNm + 0.02, full = playDeg + lockDeg;
    if (way > 0 && lead >= full && !springGone) load += cockLoad() + (searBroken && !fired && cockPh > c.releaseDeg - 0.3 ? 20 * stallNm : 0);   // (the tooth holds the rack: jammed)
    if (way < 0 && clutch >= 1 && dogGap <= 0) load += dragNm() + c.rotorRatio * rPack() * gain() * tension() / mesh;
    double frac = dir ? wDuty / 255.0 * vbat() / 12.6 : 0, w0 = n0rpm * 6;
    double v = fabs(vel);
    if (dir && vel * dir < 0) { amps = freeA; vel = 0; v = 0; }   // (the drive never reverses a turning shaft: the gap)
    double tgt = w0 * (frac - load / stallNm);                 // the worm never lets the load turn the shaft back
    v += (fmax(tgt, 0.0) - v) * (inertiaMs > 0 ? 1.0 / inertiaMs : 1.0); if (v < 0.5 && tgt <= 0) v = 0;
    vel = way * v;
    if (dir) { amps = freeA + (stallA - freeA) * (frac - v / w0); double cap = stallA * frac; if (v == 0 || amps > fmax(cap, freeA)) amps = v == 0 ? cap : fmax(cap, freeA); if (amps < 0) amps = 0; }
    else amps = 0;
    double d = vel * s;
    wiperDeg += d;
    if (d > 0) {                                              // forward: the collar screws out, the play, then the big gear
      double c1 = fmax(0.0, clutch - d / c.clutchDeg); if (c1 <= 0 && clutch > 0) dogGap = dogMax * rand01();
      clutch = c1; if (clutch <= 0.8) freeDrum();
      double play = fmin(d, full - lead); lead += play; double adv = springGone ? 0 : d - play;
      if (adv > 0) { rolled = 0;
        double before = cockPh, travel0 = carriageTravel(); cockPh += adv;
        if (dartIn) slack += carriageTravel() - travel0;      // the carriage takes the dart back: loose line
        if (slack > maxSlack) maxSlack = slack;
        if (!fired && !searBroken && before < c.releaseDeg && cockPh >= c.releaseDeg) {
          fired = true; shots++; releaseT = t;
          slackAtShot = slack; if (clutch > 0.15) collarAtShot++;
          if (!dartIn) dryFires++;
          if (dartIn) { dartIn = false; lineOut = lineOutAfterShot + looseAfterShot; loose = looseAfterShot; onSpool -= lineOut + fmax(0.0, slack); slack = 0; }
        }
        if (fired && cockPh >= c.cycleDeg - 5) { cockPh -= c.cycleDeg; fired = false; } }
    } else if (d < 0) {                                       // backward: the collar screws in, then the drum winds
      double back = -d; lead = fmax(0.0, lead - back);
      if (engaged() && cockPh < c.fullDrawDeg && rolled < backDeg) { double r = fmin(back, backDeg - rolled), t0 = carriageTravel(); rolled += r; cockPh -= r; if (dartIn) slack += carriageTravel() - t0; }
      double in = fmin(back, (1 - clutch) * c.clutchDeg); clutch += in / c.clutchDeg; if (clutch > 0.99999) clutch = 1; back -= in;
      if (back > 0 && dogGap > 0) { double g = fmin(back, dogGap); dogGap -= g; back -= g; }
      if (back > 0) wind(back);
    }
    double tn = tension(); if (tn > peakTension) peakTension = tn;
    t++;
  }
  double rolled = 0;
  double vbat() const { if (vbatOverride >= 0) return vbatOverride; return vbat0 - rint * amps; }
};

extern Sim S;

// Io callbacks into the global sim
inline void simWiper(int dir, int duty) { S.wDir = dir; S.wDuty = duty; }
inline float simIs() {
  if (S.isDead) return 0;
  double n = S.noiseA * (2 * S.rand01() - 1);
  if (!S.wDir || S.wDuty == 0) return (float)(0.002 + S.isIdleV);
  return (float)(fmax(0.0, S.amps + n) / S.isAmpsPerVolt * (S.wDuty / 255.0));   // IS reports only during the on time
}
inline float simVbat() { return S.vbatWired ? (float)S.vbat() : NAN; }
inline uint16_t simSw() { return S.contactsRaw(); }
inline void simSave(const gb::Saved& s) { S.nvs = s; S.nvsHas = true; S.saves++; S.saveSeq = s.seq; S.saveT = S.t; }
inline void simOut(const char* l) { S.out.push_back(l); if (getenv("SIMLOG")) printf("      [%6u] %s\n", (unsigned)S.t, l); }
inline uint32_t simRand() { static uint32_t x = 12345; x = x * 1664525u + 1013904223u; return x; }

inline gb::Io simIo() {
  gb::Io io; io.wiper = simWiper; io.wiperIsVolts = simIs; io.vbat = simVbat; io.switches = simSw; io.save = simSave; io.out = simOut;
  io.rand32 = simRand; return io;
}
