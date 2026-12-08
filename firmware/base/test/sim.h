// PC simulation of the D51 base station hardware for the firmware tests (base/spec/D51.md): the wiper motor (DC motor
// line, self-locking worm), the BTS7960 IS output, the launch train (sprag #1 forward, the backstop holds the big gear
// on backward turns, the rack draws the carriage, the relieved tooth releases it), the spincast reel (rotor geared
// 1.25 x to the shaft in both senses, pickup pin in on forward turns and out on backward ones, line wound at the pack
// radius of the stationary spool), the line (cock slack, the dart in the carriage, flight, a free or anchored dart, a
// snag), the contacts SW_HOME, SW_SEATED, SW_INDEX (6-bump cam) and the battery. Faults can be injected. One global
// instance (the firmware Io uses plain function pointers).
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
  double cockPh = 0;               // big gear phase (forward wiper deg from rest)
  bool fired = false; int shots = 0;
  double pin = 1;                  // pickup pin: 0 = in, 1 = out (moves over pinTravelDeg of wiper)
  double pinTravelDeg = 22.4;      // params pin cam (CAD 543b10b): the pin is in after 22.4 wiper deg of a forward run
  bool dartIn = true;              // the dart sits in the carriage (seated when the carriage is home)
  double slack = 0;                // loose line between the top pulley and the dart tail while the dart is in the carriage (m)
  double lineOut = 0.0;            // m out beyond the carriage while the dart is out
  double onSpool = 20.0;           // line on the stationary spool (m)
  double anchorTautAt = -1;        // anchored dart: the line goes taut when lineOut reaches this (-1 = free dart)
  double anchorK = 40;             // N per m of line wound in after taut
  double snagAt = -1;              // a free dart snags when lineOut drops to this (-1 = never)
  double dragN = 1.5;              // a free dart dragged over the ground
  bool looseEnd = false;           // no dart tied on: the line end is loose (no tension, it just winds)
  double seatK = 4000;             // N per m once the dart presses the pusher (line straight in the carriage)
  double lineOutAfterShot = 3.5;   // flight
  double peakTension = 0;          // highest dart-side tension (tests)
  double slackAtShot = -1; int pinCatches = 0; int dryFires = 0;   // shot checks (a pin out at the shot catches the line)
  // ---- drive inputs
  int wDir = 0, wDuty = 0;
  // ---- motor model: 0.909 N m per amp above free (physics D51), so the firmware's default tension law is right
  double n0rpm = 45, stallNm = 15.0, stallA = 18, freeA = 1.5, vbat0 = 12.4, rint = 0.05;
  double amps = 0, wRateDps = 0;
  double inertiaMs = 0;            // wiper speed lag and coast time constant (0 = instant)
  double vel = 0;                  // signed wiper speed, deg/s (with inertia)
  double cockMaxNm = 2.65;         // physics D51: 2.9 N m at the wiper at the 395 cock stop (with the 0.25 base and gear drag)
  // rotor and drag disc while winding (N m at the wiper), and the reel-side / dart-side tension ratio while winding
  // (pickup pin wrap, eye, pulleys). 0 = derived from the firmware config, so the plant is a bench calibrated to the
  // params tension law (k_n_per_a, tension_offset_n, rotor ratio, full spool radius): a params regenerate keeps the
  // plant and the firmware in step. With params 1.6.0-D51 (k 13.2, offset -1.5) they come out 0.103 and 2.10
  double rotorDragNm = 0;
  double pathGain = 0;
  double mesh = 0.97;              // bus gear to reel gear efficiency
  double preloadN = 19.9;          // spring preload: the tow push on the carriage must stay below it
  // the lip-roller push on the carriage per N of tension: 1 - cos(rail + atan(lipDropM / d)) for the dart at d m (the
  // line turns from the rail direction down to the dart; D51g: the in-line reel itself puts no load on the carriage).
  // A drop of 0.55 m puts the params tow_cap_m points (40 N at 1.6 m, 50 N at 2.4 m) at 0.8 of the preload.
  // pushFrac >= 0 overrides it with a constant
  double pushFrac = -1, lipDropM = 0.55, lineInBaseM = 0.3;
  // ---- sensors
  double camOff = 17;              // where bump 0 of the index cam sits on the shaft (deg)
  bool camBroken = false;          // SW_INDEX never closes
  double isAmpsPerVolt = 12.5;     // must match the firmware's WiperCfg
  bool vbatWired = true; double vbatOverride = -1;
  uint32_t reboundMs = 0;          // SW_HOME bounces open this long after a release (D45: the PLA stop)
  // ---- fault injection
  uint16_t swStuckClosed = 0, swStuckOpen = 0;   // physical bits
  uint16_t swChatter = 0; uint32_t chatterSeed = 1;
  double extraLoadNm = 0;          // stall injection
  bool searBroken = false;         // the relieved tooth never lets go (no release)
  // ---- log
  std::vector<std::string> out;
  gb::Saved nvs; bool nvsHas = false; int saves = 0; uint32_t saveSeq = 0, saveT = 0;
  uint32_t t = 0, releaseT = 0;

  double kSim() const { return (stallA - freeA) / stallNm; }                     // A per N m at the wiper
  double dragNm() const { return rotorDragNm > 0 ? rotorDragNm : fmax(0.0, -c.tensOffsetN / (c.kNperA * kSim())); }
  double gain() const { return pathGain > 0 ? pathGain : mesh / (kSim() * c.kNperA * c.rotorRatio * c.spoolRFull / 1000.0); }
  double rPack() const {           // spool pack radius (m), same packing as the firmware model
    double on = onSpool < 0 ? 0 : onSpool > c.lineTotalM ? c.lineTotalM : onSpool;
    double re = c.spoolREmpty, rf = c.spoolRFull;
    return sqrt(re * re + (rf * rf - re * re) * on / c.lineTotalM) / 1000.0;
  }
  double carriageTravel() const {  // m drawn back from the front stop
    if (fired || cockPh < c.homeOpenDeg) return 0;
    double f = (cockPh - c.homeOpenDeg) / (c.releaseDeg - c.homeOpenDeg); if (f > 1) f = 1;
    return 0.2409 * f;
  }
  double cockLoad() const {        // the rack is engaged from the first tooth to the release
    if (fired || cockPh < c.homeOpenDeg) return 0.3;
    double f = (cockPh - c.homeOpenDeg) / (c.releaseDeg - c.homeOpenDeg); if (f > 1) f = 1;
    return 0.3 + cockMaxNm * (0.35 + 0.65 * f);
  }
  double tension() const {         // dart side, N
    if (dartIn) return slack < 0 ? -slack * seatK : 0;
    if (looseEnd) return 0;
    if (lineOut < 0) return -lineOut * seatK;                 // jammed against a drawn carriage
    if (anchorTautAt >= 0 && lineOut < anchorTautAt) return (anchorTautAt - lineOut) * anchorK;
    if (snagAt >= 0 && lineOut < snagAt) return (snagAt - lineOut) * anchorK + dragN;
    return lineOut > 0 ? dragN : 0;
  }
  bool carriageHome() const {
    if (fired && reboundMs && t - releaseT > 30 && t - releaseT < 30 + reboundMs) return false;   // D45 rebound
    if (pushed()) return false;
    return fired || cockPh < c.homeOpenDeg;
  }
  double pushPerN() const {
    if (pushFrac >= 0) return pushFrac;
    double d = fmax(0.01, lineOut - lineInBaseM);
    return 1 - cos(c.railDeg * M_PI / 180 + atan(lipDropM / d));
  }
  bool pushed() const { return !dartIn && tension() * pushPerN() > preloadN && (fired || cockPh < c.homeOpenDeg); }
  bool seated() const { return dartIn && carriageHome(); }

  uint16_t contactsRaw() {
    uint16_t b = 0;
    auto setb = [&](int id, bool v) { int bit = c.swBit[id]; if (bit >= 0 && v) b |= (1 << bit); };
    setb(gb::SW_HOME, carriageHome());
    setb(gb::SW_SEATED, seated());
    { double m = fmod(wiperDeg - camOff, 60.0); if (m < 0) m += 60; setb(gb::SW_INDEX, !camBroken && m < c.bumpDeg); }
    b |= swStuckClosed; b &= ~swStuckOpen;
    if (swChatter) { chatterSeed = chatterSeed * 1103515245u + 12345u; if ((chatterSeed >> 16) & 1) b ^= swChatter; }
    return b;
  }

  // wind (dDeg < 0: backward wiper travel) or nothing (forward: the pin is in, the rotor spins past the line)
  void reel(double wiperBack) {
    double wound = wiperBack / 360.0 * c.rotorRatio * 2 * M_PI * rPack();
    onSpool += wound;
    if (dartIn) { slack -= wound; return; }                   // straight line: the tension rises fast (seatK)
    lineOut -= wound;
    if (lineOut <= 0 && (fired || cockPh < c.homeOpenDeg)) { dartIn = true; slack = lineOut; lineOut = 0; }   // tail first into the carriage
    // (carriage drawn: the dart jams at the carriage, lineOut goes negative and the tension rises)
  }

  // advance the truth by dt ms
  void step(uint32_t dt) {
    double s = dt / 1000.0;
    // ---- load at the wiper
    double load = extraLoadNm;
    if (wDir > 0) load += 0.2 + cockLoad() + 0.05;            // forward: the big gear (sprag #1) and the rotor spinning back
    if (wDir < 0) {                                           // backward: the backstop holds the big gear; the rotor winds
      load += dragNm();
      if (pin >= 1) load += c.rotorRatio * rPack() * gain() * tension() / mesh;
    }
    double v = vbat();
    double frac = wDuty / 255.0 * v / 12.6;
    double rpm = 0;
    if (wDir != 0 && wDuty > 0) {
      rpm = n0rpm * (frac - load / stallNm); if (rpm < 0) rpm = 0;
      amps = freeA + (stallA - freeA) * load / stallNm;
      double cap = fmax(stallA * frac, freeA);
      if (amps > cap || rpm == 0) amps = rpm == 0 ? cap : amps;
    } else amps = 0;
    double tgt = wDir * rpm * 6.0;
    if (inertiaMs > 0) { double k = fmin(1.0, dt / inertiaMs); vel += (tgt - vel) * k; if (fabs(vel) < 0.5 && wDir == 0) vel = 0; }
    else vel = tgt;
    double dDeg = vel * s;
    wRateDps = vel;
    wiperDeg += dDeg;
    if (dDeg > 0) {                                           // forward: pin in, big gear forward
      pin = fmax(0.0, pin - dDeg / pinTravelDeg);
      double before = cockPh, travel0 = carriageTravel(); cockPh += dDeg;
      if (dartIn) slack += carriageTravel() - travel0;        // the carriage takes the dart back: slack on the line
      if (!fired && !searBroken && before < c.releaseDeg && cockPh >= c.releaseDeg) {
        fired = true; shots++; releaseT = t;
        slackAtShot = slack; if (pin > 0.2) pinCatches++;
        if (!dartIn) dryFires++;
        if (dartIn) { dartIn = false; lineOut = lineOutAfterShot; onSpool -= lineOutAfterShot + fmax(0.0, slack); slack = 0; }
      }
      if (fired && cockPh >= c.cycleDeg - 5) { cockPh -= c.cycleDeg; fired = false; }
    } else if (dDeg < 0) {                                    // backward: pin out, then the rotor winds
      double back = -dDeg, toPin = (1 - pin) * pinTravelDeg;
      if (toPin > 0) { double u = fmin(back, toPin); pin += u / pinTravelDeg; back -= u; if (pin > 1) pin = 1; }
      if (back > 0) reel(back);
    }
    double tn = tension(); if (tn > peakTension) peakTension = tn;
    t += dt;
  }
  double vbat() const { if (vbatOverride >= 0) return vbatOverride; return vbat0 - rint * amps; }
};

extern Sim S;

// Io callbacks into the global sim
inline void simWiper(int dir, int duty) { S.wDir = dir; S.wDuty = duty; }
inline float simIs() {
  if (!S.wDir || S.wDuty == 0) return 0.002f;
  return (float)(S.amps / S.isAmpsPerVolt * (S.wDuty / 255.0));   // IS reports only during the on time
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
