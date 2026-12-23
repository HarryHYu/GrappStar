// commands twice, late and garbled, at a launcher that is READY
#include "plant.h"
static uint64_t z = 88172645463325252ull; static uint32_t R() { z ^= z << 13; z ^= z >> 7; z ^= z << 17; return (uint32_t)(z >> 20); }
int main() {
  auto ready = [] { fresh(); boot(); run(200); cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(200000); };
  auto tok = [] { std::string r = cmd("{\"id\":1,\"cmd\":\"arm\"}"); return r.substr(r.find("\"token\":") + 8, 6); };
  ready(); printf("ready %d\n", H.b->ready());
  for (int ms : {2900, 3100}) { std::string t = tok(); run(ms); printf("fire %d ms after arm: %s\n", ms, cmd("{\"id\":2,\"cmd\":\"fire\",\"token\":" + t + "}").c_str()); cmd("{\"id\":3,\"cmd\":\"stop\"}"); run(1000); cmd("{\"id\":1,\"cmd\":\"cock\"}"); wait(60000); }
  std::string t = tok(), f = "{\"id\":2,\"cmd\":\"fire\",\"token\":" + t + "}"; cmd(f); printf("fire twice: %s", cmd(f).c_str()); cmd("{\"id\":3,\"cmd\":\"stop\"}"); run(1000); printf(", the same line again after stop: %s\n", cmd(f).c_str());
  const char* base[] = {"{\"id\":1,\"cmd\":\"cock\"}", "{\"id\":2,\"cmd\":\"fire\",\"token\":123456}", "{\"id\":3,\"cmd\":\"jog\",\"dir\":1,\"ms\":500}", "{\"id\":4,\"cmd\":\"tow\",\"max_n\":40}", "{\"id\":5,\"cmd\":\"set\",\"key\":\"springs\",\"val\":2}", "{\"id\":6,\"cmd\":\"status\"}", "{\"id\":7,\"cmd\":\"cal\",\"what\":\"seated\"}"};
  long n = 0, okN = 0, badRep = 0, moved = 0; ready(); int s0 = P.shots;
  for (int i = 0; i < 600000; i++) {
    std::string l = base[R() % 7]; int k = 1 + R() % 4;
    while (k--) { size_t p = R() % l.size(); switch (R() % 4) { case 0: l[p] = (char)R(); break; case 1: l.erase(p, 1 + R() % 5); break; case 2: l.insert(p, 1, (char)R()); break; default: l += l.substr(p); } if (l.empty()) l = "{"; }
    if (l.size() > 257) l.resize(257);
    std::string r = cmd(l); n++; if (ok(r)) okN++; if (r.empty() || r[0] != '{' || r.back() != '}' || r.size() > 256) badRep++; if (i % 50 == 0) run(5); if (H.b->state == gb::S_FIRE) moved++;
  }
  printf("%ld garbled lines: %ld accepted, %ld replies broken, fires begun %ld, shots %d\n", n, okN, badRep, moved, P.shots - s0);
}
