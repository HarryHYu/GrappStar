// READY, then "stop" and "cock" again, over and over: a healthy machine. Does the take-up wind a tight line tighter?
#include "plant.h"
int main() {
  for (int cut = 0; cut < 3; cut++) for (double n : {1.0, 2.0, 3.0}) {
    double pk[9] = {0}; int over = 0, c = 0, faults = 0; std::string f;
    for (int cam = 0; cam < 60; cam += 4) {
      fresh(); P.springs = n; P.camOff = cam; boot(); run(200); char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
      cmd("{\"id\":1,\"cmd\":\"cock\"}"); if (cut == 1) { run(30000); boot(); run(200); cmd("{\"id\":1,\"cmd\":\"cock\"}"); } wait(200000); P.peakT = P.lineT(); if (cut == 2) P.sw[2] = 2; double last = P.peakT; if (last > pk[0]) pk[0] = last; c++;
      for (int k = 1; k < 9; k++) { cmd("{\"id\":1,\"cmd\":\"stop\"}"); run(500); cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); if (P.peakT > pk[k]) pk[k] = P.peakT; if (H.b->fault) { faults++; f = why(); cmd("{\"id\":1,\"cmd\":\"clear\"}"); if (cut < 2) break; } }
      if (P.peakT > 50) over++;
    }
    printf("%s springs %.0f: highest pull after READY and after each stop + cock:", cut == 1 ? "power cut in the draw," : cut ? "SW_INDEX off at READY, " : "normal draw,          ", n); for (double x : pk) printf(" %.0f", x); printf(" N; over 50 N in %d of %d, faults %d %s\n", over, c, faults, f.c_str());
  }
}
