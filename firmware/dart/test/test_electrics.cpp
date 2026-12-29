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
  section("the leg swung by hand, folded with '@' until it stops by itself, then /auto and /release");
  { fresh(); P.physV = true; P.railV = 8.0f; P.pose(175, 1); run(500);
    for (int i = 0; i < 60 && P.inv; i++) { K.key('2', 350, NOW); run(150); }
    K.stop(NOW, false); run(700); bool over = !P.inv;
    for (int i = 0; i < 60 && !logged("stalled: leg"); i++) { K.key('@', 350, NOW); run(150); }
    run(1000); double k0 = P.kick, cnt = K.kickPos; const char* arm = K.arm(true, false, NOW); K.stop(NOW); K.startAuto(NOW); run(60000);
    char b[160]; snprintf(b, sizeof b, "over %d, leg at %.0f (count %.0f), arm: %s, fault '%s', %s", over, k0, cnt, arm ? arm : "yes", faultName(K.fault), ph().c_str());
    CHECK(over && k0 == 0 && !arm && K.fault == F_NONE && ph() == "ANCHORED", b); }
  section("on its back, a weak leg motor stands just under the stall line");
  { fresh(); P.pose(175, 1); P.flipFails = true; K.io.current_mA = []() { return P.total() * (P.mdir[KICK] ? 0.85f : 1.f); };
    run(500); K.startAuto(NOW); run(200000); int moves = K.rightN; std::string f = faultName(K.fault); K.io.current_mA = cur;
    K.stop(NOW); K.startRelease(NOW); run(30000);
    char b[160]; snprintf(b, sizeof b, "%d moves, fault '%s', then release: fault '%s', seq %s, leg at %.0f", moves, f.c_str(), faultName(K.fault), seqName(K.seq), P.kick);
    CHECK(f == "NOT_UPRIGHT" && K.seq == RELEASED && P.kick == 0, b); }
  section("the battery contact opens while the leg is out: power-on, then STOP, RELEASE, AUTO");
  { fresh(); P.pose(175, 1); run(500); K.startAuto(NOW); while (P.kick < 2300 && NOW < 20000) run(5);
    for (int m = 0; m < 4; m++) P.mdir[m] = 0; auto io = K.io; K = Kedge(); K.io = io; K.boot(F_NONE, NOW, true); run(1000);
    K.stop(NOW); K.startRelease(NOW); run(30000); double k = P.kick; std::string sq = seqName(K.seq);
    K.startAuto(NOW); bool both = false; for (int i = 0; i < 10000; i++) { run(5); both |= P.kick > 200 && P.mdir[DEPLOY] > 0; }
    char b[160]; snprintf(b, sizeof b, "after the release (%s) the leg is at %.0f; arms driven with the leg out: %d; %s", sq.c_str(), k, both, ph().c_str());
    CHECK(sq == "released" && k == 0 && !both, b); }
  printf("\n%s (%d checks, %d failed)\n", fails ? "FAILED" : "ALL PASS", checks, fails);
  return fails ? 1 : 0;
}
