// the healthy machine: does my plant run the whole mission with the real logic?
#include "plant.h"
int main() {
  for (double n : {0.25, 1.0, 2.0, 3.0}) {
    fresh(); P.springs = n; boot(); run(200);
    char s[90]; snprintf(s, sizeof s, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(s);
    cmd("{\"id\":1,\"cmd\":\"cock\"}"); uint32_t a = wait(200000); double gR = P.g; int early = P.shots;
    std::string st = why(); std::string r = armFire(); uint32_t t0 = P.t; wait(200000);
    printf("springs %.2f: ready %d after %.0f s at gear %.1f (count %.1f), early shots %d, fault %s; fire %s, shots %d after %.1f s, slack %.1f mm, fault %s\n", n,
           H.b->ready(), a / 1000.0, gR, H.b->m.cock, early, st.c_str(), ok(r) ? "ok" : r.c_str(), P.shots, P.shotT.empty() ? 0 : (P.shotT[0] - t0) / 1000.0, P.slackShot, why().c_str());
  }
}
