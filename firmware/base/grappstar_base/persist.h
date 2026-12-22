// What survives a power cycle (ESP32 NVS through Preferences in the sketch). The wiper worm self-locks and the
// launch backstop (sprag #2) only lets the big gear turn forward, so the mechanism stays where it stopped. The rule:
//  - at every motion start the record is written with moving = 1 ("position unknown" until the motion ends);
//  - when the motor has stopped it is written again with the final positions and moving = 0.
// There is no absolute angle sensor (the index cam only counts), so after a cut mid-motion the base trusts only what
// SW_HOME and SW_SEATED prove; after an idle cut the saved count is kept. Plain C++, tested on a PC.
#pragma once
#include <stdint.h>
#include <string.h>

namespace gb {

static const uint32_t SAVE_MAGIC = 0x47534232;   // "GSB2"
static const uint16_t SAVE_VER = 3;               // 3: the learned width of the cam's bumps

struct Saved {
  uint32_t magic = SAVE_MAGIC;
  uint16_t ver = SAVE_VER;
  uint8_t moving = 0;           // 1 = the motor was running when this was written: positions below are NOT trusted
  uint8_t phase = 0;            // shot phase (enum Phase in base_logic.h)
  uint8_t cockKnown = 0;        // cockPhase is known
  uint8_t takenUp = 0;          // bit 0: the slack was wound in (READY); bit 1: taut
  uint8_t seated = 0;           // the dart was seated when the cock started (SW_SEATED only reads at HOME)
  uint8_t lattice = 0;          // bit 0: the index bump positions are known; bit 1: lead and clutch are known; bit 2: kSpeed was learned; bit 3: bumpDeg was
  float wiperDeg = 0;           // wiper angle (index count, deg)
  float latOff = 0;             // index bump lattice offset (0..60)
  float cockPhase = 0;          // big gear: forward sleeve deg from its rest within one shot cycle
  float lineM = 0;              // line out (estimate), -1 = unknown
  float lead = 0, clutch = 0, slackMm = 0;   // mech.h: wiper ahead of the sleeve, winch collar, loose line
  float kSpeed = 1;             // how the real wiper speed compares with the model (learned at the cam edges)
  float bumpDeg = 0;            // how wide a bump really closes the contact (learned while line is wound in)
  uint32_t seq = 0;             // write counter
  uint32_t crc = 0;
};

static_assert(sizeof(Saved) == 56, "Saved layout changed: bump SAVE_VER");

static uint32_t crc32(const uint8_t* d, int n) {
  uint32_t c = 0xFFFFFFFFu;
  for (int i = 0; i < n; i++) { c ^= d[i]; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1))); }
  return ~c;
}
static void sealSaved(Saved* s) { s->magic = SAVE_MAGIC; s->ver = SAVE_VER; s->crc = crc32((const uint8_t*)s, (int)(sizeof(Saved) - 4)); }
static bool validSaved(const Saved* s) {
  return s->magic == SAVE_MAGIC && s->ver == SAVE_VER && s->crc == crc32((const uint8_t*)s, (int)(sizeof(Saved) - 4));
}
static bool sameSaved(const Saved& a, const Saved& b) {   // ignoring seq / crc
  Saved x = a, y = b; x.seq = y.seq = 0; x.crc = y.crc = 0; return memcmp(&x, &y, sizeof(Saved)) == 0;
}

// Bench settings changed with "set" or learned with "cal" (kept apart from the position record, written rarely). Only the
// values whose mask bit is set were changed on the bench; the others come from the firmware's params (base_logic.h
// tunables() has the order: append, never reorder without a new TUN_VER)
static const uint32_t TUN_MAGIC = 0x47535432;   // "GST2"
static const uint16_t TUN_VER = 4;                // 4: springs (an older record is ignored: calibrate again)
static const int N_TUN = 13;
struct Tun {
  uint32_t magic = TUN_MAGIC; uint16_t ver = TUN_VER; uint8_t flags = 0; uint8_t pad = 0;   // flags bit 2: tension calibrated
  uint16_t mask = 0, pad2 = 0; float v[N_TUN] = {0};
  uint32_t crc = 0;
};
static_assert(sizeof(Tun) == 68, "Tun layout changed: bump TUN_VER");
static void sealTun(Tun* t) { t->magic = TUN_MAGIC; t->ver = TUN_VER; t->crc = crc32((const uint8_t*)t, (int)(sizeof(Tun) - 4)); }
static bool validTun(const Tun* t) { return t->magic == TUN_MAGIC && t->ver == TUN_VER && t->crc == crc32((const uint8_t*)t, (int)(sizeof(Tun) - 4)); }

}  // namespace gb
