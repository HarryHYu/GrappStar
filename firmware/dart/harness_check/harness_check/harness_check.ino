// Checks the dart's wires one by one BEFORE the first battery. XIAO ESP32S3, power ONLY from the Mac's USB cable, ON plug and bench battery OUT.
// All thinking, and why it can harm nothing: check_logic.h. This program opens no WiFi, never drives a pin HIGH and never writes to a chip.
// Afterwards load the dart's own program again (firmware/dart/kedge_dart).
#include <Wire.h>
#include <driver/gpio.h>
#include "check_logic.h"

#if !ARDUINO_USB_CDC_ON_BOOT
#error "Tools > USB CDC On Boot must be Enabled"
#endif
static const int GPIO[hc::NP] = {D0, D1, D2, D3, D8, D9, D4, D5, D10, D6, D7};
static_assert(D0 == 1 && D4 == 5 && D5 == 6 && D9 == 8 && D10 == 9, "wrong board chosen");      // GPIO1 to GPIO10 are the inputs that can measure volts

struct Board : hc::Io {
  bool meter[hc::NP] = {false};                                  // this pin is set up for measuring
  static bool digital(int p) { return p == hc::P_D6 || p == hc::P_D7; }
  gpio_num_t g(int p) { return (gpio_num_t)GPIO[p]; }
  void ready(int p) { if (digital(p) || meter[p]) return; analogReadMilliVolts(GPIO[p]); meter[p] = true; }     // the first reading sets the pin up and removes its pulls
  void pull(int p, int dir) override {
    if (digital(p)) pinMode(GPIO[p], INPUT); else ready(p);
    gpio_set_pull_mode(g(p), dir > 0 ? GPIO_PULLUP_ONLY : dir < 0 ? GPIO_PULLDOWN_ONLY : GPIO_FLOATING);
  }
  int mv(int p) override {
    if (digital(p)) return digitalRead(GPIO[p]) ? 3300 : 0;
    uint32_t s = 0; for (int k = 0; k < 4; k++) s += analogReadMilliVolts(GPIO[p]);
    return (int)(s / 4);
  }
  void low(int p, bool on) override {                            // the two bus wires only: open drain, weakest strength. It can pull to ground and let go, nothing else
    if (p != hc::P_SDA && p != hc::P_SCL) return;
    if (on) { pinMode(GPIO[p], INPUT); gpio_set_drive_capability(g(p), GPIO_DRIVE_CAP_0); digitalWrite(GPIO[p], HIGH); pinMode(GPIO[p], OUTPUT_OPEN_DRAIN); gpio_set_drive_capability(g(p), GPIO_DRIVE_CAP_0); digitalWrite(GPIO[p], LOW); }
    else { digitalWrite(GPIO[p], HIGH); pinMode(GPIO[p], INPUT); }
    meter[p] = false;
  }
  bool isLow(int p) override { return digitalRead(GPIO[p]) == LOW; }
  bool open(bool crossed) { return Wire.begin(crossed ? D5 : D4, crossed ? D4 : D5, 50000); }
  void shut() { Wire.end(); for (int p : {hc::P_SDA, hc::P_SCL}) { pinMode(GPIO[p], INPUT); meter[p] = false; } }
  bool answers(bool crossed, uint8_t a) override {
    if (!open(crossed)) return false;
    Wire.setTimeOut(20); bool ok = false;
    for (int k = 0; k < 3 && !ok; k++) { Wire.beginTransmission(a); ok = Wire.endTransmission() == 0; if (!ok) delay(5); }
    shut(); return ok;
  }
  int railMv() override {                                        // INA219 register 2, bus voltage: bits 3 to 15, 4 mV each. Only read
    if (!open(false)) return -1;
    int r = -1; Wire.beginTransmission(0x40); Wire.write(0x02);
    if (Wire.endTransmission() == 0 && Wire.requestFrom(0x40, 2) == 2) { int h = Wire.read(), l = Wire.read(); r = ((h << 8 | l) >> 3) * 4; }
    shut(); return r;
  }
  void wait(uint32_t us) override { if (us < 5000) delayMicroseconds(us); else delay(us / 1000); }
};
Board B;
hc::Check H(B);
uint32_t said = 0;

void page() {
  char t[300];
  Serial.println("\n==== THE DART'S WIRES ====   ON plug OUT, no bench battery");
  if (H.valid) for (int n = 1; n < 49; n++) if (H.say[n] != hc::S_METER) { H.line(n, t, sizeof t); Serial.println(t); delay(2); }
  if (H.valid) { Serial.print("meter      I cannot see these, use the list on the page:"); for (int n = 1; n < 49; n++) if (H.say[n] == hc::S_METER) { Serial.print(' '); Serial.print(n); } Serial.println(); }
  for (int k = 0; k < H.nExtra; k++) { Serial.print(">>> "); Serial.println(H.extra[k]); }
  if (H.valid && !H.looks() && !H.stopped && H.ina && H.bno && !H.nExtra) Serial.println("ALL THAT I CAN SEE IS GOOD. Now the meter list on the page, then the battery.");
  else { Serial.print("NO BATTERY YET. "); Serial.print(H.looks()); Serial.println(" line(s) say LOOK HERE. USB out, repair the top one, test again."); }
  snprintf(t, sizeof t, "(readings for the chat: rail %d mV, measure %d, up %d %d %d %d %d %d, down %d %d %d %d %d %d, bus %d %d / %d %d)", H.rail, H.ref, H.up[0], H.up[1], H.up[2], H.up[3], H.up[4], H.up[5],
           H.dn[0], H.dn[1], H.dn[2], H.dn[3], H.dn[4], H.dn[5], H.up[6], H.up[7], H.dn[6], H.dn[7]);
  Serial.println(t); Serial.println("Type t to test again.");
}

void setup() { for (int p = 0; p < hc::NP; p++) pinMode(GPIO[p], INPUT); Serial.begin(115200); }

void loop() {
  int c = Serial.available() ? Serial.read() : -1;
  if (c == 't' || c == 'T') { H.run(); page(); said = millis(); }
  else if ((c == 'g' || c == 'G') && H.ask) { H.run(true); page(); said = millis(); }
  if (said == 0 && millis() % 3000 < 5) { Serial.println("Wire check. ON plug OUT? No bench battery? Then type t"); delay(10); }
}
