// the two motor wires swapped (put back the wrong way round after CALIBRATION section 2): what do the winding commands do?
#include "plant.h"
int main() {
  const char* C[] = {"{\"id\":5,\"cmd\":\"reel\",\"duty\":1.0,\"max_n\":50}", "{\"id\":5,\"cmd\":\"retrieve\"}", "{\"id\":5,\"cmd\":\"tow\",\"max_n\":40}", "{\"id\":5,\"cmd\":\"creep\",\"slack_m\":1}", "{\"id\":5,\"cmd\":\"jog\",\"dir\":-1,\"ms\":1500}", "{\"id\":5,\"cmd\":\"cock\"}"};
  for (double n : {1.0, 2.0, 3.0}) for (int k = 0; k < 6; k++) {
    fresh(); P.springs = n; P.swapped = true; P.dartIn = k == 5; P.lineM = 6; P.drum = 3; boot(); run(200);
    char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b); cmd("{\"id\":2,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}");
    H.print = n == 1 && (k == 0); std::string r; double top = 0; int tries = 0;
    for (; tries < (k == 4 ? 12 : 1) && !P.shots; tries++) { r = cmd(C[k]); uint32_t t0 = P.t; while ((P.t - t0 < 10 || !idle()) && P.t - t0 < 20000) { run(5); if (P.g < 432 && P.g > top) top = P.g; } run(400); }
    H.print = false;
    printf("springs %.0f %-52s x%d: shots %d (empty %d) first after %.1f s, gear drawn to %.0f, phase %s, fault %s\n", n, C[k] + 8, tries, P.shots, P.empty, P.shotT.empty() ? 0 : P.shotT[0] / 1000.0, top, gb::PHASE_NAME[H.b->phase], why().c_str());
  }
}
