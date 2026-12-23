// stopped just behind the first tooth while SW_HOME still sticks; the lever lets go 5 s later. Which command gets the base out of it?
#include "plant.h"
int main() {
  fresh(); H.print = true; P.homeSticksTo = 60; boot(); run(200); cmd("{\"id\":1,\"cmd\":\"cock\"}"); while (P.g < 18) run(5); cmd("{\"id\":2,\"cmd\":\"stop\"}"); run(5000); P.homeSticksTo = 0; run(1000);
  for (const char* j : {"{\"id\":3,\"cmd\":\"cock\"}", "{\"id\":4,\"cmd\":\"cal\",\"what\":\"rest\"}", "{\"id\":5,\"cmd\":\"cal\",\"what\":\"seated\"}", "{\"id\":6,\"cmd\":\"arm\"}", "{\"id\":7,\"cmd\":\"jog\",\"dir\":1}", "{\"id\":8,\"cmd\":\"clear\"}", "{\"id\":9,\"cmd\":\"cock\"}"}) { cmd(j); run(500); }
  printf("-- USB plug out and in\n"); boot(); run(300); cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(100000); cmd("{\"id\":5,\"cmd\":\"cal\",\"what\":\"seated\"}"); armFire(); wait(200000); printf("  shots %d\n", P.shots);
}
