// SW_SEATED stuck closed, or closed for 25 ms while the dart is still far away
#include "plant.h"
int main() {
  fresh(); H.print = true; P.sw[1] = 1; P.dartIn = false; P.lineM = 5; P.drum = 4; boot(); run(200); printf("-- stuck closed, dart 5 m away, three springs\n");
  cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); cmd("{\"id\":2,\"cmd\":\"retrieve\"}"); run(100); cmd("{\"id\":3,\"cmd\":\"get\",\"key\":\"line_m\"}"); cmd("{\"id\":4,\"cmd\":\"creep\",\"slack_m\":1}");
  cmd("{\"id\":5,\"cmd\":\"cock\"}"); wait(200000); printf("  gear %.0f, dart in the launcher %d\n", P.g, P.dartIn); cmd("{\"id\":6,\"cmd\":\"arm\"}"); cmd("{\"id\":7,\"cmd\":\"jog\",\"dir\":-1}"); wait(3000);
  fresh(); H.print = true; P.dartIn = false; P.lineM = 5; P.drum = 4; boot(); run(200); printf("-- one touch of 25 ms, dart still 3 m away\n");
  cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); cmd("{\"id\":2,\"cmd\":\"retrieve\"}"); while (P.lineM > 3) run(5); P.sw[1] = 1; run(25); P.sw[1] = 0; run(1000);
  printf("  state %s, really out %.1f m, the base says %.1f m\n", H.b->stateName(), P.lineM, H.b->lineM); cmd("{\"id\":3,\"cmd\":\"retrieve\"}"); wait(700000); printf("  really out %.2f m\n", P.lineM);
  printf("-- the lever sticks from the first shot on: the next cock, without a dart, three springs\n"); H.print = false;
  fresh(); boot(); run(200); cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); P.sw[1] = 1; armFire(); wait(200000); std::string r = cmd("{\"id\":2,\"cmd\":\"cock\"}"); wait(200000);
  printf("  shots %d, second cock %s, gear drawn to %.0f, dart in the launcher %d, arm %s\n", P.shots, r.c_str(), P.g, P.dartIn, cmd("{\"id\":3,\"cmd\":\"arm\"}").c_str());
}
