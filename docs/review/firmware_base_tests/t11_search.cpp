// random search: an honest person, one broken thing at a time, power cuts, the clock near its rollover. Looks for: a shot outside "fire", the motor on after a stop,
// real pull over 55 N, FIRED without a shot, "REST" while drawn with a good SW_HOME, and a state the documents' own recipe cannot leave without a power cut
#include "plant.h"
#include <sys/wait.h>
#include <unistd.h>
#include <map>
static uint64_t s = 1;
static double R() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 11) / 9007199254740992.0; }
static int I(int n) { return (int)(R() * n); }
int main(int ac, char** av) {
  int N = 4, E = ac > 1 ? atoi(av[1]) : 150, one = ac > 2 ? atoi(av[2]) : -1;   // t11 150 [number]: only that episode, printed
  int fd[2]; if (pipe(fd)) return 1;
  for (int w = 0; w < N; w++) if (!fork()) {
    std::map<std::string, long> C; std::map<std::string, std::string> ex; std::string out;
    for (int e = w; e < E * N; e += N) {
      if (one >= 0 && e != one) continue;
      s = 88172645463325252ull ^ (e * 7919ull + 13) * 1000003ull; for (int i = 0; i < 20; i++) R();
      H.print = one >= 0; fresh(); int n = 1 + I(3); P.springs = n; P.camOff = R() * 60; P.rn = I(1 << 30) | 1; P.n0 *= 0.85 + 0.3 * R(); P.stallNm *= 0.85 + 0.4 * R(); P.tauMs = 20 + 30 * R(); P.rubNm = 0.6 * R();
      if (I(3) == 0) H.base = 0u - I(300000); int kind = I(10); uint32_t when = I(150000); boot(); run(200);
      char b[120]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", n); cmd(b);
      const char* kn[] = {"healthy", "healthy", "HOME stuck closed", "HOME stuck open", "SEATED stuck closed", "INDEX stuck closed", "INDEX stuck open", "bounce", "HOME sticky", "current zero"};
      std::string tag = kn[kind]; auto hit = [&](const std::string& k) { std::string q = k + " | " + tag + " | springs " + std::to_string(n); C[q]++; if (!ex.count(q)) ex[q] = "episode " + std::to_string(e) + " t " + std::to_string(P.t) + " g " + std::to_string((int)P.g); };
      bool in = false, over = false; int s0 = 0; size_t ev = 0; std::string lastc;
      auto look = [&]() {
        if (P.shots > s0) { if (H.b->state != gb::S_FIRE && !(H.b->state == gb::S_FAULT) ) hit("shot outside fire (" + std::string(gb::STATE_NAME[H.b->state]) + ")"); else if (H.b->state == gb::S_FAULT && lastc != "fire") hit("shot outside fire (fault, last command " + lastc + ")"); s0 = P.shots; if (P.empty) { hit("empty shot"); P.empty = 0; } }
        for (; ev < H.ev.size(); ev++) if (H.ev[ev].find("\"FIRED\"") != std::string::npos && !P.shots) hit("FIRED without a shot");
        if (P.peakT > 55 && !over) { hit("real pull over 55 N"); over = true; }
        if (!H.b->bootPending && H.b->state == gb::S_IDLE && H.b->phase == gb::PH_REST && P.g > 25 && P.g < 431 && kind != 2 && kind != 8) hit("REST while drawn");
      };
      auto go = [&](uint32_t ms) { for (uint32_t k = 0; k < ms; k += 5) { if (!in && P.t > when) { in = true; if (kind == 2) P.sw[0] = 1; if (kind == 3) P.sw[0] = 2; if (kind == 4) P.sw[1] = 1; if (kind == 5) P.sw[2] = 1; if (kind == 6) P.sw[2] = 2; if (kind == 7) P.bounce = 0.02 * R(); if (kind == 8) P.homeSticksTo = 20 + R() * 180; if (kind == 9) P.isMode = 1; } run(5); look(); } };
      auto say = [&](const char* nm, const std::string& j) { lastc = nm; std::string r = cmd(j); look(); return r; };
      for (int k = 0; k < 60; k++) {
        bool home = P.home(); double x = R(); C["commands"]++;
        if (H.b->fault && R() < .7) { say("clear", "{\"id\":1,\"cmd\":\"clear\"}"); if (home && !P.dartIn && R() < .7) say("rest", "{\"id\":1,\"cmd\":\"cal\",\"what\":\"rest\"}"); }
        if (P.dartIn && x < .30) { say("cock", "{\"id\":1,\"cmd\":\"cock\"}"); go(R() < .7 ? 95000 : I(60000)); }
        else if (x < .50) { if (H.b->drawn() && P.dartIn) say("seated", "{\"id\":1,\"cmd\":\"cal\",\"what\":\"seated\"}"); lastc = "arm"; std::string r = armFire(); if (ok(r)) lastc = "fire"; look(); if (ok(r)) { C["fires"]++; go(R() < .8 ? 125000 : I(20000)); } }
        else if (x < .60) { say("stop", "{\"id\":1,\"cmd\":\"stop\"}"); go(5); if (P.dir) hit("motor on after stop"); go(I(2000)); }
        else if (x < .70 && !P.dartIn) { if (R() < .5) P.tautAt = P.lineM - R(); else P.tautAt = -1; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":%.2f}", P.lineM > 0 ? P.lineM : 0); cmd(b); snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"tow\",\"max_n\":%d}", 5 + I(45)); say("tow", b); go(I(30000)); }
        else if (x < .78 && !P.dartIn) { say("retrieve", "{\"id\":1,\"cmd\":\"retrieve\"}"); go(I(20000)); say("stop", "{\"id\":1,\"cmd\":\"stop\"}"); }
        else if (x < .84) { snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"jog\",\"dir\":%d,\"ms\":%d}", I(2) ? 1 : -1, 100 + I(1400)); say("jog", b); go(I(2500)); }
        else if (x < .88) { P.dir = 0; P.on = false; run(200); P.on = true; C["power cuts"]++; lastc = "boot"; boot(); go(300); }
        else if (P.g > 431.9 || P.g < 6) { if (H.b->state == gb::S_IDLE && !P.dartIn && P.home()) { P.dartIn = true; P.slackMm = 0; P.drum = 9; P.tautAt = -1; P.peakT = 0; over = false; go(500); } }
        else go(I(500));
        if (P.shots && P.g > 13.5 && P.g < 425 && !P.dartIn && kind != 9 && H.b->state != gb::S_JOG && !H.b->moving()) C["seen: drawn without a dart"]++;
      }
      C["shots"] += P.shots; C["episodes"]++; C["machine seconds"] += P.t / 1000;
      // the way out, by the documents: repair the broken thing, no power cut
      for (int& q : P.sw) q = 0; P.bounce = 0; P.homeSticksTo = 0; P.isMode = 0; in = true; kind = 0; when = ~0u; lastc = "recipe"; go(1500); int s1 = P.shots; bool good = false;
      for (int k = 0; k < 4 && !good; k++) {
        cmd("{\"id\":1,\"cmd\":\"stop\"}"); go(1500); if (P.home()) cmd("{\"id\":1,\"cmd\":\"cal\",\"what\":\"rest\"}"); cmd("{\"id\":1,\"cmd\":\"clear\"}"); go(500);
        if (P.home()) { P.dartIn = true; P.slackMm = 0; P.drum = 9; } else P.dartIn = true;
        P.tautAt = -1; go(300); cmd("{\"id\":1,\"cmd\":\"cock\"}"); go(130000); cmd("{\"id\":1,\"cmd\":\"cal\",\"what\":\"seated\"}"); std::string r = armFire(); lastc = "fire"; if (ok(r)) go(125000); good = P.shots > s1 && H.b->state == gb::S_IDLE;
      }
      if (!good) hit("the recipe did not get it out: " + why());
    }
    for (auto& q : C) out += std::to_string(q.second) + "\t" + q.first + "\t" + ex[q.first] + "\n";
    std::string part = out; size_t k = 0; FILE* f = fdopen(fd[1], "w"); while (k < part.size()) { size_t l = part.find('\n', k) + 1; fwrite(part.data() + k, 1, l - k, f); fflush(f); k = l; } fclose(f); _exit(0);
  }
  close(fd[1]); FILE* f = fdopen(fd[0], "r"); char l[600]; std::map<std::string, long> C; std::map<std::string, std::string> ex;
  while (fgets(l, sizeof l, f)) { char* a = strtok(l, "\t"); char* k = strtok(nullptr, "\t\n"); char* x = strtok(nullptr, "\n"); if (!k) continue; C[k] += atol(a); if (x) ex[k] = x; }
  while (wait(nullptr) > 0) {}
  for (auto& q : C) printf("%9ld  %s   %s\n", q.second, q.first.c_str(), ex[q.first].c_str());
}
