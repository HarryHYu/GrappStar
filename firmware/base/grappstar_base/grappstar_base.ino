// GrappStar base station firmware (ESP32-S3 DevKitC-1-N8). ONE wiper motor (BTS7960): FORWARD cocks and fires, BACKWARD
// winds line on the winch drum (take-up, tow, reel in, reload). The angle of the main shaft comes from the index cam
// contact SW_INDEX. The Jetson talks to it over the native USB port: JSON lines, contract C1, see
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
#include <soc/gpio_reg.h>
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
bool pwmOk = true;                                     // false: a PWM pin could not be set up, the bridge is never switched on
bool bridgeOn = false; uint32_t bridgeT = 0;
// The bridge is only on while the motor runs and 0.5 s after it (that brakes the motor). At rest both enable pins are low: then one stuck
// or shorted PWM wire alone cannot turn the motor, and a drawn launcher cannot go off by it. Called by every tick, also with duty 0.
void bridge(bool run) {
  uint32_t now = millis();
  if (run) bridgeT = now;
  bool on = pwmOk && (run || (bridgeOn && now - bridgeT < 500));
  if (on != bridgeOn) { digitalWrite(PIN_REN, on ? HIGH : LOW); digitalWrite(PIN_LEN, on ? HIGH : LOW); bridgeOn = on; }
}
void hwWiper(int dir, int duty) {                      // BTS7960: PWM one side, other side low; both low = brake
  bridge(dir != 0);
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

// #define HANG_TEST 1      // BENCH_TEST.md part 1, step 10b, only with the bare motor: take the two slashes away, flash, test, put them back, flash again
// ---- a hang or a crash: the reset that follows is a CPU reset, the pins and the PWM keep their last value through it (about 1 to 2 s
// with the core dump and the boot). So the bridge is switched off right here, before the panic code runs
static void IRAM_ATTR bridgeOff() { REG_WRITE(GPIO_ENABLE_W1TC_REG, (1u << PIN_REN) | (1u << PIN_LEN)); REG_WRITE(GPIO_OUT_W1TC_REG, (1u << PIN_REN) | (1u << PIN_LEN)); }
extern "C" void IRAM_ATTR esp_task_wdt_isr_user_handler(void) { bridgeOff(); }
static void IRAM_ATTR onPanic(arduino_panic_info_t*, void*) { bridgeOff(); }

// ---------------------------------------------------------------- tick task
volatile uint32_t loopBeat = 0;                         // millis() of the last pass of loop()
void tickTask(void*) {
  esp_task_wdt_add(NULL);                              // a hung tick resets the board; the BTS7960 EN pull-downs then stop the motor
  TickType_t last = xTaskGetTickCount();
  for (;;) {
    xSemaphoreTake(mtx, portMAX_DELAY);
    uint32_t now = millis();
    // the loop reads the USB port: if it hangs, no "stop" can arrive any more
    if (B.moving() && (int32_t)(now - loopBeat) > 2500) B.linkLost();
    B.tick(now);
#ifdef HANG_TEST
    { static uint32_t runT = 0; if (!B.w.running()) runT = now; else if (now - runT > 1000) for (;;) {} }   // one second into any run: hang on purpose
#endif
    xSemaphoreGive(mtx);
    esp_task_wdt_reset();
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

void setup() {
  set_arduino_panic_handler(onPanic, nullptr);
  // motor safe before anything else: enables low (10 k pull-downs hold them low during reset), PWM low. hwWiper switches them on for a run
  pinMode(PIN_REN, OUTPUT); pinMode(PIN_LEN, OUTPUT); digitalWrite(PIN_REN, LOW); digitalWrite(PIN_LEN, LOW);
  pwmOk &= pwmAttach(PIN_RPWM, 0); pwmOk &= pwmAttach(PIN_LPWM, 1); hwWiper(0, 0);
  for (int i = 0; i < N_SW_PINS; i++) pinMode(SW_PINS[i], INPUT_PULLUP);
  analogSetPinAttenuation(PIN_WIPER_IS, ADC_11db);
  analogSetPinAttenuation(PIN_VBAT, ADC_11db);
  analogReadMilliVolts(PIN_WIPER_IS);                  // (the first read sets the pin up and switches its pulls off)
  gpio_pulldown_en((gpio_num_t)PIN_WIPER_IS);          // about 45 k: with the current wire off the pin reads 0, not noise. With
                                                       // the 680 R in place it changes the reading by 1.5 percent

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
  prefs.begin("gsbase51", false);
  gb::Tun tun; bool haveTun = prefs.getBytes("tun", &tun, sizeof tun) == sizeof tun;
  B.restoreTun(haveTun ? &tun : nullptr);
  B.begin(millis());
  gb::Saved rec; bool haveRec = prefs.getBytes("rec", &rec, sizeof rec) == sizeof rec;
  B.restore(haveRec ? &rec : nullptr);

  char hello[160];
  snprintf(hello, sizeof hello, "{\"evt\":\"HELLO\",\"fw\":\"%s\",\"reset\":\"%s\",\"pwm\":%s}", GB_FW_VERSION, resetName(),
           pwmOk ? "true" : "false");
#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 0, 0)
  esp_task_wdt_config_t wdt = {.timeout_ms = 600,   // (a flash sector erase can stall both cores up to 0.4 s)
                               .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&wdt);
#else
  esp_task_wdt_init(1, true);                          // IDF 4: whole seconds only
#endif
  writeLine(hello, 100); loopBeat = millis();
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
  writeLine(rep, 50);                                // the reply first, then any event the command raised
  drainEvents();
}

void loop() {
  loopBeat = millis();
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
    if (prefs.putBytes("rec", &s, sizeof s) == sizeof s) B.saveDoneSeq = s.seq;   // lets a waiting motor start
    else B.saveFailed = true;                          // full or worn flash: the motor stays off (BAD_STATE)
  }
  if (tunDue) { gb::Tun t; xSemaphoreTake(mtx, portMAX_DELAY); t = tunBuf; tunDue = false; xSemaphoreGive(mtx); prefs.putBytes("tun", &t, sizeof t); }
  delay(1);
}
