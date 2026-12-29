// PC tests of the dart logic, one lens: timing (old readings, order of events).
//   cd firmware/dart/test && g++ -std=c++17 -O1 -Wall -I../kedge_dart -o test_timing test_timing.cpp && ./test_timing
#include "kedge_logic.h"
#include <cstdio>
#include <functional>
#include <string>
using namespace kedge;

static int bad = 0;
#define CHECK(c, what) do { bool ok_ = (c); printf("%s %s\n", ok_ ? "ok  " : "FAIL", what); if (!ok_) bad++; } while (0)

static Kedge K;
static uint32_t NOW = 0;
static int DIRS[NMOT] = {0, 0, 0, 0};
static double pods = 0, leg = 0;                      // ms of travel
static int noted = -1;                                // the last word of Io::noteFlight
static std::function<void(float a[3])> IMU;           // the accelerometer now, m/s^2, chip axes

static float current() {
  float ma = 0;
  if (DIRS[DEPLOY]) ma += (DIRS[DEPLOY] > 0 ? pods >= 1550 : pods <= 0) ? 185 : 30;
  if (DIRS[KICK]) ma += (DIRS[KICK] > 0 ? leg >= 3800 : leg <= 0) ? 185 : 25;
  if (DIRS[DRILLS]) ma += 420;
  return ma;
}
static void lying(float a[3], float tiltDeg, float g = 1) { float t = tiltDeg / 57.29578f; a[0] = 0; a[1] = 9.81f * g * sinf(t); a[2] = 9.81f * g * cosf(t); }
static void fresh() {
  K = Kedge(); NOW = 1000; pods = leg = 0; noted = -1; for (int& d : DIRS) d = 0;
  K.io.setMotor = [](int m, int d, int) { DIRS[m] = d; };
  K.io.current_mA = current; K.io.rail_V = []() { return 8.0f; }; K.io.log = nullptr; K.io.setVideo = nullptr; K.io.saveRest = nullptr;
  K.io.noteFlight = [](bool f) { noted = f; };
  IMU = [](float a[3]) { lying(a, 0); };
  K.boot(F_NONE, NOW);
}
static void step() {
  NOW += 5;
  pods += 5 * DIRS[DEPLOY]; if (pods < 0) pods = 0; if (pods > 1550) pods = 1550;
  leg += 5 * DIRS[KICK]; if (leg < 0) leg = 0; if (leg > 3800) leg = 3800;
  float a[3], q[4] = {1, 0, 0, 0}; IMU(a);
  K.onAccel(sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) / 9.80665f, NOW); K.imuSample(NOW, q, a); K.tick(NOW);
}
static void run(uint32_t ms) { for (uint32_t t = 0; t < ms; t += 5) step(); }
template <class F> static bool until(F f, uint32_t ms) { for (uint32_t t = 0; t < ms; t += 5) { if (f()) return true; step(); } return f(); }

int main() {
  // Settling after a righting move (here the leg fold): the dart slides on, shaking, and rolls onto its back. The tilt from before the
  // slide is not where it lies now
  { fresh(); K.kickPos = 500; leg = 500; run(500); K.startAuto(NOW);
    CHECK(until([] { return K.seq == RT_SETTLE; }, 5000), "leg folded, settling");
    IMU = [](float a[3]) { lying(a, 90, (NOW / 40) % 5 == 4 ? 1.0f : (NOW / 40) % 2 ? 1.6f : 0.5f); }; run(1200);
    IMU = [](float a[3]) { lying(a, 175); }; run(1000);
    CHECK(K.seq == RT_LEG_OUT, "on its back after the slide: righted first, not drilled into the air");
    printf("     seq \"%s\"\n", seqName(K.seq)); }

  // STOP in flight ends the flight: a restart later must not say "restarted in flight"
  { fresh(); K.arm(true, false, NOW); run(100);
    IMU = [](float a[3]) { lying(a, 0, 8); }; run(40); IMU = [](float a[3]) { lying(a, 0, 0.2f); }; run(300);
    CHECK(K.flight.flying() && noted == 1, "launch seen and noted");
    K.stop(NOW); CHECK(!K.flight.flying() && noted == 0, "STOP in flight: the note is taken back"); }

  printf(bad ? "%d FAILED\n" : "ALL PASS\n", bad);
  return bad ? 1 : 0;
}
