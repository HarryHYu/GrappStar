// Plays the pulls of feel.py through the dart's real program (kedge_logic.h with feel_turn.patch), once with the switch off, once on.
//   replay traces.bin       one line per kind: false alarms or seconds until "moving"
#include "kedge_logic.h"
#include <cstdio>
#include <vector>
using namespace kedge;
static uint32_t NOW; static void setM(int, int, int) {} static float cur() { return 0; } static float rail() { return 7.6f; } static void lg(const char*) {} static void vid(bool) {}
// seconds from the start of the slide until "moving" (-1 never, -2 before the slide began). t0 < 0: a good pull, seconds of the alarm
static float play(const std::vector<float>& d, int n, float t0, bool on) {
  static Kedge K; K = Kedge(); K.io = {setM, cur, rail, lg, vid, nullptr, nullptr}; NOW = 1000; K.boot(F_NONE, NOW); K.tu.feelTurn = on; K.imuOk = true; K.seq = DONE;
  for (int i = 0; i < n; i++, NOW += 5) {
    const float* p = &d[7 * i]; K.imuSample(NOW, p + 3, p);
    if (i > 300 && K.moving) { float t = i * .005f; return t0 < 0 ? t : t < t0 ? -2 : t - t0; }
  }
  return -1;
}
int main(int, char** a) {
  FILE* f = fopen(a[1], "rb"); if (!f) return 1; int h[2]; float t0;
  while (fread(h, 4, 2, f) == 2 && fread(&t0, 4, 1, f) == 1) {
    std::vector<float> d(7 * h[1]); if (fread(d.data(), 4, d.size(), f) != d.size()) return 1;
    printf("%d %.3f %.3f\n", h[0], play(d, h[1], t0, false), play(d, h[1], t0, true));
  }
}
