// CALIBRATION.md section 4: "free the drum" (jog 1, 800 ms, "still stiff: once more with 300") before every pull. Every one can move the big gear on a little; SW_HOME opens at 13.5
#include "plant.h"
int main() {
  for (int extra = 0; extra < 2; extra++) for (double sp : {0.9, 1.0, 1.2}) {
    fresh(); H.print = false; P.springs = 3; P.n0 *= sp; boot(); run(200);
    cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(200000); armFire(); wait(200000);     // a normal shot first: the gear rests where the program leaves it
    P.dartIn = false; P.lineM = 6; cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}"); cmd("{\"id\":2,\"cmd\":\"reel\",\"max_n\":50}"); run(6000); cmd("{\"id\":3,\"cmd\":\"stop\"}"); run(500);   // section 3b
    P.lineM = 5; cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}"); printf("motor x%.1f %s: gear at rest %.1f |", sp, extra ? "800 + 300 ms" : "800 ms", P.g > 432 ? P.g - 553.8 : P.g); std::string r; int k = 0;
    for (; k < 12; k++) {
      cmd("{\"id\":4,\"cmd\":\"jog\",\"dir\":1,\"ms\":800}"); wait(3000); if (extra) { cmd("{\"id\":4,\"cmd\":\"jog\",\"dir\":1,\"ms\":300}"); wait(3000); }
      double g = P.g > 432 ? P.g - 553.8 : P.g; printf(" %.1f", g); if (H.b->phase != gb::PH_REST) break;
      P.lineM = 5; P.tautAt = 4.7; P.kLine = 200; cmd("{\"id\":5,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4.8}"); r = cmd("{\"id\":7,\"cmd\":\"tow\",\"max_n\":25}"); wait(60000); cmd("{\"id\":8,\"cmd\":\"stop\"}"); run(500);
    }
    printf(" | after %d times: phase %s, fault %s", k + 1, gb::PHASE_NAME[H.b->phase], why().c_str());
    printf("; then tow %s; retrieve %s; arm %s; cal rest %s\n", cmd("{\"id\":7,\"cmd\":\"tow\",\"max_n\":25}").substr(8, 40).c_str(), cmd("{\"id\":7,\"cmd\":\"retrieve\"}").substr(8, 40).c_str(), cmd("{\"id\":7,\"cmd\":\"arm\"}").substr(8, 40).c_str(), cmd("{\"id\":7,\"cmd\":\"cal\",\"what\":\"rest\"}").substr(8, 40).c_str());
  }
}
