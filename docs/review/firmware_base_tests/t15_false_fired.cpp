// SW_HOME closes for good during "fire" although the launcher is still drawn (pinched wire): does the base say FIRED and RESET ok with the dart still loaded?
#include "plant.h"
int main() {
  int all = 0, lie = 0;
  for (double n : {1.0, 2.0, 3.0}) {
    int c = 0, fired = 0, reset = 0, rest = 0, shot = 0; double lo = 999, hi = 0;
    for (uint32_t at = 100; at < 12000; at += 300) for (int cam = 0; cam < 60; cam += 20) {
      fresh(); H.print = n == 1 && at == 1000 && cam == 0; P.springs = n; P.camOff = cam; boot(); run(200); char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
      cmd("{\"id\":2,\"cmd\":\"cock\"}"); wait(200000); armFire(); run(at); if (P.shots) continue; P.sw[0] = 1; size_t e0 = H.ev.size(); wait(200000); run(2000); c++;
      if (P.shots) { shot++; continue; }
      bool f = false, r = false; for (size_t i = e0; i < H.ev.size(); i++) { if (H.ev[i].find("\"FIRED\"") != std::string::npos) f = true; if (H.ev[i].find("\"RESET\"") != std::string::npos) r = true; }
      fired += f; reset += r; if (H.b->state == gb::S_IDLE && H.b->phase == gb::PH_REST) { rest++; if (P.g < lo) lo = P.g; if (P.g > hi) hi = P.g; }
    }
    all += c; lie += rest; printf("springs %.0f: %3d fires with the contact closing early; flown anyway %3d; NOT flown: FIRED said %3d, RESET ok said %3d, base at rest while drawn %3d (gear %.0f to %.0f)\n", n, c, shot, fired, reset, rest, lo, hi);
  }
  printf("total: %d times \"REST\" with a loaded launcher in %d\n", lie, all);
}
