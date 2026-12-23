// What does the real launcher program do when the winch collar stays in the drum? Plant: sim.h with the jam added by build.py.
#define main base_main
#include "test_base.cpp"
#undef main
static const char* PH[] = {"REST", "COCKING", "COCKED", "FIRING", "RESETTING"};
static size_t seen = 0;
static void say(Rig& R, const char* what) {
  printf("  %-34s program: %-6s %-9s | truth: %s %3.0f mm drawn, line %s, big gear %.0f\n", what, gb::STATE_NAME[R.B.state], PH[R.B.phase],
         S.hung ? "SLED HANGS ON THE LINE" : S.carriageHome() ? "sled at the front," : "sled on the gear,", S.hung ? S.hang * 1000 : S.carriageTravel() * 1000, S.dartIn ? (S.slack > 0.002 ? (std::to_string((int)(S.slack * 1000)) + " mm loose").c_str() : "tight") : "out", S.cockPh);
  for (; seen < S.out.size(); seen++) if (S.out[seen].find("\"evt\"") != std::string::npos && S.out[seen].find("SWITCH\"") == std::string::npos) printf("        screen: %s\n", S.out[seen].c_str());
}
static std::string C(Rig& R, const std::string& cmd, uint32_t ms = 130000) { std::string r = R.cmd("{\"id\":9," + cmd + "}"); printf("  > %s  ->  %s\n", cmd.c_str(), r.c_str()); R.run(50); R.waitRest(ms); R.run(1500); return r; }
static bool fireNow(Rig& R) { std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); size_t p = r.find("\"token\":"); if (p == std::string::npos) { printf("  > arm  ->  %s\n", r.c_str()); return false; }
  long tok = atol(r.c_str() + p + 8); r = R.cmd("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"); printf("  > arm, fire  ->  %s\n", r.c_str()); R.run(50); R.waitRest(130000); R.run(1500); return true; }
// ways out, each from the same place: the sled hangs after a shot with a jammed collar
static void waysOut() {
  struct W { const char* nm; std::vector<std::string> c; };
  std::vector<W> ws = {{"clear, fire", {"clear", "FIRE"}}, {"clear, cock, fire", {"clear", "cock", "FIRE"}}, {"clear, cal seated, cock, fire", {"clear", "SEATED", "cock", "FIRE"}}, {"stop, cock, fire", {"stop", "cock", "FIRE"}}, {"clear, cal rest, cock", {"clear", "REST", "cock"}}};
  for (int n = 1; n <= 3; n++) for (auto& w : ws) {
    Rig R; S.setSprings(n); R.cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":" + std::to_string(n) + "}"); R.run(200);
    R.cmd("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(130000); S.jam = true; if (!R.B.ready()) { printf("  not ready\n"); continue; }
    auto fire = [&](std::string& e) { std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); size_t p = r.find("\"token\":"); if (p == std::string::npos) { e = r.substr(r.find("err")); return; }
      r = R.cmd("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(atol(r.c_str() + p + 8)) + "}"); R.run(50); R.waitRest(130000); R.run(1500); e = "ran"; };
    std::string e; fire(e); double h0 = S.hang * 1000; printf("\n%d spring(s), %-32s start: hangs at %.0f mm%s\n", n, w.nm, h0, S.hung ? "" : " (NOT HUNG)");
    for (int k = 0; k < 12 && S.hung && !S.met; k++) { std::string line;
      for (auto& c : w.c) { std::string r; if (c == "FIRE") fire(r); else { r = R.cmd(c == "SEATED" ? "{\"id\":9,\"cmd\":\"cal\",\"what\":\"seated\"}" : c == "REST" ? "{\"id\":9,\"cmd\":\"cal\",\"what\":\"rest\"}" : "{\"id\":9,\"cmd\":\"" + c + "\"}"); R.run(50); R.waitRest(130000); R.run(1000); size_t q = r.find("err"); r = q == std::string::npos ? "ok" : r.substr(q); }
        line += c + ":" + r + "  "; }
      printf("   round %d: %s| %s at %.0f mm, program %s %s %s\n", k + 1, line.c_str(), S.hung ? "hangs" : "sled down,", S.hang * 1000, gb::STATE_NAME[R.B.state], PH[R.B.phase], R.B.fault ? R.B.faultWhy : "");
      if (k > 1 && fabs(S.hang * 1000 - h0) < 1) { printf("   no progress\n"); break; } h0 = S.hang * 1000; }
    if (S.met) printf("   stopped here: the big gear's teeth came round to the hanging sled, the model ends\n");
  }
}
// where does the program stop (READY), and does the first take-ups' length give a jammed collar away?
static void stops() {
  for (int n = 1; n <= 3; n++) { std::vector<double> v; double good[2] = {0, 0}, bad[2] = {1e9, 1e9}; int early[2] = {0, 0}, runs[2] = {0, 0}; std::vector<double> all[2];
    for (int jam = 0; jam < 2; jam++) for (int k = 0; k < 40; k++) {
      Rig R; S.setSprings(n); S.rnd = 1000 + 77 * k; S.camOff = (k * 23) % 60; S.lockDeg = (k % 4) * 1.0; S.backDeg = (k % 3) * 1.0; S.dogMax = (k % 5) * 4.75; S.noiseA = 0.05;
      R.cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":" + std::to_string(n) + "}"); R.run(200);
      if (k % 2) { R.cmd("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(130000); R.fire(); S = S; if (S.shots) { S.dartIn = true; S.slack = 0; S.lineOut = 0; S.loose = 0; S.onSpool = S.c.lineTotalM; R.run(500); } }
      if (jam) { S.jam = true; S.clutch = 1; }
      R.cmd("{\"id\":1,\"cmd\":\"cock\"}"); R.run(20); int st = -1; double w = 0, s0 = 0; std::vector<double> ex;
      for (uint32_t i = 0; i < 130000 && !R.rest(); i += 5) { R.tick(); if (R.B.segDir == R.B.c.reelDir && R.B.segRuns()) { st = R.B.steps; w = R.B.m.wound * R.B.mmPerWind(); s0 = R.B.m.slack0; } else if (st >= 0) { ex.push_back(w - s0); st = -1; } }
      if (!jam && R.B.ready()) v.push_back(S.cockPh);
      runs[jam]++; int row = 0; for (size_t i = 1; i < ex.size(); i++) all[jam].push_back(ex[i]);
      for (size_t i = 5; i < ex.size() && i < 9; i++) if ((ex[i] + ex[i-1] + ex[i-2] + ex[i-3] + ex[i-4]) / 5 > 8.0) { early[jam]++; break; }   // five take-ups in a row, on average over 8 mm, within the first nine
    }
    std::sort(v.begin(), v.end()); if (v.empty()) { printf("%d springs: never READY\n", n); continue; }
    printf("%d spring(s): READY %zu of 40, big gear at %.0f to %.0f deg (middle %.0f), so the shot comes after %.0f to %.0f deg more\n", n, v.size(), v.front(), v.back(), v[v.size() / 2], 431.9 - v.back(), 431.9 - v.front());
    for (int j = 0; j < 2; j++) { auto& a = all[j]; std::sort(a.begin(), a.end()); if (a.size()) printf("    collar %s: a take-up winds %.1f / %.1f / %.1f mm more than the draw made loose (10 %% / middle / 90 %%); alarm (five on average over 8 mm, in the first nine steps) in %d of %d draws\n", j ? "JAMMED" : "free  ", a[a.size() / 10], a[a.size() / 2], a[a.size() * 9 / 10], early[j], runs[j]); }
  }
}
// the motor's two wires swapped: every command from rest and from a drawn launcher
static void revWiper(int d, int u) { simWiper(-d, u); }
static void swapped() {
  for (int n = 1; n <= 3; n++) for (int drawn = 0; drawn < 2; drawn++) for (std::string c : {"\"cmd\":\"cock\"", "\"cmd\":\"jog\",\"dir\":1,\"ms\":1500", "\"cmd\":\"jog\",\"dir\":-1,\"ms\":1500", "\"cmd\":\"reel\",\"duty\":0.5", "\"cmd\":\"tow\",\"max_n\":10", "\"cmd\":\"creep\",\"slack_m\":0.5"}) {
    int shots = 0, tries = 0; double mx = 0; std::string last;
    for (int k = 0; k < 20; k++) { Rig R; S.setSprings(n); S.camOff = (k * 17) % 60; R.cmd("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":" + std::to_string(n) + "}"); R.run(200);
      if (drawn) { R.cmd("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(130000); }
      R.B.io.wiper = revWiper; int s0 = S.shots; for (int j = 0; j < 3; j++) { std::string r = R.cmd("{\"id\":9," + c + "}"); if (j == 0 && k == 0) last = r.find("err") == std::string::npos ? "accepted" : r.substr(r.find("err")); R.run(50); R.waitRest(20000); if (R.B.state == gb::S_FAULT && k == 0 && j == 0) last += std::string(", then: ") + R.B.faultWhy; R.cmd("{\"id\":9,\"cmd\":\"stop\"}"); R.run(800); R.cmd("{\"id\":9,\"cmd\":\"clear\"}"); }
      tries++; shots += S.shots > s0; mx = fmax(mx, S.carriageTravel() * 1000); }
    printf("%d spring(s), %s, %-34s shots in %d of %d, sled at most %3.0f mm back   %s\n", n, drawn ? "DRAWN  " : "at rest", c.c_str() + 6, shots, tries, mx, last.c_str()); }
}
int main(int argc, char** argv) {
  if (argc > 1 && !strcmp(argv[1], "swapped")) { swapped(); return 0; }
  if (argc > 1 && !strcmp(argv[1], "stops")) { stops(); return 0; }
  if (argc > 1 && !strcmp(argv[1], "ways")) { waysOut(); return 0; }
  std::string only = argc > 1 ? argv[1] : "";
  for (int n = 1; n <= 3; n++) for (std::string mode : {"before", "fire"}) {
    if (!only.empty() && only != mode + std::to_string(n)) continue;
    printf("\n=== %d spring%s, collar jams %s\n", n, n > 1 ? "s" : "", mode == "before" ? "BEFORE the draw (after an old pull)" : "at the last take-up of the shot"); seen = 0;
    Rig R; S.setSprings(n); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":" + std::to_string(n) + "}"); R.run(200); seen = S.out.size();
    if (mode == "before") { S.clutch = 1; S.jam = true; }
    C(R, "\"cmd\":\"cock\""); say(R, "after cock");
    if (mode == "fire") S.jam = true;
    for (int k = 0; k < 8; k++) {
      bool f = fireNow(R); say(R, "after fire");
      if (S.falls && k == 0) printf("        (at the release the sled fell %.0f mm into the line)\n", S.fall * 1000);
      if (S.carriageHome()) break;
      C(R, "\"cmd\":\"clear\""); if (!f) break;
    }
    if (S.hung) { for (std::string w : {"\"cmd\":\"jog\",\"dir\":1,\"ms\":1500", "\"cmd\":\"cock\"", "\"cmd\":\"clear\"", "\"cmd\":\"reel\",\"duty\":0.5", "\"cmd\":\"jog\",\"dir\":-1,\"ms\":1500", "\"cmd\":\"cock\""}) { C(R, w); say(R, ""); } }
    printf("  END: sled %s; shots with the drum locked %d; gear met a hanging sled: %s\n", S.hung ? "still hangs" : S.carriageHome() ? "at the front" : "on the gear", S.lockedShots, S.met ? "YES" : "no");
  }
}
