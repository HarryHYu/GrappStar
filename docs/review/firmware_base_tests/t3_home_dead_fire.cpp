// SW_HOME does not close any more (broken wire): what does "fire" do after the dart has flown? Also with a motor that is up to 40 percent faster
#include "plant.h"
int main() {
  for (double sp : {1.0, 1.2, 1.4}) for (int unk = 0; unk < 2; unk++) for (double n : {1.0, 2.0, 3.0}) {
    int c = 0, second = 0, redrawn = 0, em = 0; double top = 0, late = 0;
    for (int cam = 0; cam < 60; cam += 3) {
      fresh(); P.springs = n; P.camOff = cam; P.n0 *= sp; boot(); run(200);
      char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", (int)n); cmd(b);
      cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(200000); P.sw[0] = 2;
      if (unk) { H.nvs.moving = 1; gb::sealSaved(&H.nvs); boot(); run(200); cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(200000); cmd("{\"id\":3,\"cmd\":\"cal\",\"what\":\"seated\"}"); }
      std::string r = armFire(); wait(200000); if (!P.shots) continue;
      c++; if (P.shots > 1) { second++; em += P.empty; late = (P.shotT[1] - P.shotT[0]) / 1000.0; } else if (P.g > 13.5 && P.g < 431) { redrawn++; if (P.g > top) top = P.g; }
    }
    printf("motor x%.1f %s springs %.0f: %2d fires; a second draw %2d (gear up to %.0f deg), a second shot %2d (empty %d, the last %.0f s after the first)\n", sp, unk ? "after a power cut" : "normal draw      ", n, c, redrawn, top, second, em, late);
  }
}
