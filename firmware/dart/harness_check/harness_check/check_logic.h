// What the harness check does and concludes. No board in here: the same file runs on the XIAO and on a PC against a pretended dart (test/).
//
// WHY IT CAN HARM NOTHING (data sheets: ESP32-S3 table 5-4, DRV8833 section 6, INA219 section 7)
//  1. Every pin starts and ends as an input without any pull: it gives nothing.
//  2. A line is only ever moved by the pin's own weak pull, about 45 kilohm: at most 3.3 V / 45 k = 0.07 mA, also into a dead short.
//     The pin could carry 28 to 40 mA. The boards allow 5 mA into an input that has no supply (INA219).
//  3. The only strong state is "pull to ground", on the two bus wires alone, at the pin's weakest strength, for less than a millisecond,
//     and it is what the bus does anyway. Only after that the two sensors are asked for their address. Nothing ever drives a pin HIGH.
//  4. The six motor orders are not touched before the current sensor has ANSWERED and measured under 3.0 V on the motor supply. What it
//     normally sees there is a trickle: 3.3 V through the 47 k resistor from SLP to the motor supply on each driver board (Pololu's
//     drawing), at most 0.14 mA. The driver chip needs 1.7 mA and is locked under 2.6 V, so it cannot turn a motor. A battery reads
//     5 to 8.4 V, 3V3 soldered to the motor supply 3.3 V: then, or without an answer, these six stay untouched and the page says why.
//     No trickle at all proves nothing: then a person must look with the meter first, and says so with the key g.
//  5. Even then an order is up for a few thousandths of a second at the longest. Only with two or three wrong wires at once, or with the battery
//     in and a sensor wire on a motor order, could a motor get such a short push (test: under 10 ms): too short to turn a gear.
#pragma once
#include <initializer_list>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "wires.h"

namespace hc {

enum Pin { P_D0, P_D1, P_D2, P_D3, P_D8, P_D9, P_SDA, P_SCL, P_D10, P_D6, P_D7, NP };       // the first six: motor orders, wires 33 to 38
static const char* const PNAME[NP] = {"D0", "D1", "D2", "D3", "D8", "D9", "D4", "D5", "D10", "D6", "D7"};
static const int WIRE_OF[NP] = {33, 34, 35, 36, 37, 38, 29, 31, 0, 0, 0};

struct Io {                                                      // the board, or the pretended dart
  virtual void pull(int pin, int dir) = 0;                       // +1 weak up, -1 weak down, 0 nothing
  virtual int mv(int pin) = 0;                                   // millivolts. D6 and D7 can only say 0 or 3300
  virtual void low(int pin, bool on) = 0;                        // bus wires only: weakest strong LOW, or let go
  virtual bool isLow(int pin) = 0;                               // while low() is on: did the wire really go down?
  virtual bool answers(bool crossed, uint8_t address) = 0;       // crossed: SDA and SCL exchanged
  virtual int railMv() = 0;                                      // the current sensor's reading of the motor supply, -1 = none
  virtual void wait(uint32_t us) = 0;
  virtual ~Io() {}
};

enum Say { S_METER, S_OK, S_LOOK, S_LATER };                     // METER: cannot be seen from here. LATER: only after another repair
static inline const char* sayName(Say s) { static const char* n[] = {"meter", "OK", "LOOK HERE", "not yet"}; return n[s]; }

struct Check {
  Io& io;
  Say say[49]; char todo[49][190];
  char extra[8][200]; int nExtra = 0;
  bool valid = true, stopped = false, ask = false, ina = false, bno = false; int rail = -1;
  int up[NP], dn[NP], ref = 3100;
  bool touch[NP][NP];

  explicit Check(Io& i) : io(i) {}

  void put(int n, Say s, const char* t = "") { if (say[n] == S_LOOK && s != S_LOOK) return; if (say[n] == S_LOOK && todo[n][0]) return; say[n] = s; snprintf(todo[n], sizeof todo[n], "%s", t); }
  void more(const char* t) { for (int i = 0; i < nExtra; i++) if (!strcmp(extra[i], t)) return; if (nExtra < 8) snprintf(extra[nExtra++], sizeof extra[0], "%s", t); }
  void idle() { for (int p = 0; p < NP; p++) { if (p == P_SDA || p == P_SCL) io.low(p, false); io.pull(p, 0); } }

  // meterSaid: a person has just found with the meter that the motor supply is really separate (see ask)
  void run(bool meterSaid = false) {
    nExtra = 0; valid = true; stopped = ina = bno = ask = false; rail = -1; memset(touch, 0, sizeof touch);
    for (int n = 0; n < 49; n++) { say[n] = S_METER; todo[n][0] = 0; }
    for (int p = 0; p < NP; p++) up[p] = dn[p] = -1;
    idle();
    if (self()) { bus(); if (ina && !stopped && rail < 1000 && !meterSaid) question(); if (valid && !stopped && ina) orders(); }
    idle();
    if (!valid) return;
    if (!ina && !stopped) for (int n : {13, 14, 17, 33, 34, 35, 36, 37, 38}) put(n, S_LATER, "first the current sensor must answer (it proves that no battery is on)");
  }

  // The empty pad D10 is the measure: nothing hangs on it, so its weak pulls must reach both ends
  bool self() {
    io.pull(P_D10, 1); io.wait(500); up[P_D10] = io.mv(P_D10); io.pull(P_D10, -1); io.wait(500); dn[P_D10] = io.mv(P_D10); io.pull(P_D10, 0);
    if (up[P_D10] > 2700 && dn[P_D10] < 200) { ref = up[P_D10]; return true; }
    if (dn[P_D10] > 2700) more("The empty pad D10 touches 3V3, its neighbour. Remove the solder between them, then test again.");
    else if (up[P_D10] < 300) more("The empty pad D10 touches ground, or the motor order D9 beside it is stuck. Look at D10 with the magnifier, then test again.");
    else more("The empty pad D10 is not empty. Nothing may be soldered to it. Look with the magnifier, then test again.");
    valid = false; return false;
  }

  void bus() {
    const int B[2] = {P_SDA, P_SCL}; bool fed[2], half[2], gnd[2], hard[2] = {false, false}, open[2];
    for (int b : B) io.pull(b, -1);
    io.wait(400); for (int b : B) dn[b] = io.mv(b);
    for (int b : B) io.pull(b, 1);
    io.wait(400); for (int b : B) up[b] = io.mv(b);
    for (int k = 0; k < 2; k++) { fed[k] = dn[B[k]] > 2300; half[k] = !fed[k] && dn[B[k]] > 700; gnd[k] = up[B[k]] < 100; open[k] = dn[B[k]] < 300 && up[B[k]] > ref - 100; }
    for (int k = 0; k < 2; k++) if (fed[k] || half[k]) { io.low(B[k], true); io.wait(200); hard[k] = !io.isLow(B[k]); io.low(B[k], false); io.wait(200); }
    bool both = false;
    if ((fed[0] || half[0]) && (fed[1] || half[1]) && !hard[0] && !hard[1]) { io.low(P_SDA, true); io.wait(200); both = io.mv(P_SCL) < 900; io.low(P_SDA, false); io.wait(200); }
    for (int b : B) io.pull(b, 0);
    const int W1[2] = {29, 31}; const char* N[2] = {"SDA (blue, 29 and 30)", "SCL (green, 31 and 32)"}; char t[190];
    if (both) for (int n : W1) put(n, S_LOOK, "blue and green touch each other: look at D4 and D5, then at SDA and SCL on both sensor boards");
    for (int k = 0; k < 2; k++) {
      if (gnd[k]) { snprintf(t, sizeof t, "%s touches ground: look at that pad and its neighbours on the XIAO and on both sensor boards", N[k]); put(W1[k], S_LOOK, t); }
      if (hard[k]) { snprintf(t, sizeof t, "%s touches 3V3: look at that pad and its neighbours on both sensor boards", N[k]); put(W1[k], S_LOOK, t); }
    }
    bool dead = both || gnd[0] || gnd[1] || hard[0] || hard[1], inaX = false, bnoX = false;
    if (!dead) {
      ina = io.answers(false, 0x40); bno = io.answers(false, 0x4A) || io.answers(false, 0x4B);
      if (!ina) inaX = io.answers(true, 0x40);
      if (!bno) bnoX = io.answers(true, 0x4A) || io.answers(true, 0x4B);
    }
    if (ina) {
      for (int n : {25, 27, 29, 31}) put(n, S_OK);
      rail = io.railMv();
      if (rail >= 3000) supply();
      else if (rail > 1000) for (int n : {10, 23}) put(n, S_OK);       // the trickle came through both. No trickle proves nothing
    } else if (inaX) for (int n : W1) put(n, S_LOOK, "blue and green are swapped: D4 goes to SDA, D5 goes to SCL");
    else if (bno) { for (int n : {25, 27, 29, 31}) put(n, S_OK); more("The current sensor (INA219) is silent, but the tilt sensor behind it answers. So the four wires are good: heat the four joints on the INA219 once more."); }
    else if (!dead) {
      if (half[0] && half[1]) put(26, S_LOOK, "the tilt sensor gets no 3V3 and holds both sensors back: solder red/white 26 again at both ends");
      else if (fed[0] && fed[1]) put(27, S_LOOK, "both sensors have 3V3 but no ground: solder black 27 again at both ends. Good already? Then both sensor boards need a look");
      else if (fed[0] != fed[1]) { int k = fed[0] ? 1 : 0; put(W1[k], S_LOOK, "this wire is off: solder both ends again"); put(W1[1 - k], S_OK); }
      else if (open[0] && open[1]) for (int n : W1) put(n, S_LOOK, "blue and green are both off: solder both ends again");
      else put(25, S_LOOK, "the sensors get no 3V3: solder red/white 25 again at both ends");
    }
    if (!ina) for (int n : {25, 27, 29, 31}) if (say[n] == S_METER) put(n, S_LATER, "repair the line that says LOOK HERE, then test again");
    if (bno) for (int n : {26, 28, 30, 32}) put(n, S_OK);
    else if (ina && bnoX) for (int n : {30, 32}) put(n, S_LOOK, "blue and green are swapped at the tilt sensor (BNO085)");
    else if (ina) {
      int d = dn[P_SDA] - dn[P_SCL];
      if (d < -110) put(30, S_LOOK, "the tilt sensor is silent and its blue wire seems off: solder 30 first");
      else if (d > 110) put(32, S_LOOK, "the tilt sensor is silent and its green wire seems off: solder 32 first");
      else for (int n : {26, 28, 30, 32}) put(n, S_LOOK, "the tilt sensor (BNO085) is silent: it is one of 26, 28, 30, 32. Beep all four from board to board");
    }
    for (int n : {26, 28, 30, 32}) if (say[n] == S_METER) put(n, S_LATER, "first the wires to the current sensor, then test again");
  }

  // No trickle: a wire is off, or this board's transistor hides it. Then 3V3 or a battery on the motor supply would be hidden too
  void question() {
    stopped = ask = true;
    more("I cannot see the motor supply: red 10 or red/white 23 may be off. USB out. Meter: SLP to VIN must be SILENT on both motor drivers, 10 and 23 must beep from end to end. All good? USB in, type g.");
    for (int n : {13, 14, 17, 33, 34, 35, 36, 37, 38}) put(n, S_LATER, "first the question at the end");
  }

  void supply() {
    stopped = true;
    if (rail < 3800) {
      for (int n : {23, 24}) put(n, S_LOOK, "3V3 reaches the motor supply: red/white sits on VIN, or SLP touches VIN. NEVER put a battery in like this, it kills the XIAO");
      more("3.3 volts on the motor supply. This is the fault that kills the small computer as soon as the battery goes in. Repair 23 and 24 before anything else.");
    } else if (rail < 5200) more("STOP. USB volts reach the battery side: the diode is the wrong way round. Its stripe belongs to the XIAO (wires 15 and 16). USB out now.");
    else more("STOP. THE BATTERY IS ON. ON plug out, bench battery out, USB out. Then start again from the top.");
    for (int n : {13, 14, 17, 33, 34, 35, 36, 37, 38}) put(n, S_LATER, "not tested: the motor supply must be dead first");
  }

  void orders() {
    // is the measure itself, D10, really alone? Its neighbour D9 pulled down must not move it
    io.pull(P_D10, 1); io.pull(P_D9, -1); io.wait(200); bool d10 = io.mv(P_D10) < ref - 300; io.pull(P_D9, 0); io.pull(P_D10, 0);
    if (d10) { put(38, S_LOOK, "D9 and the empty pad D10 touch each other: remove the solder between them, then test again"); for (int n : {13, 14, 17, 33, 34, 35, 36, 37}) put(n, S_LATER, "first wire 38, then test again"); return; }
    // all six up together, all six down together: the two orders of one motor are always the same here
    for (int p = 0; p < 6; p++) io.pull(p, 1);
    io.wait(400); for (int p = 0; p < 6; p++) up[p] = io.mv(p);
    bool onBus[6][2] = {{false}};                                // pull one bus wire to ground: does an order follow it?
    for (int k = 0; k < 2; k++) { int b = k ? P_SCL : P_SDA; io.low(b, true); io.wait(300); for (int p = 0; p < 6; p++) onBus[p][k] = up[p] > 1500 && io.mv(p) < 900; io.low(b, false); io.wait(200); }
    for (int p = 0; p < 6; p++) io.pull(p, -1);
    io.wait(400); for (int p = 0; p < 6; p++) dn[p] = io.mv(p);
    // one up, all others down: who comes up with it?
    const int Q[9] = {P_D0, P_D1, P_D2, P_D3, P_D8, P_D9, P_D10, P_D6, P_D7};
    for (int q : Q) io.pull(q, -1);
    for (int p : Q) { io.pull(p, 1); io.wait(200); for (int q : Q) if (q != p && q != P_D6 && q != P_D7 && dn[q] < 400 && io.mv(q) > 800) touch[p][q] = touch[q][p] = true; io.pull(p, -1); io.wait(200); }
    for (int b : {P_SDA, P_SCL}) { io.pull(P_D6, 1); io.wait(500); io.low(b, true); io.wait(300); if (io.mv(P_D6) < 500) touch[P_D6][b] = touch[b][P_D6] = true; io.low(b, false); io.wait(500); }
    for (int q : Q) io.pull(q, 0);

    // A driver without ground floats: its orders read open when pulled up, and do not come down quickly when pulled down (its capacitor)
    bool load[6], odd[6], floats[6]; int n1 = 0, n2 = 0; char t[190];
    for (int p = 0; p < 6; p++) {
      odd[p] = true; load[p] = floats[p] = false; int w = WIRE_OF[p]; bool open = up[p] > ref - 100;
      if (onBus[p][0] || onBus[p][1]) { snprintf(t, sizeof t, "it touches the %s wire of the sensors: look at both ends of %d", onBus[p][0] ? "blue SDA" : "green SCL", w); put(w, S_LOOK, t); }
      else if (dn[p] > 2900) put(w, S_LOOK, "it touches 3V3 or sits on the SLP pad: it belongs on the pad beside it");
      else if (open && dn[p] > 100) { floats[p] = true; odd[p] = false; }
      else if (dn[p] > 300) put(w, S_LOOK, "it sits on the motor supply (VIN) or touches it. NEVER put a battery in like this, it kills the XIAO");
      else if (up[p] < 300) put(w, S_LOOK, "it touches ground or the motor supply (VIN). NEVER put a battery in before it is found: look at both ends for solder that reaches the next pad");
      else { odd[p] = false; load[p] = !open; }
      if (load[p] || odd[p]) (p < 4 ? n1 : n2)++;
    }
    // grounds: an order can only show its load when the driver's ground comes back to the XIAO
    if (n1 + n2 == 0) {
      put(17, S_LOOK, "no motor driver has ground: solder black 17 again at both ends"); put(13, S_LOOK, "or it is this one: solder black 13 again at both ends");
      for (int n : {14, 33, 34, 35, 36, 37, 38}) put(n, S_LATER, "first black 17 and 13, then test again");
    } else {
      put(17, S_OK); put(13, S_OK);
      if (n2 == 0) { put(14, S_LOOK, "the rear motor driver has no ground: solder black 14 again at both ends"); for (int n : {37, 38}) put(n, S_LATER, "first black 14, then test again. Still silent: this wire itself"); }
      else put(14, S_OK);
      for (int p = 0; p < 6; p++) if (!(p >= 4 && n2 == 0)) put(WIRE_OF[p], load[p] ? S_OK : S_LOOK, load[p] ? "" : "nothing hangs on this wire: solder both ends again");
    }
    for (int p = 0; p < NP; p++) for (int q = p + 1; q < NP; q++) if (touch[p][q]) {
      snprintf(t, sizeof t, "%s and %s touch each other: look between these two pads on the XIAO, then at the other ends", PNAME[p], PNAME[q]);
      bool any = false; for (int x : {p, q}) if (WIRE_OF[x]) { say[WIRE_OF[x]] = S_LOOK; snprintf(todo[WIRE_OF[x]], sizeof todo[0], "%s", t); any = true; }
      if (!any) more(t);
    }
  }
  bool anyTouch(int p) const { for (int q = 0; q < NP; q++) if (touch[p][q]) return true; return false; }

  int looks() const { int k = 0; for (int n = 1; n < 49; n++) k += say[n] == S_LOOK; return k; }
  void line(int n, char* b, size_t z) const {
    const Wire48& w = WIRES[n - 1];
    snprintf(b, z, "%-9s  %2d %-9s %s to %s%s%s", sayName(say[n]), n, w.colour, w.from, w.to, todo[n][0] ? ": " : "", todo[n]);
  }
};

}  // namespace hc
