// GrappStar base station firmware, D51 fire-and-reel MVP (ESP32-S3 DevKitC-1-N8). ONE wiper motor (BTS7960): FORWARD
// cocks and fires, BACKWARD winds the spincast reel (take-up, tow, reel in, reload). The wiper angle comes from the
// index cam contact SW_INDEX. The Jetson talks to it over the native USB port: JSON lines, contract C1, see
// PROTOCOL.md. All logic is in base_logic.h (plain C++, tested on a PC: test/run_tests.sh); this file is only the
// hardware glue.
//
// Arduino IDE: board "ESP32S3 Dev Module", Tools > USB CDC On Boot: Enabled, USB Mode: Hardware CDC and JTAG.
// No extra libraries. See README.md.
//
// Safety: the 5 ms tick (contacts, index count, current trip, ramps, state machine) runs in its own FreeRTOS task on
// core 1, so a slow USB host can never stop the motor from being stopped. Flash writes happen in loop(), never in
// the tick.
#include <Preferences.h>
#include <esp_system.h>
#include <esp_task_wdt.h>
#include <esp_idf_version.h>
#if __has_include(<esp_random.h>)
#include <esp_random.h>
#endif
#include "pins.h"
#include "base_logic.h"

#if !defined(ARDUINO_USB_CDC_ON_BOOT) || !ARDUINO_USB_CDC_ON_BOOT
#error "Set Tools > USB CDC On Boot: Enabled (the Jetson talks to the native USB port)"
#endif

static const int SW_PINS[N_SW_PINS] = {PIN_SW_HOME, PIN_SW_SEATED, PIN_SW_INDEX};   // SwId order (config.h)

gb::Base B;
Preferences prefs;
SemaphoreHandle_t mtx;

// ---- event ring: filled by the tick (under mtx), drained to USB by loop()
static const int RING = 24;
char ring[RING][260]; volatile int ringHead = 0, ringTail = 0; volatile uint32_t ringDrops = 0;
// ---- pending flash writes (copied under mtx, written by loop() outside it)
volatile bool saveDue = false, tunDue = false; gb::Saved saveBuf; gb::Tun tunBuf;

#if ESP_ARDUINO_VERSION_MAJOR >= 3
bool pwmAttach(int pin, int ch) { (void)ch; return ledcAttach(pin, PWM_HZ, PWM_BITS); }
void pwmWrite(int pin, int ch, int duty) { (void)ch; ledcWrite(pin, duty); }
#else
bool pwmAttach(int pin, int ch) { if (ledcSetup(ch, PWM_HZ, PWM_BITS) == 0) return false; ledcAttachPin(pin, ch); return true; }
void pwmWrite(int pin, int ch, int duty) { (void)pin; ledcWrite(ch, duty); }
#endif

// ---------------------------------------------------------------- hardware callbacks (called from the tick, mtx held)
void hwWiper(int dir, int duty) {                      // BTS7960: PWM one side, other side low; both low = brake
  pwmWrite(PIN_RPWM, 0, dir > 0 ? duty : 0);
  pwmWrite(PIN_LPWM, 1, dir < 0 ? duty : 0);
}
// IS is chopped at the 20 kHz PWM (high side only). 16 samples 53.125 us apart step 3.125 us through the 50 us PWM period,
// so their mean is the true average even without the IS capacitor (back-to-back reads can lock to one PWM phase). 0.85 ms.
float hwWiperIs() {
  uint32_t mv = 0, t0 = micros();
  for (int i = 0; i < 16; i++) { while ((uint32_t)(micros() - t0) < (uint32_t)(i * 53125u / 1000u)) {} mv += analogReadMilliVolts(PIN_WIPER_IS); }
  return mv / 16000.0f;
}
float hwVbat() {
  uint32_t mv = analogReadMilliVolts(PIN_VBAT);
  return mv / 1000.0f * B.c.vbatScale;                 // 0 with the battery unplugged; the logic ignores it if vbat_wired is off
}
uint16_t hwSwitches() { uint16_t b = 0; for (int i = 0; i < N_SW_PINS; i++) if (digitalRead(SW_PINS[i]) == LOW) b |= (uint16_t)(1u << i); return b; }
void hwSave(const gb::Saved& s) { saveBuf = s; saveDue = true; }
void hwSaveTun(const gb::Tun& t) { tunBuf = t; tunDue = true; }
void hwOut(const char* line) {
  int next = (ringHead + 1) % RING;
  if (next == ringTail) { ringDrops = ringDrops + 1; return; }       // host not reading: drop the newest, never block the tick
  if (strlen(line) > 256) { ringDrops = ringDrops + 1; return; }   // never happens (events are built under 256 bytes)
  strncpy(ring[ringHead], line, 259); ring[ringHead][259] = 0; ringHead = next;
}
uint32_t hwRand() { return esp_random(); }

// ---------------------------------------------------------------- tick task
volatile uint32_t tickOverruns = 0;
void tickTask(void*) {
  esp_task_wdt_add(NULL);                              // a hung tick resets the board; the BTS7960 EN pull-downs then stop the motor
  TickType_t last = xTaskGetTickCount();
  for (;;) {
    uint32_t t0 = micros();
    xSemaphoreTake(mtx, portMAX_DELAY);
    B.tick(millis());
    xSemaphoreGive(mtx);
    esp_task_wdt_reset();
    if (micros() - t0 > 4000) tickOverruns = tickOverruns + 1;
    vTaskDelayUntil(&last, pdMS_TO_TICKS(5));
  }
}

const char* resetName() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "POWERON"; case ESP_RST_BROWNOUT: return "BROWNOUT"; case ESP_RST_PANIC: return "PANIC";
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return "WATCHDOG"; case ESP_RST_SW: return "SOFTWARE";
#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 0, 0)
    case ESP_RST_USB: return "USB";
#endif
    case ESP_RST_EXT: return "EXTERNAL"; case ESP_RST_DEEPSLEEP: return "DEEPSLEEP"; default: return "OTHER";
  }
}

bool pwmOk = true;
void setup() {
  // motor safe before anything else: PWM low, enables low (10 k pull-downs hold them low during reset)
  pwmOk &= pwmAttach(PIN_RPWM, 0); pwmOk &= pwmAttach(PIN_LPWM, 1); hwWiper(0, 0);
  pinMode(PIN_REN, OUTPUT); pinMode(PIN_LEN, OUTPUT); digitalWrite(PIN_REN, LOW); digitalWrite(PIN_LEN, LOW);
  for (int i = 0; i < N_SW_PINS; i++) pinMode(SW_PINS[i], INPUT_PULLUP);
  analogSetPinAttenuation(PIN_WIPER_IS, ADC_11db);
  analogSetPinAttenuation(PIN_VBAT, ADC_11db);

  Serial.setTxBufferSize(2048);                        // room for a burst of events; the default 256 cannot hold a full line + newline
  Serial.setRxBufferSize(1024);
  Serial.begin(115200);                                // USB CDC: the baud rate is ignored
#if ARDUINO_USB_MODE
  Serial.setTxTimeoutMs(0);                            // never block on a host that is not reading
#endif
  uint32_t t0 = millis(); while (!Serial && millis() - t0 < 1500) delay(10);

  mtx = xSemaphoreCreateMutex();
  gb::Io io;
  io.wiper = hwWiper; io.wiperIsVolts = hwWiperIs;
  io.vbat = hwVbat; io.switches = hwSwitches; io.save = hwSave; io.saveTun = hwSaveTun; io.out = hwOut;
  io.rand32 = hwRand;
  B.io = io;
  B.saveAck = true;                                    // motors start only after the "moving" record is in flash
  prefs.begin("gsbase51", false);                      // D51 records (the D50 namespace "gsbase" is left alone)
  gb::Tun tun; bool haveTun = prefs.getBytes("tun", &tun, sizeof tun) == sizeof tun;
  B.restoreTun(haveTun ? &tun : nullptr);
  B.begin(millis());
  gb::Saved rec; bool haveRec = prefs.getBytes("rec", &rec, sizeof rec) == sizeof rec;
  B.restore(haveRec ? &rec : nullptr);

  if (pwmOk) { digitalWrite(PIN_REN, HIGH); digitalWrite(PIN_LEN, HIGH); }   // bridge enabled (PWM still 0); never with a failed PWM pin
  char hello[160];
  snprintf(hello, sizeof hello, "{\"evt\":\"HELLO\",\"fw\":\"%s\",\"reset\":\"%s\",\"pwm\":%s}", GB_FW_VERSION, resetName(),
           pwmOk ? "true" : "false");
#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 0, 0)
  esp_task_wdt_config_t wdt = {.timeout_ms = 300, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&wdt);
#else
  esp_task_wdt_init(1, true);                          // IDF 4: whole seconds only
#endif
  writeLine(hello, 100);
  xTaskCreatePinnedToCore(tickTask, "base_tick", 8192, nullptr, 3, nullptr, 1);
}

// ---------------------------------------------------------------- loop: USB lines in, replies / events / telemetry out
char line[gb::JSON_MAX_LINE + 2]; int lineLen = 0; bool lineOver = false;
char outBuf[300];

// write a whole line or nothing (a half line would corrupt the JSON stream); wait up to waitMs for USB buffer room
bool writeLine(const char* s, uint32_t waitMs) {
  int n = (int)strlen(s);
  uint32_t t0 = millis();
  while (Serial.availableForWrite() < n + 1) { if (millis() - t0 >= waitMs) return false; delay(1); }
  Serial.write((const uint8_t*)s, n); Serial.write('\n');
  return true;
}

void drainEvents() {
  for (;;) {
    char l[260]; bool have = false;
    xSemaphoreTake(mtx, portMAX_DELAY);
    if (ringTail != ringHead) { memcpy(l, ring[ringTail], 260); have = true; }
    xSemaphoreGive(mtx);
    if (!have) break;
    if (!writeLine(l, 20)) break;                      // no room: keep it queued for the next loop
    xSemaphoreTake(mtx, portMAX_DELAY); ringTail = (ringTail + 1) % RING; xSemaphoreGive(mtx);
  }
}

void handleLine() {
  char rep[300];
  xSemaphoreTake(mtx, portMAX_DELAY);
  if (lineOver) snprintf(rep, sizeof rep, "{\"id\":null,\"ok\":false,\"err\":\"TOO_LONG\"}");
  else { B.evDrops = ringDrops; B.handleLine(line, lineLen, rep, sizeof rep); }   // status reports dropped events
  xSemaphoreGive(mtx);
  writeLine(rep, 1000);                                // the reply first, then any event the command raised
  drainEvents();
}

void loop() {
  while (Serial.available()) {
    int ch = Serial.read();
    if (ch < 0) break;
    if (ch == '\n' || ch == '\r') {
      if (lineLen > 0 || lineOver) { line[lineLen < (int)sizeof line ? lineLen : (int)sizeof line - 1] = 0; handleLine(); }
      lineLen = 0; lineOver = false;
      continue;
    }
    if (lineLen < gb::JSON_MAX_LINE) line[lineLen++] = (char)ch; else lineOver = true;
  }
  drainEvents();
  uint32_t now = millis();
  bool due;
  xSemaphoreTake(mtx, portMAX_DELAY);
  due = B.telDue(now);
  if (due) B.telemetry(outBuf, sizeof outBuf);
  xSemaphoreGive(mtx);
  if (due) writeLine(outBuf, 0);                       // telemetry is dropped when there is no room, never queued
  // flash writes outside the lock (a write stalls both cores for a few ms)
  if (saveDue) {
    gb::Saved s; xSemaphoreTake(mtx, portMAX_DELAY); s = saveBuf; saveDue = false; xSemaphoreGive(mtx);
    prefs.putBytes("rec", &s, sizeof s);
    B.saveDoneSeq = s.seq;                             // lets a waiting motor start
  }
  if (tunDue) { gb::Tun t; xSemaphoreTake(mtx, portMAX_DELAY); t = tunBuf; tunDue = false; xSemaphoreGive(mtx); prefs.putBytes("tun", &t, sizeof t); }
  delay(1);
}
