// the board restarts (battery sag, USB plug) at every moment of cock and fire (every 250 ms), then the way out of PROTOCOL.md section 9
#include "plant.h"
int main() {
  long c = 0, inCock = 0, noOut = 0, moved = 0, wrong = 0;
  for (int n = 1; n <= 3; n++) for (uint32_t at = 100; at < 85000; at += 250) {
    fresh(); P.springs = n; P.camOff = at % 60; boot(); run(200); char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", n); cmd(b);
    uint32_t t0 = P.t; cmd("{\"id\":1,\"cmd\":\"cock\"}"); bool f = false; while (P.t - t0 < at) { run(5); if (!f && H.b->ready() && H.b->state == gb::S_IDLE) { armFire(); f = true; } }
    P.dir = 0; P.duty = 0; for (int i = 0; i < 1000; i++) P.step1(); double th = P.th; boot(); run(2000); c++; if (fabs(P.th - th) > .01) moved++;
    bool drawn = P.g > 14 && P.g < 431.9; if (drawn && H.b->phase == gb::PH_REST) wrong++; if (!drawn && !P.dartIn) continue;
    int s = P.shots; if (H.b->fault) cmd("{\"id\":1,\"cmd\":\"clear\"}"); cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); if (P.shots > s) inCock++; cmd("{\"id\":1,\"cmd\":\"cal\",\"what\":\"seated\"}"); armFire(); wait(200000); if (P.shots != s + 1 || H.b->state != gb::S_IDLE) noOut++;
  }
  printf("%ld restarts: moved by itself %ld, REST said while drawn %ld, shot in the next cock %ld, no clean shot as the way out %ld\n", c, moved, wrong, inCock, noOut);
}
