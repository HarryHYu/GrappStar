// CALIBRATION.md section 3b word for word ("LIMIT ... set free_a 2.5 and once more from step 3") with the motor wires swapped. Springs on: section 4 step 1 asks for that
#include "plant.h"
int main() {
  for (double n : {1.0, 2.0, 3.0}) {
    fresh(); H.print = n == 3; P.springs = n; P.swapped = true; P.dartIn = false; P.lineM = 2; P.drum = 7; boot(); run(200);
    char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
    cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}"); int k = 0; std::string r;
    for (; k < 6 && !P.shots; k++) {
      if (k == 1) cmd("{\"id\":2,\"cmd\":\"set\",\"key\":\"free_a\",\"val\":2.5}");
      cmd("{\"id\":2,\"cmd\":\"reel\",\"duty\":1.0,\"max_n\":50}"); run(3000); r = cmd("{\"id\":3,\"cmd\":\"cal\",\"what\":\"free\"}"); run(3000); cmd("{\"id\":4,\"cmd\":\"stop\"}"); run(500);
      printf("springs %.0f, reel %d: gear at %.0f, shots %d, the base says state %s phase %s\n", n, k + 1, P.g, P.shots, H.b->stateName(), gb::PHASE_NAME[H.b->phase]);
    }
    printf("springs %.0f: empty shots %d after %d reels\n", n, P.empty, k);
  }
}
