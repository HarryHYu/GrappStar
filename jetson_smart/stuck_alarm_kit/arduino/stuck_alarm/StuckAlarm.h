// STUCK ALARM: is a rover losing the way its wheels make? Same rule, same answers as ../../stuck_alarm.py.
// Call update() every 0.1 s with whole millimetres per second. No libraries, about 60 bytes of memory.
//   wheel  : speed of the driven wheel's rim          ground : how fast the rover really moves (NO_GROUND if not known)
#pragma once
#include <stdint.h>

const int16_t NO_GROUND = -32768;
enum StuckState { FINE = 0, SLIPPING = 1, STOP_NOW = 2 };

struct StuckAlarm {
  int16_t lost = 50;    // per cent of the wheels' way missing for SLIPPING
  int16_t hold = 3;     // for so many samples in a row
  int16_t longer = 10;  // and this many more: STOP_NOW
  int16_t deep = 85;    // this much missing: STOP_NOW without waiting longer
  int16_t start = 10;   // nothing in the first samples after the wheels begin to turn
  int16_t slow = 10;    // mm/s: slower wheels count as standing
  int16_t missing = 10; // mm/s that must be missing too, or a creeping rover would shout at every wobble

  int16_t wheels[10], grounds[10];
  uint8_t n = 0, at = 0;
  uint16_t run = 0, bad = 0, worse = 0, blind = 0;
  int8_t way = 0;       // 1 forward, -1 backwards
  bool sure = false;    // false: FINE only means "I cannot tell"

  void reset() { n = at = 0; run = bad = worse = blind = 0; way = 0; sure = false; }

  static uint16_t up(uint16_t c) { return c < 60000 ? c + 1 : c; }

  StuckState update(int16_t wheel, int16_t ground) {
    int32_t speed = wheel < 0 ? -(int32_t)wheel : wheel;
    if (speed < slow || (int32_t)wheel * way < 0) reset();      // standing, or forward <-> back: begin again
    if (speed < slow) return FINE;
    way = wheel > 0 ? 1 : -1;
    if (ground != NO_GROUND && wheel < 0) ground = -ground;
    wheels[at] = (int16_t)(speed > 32767 ? 32767 : speed);
    grounds[at] = ground;
    at = (at + 1) % 10;                                // the last second
    if (n < 10) n++;
    run = up(run);
    int32_t way_wheel = 0, way_ground = 0;
    int16_t seen[10], seen_wheel = 0;
    uint8_t known = 0;
    for (uint8_t k = 0; k < n; k++) {                  // oldest first
      uint8_t i = (uint8_t)((at + 10 - n + k) % 10);
      if (grounds[i] == NO_GROUND) continue;
      way_wheel += wheels[i]; way_ground += grounds[i];
      seen[known++] = grounds[i]; seen_wheel = wheels[i];
    }
    sure = run >= (uint16_t)start && known >= 5;
    if (!sure) {
      blind = up(blind);
      if (blind >= 10) bad = worse = 0;                  // a short hole does not wipe the count
      return FINE;
    }
    blind = 0;
    bool shortfall = way_wheel - way_ground > (int32_t)missing * known;
    int32_t gained = 0;
    for (uint8_t k = 0; k < 3; k++) gained += (int32_t)seen[known - 1 - k] - seen[k];
    bool lost_way = shortfall && !(run < 20 && 5 * gained > 3 * (int32_t)seen_wheel);
    bad = lost_way && 100 * way_ground < (int32_t)(100 - lost) * way_wheel ? up(bad) : 0;
    worse = lost_way && 100 * way_ground < (int32_t)(100 - deep) * way_wheel ? up(worse) : 0;
    if (worse >= (uint16_t)hold || bad >= (uint16_t)(hold + longer)) return STOP_NOW;
    return bad >= (uint16_t)hold ? SLIPPING : FINE;
  }
};
