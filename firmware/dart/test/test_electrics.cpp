// Electrics checks of the KEDGE dart logic: speed keys, weak motors, wires, power cuts. Uses the plant model of test_logic.cpp.
//   g++ -std=c++17 -O1 -I../kedge_dart -o test_electrics test_electrics.cpp && ./test_electrics
#define main test_logic_main
#include "test_logic.cpp"
#undef main

int main() {
  section("speed turned down with '-', then /auto");
  for (int s : {50, 100, 155, 205}) {
    fresh(); while (K.spd > s) K.key('-', 0, NOW);
    run(500); K.startAuto(NOW); run(50); int d = P.duty[DEPLOY]; run(20000);
    char b[120]; snprintf(b, sizeof b, "speed %d: the arms start at full duty (%d), fault '%s', %s", K.spd, d, faultName(K.fault), ph().c_str());
    CHECK(d == 255 && K.fault == F_NONE && ph() == "ANCHORED", b);
  }
  printf("\n%s (%d checks, %d failed)\n", fails ? "FAILED" : "ALL PASS", checks, fails);
  return fails ? 1 : 0;
}
