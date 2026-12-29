// KEDGE dart firmware for the v37 dart (also runs v35 and v36)  (Seeed XIAO ESP32S3)
// Control logic lives in kedge_logic.h (unit-tested on a PC: ../test/test_logic.cpp). This file is the hardware glue.
// Full API: ../API.md. Wiring: ../WIRING.md. First flash and tests: ../BENCH_TEST.md.
//
// Motors: DRV#1 A = deploy (both drill pods), DRV#1 B = righting leg, DRV#2 A = BOTH drill motors (the LEFT drill's leads
// are the swapped pair, so the two screws turn opposite ways), DRV#2 B (D6/D7) = not wired. Which way the pods go is set by
// the wiring (cut list 39 / 40), never here (PINS[DEPLOY].sign stays +1).
// v4.1 battery state at rest, optional video power switch on D10. v4.2 deploy guard (depth_limited at 67 % of the drill
// pair stall). v4.3 rights itself first (belly up: leg flip; on a flank: pods out, drills off); keys 4 / $ refused.
// v4.5 (22 Dec 2026, dart v37): the drills are at full speed before their tips touch the ground, and after the pods they
// run on until the tail is back down (5 to 25 s); a tail left in the air ends with the warning tail_up. A pods stall in
// the soil is told from the end stop by the time the pods need with the tail on their tips. v4.6 (22 Dec 2026): the count
// survives pods that slipped on their motor in a hard landing; waits up to 4 s for the attitude sensor. See kedge_logic.h.
//
// Keyboard control, two ways:
//   1. USB:  Arduino Serial Monitor, 115200 baud, "No line ending". Type a key, press Enter (each press runs 1.5 s).
//   2. WiFi: join "KEDGE" (password grappstar), open http://192.168.4.1 . Hold a key or button to run, release to stop.
// Keys:  1 / !  pods down / up (drills swing down)   2 / @  righting leg out (over the nose) / back (fold)
//        3 / #  drill augers in / out          (4 / $ refused: no foot)
//        space or s  STOP ALL   + / -  speed   i  current   b  attitude   z  I2C scan   p  status   f  flight log
//        a  auto-anchor now     r  release now     A  arm / disarm (auto-anchor on landing)     h  help
// Board: "XIAO_ESP32S3", Tools > USB CDC On Boot: Enabled. Pull the power loop plug before plugging in USB.
// Safety (trip, stall, deadman timers, sequences, flight detection) and all I2C (except the z scan) run in their own FreeRTOS task every
// 5 ms under a task watchdog, so a slow web client or a stuck Serial port cannot stop the motors from being stopped.
// Wireless upload: Arduino IDE > Port > network port "kedge" while joined to KEDGE.
#include <Preferences.h>
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <ArduinoOTA.h>
#include <Adafruit_BNO08x.h>
#include <esp_task_wdt.h>
#include <esp_system.h>
#include "kedge_logic.h"
#if !ARDUINO_USB_CDC_ON_BOOT
#error "Set Tools > USB CDC On Boot: Enabled. With it disabled, Serial uses GPIO43/44 = D6/D7 (held low, not wired)."
#endif

using kedge::PINS;
static_assert(PINS[kedge::DEPLOY].gpioA == D0 && PINS[kedge::DEPLOY].gpioB == D1, "deploy pins");
static_assert(PINS[kedge::KICK].gpioA == D2 && PINS[kedge::KICK].gpioB == D3, "leg pins (the old kick channel)");
static_assert(PINS[kedge::DRILLS].gpioA == D8 && PINS[kedge::DRILLS].gpioB == D9, "drill pins");
static_assert(PINS[kedge::FOOT].gpioA == D6 && PINS[kedge::FOOT].gpioB == D7, "D6/D7: not wired, held low");
static_assert(kedge::PIN_SDA_GPIO == D4 && kedge::PIN_SCL_GPIO == D5, "I2C pins");
static_assert(kedge::PIN_VIDEO_GPIO == D10, "video switch pin");
const int PWM_HZ = 20000, PWM_BITS = 8;

// The BNO085 library (SH-2, shtp.c txProcess) repeats a write for ever while the chip does not acknowledge it, and its start
// waits for ever for the product ids of a chip that acknowledges but does not answer. Called from the 5 ms tick that would stop
// every check with the motors on, until the watchdog reset. So: a write is given up after 3 tries, and the start asks no ids.
static int (*bnoLibWrite)(sh2_Hal_t*, uint8_t*, unsigned) = nullptr;
static uint8_t bnoTries = 0; static bool bnoResetSeen = false;
static int bnoWrite(sh2_Hal_t* hal, uint8_t* p, unsigned n) {
  int r = bnoLibWrite(hal, p, n);
  if (r != 0) { bnoTries = 0; return r; }
  if (++bnoTries < 3) return 0;                        // 0 = "try again" for the library
  bnoTries = 0; return -1;                             // an error: the library drops this message and returns
}
static void bnoAsync(void*, sh2_AsyncEvent_t* e) { if (e->eventId == SH2_RESET) bnoResetSeen = true; }
class Bno : public Adafruit_BNO08x {
 public:
  Bno() : Adafruit_BNO08x(-1) {}
  bool wasReset() { bool r = bnoResetSeen; bnoResetSeen = false; return r; }
 protected:
  bool _init(int32_t) override { bnoLibWrite = _HAL.write; _HAL.write = bnoWrite; return sh2_open(&_HAL, bnoAsync, nullptr) == SH2_OK; }
};
Bno bno;
bool inaPresent = false, bnoPresent = false;
float roll = 0, pitch = 0;
float quat[4] = {1, 0, 0, 0}, accV[3] = {0, 0, 0};   // zeros: no tilt before the first real reading
uint32_t lastImuMs = 0, lastQuatMs = 0, lastImuRetry = 0, imuNow = 0;   // imuNow: the tick's time, used for every IMU event
// The web server holds one connection at a time, and one that sends nothing (browsers open spare ones) for 5 s. Meanwhile no STOP
// comes through, and a running step stops itself after 3 s without a request. So such a connection is closed after 1 s.
class Web : public WebServer {
 public:
  Web() : WebServer(80) {}
  void serve() {
    if (_currentStatus == HC_WAIT_READ && !_currentClient.available() && millis() - _statusChange > 1000) _currentClient.stop();
    handleClient();
  }
};
Web web;
kedge::Kedge K;
// v5.0: kept over a restart. The drill motors' rest in flash (also over a pulled plug: it then starts where it was); "launch seen"
// in RTC memory, which keeps through a short restart only, so a check word says whether it can be believed
#ifndef RTC_NOINIT_ATTR
#define RTC_NOINIT_ATTR
#endif
RTC_NOINIT_ATTR uint32_t flightNote;
const uint32_t FLIGHT_NOTE = 0x464C5947;
Preferences prefs;
void hwSaveRest(uint32_t ms) { prefs.putUInt("rest", ms); }
void hwSaveDrillGood(float ma) { prefs.putUInt("dgood", (uint32_t)(ma * 10 + 0.5f)); }
void hwNoteFlight(bool flying) { flightNote = flying ? FLIGHT_NOTE : 0; }
volatile float railCache = -1;
volatile bool linkLostFlag = false;
volatile uint32_t loopBeat = 0; volatile bool otaActive = false;   // web loop heartbeat (watched by the safety task)
uint32_t i2cBad = 0, i2cBadSince = 0, lastBusFix = 0;               // consecutive failed INA219 reads, since when, last bus recovery
const char* resetName = "";
String reply;
SemaphoreHandle_t mtx;                                 // guards K, I2C and the log ring
char ring[8][64]; volatile int ringHead = 0, ringTail = 0;

#if ESP_ARDUINO_VERSION_MAJOR >= 3
void pwmAttach(int pin, int) { ledcAttach(pin, PWM_HZ, PWM_BITS); }
void pwmWrite(int pin, int ch, int duty) { (void)ch; ledcWrite(pin, duty); }
#else
void pwmAttach(int pin, int ch) { ledcSetup(ch, PWM_HZ, PWM_BITS); ledcAttachPin(pin, ch); }
void pwmWrite(int pin, int ch, int duty) { (void)pin; ledcWrite(ch, duty); }
#endif

// DRV8833 slow decay: one input high, the other PWM inverted, so the bridge alternates drive and brake. Supply current
// then goes as duty squared at stall (the logic scales its thresholds that way). Duty 255 = plain DC. Both low = coast.
void hwSetMotor(int m, int dir, int duty) {
  dir *= PINS[m].sign;                                 // -1 only for a gear stage that reverses the part (none on this dart)
  if (duty < 0) duty = 0;
  if (duty > 255) duty = 255;
  pwmWrite(PINS[m].gpioA, 2 * m, dir > 0 ? 255 : dir < 0 ? 255 - duty : 0);
  pwmWrite(PINS[m].gpioB, 2 * m + 1, dir < 0 ? 255 : dir > 0 ? 255 - duty : 0);
}

// ---- INA219, read directly so a failed read is seen (the library returns stale numbers silently).
// 0.1 ohm shunt, 32 V range, PGA /8 (320 mV = 3.2 A), current LSB 0.1 mA (calibration 4096), shunt ADC 4-sample average.
const uint8_t INA_ADDR = 0x40; const uint16_t INA_CAL = 4096, INA_CONFIG = 0x39D7;
bool inaWrite(uint8_t reg, uint16_t v) {
  Wire.beginTransmission(INA_ADDR); Wire.write(reg); Wire.write(v >> 8); Wire.write(v & 0xFF); return Wire.endTransmission() == 0;
}
bool inaRead(uint8_t reg, uint16_t& v) {
  Wire.beginTransmission(INA_ADDR); Wire.write(reg); if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(INA_ADDR, (uint8_t)2) != 2) return false;
  v = (uint16_t)(Wire.read() << 8); v |= (uint16_t)Wire.read(); return true;
}
bool inaInit() { return inaWrite(0x00, INA_CONFIG) && inaWrite(0x05, INA_CAL); }
float hwCurrent() {                                  // tick task, mtx held: NAN = read failed, 9999 = overflow (trips)
  uint16_t bus, r;
  if (!inaRead(0x02, bus) || !inaRead(0x04, r)) { railCache = -1; if (!i2cBad++) i2cBadSince = millis(); return NAN; }
  i2cBad = 0;
  railCache = (bus >> 3) * 0.004f;
  if (bus & 1) return 9999;                          // OVF: shunt over its 3.2 A range, the current register is meaningless
  float ma = (int16_t)r / 10.0f;
  if (ma < -50.f) return NAN;                          // well below zero: VIN+ and VIN- swapped (stall and trip would never fire)
  return ma;
}
float hwRail() { return railCache; }
void hwVideo(bool on) { digitalWrite(kedge::PIN_VIDEO_GPIO, on ? HIGH : LOW); }   // optional switch: HIGH = camera + VTX on
void inaCheckCal() {                                 // 10 Hz: an INA219 that browned out comes back uncalibrated (reads 0 mA)
  uint16_t cal;
  if (inaRead(0x05, cal) && cal != INA_CAL) { inaInit(); hwLog("INA219 lost its setup: re-initialised"); }
}

// A device holding SDA low (reset mid transfer) blocks the bus until power is cycled: clock SCL 9 times and restart
// Wire. Done when the INA219 has failed for 1 s and the BNO085 is silent too, at most every 3 s. About 1 ms.
void busRecover() {
  Wire.end();
  pinMode(kedge::PIN_SDA_GPIO, INPUT_PULLUP);
  pinMode(kedge::PIN_SCL_GPIO, OUTPUT_OPEN_DRAIN);
  for (int i = 0; i < 9; i++) { digitalWrite(kedge::PIN_SCL_GPIO, LOW); delayMicroseconds(5); digitalWrite(kedge::PIN_SCL_GPIO, HIGH); delayMicroseconds(5); }
  Wire.begin(kedge::PIN_SDA_GPIO, kedge::PIN_SCL_GPIO); Wire.setClock(400000); Wire.setTimeOut(20);
  inaInit();
}

void hwLog(const char* s) {                          // called with mtx held; drained to Serial / web by loop()
  strncpy(ring[ringHead], s, 63); ring[ringHead][63] = 0; ringHead = (ringHead + 1) % 8; if (ringHead == ringTail) ringTail = (ringTail + 1) % 8;
}
void drainLog() {
  while (true) {
    char line[64];
    xSemaphoreTake(mtx, portMAX_DELAY);
    bool have = ringTail != ringHead; if (have) { memcpy(line, ring[ringTail], 64); ringTail = (ringTail + 1) % 8; }
    xSemaphoreGive(mtx);
    if (!have) break;
    Serial.println(line); reply += line; reply += "\n";
  }
}
void say(const String& s) { Serial.println(s); reply += s; reply += "\n"; }

void enableImuReports() {
  if (!bno.enableReport(SH2_GAME_ROTATION_VECTOR, 20000)) return;  // the chip does not answer: tried again in 2 s. 50 Hz attitude for the flight log
  bno.enableReport(SH2_ACCELEROMETER, 2500);          // 400 Hz so a short launch or impact spike is seen
}
// Every BNO085 report goes through this callback (the library's getSensorEvent keeps only the last report of each
// packet, which can drop 400 Hz accelerometer samples). Runs inside sh2_service(): tick task, mtx held.
void imuEvent(void*, sh2_SensorEvent_t* e) {
  sh2_SensorValue_t v;
  if (sh2_decodeSensorEvent(&v, e) != SH2_OK) return;
  uint32_t now = imuNow;                              // never later than the tick's now (unsigned time maths must not wrap)
  if (v.sensorId == SH2_GAME_ROTATION_VECTOR) {
    float r = v.un.gameRotationVector.real, i = v.un.gameRotationVector.i, j = v.un.gameRotationVector.j, k = v.un.gameRotationVector.k;
    if (!(r == r && i == i && j == j && k == k)) return;
    lastQuatMs = now;
    quat[0] = r; quat[1] = i; quat[2] = j; quat[3] = k;
    roll = atan2f(2 * (r * i + j * k), 1 - 2 * (i * i + j * j)) * 57.2958f;
    pitch = asinf(constrain(2 * (r * j - k * i), -1.0f, 1.0f)) * 57.2958f;
  } else if (v.sensorId == SH2_ACCELEROMETER) {
    float x = v.un.accelerometer.x, y = v.un.accelerometer.y, z = v.un.accelerometer.z;
    if (!(x == x && y == y && z == z)) return;
    lastImuMs = now;
    accV[0] = x; accV[1] = y; accV[2] = z;
    K.onAccel(sqrtf(x * x + y * y + z * z) / 9.80665f, now);
  }
}
void readImu(uint32_t now) {                          // tick task, mtx held
  if (!bnoPresent) return;
  if (bno.wasReset()) enableImuReports();
  imuNow = now;
  for (int i = 0; i < 3; i++) sh2_service();          // calls imuEvent for every report waiting (one transfer per call)
  // the accelerometer alone counts: launch, landing and tilt come from it. Attitude reports with it dead must not keep an old tilt alive
  bool fresh = (int32_t)(now - lastImuMs) < 1000;
  bool quatFresh = (int32_t)(now - lastQuatMs) < 1000;
  if (fresh != K.imuOk) { K.imuOk = fresh; K.ev(fresh ? "BNO085 data back" : "BNO085 silent for 1 s"); }   // in /status event too
  if (fresh) K.imuSample(now, quat, accV);
  if ((!fresh || !quatFresh) && now - lastImuRetry > 2000) { lastImuRetry = now; enableImuReports(); }   // at most 3 short I2C writes (bnoWrite), never a re-begin here
}

void scanI2C() {
  int n = 0;
  for (uint8_t a = 1; a < 127; a++) {
    xSemaphoreTake(mtx, portMAX_DELAY); Wire.beginTransmission(a); bool ok = Wire.endTransmission() == 0; xSemaphoreGive(mtx);
    if (ok) { say("I2C device at 0x" + String(a, HEX)); n++; }
  }
  say(String(n) + " device(s). Expect 0x40 (INA219) and 0x4a or 0x4b (BNO085).");
}
void help() {
  say("KEDGE v" KEDGE_FW_NUMBER " (v37) ready. 1/! pods down/up  2/@ leg out/back  3/# drills in/out");
  say("space/s STOP  +/- speed  i current  b attitude  z I2C scan  p status  f flight log  a auto-anchor  r release  A arm");
  say("c check drills (in air)  C store two good drills");
}

// runs a key under the lock; returns the refusal reason or nullptr
const char* handleKey(char c, uint32_t runMs) {
  const char* why = nullptr;                           // the time is read inside the lock: never older than the last tick's
  switch (c) {
    case 'i': say("rail " + String(railCache, 2) + " V  " + String(K.lastMa, 0) + " mA  peak " + String(K.peakMa, 0) + " mA since the last i" + (railCache < 0 ? " (no current sensor)" : ""));
              xSemaphoreTake(mtx, portMAX_DELAY); K.peakMa = 0; xSemaphoreGive(mtx); return nullptr;
    case 'b': say(K.imuOk ? "roll " + String(roll, 1) + "  pitch " + String(pitch, 1) + "  |a| " + String(K.accG, 2) + " g" : String("BNO085 not found or silent")); return nullptr;
    case 'z': xSemaphoreTake(mtx, portMAX_DELAY); K.stop(millis()); xSemaphoreGive(mtx); scanI2C(); return nullptr;   // motors stopped first
    case 'p': { char b[1600]; xSemaphoreTake(mtx, portMAX_DELAY); K.status(b, sizeof b, roll, pitch, millis(), railCache, resetName); xSemaphoreGive(mtx); say(b); return nullptr; }
    case 'f': { xSemaphoreTake(mtx, portMAX_DELAY); int n = K.log.count; bool fr = K.log.frozen; uint32_t tl = K.flight.tLaunch, td = K.flight.tLand; bool la = K.flight.launched, ld = K.landed; xSemaphoreGive(mtx);
                say("flight log: " + String(n) + " samples, " + (fr ? "frozen" : "live") + (la ? ", launch " + String(tl) + " ms" : String("")) + (ld ? ", landed " + String(td) + " ms" : String("")) + ". Full log: GET /flightlog");
                return nullptr; }
    case 'h': case '?': help(); return nullptr;
    case '\n': case '\r': return nullptr;
    default: xSemaphoreTake(mtx, portMAX_DELAY); why = K.key(c, runMs, millis()); xSemaphoreGive(mtx);
  }
  if (c == '+' || c == '-') say("speed " + String(K.spd));
  if (why) say(String("refused: ") + why);
  drainLog();
  return why;
}

void tickTask(void*) {                                 // 5 ms: IMU, flight, current, trip, stall, timers, sequences
  esp_task_wdt_add(nullptr);
  TickType_t last = xTaskGetTickCount();
  uint32_t lastV = 0;
  for (;;) {
    xSemaphoreTake(mtx, portMAX_DELAY);                // all I2C traffic happens inside this lock
    uint32_t now = millis();
    readImu(now);
    if (now - lastV >= 100) { lastV = now; inaCheckCal(); }   // also sets up an INA219 that was missing at boot
    if (linkLostFlag) { linkLostFlag = false; K.linkLost(now); }
    K.tick(now);
    if (i2cBad >= 3 && (int32_t)(now - i2cBadSince) > 1000 && !K.imuOk && now - lastBusFix > 3000) { lastBusFix = now; busRecover(); hwLog("I2C bus stuck: recovered (9 clocks, Wire restart)"); if (bnoPresent) enableImuReports(); }   // by time: a stuck tick is slow
    // web loop hung for 30 s (and nothing moving, no OTA): restart; motors coast through the reset
    if (!otaActive && (int32_t)(now - loopBeat) > 30000 && !K.running() && !K.seqRunning() && !K.armed && !K.flight.flying()) { hwLog("web loop stuck 30 s: restarting"); Serial.flush(); esp_restart(); }
    xSemaphoreGive(mtx);
    esp_task_wdt_reset();
    // A tick that took longer than 5 ms (every I2C transfer timing out) would start again at once and never leave the lock to the
    // web loop, which runs below it: STOP and /status would hang. Then sleep 2 ms and count from there.
    if ((int32_t)(xTaskGetTickCount() - last) >= (int32_t)pdMS_TO_TICKS(5)) { vTaskDelay(pdMS_TO_TICKS(2)); last = xTaskGetTickCount(); }
    else vTaskDelayUntil(&last, pdMS_TO_TICKS(5));
  }
}

void setupWatchdog() {                                 // 2 s without a tick = panic reset (motors coast: DRV8833 inputs pull down)
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  esp_task_wdt_config_t c = {};
  c.timeout_ms = 2000; c.idle_core_mask = 0; c.trigger_panic = true;
  if (esp_task_wdt_reconfigure(&c) != ESP_OK) esp_task_wdt_init(&c);
#else
  esp_task_wdt_init(2, true);
#endif
}

int resetFault() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: resetName = "poweron"; return kedge::F_NONE;
    case ESP_RST_SW: resetName = "software"; return kedge::F_NONE;   // OTA, ESP.restart()
    case ESP_RST_BROWNOUT: resetName = "brownout"; return kedge::F_BROWNOUT;
    case ESP_RST_PANIC: resetName = "panic"; return kedge::F_WATCHDOG;
    case ESP_RST_INT_WDT: resetName = "int_wdt"; return kedge::F_WATCHDOG;
    case ESP_RST_TASK_WDT: resetName = "task_wdt"; return kedge::F_WATCHDOG;
    case ESP_RST_WDT: resetName = "wdt"; return kedge::F_WATCHDOG;
    case ESP_RST_EXT: resetName = "reset_pin"; return kedge::F_NONE;
    case ESP_RST_DEEPSLEEP: resetName = "deepsleep"; return kedge::F_NONE;
    default: resetName = "other"; return kedge::F_NONE;   // USB upload resets land here
  }
}

const char PAGE[] PROGMEM = R"HTML(<!doctype html><html><head><meta name=viewport content="width=device-width,initial-scale=1">
<title>KEDGE</title><style>body{font:17px Arial;margin:12px;background:#fff;color:#000}button{font:bold 18px Arial;padding:20px 8px;margin:4px;flex:1 1 40%;color:#000;background:#e8e8e8;border:2px solid #000;border-radius:8px;touch-action:none;user-select:none;-webkit-user-select:none}
#b{display:flex;flex-wrap:wrap}button.stop{order:-1;flex-basis:100%;background:#c00;color:#fff;font-size:28px}#n{font:bold 22px Arial;border:4px solid #000;border-radius:8px;padding:10px;margin:8px 4px}#n.bad{background:#fd0}#r{font:bold 18px Arial;color:#b00;margin:4px}
#s{font:14px monospace;white-space:pre-wrap;background:#eee;padding:8px}#s.old{color:#888;text-decoration:line-through}pre{background:#eee;padding:8px;height:20vh;overflow:auto;font-size:13px}a{color:#00c}</style></head><body><h3>KEDGE dart v)HTML" KEDGE_FW_NUMBER R"HTML( (v37)</h3>
<p>Hold a key or button to run, release to stop. 1/! pods  2/@ leg  3/# drills  space STOP  a auto  r release  A arm. <a href=/flightlog download=flightlog.json>flight log</a></p>
<div id=n class=bad>Waiting for the dart...</div><div id=r></div><div id=b></div><div id=s></div><pre id=o></pre><script>
const o=document.getElementById('o'),S=document.getElementById('s');const held=new Map();
function add(x){if(x){o.textContent+=x;o.scrollTop=1e9}}
let N=0;const busy={};const P=Math.random().toString(36).slice(2,8);
const NB=document.getElementById('n'),R=document.getElementById('r');let rt=0;function tell(t){R.textContent=t;clearTimeout(rt);rt=setTimeout(()=>R.textContent='',8000)}
const TAP={a:'AUTO',r:'RELEASE',A:'arm / disarm'};   // one tap starts something: wait longer for one bar of WiFi, and say when it did not arrive
function send(c,keep){const n=++N;if(c!==' '&&busy[c])return;busy[c]=1;const ac=new AbortController();const to=setTimeout(()=>ac.abort(),TAP[c]?2500:300);
fetch('/key?c='+encodeURIComponent(c)+'&ms=350&n='+n+'&p='+P+(keep?'&keep=1':''),{signal:ac.signal}).then(r=>r.text().then(t=>{add(t);if(!r.ok)tell('Not done: '+t.split('\n')[0]);else if(TAP[c])R.textContent=''})).catch(()=>{if(TAP[c])tell('No answer to '+TAP[c]+': look at the big line. Nothing moving? Tap it again.')}).finally(()=>{clearTimeout(to);busy[c]=0})}
setInterval(()=>{for(const c of held.values())send(c)},150);   // several keys can be held at once (e.g. 2 and 3)
function hold(id,c){if(held.has(id))return;held.set(id,c);send(c)}
function release(id){if(!held.has(id))return;held.delete(id);if(!held.size)send(' ',1)}   // keep=1: stop the motors, stay armed
function stop(){held.clear();let t=0;const go=()=>{const ac=new AbortController();const to=setTimeout(()=>ac.abort(),1500);   // STOP: retried until the dart answers
fetch('/key?c=%20&ms=0&n='+(++N)+'&p='+P,{signal:ac.signal}).then(r=>{if(!r.ok)throw 0;return r.text()}).then(add).catch(()=>{if(++t<5){add('STOP not confirmed, sending again\n');setTimeout(go,150)}else add('STOP NOT CONFIRMED: pull the power loop plug\n')}).finally(()=>clearTimeout(to))};go()}
const RUN='1!2@3#';
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey){if(held.size){held.clear();send(' ',1)}return}   // Cmd/Ctrl/Alt: no keyup may follow (macOS)
if(e.key===' '||e.key==='Enter')e.preventDefault();const c=e.key===' '?' ':e.key;if(RUN.includes(c)){e.preventDefault();hold(e.code,c)}else if(e.key==='Shift'||e.key==='Enter'){}else if(!e.repeat&&c.length===1){if(c===' ')stop();else send(c)}});
addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')e.preventDefault();if(held.has(e.code))release(e.code)});   // keyed by physical key: Shift order does not matter
function lost(){if(held.size){held.clear();fetch('/key?c=%20&keep=1&ms=0&n='+(++N)+'&p='+P,{keepalive:true}).catch(()=>{})}}   // keepalive: survives the page closing
addEventListener('blur',lost);addEventListener('pagehide',lost);document.addEventListener('visibilitychange',()=>{if(document.hidden)lost()});
addEventListener('contextmenu',e=>e.preventDefault());
const L=[['1','pods down'],['!','pods up'],['2','leg out'],['@','leg back'],['3','drills in'],['#','drills out']];
const B=document.getElementById('b');for(const [c,n] of L){const x=document.createElement('button');x.textContent=n;
x.tabIndex=-1;const id='btn'+c;x.onpointerdown=()=>hold(id,c);x.onpointerup=()=>release(id);x.onpointerleave=()=>release(id);x.onpointercancel=()=>release(id);B.appendChild(x)}
for(const [c,n] of [[' ','STOP'],['a','AUTO anchor'],['r','RELEASE'],['A','arm / disarm'],['i','current'],['b','attitude']]){const x=document.createElement('button');x.textContent=n;x.tabIndex=-1;if(c===' ')x.className='stop';x.onclick=()=>{if(c===' ')stop();else send(c);x.blur()};B.appendChild(x)}
for(const [v,n] of [['1','video on'],['0','video off']]){const x=document.createElement('button');x.textContent=n;x.tabIndex=-1;x.onclick=()=>{fetch('/video?on='+v).then(r=>r.text()).then(add).catch(()=>{});x.blur()};B.appendChild(x)}
const FAULT={LOW_RAIL:'Battery too weak: charge it. Then press STOP, then RELEASE.',BROWNOUT:'Battery or plug: charge, push the plug in. Then STOP, then RELEASE.',
DRILL_JAM:'A drill is stuck: STOP, tap "drills out" a few times, then RELEASE.',PODS_JAM:'An arm is stuck: STOP, free it by hand, then RELEASE.',KICK_JAM:'The leg is stuck: STOP, free it by hand, then RELEASE.',
NOT_UPRIGHT:'It cannot turn onto its belly: pull it home and shoot again.'};
function what(j){const q=j.seq,w=j.warnings,idle=j.phase==='IDLE'||j.phase==='LANDED';
if(j.fault)return FAULT[j.fault]||'Fault '+j.fault+': press STOP and look. Still there: pull the power plug, check the wires.';
if(j.phase==='FLIGHT')return 'IN FLIGHT: stay back and wait.';
if(j.phase==='RELEASING')return 'Letting go: wait. Do not pull the rope yet.';
if(j.phase==='ANCHORING')return 'Drilling in: hands and rope away. Keep this page open. STOP stops it.';
if(j.restarted_in_flight)return 'It restarted in flight: look at it, then STOP, RELEASE, AUTO.';
if(j.link_stopped)return 'It stopped because the WiFi was lost. Stay close, then press AUTO or RELEASE.';
if(!j.ina_ok||!j.imu_ok)return 'A sensor is missing: do not shoot. Pull the plug and check the wires.';
if(j.armed)return 'ARMED for the shot: do not touch it. Stay back.';
if(j.phase==='ANCHORED')return j.arms_on_stops&&j.ground==='in'?'Arms are down. Nobody by the rope, then pull gently and watch. 4 kg (40 N) at most.':j.ground==='not_in'?'NOT in the ground: press RELEASE and shoot somewhere else.':'Not sure it holds: pull only gently by hand, or press RELEASE.';
if(q==='released')return w.includes('pods_time_limit')||w.includes('leg_jam')?'Released, but LOOK: arms and leg folded? If not, press RELEASE again.':'Released: now you can pull it home.';
if(j.rest_s)return 'Drill motors hot: wait '+j.rest_s+' s before AUTO. RELEASE works.';
if(j.batt==='critical')return 'Battery empty: RELEASE if it is in the ground, then charge it.';
if(q==='aborted')return 'Stopped. Look at the dart, then press AUTO or RELEASE.';
if(j.phase==='LANDED')return 'It has landed: press AUTO anchor, or RELEASE to pick it up.';
return idle?'Ready. Before a shot press "arm / disarm". In the ground already: AUTO anchor.':'Look at the dart, then press STOP.'}
let heard=Date.now(),polling=0,last='';   // no answer for 2 s: say so, never show old lines as if they were live
setInterval(()=>{const q=(Date.now()-heard)/1000;if(q>2){S.className='old';NB.className='bad';NB.textContent=`NO LINK for ${q.toFixed(0)} s: all below is OLD. Come closer (never in front of the rope) and hold the phone up. A motor will not stop? Pull the power plug.`}
if(q>2)S.textContent=`NO ANSWER for ${q.toFixed(0)} s: is this device still on the WiFi KEDGE? The lines below are OLD.\n`+last;
if(polling)return;polling=1;const ac=new AbortController();const to=setTimeout(()=>ac.abort(),1500);
fetch('/status',{signal:ac.signal}).then(r=>r.json()).then(j=>{heard=Date.now();S.className='';NB.textContent=what(j);NB.className=j.fault||j.restarted_in_flight||j.link_stopped||j.phase==='FLIGHT'||j.armed?'bad':'';S.textContent=last=`${j.phase}${j.fault?' '+j.fault:''}   ${j.seq}${j.leg_front?'\ndrills: LEG OUT IN FRONT first':'\ndrills: leg folded (as before)'}${j.rest_s?'\nDRILL MOTORS RESTING: '+j.rest_s+' s':''}${j.link_stopped?'\nSTOPPED, heard nothing for 3 s, in: '+j.link_stopped+'. Press AUTO or RELEASE to go on.':''}${j.restarted_in_flight?'\nRESTARTED IN FLIGHT: look, then STOP, RELEASE, AUTO':''}${j.moving?'   ANCHOR MOVING':''}\nrail ${j.rail_V} V  ${j.current_mA} mA (peak ${j.peak_mA})  roll ${j.roll}  pitch ${j.pitch}  ${j.accel_g} g\nINA219 ${j.ina_ok?'ok':'MISSING'}  BNO085 ${j.imu_ok?'ok':'MISSING'}  ${j.armed?'ARMED':''}\nbattery ${j.batt} ${j.batt_V} V  ${j.orient} (tilt ${j.tilt_deg})${j.phase==='ANCHORED'?'\n'+({in:'ARMS DOWN, NOT PULLED YET (looks in)',not_sure:'NOT SURE it is in the ground: '+j.ground_why,not_in:'NOT IN the ground: '+j.ground_why}[j.ground]||'ground not known')+'\narms '+(j.arms_on_stops?'on their stops':'NOT on their stops, or not known: pull gently'):''}  video ${j.video?'on':'off'}${j.warnings.length?'\nWARNING '+j.warnings.join(', '):''}\nlast: ${j.event}`}).catch(()=>{}).finally(()=>{clearTimeout(to);polling=0})},400);
</script></body></html>)HTML";

void sendResult(const char* why) {
  if (why) { String head = String("refused: ") + why + "\n"; web.send(409, "text/plain", reply.startsWith(head) ? reply : head + reply); }   // the refusal once
  else web.send(200, "text/plain", reply);
}

// v5.1: every WiFi request says "somebody is there"; a request that STARTS a step makes the step depend on that
static void hear() { xSemaphoreTake(mtx, portMAX_DELAY); K.heard(millis()); xSemaphoreGive(mtx); }
static bool stepRunning() { xSemaphoreTake(mtx, portMAX_DELAY); bool r = K.seqRunning(); xSemaphoreGive(mtx); return r; }
static void watchIfNew(bool before) { xSemaphoreTake(mtx, portMAX_DELAY); if (!before) K.watchLink(millis()); xSemaphoreGive(mtx); }

void handleFlightlog() {                               // streamed from a snapshot so the tick task is held for microseconds only
  // while sending (about 0.3 s, longer on a weak link) the server cannot take /stop, so refuse while anything moves
  // also while armed or in flight: the landing detector could start the motors in the middle of the stream
  xSemaphoreTake(mtx, portMAX_DELAY);
  const char* why = K.flight.flying() ? "in flight" : (K.running() || K.seqRunning()) ? "busy (motors running)" : K.armed ? "armed (disarm first)" : nullptr;
  xSemaphoreGive(mtx);
  if (why) { web.send(409, "text/plain", String("refused: ") + why + "\n"); return; }   // distinct: a client retries only on busy
  kedge::Log* snap = (kedge::Log*)malloc(sizeof(kedge::Log));
  if (!snap) { web.send(503, "text/plain", "out of memory\n"); return; }
  kedge::LogJson w;
  xSemaphoreTake(mtx, portMAX_DELAY);
  memcpy(snap, &K.log, sizeof(kedge::Log));
  w.begin(snap, kedge::phaseName(K.phase()), K.flight.launched, K.flight.tLaunch, K.flight.st == kedge::Flight::LANDED, K.flight.tLand, K.flight.how);
  xSemaphoreGive(mtx);
  web.setContentLength(CONTENT_LENGTH_UNKNOWN);
  web.send(200, "application/json", "");
  static char buf[1400]; int n;
  uint32_t t0 = millis();
  while ((n = w.chunk(buf, sizeof buf)) > 0) {
    web.sendContent(buf, n);
    loopBeat = millis();                               // a slow client is not a hung loop
    if (millis() - t0 > 8000) { web.client().stop(); break; }   // give up on a client that stopped reading
  }
  web.sendContent("");
  free(snap);
}

void setup() {
  for (int m = 0; m < kedge::NMOT; m++) {             // motors safe before anything else
    pinMode(PINS[m].gpioA, OUTPUT); digitalWrite(PINS[m].gpioA, LOW);
    pinMode(PINS[m].gpioB, OUTPUT); digitalWrite(PINS[m].gpioB, LOW);
  }
  for (int m = 0; m < kedge::NMOT; m++) { pwmAttach(PINS[m].gpioA, 2 * m); pwmAttach(PINS[m].gpioB, 2 * m + 1); hwSetMotor(m, 0, 0); }
  pinMode(kedge::PIN_VIDEO_GPIO, OUTPUT); hwVideo(true);   // video on (does nothing when the optional switch is not fitted)
  mtx = xSemaphoreCreateMutex();
  prefs.begin("kedge", false);
  K.io = {hwSetMotor, hwCurrent, hwRail, hwLog, hwVideo, hwSaveRest, hwNoteFlight, hwSaveDrillGood};
  int rf = resetFault();
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.setTxTimeoutMs(0);                            // never block on a full USB buffer
#endif
  uint32_t t0 = millis(); while (!Serial && millis() - t0 < 2500) delay(10);
  Wire.begin(kedge::PIN_SDA_GPIO, kedge::PIN_SCL_GPIO);
  Wire.setClock(400000);
  Wire.setTimeOut(20);                                 // a stuck bus costs at most 20 ms per transfer
  inaPresent = inaInit();
  K.inaOk = inaPresent;
  if (!inaPresent) Serial.println("INA219 not found: no current sensing, auto and release refused, manual keys still work");
  bnoPresent = bno.begin_I2C(0x4A) || bno.begin_I2C(0x4B);
  if (bnoPresent) { sh2_setSensorCallback(imuEvent, nullptr); enableImuReports(); }
  else Serial.println("BNO085 not found: no attitude, no flight log, arming refused");
  K.imuOk = bnoPresent; lastImuMs = lastQuatMs = millis();
  bool wasFlying = esp_reset_reason() != ESP_RST_POWERON && flightNote == FLIGHT_NOTE;
  K.boot(rf, millis(), esp_reset_reason() == ESP_RST_POWERON, wasFlying, prefs.getUInt("rest", 0));   // only a power-on means "legs stowed"
  K.drillGood = prefs.getUInt("dgood", 0) / 10.0f;
  Serial.printf("reset reason: %s\n", resetName);
  WiFi.mode(WIFI_AP);
  WiFi.softAP("KEDGE", "grappstar");
  WiFi.onEvent([](WiFiEvent_t, WiFiEventInfo_t) { linkLostFlag = true; }, ARDUINO_EVENT_WIFI_AP_STADISCONNECTED);
  web.on("/", []() { hear(); web.send_P(200, "text/html", PAGE); });
  web.on("/key", []() { hear();
    reply = "";
    String c = web.arg("c"); long ms = web.hasArg("ms") ? web.arg("ms").toInt() : K.tu.wifiDeadmanMs;
    // each open page numbers its requests (n) and has its own id (p); a run key sent before that page's STOP is dropped.
    // The last 4 page ids are remembered, so a phone and a laptop do not reset each other's counter.
    static String pages[4]; static long stopN[4] = {-1, -1, -1, -1}; static int nextSlot = 0;
    long n = web.hasArg("n") ? web.arg("n").toInt() : -1; String pg = web.arg("p"); int slot = -1;
    if (pg.length()) {
      for (int i = 0; i < 4; i++) if (pages[i] == pg) slot = i;
      if (slot < 0) { slot = nextSlot; nextSlot = (nextSlot + 1) % 4; pages[slot] = pg; stopN[slot] = -1; }   // a new or reloaded page
    }
    if (slot >= 0 && n >= 0) {
      if (c == " " || c == "s") { if (n > stopN[slot]) stopN[slot] = n; }
      else if (n < stopN[slot]) { web.send(409, "text/plain", "refused: sent before a stop\n"); return; }   // a run key that left before the stop
    }
    if (ms < 50) ms = 50;
    if (ms > (long)K.tu.wifiMaxRunMs) ms = K.tu.wifiMaxRunMs;
    if (!c.length()) { web.send(400, "text/plain", "missing c\n"); return; }
    if ((c == " " || c == "s") && web.arg("keep") == "1") {   // key release on the page: stop manual motors only
      xSemaphoreTake(mtx, portMAX_DELAY); K.keyRelease(millis()); xSemaphoreGive(mtx); drainLog(); sendResult(nullptr); return;
    }
    bool before = stepRunning(); const char* why = handleKey(c[0], (uint32_t)ms);
    if (!why && (c == "a" || c == "r")) watchIfNew(before);
    sendResult(why);
  });
  web.on("/stop", []() { hear();
    reply = "";
    if (web.hasArg("disarm") && web.arg("disarm") == "0") { xSemaphoreTake(mtx, portMAX_DELAY); K.stop(millis(), false); xSemaphoreGive(mtx); drainLog(); sendResult(nullptr); }
    else sendResult(handleKey(' ', 0));
  });
  web.on("/auto", []() { hear();
    reply = "";
    if (web.arg("force") == "1") {                     // try even when the IMU says the dart is not upright
      bool before = stepRunning();
      xSemaphoreTake(mtx, portMAX_DELAY); const char* why = K.startAuto(millis(), true); xSemaphoreGive(mtx);
      if (!why) watchIfNew(before);
      drainLog(); sendResult(why); return;
    }
    bool before = stepRunning(); const char* why = handleKey('a', 0);
    if (!why) watchIfNew(before);
    sendResult(why);
  });
  web.on("/video", []() { hear();                              // optional camera + VTX power switch on D10: on=1 / on=0
    reply = ""; if (!web.hasArg("on")) { web.send(400, "text/plain", "missing on\n"); return; }
    bool on = web.arg("on") != "0";
    xSemaphoreTake(mtx, portMAX_DELAY); K.setVideo(on, "by request"); xSemaphoreGive(mtx);
    drainLog(); sendResult(nullptr);
  });
  web.on("/release", []() { hear();
    reply = ""; bool before = stepRunning(); const char* why = handleKey('r', 0);
    if (!why) watchIfNew(before);
    sendResult(why);
  });
  web.on("/arm", []() { hear();
    reply = ""; bool on = !web.hasArg("on") || web.arg("on") != "0"; bool withAuto = !web.hasArg("auto") || web.arg("auto") != "0";
    xSemaphoreTake(mtx, portMAX_DELAY); const char* why = K.arm(on, withAuto, millis()); xSemaphoreGive(mtx);
    drainLog(); sendResult(why);
  });
  web.on("/status", []() { hear(); char b[1600]; xSemaphoreTake(mtx, portMAX_DELAY); K.status(b, sizeof b, roll, pitch, millis(), railCache, resetName); xSemaphoreGive(mtx); web.send(200, "application/json", b); });
  web.on("/flightlog", []() { hear(); handleFlightlog(); });
  web.onNotFound([]() { hear(); web.send(404, "text/plain", "not found\n"); });
  web.begin();
  ArduinoOTA.setHostname("kedge");
  ArduinoOTA.onStart([]() { otaActive = true; xSemaphoreTake(mtx, portMAX_DELAY); K.stop(millis()); xSemaphoreGive(mtx); });   // abort any sequence and disarm
  ArduinoOTA.onError([](ota_error_t) { loopBeat = millis(); otaActive = false; });   // no restart in the gap before loop() beats again
  ArduinoOTA.begin();
  setupWatchdog();
  loopBeat = millis();
  xTaskCreatePinnedToCore(tickTask, "kedge_tick", 6144, nullptr, 3, nullptr, 1);
  help();
  Serial.print("WiFi: join KEDGE, open http://"); Serial.println(WiFi.softAPIP());
}

void loop() {
  loopBeat = millis();
  if (Serial.available()) { char c = Serial.read(); if (c != '\n' && c != '\r') { reply = ""; handleKey(c, K.tu.serialRunMs); } }
  web.serve();
  ArduinoOTA.handle();
  reply = ""; drainLog();                              // print sequence events from the tick task
  delay(1);
}
