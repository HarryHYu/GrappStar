// The board and the motor, pretended, for trying the window without any parts: panel.py --pretend starts this. Lines in, lines out, real time.
// Argument: how much harder it turns with every turn, N m (0.01), or "wall N": blocked after N turns.
#include "motor.h"
#include "../set_before/set_logic.h"
#include <chrono>
#include <fcntl.h>
#include <string>
#include <thread>
#include <unistd.h>
int main(int c, char** v) {
  double k = c > 1 ? atof(v[1]) : 0.0, wall = c > 2 ? atof(v[2]) : 1e9;
  setb::Logic L; Motor m; setb::Upper U; std::string in; fcntl(0, F_SETFL, O_NONBLOCK); setvbuf(stdout, nullptr, _IOLBF, 0);
  auto t0 = std::chrono::steady_clock::now(); uint32_t now = 0; double a0 = m.ang; char o[200];
  for (;;) {
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    uint32_t to = (uint32_t)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count();
    char b[256]; ssize_t n = read(0, b, sizeof b); if (n == 0) return 0;
    for (ssize_t i = 0; i < n; i++) { if (b[i] == '\n') { o[0] = 0; L.line(in.c_str(), now, o, sizeof o); if (o[0]) puts(o); in.clear(); } else in += b[i]; }
    while (now < to) {
      now++; double t = fabs(m.ang - a0) / 2 / M_PI, ld = t > wall ? 9 : k * t;
      for (int j = 0; j < 4; j++) { m.step(.00025, L.dir(), L.duty(now), ld); U.add((float)m.volts(rand() / (RAND_MAX + 1.0))); }
      L.tick(now, U.get(), m.closed());
      if (L.msg[0]) { puts(L.msg); L.msg[0] = 0; }
      if (now % 200 == 0) { L.status(o, sizeof o, now); puts(o); }
    }
  }
}
