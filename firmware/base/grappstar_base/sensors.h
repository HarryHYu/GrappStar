// Sensor logic for the D51 base: debounced printed contact switches with chatter detection, and the wiper angle from
// the 6-bump index cam SW_INDEX (D12, D51.md section 7: there is no AS5600 in D51). Plain C++ (no Arduino calls),
// tested on a PC by test/test_base.cpp.
#pragma once
#include <stdint.h>
#include <math.h>

namespace gb {

// ---------------------------------------------------------------------------------------------------------------
// Printed contacts (M3 screw head on an M3 nut) bounce and chatter much more than a microswitch, more so with the
// wiper running. Each bit: the raw level must hold debounceMs before the debounced level follows. A bit whose raw
// level changed more than chatterEdges times inside chatterWinMs is marked chattering until it has been quiet for
// chatterQuietMs.
static const int MAX_SW = 8;

struct Switches {
  uint32_t debounceMs = 15, chatterWinMs = 250, chatterQuietMs = 1000; int chatterEdges = 10;
  uint16_t stable = 0, prev = 0, cand = 0, raw = 0, chatter = 0;
  uint32_t candT[MAX_SW] = {0}, edgeT[MAX_SW][16] = {{0}}, lastEdge[MAX_SW] = {0};
  float candAux[MAX_SW] = {0};      // caller's position value (wiper deg) when the raw level last changed
  uint8_t edgeHead[MAX_SW] = {0}; uint16_t edgeCount[MAX_SW] = {0};
  bool inited = false;

  // aux: a position (the wiper angle) recorded at each raw change, so an edge can be placed where it really happened
  // instead of debounceMs later
  void update(uint16_t r, uint32_t now, float aux = 0) {
    if (!inited) { stable = prev = cand = raw = r; inited = true; for (int i = 0; i < MAX_SW; i++) { candT[i] = now; candAux[i] = aux; } return; }
    prev = stable;
    uint16_t changed = r ^ raw; raw = r;
    for (int i = 0; i < MAX_SW; i++) {
      uint16_t m = (uint16_t)(1u << i);
      if (changed & m) {
        candT[i] = now; lastEdge[i] = now; candAux[i] = aux;
        edgeT[i][edgeHead[i]] = now; edgeHead[i] = (edgeHead[i] + 1) & 15; if (edgeCount[i] < 16) edgeCount[i]++;
        int n = 0;                                           // edges inside the window
        for (int k = 0; k < edgeCount[i]; k++) if (now - edgeT[i][k] <= chatterWinMs) n++;
        if (n > chatterEdges && chatterEdges < 16) chatter |= m;
      }
      if ((chatter & m) && now - lastEdge[i] >= chatterQuietMs) { chatter &= ~m; edgeCount[i] = 0; }
      if (((raw ^ stable) & m) && now - candT[i] >= debounceMs) stable = (stable & ~m) | (raw & m);
    }
    cand = raw;
  }
  bool closed(int i) const { return i >= 0 && i < MAX_SW && (stable >> i) & 1; }
  bool rose(int i) const { return i >= 0 && i < MAX_SW && ((stable & ~prev) >> i) & 1; }     // just closed
  bool fell(int i) const { return i >= 0 && i < MAX_SW && ((~stable & prev) >> i) & 1; }     // just opened
  float edgeAux(int i) const { return i >= 0 && i < MAX_SW ? candAux[i] : 0; }
  uint32_t edgeTime(int i) const { return i >= 0 && i < MAX_SW ? candT[i] : 0; }
  bool chattering(int i) const { return i >= 0 && i < MAX_SW && (chatter >> i) & 1; }
  // the position estimate jumped by d (an index snap): move the recorded edge positions with it
  void shiftAux(float d) { for (int i = 0; i < MAX_SW; i++) candAux[i] += d; }
};

// ---------------------------------------------------------------------------------------------------------------
// Wiper angle from the index cam: 6 lands per turn (every 60 deg, bumpDeg wide) read by SW_INDEX. Both edges of a land
// are references: a FORWARD run closes the contact at the land start (lattice + k x 60) and opens it at the land end
// (bumpDeg on); a BACKWARD run meets them the other way round. So an edge comes every bumpDeg or 60 - bumpDeg degrees.
// The direction is the one the firmware drives (the cam cannot tell). Between edges the angle is interpolated from a
// rate the caller supplies (the larger of the measured edge-to-edge rate and the nominal speed at the duty, so the
// estimate runs ahead and a stop based on it comes early) and never past the next edge it has not seen. Each edge snaps
// the angle to the lattice, learned from the first edge after a start-up without a trusted saved angle.
struct IndexAngle {
  float bumpDeg = 24;           // land width (contact closed), deg
  float deg = 0;                // wiper angle estimate, multi-turn, FORWARD positive
  bool lattice = false;         // the land positions are known
  float latOff = 0;             // land start of land 0 (0..60)
  float last = 0;               // position of the last edge seen (or the start angle before the first one)
  float prevLast = 0;           // position of the edge before it
  bool lastStart = true;        // the last edge was a land start (else a land end)
  int lastDir = 0;              // the way the shaft crossed it
  float prevLow = 0;            // the lowest position the shaft could have had just before the last edge
  float runMin = 0;             // lowest estimate since the start, before any edge (backward estimates lead: a safe bound)
  float rate = 0; int rateDir = 0;   // last measured edge-to-edge rate (deg/s) and its direction
  uint32_t rateFromT = 0;       // raw time of the earlier edge of that pair (a rate from an earlier run is not used)
  uint32_t lastRawT = 0; bool haveEdge = false;
  uint32_t edges = 0;           // edges counted (status)
  float lastSnap = 0;           // how far the last snap moved the estimate (deg, signed)

  static float wrap60(float a) { a = fmodf(a, 60.f); return a < 0 ? a + 60.f : a; }
  // distance from the last edge to the next one in direction dir (59 before the lattice is known)
  float room(int dir) const {
    if (!lattice || !haveEdge) return 59.f;
    return lastStart == (dir > 0) ? bumpDeg : 60.f - bumpDeg;
  }
  float roomAhead(int dir) const {                   // from the shaft's side of the last edge to the next edge that way
    if (haveEdge && lastDir != 0 && (dir > 0) != (lastDir > 0)) return room(-dir);   // back over the same edge first: up to the far one
    return room(dir);
  }
  // the shaft cannot be below this (it would have crossed another edge): at the last edge after a forward crossing,
  // else down to the next edge below it
  float lowBound() const { if (!haveEdge) return fminf(last, runMin); return lastDir > 0 ? last : last - room(-1); }   // (before any edge: the start or lower)
  // a debounced edge of SW_INDEX. dir: the way the shaft turns; rising: the contact closed. rawDeg / rawT: the estimate
  // and the time when the raw level changed (the debounce delay is added back from the estimate since then)
  void onEdge(int dir, bool rising, float rawDeg, uint32_t rawT) {
    if (!dir) return;
    prevLow = lowBound();
    bool start = rising == (dir > 0);
    float off = start ? 0 : bumpDeg;
    float since = deg - rawDeg;                      // travel estimated since the raw edge
    float at;
    if (!lattice) { latOff = wrap60(rawDeg - off); lattice = true; at = rawDeg; lastSnap = 0; }
    else { float k = roundf((rawDeg - off - latOff) / 60.f); at = latOff + off + k * 60.f; lastSnap = at - rawDeg; }
    if (haveEdge && rateDir == dir && (int32_t)(rawT - lastRawT) > 0) {
      float step = fabsf(at - last);
      if (step > 10 && step < 70) { float r = step * 1000.f / (float)(rawT - lastRawT); if (r > 20 && r < 600) { rate = r; rateFromT = lastRawT; } }
    }
    prevLast = last; last = at; lastStart = start; lastDir = dir; lastRawT = rawT; rateDir = dir; haveEdge = true; edges++;
    deg = at + since;
  }
  // between edges: move the estimate dir x rateDps for dtMs, never past the next edge not yet seen
  // the furthest the estimate may go each way before the next edge: after a forward crossing the shaft is above the
  // last edge, so going back the next edge is that same edge (and the other way round)
  float hiLimit() const { return haveEdge && lastDir < 0 ? last - 0.5f : last + room(+1) - 1.f; }
  float loLimit() const { return haveEdge && lastDir > 0 ? last + 0.5f : last - room(-1) + 1.f; }
  void advance(int dir, float rateDps, uint32_t dtMs) {
    if (!dir || rateDps <= 0) return;
    float nd = deg + dir * rateDps * dtMs / 1000.f;
    if (dir > 0) { float hi = hiLimit(); if (nd > hi) nd = fmaxf(deg, hi); }
    else { float lo = loLimit(); if (nd < lo) nd = fminf(deg, lo); }
    deg = nd;
    if (deg < runMin) runMin = deg;
  }
  bool atLimit(int dir) const { return dir > 0 ? deg >= hiLimit() - 0.5f : dir < 0 ? deg <= loLimit() + 0.5f : false; }
  // a start-up with a trusted saved angle and lattice (the next edge decides the side)
  void restore(float d, bool lat, float off) { deg = d; last = d; runMin = d; lattice = lat; latOff = wrap60(off); haveEdge = false; rate = 0; lastDir = 0; }
  float rpm() const { return rate / 6.f; }
};

// Battery and wiper-current scaling helpers --------------------------------------------------------------------
struct Lowpass { float y = 0; bool init = false; float a = 0.2f; float step(float x) { if (!init) { y = x; init = true; } else y += (x - y) * a; return y; } };

}  // namespace gb
