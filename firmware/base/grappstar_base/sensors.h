// Sensor logic of the base: debounced printed contact switches with chatter detection, and the wiper angle from
// the 6-bump index cam SW_INDEX (D51.md section 7). Plain C++ (no Arduino calls),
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
  bool pending(int i) const { return i >= 0 && i < MAX_SW && ((raw ^ stable) >> i) & 1; }       // changed, not debounced yet
  bool chattering(int i) const { return i >= 0 && i < MAX_SW && (chatter >> i) & 1; }
  // the position estimate jumped by d (an index snap): move the recorded edge positions with it
  void shiftAux(float d) { for (int i = 0; i < MAX_SW; i++) candAux[i] += d; }
};

// ---------------------------------------------------------------------------------------------------------------
// Wiper angle from the index cam: 6 lands per turn (every 60 deg, bumpDeg wide) read by SW_INDEX. Both edges of a land
// are references: a FORWARD run closes the contact at the land start (lattice + k x 60) and opens it at the land end
// (bumpDeg on); a BACKWARD run meets them the other way round. So an edge comes every bumpDeg or 60 - bumpDeg degrees.
// The direction is the one the firmware drives (the cam cannot tell). Between edges the angle is interpolated from the
// speed the caller supplies (from the duty, the battery and the motor current), never past the next edge it has not
// seen. Each edge snaps the angle to the lattice, learned from the first edge after a start-up without a trusted record.
struct IndexAngle {
  float bumpDeg = 24;           // land width (contact closed), deg
  float deg = 0;                // wiper angle estimate, multi-turn, FORWARD positive
  bool lattice = false;         // the land positions are known
  float latOff = 0;             // land start of land 0 (0..60)
  float last = 0;               // position of the last edge seen (or the start angle before the first one)
  float prevLast = 0;           // position of the edge before it
  bool lastStart = true;        // the last edge was a land start (else a land end)
  int lastDir = 0;              // the way the shaft crossed it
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
  // How wide a land really is: a printed lever on a printed bump closes a little before or after the drawing says, and in the
  // draw that error would count in every step. Over three edges in a row at a steady speed the contact is closed for
  // bumpDeg out of 60. That long a run happens only while line is wound in (also in "cal free")
  int landN = 0, seenN = 0; uint32_t seenT[2] = {0, 0}; bool seenR[2] = {false, false};
  void learnLand(bool rising, uint32_t rawT, uint32_t steadyFrom) {
    if (seenN == 2 && seenR[1] != rising && seenR[0] == rising && (int32_t)(seenT[0] - steadyFrom) >= 0) {
      float a = (float)(seenT[1] - seenT[0]), b = (float)(rawT - seenT[1]), wide = a + b > 200 ? 60.f * (rising ? a : b) / (a + b) : 0;
      if (wide > 15 && wide < 33) { bumpDeg += (wide - bumpDeg) / (landN < 9 ? ++landN : 10); }
    }
    if (seenN == 2) { seenT[0] = seenT[1]; seenR[0] = seenR[1]; seenN = 1; }
    seenT[seenN] = rawT; seenR[seenN++] = rising;
  }
  // how far from the estimate the edge of the cam lies that such a change of the contact means
  float edgeOff(int dir, bool rising, float rawDeg) const {
    if (!lattice) return 60;
    float at = rawDeg - (rising == (dir > 0) ? 0 : bumpDeg) - latOff; return fabsf(at - roundf(at / 60.f) * 60.f);
  }
  // a debounced edge of SW_INDEX. dir: the way the shaft turns; rising: the contact closed. rawDeg / rawT: the estimate
  // and the time when the raw level changed (the debounce delay is added back from the estimate since then)
  void onEdge(int dir, bool rising, float rawDeg, uint32_t rawT) {
    if (!dir) return;
    bool start = rising == (dir > 0);
    float off = start ? 0 : bumpDeg;
    float since = deg - rawDeg;                      // travel estimated since the raw edge
    float at;
    if (!lattice) { latOff = wrap60(rawDeg - off); lattice = true; at = rawDeg; lastSnap = 0; }
    else { float k = roundf((rawDeg - off - latOff) / 60.f); at = latOff + off + k * 60.f; lastSnap = at - rawDeg; }
    if (haveEdge && rateDir == dir && (int32_t)(rawT - lastRawT) > 0) {
      float step = fabsf(at - last);
      if (step > 10 && step < 70) { float r = step * 1000.f / (float)(rawT - lastRawT); if (r > 5 && r < 600) { rate = r; rateFromT = lastRawT; } }
    }
    prevLast = last; last = at; lastStart = start; lastDir = dir; lastRawT = rawT; rateDir = dir; haveEdge = true; edges++;
    deg = at + since;
  }
  // between edges: move the estimate dir x rateDps for dtMs, never past the next edge not yet seen
  // the furthest the estimate may go each way before the next edge: after a forward crossing the shaft is above the
  // last edge, so going back the next edge is that same edge (and the other way round)
  float hiLimit() const { return haveEdge && lastDir < 0 ? last - 0.5f : last + room(+1) - 1.f; }
  float loLimit() const { return haveEdge && lastDir > 0 ? last + 0.5f : last - room(-1) + 1.f; }
  // crossed: the contact has just changed (not debounced yet): the shaft is past that edge, so nothing holds the estimate
  void advance(int dir, float rateDps, uint32_t dtMs, bool crossed = false) {
    if (!dir || rateDps <= 0) return;
    float nd = deg + dir * rateDps * dtMs / 1000.f;
    if (crossed) { deg = nd; return; }
    if (dir > 0) { float hi = hiLimit(); if (nd > hi) nd = fmaxf(deg, hi); }
    else { float lo = loLimit(); if (nd < lo) nd = fminf(deg, lo); }
    deg = nd;
  }
  // a start-up with a trusted saved angle and lattice (the next edge decides the side)
  void restore(float d, bool lat, float off) { deg = d; last = d; lattice = lat; latOff = wrap60(off); haveEdge = false; rate = 0; lastDir = 0; }
  float rpm() const { return rate / 6.f; }
};

}  // namespace gb
