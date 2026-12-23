// SW_HOME dead (open). The dart flies, no FIRED comes, the person sends "stop" as BENCH_TEST part B step 4 says, then tries again: clear, cock, arm, fire. Never "cal seated"
#include "plant.h"
int main() {
  int all = 0, bad = 0;
  for (double n : {1.0, 2.0, 3.0}) for (int d : {300, 2000, 20000, 40000, 60000, 80000}) {
    int c = 0, e = 0, ref = 0; std::string r;
    for (int cam = 0; cam < 60; cam += 12) {
      fresh(); H.print = n == 1 && d == 60000 && cam == 0; P.springs = n; P.camOff = cam; boot(); run(200); char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
      cmd("{\"id\":2,\"cmd\":\"cock\"}"); wait(200000); armFire(); run(300); P.sw[0] = 2; while (!P.shots && !idle()) run(5); { uint32_t a = P.t; while (P.t - a < (uint32_t)d && !idle()) run(5); }
      cmd("{\"id\":3,\"cmd\":\"stop\"}"); run(3000); if (H.b->fault) cmd("{\"id\":4,\"cmd\":\"clear\"}"); cmd("{\"id\":5,\"cmd\":\"cock\"}"); wait(200000);
      r = armFire(); c++; if (!ok(r)) ref++; else wait(200000); if (P.empty) e++; H.print = false;
    }
    all += c; bad += e; printf("springs %.0f, stop %4d ms after the shot: second fire refused %2d of %2d, EMPTY SHOT %2d %s\n", n, d, ref, c, e, r.c_str());
  }
  printf("total: %d empty shots in %d\n", bad, all);
}
