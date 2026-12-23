// Host implementation of the TwoWire stub over the simulated I2C bus (sim_world).
#include "Wire.h"
#include "sim_world.h"
#include <chrono>
#include <thread>

// knob bus_stuck: a data line held low. Every transfer fails after the Wire time limit of the sketch (setTimeOut(20))
static bool stuck() {
  if (!sim::busStuck()) return false;
  std::this_thread::sleep_for(std::chrono::milliseconds(20)); return true;
}

TwoWire Wire;

void TwoWire::beginTransmission(uint16_t address) { addr_ = address; txLen_ = 0; }
size_t TwoWire::write(uint8_t b) {
  if (txLen_ >= (int)sizeof tx_) return 0;
  tx_[txLen_++] = b; return 1;
}
uint8_t TwoWire::endTransmission(bool) {
  if (stuck()) { txLen_ = 0; return 5; }              // 5 = timeout
  bool ok = txLen_ ? sim::i2cWrite((uint8_t)addr_, tx_, txLen_) : sim::i2cProbe((uint8_t)addr_);
  txLen_ = 0;
  return ok ? 0 : 2;                                  // 2 = NACK on the address
}
uint8_t TwoWire::requestFrom(uint16_t address, uint8_t quantity, bool) {
  if (stuck()) { rxLen_ = rxPos_ = 0; return 0; }
  if (quantity > sizeof rx_) quantity = sizeof rx_;
  rxLen_ = sim::i2cRead((uint8_t)address, rx_, quantity); rxPos_ = 0;
  return (uint8_t)rxLen_;
}
