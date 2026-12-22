// basesim: firmware-in-the-loop simulator of the GrappStar BASE station.
//
// Runs the REAL base firmware logic (firmware/base/grappstar_base/base_logic.h) against the firmware's own physics
// model (firmware/base/test/sim.h) in real time (or faster with --speed) and speaks the C1 JSON-lines protocol on
// stdin/stdout, or on a pseudo terminal with --pty, exactly like the ESP32 USB port. See README.md.
//
// The glue copies what the sketch (grappstar_base.ino) and the firmware PC tests (test/test_base.cpp, struct Rig) do:
// 5 ms tick, saveAck with the flash write acknowledged 20 ms later, HELLO at start, reply first then the events the
// command raised, telemetry when B.telDue() says so.
//
// Lines starting with "#sim " never reach the firmware; they control the scenario (README.md).
// Builds against the base-3.x firmware (one wiper motor, launch train and winch drum; base/spec/D51.md v3).
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>
#include <string>
#include <vector>

#include "sim.h"

Sim S;

namespace {

gb::Base B;
int outFd = 1;
bool ptyMode = false;
unsigned long dropped = 0;
int dryFiresTotal = 0;
volatile sig_atomic_t quit = 0;

void onSignal(int) { quit = 1; }

// write one whole line (or nothing, in pty mode when nobody reads: like the sketch dropping telemetry)
void writeLine(const std::string& s, bool limit = true) {
  if (limit && s.size() > (size_t)gb::JSON_MAX_LINE) { dropped++; return; }   // the sketch never sends a line over 256 bytes
  std::string l = s + "\n";
  size_t off = 0;
  while (off < l.size()) {
    ssize_t n = write(outFd, l.data() + off, l.size() - off);
    if (n > 0) { off += (size_t)n; continue; }
    if (n < 0 && errno == EINTR) continue;
    if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
      if (off == 0) { dropped++; return; }                  // nothing written: drop the line
      struct pollfd p = {outFd, POLLOUT, 0}; poll(&p, 1, 50); continue;   // half written: finish it
    }
    if (!ptyMode) { quit = 1; return; }                     // stdout closed (EPIPE): the client went away
    dropped++; return;
  }
}

void flushEvents() {
  for (auto& l : S.out) writeLine(l);
  S.out.clear();
  if (S.dryFires) { dryFiresTotal += S.dryFires; S.dryFires = 0; }
}

// one 5 ms tick, exactly as test_base.cpp Rig::tick
void tick() {
  S.step(5); B.tick(S.t);
  if (S.saveSeq != B.saveDoneSeq && (int32_t)(S.t - S.saveT) >= 20) B.saveDoneSeq = S.saveSeq;   // NVS write done
  flushEvents();
  if (B.telDue(S.t)) { char tel[300]; B.telemetry(tel, sizeof tel); writeLine(tel); }
}

// ------------------------------------------------------------------------------------------------ scenario control
struct Field { const char* name; char kind; void* p; };   // kind: d double, b bool, i int, h uint16, U uint32
std::vector<Field> fields() {
  return {
      {"dartIn", 'b', &S.dartIn}, {"slack", 'd', &S.slack}, {"lineOut", 'd', &S.lineOut}, {"onSpool", 'd', &S.onSpool},
      {"anchorTautAt", 'd', &S.anchorTautAt}, {"anchorK", 'd', &S.anchorK}, {"snagAt", 'd', &S.snagAt},
      {"dragN", 'd', &S.dragN}, {"looseEnd", 'b', &S.looseEnd}, {"lineOutAfterShot", 'd', &S.lineOutAfterShot},
      {"loose", 'd', &S.loose}, {"looseAfterShot", 'd', &S.looseAfterShot},
      {"extraLoadNm", 'd', &S.extraLoadNm}, {"searBroken", 'b', &S.searBroken}, {"camBroken", 'b', &S.camBroken},
      {"springGone", 'b', &S.springGone}, {"isDead", 'b', &S.isDead}, {"isIdleV", 'd', &S.isIdleV},
      {"swStuckClosed", 'h', &S.swStuckClosed}, {"swStuckOpen", 'h', &S.swStuckOpen}, {"swChatter", 'h', &S.swChatter},
      {"vbatOverride", 'd', &S.vbatOverride}, {"vbat0", 'd', &S.vbat0}, {"vbatWired", 'b', &S.vbatWired},
      {"reboundMs", 'U', &S.reboundMs}, {"inertiaMs", 'd', &S.inertiaMs}, {"n0rpm", 'd', &S.n0rpm},
      {"cockMaxNm", 'd', &S.cockMaxNm}, {"rotorDragNm", 'd', &S.rotorDragNm}, {"preloadN", 'd', &S.preloadN},
      {"pushFrac", 'd', &S.pushFrac},
  };
}

void simErr(const char* fmt, const char* a) { fprintf(stderr, "basesim: "); fprintf(stderr, fmt, a); fprintf(stderr, "\n"); }

bool setField(const char* name, const char* val) {
  char* end = nullptr; double v = strtod(val, &end);
  if (!strcmp(val, "true") || !strcmp(val, "on")) v = 1; else if (!strcmp(val, "false") || !strcmp(val, "off")) v = 0;
  else if (!end || end == val || *end) { simErr("bad value '%s'", val); return false; }
  for (auto& f : fields()) if (!strcmp(f.name, name)) {
    switch (f.kind) {
      case 'd': *(double*)f.p = v; break;
      case 'b': *(bool*)f.p = v != 0; break;
      case 'i': *(int*)f.p = (int)v; break;
      case 'h': *(uint16_t*)f.p = (uint16_t)(int)v; break;
      case 'U': *(uint32_t*)f.p = (uint32_t)v; break;
    }
    return true;
  }
  simErr("unknown sim field '%s'", name);
  return false;
}

// one line of at most 256 bytes, shaped as an event so BaseClient passes it on (wait_event("SIM"))
void dump() {
  char b[300];
  snprintf(b, sizeof b,
           "{\"evt\":\"SIM\",\"sim\":{\"t\":%u,\"dart_in\":%s,\"line_out\":%.3f,\"on_spool\":%.2f,\"seated\":%s,\"tension_n\":%.2f,"
           "\"peak_n\":%.1f,\"shots\":%d,\"cock_ph\":%.1f,\"wiper_deg\":%.0f,\"clutch\":%.2f,\"slack\":%.3f,\"loose\":%.3f,"
           "\"slack_at_shot\":%.4f,\"dry_fires\":%d}}",
           (unsigned)S.t, S.dartIn ? "true" : "false", S.lineOut, S.onSpool, S.seated() ? "true" : "false", S.tension(),
           S.peakTension, S.shots, S.cockPh, S.wiperDeg, S.clutch, S.slack, S.loose, S.slackAtShot, dryFiresTotal);
  writeLine(b, false);
}

// a dart in the carriage (the operator loads one): line straight from the top pulley to the tail
void loadDart() { S.dartIn = true; S.slack = 0; S.lineOut = 0; S.loose = 0; S.looseEnd = false; }
// the dart out on the line at m metres (lying free unless anchored)
void dartOut(double m) { S.onSpool -= m - (S.dartIn ? 0 : S.lineOut); S.dartIn = false; S.lineOut = m; S.loose = 0; S.slack = 0; }

void simCommand(const char* rest) {
  char a[64] = "", b[64] = "", c[64] = "";
  int n = sscanf(rest, "%63s %63s %63s", a, b, c);
  if (n < 1) return;
  if (!strcmp(a, "anchor") && n >= 2) { setField("anchorTautAt", b); return; }
  if (!strcmp(a, "free")) { S.anchorTautAt = -1; S.snagAt = -1; return; }
  if (!strcmp(a, "snag") && n >= 2) { setField("snagAt", b); return; }
  if (!strcmp(a, "flight") && n >= 2) { setField("lineOutAfterShot", b); return; }
  if (!strcmp(a, "load")) { loadDart(); return; }
  if (!strcmp(a, "unload")) { S.dartIn = false; S.lineOut = 0; S.slack = 0; S.looseEnd = true; return; }
  if (!strcmp(a, "out") && n >= 2) { char* e = nullptr; double m = strtod(b, &e); if (e && e != b && !*e && m >= 0) dartOut(m); else simErr("bad value '%s'", b); return; }
  if ((!strcmp(a, "set") || !strcmp(a, "fault")) && n >= 3) { setField(b, c); return; }
  if (!strcmp(a, "dump")) { dump(); return; }
  simErr("unknown #sim command '%s'", rest);
}

// ------------------------------------------------------------------------------------------------ line input
struct LineIn {
  char line[gb::JSON_MAX_LINE + 2]; int len = 0; bool over = false;
  std::string raw;                                    // the whole line, also when too long (for "#sim ")
};

void handleLine(LineIn& L) {
  if (L.raw.compare(0, 5, "#sim ") == 0 || L.raw == "#sim") { simCommand(L.raw.c_str() + 4); return; }
  char rep[300];
  if (L.over) snprintf(rep, sizeof rep, "{\"id\":null,\"ok\":false,\"err\":\"TOO_LONG\"}");
  else { L.line[L.len] = 0; B.handleLine(L.line, L.len, rep, sizeof rep); }
  writeLine(rep);                                     // the reply first, then any event the command raised
  flushEvents();
}

void feed(LineIn& L, const char* buf, ssize_t n) {
  for (ssize_t i = 0; i < n; i++) {
    char ch = buf[i];
    if (ch == '\n' || ch == '\r') {
      if (L.len > 0 || L.over) handleLine(L);
      L.len = 0; L.over = false; L.raw.clear();
      continue;
    }
    if (L.raw.size() < 4096) L.raw += ch;
    if (L.len < gb::JSON_MAX_LINE) L.line[L.len++] = ch; else L.over = true;
  }
}

double wallMs() { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec * 1000.0 + ts.tv_nsec / 1e6; }

void usage() {
  fprintf(stderr,
          "usage: basesim [--speed X] [--pty] [--dart-out M | --no-dart] [--anchor-taut-at M] [--snag-at M] [--flight M]\n"
          "               [--creep-hold S]\n"
          "  C1 JSON lines on stdin/stdout (or on a pty with --pty: its path is printed on stderr).\n"
          "  Lines starting with '#sim ' control the scenario: anchor M | free | snag M | flight M | load | unload |\n"
          "  out M | set NAME VAL | fault NAME VAL | dump. See README.md.\n");
}

}  // namespace

int main(int argc, char** argv) {
  double speed = 1.0, dartAt = -1.0, anchor = -1.0, snag = -1.0, flight = -1.0, creepHold = -1.0; bool noDart = false;
  for (int i = 1; i < argc; i++) {
    std::string a = argv[i];
    auto val = [&](double* d) { if (i + 1 >= argc) { usage(); exit(2); } *d = atof(argv[++i]); };
    if (a == "--speed") val(&speed);
    else if (a == "--dart-out") val(&dartAt);
    else if (a == "--no-dart") noDart = true;
    else if (a == "--anchor-taut-at") val(&anchor);
    else if (a == "--snag-at") val(&snag);
    else if (a == "--flight") val(&flight);
    else if (a == "--creep-hold") val(&creepHold);   // the creep deadman in simulated s (a fast sim, a real-time client)
    else if (a == "--pty") ptyMode = true;
    else if (a == "-h" || a == "--help") { usage(); return 0; }
    else { usage(); return 2; }
  }
  if (!(speed > 0 && speed <= 1000)) { fprintf(stderr, "basesim: --speed must be in (0, 1000]\n"); return 2; }
  signal(SIGPIPE, SIG_IGN); signal(SIGINT, onSignal); signal(SIGTERM, onSignal); signal(SIGHUP, onSignal);

  int inFd = 0, slaveFd = -1;
  if (ptyMode) {
    int m = posix_openpt(O_RDWR | O_NOCTTY);
    if (m < 0 || grantpt(m) || unlockpt(m)) { perror("basesim: pty"); return 1; }
    const char* name = ptsname(m);
    if (!name) { perror("basesim: ptsname"); return 1; }
    // keep our own slave open: the master then never sees a hang-up while no client has the port open
    slaveFd = open(name, O_RDWR | O_NOCTTY);
    if (slaveFd < 0) { perror("basesim: open slave"); return 1; }
    struct termios t; tcgetattr(slaveFd, &t); cfmakeraw(&t); tcsetattr(slaveFd, TCSANOW, &t);
    fcntl(m, F_SETFL, fcntl(m, F_GETFL) | O_NONBLOCK);
    inFd = outFd = m;
    fprintf(stderr, "%s\n", name); fflush(stderr);
  }

  // ---- the rig (test_base.cpp Rig): fresh sim, firmware config copied into the sim, saveAck, begin, restore.
  // The firmware defaults (params.py) match the simulated motor and winch, as on a calibrated bench.
  S = Sim();
  S.c = B.c;
  if (noDart) { S.dartIn = false; S.lineOut = 0; S.looseEnd = true; }
  else if (dartAt >= 0) dartOut(dartAt);
  S.anchorTautAt = anchor; S.snagAt = snag;
  if (flight > 0) S.lineOutAfterShot = flight;
  if (creepHold > 0) B.c.creepHoldMs = (uint32_t)(creepHold * 1000);
  B.io = simIo();
  B.saveAck = true;
  B.w.c.ampsPerVolt = (float)S.isAmpsPerVolt;
  B.restoreTun(nullptr);
  B.begin(S.t);
  B.restore(nullptr);
  {
    char hello[160];
    snprintf(hello, sizeof hello, "{\"evt\":\"HELLO\",\"fw\":\"%s\",\"reset\":\"POWERON\",\"pwm\":true}", GB_FW_VERSION);
    writeLine(hello);
  }
  // the switches settle and the firmware decides what it knows (BOOT); runs silently before the link is served
  for (int i = 0; i < 20; i++) { S.step(5); B.tick(S.t); if (S.saveSeq != B.saveDoneSeq && (int32_t)(S.t - S.saveT) >= 20) B.saveDoneSeq = S.saveSeq; }
  flushEvents();                                      // BOOT

  LineIn L, Lstd;                                     // pty lines, stdin lines (stdin is also read in pty mode)
  bool stdinOpen = true;
  double w0 = wallMs(); uint32_t t0 = S.t;
  while (!quit) {
    double target = t0 + (wallMs() - w0) * speed;     // sim ms that should have elapsed
    int n = 0;
    while (S.t + 5 <= target && !quit) {
      tick();
      if (++n >= 2000) { w0 = wallMs(); t0 = S.t; break; }   // could not keep up: slip instead of bursting forever
    }
    double waitSim = (S.t + 5) - (t0 + (wallMs() - w0) * speed);
    double waitMs = waitSim / speed; if (waitMs < 0) waitMs = 0; if (waitMs > 50) waitMs = 50;
    struct pollfd p[2]; int np = 0;
    int idxIn = -1, idxStd = -1;
    if (ptyMode) { p[np] = {inFd, POLLIN, 0}; idxIn = np++; if (stdinOpen) { p[np] = {0, POLLIN, 0}; idxStd = np++; } }
    else if (stdinOpen) { p[np] = {0, POLLIN, 0}; idxStd = np++; }
    struct timespec ts = {(time_t)(waitMs / 1000), (long)((waitMs - (long)(waitMs / 1000) * 1000) * 1e6)};
    int r = ppoll(p, np, &ts, nullptr);
    if (r < 0) { if (errno == EINTR) continue; perror("basesim: poll"); break; }
    char buf[1024];
    if (idxIn >= 0 && (p[idxIn].revents & POLLIN)) {
      ssize_t k = read(inFd, buf, sizeof buf);
      if (k > 0) feed(L, buf, k);
    }
    if (idxStd >= 0 && (p[idxStd].revents & (POLLIN | POLLHUP | POLLERR))) {
      ssize_t k = read(0, buf, sizeof buf);
      if (k > 0) feed(Lstd, buf, k);
      else if (k == 0 || (k < 0 && errno != EINTR && errno != EAGAIN)) {
        stdinOpen = false;
        if (!ptyMode) break;                          // stdio mode: the client closed our stdin
      }
    }
  }
  if (slaveFd >= 0) close(slaveFd);
  if (dryFiresTotal) fprintf(stderr, "basesim: WARNING %d dry fire(s): the spring released with no dart in the carriage\n", dryFiresTotal);
  if (S.collarAtShot) fprintf(stderr, "basesim: WARNING %d shot(s) with the drum clutched in (the line would jerk)\n", S.collarAtShot);
  return 0;
}
