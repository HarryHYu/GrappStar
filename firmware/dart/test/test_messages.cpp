// Messages that get lost between the dart and whoever talks to it over WiFi (logic only, no plant).
//   g++ -std=c++17 -Wall -Wextra -I../kedge_dart -o test_messages test_messages.cpp && ./test_messages
#include "kedge_logic.h"
#include <cstdio>
#include <string>
using namespace kedge;

static int fails = 0;
static void check(bool ok, const char* msg) { printf("%s %s\n", ok ? "ok:  " : "FAIL:", msg); if (!ok) fails++; }

static Kedge K; static uint32_t NOW = 0; static int DIR[NMOT];
static void run(uint32_t ms) { for (uint32_t e = NOW + ms; NOW < e; NOW += 5) { if (NOW % 10 == 0) K.onAccel(1.0f, NOW); K.tick(NOW); } }
static std::string status() { static char b[1600]; K.status(b, sizeof b, 0, 0, NOW, 7.6f, "poweron"); return b; }
static bool has(const char* s) { return status().find(s) != std::string::npos; }

int main() {
  K.io = {[](int m, int d, int duty) { DIR[m] = duty ? d : 0; }, []() -> float { return DIR[DEPLOY] || DIR[KICK] || DIR[DRILLS] ? 90.f : 0.f; },
          []() -> float { return 7.6f; }, [](const char*) {}, nullptr, nullptr, nullptr};
  K.inaOk = K.imuOk = true; K.boot(F_NONE, NOW); run(1000);

  // RELEASE from a phone before the shot (arms already folded), the phone goes away, somebody loads the dart and arms it
  check(!K.startRelease(NOW), "RELEASE starts"); K.watchLink(NOW); run(3500);
  check(!K.seqRunning() && has("\"link_stopped\":\"release: drills out\""), "3 s without a word: stopped, and it says so");
  check(!K.arm(true, false, NOW) && has("\"phase\":\"ARMED\""), "armed for the shot");
  // the page says "press AUTO or RELEASE" as long as the note is there: the arms would swing out in the launcher
  check(has("\"link_stopped\":null"), "ARM clears the note of the stopped step");

  printf("%s\n", fails ? "FAILURES" : "ALL PASS");
  return fails ? 1 : 0;
}
