// GrappStar base station logic, D51 fire-and-reel MVP (base/spec/D51.md): ONE wiper motor (BTS7960), the direction
// picks the job, nothing shifts. FORWARD drives the big gear through sprag #1: cock, then run on to release (fire) and
// reset to rest. BACKWARD winds the spincast rotor while the launch backstop (sprag #2) holds the big gear: take-up
// after the cock, tow, reel in, reload (the dart flies tail first back into the carriage until SW_SEATED).
// The wiper angle comes from the 6-land index cam SW_INDEX (no AS5600). Contacts: SW_HOME, SW_SEATED, SW_INDEX.
// Plain C++ (no Arduino calls): the sketch supplies the hardware through Io, the PC tests supply a simulation.
// Protocol: PROTOCOL.md (contract C1, JSON lines over USB CDC). The D50 firmware (drum, aim, wrap) is on the branch
// archive/d50-final.
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "config.h"
#include "json_lite.h"
#include "sensors.h"
#include "drives.h"
#include "persist.h"

namespace gb {

#define GB_FW_VERSION "base-2.0.0"

enum Fault { F_NONE, F_STALL, F_OVERCURRENT, F_ANGLE_SENSOR, F_SWITCH_DISAGREE, F_BROWNOUT, F_BAD_STATE, F_DART_STUCK };
static const char* const FAULT_NAME[] = {nullptr, "STALL", "OVERCURRENT", "ANGLE_SENSOR", "SWITCH_DISAGREE", "BROWNOUT",
                                         "BAD_STATE", "DART_STUCK"};

// D51.md section 6. READY is IDLE with the launcher cocked and the slack taken up (telemetry shows "READY").
enum State { S_IDLE, S_COCK, S_TAKEUP, S_FIRE, S_REEL, S_TOW, S_RETRIEVE, S_HOLD, S_JOG, S_FAULT };
static const char* const STATE_NAME[] = {"IDLE", "COCK", "TAKE_UP", "FIRE", "REEL", "TOW", "RETRIEVE", "HOLD", "JOG", "FAULT"};

// shot phase. COCKING / COCKED with cock_known false: drawn, angle unknown (start-up with SW_HOME open, D51.md
// state 0: treated as cocked; the only way out is a shot). REST with cock_known false: in the gap, exact angle unknown.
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
  WiperDrive w; Switches sw; IndexAngle idx;

  // ---- live state
  int state = S_IDLE, fault = F_NONE; char faultWhy[48] = "";
  uint32_t now = 0, stT = 0, bootT = 0; bool booted = false, bootPending = true; Saved boot; bool bootValid = false;
  // launch train
  int phase = PH_REST; float cockPhase = 0; bool cockKnown = false;
  bool takenUp = false, taut = false;             // READY: the cock slack is wound in (taut: the take-up reached its tension)
  float tuFrom = 0; bool tuValid = false;         // shaft angle at the end of the cock: the take-up length counts from here
  // the shaft may be within minReleaseMarginDeg of the release (a fire run that stopped short of it): a backward run
  // there would put the pickup pin out with too little forward travel left to pull it in before the shot
  bool nearRelease = false;
  bool seatedAtCock = false;                       // SW_SEATED was closed when this cock started (it only reads at HOME)
  bool homeSeen = false; uint32_t releaseT = 0, homeReopenT = 0, homeBadT = 0;
  // line and tension
  float lineM = 0; bool lineKnown = false;
  float amps = 0, ampsAvg = 0, tensionN = 0, tCur = 0, tRaw = 0, tRate = 0, tRawPrev = 0; bool windPrev = false, windPrev2 = false;
  float vbat = NAN, vbatF = NAN; uint32_t lowT = 0; bool lowRun = false;
  // current operation
  uint32_t opT = 0; float opFrom = 0; int sub = 0;
  int jogDir = 0; uint32_t jogUntil = 0;
  bool capped = false;                            // the running pull's max_n was lowered by the close-tow cap
  float maxN = 40; int reelDutyCmd = 255, approachDutyCmd = 77, towDuty = 0; uint32_t approachMs = 20000, rawOverT = 0;
  bool holdTow = false; int atLimitPulls = 0; float pullMinN = 1e9f, limitPullN = 0;
  // arm token
  uint32_t token = 0, tokenT = 0; bool tokenLive = false, tokenExpired = false;
  // index cam bookkeeping
  float lastDeg = 0; uint32_t idxEdgeT = 0; int idxDuty = 0, idxDir = 0; bool idxOverdue = false; uint32_t idxChatT = 0;
  bool zeroPending = false; float zeroVal = 0, zeroLow = 0;   // a SW_HOME re-zero waiting for the next index edge (reZero)
  float predDeg = 0, modelDeg = 0, kSpeed = 1.f; uint32_t predRunT = 0;   // model travel since the last edge (x kSpeed), learned factor
  bool edgeThisRun = false, stallSeen = false; uint32_t stallT = 0; int predDir = 0;
  // persistence: saveAck (set by the sketch): the motor may only START once the "moving" record is in flash
  bool saveAck = false; volatile uint32_t saveDoneSeq = 0;
  bool startOk() const { return !saveAck || !savedOnce || saveDoneSeq == last.seq; }
  Saved last; bool savedOnce = false; uint8_t movingBits = 0; uint32_t quietT = 0; bool dirty = false; uint32_t seq = 0;
  bool tensionCal = false; bool tunDirty = false; Tun lastTun; uint32_t evDrops = 0;
  uint32_t telT = 0, hostT = 0;
  char evBuf[257];                // events at most 256 bytes

  // ================================================================== setup
  void begin(uint32_t t) {
    now = bootT = stT = t; telT = t;
    sw.debounceMs = c.debounceMs; idx.bumpDeg = c.bumpDeg;
    w.c.tripA = c.tripA; w.c.ignoreMs = c.tripBlankMs; w.c.tripSamples = c.tripSamples; w.c.hardA = c.hardTripA;
  }
  Tun tunNow() const {
    Tun t; t.flags = (uint8_t)(tensionCal ? 4 : 0);
    t.ampsPerVolt = w.c.ampsPerVolt; t.offsetA = w.c.offsetA; t.freeA = c.freeA; t.kNperA = c.kNperA; t.tensOffsetN = c.tensOffsetN;
    t.limitN = c.limitN; t.tripA = c.tripA; t.cockTripA = c.cockTripA; t.towTripA = c.towTripA; t.vbatLow = c.vbatLow;
    t.cockStopDeg = c.cockStopDeg; t.takeupN = c.takeupN; t.takeupM = c.takeupM;
    sealTun(&t); return t;
  }
  // the sketch calls this before begin() with what saveTun() stored (or nullptr). require_seated, require_taut,
  // vbat_wired and host_timeout_s are never kept across a boot (back to true, false, true, 0)
  void restoreTun(const Tun* t) {
    if (!t || !validTun(t)) return;
    lastTun = *t; tensionCal = (t->flags & 4) != 0;
    w.c.ampsPerVolt = t->ampsPerVolt; w.c.offsetA = t->offsetA; c.freeA = t->freeA; c.kNperA = t->kNperA; c.tensOffsetN = t->tensOffsetN;
    c.limitN = t->limitN; c.tripA = t->tripA; c.cockTripA = t->cockTripA; c.towTripA = t->towTripA; c.vbatLow = t->vbatLow;
    c.cockStopDeg = t->cockStopDeg; c.takeupN = t->takeupN; c.takeupM = t->takeupM;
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
  float cockStop() const { return fminf(c.cockStopDeg, c.releaseDeg - c.minReleaseMarginDeg); }
  // spool pack radius (mm) from the line on the spool; line_m unknown: the empty spool (the highest tension estimate),
  // except with the dart in the carriage (seated, or latched seated at the cock while drawn: SW_SEATED cannot read a
  // drawn carriage): then all the line is on the spool (the take-up before the first shot)
  float rPack() const {
    float on = lineKnown ? c.lineTotalM - lineM : (closed(SW_SEATED) || (drawn() && seatedAtCock) ? c.lineTotalM : 0); if (on < 0) on = 0; if (on > c.lineTotalM) on = c.lineTotalM;
    float r2 = c.spoolREmpty * c.spoolREmpty + (c.spoolRFull * c.spoolRFull - c.spoolREmpty * c.spoolREmpty) * on / c.lineTotalM;
    return sqrtf(r2);
  }
  float kNow() const { return c.kNperA * c.spoolRFull / rPack(); }   // dart-side N per amp at the present spool fill
  // the close-tow cap (config.h towCapM40 / towCapM50): the lip push is T (1 - cos(rail + atan(h / d))) for a dart at d
  // metres and an effective drop h; h and the push limit F come from the two params points (40 N at towCapM40,
  // 50 N at towCapM50), solved once. The cap is F / (1 - cos(...)) at the estimated dart distance, at most limitMaxN
  float capH = -1, capF = 0;
  static float lipPush(float d, float h, float railDeg) {             // push per N of tension at dart distance d (m)
    float a = railDeg * (float)M_PI / 180.f + atanf(h / fmaxf(d, 0.01f));
    return 1.f - cosf(a);
  }
  void solveTowCap() {
    float m40 = c.towCapM40, m50 = c.towCapM50;
    auto f = [&](float h) { return 40.f * lipPush(m40, h, c.railDeg) - 50.f * lipPush(m50, h, c.railDeg); };
    // the smallest drop that fits both points (scan up to 3 m, then bisect); none: no drop, the 40 N point alone
    float lo = 0.001f, hi = -1;
    if (m40 > 0 && m50 > m40 && f(lo) < 0) for (float h = 0.05f; h <= 3.0f; h += 0.05f) { if (f(h) >= 0) { hi = h; break; } lo = h; }
    if (hi < 0) { capH = 0; capF = 40.f * lipPush(m40, 0, c.railDeg); return; }
    for (int i = 0; i < 60; i++) { float mid = 0.5f * (lo + hi); if (f(mid) < 0) lo = mid; else hi = mid; }
    capH = 0.5f * (lo + hi); capF = 40.f * lipPush(m40, capH, c.railDeg);
  }
  float dartDistM() const { return lineKnown ? fmaxf(0.f, lineM - c.towCapLineM) : 0.f; }
  float towCapN() {
    if (capH < 0) solveTowCap();
    float p = lipPush(dartDistM(), capH, c.railDeg);
    float cap = p > 1e-4f ? capF / p : c.limitMaxN;
    return cap < c.limitMaxN ? cap : c.limitMaxN;
  }
  float lineMps(float duty) const {                                  // slowest line speed at a duty (approach time limit)
    float v = c.mpsPerDuty * duty - c.mpsOff; return v < 0.02f ? 0.02f : v;
  }

  // ================================================================== events and faults
  void emit(const char* line) { if (io.out) io.out(line); }
  void evSimple(const char* name) { char b[96]; snprintf(b, sizeof b, "{\"evt\":\"%s\",\"t\":%lu}", name, (unsigned long)now); emit(b); }
  void evBegin(JOut& o, const char* name) { o.open(); o.str("evt", name); o.integer("t", (long)now); }
  void evEnd(JOut& o) { o.close(); emit(o.bad ? "{\"evt\":\"OVERFLOW\"}" : o.b); }
  void evAborted(const char* what, const char* why) {
    JOut o(evBuf, sizeof evBuf); evBegin(o, "ABORTED"); o.str("what", what); o.str("why", why); evEnd(o);
  }
  void evCocked() {
    JOut o(evBuf, sizeof evBuf); evBegin(o, "COCKED"); o.boolean("ok", true); if (cockKnown) o.num("cock_deg", cockPhase, 1); else o.null("cock_deg");
    o.boolean("seated", seatedAtCock); evEnd(o);
  }
  void evReady(const char* by = nullptr, float woundM = -1) {
    JOut o(evBuf, sizeof evBuf); evBegin(o, "READY"); o.boolean("ok", true); o.boolean("taut", taut); o.num("tension_n", tCur, 1);
    if (by) { o.str("by", by); o.num("wound_m", woundM, 3); }
    evEnd(o);
  }
  // after a stop or a fault: a motion phase falls back to the state the contacts and the count support
  // countLost: the index count can no longer be trusted (the cam stopped giving edges, or the estimate waited at the next
  // edge for a long time while driving, so the shaft may have turned past it). A drawn launcher then counts as drawn with the
  // angle unknown: cock only takes up, it never drives forward again; the only way on is a shot (fire runs to SW_HOME)
  void settlePhase(bool countLost = false) {
    if (predDeg > 1.2f * idx.roomAhead(w.lastDir ? w.lastDir : 1) + 5.f) countLost = true;   // the model says it passed an edge unseen
    if (phase == PH_FIRING) { phase = PH_COCKED; nearRelease = true; }   // not released yet: still drawn (the take-up holds),
                                                             // but the fire run may have brought it close to the release
    else if (phase == PH_RESETTING) {                        // released: the big gear is in its gap, unless it ran on
      if (fitted(SW_HOME) && !closed(SW_HOME)) { phase = PH_COCKED; cockKnown = false; takenUp = false; }   // into the next draw
      else phase = PH_REST;
    }
    if (countLost) {                                           // the shaft may be up to about one cam gap past the count
      if (drawn() && (!cockKnown || cockPhase > c.releaseDeg - c.minReleaseMarginDeg - 60.f || phase != PH_COCKING)) nearRelease = true;
      cockKnown = false; idx.lattice = false;
    }
    if (phase == PH_REST) nearRelease = false;
    else if (cockKnown && cockPhase > c.releaseDeg - c.minReleaseMarginDeg) nearRelease = true;
    if (phase == PH_COCKING && (!cockKnown || cockPhase >= cockStop() - c.coastDeg)) phase = PH_COCKED;
  }
  void raise(int f, const char* why) {
    w.halt(now, io.wiper);
    if (state == S_FAULT) return;                             // the first fault wins
    fault = f; strncpy(faultWhy, why, sizeof faultWhy - 1); faultWhy[sizeof faultWhy - 1] = 0;
    settlePhase(f == F_ANGLE_SENSOR); tokenLive = false;
    { JOut o(evBuf, sizeof evBuf); evBegin(o, "FAULT"); o.str("code", FAULT_NAME[f]); o.str("why", why); evEnd(o); }
    if (f == F_STALL) evSimple("STALL");
    state = S_FAULT; stT = now; dirty = true;
  }

  // ================================================================== persistence
  Saved snapshot(uint8_t movingMask) const {
    Saved s; s.moving = movingMask; s.phase = (uint8_t)phase; s.cockKnown = cockKnown; s.seated = seatedAtCock;
    s.takenUp = (uint8_t)((takenUp ? 1 : 0) | (taut ? 2 : 0) | (nearRelease ? 4 : 0));
    s.lattice = idx.lattice; s.wiperDeg = idx.deg; s.latOff = idx.latOff; s.cockPhase = cockPhase; s.lineM = lineKnown ? lineM : -1.f;
    return s;
  }
  void persist(uint8_t movingMask) {
    Saved s = snapshot(movingMask);
    if (savedOnce && sameSaved(s, last)) return;
    s.seq = ++seq; sealSaved(&s); last = s; savedOnce = true;
    if (io.save) io.save(s);
  }
  void markMoving() { movingBits = 1; persist(1); }   // at every motion start: "moving" until the motor stops

  // first tick after the switches settled: decide what is known (D51.md state 0). The base never moves by itself.
  void resolveBoot() {
    bootPending = false; booted = true;
    const Saved* s = bootValid ? &boot : nullptr;
    bool trust = s && !s->moving;
    if (trust) { idx.restore(s->wiperDeg, s->lattice, s->latOff); lastDeg = idx.deg; }
    bool home = closed(SW_HOME); const char* disagree = nullptr;
    if (home) {
      phase = PH_REST; takenUp = false; taut = false; seatedAtCock = false;
      if (trust && s->phase == PH_REST && s->cockKnown) { cockPhase = s->cockPhase; cockKnown = true; }
      else { cockPhase = 0; cockKnown = false; }
      // an idle record says drawn but SW_HOME reads home: the spring cannot let go by itself (worm and backstop),
      // so SW_HOME is lying or the carriage was let down by hand. Keep the count, refuse to cock until checked
      if (trust && (s->phase == PH_COCKING || s->phase == PH_COCKED)) {
        phase = s->phase; cockPhase = s->cockPhase; cockKnown = s->cockKnown; seatedAtCock = s->seated;
        takenUp = s->takenUp & 1; taut = (s->takenUp & 2) != 0; nearRelease = (s->takenUp & 4) != 0;
        disagree = "SW_HOME closed but the saved state is cocked";
      }
    } else if (trust && (s->phase == PH_COCKING || s->phase == PH_COCKED)) {
      phase = s->phase; cockPhase = s->cockPhase; cockKnown = s->cockKnown; seatedAtCock = s->seated;
      takenUp = s->takenUp & 1; taut = (s->takenUp & 2) != 0; nearRelease = (s->takenUp & 4) != 0;
    } else if (s && s->moving && s->phase == PH_FIRING) {     // cut during a fire run before the release: the line was straight
      phase = PH_COCKED; cockKnown = false; cockPhase = 0; seatedAtCock = s->seated;   // (READY before it) and only forward
      takenUp = s->takenUp & 1; taut = (s->takenUp & 2) != 0; nearRelease = true;      // travel followed, but it may be close
    } else {                                                   // D51.md: SW_HOME open at boot = treat as COCKED
      phase = PH_COCKED; cockKnown = false; cockPhase = 0; takenUp = false; taut = false; seatedAtCock = false;
    }
    if (s && trust && s->lineM >= 0) { lineM = s->lineM; lineKnown = true; } else lineKnown = false;
    JOut o(evBuf, sizeof evBuf); evBegin(o, "BOOT"); o.str("fw", GB_FW_VERSION); o.boolean("record", s != nullptr);
    o.boolean("was_moving", s && s->moving); o.str("phase", PHASE_NAME[phase]); o.boolean("cock_known", cockKnown);
    o.boolean("ready", ready()); o.boolean("home", home); o.boolean("seated", closed(SW_SEATED)); evEnd(o);
    movingBits = 0; persist(0);
    if (disagree) raise(F_SWITCH_DISAGREE, disagree);
  }

  // ================================================================== sensors
  // index cam (D12): the direction is the one driven (a short coast after a stop counts at half speed)
  void indexTick(uint32_t dt) {
    // a new run: the model travel since the last edge carries on in the same direction (the shaft may already be part
    // way to the next edge); a reversal starts again (the next edge is then at most one gap away)
    if (w.outDir && w.startT != predRunT) { predRunT = w.startT; if (w.outDir != predDir) predDeg = 0; predDir = w.outDir; modelDeg = 0; edgeThisRun = false; }
    if (w.outDir) { float m = modelDps() * dt / 1000.f; modelDeg += m; predDeg += m * kSpeed; }
    int dir = w.outDir ? w.outDir : (w.lastDir && now - w.stopT < c.coastMs ? w.lastDir : 0);
    int bit = c.swBit[SW_INDEX];
    // an edge with the motor off is the coast in the last driven direction (the worm cannot be back-driven), however long
    int edir = w.outDir ? w.outDir : w.lastDir;
    if (edir && (rose(SW_INDEX) || fell(SW_INDEX))) {
      dir = edir;
      uint32_t rateT0 = idx.rateFromT;
      idx.onEdge(dir, rose(SW_INDEX), sw.edgeAux(bit), sw.edgeTime(bit));
      sw.shiftAux(idx.lastSnap);                              // edges recorded before the snap move with the estimate
      // a fresh edge-to-edge rate inside this run: learn how the real speed compares with the model
      // (only steady intervals: past the soft start and the shaft's own lag behind it)
      if (idx.rateFromT != rateT0 && w.outDir == dir && (int32_t)(idx.rateFromT - (w.startT + 400)) >= 0 && modelDeg > 5.f) {
        float kf = fabsf(idx.last - idx.prevLast) / modelDeg; kf = fminf(fmaxf(kf, 0.8f), 1.4f); kSpeed += (kf - kSpeed) * 0.5f; }
      predDeg = 0; modelDeg = 0; edgeThisRun = w.outDir != 0;
      idxEdgeT = now; idxDir = dir; idxDuty = (int)w.outDuty;
      if (zeroPending) { zeroPending = false; if (dir == c.cockDir) { cockPhase = zeroVal + (idx.deg - zeroLow) * c.cockDir; lastDeg = idx.deg; } }   // settles the re-zero
      return;
    }
    if (!dir) return;
    // the larger of the measured edge rate and the nominal speed at this duty: the estimate runs ahead, a stop based
    // on it comes early, never late
    float nominal = c.n0Rpm * 6.f * (w.outDuty > 0 ? w.outDuty : 128) / 255.f;
    bool thisRun = idx.rate > 0 && idx.rateDir == dir && (int32_t)(idx.rateFromT - w.startT) >= 0;   // both edges in this run
    float rate = thisRun ? fmaxf(idx.rate, nominal) : nominal;
    if (!w.outDir) rate *= 0.5f;                              // coasting
    idx.advance(dir, rate, dt);
    if (!w.outDir) return;
    // the cam has failed (or the shaft is past an edge it did not report) once the motor model says the shaft has
    // turned 1.5 x the gap to the next edge since the last one (or since the start of the run). The model follows the
    // duty, the battery and the load (current), so a winding tow held at its limit predicts almost no travel
    // (+20 deg before the first edge of a run: the shaft lags the soft start)
    if (predDeg > 1.5f * idx.roomAhead(dir) + 5.f + (edgeThisRun ? 0.f : 20.f)) idxOverdue = true;
    // stall: driving past the soft start, the current says the motor can hardly turn (model under 10 % of no-load speed)
    float noLoad = c.n0Rpm * 6.f * w.outDuty / 255.f;
    if (w.outDuty > 0.15f * 255.f && now - w.startT > w.c.rampMs && modelDps() < 0.1f * noLoad) { if (!stallT) stallT = now; else if (now - stallT >= 300) { stallT = 0; stallSeen = true; } }
    else stallT = 0;
  }
  // speed the motor should make now (deg/s): rpm ~ n0 x (duty x V / 12.6 - load), the load from the current above free
  float modelDps() const {
    float v = isnan(vbatF) ? 12.4f : vbatF;
    float load = fminf(fmaxf((w.amps - c.freeA) / (c.stallA - c.freeA), 0.f), 0.95f);
    float f = w.outDuty / 255.f * v / 12.6f - load;
    return f > 0 ? c.n0Rpm * 6.f * f : 0.f;
  }
  void readSensors(uint32_t dt) {
    sw.update(io.switches ? io.switches() : 0, now, idx.deg);
    indexTick(dt);
    float isv = io.wiperIsVolts ? io.wiperIsVolts() : 0;
    w.tick(now, dt, isv, NAN, io.wiper, startOk());          // ramp, gap, current latches (no shaft rate: stall from the cam)
    amps = w.amps;
    float al = (float)dt / c.tensionAvgMs; if (al > 1) al = 1;
    ampsAvg = w.running() ? ampsAvg + (w.amps - ampsAvg) * al : 0;
    vbat = io.vbat && c.vbatWired ? io.vbat() : NAN;
    // tension estimate (D51.md section 8): only while winding (backward), the first 80 ms ignored (inrush)
    bool winding = w.outDir == c.reelDir && now - w.startT > c.tensionIgnoreMs;
    float tc = winding ? (w.amps - c.freeA) * kNow() + c.tensOffsetN : 0; if (tc < 0) tc = 0;
    if (winding && !windPrev) tCur = tc;                      // the first measured sample replaces a held estimate
    windPrev = winding;
    tCur = winding ? tCur + (tc - tCur) * al : ((state == S_HOLD || state == S_TOW) ? tCur : 0);   // the worm keeps a held line loaded
    tRaw = winding ? tc : 0;
    if (winding && tc < pullMinN) pullMinN = tc;
    if (winding && windPrev2) { float r = (tc - tRawPrev) * 1000.f / (dt > 0 ? dt : 5); tRate += (r - tRate) * 0.3f; } else tRate = 0;
    tRawPrev = tc; windPrev2 = winding;
    tensionN = tCur;
  }
  // wiper motion -> trains. FORWARD turns the big gear (sprag #1; the backstop only lets it turn forward); BACKWARD
  // winds the rotor (pin out: line in at the pack radius). A snap against the drive corrects the train just driven.
  void trackWiper() {
    float dd = idx.deg - lastDeg; lastDeg = idx.deg;
    if (dd == 0) return;
    int drv = w.outDir ? w.outDir : w.lastDir;
    if (drv == c.cockDir) cockPhase += dd;
    else if (drv == c.reelDir && lineKnown) {
      lineM += dd / 360.f * c.rotorRatio * 2.f * (float)M_PI * rPack() / 1000.f;   // dd < 0 while winding
      if (lineM < 0) lineM = 0;
    }
  }

  // ================================================================== watchdogs (every tick)
  void watch() {
    if (state == S_FAULT) return;
    if (w.overcurrent) { char b[48]; snprintf(b, sizeof b, "wiper over %.1f A", w.c.tripA); w.clearLatches(); raise(F_OVERCURRENT, b); return; }
    if (w.stalled || stallSeen) { w.clearLatches(); stallSeen = false; onStall(); return; }
    if (state == S_TOW && w.running() && now - w.startT > c.tripBlankMs + (uint32_t)c.tensionAvgMs && ampsAvg > c.towTripA) {
      char b[48]; snprintf(b, sizeof b, "wiper over %.1f A (200 ms average)", c.towTripA); raise(F_OVERCURRENT, b); return;
    }
    if (idxOverdue) {
      idxOverdue = false; idxEdgeT = now;
      // a shaft that really stopped draws close to the stall current for the duty (and the trips usually see it first);
      // a missing edge at a normal current is the cam or its contact
      if (w.running() && w.amps > 0.7f * c.stallA * w.outDuty / 255.f) { onStall(); return; }
      raise(F_ANGLE_SENSOR, "SW_INDEX edge overdue (index cam or contact)"); return;
    }
    if (w.running() && chat(SW_INDEX)) { if (!idxChatT) idxChatT = now; else if (now - idxChatT > 2000) { raise(F_ANGLE_SENSOR, "SW_INDEX contact chattering"); return; } }
    else idxChatT = 0;
    if (!isnan(vbat)) vbatF = isnan(vbatF) ? vbat : vbatF + (vbat - vbatF) * 0.2f;   // one noisy ADC sample neither trips nor resets
    if (!isnan(vbat) && w.running() && vbatF < c.vbatLow) {
      if (!lowRun) { lowRun = true; lowT = now; } else if (now - lowT >= c.vbatLowMs) { raise(F_BROWNOUT, "battery sagged under load"); return; }
    } else lowRun = false;
    if (tokenLive && now - tokenT > c.armMs) { tokenLive = false; tokenExpired = true; }
    // SW_HOME closing while the count says drawn and no fire runs: the spring cannot let go by itself (worm and
    // backstop), so the contact is lying; trust the count, never cock or fire on it
    if ((phase == PH_COCKING || phase == PH_COCKED) && state != S_FIRE && state != S_COCK && closed(SW_HOME) && !forwardJog()) {
      if (!homeBadT) homeBadT = now; else if (now - homeBadT >= 100) { homeBadT = 0; raise(F_SWITCH_DISAGREE, "SW_HOME closed while cocked"); return; }
    } else homeBadT = 0;
    // optional host watchdog: no line from the Jetson for host_timeout_s while the motor runs = stop (0 = off)
    if (c.hostTimeoutS > 0 && w.running() && now - hostT > (uint32_t)(c.hostTimeoutS * 1000)) { cmdStop(false); evAborted("HOST", "host silent"); hostT = now; }
  }
  bool forwardJog() const { return state == S_JOG && jogDir == c.cockDir; }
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
    return nullptr;
  }
  void startWiper(int dir, int duty, float trip) { w.c.tripA = trip; w.want(dir, duty); markMoving(); }
  // the count is re-zeroed on a SW_HOME edge: the cock phase there is known exactly (the first tooth, or the release).
  // Where the shaft was at that edge is only known between two index edges, so the count is settled at the next index
  // edge assuming the lowest position the shaft could have had: the count can then only run ahead of the truth (a stop
  // comes early), never behind. Until then it follows the estimate.
  void reZero(float at) {
    float e = sw.edgeAux(c.swBit[SW_HOME]);
    cockPhase = at + (idx.deg - e) * c.cockDir; cockKnown = true;
    bool edgeAfter = idx.haveEdge && (int32_t)(idx.lastRawT - sw.edgeTime(c.swBit[SW_HOME])) > 0;   // an index edge inside the debounce
    zeroVal = at; zeroLow = edgeAfter ? idx.prevLow : idx.lowBound();
    if (edgeAfter) cockPhase = zeroVal + (idx.deg - zeroLow) * c.cockDir; else zeroPending = true;
  }
  // cock (D51.md states 2 and 3): draw the carriage to the cock stop, then the take-up winds the cock slack in.
  // Already drawn: only what is missing (the rest of the draw, the take-up). Already READY: COCKED and READY at once.
  const char* cmdCock() {
    if (const char* e = idleCheck()) return e;
    tokenLive = false; tokenExpired = false;
    if (state == S_HOLD) return "HOLDING";
    if (!fitted(SW_HOME)) return "NO_SENSOR";
    bool home = closed(SW_HOME);
    if (phase == PH_REST) {
      if (!home) return "SWITCH_DISAGREE";                    // at rest the carriage is home
      if (c.requireSeated && !closed(SW_SEATED)) return fitted(SW_SEATED) ? "NOT_SEATED" : "NO_SENSOR";   // no dry fire
      seatedAtCock = closed(SW_SEATED); homeSeen = false; takenUp = false; taut = false; nearRelease = false; tuValid = false;
      opFrom = idx.deg; startWiper(c.cockDir, c.cockDuty, c.cockTripA); state = S_COCK; stT = opT = now; dirty = true;
      return nullptr;
    }
    if (home) return "SWITCH_DISAGREE";                       // drawn by the count but SW_HOME says home: check by eye
    if (phase == PH_COCKING && cockKnown && cockPhase < cockStop() - c.coastDeg) {
      homeSeen = true; takenUp = false; taut = false; tuValid = false;
      opFrom = idx.deg; startWiper(c.cockDir, c.cockDuty, c.cockTripA); state = S_COCK; stT = opT = now; dirty = true;
      return nullptr;
    }
    phase = PH_COCKED;                                        // drawn (or treated as drawn): never forward from here
    if (takenUp) { evCocked(); evReady(); return nullptr; }
    if (nearRelease) {                                        // no backward run this close to the release (pin): no take-up,
      takenUp = true; taut = false; dirty = true; evCocked(); evReady(); return nullptr;   // READY with taut false (NOT_TAUT)
    }
    evCocked(); startTakeUp();
    return nullptr;
  }
  // the take-up winds takeup_m from the end of the cock: a stopped take-up carries on where it was (any backward run
  // since the cock, such as a jog, counts); after a reboot the whole length is wound again (the tension stop ends it early)
  void startTakeUp() {
    if (!tuValid) { tuFrom = idx.deg; tuValid = true; }
    opFrom = tuFrom; taut = false; startWiper(c.reelDir, c.takeupDuty, c.takeupTripA); state = S_TAKEUP; stT = opT = now; rawOverT = now; dirty = true;
  }
  // everything "fire" needs, except the token
  const char* fireCheck() const {
    if (const char* e = idleCheck()) return e;
    if (state == S_HOLD) return "HOLDING";
    if (!fitted(SW_HOME)) return "NO_SENSOR";
    if (phase != PH_COCKED) return "NOT_COCKED";
    if (closed(SW_HOME)) return "SWITCH_DISAGREE";
    if (!takenUp) return "NOT_READY";                         // the cock slack must be wound in first (cock does it)
    if (c.requireTaut && !taut) return "NOT_TAUT";            // the take-up never felt the line: no tether, or slack elsewhere
    if (c.requireSeated && !seatedAtCock) return fitted(SW_SEATED) ? "NOT_SEATED" : "NO_SENSOR";
    return nullptr;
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
    phase = PH_FIRING; opFrom = idx.deg; homeReopenT = 0;
    startWiper(c.cockDir, c.fireDuty, c.cockTripA); state = S_FIRE; stT = opT = now; dirty = true;
    return nullptr;
  }
  // reel, tow and retrieve: the wiper BACKWARD winds the rotor
  //  until "stop" (REEL): reel in at duty, LIMIT (not holding) at max_n, trip trip_a 5 A
  //  until "tension" (TOW, also the command "tow"): slow start, ramp while slack, HOLD at max_n; trip on the 200 ms average
  //  until "seated" (RETRIEVE, also "retrieve"): full duty down to 1.5 m, then the approach duty until SW_SEATED;
  //    DART_STUCK over max_n (default 20 N) or after the time limit
  const char* cmdReel(double duty, double mxn, const char* u, bool haveMax, const JObj& o) {
    if (const char* e = idleCheck()) return e;
    int un = !u || !strcmp(u, "stop") ? 0 : !strcmp(u, "tension") ? 1 : !strcmp(u, "seated") ? 2 : -1;
    if (un < 0) return "BAD_ARG";
    if (drawn() && nearRelease) return "NEAR_RELEASE";       // the pin would be out at the shot
    if (!(duty > 0 && duty <= 1)) return "BAD_ARG";
    if (!haveMax) mxn = un == 2 ? c.approachN : c.limitN;
    if (!(mxn > 0)) return "BAD_ARG";
    if (mxn > c.limitMaxN) return "BAD_ARG";                  // tow cap at the dart (D51.md section 8)
    capped = false;
    if (un != 2) { float cap = towCapN(); if (mxn > cap) { mxn = cap; capped = true; } }   // a close tow never lifts the carriage
    double ms = 0; bool haveS = o.num("max_s", &ms);
    if (haveS && !(ms >= 5 && ms <= 600)) return "BAD_ARG";
    if (un == 2) {
      if (!fitted(SW_SEATED)) return "NO_SENSOR";
      if (phase != PH_REST || !closed(SW_HOME)) return "NOT_AT_REST";   // the dart seats into the carriage at HOME only
      if (closed(SW_SEATED)) { if (state == S_HOLD) state = S_IDLE; evSeated(); return nullptr; }
    }
    // a tow re-sent while holding at (or near) its limit stays in HOLD: re-pulling from the held line ratchets it up
    if (state == S_HOLD && un == 1 && holdTow && tensionN >= 0.95f * (float)mxn) { maxN = (float)mxn; enterHold("already at the limit", true); return nullptr; }
    // stop + tow again on a line that never went slack: each blind start adds a little; after 3 such pulls stay held
    if (un == 1 && atLimitPulls >= 3 && (float)mxn <= limitPullN + 0.5f) { maxN = (float)mxn; enterHold("already at the limit", true); return nullptr; }
    if (un != 1) atLimitPulls = 0;
    pullMinN = 1e9f; maxN = (float)mxn; rawOverT = now;
    int d = (int)lround(duty * 255); if (d < c.reelMinDuty) d = c.reelMinDuty;
    if (un == 2) {                                            // retrieve: "duty" is the approach duty; the fast part runs at full
      approachDutyCmd = d; reelDutyCmd = c.reelDuty;
      float v = lineMps(approachDutyCmd / 255.f);
      float sec = haveS ? (float)ms : lineKnown ? fmaxf(c.approachMinMs / 1000.f, 10.f + 1.5f * fmaxf(0, lineM - c.seatSlowM) / lineMps(1.f) + 1.5f * fminf(lineM, c.seatSlowM) / v) : c.approachUnknownMs / 1000.f;
      if (sec > 600) sec = 600;
      approachMs = (uint32_t)(sec * 1000);
    } else reelDutyCmd = d;
    towDuty = c.reelMinDuty;
    float trip = un == 1 ? c.hardTripA : un == 2 ? (retrieveFast() ? c.tripA : approachTrip()) : c.tripA;
    startWiper(c.reelDir, un == 1 ? c.reelMinDuty : un == 2 ? (retrieveFast() ? reelDutyCmd : approachDutyCmd) : reelDutyCmd, trip);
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
    if (tRaw > tCur) { tCur = tRaw; tensionN = tCur; }      // hold the higher estimate (raw cut: the average lags)
    if (tow && strcmp(why, "already at the limit")) {         // a real pull: did the line ever go slack in it?
      if (pullMinN >= 0.9f * maxN) { atLimitPulls++; limitPullN = maxN; } else atLimitPulls = 0; }
    JOut o(evBuf, sizeof evBuf); evBegin(o, "LIMIT"); o.num("tension_n", tensionN, 1); o.num("max_n", maxN, 1); o.str("why", why);
    if (capped) o.boolean("capped", true);
    o.boolean("holding", tow); evEnd(o);
    holdTow = tow; state = tow ? S_HOLD : S_IDLE; stT = now;
    dirty = true;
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
    if (dd == c.cockDir) {                                    // forward turns the big gear: never toward the release by jog
      if (phase == PH_COCKED || phase == PH_FIRING || (phase == PH_COCKING && !cockKnown)) return "WOULD_FIRE";
      if (phase == PH_COCKING && cockPhase >= cockStop() - c.releaseWinDeg) return "WOULD_FIRE";
      if (!fitted(SW_HOME)) return "NO_SENSOR";
      if (phase == PH_REST) {
        if (!closed(SW_HOME)) return "SWITCH_DISAGREE";
        if (c.requireSeated && !closed(SW_SEATED)) return fitted(SW_SEATED) ? "NOT_SEATED" : "NO_SENSOR";   // a draw needs the dart
        seatedAtCock = closed(SW_SEATED); homeSeen = false; opFrom = idx.deg;
      }
      if (phase == PH_COCKING && closed(SW_HOME)) return "SWITCH_DISAGREE";
      takenUp = false; taut = false;
      startWiper(dd, c.jogDuty, c.cockTripA);
    } else {
      if (drawn() && nearRelease) return "NEAR_RELEASE";     // the pin would be out at the shot
      startWiper(dd, c.jogDuty, c.jogTripA);                  // backward: the rotor winds (line in)
    }
    jogDir = dd; jogUntil = now + (uint32_t)ms; state = S_JOG; stT = now;
    return nullptr;
  }
  const char* cmdCal(const char* what, const JObj& o) {
    if (!what) return "BAD_ARG";
    if (!strcmp(what, "current")) {
      if (w.running()) return "BUSY";
      float off = w.c.offsetA + w.amps; if (off < 0 || off > 5) return "OUT_OF_RANGE";   // same range as set offset_a
      w.c.offsetA = off; w.amps = 0; return nullptr;
    }
    if (!strcmp(what, "free")) {                              // free current from a slack reel-in in progress
      if (!w.running() || now - w.startT < 800) return "NOT_RUNNING";
      if (w.outDir != c.reelDir || state == S_TOW || state == S_TAKEUP) return "BUSY";
      if (w.amps > 10) return "OUT_OF_RANGE";
      c.freeA = w.amps; return nullptr;
    }
    if (!strcmp(what, "factory")) {                           // bench settings back to the params defaults; tension not calibrated
      if (moving() || state == S_HOLD) return "BUSY";
      Cfg d0; c.kNperA = d0.kNperA; c.tensOffsetN = d0.tensOffsetN; c.freeA = d0.freeA; c.limitN = d0.limitN; c.tripA = d0.tripA;
      c.cockTripA = d0.cockTripA; c.towTripA = d0.towTripA; c.vbatLow = d0.vbatLow; c.cockStopDeg = d0.cockStopDeg; c.takeupN = d0.takeupN; c.takeupM = d0.takeupM;
      WiperCfg w0; w.c.ampsPerVolt = w0.ampsPerVolt; w.c.offsetA = w0.offsetA; tensionCal = false; return nullptr;
    }
    if (!strcmp(what, "rest")) {                              // the operator saw the launcher empty with the carriage home
      if (moving() || state == S_HOLD) return "BUSY";
      bool force = false; o.boolean("force", &force);         // force: SW_HOME known broken, checked by eye
      if (fitted(SW_HOME) && !closed(SW_HOME) && !force) return "SWITCH_DISAGREE";
      phase = PH_REST; cockPhase = 0; cockKnown = false; takenUp = false; taut = false; seatedAtCock = false; nearRelease = false; dirty = true;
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
    out[n++] = {"cock_stop_deg", &c.cockStopDeg, 300, c.releaseDeg - c.minReleaseMarginDeg};
    out[n++] = {"takeup_n", &c.takeupN, 0.5f, 15};
    out[n++] = {"takeup_m", &c.takeupM, 0.05f, 1.0f};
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
      // the current and tension constants, the trips and the cock stop never change under a running motor or a held tow
      static const char* const live[] = {"k_n_per_a", "tension_offset_n", "free_a", "amps_per_volt", "offset_a", "trip_a", "cock_trip_a",
                                         "tow_trip_a", "cock_stop_deg", "takeup_n", "takeup_m"};
      for (const char* l : live) if (!strcmp(k, l) && (moving() || state == S_HOLD)) return "BUSY";
      *ks[i].f = (float)v;
      if (!strcmp(k, "line_m")) { lineKnown = true; dirty = true; }
      if (!strcmp(k, "k_n_per_a") || !strcmp(k, "tension_offset_n")) tensionCal = true;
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
    double a = 0, b = 0, m = 0; const char* s = nullptr;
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
      bool hm = o.num("max_n", &m);
      err = cmdReel(a, m, u, hm, o);
    }
    else if (!strcmp(cmd, "jog")) {
      if (!o.num("ms", &b)) b = 300;
      if (o.str("motor", &s) && strcmp(s, "wiper")) err = "BAD_ARG";   // D51 has only the wiper
      else err = o.num("dir", &a) ? cmdJog(a, b) : "BAD_ARG";
    }
    else if (!strcmp(cmd, "cal") && bootPending) err = "BOOTING";   // resolveBoot() would undo it
    else if (!strcmp(cmd, "set") && bootPending) err = "BOOTING";
    else if (!strcmp(cmd, "cal")) { err = o.str("what", &s) ? cmdCal(s, o) : "BAD_ARG"; if (!err) tunDirty = true; }
    else if (!strcmp(cmd, "set")) { bool bv; if (o.str("key", &s) && (o.num("val", &a) || (o.boolean("val", &bv) && ((a = bv ? 1 : 0), true)))) err = cmdSet(s, a); else err = "BAD_ARG"; if (!err) tunDirty = true; }
    else if (!strcmp(cmd, "get")) {
      if (!o.str("key", &s)) err = "BAD_ARG";
      else if (!getKey(s, r)) err = "BAD_KEY";
    }
    else err = "UNKNOWN_CMD";
    r.boolean("ok", err == nullptr);
    if (err) r.str("err", err);
    if (tokOut) { r.integer("token", (long)tok); r.integer("valid_ms", (long)c.armMs); }
    if (!err && !strcmp(cmd, "ping")) { r.str("fw", GB_FW_VERSION); r.integer("t", (long)now); }
    if (extra) statusFields(r);
    r.close();
    if (r.bad) {                                     // too long (a very long string id): id, ok and err only
      JOut q(rep, cap); q.open();
      if (id && id->t == J_STR) { char t[24]; strncpy(t, id->s, 23); t[23] = 0; q.str("id", t); }
      else if (id && id->t == J_NUM) q.num("id", id->n, 0); else q.null("id");
      q.boolean("ok", err == nullptr); if (err) q.str("err", err); else if (tokOut) { q.integer("token", (long)tok); }
      if (extra && !err) statusFields(q, false);     // status without the fault text first
      q.close();
      if (q.bad && extra) { JOut z(rep, cap); z.open();
        if (id && id->t == J_STR) { char t[24]; strncpy(t, id->s, 23); t[23] = 0; z.str("id", t); }
        else if (id && id->t == J_NUM) z.num("id", id->n, 0); else z.null("id");
        z.boolean("ok", true); z.close(); q.bad = z.bad; }
      if (q.bad) snprintf(rep, cap, "{\"id\":null,\"ok\":false,\"err\":\"REPLY_OVERFLOW\"}");
    }
  }
  bool getKey(const char* k, JOut& r) {
    if (!strcmp(k, "fw")) { r.str("val", GB_FW_VERSION); return true; }
    if (!strcmp(k, "params")) {
#ifdef P_VERSION
      r.str("val", P_VERSION);
#else
      r.str("val", "none");
#endif
      return true;
    }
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
    r.str("phase", PHASE_NAME[phase]); r.boolean("ready", ready()); r.boolean("cock_known", cockKnown); r.boolean("taut", taut); r.boolean("near_release", nearRelease);
    r.boolean("seated", seatedAtCock || closed(SW_SEATED)); r.integer("edges", (long)(idx.edges > 99999 ? 99999 : idx.edges));
    r.num("peak_a", w.peakA, 1); r.boolean("tension_cal", tensionCal); r.str("fw", GB_FW_VERSION);
    r.integer("ev_drops", (long)(evDrops > 99999 ? 99999 : evDrops));   // events lost (host not reading)
    if (fault && full) { char wy[33]; strncpy(wy, faultWhy, 32); wy[32] = 0; r.str("why", wy); }
  }
  void cmdStop(bool estop) {
    (void)estop;                                       // D51: estop is stop (there is no drum to park)
    w.halt(now, io.wiper); tokenLive = false;
    int was = state;
    if (state != S_FAULT) {
      if (was != S_IDLE) evAborted(STATE_NAME[was], estop ? "estop" : "stop");
      settlePhase();
      state = S_IDLE;
    }
    dirty = true;
  }
  const char* cmdClear() {
    if (state != S_FAULT) return nullptr;
    if (fault == F_ANGLE_SENSOR && chat(SW_INDEX)) return "STILL_PRESENT";
    if (fault == F_BROWNOUT && !isnan(vbat) && vbat < c.vbatLow) return "STILL_PRESENT";
    if (fault == F_SWITCH_DISAGREE && (phase == PH_COCKING || phase == PH_COCKED) && closed(SW_HOME)) return "STILL_PRESENT";   // cal rest after checking by eye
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
    if (cockKnown) o.num("cock_deg", cockPhase, d1); else nul("cock_deg");
    o.num("wiper_deg", idx.deg, d1);
    o.num("rpm", w.outDir ? w.outDir * (idx.rate > 0 && idx.rateDir == w.outDir && (int32_t)(idx.rateFromT - w.startT) >= 0 ? idx.rpm() : c.n0Rpm * w.outDuty / 255.f) : 0, d1);
    o.num("amps", amps, d1);
    if (lineKnown) o.num("line_m", lineM, d2); else nul("line_m");
    bool tens = state == S_TOW || state == S_HOLD || state == S_REEL || state == S_RETRIEVE || state == S_TAKEUP || (state == S_JOG && jogDir == c.reelDir);
    if (tens) o.num("tension_n", tensionN, d1); else nul("tension_n");
    o.obj("sw");                                     // closed contacts only (absent = open), short keys: PROTOCOL.md
    for (int i = 0; i < SW_COUNT; i++) if (closed(i)) o.integer(SW_TEL[i], 1);
    o.close();
    if (fault) o.str("fault", FAULT_NAME[fault]); else nul("fault");
    if (isnan(vbat)) nul("vbat"); else o.num("vbat", vbat, 1);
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
    watch();
    switch (state) {
      case S_COCK: tickCock(); break;
      case S_TAKEUP: tickTakeUp(); break;
      case S_FIRE: tickFire(); break;
      case S_REEL: case S_TOW: case S_RETRIEVE: tickReel(); break;
      case S_JOG: tickJog(); break;
      default: break;
    }
    // guard: in a resting state the motor never runs (a missed halt anywhere is caught here within one tick)
    if ((state == S_IDLE || state == S_HOLD || state == S_FAULT) && (w.wantDir || w.running())) w.halt(now, io.wiper);
    // keep the multi-turn count small (float precision): whole multiples of 60 deg, the lattice is unchanged
    if (!w.running() && fabsf(idx.deg) > 360000.f) {
      float k = truncf(idx.deg / 360000.f) * 360000.f; idx.deg -= k; idx.last -= k; idx.runMin -= k; idx.prevLow -= k; lastDeg -= k;
      if (zeroPending) zeroLow -= k;
    }
    // persistence: once the motor has been still for 300 ms, write the final positions (moving = 0)
    bool still = !w.running() && (state == S_IDLE || state == S_HOLD || state == S_FAULT);
    if (!still) quietT = now;
    if (still && now - quietT >= 300 && (movingBits || dirty)) { movingBits = 0; dirty = false; persist(0); }
    if (still && tunDirty) { tunDirty = false; Tun tn = tunNow();   // write only what changed (flash wear)
      if (memcmp(&tn, &lastTun, sizeof tn) != 0) { lastTun = tn; if (io.saveTun) io.saveTun(tn); } }
  }

  // at the SW_HOME edge of a draw (cock or forward jog): the carriage takes the dart back with it, so SW_SEATED opens
  // together with SW_HOME. Open well before it: the dart was taken out around the command (the start check reads the
  // debounced contact): not seated, no fire
  void seatLeadCheck() {
    if (seatedAtCock && fitted(SW_SEATED) && !closed(SW_SEATED) &&
        sinceEdge(SW_SEATED, c.cockDir) - sinceEdge(SW_HOME, c.cockDir) > c.seatLeadDeg) { seatedAtCock = false; dirty = true; }
  }
  void tickCock() {
    if (!homeSeen) {                                  // from rest: until SW_HOME opens (the first tooth takes the rack)
      // the SW_HOME edge sets the count (re-zero): a chattering contact could set it anywhere
      if (chat(SW_HOME)) { raise(F_SWITCH_DISAGREE, "SW_HOME contact chattering"); return; }
      if (fell(SW_HOME)) {
        float at = cockPhase - sinceEdge(SW_HOME, c.cockDir);
        seatLeadCheck();
        if (cockKnown && fabsf(at - c.homeOpenDeg) > c.homeWinDeg) { raise(F_SWITCH_DISAGREE, "SW_HOME opened at the wrong angle"); return; }
        reZero(c.homeOpenDeg); homeSeen = true; phase = PH_COCKING; dirty = true;
      } else {
        float trav = (idx.deg - opFrom) * c.cockDir;
        // gap position known: SW_HOME must open within the first-tooth window; unknown: within the whole gap
        bool late = cockKnown ? cockPhase > c.homeOpenDeg + c.homeWinDeg + c.notDrawnExtraDeg
                              : trav > c.cycleDeg - c.releaseDeg + c.homeOpenDeg + c.homeWinDeg + c.notDrawnExtraDeg;
        if (late) { raise(F_BAD_STATE, "carriage not drawn (SW_HOME still closed): rack not engaged"); return; }
      }
    } else if (closed(SW_HOME) && cockPhase < c.releaseDeg - c.releaseWinDeg - c.idxSlackDeg) {
      raise(F_BAD_STATE, "carriage slipped home while cocking"); return;
    }
    if (homeSeen && cockPhase >= cockStop() - c.coastDeg) {
      w.halt(now, io.wiper);
      if (closed(SW_HOME)) { raise(F_BAD_STATE, "SW_HOME closed at the end of cocking"); return; }
      phase = PH_COCKED; evCocked(); tuFrom = idx.deg; tuValid = true; startTakeUp(); return;
    }
    w.want(c.cockDir, homeSeen && cockPhase >= cockStop() - c.cockSlowDeg ? c.cockSlowDuty : c.cockDuty);
    if (now - opT > c.cockMaxMs) raise(F_BAD_STATE, "cocking took too long");
  }
  // D51.md state 3: the main stop is the wound length (the index count and the spool radius: the full spool while the
  // dart is seated); the tension estimate reaching takeup_n stops it early (taut)
  void tickTakeUp() {
    float r = seatedAtCock || closed(SW_SEATED) ? c.spoolRFull : rPack();
    float woundM = (idx.deg - opFrom) * c.reelDir / 360.f * c.rotorRatio * 2.f * (float)M_PI * r / 1000.f;
    bool sampled = now - w.startT > c.tensionIgnoreMs && now - stT > c.tensionIgnoreMs;
    if (tRaw < c.takeupN) rawOverT = now;
    if (sampled && (tCur >= c.takeupN || now - rawOverT >= c.rawHoldMs)) { taut = true; }
    if (taut || woundM >= c.takeupM) {
      w.halt(now, io.wiper); takenUp = true; state = S_IDLE; stT = now; evReady(taut ? "tension" : "length", woundM); dirty = true; return;
    }
    w.want(c.reelDir, c.takeupDuty);
    if (now - opT > c.takeupMaxMs) raise(F_BAD_STATE, "take-up took too long");
  }
  void tickFire() {
    if (phase == PH_FIRING) {
      if (rose(SW_HOME)) {                            // the relieved tooth let the rack go: carriage home = shot
        float at = cockPhase - sinceEdge(SW_HOME, c.cockDir); bool known = cockKnown;
        releaseT = now; phase = PH_RESETTING; lineKnown = false; takenUp = false; taut = false; seatedAtCock = false; nearRelease = false; tuValid = false;
        reZero(c.releaseDeg);
        JOut o(evBuf, sizeof evBuf); evBegin(o, "FIRED"); if (known) o.num("cock_deg", at, 1); else o.null("cock_deg"); evEnd(o);
        dirty = true;
        if (known && fabsf(at - c.releaseDeg) > c.releaseWinDeg * 2 + c.idxSlackDeg) { raise(F_BAD_STATE, "release at the wrong angle"); return; }
        w.c.tripA = c.tripA; w.want(c.cockDir, c.resetDuty);
        return;
      }
      float trav = (idx.deg - opFrom) * c.cockDir;
      bool late = cockKnown ? cockPhase > c.releaseDeg + c.releaseWinDeg + c.noReleaseExtraDeg + c.idxSlackDeg
                            : trav > c.releaseDeg - c.homeOpenDeg + c.releaseWinDeg + c.noReleaseExtraDeg + c.idxSlackDeg;
      if (late) { raise(F_BAD_STATE, "no release seen (SW_HOME did not close)"); return; }
    } else if (phase == PH_RESETTING) {
      if (!closed(SW_HOME) && now - releaseT >= c.reboundIgnoreMs && w.running()) {   // D45: the rebound is ignored for 0.5 s
        if (!homeReopenT) homeReopenT = now; else if (now - homeReopenT >= 80) { raise(F_BAD_STATE, "SW_HOME opened while resetting"); return; }
      } else homeReopenT = 0;
      if (cockPhase >= c.cycleDeg - c.restEarlyDeg - c.coastDeg) {
        w.halt(now, io.wiper);
        if (fitted(SW_HOME) && !closed(SW_HOME)) {    // the carriage may still be settling after its rebound: wait
          if (now - releaseT < c.reboundIgnoreMs + 1000) return;
          raise(F_BAD_STATE, "reset ended with the carriage off its stop"); return;
        }
        cockPhase -= c.cycleDeg; phase = PH_REST; state = S_IDLE; stT = now;
        JOut o(evBuf, sizeof evBuf); evBegin(o, "RESET"); o.boolean("ok", true); evEnd(o); dirty = true; return;
      }
    }
    if (now - opT > c.fireMaxMs) raise(F_BAD_STATE, "fire cycle took too long");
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
    if (state == S_TOW && phase == PH_REST && fitted(SW_HOME) && !closed(SW_HOME)) { w.halt(now, io.wiper); enterHold("carriage pushed off its stop", true); return; }
    int duty = reelDutyCmd;
    if (state == S_RETRIEVE) {
      bool fast = retrieveFast();
      duty = fast ? reelDutyCmd : approachDutyCmd;
      w.c.tripA = fast ? c.tripA : approachTrip();
    }
    if (state == S_TOW) {                             // start slow, speed up only while the line is still slack
      if (frac > c.towSlackFrac || now - stT < c.tensionIgnoreMs + 60) towDuty = c.reelMinDuty;
      else towDuty = towDuty + c.towRampPerTick > reelDutyCmd ? reelDutyCmd : towDuty + c.towRampPerTick;
      if (duty > towDuty) duty = towDuty;
    }
    if (frac > 1 - c.taperFrac) {                    // the taper may only lower the duty
      int dd = (int)(reelDutyCmd * (1 - frac) / c.taperFrac); if (dd < c.reelMinDuty) dd = c.reelMinDuty;
      if (dd < duty) duty = dd;
    }
    w.want(c.reelDir, duty);
    if (state != S_RETRIEVE && now - opT > c.reelMaxMs) { w.halt(now, io.wiper); evAborted(STATE_NAME[state], "timeout"); state = S_IDLE; stT = now; dirty = true; }
  }
  void tickJog() {
    if (jogDir == c.cockDir) {                        // the forward guard: never past the cock stop by jog
      if (phase == PH_REST && fell(SW_HOME)) {
        float at = cockPhase - sinceEdge(SW_HOME, c.cockDir);
        if (cockKnown && fabsf(at - c.homeOpenDeg) > c.homeWinDeg) { raise(F_SWITCH_DISAGREE, "SW_HOME opened at the wrong angle"); return; }
        seatLeadCheck();
        phase = PH_COCKING; reZero(c.homeOpenDeg); dirty = true;
      }
      if (phase == PH_REST && closed(SW_HOME)) {
        float trav = (idx.deg - opFrom) * c.cockDir;
        bool late = cockKnown ? cockPhase > c.homeOpenDeg + c.homeWinDeg + c.notDrawnExtraDeg
                              : trav > c.cycleDeg - c.releaseDeg + c.homeOpenDeg + c.homeWinDeg + c.notDrawnExtraDeg;
        if (late) { raise(F_BAD_STATE, "carriage not drawn (SW_HOME still closed): rack not engaged"); return; }
      }
      if (phase == PH_COCKING && cockPhase >= cockStop() - c.releaseWinDeg) {
        w.halt(now, io.wiper); state = S_IDLE; stT = now; evAborted("JOG", "would pass the cock stop"); dirty = true; return;
      }
    }
    if (jogDir == c.reelDir && now - w.startT > c.tensionIgnoreMs && fmaxf(tRaw, tCur) >= c.jogMaxN) {
      w.halt(now, io.wiper); state = S_IDLE; stT = now; evAborted("JOG", "tension limit"); dirty = true; return;
    }
    if ((int32_t)(now - jogUntil) >= 0) { w.halt(now, io.wiper); state = S_IDLE; stT = now; dirty = true; }
  }
};

}  // namespace gb
