// Firmware configuration of the one-motor base (base/spec/D51.md v3, with the D52 winch drum). Every spec number comes
// from params_gen.h, which tools/gen_params.py writes from base/spec/params.py: there is no second copy here, so a
// missing name stops the build instead of using an old value. Bench values (current scale, free current, N per amp)
// are runtime settings: "set" and "cal" over the protocol, kept in flash.
//
// Numbers marked GUESS were chosen on paper and checked only in the PC simulation: the bench replaces them.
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

struct Cfg {
  // ---- tick
  uint32_t tickMs = 5;

  // ---- switches: physical bit for each logical contact (-1 = not fitted), in SwId order (WIRING.md)
  int8_t swBit[SW_COUNT] = {0, 1, 2};
  uint32_t debounceMs = 20;

  // ---- wiper (BTS7960). The motor constants are GUESSES (params WIPER measured=False): the index cam corrects the speed
  // while it runs (kSpeed), "cal free" sets the free current
  float stallA = P_MAIN_STALL_A, freeA = P_MAIN_FREE_A, n0Rpm = P_MAIN_N0_RPM, stallNm = P_MAIN_STALL_NM;
  // which direction does what (D51.md section 1). FORWARD (RPWM) drives the big gear through sprag #1 (cock, fire, reset)
  // and screws the winch collar out (the drum is free). BACKWARD (LPWM) screws the collar in and winds line, while the
  // backstop holds the big gear. Fixed by the mechanism: not settings.
  static const int cockDir = +1;
  static const int reelDir = -1;

  // ---- current trips (D8, D33, D51.md section 8): 30 ms over the trip, ignored for 50 ms after a start
  float cockTripA = P_D51_TRIPS_A_COCK;        // forward with the spring (the peak at full draw is about 6.6 A, the shear pin slips at 9.2 A)
  float takeupTripA = P_D51_TRIPS_A_TAKE_UP;   // take-up: the line is tight (not a fault); counted from the motor's real free current, not from the params one
  float towTripA = P_D51_TRIPS_A_TOW;          // tow: on the 200 ms AVERAGE (the tension estimate is the real limit)
  float tripA = P_D51_TRIPS_A_REEL_IN;         // reel in and the run back to rest after a release
  float approachTripA = P_D51_TRIPS_A_APPROACH;   // the final approach (retrieve), the gentle wind-in
  float jogTripA = 3.0f;                       // backward jogs
  float jogMaxN = 10.0f;                       // a backward jog stops itself at this tension (a manual move never pulls hard)
  uint32_t tripBlankMs = P_D51_TRIPS_A_BLANK_MS;   // no trip this long after a start (inrush), except the hard trip
  int tripSamples = (int)(P_D51_TRIPS_A_HOLD_MS / 5);   // ticks in a row over the trip (30 ms)
  float hardTripA = 17.0f;                     // never exceeded in any state (fuse 20 A)
  // the current wire: a stopped motor that "draws" current, or a running one that draws none, means the reading is wrong
  float idleMaxA = 2.5f, runMinA = 0.25f; uint32_t runMinMs = 400; int runMinDuty = 110;

  // ---- speeds, main shaft deg/s. The duty follows from the motor's free speed (P_MAIN_N0_RPM), the load and the battery
  // (dutyFor() in base_logic.h), so a slower gear pair or another motor only changes params.py
  float windDps = 80;                          // take-ups
  float playDps = 55;                          // the play before every draw: no knock on the pins, and its end is found exactly
  float drawDps = 130;                         // drawing the carriage
  float slowDps = 40;                          // drawing close to the cock stop and full draw: a short run-down. GUESS
  float resetDps = 200, jogDps = 140;
  float towDps = 25;                           // a taut line comes in at this speed (tow, the end of every pull)
  float clutchDps = 115;                       // tow and reel in: not faster than this until the drum has clutched in
  int reelDuty = 255, reelMinDuty = 70;        // reel in at full duty; nothing below 27 percent (the current reading)
  int approachDuty = 77;                       // about 30 percent

  // ---- shot cycle: big gear angle in forward SLEEVE deg from its rest (the end of the last shot)
  float cycleDeg = P_D51_SHOT_CYCLE_DEG;       // one big gear turn
  float homeOpenDeg = P_D51_SHOT_HOME_OPEN_DEG;   // SW_HOME opens here (the first tooth took the rack): the count is re-zeroed
  float cockStopDeg = P_D51_SHOT_COCK_STOP_DEG;   // cocked: the draw stops here, READY
  float fullDrawDeg = P_D51_SHOT_FULL_DRAW_DEG;   // full draw: from here to the release the carriage stands on the last
  float fireStopDeg = P_D51_SHOT_FIRE_STOP_DEG;   // tooth's flat (the plateau: no spring load on the motor); its middle
  float releaseDeg = P_D51_SHOT_RELEASE_DEG;   // the last tooth lets the rack go: carriage flies forward, SW_HOME closes
  float homeWinDeg = 80.0f;                    // SW_HOME must open within this of the count (when the count is known)
  float notDrawnExtraDeg = 15;                 // "carriage not drawn": debounce travel beyond the SW_HOME window
  float homeLongDeg = 100.0f;                  // SW_HOME opened only after more than this from an unknown rest: a long gap, or a sticky lever
  float jogDrawDeg = 60.0f;                    // forward jogs with SW_HOME still closed never go further than this in all
  float homeLateDeg = 25.0f;                   // the spring is felt this far but SW_HOME has not opened: the contact is stuck
  float restEarlyDeg = 25.0f;                  // the reset stops this far before the rest (coast margin: never into the next draw)
  float seatLeadDeg = 15;                      // SW_SEATED opening more than this before SW_HOME in a cock: the dart was taken out (both
                                               // open within the first 4 mm of the draw, about 7 deg; the levers are printed: some margin)
  uint32_t reboundIgnoreMs = 500;              // D45: SW_HOME ignored this long after the release (the carriage rebounds)

  // ---- D52: lost motion, winch clutch, the cock in steps (D51.md states 2, 3 and 5; mech.h)
  float playDeg = P_D51_COCK_STEPS_PLAY_DEG, clutchDeg = P_D51_COCK_STEPS_CLUTCH_DEG;
  float mmPerDeg = P_D51_COCK_STEPS_MM_PER_DEG;   // carriage travel per forward sleeve deg
  float stepDeg = P_D51_COCK_STEPS_STEP_DEG;   // one cock step (the slack loop of a longer one would touch parts)
  float windMarginDeg = P_D51_COCK_STEPS_WIND_MARGIN_DEG;
  float dogExtraDeg = 19.0f;                   // ... and this much more before the length stop: the collar's dogs may have to slide on
                                               // to the next gap of the drum (up to 35 deg of drum). Normally the tight line stops it
  float lostMaxMm = 12;                        // a cock ends in a fault when this much loose line was never wound in (normally none)
  float windSlowMm = 2.5f;                     // take-up: slow from this much before the line should come tight
  float playSoftDeg = 12.0f;                   // the spring is looked for from this far before the end of the play
  float slowZoneDeg = 70.0f;                   // slow this far before the cock stop and from there on
  // the spring felt in the motor current: a forward run counts big gear travel from there (mech.h), so the error of
  // the play does not add up over 24 steps
  float freeUpA = 1.5f;                        // a measured zero (current without a load) at most this much over free_a. GUESS
  float loadOnA = 0.4f;                        // this much over free_a = the big gear is pulling the spring (the preload alone: about 1 A)
  float aheadDeg = 1.8f;                       // the count runs ahead of the truth by this per step (a draw ends early, never late)
  float feltLateDeg = 4.0f;                    // a load felt later than this after the play counts from here: never behind the truth
  float noLoadDeg = 9.0f;                      // no spring felt this far past the play: draw on at the normal speed
  // how many springs are fitted ("set springs"; 0 = rubber bands for the first bench test). One spring or none pulls too
  // little to be felt in the motor current: then nothing is judged by it. Every step counts from weakAheadDeg before the
  // end of the play (the count runs ahead, a draw ends early), and the fire goes on step by step, with a take-up after
  // each, until SW_HOME says the carriage flew
  float springs = P_PHYS_SPRINGS;
  float weakAheadDeg = 2.0f;
  float weakStopSteps = 1;                     // ... and the draw stops this many steps earlier: nothing corrects the count there
  float dropA = 1.5f, dropFrac = 0.45f;        // plateau: a load of at least dropA falls below this fraction of itself
  float dropFromDeg = 250.0f;                  // ... only looked for beyond this count while cocking
  float resetLoadA = 1.5f;                     // this much over free_a after a "release" = it was none (full draw: about 4 A)
  int maxSegments = 40;                        // cock: never more steps than this. Fire: the same
  uint32_t cockMaxMs = 120000, fireMaxMs = 120000;
  // ---- index cam (D12, D51.md section 7): 6 bumps per wiper turn
  float bumpDeg = P_D51_INDEX_BUMP_DEG;        // angular width of one bump (contact closed)
  float kSpeed0 = 1.25f;                       // a new board takes the motor as this much faster than params.py until the cam has shown the
                                               // real speed: an estimate that is too fast makes the count run ahead (safe), never behind
  float spinMs = 45.0f;                        // the shaft's spin-up and run-down time constant at the first start (then learned). GUESS: a wiper
                                               // motor's rotor gives 25 to 60

  // ---- take-up: backward until the line is tight
  float takeupN = P_D51_TENSION_TAKEUP_N;      // the line is tight at this tension (about 0.3 A over free running)

  // ---- winch and tension (D51.md section 8): the drum winds the line at the pack radius
  float rotorRatio = P_D51_REEL_ROTOR_RATIO;   // drum turns per wiper turn
  float spoolREmpty = P_D51_REEL_SPOOL_R_EMPTY, spoolRFull = P_D51_REEL_SPOOL_R_FULL;   // pack radius, mm
  float lineTotalM = P_D51_REEL_LINE_M;        // line on the drum when it is full (dart seated)
  // dart-side T = k_n_per_a x (r_full / r_pack) x (I - free_a) + tension_offset_n; r_pack from the line on the drum
  // (line_m unknown: the empty drum, the highest estimate, so the tow stops early rather than late)
  float kNperA = P_D51_TENSION_K_N_PER_A;
  float tensOffsetN = P_D51_TENSION_OFFSET_N;
  float limitN = P_D51_TENSION_TOW_LIMIT_N;    // default max_n for reel and tow
  float limitMaxN = P_D51_TENSION_TOW_LIMIT_MAX_N;   // absolute cap at the dart (BAD_ARG above)
  // the close-tow cap (params tension.tow_cap_m, physics tow_push): with the dart ahead and below, the line turns over the
  // sled's nose and pushes the carriage back by T (gain - cos a), a = rail angle + the line's angle down to the dart, gain =
  // the friction of that turn. The firmware lowers max_n of a tow or reel in so that this push stays under what the springs
  // hold with margin (worked out for two springs; one holds half of it, three one and a half times). The dart's distance is line_m minus towCapLineM
  // (the line inside the base). line_m unknown: the dart counts as at the nose
  float towDropM = P_PHYS_LIP_DROP_M, towPushMaxN = P_PHYS_TOW_PUSH_MAX_N, towLineGain = P_PHYS_LINE_GAIN;
  float towCapLineM = 0.3f;
  float approachN = P_D51_TENSION_APPROACH_N;  // final approach: over this = DART_STUCK (D41)
  float towSlackFrac = 0.25f;                  // tow: above this fraction of max_n the duty stays at the minimum (taut line)
  // tow: the loose line comes in at full speed only for a limit and a line length this high, else slower in proportion:
  // the faster it goes tight, the more the pull overshoots (a low limit and a short, stiff line feel that most)
  float towFullSpeedN = 55.0f, towFullSpeedM = 4.0f;
  int towRampPerTick = 2;                      // tow: duty ramp while the line is slack (min to full in about 0.5 s)
  float tensionLeadMs = 60;                    // tow: cut when the raw estimate plus its rise rate x this reaches max_n
  uint32_t rawHoldMs = 30;                     // the unfiltered estimate at or over max_n this long holds the tow
  float tensionAvgMs = P_D51_TRIPS_A_TOW_AVG_MS;   // D33: the tension estimate (and the tow trip current) averaged over this
  uint32_t tensionIgnoreMs = 80;               // ramp inrush is not tension
  float taperFrac = 0.30f;                     // the duty tapers over the last 30 percent of max_n
  float seatSlowM = 1.5f;                      // retrieve: full duty down to this line_m, then the approach duty
  float lineErrM = 1.0f;                       // retrieve: line_m is only an estimate, the time limit allows for this much more
  uint32_t approachMinMs = 20000, approachUnknownMs = 600000;   // retrieve time limit (line_m unknown: 600 s)
  uint32_t reelMaxMs = 240000;

  // ---- the gentle wind-in while the dart drills ("creep"). ALL GUESSES, to be set in the yard test
  // (kedge/DART_PULLTEST.md): the base cannot feel 3 N, so it winds little and slowly and stops by length
  float creepPulseM = 0.010f;                  // line per pulse
  uint32_t creepPeriodMs = 800;                // one pulse in this time: 10 mm / 0.8 s = 12.5 mm/s on average
  float creepM = 0.15f;                        // at most this much line after the loose line is in
  // the loose line: nobody knows how much there really is (the dart may have slid on after the landing), and the base cannot feel a
  // dart that only slides along (1 to 2 N). So only the part that is loose for sure comes in fast, the rest in pulses like
  // the pull itself: a line that is tight early then moves the dart no faster than the screws can follow
  int creepSlackDuty = 160;                    // the start (about 4 cm/s) ...
  float creepFastFromM = 0.04f;                // ... after this much line at full speed (about 6.5 cm/s) ...
  float creepFastFrac = 0.6f;                  // ... up to this part of the loose line, then the pulses
  float creepSlackMaxM = 2.0f;                 // the most loose line a "creep" may take in first (slack_m)
  float creepTautN = 3.0f;                     // the loose line counts as in when the average tension reaches this
  float creepMaxN = 6.0f, creepMaxNCap = 12.0f;   // ends at this tension (default of max_n, and its limit)
  uint32_t creepHoldMs = 1500;                 // deadman: every "creep" keeps it alive this long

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
  bool requireSeated = true;                   // cock and fire need the dart seated (false counts only with springs 0: rubber bands)
  bool requireTaut = false;                    // true: arm and fire also need the take-up to have felt takeup_n (bench option)
};

}  // namespace gb
