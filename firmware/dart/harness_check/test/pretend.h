// A pretended dart: all 48 wires of wires.h as conductors between named pads, the parts as resistors, capacitors and diodes, solved as a real network.
// Numbers: DRV8833 inputs 150 k to its own ground (data sheet, 100 k at the least), SLP 500 k; sensor boards 4.7 to 10 k pull-ups to THEIR 3V3;
// ESP32-S3 weak pulls 45 k (data sheet, typical; here 35 to 60 k); its analog input ends near 3.1 V.
#pragma once
#include "../harness_check/check_logic.h"
#include <math.h>
#include <functional>
#include <map>
#include <random>
#include <string>
#include <vector>
struct Dart : hc::Io {
  std::map<std::string, int> id; std::vector<std::string> name;
  struct R { int a, b; double g; }; struct C { int a, b; double c, v; }; struct D { int a, k; };
  std::vector<R> fixed; std::vector<C> caps; std::vector<D> diodes;
  std::string A[49], B[49]; bool gone[49] = {false}; std::vector<std::pair<std::string, std::string>> bridge; std::function<void(Dart&)> special;
  double batt = 0, Rpu = 45e3, Rpd = 45e3, adcEnd = 3.1, noise = .004, sclPull = 1e4, sdaPull = 1e4, inPull = 150e3; bool inaDead = false, bnoDead = false, q1 = true; double load = 0;
  int dir[hc::NP] = {0}; bool od[hc::NP] = {false}; std::mt19937 g{5};
  std::vector<double> V; double maxWeak = 0, maxStrong = 0, strongUs = 0, driveUs = 0, us = 0; bool dirty = true;
  static std::string norm(std::string s) { if (s == "Schottky anode") return "diode A"; if (s == "Schottky cathode") return "diode K"; return s; }
  int n(const std::string& s) { auto i = id.find(s); if (i != id.end()) return i->second; int k = (int)name.size(); id[s] = k; name.push_back(s); return k; }
  void r(const std::string& a, const std::string& b, double ohm) { fixed.push_back({n(a), n(b), 1 / ohm}); }
  Dart() { for (const Wire48& w : WIRES) { A[w.n] = norm(w.from); B[w.n] = norm(w.to); } }
  void build() {
    fixed.clear(); caps.clear(); diodes.clear(); n("XIAO GND"); n("XIAO 3V3"); n("XIAO 5V"); n("BMS P+"); n("BMS P-"); for (int p = 0; p < hc::NP; p++) pn(p);
    for (int k = 1; k < 49; k++) if (!gone[k]) r(A[k], B[k], .05);
    for (auto& b : bridge) r(b.first, b.second, .05);
    for (const char* d : {"DRV#1", "DRV#2"}) {
      std::string s = d; for (const char* i : {" AIN1", " AIN2", " BIN1", " BIN2"}) r(s + i, s + " GND", inPull);
      r(s + " SLP", s + " GND", 500e3); r(s + " SLP", s + " VMM", 47e3); caps.push_back({n(s + " VMM"), n(s + " GND"), 10e-6, 0}); r(s + " VMM", s + " GND", 2e6);
      diodes.push_back({n(s + " VM"), n(s + " VMM")}); if (q1) r(s + " VM", s + " VMM", 10);      // Pololu's drawing: 47 k, 10 uF behind the transistor against wrong polarity
      for (const char* o : {" AOUT1", " AOUT2", " BOUT1", " BOUT2"}) { diodes.push_back({n(s + o), n(s + " VMM")}); diodes.push_back({n(s + " GND"), n(s + o)}); }
    }
    r("DRV#1 AOUT1", "DRV#1 AOUT2", 40); r("DRV#1 BOUT1", "DRV#1 BOUT2", 40); r("DRV#2 AOUT1", "DRV#2 AOUT2", 12);
    r("INA219 VIN+", "INA219 VIN-", .1); r("INA219 VIN-", "INA219 GND", 320e3); r("INA219 VIN-", "INA219 GND", 110e3);     // data sheet: 320 k and about 20 uA
     r("INA219 VCC", "INA219 GND", 5e3); r("INA219 SDA", "INA219 VCC", 1e4); r("INA219 SCL", "INA219 VCC", 1e4);
    r("BNO085 VIN", "BNO085 GND", 1500); r("BNO085 SDA", "BNO085 VIN", sdaPull); r("BNO085 SCL", "BNO085 VIN", sclPull);
    r("MP1584 IN-", "MP1584 OUT-", .02); r("MP1584 IN+", "MP1584 IN-", 100e3); caps.push_back({n("MP1584 IN+"), n("MP1584 IN-"), 10e-6, 0}); r("MP1584 OUT+", "MP1584 OUT-", 50e3); diodes.push_back({n("diode A"), n("diode K")});
    caps.push_back({n("MP1584 OUT+"), n("MP1584 OUT-"), 22e-6, 0});
    for (int k = 0; k < (int)name.size(); k++) fixed.push_back({k, n("XIAO GND"), 1e-10});
    if (special) special(*this);
    V.assign(name.size(), 0); for (int k = 0; k < 40; k++) step(.2);   // the USB has been in for a while
    maxWeak = maxStrong = strongUs = driveUs = 0;
  }
  int pn(int p) { return n(std::string("XIAO ") + hc::PNAME[p]); }
  void solve(double dt) {
    size_t N = name.size(); std::vector<bool> on(diodes.size(), false);
    for (int it = 0; it < 6; it++) {
      std::vector<std::vector<double>> M(N, std::vector<double>(N + 1, 0));
      auto G = [&](int a, int b, double g) { M[a][a] += g; M[b][b] += g; M[a][b] -= g; M[b][a] -= g; };
      auto src = [&](int a, double v, double g) { M[a][a] += g; M[a][N] += g * v; };
      for (auto& q : fixed) G(q.a, q.b, q.g);
      for (auto& q : caps) { double k = q.c / dt; G(q.a, q.b, k); M[q.a][N] += k * q.v; M[q.b][N] -= k * q.v; }
      for (size_t k = 0; k < diodes.size(); k++) if (on[k]) { G(diodes[k].a, diodes[k].k, 1); M[diodes[k].a][N] += .6; M[diodes[k].k][N] -= .6; }
      src(n("XIAO GND"), 0, 1e4); src(n("XIAO 3V3"), 3.3, 10); src(n("XIAO 5V"), 5, 10);
      if (batt > 0) { G(n("BMS P-"), n("XIAO GND"), 1e-9); int a = n("BMS P+"), b = n("BMS P-"); G(a, b, 10); M[a][N] += 10 * batt; M[b][N] -= 10 * batt; if (!gone[7] && !gone[8]) G(n("Power loop socket pin 1"), n("Power loop socket pin 2"), 50); }
      for (int p = 0; p < hc::NP; p++) { if (dir[p] > 0) src(pn(p), 3.3, 1 / Rpu); if (dir[p] < 0) src(pn(p), 0, 1 / Rpd); if (od[p]) src(pn(p), 0, 1 / 300.); }
      if (load > 0) for (const char* d : {"DRV#1 ", "DRV#2 "}) G(n(std::string(d) + "VMM"), n(std::string(d) + "GND"), load);
      for (size_t c = 0; c < N; c++) { size_t w = c; for (size_t q = c + 1; q < N; q++) if (fabs(M[q][c]) > fabs(M[w][c])) w = q; std::swap(M[c], M[w]); for (size_t q = c + 1; q < N; q++) { double f = M[q][c] / M[c][c]; if (f != 0) for (size_t z = c; z <= N; z++) M[q][z] -= f * M[c][z]; } }
      for (int c = (int)N - 1; c >= 0; c--) { double s = M[c][N]; for (size_t z = c + 1; z < N; z++) s -= M[c][z] * V[z]; V[c] = s / M[c][c]; }
      bool same = true; for (size_t k = 0; k < diodes.size(); k++) { double u = V[diodes[k].a] - V[diodes[k].k]; bool w = on[k] ? u > .6 : u > .6; if (w != on[k]) { same = false; on[k] = w; } }
      if (same) break;
    }
  }
  void step(double dt) {
    bool want = false; solve(dt); for (auto& q : caps) q.v = V[q.a] - V[q.b];
    for (int p = 0; p < hc::NP; p++) { double v = V[pn(p)]; if (dir[p]) maxWeak = std::max(maxWeak, fabs((dir[p] > 0 ? 3.3 - v : v) / (dir[p] > 0 ? Rpu : Rpd))); if (od[p]) { maxStrong = std::max(maxStrong, v / 300); strongUs += dt * 1e6; } }
    for (const char* d : {"DRV#1", "DRV#2"}) { std::string s = d; auto v = [&](const char* x) { return V[n(s + x)] - V[n(s + " GND")]; };
      if (v(" VMM") > 2.6 && v(" SLP") > .5) for (const char* q : {"A", "B"}) { double a = v((std::string(" ") + q + "IN1").c_str()), b = v((std::string(" ") + q + "IN2").c_str()); if ((a > .7) != (b > .7)) want = true; } }
    if (want) {                                                  // would the chip really run? It takes 1.7 mA: does the supply stand that?
      auto keep = V; load = 1 / 1500.; solve(10); load = 0; bool runs = false; for (const char* d : {"DRV#1", "DRV#2"}) { std::string s = d; if (V[n(s + " VMM")] - V[n(s + " GND")] > 2.6) runs = true; }
      V = keep; if (runs) driveUs += dt * 1e6;
    }
  }
  void pull(int p, int d) override { dir[p] = d; dirty = true; }
  void low(int p, bool on) override { od[p] = on; dirty = true; }
  void wait(uint32_t t) override { double left = t * 1e-6; while (left > 1e-9) { double d = std::min(left, .02); step(d); left -= d; } us += t; dirty = false; }
  int mv(int p) override { wait(200); double v = V[pn(p)]; if (p == hc::P_D6 || p == hc::P_D7) return v > 1.65 ? 3300 : 0; v = std::min(v, adcEnd) + (std::uniform_real_distribution<double>(-1, 1)(g)) * noise; return (int)(std::max(0., v) * 1000); }
  bool isLow(int p) override { if (dirty) wait(20); return V[pn(p)] < .8; }
  bool alive(const char* c, const char* v) { std::string s = c; if (V[n(s + v)] - V[n(s + " GND")] < 2.7 || V[n(s + " GND")] > .3) return false; return true; }
  bool answers(bool x, uint8_t a) override {
    const char* c = a == 0x40 ? "INA219" : a == 0x4A ? "BNO085" : nullptr; if (!c) return false; if ((a == 0x40 && inaDead) || (a == 0x4A && bnoDead)) return false;
    int sda = x ? hc::P_SCL : hc::P_SDA, scl = x ? hc::P_SDA : hc::P_SCL; std::string s = c; bool ok = true;
    wait(200); ok = alive(c, a == 0x40 ? " VCC" : " VIN") && V[n(s + " SDA")] > 2.3 && V[n(s + " SCL")] > 2.3;
    low(sda, true); wait(50); ok = ok && V[n(s + " SDA")] < .9 && V[n(s + " SCL")] > 2.3; low(sda, false); low(scl, true); wait(50); ok = ok && V[n(s + " SCL")] < .9 && V[n(s + " SDA")] > 2.3; low(scl, false); wait(50); return ok;
  }
  int railMv() override { wait(200); return (int)((V[n("INA219 VIN-")] - V[n("INA219 GND")]) * 1000); }
};
