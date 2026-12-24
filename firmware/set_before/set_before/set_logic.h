// The thinking part of the screw motor: no pins and no clock in here, so the same file runs on the board and on a PC (test/).
// Nothing in this folder is taken from the launcher or the dart, and nothing there uses it.
//
// One motor, one button that somebody HOLDS. The other side sends "hold in" about ten times a second while the button is down.
// The motor runs only while these lines keep coming. After power on, and after every stop that the program made itself, the
// button must be let go once before anything can turn again.
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

namespace setb {

enum Step { OFF = 0, TABLE, IN_, SET, LIFT, WIND, WHEEL };       // OFF after power on. SET: the screw is in, waiting for "letgo"
enum Move { M_NONE = 0, M_RIGHT, M_LEFT, M_IN, M_OUT, M_LIFT, M_WIND };
enum Stop { S_NONE = 0, S_BUTTON, S_SILENT, S_TURNS, S_LIMIT, S_NO_COUNT, S_NO_CURRENT, S_TIME, S_BAD };

static inline const char* stepName(int s) { static const char* n[] = {"OFF", "TABLE", "IN", "SET", "LIFT", "WIND", "WHEEL"}; return n[s]; }
static inline const char* moveName(int m) { static const char* n[] = {"-", "right", "left", "in", "out", "lift", "wind"}; return n[m]; }
static inline const char* stopName(int s) {
  static const char* n[] = {"-", "BUTTON", "SILENT", "TURNS", "LIMIT", "NO_COUNT", "NO_CURRENT", "TIME", "BAD_READING"}; return n[s];
}

struct Settings {                                                // change with "set name value" while the motor stands. Forgotten at power off, on purpose
  float limitA = 0.19f;                                          // GUESSED: about 0.13 N m. Evening D measures it
  float turns = 14.f;                                            // how far the screw goes in
  float minTurns = 10.f;                                         // under this (8 cm at 8 mm a turn) "letgo" is refused
  float windTurns = 60.f;                                        // 4 m of line on the drum
  float wheelA = 0.10f;                                          // GUESSED: about 0.05 N m, for a small wheel. The turn contact may be missing there
  float shuntOhm = 0.80f;                                        // the long thin wire: 3.76 m of 28 AWG
};

struct Fixed {                                                   // not to be set from outside
  float limitMaxA = 0.24f;                                       // the motor stands still at about 0.35 A
  uint32_t silentMs = 300;                                       // no "hold" for this long: stop
  uint32_t wheelRampMs = 1000;                                   // a wheel starts slowly, else it digs at once
  uint32_t rampMs = 300, blankMs = 450;                          // softly on; the current is not judged while the motor speeds up
  uint32_t limitMs = 150;                                        // over the limit for this long: stop
  uint32_t noCountMs = 2000;                                     // half a turn takes 0.45 s free and about 0.9 s at the limit
  uint32_t countGapMs = 250;                                     // two counts cannot come closer than this: a shaking contact
  float noCurrentA = 0.010f;                                     // a turning motor takes about 0.033 A. Less: a wire is off
  uint32_t maxMs = 45000, windMaxMs = 150000;                    // the longest time for one press
};

struct Logic {
  Settings set;
  Fixed fix;
  Step step = OFF;
  Move move = M_NONE;                                            // what the motor does now
  Stop why = S_NONE;                                             // why it stopped last
  bool counter = true;                                           // false after the word "nocount": table without a turn contact
  bool needRelease = true;                                       // the button must be up once
  uint32_t lastHold = 0, t0 = 0, lastCount = 0, overSince = 0, underSince = 0;
  bool heard = false, over = false, under = false, wasClosed = true, lowOnce = false, counted = false;
  int half = 0;                                                  // half turns: + is the direction "in" (right)
  int windHalf = 0;
  float amps = 0.f, peakA = 0.f;
  char msg[120] = "";

  float turnsNow() const { return (step == WIND ? windHalf : half) * 0.5f; }
  float limit() const { return step == WHEEL ? set.wheelA : set.limitA; }
  static int dirOf(Move m) { return (m == M_RIGHT || m == M_IN) ? 1 : (m == M_NONE ? 0 : -1); }
  int dir() const { return dirOf(move); }

  // 0 to 1: how much of the voltage the motor gets
  float duty(uint32_t now) const {
    if (move == M_NONE) return 0.f;
    float d = 0.25f + 0.75f * (float)(now - t0) / (step == WHEEL ? fix.wheelRampMs : fix.rampMs);
    return d > 1.f ? 1.f : d;
  }

  void halt(Stop s) {
    if (move != M_NONE) {
      why = s;
      snprintf(msg, sizeof msg, "stopped: %s after %.1f turns, peak %.0f mA", stopName(s), (double)turnsNow(), (double)(peakA * 1000));
    }
    move = M_NONE;
    over = under = false;
    if (s != S_BUTTON) needRelease = true;                       // the program stopped it: the same press may not start it again
  }

  const char* refuse(Move m) const {
    if (step == OFF) return "say ready, table or wheel";
    if (m == M_RIGHT || m == M_LEFT) return (step == TABLE || step == WHEEL) ? nullptr : "only in table or wheel";
    if (m == M_IN) return step == IN_ ? nullptr : "not now";
    if (m == M_OUT) return (step == IN_ || step == SET) ? nullptr : "not now";
    if (m == M_LIFT) return step == LIFT ? nullptr : "say letgo first";
    if (m == M_WIND) return step == WIND ? nullptr : "lift first";
    return "not now";
  }

  // "hold ..." arrived. nullptr = fine
  const char* hold(Move m, uint32_t now) {
    if (move != M_NONE && m != move) { halt(S_BAD); lastHold = now; heard = true; return "another button: let go"; }
    if (move == M_NONE && (!heard || now - lastHold > fix.silentMs)) needRelease = false;      // it was quiet: the button was up
    lastHold = now; heard = true;
    if (move != M_NONE) return nullptr;
    if (needRelease) return "let go of the button once";
    if (const char* r = refuse(m)) { needRelease = true; return r; }
    move = m; t0 = now; lastCount = now; peakA = 0.f; why = S_NONE; over = under = false; counted = false;
    if (m == M_OUT) step = IN_;                                  // out again: back to the start of the work
    msg[0] = 0;
    return nullptr;
  }

  void release(uint32_t now) { (void)now; halt(S_BUTTON); needRelease = false; }

  const char* word(const char* w) {                              // ready, table, nocount, wheel, letgo, letgo anyway, off
    if (move != M_NONE) { halt(S_BAD); return "stopped: a word came while the motor ran"; }
    needRelease = true;                                          // a word never starts anything, and the next press must be a new one
    if (!strcmp(w, "off")) { step = OFF; return nullptr; }
    if (!strcmp(w, "ready")) { step = IN_; half = windHalf = 0; why = S_NONE; return nullptr; }
    if (!strcmp(w, "nocount")) {
      // without counting, only the limit notices a blocked motor. So it must lie under everything the chip can cut at (0.16 V)
      if (set.limitA * set.shuntOhm > 0.155f) return "the limit is too high for that: set limit lower";
      step = TABLE; counter = false; half = windHalf = 0; why = S_NONE; return nullptr;
    }
    if (!strcmp(w, "table")) { step = TABLE; counter = true; half = windHalf = 0; why = S_NONE; return nullptr; }
    if (!strcmp(w, "wheel")) { step = WHEEL; half = windHalf = 0; why = S_NONE; return nullptr; }
    if (!strcmp(w, "letgo") || !strcmp(w, "letgo anyway")) {
      if (step != SET && step != IN_) return "nothing to let go";
      if (half <= 0) return "the screw is not in";
      if (half * 0.5f < set.minTurns && strcmp(w, "letgo anyway")) return "not deep enough: screw it out, or say letgo anyway";
      step = LIFT; return nullptr;
    }
    return "unknown word";
  }

  const char* setting(const char* k, float v) {
    if (move != M_NONE) { halt(S_BAD); return "stopped: no settings while it runs"; }
    needRelease = true;
    if (!isfinite(v)) return "not a number";
    struct { const char* k; float* p; float lo, hi; } q[] = {
      {"limit", &set.limitA, 0.05f, fix.limitMaxA}, {"wheel", &set.wheelA, 0.05f, 0.15f}, {"turns", &set.turns, 1.f, 40.f}, {"min", &set.minTurns, 0.f, 40.f},
      {"wind", &set.windTurns, 1.f, 100.f}, {"ohm", &set.shuntOhm, 0.40f, 1.20f}};
    for (auto& e : q) if (!strcmp(k, e.k)) { if (v < e.lo || v > e.hi) return "out of range"; if (step == TABLE && !counter) step = OFF; *e.p = v; return nullptr; }
    return "unknown setting";
  }

  // every millisecond. volts = at the thin wire (upper value, see Upper), closed = the turn contact touches
  void tick(uint32_t now, float volts, bool closed) {
    // counting: on closing, seen twice, not sooner than countGapMs. It counts also while the motor runs out
    bool c = closed && lowOnce; lowOnce = closed;
    if (c && !wasClosed && move != M_NONE && (!counted || now - lastCount >= fix.countGapMs)) {
      lastCount = now; counted = true;
      if (step == WIND) windHalf++; else half += dir();
    }
    if (c || !closed) wasClosed = c;

    bool bad = !isfinite(volts) || volts < -0.05f || volts > 0.60f;                          // 0.5 V is the most the chip may see there
    amps = bad ? 0.f : volts / set.shuntOhm;
    if (move == M_NONE) return;

    if (now - lastHold > fix.silentMs) { halt(S_SILENT); needRelease = false; return; }      // the pause was the release
    if (bad) { halt(S_BAD); return; }
    uint32_t run = now - t0;
    if (run >= fix.blankMs) {
      if (amps > peakA) peakA = amps;
      bool o = amps >= limit(), u = amps < fix.noCurrentA;
      if (o && !over) overSince = now;
      if (u && !under) underSince = now;
      over = o; under = u;
      if (o && now - overSince >= fix.limitMs) { Move m = move; halt(S_LIMIT); after(m); return; }
      if (u && now - underSince >= fix.limitMs) { halt(S_NO_CURRENT); return; }
    }
    // a wheel needs no contact: its limit lies under everything the chip lets through (0.20 A), so a blocked wheel always meets the limit
    if (step != WHEEL && !(step == TABLE && !counter) && now - lastCount >= fix.noCountMs) { halt(S_NO_COUNT); return; }
    if (run >= (move == M_WIND ? fix.windMaxMs : fix.maxMs)) { halt(S_TIME); return; }

    bool there = (move == M_IN && half * 0.5f >= set.turns) || (move == M_OUT && half <= 0) || (move == M_LIFT && half <= -1) ||
                 (move == M_WIND && windHalf * 0.5f >= set.windTurns);
    if (there) { Move m = move; halt(S_TURNS); after(m); }
  }

  void after(Move m) {                                           // a step came to its own end
    if (m == M_IN) step = SET;
    if (m == M_LIFT) {
      // the limit counts as "up" only when it is nearly up. Stuck halfway: stay in LIFT
      if (why == S_TURNS || half <= 2) { step = WIND; windHalf = 0; }
    }
  }

  // one line of text from the other side, without its end. The answer goes to out
  void line(const char* s, uint32_t now, char* out, size_t n) {
    static const Move ms[] = {M_RIGHT, M_LEFT, M_IN, M_OUT, M_LIFT, M_WIND};
    const char* r = "unknown";
    if (!strncmp(s, "hold ", 5)) {
      r = "unknown button";
      bool hit = false;
      for (Move m : ms) if (!strcmp(s + 5, moveName(m))) { r = hold(m, now); hit = true; break; }
      if (!hit) halt(S_BAD);
      if (!r) { out[0] = 0; return; }                            // no answer ten times a second
    } else if (!strcmp(s, "stop")) { release(now); r = nullptr; }
    else if (!strcmp(s, "status")) { status(out, n, now); return; }
    else if (!strncmp(s, "set ", 4)) {
      char k[12]; float v; char rest;
      r = sscanf(s + 4, "%11s %f %c", k, &v, &rest) == 2 ? setting(k, v) : "write: set limit 0.19";
      if (move != M_NONE) halt(S_BAD);
    } else {
      r = word(s);
    }
    if (r) snprintf(out, n, "NO %s", r); else snprintf(out, n, "OK %s", s);
  }

  void status(char* b, size_t n, uint32_t now) const {
    (void)now;
    snprintf(b, n, "S step=%s run=%s turns=%.1f mA=%.0f peak=%.0f limit=%.0f stop=%s release=%d", stepName(step), moveName(move),
             (double)turnsNow(), (double)(amps * 1000), (double)(peakA * 1000), (double)(limit() * 1000), stopName(why), needRelease ? 1 : 0);
  }
};

// The driver chip cuts the current itself at 0.2 V and then switches on and off 50,000 times a second. In the off part the thin wire
// carries nothing, so a plain mean would read too low just when it matters. This keeps the last 64 readings and gives one near the top.
struct Upper {
  float v[64] = {0}; int i = 0;
  void add(float x) { v[i] = x; i = (i + 1) & 63; }
  float get() const {
    float a[64]; memcpy(a, v, sizeof a);
    for (int k = 0; k < 8; k++) { int m = k; for (int j = k + 1; j < 64; j++) if (a[j] > a[m]) m = j; float t = a[k]; a[k] = a[m]; a[m] = t; }
    return a[7];                                                 // the 8th highest of 64
  }
};

}  // namespace setb
