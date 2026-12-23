// SW_HOME lets go late (sticky lever), or never: is there a shot during "cock", without arm and fire?
#include "plant.h"
int main(int ac, char**) {
  int runs = 0, shotsInCock = 0, faults = 0;
  for (int known = 0; known < 2; known++) for (double n : {0.25, 1.0, 2.0, 3.0}) {
    int c = 0, s = 0; double lo = 999, hi = 0; std::string last;
    for (double x = 20; x <= 260; x += 4) for (int cam = 0; cam < 60; cam += 12) {
      fresh(); P.springs = n; P.camOff = cam; boot(); run(200);
      char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
      if (n < 1) cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}");
      if (known) { cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); armFire(); wait(200000); if (P.shots != 1) continue; P.dartIn = true; P.slackMm = 0; P.drum = 9; P.homeAt = -1; run(500); }
      int s0 = P.shots; P.homeSticksTo = x;
      cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); c++; runs++;
      if (H.b->fault) faults++;
      if (P.shots > s0) { s++; shotsInCock++; if (x < lo) lo = x; if (x > hi) hi = x; last = why(); }
    }
    printf("%s springs %.2f: %d cocks with a sticky SW_HOME, shot during the cock %d (lets go at %.0f to %.0f deg) %s\n", known ? "angle known  " : "after a start", n, c, s, lo, hi, last.c_str());
  }
  printf("total %d cocks, %d shots nobody ordered, %d faults\n", runs, shotsInCock, faults);
  // one of them step by step
  fresh(); H.print = true; P.springs = 1; boot(); run(200); cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}"); P.homeSticksTo = 180; cmd("{\"id\":2,\"cmd\":\"cock\"}"); wait(200000);
  printf("  shots %d at %.2f s\n", P.shots, P.shotT.empty() ? 0 : P.shotT[0] / 1000.0);
}
