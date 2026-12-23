// after the fault "SW_INDEX edge overdue": can anything get the base going again without pulling the USB plug?
#include "plant.h"
static void t(const char* j) { int s = H.ev.size(); std::string r = cmd(j); uint32_t a = P.t; double th = P.th; wait(4000); bool f = false; for (size_t i = s; i < H.ev.size(); i++) if (H.ev[i].find("FAULT") != std::string::npos) f = true;
  printf("  %-48s %s, shaft turned %.1f deg%s\n", j + 8, ok(r) ? "ok" : r.c_str(), fabs(P.th - th), f ? (" -> FAULT again, after " + std::to_string(P.t - a - 400) + " ms: " + why()).c_str() : ""); }
// what a person does first: clear and once more, until the loose plug is found
static void TRY(const char* j) { for (int i = 0; i < 3; i++) { cmd("{\"id\":3,\"cmd\":\"clear\"}"); t(j); } printf("  -- plug back on\n"); }
int main() {
  for (int late : {0, 5000}) {
    printf("BENCH_TEST part 1, steps 5, 7 and 8, bare motor; the wire touched %s after the fault\n", late ? "5 s" : "0.4 s");
    fresh(); P.sw[0] = P.sw[1] = 1; P.sw[2] = 2; P.springs = 0; P.dartIn = false; P.lineM = 50; boot(); run(1000);
    for (int i = 0; i < 9 && !H.b->fault; i++) { cmd("{\"id\":1,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"); wait(3000); }
    run(late); P.sw[2] = 1; run(1000); P.sw[2] = 2; run(1000);
    for (int i = 0; i < 3; i++) { cmd("{\"id\":3,\"cmd\":\"clear\"}"); t("{\"id\":1,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"); }
  }
  printf("assembled base, three springs, half drawn: the plug of SW_INDEX comes off in a take-up, fault, plug back on (contact good again)\n");
  fresh(); boot(); run(200); cmd("{\"id\":1,\"cmd\":\"cock\"}"); run(30000); while (H.b->w.outDir != -1) run(5); P.sw[2] = 2; while (!H.b->fault && P.t < 100000) run(5); TRY("{\"id\":1,\"cmd\":\"cock\"}");
  printf("  %.1f s %s, gear %.0f, last run %s\n", P.t / 1000.0, why().c_str(), P.g, H.b->predDir < 0 ? "backward" : "forward"); run(5000); P.sw[2] = 0; run(3000);
  for (int i = 0; i < 2; i++) { cmd("{\"id\":3,\"cmd\":\"clear\"}"); t("{\"id\":1,\"cmd\":\"cock\"}"); cmd("{\"id\":3,\"cmd\":\"stop\"}"); run(500); cmd("{\"id\":3,\"cmd\":\"clear\"}"); t("{\"id\":1,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"); cmd("{\"id\":3,\"cmd\":\"clear\"}"); t("{\"id\":1,\"cmd\":\"jog\",\"dir\":1,\"ms\":500}"); cmd("{\"id\":1,\"cmd\":\"cal\",\"what\":\"seated\"}"); t("{\"id\":1,\"cmd\":\"arm\"}"); }
  printf("the same in a tow with the dart out\n");
  fresh(); P.dartIn = false; P.lineM = 5; P.drum = 4; boot(); run(200); cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); cmd("{\"id\":1,\"cmd\":\"retrieve\"}"); run(5000); P.sw[2] = 2; while (!H.b->fault && P.t < 60000) run(5); TRY("{\"id\":1,\"cmd\":\"retrieve\"}"); run(5000); P.sw[2] = 0; run(3000);
  for (const char* j : {"{\"id\":1,\"cmd\":\"retrieve\"}", "{\"id\":1,\"cmd\":\"tow\",\"max_n\":20}", "{\"id\":1,\"cmd\":\"creep\",\"slack_m\":1}", "{\"id\":1,\"cmd\":\"jog\",\"dir\":1,\"ms\":500}", "{\"id\":1,\"cmd\":\"cock\"}"}) { cmd("{\"id\":3,\"cmd\":\"clear\"}"); t(j); cmd("{\"id\":3,\"cmd\":\"stop\"}"); run(500); }
}
