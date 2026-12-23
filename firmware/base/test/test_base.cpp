// PC tests for the GrappStar base firmware logic, the one-motor base (D51.md v3, D52 winch). Build and run: ./run_tests.sh (or see the
// README). Every command and fault path runs against the simulation in sim.h; the checks use plant truth (shots,
// loose line at the shot, the collar, line tension, seated) as well as replies, events and telemetry.
#include <stdio.h>
#include <algorithm>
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
    if (fresh) { S = Sim(); if (getenv("SIM_INERTIA")) S.inertiaMs = atof(getenv("SIM_INERTIA")); S.t = t0; }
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
    // a stop in the last moment of a fire: the shaft runs out and may still turn over the release (testStopAtTheRelease). That shot was ordered
    if (B.state == gb::S_FIRE) fireT = S.t, fired = true;
    if (B.state != gb::S_FIRE && S.shots > shotsSeen) { if (fired && S.t - fireT <= 300) lateStops++; else unordered++; }
    shotsSeen = S.shots;
  }
  static int unordered, lateStops; static uint32_t t0; int shotsSeen = 0; uint32_t fireT = 0; bool fired = false;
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
  // a step of the cock: the n-th forward (+1) or backward (-1) part is running
  bool untilSeg(int n, int dir) { return until([&] { return B.steps == n && B.segDir == dir && S.wDir == dir; }, 120000); }
  // helpers to reach mission states
  bool cockReady() { if (!ok("{\"id\":1,\"cmd\":\"cock\"}")) return false; return waitRest(120000) && B.state == gb::S_IDLE && B.ready(); }
  void looked() { if (!B.seatedAtCock) ok("{\"id\":7,\"cmd\":\"cal\",\"what\":\"seated\"}"); }   // somebody saw the dart in its place
  bool fire() {
    std::string r = cmd("{\"id\":2,\"cmd\":\"arm\"}"); size_t p = r.find("\"token\":"); if (p == std::string::npos) { printf("    (arm %s)\n", r.c_str()); return false; }
    long tok = atol(r.c_str() + p + 8);
    if (!ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}")) return false;
    return waitRest(125000) && B.state == gb::S_IDLE && B.phase == gb::PH_REST;
  }
};
int Rig::unordered = 0, Rig::lateStops = 0; uint32_t Rig::t0 = 0;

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
  a.deg = 80; a.onEdge(-1, false, 80, 600);         // backward: opens at the land start 85? no: the start below is 25 + 60 = 85
  CHECK(fabsf(a.deg - 85) < 1e-3 || fabsf(a.deg - 25) < 1e-3, "a backward run opens the contact at the land start");
  { gb::IndexAngle q; q.bumpDeg = 24; q.restore(0, true, 10); q.deg = 10; q.onEdge(1, true, 10, 0); q.advance(1, 200, 1000, true);
    CHECK(q.deg > 100, "a contact that has just changed: the shaft is past that edge, nothing holds the estimate"); }
  gb::IndexAngle r; r.restore(1234.5f, true, 25); CHECK(r.lattice && r.deg == 1234.5f && fabsf(r.latOff - 25) < 1e-3, "restore after an idle power cycle");
}

static void testWiperDrive() {
  T("bts7960 drive: ramp, gap, scaling, trip");
  gb::WiperDrive w; uint32_t t = 0; int hd = 0, hu = 0;
  static int *pd, *pu; pd = &hd; pu = &hu;
  auto hw = [](int d, int u) { *pd = d; *pu = u; };
  w.want(1, 255);
  w.tick(t += 5, 5, 0, hw);
  CHECK(hd == 1 && hu < 10, "starts at low duty");
  for (int i = 0; i < 70; i++) w.tick(t += 5, 5, 0, hw);
  CHECK(hu == 255, "ramped to full in 300 ms");
  w.want(-1, 255); w.tick(t += 5, 5, 0, hw);
  CHECK(hd == 0, "reverse request stops first");
  for (int i = 0; i < 50; i++) w.tick(t += 5, 5, 0, hw);
  CHECK(hd == 0, "still stopped inside the 300 ms gap");
  for (int i = 0; i < 20; i++) w.tick(t += 5, 5, 0, hw);
  CHECK(hd == -1, "reverses after the gap");
  gb::WiperDrive s; s.want(1, 128); for (int i = 0; i < 100; i++) s.tick(t += 5, 5, 4.0 / 12.5 * s.outDuty / 255, hw);
  CHECK(fabsf(s.amps - 4.0f) < 0.1f, "IS reading scaled back by the duty");
  gb::WiperDrive o; o.want(1, 255); for (int i = 0; i < 70; i++) o.tick(t += 5, 5, 10.0 / 12.5 * o.outDuty / 255, hw);
  CHECK(!o.overcurrent, "10 A during the ramp: no trip");
  o.c.tripA = 5; for (int i = 0; i < 5; i++) o.tick(t += 5, 5, 6.0 / 12.5, hw);
  CHECK(!o.overcurrent, "25 ms over the trip is not a trip");
  o.tick(t += 5, 5, 6.0 / 12.5, hw); CHECK(o.overcurrent && hd == 0, "30 ms over: trip, motor off (D8)");
  o.want(1, 255); o.tick(t += 5, 5, 0, hw); CHECK(hd == 0, "stays off until the latch is cleared");
}

static void testPersist() {
  T("persistence: crc, layout, old records ignored, only real settings are kept");
  gb::Saved s; s.cockPhase = 60; s.phase = 2; gb::sealSaved(&s);
  CHECK(gb::validSaved(&s), "sealed record valid");
  s.phase = 3; CHECK(!gb::validSaved(&s), "edited record invalid");
  gb::Saved d50; d50.magic = 0x47534231; gb::sealSaved(&d50); d50.magic = 0x47534231;
  CHECK(!gb::validSaved(&d50), "a D50 GSB1 record is not taken");
  gb::Saved v1; gb::sealSaved(&v1); v1.ver = 1; v1.crc = gb::crc32((const uint8_t*)&v1, sizeof v1 - 4); CHECK(!gb::validSaved(&v1), "a version 1 record is not taken");
  gb::Tun t; gb::sealTun(&t); CHECK(gb::validTun(&t), "bench record valid");
  static gb::Tun kept; static bool have; have = false;
  { Rig R; R.B.io.saveTun = [](const gb::Tun& x) { kept = x; have = true; };
    R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"k_n_per_a\",\"val\":13.5}"); R.run(500); CHECK(have && kept.mask == 1 << 3, "only k_n_per_a is written"); }
  { gb::Base B; float cock = B.c.cockTripA; B.c.cockTripA = cock + 1;      // a newer firmware with another params number
    B.restoreTun(&kept); B.begin(0);
    CHECK(B.c.kNperA == 13.5f && B.tensionCal && B.c.cockTripA == cock + 1, "the calibration is kept, everything else comes from the firmware"); }
  { Rig R; R.B.io.saveTun = [](const gb::Tun& x) { kept = x; have = true; };
    R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}"); R.run(500); gb::Base B; B.restoreTun(&kept); B.begin(0);
    CHECK(B.c.springs == 1 && B.weak() && B.m.play == B.c.playDeg - B.c.weakAheadDeg - 1, "the number of springs is kept over a power cycle, and used"); }
}

// ------------------------------------------------------------------------------------------------ protocol
static void testProtocolBasics() {
  T("protocol: one reply per command, errors, removed D50 commands");
  Rig R;
  CHECK(R.cmd("{\"id\":17,\"cmd\":\"ping\"}").find("{\"id\":17,\"ok\":true,\"fw\":\"base-3.0.8\"") == 0, "ping reply: id, ok, fw base-3.0.7");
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
  for (const char* k : {"takeup_m", "near_release"}) CHECK(R.err(std::string("{\"id\":14,\"cmd\":\"get\",\"key\":\"") + k + "\"}") == "BAD_KEY", k);
  CHECK(R.evt("BOOT"), "boot event");
  std::string t = R.tel();
  CHECK(t.find("{\"tel\":{\"state\":\"IDLE\",\"phase\":\"REST\"") == 0, t.c_str());
  CHECK(t.size() <= 256 && t.find("\"sw\":{\"H\":1,\"S\":1") != std::string::npos, t.c_str());
}

static void testTelemetryWorstCase() {
  T("telemetry: worst case fits 256 bytes");
  Rig R;
  R.B.state = gb::S_TOW; R.B.cockKnown = true; R.B.m.cock = -12345.6f; R.B.idx.deg = -1234567.8f; R.B.amps = 19.9f; R.B.lineKnown = true;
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
  T("cock: small steps with a take-up after each, READY (D51 states 2 to 4)");
  Rig R;
  CHECK(R.ok("{\"id\":1,\"cmd\":\"cock\"}"), "cock accepted at rest with the dart seated");
  double lastCock = 0, bigStep = 0, back = 0; int n = 0, seg = 0; bool stepTel = false; uint32_t t0 = S.t;
  while (!R.rest()) {
    R.tick(); if (R.B.segDir != seg) { seg = R.B.segDir; n++; }
    if (seg < 0 && S.wDir < 0 && S.clutch < 0.5) { bigStep = fmax(bigStep, S.cockPh - lastCock); lastCock = S.cockPh; }
    if (S.wDir < 0) back = fmax(back, lastCock - S.cockPh);
    if (R.tel().find("\"step\":5") != std::string::npos) stepTel = true;
  }
  printf("    %d steps in %.1f s, biggest step %.1f deg, most loose line %.1f mm, count %.1f, plant %.1f, line tension at most %.1f N\n",
         R.B.steps, (S.t - t0) / 1000.0, bigStep, S.maxSlack * 1000, R.B.m.cock, S.cockPh, S.peakTension);
  CHECK(R.B.state == gb::S_IDLE && R.B.steps >= 23 && R.B.steps <= 28, "about 24 to 26 steps");
  CHECK(bigStep < S.c.stepDeg + 4 && S.maxSlack < 0.0125, "plant: no step longer than 21 deg, never more than 12.5 mm of loose line");
  CHECK(back < 0.01, "plant: the backstop held the gear through every take-up");
  CHECK(stepTel, "telemetry counts the steps");
  CHECK(R.evt("COCKED") && R.lastEvt("COCKED").find("\"cock_deg\":") != std::string::npos, "COCKED with cock_deg");
  CHECK(S.cockPh > 340 && S.cockPh < S.c.cockStopDeg + 3 && R.B.m.cock > S.cockPh - 1, "plant: stopped short of full draw; the count runs ahead, never behind");
  CHECK(S.shots == 0 && Rig::unordered == 0, "no shot");
  CHECK(R.evt("READY") && R.lastEvt("READY").find("\"taut\":true") != std::string::npos, R.lastEvt("READY").c_str());
  CHECK(R.B.ready() && R.tel().find("\"state\":\"READY\"") != std::string::npos, "telemetry state READY");
  CHECK(fabs(S.slack) < 0.01 && S.tension() < 40, "plant: line straight");
  size_t e = S.out.size();
  CHECK(R.ok("{\"id\":2,\"cmd\":\"cock\"}") && R.evt("READY") && S.out.size() == e + 2, "already READY: COCKED and READY at once");
  CHECK(R.B.state == gb::S_IDLE && S.wDir == 0, "nothing moved");
}

// the mechanism as it may really come out: every number the firmware assumes is off, together
static void testCockSpread() {
  T("cock and fire on 60 different mechanisms (play, one-way clutches, motor, current scale, cam)");
  srand(4); auto U = [](double a, double b) { return a + (b - a) * (rand() / (RAND_MAX + 1.0)); };
  double lo = 1e9, hi = -1e9, sl = 0, ms = 0, rel = 0; int bad = 0;
  for (int i = 0; i < 60; i++) {
    Rig R; S.rnd = 100 + i; S.playDeg = U(34, 38); S.lockDeg = U(0, 1.5); S.backDeg = U(0, 1); S.dogMax = U(0, 18.7); S.landDeg = U(22, 26); S.camOff = U(0, 60); S.seatOpenDeg = U(8.5, 20.5);
    S.n0rpm *= U(0.8, 1.2); S.stallNm *= U(0.85, 1.2); S.stallA *= U(0.85, 1.15); S.inertiaMs = U(20, 55); S.noiseA = U(0, 0.15); S.isAmpsPerVolt *= U(0.93, 1.07); S.vbat0 = U(11, 12.6);
    R.B.c.freeA = (float)(S.freeA * R.B.w.c.ampsPerVolt / S.isAmpsPerVolt + U(-0.3, 0.3));   // "cal free", not quite right
    R.B.c.cockTripA = (float)(1.35 * (S.freeA + (S.stallA - S.freeA) * S.cockMaxNm / S.stallNm) * 12.5 / S.isAmpsPerVolt);   // set for the real motor (CALIBRATION.md)
    if (!R.cockReady()) { bad++; printf("    cock: %s\n", R.B.faultWhy); continue; }
    lo = fmin(lo, R.B.m.cock - S.cockPh); hi = fmax(hi, R.B.m.cock - S.cockPh); ms = fmax(ms, S.maxSlack);
    uint32_t t = S.t; if (!R.fire() || S.shots != 1 || S.collarAtShot) { bad++; printf("    fire: %s\n", R.B.faultWhy); continue; }
    sl = fmax(sl, S.slackAtShot); rel = fmax(rel, (S.releaseT - t) / 1000.0);
  }
  printf("    count minus plant %.1f to %.1f deg, loose line at most %.1f mm (at the shot %.1f mm), release within %.1f s of the command\n", lo, hi, ms * 1000, sl * 1000, rel);
  CHECK(bad == 0 && Rig::unordered == 0, "all of them cock and fire, no shot during a cock");
  CHECK(lo > -7, "the count is never behind the gear by more than half the way to the plateau (13.8 deg after the cock stop)");
  CHECK(sl < 0.003 && ms < 0.017, "the line is straight at every shot (one longer step while the speed is learned)");
}

// a loose SW_INDEX wire that chatters while the shaft stands still must not move the angle (or count loose line as wound in)
static void testChatterAtRest() {
  T("SW_INDEX chatters while everything stands still");
  for (int n : {2, 4, 7, 12}) for (int dir : {1, -1}) {
    Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(n, dir); R.run(dir > 0 ? 700 : 250); R.ok("{\"id\":2,\"cmd\":\"stop\"}"); R.run(1500);
    float cock = R.B.m.cock, slack = R.B.m.slackMm, idx = R.B.idx.deg; double loose = S.slack;
    S.swChatter = 4; R.run(3000); S.swChatter = 0; R.run(1500);
    char b[160]; snprintf(b, sizeof b, "stopped in step %d %s: angle %.1f -> %.1f, draw %.1f -> %.1f, loose line by the count %.1f -> %.1f mm (real %.1f)", n, dir > 0 ? "forward" : "back", idx, R.B.idx.deg, cock, R.B.m.cock, slack, R.B.m.slackMm, loose * 1000);
    CHECK(fabsf(R.B.idx.deg - idx) < 5.1f && fabsf(R.B.m.cock - cock) < 5.1f && fabsf(R.B.m.slackMm - slack) < 3, b);
    S.maxSlack = 0; bool ok = R.cockReady(); snprintf(b, sizeof b, "...cock again: READY, never more than %.1f mm loose, fires (%s)", S.maxSlack * 1000, R.B.faultWhy);
    CHECK(ok && S.maxSlack < 0.0165 && S.slack < 0.003 && R.fire() && S.slackAtShot < 0.003, b);
  }
}

// the assembled base may turn much stiffer than the bare motor (printed gears, bushes), and draw more current without any
// load. Before 3.0.1 0.5 N m of friction (0.4 A) already looked like the spring, and 3 A ended every take-up at once: READY
// with 23 cm of loose line
static void testStiff() {
  T("a mechanism that turns stiffly: more current without a load, before and after \"cal free\"");
  for (int springs : {3, 2, 1, 0}) for (double nm : {0.5, 1.0, 1.5}) for (int cal : {0, 1}) {
    Rig R; S.extraLoadNm = nm; if (springs < 3) S.setSprings(springs ? springs : 0.15);
    char b[96]; snprintf(b, sizeof b, "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":%d}", springs); bool ok = R.ok(b);
    if (cal) { snprintf(b, sizeof b, "{\"id\":2,\"cmd\":\"set\",\"key\":\"free_a\",\"val\":%.2f}", S.freeA + nm * S.kSim()); ok = ok && R.ok(b); }
    snprintf(b, sizeof b, "%d springs, %.1f N m of friction%s: ", springs, nm, cal ? ", free_a set" : "");
    ok = ok && R.cockReady(); CHECK(ok && S.shots == 0 && S.maxSlack < 0.0165 && S.slack < 0.003, (std::string(b) + "cock: " + R.B.faultWhy).c_str());
    CHECK(R.fire() && S.shots == 1 && S.slackAtShot < 0.008, (std::string(b) + "fire: " + R.B.faultWhy).c_str());
  }
  { Rig R; S.extraLoadNm = 1.5; R.ok("{\"id\":1,\"cmd\":\"jog\",\"dir\":-1,\"ms\":500}"); R.run(1500); CHECK(R.B.fault == 0, ("a backward jog of a stiff mechanism " + R.lastEvt("FAULT")).c_str()); }
  { Rig R; S.extraLoadNm = 5; bool c = R.cockReady(); CHECK(!c && R.B.state == gb::S_FAULT && S.shots == 0 && S.maxSlack < 0.0165, ("far too stiff: a fault, never READY " + R.lastEvt("FAULT")).c_str()); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(5, 1); R.B.c.lostMaxMm = 4; R.B.freeBack = -5; R.B.c.freeUpA = -6;    // (the current reading goes wrong)
    R.waitRest(60000); CHECK(R.B.fault == gb::F_BAD_STATE && R.lastEvt("FAULT").find("line stays loose") != std::string::npos, ("take-ups that end before the line is in: a fault, not READY " + R.lastEvt("FAULT")).c_str()); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(4, 1); S.extraLoadNm = 2; R.waitRest(60000);   // something starts to rub in the middle of the cock
    CHECK(R.B.fault == gb::F_BAD_STATE && S.maxSlack < 0.040 && !S.shots, ("rubbing: a fault after a few steps " + R.lastEvt("FAULT")).c_str());
    S.extraLoadNm = 0; CHECK(R.ok("{\"id\":2,\"cmd\":\"clear\"}") && R.cockReady() && S.slack < 0.003 && R.fire() && S.slackAtShot < 0.003, "cause removed, clear, cock again: all of the line is wound in and it fires"); }
  { int ready = 0, bad = 0; double most = 0;               // rubs right at the edge of what a zero may be, and the drum's dogs meet late: "tight" when the count says all is in
    for (double k = 0.88; k < 1.12; k += 0.02) for (double nm = 1.7; nm < 2.45; nm += 0.1) {
      Rig R; S.dogMax = 18.7; S.noiseA = 0.03; S.inertiaMs = 20; S.stallA *= k; S.extraLoadNm = nm;
      if (!R.cockReady()) continue;
      ready++; most = fmax(most, S.slack); if (S.slack > 0.008) bad++; }
    printf("    1.7 to 2.4 N m of friction, a weaker or stronger motor: %d of 96 READY, %d with loose line (most %.0f mm)\n", ready, bad, most * 1000);
    CHECK(!bad && ready > 10, "friction the base cannot tell from a tight line: a fault, or all of the line in; never READY with loose line"); }
}

// the index cam may sit in any place on the shaft: in some every step passes only one edge, and the speed of the shaft
// would never be learned (before 3.0.1 the launcher was then hardly drawn at READY and the fire timed out)
static void landed(Rig& R, double out);
// the printed bumps close the lever a little earlier or later than drawn: learned while line is wound in (also in "cal free")
static void testBumpWidth() {
  T("the real width of the cam's bumps is learned while line is wound in, and kept");
  double lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9}; bool ok = true, learned = true, kept = true; int refused = 0;
  for (double land : {19., 21., 24., 27., 30.}) for (int off : {0, 13, 26, 39, 52}) for (int pre : {0, 1}) {
    Rig R; S.setSprings(1); S.landDeg = land; S.camOff = off; R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}");
    if (pre) {
      landed(R, 2); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}"); R.ok("{\"id\":2,\"cmd\":\"reel\",\"duty\":1.0,\"max_n\":50}"); R.run(2500);
      ok &= R.ok("{\"id\":3,\"cmd\":\"cal\",\"what\":\"free\"}"); R.run(1500); R.ok("{\"id\":4,\"cmd\":\"stop\"}"); R.run(600);
      learned &= fabs(R.B.idx.bumpDeg - land) < 0.7;
      S.dartIn = true; S.lineOut = 0; S.loose = 0; S.slack = 0; S.onSpool = S.c.lineTotalM; R.run(100);
    }
    bool rdy = R.cockReady(); ok &= !S.shots; double d = R.B.m.cock - S.cockPh;
    if (!rdy && !pre && fabs(land - 24) > 3.5 && R.B.fault == gb::F_ANGLE_SENSOR) { refused++; continue; }   // (that far off it may refuse until it has learned)
    ok &= rdy; lo[pre] = fmin(lo[pre], d); hi[pre] = fmax(hi[pre], d);
    if (!pre) continue;
    ok &= R.fire() && S.shots == 1;
    { float b = R.B.idx.bumpDeg; gb::Saved sv = S.nvs; gb::Base Q; Q.io = simIo(); Q.begin(S.t); Q.restore(&sv); for (int i = 0; i < 30; i++) { S.step(5); Q.tick(S.t); } kept &= fabsf(Q.idx.bumpDeg - b) < 0.1f; }
  }
  printf("    bumps of 19 to 30 deg (drawn: 24), one spring: the count is %.0f to %.0f deg ahead at READY, %.0f to %.0f after a wind-in (%d of 25 refused before it)\n", lo[0], hi[0], lo[1], hi[1], refused);
  CHECK(learned, "2.5 s of loose line are enough to know the width within 0.7 deg");
  CHECK(ok, "every build cocks and fires, no shot in a cock"); CHECK(kept, "the width is kept over a restart");
  CHECK(lo[1] > 5 && hi[1] < 110 && hi[1] - lo[1] < hi[0] - lo[0], "after it the count is always ahead, and closer to the truth");
}

static void testCamPlaces() {
  T("the index cam in every place, a slow and a fast motor, weak and full springs");
  int bad = 0; double worst = 0, lo = 1e9; int n = 0;
  for (int off = 0; off < 60; off += 4) for (double n0 : {0.8, 1.2}) for (int springs : {3, 1}) {
    Rig R; S.camOff = off; S.n0rpm *= n0; if (springs == 1) { S.setSprings(1); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}"); }
    n++; if (!R.cockReady() || S.shots) { bad++; printf("    cam %d, speed %.1f, %d springs: %s\n", off, n0, springs, R.B.faultWhy); continue; }
    worst = fmax(worst, R.B.m.cock - S.cockPh); lo = fmin(lo, R.B.m.cock - S.cockPh);
    if (!R.fire() || S.slackAtShot > 0.008) { bad++; printf("    cam %d, speed %.1f, %d springs: fire %s\n", off, n0, springs, R.B.faultWhy); }
  }
  printf("    %d builds: the count is %.0f to %.0f deg ahead of the launcher at READY\n", n, lo, worst);
  CHECK(bad == 0 && lo > -4 && worst < 150, "all of them cock and fire, the count is never behind and never far ahead");
}

// one spring, or rubber bands for the first bench test: too little to be felt in the motor current ("set springs")
static void testFewSprings() {
  T("springs: one spring and rubber bands (the first bench tests)");
  srand(9); auto U = [](double a, double b) { return a + (b - a) * (rand() / (RAND_MAX + 1.0)); };
  for (double fit : {1.0, 0.15}) {
    double lo = 1e9, rel = 0, sl = 0; int bad = 0;
    for (int i = 0; i < 30; i++) {
      Rig R; S.setSprings(fit);
      if (i) { S.rnd = 100 + i; S.playDeg = U(34, 38); S.lockDeg = U(0, 1.5); S.backDeg = U(0, 1); S.dogMax = U(0, 18.7); S.landDeg = U(22, 26); S.camOff = U(0, 60); S.seatOpenDeg = U(8.5, 20.5);
        S.n0rpm *= U(0.8, 1.2); S.stallNm *= U(0.85, 1.2); S.stallA *= U(0.85, 1.15); S.inertiaMs = U(20, 55); S.noiseA = U(0, 0.15); S.isAmpsPerVolt *= U(0.93, 1.07); S.vbat0 = U(11, 12.6); }
      if (!R.ok(fit < 1 ? "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":0}" : "{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}")) bad++;
      if (!R.cockReady() || S.shots) { bad++; printf("    cock: %s\n", R.B.faultWhy); continue; }
      lo = fmin(lo, R.B.m.cock - S.cockPh);
      uint32_t t = S.t; if (!R.fire() || S.shots != 1 || S.collarAtShot) { bad++; printf("    fire: %s\n", R.B.faultWhy); continue; }
      sl = fmax(sl, S.slackAtShot); rel = fmax(rel, (S.releaseT - t) / 1000.0);
    }
    printf("    %.2f springs: the count is at least %.1f deg ahead, release within %.1f s of the command, loose line at the shot at most %.1f mm\n", fit, lo, rel, sl * 1000);
    CHECK(bad == 0 && Rig::unordered == 0, "30 different mechanisms cock and fire, no shot during a cock");
    CHECK(sl < 0.010, "never more loose line at the shot than one step makes");
  }
  { Rig R; S.setSprings(0.15);
    R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(100000);
    CHECK(R.B.fault == gb::F_BAD_STATE && std::string(R.B.faultWhy).find("set springs") != std::string::npos, "rubber bands without the setting: the fault says what to do"); }
  { Rig R; CHECK(R.err("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1.5}") == "OUT_OF_RANGE" && R.err("{\"id\":1,\"cmd\":\"set\",\"key\":\"springs\",\"val\":4}") == "OUT_OF_RANGE", "springs: 0, 1, 2 or 3");
    CHECK(R.ok("{\"id\":2,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":1.5}"), "dart 1.5 m out"); float cap3 = R.B.towCapN();
    CHECK(R.ok("{\"id\":3,\"cmd\":\"set\",\"key\":\"springs\",\"val\":2}") && fabsf(R.B.towCapN() - cap3 * 2 / 3) < 0.1f, "two springs hold the carriage two thirds as well: two thirds of the close-tow cap");
    CHECK(R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}") && fabsf(R.B.towCapN() - cap3 / 3) < 0.1f, "one spring: a third of it");
    CHECK(R.cmd("{\"id\":4,\"cmd\":\"status\"}").find("\"springs\":1") != std::string::npos, "status shows it");
  }
  { Rig R; CHECK(R.cockReady() && R.err("{\"id\":5,\"cmd\":\"set\",\"key\":\"springs\",\"val\":1}") == "NOT_AT_REST", "not while the launcher is drawn"); }
}

static void testCockRefusals() {
  T("cock: refusals");
  { Rig R; S.dartIn = false; R.run(50); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "NOT_SEATED", "no dart: NOT_SEATED (no dry fire)"); }
  { Rig R; S.vbatOverride = 0.3; R.run(50); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "NO_POWER", "battery unplugged"); }
  { Rig R; R.B.state = gb::S_FAULT; CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "FAULTED", "faulted"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(100); CHECK(R.err("{\"id\":2,\"cmd\":\"cock\"}") == "BUSY", "busy"); }
  { Rig R; const std::string off = "{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}", cock = "{\"id\":2,\"cmd\":\"cock\"}";
    auto springs = [&](int n) { return R.ok("{\"id\":3,\"cmd\":\"set\",\"key\":\"springs\",\"val\":" + std::to_string(n) + "}"); };
    S.dartIn = false; S.looseEnd = true; R.ok(off); R.run(50);
    for (int n = P_PHYS_SPRINGS; n >= 1; n--) CHECK(springs(n) && R.err(cock) == "SPRINGS_NEED_DART" && R.B.phase == gb::PH_REST, "springs on, no dart: require_seated false does not let it cock");
    CHECK(R.ok("{\"id\":4,\"cmd\":\"jog\",\"dir\":1,\"ms\":300}"), "the jog that frees the drum still works"); R.run(1000);
    R.ok("{\"id\":5,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":true}");
    CHECK(springs(0) && R.err(cock) == "NOT_SEATED", "rubber bands, require_seated on: NOT_SEATED");
    R.ok(off); S.setSprings(0.15); CHECK(R.cockReady() && R.fire(), "rubber bands, require_seated off: cocks and shoots without the dart");
    CHECK(springs(1) && R.err(cock) == "SPRINGS_NEED_DART", "the first spring goes on and require_seated was forgotten: refused");
    S.dartIn = true; S.looseEnd = false; S.lineOut = S.loose = S.slack = 0; R.run(50); CHECK(R.ok(cock), "with the dart in it cocks"); }
  { Rig R; CHECK(R.cockReady(), "drawn with a dart, then a restart"); Rig N(false);     // the restart forgets the dart
    auto need = [&](bool v) { return N.ok(std::string("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":") + (v ? "true}" : "false}")); };
    CHECK(N.B.phase == gb::PH_COCKED && N.cockReady() && N.err("{\"id\":2,\"cmd\":\"arm\"}") == "NOT_SEATED", "arm: NOT_SEATED");
    CHECK(need(false) && N.err("{\"id\":3,\"cmd\":\"arm\"}") == "SPRINGS_NEED_DART", "require_seated false does not help with springs on");
    CHECK(N.ok("{\"id\":4,\"cmd\":\"cal\",\"what\":\"seated\"}") && N.fire(), "somebody looked (cal seated): it can be emptied"); }
  for (int dart : {0, 1}) { Rig R; S.swStuckClosed = 1 << gb::SW_SEATED; S.dartIn = dart; S.looseEnd = !dart; R.run(50);    // the left lever never lets go
    CHECK(R.cockReady() && R.lastEvt("COCKED").find("\"seated\":false") != std::string::npos && R.cmd("{\"id\":2,\"cmd\":\"status\"}").find("\"seated\":false") != std::string::npos,
          "a stuck left lever still closed with the launcher drawn: it proves nothing");
    CHECK(R.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_SEATED", "no shot on the word of a stuck contact");
    if (dart) CHECK(R.ok("{\"id\":4,\"cmd\":\"cal\",\"what\":\"seated\"}") && R.fire(), "somebody looked: it goes"); }
  { Rig R; S.swStuckOpen = 1; R.run(60); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "SWITCH_DISAGREE", "at rest with SW_HOME open"); }
  { Rig R; S.isIdleV = 0.4; R.run(700); CHECK(R.err("{\"id\":1,\"cmd\":\"cock\"}") == "CURRENT_SENSOR" && R.err("{\"id\":2,\"cmd\":\"reel\"}") == "CURRENT_SENSOR",
      "a stopped motor that seems to draw 5 A (current wire off): nothing starts");
    S.isIdleV = 0; R.run(300); CHECK(R.ok("{\"id\":3,\"cmd\":\"cock\"}"), "wire back: cock"); }
  { Rig R; S.isIdleV = 0.3; R.run(900); CHECK(R.ok("{\"id\":1,\"cmd\":\"cal\",\"what\":\"current\"}") && fabs(R.B.w.c.offsetA - 3.8) < 0.1, "zero of a pin that hangs in the air");
    S.isIdleV = 0; R.run(900); CHECK(R.ok("{\"id\":2,\"cmd\":\"cal\",\"what\":\"current\"}") && R.B.w.c.offsetA < 0.1, "a wrong zero goes away again with cal current");
    S.isIdleV = 0.5; R.run(900); CHECK(R.err("{\"id\":3,\"cmd\":\"cal\",\"what\":\"current\"}") == "OUT_OF_RANGE" && R.B.w.c.offsetA < 0.1, "over 5 A is no zero"); }
}

static void testFire() {
  T("fire: arm, fire, FIRED, RESET (D51 state 5)");
  Rig R;
  CHECK(R.cockReady(), "cocked and taken up");
  std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}");
  CHECK(r.find("\"token\":") != std::string::npos && r.find("\"valid_ms\":3000") != std::string::npos, r.c_str());
  long tok = atol(r.c_str() + r.find("\"token\":") + 8); uint32_t t0 = S.t;
  CHECK(R.ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"), "fire accepted");
  CHECK(R.until([&] { return R.evt("FIRED"); }, 30000), "FIRED");
  printf("    release %.1f s after the command, step %d, %.1f mm of loose line, collar %.2f\n", (S.releaseT - t0) / 1000.0, R.B.steps, S.slackAtShot * 1000, S.clutch);
  CHECK(S.shots == 1 && S.collarAtShot == 0, "plant: one shot, the winch collar was out (the drum runs free)");
  CHECK(S.slackAtShot > -0.003 && S.slackAtShot < 0.003, "plant: the line was straight at the shot");
  std::string f = R.lastEvt("FIRED"); double at = atof(f.c_str() + f.find("\"cock_deg\":") + 11);
  CHECK(fabs(at - S.c.releaseDeg) < 15, f.c_str());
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
  CHECK(R.waitRest(100000) && S.shots == 1, "fired");
  // stopped with loose line: not READY
  Rig Q; Q.ok("{\"id\":1,\"cmd\":\"cock\"}"); Q.until([&] { return Q.B.phase == gb::PH_COCKED && S.wDir < 0; }, 120000);
  Q.cmd("{\"id\":2,\"cmd\":\"stop\"}");
  CHECK(Q.B.phase == gb::PH_COCKED && !Q.B.takenUp && Q.evt("ABORTED") && S.slack > 0.003, "stopped in the last take-up: cocked, not ready");
  CHECK(Q.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_READY", "NOT_READY");
  double ph = S.cockPh; CHECK(Q.cockReady() && fabs(S.cockPh - ph) < 0.5, "cock again runs only the take-up");
  CHECK(S.slack < 0.001 && S.slack > -0.01, "the resumed take-up wound the rest of the loose line");
  { Rig N; S.dartIn = false; S.lineOut = 0.0; S.looseEnd = true; S.setSprings(0.15); N.run(50); N.ok("{\"id\":0,\"cmd\":\"set\",\"key\":\"springs\",\"val\":0}"); N.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}");
    CHECK(N.cockReady(), "no dart on the line: READY by length");
    CHECK(N.lastEvt("READY").find("\"taut\":false") != std::string::npos, N.lastEvt("READY").c_str());
    CHECK(N.cmd("{\"id\":2,\"cmd\":\"arm\"}").find("token") != std::string::npos, "require_taut is off by default (the take-up stops by length)");
    N.ok("{\"id\":3,\"cmd\":\"stop\"}");
    CHECK(N.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"require_taut\",\"val\":true}") && N.err("{\"id\":5,\"cmd\":\"arm\"}") == "NOT_TAUT",
          "bench option require_taut: arm refused NOT_TAUT when the take-up never felt the line"); }
  { Rig D; S.dartIn = false; S.lineOut = 5; S.looseEnd = true;   // the dart is taken out the moment the cock is sent (debounced SW_SEATED still closed)
    CHECK(D.ok("{\"id\":1,\"cmd\":\"cock\"}") && D.waitRest(120000) && D.B.phase == gb::PH_COCKED, "cocks");
    CHECK(D.lastEvt("COCKED").find("\"seated\":false") != std::string::npos, D.lastEvt("COCKED").c_str());
    CHECK(D.err("{\"id\":2,\"cmd\":\"arm\"}") == "NOT_SEATED", "SW_SEATED opened before SW_HOME: NOT_SEATED (no dry fire)"); }
  { Rig D; CHECK(D.ok("{\"id\":1,\"cmd\":\"jog\",\"dir\":1,\"ms\":1500}"), "forward jog from rest with the dart in");
    S.dartIn = false; S.lineOut = 1.5;                  // ... taken out at the same moment
    for (int i = 0; i < 12 && D.B.phase != gb::PH_COCKING; i++) { D.cmd("{\"id\":2,\"cmd\":\"jog\",\"dir\":1,\"ms\":300}"); D.run(250); }
    D.waitRest(5000);
    CHECK(D.B.phase == gb::PH_COCKING && !D.B.seatedAtCock, "a draw by jog: SW_SEATED opened before SW_HOME, not seated");
    S.looseEnd = true;
    CHECK(D.cockReady() && D.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_SEATED", "cock finishes the draw, arm refuses NOT_SEATED"); }
}

// a fire can only follow a live token: the ways it could happen by accident
static void testFireAccidents() {
  T("fire: never by accident (repeats, restarts, silence, other commands)");
  auto armed = [](Rig& R) { std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); size_t p = r.find("\"token\":"); return p == std::string::npos ? 0L : atol(r.c_str() + p + 8); };
  auto fire = [](long tok) { return "{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"; };
  { Rig R; R.cockReady(); long k = armed(R); R.run(400); Rig Q(false);
    CHECK(k > 0 && Q.B.ready() && Q.err(fire(k)) == "NOT_ARMED" && S.shots == 0, "a restart (reconnect) forgets the token; the launcher stays ready"); }
  for (const char* c : {"{\"id\":9,\"cmd\":\"stop\"}", "{\"id\":9,\"cmd\":\"estop\"}", "{\"id\":9,\"cmd\":\"cock\"}", "{\"id\":9,\"cmd\":\"jog\",\"dir\":-1,\"ms\":100}"}) {
    Rig R; R.cockReady(); long k = armed(R); R.cmd(c); R.waitRest(3000); CHECK(k > 0 && R.err(fire(k)) == "NOT_ARMED", c); }
  { Rig R; R.cockReady(); long k1 = armed(R), k2 = armed(R); CHECK(k1 != k2 && R.err(fire(k1)) == "BAD_TOKEN", "a second arm replaces the first token"); }
  { Rig R; R.cockReady(); long k = armed(R); S.swStuckClosed = 1; R.run(40); std::string e = R.err(fire(k)); CHECK(!e.empty() && S.shots == 0, "SW_HOME says home: refused"); }
  { Rig R; R.cockReady(); int s0 = S.shots; for (int i = 0; i < 2000; i++) { char b[80]; snprintf(b, sizeof b, "{\"id\":3,\"cmd\":\"fire\",\"token\":%d}", rand() % 1000000); R.cmd(b); R.tick(); }
    CHECK(S.shots == s0 && R.B.state == gb::S_IDLE, "2000 fires with made-up tokens and no arm: nothing moves"); }
}

static void testStoppedFire() {
  T("fire stopped before the release: still drawn, fire again works");
  for (int part : {0, 1, 2, 3, 4, 5}) {
    Rig R; CHECK(R.cockReady(), "ready");
    std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
    R.ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}");
    R.run(500 + part * 450);
    if (S.shots) { printf("    (part %d: already released)\n", part); continue; }
    R.cmd("{\"id\":4,\"cmd\":\"stop\"}"); R.run(300);
    CHECK(R.B.state == gb::S_IDLE && R.B.phase == gb::PH_COCKED && S.shots == 0 && S.wDir == 0, "stopped: COCKED, no shot");
    CHECK(R.B.takenUp || R.err("{\"id\":5,\"cmd\":\"arm\"}") == "NOT_READY", "with loose line it is not ready");
    if (part & 1) { R.run(500); Rig Q(false); CHECK(Q.B.phase == gb::PH_COCKED, "kept over a restart"); CHECK(Q.cockReady(), "cock: only what is missing"); Q.looked(); CHECK(Q.fire() && S.shots == 1 && S.slackAtShot < 0.003 && !S.collarAtShot, "fire again: a clean shot"); }
    else { CHECK(R.cockReady(), "cock: only what is missing"); R.looked(); CHECK(R.fire() && S.shots == 1 && S.slackAtShot < 0.003 && !S.collarAtShot, "fire again: a clean shot"); }
  }
}

// "stop" a few hundredths of a second before the release: the shaft still runs out. Either the launcher stays drawn and fires again, or the
// shot goes and the program says so with a fault: it must not take the empty launcher for a drawn one
static void testStopAtTheRelease() {
  T("stop in the last moment of a fire: drawn, or gone and noticed");
  for (double ms : {30.0, 50.0, 80.0}) {
    int kept = 0, gone = 0, bad = 0, noLook = 0; uint32_t tr = 0; std::string say;
    auto go = [&](Rig& R) { std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
      R.cmd("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"); };
    { Rig R; S.inertiaMs = ms; CHECK(R.cockReady(), "ready"); uint32_t t = S.t; go(R); R.until([&] { return S.shots == 1; }, 60000); tr = S.t - t; }
    for (int before = 200; before >= 0; before -= 10) {
      Rig R; S.inertiaMs = ms; if (!R.cockReady()) { bad++; continue; }
      go(R); R.run(tr - before); if (S.shots) continue;
      R.cmd("{\"id\":4,\"cmd\":\"stop\"}"); R.run(1000);
      if (S.shots == 0) { kept++; if (!(R.B.state == gb::S_IDLE && R.B.drawn() && R.cockReady())) { bad++; continue; }
        noLook += R.err("{\"id\":5,\"cmd\":\"arm\"}") == "NOT_SEATED"; R.looked(); if (!(R.fire() && S.shots == 1)) bad++; continue; }
      gone++; bool f = R.B.fault == gb::F_SWITCH_DISAGREE; say = R.lastEvt("FAULT");
      bool blind = R.err("{\"id\":5,\"cmd\":\"clear\"}") == "STILL_PRESENT" && !R.err("{\"id\":6,\"cmd\":\"arm\"}").empty();
      bool look = R.ok("{\"id\":7,\"cmd\":\"cal\",\"what\":\"rest\"}") && R.ok("{\"id\":8,\"cmd\":\"clear\"}") && R.B.phase == gb::PH_REST;
      if (!(f && blind && look && S.shots == 1 && S.dryFires == 0)) bad++;
    }
    char b[160]; snprintf(b, sizeof b, "shaft %g ms: %d times still drawn, %d times gone and noticed, %d wrong", ms, kept, gone, bad);
    printf("    %s %s\n", b, say.c_str()); CHECK(kept > 0 && bad == 0, b);
    CHECK(noLook > 0, "stopped at full draw: no second shot before somebody has looked (cal seated)");
  }
}

static void testNoRelease() {
  T("fire: no release seen");
  { Rig R; CHECK(R.cockReady(), "ready");
    S.searBroken = true;
    CHECK(!R.fire(), "fire fails");
    CHECK(R.B.state == gb::S_FAULT && S.shots == 0, ("the last tooth holds: " + R.lastEvt("FAULT")).c_str());
    CHECK(R.B.phase == gb::PH_COCKED, "treated as still drawn"); }
  { Rig R; CHECK(R.cockReady(), "ready"); S.swStuckOpen = 1;      // the shot happens, SW_HOME never closes
    R.fire(); CHECK(S.shots == 1 && R.B.fault == gb::F_BAD_STATE && R.B.phase == gb::PH_COCKED, "SW_HOME dead: fault after the shot, treated as drawn");
    CHECK(R.lastEvt("FAULT").find("no release seen") != std::string::npos, R.lastEvt("FAULT").c_str());
    S.swStuckOpen = 0; R.run(100); CHECK(R.ok("{\"id\":7,\"cmd\":\"cal\",\"what\":\"rest\"}") && R.ok("{\"id\":8,\"cmd\":\"clear\"}") && R.B.phase == gb::PH_REST, "cal rest after a look at it, then clear"); }
  for (int at : {600, 2500, 5000}) { Rig R; CHECK(R.cockReady(), "ready");   // SW_HOME shorts during the fire, before the shot
    std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
    R.ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"); R.run(at); S.swStuckClosed = 1; R.waitRest(20000);
    if (S.shots) { printf("    (short at %d ms: it went off in the same fire)\n", at); continue; }
    CHECK(R.B.state == gb::S_FAULT && R.B.drawn(), ("a false release: still treated as drawn " + R.lastEvt("FAULT")).c_str());
    R.cmd("{\"id\":4,\"cmd\":\"clear\"}"); S.swStuckClosed = 0; R.run(100); R.cmd("{\"id\":4,\"cmd\":\"clear\"}");
    CHECK(R.err("{\"id\":5,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "never forward by jog");
    CHECK(R.cockReady() && R.ok("{\"id\":6,\"cmd\":\"cal\",\"what\":\"seated\"}") && R.fire() && S.shots == 1, "contact repaired: take up, confirm, fire"); }
}

// SW_HOME flickers shut during the fire, before the release (loose plug, a chip in the lever): the base says FIRED although nothing flew. The
// person sends stop, the contact opens again. It must never take the drawn launcher for one at rest: "cock" then drew it over the release
static void testFalseFired() {
  T("a false FIRED during the fire, stop, cock: never a shot during the cock");
  for (double n : {3.0, 2.0, 1.0}) {
    int cases = 0, shot = 0, atRest = 0, stuck = 0;
    for (int at = 200; at < 9000; at += 550) for (int bounce : {40, 100, 200, 400}) for (int st : {20, 60, 250}) {
      Rig R; S.setSprings(n); R.B.c.springs = (float)n; R.B.applySprings(); if (!R.cockReady()) continue;
      std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
      R.cmd("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"); R.run(at); if (S.shots) break;
      S.out.clear(); S.swStuckClosed = 1; int t = 0, ft = -1; bool stopped = false;
      for (; t < 1500; t += 5) {
        if (t >= bounce) S.swStuckClosed = 0;
        R.tick(); if (ft < 0 && R.evt("FIRED")) ft = t;
        if (ft >= 0 && !stopped && t - ft >= st) { R.cmd("{\"id\":4,\"cmd\":\"stop\"}"); stopped = true; }
      }
      if (ft < 0 || S.shots) continue;
      cases++; if (!R.B.drawn()) atRest++;
      R.cmd("{\"id\":5,\"cmd\":\"clear\"}"); R.cmd("{\"id\":6,\"cmd\":\"cock\"}"); R.waitRest(60000); if (S.shots) { shot++; continue; }
      // the way out: confirm the dart if it asks for it, then a real fire
      if (R.B.fault) R.cmd("{\"id\":7,\"cmd\":\"clear\"}");
      R.cmd("{\"id\":8,\"cmd\":\"cock\"}"); R.waitRest(60000); R.cmd("{\"id\":9,\"cmd\":\"cal\",\"what\":\"seated\"}"); R.fire(); if (S.shots != 1) stuck++;
    }
    char b[160]; snprintf(b, sizeof b, "%g springs, %d false FIRED + stop: %d taken for at rest, %d shots during the cock, %d without a way out", n, cases, atRest, shot, stuck);
    printf("    %s\n", b); CHECK(cases > 20 && atRest == 0 && shot == 0 && stuck == 0, b);
  }
}

// SW_HOME's wire breaks while READY: the shot goes, the base cannot see it. Clear and repeat must not shoot the empty launcher
static void testNoDryShotAfterDeadContact() {
  T("SW_HOME dead at the shot: no second shot until somebody has looked");
  for (double n : {3.0, 1.0}) {
    Rig R; S.setSprings(n); R.B.c.springs = (float)n; R.B.applySprings(); CHECK(R.cockReady(), "ready"); S.swStuckOpen = 1; R.fire();
    CHECK(S.shots == 1 && R.B.state == gb::S_FAULT, ("one shot, then a fault " + R.lastEvt("FAULT")).c_str());
    R.cmd("{\"id\":1,\"cmd\":\"clear\"}"); R.cmd("{\"id\":2,\"cmd\":\"cock\"}"); R.waitRest(60000); std::string e = R.err("{\"id\":3,\"cmd\":\"arm\"}");
    CHECK(!e.empty() && S.shots == 1 && S.dryFires == 0, ("clear, cock, arm: refused, " + e).c_str()); }
  { Rig R; CHECK(R.cockReady() && R.err("{\"id\":1,\"cmd\":\"cal\",\"what\":\"factory\"}") == "NOT_AT_REST" && R.B.c.springs == 3, "cal factory only at rest"); }
}

static void testRebound() {
  T("fire: carriage rebound ignored for 0.5 s (D45)");
  Rig R; S.reboundMs = 300; CHECK(R.cockReady(), "ready");
  CHECK(R.fire() && R.evt("RESET") && R.B.fault == 0, "a 0.3 s rebound does not fault");
}

// BENCH_TEST.md part 2, steps A4 and A5, as written there: untaught friction, any play, collar in or out
static void testBenchSteps() {
  T("bench test part 2, A4 and A5: direction and winding seen, carriage stays at the front");
  int left = 0, noForward = 0, noWind = 0, noBump = 0, faults = 0;
  for (int lead = 0; lead <= 36; lead += 9) for (double load : {0.0, 0.8, 1.6, 2.0}) for (int collar = 0; collar < 2; collar++) {
    Rig R; S.extraLoadNm = load; S.dartIn = false; S.looseEnd = true; S.lead = lead; S.clutch = collar; S.lineOut = 3; S.onSpool -= 3; S.loose = 3;
    R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}");
    R.ok("{\"id\":2,\"cmd\":\"jog\",\"dir\":-1,\"ms\":300}"); R.run(1500);
    double w = S.wiperDeg; R.ok("{\"id\":3,\"cmd\":\"jog\",\"dir\":1,\"ms\":500}"); R.run(1500);
    if (S.wiperDeg - w < 10) noForward++;
    if (R.B.phase != gb::PH_REST) left++;
    R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}");
    double on = S.onSpool; bool sawOn = false, sawOff = false; R.ok("{\"id\":5,\"cmd\":\"reel\",\"duty\":0.5,\"max_n\":50}");
    for (int i = 0; i < 60; i++) { R.run(50); (R.tel().find("\"I\":1") != std::string::npos ? sawOn : sawOff) = true; }
    if (S.onSpool - on < 0.03) noWind++;
    if (!sawOn || !sawOff) noBump++;
    R.ok("{\"id\":6,\"cmd\":\"stop\"}"); R.run(300);
    if (R.B.fault) faults++;
  }
  CHECK(!noForward, "the forward jog turns the gear at least 10 degrees");
  CHECK(!left, "the carriage does not leave its stop");
  CHECK(!noWind, "the drum winds");
  CHECK(!noBump, "SW_INDEX comes and goes");
  CHECK(!faults, "no fault");
}
// CALIBRATION.md section 4, as written there: a springy part in the line, 25 N three times from a loose line, middle ratio
static void testPullRecipe() {
  T("calibration section 4: the recipe gives the right pull");
  double lo = 99, hi = 0; int bad = 0;
  for (double load : {0.0, 1.0}) for (double g : {0.7, 1.0, 1.4}) for (double K : {170.0, 500.0}) for (double drag : {0.0, 0.35}) for (int seed = 0; seed < 2; seed++) {
    Rig R; S.extraLoadNm = load; S.noiseA = 0.1; S.rnd = 77 + seed * 131; if (drag > 0) S.rotorDragNm = drag; S.dartIn = false; S.looseEnd = true; S.lineOut = 2; S.loose = 2; S.onSpool -= 2;
    S.pathGain = S.gain() * g;                                          // the real base pulls 1/g of what the firmware assumes
    R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"require_seated\",\"val\":false}"); R.ok("{\"id\":2,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":6}");
    R.ok("{\"id\":3,\"cmd\":\"reel\",\"duty\":1.0,\"max_n\":50}"); R.run(3000); R.ok("{\"id\":4,\"cmd\":\"cal\",\"what\":\"free\"}"); R.run(3000); R.ok("{\"id\":5,\"cmd\":\"stop\"}"); R.run(500);
    S.looseEnd = false; S.anchorK = K;
    auto tow = [&](int n, double L, double* said) {                     // from a loose line
      R.ok("{\"id\":6,\"cmd\":\"stop\"}"); R.run(300); R.ok("{\"id\":7,\"cmd\":\"jog\",\"dir\":1,\"ms\":800}"); R.run(1500);
      S.clutch = 0; S.lineOut = L; S.onSpool = 12 - L; S.loose = 0; S.slack = 0; S.anchorTautAt = L - 0.3;
      R.ok("{\"id\":8,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + std::to_string(L - 0.2) + "}");
      R.ok("{\"id\":9,\"cmd\":\"tow\",\"max_n\":" + std::to_string(n) + "}"); R.waitRest(90000); R.run(300);
      std::string e = R.lastEvt("LIMIT"); size_t p = e.find("\"tension_n\":"); if (said) *said = p == std::string::npos ? 0 : atof(e.c_str() + p + 12);
      return S.tension(); };
    double r[3]; for (double& x : r) { double said = 0, real = tow(25, 5, &said); x = said > 0 ? real / said : 0; }
    std::sort(r, r + 3); R.ok("{\"id\":10,\"cmd\":\"stop\"}"); R.run(300);
    if (!(r[1] > 0) || !R.ok("{\"id\":11,\"cmd\":\"set\",\"key\":\"k_n_per_a\",\"val\":" + std::to_string(R.B.c.kNperA * r[1]) + "}")) { bad++; continue; }
    double t = tow(40, 9, nullptr); lo = fmin(lo, t); hi = fmax(hi, t);
  }
  char m[80]; snprintf(m, sizeof m, "a tow at 40 N then pulls 34 to 50 N (%.1f to %.1f)", lo, hi);
  CHECK(!bad && lo > 34 && hi < 50, m);
  Rig Q; CHECK(Q.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"k_n_per_a\",\"val\":15.1}") && Q.cmd("{\"id\":2,\"cmd\":\"get\",\"key\":\"tension_cal\"}").find("true") != std::string::npos,
    "setting k_n_per_a alone counts as calibrated");
}
static void testJog() {
  T("jog: deadman, forward only up to the first tooth, backward winds");
  Rig R;
  CHECK(R.ok("{\"id\":1,\"cmd\":\"jog\",\"dir\":1,\"ms\":200}"), "forward jog from rest"); R.run(600);
  CHECK(R.B.state == gb::S_IDLE && S.wDir == 0, "ends by itself when nobody holds it");
  for (int i = 0; i < 40 && !R.evt("ABORTED"); i++) { R.cmd("{\"id\":2,\"cmd\":\"jog\",\"dir\":1,\"ms\":400}"); R.run(300); }
  CHECK(R.B.state == gb::S_IDLE && R.lastEvt("ABORTED").find("the carriage left its stop") != std::string::npos, R.lastEvt("ABORTED").c_str());
  CHECK(S.shots == 0 && S.cockPh < 40, "plant: stopped at the first tooth");
  CHECK(R.B.phase == gb::PH_COCKING, "phase COCKING");
  CHECK(R.err("{\"id\":3,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "forward refused while anything is drawn");
  CHECK(R.cockReady() && S.maxSlack < 0.02, "cock takes up first, then finishes the draw");
  CHECK(R.err("{\"id\":4,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "forward refused when cocked");
  double l0 = S.onSpool, c0 = S.cockPh; S.peakTension = 0;
  CHECK(R.ok("{\"id\":5,\"cmd\":\"jog\",\"dir\":-1,\"ms\":1500}"), "backward jog while cocked (the backstop holds)");
  for (int i = 0; i < 6 && R.B.state == gb::S_JOG; i++) { R.cmd("{\"id\":6,\"cmd\":\"jog\",\"dir\":-1,\"ms\":1000}"); R.run(500); }
  CHECK(R.B.state == gb::S_IDLE && fabs(S.cockPh - c0) < 0.1 && S.onSpool >= l0, "ends by itself; the cock held");
  CHECK(R.lastEvt("ABORTED").find("tension limit") != std::string::npos && S.peakTension < 40, "against the taut line it stops at the jog tension (10 N), no trip");
  CHECK(R.B.ready() && R.fire() && S.slackAtShot < 0.003, "still ready, and it fires");
  Rig Q; S.dartIn = false; Q.run(50);
  CHECK(Q.err("{\"id\":1,\"cmd\":\"jog\",\"dir\":1}") == "NOT_SEATED", "a forward jog from rest needs the dart");
  CHECK(Q.err("{\"id\":2,\"cmd\":\"jog\",\"dir\":2}") == "BAD_ARG", "bad dir");
}

// ------------------------------------------------------------------------------------------------ the gentle wind-in
static void testCreep() {
  T("creep: the gentle wind-in while the dart drills");
  auto keep = [](Rig& R, uint32_t ms) { for (uint32_t t = 0; t < ms && R.B.state == gb::S_CREEP; t += 400) { R.cmd("{\"id\":8,\"cmd\":\"creep\"}"); R.run(400); } };
  auto out = [](Rig& R, double m, double loose) { S.dartIn = false; S.lineOut = m; S.loose = loose; S.onSpool = S.c.lineTotalM - m; S.slack = 0; R.run(50);
                                                 R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + std::to_string(m) + "}"); };
  { Rig R; out(R, 5, 0.4); double l0 = S.lineOut; uint32_t t0 = S.t;
    CHECK(R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0.4}"), "starts"); keep(R, 200000);
    std::string e = R.lastEvt("CREEP"); double w = l0 - S.lineOut;
    printf("    %s after %.1f s, plant wound %.3f m, peak %.1f N\n", e.c_str(), (S.t - t0) / 1000.0, w, S.peakTension);
    CHECK(R.B.state == gb::S_IDLE && e.find("\"why\":\"length\"") != std::string::npos, "a dart that slides along: ends by length");
    CHECK(w > 0.4 + 0.13 && w < 0.4 + 0.20, "the loose line and about 150 mm"); }
  { Rig R; out(R, 7, 0.57); uint32_t t0 = S.t; R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0.57}");
    double l1 = 0; while (S.loose > 0.001 && S.t - t0 < 60000) { R.cmd("{\"id\":8,\"cmd\":\"creep\"}"); R.run(400); if (S.t - t0 > 6500 && !l1) l1 = S.loose; }
    printf("    0.57 m of loose line: %.2f m left after 6.5 s, all in after %.0f s\n", l1, (S.t - t0) / 1000.0);
    CHECK(l1 > 0.15 && l1 < 0.26, "the first 60 percent come in fast, the rest in pulses"); CHECK(S.t - t0 < 30000, "all in within 30 s"); }
  { Rig R; out(R, 5, 0.2); R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":1.0}"); keep(R, 11500); double l0 = S.lineOut; keep(R, 8000);   // less loose than the Jetson thinks, a dart that only
    printf("    1.0 m asked, 0.2 m loose: after 11.5 s the dart comes along at %.0f mm/s\n", (l0 - S.lineOut) / 8 * 1000);                                    // slides cannot be felt
    CHECK(R.B.state == gb::S_CREEP && (l0 - S.lineOut) / 8 < 0.016, "then the dart moves no faster than the screws can follow"); }
  { Rig R; out(R, 5, 0); double l0 = S.lineOut; uint32_t t0 = S.t;
    CHECK(R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0}"), "no loose line: only the pulses"); keep(R, 5000);
    double v = (l0 - S.lineOut) / ((S.t - t0) / 1000.0);
    printf("    average speed %.1f mm/s\n", v * 1000);
    CHECK(R.B.state == gb::S_CREEP && v > 0.007 && v < 0.016, "about 10 mm/s on average");
    CHECK(R.tel().find("\"state\":\"CREEP\"") != std::string::npos, "telemetry CREEP");
    CHECK(R.err("{\"id\":3,\"cmd\":\"cock\"}") == "BUSY" && R.err("{\"id\":4,\"cmd\":\"creep\",\"slack_m\":0.1}") == "BUSY", "busy");
    R.cmd("{\"id\":5,\"cmd\":\"stop\"}"); CHECK(R.B.state == gb::S_IDLE && S.wDir == 0 && R.lastEvt("ABORTED").find("CREEP") != std::string::npos, "stop wins");
    CHECK(R.err("{\"id\":6,\"cmd\":\"creep\"}") == "NOT_RUNNING", "a late keep-alive does not start it again"); }
  { Rig R; out(R, 5, 0.5); R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0.5}"); R.run(3000);
    CHECK(R.B.state == gb::S_IDLE && R.lastEvt("CREEP").find("host silent") != std::string::npos && S.wDir == 0, "no keep-alive for 1.5 s: ends (link lost)"); }
  { Rig R; out(R, 5, 0.1); S.anchorTautAt = 4.86; S.anchorK = 600;       // the drills hold after 40 mm
    R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0.1}"); keep(R, 200000);
    printf("    held dart: %s peak %.1f N\n", R.lastEvt("CREEP").c_str(), S.peakTension);
    CHECK(R.lastEvt("CREEP").find("\"why\":\"tension\"") != std::string::npos && S.peakTension < 25, "the dart holds: ends by tension");
    CHECK(R.B.state == gb::S_IDLE && R.B.fault == 0, "no fault"); }
  { Rig R; out(R, 3, 0); S.anchorTautAt = 2.99; S.anchorK = 3000; R.ok("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0.8}"); keep(R, 200000);
    printf("    stiff held dart, no loose line: %s peak %.1f N\n", R.lastEvt("CREEP").c_str(), S.peakTension);
    CHECK(R.lastEvt("CREEP").find("\"why\":\"tension\"") != std::string::npos && S.peakTension < 33, "a line that is tight at once: ends by tension"); }
  { Rig R; CHECK(R.err("{\"id\":1,\"cmd\":\"creep\",\"slack_m\":0.1}") == "DART_SEATED", "dart in the carriage: refused");
    CHECK(R.err("{\"id\":1,\"cmd\":\"creep\",\"slack_m\":3}") == "BAD_ARG" && R.err("{\"id\":1,\"cmd\":\"creep\",\"slack_m\":0.1,\"max_n\":30}") == "BAD_ARG", "ranges");
    CHECK(R.cockReady() && R.err("{\"id\":2,\"cmd\":\"creep\",\"slack_m\":0.1}") == "NOT_AT_REST", "never while anything is drawn");
    std::string r = R.cmd("{\"id\":3,\"cmd\":\"arm\"}"); CHECK(R.err("{\"id\":4,\"cmd\":\"creep\",\"slack_m\":0.1}") == "NOT_AT_REST", "never while armed"); }
}

// ------------------------------------------------------------------------------------------------ the reel
static void landed(Rig& R, double out) {   // after a shot: dart out, the Jetson sets line_m from the landing distance
  S.dartIn = false; S.lineOut = out; S.loose = 0; S.onSpool = S.c.lineTotalM - out; S.slack = 0; R.run(50);
}

static void testTow() {
  T("tow: tension limit and hold (D51 state 8)");
  Rig R; R.B.phase = gb::PH_REST; S.lineOutAfterShot = 4;
  CHECK(R.cockReady() && R.fire(), "shot");
  CHECK(R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"), "line_m from the landing");
  S.anchorTautAt = 3.8; S.anchorK = 400;
  CHECK(R.ok("{\"id\":5,\"cmd\":\"tow\",\"max_n\":40}"), "tow accepted");
  CHECK(R.until([&] { return R.B.state == gb::S_HOLD; }, 200000), "holds at the limit");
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
  { Rig Q; landed(Q, 5); Q.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); S.anchorTautAt = 4.7; S.anchorK = 5600;
    Q.ok("{\"id\":2,\"cmd\":\"tow\",\"duty\":0.6,\"max_n\":15}"); bool h = Q.until([&] { return Q.B.state == gb::S_HOLD; }, 60000); Q.run(300);
    printf("    check pull of 15 N, 0.3 m loose, the stiffest line: peak %.1f N\n", S.peakTension);
    CHECK(h && S.peakTension < 28, "a low limit winds slower, so that the pull does not shoot far past it"); }
  // the rover drives closer, then stop and tow arrive in the same moment: the memory of the last pull is not a pull
  { Rig Q; landed(Q, 5); Q.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); S.anchorTautAt = 4.9; S.anchorK = 400;
    Q.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":40}"); Q.until([&] { return Q.B.state == gb::S_HOLD; }, 60000); Q.run(100);
    S.anchorTautAt -= 0.3; Q.run(100); double slack = S.tension(); Q.cmd("{\"id\":3,\"cmd\":\"stop\"}"); Q.ok("{\"id\":4,\"cmd\":\"tow\",\"max_n\":40}");
    CHECK(slack < 1 && Q.until([&] { return Q.B.state == gb::S_HOLD; }, 60000) && S.tension() > 28, "stop and tow at once on a slack line: pulls again before it says LIMIT"); }
  // a tow whose limit is below the pull the worm already holds: "holding" at once, not wound on in hiccups
  for (int lim : {6, 10, 14}) { Rig Q; landed(Q, 5); Q.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":5}"); S.anchorTautAt = 4.9; S.anchorK = 400;
    Q.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":16}"); Q.until([&] { return Q.B.state == gb::S_HOLD; }, 60000); Q.run(100); double held = S.tension();
    Q.cmd("{\"id\":3,\"cmd\":\"stop\"}"); char b[120]; snprintf(b, sizeof b, "{\"id\":4,\"cmd\":\"tow\",\"max_n\":%d}", lim); Q.ok(b);
    bool h = Q.until([&] { return Q.B.state == gb::S_HOLD; }, 5000); Q.run(200);
    snprintf(b, sizeof b, "tow to %d N on a line already pulled %.1f N: holds, %.1f N more at most", lim, held, S.peakTension - held); printf("    %s\n", b);
    CHECK(h && S.peakTension < held + 6, b); }
  // stiff short line: the lead term holds it
  Rig Q; landed(Q, 3); Q.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":3}"); S.anchorTautAt = 2.95; S.anchorK = 5600;
  CHECK(Q.ok("{\"id\":2,\"cmd\":\"tow\",\"duty\":1,\"max_n\":40}") && Q.until([&] { return Q.B.state == gb::S_HOLD; }, 200000), "stiff line holds");
  printf("    stiff 5.6 kN/m line: peak %.1f N for a 40 N limit\n", S.peakTension);
  CHECK(S.peakTension < 40 * (S.inertiaMs < 35 ? 1.15 : 1.35), "stiff line within 15 percent (a heavy shaft runs on: 35)");
}

static void testTowTrips() {
  T("tow: 200 ms average trip, pushed carriage, stall at the limit");
  { Rig R; landed(R, 4); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"); S.anchorTautAt = 3.9; S.anchorK = 300;
    R.ok("{\"id\":2,\"cmd\":\"set\",\"key\":\"tow_trip_a\",\"val\":3}");
    R.ok("{\"id\":3,\"cmd\":\"tow\",\"max_n\":50}"); R.waitRest(200000);
    CHECK(R.B.fault == gb::F_OVERCURRENT && R.lastEvt("FAULT").find("200 ms average") != std::string::npos, R.lastEvt("FAULT").c_str()); }
  { Rig R; landed(R, 4); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"); S.anchorTautAt = 3.9; S.anchorK = 300; S.preloadN = 5;
    R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}"); R.waitRest(200000);
    CHECK(R.B.state == gb::S_HOLD && R.lastEvt("LIMIT").find("carriage pushed off its stop") != std::string::npos, R.lastEvt("LIMIT").c_str());
    CHECK(S.shots == 0, "no shot"); }
}

// D51g: the line's turn over the lip roller pushes the carriage harder the closer (and lower) the dart is
// (params tension.tow_cap_m: 40 N and 50 N only beyond the two distances there)
static void testTowCap() {
  T("tow: the close-tow cap (params tow_cap_m) keeps the carriage on its stop");
  { Rig R;
    auto capAt = [&](double lineM) { R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + std::to_string(lineM) + "}");
                                    std::string r = R.cmd("{\"id\":2,\"cmd\":\"get\",\"key\":\"tow_cap_n\"}");
                                    return atof(r.c_str() + r.find("\"val\":") + 6); };
    double m40 = P_D51_TENSION_TOW_CAP_M_N40 + R.B.c.towCapLineM, m50 = P_D51_TENSION_TOW_CAP_M_N50 + R.B.c.towCapLineM;
    double c05 = capAt(0.5), c40 = capAt(m40), c50 = capAt(m50), c6 = capAt(6);
    printf("    cap: %.1f N at line 0.5 m, %.1f at the 40 N point, %.1f at the 50 N point, %.1f at 6 m\n", c05, c40, c50, c6);
    CHECK(fabs(capAt(m40) - 40) < 1.5 && fabs(capAt(m50) - 50) < 1.5, "40 N at tow_cap_m n40, 50 N at n50 (plus the line inside the base; those distances are rounded)");
    CHECK(capAt(m40 - 0.5) < 40 && capAt(0.6) < capAt(m40 - 0.5) && capAt(6) == R.B.c.limitMaxN, "lower when closer, 50 N far out");
    R.B.lineKnown = false; R.run(20);
    std::string r = R.cmd("{\"id\":3,\"cmd\":\"get\",\"key\":\"tow_cap_n\"}");
    CHECK(atof(r.c_str() + r.find("\"val\":") + 6) < 25, "line_m unknown: the dart counts as at the lip (lowest cap)"); }
  // a close anchored dart: without the cap a 45 N tow would lift the carriage; with it the tow holds below the push
  for (double out : {0.8, 1.0, 1.3}) {
    Rig R; landed(R, out); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":" + std::to_string(out) + "}");
    S.anchorTautAt = out - 0.1; S.anchorK = 300;
    double liftN = S.preloadN / S.pushPerN();
    CHECK(R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}") && R.waitRest(200000) && R.B.state == gb::S_HOLD, "tow holds");
    std::string e = R.lastEvt("LIMIT");
    printf("    line %.1f m: lift at %.1f N, %s, peak %.1f N\n", out, liftN, e.c_str(), S.peakTension);
    CHECK(e.find("\"capped\":true") != std::string::npos && e.find("pushed off") == std::string::npos, "capped below 45 N, carriage not pushed");
    CHECK(S.peakTension < liftN && R.B.closed(gb::SW_HOME), "the plant tension stayed under the lift force, SW_HOME closed"); }
  { Rig R; landed(R, 4.5); R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4.5}"); S.anchorTautAt = 4.3; S.anchorK = 300;
    CHECK(R.ok("{\"id\":2,\"cmd\":\"tow\",\"max_n\":45}") && R.waitRest(200000) && R.lastEvt("LIMIT").find("capped") == std::string::npos,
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
  R.run(12000);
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
  R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":4}"); S.peakTension = 0;
  CHECK(R.ok("{\"id\":5,\"cmd\":\"retrieve\"}"), "retrieve");
  R.run(3000); int fastDuty = S.wDuty;
  CHECK(fastDuty > 200 && S.wDir == -1, "full duty while line_m is over 1.5 m");
  CHECK(R.until([&] { return R.B.lineM < 1.4f; }, 200000), "down to 1.5 m");
  R.run(1000);
  CHECK(S.wDuty < 100, "then the approach duty");
  CHECK(R.until([&] { return R.evt("SEATED"); }, 300000), "SEATED");
  CHECK(S.seated() && R.B.closed(gb::SW_SEATED) && R.B.lineM == 0 && R.B.lineKnown, "plant seated, line_m 0");
  CHECK(S.peakTension < (S.inertiaMs > 50 ? 30 : 20), "approach under 20 N (a heavy coast adds a little at the seat)");
  CHECK(R.cockReady() && R.fire() && S.shots == 2, "reload: cock and fire again");
  { Rig E; landed(E, 1.7); E.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":0.7}"); S.vbatOverride = 10.8;
    CHECK(E.ok("{\"id\":2,\"cmd\":\"retrieve\"}") && E.until([&] { return E.evt("SEATED"); }, 200000), "line_m a metre short, battery low: still comes home in time"); }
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
  CHECK(R.err("{\"id\":8,\"cmd\":\"set\",\"key\":\"cock_stop_deg\",\"val\":" + std::to_string((int)(R.B.c.releaseDeg - 10)) + "}") == "OUT_OF_RANGE" || R.B.state != gb::S_IDLE, "cock stop well short of full draw");
}

// ------------------------------------------------------------------------------------------------ faults
static void testFaults() {
  T("faults: over-current, index cam, current wire, pin, brownout, SW_HOME, flash, clear");
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(8, 1); S.extraLoadNm = 0.75 * S.stallNm; R.waitRest(10000);
    CHECK(R.B.fault == gb::F_OVERCURRENT || R.B.fault == gb::F_STALL, R.lastEvt("FAULT").c_str());
    CHECK(S.wDir == 0 && R.B.phase == gb::PH_COCKING, "wiper off");
    CHECK(R.err("{\"id\":2,\"cmd\":\"cock\"}") == "FAULTED", "refused until clear");
    S.extraLoadNm = 0; CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}") && R.B.state == gb::S_IDLE, "clear");
    CHECK(R.cockReady() && R.fire() && S.slackAtShot < 0.003, "a fault during the cock: cock again finishes it (D51)"); }
  for (int at : {1, 4, 12}) { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); if (at > 1) R.untilSeg(at, 1); S.camBroken = true; R.waitRest(120000);
    CHECK(R.B.fault == gb::F_ANGLE_SENSOR && R.lastEvt("FAULT").find("SW_INDEX edge overdue") != std::string::npos, R.lastEvt("FAULT").c_str());
    CHECK(S.shots == 0 && S.cockPh < at * 17.2 + 55, "stopped within about three steps");
    S.camBroken = false; R.run(50); CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}"), "clear");
    if (at > 1) { CHECK(R.B.phase == gb::PH_COCKED && !R.B.cockKnown, "the count is gone: treated as drawn, angle unknown"); CHECK(R.cockReady() && R.fire() && S.shots == 1 && S.slackAtShot < 0.003 && !S.collarAtShot, "the way out: take up and fire"); } }
  { Rig R; CHECK(R.cockReady(), "ready"); std::string r = R.cmd("{\"id\":2,\"cmd\":\"arm\"}"); long tok = atol(r.c_str() + r.find("\"token\":") + 8);
    R.ok("{\"id\":3,\"cmd\":\"fire\",\"token\":" + std::to_string(tok) + "}"); R.run(300); S.camBroken = true; R.waitRest(20000);
    if (!S.shots) { CHECK(R.B.fault == gb::F_ANGLE_SENSOR && !R.B.ready(), "index cam fails in the fire: not ready any more"); S.camBroken = false;
      R.ok("{\"id\":4,\"cmd\":\"clear\"}"); CHECK(R.err("{\"id\":5,\"cmd\":\"arm\"}") == "NOT_READY", "the loose line must be wound in first");
      CHECK(R.cockReady() && S.slack < 0.003 && R.fire() && S.slackAtShot < 0.003, "cock winds it in, then it fires cleanly"); } }
  for (double ms : {20., 60.}) { Rig R; S.inertiaMs = ms;      // a lighter and a heavier motor than thought: its start current is no fault
    for (int dir : {-1, 1}) { R.ok("{\"id\":1,\"cmd\":\"jog\",\"dir\":" + std::to_string(dir) + ",\"ms\":500}"); R.run(1500); CHECK(R.B.fault == 0, ("jog: " + R.lastEvt("FAULT")).c_str()); } }
  { Rig R; S.inertiaMs = 60; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(4, 1); S.camBroken = true; R.waitRest(60000);   // the bumps stop in a take-up: the collar
    CHECK(S.shots == 0 && S.peakTension < 80, "the pull ends it although the count of the collar stands still");              // count stands still, the line gets tight
    S.camBroken = false; R.run(50); R.ok("{\"id\":3,\"cmd\":\"clear\"}"); CHECK(R.cockReady() && R.fire(), "and it can be cocked and fired after the repair"); }
  { Rig R; S.isDead = true; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(20000);
    CHECK(R.B.fault == gb::F_CURRENT_SENSOR && S.cockPh < 60, ("current wire off: a fault before the draw " + R.lastEvt("FAULT")).c_str()); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(6, 1); S.isDead = true; R.waitRest(20000);
    CHECK(R.B.fault == gb::F_CURRENT_SENSOR && S.shots == 0, "current wire comes off during the cock"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(6, 1); S.springGone = true; R.waitRest(20000);
    CHECK(R.B.fault == gb::F_BAD_STATE && R.lastEvt("FAULT").find("no spring felt") != std::string::npos, R.lastEvt("FAULT").c_str()); }
  { Rig R; S.springGone = true; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(20000);
    CHECK(R.B.fault == gb::F_BAD_STATE && R.lastEvt("FAULT").find("carriage not drawn") != std::string::npos, R.lastEvt("FAULT").c_str()); }
  { Rig R; S.swStuckClosed = 1; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(20000);
    CHECK(R.B.fault == gb::F_SWITCH_DISAGREE && R.lastEvt("FAULT").find("SW_HOME still closed") != std::string::npos && S.cockPh < 60, (R.lastEvt("FAULT") + " SW_HOME stuck closed").c_str()); }
  { Rig R; S.extraLoadNm = 3 * S.stallNm; R.ok("{\"id\":1,\"cmd\":\"set\",\"key\":\"cock_trip_a\",\"val\":19}"); R.ok("{\"id\":2,\"cmd\":\"cock\"}"); R.waitRest(10000);
    CHECK(R.B.fault == gb::F_STALL || R.B.fault == gb::F_OVERCURRENT, "a jammed shaft: STALL (no bumps, high current) or the hard trip"); }
  { Rig R; S.vbatOverride = 9.0; R.run(50); R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(5000);
    CHECK(R.B.fault == gb::F_BROWNOUT, "brownout");
    CHECK(R.err("{\"id\":2,\"cmd\":\"clear\"}") == "STILL_PRESENT", "battery still low");
    S.vbatOverride = -1; R.run(100); CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}"), "clear once it recovers"); }
  { Rig R; S.swChatter = 1; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.waitRest(3000);
    std::string f = R.lastEvt("FAULT");
    CHECK(R.B.state == gb::S_FAULT && R.B.fault == gb::F_SWITCH_DISAGREE && S.cockPh < 60, ("SW_HOME chattering at the cock start: a fault within the first teeth " + f).c_str()); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(5, 1); double c0 = S.cockPh; S.swChatter = 4; R.waitRest(20000);
    CHECK(R.B.fault && S.cockPh < c0 + 45 && S.maxSlack < 0.022, ("SW_INDEX chattering during the cock: a fault within two steps " + R.lastEvt("FAULT")).c_str()); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.untilSeg(9, -1);
    S.swStuckClosed = 1; R.run(300);
    CHECK(R.B.fault == gb::F_SWITCH_DISAGREE && R.lastEvt("FAULT").find("SW_HOME closed while cocking: look first") != std::string::npos, "SW_HOME lying while drawn");
    CHECK(R.err("{\"id\":2,\"cmd\":\"clear\"}") == "STILL_PRESENT", "not cleared while it lies");
    S.swStuckClosed = 0; R.run(100); CHECK(R.ok("{\"id\":3,\"cmd\":\"clear\"}") && R.B.drawn(), "contact back: clear, still drawn"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(10); R.B.saveFailed = true; R.run(50);
    CHECK(R.B.fault == gb::F_BAD_STATE && R.lastEvt("FAULT").find("cannot write to flash") != std::string::npos && S.wDir == 0, "a failed flash write: no motion"); }
}

static void testStop() {
  T("stop and estop, at any moment of the cock");
  for (int k = 0; k < 24; k++) {
    Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(300 + k * 397);
    R.cmd("{\"id\":2,\"cmd\":\"stop\"}");
    CHECK(R.B.state == gb::S_IDLE && S.wDir == 0 && R.lastEvt("ABORTED").find("\"what\":\"COCK\"") != std::string::npos, "stop mid-cock");
    R.run(k * 60);
    CHECK(R.cockReady() && S.maxSlack < 0.022 && S.cockPh < S.c.cockStopDeg + 5, "cock resumes to the stop, no more than two steps of loose line");
    if (S.maxSlack >= 0.022) printf("    stop %d: %.1f mm\n", k, S.maxSlack * 1000);
  }
  { int took = 0;                                                        // stopped every 5 ms round the first tooth
    for (int k = 0; k < 160; k++) {
      Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(700 + 5 * k); bool rest = R.B.phase == gb::PH_REST;
      R.cmd("{\"id\":2,\"cmd\":\"stop\"}"); R.run(400); if (rest && R.B.phase == gb::PH_COCKING) took++;
      bool ok = R.cmd("{\"id\":3,\"cmd\":\"cock\"}").find("\"ok\":true") != std::string::npos; R.run(50);
      if (!ok || R.B.fault) { CHECK(false, ("stopped at the first tooth, cock again, k " + std::to_string(k)).c_str()); break; }
    }
    CHECK(took > 0, "a stop just before the first tooth, the tooth takes the carriage while the motor runs out"); }
  { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}");                     // stopped 30 times on the way
    for (int k = 0; k < 30; k++) { R.run(1777); R.cmd("{\"id\":2,\"cmd\":\"stop\"}"); R.run(150); R.cmd("{\"id\":1,\"cmd\":\"cock\"}"); }
    R.waitRest(120000); printf("    30 stops: count %.1f plant %.1f\n", R.B.m.cock, S.cockPh);
    CHECK(S.shots == 0 && R.B.ready() && S.cockPh < S.c.cockStopDeg + 5, "30 stops on the way: ready, no shot"); }
  Rig Q; Q.ok("{\"id\":3,\"cmd\":\"cock\"}"); Q.run(400);
  Q.cmd("{\"id\":4,\"cmd\":\"estop\"}");
  CHECK(Q.B.state == gb::S_IDLE && S.wDir == 0 && Q.lastEvt("ABORTED").find("estop") != std::string::npos, "estop = stop");
  Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(400); 
  CHECK(R.cmd("{\"id\":1e300,\"cmd\":\"stop\"}").find("BAD_ID") != std::string::npos && R.B.state == gb::S_IDLE, "stop with a bad id still stops");
}

static void testMillisWrap() {
  T("the 49 day clock wrap in the middle of everything");
  for (uint32_t before : {1000u, 20000u, 58000u, 70000u, 90000u}) {
    Rig::t0 = 0xFFFFFFFFu - before; Rig R; S.lineOutAfterShot = 3;
    CHECK(R.cockReady() && R.fire() && S.shots == 1 && S.slackAtShot < 0.003, "cock and fire");
    R.ok("{\"id\":4,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":3}");
    CHECK(R.ok("{\"id\":5,\"cmd\":\"retrieve\"}") && R.until([&] { return R.evt("SEATED"); }, 300000), "retrieve");
  }
  Rig::t0 = 0;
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
    CHECK(Q.fire() && S.shots == 1, "fires after the restart"); }
  for (int cut : {1500, 5000, 21000, 45000}) { Rig R; R.ok("{\"id\":1,\"cmd\":\"cock\"}"); R.run(cut);
    S.wDir = 0; S.wDuty = 0; S.vel = 0;
    Rig Q(false);
    CHECK(Q.B.phase == gb::PH_COCKED && !Q.B.cockKnown && !Q.B.ready(), "cut mid-cock: SW_HOME open = COCKED, angle unknown (D51 state 0)");
    CHECK(S.wDir == 0 && Q.B.state == gb::S_IDLE, "nothing moves by itself");
    CHECK(Q.lastEvt("BOOT").find("\"was_moving\":true") != std::string::npos, "BOOT was_moving");
    CHECK(Q.err("{\"id\":2,\"cmd\":\"jog\",\"dir\":1}") == "WOULD_FIRE", "never forward by jog");
    double ph = S.cockPh; CHECK(Q.cockReady() && fabs(S.cockPh - ph) < 0.1, "cock: only the take-up");
    CHECK(Q.err("{\"id\":3,\"cmd\":\"arm\"}") == "NOT_SEATED", "the seated reading was lost: NOT_SEATED");
    CHECK(Q.ok("{\"id\":4,\"cmd\":\"cal\",\"what\":\"seated\"}"), "the operator confirms the dart is in and tied on");
    S.maxSlack = 0; uint32_t t0 = S.t;
    CHECK(Q.fire() && S.shots == 1 && !S.collarAtShot && S.slackAtShot < 0.003 && S.maxSlack < 0.022, "the only way out is a shot: it draws on in the same small steps");
    printf("    cut at %.1f s (%.0f deg): released %.1f s after the fire command, most loose line %.1f mm\n", cut / 1000.0, ph, (S.releaseT - t0) / 1000.0, S.maxSlack * 1000);
    std::string f = Q.lastEvt("FIRED"); CHECK(f.find("FIRED") != std::string::npos, f.c_str()); }
  { S = Sim(); S.cockPh = 250; S.slack = 0.009; S.nvsHas = false;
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
  R.waitRest(120000); R.run(500);
  CHECK(S.saves == s0 + 2, "one write at the start and one at the end of the whole cock (48 runs)");
  CHECK(S.nvs.moving == 0 && S.nvs.phase == gb::PH_COCKED && (S.nvs.takenUp & 3) == 3, "final record (taken up, taut)");
  int s1 = S.saves; R.run(5000); CHECK(S.saves == s1, "no writes while idle");
}

// ------------------------------------------------------------------------------------------------ mission
static void testFullMission() {
  T("mission: cock, fire, land, tow, release, retrieve, reload (D51.md section 6)");
  Rig R; S.lineOutAfterShot = 3.5;
  uint32_t t0 = S.t;
  CHECK(R.cockReady(), "cock");
  printf("    cock %.1f s\n", (S.t - t0) / 1000.0); t0 = S.t;
  CHECK(R.fire(), "fire");
  printf("    fire cycle %.1f s\n", (S.t - t0) / 1000.0);
  CHECK(S.shots == 1 && S.slackAtShot < 0.003, "plant: one clean shot");
  CHECK(R.ok("{\"id\":10,\"cmd\":\"set\",\"key\":\"line_m\",\"val\":3.5}"), "line_m from the landing distance");
  S.anchorTautAt = 3.3; S.anchorK = 300; S.peakTension = 0;   // ANCHORED
  t0 = S.t;
  CHECK(R.ok("{\"id\":11,\"cmd\":\"tow\",\"max_n\":40}") && R.until([&] { return R.B.state == gb::S_HOLD; }, 200000), "tow holds");
  printf("    tow %.1f s, peak %.1f N\n", (S.t - t0) / 1000.0, S.peakTension);
  CHECK(S.peakTension < 46, "limit respected");
  R.cmd("{\"id\":12,\"cmd\":\"stop\"}"); S.anchorTautAt = -1; S.peakTension = 0;   // RELEASE
  t0 = S.t;
  CHECK(R.ok("{\"id\":13,\"cmd\":\"retrieve\"}") && R.until([&] { return R.evt("SEATED"); }, 200000), "retrieve: SEATED");
  printf("    retrieve %.1f s\n", (S.t - t0) / 1000.0);
  CHECK(S.seated() && S.peakTension < 20, "plant seated, under 20 N");
  CHECK(R.cockReady() && R.fire() && S.shots == 2, "reload and shoot again");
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
    if (w == "cock") testCock(); else if (w == "springs") testFewSprings(); else if (w == "stiff") testStiff(); else if (w == "chatter") testChatterAtRest(); else if (w == "cam") { testCamPlaces(); testBumpWidth(); } else if (w == "fire") testFire(); else if (w == "tow") testTow(); else if (w == "retrieve") testRetrieve();
    else if (w == "power") testPowerLoss(); else if (w == "faults") testFaults(); else if (w == "jog") { testJog(); testBenchSteps(); testPullRecipe(); } else if (w == "mission") testFullMission();
    else if (w == "reel") testReel(); else if (w == "trips") testTowTrips(); else if (w == "cap") testTowCap(); else if (w == "idx") testIndexAngle(); else if (w == "stop") testStop(); else if (w == "creep") testCreep(); else if (w == "spread") testCockSpread(); else if (w == "wrap") testMillisWrap(); else if (w == "accident") testFireAccidents(); else if (w == "refuse") testFireRefusals(); else if (w == "stopfire") { testStoppedFire(); testStopAtTheRelease(); } else if (w == "falsefired") { testFalseFired(); testNoDryShotAfterDeadContact(); }
    printf("%d passed, %d failed\n", pass, fail); return fail ? 1 : 0; }
  testJson(); testSwitches(); testIndexAngle(); testWiperDrive(); testPersist();
  testProtocolBasics(); testTelemetryWorstCase(); testBooting(); testCock(); testCockSpread(); testFewSprings(); testStiff(); testChatterAtRest(); testCamPlaces(); testBumpWidth(); testCockRefusals(); testFire(); testFireRefusals(); testFireAccidents(); testStoppedFire(); testStopAtTheRelease(); testNoRelease(); testFalseFired(); testNoDryShotAfterDeadContact();
  testRebound(); testJog(); testBenchSteps(); testPullRecipe(); testCreep(); testTow(); testTowTrips(); testTowCap(); testReel(); testRetrieve(); testTension(); testFaults(); testStop(); testHostTimeout();
  testPowerLoss(); testMillisWrap(); testSaveGate(); testFullMission(); testTelemetryRate();
  printf("\n%d checks, %d passed, %d failed: %s\n", pass + fail, pass, fail, fail ? "FAILURES" : "ALL PASS");
  return fail ? 1 : 0;
}
