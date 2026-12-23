// the current reading is wrong in a pull on an anchored line: what is the real pull?
#include "plant.h"
int main() {
  struct M { const char* n; int mode; double v, scale; } ms[] = {{"right", 0, 0, 1}, {"reads zero", 1, 0, 1}, {"constant 10 mV", 2, .01, 1}, {"constant 50 mV", 2, .05, 1}, {"constant 150 mV", 2, .15, 1}, {"reads 60 %", 0, 0, .6}, {"reads 35 %", 0, 0, .35}};
  struct J { const char* c; double line; } js[] = {{"{\"id\":7,\"cmd\":\"tow\",\"max_n\":10}", 5}, {"{\"id\":7,\"cmd\":\"tow\",\"max_n\":15}", 5}, {"{\"id\":7,\"cmd\":\"tow\",\"max_n\":25}", 5}, {"{\"id\":7,\"cmd\":\"tow\",\"max_n\":40}", 5}, {"{\"id\":7,\"cmd\":\"retrieve\"}", 5}, {"{\"id\":7,\"cmd\":\"retrieve\"}", 1.2}, {"{\"id\":7,\"cmd\":\"creep\",\"slack_m\":0}", 5}, {"{\"id\":7,\"cmd\":\"jog\",\"dir\":-1,\"ms\":1500}", 5}};
  for (auto& m : ms) for (auto& j : js) {
    double worst = 0; std::string f, r; uint32_t dt = 0;
    for (double k : {40.0, 300.0, 1000.0}) for (int cam = 0; cam < 60; cam += 15) {
      fresh(); P.camOff = cam; P.dartIn = false; P.lineM = j.line; P.drum = 9 - j.line; P.tautAt = j.line - 0.15; P.kLine = k; P.isMode = m.mode; P.isVal = m.v; P.isScale = m.scale; boot(); run(1000);
      char b[90]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":%.1f}", j.line); cmd(b);
      r = cmd(j.c); uint32_t t0 = P.t, ka = 0; while ((P.t - t0 < 10 || !idle()) && P.t - t0 < 60000) { run(5); if (H.b->state == gb::S_CREEP && ++ka % 100 == 0) cmd("{\"id\":8,\"cmd\":\"creep\"}"); } run(300);
      if (P.peakT > worst) { worst = P.peakT; f = why(); dt = P.t - t0; }
    }
    printf("%-16s %-34s line %.1f: %s real pull up to %5.1f N%s, %.1f s, fault %s\n", m.n, j.c + 14, j.line, ok(r) ? "" : r.c_str(), worst, worst > 55 ? "  <== over 50" : "", dt / 1000.0, f.c_str());
  }
}
