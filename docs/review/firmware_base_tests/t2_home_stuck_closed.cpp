// SW_HOME closed for good (pinched wire, the stand-in jumper of BENCH_TEST part 1 left on), with and without SW_SEATED closed too
#include "plant.h"
int main() {
  for (int seat = 0; seat < 2; seat++) for (double n : {0.25, 1.0, 2.0, 3.0}) {
    fresh(); P.springs = n; P.sw[0] = 1; P.sw[1] = seat; H.print = n == 1 && seat; boot(); run(200);
    char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
    if (n < 1) cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}");
    int k = 0; std::string r;
    for (; k < 6 && !P.shots; k++) { r = cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(200000); if (k == 0) printf("  first cock ended at gear %.0f, phase %d, fault %s\n", P.g, H.b->phase, why().c_str()); cmd("{\"id\":4,\"cmd\":\"clear\"}"); }
    printf("cock:  springs %.2f, SW_SEATED %s: shots %d after %d times cock + clear, last answer %s\n", n, seat ? "closed too" : "good", P.shots, k, r.c_str());
  }
  // forward jogs, as BENCH_TEST part D and CALIBRATION 4 tell to do for a free drum: require_seated false, dart out
  for (double n : {1.0, 2.0, 3.0}) for (int ms : {300, 800, 1500}) {
    fresh(); P.springs = n; P.sw[0] = 1; P.dartIn = false; P.lineM = 1; boot(); run(200);
    char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b); cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}");
    int k = 0; snprintf(b, sizeof b, "{\"id\":4,\"cmd\":\"jog\",\"dir\":1,\"ms\":%d}", ms); std::string r;
    for (; k < 80 && !P.shots; k++) { r = cmd(b); if (!ok(r)) break; wait(5000); }
    printf("jog:   springs %.0f, %4d ms each: shots %d (empty %d) after %d jogs, gear %.0f, fault %s, last answer %s\n", n, ms, P.shots, P.empty, k, P.g, why().c_str(), r.c_str());
  }
}
