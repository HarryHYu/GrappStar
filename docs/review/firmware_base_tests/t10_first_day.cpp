// the bench sheets word for word, and what a person types: BENCH_TEST part 1 steps 5 to 9, and the line reader of grappstar_base.ino (loop()) with a "stop" that is not perfect
#include "plant.h"
static char line[gb::JSON_MAX_LINE + 2]; static int lineLen = 0; static bool lineOver = false; static std::string last;
static void serial(const std::string& s) {     // copied from grappstar_base.ino loop() and handleLine()
  for (char ch : s) {
    if (ch == '\n' || ch == '\r') {
      if (lineLen > 0 || lineOver) { line[lineLen < (int)sizeof line ? lineLen : (int)sizeof line - 1] = 0; char rep[300];
        if (lineOver) snprintf(rep, sizeof rep, "{\"id\":null,\"ok\":false,\"err\":\"TOO_LONG\"}"); else H.b->handleLine(line, lineLen, rep, sizeof rep); last = rep; }
      lineLen = 0; lineOver = false; continue;
    }
    if (lineLen < gb::JSON_MAX_LINE) line[lineLen++] = ch; else lineOver = true;
  }
}
int main() {
  // part 1: bare motor, 21 and 41 joined to GND, nothing on 40
  fresh(); H.print = true; P.sw[0] = P.sw[1] = 1; P.sw[2] = 2; P.springs = 0; P.dartIn = false; P.lineM = 50; boot(); run(1000);
  for (int i = 0; i < 6 && !H.b->fault; i++) { double a = H.b->idx.deg; cmd("{\"id\":1,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"); wait(3000); printf("  wiper_deg moved %.0f\n", H.b->idx.deg - a); }
  P.sw[2] = 1; run(300); P.sw[2] = 2; run(300); cmd("{\"id\":3,\"cmd\":\"clear\"}"); cmd("{\"id\":1,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"); wait(3000);
  H.print = false;
  const char* W[] = {"{\"id\":9,\"cmd\":\"stop\"}", "stop", "{\"id\":9,\"cmd\":\"STOP\"}", "{\"id\":9,\"cmd\":stop}", "{\xe2\x80\x9cid\xe2\x80\x9d:9,\xe2\x80\x9c" "cmd\xe2\x80\x9d:\xe2\x80\x9cstop\xe2\x80\x9d}", "{\"id\":9,\"cmd\":\"stop\"", "GLUE"};
  for (auto w : W) {
    fresh(); P.springs = 3; boot(); run(200); cmd("{\"id\":3,\"cmd\":\"cock\"}"); wait(200000); armFire(); run(2000); uint32_t t0 = P.t; lineLen = 0; lineOver = false;
    if (!strcmp(w, "GLUE")) { serial("{\"id\":44,\"cmd\":\"pi"); run(50); serial("{\"id\":9,\"cmd\":\"stop\"}\n"); } else serial(std::string(w) + "\n");   // GLUE: the host program died in the middle of a line, the next one sends stop
    std::string a = last; wait(60000); printf("2 s after fire: %-34s answer %-46s shots %d%s\n", w, a.c_str(), P.shots, P.shots ? (" , " + std::to_string((P.shotT[0] - t0) / 1000) + " s after the stop").c_str() : "");
  }
}
