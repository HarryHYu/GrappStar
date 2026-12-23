// "stop" at every moment of a whole cock + fire + tow (every 40 ms), also with the clock rolling over in it: does the motor stop, and does the launcher then shoot on the next cock?
#include "plant.h"
int main() {
  long stops = 0, on = 0, late = 0, cockShot = 0, dead = 0, cocks = 0, empty2 = 0; double worst = 0; uint32_t seed = 1;
  for (int n = 1; n <= 3; n++) for (uint32_t at = 0; at < 90000; at += n == 3 ? 40 : 120) {
    fresh(); P.springs = n; P.rn = seed++; P.camOff = P.rnd() * 60; H.base = (at / 40) % 2 ? 0u - at - 100u : 0; boot(); run(200);
    char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", n); cmd(b);
    uint32_t t0 = P.t; cmd("{\"id\":3,\"cmd\":\"cock\"}"); bool fired = false; while (P.t - t0 < at) { run(5); if (!fired && H.b->ready() && H.b->state == gb::S_IDLE) { armFire(); fired = true; } }
    int s0 = P.shots; cmd("{\"id\":9,\"cmd\":\"stop\"}"); stops++; double th = P.th; run(5); if (P.dir) on++; run(1500); if (P.dir) on++;
    if (fabs(P.th - th) > worst) worst = fabs(P.th - th); if (P.shots > s0) late++;
    if (at % 480) continue;
    s0 = P.shots; if (P.shots && !P.dartIn) continue;      // it has flown: nothing to go on with
    cocks++; if (H.b->fault) cmd("{\"id\":9,\"cmd\":\"clear\"}"); std::string r = cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(200000); if (P.shots > s0) cockShot++;
    r = armFire(); wait(200000); if (P.shots != s0 + 1) dead++; empty2 += P.empty;
  }
  printf("stops %ld: motor still on afterwards %ld, the shaft ran on up to %.1f deg, dart flew after the stop %ld\n", stops, on, worst, late);
  printf("cock again after the stop %ld: shots in the cock %ld, no single shot with arm + fire %ld, empty shots %ld\n", cocks, cockShot, dead, empty2);
}
