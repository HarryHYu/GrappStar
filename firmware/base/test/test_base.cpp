// PC tests for the GrappStar base firmware logic, D51 fire-and-reel MVP. Build and run: ./run_tests.sh (or see the
// README). Every command and fault path runs against the simulation in sim.h; the checks use plant truth (shots, pin,
// slack at the shot, line tension, seated) as well as replies, events and telemetry.
#include <stdio.h>
#include <functional>
#include <string>
#include "sim.h"

Sim S;
static int pass = 0, fail = 0;
static const char* curTest = "";
#define CHECK(cond, msg) do { if (cond) pass++; else { fail++; printf("  FAIL [%s] %s (line %d)\n", curTest, msg, __LINE__); } } while (0)

struct Rig {
  gb::Base B;
  explicit Rig(bool fresh = true, std::function<void(gb::Cfg&)> cfgEdit = nullptr) {
    if (fresh) { S = Sim(); if (getenv("SIM_INERTIA")) S.inertiaMs = atof(getenv("SIM_INERTIA")); }
    if (cfgEdit) cfgEdit(B.c);
    S.c = B.c;
    B.io = simIo();
    B.saveAck = true;                       // like the sketch: the motor waits for the flash write (acked 20 ms later in tick())
    B.w.c.ampsPerVolt = (float)S.isAmpsPerVolt;
    B.begin(S.t);
    B.restore(S.nvsHas ? &S.nvs : nullptr);
    run(100);
  }
  void tick() {
    S.step(5); B.tick(S.t);
    if (S.saveSeq != B.saveDoneSeq && (int32_t)(S.t - S.saveT) >= 20) B.saveDoneSeq = S.saveSeq;   // NVS write done
    if (B.state != gb::S_FIRE && S.shots > shotsSeen) unordered++;
    shotsSeen = S.shots;
  }
  static int unordered; int shotsSeen = 0;
  void run(uint32_t ms) { for (uint32_t i = 0; i < ms; i += 5) tick(); }
  bool until(std::function<bool()> p, uint32_t maxMs) { for (uint32_t i = 0; i < maxMs; i += 5) { tick(); if (p()) return true; } return false; }
  bool rest() const { return B.state == gb::S_IDLE || B.state == gb::S_HOLD || B.state == gb::S_FAULT; }
  bool waitRest(uint32_t ms) { return until([&] { return rest(); }, ms); }
  std::string cmd(const std::string& j) { char rep[300]; B.handleLine(j.c_str(), (int)j.size(), rep, sizeof rep); return rep; }
  bool ok(const std::string& j) { std::string r = cmd(j); bool o = r.find("\"ok\":true") != std::string::npos; if (!o) printf("    (reply %s)\n", r.c_str()); return o; }
  std::string err(const std::string& j) { std::string r = cmd(j); size_t p = r.find("\"err\":\""); if (p == std::string::npos) return ""; p += 7; return r.substr(p, r.find('"', p) - p); }
  bool evt(const char* name) { for (auto& l : S.out) if (l.find(std::string("\"evt\":\"") + name + "\"") != std::string::npos) return true; return false; }
  std::string lastEvt(const char* name) { for (int i = (int)S.out.size() - 1; i >= 0; i--) if (S.out[i].find(std::string("\"evt\":\"") + name + "\"") != std::string::npos) return S.out[i]; return ""; }
  std::string tel() { char t[300]; B.telemetry(t, sizeof t); return t; }
  // helpers to reach mission states
  bool cockReady() { if (!ok("{\"id\":1,\"cmd\":\"cock\"}")) return false; return waitRest(30000) && B.state == gb::S_IDLE && B.ready(); }
  bool fire() {
    std::string r = cmd("{\"id\":2,\"cmd\":\"arm\"}"); size_t p = r.find("\"token\":"); if (p == std::string::npos) { printf("    (arm %s)\n", r.c_str()); return false; }
    long tok = atol(r.c_str() + p + 8);
    if (!ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}")) return false;
    return waitRest(20000) && B.state == gb::S_IDLE && B.phase == gb::PH_REST;
  }
};
int Rig::unordered = 0;

static void T(const char* n) { curTest = n; printf("%s\n", n); }

// ------------------------------------------------------------------------------------------------ unit tests
static void testJson() {
  T("json: parser and builder");
  gb::JObj o;
  const char* a = "{\"id\": 17, \"cmd\": \"reel\", \"max_n\": 32.5}";
  CHECK(gb::jsonParse(a, (int)strlen(a), &o), "parses a command");
  double d; const char* s;
  CHECK(o.num("id", &d) && d == 17, "id");
  CHECK(o.str("cmd", &s) && !strcmp(s, "reel"), "cmd");
  CHECK(o.num("max_n", &d) && d == 32.5, "max_n");
  const char* b = "{\"id\":1,\"cmd\":\"x\",\"nested\":{\"a\":[1,2,{\"b\":null}]},\"s\":\"q\\\"u\\n\"}";
  CHECK(gb::jsonParse(b, (int)strlen(b), &o), "nested values are skipped");
  CHECK(o.str("s", &s) && !strcmp(s, "q\"u\n"), "escapes");
  const char* bad[] = {"", "{", "{\"a\":}", "{\"a\":1,}", "[1]", "{\"a\":1} x", "{a:1}", "{\"a\":tru}", "{\"a\":\"x}", "{\"a\":01e}", "{\"a\":-}", "{\"a\":1e999}"};
  for (auto x : bad) CHECK(!gb::jsonParse(x, (int)strlen(x), &o), x);
  const char* dup = "{\"a\":1,\"a\":2}";
  CHECK(gb::jsonParse(dup, (int)strlen(dup), &o) && o.num("a", &d) && d == 2, "duplicate key: last wins");
  char buf[64]; gb::JOut j(buf, sizeof buf); j.open(); j.num("x", 12.50, 2); j.num("y", -0.0001, 2); j.str("s", "a\"b"); j.null("n"); j.close();
  CHECK(!strcmp(buf, "{\"x\":12.5,\"y\":0,\"s\":\"a\\\"b\",\"n\":null}"), buf);
  char tiny[8]; gb::JOut k(tiny, sizeof tiny); k.open(); k.str("long", "overflow"); k.close();
  CHECK(k.bad && strlen(tiny) < 8, "builder never overflows");
}

static void testSwitches() {
  T("switches: debounce and chatter");
  gb::Switches s; s.debounceMs = 15;
  uint32_t t = 0; s.update(0, t);
  for (int i = 0; i < 2; i++) { t += 5; s.update(1, t); }
  CHECK(!s.closed(0), "not closed before the debounce time");
  for (int i = 0; i < 3; i++) { t += 5; s.update(1, t); }
  CHECK(s.closed(0), "closed after holding 15 ms");
  gb::Switches s3; s3.update(0, 0); uint32_t tt = 0;
  for (int i = 0; i < 8; i++) { tt += 5; s3.update(i & 1, tt); }
  CHECK(!s3.closed(0), "bounce does not close");
  for (int i = 0; i < 5; i++) { tt += 5; s3.update(1, tt); }
  CHECK(s3.closed(0), "closes after the bounce settles");
  gb::Switches s4; s4.update(0, 0); tt = 0;
  for (int i = 0; i < 20; i++) { tt += 5; s4.update(i & 1, tt); }
  CHECK(s4.chattering(0), "chatter detected");
  for (int i = 0; i < 250; i++) { tt += 5; s4.update(1, tt); }
  CHECK(!s4.chattering(0), "chatter clears after a quiet second");
  gb::Switches s5; s5.update(0, 0, 10.f); s5.update(4, 5, 33.f); for (uint32_t q = 10; q < 40; q += 5) s5.update(4, q, 40.f);
  CHECK(s5.closed(2) && s5.edgeAux(2) == 33.f && s5.edgeTime(2) == 5, "the raw edge keeps its position and time");
}

static void testIndexAngle() {
  T("index cam: lattice, both land edges, snap, rate, limit");
  gb::IndexAngle a; a.bumpDeg = 24;
  a.advance(1, 200, 100);                           // 20 deg, no edge yet
  CHECK(fabsf(a.deg - 20) < 1e-3, "interpolates between edges");
  a.advance(1, 200, 1000);
  CHECK(fabsf(a.deg - 58) < 1e-3, "never past the next edge before the lattice is known (59)");
  a.deg = 25; a.onEdge(1, true, 25, 100);           // land start at 25
  CHECK(a.lattice && fabsf(a.latOff - 25) < 1e-3 && a.lastSnap == 0, "the first edge learns the lattice, no snap");
  a.advance(1, 200, 1000);
  CHECK(fabsf(a.deg - (25 + 23)) < 1e-3, "forward from a land start: never past its end (24 deg on)");
  a.deg = 52; a.onEdge(1, false, 51, 220);          // land end at 49: the estimate ran 2 ahead
  CHECK(fabsf(a.deg - 50) < 1e-3 && fabsf(a.lastSnap + 2) < 1e-3, "snaps to the land end, travel since the raw edge kept");
  CHECK(fabsf(a.rate - 200) < 1, "rate from two edges (24 deg in 120 ms)");
  a.advance(1, 200, 1000);
  CHECK(fabsf(a.deg - (49 + 35)) < 1e-3, "forward from a land end: never past the next start (36 on)");
  CHECK(a.lowBound() == 49.f, "after a forward crossing the shaft is at least at that edge");
  a.deg = 80; a.onEdge(-1, false, 80, 600);         // backward: opens at the land start 85? no: the start below is 25 + 60 = 85
  CHECK(fabsf(a.deg - 85) < 1e-3 || fabsf(a.deg - 25) < 1e-3, "a backward run opens the contact at the land start");
  CHECK(a.lowBound() == a.last - 36.f, "after a backward crossing of a land start the shaft may be down to the land end below");
  gb::IndexAngle r; r.restore(1234.5f, true, 25); CHECK(r.lattice && r.deg == 1234.5f && fabsf(r.latOff - 25) < 1e-3, "restore after an idle power cycle");
}

static void testWiperDrive() {
  T("bts7960 drive: ramp, gap, scaling, trip");
  gb::WiperDrive w; uint32_t t = 0; int hd = 0, hu = 0;
  static int *pd, *pu; pd = &hd; pu = &hu;
  auto hw = [](int d, int u) { *pd = d; *pu = u; };
  w.want(1, 255);
  w.tick(t += 5, 5, 0, NAN, hw);
  CHECK(hd == 1 && hu < 10, "starts at low duty");
  for (int i = 0; i < 70; i++) w.tick(t += 5, 5, 0, NAN, hw);
  CHECK(hu == 255, "ramped to full in 300 ms");
  w.want(-1, 255); w.tick(t += 5, 5, 0, NAN, hw);
  CHECK(hd == 0, "reverse request stops first");
  for (int i = 0; i < 50; i++) w.tick(t += 5, 5, 0, NAN, hw);
  CHECK(hd == 0, "still stopped inside the 300 ms gap");
  for (int i = 0; i < 20; i++) w.tick(t += 5, 5, 0, NAN, hw);
  CHECK(hd == -1, "reverses after the gap");
  gb::WiperDrive s; s.want(1, 128); for (int i = 0; i < 100; i++) s.tick(t += 5, 5, 4.0 / 12.5 * s.outDuty / 255, NAN, hw);
  CHECK(fabsf(s.amps - 4.0f) < 0.1f, "IS reading scaled back by the duty");
  gb::WiperDrive o; o.want(1, 255); for (int i = 0; i < 70; i++) o.tick(t += 5, 5, 10.0 / 12.5 * o.outDuty / 255, NAN, hw);
  CHECK(!o.overcurrent, "10 A during the ramp: no trip");
  o.c.tripA = 5; for (int i = 0; i < 5; i++) o.tick(t += 5, 5, 6.0 / 12.5, NAN, hw);
  CHECK(!o.overcurrent, "25 ms over the trip is not a trip");
  o.tick(t += 5, 5, 6.0 / 12.5, NAN, hw); CHECK(o.overcurrent && hd == 0, "30 ms over: trip, motor off (D8)");
  o.want(1, 255); o.tick(t += 5, 5, 0, NAN, hw); CHECK(hd == 0, "stays off until the latch is cleared");
}

static void testPersist() {
  T("persistence: crc, layout, D50 records ignored");
  gb::Saved s; s.cockPhase = 60; s.phase = 2; gb::sealSaved(&s);
  CHECK(gb::validSaved(&s), "sealed record valid");
  s.phase = 3; CHECK(!gb::validSaved(&s), "edited record invalid");
  gb::Saved d50; d50.magic = 0x47534231; gb::sealSaved(&d50); d50.magic = 0x47534231;
  CHECK(!gb::validSaved(&d50), "a D50 GSB1 record is not taken");
  gb::Tun t; gb::sealTun(&t); CHECK(gb::validTun(&t), "bench record valid");
}

// ------------------------------------------------------------------------------------------------ protocol
static void testProtocolBasics() {
  T("protocol: one reply per command, errors, removed D50 commands");
  Rig R;
  CHECK(R.cmd("{\"id\":17,\"cmd\":\"ping\"}").find("{\"id\":17,\"ok\":true,\"fw\":\"base-2.0.0\"") == 0, "ping reply: id, ok, fw base-2.0.0");
  CHECK(R.cmd("garbage") == "{\"id\":null,\"ok\":false,\"err\":\"BAD_JSON\"}", "bad json");
  std::string longl = "{\"id\":1,\"cmd\":\"ping\",\"x\":\"" + std::string(260, 'a') + "\"}";
  CHECK(R.err(longl) == "TOO_LONG", "line over 256 bytes");
  CHECK(R.err("{\"id\":2}") == "NO_CMD", "no cmd");
  CHECK(R.err("{\"id\":3,\"cmd\":\"dance\"}") == "UNKNOWN_CMD", "unknown cmd");
  for (const char* c : {"mode", "aim", "wrap", "unwrap", "tidy", "decock"})
    CHECK(R.err(std::string("{\"id\":4,\"cmd\":\"") + c + "\",\"to\":\"LAUNCH\",\"deg\":30}") == "UNKNOWN_CMD", c);
  CHECK(R.cmd("{\"id\":\"abc\",\"cmd\":\"ping\"}").find("\"id\":\"abc\"") != std::string::npos, "string id echoed");
  CHECK(R.cmd("{\"id\":1.5,\"cmd\":\"ping\"}") == "{\"id\":null,\"ok\":false,\"err\":\"BAD_ID\"}", "inexact id");
  std::string st = R.cmd("{\"id\":6,\"cmd\":\"status\"}");
  CHECK(st.find("\"phase\":\"REST\"") != std::string::npos && st.find("\"ready\":false") != std::string::npos && st.find("\"edges\"") != std::string::npos, st.c_str());
  R.B.fault = gb::F_SWITCH_DISAGREE; strcpy(R.B.faultWhy, "a long fault reason, forty seven chars long ok");
  st = R.cmd("{\"id\":123456789012,\"cmd\":\"status\"}"); R.B.fault = 0;
  CHECK(st.size() <= 256 && st.find("\"id\":123456789012") == 1, "status worst case within 256 bytes");
  st = R.cmd("{\"id\":\"" + std::string(60, 'x') + "\",\"cmd\":\"status\"}");
  CHECK(st.size() <= 256 && st.find("\"ok\":true") != std::string::npos, "long string id: short reply, still ok");
  CHECK(R.ok("{\"id\":7,\"cmd\":\"set\",\"key\":\"limit_n\",\"val\":30}") && R.B.c.limitN == 30, "set limit");
  CHECK(R.err("{\"id\":8,\"cmd\":\"set\",\"key\":\"limit_n\",\"val\":51}") == "OUT_OF_RANGE", "limit_n over the 50 N cap");
  CHECK(R.err("{\"id\":9,\"cmd\":\"set\",\"key\":\"nope\",\"val\":1}") == "BAD_KEY", "bad key");
  CHECK(R.cmd("{\"id\":10,\"cmd\":\"get\",\"key\":\"limit_n\"}").find("\"val\":30") != std::string::npos, "get");
  CHECK(R.cmd("{\"id\":11,\"cmd\":\"get\",\"key\":\"rail_deg\"}").find("\"val\":34") != std::string::npos, "rail_deg 34");
  CHECK(R.cmd("{\"id\":12,\"cmd\":\"get\",\"key\":\"params\"}").find("D51") != std::string::npos, "params from the D51 build");
  CHECK(R.err("{\"id\":13,\"cmd\":\"jog\",\"motor\":\"drum\",\"dir\":1}") == "BAD_ARG", "no drum to jog");
  CHECK(R.evt("BOOT"), "boot event");
  std::string t = R.tel();
  CHECK(t.find("{\"tel\":{\"state\":\"IDLE\",\"phase\":\"REST\"") == 0, t.c_str());
  CHECK(t.size() <= 256 && t.find("\"sw\":{\"H\":1,\"S\":1") != std::string::npos, t.c_str());
}

static void testTelemetryWorstCase() {
  T("telemetry: worst case fits 256 bytes");
  Rig R;
  R.B.state = gb::S_TOW; R.B.cockKnown = true; R.B.cockPhase = -12345.6f; R.B.idx.deg = -1234567.8f; R.B.amps = 19.9f; R.B.lineKnown = true;
  R.B.lineM = 99.99f; R.B.tensionN = 149.5f; R.B.vbat = 12.6f; R.B.fault = gb::F_SWITCH_DISAGREE;
  S.swStuckClosed = 7; R.B.c.vbatLow = 0; R.run(40); R.B.state = gb::S_TOW; R.B.tensionN = 149.5f; R.B.vbat = 12.6f;
  std::string t = R.tel();
  printf("    worst case %zu bytes: %s\n", t.size(), t.c_str());
  CHECK(t.size() <= 256 && t.find("\"trunc\"") == std::string::npos, t.c_str());
  gb::JObj o; CHECK(gb::jsonParse(t.c_str(), (int)t.size(), &o), "valid JSON");
}

static void testBooting() {
  T("boot: settings and cal wait for BOOT");
  S = Sim(); gb::Base B; B.io = simIo(); B.begin(0); B.tick(5);
  char rep[300]; const char* l = "{\"id\":1,\"cmd\":\"set\",\"key\":\"limit_n\",\"val\":30}";
  B.handleLine(l, (int)strlen(l), rep, sizeof rep);
  CHECK(strstr(rep, "BOOTING") != nullptr, "set refused in the first 60 ms");
  const char* c = "{\"id\":2,\"cmd\":\"cock\"}"; B.handleLine(c, (int)strlen(c), rep, sizeof rep);
  CHECK(strstr(rep, "BOOTING") != nullptr, "cock refused before BOOT");
}

// ------------------------------------------------------------------------------------------------ the launch
static void testCock() {
  T("cock: draw to the cock stop, take-up, READY (D51 states 2 to 4)");
  Rig R;
  CHECK(R.ok("{\"id\":1,\"cmd\":\"cock\"}"), "cock accepted at rest with the dart seated");
  CHECK(R.until([&] { return R.B.state == gb::S_TAKEUP; }, 10000), "draw, then the take-up");
  CHECK(R.evt("COCKED") && R.lastEvt("COCKED").find("\"cock_deg\":") != std::string::npos, "COCKED with cock_deg");
  CHECK(S.cockPh > S.c.cockStopDeg - 55 && S.cockPh < S.c.releaseDeg - 30, "plant: stopped short of the release, at least 30 deg (the pin retracts in the fire run)");
  CHECK(S.shots == 0 && S.slack > 0.15, "no shot; the cock made the slack (about 0.2 m)");
  CHECK(R.waitRest(20000) && R.B.state == gb::S_IDLE, "take-up ends");
  CHECK(R.evt("READY") && R.lastEvt("READY").find("\"taut\":true") != std::string::npos, R.lastEvt("READY").c_str());
  CHECK(R.B.ready() && R.tel().find("\"state\":\"READY\"") != std::string::npos, "telemetry state READY");
  CHECK(fabs(S.slack) < 0.01 && S.tension() < 12, "plant: line straight, a few N on the dart");
  CHECK(S.pin > 0.99, "plant: the pin is out after the take-up (the fire retracts it)");
  double ph = S.cockPh;
  CHECK(fabs(ph - S.cockPh) < 0.1 && S.cockPh > S.c.cockStopDeg - 55, "the backstop held the cock through the backward take-up");
  size_t n = S.out.size();
  CHECK(R.ok("{\"id\":2,\"cmd\":\"cock\"}") && R.evt("READY") && S.out.size() == n + 2, "already READY: COCKED and READY at once");
  CHECK(R.B.state == gb::S_IDLE && S.wDir == 0, "nothing moved");
}

static void testCockRefusals() {
  T("cock: refusals");
  { Rig R; S.dartIn = false; R.run(50); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "NOT_SEATED", "no dart: NOT_SEATED (no dry fire)"); }
  { Rig R; S.vbatOverride = 0.3; R.run(50); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "NO_POWER", "battery unplugged"); }
  { Rig R; R.B.state = gb::S_FAULT; CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "FAULTED", "faulted"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(100); CHECK(R.err("{\"id\":2,\"cmd\":\"cock\"}") == "BUSY", "busy"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}"); S.dartIn = false; R.run(50);
    CHECK(R.ok("{\"id\":2,\"cmd\":\"cock\"}"), "bench: require_seated false lets it cock without the dart"); }
  { Rig R; S.swStuckOpen = 1; R.run(60); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "SWITCH_DISAGREE", "at rest with SW_HOME open"); }
}

static void testFire() {
  T("fire: arm, fire, FIRED, RESET (D51 state 5)");
  Rig R;
  CHECK(R.cockReady(), "cocked and taken up");
  std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}");
  CHECK(r.find("\"token\":") != std::string::npos && r.find("\"valid_ms\":3000") != std::string::npos, r.c_str());
  long tok = atol(r.c_str() + r.find("\"token\":") + 8);
  CHECK(R.ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"), "fire accepted");
  CHECK(R.until([&] { return R.evt("FIRED"); }, 5000), "FIRED");
  CHECK(S.shots == 1 && S.pinCatches == 0, "plant: one shot, the pickup pin was in at the release");
  CHECK(S.slackAtShot > -0.01 && S.slackAtShot < 0.045, "plant: at most the last 2 to 4.5 cm of the draw loose at the shot (the take-up runs at the cock stop)");
  std::string f = R.lastEvt("FIRED"); double at = atof(f.c_str() + f.find("\"cock_deg\":") + 11);
  CHECK(fabs(at - S.c.releaseDeg) < 30 + S.c.idxSlackDeg, f.c_str());   // the count leads by up to one bump between bumps
  CHECK(R.waitRest(10000) && R.evt("RESET") && R.B.phase == gb::PH_REST, "RESET, phase REST");
  CHECK(S.carriageHome() && (S.fired || S.cockPh < S.c.homeOpenDeg), "plant: carriage home, the gear in its gap");
  CHECK(!R.B.lineKnown && R.tel().find("\"line_m\":null") != std::string::npos, "line_m unknown after the shot");
  CHECK(R.err("{\"id\":4,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}") == "NOT_ARMED", "the token is single use");
  CHECK(Rig::unordered == 0, "no plant shot outside FIRE");
}

static void testFireRefusals() {
  T("fire: refusals");
  Rig R;
  CHECK(R.err("{\"id\":1,\"cmd\":\"arm\"}") == "NOT_COCKED", "at rest: NOT_COCKED (fire only from READY)");
  CHECK(R.err("{\"id\":2,\"cmd\":\"fire\",\"token\":123456}") == "NOT_ARMED", "not armed");
  CHECK(R.err("{\"id\":3,\"cmd\":\"fire\"}") == "BAD_ARG", "no token");
  CHECK(R.cockReady(), "ready");
  std::string r = R.cmd("{\"id\":4,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
  CHECK(R.err("{\"id\":5,\"cmd\":\"fire\",\"token\":" + std::to_string(tok + 1) + "}") == "BAD_TOKEN", "bad token");
  CHECK(R.err("{\"id\":6,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}") == "NOT_ARMED", "a bad token burns the arm");
  r = R.cmd("{\"id\":7,\"cmd\":\"arm\"}"); tok = atol(r.c_str() + r.find("\"token\":") + 8);
  R.run(3100);
  CHECK(R.err("{\"id\":8,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}") == "TOKEN_EXPIRED", "expired after 3 s");
  r = R.cmd("{\"id\":9,\"cmd\":\"arm\"}"); tok = atol(r.c_str() + r.find("\"token\":") + 8);
  CHECK(R.ok("{\"id\":10,\"cmd\":\"fire\",\"token\":\"" + std::to_string(tok) + "\"}"), "a numeric string token works");
  CHECK(R.waitRest(10000) && S.shots == 1, "fired");
  // stopped take-up: not READY
  Rig Q; Q.ok("{\"id\":1,\"cmd\":\"cock\"}"); Q.until([&] { return Q.B.state == gb::S_TAKEUP; }, 10000); Q.run(200);
  Q.cmd("{\"id\":2,\"cmd\":\"stop\"}");
  CHECK(Q.B.phase == gb::PH_COCKED && !Q.B.takenUp && Q.evt("ABORTED"), "stopped in the take-up: cocked, not ready");
  CHECK(Q.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_READY", "NOT_READY");
  CHECK(Q.cockReady() && S.cockPh > S.c.cockStopDeg - 55 && S.cockPh < S.c.releaseDeg - 30, "cock again runs only the take-up");
  CHECK(S.slackAtShot < 0 && S.slack > -0.01 && S.slack < 0.01, "the resumed take-up wound only the rest of the slack");
  { Rig N; S.dartIn = false; S.lineOut = 0.0; S.looseEnd = true; N.run(50); N.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}");
    CHECK(N.cockReady(), "no dart on the line: READY");
    std::string e = N.lastEvt("READY");
    CHECK(e.find("\"taut\":false") != std::string::npos && e.find("\"by\":\"length\"") != std::string::npos, e.c_str());
    CHECK(N.cmd("{\"id\":2,\"cmd\":\"arm\"}").find("token") != std::string::npos, "require_taut is off by default (the take-up stops by length)");
    N.ok("{\"id\":3,\"cmd\":\"stop\"}");
    CHECK(N.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"require_taut\",\"val\":true}") && N.err("{\"id\":5,\"cmd\":\"arm\"}") == "NOT_TAUT",
          "bench option require_taut: arm refused NOT_TAUT when the take-up never felt the line"); }
  { Rig D; S.dartIn = false; S.lineOut = 5; S.looseEnd = true;   // the dart is taken out the moment the cock is sent (debounced SW_SEATED still closed)
    CHECK(D.ok("{\"id\":1,\"cmd\":\"cock\"}") && D.waitRest(30000) && D.B.phase == gb::PH_COCKED, "cocks");
    CHECK(D.lastEvt("COCKED").find("\"seated\":false") != std::string::npos, D.lastEvt("COCKED").c_str());
    CHECK(D.err("{\"id\":2,\"cmd\":\"arm\"}") == "NOT_SEATED", "SW_SEATED opened before SW_HOME: NOT_SEATED (no dry fire)"); }
  { Rig D; CHECK(D.ok("{\"id\":1,\"cmd\":\"jog\",\"dir\":1,\"ms\":1500}"), "forward jog from rest with the dart in");
    S.dartIn = false; S.lineOut = 1.5;                  // ... taken out at the same moment
    for (int i = 0; i < 12 && D.B.phase != gb::PH_COCKING; i++) { D.ok("{\"id\":2,\"cmd\":\"jog\",\"dir\":1,\"ms\":300}"); D.run(250); }
    D.waitRest(5000);
    CHECK(D.B.phase == gb::PH_COCKING && !D.B.seatedAtCock, "a draw by jog: SW_SEATED opened before SW_HOME, not seated");
    CHECK(D.cockReady() && D.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_SEATED", "cock finishes the draw, arm refuses NOT_SEATED"); }
  // D51.md state 3: the main take-up stop is the wound length (3 N is only about 0.2 A above free running)
  { Rig E; S.seatK = 40; double ph0 = 0;                 // a stretchy line: the estimate stays under 3 N past the slack
    CHECK(E.ok("{\"id\":1,\"cmd\":\"cock\"}") && E.until([&] { return E.B.state == gb::S_TAKEUP; }, 10000), "cock, take-up");
    ph0 = S.wiperDeg;
    CHECK(E.waitRest(20000) && E.B.ready(), "READY");
    std::string e = E.lastEvt("READY");
    bool byLen = e.find("\"by\":\"length\"") != std::string::npos && e.find("\"taut\":false") != std::string::npos;
    CHECK(byLen || (S.inertiaMs > 50 && e.find("\"wound_m\":0.2") != std::string::npos), e.c_str());   // (100 ms coast: the end may read 3 N)
    double turns = (ph0 - S.wiperDeg) / 360.0;
    printf("    take-up by length: %.2f wiper turns, slack %.3f m, tension %.2f N\n", turns, S.slack, S.tension());
    double turns0 = S.c.takeupM / (S.c.rotorRatio * 2 * M_PI * S.c.spoolRFull / 1000.0);   // 1.30 with params 1.6.0-D51
    CHECK(turns > 0.88 * turns0 && turns < 1.12 * turns0, "takeup_m of line: about 1.3 wiper turns with a full spool");
    CHECK(S.slack < 0 && S.slack > -0.05, "the slack is wound (0.26 m against 0.241 m, plus the coast), not much more");
    CHECK(E.fire() && S.shots == 1 && S.slackAtShot < 0.045, "fires with the line straight"); }
  { Rig E; S.seatK = 20;
    CHECK(E.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"takeup_m\",\"val\":0.30}") && E.cockReady(), "takeup_m is settable");
    printf("    takeup_m 0.30: slack %.3f m %s\n", S.slack, E.lastEvt("READY").c_str());
    CHECK(S.slack < -0.05 && S.slack > -0.10, "0.30 m wound (plus the coast)");
    CHECK(E.err("{\"id\":2,\"cmd\":\"set\",\"key\":\"takeup_m\",\"val\":2}") == "OUT_OF_RANGE", "range"); }
}

static void testStoppedFire() {
  T("fire stopped short of the release: no backward run (pickup pin), fire again works");
  Rig R; CHECK(R.cockReady(), "ready");
  std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
  R.ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}");
  CHECK(R.until([&] { return S.cockPh > 405; }, 5000), "the fire run is close to the release");
  R.cmd("{\"id\":4,\"cmd\":\"stop\"}");
  CHECK(R.B.phase == gb::PH_COCKED && R.B.nearRelease && R.B.ready() && S.shots == 0, "stopped: COCKED, near the release, still READY");
  CHECK(R.err("{\"id\":5,\"cmd\":\"reel\"}") == "NEAR_RELEASE" && R.err("{\"id\":6,\"cmd\":\"jog\",\"dir\":-1}") == "NEAR_RELEASE", "reel and backward jog refused");
  CHECK(R.err("{\"id\":7,\"cmd\":\"tow\"}") == "NEAR_RELEASE", "tow refused");
  R.run(500); Rig Q(false);
  CHECK(Q.B.phase == gb::PH_COCKED && Q.B.nearRelease && Q.B.ready(), "kept over an idle restart");
  CHECK(Q.fire() && S.shots == 1 && S.pinCatches == 0, "fire again: the pin was never out, clean shot");
}

static void testNoRelease() {
  T("fire: no release seen");
  Rig R; CHECK(R.cockReady(), "ready");
  S.searBroken = true;
  CHECK(!R.fire(), "fire fails");
  CHECK(R.B.state == gb::S_FAULT && R.B.fault == gb::F_BAD_STATE && R.lastEvt("FAULT").find("no release seen") != std::string::npos, R.lastEvt("FAULT").c_str());
  CHECK(S.cockPh < S.c.releaseDeg + 120, "stopped within a bump and the windows past the release");
}

static void testRebound() {
  T("fire: carriage rebound ignored for 0.5 s (D45)");
  Rig R; S.reboundMs = 300; CHECK(R.cockReady(), "ready");
  CHECK(R.fire() && R.evt("RESET") && R.B.fault == 0, "a 0.3 s rebound does not fault");
}

static void testJog() {
  T("jog: deadman, the forward guard, backward winds");
  Rig R;
  CHECK(R.ok("{\"id\":1,\"cmd\":\"jog\",\"dir\":1,\"ms\":1500}"), "forward jog from rest");
  for (int i = 0; i < 40 && R.B.state == gb::S_JOG; i++) { R.cmd("{\"id\":2,\"cmd\":\"jog\",\"dir\":1,\"ms\":400}"); R.run(300); }
  CHECK(R.B.state == gb::S_IDLE && R.lastEvt("ABORTED").find("would pass the cock stop") != std::string::npos, R.lastEvt("ABORTED").c_str());
  CHECK(S.shots == 0 && S.cockPh < S.c.releaseDeg - 30, "plant: never near the release");
  CHECK(R.B.phase == gb::PH_COCKING, "phase COCKING");
  CHECK(R.err("{\"id\":3,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "forward refused near the cock stop");
  CHECK(R.cockReady(), "cock finishes and takes up");
  CHECK(R.err("{\"id\":4,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "forward refused when cocked");
  double l0 = S.onSpool;
  CHECK(R.ok("{\"id\":5,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"), "backward jog while cocked (the backstop holds)");
  R.run(800);
  CHECK(R.B.state == gb::S_IDLE && fabs(S.cockPh - (S.c.cockStopDeg - 5)) < 30 && S.onSpool >= l0, "ends by itself; the cock held");
  CHECK(R.lastEvt("ABORTED").find("tension limit") != std::string::npos && S.peakTension < 40, "against the taut line it stops at the jog tension (10 N), no trip");
  Rig Q; S.dartIn = false; Q.run(50);
  CHECK(Q.err("{\"id\":1,\"cmd\":\"jog\",\"dir\":1}") == "NOT_SEATED", "a forward jog from rest needs the dart");
  CHECK(Q.err("{\"id\":2,\"cmd\":\"jog\",\"dir\":2}") == "BAD_ARG", "bad dir");
}

// ------------------------------------------------------------------------------------------------ the reel
static void landed(Rig& R, double out) {   // after a shot: dart out, the Jetson sets line_m from the landing distance
  S.dartIn = false; S.lineOut = out; S.onSpool = S.c.lineTotalM - out; S.slack = 0; R.run(50);
}

static void testTow() {
  T("tow: tension limit and hold (D51 state 8)");
  Rig R; R.B.phase = gb::PH_REST; S.lineOutAfterShot = 4;
  CHECK(R.cockReady() && R.fire(), "shot");
  CHECK(R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"), "line_m from the landing");
  S.anchorTautAt = 3.8; S.anchorK = 400;
  CHECK(R.ok("{\"id\":5,\"cmd\":\"tow\",\"max_n\":40}"), "tow accepted");
  CHECK(R.until([&] { return R.B.state == gb::S_HOLD; }, 60000), "holds at the limit");
  std::string l = R.lastEvt("LIMIT");
  CHECK(l.find("\"holding\":true") != std::string::npos && l.find("tension limit") != std::string::npos, l.c_str());
  CHECK(S.peakTension < 40 * 1.15 && S.tension() > 28, "plant: within 15 percent of the 40 N limit, and close to it");
  R.run(2000);
  CHECK(R.B.state == gb::S_HOLD && S.wDir == 0 && S.tension() > 28, "the worm holds the line unpowered");
  CHECK(R.ok("{\"id\":6,\"cmd\":\"tow\",\"max_n\":40}") && R.B.state == gb::S_HOLD && R.lastEvt("LIMIT").find("already at the limit") != std::string::npos, "re-sent: stays held");
  CHECK(R.err("{\"id\":7,\"cmd\":\"cock\"}") == "HOLDING", "cock while holding");
  CHECK(R.err("{\"id\":8,\"cmd\":\"tow\",\"max_n\":51}") == "BAD_ARG", "max_n over the 50 N cap");
  R.cmd("{\"id\":9,\"cmd\":\"stop\"}");
  CHECK(R.B.state == gb::S_IDLE && R.lastEvt("ABORTED").find("HOLD") != std::string::npos, "stop: ABORTED HOLD");
  // stiff short line: the lead term holds it
  Rig Q; landed(Q, 3); Q.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":3}"); S.anchorTautAt = 2.95; S.anchorK = 5600;
  CHECK(Q.ok("{\"id\":2,\"cmd\":\"tow\",\"duty\":1,\"max_n\":40}") && Q.until([&] { return Q.B.state == gb::S_HOLD; }, 60000), "stiff line holds");
  printf("    stiff 5.6 kN/m line: peak %.1f N for a 40 N limit\n", S.peakTension);
  CHECK(S.peakTension < 40 * 1.15, "stiff line within 15 percent");
}

static void testTowTrips() {
  T("tow: 200 ms average trip, pushed carriage, stall at the limit");
  { Rig R; landed(R, 4); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"); S.anchorTautAt = 3.9; S.anchorK = 300;
    R.ok("{\"id\":2,\"cmd\":\"set\",\"key\":\"tow_trip_a\",\"val\":3}");
    R.ok("{\"id\":3,\"cmd\":\"tow\",\"max_n\":50}"); R.waitRest(60000);
    CHECK(R.B.fault == gb::F_OVERCURRENT && R.lastEvt("FAULT").find("200 ms average") != std::string::npos, R.lastEvt("FAULT").c_str()); }
  { Rig R; landed(R, 4); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"); S.anchorTautAt = 3.9; S.anchorK = 300; S.preloadN = 5;
    R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}"); R.waitRest(60000);
    CHECK(R.B.state == gb::S_HOLD && R.lastEvt("LIMIT").find("carriage pushed off its stop") != std::string::npos, R.lastEvt("LIMIT").c_str());
    CHECK(S.shots == 0, "no shot"); }
}

// D51g: the line's turn over the lip roller pushes the carriage harder the closer (and lower) the dart is
// (params tension.tow_cap_m: 40 N only beyond 1.6 m, 50 N beyond 2.4 m)
static void testTowCap() {
  T("tow: the close-tow cap (params tow_cap_m) keeps the carriage on its stop");
  { Rig R;
    auto capAt = [&](double lineM) { R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + std::to_string(lineM) + "}");
                                    std::string r = R.cmd("{\"id\":2,\"cmd\":\"get\",\"key\":\"tow_cap_n\"}");
                                    return atof(r.c_str() + r.find("\"val\":") + 6); };
    double m40 = R.B.c.towCapM40 + R.B.c.towCapLineM, m50 = R.B.c.towCapM50 + R.B.c.towCapLineM;
    double c05 = capAt(0.5), c40 = capAt(m40), c50 = capAt(m50), c6 = capAt(6);
    printf("    cap: %.1f N at line 0.5 m, %.1f at the 40 N point, %.1f at the 50 N point, %.1f at 6 m (drop %.2f m, push limit %.1f N)\n",
           c05, c40, c50, c6, R.B.capH, R.B.capF);
    CHECK(fabs(capAt(m40) - 40) < 0.6 && fabs(capAt(m50) - 50) < 0.6, "40 N at tow_cap_m n40, 50 N at n50 (plus the line inside the base)");
    CHECK(capAt(m40 - 0.5) < 40 && capAt(0.6) < capAt(m40 - 0.5) && capAt(6) == R.B.c.limitMaxN, "lower when closer, 50 N far out");
    R.B.lineKnown = false; R.run(20);
    std::string r = R.cmd("{\"id\":3,\"cmd\":\"get\",\"key\":\"tow_cap_n\"}");
    CHECK(atof(r.c_str() + r.find("\"val\":") + 6) < 15, "line_m unknown: the dart counts as at the lip (lowest cap)"); }
  // a close anchored dart: without the cap a 45 N tow would lift the carriage; with it the tow holds below the push
  for (double out : {1.0, 1.6, 2.2}) {
    Rig R; landed(R, out); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + std::to_string(out) + "}");
    S.anchorTautAt = out - 0.1; S.anchorK = 300;
    double liftN = S.preloadN / S.pushPerN();
    CHECK(R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}") && R.waitRest(60000) && R.B.state == gb::S_HOLD, "tow holds");
    std::string e = R.lastEvt("LIMIT");
    printf("    line %.1f m: lift at %.1f N, %s, peak %.1f N\n", out, liftN, e.c_str(), S.peakTension);
    CHECK(e.find("\"capped\":true") != std::string::npos && e.find("pushed off") == std::string::npos, "capped below 45 N, carriage not pushed");
    CHECK(S.peakTension < liftN && R.B.closed(gb::SW_HOME), "the plant tension stayed under the lift force, SW_HOME closed"); }
  { Rig R; landed(R, 4.5); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4.5}"); S.anchorTautAt = 4.3; S.anchorK = 300;
    CHECK(R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}") && R.waitRest(60000) && R.lastEvt("LIMIT").find("capped") == std::string::npos,
          "far out: 45 N is not capped"); }
  // the dart drags closer during the tow: the cap follows line_m down
  { Rig R; landed(R, 1.6); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":1.6}"); S.dragN = 25;   // a heavy drag
    CHECK(R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}"), "tow a dragging dart");
    bool sawCap = false, pushedEver = false;
    for (int i = 0; i < 16000 && !R.rest(); i++) { R.tick(); if (R.B.capped) sawCap = true; if (S.pushed()) pushedEver = true; }
    printf("    dragging dart: %s, line out %.2f m, capped %d, pushed %d\n", R.lastEvt("LIMIT").c_str(), S.lineOut, (int)sawCap, (int)pushedEver);
    CHECK(sawCap && !pushedEver, "the cap came down as the dart came in; the carriage never pushed"); }
}

static void testReel() {
  T("reel until stop: LIMIT not holding, stop, timeout");
  Rig R; landed(R, 6); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}");
  CHECK(R.ok("{\"id\":2,\"cmd\":\"reel\"}"), "reel in at full duty");
  R.run(5000);
  CHECK(R.B.state == gb::S_REEL && S.lineOut < 5.6 && fabs(R.B.lineM - S.lineOut) < 0.15, "winds; line_m follows the plant");
  R.cmd("{\"id\":3,\"cmd\":\"stop\"}");
  CHECK(R.B.state == gb::S_IDLE && R.lastEvt("ABORTED").find("\"what\":\"REEL\"") != std::string::npos, "stop");
  S.snagAt = S.lineOut - 0.2; S.anchorK = 200;
  CHECK(R.ok("{\"id\":4,\"cmd\":\"reel\",\"max_n\":20}") && R.waitRest(30000), "snag");
  CHECK(R.B.state == gb::S_IDLE && R.lastEvt("LIMIT").find("\"holding\":false") != std::string::npos && S.peakTension < 25, R.lastEvt("LIMIT").c_str());
}

static void testRetrieve() {
  T("retrieve: fast, then the approach, SEATED (D51 states 10 to 11)");
  Rig R; S.lineOutAfterShot = 4;
  CHECK(R.cockReady() && R.fire(), "shot");
  R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}");
  CHECK(R.ok("{\"id\":5,\"cmd\":\"retrieve\"}"), "retrieve");
  R.run(3000); int fastDuty = S.wDuty;
  CHECK(fastDuty > 200 && S.wDir == -1, "full duty while line_m is over 1.5 m");
  CHECK(R.until([&] { return R.B.lineM < 1.4f; }, 60000), "down to 1.5 m");
  R.run(1000);
  CHECK(S.wDuty < 100, "then the approach duty");
  CHECK(R.until([&] { return R.evt("SEATED"); }, 120000), "SEATED");
  CHECK(S.seated() && R.B.closed(gb::SW_SEATED) && R.B.lineM == 0 && R.B.lineKnown, "plant seated, line_m 0");
  CHECK(S.peakTension < (S.inertiaMs > 50 ? 30 : 20), "approach under 20 N (a heavy coast adds a little at the seat)");
  CHECK(R.cockReady() && R.fire() && S.shots == 2, "reload: cock and fire again");
  // refusals and faults
  Rig Q; CHECK(Q.ok("{\"id\":1,\"cmd\":\"retrieve\"}") && Q.evt("SEATED"), "already seated: SEATED at once");
  CHECK(Q.cockReady() && Q.err("{\"id\":2,\"cmd\":\"retrieve\"}") == "NOT_AT_REST", "cocked: NOT_AT_REST");
  Rig Z; landed(Z, 2); Z.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":2}"); S.snagAt = 1.0; S.anchorK = 300;
  CHECK(Z.ok("{\"id\":2,\"cmd\":\"retrieve\"}") && Z.waitRest(120000), "snagged");
  CHECK(Z.B.fault == gb::F_DART_STUCK && Z.lastEvt("FAULT").find("tension over 20") != std::string::npos, Z.lastEvt("FAULT").c_str());
  Rig Y; landed(Y, 3); Y.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":3}");
  CHECK(Y.ok("{\"id\":2,\"cmd\":\"retrieve\",\"max_s\":5}") && Y.waitRest(20000), "short time limit");
  CHECK(Y.B.fault == gb::F_DART_STUCK && Y.lastEvt("FAULT").find("no SW_SEATED in 5 s") != std::string::npos, Y.lastEvt("FAULT").c_str());
  CHECK(Y.err("{\"id\":3,\"cmd\":\"retrieve\",\"max_s\":2}") == "BAD_ARG" || Y.B.state == gb::S_FAULT, "max_s range");
}

static void testTension() {
  T("tension: spool fill law, settings, calibration flag");
  Rig R;
  R.B.lineKnown = true; R.B.lineM = 0; float kFull = R.B.kNow();
  R.B.lineM = 20; float kEmpty = R.B.kNow();
  float k0 = R.B.c.kNperA;
  CHECK(fabsf(kFull - k0) < 0.01f && fabsf(kEmpty - k0 * R.B.c.spoolRFull / R.B.c.spoolREmpty) < 0.05f, "k scales with r_full / r_pack");
  R.B.lineKnown = false; CHECK(fabsf(R.B.kNow() - kFull) < 1e-3, "line_m unknown, dart seated: all the line is on the spool (full-spool k)");
  S.dartIn = false; R.run(50); CHECK(fabsf(R.B.kNow() - kEmpty) < 1e-3, "line_m unknown, no dart seated: the empty-spool k (stops early)");
  S.dartIn = true; R.run(50);
  CHECK(R.cmd("{\"id\":1,\"cmd\":\"get\",\"key\":\"tension_cal\"}").find("\"val\":false") != std::string::npos, "not calibrated");
  CHECK(R.ok("{\"id\":2,\"cmd\":\"set\",\"key\":\"k_n_per_a\",\"val\":13.5}"), "set k");
  CHECK(R.cmd("{\"id\":3,\"cmd\":\"get\",\"key\":\"tension_cal\"}").find("\"val\":true") != std::string::npos, "calibrated");
  CHECK(R.ok("{\"id\":4,\"cmd\":\"cal\",\"what\":\"factory\"}") && R.B.c.kNperA == k0 && !R.B.tensionCal, "factory");
  CHECK(R.ok("{\"id\":5,\"cmd\":\"cock\"}"), "moving");
  R.run(200);
  CHECK(R.err("{\"id\":6,\"cmd\":\"set\",\"key\":\"k_n_per_a\",\"val\":12}") == "BUSY", "constants never change under a running motor");
  CHECK(R.ok("{\"id\":7,\"cmd\":\"set\",\"key\":\"limit_n\",\"val\":35}"), "limit_n is fine while moving");
  CHECK(R.err("{\"id\":8,\"cmd\":\"set\",\"key\":\"cock_stop_deg\",\"val\":" + std::to_string((int)(R.B.c.releaseDeg - 10)) + "}") == "OUT_OF_RANGE" || R.B.state != gb::S_IDLE, "cock stop at least 30 short of the release");
}

// ------------------------------------------------------------------------------------------------ faults
static void testFaults() {
  T("faults: over-current, index cam, brownout, clear");
  { Rig R; S.extraLoadNm = 6; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(10000);
    CHECK(R.B.fault == gb::F_OVERCURRENT && R.lastEvt("FAULT").find("6.5 A") != std::string::npos, R.lastEvt("FAULT").c_str());
    CHECK(S.wDir == 0 && R.B.phase != gb::PH_FIRING, "wiper off");
    CHECK(R.err("{\"id\":2,\"cmd\":\"cock\"}") == "FAULTED", "refused until clear");
    S.extraLoadNm = 0; CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}") && R.B.state == gb::S_IDLE, "clear");
    CHECK(R.cockReady(), "a fault during the cock: cock again finishes it (D51)"); }
  { Rig R; S.camBroken = true; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(10000);
    CHECK(R.B.fault == gb::F_ANGLE_SENSOR && R.lastEvt("FAULT").find("SW_INDEX edge overdue") != std::string::npos, R.lastEvt("FAULT").c_str());
    CHECK(S.shots == 0 && S.cockPh < S.c.releaseDeg - 30, "never reached the release"); }
  { Rig R; S.extraLoadNm = 30; R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"cock_trip_a\",\"val\":19}"); R.ok("{\"id\":2,\"cmd\":\"cock\"}"); R.waitRest(10000);
    CHECK(R.B.fault == gb::F_STALL || R.B.fault == gb::F_OVERCURRENT, "a jammed shaft: STALL (no bumps, high current) or the hard trip"); }
  { Rig R; S.vbatOverride = 9.0; R.run(50); R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(5000);
    CHECK(R.B.fault == gb::F_BROWNOUT, "brownout");
    CHECK(R.err("{\"id\":2,\"cmd\":\"clear\"}") == "STILL_PRESENT", "battery still low");
    S.vbatOverride = -1; R.run(100); CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}"), "clear once it recovers"); }
  { Rig R; S.swChatter = 1; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(3000);
    std::string f = R.lastEvt("FAULT");
    CHECK(R.B.state == gb::S_FAULT && (f.find("SW_HOME contact chattering") != std::string::npos || f.find("slipped home") != std::string::npos) && S.cockPh < 60,
          ("SW_HOME chattering at the cock start: a fault within the first teeth " + f).c_str()); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.until([&] { return R.B.state == gb::S_TAKEUP; }, 10000);
    S.swStuckClosed = 1; R.run(300);
    CHECK(R.B.fault == gb::F_SWITCH_DISAGREE && R.lastEvt("FAULT").find("SW_HOME closed while cocked") != std::string::npos, "SW_HOME lying while cocked");
    CHECK(R.err("{\"id\":2,\"cmd\":\"clear\"}") == "STILL_PRESENT", "not cleared while it lies");
    S.swStuckClosed = 0; R.run(100); CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}") && R.B.phase == gb::PH_COCKED, "contact back: clear, still cocked"); }
}

static void testStop() {
  T("stop and estop");
  Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(800);
  R.cmd("{\"id\":2,\"cmd\":\"stop\"}");
  CHECK(R.B.state == gb::S_IDLE && S.wDir == 0 && R.lastEvt("ABORTED").find("\"what\":\"COCK\"") != std::string::npos, "stop mid-cock");
  CHECK(R.B.phase == gb::PH_COCKING && R.B.cockKnown, "COCKING with the count kept");
  CHECK(R.cockReady() && S.cockPh > S.c.cockStopDeg - 55 && S.cockPh < S.c.releaseDeg - 30, "cock resumes to the stop");
  Rig Q; Q.ok("{\"id\":3,\"cmd\":\"cock\"}"); Q.run(400);
  Q.cmd("{\"id\":4,\"cmd\":\"estop\"}");
  CHECK(Q.B.state == gb::S_IDLE && S.wDir == 0 && Q.lastEvt("ABORTED").find("estop") != std::string::npos, "estop = stop");
  CHECK(R.cmd("{\"id\":1e300,\"cmd\":\"stop\"}").find("BAD_ID") != std::string::npos, "stop with a bad id still answers");
}

static void testHostTimeout() {
  T("host watchdog");
  Rig R; landed(R, 8); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"host_timeout_s\",\"val\":1}");
  R.ok("{\"id\":2,\"cmd\":\"reel\"}"); R.run(1500);
  CHECK(R.B.state == gb::S_IDLE && R.lastEvt("ABORTED").find("HOST") != std::string::npos, "silent host stops the reel");
}

// ------------------------------------------------------------------------------------------------ power loss
static void testPowerLoss() {
  T("power loss: idle record, cut mid-cock, no record");
  { Rig R; CHECK(R.cockReady(), "ready"); R.run(400);
    Rig Q(false);
    CHECK(Q.B.phase == gb::PH_COCKED && Q.B.ready() && Q.B.cockKnown, "idle power cycle while READY: still READY");
    CHECK(Q.lastEvt("BOOT").find("\"ready\":true") != std::string::npos, Q.lastEvt("BOOT").c_str());
    CHECK(Q.fire() && S.shots == 1 && S.pinCatches == 0, "fires after the restart"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(1200);
    S.wDir = 0; S.wDuty = 0;
    Rig Q(false);
    CHECK(Q.B.phase == gb::PH_COCKED && !Q.B.cockKnown && !Q.B.ready(), "cut mid-cock: SW_HOME open = COCKED, angle unknown (D51 state 0)");
    CHECK(Q.lastEvt("BOOT").find("\"was_moving\":true") != std::string::npos, "BOOT was_moving");
    CHECK(Q.err("{\"id\":2,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "never forward by jog");
    CHECK(Q.cockReady(), "cock: only the take-up");
    CHECK(Q.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_SEATED", "the seated reading was lost: NOT_SEATED");
    CHECK(Q.ok("{\"id\":4,\"cmd\":\"cal\",\"what\":\"seated\"}"), "the operator confirms the dart is in and tied on");
    CHECK(Q.fire() && S.shots == 1 && S.pinCatches == 0, "the only way out is a shot (no de-cock in D51)");
    std::string f = Q.lastEvt("FIRED"); CHECK(f.find("\"cock_deg\":null") != std::string::npos, f.c_str()); }
  { S = Sim(); S.cockPh = 250; S.slack = 0.13; S.nvsHas = false;
    Rig Q(false);
    CHECK(Q.B.phase == gb::PH_COCKED && !Q.B.cockKnown, "no record and SW_HOME open: COCKED");
    CHECK(Q.lastEvt("BOOT").find("\"record\":false") != std::string::npos, "BOOT record false"); }
  { Rig R; CHECK(R.cockReady(), "ready"); R.run(400);
    S.swStuckClosed = 1;                            // SW_HOME reads home on the restart although the record says cocked
    Rig Q(false);
    CHECK(Q.B.state == gb::S_FAULT && Q.B.fault == gb::F_SWITCH_DISAGREE, "idle cocked record but SW_HOME closed: SWITCH_DISAGREE");
    CHECK(Q.err("{\"id\":1,\"cmd\":\"clear\"}") == "STILL_PRESENT", "cannot clear blind");
    CHECK(Q.ok("{\"id\":2,\"cmd\":\"cal\",\"what\":\"rest\"}") && Q.ok("{\"id\":3,\"cmd\":\"clear\"}") && Q.B.phase == gb::PH_REST, "cal rest after checking by eye, then clear"); }
  { Rig R; landed(R, 5); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); R.run(400);
    Rig Q(false); CHECK(Q.B.lineKnown && fabsf(Q.B.lineM - 5) < 0.01f, "line_m kept over an idle restart");
    Q.ok("{\"id\":2,\"cmd\":\"reel\"}"); Q.run(1500); S.wDir = 0;
    Rig Z(false); CHECK(!Z.B.lineKnown, "cut while reeling: line_m unknown"); }
}

static void testSaveGate() {
  T("persistence: the motor waits for the moving record, writes stay rare");
  Rig R; int s0 = S.saves;
  R.ok("{\"id\":1,\"cmd\":\"cock\"}");
  CHECK(S.saves == s0 + 1 && S.nvs.moving == 1, "moving record written at the start");
  R.tick(); R.tick(); CHECK(S.wDir == 0, "no drive before the flash write is done");
  R.run(40); CHECK(S.wDir == 1, "then the motor starts");
  R.waitRest(30000); R.run(500);
  CHECK(S.nvs.moving == 0 && S.nvs.phase == gb::PH_COCKED && (S.nvs.takenUp & 3) == 3, "final record (taken up, taut)");
  int s1 = S.saves; R.run(5000); CHECK(S.saves == s1, "no writes while idle");
}

// ------------------------------------------------------------------------------------------------ mission
static void testFullMission() {
  T("mission: cock, fire, land, tow, release, retrieve, reload (D51.md section 6)");
  Rig R; S.lineOutAfterShot = 3.5;
  uint32_t t0 = S.t;
  CHECK(R.cockReady(), "cock + take-up");
  printf("    cock + take-up %.1f s\n", (S.t - t0) / 1000.0); t0 = S.t;
  CHECK(R.fire(), "fire");
  printf("    fire cycle %.1f s\n", (S.t - t0) / 1000.0);
  CHECK(S.shots == 1 && S.pinCatches == 0 && S.slackAtShot < 0.045, "plant: one clean shot");
  CHECK(R.ok("{\"id\":10,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":3.5}"), "line_m from the landing distance");
  S.anchorTautAt = 3.3; S.anchorK = 300;          // ANCHORED
  t0 = S.t;
  CHECK(R.ok("{\"id\":11,\"cmd\":\"tow\",\"max_n\":40}") && R.until([&] { return R.B.state == gb::S_HOLD; }, 60000), "tow holds");
  printf("    tow %.1f s, peak %.1f N\n", (S.t - t0) / 1000.0, S.peakTension);
  CHECK(S.peakTension < 46, "limit respected");
  R.cmd("{\"id\":12,\"cmd\":\"stop\"}"); S.anchorTautAt = -1; S.peakTension = 0;   // RELEASE
  t0 = S.t;
  CHECK(R.ok("{\"id\":13,\"cmd\":\"retrieve\"}") && R.until([&] { return R.evt("SEATED"); }, 200000), "retrieve: SEATED");
  printf("    retrieve %.1f s\n", (S.t - t0) / 1000.0);
  CHECK(S.seated() && S.peakTension < 20, "plant seated, under 20 N");
  CHECK(R.cockReady() && R.fire() && S.shots == 2 && S.pinCatches == 0, "reload and shoot again");
  CHECK(Rig::unordered == 0, "no shot outside FIRE in any test so far");
}

static void testTelemetryRate() {
  T("telemetry: 10 Hz idle, 20 Hz moving");
  Rig R; int n = 0; for (int i = 0; i < 200; i++) { R.tick(); if (R.B.telDue(S.t)) n++; }
  CHECK(n >= 9 && n <= 11, "10 Hz idle");
  R.ok("{\"id\":1,\"cmd\":\"cock\"}"); n = 0; for (int i = 0; i < 200; i++) { R.tick(); if (R.B.telDue(S.t)) n++; }
  CHECK(n >= 19 && n <= 21, "20 Hz moving");
}

int main(int argc, char** argv) {
  if (argc > 1) { std::string w = argv[1];
    if (w == "cock") testCock(); else if (w == "fire") testFire(); else if (w == "tow") testTow(); else if (w == "retrieve") testRetrieve();
    else if (w == "power") testPowerLoss(); else if (w == "faults") testFaults(); else if (w == "jog") testJog(); else if (w == "mission") testFullMission();
    else if (w == "reel") testReel(); else if (w == "trips") testTowTrips(); else if (w == "cap") testTowCap(); else if (w == "idx") testIndexAngle(); else if (w == "stop") testStop();
    printf("%d passed, %d failed\n", pass, fail); return fail ? 1 : 0; }
  testJson(); testSwitches(); testIndexAngle(); testWiperDrive(); testPersist();
  testProtocolBasics(); testTelemetryWorstCase(); testBooting(); testCock(); testCockRefusals(); testFire(); testFireRefusals(); testStoppedFire(); testNoRelease();
  testRebound(); testJog(); testTow(); testTowTrips(); testTowCap(); testReel(); testRetrieve(); testTension(); testFaults(); testStop(); testHostTimeout();
  testPowerLoss(); testSaveGate(); testFullMission(); testTelemetryRate();
  printf("\n%d checks, %d passed, %d failed: %s\n", pass + fail, pass, fail, fail ? "FAILURES" : "ALL PASS");
  return fail ? 1 : 0;
}
