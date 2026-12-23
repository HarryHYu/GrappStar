// Randomized property test (fuzzer) for the GrappStar base firmware logic, against the simulation in sim.h.
// One motor, D52 winch. For each seed: a fresh rig (sim + gb::Base) with its own building tolerances, then a few hundred
// random steps mixing valid and invalid command lines, time, fault injection in the sim, power cuts (Base rebuilt from the
// saved record, sim kept) and complete missions (shot: cock, arm, fire; reel: creep, tow, release, retrieve) so the firing
// and reel paths really run.
// Invariants are checked after every command and every 5 ms tick (see check* below).
//
// Build and run:  g++ -std=c++17 -O1 -g -fsanitize=address,undefined -I. -o test_fuzz test_fuzz.cpp && ./test_fuzz [seeds] [first]
// Replay one seed with the whole log:  FUZZ_LOG=1 ./test_fuzz 1 <seed>   (FUZZ_TRACE=1 adds firmware vs sim truth)
// Exit code 1 when any invariant was violated.
#include <stdio.h>
#include <stdlib.h>
#include <deque>
#include <map>
#include <memory>
#include <random>
#include <set>
#include <string>
#include <vector>
#include "sim.h"

Sim S;

namespace {

using namespace gb;

// ------------------------------------------------------------------------------------------------ state of one run
std::mt19937_64 rng;
uint32_t seedNow = 0;
std::unique_ptr<Base> B;
Tun tunStore; bool tunHas = false;
void fuzzSaveTun(const Tun& t) { tunStore = t; tunHas = true; }

std::deque<std::string> logRing;          // last commands, replies, events, injections
bool verbose = false, trace = false;
void logl(const std::string& s) {
  char p[32]; snprintf(p, sizeof p, "[%7u] ", (unsigned)S.t);
  std::string l = p + s;
  if (verbose) printf("  %s\n", l.c_str());
  logRing.push_back(l); if (logRing.size() > 30) logRing.pop_front();
}
int nSprings = getenv("SPRINGS") ? atoi(getenv("SPRINGS")) : 0;   // how many springs are on (0 = the three of the parameters); "cal factory" is then left out: it would set 3 again
uint32_t pendingAdvance = 0;              // time advances are folded into one log line
void flushAdvance() { if (pendingAdvance) { char b[48]; snprintf(b, sizeof b, "+%u ms", (unsigned)pendingAdvance); pendingAdvance = 0; logl(b); } }

std::set<std::string> tags;               // hazards present in this seed (stuck contact, forced rest, miscalibration...)

// ------------------------------------------------------------------------------------------------ violations
struct Kind { int count = 0; std::vector<uint32_t> seeds; };
std::map<std::string, Kind> viol;
int stepNow = 0;
// a violation in a seed where a sensor was lying or the base was miscalibrated is filed apart ("[hazard]"): the firmware
// cannot always see through those, the clean ones are firmware bugs
void violation(const std::string& kind0, const std::string& detail) {
  bool proto = kind0.rfind("BAD_", 0) == 0 || kind0.rfind("ID_", 0) == 0 || kind0.rfind("REPLY_", 0) == 0;
  // never excused by a hazard: a fire or a creep nobody asked for, the winch clutched in at the shot, a motor in a resting state
  if (kind0 == "COLLAR_IN_AT_SHOT" || kind0 == "FIRE_WITHOUT_TOKEN" || kind0 == "CREEP_WITHOUT_COMMAND" || kind0 == "MOTOR_IN_REST_STATE" || kind0 == "SHOT_OUTSIDE_FIRE") proto = true;
  std::string kind = kind0 + (tags.empty() || proto ? "" : " [hazard]");
  Kind& k = viol[kind];
  k.count++;
  if (k.seeds.empty() || k.seeds.back() != seedNow) { if (k.seeds.size() < 12) k.seeds.push_back(seedNow); }
  if (k.count == 1) {
    flushAdvance();
    std::string tg; for (auto& t : tags) tg += t + " ";
    printf("\n*** VIOLATION %s (seed %u, step %d, t=%u ms): %s\n    hazards in this seed: %s\n    state %s phase %s fault %s, fw cock %.1f known %d, sim cockPh %.1f fired %d collar %.2f dartIn %d wDir %d\n    last 30 lines:\n",
           kind.c_str(), (unsigned)seedNow, stepNow, (unsigned)S.t, detail.c_str(), tg.empty() ? "none" : tg.c_str(),
           STATE_NAME[B->state], PHASE_NAME[B->phase], B->fault ? FAULT_NAME[B->fault] : "-", B->m.cock, (int)B->cockKnown, S.cockPh, (int)S.fired, S.clutch, (int)S.dartIn, S.wDir);
    for (auto& l : logRing) printf("      %s\n", l.c_str());
  }
}

// ------------------------------------------------------------------------------------------------ JSON line checks
bool validLine(const char* l, const char* what, bool logIt) {
  size_t n = strlen(l);
  JObj o;
  bool ok = n > 0 && n <= 256 && l[0] == '{' && !strchr(l, '\n') && jsonParse(l, (int)n, &o);
  if (!ok) violation(std::string("BAD_") + what, std::string("len ") + std::to_string(n) + ": " + std::string(l).substr(0, 300));
  return ok;
}
size_t outSeen = 0;
void scanEvents() {
  for (; outSeen < S.out.size(); outSeen++) {
    const std::string& e = S.out[outSeen];
    flushAdvance(); logl("evt " + e);
    validLine(e.c_str(), "EVENT", true);
  }
  if (S.out.size() > 64) { S.out.clear(); outSeen = 0; }
}

double rd(double a, double b);
// ------------------------------------------------------------------------------------------------ invariants per tick
bool fireAuth = false;                    // the base is in FIRE because a fire command with a valid token was accepted
bool creepAuth = false; uint32_t creepCmdT = 0; double creepAsk = 0;   // the same for CREEP: an accepted "creep" with slack_m, kept alive
void checkStates(const char* where) {
  int st = B->state;
  if (st != S_CREEP) creepAuth = false;
  else {
    if (!creepAuth) violation("CREEP_WITHOUT_COMMAND", std::string("state CREEP without an accepted creep command (") + where + ")");
    if (S.t - creepCmdT > 1600) violation("CREEP_WITHOUT_HOST", "creep goes on " + std::to_string(S.t - creepCmdT) + " ms after the last creep command");
    if (B->phase != PH_REST) violation("CREEP_WHILE_DRAWN", "creep with the launcher drawn");
    if (B->woundM > creepAsk + 0.19) violation("CREEP_TOO_LONG", "creep wound " + std::to_string(B->woundM) + " m, asked for " + std::to_string(creepAsk) + " m of loose line");
  }
  if (st != S_FIRE) fireAuth = false;
  else if (!fireAuth) violation("FIRE_WITHOUT_TOKEN", std::string("state FIRE without an accepted fire command (") + where + ")");
}
void tick() {
  int prevState = B->state;
  int shots0 = S.shots;
  S.step(5);
  // the drive inputs in force during this step were set by the base in prevState
  // a shot within the coast after an accepted fire was stopped (wiper inertia) is the operator's own shot
  static uint32_t fireEndT = 0; if (prevState == S_FIRE) fireEndT = S.t;
  if (S.shots > shots0 && prevState != S_FIRE && !(fireEndT && S.t - fireEndT < 400 && S.inertiaMs > 0))
    violation("SHOT_OUTSIDE_FIRE", std::string("sim fired while the base was in ") + STATE_NAME[prevState]);
  if (S.shots > shots0) {
    if (S.dryFires) { violation("DRY_FIRE", "the carriage was released without the dart in it"); S.dryFires = 0; }
    if (S.collarAtShot) { violation("COLLAR_IN_AT_SHOT", "the winch was clutched in at the shot: the drum cannot pay out"); S.collarAtShot = 0; }
    if (S.slackAtShot > 0.0115) violation("LOOSE_LINE_AT_SHOT", std::to_string(S.slackAtShot * 1000) + " mm of loose line at the shot");
  }
  // more loose line in the carriage than about two cock steps would reach moving parts (D51.md section 4)
  // (something that starts to rub in the middle of a cock: the base stops with a fault, never READY, after at most 36 mm)
  static bool rubbed = false; if (S.extraLoadNm > 0) rubbed = true; else if (rubbed && S.slack < 0.012) { rubbed = false; S.maxSlack = S.slack; }   // (also what is left of it afterwards)
  if (S.dartIn && S.maxSlack > (rubbed ? 0.040 : 0.026)) { violation("LOOSE_LINE", std::to_string(S.maxSlack * 1000) + " mm of loose line, base in " + STATE_NAME[prevState]); S.maxSlack = 0; }
  // outside FIRE the forward drive never gets near the release (the cock stop is 21.7 deg before it)
  if (S.wDir == 1 && S.wDuty > 0 && prevState != S_FIRE && !S.fired && S.cockPh > S.c.releaseDeg - 4)
    violation("FORWARD_NEAR_RELEASE", "wiper driven forward " + std::to_string(S.c.releaseDeg - S.cockPh) + " deg before the release in " + STATE_NAME[prevState]);
  static double towStartN = 0; static int lastSt = 0; static float lastMax = 0;
  bool asked = ((prevState == S_TOW || prevState == S_RETRIEVE) && lastSt != prevState) || (prevState == S_HOLD && B->maxN != lastMax);   // (a tow that is over at once goes straight to HOLD)
  if (asked) towStartN = S.tension();   // a line already over the limit is not the pull's doing (it adds about 4 N in its blind first 80 ms)
  lastSt = prevState; lastMax = B->maxN;
  if (getenv("TOWCHK") && (prevState == S_TOW || prevState == S_HOLD || prevState == S_RETRIEVE) && !S.dartIn && S.tension() > fmax(1.3 * B->maxN, towStartN) + 7)
    { violation("PULL_OVER_LIMIT", "true tension " + std::to_string(S.tension()) + " N, max_n " + std::to_string(B->maxN) + " in " + STATE_NAME[prevState]); S.anchorTautAt = -1; S.snagAt = -1; }
  B->tick(S.t);
  if (S.saveSeq != B->saveDoneSeq && (int32_t)(S.t - S.saveT) >= 20) B->saveDoneSeq = S.saveSeq;   // NVS write done
  int st = B->state;
  if ((st == S_IDLE || st == S_HOLD || st == S_FAULT) && S.wDir != 0)
    violation("MOTOR_IN_REST_STATE", std::string("state ") + STATE_NAME[st] + " wDir " + std::to_string(S.wDir));
  checkStates("tick");
  static uint32_t tw0 = getenv("FUZZ_T0") ? atoi(getenv("FUZZ_T0")) : 0, tw1 = getenv("FUZZ_T1") ? atoi(getenv("FUZZ_T1")) : 0;
  if (trace && S.t >= tw0 && S.t <= tw1)
    printf("    tick t=%u %s fw cock %.1f idx %.1f last %.1f start %d dir %d edges %u | sim cockPh %.1f wiper %.1f vel %.0f sw 0x%02x wDir %d\n", (unsigned)S.t,
           STATE_NAME[B->state], B->m.cock, B->idx.deg, B->idx.last, (int)B->idx.lastStart, B->idx.lastDir, B->idx.edges, S.cockPh, S.wiperDeg, S.vel, S.contactsRaw(), S.wDir);
  else if (trace && S.wDir && S.t % 50 == 0)
    printf("    trace t=%u %s %s fw: cock %.1f idx %.1f line %.2f | sim: cockPh %.1f wiper %.1f collar %.2f lineOut %.2f T %.1f sw 0x%02x wDir %d loose %.1f mm (fw %.1f)\n", (unsigned)S.t,
           STATE_NAME[B->state], PHASE_NAME[B->phase], B->m.cock, B->idx.deg, B->lineM, S.cockPh, S.wiperDeg, S.clutch, S.lineOut, S.tension(), S.contactsRaw(), S.wDir, S.slack * 1000, B->m.slackMm);
  scanEvents();
  if (B->telDue(S.t)) { char tel[300]; B->telemetry(tel, sizeof tel); validLine(tel, "TELEMETRY", false); }
}
void run(uint32_t ms) { for (uint32_t i = 0; i < ms; i += 5) tick(); }
bool resting() { return B->state == S_IDLE || B->state == S_FAULT || B->state == S_HOLD; }
double midRate = 0; void injectFault();
bool waitRest(uint32_t maxMs) { for (uint32_t i = 0; i < maxMs; i += 5) { tick(); if (midRate > 0 && rd(0,1) < midRate) injectFault(); if (resting()) return true; } return false; }

// ------------------------------------------------------------------------------------------------ commands
const std::vector<std::string> calibKeys = {"amps_per_volt", "offset_a", "trip_a", "k_n_per_a", "free_a", "tension_offset_n", "cock_stop_deg", "takeup_n"};
std::string lastReply;
uint32_t lastToken = 0; bool haveToken = false;
std::string cmd(const std::string& line) {
  flushAdvance();
  logl("> " + (line.size() > 120 ? line.substr(0, 120) + "...(" + std::to_string(line.size()) + " bytes)" : line));
  char rep[300]; memset(rep, 0x55, sizeof rep); rep[sizeof rep - 1] = 0;
  B->handleLine(line.c_str(), (int)line.size(), rep, sizeof rep);
  std::string r(rep);
  logl("< " + r);
  // exactly one reply line, valid JSON, at most 256 bytes, numeric ids echoed
  if (validLine(rep, "REPLY", true)) {
    JObj ro; jsonParse(rep, (int)strlen(rep), &ro);
    bool okv = false; if (!ro.boolean("ok", &okv)) violation("REPLY_NO_OK", r);
    if (line.size() <= 256) {
      JObj in;
      if (jsonParse(line.c_str(), (int)line.size(), &in)) {
        const JVal* id = in.find("id");
        const JVal* rid = ro.find("id");
        if (!rid) violation("REPLY_NO_ID", r);
        else if (id && id->t == J_NUM && !(id->n == floor(id->n) && fabs(id->n) < 9007199254740992.0)) {
          if (r.find("\"err\":\"BAD_ID\"") == std::string::npos) violation("INEXACT_ID_NOT_REFUSED", r);   // PROTOCOL: BAD_ID
        }
        else if (id && id->t == J_NUM) {
          if (rid->t != J_NUM) violation("ID_NOT_ECHOED", "sent id " + std::to_string(id->n) + ", reply " + r);
          else {
            bool integ = id->n == floor(id->n) && fabs(id->n) < 1e15;
            double tol = integ ? 0 : fmax(1e-6, fabs(id->n) * 1e-9);
            if (fabs(rid->n - id->n) > tol) {
              char b[400]; snprintf(b, sizeof b, "sent id %.17g, echoed %.17g: %s", id->n, rid->n, r.c_str());
              violation(integ ? "ID_NOT_ECHOED" : "ID_NOT_ECHOED_NONINTEGER", b);
            }
          }
        }
      }
    }
    if (okv) {
      const char* p = strstr(rep, "\"token\":");
      if (p) { lastToken = (uint32_t)strtoul(p + 8, nullptr, 10); haveToken = true; }
    }
    // a fire accepted with a valid token authorises the FIRE state
    JObj in; const char* c = nullptr;
    if (okv && line.size() <= 256 && jsonParse(line.c_str(), (int)line.size(), &in) && in.str("cmd", &c)) {
      if (!strcmp(c, "fire")) fireAuth = true;
      if (!strcmp(c, "creep")) { double sl; if (in.num("slack_m", &sl)) { creepAuth = true; creepAsk = sl; } creepCmdT = S.t; }
      const char* key = nullptr; bool force = false;
      if (!strcmp(c, "set") && in.str("key", &key))
        for (auto& ck : calibKeys) if (ck == key) tags.insert("miscal:" + ck);   // calibration values changed at random
      if (!strcmp(c, "cal") && in.boolean("force", &force) && force) tags.insert("forced_rest");
      const char* what = nullptr;
      if (!strcmp(c, "cal") && in.str("what", &what) && !strcmp(what, "seated")) tags.insert("seated_by_hand");
      if (!strcmp(c, "cal") && in.str("what", &what) && !strcmp(what, "rest")) tags.insert("rest_by_hand");
      // (require_seated is no excuse: with springs on, and here there are always three, no shot goes without a dart)
      if (!strcmp(c, "set") && in.str("key", &key) && !strcmp(key, "require_taut")) tags.insert("interlock_changed");
    }
  }
  lastReply = r;
  checkStates("command");
  scanEvents();
  return r;
}
bool replyOk() { return lastReply.find("\"ok\":true") != std::string::npos; }

// ------------------------------------------------------------------------------------------------ random helpers
int ri(int a, int b) { return std::uniform_int_distribution<int>(a, b)(rng); }
double rd(double a, double b);
double rd(double a, double b) { return std::uniform_real_distribution<double>(a, b)(rng); }
bool pr(double p) { return rd(0, 1) < p; }
template <class T> const T& pick(const std::vector<T>& v) { return v[ri(0, (int)v.size() - 1)]; }
std::string fmtd(double v) { char b[64]; snprintf(b, sizeof b, "%.17g", v); return b; }
std::string fmtShort(double v) { char b[64]; snprintf(b, sizeof b, "%.4g", v); return b; }

long idCounter = 0;
std::string randString(int n) {
  static const char cs[] = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _-.:{}[],";
  std::string s; for (int i = 0; i < n; i++) s += cs[ri(0, (int)sizeof cs - 2)]; return s;
}
std::string idJson() {
  int k = ri(0, 30);
  if (k < 14) return std::to_string(++idCounter);
  switch (k) {
    case 14: return std::to_string(ri(-1000, 1000));
    case 15: return "0";
    case 16: return "-0";
    case 17: return "999999999999999";          // largest integer echoed as integer
    case 18: return "1e15";
    case 19: return fmtShort(rd(-1000, 1000));
    case 20: return pick(std::vector<std::string>{"1e300", "-1e300", "1e-7", "-1e-7", "123456789.123456789", "4.5e20", "1.5"});
    case 21: return "\"" + randString(ri(0, 20)) + "\"";
    case 22: return "\"" + randString(ri(20, 70)) + "\"";
    case 23: return "\"a\\\"b\\\\c\\u00e9\\n\"";
    case 24: return "null";
    case 25: return pr(0.5) ? "true" : "false";
    case 26: return "{\"x\":[1,2,{\"y\":null}]}";
    case 27: return "[]";
    default: return "";                          // missing
  }
}
// a numeric argument around [lo, hi] with edge cases, or a wrong type
std::string numJson(double lo, double hi) {
  int k = ri(0, 24);
  if (k < 10) return fmtShort(rd(lo, hi));
  switch (k) {
    case 10: return fmtd(lo);
    case 11: return fmtd(hi);
    case 12: return fmtd(lo - 1e-3);
    case 13: return fmtd(hi + 1e-3);
    case 14: return "0";
    case 15: return "-0";
    case 16: return pick(std::vector<std::string>{"1", "-1", "2", "0.5"});
    case 17: return pick(std::vector<std::string>{"1e308", "-1e308", "1e-308", "4e9", "-4e9", "1e309"});
    case 18: return std::to_string(ri(-100000, 100000));
    case 19: return "\"" + fmtShort(rd(lo, hi)) + "\"";
    case 20: return pr(0.5) ? "true" : "false";
    case 21: return "null";
    case 22: return "{}";
    default: return fmtd(rd(lo - (hi - lo), hi + (hi - lo)));
  }
}
std::string strJson(const std::vector<std::string>& good) {
  int k = ri(0, 9);
  if (k < 7) return "\"" + pick(good) + "\"";
  if (k == 7) return "\"" + randString(ri(0, 12)) + "\"";
  if (k == 8) return pick(std::vector<std::string>{"1", "null", "true", "[]"});
  return "\"" + randString(ri(60, 80)) + "\"";
}
// build a command object from key/value pairs, with a random id, random extra keys and spacing
std::string obj(const std::string& c, std::vector<std::pair<std::string, std::string>> kv) {
  std::vector<std::pair<std::string, std::string>> all;
  std::string id = idJson(); if (!id.empty()) all.push_back({"id", id});
  if (!c.empty()) all.push_back({"cmd", "\"" + c + "\""});
  for (auto& p : kv) if (!p.second.empty()) all.push_back(p);
  if (pr(0.08)) all.push_back({"extra", pr(0.5) ? "[1,{\"a\":2}]" : "\"x\""});
  if (pr(0.03)) for (int i = 0; i < 14; i++) all.push_back({"k" + std::to_string(i), std::to_string(i)});   // over 12 keys
  if (!all.empty() && pr(0.15)) std::swap(all[ri(0, (int)all.size() - 1)], all[ri(0, (int)all.size() - 1)]);
  bool sp = pr(0.2);
  std::string s = sp ? "{ " : "{";
  for (size_t i = 0; i < all.size(); i++) { if (i) s += sp ? ", " : ","; s += "\"" + all[i].first + "\"" + (sp ? ": " : ":") + all[i].second; }
  s += sp ? " }" : "}";
  return s;
}

const std::vector<std::string> benignKeys = {"limit_n", "line_m", "cock_trip_a", "tow_trip_a", "vbat_low", "host_timeout_s", "require_seated", "require_taut", "vbat_wired"};
struct Range { double lo, hi; };
Range keyRange(const std::string& k) {
  static std::map<std::string, Range> m = {{"limit_n", {1, 60}}, {"k_n_per_a", {0.1, 200}}, {"free_a", {0, 10}}, {"amps_per_volt", {1, 200}},
      {"offset_a", {0, 5}}, {"line_m", {0, 100}}, {"trip_a", {3, 19}}, {"cock_trip_a", {3, 19}}, {"tow_trip_a", {3, 19}}, {"vbat_low", {6, 12}},
      {"cock_stop_deg", {280, 425}}, {"takeup_n", {0, 20}}, {"host_timeout_s", {0, 600}}, {"require_seated", {0, 1}}, {"require_taut", {0, 1}}, {"vbat_wired", {0, 1}}};
  auto it = m.find(k); return it == m.end() ? Range{0, 1} : it->second;
}

std::string randomCommand() {
  int k = ri(0, 24);
  switch (k) {
    case 0: return obj("ping", {});
    case 1: return obj("status", {});
    case 2: return obj("stop", {});
    case 3: return obj(pr(0.3) ? "estop" : "stop", {});
    case 4: return obj("clear", {});
    case 5: case 6: return obj("cock", {});
    case 7: return obj("arm", {});
    case 8: {
      std::string t;
      int m = ri(0, 7);
      if (m < 3 && haveToken) t = std::to_string(lastToken);
      else if (m == 3 && haveToken) t = "\"" + std::to_string(lastToken) + "\"";
      else if (m == 4 && haveToken) t = std::to_string(lastToken + 1);
      else if (m == 5) t = "";
      else t = numJson(100000, 999999);
      return obj("fire", {{"token", t}});
    }
    case 9: return obj(pick(std::vector<std::string>{"mode", "aim", "wrap", "unwrap", "tidy", "decock"}), {{"to", "\"LAUNCH\""}, {"deg", "30"}});   // commands of older designs
    case 10: case 11:
      return obj("reel", {{"duty", pr(0.3) ? std::string() : numJson(0, 1)}, {"max_n", pr(0.3) ? std::string() : numJson(0, 60)},
                          {"until", pr(0.3) ? std::string() : strJson({"stop", "seated", "tension"})}, {"max_s", pr(0.8) ? std::string() : numJson(0, 700)}});
    case 12: return obj("tow", {{"duty", pr(0.5) ? std::string() : numJson(0, 1)}, {"max_n", pr(0.3) ? std::string() : numJson(0, 60)}});
    case 13: return obj("retrieve", {{"duty", pr(0.6) ? std::string() : numJson(0, 1)}, {"max_n", pr(0.6) ? std::string() : numJson(0, 60)}, {"max_s", pr(0.7) ? std::string() : numJson(0, 700)}});
    case 14: case 15:
      return obj("jog", {{"motor", pr(0.8) ? std::string() : strJson({"wiper", "drum"})},
                         {"dir", pr(0.7) ? std::string(pr(0.5) ? "1" : "-1") : numJson(-1, 1)}, {"ms", pr(0.3) ? std::string() : numJson(0, 1500)}});
    case 16: {
      std::string w = nSprings ? strJson({"current", "free", "rest", "seated", "tare", "aim", "decock"}) : strJson({"current", "free", "factory", "rest", "seated", "tare", "aim", "decock"});
      std::vector<std::pair<std::string, std::string>> kv = {{"what", pr(0.05) ? std::string() : w}};
      if (w == "\"rest\"" && pr(0.05)) { kv.push_back({"force", "true"}); }
      return obj("cal", kv);
    }
    case 17: case 18: {
      std::string key = pr(0.1) ? pick(calibKeys) : pr(0.9) ? pick(benignKeys) : randString(ri(0, 8));
      Range r = keyRange(key);
      std::string val = (key == "require_seated" || key == "require_taut" || key == "vbat_wired") && pr(0.7) ? (pr(0.5) ? "true" : "false") : numJson(r.lo, r.hi);
      return obj("set", {{"key", pr(0.05) ? std::string() : "\"" + key + "\""}, {"val", pr(0.05) ? std::string() : val}});
    }
    case 19: {
      std::vector<std::string> ks = benignKeys; ks.insert(ks.end(), calibKeys.begin(), calibKeys.end());
      ks.push_back("fw"); ks.push_back("params"); ks.push_back("rail_deg"); ks.push_back("k_now"); ks.push_back("tension_cal"); ks.push_back("nope");
      return obj("get", {{"key", pr(0.05) ? std::string() : "\"" + pick(ks) + "\""}});
    }
    case 20: return obj(pick(std::vector<std::string>{"fly", "PING", "", "fire\\u0000"}), {});
    case 21: return obj("", {{"what", "1"}});        // no cmd
    case 22: return obj("creep", {{"slack_m", pr(0.4) ? std::string() : numJson(0, 1)}, {"max_n", pr(0.7) ? std::string() : numJson(0, 14)}});
    default: return obj("status", {});
  }
}
std::string garbage() {
  int k = ri(0, 9);
  switch (k) {
    case 0: { std::string s; int n = ri(0, 80); for (int i = 0; i < n; i++) s += (char)ri(1, 255); return s; }
    case 1: { std::string s = randomCommand(); return s.substr(0, ri(0, (int)s.size())); }
    case 2: { std::string s = "{\"id\":1,\"cmd\":\"ping\",\"pad\":\"" + std::string(ri(240, 400), 'x') + "\"}"; return s; }
    case 3: return std::string(ri(257, 600), '{');
    case 4: return pick(std::vector<std::string>{"", "{}", "[]", "null", "{\"cmd\":}", "{\"cmd\":\"ping\",}", "{\"cmd\":\"ping\"} x", "ets Jun  8 2016 00:22:57"});
    case 5: { std::string s = "{\"id\":2,\"cmd\":\"ping\"}"; s[ri(0, (int)s.size() - 1)] = (char)ri(0, 255); return s; }
    case 6: { std::string s = "{\"id\":3,\"cmd\":\"status\",\"n\":" + std::string(ri(1, 3), '[') + "1" + std::string(ri(0, 3), ']') + "}"; return s; }
    case 7: { std::string s = "{\"cmd\":\"ping\",\"d\":"; for (int i = 0; i < 12; i++) s += "{\"a\":"; s += "1"; for (int i = 0; i < 12; i++) s += "}"; return s + "}"; }
    case 8: { std::string s = "{\"id\":\"" + std::string(ri(200, 254), 'y') + "\",\"cmd\":\"ping\"}"; return s.size() > 256 ? s.substr(0, 256) : s; }
    default: { std::string s = randomCommand(); s.insert(ri(0, (int)s.size()), 1, '\0'); return s; }
  }
}

// ------------------------------------------------------------------------------------------------ rig
void buildBase() {
  B.reset(new Base());
  S.c = B->c;
  Io io = simIo(); io.saveTun = fuzzSaveTun; B->io = io;
  B->saveAck = true;                       // like the sketch: the motor waits for the flash write (acked 20 ms later in tick())
  B->w.c.ampsPerVolt = (float)S.isAmpsPerVolt;
  B->restoreTun(tunHas ? &tunStore : nullptr);
  if (nSprings) { B->c.springs = (float)nSprings; B->applySprings(); }
  B->begin(S.t);
  B->restore(S.nvsHas ? &S.nvs : nullptr);
  fireAuth = creepAuth = false;
}
void powerCut() {
  flushAdvance(); logl("POWER CUT");
  S.wDir = 0; S.wDuty = 0;                 // the bridge loses power first
  S.out.clear(); outSeen = 0;
  buildBase();
  run(100);
}
void freshRig() {
  S = Sim(); S.rnd = seedNow; S.camOff = (seedNow * 37) % 60; if (nSprings) S.setSprings(nSprings);
  if (seedNow % 4) {                       // 3 of 4 seeds: a mechanism and a motor as they may really come out
    S.playDeg = rd(34.5, 37.5); S.lockDeg = rd(0, 1); S.backDeg = rd(0, 0.7); S.dogMax = rd(0, 18.7); S.landDeg = rd(22.5, 25.5);
    S.n0rpm *= rd(0.88, 1.12); S.stallNm *= rd(0.9, 1.15); S.stallA *= rd(0.9, 1.1); S.inertiaMs = rd(20, 55); S.noiseA = rd(0, 0.1);
    S.vbat0 = rd(11, 12.6); S.looseAfterShot = rd(0, 0.6);
  }
  tunHas = false; logRing.clear(); tags.clear(); outSeen = 0; haveToken = false; idCounter = 0; pendingAdvance = 0;
  buildBase();
  run(100);
}

// ------------------------------------------------------------------------------------------------ fault injection
void healAll() {
  S.swStuckClosed = 0; S.swStuckOpen = 0; S.swChatter = 0; S.extraLoadNm = 0; S.vbatOverride = -1; S.searBroken = false; S.camBroken = false;
  // (the tag stays: a belief a lying contact left behind, such as the seated latch, survives the repair)
  flushAdvance(); logl("inject: heal all");
}
// (the spool bookkeeping follows: 20 m of line in all, line out plus line on the spool; a seated dart = a full spool)
void dartSeated() { if (S.fired || S.cockPh < S.c.homeOpenDeg) { S.dartIn = true; S.slack = 0; S.lineOut = 0; S.loose = 0; S.onSpool = S.c.lineTotalM; S.anchorTautAt = -1; S.snagAt = -1; } }
void dartOut(double m) { if (S.dartIn && !(S.fired || S.cockPh < S.c.homeOpenDeg)) return; S.dartIn = false; S.lineOut = m; S.loose = 0; S.onSpool = S.c.lineTotalM - m; S.slack = 0; S.anchorTautAt = -1; S.snagAt = -1; }
void injectFault() {
  int k = ri(0, 12); std::string d;
  switch (k) {
    case 0: { int b = ri(0, 2); S.swStuckClosed ^= (1 << b); S.swStuckOpen &= ~S.swStuckClosed; d = "swStuckClosed=" + std::to_string(S.swStuckClosed); tags.insert("stuck_contact"); break; }
    case 1: { int b = ri(0, 2); S.swStuckOpen ^= (1 << b); S.swStuckClosed &= ~S.swStuckOpen; d = "swStuckOpen=" + std::to_string(S.swStuckOpen); tags.insert("stuck_contact"); break; }
    case 2: { int b = ri(0, 2); S.swChatter ^= (1 << b); d = "swChatter=" + std::to_string(S.swChatter); if (b < 2) tags.insert("stuck_contact"); break; }
    case 3: S.extraLoadNm = pick(std::vector<double>{0, 0, 2, 5, 10, 30}); d = "extraLoadNm=" + fmtShort(S.extraLoadNm); break;
    case 4: S.vbatOverride = pick(std::vector<double>{-1, -1, 12.0, 9.5, 8.0, 5.0, 0.3}); d = "vbatOverride=" + fmtShort(S.vbatOverride); break;
    case 5: S.camBroken = !S.camBroken; d = std::string("camBroken=") + (S.camBroken ? "1" : "0"); if (S.camBroken) tags.insert("cam_broken"); break;
    case 6: S.searBroken = pr(0.5); d = std::string("searBroken=") + (S.searBroken ? "1" : "0"); break;
    case 7: dartSeated(); d = "dart seated (if the carriage is home)"; break;
    case 8: dartOut(rd(0.3, 15)); d = "dart out " + fmtShort(S.lineOut); break;
    case 9: if (!S.dartIn) { S.anchorTautAt = S.lineOut - rd(0, 1); S.anchorK = rd(20, getenv("KMAX") ? atof(getenv("KMAX")) : 600); d = "anchored, taut at " + fmtShort(S.anchorTautAt); } break;
    case 10: if (!S.dartIn) { S.snagAt = S.lineOut - rd(0, 2); S.anchorK = rd(50, 500); d = "snag at " + fmtShort(S.snagAt); } break;
    case 11: S.anchorTautAt = -1; S.snagAt = -1; d = "released"; break;
    default: S.reboundMs = pick(std::vector<uint32_t>{0, 0, 150, 400}); d = "reboundMs=" + std::to_string(S.reboundMs); break;
  }
  flushAdvance(); logl("inject: " + d);
}

// ------------------------------------------------------------------------------------------------ missions
std::string idn() { return std::to_string(++idCounter); }
void missionShot() {
  flushAdvance(); logl("-- mission shot");
  if (B->state == S_FAULT) cmd("{\"id\":" + idn() + ",\"cmd\":\"clear\"}");
  if (!resting()) { cmd("{\"id\":" + idn() + ",\"cmd\":\"stop\"}"); run(250); }
  if (pr(0.85)) { dartSeated(); flushAdvance(); logl("inject: dart seated"); run(50); }
  cmd("{\"id\":" + idn() + ",\"cmd\":\"cock\"}");
  if (pr(0.15)) { run(ri(5, 60000)); cmd("{\"id\":" + idn() + ",\"cmd\":\"" + (pr(0.5) ? "stop" : "estop") + "\"}"); }
  waitRest(130000);
  cmd("{\"id\":" + idn() + ",\"cmd\":\"arm\"}");
  bool armed = replyOk();
  if (pr(0.1)) run(ri(0, 4000));                  // maybe let it expire
  std::string tok = armed ? std::to_string(lastToken) : std::to_string(ri(100000, 999999));
  if (pr(0.05)) tok = std::to_string(lastToken + 1);
  cmd("{\"id\":" + idn() + ",\"cmd\":\"fire\",\"token\":" + tok + "}");
  if (pr(0.15)) { run(ri(5, 12000)); cmd("{\"id\":" + idn() + ",\"cmd\":\"" + (pr(0.5) ? "stop" : "estop") + "\"}"); }
  waitRest(100000);
  if (pr(0.7)) cmd("{\"id\":" + idn() + ",\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + fmtShort(S.dartIn ? rd(0, 10) : S.lineOut + rd(-0.3, 0.3)) + "}");
}
void missionReel() {
  flushAdvance(); logl("-- mission reel");
  if (B->state == S_FAULT) cmd("{\"id\":" + idn() + ",\"cmd\":\"clear\"}");
  if (!resting()) { cmd("{\"id\":" + idn() + ",\"cmd\":\"stop\"}"); run(250); }
  if (S.dartIn && (S.fired || S.cockPh < S.c.homeOpenDeg) && pr(0.7)) { dartOut(rd(1, 12)); flushAdvance(); logl("inject: dart out (landed)"); run(50); }
  if (!S.dartIn && pr(0.7)) cmd("{\"id\":" + idn() + ",\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + fmtShort(fmax(0, S.lineOut + rd(-0.3, 0.3))) + "}");
  if (!S.dartIn && pr(0.6)) { S.anchorTautAt = S.lineOut - rd(0.05, 1); S.anchorK = rd(20, getenv("KMAX") ? atof(getenv("KMAX")) : 600); flushAdvance(); logl("inject: anchored"); }
  if (pr(0.5)) {                                            // the gentle wind-in, kept alive like the mission does
    cmd("{\"id\":" + idn() + ",\"cmd\":\"creep\",\"slack_m\":" + fmtShort(rd(0, 0.8)) + "}");
    int n = ri(0, 60); for (int i = 0; i < n && B->state == S_CREEP; i++) { run(400); cmd("{\"id\":" + idn() + ",\"cmd\":\"creep\"}"); }
    if (pr(0.5)) run(2000);
    cmd("{\"id\":" + idn() + ",\"cmd\":\"stop\"}");
  }
  if (pr(0.7)) { cmd("{\"id\":" + idn() + ",\"cmd\":\"tow\",\"max_n\":" + fmtShort(rd(5, 50)) + "}"); run(ri(500, 20000)); }
  if (B->state == S_HOLD && pr(0.5)) cmd("{\"id\":" + idn() + ",\"cmd\":\"tow\",\"max_n\":" + fmtShort(rd(5, 50)) + "}");
  cmd("{\"id\":" + idn() + ",\"cmd\":\"stop\"}");
  if (pr(0.8)) { S.anchorTautAt = -1; flushAdvance(); logl("inject: released"); }
  if (pr(0.3)) { cmd("{\"id\":" + idn() + ",\"cmd\":\"reel\",\"duty\":" + fmtShort(rd(0.2, 1)) + "}"); run(ri(500, 15000)); cmd("{\"id\":" + idn() + ",\"cmd\":\"stop\"}"); }
  cmd("{\"id\":" + idn() + ",\"cmd\":\"retrieve\"}"); waitRest(200000);
}
void missionJog() {
  flushAdvance(); logl("-- mission jog");
  if (B->state == S_FAULT) cmd("{\"id\":" + idn() + ",\"cmd\":\"clear\"}");
  int d = pr(0.5) ? 1 : -1; int n = ri(1, 40); int per = ri(50, 400);
  std::string j = "{\"id\":" + idn() + ",\"cmd\":\"jog\",\"dir\":" + std::to_string(d) + ",\"ms\":" + std::to_string(per + 200) + "}";
  int injAt = pr(0.6) ? ri(0, n) : -1;
  for (int i = 0; i < n; i++) { cmd(j); if (i == injAt) injectFault(); run(per); }
  waitRest(3000);
}
// ------------------------------------------------------------------------------------------------ one seed
void runSeed(uint32_t seed, int steps) {
  seedNow = seed; rng.seed(seed * 0x9E3779B97F4A7C15ull + 1);
  freshRig();
  midRate = getenv("MID") ? atof(getenv("MID")) : 0; double jogRate = getenv("JOG") ? atof(getenv("JOG")) : 0;
  double faultRate = pick(std::vector<double>{0.0, 0.02, 0.05, 0.12});
  for (stepNow = 0; stepNow < steps; stepNow++) {
    double x = rd(0, 1);
    if ((x -= 0.30) < 0) cmd(randomCommand());
    else if ((x -= 0.06) < 0) cmd(garbage());
    else if ((x -= 0.36) < 0) {
      int m = ri(0, 19); uint32_t ms = m < 10 ? ri(1, 10) * 5 : m < 17 ? ri(10, 100) * 5 : m < 19 ? ri(100, 600) * 5 : ri(600, 3000) * 5;
      pendingAdvance += ms; run(ms);
    }
    else if ((x -= faultRate) < 0) injectFault();
    else if ((x -= 0.03) < 0) healAll();
    else if ((x -= 0.015) < 0) powerCut();
    else if ((x -= 0.05) < 0) missionShot();
    else if ((x -= 0.03) < 0) missionReel();
    else if ((x -= 0.02) < 0) waitRest(130000);
    else if ((x -= jogRate) < 0) missionJog();
    else { pendingAdvance += 5; run(5); }
    if (S.out.size() > 64) { S.out.clear(); outSeen = 0; }
  }
}

}  // namespace

int main(int argc, char** argv) {
  int seeds = argc > 1 ? atoi(argv[1]) : 300;
  uint32_t first = argc > 2 ? (uint32_t)strtoul(argv[2], nullptr, 10) : 1;
  int steps = getenv("FUZZ_STEPS") ? atoi(getenv("FUZZ_STEPS")) : 300;
  verbose = getenv("FUZZ_LOG") != nullptr;
  trace = getenv("FUZZ_TRACE") != nullptr;      // with FUZZ_LOG: firmware against sim truth every 50 ms while a motor runs
  long shotsTotal = 0, firedSeeds = 0; uint64_t simMs = 0;
  for (int i = 0; i < seeds; i++) {
    runSeed(first + i, steps);
    shotsTotal += S.shots; if (S.shots) firedSeeds++; simMs += S.t;
  }
  printf("\nfuzz: %d seeds (%u..%u), %d steps each, %.1f h simulated, %ld shots in %ld seeds\n", seeds, (unsigned)first,
         (unsigned)(first + seeds - 1), steps, simMs / 3.6e6, shotsTotal, firedSeeds);
  if (viol.empty()) { printf("fuzz: no invariant violated\n"); return 0; }
  int clean = 0;
  for (auto& v : viol) {
    bool hz = v.first.find("[hazard]") != std::string::npos; if (!hz) clean++;
    printf("fuzz: %s %-26s x%d seeds:", hz ? "hazard   " : "VIOLATION", v.first.c_str(), v.second.count);
    for (auto s : v.second.seeds) printf(" %u", (unsigned)s);
    printf("\n");
  }
  // [hazard]: a contact was lying (stuck or chattering), an interlock was switched off, or the operator declared the dart
  // seated or the launcher at rest by hand. The base has three contacts and no cross-checks for SW_SEATED: these are reported,
  // not failed (BENCH_TEST checks every contact before the springs go on)
  if (!clean) printf("fuzz: no invariant violated by the firmware itself (hazard cases above are listed for information)\n");
  return clean ? 1 : 0;
}
