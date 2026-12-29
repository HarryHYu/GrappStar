// Stuck alarm on a small board: one counter on a DRIVEN wheel, one on a light wheel that is only DRAGGED behind.
// Prints one line every 0.1 s in the log format of ../../replay.py:  t_s,wheel_mm_s,ground_mm_s,state
// NEVER RUN ON A BOARD BY US. Set the two numbers below and check the pins.
#include "StuckAlarm.h"

const float WHEEL_MM_PER_PULSE = 1.0;    // driven wheel: its way round in mm / pulses in one turn
const float FIFTH_MM_PER_PULSE = 1.0;    // dragged wheel: the same
const uint8_t WHEEL_PIN = 2, FIFTH_PIN = 3, BUZZER_PIN = 8;    // pins 2 and 3 can interrupt on an Uno

volatile uint32_t wheelPulses = 0, fifthPulses = 0;
void wheelTick() { wheelPulses++; }
void fifthTick() { fifthPulses++; }

StuckAlarm alarmRule;
uint32_t last = 0;

void setup() {
  Serial.begin(115200);
  pinMode(WHEEL_PIN, INPUT_PULLUP);
  pinMode(FIFTH_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(WHEEL_PIN), wheelTick, RISING);
  attachInterrupt(digitalPinToInterrupt(FIFTH_PIN), fifthTick, RISING);
  Serial.println("t_s,wheel_mm_s,ground_mm_s,state");
  last = millis();
}

void loop() {
  if (millis() - last < 100) return;
  last += 100;
  noInterrupts();
  uint32_t w = wheelPulses, g = fifthPulses;
  wheelPulses = fifthPulses = 0;
  interrupts();
  // forwards only: a plain pulse counter cannot tell the direction
  int16_t wheel = (int16_t)(w * WHEEL_MM_PER_PULSE * 10), ground = (int16_t)(g * FIFTH_MM_PER_PULSE * 10);
  StuckState s = alarmRule.update(wheel, ground);
  digitalWrite(BUZZER_PIN, s == STOP_NOW || (s == SLIPPING && (millis() / 200) % 2));
  Serial.print(last / 1000.0, 1); Serial.print(','); Serial.print(wheel); Serial.print(',');
  Serial.print(ground); Serial.print(','); Serial.println(s);
}
