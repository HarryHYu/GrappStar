// Firmware configuration, D51 fire-and-reel MVP (base/spec/D51.md). Spec numbers come from params_gen.h (generated from
// base/spec/params.py by tools/gen_params.py, the D51 block once the CAD and physics runs write it); everything here
// has a default so a missing spec value never breaks the build. Bench values (current scale, free current, N per amp)
// are runtime settings: "set" over the protocol, kept in flash.
#pragma once
#include <stdint.h>
#include <math.h>
#include "params_gen.h"

namespace gb {

// Contacts (D51.md section 7). Each maps onto one switch pin (bit 0..2 = PIN_SW_HOME, PIN_SW_SEATED, PIN_SW_INDEX) or -1
// when not fitted. SW_HOME: carriage on its front stop. SW_SEATED: dart tail on the pusher (the carriage plunger presses
// its lever only at HOME). SW_INDEX: one of the 6 bumps on the outer coupler cam (the wiper angle encoder).
enum SwId { SW_HOME, SW_SEATED, SW_INDEX, SW_COUNT };
static const char* const SW_NAME[SW_COUNT] = {"SW_HOME", "SW_SEATED", "SW_INDEX"};
static const char* const SW_TEL[SW_COUNT] = {"H", "S", "I"};   // telemetry keys (PROTOCOL.md)

// ---- spec numbers: params.py D51 block first, then the older blocks, then the D51.md defaults
#ifndef P_D51_RAIL_DEG
#define P_D51_RAIL_DEG 34.0f
#endif
#ifndef P_D51_SHOT_CYCLE_DEG
#ifdef P_LAUNCH_WIPER_TURNS_PER_SHOT
#define P_D51_SHOT_CYCLE_DEG (P_LAUNCH_WIPER_TURNS_PER_SHOT * 360.0f)
#else
#define P_D51_SHOT_CYCLE_DEG 553.8f
#endif
#endif
#ifndef P_D51_SHOT_HOME_OPEN_DEG
#define P_D51_SHOT_HOME_OPEN_DEG 9.0f
#endif
#ifndef P_D51_SHOT_COCK_STOP_DEG
#define P_D51_SHOT_COCK_STOP_DEG 395.0f
#endif
#ifndef P_D51_SHOT_RELEASE_DEG
#define P_D51_SHOT_RELEASE_DEG 432.7f
#endif
#ifndef P_D51_INDEX_BUMP_DEG
#define P_D51_INDEX_BUMP_DEG 24.0f
#endif
#ifndef P_D51_REEL_ROTOR_RATIO
#define P_D51_REEL_ROTOR_RATIO (50.0f / 40.0f)
#endif
#ifndef P_D51_REEL_SPOOL_R_EMPTY
#define P_D51_REEL_SPOOL_R_EMPTY 18.0f
#endif
#ifndef P_D51_REEL_SPOOL_R_FULL
#define P_D51_REEL_SPOOL_R_FULL 25.5f
#endif
#ifndef P_D51_REEL_LINE_M
#define P_D51_REEL_LINE_M 20.0f
#endif
#ifndef P_D51_TENSION_K_N_PER_A
#define P_D51_TENSION_K_N_PER_A 13.2f     // physics D51: wiper 0.909 N m/A, mesh 0.97, rotor 1.25, r 25.5, path gain 2.10
#endif
#ifndef P_D51_TENSION_OFFSET_N
#define P_D51_TENSION_OFFSET_N -1.5f
#endif
#ifndef P_D51_TENSION_TAKEUP_N
#define P_D51_TENSION_TAKEUP_N 3.0f
#endif
#ifndef P_D51_TENSION_APPROACH_N
#define P_D51_TENSION_APPROACH_N 20.0f
#endif
#ifndef P_D51_TENSION_TOW_LIMIT_N
#define P_D51_TENSION_TOW_LIMIT_N 40.0f
#endif
#ifndef P_D51_TENSION_TOW_LIMIT_MAX_N
#define P_D51_TENSION_TOW_LIMIT_MAX_N 50.0f
#endif
#ifndef P_D51_TENSION_TOW_CAP_M_N40
#define P_D51_TENSION_TOW_CAP_M_N40 1.6f   // D51g: the carriage stays on its stop at 40 N only with the dart beyond this
#endif
#ifndef P_D51_TENSION_TOW_CAP_M_N50
#define P_D51_TENSION_TOW_CAP_M_N50 2.4f   // ... and at 50 N beyond this
#endif
#ifndef P_D51_TRIPS_A_COCK
#define P_D51_TRIPS_A_COCK 6.5f
#endif
#ifndef P_D51_TRIPS_A_TAKE_UP
#define P_D51_TRIPS_A_TAKE_UP 3.0f
#endif
#ifndef P_D51_TRIPS_A_TOW
#define P_D51_TRIPS_A_TOW 6.5f
#endif
#ifndef P_D51_TRIPS_A_REEL_IN
#define P_D51_TRIPS_A_REEL_IN 5.0f
#endif
#ifndef P_D51_TRIPS_A_APPROACH
#define P_D51_TRIPS_A_APPROACH 3.0f
#endif
#ifndef P_D51_TRIPS_A_BLANK_MS
#define P_D51_TRIPS_A_BLANK_MS 50
#endif
#ifndef P_D51_TRIPS_A_HOLD_MS
#define P_D51_TRIPS_A_HOLD_MS 30
#endif
#ifndef P_D51_TRIPS_A_TOW_AVG_MS
#define P_D51_TRIPS_A_TOW_AVG_MS 200
#endif

struct Cfg {
  // ---- tick
  uint32_t tickMs = 5;

  // ---- switches: physical bit for each logical contact (-1 = not fitted), in SwId order (WIRING.md)
  int8_t swBit[SW_COUNT] = {0, 1, 2};
  uint32_t debounceMs = 20;

  // ---- wiper (BTS7960)
  float stallA =
#ifdef P_WIPER_STALL_A
      P_WIPER_STALL_A;
#else
      18.0f;
#endif
  float freeA =
#ifdef P_WIPER_FREE_A
      P_WIPER_FREE_A;
#else
      1.5f;
#endif
  float n0Rpm =
#ifdef P_WIPER_N0_RPM
      P_WIPER_N0_RPM;
#else
      45.0f;
#endif
  // which direction does what (D51.md section 1): FORWARD (RPWM) drives the big gear through sprag #1 (cock, fire,
  // reset) and turns the rotor backward (pickup pin in); BACKWARD (LPWM) winds the rotor (pin out) while the backstop
  // holds the big gear. Fixed by the mechanism: not settings.
  static const int cockDir = +1;
  static const int reelDir = -1;

  // ---- current trips (D8, D33, D51.md section 8): 30 ms over the trip, ignored for 50 ms after a start
  float cockTripA = P_D51_TRIPS_A_COCK;        // cock and fire (forward): peak cock about 4.4 A
  float takeupTripA = P_D51_TRIPS_A_TAKE_UP;   // the take-up after the cock
  float towTripA = P_D51_TRIPS_A_TOW;          // tow: on the 200 ms AVERAGE (the tension estimate is the real limit)
  float tripA = P_D51_TRIPS_A_REEL_IN;         // reel in (reel until stop) and the reset after a release
  float approachTripA = P_D51_TRIPS_A_APPROACH;   // the final approach (retrieve, reel until seated)
  float jogTripA = 3.0f;                       // jogs
  float jogMaxN = 10.0f;                       // a backward jog stops itself at this tension (a manual move never pulls hard)
  uint32_t tripBlankMs = P_D51_TRIPS_A_BLANK_MS;   // no trip this long after a start (inrush), except the hard trip
  int tripSamples = (int)(P_D51_TRIPS_A_HOLD_MS / 5);   // ticks in a row over the trip (30 ms)
  float hardTripA = 17.0f;                     // never exceeded in any state (fuse 20 A)

  // ---- duties (0..255)
  int cockDuty = 255, cockSlowDuty = 140, fireDuty = 255, resetDuty = 200, jogDuty = 150;
  float cockSlowDeg = 60;                      // D51.md: slow over the last 60 deg before the cock stop
  int takeupDuty = 77;                         // about 30 percent
  int reelDuty = 255, reelMinDuty = 70;        // reel in at full duty; nothing below 27 percent (the IS reading)
  int approachDuty = 77;                       // about 30 percent

  // ---- shot cycle: forward wiper deg from the big gear REST (the end of the last shot). D50 kinematics unchanged
  // (launch_NOTES.md section 3): big gear 40T, drive gear 26T, one turn = 553.8 wiper deg, release at 432.7.
  float cycleDeg = P_D51_SHOT_CYCLE_DEG;
  float homeOpenDeg = P_D51_SHOT_HOME_OPEN_DEG;   // SW_HOME opens here (the first tooth takes the rack): the count is re-zeroed
  float homeWinDeg = 12.0f + 68.0f;            // ... within this (the count may run up to one land gap and one lead ahead)
  float cockStopDeg = P_D51_SHOT_COCK_STOP_DEG;   // cocked: stop here, short of the release (the fire retracts the pin first)
  float releaseDeg = P_D51_SHOT_RELEASE_DEG;   // the last tooth lets the rack go: carriage flies forward, SW_HOME closes
  float releaseWinDeg = 15.0f;
  float idxSlackDeg = 60.0f;                   // one bump: how far the index count may be out between bumps
  float minReleaseMarginDeg = 30.0f;           // the cock stop stays at least this short of the release (pin retracts in 22.4)
  float restEarlyDeg = 25.0f;                  // the reset stops this far before the rest (coast margin: never into the next draw)
  float notDrawnExtraDeg = 15;                 // "carriage not drawn": debounce travel beyond the SW_HOME window
  float seatLeadDeg = 4;                       // SW_SEATED opening more than this before SW_HOME in a cock: the dart was taken out
  float noReleaseExtraDeg = 20;                // "no release seen": slam bounce and the debounce at near free speed
  uint32_t reboundIgnoreMs = 500;              // D45: SW_HOME ignored this long after the release (the carriage rebounds)
  uint32_t cockMaxMs = 20000, fireMaxMs = 20000;
  float coastDeg = 1.0f;                       // stop this much early (the worm stops the shaft almost at once)

  // ---- index cam (D12, D51.md section 7): 6 bumps per wiper turn
  float bumpDeg = P_D51_INDEX_BUMP_DEG;        // angular width of one bump (contact closed)
  uint32_t coastMs = 120;                      // the shaft may still turn this long after a stop

  // ---- take-up after the cock (D51.md state 3): backward until the line is straight
  float takeupN = P_D51_TENSION_TAKEUP_N;      // tension target
  float takeupM = 0.26f;                       // main stop: this much line wound since the cock ended (D51.md state 3: the
                                               // 0.241 m cock slack plus a margin, about 1.3 wiper turns with a full spool).
                                               // 3 N is only about 0.2 A above free running, so takeup_n is the early stop
  uint32_t takeupMaxMs = 20000;

  // ---- reel and tension (D51.md section 8): stationary spool, the rotor winds the line at the pack radius
  float rotorRatio = P_D51_REEL_ROTOR_RATIO;   // rotor turns per wiper turn (bus gear 50T, reel gear 40T)
  float spoolREmpty = P_D51_REEL_SPOOL_R_EMPTY, spoolRFull = P_D51_REEL_SPOOL_R_FULL;   // pack radius, mm
  float lineTotalM = P_D51_REEL_LINE_M;        // line on the spool when it is full (dart seated)
  // dart-side T = k_n_per_a x (r_full / r_pack) x (I - free_a) + tension_offset_n; r_pack from the line on the spool
  // (line_m unknown: the empty spool, the highest estimate, so the tow stops early rather than late)
  float kNperA = P_D51_TENSION_K_N_PER_A;
  float tensOffsetN = P_D51_TENSION_OFFSET_N;
  float limitN = P_D51_TENSION_TOW_LIMIT_N;    // default max_n for reel and tow
  float limitMaxN = P_D51_TENSION_TOW_LIMIT_MAX_N;   // absolute cap at the dart (BAD_ARG above)
  // the close-tow cap (D51g, params tension.tow_cap_m): with the dart ahead and below, the line turns over the lip
  // roller and pushes the carriage back by T (1 - cos a), a = rail angle + the line's angle down to the dart. At
  // 40 N the carriage stays on its stop only with the dart beyond towCapM40, at 50 N beyond towCapM50. The firmware
  // fits that geometry (an effective drop and the push limit) to the two points and caps max_n of a tow or reel in by
  // the dart distance, estimated as line_m minus towCapLineM (the line inside the base: eye, rail, lip). line_m
  // unknown: the dart counts as at the lip (the lowest cap)
  float towCapM40 = P_D51_TENSION_TOW_CAP_M_N40, towCapM50 = P_D51_TENSION_TOW_CAP_M_N50;
  float towCapLineM = 0.3f;
  float approachN = P_D51_TENSION_APPROACH_N;  // final approach: over this = DART_STUCK (D41)
  float towSlackFrac = 0.25f;                  // tow: above this fraction of max_n the duty stays at the minimum (taut line)
  int towRampPerTick = 2;                      // tow: duty ramp while the line is slack (min to full in about 0.5 s)
  float tensionLeadMs = 60;                    // tow: cut when the raw estimate plus its rise rate x this reaches max_n
  uint32_t rawHoldMs = 30;                     // the unfiltered estimate at or over max_n this long holds the tow
  float tensionAvgMs = P_D51_TRIPS_A_TOW_AVG_MS;   // D33: the tension estimate (and the tow trip current) averaged over this
  uint32_t tensionIgnoreMs = 80;               // ramp inrush is not tension
  float taperFrac = 0.30f;                     // the duty tapers over the last 30 percent of max_n
  float seatSlowM = 1.5f;                      // retrieve: full duty down to this line_m, then the approach duty
  uint32_t approachMinMs = 20000, approachUnknownMs = 600000;   // retrieve time limit (line_m unknown: 600 s)
  // slowest line speed at a duty (loaded, most line in): v = mpsPerDuty x duty - mpsOff (45 rpm x 1.25 x 2 pi x 25 mm
  // = 0.15 m/s free at full duty)
  float mpsPerDuty = 0.13f, mpsOff = 0.01f;
  uint32_t reelMaxMs = 240000;

  // ---- power
  float vbatLow = 9.9f;                        // 3.3 V per cell under load: BROWNOUT if below for vbatLowMs while the motor runs
  uint32_t vbatLowMs = 300;
  float vbatPresent = 6.0f;                    // below this the battery is unplugged (USB only): motors refused (NO_POWER)
  float vbatScale = (100.0f + 22.0f) / 22.0f;  // divider 100 k / 22 k
  bool vbatWired = true;                       // the divider is fitted (WIRING.md). Off: no battery checks (set vbat_wired false)

  // ---- protocol
  float railDeg = P_D51_RAIL_DEG;              // fixed rail pitch (report only)
  uint32_t armMs = 3000;                       // arm token lifetime
  uint32_t jogMaxMs = 1500;
  float hostTimeoutS = 0;                      // 0 = off. Else: no line from the Jetson for this long while the motor runs = stop
  uint32_t telSlowMs = 100, telFastMs = 50;    // 10 Hz idle, 20 Hz while the motor runs
  bool requireSeated = true;                   // cock and fire need the dart seated (no dry fire)
  bool requireTaut = false;                    // true: arm and fire also need the take-up to have felt takeup_n (bench option;
                                               // off by default because the take-up stops by wound length, D51.md state 3)
};

}  // namespace gb
