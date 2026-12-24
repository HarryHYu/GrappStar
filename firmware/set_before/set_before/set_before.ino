// The motor that turns a screw, on its own small board. XIAO ESP32S3, spare DRV8833, one straight drill motor.
// Wires and drawing: ../WIRING.md. The rules (when it may turn, when it stops) are all in set_logic.h and are tested on a PC.
// Everything goes over the USB cable. No WiFi: this program never opens a radio.
#include <esp_task_wdt.h>
#include "set_logic.h"

#if !ARDUINO_USB_CDC_ON_BOOT
#error "Tools > USB CDC On Boot must be Enabled"
#endif

static const int PIN_SENSE = 1;    // D0: the thin wire, through 10 k
static const int PIN_COUNT = 2;    // D1: turn contact to GND
static const int PIN_IN1 = 7;      // D8: AIN1
static const int PIN_IN2 = 8;      // D9: AIN2
static_assert(D0 == PIN_SENSE && D1 == PIN_COUNT && D8 == PIN_IN1 && D9 == PIN_IN2, "wrong board chosen");

setb::Logic L;
setb::Upper U;
char buf[48]; int nb = 0; bool tooLong = false;
uint32_t lastMs = 0, lastSay = 0;

// Slow decay: one input stays high, the other gives the pauses. Both low = the motor is free
void drive(int dir, float duty) {
  int off = (int)lroundf((1.f - duty) * 255.f);
  if (dir == 0) { ledcWrite(PIN_IN1, 0); ledcWrite(PIN_IN2, 0); return; }
  ledcWrite(dir > 0 ? PIN_IN1 : PIN_IN2, 255);
  ledcWrite(dir > 0 ? PIN_IN2 : PIN_IN1, off);
}

void say(const char* s) { if (s[0] && Serial.availableForWrite() > (int)strlen(s) + 2) Serial.println(s); }   // never waits for the other side

void setup() {
  digitalWrite(PIN_IN1, LOW); pinMode(PIN_IN1, OUTPUT); digitalWrite(PIN_IN2, LOW); pinMode(PIN_IN2, OUTPUT);
  ledcAttach(PIN_IN1, 20000, 8); ledcAttach(PIN_IN2, 20000, 8);
  drive(0, 0);
  pinMode(PIN_COUNT, INPUT_PULLUP);
  analogSetPinAttenuation(PIN_SENSE, ADC_0db);                     // 0 to 0.95 V
  Serial.setTxBufferSize(1024); Serial.setTxTimeoutMs(0); Serial.begin(115200);
  esp_task_wdt_config_t w = {}; w.timeout_ms = 1000; w.trigger_panic = true;
  if (esp_task_wdt_reconfigure(&w) != ESP_OK) esp_task_wdt_init(&w);
  esp_task_wdt_add(nullptr);                                       // hangs for a second: restart, and both inputs are low again
  lastMs = millis();
}

void loop() {
  uint32_t now = millis();
  if (now == lastMs) { U.add(analogReadMilliVolts(PIN_SENSE) / 1000.f); return; }
  lastMs = now;
  esp_task_wdt_reset();

  char out[180];
  for (int k = 0; k < 64 && Serial.available(); k++) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      buf[nb] = 0;
      if (tooLong) { L.halt(setb::S_BAD); say("NO line too long"); }
      else if (nb) { out[0] = 0; L.line(buf, now, out, sizeof out); say(out); }
      nb = 0; tooLong = false;
    } else if (nb < (int)sizeof buf - 1) buf[nb++] = c;
    else tooLong = true;
  }
  if (L.move != setb::M_NONE && !Serial) L.halt(setb::S_SILENT);   // the cable's other end has closed

  U.add(analogReadMilliVolts(PIN_SENSE) / 1000.f);
  L.tick(now, U.get(), digitalRead(PIN_COUNT) == LOW);
  drive(L.dir(), L.duty(now));

  if (L.msg[0]) { say(L.msg); L.msg[0] = 0; }
  if (now - lastSay >= 200) { lastSay = now; L.status(out, sizeof out, now); say(out); }
}
