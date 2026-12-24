// The pretended motor: spare straight drill motor at 8.0 V behind the chip that cuts at 0.2 V. All its numbers:
//   free 0.033 A (the PAIR takes 60 to 70 mA, measured), standing 0.35 A at about 8 V (the pair 700 mA, measured), so 22.9 ohm.
//   free speed 66 turns a minute at 8 V (label: 100 at 12 V, never measured).
// Turning force per ampere is then at most 1.0 N m (physics: it cannot give more than it takes). A quarter lost in the gears (guess): 0.8.
#pragma once
#include <math.h>
#include <algorithm>
struct Motor {
  double V = 8.0, R = 22.9, Rs = 0.80, I0 = 0.033, Kt = 0.80, w0 = 66 * 2 * M_PI / 60, trip = 0.20;
  double Ke = (8.0 - 0.033 * (22.9 + 0.8)) / (66 * 2 * M_PI / 60);
  double w = 0, ang = 0.3, I = 0; bool chop = false;
  bool wireOff = false, contactOff = false, shuntShort = false;
  // load in N m, against the motion. dt in s
  void step(double dt, int dir, double duty, double load) {
    double u = V * duty * dir;
    if (wireOff) u = 0;
    I = (dir == 0 || wireOff) ? 0 : (u - Ke * w) / (R + Rs);
    chop = false;
    double lim = trip / Rs;
    if (!shuntShort && fabs(I) > lim) { I = copysign(lim, I); chop = true; }
    double T = Kt * I, fr = Kt * I0 + load, J = 0.002;
    if (fabs(w) < 1e-3 && fabs(T) <= fr) { w = 0; return; }
    double s = fabs(w) < 1e-3 ? copysign(1, T) : copysign(1, w), nw = w + (T - s * fr) / J * dt;
    if (w != 0 && nw * w < 0) nw = 0;
    w = nw; ang += w * dt;
  }
  // what the board reads: in chopping, a part of the readings falls into the pause and is 0
  double volts(double r01) const { double on = chop ? std::min(1.0, fabs(I) * (R + Rs) / V) : 1.0; return (shuntShort || r01 > on) ? 0.0 : fabs(I) * Rs; }
  // two bare wires across the round part, half a turn apart, each 4 % of a turn wide
  bool closed() const { if (contactOff) return false; double h = ang / M_PI; h -= floor(h); return h < 0.08; }
};
