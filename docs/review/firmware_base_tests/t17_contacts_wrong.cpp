// contacts swapped or inverted from the first start on: cock, arm, fire as a person would, with "cal seated" and "clear" where the base asks for it. Shots without fire, false reports
#include "plant.h"
int main() {
  for (int k = 0; k < 5; k++) for (double n : {1.0, 2.0, 3.0}) {
    fresh(); P.springs = n; const char* nm[] = {"HOME and SEATED swapped", "HOME inverted", "SEATED inverted", "INDEX inverted", "HOME and SEATED inverted"};
    if (k == 0) P.swapHS = true; if (k == 1 || k == 4) P.sw[0] = 3; if (k == 2 || k == 4) P.sw[1] = 3; if (k == 3) P.sw[2] = 3;
    boot(); run(200); char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
    int early = 0; std::string log; double gAt = 0;
    for (int i = 0; i < 3 && !P.shots; i++) { int s = P.shots; std::string r = cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); if (P.shots > s) early++; log += ok(r) ? "cock ok, " : "cock " + r.substr(r.find("err") + 5) + ", "; if (H.b->fault) { log += "fault " + why() + ", "; cmd("{\"id\":1,\"cmd\":\"clear\"}"); }
      if (H.b->drawn()) cmd("{\"id\":1,\"cmd\":\"cal\",\"what\":\"seated\"}"); r = armFire(); if (ok(r)) { log += "fire ok, "; wait(200000); if (H.b->fault) { log += "fault " + why() + ", "; cmd("{\"id\":1,\"cmd\":\"clear\"}"); } } else log += r.substr(r.find("err") + 5) + ", "; }
    gAt = P.g; int fired = 0; for (auto& e : H.ev) if (e.find("\"FIRED\"") != std::string::npos) fired++;
    printf("%-26s springs %.0f: shots %d (in a cock %d), FIRED said %d, gear %.0f, base %s %s | %s\n", nm[k], n, P.shots, early, fired, gAt, H.b->stateName(), gb::PHASE_NAME[H.b->phase], log.substr(0, 170).c_str());
  }
}
