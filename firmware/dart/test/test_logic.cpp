// PC tests of the KEDGE dart logic (kedge_logic.h v4.6, dart v37) against a simple plant model.
//   cd firmware/dart/test && ./run_tests.sh       (or: g++ -std=c++17 -O1 -Wall -I../kedge_dart -o test_logic test_logic.cpp && ./test_logic)
// Writes out/status_*.json and out/flightlog_*.json for the JSON check in run_tests.sh.
#include "kedge_logic.h"
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <functional>
#include <string>
#include <vector>
#include <array>
#include <sys/stat.h>
using namespace kedge;

// ------------------------------------------------------------------------------------------------- plant model
// v34 dart (firmware v4.3). Positions are "ms of travel". Leg (the KICK channel): 0 = folded (groove floor, stall),
// legEnd = 3800 = its far stop, the bed in the nose top (stall). Deploy 0 = folded, 1550 = pods fully down (stall at
// both ends). Currents in mA at 2S. No foot: the foot channel is not wired (draws nothing; any drive is counted).
// Attitude: tilt (deg off belly down) and side (+1 / -1: which flank is down) give the BNO085 gravity (roll about the
// nose axis), the way the study sim (kedge/sim_righting) sees v34 rest and move:
//   belly up (inv): the leg pad meets the ground at legLiftAt; from there the leg lifts the dart (tilt falls linearly
//     to 90 at legOverAt), then it goes over and lands on a flank at flipTo (the sim: about 40 deg). Folding the leg
//     before that lets it back down. flipFails: the leg cannot lift it (stalls at contact).
//   on a flank (tilt 15 or more): the pods going down roll it: the tilt falls to 0 over rollSpan of pod travel
//     (rollStuck: it does not roll, the pods stall at contact).
//   belly down, or on a flank: the leg swings in air to its far stop.
// Ground (v37, kedge/entry37.py; ground = true): belly down on the soil the tips touch at 18.2 of the 49.75 deg; from
//   there they carry the tail (up to 26 deg), the deploy worm draws 112 mA and turns at 45 %, until the drills, once
//   they bite, have pulled the tail back down.
// Slipped couplers (v37, the tail slap of a hard landing, slap()): each pod sits on the motor's stub in a printed D hole.
//   A pod that was slapped down has opened the hole on the side that FOLDS it: from then on it can sit anywhere between
//   the motor's own angle (the motor pushes it down with the good edge) and gap[i] further down (the motor only pulls it
//   up from there). Belly down it hangs at the far end until its tip touches; the tail's weight pushes it back.
static uint32_t nowRef = 0;                    // the test clock, for the plant
struct Plant {
  int mdir[4] = {0, 0, 0, 0}, duty[4] = {0, 0, 0, 0};
  double kick = 0, deploy = 0;
  uint32_t legEnd = 3800, deployEnd = 1550;
  double gap[2] = {0, 0}, podF[2] = {0, 0};      // left, right: play after a slip (ms of travel), and where the pod is in it
  double pod(int i) const { return podF[i] < deploy ? deploy : podF[i] > deploy + gap[i] ? deploy + gap[i] : podF[i]; }
  double lowest() const { return fmax(pod(0), pod(1)); }
  double highest() const { return fmin(pod(0), pod(1)); }
  void slap(double degL, double degR) { double g[2] = {degL, degR}; for (int i = 0; i < 2; i++) { gap[i] = g[i] * deployEnd / 49.75; podF[i] = deploy + gap[i]; } }
  int lowSide() const { return side > 0 ? 0 : 1; }   // the pod a flank rests on
  // the motor pushes pod i down (good edge) / pulls it up (worn edge)
  bool pushes(int i) const { return pod(i) <= deploy + 0.01; }
  bool pulls(int i) const { return pod(i) >= deploy + gap[i] - 0.01; }
  double tilt = 0, invRest = 175, flipTo = 40, legLiftAt = 400, legOverAt = 2400, rollSpan = 600, rollFrom = -1, flankRest = 0;
  int side = 1, flipSide = -1; bool inv = false, flipFails = false, rollStuck = false;
  double slope = 0; bool slopeDown = false; int up = 1;   // v4.8: the ground falls by so many deg, nose downhill or across (up = the uphill side)
  double worse = 0, rollEnds = 0;                // a roll that first gets so many deg worse; the lean to the ground at which a wall or a stone stops it
  uint32_t legPause = 0;                         // a weak leg motor stands still so long at the hardest point of the lift (stall current)
  double sagTo = 0;                              // pods stopped part way through a roll: the hold sags back to this tilt (coupler play)
  bool shortCircuit = false, spike = false, inaDead = false, drillJam = false, kickNoStow = false, drillStallFwd = false;
  float railV = 7.6f;
  float drillPaused = 380;
  int open = -1;                               // this motor's wire is open (draws nothing)
  double deployJamBackAt = -1;                  // going up, the pods jam here (stall current)
  double soilAt = -1; uint32_t deployOnT = 0;  // v4.1 soil: past soilAt the pods move only for 300 ms after each (re)start, with the drills cutting
  // the motors' real speed: free speed goes with the rail voltage, a load takes its share of the stall torque off it (physV)
  bool physV = false; double loadSpeed = 0.45, firmAt = 1e9; float podStall = 185;   // firmAt: from here the soil holds the pods whatever the drills do
  // the leg lifting the dart as the study sim sees it: 0.70 of the 8 V stall torque on average, 0.76 at the peak (7.8 s at 8.0 V,
  // 10.8 s at 7.2 V, 15.9 s at 6.6 V; 143, 158, 172 mA at refV)
  double podStep() const { return !physV ? (carrying() ? loadSpeed : 1.0) : fmax(0.02, railV / 8.0 - (carrying() ? 1 - loadSpeed : 0.0)); }
  double legStep() const { return !physV ? 1.0 : fmax(0.0, railV / 8.0 - (lifting() ? 0.70 : 0.0)); }
  float drillMa = -1;                           // drill check: what the pair takes in air (-1 = the plant)
  bool drillFree = false;                       // v4.9: the drills turn and bite nothing (100 mA)
  bool drillHeavy = false;                      // drills near their stall while the pods push in soil (560 mA)
  bool soilStuck(uint32_t now) const { return (!inv && flankRest == 0 && lowest() >= firmAt && mdir[DEPLOY] > 0) || (!inv && flankRest == 0 && soilAt >= 0 && ((pushes(0) && pod(0) >= soilAt && pod(0) < deployEnd) || (pushes(1) && pod(1) >= soilAt && pod(1) < deployEnd)) && (now - deployOnT > 300 || mdir[DRILLS] <= 0)); }
  bool atDown() const { return (pushes(0) && pod(0) >= deployEnd) || (pushes(1) && pod(1) >= deployEnd); }
  bool atFold() const { return (pulls(0) && pod(0) <= 0) || (pulls(1) && pod(1) <= 0); }
  bool jamBack() const { return deployJamBackAt >= 0 && ((pulls(0) && pod(0) <= deployJamBackAt) || (pulls(1) && pod(1) <= deployJamBackAt)); }
  double kickJamBackAt = -1;                    // coming back, the leg jams here and draws stall current
  bool ground = false; double depth = 0, sink = 8; uint32_t biteAt = 0;   // ground: mm the tips are in, mm/s they go in, when they bite (clock)
  uint32_t drillsOnT = 0; int spinAtTouch = -1;  // ms the drills had been turning when the tips touched
  double tipAt(double p) const { return 106.6 * sin(49.75 * p / deployEnd * 3.14159265 / 180) - 32; }   // that pod's tip under the belly plane, mm
  double tipBelow() const { return tipAt(lowest()); }
  bool carrying() const { return tailLift() > 0 && ((pushes(0) && tipAt(pod(0)) > depth) || (pushes(1) && tipAt(pod(1)) > depth)); }
  double tailLift() const { double l = tipBelow() - depth; return ground && !inv && flankRest == 0 && l > 0 ? l : 0; }
  double tailDeg() const { return 26.2 / 46.3 * tailLift(); }
  // v5.0 the leg out in front (belly down): from legReach on it presses the nose up by legTurn degrees; when the drills have sunk
  // the tail that far the nose is on the ground again and the leg hangs in the air. legTurn 0 = a hole under it
  double legTurn = 5, legReach = 3000; bool legJamFwd = false;
  bool legStands() const { return !inv && flankRest == 0 && ground && lowest() >= deployEnd * 0.9 && kick >= legReach; }
  double legLiftDeg() const { if (!legStands()) return 0; double t = tailDeg(); return t - legTurn > 26 - 2 * legTurn ? legTurn : fmax(0.0, t - (26 - 2 * legTurn)); }
  void pose(double t, int sd) { tilt = t; side = sd; inv = t >= 110; flankRest = (!inv && t >= 15) ? t : 0; if (inv) invRest = t; rollFrom = -1; }
  bool flank() const { return !inv && flankRest > 0; }
  bool pausing() const { return legPause && lifting() && kick >= 1200; }
  bool lifting() const { return inv && kick >= legLiftAt; }
  bool rollBlocked() const { return rollStuck && flank() && rollFrom >= 0 && pod(lowSide()) >= rollFrom + 100; }
  float motorMa(int m) const {
    int d = mdir[m]; if (!d || m == open) return 0;
    switch (m) {
      case KICK:
        if (d > 0 && legJamFwd && kick >= 1000) return 185;
        if (d > 0 && legStands() && kick < legEnd) return 90;
        if (d > 0) return kick >= legEnd || pausing() ? 185 : lifting() ? (flipFails ? 185 : physV ? (float)(25 + 155 * fmin(1.0, 0.76 * 8.0 / railV)) : 90) : 25;
        if (kickJamBackAt >= 0 && kick <= kickJamBackAt) return 185;
        return (kick > 0 || kickNoStow) ? 30 : 185;
      case FOOT: return 0;                       // v34: nothing on DRV#2 B
      case DEPLOY:
        if (d > 0 && (soilStuck(nowRef) || rollBlocked())) return podStall;
        if (d > 0) return !atDown() ? (flank() && rollFrom >= 0 ? 70 : carrying() ? 112 : 30) : podStall;
        return jamBack() || atFold() ? podStall : 30;
      case DRILLS:
        // digging once the augers are in the soil; slightly less while the pods pause (the auger keeps cutting)
        if (d > 0 && drillMa >= 0) return drillMa;
        if (d > 0 && drillFree) return 100;
        if (d > 0 && drillHeavy && lowest() > 200) return 520;
        if (d > 0) return drillStallFwd ? 700 : lowest() > 200 ? ((mdir[DEPLOY] > 0 || lowest() >= deployEnd) ? 420 : drillPaused) : (mdir[DEPLOY] > 0 ? 300 : 140);
        return drillJam ? 750 : 200;
    }
    return 0;
  }
  float total() const { float s = 0; for (int m = 0; m < 4; m++) s += motorMa(m) * (duty[m] / 255.f) * (duty[m] / 255.f) * railV / 8.0f; return shortCircuit || spike ? 3000 : s; }
  void step(uint32_t dt) {
    if (mdir[KICK] > 0 && pausing()) legPause = legPause > dt ? legPause - dt : 0;
    else if (mdir[KICK] > 0 && kick < legEnd && !(flipFails && lifting()) && !(legJamFwd && kick >= 1000) && open != KICK) kick += dt * legStep();
    if (mdir[KICK] < 0 && kick > 0 && !kickNoStow && !(kickJamBackAt >= 0 && kick <= kickJamBackAt) && open != KICK) kick -= dt;
    if (kick < 0) kick = 0;
    if (kickNoStow && mdir[KICK] < 0 && kick > 2000) kick -= dt;   // jams half way back
    if (mdir[DEPLOY] > 0 && flank() && rollFrom < 0 && pushes(lowSide())) rollFrom = pod(lowSide());   // the pods meet the ground and push
    if (mdir[DEPLOY] > 0 && !atDown() && !soilStuck(nowRef) && !rollBlocked() && open != DEPLOY) deploy += dt * podStep();
    if (mdir[DRILLS] <= 0) drillsOnT = nowRef;
    if (ground && spinAtTouch < 0 && tipBelow() > 0) spinAtTouch = (int)(nowRef - drillsOnT);
    if (ground && mdir[DRILLS] > 0 && tailLift() > 0 && nowRef >= biteAt) depth += sink * dt / 1000.0;
    if (ground && mdir[DRILLS] < 0 && depth > 0) depth -= sink * dt / 1000.0;
    if (mdir[DEPLOY] < 0 && !atFold() && !jamBack() && open != DEPLOY) deploy -= dt;
    if (deploy < -fmin(gap[0], gap[1])) deploy = -fmin(gap[0], gap[1]);
    for (int i = 0; i < 2; i++) {                // where the pods sit in their play
      podF[i] = pod(i); double lo = fmax(deploy, 0), hi = fmin(deploy + gap[i], deployEnd);
      if (inv) podF[i] = fmax(lo, podF[i] - 4.0 * dt);                    // upside down they fall shut
      else if (!flank()) for (uint32_t k = 0; k < 4 * dt; k++) {
        double t = tipAt(podF[i]);
        if (ground && t > depth && podF[i] - 1 >= lo) podF[i] -= 1;       // the tail's weight pushes the pod back
        else if ((!ground || t < depth) && podF[i] + 1 <= hi) podF[i] += 1; else break;
      }
    }
    // attitude
    if (inv) {
      if (lifting() && kick >= legOverAt && !flipFails) { inv = false; tilt = flankRest = flipTo; side = flipSide; rollFrom = -1; if (flipTo < 15) flankRest = 0; }
      else tilt = kick <= legLiftAt ? invRest : invRest - (invRest - 90) * (kick - legLiftAt) / (legOverAt - legLiftAt);
    } else if (flank() && rollFrom >= 0 && !rollStuck) {
      if (mdir[DEPLOY] || sagTo <= 0) {
        double f = 1 - (pod(lowSide()) - rollFrom) / rollSpan; f = f < 0 ? 0 : f > 1 ? 1 : f;
        tilt = flankRest * f; if (f > 0.5) tilt += worse * (1 - f) * 2; else tilt += worse * f * 2; if (tilt < rollEnds) tilt = rollEnds;
        if (tilt < 5) { tilt = 0; flankRest = 0; rollFrom = -1; }   // on its belly: it stays there
      } else if (tilt < sagTo) tilt = sagTo;     // pods held part way: the hold sags back
    }
  }
};

static Plant P; static uint32_t NOW; static std::vector<std::string> LOG;
static std::vector<std::vector<int>> DUTY;   // not used beyond direction, kept for debugging
static int FOOT_DRIVEN = 0;                    // v34: times the firmware drove the (missing) foot
static void setM(int m, int d, int duty) { if (m == DEPLOY && (duty ? d : 0) != P.mdir[DEPLOY]) P.deployOnT = NOW; if (m == FOOT && d && duty) FOOT_DRIVEN++; P.mdir[m] = duty ? d : 0; P.duty[m] = duty; }
static float cur() { return P.inaDead ? NAN : P.total(); }
static float rail() { return P.railV; }
static std::string LONGEST;                    // longest event line seen: the sketch's event queue holds 63 characters
static void lg(const char* s) { char b[160]; snprintf(b, sizeof b, "%6u ms  %s", NOW, s); LOG.push_back(b); if (strlen(s) > LONGEST.size()) LONGEST = s; }
static int VIDEO_PIN = -1;                     // last level written to the video switch pin (-1 = never)
static void vid(bool on) { VIDEO_PIN = on ? 1 : 0; }
// v4.8: a real sensor in a shaking dart: NOISE = deg rms (half of it new in every reading, half slow, 50 ms), SPIKES a second of one
// reading 10 to 15 deg wrong, LAG in readings of 5 ms
static double NOISE = 0, SPIKES = 0; static int LAG = 0; static unsigned RSEED = 1; static double nSlow[2]; static std::vector<std::array<float, 3>> LAGQ;
static double rnd() { RSEED = RSEED * 1103515245u + 12345u; return ((RSEED >> 8) & 0xFFFFFF) / 16777216.0; }
static double gauss() { return sqrt(-2 * log(1 - rnd())) * cos(6.2831853 * rnd()); }
static void shake(float g[3]) {                // turns the gravity reading by two small angles
  double e[2], w = exp(-5 / 50.0), s = NOISE * 0.70710678 / 57.29578;
  for (int i = 0; i < 2; i++) { nSlow[i] = w * nSlow[i] + sqrt(1 - w * w) * s * gauss(); e[i] = nSlow[i] + s * gauss(); }
  if (rnd() < SPIKES * 0.005) { double b = 6.2831853 * rnd(), m = (10 + 5 * rnd()) / 57.29578; e[0] += m * cos(b); e[1] += m * sin(b); }
  double y = g[1] * cos(e[0]) - g[2] * sin(e[0]), z = g[1] * sin(e[0]) + g[2] * cos(e[0]), x = g[0] * cos(e[1]) + z * sin(e[1]);
  z = -g[0] * sin(e[1]) + z * cos(e[1]);
  LAGQ.push_back({(float)x, (float)y, (float)z}); if ((int)LAGQ.size() > LAG + 1) LAGQ.erase(LAGQ.begin());
  for (int i = 0; i < 3; i++) g[i] = LAGQ[0][i];
}
static float GRAV[3] = {0, 0, 9.81f};          // gravity reaction in chip axes while still (chip +z up = belly down)
static bool ATT = true;                        // GRAV follows the plant's attitude (false: a test sets GRAV itself)

// IMU feed: |a| trace in g. imuOn=false = BNO085 silent. fresh() puts the dart at rest (1 g): a trace lambda left from an
// earlier test may hold a reference to a variable of that test.
static std::function<float(uint32_t)> ACC = [](uint32_t) { return 1.0f; };
static bool IMU_ON = true;
static Kedge K;
static void freshDart();
static void fresh() { ACC = [](uint32_t) { return 1.0f; }; IMU_ON = true; freshDart(); }
static void freshDart() { K = Kedge(); P = Plant(); NOW = 0; LOG.clear(); VIDEO_PIN = -1; GRAV[0] = GRAV[1] = 0; GRAV[2] = 9.81f; ATT = true; FOOT_DRIVEN = 0; NOISE = SPIKES = 0; LAG = 0; LAGQ.clear(); nSlow[0] = nSlow[1] = 0;
                      K.io = {setM, cur, rail, lg, vid}; K.boot(F_NONE, NOW); }
static void setGrav(float x, float y, float z) { ATT = false; GRAV[0] = x; GRAV[1] = y; GRAV[2] = z; }


static void run(uint32_t ms) {
  for (uint32_t i = 0; i < ms; i += 5) {
    NOW += 5; nowRef = NOW; P.step(5);
    if (ATT && P.slope != 0) {                   // up in the ground's axes (x to the nose, y left, z off the ground), then the tail's lift, then the lean
      double s = P.slope / 57.29578, p = P.tailDeg() / 57.29578, l = P.side * P.tilt / 57.29578, x = P.slopeDown ? -sin(s) : 0, y = P.slopeDown ? 0 : P.up * sin(s), z = cos(s);
      double x1 = x * cos(p) - z * sin(p), z1 = x * sin(p) + z * cos(p);
      GRAV[0] = (float)(9.81 * x1); GRAV[1] = (float)(9.81 * (y * cos(l) + z1 * sin(l))); GRAV[2] = (float)(9.81 * (z1 * cos(l) - y * sin(l)));
    } else if (ATT) { float r = (float)(P.tilt + P.tailDeg() - P.legLiftDeg()) * 3.14159265f / 180; GRAV[0] = 0; GRAV[1] = P.side * 9.81f * sinf(r); GRAV[2] = 9.81f * cosf(r); }
    if (IMU_ON) {
      float a = ACC(NOW); K.onAccel(a, NOW);
      float q[4] = {1, 0, 0, 0}, v[3] = {GRAV[0] / 9.81f * a * 9.81f, GRAV[1] / 9.81f * a * 9.81f, GRAV[2] / 9.81f * a * 9.81f};
      if (NOISE > 0 || LAG) shake(v);
      K.imuSample(NOW, q, v);
    }
    K.tick(NOW);
  }
}
static bool allOff() { for (int m = 0; m < 4; m++) if (P.mdir[m]) return false; return true; }
static uint32_t when(const char* s) { for (auto& l : LOG) if (l.find(s) != std::string::npos) return (uint32_t)atoi(l.c_str()); return 0; }
static bool logged(const char* s) { for (auto& l : LOG) if (l.find(s) != std::string::npos) return true; return false; }
static void dumpLog() { for (auto& l : LOG) printf("     %s\n", l.c_str()); }
static std::string ph() { return phaseName(K.phase()); }

static int fails = 0, checks = 0;
#define CHECK(c, msg) do { checks++; if (!(c)) { printf("FAIL: %s  (%s:%d)\n", msg, __FILE__, __LINE__); fails++; } else printf("ok:   %s\n", msg); } while (0)
static void section(const char* s) { printf("\n== %s\n", s); }

// runs the plant until the sequence stops or the limit passes; records each phase seen
static std::vector<std::string> PHASES;
static void runWatch(uint32_t ms) {
  for (uint32_t t = 0; t < ms; t += 5) {
    run(5);
    std::string p = ph(); if (PHASES.empty() || PHASES.back() != p) PHASES.push_back(p);
  }
}
static std::string phases() { std::string s; for (auto& p : PHASES) { if (!s.empty()) s += ">"; s += p; } return s; }

static std::string statusJson() { static char b[1400]; K.status(b, sizeof b, 1.5f, -3.2f, NOW, 7.6f, "poweron"); return b; }
static std::string logJson(int cap = 512) {
  LogJson w; w.begin(&K.log, phaseName(K.phase()), K.flight.launched, K.flight.tLaunch, K.flight.st == Flight::LANDED, K.flight.tLand, K.flight.how);
  std::string out; std::vector<char> buf(cap); int n, maxN = 0;
  while ((n = w.chunk(buf.data(), cap)) > 0) { out.append(buf.data(), n); if (n > maxN) maxN = n; }
  if (maxN >= cap) out += "CHUNK_OVERFLOW";
  return out;
}
static void save(const char* name, const std::string& s) { mkdir("out", 0755); std::string p = std::string("out/") + name; FILE* f = fopen(p.c_str(), "w"); if (f) { fputs(s.c_str(), f); fclose(f); } }
static int countSamples(const std::string& j) { size_t p = j.find("\"samples\":["); if (p == std::string::npos) return -1; int n = 0; for (size_t i = p + 11; i < j.size(); i++) if (j[i] == '[') n++; return n; }

// synthetic flight traces (|a| in g), t0 = launch start
static float flightTrace(uint32_t t, uint32_t t0) {
  if (t < t0) return 1.0f + 0.03f * sinf(t * 0.05f);                // on the rail, small vibration
  uint32_t d = t - t0;
  if (d < 25) return 8.0f;                                           // spring push, BNO085 saturates at 8 g
  if (d < 1000) return 0.4f + 0.2f * sinf(d * 0.07f);                // ballistic flight: drag and spin only
  if (d < 1015) return 8.0f;                                         // impact (saturated)
  if (d < 1150) return 2.0f + 0.8f * sinf(d * 0.3f);                 // settles
  return 1.0f + 0.02f * sinf(d * 0.11f);                             // still on the ground
}

int main() {
  // ===================================================================================================== pin map
  section("pin map (DRV8833 #3 freed)");
  {
    bool distinct = true; std::vector<int> g;
    for (int m = 0; m < NMOT; m++) { g.push_back(PINS[m].gpioA); g.push_back(PINS[m].gpioB); }
    g.push_back(PIN_SDA_GPIO); g.push_back(PIN_SCL_GPIO);
    for (size_t i = 0; i < g.size(); i++) for (size_t j = i + 1; j < g.size(); j++) if (g[i] == g[j]) distinct = false;
    CHECK(distinct, "8 motor pins + SDA/SCL are 10 different GPIOs");
    bool onlyTwo = N_DRIVERS == 2; for (int m = 0; m < NMOT; m++) onlyTwo &= PINS[m].drv == 1 || PINS[m].drv == 2;
    CHECK(onlyTwo, "only DRV#1 and DRV#2 are used: DRV#3 is off the dart");
    CHECK(PINS[DEPLOY].drv == 1 && PINS[DEPLOY].ch == 'A' && PINS[KICK].drv == 1 && PINS[KICK].ch == 'B', "DRV#1 A = deploy, B = righting leg (the old kick channel)");
    CHECK(PINS[DRILLS].drv == 2 && PINS[DRILLS].ch == 'A', "DRV#2 channel A = both drill motors");
    CHECK(PINS[FOOT].drv == 2 && PINS[FOOT].ch == 'B', "DRV#2 channel B (D6/D7) = the old foot channel, not wired on v34");
    bool uniq = true; for (int a = 0; a < NMOT; a++) for (int b = a + 1; b < NMOT; b++) if (PINS[a].drv == PINS[b].drv && PINS[a].ch == PINS[b].ch) uniq = false;
    CHECK(uniq, "every motor has its own driver channel");
    // XIAO ESP32S3 Dn -> GPIO (Seeed pinout): D0 1, D1 2, D2 3, D3 4, D4 5, D5 6, D6 43, D7 44, D8 7, D9 8, D10 9
    auto gpioOf = [](const char* l) { static const int map[] = {1, 2, 3, 4, 5, 6, 43, 44, 7, 8, 9}; int n = atoi(l + 1); return (n >= 0 && n <= 10) ? map[n] : -1; };
    bool labels = true; for (int m = 0; m < NMOT; m++) labels &= gpioOf(PINS[m].labelA) == PINS[m].gpioA && gpioOf(PINS[m].labelB) == PINS[m].gpioB;
    CHECK(labels && PIN_SDA_GPIO == 5 && PIN_SCL_GPIO == 6, "Dn labels match the XIAO ESP32S3 GPIO numbers (SDA D4, SCL D5)");
    CHECK(PINS[FOOT].gpioA == 43 && PINS[DRILLS].gpioA != 43 && PINS[DRILLS].gpioB != 44, "reset-twitch pins D6/D7 carry nothing on v34, drills on D8/D9");
    Tuning t;
    CHECK(700 < DRV_CHANNEL_MAX_MA && t.stallMa[DRILLS] < 700, "drill pair stall 700 mA fits one 1.2 A channel; drill stall threshold below it");
    CHECK(t.tripMa > 180 + 180 + 700 + 550 && t.tripMa < 3200, "trip above all four stalled (1610 mA) and inside the INA219 3.2 A range");
    CHECK(sizeof(Sample) == 20 && sizeof(Log) < 12300, "flight log RAM: 600 x 20 B samples, under 12.3 kB");
  }

  // ===================================================================================================== boot
  section("boot");
  { fresh(); CHECK(allOff() && ph() == "IDLE" && K.fault == F_NONE, "boot: all motors off, phase IDLE");
    fresh(); K.boot(F_BROWNOUT, NOW); CHECK(allOff() && ph() == "FAULT" && std::string(faultName(K.fault)) == "BROWNOUT", "boot after brownout: motors off, phase FAULT (BROWNOUT)");
    K.stop(NOW); CHECK(ph() == "IDLE" && K.fault == F_NONE, "stop clears the boot fault");
    fresh(); K.boot(F_WATCHDOG, NOW); CHECK(ph() == "FAULT" && std::string(faultName(K.fault)) == "WATCHDOG", "boot after watchdog reset: phase FAULT (WATCHDOG)"); }

  // ===================================================================================================== auto anchor
  section("auto anchor (belly down: no righting)");
  { fresh(); run(500); LOG.clear(); uint32_t tA = NOW; PHASES.clear(); PHASES.push_back(ph()); CHECK(K.startAuto(NOW) == nullptr, "auto accepted from IDLE"); bool legMoved = false;
    for (int i = 0; i < 4000; i++) { runWatch(5); if (P.mdir[KICK]) legMoved = true; }
    dumpLog();
    CHECK(K.seq == DONE && ph() == "ANCHORED", "auto sequence reaches anchored, phase ANCHORED");
    uint32_t td = when("deploy with"), tp = when("pods down"), ta = when("anchored, holding");
    CHECK(logged("upright (tilt 0 deg)") && td - tA < 50 && !logged("righting"), "belly down (tilt under 15 deg): no righting, the pods start at once");
    CHECK(!legMoved && P.kick == 0 && FOOT_DRIVEN == 0, "the leg stays folded and the foot is never driven");
    CHECK(tp >= 1550 + td && tp < td + 4000, "deploy stops on its own stall although the drills draw more");
    CHECK(ta > tp && ta >= tp + 4900 && ta < tp + 5600, "tail down all the time: the drills finish 5 s after the pods stop");
    CHECK(allOff(), "everything off at the end");
    CHECK(phases() == "IDLE>ANCHORING>ANCHORED", "phases IDLE > ANCHORING > ANCHORED");
    CHECK(K.startAuto(NOW) != nullptr && std::string(K.startAuto(NOW)) == "already anchored, release first", "auto refused when already anchored"); }
  { fresh(); K.startAuto(NOW); run(1000); { const char* r = K.key('3', 1500, NOW); CHECK(r && std::string(r) == "busy" && K.seq == D_DEPLOY, "manual keys refused while auto runs"); }
    CHECK(K.startRelease(NOW) != nullptr, "release refused while auto runs (busy)");
    uint32_t s0 = K.seqStart; run(100); CHECK(K.startAuto(NOW) == nullptr && K.seqStart == s0 && K.seq == D_DEPLOY, "repeated /auto while anchoring: accepted, not restarted");
    K.key(' ', 0, NOW); run(10); CHECK(allOff() && K.seq == ABORTED && ph() == "IDLE", "space aborts the auto sequence, everything off"); }
  { fresh(); K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); run(500); P.drillStallFwd = true; run(2000);
    CHECK(K.seq == DONE && logged("depth limited") && allOff(), "drills stalling in the finishing phase stop early (the 67 % guard) and count as anchored"); }
  { fresh(); K.tu.drillGuardFrac = 9; K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); run(500); P.drillStallFwd = true; run(2000);
    CHECK(K.seq == DONE && logged("drills stalled") && allOff(), "...with the guard set out of reach the plain stall check does it"); }
  { fresh(); P.kick = 2000; K.kickPos = 2000; P.kickNoStow = true; K.startAuto(NOW); run(17000);   // leg out (by hand), never reaches its fold stop
    CHECK(logged("leg to its fold stop first") && K.seq == ABORTED && std::string(faultName(K.fault)) == "KICK_TIMEOUT" && ph() == "FAULT" && allOff() && P.deploy == 0,
          "leg out at /auto: folded first; never reaching its fold stop: KICK_TIMEOUT, all off, pods never driven"); }

  // ===================================================================================================== release
  section("release");
  { fresh(); K.startAuto(NOW); run(20000); LOG.clear(); PHASES.clear();
    uint32_t t0 = NOW; CHECK(K.startRelease(NOW) == nullptr, "release accepted from ANCHORED");
    run(100); CHECK(P.mdir[DRILLS] == -1 && P.mdir[DEPLOY] == 0 && P.mdir[KICK] == 0 && P.mdir[FOOT] == 0, "release step 1: drills unscrew alone");
    CHECK(K.startRelease(NOW) == nullptr && K.seqStart == t0 && K.startAuto(NOW) != nullptr, "repeated /release accepted without restart; /auto refused while releasing");
    run(K.tu.drillLeadMs); CHECK(P.mdir[DRILLS] == -1 && P.mdir[DEPLOY] == -1, "release step 2: pods lift while the drills keep unscrewing (no deploy-alone lead: augers may still be in soil)");
    runWatch(20000);
    dumpLog();
    uint32_t td = when("release: done");
    CHECK(td >= t0 + 6000 + 1550 && td < t0 + 6000 + 3500, "pods stop on the stowed-end stall, then the release is done");
    CHECK(!logged("leg folding") && FOOT_DRIVEN == 0, "no leg step (the anchor left it folded) and no foot step");
    CHECK(K.seq == RELEASED && allOff() && P.kick == 0 && P.deploy == 0, "released: legs stowed, all motors off");
    CHECK(phases() == "RELEASING>IDLE", "phases RELEASING > IDLE");
    std::string s = statusJson(); CHECK(s.find("\"seq\":\"released\"") != std::string::npos, "status seq 'released'"); }
  { fresh(); K.startAuto(NOW); run(20000); P.drillJam = true; K.startRelease(NOW); run(6000);   // v4.1: rocked 5 times first
    CHECK(std::string(faultName(K.fault)) == "DRILL_JAM" && ph() == "FAULT" && allOff() && K.rocks == 5 && logged("rocking"), "drills jammed on the way out: rocked 5 times, then DRILL_JAM, all off"); }
  { fresh(); K.startAuto(NOW); run(20000); P.kickNoStow = true; P.kick = 3800; K.kickPos = 3800; K.startRelease(NOW); run(30000);   // leg out (by hand)
    CHECK(logged("leg folding") && std::string(faultName(K.fault)) == "KICK_TIMEOUT" && allOff(), "leg out at the release and never reaching its fold stop: KICK_TIMEOUT within 15 s"); }
  { fresh(); K.tu.releaseMaxMs = 4000; K.startAuto(NOW); run(20000); K.startRelease(NOW); run(8000);
    CHECK(std::string(faultName(K.fault)) == "SEQ_TIMEOUT" && allOff(), "whole-sequence time limit: SEQ_TIMEOUT, all off"); }
  { fresh(); K.startRelease(NOW); run(30000); CHECK(K.seq == RELEASED, "release from IDLE with legs already stowed still ends (stall at once)"); }

  // ===================================================================================================== manual keys
  section("manual keys, deadman, stall");
  { fresh(); for (int i = 0; i < 10; i++) { K.key('2', 350, NOW); run(150); } CHECK(P.mdir[KICK] == 1, "WiFi hold: repeats keep the leg running");
    run(400); CHECK(P.mdir[KICK] == 0, "WiFi hold: key released, stops within the 350 ms deadman"); }
  { fresh(); K.key('2', 1500, NOW); run(1400); CHECK(P.mdir[KICK] == 1, "serial key runs 1.5 s"); run(200); CHECK(P.mdir[KICK] == 0, "serial key stops after 1.5 s"); }
  { fresh(); const char* a = K.key('4', 1500, NOW); const char* b = K.key('$', 350, NOW); run(500);
    CHECK(a && b && std::string(a) == "no foot on this dart" && std::string(b) == "no foot on this dart" && FOOT_DRIVEN == 0 && allOff(), "keys 4 and $ refused 'no foot on this dart', nothing driven"); }
  { fresh(); K.key('3', 999999, NOW); run(7900); CHECK(P.mdir[DRILLS] == 1, "manual run capped..."); run(200); CHECK(P.mdir[DRILLS] == 0, "...at 8 s whatever ms was asked"); }
  { fresh(); for (int i = 0; i < 70; i++) { K.key('3', 350, NOW); run(150); }
    CHECK(P.mdir[DRILLS] == 0, "held key (repeats every 150 ms) stops at the 8 s hold cap");
    CHECK(K.key('3', 350, NOW) != nullptr && P.mdir[DRILLS] == 0, "...and stays off while the key is still held");
    run(700); CHECK(K.key('3', 350, NOW) == nullptr, "released and pressed again: runs"); }
  { fresh(); P.inaDead = true; run(20); for (int i = 0; i < 20; i++) { K.key('1', 350, NOW); run(150); }
    CHECK(!K.inaOk && P.mdir[DEPLOY] == 0, "no current sensor: a held key stops after 2 s"); }
  { fresh(); K.key('-', 0, NOW); K.key('-', 0, NOW); K.key('-', 0, NOW); K.key('-', 0, NOW);   // speed 155
    P.kick = 0; K.key('@', 1500, NOW); run(700);
    CHECK(P.mdir[KICK] == 0 && logged("stalled: leg"), "stall threshold scales with speed (leg stall still caught at speed 155 in the plant)");
    K.startAuto(NOW); run(10); CHECK(K.duty() == 255, "sequences always run at full duty"); }
  { fresh(); P.deploy = 1550; K.key('1', 5000, NOW); K.key('3', 5000, NOW); run(1300);
    CHECK(P.mdir[DEPLOY] == 0 && logged("stalled"), "two manual motors: one stalled (deploy in its end + drills working) is caught"); }
  { fresh(); for (int i = 0; i < 20; i++) { K.key('@', 350, NOW); run(150); }   // leg already folded: held into the stop
    CHECK(P.mdir[KICK] == 0 && logged("stalled: leg"), "held key into an end stop: stall stops it although repeats keep coming");
    run(600); CHECK(K.key('@', 350, NOW) == nullptr, "after the key is released it may be tried again");
    run(100); K.stop(NOW, false); CHECK(K.key('2', 350, NOW) == nullptr && P.mdir[KICK] == 1, "after a stop the other direction is never locked"); }
  { fresh(); P.deploy = 1550; K.key('1', 1500, NOW); run(600); CHECK(P.mdir[DEPLOY] == 0 && logged("stalled: deploy"), "deploy driven into its end: stall stop"); }
  { fresh(); K.key('3', 1500, NOW); K.key('2', 1500, NOW); run(100); K.linkLost(NOW); CHECK(allOff() && logged("WiFi client lost"), "WiFi client lost: manual motors stop at once"); }
  { fresh(); K.startAuto(NOW); run(700); K.linkLost(NOW); CHECK(K.seq == D_DEPLOY && K.dir[DEPLOY] == 1, "WiFi lost during auto: the sequence carries on"); }
  { fresh(); CHECK(std::string(K.key('x', 100, NOW)) == "unknown key", "unknown key refused"); }

  // ===================================================================================================== faults
  section("faults");
  { fresh(); K.key('3', 1500, NOW); run(100); P.shortCircuit = true; run(30); P.shortCircuit = false;
    CHECK(P.mdir[DRILLS] == 0 && ph() == "FAULT" && std::string(faultName(K.fault)) == "OVERCURRENT", "over-current trip: all off, FAULT OVERCURRENT");
    K.stop(NOW); CHECK(ph() == "IDLE", "stop clears the fault"); }
  { fresh(); K.key('3', 1500, NOW); run(300); P.spike = true; run(5); P.spike = false; run(50); CHECK(P.mdir[DRILLS] == 1 && K.fault == F_NONE, "one 5 ms current spike does not trip"); }
  { fresh(); K.key('3', 1500, NOW); run(100); P.railV = 5.2f; run(700); CHECK(allOff() && std::string(faultName(K.fault)) == "LOW_RAIL", "rail under 5.6 V for 0.5 s while driving: LOW_RAIL, all off"); }
  { fresh(); P.railV = 5.2f; run(1000); CHECK(K.fault == F_NONE, "low rail while idle is not a fault"); }
  { fresh(); K.startAuto(NOW); run(2000); P.inaDead = true; run(20);
    CHECK(std::string(faultName(K.fault)) == "CURRENT_SENSOR" && allOff() && !K.inaOk, "INA219 lost during auto: CURRENT_SENSOR fault, all off");
    CHECK(K.startAuto(NOW) != nullptr && K.startRelease(NOW) != nullptr, "auto and release refused without the current sensor");
    CHECK(K.key('2', 350, NOW) != nullptr, "run keys refused while the fault is latched");
    K.stop(NOW); run(700); CHECK(K.key('2', 350, NOW) == nullptr && P.mdir[KICK] == 1, "after stop (and the key released), manual keys work without the current sensor");
    run(400); CHECK(P.mdir[KICK] == 0, "...and still stop on the deadman");
    P.inaDead = false; run(10); CHECK(K.inaOk, "INA219 readings back: sensor OK again"); }
  { fresh(); P.inaDead = true; run(10); P.inaDead = false; run(10); CHECK(K.inaOk, "one or two failed reads are tolerated"); }

  // ===================================================================================================== flight
  section("flight and landing detection (synthetic IMU traces)");
  { fresh(); IMU_ON = true; uint32_t t0 = 3000; ACC = [&](uint32_t t) { return flightTrace(t, t0); };
    CHECK(K.arm(true, true, NOW) == nullptr && ph() == "ARMED", "arm: phase ARMED");
    PHASES.clear(); runWatch(t0 + 10);
    CHECK(ph() == "ARMED", "4+ g for 10 ms: still ARMED");
    runWatch(25); CHECK(ph() == "FLIGHT" && K.flight.tLaunch == t0, "launch: |a| over 4 g for 20 ms, launch time = start of the push");
    CHECK(K.startAuto(NOW) != nullptr && std::string(K.startAuto(NOW)) == "in flight", "auto refused during FLIGHT");
    CHECK(K.key('3', 350, NOW) != nullptr && P.mdir[DRILLS] == 0, "motor keys refused during FLIGHT");
    CHECK(K.startRelease(NOW) != nullptr, "release refused during FLIGHT");
    runWatch(1000); CHECK(ph() == "FLIGHT", "still FLIGHT just after the impact");
    runWatch(1500);
    CHECK(K.landed && K.flight.tLand >= t0 + 1000 && K.flight.tLand < t0 + 1015 && std::string(K.flight.how) == "impact", "landing: impact over 6 g then still 1 s; landing time = the impact");
    CHECK(ph() == "ANCHORING", "armed with auto: anchoring starts by itself on landing");
    std::string s = statusJson(); save("status_anchoring.json", s);
    CHECK(s.find("\"phase\":\"ANCHORING\"") != std::string::npos && s.find("\"t_launch_ms\":3000") != std::string::npos, "status JSON has phase and t_launch_ms");
    runWatch(20000);
    CHECK(phases() == "ARMED>FLIGHT>ANCHORING>ANCHORED", "phases ARMED > FLIGHT > ANCHORING > ANCHORED");
    // flight log
    CHECK(K.log.frozen, "flight log frozen");
    const Sample& first = K.log.at(0); (void)first;
    std::string j = logJson(); save("flightlog_impact.json", j);
    int n = countSamples(j);
    uint32_t lo = K.flight.tLaunch - 2000, hi = K.flight.tLand + 3000;
    bool inWin = true; uint32_t tmin = 0xffffffff, tmax = 0; int kept = 0;
    for (int i = 0; i < K.log.count; i++) { uint32_t t = K.log.at(i).t; if ((int32_t)(t - lo) >= 0) { kept++; if (t < tmin) tmin = t; if (t > tmax) tmax = t; if (t > hi + 20) inWin = false; } }
    printf("     log window %u..%u ms, launch %u, land %u, %d samples\n", tmin, tmax, K.flight.tLaunch, K.flight.tLand, n);
    CHECK(tmin >= lo && tmin < lo + 25, "log starts 2 s before launch detection");
    CHECK(inWin && tmax >= hi - 20, "log ends 3 s after landing, then frozen");
    CHECK(n == kept && n >= 290 && n <= 305, "about 50 Hz: (2 + 1 + 3) s window = about 300 samples");
    CHECK(j.rfind("{\"hz\":50,", 0) == 0 && j.size() > 2 && j.substr(j.size() - 2) == "]}" && j.find("CHUNK_OVERFLOW") == std::string::npos, "flightlog JSON shape, no chunk overflow");
    CHECK(j.find("\"landing\":\"impact\"") != std::string::npos, "flightlog says how it landed");
    int before = K.log.head; run(2000); CHECK(K.log.head == before, "frozen log ignores new samples");
    if (K.seq == DONE) { CHECK(K.arm(true, false, NOW) != nullptr, "arming while ANCHORED is refused (release first)"); K.key('!', 100, NOW); run(300);
      CHECK(K.arm(true, false, NOW) != nullptr, "...and still refused after a key tap with the legs out ('legs out: release first')");
      K.startRelease(NOW); run(40000); }
    CHECK(K.arm(true, false, NOW) == nullptr, "re-arm after the release");
    CHECK(!K.log.frozen, "re-arming unfreezes the log"); }
  { fresh(); ACC = [](uint32_t t) { return (t > 2000 && t < 2015) ? 4.5f : 1.0f; }; K.arm(true, true, NOW); run(4000);
    CHECK(ph() == "ARMED", "a 15 ms knock over 4 g is not a launch"); }
  { fresh(); ACC = [](uint32_t t) { return flightTrace(t, 1000); }; run(5000); CHECK(ph() == "IDLE" && !K.flight.launched, "not armed: a launch trace is ignored"); }
  { fresh(); ACC = [](uint32_t t) { return t < 1000 ? 1.0f : t < 1030 ? 8.0f : t < 1800 ? 0.3f : 1.0f; };   // grass: no impact spike
    K.arm(true, false, NOW); PHASES.clear(); runWatch(5000);
    CHECK(K.landed && std::string(K.flight.how) == "still" && K.flight.tLand >= 1800 && K.flight.tLand < 1810, "soft landing without an impact spike: landed after 2 s still");
    CHECK(ph() == "LANDED" && phases() == "ARMED>FLIGHT>LANDED", "log-only arm: phases ARMED > FLIGHT > LANDED, no auto"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 1000) return 1.0f; if (t < 1030) return 8.0f; if (t < 1500) return 0.5f;
      if (t < 1510) return 7.5f;
      if (t < 1700) return 0.5f + 0.4f * sinf(t * 0.1f);   // tether jerk mid-flight, still flying
      if (t < 1715) return 8.0f;
      if (t < 3500) return (t / 40) % 2 ? 1.6f : 0.6f;     // tumbles after the impact
      if (t < 3510) return 6.5f;
      return 1.0f; };                                       // last bounce, then still
    K.arm(true, false, NOW); run(8000);
    CHECK(K.landed && K.flight.tLand >= 3500 && K.flight.tLand < 3510, "tether jerk and tumbling: landing time = the last impact before stillness"); }
  { fresh(); ACC = [](uint32_t t) { return t < 1000 ? 1.0f : t < 1040 ? 8.0f : 0.5f; }; K.arm(true, false, NOW); run(1100); IMU_ON = false; run(16000); IMU_ON = true;
    CHECK(K.landed && std::string(K.flight.how) == "timeout" && ph() == "LANDED", "IMU silent in flight: landing assumed after the 15 s flight timeout"); }
  { fresh(); ACC = [](uint32_t t) { return t < 1000 ? 1.0f : t < 1100 ? 8.0f : 0.5f; }; K.arm(true, true, NOW); run(1500);
    CHECK(ph() == "FLIGHT", "long saturated push (100 ms) is not taken as the impact");
    K.stop(NOW, false); CHECK(ph() == "FLIGHT" && K.armed, "stop with disarm=0 keeps flight tracking and the arm");
    K.stop(NOW); CHECK(ph() != "FLIGHT" && !K.armed && std::string(K.flight.how) == "stop", "stop during FLIGHT ends flight tracking and disarms");
    run(3100); CHECK(K.log.frozen, "...and the log freezes 3 s later"); CHECK(K.key('2', 350, NOW) == nullptr, "manual keys work again after stop"); }
  { fresh(); for (int i = 0; i < 2000; i++) { NOW += 5; float a = 1.0f + ((i % 37) == 0 ? 2.5f : 0) + ((i % 11) == 0 ? -0.3f : 0); K.onAccel(a, NOW); K.tick(NOW); }
    CHECK(!K.flight.launched, "armed? no; bench handling never triggers"); }
  { fresh(); K.arm(true, false, NOW); for (int i = 0; i < 4000; i++) { NOW += 5; float a = 1.0f + ((i % 37) < 2 ? 3.5f : 0); K.onAccel(a, NOW); K.tick(NOW); }
    CHECK(!K.flight.launched, "armed: repeated 10 ms knocks to 4.5 g never trigger"); }
  { fresh(); K.imuOk = false; CHECK(K.arm(true, true, NOW) != nullptr && ph() == "IDLE", "arm refused without the BNO085"); }
  { fresh(); K.inaOk = false; CHECK(K.arm(true, true, NOW) != nullptr && K.arm(true, false, NOW) == nullptr, "arm with auto refused without the INA219, log-only arm allowed"); }
  { fresh(); K.key('A', 0, NOW); CHECK(K.armed, "key A arms"); K.key('A', 0, NOW); CHECK(!K.armed && ph() == "IDLE", "key A again disarms"); }

  // ===================================================================================================== ring buffer
  section("flight log ring buffer");
  { fresh(); ACC = [](uint32_t) { return 1.0f; }; run(1000);
    CHECK(K.log.count >= 49 && K.log.count <= 51, "50 Hz grid from a 200 Hz feed");
    run(20000); CHECK(K.log.count == LOG_N, "ring holds 600 samples (12 s)");
    uint32_t span = K.log.at(LOG_N - 1).t - K.log.at(0).t; CHECK(span >= 11960 && span <= 12000, "ring spans 12 s, oldest dropped");
    bool mono = true; for (int i = 1; i < K.log.count; i++) if (K.log.at(i).t <= K.log.at(i - 1).t) mono = false; CHECK(mono, "samples in time order across the wrap");
    std::string j = logJson(); save("flightlog_live.json", j);
    CHECK(j.find("\"frozen\":false") != std::string::npos && j.find("\"t_launch_ms\":null") != std::string::npos && countSamples(j) == LOG_N, "not frozen: whole live ring, t_launch_ms null"); }
  { Log L; L.clear(); float q[4] = {0.7071f, 0.f, -0.7071f, 0.f}, a[3] = {-12.34f, 0.05f, 78.4f};
    L.offer(100, q, a); const Sample& s = L.at(0);
    CHECK(fabsf(s.q[0] / 16384.f - q[0]) < 1e-4f && fabsf(s.q[2] / 16384.f - q[2]) < 1e-4f, "quaternion stored to 1e-4");
    CHECK(fabsf(s.a[0] / 100.f - a[0]) < 0.006f && fabsf(s.a[2] / 100.f - a[2]) < 0.006f, "acceleration stored to 0.01 m/s^2 (8 g = 78.5 fits)");
    float big[3] = {500, -500, 0}; L.offer(200, q, big); CHECK(L.at(1).a[0] == 32767 && L.at(1).a[1] == -32767, "out-of-range values clamp, no wrap"); }
  { Log L; L.clear(); float q[4] = {1, 0, 0, 0}, a[3] = {0, 0, 9.81f}; int stored = 0;
    for (uint32_t t = 0; t < 1000; t += 7) stored += L.offer(t, q, a);
    CHECK(stored >= 49 && stored <= 51, "uneven 7 ms feed still logs 50 per second");
    uint32_t t = 5000; stored = L.offer(t, q, a); CHECK(stored == 1 && L.at(L.count - 1).t == 5000, "after a gap the grid restarts at once"); }
  { fresh(); ACC = [](uint32_t t) { return t < 15000 ? 1.0f : t < 15030 ? 8.0f : t < 25000 ? 0.4f + 0.3f * sinf(t * 0.01f) : t < 25015 ? 8.0f : 1.0f; };
    K.arm(true, false, NOW); run(32000);
    std::string j = logJson(256); save("flightlog_long.json", j);
    CHECK(K.landed && K.log.frozen && countSamples(j) >= LOG_N - 5 && K.log.at(0).t >= K.flight.tLaunch - 2020 && K.log.at(0).t <= K.flight.tLaunch - 1980,
          "10 s flight: window longer than 12 s keeps 2 s before launch and the first 10 s (launch never lost)");
    CHECK(j.find("CHUNK_OVERFLOW") == std::string::npos, "small 256 B chunks never overflow"); }
  { fresh(); std::string j = logJson(); save("flightlog_empty.json", j); CHECK(countSamples(j) == 0 && j.find("\"n\":0") != std::string::npos, "empty log is valid JSON with no samples"); }

  // ===================================================================================================== review round 1 regressions
  section("review round 1 regressions");
  { fresh(); K.onAccel(NAN, NOW); K.onAccel(INFINITY, NOW); static char b[1024]; K.status(b, sizeof b, NAN, INFINITY, NOW, NAN, "x");
    std::string st = b; save("status_nan.json", st); CHECK(st.find("nan") == std::string::npos && st.find("inf") == std::string::npos, "NaN / inf inputs never reach the status JSON"); }
  { fresh(); K.startAuto(NOW); run(20000); CHECK(K.arm(true, true, NOW) != nullptr && ph() == "ANCHORED", "arming while ANCHORED is refused (legs out, release first)");
    K.startRelease(NOW); run(40000); CHECK(K.arm(true, true, NOW) == nullptr && ph() == "ARMED", "after the release, arming starts a new shot (phase ARMED)");
    uint32_t t0 = NOW + 1000; ACC = [&](uint32_t t) { return flightTrace(t, t0); }; run(4000); CHECK(ph() == "ANCHORING", "...and auto runs on the next landing"); }
  { fresh(); NOW = 0xFFFFFFFFu - 4000; K.boot(F_NONE, NOW); K.arm(true, false, NOW); uint32_t t0 = 1000;   // launch 5 s later, just after the wrap
    ACC = [&](uint32_t t) { return flightTrace(t, t0); }; run(12000);
    std::string j = logJson(); int n = countSamples(j); printf("     wrap: %d samples\n", n);
    CHECK(K.landed && K.log.frozen && n >= 290 && n <= 305, "launch just after the millis() wrap keeps the full 2 s before launch"); }
  { fresh(); K.tu.drillGuardFrac = 9; K.startAuto(NOW); while (K.seq != D_DEPLOY && NOW < 20000) run(5); run(300); P.drillStallFwd = true; run(1500);   // guard off: the fallback path
    CHECK(logged("drills stalled (stone?)"), "drills stall while the pods swing: drills stopped, pods carry on");
    P.drillStallFwd = false; run(15000); CHECK(K.seq == DONE, "...and the sequence still anchors"); }
  { fresh(); K.startAuto(NOW); run(20000); K.startRelease(NOW); run(K.tu.drillLeadMs + 300); P.drillJam = true; run(1500);
    CHECK(std::string(faultName(K.fault)) == "DRILL_JAM" && allOff(), "drills jam while the pods lift: DRILL_JAM, all off"); }
  { fresh(); ACC = [](uint32_t t) { return t < 1000 ? 1.0f : t < 1450 ? 0.05f : t < 1480 ? 7.0f : 1.0f; };   // dropped onto a cushion
    K.arm(true, true, NOW); run(20000);
    CHECK(!K.flight.launched && ph() == "ARMED" && allOff(), "armed dart dropped on a cushion: not a launch at all (free fall before the hit), auto NOT started");
    fresh(); ACC = [](uint32_t t) { return t < 1000 ? 1.0f : t < 1030 ? 8.0f : 1.0f; }; K.arm(true, true, NOW); run(20000);
    CHECK(!K.running() && K.seq == IDLE, "armed dart knocked hard on the bench: auto NOT started"); }
  { for (int ms : {15, 20, 40}) { fresh(); ACC = [ms](uint32_t t) { return t >= 1000 && t < 1000u + ms ? 8.0f : t > 1000u + ms && t < 1600 ? 0.3f : 1.0f; };
      K.arm(true, false, NOW); run(1700); char m[96]; snprintf(m, sizeof m, "%d ms push over 4 g: %s", ms, ms >= 20 ? "launch" : "no launch");
      CHECK(K.flight.launched == (ms >= 20), m); } }
  { fresh(); uint32_t t0 = 2000; ACC = [&](uint32_t t) { return flightTrace(t, t0); }; K.arm(true, true, NOW); run(4500);
    K.stop(NOW); CHECK(K.seq == ABORTED && ph() == "LANDED", "landed, auto stopped by hand: phase LANDED (not IDLE)"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 1000) return 1.0f; uint32_t d = t - 1000; if (d < 40) return 8.0f; if (d < 800) return 0.25f; if (d < 810) return 8.0f; return 1.0f; };   // base launcher: 28 g for 39 ms
    K.arm(true, true, NOW); run(3000); CHECK(K.flight.launched && K.landed && ph() == "ANCHORING", "base launcher shot (28 g, 39 ms push, 0.8 s flight): launch, landing, auto"); }

  // ===================================================================================================== review round 2 regressions
  section("review round 2 regressions");
  { fresh(); P.kick = 0; for (int i = 0; i < 40; i++) { K.key('@', 350, NOW); run(400); }   // repeats slower than the deadman
    CHECK(P.mdir[KICK] == 0 && logged("stalled: leg"), "key repeats every 400 ms (slower than the 350 ms deadman): stall still stops it"); }
  { fresh(); for (int i = 0; i < 40; i++) { K.key('3', 350, NOW); run(400); }
    CHECK(P.mdir[DRILLS] == 0 && NOW > 8000, "key repeats every 400 ms: the 8 s hold cap still applies"); }
  { for (float v : {6.4f, 7.4f, 8.4f}) { fresh(); P.railV = v; K.startAuto(NOW); run(25000); char m[96];
      snprintf(m, sizeof m, "battery at %.1f V: auto anchors (thresholds scale with rail voltage)", v); CHECK(K.seq == DONE, m);
      K.startRelease(NOW); run(30000); snprintf(m, sizeof m, "battery at %.1f V: release ends stowed", v); CHECK(K.seq == RELEASED && P.kick == 0 && P.deploy == 0, m); } }
  { fresh(); P.kick = 0; int n = 0; K.io.current_mA = []() { static int k = 0; return (++k % 3 == 0) ? NAN : P.total(); };
    for (int i = 0; i < 20; i++) { K.key('@', 350, NOW); run(150); n++; }
    CHECK(P.mdir[KICK] == 0 && logged("stalled: leg") && when("stalled: leg") < 1500, "1 failed current read in 3: a stalled leg still stops within 1.5 s"); (void)n; }
  { fresh(); K.key('2', 5000, NOW); K.key('3', 5000, NOW); P.kick = P.legEnd; run(1500);
    CHECK(P.mdir[KICK] == 0 && P.mdir[DRILLS] == 1, "manual leg + drills in air: the leg stalled at its far stop is stopped, the drills keep running");
    fresh(); P.kick = 0; P.deploy = 1550; K.key('@', 5000, NOW); K.key('!', 5000, NOW); run(1300);
    CHECK(P.mdir[KICK] == 0 && P.mdir[DEPLOY] == -1, "manual leg + pods: the leg stalled at its fold stop is stopped, the pods keep running"); }
  { fresh(); K.key('2', 5000, NOW); K.key('3', 5000, NOW); run(2000);
    CHECK(P.mdir[KICK] == 1 && P.mdir[DRILLS] == 1, "manual leg + drills both working (no stall): both keep running"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 1000) return 1.0f; uint32_t d = t - 1000; if (d < 30) return 8.0f; if (d < 900) return 1.4f + 0.3f * sinf(d * 0.1f);   // tumbling: never under 0.6 g
      if (d < 915) return 8.0f;
      return 1.0f; };
    K.arm(true, true, NOW); run(3500); CHECK(K.landed && std::string(K.flight.how) == "impact" && ph() == "ANCHORING", "tumbling flight (1.1 to 1.7 g): impact landing, auto starts"); }

  { fresh(); for (int i = 0; i < 4; i++) { K.key('3', 350, NOW); run(150); } P.railV = 5.0f; for (int i = 0; i < 8; i++) { K.key('3', 350, NOW); run(150); }
    CHECK(P.mdir[DRILLS] == 0 && std::string(faultName(K.fault)) == "LOW_RAIL" && !logged("LOW RAIL: motor power under 5.6 V (flat or off), all stopped\n"), "fault while a key is held: the held key does not restart the motor");
    int trips = 0; for (auto& l : LOG) if (l.find("LOW RAIL") != std::string::npos) trips++; CHECK(trips == 1, "...exactly one LOW_RAIL trip during the hold"); }
  { fresh(); K.arm(true, true, NOW); ACC = [](uint32_t t) { return t < 1000 ? 1.0f : t < 1030 ? 8.0f : t < 1800 ? 0.3f : t < 1815 ? 8.0f : 1.0f; };
    run(1010); for (int i = 0; i < 6; i++) { NOW += 5; K.onAccel(8.0f, NOW + 1); K.tick(NOW); }   // IMU event stamped 1 ms after the tick time
    CHECK(K.flight.flying(), "an IMU timestamp 1 ms ahead of the tick does not end the flight (no unsigned wrap)"); }

  // ===================================================================================================== review round 3 regressions
  section("review round 3 regressions");
  { fresh(); P.drillPaused = 336; K.startAuto(NOW); run(25000);   // drills drop 20 % (84 mA) whenever the pods pause
    CHECK(K.seq == DONE && P.deploy >= 1550, "drill current drops 20 % while the pods pause: pods still go fully down"); }
  { fresh(); P.kick = 0; for (int i = 0; i < 50; i++) { K.key('@', 500, NOW); run(560); }
    CHECK(P.mdir[KICK] == 0 && logged("stalled: leg"), "ms=500 repeats every 560 ms into an end stop: stall stop holds (window = ms + 250)");
    fresh(); for (int i = 0; i < 40; i++) { K.key('3', 500, NOW); run(560); } CHECK(P.mdir[DRILLS] == 0 && NOW > 8000, "...and the 8 s hold cap holds"); }
  { fresh(); srand(7); K.io.current_mA = []() { return P.total() + (rand() % 31 - 15); }; K.spd = 125; P.kick = 0;
    for (int i = 0; i < 20; i++) { K.key('@', 350, NOW); run(150); }
    CHECK(P.mdir[KICK] == 0 && logged("stalled: leg"), "+/-15 mA read noise at speed 125: held leg into its stop still stalls out"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 1000) return 1.0f; uint32_t d = t - 1000; if (d < 200) return 0.02f; if (d < 222) return 8.0f; if (d < 350) return 0.02f; if (d < 358) return 8.0f; return 1.0f; };
    K.arm(true, true, NOW); run(5000); CHECK(!K.running() && K.seq == IDLE, "armed dart dropped 20 cm onto a desk with a bounce: auto NOT started"); }
  { fresh(); K.boot(F_BROWNOUT, NOW); CHECK(K.key('3', 350, NOW) != nullptr && P.mdir[DRILLS] == 0, "boot fault latched: run keys refused until stop"); }
  { fresh(); K.arm(true, false, NOW); K.key('3', 1500, NOW); ACC = [](uint32_t t) { return t < 400 ? 1.0f : t < 440 ? 8.0f : 0.3f; }; run(500);
    CHECK(K.flight.flying() && P.mdir[DRILLS] == 0 && logged("launch: motors stopped"), "a manual motor running at launch is stopped"); }

  // ===================================================================================================== review round 4 (hardware) regressions
  section("review round 4 (hardware) regressions");
  { fresh(); P.pose(175, 1); P.open = KICK; run(500); K.startAuto(NOW); run(1300);   // belly up: the righting flips it with the leg
    CHECK(std::string(faultName(K.fault)) == "NO_CURRENT" && allOff(), "leg wire open (or shorted, driver chopping) in a righting flip: NO_CURRENT fault within 1 s, all off");
    fresh(); P.open = DRILLS; K.key('3', 1500, NOW); run(1000);
    CHECK(P.mdir[DRILLS] == 0 && logged("drills draws no current") && K.fault == F_NONE, "manual key on an open drill wire: stopped with a message, no fault latched"); }
  { fresh(); K.key('-', 0, NOW); K.key('-', 0, NOW); K.key('2', 1500, NOW); run(1000);
    CHECK(P.mdir[KICK] == 1 && !logged("no current"), "free-running leg at speed 205 is not mistaken for an open wire"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 1000) return 1.0f; uint32_t d = t - 1000; if (d < 30) return 8.0f; if (d < 900) return 0.4f; if (d < 905) return 5.0f; return 1.0f; };
    K.arm(true, true, NOW); run(3500);
    CHECK(K.landed && std::string(K.flight.how) == "impact" && ph() == "ANCHORING", "impact read at only 5 g (sensor filter): still an impact landing, auto starts");
    std::string st = statusJson(); CHECK(st.find("\"peak_g\":8.00") != std::string::npos, "status peak_g holds the highest |a| since arming"); }
  { fresh(); K.key('3', 1500, NOW); run(100); CHECK(P.duty[DRILLS] == 255, "manual at speed 255 drives full duty (slow decay with a DC input)"); }

  // ===================================================================================================== review round 5 regressions
  section("review round 5 regressions");
  { fresh(); K.startAuto(NOW); run(20000); K.startRelease(NOW);
    K.io.current_mA = []() { return (NOW == 23000) ? NAN : P.total(); }; run(25000);
    CHECK(K.seq == RELEASED && K.fault == F_NONE, "one failed current read at a step end does not abort the release"); }
  { fresh(); P.deploy = 1550; for (int i = 0; i < 100; i++) { K.key('1', 350, NOW); K.key('!', 350, NOW); run(150); }
    int on = 0; for (int i = 0; i < 20; i++) { K.key('1', 350, NOW); K.key('!', 350, NOW); run(150); if (P.mdir[DEPLOY]) on++; }
    CHECK(on == 0 && logged("both directions held"), "both directions of one motor held: stopped and kept off"); }
  { fresh(); K.key('-', 0, NOW); for (int i = 0; i < 8; i++) K.key('-', 0, NOW); K.key('2', 1500, NOW); run(1200);   // speed 50
    CHECK(P.mdir[KICK] == 1 && !logged("stalled"), "lowest speed: a free-running leg is not taken as stalled"); }
  { fresh(); ACC = [](uint32_t t) { return flightTrace(t, 2000); }; K.arm(true, true, NOW); run(2100);
    K.key('3', 350, NOW); K.stop(NOW, false); run(3000);   // web page: key refused in flight, then its keyup stop (keep arm)
    CHECK(ph() == "ANCHORING", "a key tapped in FLIGHT and its keyup stop (disarm=0) do not cancel auto on landing"); }
  { fresh(); uint32_t t0 = 2000; ACC = [&](uint32_t t) { return flightTrace(t, t0); }; K.arm(true, false, NOW); run(5000);
    K.key('2', 1500, NOW); run(100); CHECK(ph() == "IDLE", "landed, then a manual motor runs: phase IDLE, not LANDED"); run(1500); CHECK(ph() == "LANDED", "...and LANDED again when it stops"); }

  { fresh(); K.startRelease(NOW); run(20000);         // right after a power-on nobody has measured the pods: they push for 5 s in pulses
    CHECK(K.seq == RELEASED && K.fault == F_NONE && allOff() && when("look: are") < 14500 && logged("leg folding") && P.kick == 0 && (K.warn & Kedge::W_PODS_LIMIT) && logged("look: are the pods up?"),
          "release right after a power-on, legs stowed: ends by itself, the leg pressed to its stop once (nobody measured it either), and says to look at the pods");
    LOG.clear(); uint32_t t0 = NOW; K.startRelease(NOW); while (K.seqRunning() && NOW - t0 < 30000) run(5);
    CHECK(K.seq == RELEASED && K.warn == 0 && NOW - t0 < 6000 + 2500, "...the next release knows them folded: the pods stop within 2.5 s, no warning"); }
  { fresh(); P.pose(175, 1); run(500); K.startAuto(NOW); while (K.seq != RT_LEG_OUT && NOW < 5000) run(5); run(1500); K.stop(NOW); run(500);   // stopped mid flip
    LOG.clear(); K.startAuto(NOW); run(40000);
    CHECK(K.seq == DONE && K.fault == F_NONE && logged("leg to its fold stop first") && logged("righting 1: leg flip") && P.kick == 0,
          "auto stopped in the middle of a righting flip and retried: leg folded first, righted again, anchored"); }

  // ===================================================================================================== coordinator review R1-B
  section("coordinator review R1-B regressions");
  { fresh(); ACC = [](uint32_t t) { if (t < 5000) return 1.0f; if (t < 5040) return 8.0f; if (t < 6540) return 0.2f; if (t < 6555) return 6.0f;
      return ((t - 6555) % 800) < 40 ? 1.4f : 1.0f; };   // impact, then nudged every 0.8 s: never still, lands by timeout
    K.arm(true, false, NOW); run(25000);
    printf("     timeout landing: tLaunch %u tLand %u how %s, log %u..%u\n", K.flight.tLaunch, K.flight.tLand, K.flight.how, K.log.at(0).t, K.log.at(K.log.count - 1).t);
    CHECK(std::string(K.flight.how) == "timeout" && K.log.frozen && K.log.at(0).t <= K.flight.tLaunch - 1980 && K.log.at(K.log.count - 1).t >= K.flight.tLand,
          "timeout landing after an impact: the frozen log still holds 2 s before launch through the impact"); }
  for (uint32_t fl : {7000u, 8500u, 10000u}) {   // impact landings 7 to 10 s after launch: the freeze cap keeps the launch
    fresh(); static uint32_t F; F = fl;
    ACC = [](uint32_t t) { if (t < 5000) return 1.0f; if (t < 5040) return 8.0f; if (t < 5000 + F) return 0.2f; if (t < 5015 + F) return 6.0f; return 1.0f; };
    K.arm(true, false, NOW); run(5000 + fl + 6000);
    bool impactIn = false; for (int k = 0; k < K.log.count; k++) if (K.log.at(k).t >= 5000 + fl - 20 && K.log.at(k).t <= 5000 + fl + 40) impactIn = true;
    char m[140]; snprintf(m, sizeof m, "landing %u ms after launch: frozen log keeps 2 s before launch (first %u, launch %u)%s", fl, K.log.at(0).t, K.flight.tLaunch,
                          fl <= 9900 ? " and the impact" : "");
    CHECK(K.landed && K.log.frozen && K.log.at(0).t >= K.flight.tLaunch - 2020 && K.log.at(0).t <= K.flight.tLaunch - 1980 && (impactIn || fl > 9900), m); }
  { fresh(); for (int i = 0; i < 260; i++) { K.key(i % 2 ? '!' : '1', 350, NOW); run(75); }
    CHECK(P.mdir[DEPLOY] == 0 && logged("both directions held"), "R1-B #1: '1' and '!' alternating every 75 ms: stopped, not driven for 20 s"); }

  // ===================================================================================================== failure-mode walk gaps
  section("failure-mode walk gap fixes");
  { fresh(); K.key('2', 1500, NOW); run(200); K.stop(NOW); for (int i = 0; i < 4; i++) { K.key('2', 350, NOW); run(150); }
    CHECK(P.mdir[KICK] == 0, "a stop also locks a key another client keeps repeating"); run(700); CHECK(K.key('2', 350, NOW) == nullptr, "...until that key is released"); }
  { fresh(); K.arm(true, false, NOW); CHECK(K.startAuto(NOW) == nullptr && !K.armed && K.seq == D_DEPLOY && logged("disarmed first"), "/auto while ARMED (launch never seen): disarms and starts"); }
  { fresh(); P.railV = 6.3f; run(20); CHECK(K.arm(true, true, NOW) != nullptr && std::string(K.arm(true, true, NOW)) == "battery low", "arming with auto refused on a flat battery (6.3 V at rest)");
    CHECK(K.arm(true, false, NOW) == nullptr, "...a log-only arm is still allowed (no motors)"); }
  { fresh(); K.key('3', 1500, NOW); run(100); P.railV = 0.0f; run(700); CHECK(std::string(faultName(K.fault)) == "LOW_RAIL", "motor rail reading 0 V while driving: LOW_RAIL"); }
  { fresh(); ACC = [](uint32_t) { return 1.0f; }; K.arm(true, false, NOW); run(15UL * 60 * 1000 + 1000); CHECK(!K.armed && logged("arm expired"), "an arm expires after 15 min without a launch"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 1000) return 1.0f; if (t < 1500) return 0.02f; if (t < 1530) return 8.0f; if (t < 1800) return 0.02f; if (t < 1810) return 8.0f; return 1.0f; };   // 1.2 m drop, bounce
    K.arm(true, true, NOW); run(5000); CHECK(!K.flight.launched && allOff(), "armed dart dropped 1.2 m with a bounce: not a launch"); }
  { fresh(); P.open = DEPLOY; K.startAuto(NOW); run(20000);
    CHECK(std::string(faultName(K.fault)) == "NO_CURRENT" && logged("deploy draws no current"), "deploy wire open: NO_CURRENT at the start of the pods step"); }
  { fresh(); P.kickNoStow = true; P.kick = 3800; K.kickPos = 3800; K.startRelease(NOW); run(30000);
    CHECK(std::string(faultName(K.fault)) == "KICK_JAM" || std::string(faultName(K.fault)) == "KICK_TIMEOUT", "leg jams half way back in the release: KICK_JAM (not 'released')"); }
  { fresh(); K.startAuto(NOW); run(25000); std::string st = statusJson();
    CHECK(st.find("\"warnings\":[]") != std::string::npos, "clean anchor: no warnings");
    fresh(); K.tu.drillGuardFrac = 9; P.drillStallFwd = true; K.startAuto(NOW); run(25000); st = statusJson();
    CHECK(st.find("drills_stalled") != std::string::npos, "drills stopped by a stone (guard off): status warnings list says so");
    fresh(); P.drillStallFwd = true; K.startAuto(NOW); run(25000); st = statusJson(); save("status_warnings.json", st);
    CHECK(st.find("depth_limited") != std::string::npos && K.seq == DONE, "drills at a stone with the v4.2 guard: anchored, warnings say depth_limited"); }

  // ===================================================================================================== review round 8 regressions
  section("review round 8 regressions");
  { for (int ramp : {0, 3, 8, 15, 25}) { fresh(); ACC = [ramp](uint32_t t) { if (t < 2000) return 1.0f + 0.25f * sinf(t * 0.9f);   // rail vibration 0.18 g rms
        if (t < 2000u + ramp) return 1.0f + 7.0f * (t - 2000) / (float)(ramp ? ramp : 1);   // ramp up through 1.3..4 g
        if (t < 2045u + ramp) return 8.0f; if (t < 2800) return 0.3f; if (t < 2810) return 6.0f; return 1.0f; };
      K.arm(true, true, NOW); run(5000); char m[100]; snprintf(m, sizeof m, "vibrating rail (0.18 g rms) and a %d ms ramp into the push: launch seen, auto runs", ramp);
      CHECK(K.flight.launched && ph() == "ANCHORING", m); } }
  { fresh(); ACC = [](uint32_t t) { if (t < 2000) return 1.0f; if (t < 2020) return 2.5f; if (t < 2060) return 8.0f; if (t < 2800) return 0.3f; if (t < 2810) return 6.0f; return 1.0f; };
    K.arm(true, false, NOW); run(5000); CHECK(K.flight.launched, "a single 2.5 g sample before the push does not block the launch"); }
  { fresh(); K.startAuto(NOW); run(20000); CHECK(K.seq == DONE, "anchored"); }
  { fresh(); K.boot(F_BROWNOUT, NOW, false); K.stop(NOW); K.startAuto(NOW); run(20000);
    CHECK(K.fault != F_KICK_JAM && K.seq == DONE && logged("leg to its fold stop first") && K.kickKnown,
          "reboot (leg position unknown), then /stop and /auto: the leg folds to its stop first, no false KICK_JAM, anchored"); }
  { fresh(); for (int i = 0; i < 6; i++) { K.key('2', 350, NOW); run(150); }   // web page: hold, release (keep=1 stop), tap again soon
    K.stop(NOW, false); run(300); CHECK(K.key('2', 350, NOW) == nullptr && P.mdir[KICK] == 1, "page key release (keep=1) then the same key 300 ms later: runs (no lock)"); }
  { fresh(); K.key('2', 350, NOW); run(370); K.stop(NOW); run(30); CHECK(K.key('2', 350, NOW) != nullptr && P.mdir[KICK] == 0, "STOP during a deadman gap still locks the repeating key"); }
  { fresh(); K.startAuto(NOW); run(1000); for (int i = 0; i < 3; i++) { K.key('1', 350, NOW); run(150); }   // phone holds 1 during /auto (refused busy)
    K.stop(NOW); K.key('1', 350, NOW); run(100); CHECK(P.mdir[DEPLOY] == 0, "STOP of a sequence locks a key that was held (refused) during it"); }
  { fresh(); K.startAuto(NOW); while (K.seq != D_DEPLOY) run(5); run(700); K.stop(NOW); run(500); P.deploy = 1000; K.startAuto(NOW); run(25000);
    CHECK(K.seq == DONE && P.deploy >= 1550, "retry after an abort with the pods half down: pods go fully down (no false 'already down')"); }
  { fresh(); ACC = [](uint32_t t) { if (t < 3000) return 1.0f; if (t < 3040) return 8.0f; if (t < 11500) return 0.4f; if (t < 11515) return 6.0f; return 1.0f; };
    K.arm(true, false, NOW); run(9500); K.stop(NOW); run(4000);
    CHECK(K.log.frozen && K.log.at(0).t <= K.flight.tLaunch - 1980, "stop 6.5 s into a long flight: the frozen log still starts 2 s before launch"); }

  // ===================================================================================================== review round 9 regressions
  section("review round 9 regressions");
  // the leg driven out by hand to its far stop (travel known), then /release: the release folds it
  auto legOutByHand = [&]() { for (int i = 0; i < 60 && !logged("stalled: leg"); i++) { K.key('2', 350, NOW); run(150); } run(700); };
  { for (double at : {3300.0, 3000.0, 2600.0}) { fresh(); legOutByHand(); P.kickJamBackAt = at; K.startRelease(NOW); run(30000);
      char m[100]; snprintf(m, sizeof m, "leg jams on the way back at %.0f of 3800 (stall current): KICK_JAM, not 'released'", at);
      CHECK(std::string(faultName(K.fault)) == "KICK_JAM" && K.seq != RELEASED && allOff(), m); } }
  { fresh(); legOutByHand(); K.startRelease(NOW); run(30000);
    CHECK(K.seq == RELEASED && K.fault == F_NONE && P.kick == 0 && logged("leg folding"), "leg out by hand, then /release: the release folds it to its stop, released"); }
  { fresh(); K.startAuto(NOW); run(20000); K.startRelease(NOW); run(30000); CHECK(K.seq == RELEASED && K.fault == F_NONE, "normal release after a normal anchor: no false KICK_JAM"); }
  { fresh(); K.arm(true, true, NOW); K.key('3', 1500, NOW); run(100); P.shortCircuit = true; run(30); P.shortCircuit = false;
    CHECK(K.fault == F_OVERCURRENT && !K.armed, "a fault while armed disarms (landing cannot clear it and drive motors)");
    ACC = [](uint32_t t) { return flightTrace(t, NOW + 500 > t ? 0 : 0); }; run(100); CHECK(allOff(), "...motors stay off"); }
  { fresh(); K.tu.drillGuardFrac = 9; K.startAuto(NOW); while (K.seq != D_DEPLOY) run(5); run(400); P.drillStallFwd = true; run(2000);
    int restarts = 0; for (auto& l : LOG) if (l.find("drills stalled") != std::string::npos) restarts++;
    run(10000); restarts = 0; for (auto& l : LOG) if (l.find("drills stalled") != std::string::npos) restarts++;
    CHECK(restarts == 1 && K.seq == DONE, "drills stalled while the pods swing are not driven again in the finishing step"); P.drillStallFwd = false; }
  { fresh(); P.kick = 3800; for (int i = 0; i < 6; i++) { K.key('2', 350, NOW); run(150); }   // leg held into its far stop: stall lock
    K.key('@', 350, NOW); run(150); K.stop(NOW, false);                                      // a brief opposite tap
    int on = 0; for (int i = 0; i < 6; i++) { K.key('2', 350, NOW); run(150); if (P.mdir[KICK] > 0) on++; }
    CHECK(on == 0, "a brief opposite-direction tap does not clear the stall lock of the held key"); }
  { fresh(); for (int i = 0; i < 4; i++) { K.key('@', 350, NOW); K.key('2', 350, NOW); run(150); }   // both kick keys being pressed
    K.stop(NOW); K.key('@', 350, NOW); run(50); K.key('2', 350, NOW); run(50);
    CHECK(P.mdir[KICK] == 0, "STOP with both directions of a motor being pressed locks both"); }
  { fresh(); for (int i = 0; i < 6; i++) { K.key('@', 350, NOW); run(150); }   // kick held into stowed: locked '@'
    run(800); for (int i = 0; i < 6; i++) { K.key('2', 350, NOW); run(150); } K.stop(NOW, false); run(100);   // jog out
    bool ok = K.key('@', 350, NOW) == nullptr; run(50);
    CHECK(ok && P.mdir[KICK] == -1, "an old '@' lock does not refuse a fresh '@' right after '2' presses (per-direction lock)"); }
  { fresh(); K.startAuto(NOW); run(20000); K.bothLock[DEPLOY] = true; K.lastCmd[DEPLOY] = NOW; K.key('1', 350, NOW);
    CHECK(K.seq == DONE, "a refused key does not change seq (still anchored)"); }

  // ===================================================================================================== review round 10
  section("review round 10 regressions");
  { fresh(); for (int i = 0; i < 15; i++) { K.key('2', 350, NOW); run(150); }   // kick out held, then reversed with no stop between
    int on = 0; for (int i = 0; i < 8; i++) { K.key('@', 350, NOW); run(150); if (P.mdir[KICK] < 0) on++; }
    CHECK(on == 8 && !K.bothLock[KICK], "reversing a held key without a stop reverses the motor (no 'both directions held' latch)"); }
  { fresh(); for (int i = 0; i < 6; i++) { K.key('2', 350, NOW); K.key('@', 350, NOW); run(150); }
    CHECK(P.mdir[KICK] == 0 && K.bothLock[KICK], "both kick keys repeated together still lock the motor"); }
  { fresh(); K.startAuto(NOW); run(20000); CHECK(K.seq == DONE && K.arm(true, false, NOW) != nullptr && !K.armed, "arm (even log-only) is refused while ANCHORED"); }
  // review round 12: the firmware measures the leg swing for BENCH_TEST step 5
  { fresh(); P.railV = 8.0f; for (int i = 0; i < 60 && !when("leg travel from folded"); i++) { K.key('2', 350, NOW); run(150); }
    std::string e; for (auto& l : LOG) if (l.find("leg travel from folded") != std::string::npos) e = l;
    float ms = e.empty() ? 0 : atof(e.c_str() + e.find("folded") + 7); printf("     %s\n", e.c_str());
    CHECK(ms > 3800 * 0.95f && ms < 3800 * 1.05f, "a leg held out in air to its far stop reports its travel (within 5 % of the real 3800 ms)"); }
  { fresh(); for (int i = 0; i < 25; i++) { K.key('@', 350, NOW); run(150); } run(700);   // '@' hold ends stalled, then '2' and '@' again within the cap
    const char* e = nullptr; for (int i = 0; i < 60 && !e; i++) { e = K.key(i < 20 || i >= 35 ? '2' : '@', 350, NOW); run(150); }   // stays clear of both stops
    CHECK(e && std::string(e).rfind("hold limit", 0) == 0, "the 8 s hold cap refuses with 'hold limit', not 'stalled' (a client can tell it from an end stop)"); }

  // review round 13 (whole logic)
  for (double at : {1300.0, 1000.0, 700.0}) {   // pods jam on the way up before 60 % of the way (the last 40 % is a documented limit)
    fresh(); K.startAuto(NOW); run(20000); P.deployJamBackAt = at; K.startRelease(NOW); run(30000);
    char m[120]; snprintf(m, sizeof m, "pods jam at %.0f of 1550 on the way up: PODS_JAM, not 'legs stowed'", at);
    CHECK(std::string(faultName(K.fault)) == "PODS_JAM" && K.seq != RELEASED && allOff(), m); }
  { fresh(); K.startAuto(NOW); run(20000); K.startRelease(NOW); run(30000); CHECK(K.seq == RELEASED && K.fault == F_NONE, "a normal release still ends released (no false PODS_JAM)"); }
  { fresh(); K.deployPos = 900; for (int i = 0; i < 6; i++) { K.key('!', 350, NOW); run(150); } run(700);   // wrongly counted as out: held up by hand to the stop
    CHECK(logged("stalled: deploy") && K.deployPos == 0 && K.deployKnown && K.arm(true, true, NOW) == nullptr, "pods held up by hand until they stop: counted as folded again (arming works)"); }
  for (double at : {1400.0, 1500.0}) {   // leg jams coming back at 37 to 40 % of the real return
    fresh(); legOutByHand(); P.kickJamBackAt = 3800 - at; K.startRelease(NOW); run(30000);
    char m[120]; snprintf(m, sizeof m, "leg jams %.0f ms into its 3800 ms return: KICK_JAM (travel counted only up to a reading under the line)", at);
    CHECK(std::string(faultName(K.fault)) == "KICK_JAM" && K.seq != RELEASED, m); }
  { fresh(); K.startAuto(NOW); while (K.seq != D_DEPLOY) run(5); run(1500); K.stop(NOW); run(700);
    CHECK(K.arm(true, true, NOW) != nullptr && !K.armed, "an anchor stopped with the pods down: arm refused ('legs out: release first')"); }
  { fresh(); uint32_t t0 = 2000; ACC = [&](uint32_t t) { return flightTrace(t, t0); }; K.arm(true, false, NOW); run(8000); K.startAuto(NOW); run(20000);
    K.startRelease(NOW); run(30000); ACC = [](uint32_t) { return 1.0f; }; K.key('1', 100, NOW); run(300);
    CHECK(ph() == "IDLE", "after a release, a key tap does not bring back phase LANDED"); }
  { fresh(); K.startAuto(NOW); for (int i = 0; i < 200 && K.seqRunning(); i++) { K.key('#', 350, NOW); run(150); }
    run(20000); K.stop(NOW, false); const char* e = nullptr; for (int i = 0; i < 3; i++) { e = K.key('#', 350, NOW); run(150); }
    CHECK(e == nullptr || std::string(e).rfind("hold limit", 0) != 0, "a key held through a sequence starts a fresh hold afterwards (no instant 'hold limit')"); }
  { fresh(); K.key('@', 350, NOW); run(500); NOW += 25u * 24 * 3600 * 1000; run(100); K.stop(NOW); run(700); K.stop(NOW, false); P.kick = 2000;
    run(10); const char* e = K.key('@', 350, NOW); run(150);
    CHECK(e == nullptr, "a key pressed 25 days ago does not lock that key at the next stop (old presses expire)"); }

  // coordinator review r2_B2 #5
  { fresh(); K.startAuto(NOW); run(500); CHECK(K.key('3', 350, NOW) != nullptr, "a run key during ANCHORING is refused (busy)");
    K.keyRelease(NOW); run(100); CHECK(K.anchoring() && K.dir[DEPLOY] > 0, "...and the page's key-release stop does not abort the anchor"); }
  { fresh(); K.key('3', 350, NOW); run(100); K.keyRelease(NOW); CHECK(allOff() && K.seq == IDLE, "the key-release stop stops a manual motor"); }
  // review round 11
  { fresh(); K.startAuto(NOW); while (K.seq != D_DEPLOY) run(5); run(1000); K.stop(NOW); run(700); K.startAuto(NOW); run(25000);
    CHECK(K.seq == DONE && K.fault == F_NONE, "a retried /auto after a stop part way down anchors (no righting, no fault)"); }
  { fresh(); P.deploy = P.deployEnd; uint32_t drivenAtStop = 0;   // pods at their down stop, keys alternated every 300 ms
    for (int i = 0; i < 60; i++) { K.key(i % 2 ? '!' : '1', 350, NOW); for (int k = 0; k < 60; k++) { run(5); if (P.mdir[DEPLOY] > 0) drivenAtStop += 5; } }
    printf("     alternating 1 / ! for 18 s: driven into the stop %u ms\n", drivenAtStop);
    CHECK(drivenAtStop <= 8500, "alternating 1 and ! every 300 ms: the hold cap counts per motor, so the stop is not driven without limit"); }


  // ===================================================================================================== v4.1
  section("v4.1: short flights (real launcher), orientation, battery at rest, video switch");
  { fresh(); CHECK(VIDEO_PIN == 1 && K.video, "boot switches the video on (D10 high)"); }
  // the real launcher: 0.37 s flight at the 6 deg low aim, about 0.42 s from the start of the push to the impact
  for (uint32_t fl : {330u, 370u, 600u}) {
    fresh(); uint32_t t0 = 2000;
    ACC = [&](uint32_t t) { if (t < t0) return 1.0f; uint32_t d = t - t0; if (d < 50) return 8.0f; if (d < 50 + fl) return 0.3f; if (d < 60 + fl) return 7.0f; return 1.0f; };
    K.arm(true, false, NOW); run(t0 + 50 + fl + 1500 - NOW);
    char m[96]; snprintf(m, sizeof m, "%u ms flight after a 50 ms push: impact landing (not the 'still' fallback)", fl);
    CHECK(K.landed && std::string(K.flight.how) == "impact" && K.flight.tLand >= t0 + 50 + fl - 5 && K.flight.tLand <= t0 + 60 + fl, m);
  }
  { fresh(); uint32_t t0 = 2000;   // tumbling (never under 0.6 g), 0.35 s flight: the push-over rule must make it quiet in time
    ACC = [&](uint32_t t) { if (t < t0) return 1.0f; uint32_t d = t - t0; if (d < 45) return 8.0f; if (d < 395) return 1.4f; if (d < 405) return 7.0f; return 1.0f; };
    K.arm(true, true, NOW); run(5000);
    CHECK(std::string(K.flight.how) == "impact" && (K.anchoring() || K.seq == DONE), "tumbling 0.35 s flight: impact landing starts the auto anchor"); }
  { fresh(); uint32_t t0 = 2000;   // a 20 ms knock while armed is a launch, but a 'bounce' 150 ms later is not an impact
    ACC = [&](uint32_t t) { if (t < t0) return 1.0f; uint32_t d = t - t0; if (d < 25) return 8.0f; if (d < 150) return 0.3f; if (d < 160) return 7.0f; return 1.0f; };
    K.arm(true, true, NOW); run(5000);
    CHECK(std::string(K.flight.how) != "impact" && !K.anchoring() && K.seq == IDLE, "an 'impact' 150 ms after launch (under minFlightMs 250) is not a landing impact: no auto"); }
  // orientation
  { fresh(); ACC = [](uint32_t) { return 1.0f; }; run(500);
    char b[1400]; K.status(b, sizeof b, 0, 0, NOW, 7.6f, "poweron"); std::string s = b;
    CHECK(K.orient(NOW) == O_UPRIGHT && s.find("\"orient\":\"upright\"") != std::string::npos && s.find("\"tilt_deg\":0") != std::string::npos, "belly down: orient upright, tilt 0 in /status"); }
  { fresh(); setGrav(9.81f, 0, 0); run(500);   // on its side (v4.3: righted, not refused)
    const char* r = K.startAuto(NOW);
    CHECK(K.orient(NOW) == O_SIDE && !r && K.seq == RT_PODS && P.mdir[DEPLOY] > 0 && !P.mdir[DRILLS], "on its side: /auto accepted, righting starts (pods out, drills off)");
    K.stop(NOW); run(100); r = K.startAuto(NOW, true);
    CHECK(!r && K.seq == D_DEPLOY && logged("forced, no righting"), "on its side: /auto?force=1 anchors as it lies (no righting)"); }
  { fresh(); setGrav(0, 0, -9.81f); run(500);
    const char* r = K.startAuto(NOW);
    CHECK(K.orient(NOW) == O_INVERTED && !r && K.seq == RT_LEG_OUT && P.mdir[KICK] > 0, "upside down: /auto accepted, righting starts with a leg flip"); }
  { fresh(); setGrav(-9.81f * 0.866f, 0, 9.81f * 0.5f); run(500);   // nose buried at 60 deg
    CHECK(K.orient(NOW) == O_UPRIGHT && !K.startAuto(NOW) && K.seq == RT_PODS, "nose down 60 deg (buried nose): orient upright (tilt-only), /auto runs; tilt over 15 deg: righting first"); }
  { fresh(); K.imuOk = false; IMU_ON = false; run(500);
    CHECK(K.orient(NOW) == O_UNKNOWN && !K.startAuto(NOW) && K.seq == D_DEPLOY && logged("attitude unknown, no righting"), "no BNO085 since power-on: orientation unknown, /auto not blocked, no righting, no wait"); }
  { fresh(); P.pose(175, 1); run(500); IMU_ON = false; K.imuOk = false; run(1200); uint32_t t0 = NOW; bool r = !K.startAuto(NOW); bool still = r && K.seq == RT_SETTLE && allOff();
    run(900); IMU_ON = true; K.imuOk = true; for (int i = 0; i < 5000 && K.seq == RT_SETTLE; i += 5) run(5);
    CHECK(still && K.seq == RT_LEG_OUT && NOW - t0 < 2500, "BNO085 silent just after the landing, back 1 s later: /auto waits for it and rights the dart"); }
  { fresh(); P.pose(175, 1); run(500); IMU_ON = false; K.imuOk = false; run(1200); uint32_t t0 = NOW; K.startAuto(NOW); for (int i = 0; i < 9000 && K.seq == RT_SETTLE; i += 5) run(5);
    CHECK(K.seq == D_DEPLOY && NOW - t0 >= 3900 && NOW - t0 < 4200 && logged("attitude unknown, no righting"), "...silent for good: 4 s later it anchors as it lies"); }
  { fresh(); K.tu.imuUpAxis = -1; setGrav(-9.81f, 0, 0); run(500);   // a board mounted with chip -x up (BENCH_TEST step 7)
    CHECK(K.orient(NOW) == O_UPRIGHT, "imuUpAxis -1: chip -x up reads upright"); }
  { fresh(); uint32_t t0 = 2000;   // lands on its back after an impact (v4.3: auto on landing rights it)
    ACC = [&](uint32_t t) { return flightTrace(t, t0); };
    K.arm(true, true, NOW); run(1000 + t0 - NOW);
    for (int i = 0; i < 1000 && !K.flight.flying(); i++) run(5);
    P.pose(170, 1); run(4000);
    CHECK(K.landed && std::string(K.flight.how) == "impact" && ph() == "ANCHORING" && logged("righting 1: leg flip"),
          "impact landing on its back: auto on landing starts and rights it first (leg flip)");
    run(40000); CHECK(K.seq == DONE && K.fault == F_NONE && P.tilt == 0 && FOOT_DRIVEN == 0, "...righted and anchored (no foot)"); }
  // battery at rest
  { fresh(); P.railV = 6.7f; run(1500);
    CHECK(K.batt == B_LOW && logged("battery low") && !K.startAuto(NOW), "6.7 V at rest: battery low warning, /auto still runs"); }
  { fresh(); P.railV = 6.3f; run(1500); const char* r = K.startAuto(NOW);
    CHECK(K.batt == B_CRIT && r && std::string(r).find("battery low") == 0 && K.seq == IDLE, "6.3 V at rest: battery critical, /auto refused 'battery low'");
    CHECK(!K.video && VIDEO_PIN == 0 && logged("video off (battery low)"), "a battery under 6.8 V switches the video off");
    CHECK(!K.startRelease(NOW) && K.seq == R_DRILL, "battery critical: /release still runs"); }
  { fresh(); P.railV = 6.3f; run(1500); P.railV = 6.45f; run(1500);
    CHECK(K.batt == B_CRIT, "hysteresis: 6.45 V after critical stays critical (0.1 V)"); P.railV = 6.75f; run(1500);
    CHECK(K.batt == B_LOW, "6.75 V after critical: low"); P.railV = 7.4f; run(1500); CHECK(K.batt == B_OK && logged("battery ok"), "7.4 V: ok again"); }
  { fresh(); K.startAuto(NOW); P.railV = 6.0f; run(300);   // sag under load: not a resting reading
    CHECK(K.batt == B_OK || K.batt == B_UNKNOWN, "a sag while a motor runs is not counted as the resting battery"); }
  { fresh(); P.railV = 0.0f; run(200); CHECK(K.batt == B_NONE, "rail 0 V (plug out, USB only): batt none"); }
  // anchoring in soil (dart-physics 7 Nov): milling deploy, drill relax, release rocking, soil reading
  { fresh(); P.soilAt = 600; K.startAuto(NOW); run(40000);
    printf("     soil from 600 of 1550: pods ended at %.0f, events: milling %d\n", P.deploy, (int)logged("milling"));
    CHECK(K.seq == DONE && P.deploy >= P.deployEnd && logged("pods in soil, milling"), "pods stalled in soil at 600 of 1550: milled down to the stop (not taken as down)"); }
  { fresh(); K.startAuto(NOW); run(25000);
    CHECK(K.seq == DONE && !logged("milling"), "no soil resistance: no milling, anchors as before");
    std::string st = statusJson(); CHECK(K.soilMa > 300 && st.find("\"soil_mA\":") != std::string::npos, "soil_mA: the drills' current in soil is reported (about 380 mA here)"); }
  // v4.2 deploy guard (dart-physics v32): the drill pair alone over 67 % of its 700 mA stall (469 mA at 8 V) ends the deploy
  { fresh(); P.drillHeavy = true; K.startAuto(NOW); run(40000);   // drills read 520 mA alone in soil (about 494 at 7.6 V)
    float podsAt = P.deploy;
    CHECK(K.seq == DONE && (K.warn & Kedge::W_DEPTH_LIMIT) && logged("depth limited") && allOff() && podsAt < P.deployEnd,
          "drill pair over 67 % of its stall: deploy stopped where it was, drills off, ANCHORED with depth_limited");
    CHECK(statusJson().find("depth_limited") != std::string::npos, "...and /status warnings say depth_limited"); }
  { fresh(); K.startAuto(NOW); run(25000);   // normal digging (380 to 420 mA, under 446 at 7.6 V): no guard
    CHECK(K.seq == DONE && !(K.warn & Kedge::W_DEPTH_LIMIT) && P.deploy >= P.deployEnd, "normal digging stays under the guard: pods fully down"); }
  { fresh(); P.drillHeavy = true; P.soilAt = 600; K.startAuto(NOW); run(40000);
    CHECK(K.seq == DONE && (K.warn & Kedge::W_DEPTH_LIMIT), "the guard also ends a milling deploy (drills read alone in the pauses)"); }
  { fresh(); K.tu.drillPairStallMa = 900; P.drillHeavy = true; K.startAuto(NOW); run(40000);   // bench says 900: the line is 603
    CHECK(!(K.warn & Kedge::W_DEPTH_LIMIT), "the guard follows the bench-measured drillPairStallMa (900 mA: 520 is under 67 %)"); }
  { fresh(); K.startAuto(NOW); run(20000); P.drillHeavy = true; K.startRelease(NOW); run(30000);
    CHECK(K.seq == RELEASED && K.fault == F_NONE, "the guard does not touch the release"); }
  // v32 as built: direct drive through the tip hub, every channel +1 (keys and sequences: +1 = sleeves screw in)
  CHECK(PINS[DRILLS].sign == 1 && PINS[DEPLOY].sign == 1 && PINS[KICK].sign == 1 && PINS[FOOT].sign == 1,
        "v32 as built (no tip gear stage): every channel drives +1, the drill sleeves turn with their motors");
  { fresh(); K.startAuto(NOW); run(20000); P.deployJamBackAt = 700; K.startRelease(NOW); run(30000);
    CHECK(logged("milling up") && std::string(faultName(K.fault)) == "PODS_JAM", "release: pods held part way up are milled first, PODS_JAM after 8 s without progress"); }
  // orientation gate with the nose axis known (BENCH_TEST step 7)
  { fresh(); K.tu.imuNoseAxis = 1; P.pose(38, 1); run(500);   // the plant rolls it as the pods push
    CHECK(K.orient(NOW) == O_LEANING, "roll 38 deg (leaning on a pod, the usual rest on hard ground): leaning");
    CHECK(!K.startAuto(NOW) && K.seq == RT_PODS && P.mdir[DEPLOY] > 0 && !P.mdir[DRILLS], "leaning: /auto first swings the pods with the drills off");
    run(3000); CHECK(logged("upright after 1 righting move") && (K.seq == D_DEPLOY || K.seq == D_AFTER), "the pods roll it onto its belly, then the anchor (pods on down with the drills)");
    run(25000); CHECK(K.seq == DONE, "...and the anchor completes"); }
  { fresh(); K.tu.imuNoseAxis = 1; setGrav(0, 9.81f * sinf(75 * 3.14159f / 180), 9.81f * cosf(75 * 3.14159f / 180)); run(500);
    const char* q = K.startAuto(NOW); CHECK(K.orient(NOW) == O_SIDE && !q && K.seq == RT_PODS, "roll 75 deg: orient side, /auto accepted, righting with the pods"); }
  { fresh(); K.tu.imuNoseAxis = 1; float p = -30 * 3.14159f / 180; setGrav(9.81f * sinf(p), 0, 9.81f * cosf(p)); run(500);
    const char* q = K.startAuto(NOW); CHECK(K.orient(NOW) == O_NOSE_DOWN && !q && K.seq == RT_PODS, "nose down 30 deg: orient nose_down, /auto accepted (tilt 30: righting first)"); }
  { fresh(); K.tu.imuNoseAxis = 1; float p = 20 * 3.14159f / 180; setGrav(9.81f * sinf(p), 0, 9.81f * cosf(p)); run(500);
    CHECK(K.orient(NOW) == O_NOSE_UP && K.startAuto(NOW) == nullptr, "nose up 20 deg (in the launcher cradle, say): orient nose_up, /auto accepted");
    std::string st = statusJson(); CHECK(st.find("\"pitch_g\":20") != std::string::npos, "pitch_g in /status reads 20"); }
  { fresh(); P.soilAt = 600; K.millDurMs = 70000; K.millEndT = NOW; run(100);   // after a 70 s milling deploy the motors rest 60 s
    const char* q = K.startAuto(NOW); CHECK(q && std::string(q).find("motors hot") == 0, "after a pods step over 60 s, /auto waits 60 s ('motors hot')");
    run(60000); CHECK(!K.startAuto(NOW), "...and runs after the rest"); }
  // anchor motion while ANCHORED
  { fresh(); K.startAuto(NOW); run(25000); CHECK(K.seq == DONE && !K.moving, "anchored and still: moving false");
    float r = 4 * 3.14159f / 180; setGrav(0, 9.81f * sinf(r), 9.81f * cosf(r)); run(800);
    CHECK(K.moving && logged("anchor moving") && statusJson().find("\"moving\":true") != std::string::npos, "anchored, tilted 4 deg by the tow: moving true, event 'anchor moving'"); }
  // video
  { fresh(); K.setVideo(false, "test"); CHECK(!K.video && VIDEO_PIN == 0, "/video?on=0 switches it off");
    K.arm(true, false, NOW); CHECK(K.video && VIDEO_PIN == 1 && logged("video on (armed"), "arming switches the video back on (the flight is filmed)"); }
  { fresh(); std::string s = statusJson();
    CHECK(s.size() < 1000 && s.find("\"video\":true") != std::string::npos && s.find("\"batt\":") != std::string::npos, "status JSON has video, batt, batt_V, orient, tilt_deg and stays under 1000 bytes"); }

  // ===================================================================================================== v4.5 (dart v37)
  section("v4.5 (dart v37): the tips lift the tail, the screws pull it down again");
  { fresh(); P.ground = true; K.startAuto(NOW); uint32_t t0 = NOW; double up = 0; while (K.seq != D_AFTER && NOW < 20000) { run(5); up = std::max(up, P.tailDeg()); }
    uint32_t tp = NOW - t0; double at = P.deploy; run(30000); uint32_t ta = when("anchored, holding"); dumpLog();
    printf("     pods down after %u ms at %.0f of 1550, tail up to %.0f deg, anchored after %u ms, %.0f mm deep, drills on %d ms before the tips touched\n", tp, at, up, ta - t0, P.depth, P.spinAtTouch);
    CHECK(at >= P.deployEnd && tp < 5200 && !logged("milling"), "tail lift (112 mA) is not a stall: the pods go on to their real stop");
    CHECK(K.seq == DONE && K.warn == 0 && P.tailDeg() < 5 && P.depth > 35 && ta - t0 < 12000, "the drills run on until the tail is down again, then stop: anchored, no warning");
    CHECK(P.spinAtTouch >= 300, "the drills turn at least 0.3 s before the tips touch the ground"); }
  for (double slow : {700.0, 1000.0, 2500.0, 4000.0}) {   // the swing time is a guess: fast and slow pods
    fresh(); P.ground = true; P.deployEnd = (uint32_t)slow; K.tu.podsTravelMs = (uint32_t)slow; K.startAuto(NOW); run(40000);
    char m[140]; snprintf(m, sizeof m, "pods swing in %.0f ms (measured): pods fully down, drills spinning first (%d ms), anchored without a warning", slow, P.spinAtTouch);
    CHECK(K.seq == DONE && K.warn == 0 && P.deploy >= P.deployEnd && P.spinAtTouch >= 250 && P.depth > 35, m); }
  { fresh(); P.ground = true; P.soilAt = 950; P.sink = 4; K.startAuto(NOW); double at = -1; while (K.seq != DONE && NOW < 60000) { run(5); if (K.seq == D_AFTER && at < 0) at = P.deploy; }
    printf("     soil stall from 950 of 1550 with the tail up: pods ended at %.0f\n", at);
    CHECK(at >= P.deployEnd && logged("milling") && K.seq == DONE, "a soil stall at 68 % of the real swing (100 % by the clock) is milled, not taken for the end stop"); }
  { fresh(); P.ground = true; P.biteAt = 15000; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && K.warn == 0 && P.tailDeg() < 5, "drills that bite only after 15 s (the rover's line pull arrives): still drilled in, no warning"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); uint32_t t0 = NOW; while (K.seq == D_AFTER && NOW < 90000) run(5);
    std::string st = statusJson(); printf("     %s\n", K.lastEvent); save("status_tail_up.json", st);
    CHECK(K.seq == DONE && NOW - t0 >= 24900 && NOW - t0 <= 25100 && allOff(), "drills that never bite: they stop 25 s after the pods");
    CHECK((K.warn & Kedge::W_TAIL_UP) && st.find("\"tail_up\"") != std::string::npos && logged("the tail is up"), "...anchored with the warning tail_up (the screws are not in the ground)"); }
  { fresh(); P.ground = true; IMU_ON = false; K.imuOk = false; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && K.warn == 0 && P.depth > 35, "no attitude: the drills run the full 25 s, no tail warning"); }
  { fresh(); P.ground = true; P.tilt = 12; run(500); K.startAuto(NOW); run(40000);
    CHECK(K.seq == DONE && K.warn == 0 && P.tailDeg() < 2, "on a 12 deg slope: tail down = back to the tilt at the start"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); run(1000); P.drillStallFwd = true; run(1000);
    CHECK(K.seq == DONE && allOff() && (K.warn & Kedge::W_DEPTH_LIMIT) && (K.warn & Kedge::W_TAIL_UP), "drills over 67 % of their stall while the tail is up: stopped, anchored with depth_limited and tail_up"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); run(8000); K.key(' ', 0, NOW); run(10);
    CHECK(allOff() && K.seq == ABORTED && K.deployPos <= K.tu.podsTravelMs, "STOP while the drills finish: everything off at once"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; P.soilAt = 700; K.tu.drillGuardFrac = 9; K.startAuto(NOW); run(1800); P.drillStallFwd = true; run(45000);
    CHECK(K.seq == DONE && allOff() && logged("drills stalled") && (K.warn & Kedge::W_TAIL_UP), "drills stopped by a stone with the tail up and the pods stuck: ends by itself, warnings say so"); }
  { fresh(); P.ground = true; K.startAuto(NOW); run(30000); K.startRelease(NOW); run(40000);
    CHECK(K.seq == RELEASED && K.fault == F_NONE && P.deploy == 0 && P.depth <= 0, "release after it: screws out, pods up, released"); }

  // ===================================================================================================== v4.6
  section("v4.6 (dart v37): the pods slipped on their motor at a hard landing (0, 8 or 16 deg, one side or both)");
  {
    struct G { double l, r; }; struct Po { double t; int s; }; struct So { bool g; double soil; uint32_t bite; };
    const G gs[] = {{0, 0}, {8, 8}, {16, 16}, {16, 0}, {0, 16}, {8, 16}};
    const Po po[] = {{0, 1}, {40, 1}, {40, -1}, {175, 1}};                                          // belly, either flank, back
    const So so[] = {{false, -1, 0}, {true, -1, 0}, {true, -1, 12000}, {true, 24, 0}, {true, 32, 0}, {true, 40, 0}};   // air, soft, late bite, pods held by soil from 24 / 32 / 40 deg
    auto deg = [](double p) { return p * 49.75 / P.deployEnd; };
    // handFold: the operator folds them with ! first. Then the anchor and the release, twice without a power cycle
    for (int handFold = 0; handFold < 2; handFold++) for (auto& g : gs) {
      int n = 0, bad = 0; double low1 = 99, low2 = 99, tail = 0;
      for (auto& p : po) for (auto& so1 : so) {
        fresh(); P.ground = so1.g; P.biteAt = so1.bite; if (so1.soil > 0) P.soilAt = so1.soil / 49.75 * P.deployEnd;
        if (p.t) P.pose(p.t, p.s);
        P.slap(g.l, g.r); run(1500);
        if (handFold) { for (int i = 0; i < 100 && !logged("stalled: deploy"); i++) { K.key('!', 1500, NOW); run(50); } run(1000); }
        for (int shot = 1; shot <= 2; shot++) {
          if (shot == 2) { P.depth = 0; if (p.t) P.pose(p.t, p.s); if (so1.bite) P.biteAt = NOW + so1.bite; run(2500); }
          n++;
          uint32_t t = NOW; bool ok = !K.startAuto(NOW); while (K.seqRunning() && NOW - t < 60000) run(5);
          ok = ok && K.seq == DONE && K.fault == F_NONE; double end = deg(P.highest()); tail = fmax(tail, P.tailDeg());
          if (shot == 1) low1 = fmin(low1, end); else low2 = fmin(low2, end);
          run(2000); t = NOW; ok = ok && !K.startRelease(NOW); while (K.seqRunning() && NOW - t < 60000) run(5);
          ok = ok && K.seq == RELEASED && K.fault == F_NONE && deg(P.highest()) < 0.6 && deg(P.lowest()) < fabs(g.l - g.r) + 0.6;   // folded; only a one-sided slip leaves that pod hanging
          if (!ok) { bad++; break; }
        }
      }
      char m[200]; snprintf(m, sizeof m, "slip %.0f / %.0f deg%s: %d anchors and releases in 4 poses and 6 soils, pods down to at least %.0f deg (second shot %.0f), tail %.1f", g.l, g.r, handFold ? ", folded by hand first" : "", n, low1, low2, tail);
      // folding first costs up to the slip itself in soil that holds the pods (48 of 49.75 deg asks 85 % by the count): why /auto does not do it
      bool both = fmin(g.l, g.r) > 0; double need = handFold && both ? 33 : 43;
      CHECK(!bad && low1 >= need && low2 >= (both ? 33 : 43) && tail < 5, m);
    }
  }
  // in soil that does not hold the pods to the end, the release measures the slip and the next anchor counts from there
  { fresh(); P.ground = true; P.slap(16, 16); run(1500); K.startAuto(NOW); run(30000); K.startRelease(NOW); run(20000);
    CHECK(K.seq == RELEASED && P.deploy < -400 && K.podsPlay > 380 && K.podsPlay < 540 && K.deployPos == -K.podsPlay, "release after a 16 deg slip: the motor stops 16 deg behind its old zero and the count says so");
    P.depth = 0; P.soilAt = 24 / 49.75 * P.deployEnd; run(1000); K.startAuto(NOW); run(40000);
    CHECK(K.seq == DONE && P.highest() * 49.75 / P.deployEnd > 43, "...so soil that holds the pods at 24 deg in the next shot is not taken for the down stop"); }
  { fresh(); P.slap(16, 16); run(500); K.key('!', 5000, NOW); run(3000);
    CHECK(logged("stalled: deploy") && P.lowest() <= 0 && P.deploy < -400, "both slipped, ! held: the pods come fully up"); }
  { fresh(); P.slap(16, 0); run(500); K.key('!', 5000, NOW); run(3000);
    CHECK(logged("stalled: deploy") && P.pod(0) > 400 && P.pod(1) <= 0, "one slipped, ! held: the good pod stops the motor, the other one stays hanging 16 deg (new couplers)"); }
  { fresh(); P.pose(40, 1); P.slap(16, 16); P.rollStuck = true; run(500); K.startAuto(NOW); run(3500); while (K.seq == RT_PODS || K.seq == RT_PODS_BACK || K.seq == RT_SETTLE) run(5);
    CHECK(K.fault == F_NONE && P.deploy < -400 && K.podsPlay > 300, "a pod roll that failed: folding measures the slip too"); }
  // the tilt at the start is a slope only while the pods are folded
  for (double tl : {30.0, 90.0}) { fresh(); P.ground = true; P.biteAt = 12000; P.pose(tl, 1); P.rollSpan = 800; run(1500); K.startAuto(NOW); run(40000);
    char m[160]; snprintf(m, sizeof m, "after a pod roll from %.0f deg the pods hold the tail up: not read as a slope, the drills go on until it is down (%.0f mm in)", tl, P.depth); CHECK(K.seq == DONE && P.depth >= 41, m); }

  // ===================================================================================================== v4.3 (dart v34)
  section("v4.3 (dart v34): righting first, then pods + drills; no foot, no kick");
  CHECK(std::string(FW_VERSION) == "kedge-dart-v5.2", "fw version kedge-dart-v5.2");
  { Tuning t; CHECK(t.rightedMaxDeg == 15 && t.rightTries == 6 && t.legOverDeg == 60 && t.legOverMs == 600 && t.rollLevelDeg == 10 && t.rightInvDeg == 110,
          "righting uses the study sim's policy numbers: belly down under 15 deg, 6 moves, flip until under 60 deg + 0.6 s, pods roll to under 10 deg"); }
  // runs an /auto to its end and records what moved when
  struct Rec { bool drillsRighting = false, pairRighting = false, legOutDeploy = false, legAtRoll = false; int legRuns = 0, podRolls = 0; uint32_t t0 = 0, tEnd = 0; };
  auto autoRun = [&](Rec& r, uint32_t limitMs, bool force = false) {
    r = Rec(); r.t0 = NOW; int lastSeq = -1;
    PHASES.clear(); PHASES.push_back(ph()); K.startAuto(NOW, force);
    for (uint32_t t = 0; t < limitMs && (K.seqRunning() || t == 0); t += 5) {
      runWatch(5);
      bool righting = K.seq >= RT_LEG_OUT && K.seq <= RT_SETTLE;
      if (righting && P.mdir[DRILLS]) r.drillsRighting = true;
      if (righting && P.mdir[KICK] && P.mdir[DEPLOY]) r.pairRighting = true;
      if ((K.seq == D_DEPLOY || K.seq == D_AFTER) && P.kick > 0) r.legOutDeploy = true;
      if (K.seq != lastSeq) { if (K.seq == RT_LEG_OUT) r.legRuns++; if (K.seq == RT_PODS) { r.podRolls++; if (P.kick > 0) r.legAtRoll = true; } lastSeq = K.seq; }
    }
    r.tEnd = NOW;
  };
  auto count = [&](const char* sub) { int n = 0; for (auto& l : LOG) if (l.find(sub) != std::string::npos) n++; return n; };
  { fresh(); P.pose(175, 1); run(500); Rec r;   // belly up: leg flip end over end onto a flank, then the pods roll it (as the sim, 2 moves)
    autoRun(r, 1); CHECK(K.seq == RT_LEG_OUT && statusJson().find("\"seq\":\"righting: leg out\"") != std::string::npos, "belly up: /auto starts a leg flip (seq 'righting: leg out')");
    K.stop(NOW); run(700); LOG.clear(); P.pose(175, 1); run(500); autoRun(r, 60000); dumpLog();
    CHECK(K.seq == DONE && K.fault == F_NONE && P.tilt == 0, "belly up: righted and anchored, no fault");
    CHECK(logged("righting 1: leg flip") && logged("going over") && logged("righting 2: pods roll") && logged("upright after 2 righting moves") && r.legRuns == 1 && r.podRolls == 1,
          "belly up: move 1 leg flip (the dart goes over onto a flank), move 2 pods roll it onto its belly");
    CHECK(!r.legAtRoll && !r.legOutDeploy && P.kick == 0, "the leg is folded (stall at the groove floor) before the pods move, and stays folded");
    CHECK(!r.drillsRighting && !r.pairRighting, "righting runs one motor at a time, the drills off");
    CHECK(FOOT_DRIVEN == 0 && !logged("foot") && !logged("kick"), "no foot and no kick step anywhere");
    CHECK(phases() == "IDLE>ANCHORING>ANCHORED" && r.tEnd - r.t0 < 30000, "phases IDLE > ANCHORING > ANCHORED (righting is part of ANCHORING), under 30 s");
    LOG.clear(); K.startRelease(NOW); run(30000);
    CHECK(K.seq == RELEASED && K.fault == F_NONE && P.deploy == 0 && P.kick == 0 && !logged("leg folding"), "...release: drills out, pods up, no leg step (folded), released"); }
  for (int sd : {-1, 1}) {   // on each flank, leaning on a pod (the sim's usual v34 rest, about 40 deg)
    fresh(); P.pose(40, sd); run(500); Rec r; autoRun(r, 60000);
    char m[140]; snprintf(m, sizeof m, "on its %s flank (tilt 40): one pods roll with the drills off rights it, the leg never moves, anchored", sd < 0 ? "left" : "right");
    CHECK(K.seq == DONE && K.fault == F_NONE && P.tilt == 0 && r.podRolls == 1 && r.legRuns == 0 && P.kick == 0 && !r.drillsRighting && logged("upright after 1 righting move") && FOOT_DRIVEN == 0, m); }
  { fresh(); P.pose(12, 1); run(500); Rec r; autoRun(r, 30000);
    CHECK(K.seq == DONE && r.podRolls == 0 && r.legRuns == 0 && logged("upright (tilt 12 deg)"), "tilt 12 deg (under 15): already upright, no righting, anchored"); }
  { fresh(); P.pose(175, 1); P.flipTo = 0; run(500); Rec r; autoRun(r, 60000);
    CHECK(K.seq == DONE && r.legRuns == 1 && r.podRolls == 0 && logged("upright after 1 righting move"), "belly up, the flip lands it belly down: one move, anchored"); }
  { fresh(); P.pose(175, 1); P.legLiftAt = 1e9; run(500); Rec r; K.startAuto(NOW);   // the leg swings in air the whole way (meets nothing)
    while (K.seq != RT_SETTLE && NOW < 20000) run(5);
    int movesBefore = K.rightN;
    CHECK(K.fault == F_NONE && logged("leg stalled (its far stop") && P.kick == 0 && !logged("NO_GROUND"),
          "leg reaching its far stop in air (the nose-top bed) is not a fault: it folds back and the righting goes on");
    for (int i = 0; i < 24000 && K.seqRunning(); i++) run(5);
    CHECK(movesBefore == 1 && std::string(faultName(K.fault)) == "NOT_UPRIGHT" && ph() == "FAULT" && allOff() && count("righting: leg stalled (its far stop") == 6 && logged("not upright after 6 righting moves"),
          "still belly up after 6 leg flips: fault NOT_UPRIGHT ('not upright after 6 righting moves'), all off");
    CHECK(P.kick == 0 && P.deploy == 0 && FOOT_DRIVEN == 0, "...leg folded, pods never moved, no foot"); }
  { fresh(); P.pose(175, 1); P.flipFails = true; run(500); Rec r; autoRun(r, 120000);   // the leg cannot lift it
    CHECK(std::string(faultName(K.fault)) == "NOT_UPRIGHT" && r.legRuns == 6 && P.kick == 0 && P.deploy == 0 && allOff(),
          "leg stalls lifting the dart every time: folded after each stall, retried, NOT_UPRIGHT after 6 moves, leg folded"); }
  { fresh(); P.pose(40, 1); P.rollStuck = true; run(500); Rec r; autoRun(r, 150000);   // the pods cannot roll it
    CHECK(std::string(faultName(K.fault)) == "NOT_UPRIGHT" && r.podRolls == 5 && r.legRuns == 1 && logged("righting 4: leg flip") && count("pods back up first") == 5,
          "pods cannot roll it: pods, pods, pods, leg flip, pods, pods (the sim's flank list), the pods folded after each failed roll, then NOT_UPRIGHT");
    CHECK(P.deploy == 0 && P.kick == 0 && allOff() && !r.drillsRighting, "...pods and leg folded at the end, the drills never ran"); }
  // dart-physics v34 shared-worm check: with coupler play the pod hold sags back to about 16 deg after a roll stopped at 10
  { Tuning t; CHECK(t.rollLevelDeg < t.rightedMaxDeg && t.rightedMaxDeg < t.rightAcceptDeg && t.rightAcceptDeg == 20,
          "thresholds do not fight: pods roll to under 10, no righting under 15, after a move up to 20 deg is upright enough"); }
  { fresh(); P.pose(40, 1); P.sagTo = 16; P.rollSpan = 1700; run(500); Rec r; autoRun(r, 60000);   // a slow roll: it stops short of the belly (1300 until v4.7: v4.8 lets the pods run half their swing first)
    CHECK(K.seq == DONE && K.fault == F_NONE && r.podRolls == 1 && !logged("pods back up first") && logged("upright after 1 righting move (tilt 16 deg)"),
          "pods roll stops at 10 deg, the hold sags back to 16: upright enough, anchored after one move (no fold and retry loop)"); }
  { fresh(); P.pose(18, 1); P.rollStuck = true; run(500); Rec r; autoRun(r, 60000);   // uneven ground: the pods cannot level it
    CHECK(K.seq == DONE && K.fault == F_NONE && r.podRolls == 1 && logged("upright after 1 righting move (tilt 18 deg)"),
          "resting at 18 deg on uneven ground, the pods cannot level it further: one pods move, then anchored (not rejected)"); }
  { fresh(); P.pose(25, 1); P.rollStuck = true; run(500); Rec r; autoRun(r, 150000);
    CHECK(std::string(faultName(K.fault)) == "NOT_UPRIGHT" && allOff(), "stuck at 25 deg (over 20) after every move: NOT_UPRIGHT after 6 moves"); }
  { fresh(); P.deployEnd = 1000000; run(500); Rec r; autoRun(r, 30000);   // stop compliance: the pods never show a stall at their stop
    CHECK(K.seq == DONE && K.fault == F_NONE && (K.warn & Kedge::W_PODS_LIMIT) && allOff() && r.tEnd - r.t0 < 15000,
          "pods never stall at their stop: the pods step ends on its time limit, ANCHORED with warning pods_time_limit, all off (no hang)"); }
  { fresh(); P.soilAt = 600; P.deployEnd = 1000000; run(500); Rec r; autoRun(r, 200000);   // the same while milling in soil
    CHECK(K.seq == DONE && K.fault == F_NONE && allOff() && r.tEnd - r.t0 < 190000, "...and while milling in soil: the step still ends, ANCHORED, all off"); }
  { fresh(); uint32_t t0 = 2000; ACC = [&](uint32_t t) { return flightTrace(t, t0); };   // a current spike at the impact, motors off
    K.arm(true, true, NOW); run(t0 + 1000 - NOW); P.pose(175, 1); P.spike = true; run(15); P.spike = false; run(2500);
    CHECK(K.fault == F_NONE && K.landed && logged("righting 1: leg flip"), "a current spike at the landing (worms hit, all motors off) is no fault: the righting starts"); }
  { fresh(); P.pose(175, 1); run(500); Rec r; autoRun(r, 30000, true);
    CHECK(K.seq == DONE && r.legRuns == 0 && r.podRolls == 0 && logged("forced, no righting"), "/auto?force=1 on its back: no righting, anchors as it lies"); }
  { fresh(); P.pose(175, 1); run(500); K.startAuto(NOW); run(1000); IMU_ON = false; run(3000); IMU_ON = true;
    CHECK(K.fault == F_NONE && K.seqRunning(), "BNO085 dropping out during a flip: the move goes on, no fault"); }

  // ===================================================================================================== v4.8
  section("v4.8: righting on a slope, with a shaking sensor, and never a false 'upright'");
  {
    enum { ACROSS_UP, ACROSS_DOWN, NOSE_DOWN };   // the back turned uphill, downhill, or the nose downhill
    const char* wn[] = {"across, back uphill", "across, back downhill", "nose downhill"};
    // one anchor of a dart leaning by `lean` on a slope: true when it says upright. leanAt = its lean to the ground then
    double leanAt = 0, armsAt = 0; bool upSaid = false;
    auto slopeRun = [&](double slope, int how, double lean, int sd) {
      P.ground = true; P.slope = slope; P.slopeDown = how == NOSE_DOWN; P.up = how == ACROSS_UP ? sd : -sd; if (lean) P.pose(lean, sd); run(1500);
      leanAt = armsAt = 0; upSaid = false; K.startAuto(NOW); while (K.seqRunning() && NOW < 200000) { run(5); if (K.seq == D_DEPLOY && !upSaid) { upSaid = true; leanAt = P.tilt; armsAt = 49.75 * P.deploy / P.deployEnd; } }
      return upSaid;
    };
    for (double slope : {8.0, 15.0, 20.0}) for (int how : {ACROSS_UP, ACROSS_DOWN, NOSE_DOWN}) {
      int bad = 0; double arms = 0;
      for (int sd : {-1, 1}) { fresh(); bool up = slopeRun(slope, how, 53, sd); arms = fmax(arms, armsAt); if (!up || K.seq != DONE || K.rightN != 1 || leanAt > 5) bad++; }
      char m[200]; snprintf(m, sizeof m, "on its side on a %.0f deg slope, %s: one pod roll, arms stopped at %.0f deg, upright, anchored", slope, wn[how], arms);
      CHECK(!bad && arms < 30, m); }
    { fresh(); P.biteAt = 0xFFFFFFFF; slopeRun(15, NOSE_DOWN, 53, 1); CHECK(K.seq == DONE && (K.warn & Kedge::W_TAIL_UP), "the same slope, drills that never bite: the tail stays up and tail_up is said"); }
    { fresh(); bool up = slopeRun(15, ACROSS_UP, 0, 1); CHECK(up && K.seq == DONE && K.fault == F_NONE && armsAt < 30, "belly down on a 15 deg slope from the start: accepted, whatever the first tilt test says"); }
    { fresh(); slopeRun(15, ACROSS_UP, 175, 1); CHECK(K.seq == DONE && K.rightInv == 1 && leanAt < 5, "on its back on a 15 deg slope: leg flip, pod roll, anchored"); }
    // sensor noise, spikes and lag: 1, 2 and 4 deg rms, 2 spikes a second of 10 to 15 deg, 50 to 150 ms late
    for (double nz : {1.0, 2.0, 4.0}) {
      int n = 0, ok = 0, moves = 0; for (int i = 0; i < 30; i++) for (int how : {ACROSS_UP, ACROSS_DOWN, NOSE_DOWN}) {
        fresh(); RSEED = 1000 + 7 * i; NOISE = nz; SPIKES = 2; LAG = 10 + i % 21; bool up = slopeRun(i % 3 ? 15 : 0, how, 53, i % 2 ? 1 : -1); n++; if (up && K.seq == DONE && leanAt < 5) ok++; moves += K.rightN; }
      char m[200]; snprintf(m, sizeof m, "sensor noise %.0f deg rms, 2 spikes a second, 50 to 150 ms late, flat and 15 deg slopes: %d of %d righted, %.2f moves each", nz, ok, n, (double)moves / n);
      CHECK(ok == n && moves <= n * 1.1, m); }
    // a start under 28 deg that gets worse before it gets better
    { int n = 0, early = 0, ok = 0; for (double lean : {16.0, 20.0, 24.0, 27.0}) for (double worse : {10.0, 20.0, 40.0}) for (int sd : {-1, 1}) {
        fresh(); P.worse = worse; bool up = slopeRun(0, ACROSS_UP, lean, sd); n++; if (up && leanAt > 20) early++; if (K.seq == DONE && leanAt < 5) ok++; }
      char m[200]; snprintf(m, sizeof m, "leaning 16 to 27 deg at the start and first 10 to 40 deg worse: never called upright on the way (%d), %d of %d righted", early, ok, n); CHECK(!early && ok == n, m); }
    { int n = 0, wrong = 0; for (double lean : {16.0, 19.0}) for (double worse : {12.0, 25.0}) for (int nz = 0; nz < 2; nz++) {   // ...and that stays worse
        fresh(); RSEED = 31 + n; NOISE = 2 * nz; SPIKES = 2 * nz; LAG = 20 * nz; P.worse = worse; P.rollEnds = lean + worse; n++; if (slopeRun(0, ACROSS_UP, lean, 1)) wrong++; }
      char m[160]; snprintf(m, sizeof m, "leaning 16 to 19 deg, the roll makes it 12 to 25 deg worse and it stays so: false 'upright' %d of %d", wrong, n); CHECK(!wrong, m); }
    // leaning on a wall or a stone that lets it go only part of the way: from 40 deg down to 23 to 31 deg. Never upright, never drilled
    { int n = 0, wrong = 0, noisy = 0; for (double start : {36.0, 40.0, 45.0, 50.0}) for (double ends : {23.0, 27.0, 31.0}) for (int nz = 0; nz < 2; nz++) {
        fresh(); if (nz) { RSEED = n + 5; NOISE = 2; SPIKES = 2; LAG = 20; } P.rollEnds = ends; bool up = slopeRun(0, ACROSS_UP, start, 1); n++; if (up) (nz ? noisy : wrong)++; }
      char m[200]; snprintf(m, sizeof m, "on its side at 36 to 50 deg, a wall stops the roll at 23 to 31 deg: false 'upright' %d of %d (with sensor noise %d of %d), NOT_UPRIGHT", wrong, n / 2, noisy, n / 2);
      CHECK(!wrong && !noisy, m); }
    { int n = 0, wrong = 0; for (double start : {30.0, 40.0, 50.0}) for (int nz = 0; nz < 3; nz++) { fresh(); RSEED = 77 + n; NOISE = 2 * nz; SPIKES = nz ? 5 : 0; LAG = 5 * nz; P.rollStuck = true; n++; if (slopeRun(0, ACROSS_UP, start, 1)) wrong++; }
      char m[160]; snprintf(m, sizeof m, "stuck on its side at 30, 40 and 50 deg, sensor noise 0, 2 and 4 deg: false 'upright' %d of %d", wrong, n); CHECK(!wrong, m); }
    // pods that slipped on their motor: the half swing counts from where the motor pushes them down
    { fresh(); P.pose(175, 1); P.legPause = 2500; run(1500); K.startAuto(NOW); while (K.seqRunning() && NOW < 200000) run(5);
      CHECK(K.seq == DONE && K.rightInv == 1 && K.tu.legStallMs == 3000, "a weak leg motor that stands still for 2.5 s in the lift is not given up (3 s): one leg flip"); }
    { int bad = 0; for (double g : {0.0, 8.0, 16.0}) { fresh(); P.slap(g, g); if (!slopeRun(15, ACROSS_UP, 53, 1) || leanAt > 5 || K.seq != DONE) bad++; } CHECK(!bad, "15 deg slope with pods that slipped by 0, 8 and 16 deg: righted and anchored"); }
    for (float v : {8.4f, 7.4f, 6.8f}) { fresh(); P.physV = true; P.railV = v; bool up = slopeRun(15, NOSE_DOWN, 53, 1); char m[120]; snprintf(m, sizeof m, "15 deg nose downhill at %.1f V: righted, arms stopped at %.0f deg", v, armsAt); CHECK(up && K.seq == DONE && leanAt < 5 && armsAt < 32, m); }
  }

  // ===================================================================================================== arms on their stops
  section("arms_on_stops: said only when the arms are on their printed stops, and never a clean ANCHORED without it");
  {
    auto soilRun = [&](float v, double load, double soil, double firm, uint32_t bite, double sink) {
      fresh(); P.physV = P.ground = true; P.railV = v; P.loadSpeed = load; P.sink = sink; P.biteAt = bite;
      if (soil > 0) P.soilAt = soil / 49.75 * P.deployEnd;
      if (firm > 0) P.firmAt = firm / 49.75 * P.deployEnd;
      K.startAuto(NOW); while (K.seqRunning() && NOW < 250000) run(5); };
    auto deg = [] { return P.highest() * 49.75 / P.deployEnd; };
    const int LIM = Kedge::W_PODS_LIMIT | Kedge::W_DEPTH_LIMIT;
    // plain ground, full to nearly empty battery, 0.100 to 0.120 N m of tail weight on the arms: always sure, never a warning
    { int n = 0, ok = 0; for (float v : {8.4f, 8.0f, 7.6f, 7.2f, 6.8f, 6.6f}) for (double l : {0.43, 0.45, 0.48, 0.52}) for (uint32_t b : {0u, 1500u, 6000u}) {
        soilRun(v, l, 0, 0, b, 8); n++; bool good = K.seq == DONE && K.armsOnStops == 1 && K.warn == 0 && deg() > 49;
        if (good) ok++; else printf("     %.1f V, load speed %.2f, bite %u: arms %d warn %d at %.0f deg\n", v, l, b, K.armsOnStops, K.warn, deg()); }
      char m[140]; snprintf(m, sizeof m, "plain ground, 8.4 to 6.6 V, light to heavy tail: %d of %d anchors on the stops, said so, no warning", ok, n); CHECK(ok == n, m); }
    // soil that holds the arms from 19 deg on: milled through, or never passed
    { int n = 0, lie = 0, noWarn = 0, notDone = 0; double low = 99; for (float v : {8.4f, 7.6f, 6.8f}) for (int firm = 0; firm < 2; firm++) for (double a = 19; a < 50; a += 1) for (double sk : {4.0, 8.0}) {
        soilRun(v, 0.45, firm ? 0 : a, firm ? a : 0, 0, sk); n++; if (K.seq != DONE) notDone++;
        if (K.armsOnStops == 1 && deg() < low) low = deg();
        if (K.armsOnStops == 1 && deg() < 40) lie++;
        if (K.armsOnStops != 1 && !(K.warn & LIM)) noWarn++; }
      char m[170]; snprintf(m, sizeof m, "soil that holds the arms: %d anchors, 'on the stops' said down to %.0f deg (the count is no better), every other one has a warning", n, low);
      CHECK(!lie && !noWarn && !notDone && low >= 40, m); }
    // held at 30 deg: the old firmware ended this clean, and its release then stopped with PODS_JAM although the arms were up
    { soilRun(7.6f, 0.45, 0, 30, 0, 8); std::string st = statusJson();
      CHECK(K.seq == DONE && K.armsOnStops != 1 && (K.warn & Kedge::W_PODS_LIMIT) && st.find("\"arms_on_stops\":true") == std::string::npos, "arms held at 30 deg: ANCHORED with pods_time_limit, not 'on the stops'");
      run(1000); K.startRelease(NOW); run(40000); CHECK(K.seq == RELEASED && K.fault == F_NONE && P.deploy <= 0, "...and the release ends released, no false PODS_JAM"); }
    for (float ps : {155.f, 145.f}) { soilRun(7.6f, 0.45, 30, 0, 0, 8); fresh(); P.physV = P.ground = true; P.podStall = ps; P.soilAt = 935; K.startAuto(NOW); while (K.seqRunning() && NOW < 250000) run(5);
      char m[140]; snprintf(m, sizeof m, "an arm motor hot from milling (stalls at %.0f mA, under the 160 mA line): no 'on the stops', a warning", ps); CHECK(K.seq == DONE && K.armsOnStops != 1 && (K.warn & LIM), m); }
    // where it changes, and that it stays
    { fresh(); CHECK(statusJson().find("\"arms_on_stops\":null") != std::string::npos, "after a power-on: null (nobody has looked)");
      K.startAuto(NOW); run(1500); CHECK(statusJson().find("\"arms_on_stops\":false") != std::string::npos, "on the way down: false");
      run(30000); CHECK(K.seq == DONE && statusJson().find("\"arms_on_stops\":true") != std::string::npos, "anchored: true");
      K.stop(NOW); run(60000); CHECK(K.armsOnStops == 1, "...still true after a STOP and a minute");
      K.key('1', 300, NOW); run(400); CHECK(K.armsOnStops == -1 && statusJson().find("\"arms_on_stops\":null") != std::string::npos, "...a pods key by hand: null");
      K.stop(NOW); run(700); for (int i = 0; i < 100 && !logged("stalled: deploy"); i++) { K.key('!', 1500, NOW); run(50); }
      CHECK(K.armsOnStops == 0, "...folded by hand to the stop: false"); }
    { fresh(); K.startAuto(NOW); run(30000); K.startRelease(NOW); run(7000); int mid = K.armsOnStops; run(30000); CHECK(mid == 0 && K.seq == RELEASED && K.armsOnStops == 0, "release: false from the first move up, false when released"); }
    { fresh(); K.startAuto(NOW); run(1500); K.stop(NOW); CHECK(K.armsOnStops == 0, "STOP on the way down: false"); }
    { fresh(); for (int i = 0; i < 80; i++) { K.key('3', 350, NOW); K.key('1', 350, NOW); run(100); }
      CHECK(P.deploy >= P.deployEnd && K.armsOnStops == -1 && ph() == "IDLE", "anchored by hand with the keys 3 and 1: never true (null), and the phase is not ANCHORED"); }
    { fresh(); K.boot(F_BROWNOUT, NOW, false); P.firmAt = 950; K.stop(NOW); K.startAuto(NOW); run(40000);
      CHECK(K.seq == DONE && K.armsOnStops == -1 && (K.warn & Kedge::W_PODS_LIMIT), "/auto after a brownout (travel not known): the first stall ends the step, but null and a warning"); }
    { fresh(); P.ground = true; K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); P.biteAt = 0xFFFFFFFF; P.drillStallFwd = true; run(3000);
      CHECK(K.seq == DONE && (K.warn & Kedge::W_DEPTH_LIMIT) && K.armsOnStops == 1, "depth_limited while the drills finish: the arms are on their stops already, stays true"); }
    { fresh(); P.drillHeavy = true; P.soilAt = 700; K.startAuto(NOW); run(40000);
      CHECK(K.seq == DONE && (K.warn & Kedge::W_DEPTH_LIMIT) && K.armsOnStops == 0 && P.deploy < 1400, "depth_limited on the way down: false"); }
    // the battery plug pulled while anchored: after the power-on nothing is known, and a release must not take soil for the folded stop
    { fresh(); P.ground = true; K.startAuto(NOW); run(30000); auto io = K.io; K = Kedge(); K.io = io; K.boot(F_NONE, NOW, true); LOG.clear(); P.deployJamBackAt = 1200; run(1000);
      CHECK(K.armsOnStops == -1, "power cut while anchored, then power-on: null");
      K.startRelease(NOW); run(40000);
      CHECK(P.deploy > 1000 && (K.warn & Kedge::W_PODS_LIMIT) && !logged("done, legs stowed") && logged("look: are the pods up?"), "...a release that stalls in the soil says to look, never 'done, legs stowed'"); }
    { fresh(); P.ground = true; K.startAuto(NOW); run(30000); auto io = K.io; K = Kedge(); K.io = io; K.boot(F_NONE, NOW, true); LOG.clear(); run(1000);
      K.startRelease(NOW); run(40000); CHECK(K.seq == RELEASED && K.warn == 0 && P.deploy <= 0 && logged("done, legs stowed"), "...a release that comes all the way up: clean"); }
  }

  // ===================================================================================================== the leg and the battery
  section("the leg flip at every battery voltage (speed and current from the study sim)");
  for (float v : {8.4f, 8.0f, 7.6f, 7.2f, 7.0f, 6.8f}) {
    fresh(); P.physV = true; P.railV = v; P.pose(175, 1); run(1500); K.startAuto(NOW); uint32_t t0 = NOW, tl = 0; while (K.seqRunning() && NOW < 240000) { run(5); if (K.seq == RT_LEG_BACK && !tl) tl = NOW; }
    char m[160]; snprintf(m, sizeof m, "belly up at %.1f V: one leg flip of %.1f s rights it, anchored, no fault", v, (tl - t0) / 1000.0);
    CHECK(K.seq == DONE && K.fault == F_NONE && K.rightInv == 1, m);
    if (K.fault) printf("     %s\n", faultName(K.fault)); }

  // ===================================================================================================== whole mission
  section("whole mission phases");
  { fresh(); uint32_t t0 = 2000; ACC = [&](uint32_t t) { return flightTrace(t, t0); }; PHASES.clear();
    PHASES.push_back(ph()); K.arm(true, true, NOW); runWatch(25000); K.startRelease(NOW); runWatch(25000);
    CHECK(phases() == "IDLE>ARMED>FLIGHT>ANCHORING>ANCHORED>RELEASING>IDLE", "IDLE > ARMED > FLIGHT > ANCHORING > ANCHORED > RELEASING > IDLE");
    std::string s = statusJson(); save("status_released.json", s);
    fresh(); K.boot(F_BROWNOUT, NOW); save("status_fault.json", statusJson()); }

  section("v4.9: ANCHORED has to be earned (hard ground)");
  auto said = [&](const char* g, const char* why) { std::string st = statusJson(); return st.find(std::string("\"ground\":\"") + g + "\"") != std::string::npos && st.find(why) != std::string::npos; };
  { fresh(); CHECK(statusJson().find("\"ground\":null") != std::string::npos, "before an anchor: ground null"); }
  { fresh(); P.ground = true; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && said("in", "arms down, not pulled yet"), "normal soil: in the ground, not pulled yet"); }
  { fresh(); K.gDepOk = true; K.gDep[0] = 0; K.gDep[1] = 0; K.gDep[2] = 1; setGrav(0, 0, 9.81f); run(500); K.soilPeak = 500; K.soilLoadMs = 5000; K.armsOnStops = 1; K.seq = DONE; K.judge(NOW);
    CHECK(said("in", "not pulled yet"), "has not turned while drilling: in");
    K.gDep[1] = 0.309f; K.gDep[2] = 0.951f; K.judge(NOW); CHECK(said("not_sure", "moved while drilling"), "turned 18 deg while drilling: not sure"); }
  { fresh(); K.key('1', 300, NOW); run(1000); P.ground = true; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && K.armsOnStops != 1 && said("not_sure", "arms may not be all the way down"), "arms pushed out by hand before: they are not taken for surely down"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); run(6000);
    setGrav(0, 0, 9.81f); run(700); setGrav(0, 6.3f, 7.5f); run(300);
    CHECK(K.seq == D_AFTER && P.mdir[DRILLS] == 1, "0.7 s of flat tilt while the dart tips onto its tail: the drills go on, not 'tail down'"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; P.drillFree = true; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && ph() == "ANCHORED" && said("not_in", "turned freely"), "drills turning free with the tail up: ANCHORED (arms out), but not in"); }
  { fresh(); P.drillFree = true; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && said("not_in", "turned freely") && (K.warn & Kedge::W_DRILLS_FREE) && !(K.warn & Kedge::W_TAIL_UP),
          "tips slide, tail stays down, drills free: not in, warning drills_free (4.8 said a clean ANCHORED)"); }
  { fresh(); K.startAuto(NOW); while (K.seq != D_AFTER && NOW < 20000) run(5); run(1000); P.drillStallFwd = true; run(2000);
    CHECK(K.seq == DONE && said("not_sure", "stopped early"), "depth limit with the tail down: not sure"); }
  { fresh(); P.ground = true; IMU_ON = false; K.imuOk = false; K.startAuto(NOW); run(60000);
    CHECK(K.seq == DONE && said("not_sure", "cannot see the tail"), "no attitude sensor: not sure"); }
  { fresh(); P.ground = true; K.startAuto(NOW); run(60000); setGrav(0, 1.2f, 9.74f); run(1500);
    CHECK(said("not_sure", "moved when it was pulled"), "in the ground, then it tilts under the pull: not sure any more"); }
  { fresh(); setGrav(0, 3.36f, 9.22f); run(500); K.rightSide = 1; K.soilPeak = 500; K.soilLoadMs = 5000; K.armsOnStops = 1; K.seq = DONE; K.judge(NOW);
    CHECK(said("not_sure", "rolling on a slope"), "tail up after a pod roll and nothing else wrong: not sure (it may be the slope)");
    K.warn = Kedge::W_DEPTH_LIMIT; K.judge(NOW);
    CHECK(said("not_in", "tail is still up"), "tail up after a pod roll and the drills stopped early: not in"); }
  { fresh(); P.ground = true; K.startAuto(NOW); run(60000); K.startRelease(NOW); run(40000);
    CHECK(statusJson().find("\"ground\":null") != std::string::npos, "after a release: ground null again"); }

  section("v5.0: the leg out in front (switch, off by default)");
  auto legRun = [&](uint32_t ms, bool& both, int& outRuns, double& sunkAt) {   // runs on, watching the motors
    both = false; int last = 0; for (uint32_t i = 0; i < ms; i += 5) { run(5); if (P.mdir[KICK] && P.mdir[DRILLS]) both = true;
      if (K.seq == D_LEG_BACK && last == D_LEG_DRILL) sunkAt = P.tailDeg(); if (K.seq == D_LEG_OUT && last != D_LEG_OUT) outRuns++; last = K.seq; } };
  auto withLeg = [&]() { fresh(); K.tu.legFront = true; P.ground = true; P.biteAt = 15000; run(500); };   // hard at first: the tail is still up when the leg swings
  { Tuning t; CHECK(!t.legFront, "the switch is off as the program stands"); }
  { fresh(); P.ground = true; bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(60000, both, n, at);
    CHECK(K.seq == DONE && n == 0 && P.kick == 0 && statusJson().find("\"leg_front\":false") != std::string::npos, "switch off: the leg never moves, the anchor of 4.9"); }
  { withLeg(); bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(120000, both, n, at);
    printf("     level: leg back at a tail of %.1f deg, %s\n", at, K.lastEvent);
    CHECK(K.seq == DONE && n == 1 && !both && P.kick == 0 && K.legFolded(), "level: leg out once, never together with the drills, folded at the end");
    CHECK(at > 15 && at < 23 && said("in", "not pulled yet") && K.warn == 0, "...back when the tail has sunk about 5 degrees, then drilled in: in"); }
  { withLeg(); P.biteAt = 0xFFFFFFFF; bool both; int n = 0; double at = -1; K.startAuto(NOW); uint32_t t0 = NOW; legRun(130000, both, n, at);
    CHECK(K.seq == DONE && (K.warn & Kedge::W_LEG_NO_SINK) && K.legFolded() && !said("in", "pulled") && allOff() && NOW - t0 >= 90000, "the tail never sinks: leg back after 90 s, never 'in'"); }
  { withLeg(); P.legTurn = 0; bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(120000, both, n, at);
    CHECK(K.seq == DONE && logged("found no ground") && K.legFolded() && said("in", "pulled") && !both, "a hole under the leg: back at once, goes on as before"); }
  { withLeg(); P.legTurn = 15; bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(130000, both, n, at);
    CHECK(K.seq == DONE && !logged("tips the dart") && K.legFolded(), "a stone under the leg (15 deg): it goes on"); }
  { withLeg(); P.legTurn = 22; bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(130000, both, n, at);
    CHECK(K.seq == DONE && logged("leg tips the dart") && K.legFolded(), "a stone that would tip the dart (22 deg): leg back at once"); }
  { withLeg(); P.legJamFwd = true; bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(120000, both, n, at);
    CHECK(K.seq == DONE && (K.warn & Kedge::W_LEG_BLOCKED) && K.legFolded() && K.fault == F_NONE, "the swing is blocked half way: back, a warning, no fault"); }
  { withLeg(); P.kickJamBackAt = 2000; bool both; int n = 0; double at = -1; K.startAuto(NOW); legRun(130000, both, n, at);
    CHECK(K.seq == DONE && K.fault == F_NONE && (K.warn & Kedge::W_LEG_JAM) && said("not_sure", "did not fold back") && allOff(), "the leg jams on the way back: a warning and not sure"); }
  { for (int at_ : {D_LEG_OUT, D_LEG_SET, D_LEG_DRILL, D_LEG_BACK}) { withLeg(); K.startAuto(NOW); while (K.seq != at_ && NOW < 100000) run(5); run(700); K.stop(NOW); run(20);
      bool off = allOff() && K.seq == ABORTED; K.restLeftMs = 0; const char* r = K.startAuto(NOW); bool folds = !r && (K.seq == RT_LEG_BACK || K.legFolded()); run(60000);
      char m[100]; snprintf(m, sizeof m, "STOP in step %d: all off; the next /auto folds the leg first", at_); CHECK(off && folds && K.fault == F_NONE, m); } }
  { withLeg(); P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); run(130000); K.startRelease(NOW); run(60000); const char* r = K.startAuto(NOW);
    CHECK(r && std::string(r).find("motors hot") == 0 && statusJson().find("\"rest_s\":0,") == std::string::npos, "after a long try: /auto refused while the drill motors rest");
    run(600000); CHECK(K.startAuto(NOW) == nullptr, "...ten minutes later it starts again"); }
  { fresh(); K.boot(F_NONE, NOW, true, false, 200000); CHECK(K.startAuto(NOW) != nullptr, "the rest survives a restart");
    fresh(); K.boot(F_NONE, NOW, true, false, 0); CHECK(K.startAuto(NOW) == nullptr, "no rest stored: starts"); }

  section("v5.0: restarted in flight is only told");
  { fresh(); K.boot(F_BROWNOUT, NOW, false, true); run(3000);
    CHECK(allOff() && statusJson().find("\"restarted_in_flight\":true") != std::string::npos && !K.armed, "after a restart in flight: told, not armed, nothing moves");
    K.stop(NOW); CHECK(K.restartedInFlight, "STOP keeps the note"); K.startRelease(NOW); CHECK(!K.restartedInFlight, "RELEASE clears it"); }
  { fresh(); CHECK(statusJson().find("\"restarted_in_flight\":false") != std::string::npos, "a normal start: false"); }
  section("v5.0: battery limits");
  { fresh(); P.railV = 6.9f; run(20); CHECK(K.arm(true, true, NOW) != nullptr, "6.9 V: arming with auto refused (7.0)"); CHECK(K.arm(true, false, NOW) == nullptr, "...log-only arm allowed"); }
  { fresh(); P.railV = 6.5f; run(1500); const char* r = K.startAuto(NOW); CHECK(r && std::string(r).find("battery low") == 0 && !K.video, "6.5 V: /auto refused, video off"); CHECK(!K.startRelease(NOW), "...release runs"); }

  section("v5.1: a STOP must be able to reach a running step (the WiFi is away)");
  { struct Case { int step; int setup; } cases[] = {{RT_LEG_OUT, 1}, {RT_LEG_BACK, 1}, {RT_SETTLE, 1}, {RT_PODS, 2}, {RT_PODS_BACK, 3}, {D_DEPLOY, 0}, {D_AFTER, 0},
                                                 {D_LEG_OUT, 4}, {D_LEG_SET, 4}, {D_LEG_DRILL, 4}, {D_LEG_BACK, 4}, {R_DRILL, 5}, {R_PODS, 5}};
    int n = 0, reached = 0, late = 0, again = 0; uint32_t worst = 0;
    for (auto c : cases) {
      fresh(); P.ground = true; P.biteAt = 15000;
      if (c.setup == 1) { P.pose(170, 1); } if (c.setup == 2) { P.pose(40, 1); } if (c.setup == 3) { P.pose(40, 1); P.rollStuck = true; }
      if (c.setup == 4) K.tu.legFront = true;
      run(4000);
      if (c.setup == 5) { K.startAuto(NOW); run(60000); K.startRelease(NOW); } else K.startAuto(NOW);
      K.watchLink(NOW); n++;
      uint32_t t0 = NOW; while (K.seq != c.step && NOW - t0 < 150000 && K.seqRunning()) { run(5); if (NOW % 400 == 0) K.heard(NOW); }
      if (K.seq != c.step) { printf("     step %d not reached (%s)\n", c.step, K.lastEvent); continue; }
      reached++; uint32_t quiet = NOW; K.heard(NOW);
      while (!(allOff() && !K.seqRunning()) && NOW - quiet < 20000) run(5);
      uint32_t took = NOW - quiet; if (took > worst) worst = took; if (took > K.tu.linkQuietMs + 10) late++;
      bool named = K.linkStopped != nullptr || took < K.tu.linkQuietMs;   // a short step may end by itself first
      int kickAt = (int)P.kick; run(20000); bool stays = allOff() && (int)P.kick == kickAt;
      P.rollStuck = false; K.heard(NOW); const char* why = c.setup == 5 ? K.startRelease(NOW) : K.startAuto(NOW); run(150000);
      if (named && stays && !why && K.fault == F_NONE) again++; else printf("     step %d: named %d stays %d refused %s fault %s\n", c.step, named, stays, why ? why : "-", faultName(K.fault));
    }
    printf("     %d steps cut off, slowest stop %u ms after the last word\n", reached, (unsigned)worst);
    CHECK(reached == n && late == 0, "link away in every step: motors off within 3 s of the last word, none later");
    CHECK(again == n, "...nothing moves by itself after it, and AUTO / RELEASE goes on when asked"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); run(10000); CHECK(K.seqRunning() && !K.linkStopped, "a step from the USB console or the landing runs on without WiFi"); }
  { fresh(); P.ground = true; P.biteAt = 0xFFFFFFFF; K.startAuto(NOW); K.watchLink(NOW); for (int i = 0; i < 25; i++) { run(400); K.heard(NOW); }
    CHECK(!K.linkStopped, "asked every 0.4 s: no stop");
    run(2900); K.heard(NOW); run(2900); CHECK(!K.linkStopped, "gaps of 2.9 s: no stop"); run(400); CHECK(K.linkStopped && allOff() && statusJson().find("\"link_stopped\":\"") != std::string::npos, "3 s of silence: stopped, and the status says in which step");
    K.stop(NOW); CHECK(!K.linkStopped && statusJson().find("\"link_stopped\":null") != std::string::npos, "STOP clears the note"); }

  section("bench drill check (keys c / C): one dead or blocked motor of two, a warning only");
  { auto go = [](char c, float ma) { P.drillMa = ma; LOG.clear(); run(1000); const char* w = K.key(c, 1500, NOW); run(2000); return std::string(w ? w : ""); };
    fresh(); CHECK(go('c', 70).find("no good value") == 0 && !logged("drill check"), "no stored value: refused, nothing turns");
    fresh(); go('C', 35); CHECK(K.drillGood == 0 && logged("NOT stored"), "one motor's current is not stored as good");
    go('C', 70); CHECK(fabs(K.drillGood - 70) < 2 && logged("good value stored") && allOff(), "two good motors: stored, motors off again");
    go('c', 75); CHECK(logged("looks right") && !logged("WARNING"), "healthy: no warning");
    go('c', 35); CHECK(logged("one motor dead?") && K.fault == F_NONE, "one dead: warned, no fault");
    go('c', 385); CHECK(logged("one blocked?") && K.fault == F_NONE, "one blocked: warned, no fault");
    CHECK(go('3', 35).empty(), "after a warning the drills still obey");
    P.drillMa = 35; run(1000); K.key('c', 0, NOW); run(2000); CHECK(K.startAuto(NOW) == nullptr, "after a warning AUTO still starts");
    K.stop(NOW); run(2000); LOG.clear(); K.key('c', 0, NOW); run(500); K.stop(NOW); run(100); CHECK(logged("nothing judged") && !logged("WARNING"), "stopped half way: nothing judged");
    fresh(); K.drillGood = 70; K.key('-', 0, NOW); CHECK(K.key('c', 0, NOW) != nullptr, "not at full speed: refused");
    fresh(); K.drillGood = 70; P.inaDead = true; run(200); CHECK(K.key('c', 0, NOW) != nullptr, "no current sensor: refused"); }

  printf("longest event: \"%s\"\n", LONGEST.c_str()); CHECK(LONGEST.size() <= 63, "every event line fits the sketch's queue (63 characters)");
  printf("\n%d checks, %s\n", checks, fails ? "FAILURES" : "ALL PASS");
  if (fails) printf("%d FAILED\n", fails);
  return fails ? 1 : 0;
}
