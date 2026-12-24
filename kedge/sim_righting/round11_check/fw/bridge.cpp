// The dart's REAL program (firmware/dart/kedge_dart/kedge_logic.h, included unchanged) compiled to WebAssembly, so that it can drive the
// simulated dart. No Arduino: the header is plain C++. This file only passes numbers in and out. Build: ./build.sh
#include <stddef.h>
#include <stdint.h>
#include <stdarg.h>
#include LOGIC
extern "C" {
int strcmp(const char* a, const char* b) { while (*a && *a == *b) { a++; b++; } return (unsigned char)*a - (unsigned char)*b; }
size_t strlen(const char* s) { size_t n = 0; while (s[n]) n++; return n; }
char* strncpy(char* d, const char* s, size_t n) { size_t i = 0; for (; i < n && s[i]; i++) d[i] = s[i]; for (; i < n; i++) d[i] = 0; return d; }
void* memset(void* p, int c, size_t n) { char* q = (char*)p; for (size_t i = 0; i < n; i++) q[i] = (char)c; return p; }
void* memcpy(void* d, const void* s, size_t n) { char* a = (char*)d; const char* b = (const char*)s; for (size_t i = 0; i < n; i++) a[i] = b[i]; return d; }
int memcmp(const void* a, const void* b, size_t n) { const unsigned char *x = (const unsigned char*)a, *y = (const unsigned char*)b; for (size_t i = 0; i < n; i++) if (x[i] != y[i]) return x[i] - y[i]; return 0; }
// just enough of snprintf for the event lines: %s %d %lu %.Nf %%
int snprintf(char* b, size_t n, const char* f, ...) {
  va_list ap; va_start(ap, f); size_t k = 0; auto put = [&](char c) { if (k + 1 < n) b[k] = c; k++; };
  for (; *f; f++) {
    if (*f != '%') { put(*f); continue; }
    f++; int prec = 0; while (*f == '.' || (*f >= '0' && *f <= '9')) { if (*f >= '0' && *f <= '9') prec = *f - '0'; f++; }
    if (*f == '%') { put('%'); continue; }
    if (*f == 's') { const char* s = va_arg(ap, const char*); while (s && *s) put(*s++); continue; }
    double v = 0; if (*f == 'l') { f++; if (*f == 'l') f++; v = (double)va_arg(ap, long); } else if (*f == 'd' || *f == 'u') v = va_arg(ap, int); else if (*f == 'f') v = va_arg(ap, double);
    if (v < 0) { put('-'); v = -v; }
    double r = 0.5; for (int i = 0; i < prec; i++) r /= 10; v += r;
    unsigned long long w = (unsigned long long)v; char t[24]; int m = 0; do { t[m++] = '0' + w % 10; w /= 10; } while (w); while (m) put(t[--m]);
    if (prec) { put('.'); double fr = v - (double)(unsigned long long)v; for (int i = 0; i < prec; i++) { fr *= 10; int d = (int)fr; put('0' + d); fr -= d; } }
  }
  if (n) b[k < n ? k : n - 1] = 0; va_end(ap); return (int)k;
}
}
using namespace kedge;
static float gMa = 0, gV = 8; static int gDir[4], gDuty[4];
extern "C" void js_log(const char* s, int n);
static void setM(int m, int d, int du) { gDir[m] = d; gDuty[m] = du; }
static float curMa() { return gMa; }
static float railV() { return gV; }
static void lg(const char* s) { js_log(s, (int)strlen(s)); }
alignas(16) static char mem[sizeof(Kedge)];
static Kedge* K = nullptr;
inline void* operator new(size_t, void* p) noexcept { return p; }
#define X extern "C" __attribute__((visibility("default")))
X void fw_init() { for (int i = 0; i < 4; i++) gDir[i] = gDuty[i] = 0; gMa = 0; memset(mem, 0, sizeof mem); K = new (mem) Kedge(); K->io.setMotor = setM; K->io.current_mA = curMa; K->io.rail_V = railV; K->io.log = lg; K->io.setVideo = nullptr; }
X void fw_imu(unsigned now, float ax, float ay, float az) { float q[4] = {1, 0, 0, 0}, a[3] = {ax, ay, az}; K->imuOk = true; K->imuSample(now, q, a); }
X void fw_tick(unsigned now, float ma, float v) { gMa = ma; gV = v; K->tick(now); }
X int fw_auto(unsigned now) { const char* e = K->startAuto(now); if (e) lg(e); return e != nullptr; }
X int fw_dir(int m) { return gDuty[m] ? gDir[m] : 0; }
X int fw_seq() { return K->seq; }
X int fw_fault() { return K->fault; }
X int fw_moves() { return K->rightN; }
X int fw_inv() { return K->rightInv; }
X float fw_tilt() { return K->tiltDeg(); }
X void fw_set(int which, float v) {   // only the knobs that a variant run changes; the defaults are the program's own
  Tuning& t = K->tu;
  switch (which) { case 0: t.legOutMaxMs = (uint32_t)v; break; case 1: t.rightTries = (int)v; break; case 2: t.rightedMaxDeg = v; break; case 3: t.rightAcceptDeg = v; break;
    case 4: t.rollLevelDeg = v; break; case 5: t.legOutStallMa = v; break; case 6: t.legStallMs = (uint32_t)v; break; case 7: t.legOverDeg = v; break; case 8: t.rightInvDeg = v; break; case 9: t.legOverMs = (uint32_t)v; break;
#ifdef V48   // the slope rule of version 4.8
    case 10: t.slopeMaxDeg = v; break; case 11: t.rollTurnDeg = v; break; case 12: t.rollHalf = v; break; case 13: t.rollHoldMs = (uint32_t)v; break; case 14: t.rollRiseDeg = v; break;
#endif
  }
}
