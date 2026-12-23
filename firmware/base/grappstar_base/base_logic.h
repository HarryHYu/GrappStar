// GrappStar base station logic (base/spec/D51.md v3): ONE wiper motor (BTS7960), the direction picks the job, nothing
// shifts. FORWARD drives the big gear through sprag #1: it draws the launch carriage and lets it go. BACKWARD screws the
// winch collar in and winds line on the drum while the backstop (sprag #2) holds the big gear: take-ups, tow, reel in,
// retrieve. The line pulls straight against the cock, so the cock runs in 24 small steps, each followed by a take-up, and
// the fire stops at full draw for a last take-up before the release (D52, mech.h).
// The wiper angle comes from the 6-land index cam SW_INDEX and a motor model. Contacts: SW_HOME, SW_SEATED, SW_INDEX.
// Plain C++ (no Arduino calls): the sketch supplies the hardware through Io, the PC tests supply a simulation.
// Protocol: PROTOCOL.md (contract C1, JSON lines over USB CDC).
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "config.h"
#include "json_lite.h"
#include "sensors.h"
#include "drives.h"
#include "mech.h"
#include "persist.h"

namespace gb {

#define GB_FW_VERSION "base-3.0.8"

enum Fault { F_NONE, F_STALL, F_OVERCURRENT, F_ANGLE_SENSOR, F_SWITCH_DISAGREE, F_BROWNOUT, F_BAD_STATE, F_DART_STUCK, F_CURRENT_SENSOR };
static const char* const FAULT_NAME[] = {nullptr, "STALL", "OVERCURRENT", "ANGLE_SENSOR", "SWITCH_DISAGREE", "BROWNOUT",
                                         "BAD_STATE", "DART_STUCK", "CURRENT_SENSOR"};

// D51.md section 6. READY is IDLE with the launcher cocked and the slack taken up (telemetry shows "READY").
enum State { S_IDLE, S_COCK, S_FIRE, S_REEL, S_TOW, S_RETRIEVE, S_CREEP, S_HOLD, S_JOG, S_FAULT };
static const char* const STATE_NAME[] = {"IDLE", "COCK", "FIRE", "REEL", "TOW", "RETRIEVE", "CREEP", "HOLD", "JOG", "FAULT"};

// shot phase. COCKING / COCKED with cock_known false: drawn, angle unknown (start-up with SW_HOME open: treated as
// cocked; the only way out is a shot). REST with cock_known false: in the gap, exact angle unknown.
enum Phase { PH_REST, PH_COCKING, PH_COCKED, PH_FIRING, PH_RESETTING };
static const char* const PHASE_NAME[] = {"REST", "COCKING", "COCKED", "FIRING", "RESETTING"};

struct Io {
  void (*wiper)(int dir, int duty) = nullptr;     // BTS7960: dir +1 RPWM, -1 LPWM, 0 both low (brake); duty 0..255
  float (*wiperIsVolts)() = nullptr;              // volts at the IS pin
  float (*vbat)() = nullptr;                      // battery volts, NAN if not wired
  uint16_t (*switches)() = nullptr;               // bit i = contact i closed (SwId order: SW_HOME, SW_SEATED, SW_INDEX)
  void (*save)(const Saved& s) = nullptr;         // persist (the sketch writes NVS outside the tick)
  void (*saveTun)(const Tun& t) = nullptr;        // bench settings (set / cal)
  void (*out)(const char* line) = nullptr;        // event line to the host (queued by the sketch)
  uint32_t (*rand32)() = nullptr;                 // token source (esp_random on the ESP32)
};

struct Base {
  Io io; Cfg c;
  WiperDrive w; Switches sw; IndexAngle idx; Mech m;

  // ---- live state
  int state = S_IDLE, fault = F_NONE; char faultWhy[48] = "";
  uint32_t now = 0, stT = 0, bootT = 0; bool booted = false, bootPending = true; Saved boot; bool bootValid = false;
  // launch train (the big gear angle is m.cock)
  int phase = PH_REST; bool cockKnown = false;
  bool slackSure = true;                           // m.slackMm is a real count, not the most it can be
  bool takenUp = false, taut = false;             // READY: the slack is wound in (taut: the take-up felt the line)
  bool seatFree = true;                            // SW_SEATED was open since the last shot
  bool seatedAtCock = false;                       // SW_SEATED was closed when this cock started (it only reads at HOME)
  uint32_t releaseT = 0, homeReopenT = 0, homeBadT = 0;
  // line and tension
  float lineM = 0; bool lineKnown = false;
  float amps = 0, ampsAvg = 0, tensionN = 0, tCur = 0, tRaw = 0, tRate = 0, tRawPrev = 0; bool windPrev = false, windPrev2 = false;
  float vbat = NAN, vbatF = NAN; uint32_t lowT = 0; bool lowRun = false;
  // current operation
  uint32_t opT = 0; int steps = 0; int segDir = 0; float segCock0 = 0;   // cock and fire: the step, its way, where it began
  bool plateau = false;                            // fire: the launcher stood at full draw (by the load or by the count)
  int jogDir = 0; uint32_t jogUntil = 0;
  // forward runs: the spring felt in the motor current
  int onN = 0, dropN = 0; float onAt = 0, onSpd = 0, loadPk = 0; bool loadDrop = false; float feltAt = NAN;
  bool capped = false;                            // the running pull's max_n was lowered by the close-tow cap
  float maxN = 40; int reelDutyCmd = 255, approachDutyCmd = 77, towDuty = 0; uint32_t approachMs = 20000, rawOverT = 0;
  bool holdTow = false; int atLimitPulls = 0; float pullMinN = 1e9f, limitPullN = 0;
  // the gentle wind-in (creep)
  uint32_t creepUntil = 0, pulseT = 0; float creepSlackM = 0, creepDoneM = 0, creepAfterM = 0, pulseM = 0; bool creepTaut = false; int creepOver = 0;
  float peakA = 0;                                // the highest current of the present or last action (status "peak_a")
  float woundM = 0;                               // line the drum wound in the present operation
  // arm token
  uint32_t token = 0, tokenT = 0; bool tokenLive = false, tokenExpired = false;
  // the wiper's speed and the index cam
  uint32_t runT = 0, runs = 0; bool backEdge = false; float spd = 0, kSpeed = 1.f;   // spd: estimated speed (deg/s) along lastDir; kSpeed learned at the edges
  float predDeg = 0, modelDeg = 0, runDeg = 0; int predDir = 0; bool edgeThisRun = false; int blindRuns = 0, edgesRun = 0; float waited = 0;
  bool idxOverdue = false; uint32_t idxChatMs = 0; bool zeroFresh = false;
  bool stallSeen = false; uint32_t stallT = 0, noAmpsT = 0;
  // persistence: saveAck (set by the sketch): the motor may only START once the "moving" record is in flash
  bool saveAck = false; volatile uint32_t saveDoneSeq = 0; volatile bool saveFailed = false;
  bool startOk() const { return !saveAck || !savedOnce || saveDoneSeq == last.seq; }
  Saved last; bool savedOnce = false; uint8_t movingBits = 0; uint32_t quietT = 0; bool dirty = false; uint32_t seq = 0;
  bool tensionCal = false; bool tunDirty = false; uint16_t tunMask = 0; Tun lastTun; uint32_t evDrops = 0;
  uint32_t telT = 0, hostT = 0;
  char evBuf[257];                // events at most 256 bytes

  // ================================================================== setup
  void begin(uint32_t t) {
    now = bootT = stT = t; telT = t;
    sw.debounceMs = c.debounceMs; idx.bumpDeg = c.bumpDeg;
    w.c.tripA = c.tripA; w.c.ignoreMs = c.tripBlankMs; w.c.tripSamples = c.tripSamples; w.c.hardA = c.hardTripA;
    spinMs = c.spinMs; applyFree(); kSpeed = c.kSpeed0; applySprings(); m.forget(0); m.clutchDeg = c.clutchDeg; m.mmPerDeg = c.mmPerDeg; m.fullDeg = c.fullDrawDeg;
  }
  // one spring or none ("set springs"): not felt in the motor current, everything goes by the count (config.h)
  bool weak() const { return c.springs < 1.5f; }
  float cockStop() const { return c.cockStopDeg - (weak() ? c.weakStopSteps * c.stepDeg : 0); }
  void applyFree() { freeFwd = freeBack = c.freeA; }          // a new free_a counts at once (learned again in every run)
  void applySprings() { m.play = c.playDeg - (weak() ? c.weakAheadDeg + (idx.landN ? 0 : 1) : 0); }   // (one more while the bumps' real width is not known)
  // The bench settings kept in flash: only the ones that were really set or calibrated (tunMask), so a new firmware
  // with new params keeps the calibration and takes every other number from the params.
  int tunables(float** p) {
    int n = 0;
    p[n++] = &w.c.ampsPerVolt; p[n++] = &w.c.offsetA; p[n++] = &c.freeA; p[n++] = &c.kNperA; p[n++] = &c.tensOffsetN; p[n++] = &c.limitN;
    p[n++] = &c.tripA; p[n++] = &c.cockTripA; p[n++] = &c.towTripA; p[n++] = &c.vbatLow; p[n++] = &c.cockStopDeg; p[n++] = &c.takeupN;
    p[n++] = &c.springs;
    return n;
  }
  void touchTun(const float* f) { float* p[N_TUN]; int n = tunables(p); for (int i = 0; i < n; i++) if (p[i] == f) { tunMask |= (uint16_t)(1u << i); tunDirty = true; } }
  Tun tunNow() {
    Tun t; t.flags = (uint8_t)(tensionCal ? 4 : 0); t.mask = tunMask;
    float* p[N_TUN]; int n = tunables(p); for (int i = 0; i < n; i++) t.v[i] = (tunMask >> i) & 1 ? *p[i] : 0;
    sealTun(&t); return t;
  }
  // the sketch calls this before begin() with what saveTun() stored (or nullptr). require_seated, require_taut,
  // vbat_wired and host_timeout_s are never kept across a boot (back to true, false, true, 0)
  void restoreTun(const Tun* t) {
    if (!t || !validTun(t)) return;
    lastTun = *t; tensionCal = (t->flags & 4) != 0; tunMask = t->mask;
    float* p[N_TUN]; int n = tunables(p); for (int i = 0; i < n; i++) if ((tunMask >> i) & 1 && isfinite(t->v[i])) *p[i] = t->v[i];
  }
  // the sketch calls this before the first tick with what save() stored (or nullptr)
  void restore(const Saved* s) { if (s && validSaved(s)) { boot = *s; bootValid = true; } else bootValid = false; }

  // ================================================================== helpers
  bool fitted(int id) const { return c.swBit[id] >= 0; }
  bool closed(int id) const { return fitted(id) && sw.closed(c.swBit[id]); }
  bool rose(int id) const { return fitted(id) && sw.rose(c.swBit[id]); }
  bool fell(int id) const { return fitted(id) && sw.fell(c.swBit[id]); }
  bool chat(int id) const { return fitted(id) && sw.chattering(c.swBit[id]); }
  // wiper travel (deg, along dir) since the raw edge of a contact: undoes the debounce delay
  float sinceEdge(int id, int dir) const { return fitted(id) ? (idx.deg - sw.edgeAux(c.swBit[id])) * dir : 0; }
  bool moving() const { return w.running() || (state != S_IDLE && state != S_HOLD && state != S_FAULT); }
  bool powerOk() const { return isnan(vbat) || vbat >= c.vbatPresent; }
  bool drawn() const { return phase == PH_COCKING || phase == PH_COCKED || phase == PH_FIRING; }
  bool ready() const { return phase == PH_COCKED && takenUp; }
  float coast() const { return spd * spinMs / 1000.f; }             // the shaft runs on about this far after a stop
  // pack radius (mm) from the line on the drum; line_m unknown: the empty drum (the highest tension estimate), except
  // with the dart in the carriage (seated, or drawn: the cock needs a seated dart): then all the line is on the drum
  float rPack() const {
    float on = lineKnown ? c.lineTotalM - lineM : (closed(SW_SEATED) || (drawn() && seatedAtCock) ? c.lineTotalM : 0); if (on < 0) on = 0; if (on > c.lineTotalM) on = c.lineTotalM;
    float r2 = c.spoolREmpty * c.spoolREmpty + (c.spoolRFull * c.spoolRFull - c.spoolREmpty * c.spoolREmpty) * on / c.lineTotalM;
    return sqrtf(r2);
  }
  float mmPerWind() const { return c.rotorRatio * 2.f * (float)M_PI * rPack() / 360.f; }   // line per wiper deg of wind
  float kNow() const { return c.kNperA * c.spoolRFull / rPack(); }   // dart-side N per amp at the present drum fill
  // the close-tow cap (config.h towDropM): the push on the carriage per N of tension, for a dart d metres ahead
  float lipPush(float d) const { return c.towLineGain - cosf(c.railDeg * (float)M_PI / 180.f + atanf(c.towDropM / fmaxf(d, 0.01f))); }
  float dartDistM() const { return lineKnown ? fmaxf(0.f, lineM - c.towCapLineM) : 0.f; }
  float towPushN() const { return c.towPushMaxN * fminf(fmaxf(c.springs, 1.f), P_PHYS_SPRINGS) / P_PHYS_TOW_PUSH_SPRINGS; }   // what the fitted springs hold
  float towCapN() const { return fminf(towPushN() / fmaxf(lipPush(dartDistM()), 1e-3f), c.limitMaxN); }
  // slowest line speed at a duty (0..1): an empty drum at 3/4 of the free speed (retrieve time limit)
  float lineMps(float duty) const {
    float v = 0.75f * c.n0Rpm / 60.f * c.rotorRatio * 2.f * (float)M_PI * c.spoolREmpty / 1000.f * duty; return v < 0.02f ? 0.02f : v;
  }
  // what the spring asks of the wiper at big gear angle a, as a fraction of the stall torque (physics d51_physics.json)
  float springLoad(float a) const {
    float f = a <= 0 ? 0 : a >= c.fullDrawDeg ? 1 : a / c.fullDrawDeg;
    return c.springs / P_PHYS_SPRINGS * P_PHYS_COCK_NM_FULL / c.stallNm * (P_PHYS_PRELOAD_N + (P_PHYS_SPRING_FULL_N - P_PHYS_PRELOAD_N) * f) / P_PHYS_SPRING_FULL_N;
  }

  // ================================================================== events and faults
  void emit(const char* line) { if (io.out) io.out(line); }
  void evSimple(const char* name) { char b[96]; snprintf(b, sizeof b, "{\"evt\":\"%s\",\"t\":%lu}", name, (unsigned long)now); emit(b); }
  void evBegin(JOut& o, const char* name) { o.open(); o.str("evt", name); o.uinteger("t", (unsigned long)now); }
  void evEnd(JOut& o) { o.close(); emit(o.bad ? "{\"evt\":\"OVERFLOW\"}" : o.b); }
  void evAborted(const char* what, const char* why) {
    JOut o(evBuf, sizeof evBuf); evBegin(o, "ABORTED"); o.str("what", what); o.str("why", why); evEnd(o);
  }
  void evCocked() {
    JOut o(evBuf, sizeof evBuf); evBegin(o, "COCKED"); o.boolean("ok", true); if (cockKnown) o.num("cock_deg", m.cock, 1); else o.null("cock_deg");
    o.boolean("seated", seatedAtCock); evEnd(o);
  }
  void evReady() { JOut o(evBuf, sizeof evBuf); evBegin(o, "READY"); o.boolean("ok", true); o.boolean("taut", taut); if (steps) o.integer("steps", steps); evEnd(o); }
  void slackUnknown() { takenUp = slackSure = false; m.setSlack(2 * P_D51_COCK_STEPS_MAX_SLACK_MM); }
  // after a stop or a fault: a motion phase falls back to the state the contacts and the count support.
  // countLost: the angle count can no longer be trusted (the cam stopped giving edges). A drawn launcher then counts as
  // drawn with the angle unknown: cock only takes up, it never drives forward again; the only way on is a shot
  void settlePhase(bool countLost = false) {
    if (phase == PH_FIRING) phase = PH_COCKED;                 // not released yet: still drawn
    else if (phase == PH_RESETTING) {                        // released: the big gear is in its gap, unless it ran on
      m.setSlack(0);                                         // into the next draw (open right after the shot is the rebound)
      if (m.cock < c.releaseDeg + (weak() ? 999 : 60) || (fitted(SW_HOME) && !closed(SW_HOME) && now - releaseT > 1000)) { phase = PH_COCKED; cockKnown = false; takenUp = false; }
      else { phase = PH_REST; if (cockKnown) m.setCock(m.cock - c.cycleDeg); }
    }
    if (countLost) {                                         // how much line the last step made loose is not known either
      if (drawn()) slackUnknown();
      cockKnown = false; idx.lattice = false; m.forget(idx.deg);
    }
    if (phase == PH_COCKING && (!cockKnown || m.cock >= cockStop() - 0.5f * c.stepDeg)) phase = PH_COCKED;
    if (drawn() && m.slackMm > 1.5f) takenUp = false;          // stopped with loose line: "cock" winds it in first
  }
  void raise(int f, const char* why) {
    w.halt(now, io.wiper);
    if (state == S_FAULT) return;                             // the first fault wins
    fault = f; strncpy(faultWhy, why, sizeof faultWhy - 1); faultWhy[sizeof faultWhy - 1] = 0;
    // the run back to rest met a load: SW_HOME may have closed without a shot. Treated as still drawn until someone has looked
    if (phase == PH_RESETTING && (f == F_STALL || f == F_OVERCURRENT || f == F_SWITCH_DISAGREE)) { phase = PH_COCKED; cockKnown = false; takenUp = false; }
    settlePhase(f == F_ANGLE_SENSOR); tokenLive = false;
    { JOut o(evBuf, sizeof evBuf); evBegin(o, "FAULT"); o.str("code", FAULT_NAME[f]); o.str("why", why); evEnd(o); }
    if (f == F_STALL) evSimple("STALL");
    state = S_FAULT; stT = now; dirty = true;
  }

  // ================================================================== persistence
  Saved snapshot(uint8_t movingMask) const {
    Saved s; s.moving = movingMask; s.phase = (uint8_t)phase; s.cockKnown = cockKnown; s.seated = seatedAtCock;
    s.takenUp = (uint8_t)((takenUp ? 1 : 0) | (taut ? 2 : 0));
    s.lattice = (uint8_t)((idx.lattice ? 1 : 0) | (m.leadKnown && m.clutchKnown ? 2 : 0) | (kN ? 4 : 0) | (idx.landN ? 8 : 0)); s.wiperDeg = idx.deg; s.latOff = idx.latOff; s.cockPhase = m.cock; s.lineM = lineKnown ? lineM : -1.f;
    s.lead = m.lead; s.clutch = m.clutch; s.slackMm = m.slackMm; s.kSpeed = kSpeed; s.bumpDeg = idx.bumpDeg;
    return s;
  }
  void persist(uint8_t movingMask) {
    Saved s = snapshot(movingMask);
    if (savedOnce && sameSaved(s, last)) return;
    s.seq = ++seq; sealSaved(&s); last = s; savedOnce = true;
    if (io.save) io.save(s);
  }
  // at every operation start: "moving" in flash until the motor has stopped for good (one write for a whole cock)
  void markMoving() { if (movingBits) return; movingBits = 1; peakA = 0; persist(1); }

  // first tick after the switches settled: decide what is known (D51.md state 0). The base never moves by itself.
  void resolveBoot() {
    bootPending = false; booted = true;
    const Saved* s = bootValid ? &boot : nullptr;
    bool trust = s && !s->moving;
    if (s && (s->lattice & 4) && s->kSpeed >= 0.5f && s->kSpeed <= 2.f) { kSpeed = s->kSpeed; kN = 3; }
    if (s && (s->lattice & 8) && s->bumpDeg > 15 && s->bumpDeg < 33) { idx.bumpDeg = s->bumpDeg; idx.landN = 3; }
    if (trust) {
      idx.restore(s->wiperDeg, s->lattice & 1, s->latOff); m.w0 = m.wOn = idx.deg;
      if (s->lattice & 2) { m.lead = s->lead; m.leadKnown = true; m.clutch = s->clutch; m.clutchKnown = true; }
    }
    auto drawnAs = [&]() {
      phase = s->phase; m.cock = s->cockPhase; cockKnown = s->cockKnown; seatedAtCock = s->seated;
      takenUp = s->takenUp & 1; taut = (s->takenUp & 2) != 0; m.slackMm = s->slackMm;
    };
    bool home = closed(SW_HOME), wasDrawn = trust && (s->phase == PH_COCKING || s->phase == PH_COCKED); const char* disagree = nullptr;
    if (home) {
      phase = PH_REST; takenUp = false; taut = false; seatedAtCock = false;
      if (trust && s->phase == PH_REST && s->cockKnown) { m.cock = s->cockPhase; cockKnown = true; }
      else { m.cock = 0; cockKnown = false; }
      // an idle record says drawn but SW_HOME reads home: the spring cannot let go by itself (worm and backstop),
      // so SW_HOME is lying or the carriage was let down by hand. Keep the count, refuse to cock until checked
      if (wasDrawn) { drawnAs(); disagree = "SW_HOME closed but the saved state is cocked"; }
    } else if (wasDrawn) drawnAs();
    else {                                                     // D51.md: SW_HOME open at boot = treat as COCKED
      phase = PH_COCKED; cockKnown = false; m.cock = 0; takenUp = false; taut = false; seatedAtCock = false;
      slackUnknown();                                        // power lost mid-step: some loose line, how much is not known
    }
    if (s && trust && s->lineM >= 0) { lineM = s->lineM; lineKnown = true; } else lineKnown = false;
    JOut o(evBuf, sizeof evBuf); evBegin(o, "BOOT"); o.str("fw", GB_FW_VERSION); o.boolean("record", s != nullptr);
    o.boolean("was_moving", s && s->moving); o.str("phase", PHASE_NAME[phase]); o.boolean("cock_known", cockKnown);
    o.boolean("ready", ready()); o.boolean("home", home); o.boolean("seated", closed(SW_SEATED)); evEnd(o);
    movingBits = 0; persist(0);
    if (disagree) raise(F_SWITCH_DISAGREE, disagree);
  }

  // ================================================================== sensors
  // the wiper's speed (deg/s) from the duty, the battery and the current: what the current does not explain as load is
  // speed (back EMF). While the big gear is driven the load counts at most 30 percent over what the spring can ask, so a
  // current scale that reads high cannot make the estimate fall behind the shaft
  float spanA() const { return c.stallA - P_MAIN_FREE_A; }   // from free to stall: friction in the mechanism does not change it
  float zeroNow() const { return w.outDir == c.cockDir ? freeFwd : state == S_COCK || state == S_FIRE ? freeBack : c.freeA; }   // (measured in the last runs)
  float dragFrac() const { return fminf(fmaxf(zeroNow() - P_MAIN_FREE_A, 0.f) / spanA(), 0.25f); }   // more current without a load than the bare motor = the mechanism turns stiffly
  float loadFrac() const {
    float load = fminf(fmaxf((w.ampsRaw - zeroNow()) / spanA(), 0.f), 0.95f);
    return w.outDir == c.cockDir ? fminf(load, 1.3f * springLoad(cockKnown ? m.cock + 30 : c.fullDrawDeg) + 0.05f) : load;
  }
  float emfDps() const { return c.n0Rpm * 6.f * fmaxf(w.outDuty / 255.f * (isnan(vbatF) ? 12.4f : vbatF) / 12.6f - loadFrac() - dragFrac(), 0.f); }
  // two edges of the cam in one run without load (the play, the loose line): how the real speed compares with the model
  float loadDeg = 0; int kN = 0;                             // kN: how often it was learned (0: still c.kSpeed0)
  void learnSpeed(float real) {
    if (modelDeg < 8.f || loadDeg > 0.1f * modelDeg) return;
    float gain = kN < 2 ? 1.f / (kN + 1) : 0.35f; if (kN < 100) kN++;
    kSpeed = fminf(fmaxf(kSpeed * (1 + gain * (fminf(fmaxf(real / modelDeg, 0.5f), 1.6f) - 1)), 0.5f), 2.f);
  }
  uint32_t standMs = 0;                                      // how long the shaft has been standing still
  // index cam (D12): the direction is the one driven (a coast after a stop goes on the same way)
  void indexTick(uint32_t dt) {
    float down = fminf(1.f, dt / spinMs), fall = spd * (1 - down);     // the shaft slows down no faster than this
    spd = w.outDir ? fmaxf(emfDps() * kSpeed, fall) : fall < 1 ? 0 : fall;
    float st = spd * dt / 1000.f;
    int dir = w.outDir ? w.outDir : w.lastDir, bit = c.swBit[SW_INDEX];
    if (w.outDir) { predDeg += st; modelDeg += st; runDeg += st; loadDeg += c.n0Rpm * 6.f * kSpeed * loadFrac() * dt / 1000.f; }
    idx.lastSnap = 0;
    // (an edge with the motor off is the coast in the last driven direction: the worm cannot be back-driven)
    // ...but the shaft stands still soon after that: a contact that changes later is only believed next to an edge of the
    // cam. (A loose wire that chattered at rest counted as turning back, and with it loose line as wound in)
    standMs = w.outDir || spd > 0 ? 0 : standMs < 1000 ? standMs + dt : standMs;
    if (dir && (rose(SW_INDEX) || fell(SW_INDEX)) && !(standMs > 300 && idx.edgeOff(dir, rose(SW_INDEX), sw.edgeAux(bit)) > 5)) {
      uint32_t rateT0 = idx.rateFromT;
      idx.onEdge(dir, rose(SW_INDEX), sw.edgeAux(bit), sw.edgeTime(bit));
      if (w.outDir != dir) idx.seenN = 0; else idx.learnLand(rose(SW_INDEX), sw.edgeTime(bit), w.dutyT + (uint32_t)(4 * spinMs));
      sw.shiftAux(idx.lastSnap);                              // edges recorded before the snap move with the estimate
      // the estimate waits at the next edge until the contact confirms it. At the first edge of a run that wait shows how much
      // further back the shaft had really started
      waited = !edgeThisRun && w.outDir == dir && kN >= 2 ? fminf(fmaxf(runDeg - m.ran(idx.deg), 0.f), 6.f) : 0;
      // two edges inside this run: learn how the real speed compares with the model
      if (edgeThisRun && idx.rateFromT != rateT0 && w.outDir == dir) learnSpeed(fabsf(idx.last - idx.prevLast));
      predDeg = 0; modelDeg = loadDeg = 0; edgeThisRun = edgeThisRun || w.outDir != 0; edgesRun += w.outDir != 0; blindRuns = 0;
      return;
    }
    if (!dir) return;
    idx.advance(dir, spd, dt, sw.pending(bit));
    if (!w.outDir) return;
    // the cam has failed (or the shaft is past an edge it did not report) once the model says the shaft has turned well
    // past the gap to the next edge. Sooner while the spring is being drawn: every deg counts there. Later on a new
    // board, before the real speed has been learned
    bool pull = dir == c.cockDir && drawn();
    if (predDeg > (!kN ? 1.9f : pull ? 1.25f : 1.5f) * idx.roomAhead(dir) + 8.f + (edgeThisRun ? 0 : 6.f)) idxOverdue = true;
    // stall: driving past the soft start, the current is what a standing motor draws at this duty (over 90 percent of it)
    float stand = c.stallA * w.outDuty / 255.f * (isnan(vbatF) ? 12.4f : vbatF) / 12.6f;
    if (w.outDuty > 0.15f * 255.f && now - w.startT > w.c.rampMs && w.ampsRaw > 0.9f * stand) { if (!stallT) stallT = now; else if (now - stallT >= 300) { stallT = 0; stallSeen = true; } }
    else stallT = 0;
  }
  void readSensors(uint32_t dt) {
    sw.update(io.switches ? io.switches() : 0, now, idx.deg);
    indexTick(dt);
    float isv = io.wiperIsVolts ? io.wiperIsVolts() : 0;
    w.tick(now, dt, isv, io.wiper, startOk());                // ramp, gap, current latch
    amps = w.amps;
    float al = (float)dt / c.tensionAvgMs; if (al > 1) al = 1;
    ampsAvg = w.running() ? ampsAvg + (w.amps - ampsAvg) * al : 0;
    vbat = io.vbat && c.vbatWired ? io.vbat() : NAN;
    float f = w.outDuty / 255.f * (isnan(vbatF) ? 12.4f : vbatF) / 12.6f;   // the part of the current that only speeds the shaft up
    fSlow += (f - fSlow) * fminf(1.f, dt / (1.3f * spinMs)); w.inertA = inertA = fmaxf(f - fSlow, 0.f) * spanA();
    // tension estimate (D51.md section 8): only while the drum winds (backward, collar in), not during the soft start
    bool winding = w.outDir == c.reelDir && m.dir == c.reelDir && m.clutch > 0.999f && now - w.startT > c.tensionIgnoreMs;
    float tc = winding ? pullA() * kNow() + c.tensOffsetN : 0; if (tc < 0) tc = 0;
    if (winding && !windPrev) tCur = tc;                      // the first measured sample replaces a held estimate
    windPrev = winding;
    tCur = winding ? tCur + (tc - tCur) * al : ((state == S_HOLD || state == S_TOW || state == S_CREEP) ? tCur : 0);   // the worm keeps a held line loaded
    tRaw = winding ? tc : 0;
    if (winding && tc < pullMinN) pullMinN = tc;
    if (winding && windPrev2) { float r = (tc - tRawPrev) * 1000.f / (dt > 0 ? dt : 5); tRate += (r - tRate) * 0.3f; } else tRate = 0;
    tRawPrev = tc; windPrev2 = winding;
    tensionN = tCur;
  }
  float fSlow = 0, inertA = 0;
  float pullA() const { return w.amps - inertA - c.freeA; }   // the current that pulls
  // wiper motion -> the mechanism (mech.h) and the line
  void trackWiper() {
    if (w.outDir && w.startT != runT) {                       // a new run began this tick
      runT = w.startT; runs++; backEdge = w.outDir == c.reelDir; zeroFresh = false;
      // cock and fire runs are longer than the widest gap of the cam: two of them without an edge = the cam failed
      if (runDeg > 45 && !edgeThisRun) { if (++blindRuns >= 2) idxOverdue = true; }
      if (w.outDir != predDir) predDeg = 0;                   // same way as before: the travel since the last edge goes on
      predDir = w.outDir; modelDeg = loadDeg = 0; runDeg = 0; edgeThisRun = false; edgesRun = 0;
      m.start(w.outDir, idx.deg); onN = dropN = 0; loadPk = 0; loadDrop = false; feltAt = NAN; rampSum = freeSum = restSum = 0; rampN = freeN = restN = 0;
    }
    float snap = idx.lastSnap;
    // the run before had gone on that much further than thought (one call of fixEnd: only the first one corrects the count).
    // With a spring that can be felt the feeling sets the count better
    float more = waited > 0 && weak() && drawn() ? waited : 0;
    if (more > 0 && m.dir == c.cockDir) m.w0 -= more;
    if ((snap != 0 || more > 0) && backEdge && m.dir == c.reelDir) { backEdge = false; m.fixEnd(fminf(fmaxf(snap + more, -20.f), 20.f)); }
    if (snap < 0 && zeroFresh && m.dir == c.cockDir) m.setCock(m.cock - snap);   // the re-zero was made on the same estimate: the count never falls back
    if (snap != 0) zeroFresh = false;
    waited = 0;
    onAt += snap;
    float wind = m.update(idx.deg);
    if (wind != 0) {
      float mm = wind * mmPerWind(); woundM += mm / 1000.f;
      if (drawn()) m.slackMm = fmaxf(0, m.slackMm - mm);
      else if (lineKnown) lineM = fmaxf(0, lineM - mm / 1000.f);
    }
    if (m.dir == c.cockDir && w.outDir == c.cockDir) feelSpring();
    if (m.dir == c.reelDir && w.outDir == c.reelDir && m.clutch < 0.999f) feelDrum();
  }
  // backward: the collar still screws in by the count, but the motor pulls. After a restart (collar unknown) the drum may
  // turn at once: without this the tension limit would be blind for the first 28 mm of line. Not in the take-ups of a
  // cock or fire: there the forward run before always screwed the collar out
  void feelDrum() {
    if ((state == S_COCK || state == S_FIRE) && m.clutchKnown) return;
    float ia = w.ampsRaw - inertA - c.freeA;                 // (a clear pull counts at once, also while the duty still ramps up)
    if ((now - w.dutyT > 4 * spinMs + 40 && ia > c.loadOnA) || (now - w.startT > c.tensionIgnoreMs && ia > 3 * c.loadOnA)) { if (++onN >= 3) m.clutchIn(idx.deg); } else onN = 0;
  }
  // How fast the shaft speeds up and runs down: while the duty ramps up in the play (nothing to drive) the shaft lags
  // behind it, and the current shows by how much. Learned in every step, so another motor needs no setting
  float spinMs = 45, rampSum = 0, restSum = 0; int rampN = 0, restN = 0; float riseA = 0;
  float freeFwd = 1.5f, freeSum = 0; int freeN = 0;   // the current in the play, just before the load comes (its zero)
  float zeroOk(float a) const { return fminf(fmaxf(a, c.freeA - 1.f), c.freeA + c.freeUpA); }   // a learned zero stays near free_a
  void learnSpin() {
    float ia = w.ampsRaw - freeFwd;
    if (w.outDuty < w.wantDuty) { if (now - w.startT >= 90) { rampSum += ia; rampN++; } return; }
    if (rampN >= 8) {
      float v = isnan(vbatF) ? 12.4f : vbatF, t = w.c.rampMs * rampSum / rampN / (spanA() * v / 12.6f);
      spinMs += 0.5f * (fminf(fmaxf(t, 10.f), 90.f) - spinMs);
    }
    rampSum = 0; rampN = 0;
  }
  // the current passes the threshold this long after the load came: it rises with the same time constant towards the
  // load current (the last step's, a little less than this one's: the count errs ahead)
  float loadLagMs() const {
    float rise = riseA > 0 ? riseA : springLoad(cockKnown ? m.cock : 0) * spanA();
    return 5.f + spinMs * -logf(1.f - fminf(c.loadOnA / rise, 0.8f));
  }
  // forward: when the big gear starts to pull the spring the motor current rises (the play is over), and on the flat of
  // the last tooth at full draw it falls to almost nothing (the plateau, 8 deg before the release)
  void feelSpring() {
    uint32_t steadyMs = now - w.dutyT; bool nearEnd = m.playLeft0() - m.ran(idx.deg) < c.playSoftDeg;
    // from rest: the first steady 50 ms of this run are the zero, the first tooth comes later. A stiff new mechanism
    // must not look like a spring (a launcher that is loaded already goes over freeUpA at once, or SW_HOME comes late)
    if (phase == PH_REST && restN < 10) {
      learnSpin();
      if (steadyMs > 4 * spinMs) { restSum += w.ampsRaw; if (++restN == 10) freeFwd = freeBack = zeroOk(restSum / 10); }
      return;
    }
    if (isnan(feltAt)) {
      if (!nearEnd) { if (steadyMs > 4 * spinMs) { freeSum += w.ampsRaw; freeN++; } }
      else if (freeN >= 5) { freeFwd = zeroOk(freeSum / freeN); freeN = 0; freeSum = 0; }
    }
    if (weak()) { if (!nearEnd) learnSpin(); return; }        // too little to feel
    float ia = w.ampsRaw - freeFwd;
    bool load = nearEnd && steadyMs > 40 && ia > c.loadOnA;   // (not while the shaft speeds up: that draws current too)
    if (isnan(feltAt)) {
      learnSpin();
      if (!load) { onN = 0; return; }
      if (onN++ == 0) { onAt = idx.deg; onSpd = spd; }
      if (onN < 3) return;
      feltAt = m.cock;
      if (drawn()) {                                          // (at rest the gear turns freely up to the first tooth: SW_HOME sets the count)
        float at = onAt - onSpd * loadLagMs() / 1000.f, seen = m.lead0 + at - m.w0;
        if (m.leadKnown && m.lead0 < 1 && seen > 0.6f * c.playDeg && seen < 1.4f * c.playDeg) m.play += 0.3f * (seen - m.play);   // the real play
        m.loadAt(fminf(at - c.aheadDeg, m.w0 + c.playDeg - m.lead0 + c.feltLateDeg));   // (felt late: a weak spring, not a longer play)
      }
      return;
    }
    if (ia > loadPk) loadPk = ia;
    if (now - w.dutyT > 50) riseA = ia;
    if (loadPk > c.dropA && ia < c.dropFrac * loadPk) { if (++dropN >= 2) loadDrop = true; } else dropN = 0;
  }

  // ================================================================== watchdogs (every tick)
  void watch(uint32_t dt) {
    if (state == S_FAULT) return;
    if (saveFailed) { saveFailed = false; if (state != S_IDLE && state != S_HOLD) { raise(F_BAD_STATE, "cannot write to flash: position not safe"); return; } }
    if (w.overcurrent) { char b[48]; snprintf(b, sizeof b, "wiper over %.1f A", w.c.tripA); w.clearLatches(); raise(F_OVERCURRENT, b); return; }
    if (stallSeen) { stallSeen = false; onStall(); return; }
    if (state == S_TOW && w.running() && now - w.startT > c.tripBlankMs + (uint32_t)c.tensionAvgMs && ampsAvg > c.towTripA) {
      char b[48]; snprintf(b, sizeof b, "wiper over %.1f A (200 ms average)", c.towTripA); raise(F_OVERCURRENT, b); return;
    }
    if (idxOverdue) {
      idxOverdue = false; blindRuns = 0;
      // a shaft that really stopped draws close to the stall current for the duty (and the trips usually see it first);
      // a missing edge at a normal current is the cam or its contact
      if (w.running() && w.amps > 0.85f * c.stallA * w.outDuty / 255.f) { onStall(); return; }
      raise(F_ANGLE_SENSOR, "SW_INDEX edge overdue (index cam or contact)"); return;
    }
    // (running time: a cock runs in short parts. One noisy edge marks the contact for 1 s, that is allowed)
    if (!chat(SW_INDEX)) idxChatMs = 0;
    else if (w.running() && (idxChatMs += dt) > 1500) { idxChatMs = 0; raise(F_ANGLE_SENSOR, "SW_INDEX contact chattering"); return; }
    // a motor that runs draws current: none at all = the current wire, the motor wires or the fuse. Every trip, the
    // tension and the count in the cock lean on this reading
    if (w.running() && w.outDuty >= c.runMinDuty && now - w.startT > c.runMinMs && w.amps < c.runMinA) {
      if (!noAmpsT) noAmpsT = now; else if (now - noAmpsT >= 150) { noAmpsT = 0; raise(F_CURRENT_SENSOR, "motor on but no current: check its wires"); return; }
    } else noAmpsT = 0;
    if (!isnan(vbat)) vbatF = isnan(vbatF) ? vbat : vbatF + (vbat - vbatF) * 0.2f; else vbatF = NAN;   // one noisy ADC sample neither trips nor resets
    if (!isnan(vbat) && w.running() && vbatF < c.vbatLow) {
      if (!lowRun) { lowRun = true; lowT = now; } else if (now - lowT >= c.vbatLowMs) { raise(F_BROWNOUT, "battery sagged under load"); return; }
    } else lowRun = false;
    if (!closed(SW_SEATED)) seatFree = true;
    if (tokenLive && now - tokenT > c.armMs) { tokenLive = false; tokenExpired = true; }
    // stopped a hair before the first tooth took the carriage, and it took it while the motor ran out: the launcher is drawn a
    // little now, not at rest (it stayed "at rest" and every further cock was refused with SWITCH_DISAGREE)
    if (phase == PH_REST && !w.running() && state != S_COCK && state != S_FIRE && fell(SW_HOME) && m.dir == c.cockDir && now - w.stopT < 500) {
      seatLeadCheck();
      if (cockKnown && fabsf(m.cock - c.homeOpenDeg) > c.homeWinDeg) { phase = PH_COCKED; cockKnown = false; slackUnknown(); }
      else { float since = sinceEdge(SW_HOME, c.cockDir); m.setCock(homeCount(m.cock - since) + since); cockKnown = true; phase = PH_COCKING; }
      segCock0 = 0; dirty = true;
    }
    // the carriage leaves its stop while the motor should only wind: the motor wires are swapped, it draws the launcher
    if (phase == PH_REST && w.running() && w.outDir == c.reelDir && fitted(SW_HOME) && !closed(SW_HOME) && (state == S_REEL || state == S_RETRIEVE || state == S_JOG)) {
      phase = PH_COCKED; cockKnown = false; slackUnknown(); raise(F_SWITCH_DISAGREE, "SW_HOME opened while winding: motor wires?"); return; }
    // SW_HOME closing while the count says drawn and no fire runs: the spring cannot let go by itself (worm and
    // backstop), so the contact is lying; trust the count, never cock or fire on it
    if ((phase == PH_COCKING || phase == PH_COCKED) && state != S_FIRE && closed(SW_HOME)) {
      if (!homeBadT) homeBadT = now; else if (now - homeBadT >= 100) { homeBadT = 0; raise(F_SWITCH_DISAGREE, state == S_COCK ? "SW_HOME closed while cocking: look first" : "SW_HOME closed while cocked"); return; }
    } else homeBadT = 0;
    // host watchdog: no line from the Jetson for host_timeout_s while the motor runs = stop (0 = off)
    if (c.hostTimeoutS > 0 && moving() && now - hostT > (uint32_t)(c.hostTimeoutS * 1000)) { cmdStop(false); evAborted("HOST", "host silent"); hostT = now; }
  }
  void onStall() {
    // a tow that stalls close to its limit is at the limit (the motor ran out of torque at the minimum duty): hold
    if (state == S_TOW && tensionN >= 0.8f * maxN) { w.halt(now, io.wiper); enterHold("stalled at the limit", true); return; }
    raise(F_STALL, "wiper stalled");
  }

  // ================================================================== commands
  const char* idleCheck() const {
    if (state == S_FAULT) return "FAULTED";
    if (state != S_IDLE && state != S_HOLD) return "BUSY";
    if (!booted) return "BOOTING";
    if (!powerOk()) return "NO_POWER";
    if (!w.running() && now - w.stopT > 500 && w.amps > c.idleMaxA) return "CURRENT_SENSOR";   // a stopped motor "draws" current: the wire is off or not calibrated
    return nullptr;
  }
  void startWiper(int dir, int duty, float trip) {
    if (state != S_HOLD) tCur = tensionN = tRaw = tRate = 0;       // a pull begins with a fresh estimate, not with the one of the pull before
    w.c.tripA = trip; w.want(dir, duty); markMoving(); }
  // cock: draw the carriage to the cock stop in steps, each followed by a take-up (D51.md states 2 and 3).
  // Already drawn: only what is missing (the rest of the steps, the take-up). Already READY: COCKED and READY at once.
  const char* cmdCock() {
    if (const char* e = idleCheck()) return e;
    tokenLive = false; tokenExpired = false;
    if (state == S_HOLD) return "HOLDING";
    if (!fitted(SW_HOME)) return "NO_SENSOR";
    bool home = closed(SW_HOME);
    if (phase == PH_REST) {
      if (!home) return "SWITCH_DISAGREE";                    // at rest the carriage is home
      if (!closed(SW_SEATED) || !seatFree) if (const char* e = noDart()) return e;   // (closed ever since the shot: the lever is stuck)
      seatedAtCock = closed(SW_SEATED); m.setSlack(0); lostMm = 0; if (weak()) applySprings();
      beginCock(c.cockDir); return nullptr;
    }
    if (home) return "SWITCH_DISAGREE";                       // drawn by the count but SW_HOME says home: check by eye
    if (phase == PH_COCKING && cockKnown && m.cock < cockStop() - 0.5f * c.stepDeg) { beginCock(m.slackMm > 1.5f ? c.reelDir : c.cockDir); return nullptr; }
    phase = PH_COCKED;                                        // drawn (or treated as drawn): never forward from here
    if (takenUp) { steps = 0; evCocked(); evReady(); return nullptr; }
    beginCock(c.reelDir);
    return nullptr;
  }
  void beginCock(int dir) { takenUp = false; taut = false; steps = misses = 0; state = S_COCK; stT = opT = now; dirty = true; startSeg(dir); }
  // one part of a cock or a fire: FORWARD (the play, then the big gear) or BACKWARD (the take-up)
  uint32_t segRun = 0; int misses = 0;
  void startSeg(int dir) {
    segDir = dir; segRun = runs; segCock0 = m.cock; slowSeg = !cockKnown || m.cock + c.stepDeg > cockStop() - c.slowZoneDeg; woundM = 0; rawOverT = now; if (dir == c.cockDir) steps++;
    startWiper(dir, dutyFor(dir == c.cockDir ? c.playDps : c.windDps), dir == c.cockDir ? c.cockTripA : c.tripA);
  }
  bool segRuns() const { return runs != segRun && m.dir == segDir; }   // the motor has started this part (it waits 300 ms to reverse)
  // everything "fire" needs, except the token
  const char* fireCheck() const {
    if (const char* e = idleCheck()) return e;
    if (state == S_HOLD) return "HOLDING";
    if (!fitted(SW_HOME)) return "NO_SENSOR";
    if (phase != PH_COCKED) return "NOT_COCKED";
    if (closed(SW_HOME)) return "SWITCH_DISAGREE";
    if (!takenUp) return "NOT_READY";                         // the slack must be wound in first (cock does it)
    if (c.requireTaut && !taut) return "NOT_TAUT";            // the take-up never felt the line: no tether, or slack elsewhere
    if (!seatedAtCock) if (const char* e = noDart()) return e;
    return nullptr;
  }
  // no dart seen: why cock and fire refuse (nullptr = they may go on). Only the rubber bands (springs 0) may be let go empty, and
  // only with require_seated off: with springs on, the bumpers would have to take all of the springs' energy
  const char* noDart() const {
    if (!c.requireSeated && c.springs < 1) return nullptr;
    if (!fitted(SW_SEATED)) return "NO_SENSOR";
    return c.requireSeated ? "NOT_SEATED" : "SPRINGS_NEED_DART";
  }
  const char* cmdArm(uint32_t* tok) {
    if (const char* e = fireCheck()) return e;
    uint32_t r = io.rand32 ? io.rand32() : (now * 2654435761u) ^ 0x5bd1e995u;
    token = (r % 900000u) + 100000u;                          // six digits, never 0
    tokenT = now; tokenLive = true; tokenExpired = false; *tok = token;
    return nullptr;
  }
  const char* cmdFire(double tok) {
    if (!tokenLive) return tokenExpired ? "TOKEN_EXPIRED" : "NOT_ARMED";
    if (now - tokenT > c.armMs) { tokenLive = false; tokenExpired = false; return "TOKEN_EXPIRED"; }
    tokenExpired = false;
    if (tok != (double)token) { tokenLive = false; return "BAD_TOKEN"; }   // a wrong token burns the arm
    tokenLive = false;
    if (const char* e = fireCheck()) return e;
    fireKnown = cockKnown;
    if (weak()) cockKnown = false;                            // full draw cannot be felt: step by step until the carriage flies
    phase = PH_FIRING; homeReopenT = 0; steps = noLoadN = 0; resetEnd = false; lostT = 0;
    plateau = cockKnown && m.cock >= c.fireStopDeg - 1; plateauFelt = false;
    state = S_FIRE; stT = opT = now; dirty = true; startSeg(c.cockDir);
    return nullptr;
  }
  // reel, tow and retrieve: the wiper BACKWARD winds the drum
  //  until "stop" (REEL): reel in at duty, LIMIT (not holding) at max_n, trip trip_a 5 A
  //  until "tension" (TOW, also the command "tow"): slow start, ramp while slack, HOLD at max_n; trip on the 200 ms average
  //  until "seated" (RETRIEVE, also "retrieve"): full duty down to 1.5 m, then the approach duty until SW_SEATED;
  //    DART_STUCK over max_n (default 20 N) or after the time limit
  const char* cmdReel(double duty, double mxn, const char* u, bool haveMax, const JObj& o) {
    if (const char* e = idleCheck()) return e;
    int un = !u || !strcmp(u, "stop") ? 0 : !strcmp(u, "tension") ? 1 : !strcmp(u, "seated") ? 2 : -1;
    if (un < 0) return "BAD_ARG";
    if (!(duty > 0 && duty <= 1)) return "BAD_ARG";
    if (!haveMax) mxn = un == 2 ? c.approachN : c.limitN;
    if (!(mxn > 0)) return "BAD_ARG";
    if (mxn > c.limitMaxN) return "BAD_ARG";                  // tow cap at the dart (D51.md section 8)
    double ms = 0; bool haveS = o.num("max_s", &ms);
    if (haveS && !(ms >= 5 && ms <= 600)) return "BAD_ARG";
    if (phase != PH_REST) return "NOT_AT_REST";               // drawn: the dart sits in the carriage, there is nothing to pull
    if (un == 2) {
      if (!fitted(SW_SEATED)) return "NO_SENSOR";
      if (!closed(SW_HOME)) return "NOT_AT_REST";             // the dart seats into the carriage at HOME only
      if (closed(SW_SEATED) && lineKnown && lineM > c.seatSlowM) return "SWITCH_DISAGREE";   // the line is out: a stuck lever (or set line_m 0)
      if (closed(SW_SEATED)) { if (state == S_HOLD) state = S_IDLE; evSeated(); return nullptr; }
    }
    tokenLive = false; capped = false;
    if (un != 2) { float cap = towCapN(); if (mxn > cap) { mxn = cap; capped = true; } }   // a close tow never lifts the carriage
    // a tow re-sent while holding at (or near) its limit stays in HOLD: re-pulling from the held line ratchets it up
    if (state == S_HOLD && un == 1 && holdTow && tensionN >= 0.95f * (float)mxn) { maxN = (float)mxn; enterHold("already at the limit", true); return nullptr; }
    // stop + tow again on a line that never went slack: each blind start adds a little; after 3 such pulls stay held
    if (un == 1 && atLimitPulls >= 3 && (float)mxn <= limitPullN + 0.5f) { maxN = (float)mxn; enterHold("already at the limit", true); return nullptr; }
    if (un != 1) atLimitPulls = 0;
    pullMinN = 1e9f; maxN = (float)mxn; rawOverT = now; woundM = 0;
    int d = (int)lround(duty * 255); if (d < minDuty()) d = minDuty();
    if (un == 2) {                                            // retrieve: "duty" is the approach duty; the fast part runs at full
      approachDutyCmd = d; reelDutyCmd = c.reelDuty;
      float v = lineMps(approachDutyCmd / 255.f), L = lineM + c.lineErrM;
      float sec = haveS ? (float)ms : lineKnown ? fmaxf(c.approachMinMs / 1000.f, 10.f + 1.5f * fmaxf(0, L - c.seatSlowM) / lineMps(1.f) + 1.5f * fminf(L, c.seatSlowM) / v) : c.approachUnknownMs / 1000.f;
      if (sec > 600) sec = 600;
      approachMs = (uint32_t)(sec * 1000);
    } else reelDutyCmd = d;
    towDuty = minDuty();
    float trip = un == 1 ? c.hardTripA : un == 2 ? (retrieveFast() ? c.tripA : approachTrip()) : c.tripA;
    startWiper(c.reelDir, minDuty(), trip);
    state = un == 1 ? S_TOW : un == 2 ? S_RETRIEVE : S_REEL; stT = opT = now; dirty = true;
    return nullptr;
  }
  bool retrieveFast() const { return lineKnown && lineM > c.seatSlowM; }
  // D34 rule for the approach: the trip sits 1 A above the current max_n needs (the tension limit acts first and reports
  // DART_STUCK), never below approach_trip (3 A, D51.md) and never above the hard trip
  float approachTrip() const { float need = (maxN - c.tensOffsetN) / kNow() + c.freeA + 1.0f; return fminf(fmaxf(c.approachTripA, need), c.hardTripA); }
  void evSeated() { lineM = 0; lineKnown = true; JOut o(evBuf, sizeof evBuf); evBegin(o, "SEATED"); evEnd(o); dirty = true; }
  // the end of a pull at its limit. tow: hold (state HOLD, the worm holds the line); otherwise back to IDLE
  void enterHold(const char* why, bool tow) {
    // hold the higher estimate (raw cut: the average lags), with what the line still gets while the shaft runs down
    float held = tRaw + (now - w.startT > 500 ? fminf(fmaxf(tRate, 0.f) * c.tensionLeadMs / 1000.f, 0.25f * maxN) : 0);   // (not the start of the motor)
    if (held > tCur) { tCur = held; tensionN = tCur; }
    if (tow && strcmp(why, "already at the limit")) {         // a real pull: did the line ever go slack in it?
      if (pullMinN >= 0.9f * maxN) { atLimitPulls++; limitPullN = maxN; } else atLimitPulls = 0; }
    JOut o(evBuf, sizeof evBuf); evBegin(o, "LIMIT"); o.num("tension_n", tensionN, 1); o.num("max_n", maxN, 1); o.str("why", why);
    if (capped) o.boolean("capped", true);
    o.boolean("holding", tow); evEnd(o);
    holdTow = tow; state = tow ? S_HOLD : S_IDLE; stT = now;
    dirty = true;
  }
  // the gentle wind-in while the dart drills: "creep" with slack_m starts it (it first takes in up to that much loose
  // line, then winds short pulses, at most creepM of line); "creep" alone keeps it alive for
  // another 1.5 s. It ends by itself: by length, by tension, or when the host falls silent. All its numbers are guesses
  const char* cmdCreep(const JObj& o) {
    double s = 0, mx = 0; bool begin = o.num("slack_m", &s), hm = o.num("max_n", &mx);
    if (begin && !(s >= 0 && s <= c.creepSlackMaxM)) return "BAD_ARG";
    if (hm && !(mx > 0 && mx <= c.creepMaxNCap)) return "BAD_ARG";
    if (state == S_CREEP) { if (begin) return "BUSY"; if (hm) maxN = (float)mx; creepUntil = now + c.creepHoldMs; return nullptr; }
    if (const char* e = idleCheck()) return e;
    if (state == S_HOLD) return "HOLDING";
    if (!begin) return "NOT_RUNNING";                         // it has ended (or never began): a late keep-alive never restarts it
    if (phase != PH_REST || (fitted(SW_HOME) && !closed(SW_HOME))) return "NOT_AT_REST";
    if (closed(SW_SEATED)) return "DART_SEATED";              // the dart is in the carriage: nothing to pull
    tokenLive = false; atLimitPulls = 0; maxN = hm ? (float)mx : c.creepMaxN;
    woundM = 0; creepSlackM = (float)s; creepTaut = s < 0.005; creepAfterM = 0; pulseM = 0; creepOver = 0; tautT = rawOverT = now; pulseSum = 0; pulseN = 0;
    creepUntil = now + c.creepHoldMs; pulseT = now;
    startWiper(c.reelDir, creepTaut ? minDuty() : c.creepSlackDuty, c.tripA); state = S_CREEP; stT = opT = now; dirty = true;
    return nullptr;
  }
  void creepEnd(const char* why) {
    w.halt(now, io.wiper); state = S_IDLE; stT = now; dirty = true;
    JOut o(evBuf, sizeof evBuf); evBegin(o, "CREEP"); o.str("why", why); o.num("wound_m", woundM, 3); o.num("tension_n", fmaxf(tCur, tRaw), 1); evEnd(o);
  }
  const char* cmdJog(double dir, double ms) {
    if (!(dir == 1 || dir == -1)) return "BAD_ARG";
    if (!(ms > 0)) return "BAD_ARG";
    if (ms > c.jogMaxMs) ms = c.jogMaxMs;
    int dd = (int)dir;
    if (state == S_JOG && jogDir == dd) { jogUntil = now + (uint32_t)ms; return nullptr; }   // deadman refresh
    if (const char* e = idleCheck()) return e;
    if (state == S_HOLD) return "HOLDING";
    tokenLive = false;
    if (dd == c.cockDir) {                                    // forward turns the big gear: a jog only as far as the first tooth
      if (phase != PH_REST) return "WOULD_FIRE";
      if (!fitted(SW_HOME)) return "NO_SENSOR";
      if (!closed(SW_HOME)) return "SWITCH_DISAGREE";
      if (c.requireSeated && !closed(SW_SEATED)) return fitted(SW_SEATED) ? "NOT_SEATED" : "NO_SENSOR";   // it could begin a draw
      seatedAtCock = closed(SW_SEATED); takenUp = false; taut = false; m.setSlack(0); segCock0 = m.cock;
      startWiper(dd, dutyFor(c.playDps), c.cockTripA);
    } else startWiper(dd, dutyFor(c.jogDps), c.jogTripA + fmaxf(c.freeA - P_MAIN_FREE_A, 0.f));            // backward: the drum winds (line in)
    segRun = runs; segDir = dd;
    jogDir = dd; jogUntil = now + (uint32_t)ms; state = S_JOG; stT = now;
    return nullptr;
  }
  const char* cmdCal(const char* what, const JObj& o) {
    if (!what) return "BAD_ARG";
    if (!strcmp(what, "current")) {
      if (moving() || now - w.stopT < 500) return "BUSY";
      float off = w.zeroA; if (off < 0 || off > 5) return "OUT_OF_RANGE";   // same range as set offset_a
      w.c.offsetA = off; w.amps = 0; touchTun(&w.c.offsetA); return nullptr;
    }
    if (!strcmp(what, "free")) {                              // free current from a slack reel-in or backward jog in progress
      if (!w.running() || now - w.startT < 800) return "NOT_RUNNING";
      if (w.outDir != c.reelDir || (state != S_REEL && state != S_JOG)) return "BUSY";
      if (ampsAvg > 10) return "OUT_OF_RANGE";
      c.freeA = ampsAvg; applyFree(); touchTun(&c.freeA); return nullptr;
    }
    if (!strcmp(what, "factory")) {                           // bench settings back to the params defaults; tension not calibrated
      if (moving() || state == S_HOLD) return "BUSY";
      if (phase != PH_REST) return "NOT_AT_REST";
      Cfg d0; c.kNperA = d0.kNperA; c.tensOffsetN = d0.tensOffsetN; c.freeA = d0.freeA; c.limitN = d0.limitN; c.tripA = d0.tripA;
      c.cockTripA = d0.cockTripA; c.towTripA = d0.towTripA; c.vbatLow = d0.vbatLow; c.cockStopDeg = d0.cockStopDeg; c.takeupN = d0.takeupN;
      c.springs = d0.springs; applySprings(); applyFree();
      WiperCfg w0; w.c.ampsPerVolt = w0.ampsPerVolt; w.c.offsetA = w0.offsetA; tensionCal = false; tunMask = 0; tunDirty = true; kSpeed = c.kSpeed0; kN = 0; idx.bumpDeg = c.bumpDeg; idx.landN = 0; return nullptr;
    }
    if (!strcmp(what, "rest")) {                              // the operator saw the launcher empty with the carriage home
      if (moving() || state == S_HOLD) return "BUSY";
      bool force = false; o.boolean("force", &force);         // force: SW_HOME known broken, checked by eye
      if (fitted(SW_HOME) && !closed(SW_HOME) && !force) return "SWITCH_DISAGREE";
      if (phase != PH_REST) lineKnown = false;                // it went off, or the carriage was let down: where the line is, nobody knows
      phase = PH_REST; m.setCock(0); m.setSlack(0); cockKnown = false; takenUp = false; taut = false; seatedAtCock = false; dirty = true;
      return nullptr;
    }
    if (!strcmp(what, "seated")) {                            // the operator saw the dart seated and tied on while drawn
      if (moving() || state == S_HOLD) return "BUSY";
      if (!drawn()) return "NOT_COCKED";                      // at HOME SW_SEATED reads the dart itself
      seatedAtCock = true; dirty = true; return nullptr;
    }
    return "BAD_ARG";
  }
  // settable keys: name, pointer, min, max
  struct Key { const char* k; float* f; float lo, hi; };
  int keys(Key* out) {
    int n = 0;
    out[n++] = {"limit_n", &c.limitN, 1, c.limitMaxN};
    out[n++] = {"k_n_per_a", &c.kNperA, 0.1f, 200};
    out[n++] = {"tension_offset_n", &c.tensOffsetN, -50, 50};
    out[n++] = {"free_a", &c.freeA, 0, 10};
    out[n++] = {"amps_per_volt", &w.c.ampsPerVolt, 1, 200};
    out[n++] = {"offset_a", &w.c.offsetA, 0, 5};
    out[n++] = {"line_m", &lineM, 0, 100};
    out[n++] = {"trip_a", &c.tripA, 3, 19};
    out[n++] = {"cock_trip_a", &c.cockTripA, 3, 19};
    out[n++] = {"tow_trip_a", &c.towTripA, 3, 19};
    out[n++] = {"vbat_low", &c.vbatLow, 6, 12};
    out[n++] = {"cock_stop_deg", &c.cockStopDeg, 300, c.fullDrawDeg - 5};
    out[n++] = {"takeup_n", &c.takeupN, 0.5f, 15};
    out[n++] = {"springs", &c.springs, 0, P_PHYS_SPRINGS};
    out[n++] = {"host_timeout_s", &c.hostTimeoutS, 0, 600};
    return n;
  }
  const char* cmdSet(const char* k, double v) {
    if (!k) return "BAD_ARG";
    if (!strcmp(k, "require_seated")) { c.requireSeated = v != 0; return nullptr; }
    if (!strcmp(k, "vbat_wired")) { c.vbatWired = v != 0; return nullptr; }
    if (!strcmp(k, "require_taut")) { c.requireTaut = v != 0; return nullptr; }
    Key ks[16]; int n = keys(ks);
    for (int i = 0; i < n; i++) if (!strcmp(ks[i].k, k)) {
      if (!(v >= ks[i].lo - 1e-6 * fabs(ks[i].lo) && v <= ks[i].hi + 1e-6 * fabs(ks[i].hi))) return "OUT_OF_RANGE";
      // nothing the motor control leans on ever changes under a running motor or a held tow
      if (strcmp(k, "limit_n") && strcmp(k, "vbat_low") && strcmp(k, "line_m") && strcmp(k, "host_timeout_s") && (moving() || state == S_HOLD)) return "BUSY";
      if (!strcmp(k, "springs")) { if (v != floor(v)) return "OUT_OF_RANGE"; if (phase != PH_REST) return "NOT_AT_REST"; }
      *ks[i].f = (float)v; touchTun(ks[i].f);
      if (!strcmp(k, "springs")) applySprings();
      if (!strcmp(k, "free_a")) applyFree();
      if (!strcmp(k, "line_m")) { lineKnown = true; dirty = true; }
      if (!strcmp(k, "k_n_per_a") || !strcmp(k, "tension_offset_n")) { tensionCal = true; tunDirty = true; }
      return nullptr;
    }
    return "BAD_KEY";
  }

  // ================================================================== protocol
  // one line in, exactly one reply out (into rep). Long actions reply when accepted; completion is an event.
  void handleLine(const char* line, int len, char* rep, int cap) {
    if (cap > JSON_MAX_LINE + 1) cap = JSON_MAX_LINE + 1;   // C1: a reply is at most 256 bytes too
    hostT = now;
    JOut r(rep, cap);
    JObj o;
    bool good = len <= JSON_MAX_LINE && jsonParse(line, len, &o); const char* w0 = nullptr;
    if (!good || (o.str("cmd", &w0) && (w0[0] == 'S' || w0[0] == 's'))) for (int i = 0; i + 4 <= len; i++)   // a "stop" that is not perfect still stops
      if ((line[i] | 32) == 's' && (line[i + 1] | 32) == 't' && (line[i + 2] | 32) == 'o' && (line[i + 3] | 32) == 'p') { if (!good || strcmp(w0, "set")) cmdStop(false); break; }
    if (len > JSON_MAX_LINE) { snprintf(rep, cap, "{\"id\":null,\"ok\":false,\"err\":\"TOO_LONG\"}"); return; }
    if (!jsonParse(line, len, &o)) { snprintf(rep, cap, "{\"id\":null,\"ok\":false,\"err\":\"BAD_JSON\"}"); return; }
    r.open();
    const JVal* id = o.find("id");
    if (!id || id->t == J_NULL || id->t == J_SKIP || id->t == J_BOOL) r.null("id");
    else if (id->t == J_NUM) {
      if (!(id->n == floor(id->n) && fabs(id->n) < 9007199254740992.0)) {
        const char* c0 = nullptr;                    // a stop is always obeyed, whatever the id looks like
        if (o.str("cmd", &c0) && (!strcmp(c0, "stop") || !strcmp(c0, "estop"))) cmdStop(!strcmp(c0, "estop"));
        snprintf(rep, cap, "{\"id\":null,\"ok\":false,\"err\":\"BAD_ID\"}"); return;
      }
      char t[24]; snprintf(t, sizeof t, "%.0f", id->n); r.keyRaw("id"); r.raw(t);
    }
    else r.str("id", id->s);
    const char* cmd = nullptr;
    if (!o.str("cmd", &cmd)) { r.boolean("ok", false); r.str("err", "NO_CMD"); r.close(); return; }
    const char* err = nullptr; bool extra = false;
    double a = 0, b = 0, mx = 0; const char* s = nullptr;
    uint32_t tok = 0; bool tokOut = false;
    if (!strcmp(cmd, "ping")) {}
    else if (!strcmp(cmd, "status")) { extra = true; }
    else if (!strcmp(cmd, "stop")) cmdStop(false);
    else if (!strcmp(cmd, "estop")) cmdStop(true);
    else if (!strcmp(cmd, "clear")) err = cmdClear();
    else if (!strcmp(cmd, "cock")) err = cmdCock();
    else if (!strcmp(cmd, "arm")) { err = cmdArm(&tok); tokOut = !err; }
    else if (!strcmp(cmd, "fire")) err = o.num("token", &a) ? cmdFire(a) : (o.str("token", &s) ? cmdFire(atof(s)) : "BAD_ARG");
    else if (!strcmp(cmd, "reel") || !strcmp(cmd, "tow") || !strcmp(cmd, "retrieve")) {
      const char* u = nullptr;
      if (!strcmp(cmd, "tow")) u = "tension"; else if (!strcmp(cmd, "retrieve")) u = "seated"; else o.str("until", &u);
      bool seatedJob = u && !strcmp(u, "seated");
      if (!o.num("duty", &a)) a = seatedJob ? c.approachDuty / 255.0 : 1.0;
      bool hm = o.num("max_n", &mx);
      err = cmdReel(a, mx, u, hm, o);
    }
    else if (!strcmp(cmd, "creep")) err = cmdCreep(o);
    else if (!strcmp(cmd, "jog")) {
      if (!o.num("ms", &b)) b = 300;
      if (o.str("motor", &s) && strcmp(s, "wiper")) err = "BAD_ARG";   // there is only the wiper
      else err = o.num("dir", &a) ? cmdJog(a, b) : "BAD_ARG";
    }
    else if (!strcmp(cmd, "cal") && bootPending) err = "BOOTING";   // resolveBoot() would undo it
    else if (!strcmp(cmd, "set") && bootPending) err = "BOOTING";
    else if (!strcmp(cmd, "cal")) err = o.str("what", &s) ? cmdCal(s, o) : "BAD_ARG";
    else if (!strcmp(cmd, "set")) { bool bv; if (o.str("key", &s) && (o.num("val", &a) || (o.boolean("val", &bv) && ((a = bv ? 1 : 0), true)))) err = cmdSet(s, a); else err = "BAD_ARG"; }
    else if (!strcmp(cmd, "get")) {
      if (!o.str("key", &s)) err = "BAD_ARG";
      else if (!getKey(s, r)) err = "BAD_KEY";
    }
    else err = "UNKNOWN_CMD";
    r.boolean("ok", err == nullptr);
    if (err) r.str("err", err);
    if (tokOut) { r.integer("token", (long)tok); r.integer("valid_ms", (long)c.armMs); }
    if (!err && !strcmp(cmd, "ping")) { r.str("fw", GB_FW_VERSION); r.uinteger("t", (unsigned long)now); }
    if (extra) statusFields(r);
    r.close();
    if (r.bad) {                                     // too long (a very long string id): id, ok and err only
      JOut q(rep, cap); q.open();
      if (id && id->t == J_STR) { char t[24]; snprintf(t, sizeof t, "%.23s", id->s); q.str("id", t); }
      else if (id && id->t == J_NUM) q.num("id", id->n, 0); else q.null("id");
      q.boolean("ok", err == nullptr); if (err) q.str("err", err); else if (tokOut) { q.integer("token", (long)tok); }
      if (extra && !err) statusFields(q, false);     // status without the fault text first
      q.close();
      if (q.bad && extra) { JOut z(rep, cap); z.open();
        if (id && id->t == J_STR) { char t[24]; snprintf(t, sizeof t, "%.23s", id->s); z.str("id", t); }
        else if (id && id->t == J_NUM) z.num("id", id->n, 0); else z.null("id");
        z.boolean("ok", true); z.close(); q.bad = z.bad; }
      if (q.bad) snprintf(rep, cap, "{\"id\":null,\"ok\":false,\"err\":\"REPLY_OVERFLOW\"}");
    }
  }
  bool getKey(const char* k, JOut& r) {
    if (!strcmp(k, "fw")) { r.str("val", GB_FW_VERSION); return true; }
    if (!strcmp(k, "params")) { r.str("val", P_VERSION); return true; }
    if (!strcmp(k, "require_seated")) { r.boolean("val", c.requireSeated); return true; }
    if (!strcmp(k, "tension_cal")) { r.boolean("val", tensionCal); return true; }
    if (!strcmp(k, "vbat_wired")) { r.boolean("val", c.vbatWired); return true; }
    if (!strcmp(k, "require_taut")) { r.boolean("val", c.requireTaut); return true; }
    if (!strcmp(k, "rail_deg")) { r.num("val", c.railDeg, 1); return true; }
    if (!strcmp(k, "k_now")) { r.num("val", kNow(), 2); return true; }
    if (!strcmp(k, "tow_cap_n")) { r.num("val", towCapN(), 1); return true; }   // the close-tow cap at the present line_m
    Key ks[16]; int n = keys(ks);
    for (int i = 0; i < n; i++) if (!strcmp(ks[i].k, k)) { char t[24]; snprintf(t, sizeof t, "%.7g", (double)*ks[i].f); r.keyRaw("val"); r.raw(t); return true; }
    return false;
  }
  void statusFields(JOut& r, bool full = true) {
    r.str("phase", PHASE_NAME[phase]); r.boolean("ready", ready()); r.boolean("cock_known", cockKnown); r.boolean("taut", taut);
    r.boolean("seated", drawn() ? seatedAtCock : closed(SW_SEATED)); r.integer("edges", (long)(idx.edges > 99999 ? 99999 : idx.edges));
    r.num("peak_a", peakA, 1); r.boolean("tension_cal", tensionCal); r.integer("springs", (long)lroundf(c.springs)); r.str("fw", GB_FW_VERSION);
    r.integer("ev_drops", (long)(evDrops > 99999 ? 99999 : evDrops));   // events lost (host not reading)
    if (fault && full) r.str("why", faultWhy);
  }
  void cmdStop(bool estop) {                           // estop is stop: there is nothing to park
    w.halt(now, io.wiper); tokenLive = false;
    int was = state;
    if (state != S_FAULT) {
      if (phase == PH_FIRING && (plateauFelt || m.cock >= c.fullDrawDeg)) seatedAtCock = false;   // it may have flown unseen: look, then "cal seated"
      if (was != S_IDLE) evAborted(STATE_NAME[was], estop ? "estop" : "stop");
      settlePhase();
      state = S_IDLE;
    }
    dirty = true;
  }
  void linkLost() { cmdStop(false); evAborted("HOST", "the USB side of the base hangs"); }
  const char* cmdClear() {
    if (state != S_FAULT) return nullptr;
    if (fault == F_ANGLE_SENSOR && chat(SW_INDEX)) return "STILL_PRESENT";
    if (fault == F_BROWNOUT && !isnan(vbat) && vbat < c.vbatLow) return "STILL_PRESENT";
    if (fault == F_SWITCH_DISAGREE && (phase == PH_COCKING || phase == PH_COCKED) && closed(SW_HOME)) return "STILL_PRESENT";   // cal rest after checking by eye
    if (fault == F_ANGLE_SENSOR) { predDeg = modelDeg = loadDeg = 0; blindRuns = 0; idxOverdue = false; }   // the next run starts counting anew
    w.clearLatches(); fault = F_NONE; faultWhy[0] = 0; state = S_IDLE; stT = now;
    return nullptr;
  }

  // ================================================================== telemetry
  // C1 limits a line to 256 bytes. Normal lines are about 170. If a line would be longer (only in absurd states), it is
  // rebuilt with fewer decimals, and if still too long a short form with "trunc": true is sent.
  const char* stateName() const { return state == S_IDLE && ready() ? "READY" : STATE_NAME[state]; }
  void telemetry(char* buf, int cap) {
    if (cap > 257) cap = 257;
    if (telBuild(buf, cap, false)) return;
    if (telBuild(buf, cap, true)) return;
    JOut o(buf, cap); o.open(); o.obj("tel"); o.str("state", stateName()); o.str("phase", PHASE_NAME[phase]);
    if (fault) o.str("fault", FAULT_NAME[fault]); else o.null("fault");
    o.boolean("trunc", true); o.close(); o.close();
  }
  bool telBuild(char* buf, int cap, bool lean) {
    int d1 = lean ? 0 : 1, d2 = lean ? 1 : 2;
    JOut o(buf, cap); o.open(); o.obj("tel");
    auto nul = [&](const char* k) { if (!lean) o.null(k); };
    o.str("state", stateName()); o.str("phase", PHASE_NAME[phase]);
    if (cockKnown) o.num("cock_deg", m.cock, d1); else nul("cock_deg");
    o.num("wiper_deg", idx.deg, d1);
    o.num("rpm", w.outDir * spd / 6.f, d1);
    o.num("amps", amps, d1);
    if (lineKnown) o.num("line_m", lineM, d2); else nul("line_m");
    bool tens = state == S_TOW || state == S_HOLD || state == S_REEL || state == S_RETRIEVE || state == S_CREEP || (state == S_JOG && jogDir == c.reelDir);
    if (tens) o.num("tension_n", tensionN, d1); else nul("tension_n");
    o.obj("sw");                                     // closed contacts only (absent = open), short keys: PROTOCOL.md
    for (int i = 0; i < SW_COUNT; i++) if (closed(i)) o.integer(SW_TEL[i], 1);
    o.close();
    if (fault) o.str("fault", FAULT_NAME[fault]); else nul("fault");
    if (isnan(vbat)) nul("vbat"); else o.num("vbat", vbat, 1);
    if (state == S_COCK || state == S_FIRE) o.integer("step", steps);
    if (lean) o.boolean("lean", true);
    o.close(); o.close();
    return !o.bad;
  }
  // the sketch calls this from its loop: true when a telemetry line is due (10 Hz idle, 20 Hz moving)
  bool telDue(uint32_t t) {
    uint32_t per = moving() ? c.telFastMs : c.telSlowMs;
    if (t - telT >= per) { telT = t; return true; }
    return false;
  }

  // ================================================================== the tick (every 5 ms)
  void tick(uint32_t t) {
    uint32_t dt = booted ? t - now : c.tickMs; now = t;
    if (dt > 100) dt = 100;
    readSensors(dt);
    if (bootPending) { if (now - bootT >= 60) resolveBoot(); return; }
    trackWiper();
    if (w.running()) peakA = fmaxf(peakA, w.amps);
    watch(dt);
    switch (state) {
      case S_COCK: tickCock(); break;
      case S_FIRE: tickFire(); break;
      case S_REEL: case S_TOW: case S_RETRIEVE: tickReel(); break;
      case S_CREEP: tickCreep(); break;
      case S_JOG: tickJog(); break;
      default: break;
    }
    // guard: in a resting state the motor never runs (a missed halt anywhere is caught here within one tick)
    if ((state == S_IDLE || state == S_HOLD || state == S_FAULT) && (w.wantDir || w.running())) w.halt(now, io.wiper);
    // keep the multi-turn count small (float precision): whole multiples of 60 deg, the lattice is unchanged
    if (!w.running() && fabsf(idx.deg) > 36000.f) {
      float k = truncf(idx.deg / 36000.f) * 36000.f; idx.deg -= k; idx.last -= k; idx.prevLast -= k; m.shift(k); sw.shiftAux(-k);
    }
    // persistence: once the motor has been still for 300 ms, write the final positions (moving = 0)
    bool still = !w.running() && (state == S_IDLE || state == S_HOLD || state == S_FAULT);
    if (!still) quietT = now;
    if (still && now - quietT >= 300 && (movingBits || dirty)) { movingBits = 0; dirty = false; persist(0); }
    if (still && tunDirty) { tunDirty = false; Tun tn = tunNow();   // write only what changed (flash wear)
      if (memcmp(&tn, &lastTun, sizeof tn) != 0) { lastTun = tn; if (io.saveTun) io.saveTun(tn); } }
  }

  // ---- forward runs (cock, fire, jog)
  // the duty that turns the main shaft at dps against a load (a fraction of the stall torque), corrected for the battery
  int dutyFor(float dps, float load = 0) const {
    float v = isnan(vbatF) || vbatF < 8 ? 12.6f : vbatF; int d = (int)((load + dragFrac() + dps / (c.n0Rpm * 6.f)) * 255.f * 12.6f / v);
    return d < minDuty() ? minDuty() : d > 255 ? 255 : d;
  }
  // the slowest duty: a mechanism that turns stiffly (seen in the current without a load) needs more to keep turning
  int minDuty() const { return c.reelMinDuty + (int)(255 * dragFrac()); }
  // slowSeg is fixed at the start of a run: a change of duty in the middle of a draw would look like the plateau
  bool slowSeg = false;
  float loadSeen() const { return fminf(fmaxf((w.amps - zeroNow()) / spanA(), 0.f), 0.6f); }   // the load by the current
  // a pull never drops below the duty that keeps the drum turning slowly against the load it feels: it ends at its
  // tension limit, not in a stall just before it
  int pullDuty() const { return dutyFor(c.towDps, loadSeen()); }
  int forwardDuty(bool slow) const {
    float left = m.playLeft0() - m.ran(idx.deg);       // play still to go in this run
    if (phase == PH_REST || (isnan(feltAt) && left > -c.noLoadDeg)) return dutyFor(c.playDps);
    return dutyFor(slow ? c.slowDps : c.drawDps, fmaxf(springLoad(cockKnown ? m.cock : c.fullDrawDeg), loadSeen()));
  }
  // at the SW_HOME edge of a draw: the carriage takes the dart back with it, so SW_SEATED opens together with SW_HOME.
  // Open well before it: the dart was taken out around the command (the start check reads the debounced contact): not
  // seated, no fire
  void seatLeadCheck() {
    if (seatedAtCock && fitted(SW_SEATED) && !closed(SW_SEATED) &&
        sinceEdge(SW_SEATED, c.cockDir) - sinceEdge(SW_HOME, c.cockDir) > c.seatLeadDeg) { seatedAtCock = false; dirty = true; }
  }
  // the count at the moment SW_HOME opens; at: the count until then. From an unknown place in the gap it may take a long way to the
  // first tooth. But a sticky lever looks the same: then the launcher is drawn already, by at most this whole way. One spring cannot be
  // felt, so there the whole way counts as drawn: the draw ends early, never in a shot
  float homeCount(float at) const { return c.homeOpenDeg + (!cockKnown && weak() && at > c.homeLongDeg ? at : 0); }
  // forward from rest until the first tooth takes the rack and SW_HOME opens. True: it opened, or a fault
  bool fromRest() {
    // the SW_HOME edge sets the count: a chattering contact could set it anywhere
    if (chat(SW_HOME)) { raise(F_SWITCH_DISAGREE, "SW_HOME contact chattering"); return true; }
    if (fell(SW_HOME)) {
      float since = sinceEdge(SW_HOME, c.cockDir), at = m.cock - since;
      seatLeadCheck();
      if (cockKnown && fabsf(at - c.homeOpenDeg) > c.homeWinDeg) { cockKnown = false; phase = PH_COCKED; raise(F_SWITCH_DISAGREE, "SW_HOME opened at the wrong angle"); return true; }
      m.setCock(homeCount(at) + since); cockKnown = true; zeroFresh = true; phase = PH_COCKING; segCock0 = 0; dirty = true;
      return true;
    }
    // the spring is felt but SW_HOME stays closed: the contact is stuck. The launcher is drawn a little, angle unknown
    if (!isnan(feltAt) && m.cock - feltAt > c.homeLateDeg) {
      phase = PH_COCKED; cockKnown = false; slackUnknown(); raise(F_SWITCH_DISAGREE, "spring felt, SW_HOME still closed (or cal free)"); return true;
    }
    // gap position known: SW_HOME must open within the first-tooth window; unknown: within the whole gap
    // (the whole way since the last known rest: "cock" and "stop" again and again must not start it anew)
    bool late = m.cock > c.homeOpenDeg + c.homeWinDeg + c.notDrawnExtraDeg + (cockKnown ? 0 : c.cycleDeg - c.releaseDeg);
    if (state == S_JOG && m.cock > c.jogDrawDeg) late = true;   // jogs only free the drum
    // one spring cannot be felt, and a short jog feels nothing: the contact may be stuck and the launcher drawn
    if (late && (weak() || state == S_JOG)) { phase = PH_COCKED; cockKnown = false; slackUnknown(); raise(F_SWITCH_DISAGREE, "SW_HOME never opened: may be DRAWN, look"); return true; }
    if (late) { raise(F_BAD_STATE, "carriage not drawn (SW_HOME still closed): rack not engaged"); return true; }
    return false;
  }
  // ---- the take-up: true when the line is tight, or enough of it is wound
  float lostMm = 0;                                          // loose line that the take-ups of this cock did not wind in
  int hardN = 0, zeroN = 0; float freeBack = 1.5f, zeroSum = 0;   // freeBack: the current while the line is still loose
  bool rubs = false;                                         // that current was much higher than freeBack may go: rubbing alone looks like a tight line
  float takeA() const { return fminf(fmaxf((c.takeupN - c.tensOffsetN) / kNow(), 0.2f), 1.5f); }   // (a wrong calibration cannot switch it off)
  bool takeUp() {
    // slow where the line should come tight (after a restart from the start: the collar may be in)
    float mm = segRuns() ? m.wound * mmPerWind() : 0; bool slow = !m.clutchKnown || !slackSure || mm > m.slack0 - c.windSlowMm;
    w.want(c.reelDir, slow ? minDuty() : dutyFor(c.windDps));
    if (!segRuns()) { rawOverT = now; hardN = zeroN = 0; zeroSum = 0; return false; }
    bool in = m.clutch > 0.999f; uint32_t steadyMs = now - w.dutyT;
    // the first 60 percent are loose for sure: that current is the zero of this motor today (free_a is only a setting)
    if (slackSure && mm < 0.6f * m.slack0) { if (steadyMs > 4 * spinMs) { zeroSum += w.ampsRaw; if (++zeroN >= 5) { freeBack = zeroOk(zeroSum / zeroN); rubs = zeroSum / zeroN > freeBack + 0.7f * takeA(); } } rawOverT = now; }
    // tight: the current of takeup_n for 30 ms with the motor at a steady speed (it is only about 0.3 A), or a clear
    // pull at any time
    else if (!(in && steadyMs > 70 && w.ampsRaw - freeBack >= takeA())) rawOverT = now;
    if ((in || steadyMs > 2 * spinMs) && w.ampsRaw - freeBack > c.takeupTripA - P_MAIN_FREE_A + (steadyMs > 40 ? 0 : 2)) hardN++; else hardN = 0;
    if (hardN >= 2 && !in) m.clutchIn(idx.deg);            // the count of the collar is behind (a missed bump): the pull says it is in
    bool tight = hardN >= 2 || now - rawOverT >= c.rawHoldMs;
    if (!tight && mm < m.slack0 + (c.windMarginDeg + c.dogExtraDeg) * mmPerWind()) return false;
    w.halt(now, io.wiper); taut = tight;
    float rest = fmaxf(m.slack0 - mm, 0); m.slackMm = tight && slackSure ? fminf(rest, 5.f) : 0;   // tight early: the rest may still hang somewhere, the next take-up looks for it
    if (tight && slackSure) lostMm += rubs && hardN < 2 ? m.slack0 : rest - m.slackMm;   // (something rubs hard: that "tight" says nothing)
    slackSure = true;
    // step after step ends "tight" before its loose line is in: the current reads high (something rubs), or the line is
    // caught. Never READY so
    if (lostMm > c.lostMaxMm) { lostMm = 0; slackUnknown(); raise(F_BAD_STATE, "line stays loose: cal free, or line caught"); return false; }
    return true;
  }
  void tickCock() {
    if (now - opT > c.cockMaxMs) { raise(F_BAD_STATE, "cocking took too long"); return; }
    if (segDir == c.cockDir) {
      w.want(c.cockDir, forwardDuty(slowSeg));
      if (!segRuns()) return;
      if (phase == PH_REST) { fromRest(); return; }
      bool full = loadDrop && m.cock > c.dropFromDeg;        // the load fell away at full draw: the count was behind. Stop here
      float end = fminf(segCock0 + c.stepDeg, cockStop());
      // a new board does not know the shaft's speed yet, and with the cam in an unlucky place every step passes one edge
      // only: then step 2 or 3 runs on to its second edge (at most 60 deg of shaft: the play and 24 deg of draw)
      if (!full && (m.cock + coast() < end || (!kN && (steps == 2 || steps == 3) && edgesRun < 2 && m.slack0 < 2))) return;
      w.halt(now, io.wiper);
      // two whole steps without the spring's load (one may miss while the motor's real speed is still being learned)
      if (!isnan(feltAt) || weak()) misses = 0; else if (++misses >= (kN < 2 ? 4 : 2)) { raise(F_BAD_STATE, "no spring felt: wire, pin, gear, or set springs"); return; }
      if (full) m.setCock(c.fireStopDeg);
      if (m.cock + coast() >= cockStop() - 0.5f * c.stepDeg) phase = PH_COCKED;
      if (steps >= c.maxSegments) { raise(F_BAD_STATE, "cocking made no progress"); return; }
      dirty = true; startSeg(c.reelDir);
    } else if (takeUp()) {
      if (phase != PH_COCKED) { startSeg(c.cockDir); return; }
      if (closed(SW_SEATED)) seatedAtCock = false;            // the dart is far behind its lever now: a stuck contact proves nothing
      takenUp = true; state = S_IDLE; stT = now; dirty = true; evCocked(); evReady();
    }
  }
  // FIRE (D51.md state 5): draw on to full draw, take up there, then forward through the play to the release. The line is
  // tight at the shot. The same steps empty a launcher whose angle is unknown or behind the count: no step makes more
  // than one cock step of loose line, and each is wound in, until SW_HOME says the carriage flew
  bool resetEnd = false, plateauFelt = false; uint32_t lostT = 0, loadT = 0;
  bool fireKnown = false;                                    // the count was known when the fire began
  int noLoadN = 0;                                           // fire: steps in a row without feeling the spring
  void tickFire() {
    if (now - opT > c.fireMaxMs) { if (phase == PH_FIRING) cockKnown = seatedAtCock = false; raise(F_BAD_STATE, "fire cycle took too long"); return; }
    if (phase == PH_FIRING) {
      // the count runs ahead of the truth: before it has reached the release nothing can have flown, the contact lies
      // (not once full draw was reached, by feeling or by the count: from there on it may be some degrees behind)
      if (rose(SW_HOME) && fireKnown && !plateau && m.cock < c.releaseDeg - 5) { raise(F_SWITCH_DISAGREE, "SW_HOME closed while cocked"); return; }
      if (rose(SW_HOME)) { released(); return; }                // the last tooth let the rack go: carriage home = shot
      if (steps > c.maxSegments || (lostT && now - lostT > 600)) { cockKnown = seatedAtCock = false; raise(F_BAD_STATE, "no release seen (SW_HOME did not close)"); return; }
      if (lostT) return;
      if (segDir == c.reelDir) { if (takeUp()) startSeg(c.cockDir); return; }
      w.want(c.cockDir, forwardDuty(true));
      if (!segRuns()) return;
      bool turned = m.cock > segCock0, step = m.cock + coast() - segCock0 >= c.stepDeg;
      // a whole step past full draw without feeling the spring: it has let go. SW_HOME should say so any moment
      // (the count unknown: four steps in a row without the spring. One spring is never felt: nothing helps there but eyes)
      if (!isnan(feltAt) || w.amps - inertA - freeFwd > c.resetLoadA) noLoadN = 0; else if (step && !weak()) noLoadN++;   // (or the current shows it: a light motor's step is not always "felt")
      if (step && isnan(feltAt) && (noLoadN >= 4 || plateauFelt || (cockKnown && m.cock > c.releaseDeg))) { w.halt(now, io.wiper); if (!lostT) lostT = now; return; }
      if (loadDrop) { plateau = plateauFelt = true; w.halt(now, io.wiper); m.setCock(c.fireStopDeg); cockKnown = true; }   // full draw, felt
      else if (!plateau && turned && cockKnown && m.cock + coast() >= c.fireStopDeg) plateau = true;                              // full draw, by the count
      else if (!step) return;
      else if (!isnan(feltAt) && m.cock > c.fullDrawDeg) m.setCock(c.fullDrawDeg);   // still pulling the spring: not further than full draw
      w.halt(now, io.wiper); startSeg(c.reelDir);
    } else if (phase == PH_RESETTING) {
      if (!closed(SW_HOME) && now - releaseT >= c.reboundIgnoreMs && w.running()) {   // D45: the rebound is ignored for 0.5 s
        if (!homeReopenT) homeReopenT = now; else if (now - homeReopenT >= 80) { raise(F_BAD_STATE, "SW_HOME opened while resetting"); return; }
      } else homeReopenT = 0;
      // after a shot the big gear turns freely: a motor that still pulls means SW_HOME closed without a shot
      if (w.running() && now - releaseT > 100 && w.amps - inertA - freeFwd > (weak() ? 0.6f : c.resetLoadA)) {
        if (!loadT) loadT = now; else if (now - loadT >= 100) { raise(F_SWITCH_DISAGREE, "SW_HOME closed but the spring still pulls"); return; }
      } else loadT = 0;
      if (!resetEnd && m.cock + coast() < c.cycleDeg - c.restEarlyDeg) { w.want(c.cockDir, dutyFor(c.resetDps)); return; }
      resetEnd = true; w.halt(now, io.wiper);
      if (fitted(SW_HOME) && !closed(SW_HOME)) {      // the carriage may still be settling after its rebound: wait
        if (now - releaseT < c.reboundIgnoreMs + 1000) return;
        raise(F_BAD_STATE, "reset ended with the carriage off its stop"); return;
      }
      m.setCock(m.cock - c.cycleDeg); phase = PH_REST; state = S_IDLE; stT = now;
      JOut o(evBuf, sizeof evBuf); evBegin(o, "RESET"); o.boolean("ok", true); evEnd(o); dirty = true;
    }
  }
  void released() {
    float since = m.dir == c.cockDir ? sinceEdge(SW_HOME, c.cockDir) : 0, at = m.cock - since; bool known = cockKnown;
    seatFree = false; releaseT = now; phase = PH_RESETTING; lineKnown = false; takenUp = false; taut = false; seatedAtCock = false;
    m.setCock(c.releaseDeg + since); m.setSlack(0); cockKnown = true; zeroFresh = true;
    JOut o(evBuf, sizeof evBuf); evBegin(o, "FIRED"); if (known) o.num("cock_deg", at, 1); else o.null("cock_deg"); o.integer("steps", steps); evEnd(o);
    dirty = true; w.c.tripA = c.tripA; w.want(c.cockDir, dutyFor(c.resetDps));
  }
  void tickReel() {
    if (state == S_RETRIEVE) {
      if (rose(SW_SEATED)) { w.halt(now, io.wiper); state = S_IDLE; stT = now; evSeated(); return; }
      if (now - opT > approachMs) { char b[48]; snprintf(b, sizeof b, "final approach: no SW_SEATED in %u s", (unsigned)(approachMs / 1000)); raise(F_DART_STUCK, b); return; }
    }
    // the tow law (D33, systest F21): the 200 ms average, or the raw estimate at the limit for rawHoldMs, or the raw
    // estimate plus its rise rate x the lead time (a stiff line rises faster than the current lags)
    if (state != S_RETRIEVE) { float cap = towCapN(); if (maxN > cap) { maxN = cap; capped = true; } }   // the dart came closer
    if (tRaw < maxN && tRaw + fmaxf(tRate, 0.f) * c.tensionLeadMs / 1000.f < maxN) rawOverT = now;
    float frac = maxN > 0 ? fmaxf(tensionN, tRaw) / maxN : 0;
    bool over = tensionN >= maxN || now - rawOverT >= c.rawHoldMs;
    if (over && now - w.startT > c.tensionIgnoreMs && now - stT > c.tensionIgnoreMs) {
      w.halt(now, io.wiper);
      if (state == S_RETRIEVE) { char b[48]; snprintf(b, sizeof b, "final approach: tension over %.0f N", maxN); raise(F_DART_STUCK, b); return; }
      enterHold("tension limit", state == S_TOW); return;
    }
    // the tow pushes the carriage back over the muzzle roller: off its stop means the push beat the spring preload
    if (state == S_TOW && fitted(SW_HOME) && !closed(SW_HOME)) { w.halt(now, io.wiper); enterHold("carriage pushed off its stop", true); return; }
    int duty = reelDutyCmd;
    if (state == S_RETRIEVE) {
      bool fast = retrieveFast();
      duty = fast ? reelDutyCmd : approachDutyCmd;
      w.c.tripA = fast ? c.tripA : approachTrip();
    }
    bool in = m.clutch > 0.999f && (m.wound > c.dogExtraDeg || pullA() > c.loadOnA);   // the drum has clutched in (and its dogs have met)
    if (state == S_TOW) {                             // start slow, speed up only while the line is still slack
      if (!in || frac > c.towSlackFrac) towDuty = in ? pullDuty() : minDuty();
      else {
        float k = maxN / c.towFullSpeedN; if (lineKnown && lineM < c.towFullSpeedM) k *= lineM / c.towFullSpeedM;   // a short line is stiffer
        int top = (int)(c.reelDuty * fmaxf(k, 0.35f)); if (top > reelDutyCmd) top = reelDutyCmd;
        towDuty = towDuty + c.towRampPerTick > top ? top : towDuty + c.towRampPerTick;
      }
      if (duty > towDuty) duty = towDuty;
    }
    if (!in) { int d = dutyFor(c.clutchDps); if (duty > d) duty = d; }
    if (frac > 1 - c.taperFrac) {                    // the taper may only lower the duty
      int dd = (int)(reelDutyCmd * (1 - frac) / c.taperFrac);
      if (dd < duty) duty = dd;
    }
    // never down to 0: that is a stop and a new start, and every start is blind for a moment. A line that was already over
    // the limit when the tow began was wound on in such hiccups, 100 ms at a time, instead of ending as "holding"
    int least = in ? pullDuty() : minDuty(); if (duty < least) duty = least;
    w.want(c.reelDir, duty);
    if (state != S_RETRIEVE && now - opT > c.reelMaxMs) { w.halt(now, io.wiper); evAborted(STATE_NAME[state], "timeout"); state = S_IDLE; stT = now; dirty = true; }
  }
  uint32_t tautT = 0; float pulseSum = 0; int pulseN = 0;
  void tickCreep() {
    if ((int32_t)(now - creepUntil) >= 0) { creepEnd("host silent"); return; }
    if (fitted(SW_HOME) && !closed(SW_HOME)) { creepEnd("carriage off its stop"); return; }
    bool steady = w.running() && m.clutch > 0.999f && now - w.dutyT > 2 * spinMs;
    if (!(tRaw >= 2 * maxN) && !(w.running() && now - w.startT > c.tripBlankMs && w.ampsRaw - inertA > c.approachTripA)) rawOverT = now;
    if (now - rawOverT >= c.rawHoldMs) { creepEnd("tension"); return; }        // a hard pull ends it at once
    if (!creepTaut) {                                // the loose line first
      if (!(steady && tCur >= c.creepTautN)) tautT = now;
      bool felt = now - tautT >= 100;
      if (!felt && woundM < c.creepFastFrac * creepSlackM) { w.want(c.reelDir, woundM > c.creepFastFromM ? c.reelDuty : c.creepSlackDuty); return; }
      w.halt(now, io.wiper); creepTaut = true; pulseT = now; creepAfterM = felt ? woundM : fmaxf(woundM, creepSlackM); return;
    }
    if (w.wantDir) {                                 // a pulse is running
      if (steady) { pulseSum += tRaw; pulseN++; }
      if (woundM - pulseM + coast() * mmPerWind() / 1000.f < c.creepPulseM && now - pulseT < c.creepPeriodMs * 3 / 4) return;
      w.halt(now, io.wiper);
      if (pulseN > 3 && pulseSum / pulseN >= maxN) creepOver++; else creepOver = 0;
      if (creepOver >= 2) creepEnd("tension");       // two pulses in a row at the limit: the drills hold
      return;
    }
    if (now - pulseT < c.creepPeriodMs) return;
    if (woundM - creepAfterM > c.creepM - 0.5f * c.creepPulseM) { creepEnd("length"); return; }
    pulseT = now; pulseM = woundM; pulseSum = 0; pulseN = 0; w.want(c.reelDir, minDuty());
  }
  void tickJog() {
    if (jogDir == c.cockDir) {                        // forward: only as far as the first tooth
      w.want(c.cockDir, forwardDuty(false));
      if (segRuns() && fromRest()) {
        if (state == S_JOG) { w.halt(now, io.wiper); state = S_IDLE; stT = now; evAborted("JOG", "the carriage left its stop: use cock"); dirty = true; }
        return;
      }
    } else if (now - w.startT > c.tensionIgnoreMs && fmaxf(tRaw, tCur) >= c.jogMaxN) {
      w.halt(now, io.wiper); state = S_IDLE; stT = now; evAborted("JOG", "tension limit"); dirty = true; return;
    }
    if ((int32_t)(now - jogUntil) >= 0) { w.halt(now, io.wiper); state = S_IDLE; stT = now; dirty = true; }
  }
};

}  // namespace gb
