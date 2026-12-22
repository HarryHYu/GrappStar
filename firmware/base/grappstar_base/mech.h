// Where the D52 mechanism stands, worked out from the wiper angle alone (base/spec/D51.md sections 1 and 4). Three things
// follow the wiper with lost motion:
//  - the launch sleeve (it drives the big gear through one-way clutch #1). The wiper leads it by 0..play deg: after a
//    backward run a forward run first turns the wiper through the play, then the big gear turns with it;
//  - the winch collar (the drum's clutch): a BACKWARD run screws it into the drum's dogs in the first clutchDeg (the drum
//    stands), then the drum winds; a FORWARD run screws it out again inside the play;
//  - the line: every deg of draw makes mmPerDeg of it loose, the next backward run winds that in.
// The state is always worked out from the start of the present run, so a correction of the wiper angle (a cam edge)
// moves everything with it. Plain C++, tested on a PC.
#pragma once
#include <math.h>

namespace gb {

struct Mech {
  // geometry (Cfg)
  float play = 36, clutchDeg = 29.33f, mmPerDeg = 0.567f, fullDeg = 424.8f;
  // ---- the state now
  float cock = 0;             // big gear: forward sleeve deg since its rest
  float lead = 36;            // the wiper is this far ahead of the sleeve (play = the next forward deg turns the big gear)
  bool leadKnown = false;     // false after a power cut mid-motion: then lead is the most it can be (the count runs ahead: safe)
  float clutch = 0; bool clutchKnown = false;   // the collar: 1 = in the drum's dogs, 0 = out
  float slackMm = 0;          // line the draw made loose and no take-up has wound yet
  // ---- the present run
  int dir = 0;
  float w0 = 0, cock0 = 0, lead0 = 0, clutch0 = 0, slack0 = 0;
  bool on = false; float wOn = 0;   // forward: the spring was felt at this wiper angle: the big gear turns since there
  float wound = 0;            // backward: the drum has turned this far (wiper deg) in this run
  float playMax = 36;         // forward: the most play this run can begin with (lead unknown: all of it)
  bool drew = false;          // the last forward run turned the big gear, its end is checked at the first cam edge back

  float playLeft0() const { return play - lead0; }                     // play this forward run began with
  float ran(float w) const { return dir ? fmaxf(0, (w - w0) * dir) : 0; }

  void start(int d, float w) {
    if (d > 0) drew = false;
    dir = d; w0 = w; cock0 = cock; lead0 = fminf(lead, play); playMax = leadKnown ? play - lead : play; clutch0 = clutch; slack0 = slackMm; on = false; wOn = w; wound = 0;
  }
  // the wiper is at w now. Returns how far (wiper deg) the drum wound since the last call
  float update(float w) {
    if (!dir) return 0;
    float d = ran(w);
    if (dir > 0) {
      float adv = on ? fmaxf(0, w - wOn) : fmaxf(0, d - playLeft0());
      cock = cock0 + adv; if (adv > 0) drew = true;
      lead = on ? play : fminf(play, lead0 + d); if (on || d >= play) leadKnown = true;
      clutch = fmaxf(0, clutch0 - d / clutchDeg); if (d >= clutchDeg) clutchKnown = true;
      slackMm = slack0 + (on ? fmaxf(0, cock) - fmaxf(0, cock0) : fmaxf(0, fminf(cock, fullDeg)) - fmaxf(0, fminf(cock0, fullDeg))) * mmPerDeg;   // (the spring is felt: it draws, whatever the count says)
      return 0;
    }
    lead = fmaxf(0, lead0 - d); if (d >= play) leadKnown = true;
    float in = fminf(d, (1 - clutch0) * clutchDeg); clutch = clutch0 + in / clutchDeg; if (d >= clutchDeg) clutchKnown = true;
    float inc = d - in - wound; wound = d - in;
    return inc;
  }
  // backward: the line is felt although the collar should still be on its way: it was in already
  void clutchIn(float w) { start(dir, w); clutch0 = clutch = 1; clutchKnown = true; }
  // forward: the spring was felt when the wiper was at w
  void loadAt(float w) { on = true; wOn = fmaxf(w0, w); }
  // the big gear is at c now (SW_HOME opened, the release, the plateau)
  void setCock(float c) { cock0 += c - cock; cock = c; }
  // the first cam edge of a backward run: the shaft had really stopped d further than thought
  void fixEnd(float d) {
    w0 += d;
    if (!drew) return;
    drew = false; cock += d; cock0 += d; slack0 = fmaxf(0, slack0 + d * mmPerDeg); slackMm = fmaxf(0, slackMm + d * mmPerDeg);
  }
  void setSlack(float mm) { slack0 += mm - slackMm; slackMm = mm; }
  // where the shaft stands is not known any more: the play counts as used up, the collar as out
  void forget(float w) { leadKnown = clutchKnown = false; lead = play; clutch = 0; start(dir, w); }
  void shift(float k) { w0 -= k; wOn -= k; }                           // the multi-turn count was moved by k
};

}  // namespace gb
