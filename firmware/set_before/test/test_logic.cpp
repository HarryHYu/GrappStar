// The rules of set_logic.h on the pretended motor. g++ -std=c++17 -O2 test_logic.cpp && ./a.out
#include "motor.h"
#include "../set_before/set_logic.h"
#include <functional>
#include <random>
#include <string>
using namespace setb;
static int bad = 0, n = 0;
#define OK(c) do { n++; if (!(c)) { bad++; printf("WRONG line %d: %s\n", __LINE__, #c); } } while (0)

struct Bench {
  Logic L; Motor m; Upper U; uint32_t now = 5000; std::mt19937 g{7}; std::uniform_real_distribution<double> u{0, 1};
  std::string button; uint32_t next = 0; std::function<double(double)> load = [](double) { return 0.0; };
  double turned = 0; std::string last;
  std::string say(const char* s) { char o[200] = ""; L.line(s, now, o, sizeof o); return o; }
  void ms(int k) {
    while (k--) {
      now++;
      if (!button.empty() && (int32_t)(now - next) >= 0) { next = now + 100; std::string r = say(("hold " + button).c_str()); if (!r.empty()) last = r; }
      double a = m.ang;
      for (int j = 0; j < 4; j++) { m.step(0.00025, L.dir(), L.duty(now), load(m.ang / 2 / M_PI)); U.add((float)(m.volts(u(g)) + (u(g) - .5) * .006)); }
      turned += (m.ang - a) / 2 / M_PI;
      L.tick(now, U.get(), m.closed());
    }
  }
  void press(const char* b) { button = b; next = now; }
  void up() { button = ""; say("stop"); }
  void vanish() { button = ""; }                                 // the cable is pulled: no stop arrives
  int until(int max) { ms(1); int t = 1; while (L.move != M_NONE && t < max) { ms(1); t++; } return t; }
};
static Bench fresh(const char* w) { Bench b; b.say(w); b.ms(400); return b; }

int main(int argc, char** argv) {
  const int lives = argc > 1 ? atoi(argv[1]) : 3000;
  { // power on: nothing turns by itself, a button held from before does nothing
    Bench b; b.ms(3000); OK(b.L.move == M_NONE && b.L.step == OFF);
    for (const char* k : {"in", "right", "left", "lift", "wind", "out"}) { b.press(k); b.ms(1500); OK(b.L.move == M_NONE && b.turned == 0); b.up(); b.ms(400); }
    Bench c; c.press("in"); c.ms(500); c.say("ready"); c.ms(2000); OK(c.L.move == M_NONE); OK(c.last.find("let go") != std::string::npos);
    c.up(); c.ms(50); c.press("in"); c.ms(1000); OK(c.L.move == M_IN);
  }
  { // the whole work once, light soil
    Bench b = fresh("ready"); b.load = [](double t) { return 0.004 * std::max(0.0, t); };
    b.press("in"); b.ms(5); OK(b.L.move == M_IN); int t = b.until(60000);
    OK(b.L.why == S_TURNS && b.L.step == SET); OK(fabs(b.turned - 14) < 0.55); printf("in: %.1f s, really %.2f turns, peak %.0f mA\n", t / 1000., b.turned, b.L.peakA * 1000);
    b.ms(3000); OK(b.L.move == M_NONE);                                         // the same press does not go on
    b.up(); b.ms(400); b.press("lift"); b.ms(500); OK(b.L.move == M_NONE); b.up(); b.ms(400);   // lift before letgo: no
    b.press("wind"); b.ms(500); OK(b.L.move == M_NONE); b.up(); b.ms(400);
    OK(b.say("letgo") == "OK letgo"); b.ms(2000); OK(b.L.move == M_NONE && b.L.step == LIFT);
    b.load = [](double) { return 0.02; }; b.press("lift"); b.until(60000); OK(b.L.why == S_TURNS && b.L.step == WIND); OK(b.turned > -1.1 && b.turned < 0.1);
    b.ms(1000); OK(b.L.move == M_NONE); b.up(); b.ms(400);
    double s = b.m.ang / 2 / M_PI; b.load = [s](double t) { return s - t > 9 ? 0.5 : 0.05; }; b.press("wind"); t = b.until(60000);
    OK(b.L.why == S_LIMIT || b.L.why == S_NO_COUNT); OK(b.L.turnsNow() > 8 && b.L.turnsNow() < 10); printf("wind: stop %s at %.1f turns\n", stopName(b.L.why), b.L.turnsNow());
  }
  { // the limit: soil gets harder. It must stop before the motor stands still
    for (double k : {0.006, 0.01, 0.02, 0.05}) {
      Bench b = fresh("ready"); b.L.set.turns = 40; b.load = [k](double t) { return k * std::max(0.0, t); }; b.press("in"); b.ms(1); double slow = 99;
      while (b.L.move != M_NONE) { b.ms(1); if (b.now - b.L.t0 > 600 && b.L.move != M_NONE) slow = std::min(slow, b.m.w * 60 / 2 / M_PI); }
      OK(b.L.why == S_LIMIT); OK(slow > 8 && b.L.step == SET); OK(b.L.peakA < 0.215);
      printf("harder by %.3f N m a turn: stop at %.1f turns, %.3f N m, slowest %.0f turns a minute\n", k, b.turned, k * b.turned, slow);
    }
  }
  { // a wall: blocked at once, for every chip between 0.16 and 0.24 V. Never longer than noCountMs
    for (double tr : {0.16, 0.20, 0.24}) for (const char* k : {"right", "left"}) {
      Bench b = fresh("table"); b.m.trip = tr; b.load = [](double) { return 9.0; }; b.press(k); int t = b.until(10000);
      OK(b.L.why == S_LIMIT || b.L.why == S_NO_COUNT); OK(t <= 2001); if (tr >= .2) OK(b.L.why == S_LIMIT && t < 800);
      printf("blocked, chip cuts at %.2f V, %s: %s after %d ms, never over %.0f mA\n", tr, k, stopName(b.L.why), t, tr / .8 * 1000);
    }
  }
  { // both ways on the table, button up = stop within 2 ms, silence = stop within 301
    Bench b = fresh("table"); b.press("right"); b.ms(3000); OK(b.L.move == M_RIGHT && b.turned > 2); b.up(); b.ms(2); OK(b.L.move == M_NONE && b.L.why == S_BUTTON);
    double a = b.turned; b.ms(500); OK(b.turned - a < 0.3); b.press("left"); b.ms(3000); OK(b.L.move == M_LEFT && b.turned < a);
    b.ms(1); b.vanish(); int t = b.until(5000); OK(t <= 301 && b.L.why == S_SILENT); b.ms(5000); OK(b.L.move == M_NONE);
  }
  { // wires off
    Bench b = fresh("table"); b.m.wireOff = true; b.press("right"); int t = b.until(9000); OK(b.L.why == S_NO_CURRENT && t < 700);
    Bench c = fresh("table"); c.m.contactOff = true; c.press("right"); t = c.until(9000); OK(c.L.why == S_NO_COUNT && t <= 2001);
    Bench d = fresh("table"); d.m.shuntShort = true; d.press("right"); t = d.until(9000); OK(d.L.why == S_NO_CURRENT && t < 700);      // the cut on the board was forgotten
    Bench e = fresh("table"); e.press("right"); e.ms(1000); e.L.tick(++e.now, 0.9f, false); OK(e.L.why == S_BAD);                      // the thin wire has come off
    Bench f = fresh("table"); f.press("right"); f.ms(1000); f.L.tick(++f.now, NAN, false); OK(f.L.why == S_BAD);
  }
  { // too short a depth, out again, letgo anyway
    Bench b = fresh("ready"); b.load = [](double t) { return 0.03 * std::max(0.0, t); }; b.press("in"); b.until(60000); OK(b.L.step == SET && b.L.turnsNow() < 6); b.up();
    OK(b.say("letgo").rfind("NO not deep", 0) == 0); OK(b.L.step == SET); b.ms(400); b.load = [](double) { return 0.02; };
    b.press("out"); b.until(60000); OK(b.L.why == S_TURNS && b.L.half == 0 && b.L.step == IN_); b.up(); OK(b.say("letgo") == "NO the screw is not in");
    b.ms(400); b.press("in"); b.ms(3000); b.up(); OK(b.say("letgo anyway") == "OK letgo anyway" && b.L.step == LIFT);
  }
  { // stuck half way up is not "up"
    Bench b = fresh("ready"); b.press("in"); b.until(60000); b.up(); b.say("letgo"); b.ms(400); b.load = [](double t) { return t < 7 ? 0.5 : 0.01; };
    b.press("lift"); b.until(60000); OK((b.L.why == S_LIMIT || b.L.why == S_NO_COUNT) && b.L.step == LIFT); b.up(); b.ms(400); b.press("wind"); b.ms(500); OK(b.L.move == M_NONE);
  }
  { // words, settings and noise while it runs: stop, never go on
    for (const char* s : {"ready", "table", "wheel", "letgo", "off", "set limit 0.2", "set limit", "hold", "hold up", "hold left", "holdright", "xyz", "hold right "}) {
      Bench b = fresh("table"); b.press("right"); b.ms(1000); OK(b.L.move == M_RIGHT); b.button = ""; b.say(s); OK(b.L.move == M_NONE); OK(b.L.needRelease);
    }
    Bench b = fresh("table"); OK(b.say("set limit 0.25").rfind("NO", 0) == 0); OK(b.say("set limit nan").rfind("NO", 0) == 0); OK(b.say("set limit 0.1x").rfind("NO", 0) == 0);
    OK(b.say("set limit 0.10") == "OK set limit 0.10"); OK(fabs(b.L.set.limitA - .1) < 1e-6); OK(b.say("set wheel 0.2").rfind("NO", 0) == 0); OK(b.say("set trip 9").rfind("NO", 0) == 0); OK(b.say("set ohm 0.1").rfind("NO", 0) == 0);
  }
  { // the clock runs over after 49 days
    Bench b; b.now = 0xFFFFFFFFu - 6000; b.say("table"); b.ms(400); b.press("right"); b.ms(12000); OK(b.L.move == M_RIGHT); b.up(); b.ms(400); b.press("left"); b.ms(2000); OK(b.L.move == M_LEFT);
  }
  { // a contact that shakes: every closing three times
    Logic L; L.word("table"); uint32_t t = 1000; L.hold(M_RIGHT, t); t += 400; L.hold(M_RIGHT, t);
    int real = 0; for (int k = 0; k < 9000; k++, t++) { if (k % 100 == 0) L.hold(M_RIGHT, t); int p = k % 450; bool c = p < 30 && (p / 5) % 2 == 0; if (p == 0) real++; L.tick(t, .04f, c); }
    OK(abs(L.half - real) <= 1);
  }
  { // turning so slowly that no other rule sees it: the longest time ends it
    for (Move mv : {M_RIGHT, M_WIND}) {
      Logic L; L.word("table"); if (mv == M_WIND) { L.step = WIND; } uint32_t t = 1000, t0 = t; L.hold(mv, t);
      while (L.move != M_NONE && t < 400000) { t++; if (t % 100 == 0) L.hold(mv, t); L.tick(t, .05f, t % 1900 < 20); }
      OK(L.why == S_TIME); OK(t - t0 == (mv == M_WIND ? L.fix.windMaxMs : L.fix.maxMs));
    }
  }
  { // the wheel: no turn contact, light load. Runs while held, both ways, starts slowly
    Bench b = fresh("wheel"); b.m.contactOff = true; b.load = [](double) { return 0.006; }; b.press("right"); b.ms(500); double w5 = b.m.w; b.ms(1500); OK(w5 < 0.72 * b.m.w);
    b.ms(18000); OK(b.L.move == M_RIGHT && b.turned > 15); printf("wheel: 20 s forward, %.1f turns, peak %.0f mA\n", b.turned, b.L.peakA * 1000);
    b.up(); b.ms(2); OK(b.L.move == M_NONE); double a = b.turned; b.press("left"); b.ms(3000); OK(b.L.move == M_LEFT && b.turned < a - 1);
    b.vanish(); OK(b.until(5000) <= 301);
    Bench f = fresh("wheel"); f.press("left"); f.ms(5000); OK(f.L.turnsNow() < -3 && fabs(f.L.turnsNow() - f.turned) < .6);                 // with the contact it counts, backward is minus
    Bench t = fresh("wheel"); t.m.contactOff = true; t.press("right"); OK(t.until(60000) == (int)t.L.fix.maxMs + 1 && t.L.why == S_TIME);
    Bench n0 = fresh("wheel"); n0.m.wireOff = true; n0.press("right"); OK(n0.until(9000) < 700 && n0.L.why == S_NO_CURRENT);
    for (const char* k : {"in", "out", "lift", "wind"}) { Bench q = fresh("wheel"); q.press(k); q.ms(1000); OK(q.L.move == M_NONE); }
  }
  { // the wheel blocked, without contact: at the start and on the way, for every chip and the highest setting
    for (double tr : {0.16, 0.20, 0.24}) for (float lim : {0.10f, 0.15f}) for (int when : {0, 3000}) {
      Bench b = fresh("wheel"); b.m.contactOff = true; b.m.trip = tr; b.L.set.wheelA = lim; bool wall = when == 0; b.load = [&](double) { return wall ? 9.0 : 0.006; };
      b.press("right"); b.ms(1); if (when) { b.ms(when); OK(b.L.move == M_RIGHT); wall = true; } int k = b.until(9000); OK(b.L.why == S_LIMIT); OK(k <= (when ? 200 : 610));
    }
    Bench b = fresh("wheel"); b.m.contactOff = true; b.load = [](double t) { return 0.01 * std::max(0.0, t); }; b.press("right"); b.until(60000); OK(b.L.why == S_LIMIT);
    printf("wheel, harder and harder: stop at %.3f N m\n", 0.01 * b.turned);
  }
  { // table without the turn contact: runs, stops at the limit for every chip, and a higher limit is not allowed there
    Bench b = fresh("nocount"); b.m.contactOff = true; b.press("right"); b.ms(8000); OK(b.L.move == M_RIGHT); b.up(); b.ms(400); b.press("left"); b.ms(8000); OK(b.L.move == M_LEFT);
    for (double tr : {0.16, 0.20, 0.24}) { Bench q = fresh("nocount"); q.m.contactOff = true; q.m.trip = tr; q.load = [](double) { return 9.0; }; q.press("right"); OK(q.until(9000) < 700 && q.L.why == S_LIMIT); }
    Bench c; c.say("set limit 0.20"); OK(c.say("nocount").rfind("NO the limit", 0) == 0 && c.L.step == OFF);
    Bench d = fresh("nocount"); d.say("set limit 0.24"); d.ms(400); d.press("right"); d.ms(500); OK(d.L.step == OFF && d.L.move == M_NONE);     // raising it afterwards leaves the table
    Bench e = fresh("nocount"); e.say("table"); e.ms(400); e.m.contactOff = true; e.press("right"); e.until(9000); OK(e.L.why == S_NO_COUNT);
  }
  { // chance: 3000 lives with any lines, loads, faults. Rules that must hold in every millisecond
    std::mt19937 g(24); auto R = [&](int k) { return (int)(g() % k); };
    const char* ws[] = {"nocount", "wheel", "set wheel 0.15", "ready", "table", "letgo", "letgo anyway", "off", "stop", "status", "set limit 0.24", "set turns 3", "set limit 0.05", "hold in", "hold out", "hold lift", "hold wind", "hold right", "hold left", "", "zz", "hold"};
    long ran = 0; int stops[9] = {0};
    for (int life = 0; life < lives; life++) {
      Logic L; Motor m; m.trip = .16 + .01 * R(9); Upper U; uint32_t now = g(), lastHold = now, upSince = now; bool sent = false; std::string held; double wall = R(3) ? 99 : R(12), slope = R(20) * .002; uint32_t overT = 0; double w0 = m.ang;
      int nextEv = 400 + R(3000); { char o[200]; const char* w[] = {"ready", "table", "wheel"}; int q = R(3); L.line(w[q], now, o, sizeof o); const char* b[] = {"in", "right", "left"}; held = q ? b[1 + R(2)] : b[0]; }
      for (int k = 0; k < 9000; k++) {
        now++; Move before = L.move; bool holdNow = false; char o[200];
        if (k >= nextEv) { nextEv = k + 20 + R(3000); int q = R(5); if (q == 0) held = ""; else if (q == 1) { const char* b[] = {"in", "out", "lift", "wind", "right", "left"}; held = b[R(6)]; } else if (q == 2 && R(2)) { const char* w = ws[R(22)]; L.line(w, now, o, sizeof o); if (!strncmp(w, "hold ", 5)) { holdNow = true; } } else { m.wireOff = !R(8); m.contactOff = !R(8); } }
        if (!held.empty() && k % 100 == 0) { L.line(("hold " + held).c_str(), now, o, sizeof o); holdNow = true; }
        if (holdNow) { lastHold = now; sent = true; }
        double t = fabs(m.ang - w0) / 2 / M_PI, ld = t > wall ? 9 : slope * t;
        for (int j = 0; j < 2; j++) { m.step(.0005, L.dir(), L.duty(now), ld); U.add((float)m.volts(g() / 4294967296.)); }
        L.tick(now, U.get(), m.closed());
        if (before == M_NONE && L.move != M_NONE && !holdNow) { OK(!"started without a hold"); }
        if (L.move != M_NONE) { ran++; if (!sent || now - lastHold > 300) OK(!"ran without the button"); if (L.step == OFF) OK(!"ran in OFF"); }
        if (L.move != M_NONE && now - L.t0 > 450 && L.amps >= (L.step == WHEEL ? L.set.wheelA : L.set.limitA)) { if (++overT > 152) OK(!"over the limit too long"); } else overT = 0;
        if (before != M_NONE && L.move == M_NONE) stops[L.why]++;
      }
      (void)upSince;
    }
    n++; printf("chance: motor on for %.0f minutes in %d lives; stops:", ran / 60000., lives); for (int i = 1; i < 9; i++) printf(" %s %d", stopName(i), stops[i]); printf("\n"); OK(ran > lives * 100);
  }
  printf("%d checks, %d wrong: %s\n", n, bad, bad ? "FAILED" : "ALL PASS"); return bad != 0;
}
