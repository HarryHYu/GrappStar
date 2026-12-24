// Host stub of the ESP32 Preferences (flash store): kept in memory, so it lasts as long as the simulator process.
#pragma once
#include <stdint.h>
#include <map>
#include <string>
class Preferences {
  std::map<std::string, uint32_t> v;
 public:
  bool begin(const char*, bool) { return true; }
  size_t putUInt(const char* k, uint32_t x) { v[k] = x; return 4; }
  uint32_t getUInt(const char* k, uint32_t d) { return v.count(k) ? v[k] : d; }
};
