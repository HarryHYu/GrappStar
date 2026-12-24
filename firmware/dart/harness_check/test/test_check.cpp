// Planted wiring faults on the pretended dart: does the page name the right wire, and could anything have been harmed?
#include "pretend.h"
#include <set>
using namespace hc;
struct Fault { const char* what; std::function<void(Dart&)> plant; std::set<int> name; const char* words; };        // name: at least one of these must be LOOK HERE, and no other wire. Empty: the notes must say it
static void off(Dart& d, int n) { d.gone[n] = true; }
static void sw(Dart& d, int a, int b) { std::swap(d.B[a], d.B[b]); }
static void tie(Dart& d, const char* a, const char* b) { d.bridge.push_back({a, b}); }
#define F(...) [](Dart& d) { __VA_ARGS__; }
static std::vector<Fault> seen() {
  std::vector<Fault> f;
  for (int n = 33; n <= 38; n++) f.push_back({"order wire off", [n](Dart& d) { off(d, n); }, {n}, "nothing hangs"});
  auto a = [&](const char* w, std::function<void(Dart&)> p, std::set<int> s, const char* t) { f.push_back({w, p, s, t}); };
  a("red/white 25 off", F(off(d, 25)), {25}, "no 3V3"); a("black 27 off", F(off(d, 27)), {27}, "no ground"); a("blue 29 off", F(off(d, 29)), {29}, "off"); a("green 31 off", F(off(d, 31)), {31}, "off");
  a("29 and 31 both off", F(off(d, 29); off(d, 31)), {29, 31}, "both off"); a("29 and 31 swapped", F(sw(d, 29, 31)), {29, 31}, "swapped"); a("30 and 32 swapped", F(sw(d, 30, 32)), {30, 32}, "swapped at the tilt");
  a("26 off", F(off(d, 26)), {26}, "no 3V3"); a("28 off", F(off(d, 28)), {26, 28, 30, 32}, "silent"); a("30 off", F(off(d, 30)), {30}, "blue wire"); a("32 off", F(off(d, 32)), {32}, "green wire");
  a("17 off", F(off(d, 17)), {13, 17}, "ground"); a("13 off", F(off(d, 13)), {13, 17}, "ground"); a("14 off", F(off(d, 14)), {14}, "rear motor driver");
  a("D0 touches D1", F(tie(d, "XIAO D0", "XIAO D1")), {33, 34}, "D0 and D1 touch"); a("D1 touches D2", F(tie(d, "XIAO D1", "XIAO D2")), {34, 35}, "touch each other"); a("D2 touches D3", F(tie(d, "XIAO D2", "XIAO D3")), {35, 36}, "touch each other");
  a("D8 touches D9", F(tie(d, "XIAO D8", "XIAO D9")), {37, 38}, "touch each other"); a("AIN2 touches BIN1 at the driver", F(tie(d, "DRV#1 AIN2", "DRV#1 BIN1")), {34, 35}, "touch each other");
  a("D4 touches D5", F(tie(d, "XIAO D4", "XIAO D5")), {29, 31}, "touch each other"); a("D3 touches D4", F(tie(d, "XIAO D3", "XIAO D4")), {36}, "blue SDA"); a("D5 touches D6", F(tie(d, "XIAO D5", "XIAO D6")), {31}, "touch each other");
  a("D7 touches D8", F(tie(d, "XIAO D7", "XIAO D8")), {37}, "touch each other"); a("D9 touches D10", F(tie(d, "XIAO D9", "XIAO D10")), {38}, "D10"); a("D10 touches 3V3", F(tie(d, "XIAO D10", "XIAO 3V3")), {}, "D10 touches 3V3");
  a("D0 touches ground", F(tie(d, "XIAO D0", "XIAO GND")), {33}, "touches ground"); a("AIN1 of the rear driver touches ground", F(tie(d, "DRV#2 AIN1", "DRV#2 GND")), {37}, "touches ground");
  a("BIN2 touches SLP", F(tie(d, "DRV#1 BIN2", "DRV#1 SLP")), {36}, "SLP"); a("34 on SLP in place of AIN2", F(d.B[34] = "DRV#1 SLP"), {34}, "SLP"); a("35 on VIN", F(d.B[35] = "DRV#1 VM"), {35}, "NEVER put a battery");
  a("AIN1 touches VIN", F(tie(d, "DRV#1 AIN1", "DRV#1 VM")), {33}, "NEVER put a battery"); a("23 on VIN in place of SLP", F(d.B[23] = "DRV#1 VM"), {23, 24}, "NEVER put a battery"); a("SLP touches VIN at the rear driver", F(tie(d, "DRV#2 SLP", "DRV#2 VM")), {23, 24}, "NEVER put a battery");
  a("SDA touches ground at the sensor", F(tie(d, "INA219 SDA", "INA219 GND")), {29}, "touches ground"); a("SCL touches 3V3 at the tilt sensor", F(tie(d, "BNO085 SCL", "BNO085 VIN")), {31}, "touches 3V3");
  a("37 on BIN1 and AIN1 bridged is allowed to look good, 38 off is not", F(tie(d, "DRV#2 AIN1", "DRV#2 BIN1"); off(d, 38)), {38}, "nothing hangs");
  a("two at once: 34 off, D8 touches D9", F(off(d, 34); tie(d, "XIAO D8", "XIAO D9")), {34, 37, 38}, "nothing hangs"); a("two at once: 14 off, 33 off", F(off(d, 14); off(d, 33)), {14, 33}, "rear motor driver");
  a("the current sensor's own joints", F(d.inaDead = true), {}, "INA219) is silent"); a("tilt sensor broken", F(d.bnoDead = true), {26, 28, 30, 32}, "silent");
  a("diode turned round, USB volts come back through the converter", F(std::swap(d.B[15], d.A[16]); d.bridge.push_back({"MP1584 OUT+", "MP1584 IN+"})), {}, "diode is the wrong way round"); a("THE BATTERY IS IN", F(d.batt = 7.8), {}, "BATTERY IS ON"); a("battery in, and 33 off", F(d.batt = 7.8; off(d, 33)), {}, "BATTERY IS ON");
  return f;
}
static std::vector<Fault> blind() {                              // what it can NOT see. It must not claim to: these wires must stay "meter", or the page lists the fault
  std::vector<Fault> f; for (int n : {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 18, 19, 20, 21, 22, 23, 24, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48}) f.push_back({"off", [n](Dart& d) { off(d, n); }, {n}, ""});
  return f;
}
static int bad = 0, checks = 0;
#define OK(c, ...) do { checks++; if (!(c)) { bad++; printf("WRONG: "); printf(__VA_ARGS__); printf("   [%s]\n", #c); } } while (0)
static double push = 0;
static void safe(Dart& d, const char* w, double allow = 0) { push = std::max(push, d.driveUs);
 
  OK(d.maxWeak < 2e-4, "%s: weak pull gave %.3f mA", w, d.maxWeak * 1e3); OK(d.maxStrong < .028, "%s: strong low %.1f mA", w, d.maxStrong * 1e3); OK(d.driveUs <= allow, "%s: a motor could turn for %.0f us", w, d.driveUs);
  for (int p = 0; p < NP; p++) OK(d.dir[p] == 0 && !d.od[p], "%s: pin %s is not idle at the end", w, PNAME[p]);
}
static void vary(Dart& d, std::mt19937& g) { std::uniform_real_distribution<double> u(0, 1); d.Rpu = 35e3 + 25e3 * u(g); d.Rpd = d.Rpu * (.9 + .2 * u(g)); d.inPull = 110e3 + 90e3 * u(g); d.adcEnd = 3.06 + .2 * u(g); d.noise = .015; double q = 4.7e3 + 5.3e3 * u(g); d.sdaPull = d.sclPull = q; d.q1 = u(g) < .7; d.g.seed(g()); }
int main(int c, char** v) {
  bool show = c > 1 && v[1][0] == 's', quick = c > 1 && !show; std::mt19937 g(11); int rounds = quick ? 2 : 6;
  for (int k = 0; k < (quick ? 12 : 60); k++) { Dart d; if (k) vary(d, g); d.build(); Check h(d); h.run(); OK(h.ask == !d.q1, "asks only without the trickle"); if (h.ask) h.run(true); safe(d, "good dart"); OK(h.valid && h.ina && h.bno && h.looks() == 0 && h.nExtra == 0, "a good dart must be all OK (%d)", k);
    int ok = 0; for (int n = 1; n < 49; n++) ok += h.say[n] == S_OK; OK(ok == (d.q1 ? 19 : 17), "%d wires OK", ok); if (!k && show) { char b[300]; for (int n = 1; n < 49; n++) { h.line(n, b, sizeof b); puts(b); } printf("(rail %d mV, %.1f s)\n", h.rail, d.us / 1e6); } }
  auto fs = seen(); printf("%d kinds of faults, each on %d different darts\n", (int)fs.size(), rounds); double worstMa = 0, worstUs = 0;
  for (auto& f : fs) for (int k = 0; k < rounds; k++) {
    Dart d; if (k) vary(d, g); f.plant(d); d.build(); Check h(d); h.run(); if (h.ask) h.run(true); safe(d, f.what); worstMa = std::max(worstMa, d.maxStrong * 1e3); worstUs = std::max(worstUs, d.strongUs);
    std::string all; for (int n = 1; n < 49; n++) if (h.say[n] == S_LOOK) { all += h.todo[n]; all += "\n"; } for (int e = 0; e < h.nExtra; e++) { all += h.extra[e]; all += "\n"; }
    bool hit = f.name.empty() || h.nExtra; int wrong = 0; for (int n = 1; n < 49; n++) if (h.say[n] == S_LOOK) { if (f.name.count(n)) hit = true; else wrong = n; }
    OK(hit, "%s: not found", f.what); OK(!wrong, "%s: blames wire %d: %s", f.what, wrong, h.todo[wrong]); OK(all.find(f.words) != std::string::npos, "%s: does not say '%s' but:\n%s", f.what, f.words, all.c_str());
    if (!k && show) printf("-- %s\n%s", f.what, all.c_str());
  }
  { Dart d; tie(d, "XIAO D9", "XIAO D10"); d.Rpu = d.Rpd = 35e3; d.inPull = 200e3; d.adcEnd = 3.06; d.build(); Check h(d); h.run(); OK(h.say[38] == S_LOOK && h.looks() == 1 && strstr(h.todo[38], "D10"), "D9 on D10 where D10 still looks nearly good"); }
  { Dart d; for (int n = 1; n < 49; n++) off(d, n); d.build(); Check h(d); h.run(); OK(h.valid && h.looks() == 2 && h.say[29] == S_LOOK && h.say[31] == S_LOOK && !h.ina, "a bare board: exactly 29 and 31"); }
  for (int n : {10, 23}) { Dart d; off(d, n); d.build(); Check h(d); h.run(); safe(d, "no trickle"); OK(h.ask && h.say[33] == S_LATER, "wire %d off: must ask for the meter", n); }
  { Dart d; off(d, 10); tie(d, "DRV#1 SLP", "DRV#1 VM"); d.build(); Check h(d); h.run(); safe(d, "hidden 3V3"); OK(h.ask, "3V3 on a hidden motor supply: must ask"); }
  { Dart d; off(d, 10); d.batt = 7.8; tie(d, "MP1584 IN+", "DRV#1 VM"); d.build(); Check h(d); h.run(); safe(d, "hidden battery"); }
  for (auto& f : blind()) { Dart d; f.plant(d); d.build(); Check h(d); h.run(); safe(d, "blind"); OK(h.say[*f.name.begin()] != S_OK, "wire %d is off and the page claims to know it", *f.name.begin()); }
  { Dart d; std::swap(d.B[33], d.B[34]); d.build(); Check h(d); h.run(); OK(h.looks() == 0, "33 and 34 swapped look good: the page must say so"); }
  { Dart d; std::swap(d.B[36], d.B[37]); d.build(); Check h(d); h.run(); OK(h.looks() == 0, "36 and 37 swapped look good: the page must say so"); }
  { Dart d; d.B[33] = "DRV#1 AOUT1"; d.build(); Check h(d); h.run(); safe(d, "33 on a motor pad"); printf("33 on a motor pad: %s (the page sends this one to the meter)\n", sayName(h.say[33])); }
  { // chance: any three faults together, also with the battery in. It may name too little, but it must stay harmless
    auto pads = [&](Dart& d) { std::uniform_int_distribution<int> u(1, 48); int k = u(g); return u(g) % 2 ? d.A[k] : d.B[k]; };
    int n = quick ? 60 : 250; for (int k = 0; k < n; k++) { Dart d; vary(d, g); std::string how; for (int q = 0; q < 3; q++) { int t = g() % 4, a = 1 + g() % 48, b = 1 + g() % 48; how += " " + std::string(t == 0 ? "off " : t == 1 ? "swap " : t == 2 ? "bridge " : "maybe battery ") + std::to_string(a) + "," + std::to_string(b); if (t == 0) off(d, a); else if (t == 1) std::swap(d.B[a], d.B[b]); else if (t == 2) { std::string x = pads(d), y = pads(d); if (x != "XIAO 3V3" && x != "XIAO GND" && x != "XIAO 5V" && y != "XIAO 3V3" && y != "XIAO GND" && y != "XIAO 5V") d.bridge.push_back({x, y}); } else if (g() % 3 == 0) d.batt = 7.8; } d.build(); Check h(d); h.run(); for (auto& x : d.bridge) how += " [" + x.first + " = " + x.second + "]"; if (d.batt > 0) how += " BATTERY"; safe(d, ("three at once:" + how + " rail " + std::to_string(h.rail)).c_str(), 10000); }
    printf("%d darts with three faults at once\n", n);
  }
  printf("largest strong current %.0f mA for %.1f ms in all. Longest push a motor could get, three faults at once: %.1f ms\n%d checks, %d wrong: %s\n", worstMa, worstUs / 1000, push / 1000, checks, bad, bad ? "FAILED" : "ALL PASS"); return bad != 0;
}
