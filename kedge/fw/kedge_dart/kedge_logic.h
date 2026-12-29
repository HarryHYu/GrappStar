// KEDGE dart control logic v4.9 (dart v37): plain C++, no Arduino calls, so it is unit-tested on a PC (see
// ../test/test_logic.cpp). The sketch supplies the hardware through the Io struct and feeds IMU samples in.
//
// v4.9 (24 Dec 2026): ANCHORED has to be earned. "anchored" / ANCHORED only says that the anchor sequence has ended and the arms
// may be out. Whether the dart is in the ground is a second word, /status "ground": "in" only when everything the dart can see
// says so (tail down, drills under a load like soil for long enough, pods on their stops, nothing moved it), "not_sure" or "not_in"
// with the reason in "ground_why". See judge(). The current limits of it are GUESSES until a real drill has turned in real soil.
//
// v4.8 (23 Dec 2026, dart v37): righting on a slope. On a slope of about 8 deg or more a dart lying well on its belly was often
// called not upright (4.7). Now a pod roll goes on for about half of the pods' swing, and it is upright when the dart has turned by
// 35 deg or more and the tilt is under 30 (see slopeMaxDeg). The leg may push for 3 s at its stall instead of 1.5 (legStallMs), so a
// leg motor 30 % weaker still turns the dart over. Known: after a pod roll on a slope over 5 deg the warning tail_up comes even when
// the tail is down (the slope is not known then; a rule that guessed it hid real ones in the fuzz test).
//
// v4.6 (22 Dec 2026, dart v37): after a hard landing the pods may have slipped on the pod motor (the printed couplers' D holes
// wear on the side that FOLDS the pods): they hang up to 16 deg further down than the motor's count, one or both. The side
// that pushes them down stays good, so the count is right on the way DOWN as long as the motor's zero stays where it was:
//   - /auto does NOT fold the pods first. Folding takes the motor up to 16 deg past its old zero (on the worn edge), a
//     count started there says "down" that much too early, and pods held by soil would pass for down (test_logic, v4.6)
//   - where a sequence does fold them (release, a pod roll that failed), what the motor turned further than on the way
//     down is kept as podsPlay and the count starts that far below zero
//   - the pods' axle is 1.5 higher in the final v37: 49.75 deg of travel, the tips touch at 18.2
//   - the tilt at the start of the anchor counts as a slope only with the pods folded (after a pod roll they hold the tail up)
//
// v4.5 (22 Dec 2026, dart v37): the pods swing about a fixed hinge at the front, so the pod motor cannot push a screw into
// the ground: when the tips touch (18 of the 49.75 deg) the pods lift the TAIL (up to 26 deg), at about half speed, and the
// screws then pull the tail back down while the dart slides back (kedge/entry37.py). So:
//   - the drills reach full speed before the tips touch: the pods wait 0.25 s at about 10 deg (drillSpinMs)
//   - when the pods are seen to carry the tail, their travel is counted with that half speed (loadedMs): a stall in the
//     soil part way is not taken for the end stop any more
//   - after the pods the drills run on until the tail is back down (tilt): 5 s at least, 25 s at most. A tail that is
//     still up then means the screws are not in: warning tail_up
//
// v4.3 (9 Nov 2026, dart v34): no foot and no kick leg. The old kick channel (DRV#1 B) drives the RIGHTING LEG (flush in
// the dorsal groove, swings 0 to 178 deg over the nose; far stop = its bed in the nose top, fold stop = the groove floor);
// the foot channel (DRV#2 B, D6/D7) is not wired and never driven (keys 4 / $ refused). /auto = righting (if needed),
// then pods down with the drills spinning. Righting mirrors the study sim (kedge/sim_righting simCore) on v34's one
// deploy worm: belly up = leg flip, on a flank = both pods out with the drills off, upright = tilt under 15 deg.
//
// v4 changes (3 Nov 2026): DRV8833 #3 removed from the dart (it goes to the base station). DRV#2 channel A drives both
// drill motors in parallel, DRV#2 channel B drives the foot. New: release sequence, phase, fault codes, flight and
// landing detection, 12 s flight log ring buffer, per-motor stall, sequence time limits, low rail and sensor-loss
// handling.
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

namespace kedge {

// THE number of this program, written here and nowhere else in the code. docs/build/test_dart_version.py goes red when a paper or a
// page that tells somebody what to expect names another one
#define KEDGE_FW_NUMBER "5.2"
// THE LEG OUT IN FRONT (v5.0), a switch that is OFF. Set it to 1 and flash again only after BOTH: the 10 minute table test in
// kedge/round11/LEG_HOLD.md (the worm does not creep) AND a yes in docs/next_version/drill_bite/TABLE_CHECK.md
#ifndef KEDGE_LEG_FRONT
#define KEDGE_LEG_FRONT 0
#endif
static const char* const FW_VERSION = "kedge-dart-v" KEDGE_FW_NUMBER;

// KICK is the channel of the righting leg (the name stays for the API: /status motors.kick); FOOT is not wired
enum { DEPLOY = 0, KICK = 1, DRILLS = 2, FOOT = 3, NMOT = 4 };
static inline const char* motorName(int m) {
  static const char* n[] = {"deploy", "leg", "drills", "foot"};
  return (m >= 0 && m < NMOT) ? n[m] : "?";
}

// ---------------------------------------------------------------------------------------------------------------
// Pin map. GPIO numbers of the Seeed XIAO ESP32S3 (Dn labels in the strings). The sketch checks these numbers against
// the Arduino Dn macros at compile time, the PC test checks the layout.
// sign: +1 = the part turns the way the motor shaft turns; -1 = a gear stage reverses it, so the sketch drives the
// channel the other way (dir +1 always means out / in / down for the PART, keys and sequences never change).
// v32 as built (dart-cad): the motor shaft drives each drill sleeve DIRECTLY through its tip hub (no gear stage),
// so the sleeve turns with the motor: DRILLS sign +1. If a tip planetary is ever added (it reverses the sleeve), set -1.
// v35 to v37 (pods hinged at the front): the LEFT pod has the left-hand auger, so the LEFT drill's leads are the swapped
// pair (v37 cut list wires 45 / 46) and, seen from the motor toward the tip, the left auger turns anticlockwise and the
// right one clockwise to screw in. BENCH_TEST step 4 confirms.
// DEPLOY sign stays +1: which way the pods go is set by the wiring (v37 cut list 39 / 40: DRV#1 AOUT1 to the deploy N20's
// red, AOUT2 to its black). Key 1 must turn the deploy stub anticlockwise seen from the left (BENCH_TEST step 3). If it
// turns the other way, swap those two wires; never flip this sign as well.
static constexpr int DRILL_SIGN = +1;
struct PinMap { int gpioA, gpioB; const char* labelA; const char* labelB; int drv; char ch; int sign; };
static constexpr PinMap PINS[NMOT] = {
  {1, 2, "D0", "D1", 1, 'A', +1},          // deploy N20: DRV#1 AIN1 / AIN2
  {3, 4, "D2", "D3", 1, 'B', +1},          // leg N20:    DRV#1 BIN1 / BIN2 (righting leg, the old kick channel)
  {7, 8, "D8", "D9", 2, 'A', DRILL_SIGN},  // drills:     DRV#2 AIN1 / AIN2, BOTH drill motors in parallel on AOUT1 / AOUT2
  {43, 44, "D6", "D7", 2, 'B', +1},        // foot:       none on this dart: DRV#2 B and D6/D7 are not wired, the pins are held low, never driven
};
static constexpr int PIN_SDA_GPIO = 5, PIN_SCL_GPIO = 6;   // D4 / D5: INA219 0x40 + BNO085 0x4A
// D10 (GPIO9): optional video power switch (WIRING.md "Optional: video power switch"). HIGH = camera and VTX on. With
// nothing fitted the pin drives nothing and the video simply stays on. GPIO9 is not a strapping pin and is quiet at boot.
static constexpr int PIN_VIDEO_GPIO = 9;
static const int N_DRIVERS = 2;                        // DRV#3 is no longer on the dart
static const float DRV_CHANNEL_MAX_MA = 1200;          // DRV8833 continuous per channel (2 A peak, internal OCP)

// ---------------------------------------------------------------------------------------------------------------
struct Io {
  void (*setMotor)(int motor, int dir, int duty);   // dir -1/0/+1, duty 0..255
  float (*current_mA)();                            // total motor-rail current (INA219); NAN when the read failed
  float (*rail_V)();                                // motor rail volts; <= 0 when unknown
  void (*log)(const char* line);
  void (*setVideo)(bool on);                        // optional video power switch (may be nullptr)
  void (*saveRest)(uint32_t ms);                    // v5.0: the drill motors' rest that is left, kept over a restart (may be nullptr)
  void (*noteFlight)(bool flying);                  // v5.0: "launch seen", in memory that survives a short restart (may be nullptr)
  void (*saveDrillGood)(float ma);                  // bench key C: what two good drills took (may be nullptr)
};

// Replace the current numbers with bench values (BENCH_TEST.md steps 3 to 6, written in at step 10). Currents are the total read by
// the INA219 on the motor rail at 2S.
struct Tuning {
  uint32_t serialRunMs = 1500, wifiDeadmanMs = 350, wifiMaxRunMs = 500;
  float tripMa = 2000; uint32_t tripHoldMs = 10;        // all four stalled at 8.4 V is about 1700 mA (v34: three channels)
  float stallMa[NMOT] = {150, 150, 600, 450};           // stopped at these: deploy, leg, drill PAIR, (foot: none) (real stall about 180 / 180 / 700)
  float podsDownStallMa = 160;                          // the deploy worm while the pods go down in the anchor (0.9 x its stall): clear of the
                                                        // about 110 mA, up to 150 in soil, that it draws with the tail on the drill tips
  float loadMa[NMOT] = {40, 70, 420, 130};              // normal working current (in soil), used when 3+ run at once
  float freeMa[NMOT] = {30, 30, 70, 45};               // free running current (bench, 8 V)
  float refV = 8.0f;                                    // the currents above are at this rail voltage; they scale with it
  uint32_t kickMaxMs = 15000, deployMaxMs = 150000;    // leg fold limit (KICK_TIMEOUT); deploy: milling, loam about 90 s
  // after the pods: the drills run on until the tail is back down (v4.5, see the top). 107 mm of slide at about 12 mm/s
  // (7.4 V, 60 rpm; 20 mm/s would need 12 V) is 9 s; at most drillAfterMaxMs, long enough for the rover's gentle line pull to arrive (its loose line first).
  // Tail down = tilt under tailDownDeg (or under the tilt at the start of the step, on a slope) for tailHoldMs
  // tailHoldMs (v4.9, was 500): a dart that the rope tips back onto its tail reads flat for about 0.6 s on the way (calculated),
  // and 500 ms took that for "the tail is down"
  uint32_t linkQuietMs = 3000;     // v5.1: a step started over WiFi stops when nothing at all was heard for this long
  uint32_t drillAfterMs = 5000, drillAfterMaxMs = 25000, tailHoldMs = 2000; float tailDownDeg = 5;
  uint32_t drillSpinMs = 250;                           // the pods wait this long after their lead while the drills spin up
  uint32_t drillLeadMs = 6000;                          // release: drills unscrew alone this long first (going in took them 5 s or more)
  uint32_t autoMaxMs = 240000, releaseMaxMs = 180000;   // whole-sequence limits: room for the 150 s milling deploy (v4.1) and,
                                                        // v4.3, up to 6 righting moves of about 10 s before it
  uint32_t surgeIgnoreMs = 250, stallHoldMs = 200;
  uint32_t podsMinMs = 700, kickBackMinMs = 1500;      // shortest real travel before an end-stop stall is believed (release)
  float riseFrac = 0.5f;                                // a worm stall in a sequence must also raise the total current
  float noCurrentFrac = 0.4f; uint32_t noCurrentMs = 500;   // a lone motor under 40 % of its free current: open wire, or a
                                                        // short chopped by the DRV8833 protection (about 9 mA); worms 20+
  float lowRailV = 5.6f; uint32_t lowRailMs = 500;      // 2S at 2.8 V per cell under load
  float armMinV = 7.0f;                                 // v5.0 (was 6.6): no arming with auto on a tired battery, on the ground a "no" costs nothing
  uint32_t armMaxMs = 15UL * 60 * 1000;                 // an arm expires after 15 min without a launch
  uint32_t podLeadMs = 300;                             // pods steps start with the deploy worm alone (open wire, at the stop)
  uint32_t podsWithDrillsMs = 600;                      // release: the drills turn with the lifting pods this long, then the pods go on alone
  uint32_t podsTravelMs = 1550;                         // pods stowed to down stop at full duty and refV (BENCH_TEST step 3)
  // from podsTouchFrac of the travel (18.2 of 49.75 deg) the tips carry the tail: 0.10 to 0.12 N m of the deploy worm's
  // 0.21 N m stall, about 110 mA (under podsDownStallMa, so it is not a stall) and about 45 % of the free speed. One pair reading
  // of the worm over podsLoadedMa (free: about 30) says that they do; in the air they run at full speed to the stop
  float podsTouchFrac = 0.37f, podsLoadSpeed = 0.45f, podsLoadedMa = 80;
  float podsPlayMin = 0.05f, podsPlayMax = 0.4f;        // slipped couplers (v4.6): under 5 % of the travel is timing, over 40 % (20 deg) is no slip
  uint32_t kickSwingMs = 3800;                          // leg 0 to 178 deg at full duty and refV (BENCH_TEST step 5): travel bookkeeping
                                                        // (178 of the old kick's 200.75 deg at the same worm speed: about 3.8 s)
  uint32_t manualMaxMs = 8000;                          // a manual motor (held key or repeats) never runs longer
  uint32_t manualMaxNoInaMs = 2000;                     // ...and without current sensing (no stall detection)
  int inaFailLimit = 3;                                 // consecutive failed current reads = sensor lost
  // battery (2S 18350) at rest: the INA219 bus voltage with no motor running for battRestMs. Low = 3.4 V per cell (about
  // 10 % left: a warning), critical = 3.2 V per cell (a few percent: /auto refused so an anchor is never left without
  // the charge to release it, and the video is switched off to stretch what is left; /release and keys still work)
  // v5.0 (firmware/dart/power/POWER.md, calculated with a guessed discharge curve): /auto is refused under battCritV (was 6.4; at
  // 6.4 V about 27 mAh are left, a hard anchor and letting go takes 43), the video goes off under battVideoV (was 6.4)
  float battLowV = 6.8f, battCritV = 6.6f, battVideoV = 6.8f, battHystV = 0.1f; uint32_t battRestMs = 1000;
  // v5.0 the leg out in front (docs/next_version/drill_bite/LEG_OUT_PROGRAM.md and kedge/round11/LEG_HOLD.md). All CALCULATED,
  // nothing tried. Off: exactly the anchor of 4.9
  bool legFront = KEDGE_LEG_FRONT;
  uint32_t legFrontStallMs = 300,     // the stall line of every leg move (150): the paper said 165, a weak motor never gets there (fuzz)
           legFrontOutMs = 8000, legWaitMs = 500, legSetMaxMs = 2000;
  uint32_t legDrillMs = 90000, legMinLeftMs = 100000;
  // back when the tail has sunk legSinkDeg since the leg stood, or has risen by legRiseDeg and come down legFallDeg again
  float legSinkDeg = 5, legRiseDeg = 1, legFallDeg = 2, legNoGroundDeg = 2, legTipDeg = 18, legMinTravel = 0.6f;
  // the drill motors warm by up to 27 K in 90 s (CALCULATED from the stalled current, a worst case; cooling GUESSED): after a
  // try with more than longDrillMs of drilling, no /auto for restAfterLongMs
  uint32_t longDrillMs = 30000, restAfterLongMs = 600000;
  // orientation while still, from the BNO085 accelerometer. imuUpAxis = the chip axis that points UP when the dart lies
  // belly down: 1 = x, 2 = y, 3 = z, negative = the minus direction (BENCH_TEST step 7 checks it; default: the BNO085
  // board lies flat on its deck, parts up, so chip +z is up). Tilt = angle between that axis and straight up.
  int imuUpAxis = 3; float uprightMaxDeg = 70, invertedMinDeg = 120;
  // orient in /status once the chip axis pointing to the NOSE is known too (imuNoseAxis, same coding; 0 = not known: the
  // tilt-only rule above): |roll| under levelRollDeg upright, up to sideRollDeg leaning, beyond on its side / upside
  // down; nose pitch outside pitchMinDeg..pitchMaxDeg nose_down / nose_up. v34: report only, the righting uses the tilt.
  // v34 CAD: the BNO085 lies flat on deck 1 with its arrow to the nose: set imuNoseAxis from BENCH_TEST step 7.
  int imuNoseAxis = 0; float levelRollDeg = 10, sideRollDeg = 60, pitchMinDeg = -25, pitchMaxDeg = 15;
  // v4.3 righting (dart v34), the policy of the study sim (kedge/sim_righting simCore, v34 check: loam 40/40, sand 20/20)
  // on v34's hardware (one deploy worm drives both pods). Tilt = angle of the belly-down up axis from vertical.
  //   tilt under rightedMaxDeg: belly down, anchor as it lies (sim: 15 deg).
  //   tilt over rightInvDeg (belly up): LEG FLIP: leg out until the tilt falls under legOverDeg (the dart goes over end
  //     to end), then legOverMs more; or until it stalls for legStallMs (its far stop, reached in air once the dart is
  //     over: normal, not a fault; or it cannot lift the dart); or legOutMaxMs. Then the leg back to its fold stop.
  //   otherwise (on a flank, leaning on a pod): POD ROLL: both pods out with the drills off until the tilt is under
  //     rollLevelDeg (the low pod rolls the dart onto its belly) or they stall for rollStallMs, or rollMaxMs. Held there:
  //     if that righted it the anchor goes on from there, else the pods fold before the next move. Every 4th flank move
  //     is a leg flip (sim list: pod roll, pod roll, both pods, leg flip; one worm makes the first three the same).
  //   then still for rightSettleMs (at most rightSettleMaxMs for a fresh reading), read the tilt again: after a move a
  //   tilt under rightAcceptDeg is upright enough (dart-physics v34 shared-worm check: with coupler play the pod hold
  //   sags back to about 16 deg after a roll that stopped at 10; on uneven ground the pods may not get it under 15).
  //   The pods going down with the drills level it further, as the sim's anchor does. So the thresholds never fight:
  //   roll target 10 < start test 15 < accept after a move 20 (the v4.2 "pods to 16 deg" levelling step is gone).
  //   rightTries moves in all, then fault NOT_UPRIGHT. No attitude (BNO085 silent) or /auto?force=1: no righting,
  //   anchored as it lies.
  float rightedMaxDeg = 15, rightAcceptDeg = 20, rightInvDeg = 110, legOverDeg = 60, rollLevelDeg = 10;
  // v4.8 slopes. Belly down on a 15 deg slope reads 15 deg, so with the rules above the pods pushed on, lifted the tail and the dart
  // was called not upright. And across a slope the tilt passes 0 while the dart still leans, so "under 10" could stop the pods too
  // early. The pods' travel says more than the tilt: with the tips on the ground (18 deg) the dart is on its belly or it will not go
  // there. So a pod roll ends only after the pods have run the motor time of rollHalf of their swing with a load, and then when for
  // rollHoldMs the tilt is under rollLevelDeg, or under slopeMaxDeg and gravity has turned by rollTurnDeg in the dart since the roll
  // began (a flank is 53 deg from the belly on any slope; a dart held up by a wall or a stone turns less), or, when the dart began
  // under rightAcceptDeg, not more than rollRiseDeg over that (belly down on a slope from the start; the pods lift the tail 3 to 8 deg
  // there). In the last two cases a settled tilt up to 2 deg over the same limit is upright. No lowest reading is kept, so one wrong
  // reading or a tilt that grows first cannot end a roll. Simulated with sensor noise, spikes and lag:
  // kedge/sim_righting/ground_check/REPORT.md
  float slopeMaxDeg = 30, rollHalf = 0.47f, rollTurnDeg = 35, rollRiseDeg = 8; uint32_t rollHoldMs = 100;
  // The leg slows down a lot while it lifts the dart (0.15 to 0.19 of its 0.21 N m): the study sim run with the motor's own
  // speed and current at each battery voltage needs 7.8 s at 8.0 V, 10.8 s at 7.2 V and 15.8 s at 6.6 V, drawing 143 to
  // 172 mA (at refV). So the time limit is 20 s and the stall line of this one move is 165 (real stall about 180).
  float legOutStallMa = 165, legFullStallMa = 180;
  // legStallMs (v4.8, was 1500): a leg motor 30 % weaker stands almost still at the hardest point of the lift. Simulated at 7.4 V, dart on
  // its back: 0 of 30 with 1.5 and 2 s, 4 of 30 with 2.5 s, 30 of 30 with 3 s or more. Heat by hand: 180 mA x 8 V = 1.44 W, times 3 s
  // = 4.3 J a try, 26 J in 6 tries. If all of it stayed in the copper (taken as 0.5 g, 0.19 J/K): 22 K a try, 135 K in six tries without
  // any pause. The copper sits on the iron of the rotor (taken as 2 g, 0.9 J/K): 24 K in six tries, plus the lifts themselves. The two
  // masses are guesses, nobody opened a motor: after a NOT_UPRIGHT on its back feel the leg motor before the next try
  uint32_t legOverMs = 600, legStallMs = 3000, legOutMaxMs = 20000, rollStallMs = 1000, rollMaxMs = 10000;
  uint32_t rightSettleMs = 600, rightSettleMaxMs = 4000, stillMs = 300; int rightTries = 6;
  // anchoring in soil (dart-physics 7 Nov): the augers sweep sideways through soil, so the deploy worm stalls in soil
  // long before its end stop. A deploy stall before podsDownFrac of podsTravelMs is soil: the deploy pauses millOffMs while
  // the drills keep cutting, then pushes again (milling). Travel is motor time at full speed (loadedMs() says how much of
  // it a part of the swing takes with the tips on the ground). No travel gained for millNoProgressMs ends the step: taken as the stop
  // when the estimate is past podsStuckDownFrac, else warning pods_time_limit (firm soil).
  float podsDownFrac = 0.85f, podsStuckDownFrac = 0.6f, armsSureFrac = 0.78f; uint32_t millOffMs = 200, millNoProgressMs = 5000;
  uint32_t podsPlainMaxMs = 6000;                       // pods step limit while no milling has started (at least 4 x podsTravelMs); deployMaxMs once milling
  // v4.2 deploy guard (dart-physics v32): end the milling deploy when the drill pair, read alone, is over drillGuardFrac
  // of its real stall current (drillPairStallMa, BENCH_TEST step 4, at refV): the sleeves are then never driven deeper
  // than the drills can back them out of after standing (release margin 1.15). Anchor ends ANCHORED, warning depth_limited.
  // (Replaces the v4.1 85 % "drill relax" pause, which this lower line always reached first.)
  float drillPairStallMa = 700, drillGuardFrac = 0.67f;
  // bench drill check (keys c / C), drills in air. One sensor sees both motors: under chkLo of the stored good value one
  // is taken for dead, over chkHi for blocked. From a model, not from real motors. It only says so, it blocks nothing
  float chkLo = 0.70f, chkHi = 1.5f, chkGoodMin = 45, chkGoodMax = 250;
  // v4.9 ground verdict. GUESSES, not measured: two drills turning free take about 70 mA on the bench and are assumed under 250 mA
  // when they only scrape hard ground; in soil about 420 mA is assumed. "Like soil" is from soilInMa up to the depth guard, and
  // it has to add up to soilInMs while the drills turn forward. All currents at refV. Set both from BENCH_TEST with real soil
  float soilInMa = 250; uint32_t soilInMs = 1500;
  // turned more than this between "arms about to go down" and "at rest after drilling": not sure. From the ground check
  // simulation (kedge/sim_righting/ground_check, slack line): chosen on its own runs, so expect a little worse
  float turnMaxDeg = 15;
  // release: drills that stall unscrewing are rocked (in for rockInMs, then out again) up to rockMax times before
  // DRILL_JAM; pods that stall on the way up before 60 % back are milled the same way, PODS_JAM only after
  // millNoProgressMs without progress
  uint32_t rockInMs = 300; int rockMax = 5;
  uint32_t hotMillMs = 60000, hotRestMs = 60000;        // a pods step over 60 s heats the motors: /auto waits 60 s (dart-physics (9))
  // anchor motion while ANCHORED (the tow): tilt change over moveDeg, or |a| off 1 g by moveG, for moveHoldMs
  float moveDeg = 2, moveG = 0.15f; uint32_t moveHoldMs = 200;
};

// codes keep their numbers and names (API); v4.3 never raises FOOT_JAM or NO_GROUND (no foot; the leg's far stop in air
// is normal). KICK_* now mean the righting leg (same channel).
enum Fault { F_NONE = 0, F_OVERCURRENT, F_KICK_TIMEOUT, F_SEQ_TIMEOUT, F_DRILL_JAM, F_FOOT_JAM, F_CURRENT_SENSOR, F_LOW_RAIL,
             F_BROWNOUT, F_WATCHDOG, F_NO_CURRENT, F_KICK_JAM, F_NO_GROUND, F_PODS_JAM, F_NOT_UPRIGHT, F_NFAULT };
static inline const char* faultName(int f) {
  static const char* n[] = {"", "OVERCURRENT", "KICK_TIMEOUT", "SEQ_TIMEOUT", "DRILL_JAM", "FOOT_JAM", "CURRENT_SENSOR",
                            "LOW_RAIL", "BROWNOUT", "WATCHDOG", "NO_CURRENT", "KICK_JAM", "NO_GROUND", "PODS_JAM", "NOT_UPRIGHT"};
  return (f > 0 && f < F_NFAULT) ? n[f] : "";
}

// v4.3: RT_* = righting (part of the anchor sequence, phase ANCHORING); the kick / foot steps are gone
enum Seq { IDLE, RT_LEG_OUT, RT_LEG_BACK, RT_PODS, RT_PODS_BACK, RT_SETTLE, D_DEPLOY, D_AFTER, DONE, ABORTED, R_DRILL, R_PODS, R_KICK, RELEASED,
           D_LEG_OUT, D_LEG_SET, D_LEG_DRILL, D_LEG_BACK, NSEQ };   // v5.0: the leg out in front, only with Tuning::legFront
static inline const char* seqName(int s) {
  static const char* n[] = {"idle", "righting: leg out", "righting: leg folding", "righting: pods out, drills off", "righting: pods back up",
                            "righting: settling", "deploy + drills", "drills finishing", "anchored", "aborted", "release: drills out",
                            "release: drills out + pods up", "release: leg folding", "released",
                            "leg out in front: swinging", "leg out in front: settling", "leg out in front: drilling", "leg out in front: leg back"};
  return (s >= 0 && s < NSEQ) ? n[s] : "?";
}
enum Phase { P_IDLE, P_ARMED, P_FLIGHT, P_LANDED, P_ANCHORING, P_ANCHORED, P_RELEASING, P_FAULT };
enum Batt { B_UNKNOWN, B_NONE, B_OK, B_LOW, B_CRIT };
static inline const char* battName(int b) { static const char* n[] = {"unknown", "none", "ok", "low", "critical"}; return (b >= 0 && b <= B_CRIT) ? n[b] : "?"; }
// v4.9: what the dart can say about the ground after an anchor (/status "ground")
enum Ground { G_NONE = 0, G_IN, G_NOT_SURE, G_NOT_IN };
static inline const char* groundName(int g) { static const char* n[] = {"null", "\"in\"", "\"not_sure\"", "\"not_in\""}; return (g >= 0 && g <= G_NOT_IN) ? n[g] : "null"; }
enum Orient { O_UNKNOWN, O_UPRIGHT, O_SIDE, O_INVERTED, O_LEANING, O_NOSE_DOWN, O_NOSE_UP, O_NORIENT };
static inline const char* orientName(int o) { static const char* n[] = {"unknown", "upright", "side", "inverted", "leaning", "nose_down", "nose_up"}; return (o >= 0 && o < O_NORIENT) ? n[o] : "?"; }
static inline const char* phaseName(int p) {
  static const char* n[] = {"IDLE", "ARMED", "FLIGHT", "LANDED", "ANCHORING", "ANCHORED", "RELEASING", "FAULT"};
  return (p >= 0 && p <= P_FAULT) ? n[p] : "?";
}

// ---------------------------------------------------------------------------------------------------------------
// Launch and landing detector on |a| in g (BNO085 accelerometer, gravity included, saturates near 8 g).
//   launch:  |a| > launchG continuously for launchHoldMs (contract C2: 4 g for 20 ms)
//   landing: after free fall (|a| < freeFallG for freeFallMs in total) or pushOverMs after launch with |a| < launchG,
//            and minFlightMs, an impact over impactG, then still (|a| inside stillLo..stillHi) for stillMs. C2 said 6 g;
//            3.5 g is used because the sensor clips and filters short impacts (API.md). Landing time = the LAST impact.
//            minFlightMs 250 is well under the shortest flight of the launcher (about 0.9 s, D52 base at full draw).
//   fallbacks: no impact seen but still for softStillMs after the flight ("still"); nothing for flightTimeoutMs after
//            launch ("timeout": also covers a silent IMU, checked from tick()).
struct Flight {
  enum St { WAIT = 0, FLYING, IMPACTED, LANDED };
  enum Ev { NONE = 0, LAUNCH, LAND };
  float launchG = 4, impactG = 3.5f, freeFallG = 0.6f, stillLo = 0.85f, stillHi = 1.15f;
  uint32_t launchHoldMs = 20, sampleSlackMs = 5, freeFallMs = 60, pushOverMs = 200, minFlightMs = 250, stillMs = 1000, softStillMs = 2000, flightTimeoutMs = 15000;
  int st = WAIT; bool above = false, quiet = false, stillOn = false, launched = false;
  uint32_t tAbove = 0, tLaunch = 0, tImpact = 0, tStill = 0, tLand = 0, ffMs = 0, tPrev = 0;
  // a dropped dart is in free fall before it hits: a push within dropWindowMs after free fall (|a| < dropG for at least
  // dropFallMs) is not a launch. Rail vibration, tilts and the cocking jerk never read that low, so they do not matter.
  float dropG = 0.5f; uint32_t dropFallMs = 40, dropWindowMs = 400, ffStart = 0, lastFall = 0; bool inFall = false, hadFall = false, pushBad = false;
  void armedAt(uint32_t) { inFall = hadFall = pushBad = false; }
  const char* how = "";                       // impact | still | timeout | stop
  void reset() { st = WAIT; above = quiet = stillOn = launched = false; tAbove = tLaunch = tImpact = tStill = tLand = ffMs = tPrev = 0; how = ""; }
  bool fallback() const { return st == LANDED && (strcmp(how, "still") == 0 || strcmp(how, "timeout") == 0); }
  bool flying() const { return st == FLYING || st == IMPACTED; }
  int land(uint32_t t, const char* why) { st = LANDED; tLand = t; how = why; return LAND; }
  int update(float a, uint32_t now) {
    if (!(a == a)) return NONE;               // NaN sample
    switch (st) {
      case WAIT:
        if (a > launchG) {
          if (!above) {
            above = true; tAbove = now;
            if (inFall && (int32_t)(now - ffStart) >= (int32_t)dropFallMs) { hadFall = true; lastFall = now; }
            inFall = false;
            pushBad = hadFall && (int32_t)(now - lastFall) < (int32_t)dropWindowMs;   // a drop hitting the ground, not a shot
          }
          if (pushBad) break;
          // samples above 4 g spanning hold - one sample period = the push lasted about 20 ms
          if (now - tAbove + sampleSlackMs >= launchHoldMs) { st = FLYING; launched = true; tLaunch = tAbove; quiet = false; stillOn = false; ffMs = 0; tPrev = now; return LAUNCH; }
        } else {
          above = false; pushBad = false;
          if (a < dropG) { if (!inFall) { inFall = true; ffStart = now; } }
          else if (inFall) { if ((int32_t)(now - ffStart) >= (int32_t)dropFallMs) { hadFall = true; lastFall = now; } inFall = false; }
        }
        break;
      case FLYING:
        if ((int32_t)(now - tLaunch) >= (int32_t)flightTimeoutMs) return land(now, "timeout");
        // a real flight has free fall (|a| well under 1 g, drag and tether only); a bump on the bench does not
        // a tumbling dart may never read under 0.6 g (spin), so 200 ms after launch with the push over also counts
        if (!quiet) {
          uint32_t dt = now - tPrev; tPrev = now;
          if (a < freeFallG) { ffMs += dt > 20 ? 20 : dt; if (ffMs >= freeFallMs) quiet = true; }
          if ((int32_t)(now - tLaunch) >= (int32_t)pushOverMs && a < launchG) quiet = true;
          if (!quiet) break;
        }
        if ((int32_t)(now - tLaunch) < (int32_t)minFlightMs) break;
        if (a > impactG) { st = IMPACTED; tImpact = now; stillOn = false; break; }
        if (a > stillLo && a < stillHi) { if (!stillOn) { stillOn = true; tStill = now; } if (now - tStill >= softStillMs) return land(tStill, "still"); }
        else stillOn = false;
        break;
      case IMPACTED:
        if ((int32_t)(now - tLaunch) >= (int32_t)flightTimeoutMs) return land(tImpact, "timeout");
        if (a > impactG) { tImpact = now; stillOn = false; break; }
        if (a > stillLo && a < stillHi) { if (!stillOn) { stillOn = true; tStill = now; } if (now - tStill >= stillMs) return land(tImpact, "impact"); }
        else stillOn = false;
        break;
      default: break;
    }
    return NONE;
  }
  int poll(uint32_t now) {                    // called every tick: the timeout must fire even with no IMU samples
    if (flying() && (int32_t)(now - tLaunch) >= (int32_t)flightTimeoutMs) return land(st == IMPACTED ? tImpact : now, "timeout");
    return NONE;
  }
};

// ---------------------------------------------------------------------------------------------------------------
// Flight log: 50 Hz ring of (t, quaternion, acceleration). 12 s = 600 samples x 20 bytes = 12 kB.
struct Sample { uint32_t t; int16_t q[4]; int16_t a[3]; int16_t pad; };   // q in 1/16384, a in 0.01 m/s^2
template <int N>
struct FlightLog {
  Sample buf[N]; int head = 0, count = 0;
  bool frozen = false, freezePending = false; uint32_t freezeAt = 0, winStart = 0; bool haveWin = false;
  uint32_t nextT = 0; bool started = false;
  static int16_t q14(float v) { float x = v * 16384.f; if (x > 32767) x = 32767; if (x < -32767) x = -32767; return (int16_t)lrintf(x); }
  static int16_t a100(float v) { float x = v * 100.f; if (x > 32767) x = 32767; if (x < -32767) x = -32767; return (int16_t)lrintf(x); }
  void clear() { head = count = 0; frozen = freezePending = haveWin = started = false; freezeAt = winStart = nextT = 0; }
  void unfreeze() { frozen = freezePending = haveWin = false; }
  // offer a sample; stored when the 20 ms slot is due (keeps a 50 Hz grid, resyncs after a gap)
  bool offer(uint32_t now, const float q[4], const float a[3]) {
    if (frozen) return false;
    if (started && (int32_t)(now - nextT) < 0) return false;
    if (!started || now - nextT > 40) nextT = now;
    started = true; nextT += 20;
    Sample& s = buf[head];
    s.t = now; for (int i = 0; i < 4; i++) s.q[i] = q14(q[i]); for (int i = 0; i < 3; i++) s.a[i] = a100(a[i]); s.pad = 0;
    head = (head + 1) % N; if (count < N) count++;
    return true;
  }
  void window(uint32_t start) { winStart = start; haveWin = true; }
  void scheduleFreeze(uint32_t at) { freezePending = true; freezeAt = at; }
  void poll(uint32_t now) { if (freezePending && (int32_t)(now - freezeAt) >= 0) { frozen = true; freezePending = false; } }
  const Sample& at(int i) const { return buf[(head - count + i + N) % N]; }   // 0 = oldest
};
static const int LOG_N = 600;
typedef FlightLog<LOG_N> Log;

// Streams /flightlog JSON in chunks (no big String on the heap). Works on a snapshot copy of the log.
struct LogJson {
  const Log* L; int stage = 0, i = 0; const char* phase = ""; bool launched = false, landedF = false; uint32_t tLaunch = 0, tLand = 0;
  const char* how = ""; uint32_t lo = 0; bool first = true;
  void begin(const Log* log, const char* ph, bool hasLaunch, uint32_t tl, bool hasLand, uint32_t td, const char* howLanded) {
    L = log; stage = 0; i = 0; phase = ph; launched = hasLaunch; tLaunch = tl; landedF = hasLand; tLand = td; how = howLanded; first = true;
    lo = (L->haveWin && launched) ? L->winStart : 0;
  }
  bool keep(const Sample& s) const { return !(L->haveWin && launched) || (int32_t)(s.t - lo) >= 0; }
  int countKept() const { int n = 0; for (int k = 0; k < L->count; k++) if (keep(L->at(k))) n++; return n; }
  // fills buf (cap >= 256) and returns the byte count; 0 = finished
  int chunk(char* buf, int cap) {
    int n = 0;
    if (stage == 0) {
      char tl[16] = "null", td[16] = "null";
      if (launched) snprintf(tl, sizeof tl, "%lu", (unsigned long)tLaunch);
      if (landedF) snprintf(td, sizeof td, "%lu", (unsigned long)tLand);
      n = snprintf(buf, cap, "{\"hz\":50,\"frozen\":%s,\"phase\":\"%s\",\"t_launch_ms\":%s,\"t_land_ms\":%s,\"landing\":%s%s%s,"
                   "\"n\":%d,\"fields\":[\"t_ms\",\"qw\",\"qx\",\"qy\",\"qz\",\"ax\",\"ay\",\"az\"],\"samples\":[",
                   L->frozen ? "true" : "false", phase, tl, td, landedF ? "\"" : "", landedF ? how : "null", landedF ? "\"" : "", countKept());
      stage = 1; return n;
    }
    if (stage == 1) {
      while (i < L->count && cap - n > 100) {
        const Sample& s = L->at(i++);
        if (!keep(s)) continue;
        n += snprintf(buf + n, cap - n, "%s[%lu,%.4f,%.4f,%.4f,%.4f,%.2f,%.2f,%.2f]", first ? "" : ",", (unsigned long)s.t,
                      s.q[0] / 16384.f, s.q[1] / 16384.f, s.q[2] / 16384.f, s.q[3] / 16384.f, s.a[0] / 100.f, s.a[1] / 100.f, s.a[2] / 100.f);
        first = false;
      }
      if (i >= L->count) stage = 2;
      if (n) return n;
    }
    if (stage == 2) { stage = 3; return snprintf(buf, cap, "]}"); }
    return 0;
  }
};

// ---------------------------------------------------------------------------------------------------------------
struct Kedge {
  Io io; Tuning tu;
  int dir[NMOT] = {0, 0, 0, 0};
  uint32_t until[NMOT] = {0, 0, 0, 0};
  int spd = 255;
  int seq = IDLE; uint32_t seqT0 = 0, condT = 0, motT0[NMOT] = {0, 0, 0, 0}, seqStart = 0;
  float lastMa = 0, peakMa = 0, fMa = 0; char lastEvent[64] = "boot";   // fMa: filtered current for stall decisions
  int fault = F_NONE;
  bool armed = false, autoOnLanding = true, landed = false, landedFresh = false; uint32_t armT = 0;
  bool podLead = false; float kickPos = 0; uint32_t tickDt = 0; uint32_t lastTickT = 0; bool tickSeen = false;   // kickPos: leg travel estimate, ms at full duty from folded
  float kickRaw = 0;                                    // leg travel like kickPos but not clamped to kickSwingMs
  bool relArmsSure = false;                             // v5.2: the arms were on their stops when this release began
  bool kickHome = true;                                 // v5.2: the leg was FELT at its fold stop (or power-on) and not driven out since
  bool capHit[NMOT] = {false, false, false, false};     // the current stall lock came from the hold cap (refusal text)
  bool leadLowOn = false; uint32_t leadLowT = 0;        // pods lead: deploy drawing nothing
  bool kickKnown = true;                                // kickPos is trusted (power-on with the legs folded, or after a fold to the stop)
  bool kickOverPair = false;                            // last pair reading said the leg (as the paused worm) is at stall
  bool deployOverPair = false;                          // same for the pods worm
  float deployPos = 0, deployOutOk = 0; bool deployKnown = true;         // pods travel estimate, ms at full duty from stowed (like kickPos)
  float deployBackStart = 0, deployBackDone = 0, deployBackOk = 0, kickBackOk = 0;   // release: travel back, last counted while not at stall
  bool freshHold[NMOT] = {false, false, false, false};  // presses were refused (busy, flight, fault): the next accepted one starts a new hold
  float kickBackStart = 0, kickBackDone = 0;            // leg fold: estimated travel out at the start, real travel counted back
  bool drillsStalled = false;                           // drills stopped for a stall are not re-driven in the next step
  int ground = G_NONE; const char* groundWhy = "";      // v4.9, see judge(); G_NONE outside ANCHORED
  uint32_t soilLoadMs = 0, soilReadT = 0; float soilPeak = 0;   // v4.9: time under a load like soil, the highest drill-only current
  float gDep[3] = {0, 0, 1}; bool gDepOk = false;       // v4.9: gravity just before the arms go down
  // v5.0 leg out in front
  float gL1[3] = {0, 0, 1}, gL2[3] = {0, 0, 1}, legTilt2 = 0, legPeak = 0; bool legMoved = false, legResume = false, legSunkOn = false, legTry = false;
  uint32_t legSunkT = 0, legDrillUsed = 0, restLeftMs = 0, restT = 0, restSaved = 0; bool restSeen = false; char restMsg[64] = "";
  bool restartedInFlight = false;                      // v5.0: the dart restarted while it flew. Only TOLD, nothing moves by itself
  bool armsHand = false;                                // v4.9: the arms were pushed out by hand since their last fold: the count is not trusted
  uint32_t warn = 0;                                    // warnings of the last sequence (bits, see warnNames)
  bool inaOk = true, imuOk = true; int inaFails = 0;
  uint32_t tripT = 0, lowT = 0, manT = 0; bool tripOn = false, lowOn = false, manOn = false;
  int stallLock[NMOT] = {0, 0, 0, 0}; uint32_t lastCmd[NMOT] = {0, 0, 0, 0};   // a held key that stalled stays off until released
  uint32_t heldStart[NMOT] = {0, 0, 0, 0};             // when the current manual hold began
  int lastKeyDir[NMOT] = {0, 0, 0, 0}; bool bothLock[NMOT] = {false, false, false, false};
  uint32_t pressT[NMOT][2] = {}; bool pressSeen[NMOT][2] = {};   // last press of each direction ([0] = -1, [1] = +1), refused or not                 // direction of the last accepted key per motor (hold continuity)
  // pair check state (two motors share the INA219, see pairCheck)
  uint32_t pulseT = 0; bool paused = false, readDone = false; int pz = -1, hitsMain = 0, hitsOther = 0, hitsNoRise = 0, hitsRise = 0, nReads = 0, underRun = 0, pairKey = -1; bool riseSeen = false; float riseBase = 0;
  float bothMa = -1, soloMa = -1, bothMin = -1, diffMin = -1, bothRing[4] = {-1, -1, -1, -1}, railV = -1; bool needRise = false;
  uint32_t lastRunMs[NMOT] = {0, 0, 0, 0};
  Flight flight; Log log;
  float accG = 1.0f, peakG = 0;                        // peakG: highest |a| since the last arm
  uint32_t lowT2 = 0; bool lowOn2 = false;
  bool video = true;                                   // video power (camera + VTX), see PIN_VIDEO_GPIO
  float battV = -1; bool videoLow = false; int batt = B_UNKNOWN; uint32_t lastRunT = 0; bool runSeen = false;   // battery at rest
  float upF = 1; int upN = 0; uint32_t upT = 0;        // orientation: filtered cosine of the tilt, still samples, last one
  uint32_t shakeT = 0; bool shakeSeen = false;         // the last sample that was not still: the tilt is older than that
  bool upSeen = false;                                 // the attitude was known at least once since power-on: the sensor is there
  float gF[3] = {0, 0, 1};                             // filtered gravity direction (unit vector, chip axes) while still
  // v4.1 anchoring and release state
  bool millPause = false, milled = false, rocking = false; uint32_t millUntil = 0, progT = 0, lastReadT = 0; float progPos = 0, deployEst = 0;
  bool podsLoaded = false;                              // v4.5: the pods were seen to carry the tail (tips on the ground) in this step
  float podsPlay = 0; bool podsExact = false;                            // v4.6: slipped couplers, see podsFolded(); the pods were counted from the down stop
  bool tailOn = false; uint32_t tailT = 0; float deployTilt0 = 0;       // v4.5: tail down again (D_AFTER), tilt when the pods started
  int rocks = 0; float soilMa = -1; int guardHits = 0; bool guardOn = false; uint32_t guardT = 0; uint32_t millEndT = 0, millDurMs = 0;
  // v4.3 righting: moves made (all, belly up, on a flank), pods left out by a pod roll, /auto?force=1, when the dart went over
  int rightN = 0, rightInv = 0, rightSide = 0; bool rollOut = false, forceAnchor = false; uint32_t overT = 0;
  float rollT0 = 0, gRoll[3] = {0, 0, 0}, rollRun = 0, rollUp = 0; bool rollOn = false; uint32_t rollT = 0;   // v4.8 pod roll: tilt and gravity when it began, pods' motor time, tilt that counts as upright after it
  float g0[3] = {0, 0, 0}; bool g0ok = false, moving = false, moveOn = false; uint32_t moveT = 0;   // anchor motion (ANCHORED)

  // ---- orientation (BNO085 accelerometer while still)
  float tiltDeg() const { float c = upF > 1 ? 1 : upF < -1 ? -1 : upF; return acosf(c) * 57.29578f; }
  static float axisVal(const float v[3], int ax) { int i = ax < 0 ? -ax : ax; return (i >= 1 && i <= 3) ? v[i - 1] * (ax < 0 ? -1.f : 1.f) : 0.f; }
  bool noseKnown() const { int u = tu.imuUpAxis < 0 ? -tu.imuUpAxis : tu.imuUpAxis, n = tu.imuNoseAxis < 0 ? -tu.imuNoseAxis : tu.imuNoseAxis; return n >= 1 && n <= 3 && u >= 1 && u <= 3 && n != u; }
  // body roll and pitch in degrees from the filtered gravity (needs imuNoseAxis); left = up x nose
  void rollPitch(float& roll, float& pitch) const {
    int u = tu.imuUpAxis < 0 ? -tu.imuUpAxis : tu.imuUpAxis, n = tu.imuNoseAxis < 0 ? -tu.imuNoseAxis : tu.imuNoseAxis, k = 6 - u - n;
    float su = tu.imuUpAxis < 0 ? -1.f : 1.f, sn = tu.imuNoseAxis < 0 ? -1.f : 1.f;
    float eps = ((u % 3) + 1 == n) ? 1.f : -1.f;        // e_u x e_n = +e_k for cyclic (u, n, k), else -e_k
    float gU = su * gF[u - 1], gN = sn * gF[n - 1], gL = su * sn * eps * gF[k - 1];
    pitch = asinf(gN > 1 ? 1 : gN < -1 ? -1 : gN) * 57.29578f;
    roll = atan2f(gL, gU) * 57.29578f;
  }
  int orient(uint32_t now) const {
    if (!imuOk || upN < 20 || (int32_t)(now - upT) > 2000) return O_UNKNOWN;
    if (!noseKnown()) { float t = tiltDeg(); return t < tu.uprightMaxDeg ? O_UPRIGHT : t > tu.invertedMinDeg ? O_INVERTED : O_SIDE; }
    float roll, pitch; rollPitch(roll, pitch); float ar = fabsf(roll);
    if (pitch < -60.f) return O_NOSE_DOWN;              // steep: roll means little
    if (pitch > 60.f) return O_NOSE_UP;
    if (ar > tu.invertedMinDeg) return O_INVERTED;
    if (ar > tu.sideRollDeg) return O_SIDE;
    if (pitch < tu.pitchMinDeg) return O_NOSE_DOWN;
    if (pitch > tu.pitchMaxDeg) return O_NOSE_UP;
    return ar > tu.levelRollDeg ? O_LEANING : O_UPRIGHT;
  }
  // the tilt can be used (fresh still readings from a live BNO085): the righting needs it
  bool tiltKnown(uint32_t now) const { return imuOk && upN >= 20 && (int32_t)(now - upT) <= 2000 && tu.imuUpAxis != 0; }
  void orientSample(const float a[3], uint32_t now) {
    float n = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) / 9.80665f;
    if (seq == DONE) motionCheck(n, now); else { moving = moveOn = false; g0ok = false; }
    int ax = tu.imuUpAxis < 0 ? -tu.imuUpAxis : tu.imuUpAxis;
    if (!(n > 0.85f && n < 1.15f)) { shakeT = now; shakeSeen = true; }
    if (!(n > 0.85f && n < 1.15f) || ax < 1 || ax > 3) return;   // only while still (|a| near 1 g)
    float c = axisVal(a, tu.imuUpAxis) / (n * 9.80665f), u[3] = {a[0] / (n * 9.80665f), a[1] / (n * 9.80665f), a[2] / (n * 9.80665f)};
    if (upN == 0 || (int32_t)(now - upT) > 2000) { upF = c; upN = 0; for (int i = 0; i < 3; i++) gF[i] = u[i]; }
    else { upF += 0.05f * (c - upF); for (int i = 0; i < 3; i++) gF[i] += 0.05f * (u[i] - gF[i]); }   // about 0.1 s at 200 Hz
    if (upN < 1000) upN++;
    if (upN >= 20) upSeen = true;
    upT = now;
  }
  // anchored: the dart tilting or shaking means the anchor is moving under the tow (dart-physics: 2 deg or 0.15 g, 200 ms)
  void motionCheck(float nG, uint32_t now) {
    if (!imuOk) { moving = moveOn = false; return; }
    if (!g0ok) { if (upN >= 20 && (int32_t)(now - upT) < 500) { for (int i = 0; i < 3; i++) g0[i] = gF[i]; g0ok = true; } return; }
    float d = g0[0] * gF[0] + g0[1] * gF[1] + g0[2] * gF[2], ng = sqrtf(gF[0] * gF[0] + gF[1] * gF[1] + gF[2] * gF[2]);
    float ang = acosf(ng > 0 ? (d / ng > 1 ? 1 : d / ng < -1 ? -1 : d / ng) : 1) * 57.29578f;
    bool m = ang > tu.moveDeg || fabsf(nG - 1.f) > tu.moveG;
    bool was = moving;
    moving = heldT(m, moveOn, moveT, tu.moveHoldMs, now);
    if (moving && !was) { char b[64]; snprintf(b, sizeof b, "anchor moving (tilt %.1f deg, %.2f g)", ang, nG); ev(b); }
    if (moving && ground == G_IN) { ground = G_NOT_SURE; groundWhy = "it moved when it was pulled"; }
  }
  // ---- video power
  const char* setVideo(bool on, const char* why) {
    if (on != video || !why) { video = on; if (io.setVideo) io.setVideo(on); }
    if (why) { char b[64]; snprintf(b, sizeof b, "video %s (%s)", on ? "on" : "off", why); ev(b); }
    return nullptr;
  }
  // ---- battery at rest (called every tick with the rail reading)
  void battUpdate(float v, uint32_t now) {
    if (running()) { lastRunT = now; runSeen = true; return; }
    if (!(v == v) || v < 0.f) return;                  // no reading: keep the last state
    int b = batt;
    if (v < 3.f) { battV = v; b = B_NONE; }            // power loop plug out (USB only)
    else {
      if (runSeen && now - lastRunT < tu.battRestMs) return;   // the cells recover for a moment after a motor stops
      battV = battV < 3.f ? v : battV + 0.02f * (v - battV);   // about 0.25 s at 200 Hz
      bool wasCrit = batt == B_CRIT, wasLow = batt == B_LOW || wasCrit;
      if (battV < tu.battCritV || (wasCrit && battV < tu.battCritV + tu.battHystV)) b = B_CRIT;
      else if (battV < tu.battLowV || (wasLow && battV < tu.battLowV + tu.battHystV)) b = B_LOW;
      else b = B_OK;
    }
    if (b != B_NONE) {                                 // video off by itself, once each time the battery sinks under the line
      if (battV >= tu.battVideoV + tu.battHystV) videoLow = false;
      else if (battV < tu.battVideoV && !videoLow) { videoLow = true; if (video) setVideo(false, "battery low"); }
    }
    if (b == batt) return;
    batt = b; char m[64];
    if (b == B_CRIT) { snprintf(m, sizeof m, "battery critical (%.2f V at rest): charge it", battV); ev(m); }
    else if (b == B_LOW) { snprintf(m, sizeof m, "battery low (%.2f V at rest)", battV); ev(m); }
    else if (b == B_OK) { snprintf(m, sizeof m, "battery ok (%.2f V at rest)", battV); ev(m); }
    else ev("no battery (under 3 V: motor power off or plug out?)");
  }

  bool seqRunning() const { return anchoring() || releasing(); }
  bool anchoring() const { return (seq >= RT_LEG_OUT && seq <= D_AFTER) || (seq >= D_LEG_OUT && seq <= D_LEG_BACK); }
  bool releasing() const { return seq >= R_DRILL && seq <= R_KICK; }
  int phase() const {
    if (fault) return P_FAULT;
    if (releasing()) return P_RELEASING;
    if (anchoring()) return P_ANCHORING;
    if (flight.flying()) return P_FLIGHT;
    if (seq == DONE) return P_ANCHORED;
    if (landed && landedFresh && (seq == IDLE || seq == ABORTED) && !running()) return P_LANDED;   // not after a release or a hand move
    if (armed) return P_ARMED;
    return P_IDLE;
  }

  // bits keep their positions (API); foot_stalled, kick_plant_time_limit and kick_already_down are never raised (no foot)
  enum { W_FOOT_STALL = 1, W_DRILL_STALL = 2, W_PLANT_LIMIT = 4, W_PODS_LIMIT = 8, W_KICK_ALREADY = 16, W_DEPTH_LIMIT = 32, W_TAIL_UP = 64, W_DRILLS_FREE = 128, W_LEG_NO_SINK = 256, W_LEG_BLOCKED = 512, W_LEG_JAM = 1024, W_NBITS = 11 };
  static const char* warnName(int b) { static const char* n[] = {"foot_stalled", "drills_stalled", "kick_plant_time_limit", "pods_time_limit", "kick_already_down", "depth_limited", "tail_up", "drills_free", "leg_no_sink", "leg_blocked", "leg_jam"}; return n[b]; }
  float guardMa() const { return tu.drillGuardFrac * tu.drillPairStallMa * vScale(); }   // sequences run at full duty
  // share of the free speed left while the arms carry the tail: the load is fixed, the stall torque falls with the rail voltage
  float loadSpeed() const { float v = 1 - (1 - tu.podsLoadSpeed) / vScale(); return v < 0.15f ? 0.15f : v; }
  // motor time (ms at full speed) after which the pods have surely covered `frac` of their swing: longer when they carry the tail
  float loadedMs(float frac, bool loaded) const {
    float touch = tu.podsTouchFrac, f = !loaded || frac <= touch ? frac : touch + (frac - touch) / loadSpeed();
    return f * tu.podsTravelMs;
  }
  // Are the arms (the pods) on their printed down stops? 1 = yes: this anchor ended on a stall and the count, up to the last
  // reading that was no stall, had the end in reach (armsSureFrac). 0 = no: folded, on the way, or stopped before the end.
  // -1 = not known: after any restart, after the arms were moved by hand, or when the count cannot tell. Only 1 lets the base pull
  // hard: short of the stops the pull is held by the small gear of the arm motor alone.
  int8_t armsOnStops = -1;
  // power-on: the arms are taken for folded, but nobody measured it (a battery plug pulled while anchored looks the same).
  // Until a fold or a counted swing proves it, a release does not take its first stall for the folded stop.
  bool podsAssumed = false;
  // the same for the leg (the plug's contact can open while the leg turns the dart over): then a release drives it to its stop
  bool legAssumed = false;
  // limit of the pods step while no soil stall was seen: podsPlainMaxMs, or longer when a low battery makes the arms slow under the
  // tail's weight (6.6 V: 7.6 s). 400 of each 550 ms are driving time
  uint32_t plainMs() const {
    float m = 1150 + 1.1f * loadedMs(1, true) / vScale() / 0.727f, a = tu.podsPlainMaxMs, b = 4.f * tu.podsTravelMs; if (m > 1.5f * a) m = 1.5f * a;
    return (uint32_t)(m > a ? (m > b ? m : b) : a > b ? a : b);
  }
  // the anchor step is over: deployPos goes back from motor time to where the pods are (at least: the release tells a jam by it)
  void settlePods() {
    float touch = tu.podsTouchFrac * tu.podsTravelMs;
    if (podsLoaded && deployPos > touch) deployPos = touch + (deployPos - touch) * loadSpeed();
    if (deployPos > tu.podsTravelMs) deployPos = tu.podsTravelMs;
    podsLoaded = false;
  }
  // how far the dart has turned against gravity since an earlier reading (both in the chip's axes)
  float turnedDeg(const float g[3]) const {
    float d = 0, a = 0, b = 0; for (int i = 0; i < 3; i++) { d += g[i] * gF[i]; a += g[i] * g[i]; b += gF[i] * gF[i]; }
    float n = sqrtf(a * b), c = n > 0 ? d / n : 1; return acosf(c > 1 ? 1 : c < -1 ? -1 : c) * 57.29578f;
  }
  bool tailDown(uint32_t now) const { return tiltKnown(now) && tiltDeg() <= (deployTilt0 + 1 > tu.tailDownDeg ? deployTilt0 + 1 : tu.tailDownDeg); }
  int duty() const { return seqRunning() ? 255 : spd; }   // sequences always run at full duty (stall currents are for 255)
  static float fin(float v) { return v == v && v < 1e9f && v > -1e9f ? v : 0.f; }
  void ev(const char* s) { strncpy(lastEvent, s, sizeof(lastEvent) - 1); lastEvent[sizeof(lastEvent) - 1] = 0; if (io.log) io.log(s); }
  void setFault(int f, const char* msg, uint32_t now) {
    armed = false; if (seq == D_DEPLOY) { millDurMs = now - seqT0; millEndT = now; }   // heat bookkeeping (hotMillMs)                                    // a fault must never be cleared by the automatic landing /auto
    if (!seqRunning()) for (int m = 0; m < NMOT; m++) if (dir[m]) { stallLock[m] = dir[m]; capHit[m] = false; }   // a held key stays off until released
    stopAll(now); if (seqRunning()) seq = ABORTED; fault = f; ev(msg); }

  // threshold for motor m: bench stall current scaled by rail voltage, and by PWM duty for manual runs
  float vScale() const { if (!(railV > 3.f)) return 1.f; float k = railV / tu.refV; return k < 0.6f ? 0.6f : k > 1.15f ? 1.15f : k; }
  float lim(float ma) const { float d = duty() / 255.f; return ma * vScale() * d * d; }   // slow decay: stall supply current ~ duty^2
  // stall threshold for motor m: never below 1.5 x its free current (free supply current goes ~ duty, so at low speed
  // the duty^2 stall line would cut into normal running)
  float stallLim(int m) const { float d = duty() / 255.f, a = lim(m == DEPLOY && seq == D_DEPLOY ? tu.podsDownStallMa : m == KICK && seq == RT_LEG_OUT ? tu.legOutStallMa : tu.stallMa[m]), b = 1.5f * tu.freeMa[m] * vScale() * d; return a > b ? a : b; }

  // Pair check: two motors share the INA219. Every 550 ms the self-locking worm ("main") stops for 150 ms and holds
  // its position while the other motor keeps turning and is read alone at 110 ms; the main motor's own current is
  // (both, read just before the pause) - (other alone). Pausing the worm, not the auger, keeps an auger in soil
  // turning, so a stopped screw never fakes a stall. Returns bit 1 = main stalled, bit 2 = other stalled
  // (2 readings in a row each).
  int pairCheck(int main, int other, float mainLim, float otherLim, uint32_t now) {
    uint32_t ph = now - pulseT;
    if (!paused) {
      if (ph >= 380 && ph < 400) bothMa = fMa;
      if (ph >= 400) { paused = true; pz = main; readDone = false; pulseT = now; io.setMotor(main, 0, 0); }
      return 0;
    }
    int r = 0;
    if (!readDone && ph >= 110) {
      readDone = true; soloMa = fMa; lastReadT = now;
      if (bothMa >= 0) {
        // sequences: the total must also have risen over the phase's lowest reading (guards against the auger's
        // current changing while the worm pauses, which biases both - alone). The rise asked for is a share of the
        // way from the worm's own lowest reading in this step (at least its free current) to the line, at least 25 mA,
        // so a worm already working hard on the ground still shows its stall
        float base = lim(tu.freeMa[main]); if (diffMin > base) base = diffMin;
        float need = tu.riseFrac * (mainLim - base); if (need < 25.f) need = 25.f;
        bool rose = !needRise || (bothMin >= 0 && bothMa - bothMin * vScale() > need)   // bothMin is kept at refV: a rail sag does not hide a rise
                    || soloMa < tu.noCurrentFrac * lim(tu.freeMa[other]);   // other draws nothing (open wire): nothing to fake with
        // once a reading showed the rise and the line together, later readings over the line count without the rise
        // (the ring of 4 forgets the level before the stall), until two readings in a row are under the line
        bool over = bothMa - soloMa > mainLim;
        if (!over) { if (++underRun >= 2) riseSeen = false; } else underRun = 0;
        bool hitR = over && (rose || (riseSeen && bothMa - riseBase * vScale() > need));   // still risen over the level before the rise
        if (over && rose && !riseSeen) { riseSeen = true; riseBase = bothMin; }
        hitsMain = hitR ? hitsMain + 1 : 0;
        hitsRise = ((hitsRise << 1) | (hitR ? 1 : 0)) & 0xF;   // one noisy miss does not reset it
        if (__builtin_popcount(hitsRise) >= 3 || __builtin_popcount(hitsRise & 7) >= 2) hitsMain = 2;   // 3 of 4, or 2 of the last 3 (noisy stall just over the line)
        if (main == KICK) kickOverPair = bothMa - soloMa > mainLim;
        if (main == DEPLOY) deployOverPair = bothMa - soloMa > mainLim;
        if (main == KICK && !kickOverPair) kickBackOk = kickBackDone;       // release: travel counted up to a reading under the line
        if (main == DEPLOY && !deployOverPair) { deployBackOk = deployBackDone; deployOutOk = deployPos; }
        // anchor: a reading over the line means the pods stopped somewhere since the last good reading; drop the travel
        // counted meanwhile (it was counted at full speed), so a soil stall is not mistaken for travel (v4.1 milling)
        if (main == DEPLOY && (!deployOverPair || deployPos > deployOutOk)) deployEst = deployPos;   // before the correction (at most one cycle long)
        if (main == DEPLOY && deployOverPair && seq == D_DEPLOY && deployPos > deployOutOk) deployPos = deployOutOk;
        if (other == DRILLS && seq == D_DEPLOY && deployPos > 0.4f * tu.podsTravelMs) {   // augers in the soil: soil reading
          float sm = soloMa / vScale(); if (sm > soilMa) soilMa = sm;
        }
        // a worm already at its stop when the step starts never shows a rise: 3 of the first 4 readings of the step
        // over the line also count (one noisy reading does not spoil it). Only at the start: a stop reached later
        // shows a rise, and an auger whose current drops during the pause could otherwise fake a stall
        if (nReads < 100) nReads++;
        hitsNoRise = ((hitsNoRise << 1) | (bothMa - soloMa > mainLim ? 1 : 0)) & 0xF;
        if (nReads <= 4 && __builtin_popcount(hitsNoRise) >= 3) hitsMain = 2;
        // lowest of the last 4 readings (not of the whole step): an auger whose current falls during the step
        // (crust, then soft soil) does not hide a later stall
        for (int k = 3; k > 0; k--) bothRing[k] = bothRing[k - 1];
        bothRing[0] = bothMa / vScale(); bothMin = -1;   // stored at refV
        for (int k = 0; k < 4; k++) if (bothRing[k] >= 0 && (bothMin < 0 || bothRing[k] < bothMin)) bothMin = bothRing[k];
        if (diffMin < 0 || bothMa - soloMa < diffMin) diffMin = bothMa - soloMa;
      }
      hitsOther = soloMa > otherLim ? hitsOther + 1 : 0;
      if (hitsMain >= 2) r |= 1;
      if (hitsOther >= 2) r |= 2;
    }
    if (ph >= 150) { endPause(); pulseT = now; }
    return r;
  }
  void endPause() { if (paused && pz >= 0 && dir[pz]) io.setMotor(pz, dir[pz], duty()); paused = false; pz = -1; bothMa = -1; }
  void pairReset(uint32_t now) { endPause(); pulseT = now; readDone = false; hitsMain = hitsOther = hitsNoRise = hitsRise = nReads = underRun = 0; riseSeen = false; soloMa = -1; bothMin = -1; diffMin = -1; for (float& b : bothRing) b = -1; condT = 0; kickOverPair = false; deployOverPair = false; }
  // stall of main (and of other while it runs): pair check while both run, plain threshold once other has stopped
  int stallPair(int main, int other, uint32_t now) {
    if (dir[other] && dir[main]) { needRise = true; return pairCheck(main, other, stallLim(main), stallLim(other), now); }
    if (paused) endPause();
    return (now - motT0[main] > tu.surgeIgnoreMs && held(fMa > stallLim(main), tu.stallHoldMs, now)) ? 1 : 0;
  }
  bool soloStalled(int m, uint32_t now, uint32_t hold = 0) { return dir[m] && now - motT0[m] > tu.surgeIgnoreMs && held(fMa > stallLim(m), hold ? hold : tu.stallHoldMs, now); }

  void drive(int m, int d, uint32_t ms, uint32_t now) {
    if (d && m == DEPLOY) armsOnStops = seqRunning() ? 0 : -1;
    if (d && dir[m] != d) motT0[m] = now;     // a repeat of the same command keeps its start time (stall timer)
    dir[m] = d; until[m] = d ? now + ms : 0;
    if (!d && m == pz) { paused = false; pz = -1; }
    if (d && paused && m == pz) return;       // held off by the pair check for a moment; it restarts the motor itself
    io.setMotor(m, d, d ? duty() : 0);
  }
  void stopAll(uint32_t now) { for (int m = 0; m < NMOT; m++) drive(m, 0, 0, now); paused = false; pz = -1; pairKey = -1; }
  bool running() const { for (int m = 0; m < NMOT; m++) if (dir[m]) return true; return false; }

  // boot: called once by the sketch with the reset cause (F_BROWNOUT / F_WATCHDOG / F_NONE)
  // kickStowed: true after a power-on (leg and pods folded, as README asks); false after a brownout, crash, OTA or
  // software reset, when they may be out (the next /auto folds the leg to its stop first; pods checks wait for a release)
  void boot(int resetFault, uint32_t now, bool kickStowed = true, bool flightNoted = false, uint32_t restMs = 0) {
    restartedInFlight = flightNoted; restLeftMs = restMs < tu.restAfterLongMs ? restMs : tu.restAfterLongMs; restSaved = restLeftMs; restSeen = false;
    setVideo(true, nullptr);                          // camera and VTX on (if the switch is fitted)
    stopAll(now); kickKnown = kickHome = kickStowed; kickPos = 0; kickRaw = 0; deployKnown = podsAssumed = legAssumed = kickStowed; armsOnStops = -1; deployPos = podsPlay = 0; podsExact = false;
    if (resetFault) { fault = resetFault; char b[64]; snprintf(b, sizeof b, "boot after %s reset, motors off", faultName(resetFault)); ev(b); }
    else ev("boot, motors off");
  }

  // v5.1: a STOP must be able to reach a running step. The sketch calls heard() for every WiFi request and watchLink() when a
  // request started a step (not the USB console, not the anchor on landing: those run without a link on purpose)
  void heard(uint32_t now) { lastHeard = now; }
  void watchLink(uint32_t now) { if (seqRunning()) { linkWatch = true; lastHeard = now; } }
  bool linkWatch = false; uint32_t lastHeard = 0; const char* linkStopped = nullptr;
  void linkCheck(uint32_t now) {
    if (!linkWatch) return;
    if (!seqRunning()) { linkWatch = false; return; }
    if ((int32_t)(now - lastHeard) <= (int32_t)tu.linkQuietMs) return;
    const char* step = seqName(seq);
    stop(now, false);                 // motors off; the worm gears hold the leg and the arms where they are
    linkStopped = step;
    snprintf(linkMsg, sizeof linkMsg, "no WiFi %lu s: stopped in %s", (unsigned long)(tu.linkQuietMs / 1000), step); ev(linkMsg);
  }
  char linkMsg[64] = "";

  // returns nullptr when accepted, else the reason
  // disarm=false (GET /stop?disarm=0) stops the motors but keeps the landing detector armed and flight tracking going
  const char* stop(uint32_t now, bool disarm = true) {
    bool wasSeq = seqRunning(); linkWatch = false; linkStopped = nullptr;
    if (seq == D_DEPLOY) { millDurMs = now - seqT0; millEndT = now; }   // heat bookkeeping (hotMillMs)
    // explicit STOP: a key that any client is still repeating (running, in a deadman gap, or refused while a sequence
    // ran) cannot restart its motor until it has been released
    if (disarm) for (int m = 0; m < NMOT; m++) {
      uint32_t w = tu.wifiDeadmanMs + 250;
      bool neg = pressSeen[m][0] && (int32_t)(now - pressT[m][0]) < (int32_t)w;
      bool pos = pressSeen[m][1] && (int32_t)(now - pressT[m][1]) < (int32_t)w;
      if (dir[m] && !wasSeq) { if (dir[m] > 0) pos = true; else neg = true; }
      if (pos && neg) { bothLock[m] = true; lastCmd[m] = now; }               // both keys of this motor still held: lock both
      else if (pos || neg) { int d = pos ? 1 : -1; stallLock[m] = d; capHit[m] = false; lastCmd[m] = now; lastKeyDir[m] = d; }
    }
    stopAll(now);
    if (wasSeq) seq = ABORTED;
    if (disarm) {
      if (flight.flying()) { flight.land(now, "stop"); if (io.noteFlight) io.noteFlight(false); landed = true; landedFresh = true; uint32_t fr = now + 3000, cap = freezeCap(); log.scheduleFreeze((int32_t)(fr - cap) > 0 ? cap : fr); }
      armed = false;
    }
    fault = F_NONE;
    ev(wasSeq ? "stop: sequence aborted" : "stop");
    return nullptr;
  }
  // v4.3 (dart v34): righting first when the dart is not belly down (see Tuning), then the pods down with the drills.
  // force: /auto?force=1 (no righting: anchor as it lies, for an IMU whose axes are wrong or a picture that shows it upright)
  const char* startAuto(uint32_t now, bool force = false) {
    if (flight.flying()) return "in flight";
    if (anchoring()) return nullptr;                  // already running: a repeated request is not an error
    if (seqRunning()) return "busy";
    if (seq == DONE) return "already anchored, release first";
    if (!inaOk) return "no current sensor";          // refuse before changing anything
    if (restLeftMs) { snprintf(restMsg, sizeof restMsg, "motors hot after a long drilling: wait %lu s", (unsigned long)((restLeftMs + 999) / 1000)); return restMsg; }
    if (batt == B_CRIT) return "battery low: charge it (release still works)";   // never anchor without the charge to let go
    if (millDurMs > tu.hotMillMs && now - millEndT < tu.hotRestMs) return "motors hot after a long milling: wait 60 s";
    if (armed) { armed = false; ev("auto: disarmed first (the launch was not seen)"); }
    stopAll(now); pairReset(now); fault = F_NONE; armed = false; warn = 0; drillsStalled = false;
    millPause = milled = rocking = false; rocks = 0; soilMa = -1; guardHits = 0; guardOn = false;
    rightN = rightInv = rightSide = 0; forceAnchor = force; rollUp = 0; ground = G_NONE; groundWhy = ""; legTry = false; legDrillUsed = 0; forget(); linkWatch = false; linkStopped = nullptr;
    rollOut = !deployKnown || deployPos > 0.05f * tu.podsTravelMs;   // pods left out (a stopped anchor): folded before a righting move
    seqStart = now; peakMa = 0;
    if (!legFolded()) { startLegFold(now, "auto: leg to its fold stop first"); return nullptr; }   // the pods never deploy with the leg out
    // the attitude sensor may be silent for a moment just after the landing: give it up to 4 s before anchoring as it lies
    if (!force && upSeen && !tiltKnown(now)) { seq = RT_SETTLE; seqT0 = now; ev("auto: waiting for the attitude sensor, up to 4 s"); return nullptr; }
    assess(now);
    return nullptr;
  }
  // the leg is known to be in its groove (within 2 % of its swing, about 3.5 deg, of the fold stop)
  bool legFolded() const { return kickKnown && kickPos <= 0.02f * tu.kickSwingMs; }
  // the anchor proper: pods down with the drills spinning (milling, deploy guard), drills finishing, anchored
  void startDeploy(uint32_t now, const char* why) {
    podsExact = false;
    stopAll(now); seq = D_DEPLOY; drive(DEPLOY, +1, tu.deployMaxMs, now); podLead = true; armsOnStops = 0;   // seq first: duty() is the '-' key's speed until a sequence runs
    seqT0 = now; pairReset(now); deployOutOk = deployPos;
    deployTilt0 = tiltKnown(now) && !rollOut ? tiltDeg() : 0;   // pods out after a roll: the tilt may be the tail they hold up, not a slope
    tailOn = podsLoaded = false; soilLoadMs = 0; soilPeak = 0; soilReadT = lastReadT;
    gDepOk = tiltKnown(now); for (int i = 0; i < 3; i++) gDep[i] = gF[i];
    ev(why);
  }
  // the pods are done (down: at their end stop as far as we can tell): the drills finish alone
  void podsDone(bool down, bool stalled, uint32_t now) {
    // the count is read once per pair cycle (400 ms of motor time), so arms that swing fast get 1.5 cycles of allowance instead
    float sure = loadedMs(tu.armsSureFrac, podsLoaded), fast = loadedMs(1, podsLoaded) - 600.f * vScale(); if (fast < sure) sure = fast;
    armsOnStops = !down ? 0 : deployKnown && !armsHand && (stalled || deployOverPair) && deployOutOk >= sure ? 1 : -1;
    if (armsOnStops != 1) warn |= W_PODS_LIMIT;       // never a clean ANCHORED with the arms perhaps short of their stops
    if (deployOutOk >= 0.5f * tu.podsTravelMs) podsAssumed = legAssumed = false;   // the swing was there: the arms did start (nearly) folded
    if (down && (stalled || !deployKnown)) { deployPos = tu.podsTravelMs; podsLoaded = false; podsExact = true; }   // fully out: the release counts the way back from here
    else settlePods();
    drive(DEPLOY, 0, 0, now);
    if (drillsStalled) drive(DRILLS, 0, 0, now); else drive(DRILLS, +1, tu.drillAfterMaxMs, now);
    millDurMs = now - seqT0; millEndT = now; seq = D_AFTER; seqT0 = now; pairReset(now); guardOn = tailOn = false;
    // v5.0: the leg out first, only when everything it needs is there; else the anchor goes on as before
    if (tu.legFront && down && armsOnStops == 1 && !drillsStalled && legFolded() && batt != B_CRIT && tiltKnown(now) &&
        (int32_t)(tu.autoMaxMs - (now - seqStart)) >= (int32_t)tu.legMinLeftMs) {
      drive(DRILLS, 0, 0, now); seq = D_LEG_OUT; legMoved = false; legTry = true;
    }
  }
  // v5.0: the leg comes back (drills off, leg alone), then the drills go on (resume) or the anchor ends
  void legBack(uint32_t now, bool resume, const char* why) {
    stopAll(now); seq = D_LEG_BACK; seqT0 = now; pairReset(now); legResume = resume;
    kickBackStart = kickPos; kickBackDone = kickBackOk = 0; drive(KICK, -1, tu.kickMaxMs, now); ev(why);
  }
  // back in its groove, or given up (jam): on with the rest
  void legIsBack(uint32_t now) {
    stopAll(now); pairReset(now);
    if (!legResume) { anchored(now, "auto: anchored, holding (worms self-lock)"); return; }
    uint32_t left = legDrillUsed ? (tu.legDrillMs > legDrillUsed ? tu.legDrillMs - legDrillUsed : 0) : tu.drillAfterMaxMs;
    if (left < tu.drillAfterMs) left = tu.drillAfterMs;
    seq = D_AFTER; seqT0 = now; guardOn = tailOn = false; drive(DRILLS, +1, left, now); ev("auto: leg folded, drills finishing");
  }
  // v4.9: is the dart in the ground? "in" only when every proof there is says so; the first reason that does not is told
  void judge(uint32_t now) {
    bool seen = tiltKnown(now), up = seen && !tailDown(now), free_ = soilPeak < tu.soilInMa;
    auto say = [&](int g, const char* why) { ground = g; groundWhy = why; };
    if (free_) say(G_NOT_IN, "the drills turned freely, they did not bite");
    // after a pod roll on a slope the tail can read up although it is down (v4.8): only believed with a second sign
    else if (up && (!rightSide || (warn & (W_DEPTH_LIMIT | W_DRILL_STALL)) || armsOnStops != 1)) say(G_NOT_IN, "the tail is still up, the drills are not in");
    else if (up) say(G_NOT_SURE, "the tail reads up, but after rolling on a slope it cannot tell");
    else if (!seen) say(G_NOT_SURE, "the motion sensor cannot see the tail");
    else if (forceAnchor) say(G_NOT_SURE, "the anchor was forced, the dart was not upright");
    else if (warn & W_DEPTH_LIMIT) say(G_NOT_SURE, "the drills stopped early");
    else if (warn & W_DRILL_STALL) say(G_NOT_SURE, "a drill was stopped by something hard");
    else if (armsOnStops != 1) say(G_NOT_SURE, "the arms may not be all the way down");
    else if (warn & W_LEG_NO_SINK) say(G_NOT_SURE, "the tail did not sink with the leg out");
    else if (warn & W_LEG_JAM) say(G_NOT_SURE, "the leg did not fold back");
    else if (gDepOk && turnedDeg(gDep) > tu.turnMaxDeg) say(G_NOT_SURE, "it moved while drilling");
    else if (soilLoadMs < tu.soilInMs) say(G_NOT_SURE, "the drills were not under load long enough");
    else say(G_IN, "arms down, not pulled yet");
    if (free_ && !(warn & (W_TAIL_UP | W_DEPTH_LIMIT))) warn |= W_DRILLS_FREE;   // else no warning at all would say it
  }
  // end of the anchor. A tail still in the air means the screws are not (all the way) in the ground: said, not hidden
  void anchored(uint32_t now, const char* why) {
    seq = DONE;
    bool up = tiltKnown(now) && !tailDown(now);
    if (up) warn |= W_TAIL_UP;
    judge(now);
    if (up) { char b[64]; snprintf(b, sizeof b, "auto: anchored, but the tail is up (%.0f deg): drills not all in", tiltDeg()); ev(b); }
    else ev(warn & W_DRILLS_FREE ? "auto: arms down, but the drills turned free: not in" : why);
  }
  // release: the pods are up; the leg folds only when it is not known to be folded already
  // v5.2: when the anchor never said that the arms were on their stops, the way down may be counted too long (depth
  // limit, stone, fast motor). Then half the way back or more may well be the fold stop: RELEASE ends with "look", not a jam
  bool mostlyBack(bool sure) const { return !relArmsSure && deployBackOk >= 0.5f * (sure ? deployBackStart : (float)tu.podsTravelMs); }
  void releaseLeg(uint32_t now, const char* why) {
    // v5.2: a counted position can say "folded" with the leg still out (a STOP while folding, a slow motor): then drive to the stop
    if (legFolded() && kickHome && !legAssumed) { stopAll(now); released(now); return; }
    stopAll(now); seq = R_KICK; seqT0 = now; pairReset(now); kickBackStart = kickPos; kickBackDone = kickBackOk = 0;
    drive(KICK, -1, tu.kickMaxMs, now); char b[64]; snprintf(b, sizeof b, "%s, leg folding", why); ev(b);
  }
  // the pods are at their folded stop. After a slip the motor has turned further back than it went down (deployBackOk over
  // deployBackStart): the count's zero stays where the motor pushes them down again, so it is now podsPlay below zero
  void podsFolded(bool measured) {
    float play = deployBackOk - deployBackStart, T = tu.podsTravelMs;
    if (measured && deployKnown && play > podsPlay && play > tu.podsPlayMin * T) podsPlay = play < tu.podsPlayMax * T ? play : tu.podsPlayMax * T;
    deployPos = 0 - podsPlay; deployKnown = true; podsAssumed = false; armsOnStops = 0; armsHand = false;
  }
  void released(uint32_t now) {
    (void)now; seq = RELEASED; podsFolded(podsExact && !(warn & W_PODS_LIMIT)); podsExact = false; landedFresh = false;
    ev(warn & W_PODS_LIMIT ? "release: done, but look: are the pods up?" : "release: done, legs stowed");
  }
  void startLegFold(uint32_t now, const char* why) {
    stopAll(now); seq = RT_LEG_BACK; seqT0 = now; pairReset(now); kickBackStart = kickPos; kickBackDone = kickBackOk = 0;
    drive(KICK, -1, tu.kickMaxMs, now); ev(why);
  }
  // reads the attitude (the dart is still) and picks the next step: anchor, fold the pods, a righting move, or give up
  void assess(uint32_t now) {
    char b[64];
    if (forceAnchor) { startDeploy(now, "auto: forced, no righting: deploy with drills spinning"); return; }
    if (!tiltKnown(now)) { startDeploy(now, "auto: attitude unknown, no righting: deploy + drills"); return; }
    float tilt = tiltDeg();
    if (tilt < (!rightN ? tu.rightedMaxDeg : rollUp > tu.rightAcceptDeg ? rollUp : tu.rightAcceptDeg)) {   // after a move the pods hold it: up to 20 deg is upright enough
      if (rightN) snprintf(b, sizeof b, "auto: upright after %d righting move%s (tilt %.0f deg), deploy", rightN, rightN > 1 ? "s" : "", tilt);
      else snprintf(b, sizeof b, "auto: upright (tilt %.0f deg), deploy with drills spinning", tilt);
      startDeploy(now, b); return;
    }
    rollUp = 0;
    if (rollOut) {                                    // a pod roll that did not right it: pods back up before the next move
      stopAll(now); seq = RT_PODS_BACK; seqT0 = now; pairReset(now); settlePods(); deployBackStart = deployPos; deployBackDone = deployBackOk = 0;
      drive(DEPLOY, -1, tu.podsPlainMaxMs, now); ev("righting: pods back up first"); return;
    }
    if (rightN >= tu.rightTries) {
      snprintf(b, sizeof b, "auto: not upright after %d righting moves (tilt %.0f deg)", rightN, tilt);
      setFault(F_NOT_UPRIGHT, b, now); return;
    }
    // belly up: the leg flips it end over end; on a flank: the pods roll it (every 4th flank move a leg flip, as the sim)
    bool inv = tilt > tu.rightInvDeg, leg = inv || rightSide % 4 == 3;
    if (inv) rightInv++; else rightSide++;
    rightN++; stopAll(now); seqT0 = now; pairReset(now); overT = 0;
    if (leg) { seq = RT_LEG_OUT; drive(KICK, +1, tu.legOutMaxMs, now); }
    else { seq = RT_PODS; for (int i = 0; i < 3; i++) gRoll[i] = gF[i]; rollT0 = tilt; rollRun = deployKnown && deployPos < 0 ? deployPos : 0; rollOn = false; drive(DEPLOY, +1, tu.rollMaxMs, now); }
    snprintf(b, sizeof b, "righting %d: %s (tilt %.0f deg)", rightN, leg ? "leg flip" : "pods roll it, drills off", tilt); ev(b);
  }
  // deploy guard hit: stop the pods where they are (and the drills), anchored with warning depth_limited
  void depthLimit(uint32_t now) {
    drive(DEPLOY, 0, 0, now); drive(DRILLS, 0, 0, now); millPause = false; warn |= W_DEPTH_LIMIT;
    if (seq == D_DEPLOY) {
      if (deployKnown && deployPos > deployOutOk) deployPos = deployOutOk;   // best estimate of where the pods stopped
      armsOnStops = 0; if (deployOutOk >= 0.5f * tu.podsTravelMs) podsAssumed = legAssumed = false;
      settlePods(); millDurMs = now - seqT0; millEndT = now;
    }
    pairReset(now); char b[64]; snprintf(b, sizeof b, "auto: drills at %.0f %% of stall: depth limited, anchored", 100.f * tu.drillGuardFrac); anchored(now, b);
  }
  const char* startRelease(uint32_t now) {
    if (flight.flying()) return "in flight";
    if (releasing()) return nullptr;                  // already running
    if (seqRunning()) return "busy";
    if (!inaOk) return "no current sensor";
    relArmsSure = armsOnStops == 1;   // v5.2: was the way down to be trusted? (driving the arms forgets armsOnStops)
    stopAll(now); pairReset(now); fault = F_NONE; armed = false; warn = 0; millPause = milled = rocking = false; rocks = 0; forceAnchor = false; legTry = false; forget(); linkWatch = false; linkStopped = nullptr;
    seq = R_DRILL; seqT0 = seqStart = now; peakMa = 0; drive(DRILLS, -1, tu.drillLeadMs, now); ev("release: drills out");
    return nullptr;
  }
  void forget() { restartedInFlight = false; if (io.noteFlight) io.noteFlight(false); }
  const char* arm(bool on, bool withAuto, uint32_t now) {
    if (!on) { armed = false; ev("disarmed"); return nullptr; }
    if (seqRunning()) return "busy";
    if (flight.flying()) return "in flight";
    if (!imuOk) return "no IMU";
    if (seq == DONE) return "anchored: release first";
    if ((kickKnown && kickPos > 0.1f * tu.kickSwingMs) || (deployKnown && deployPos > 0.1f * tu.podsTravelMs)) return "legs out: release first";   // legs out: arming would forget that
    if (withAuto && !inaOk) return "no current sensor";
    if (withAuto && !running() && railV >= 0.f && railV < tu.armMinV) return "battery low";   // includes 0 V (plug out); log-only arm still allowed
    // the moment of arming counts as still, so a shot right after the arm is still seen
    forget(); linkStopped = nullptr; flight.reset(); flight.armedAt(now); armT = now; log.unfreeze(); landed = false; landedFresh = false; peakG = 0; armed = true; autoOnLanding = withAuto; fault = F_NONE;
    if (seq == ABORTED || seq == RELEASED) seq = IDLE;   // a new shot
    ev(withAuto ? "armed: auto-anchor on landing" : "armed: log only");
    if (!video) setVideo(true, "armed: the flight is filmed");
    return nullptr;
  }

  float drillGood = 0;                              // mA at refV, 0 = none stored
  bool chkOn = false, chkStore = false; uint32_t chkT0 = 0; float chkSum = 0; int chkN = 0;
  const char* drillCheck(bool store, uint32_t now) {
    if (running()) return "stop the motors first";
    if (armed) return "disarm first (A)";
    if (!inaOk) return "no current sensor";
    if (spd != 255) return "drill check needs full speed (+)";
    if (!store && !(drillGood > 0)) return "no good value yet: C with two good motors";
    const char* why = key('3', 1500, now);
    if (!why) { chkOn = true; chkStore = store; chkT0 = now; chkSum = 0; chkN = 0; }
    return why;
  }
  void drillCheckTick(float ma, uint32_t now) {     // ma: this tick's reading, NAN when it failed
    if (!chkOn) return;
    uint32_t t = now - chkT0;
    if (dir[DRILLS] != 1 || dir[DEPLOY] || dir[KICK] || seqRunning()) { chkOn = false; ev("drill check: not finished, nothing judged"); return; }
    if (t >= 400 && ma == ma) { chkSum += ma / vScale(); chkN++; }   // after the start surge
    if (t < 1400) return;
    chkOn = false;
    if (chkN < 50) { ev("drill check: not finished, nothing judged"); return; }
    float avg = chkSum / chkN; char b[64];
    if (chkStore) {
      if (avg < tu.chkGoodMin || avg > tu.chkGoodMax) snprintf(b, sizeof b, "drill check: %.0f mA, NOT stored (two motors?)", avg);
      else { drillGood = avg; if (io.saveDrillGood) io.saveDrillGood(avg); snprintf(b, sizeof b, "drill check: good value stored, %.0f mA", avg); }
    } else if (avg < tu.chkLo * drillGood) snprintf(b, sizeof b, "WARNING drills %.0f mA, good %.0f: one motor dead?", avg, drillGood);
    else if (avg > tu.chkHi * drillGood) snprintf(b, sizeof b, "WARNING drills %.0f mA, good %.0f: one blocked?", avg, drillGood);
    else snprintf(b, sizeof b, "drill check: %.0f mA, good %.0f: looks right", avg, drillGood);
    ev(b);
  }

  // manual key: 1/! deploy, 2/@ leg (the kick channel), 3/# drills, space/s stop, +/- speed, a auto, r release, A arm
  // toggle. 4/$ (the old foot) is refused: this dart has none (DRV#2 B is not wired)
  const char* key(char c, uint32_t runMs, uint32_t now) {
    if (c == '4' || c == '$') return "no foot on this dart";
    if (c == ' ' || c == 's' || c == 'S') return stop(now);
    if (c == 'c' || c == 'C') return drillCheck(c == 'C', now);
    if (c == 'a') return startAuto(now);
    if (c == 'r') return startRelease(now);
    if (c == 'A') return armed ? arm(false, true, now) : arm(true, true, now);
    if (c == '+') { spd = spd + 25 > 255 ? 255 : spd + 25; return nullptr; }
    if (c == '-') { spd = spd - 25 < 50 ? 50 : spd - 25; return nullptr; }
    int m = -1, d = 0;
    switch (c) {
      case '1': m = DEPLOY; d = +1; break; case '!': m = DEPLOY; d = -1; break;
      case '2': m = KICK; d = +1; break;   case '@': m = KICK; d = -1; break;
      case '3': m = DRILLS; d = +1; break; case '#': m = DRILLS; d = -1; break;
      default: return "unknown key";
    }
    uint32_t prevPressT = pressT[m][d > 0]; bool prevPressSeen = pressSeen[m][d > 0];   // for the per-direction lock
    pressT[m][d > 0] = now; pressSeen[m][d > 0] = true;
    if (seqRunning() || flight.flying() || fault) { lastCmd[m] = now; freshHold[m] = true; }   // a refused press still counts as "held" for the locks
    if (seqRunning()) return "busy";                  // a sequence owns the motors; stop first
    if (flight.flying()) return "in flight";
    if (fault) return "fault latched: send stop first";
    if (runMs > tu.manualMaxMs) runMs = tu.manualMaxMs;
    // same hold if this press comes within max(last run time, WiFi deadman) + 250 ms (so at least 600 ms)
    uint32_t win = (lastRunMs[m] > tu.wifiDeadmanMs ? lastRunMs[m] : tu.wifiDeadmanMs) + 250;
    if (win < tu.wifiDeadmanMs + 150) win = tu.wifiDeadmanMs + 150;
    bool repeat = now - lastCmd[m] < win; lastCmd[m] = now;
    // a press of the other direction (refused at its own hold limit, say) must not shrink the window with its shorter ms
    // and so restart the hold cap of the direction still being driven (v4.1, fuzz seed 8); an accepted press sets it below
    if (d == lastKeyDir[m] || !lastKeyDir[m]) lastRunMs[m] = runMs;
    // the lock holds while THIS direction's key keeps coming (presses of the other direction do not count)
    bool dirRepeat = prevPressSeen && (int32_t)(now - prevPressT) < (int32_t)win;
    if (stallLock[m] == d && dirRepeat) return capHit[m] ? "hold limit: release the key first" : "stalled: release the key first";
    if (stallLock[m] == d) { stallLock[m] = 0; capHit[m] = false; }          // only a fresh press of the locked direction clears its lock
    // a repeat within the deadman window (even after a short gap that let the motor stop) continues the same hold:
    // the hold cap and the stall start-up time are not restarted by slow repeats
    // both directions of one motor held (1 and ! together): stop it and refuse both until neither has been pressed for a window
    if (bothLock[m]) { if (repeat) return "both directions held"; bothLock[m] = false; }
    bool otherRecent = pressSeen[m][d < 0] && (int32_t)(now - pressT[m][d < 0]) < (int32_t)win;
    if (repeat && dirRepeat && otherRecent && lastKeyDir[m] == -d && dir[m] == -d) { bothLock[m] = true; drive(m, 0, 0, now); ev("both directions held: motor stopped"); return "both directions held"; }
    if (freshHold[m]) { repeat = false; freshHold[m] = false; }   // the first accepted press after refused ones starts the hold cap
    bool cont = repeat && lastKeyDir[m] == d; lastKeyDir[m] = d;
    if (!repeat) heldStart[m] = now;                  // per motor: switching direction does not restart the hold cap
    uint32_t cap = inaOk ? tu.manualMaxMs : tu.manualMaxNoInaMs, used = now - heldStart[m];
    if (used >= cap) { stallLock[m] = d; capHit[m] = true; return "hold limit: release the key first"; }
    if (runMs > cap - used) runMs = cap - used;       // the whole hold, not each repeat, is capped
    if (seq == DONE || seq == RELEASED || seq == ABORTED) { seq = IDLE; landedFresh = false; }   // legs moved by hand: no longer a known state (not LANDED either)
    uint32_t keepT0 = motT0[m];
    lastRunMs[m] = runMs;
    if (m == DEPLOY && d > 0) armsHand = true;
    drive(m, d, runMs, now);
    if (cont) motT0[m] = keepT0;
    return nullptr;
  }
  // WiFi station left: manual (hold-to-run) motors stop at once; a running sequence is left to linkCheck()
  void linkLost(uint32_t now) { if (!seqRunning() && running()) { stopAll(now); ev("WiFi client lost, motors stopped"); } }
  // the web page let go of its last held key (or lost focus): stop the manual motors only. A running sequence carries on
  // and a latched fault stays (the key itself was refused; lifting a finger must not abort an anchor)
  void keyRelease(uint32_t now) { if (!seqRunning() && running()) { stopAll(now); ev("keys released, motors stopped"); } }

  // one BNO085 accelerometer reading (|a| in g)
  void onAccel(float aG, uint32_t now) {
    if (!(aG == aG) || aG > 1e6f) return;            // NaN / inf from a bad read
    accG = aG; if (aG > peakG) peakG = aG;
    if (!armed && !flight.flying()) return;           // launch is only looked for while armed
    handleFlight(flight.update(aG, now), now);
  }
  // the last moment the whole window from 2 s before launch still fits in the 12 s ring
  uint32_t freezeCap() const { return flight.tLaunch - 2000 + (LOG_N - 1) * 20; }
  void handleFlight(int e, uint32_t now) {
    if (io.noteFlight && (e == Flight::LAUNCH || e == Flight::LAND)) io.noteFlight(e == Flight::LAUNCH);
    if (e == Flight::LAUNCH) {
      log.window(flight.tLaunch - 2000);             // modular: fine across the millis() wrap
      log.scheduleFreeze(freezeCap());               // never let the ring overwrite the start of the window
      if (running()) { stopAll(now); ev("launch: motors stopped"); }
      char b[64]; snprintf(b, sizeof b, "launch detected at %lu ms", (unsigned long)flight.tLaunch); ev(b);
    } else if (e == Flight::LAND) {
      landed = true; landedFresh = true;
      uint32_t fr = flight.tLand + 3000, cap = freezeCap();
      if ((int32_t)(fr - cap) > 0) fr = cap;         // a long (timeout) flight: keep launch and impact rather than the end
      if (!log.frozen) log.scheduleFreeze((int32_t)(fr - now) > 0 ? fr : now);
      char b[64]; snprintf(b, sizeof b, "landed (%s)", flight.how); ev(b);
      bool go = armed && autoOnLanding; armed = false;
      if (go && flight.fallback()) { go = false; ev("no impact seen: auto not started, send /auto"); }
      if (go) {                                      // v4.3: on its side or back too: the auto rights it first
        const char* r = startAuto(now); if (r) { char m[64]; snprintf(m, sizeof m, "auto on landing refused: %s", r); ev(m); } }
    }
  }
  // 50 Hz flight log feed (the sketch calls it with the newest quaternion and acceleration)
  void imuSample(uint32_t now, const float q[4], const float a[3]) { orientSample(a, now); log.offer(now, q, a); }

  bool held(bool cond, uint32_t hold, uint32_t now) { if (!cond) { condT = 0; return false; } if (!condT) condT = now; return now - condT >= hold; }
  static bool heldT(bool cond, bool& on, uint32_t& t, uint32_t hold, uint32_t now) {
    if (!cond) { on = false; return false; } if (!on) { on = true; t = now; } return now - t >= hold;
  }

  void tick(uint32_t now) {
    linkCheck(now);
    log.poll(now);
    if (armed || flight.flying()) handleFlight(flight.poll(now), now);

    {                                                  // v5.0: the drill motors' heat after a long try with the leg out
      uint32_t dt = restSeen ? now - restT : 0; restT = now; restSeen = true; if (dt > 1000) dt = 1000;
      if (legTry && dir[DRILLS] > 0) { legDrillUsed += dt; if (legDrillUsed > tu.longDrillMs) restLeftMs = tu.restAfterLongMs; }
      else if (restLeftMs && !dir[DRILLS]) restLeftMs = restLeftMs > dt ? restLeftMs - dt : 0;
      if (io.saveRest && (restLeftMs == 0 ? restSaved != 0 : restSaved == 0 || restSaved > restLeftMs + 30000 || restLeftMs > restSaved + 30000)) { restSaved = restLeftMs; io.saveRest(restLeftMs); }
    }
    float ma = io.current_mA ? io.current_mA() : 0;
    if (!(ma == ma)) {                                // NaN: failed read
      if (inaOk && ++inaFails >= tu.inaFailLimit) {
        inaOk = false;
        if (seqRunning()) setFault(F_CURRENT_SENSOR, "INA219 lost: sequence stopped", now);
        else ev("INA219 lost: manual keys only, timers still apply");
      }
    } else { inaFails = 0; if (!inaOk && io.current_mA) { inaOk = true; ev("INA219 back"); } }
    bool curOk = ma == ma;
    if (curOk) { lastMa = ma; if (ma > peakMa) peakMa = ma; fMa += 0.3f * (ma - fMa); if (!running()) fMa = ma; }
    float v = io.rail_V ? io.rail_V() : -1;
    railV = v;
    drillCheckTick(ma, now);
    battUpdate(curOk ? v : NAN, now);
    {                                                 // leg travel bookkeeping (only while the leg is really driven)
      uint32_t dt = tickSeen ? now - lastTickT : 0; lastTickT = now; tickSeen = true; if (dt > 50) dt = 50;
      tickDt = dt;
      // counts only real travel: not while paused, and not while the leg draws stall current
      // stalled in either direction: alone, current over its stall line; in a pair, the last pair reading
      bool alone = dir[KICK] && !dir[DEPLOY] && !dir[DRILLS] && !dir[FOOT];
      bool stalled = alone ? fMa > stallLim(KICK) : kickOverPair;
      // by hand with two or more other motors (or in a pair where the leg is not the one checked): no reading of the leg
      // alone, so a leg pushing on a stop would still be counted. Travel is no longer trusted until the next fold to the stop
      if (dir[KICK] && !alone && !seqRunning() && !(pairKey >= 0 && pairKey / 8 == KICK) && kickKnown) { kickKnown = false; ev("leg travel unknown (driven with other motors) until a fold"); }
      if (dir[KICK] && !(paused && pz == KICK) && !stalled) {
        float step = (float)dt * duty() / 255.f * vScale();   // speed scales with the rail (kickSwingMs is at refV)
        // lifting the dart, the leg turns slower the more it draws: without this the way back looks too short (KICK_JAM)
        float slow = 1.f;
        if (dir[KICK] > 0 && alone && seq == RT_LEG_OUT && now - motT0[KICK] > tu.surgeIgnoreMs) {
          slow = (lim(tu.legFullStallMa) - fMa) / (lim(tu.legFullStallMa) - lim(tu.freeMa[KICK])); slow = slow < 0.05f ? 0.05f : slow > 1.f ? 1.f : slow;
        }
        if (dir[KICK] > 0) kickHome = false;
        kickPos += dir[KICK] * step * slow;
        if ((seq == R_KICK || seq == RT_LEG_BACK || seq == D_LEG_BACK) && dir[KICK] < 0) { kickBackDone += step; if (alone) kickBackOk = kickBackDone; }
        if (kickPos < 0) kickPos = 0;
        if (kickPos > tu.kickSwingMs) kickPos = tu.kickSwingMs;
        kickRaw += dir[KICK] * step; if (kickRaw < 0) kickRaw = 0;   // not clamped: the bench measurement of the swing
      }
      // pods travel, counted the same way (the pods worm is always the checked one in a pair)
      bool dAlone = dir[DEPLOY] && !dir[KICK] && !dir[DRILLS] && !dir[FOOT];
      // release, while the drills still turn with the lifting pods (0.6 s): counted in full (no reading of the pods alone yet)
      // (alone: not in the first 50 ms either, while the filtered current still climbs to the stall line of a stopped motor)
      bool dStalled = dAlone ? fMa > stallLim(DEPLOY) || now - motT0[DEPLOY] < 50 : (seq == R_PODS ? false : deployOverPair);
      int nOn = (dir[DEPLOY] != 0) + (dir[KICK] != 0) + (dir[DRILLS] != 0) + (dir[FOOT] != 0);
      if (dir[DEPLOY] && nOn > 2 && !seqRunning() && deployKnown) { deployKnown = false; ev("pods travel unknown (three motors at once): fold them with !"); }
      if (dir[DEPLOY] && !(paused && pz == DEPLOY) && !dStalled) {   // v4.1: the pods lead counts too (alone, read every tick)
        // motor time at full speed, also under load: the speed under load is not read from the pair readings (the auger's
        // current changes in each pause), the anchor judges the count with loadedMs() instead
        float step = (float)dt * duty() / 255.f * vScale();
        deployPos += dir[DEPLOY] * step; if (seq == RT_PODS) rollRun += step;
        if ((seq == R_PODS || seq == RT_PODS_BACK) && dir[DEPLOY] < 0) { deployBackDone += step; deployBackOk = deployBackDone; }   // alone: per tick; with the drills: in full
        if (dAlone) deployOutOk = deployPos;
        if (deployPos < -podsPlay) deployPos = -podsPlay;
        float cap = seq == D_DEPLOY ? loadedMs(1, podsLoaded) : (float)tu.podsTravelMs;   // pods carrying the tail: motor time past the travel (loadedMs)
        if (deployPos > cap) deployPos = cap;
      }
      if (seq != D_DEPLOY) settlePods();
      // presses older than a minute are forgotten (signed time compares on them would turn after 24.8 days)
      for (int m = 0; m < NMOT; m++) for (int k = 0; k < 2; k++) if (pressSeen[m][k] && now - pressT[m][k] > 60000u) pressSeen[m][k] = false;
    }
    if (armed && !flight.flying() && (int32_t)(now - armT) > (int32_t)tu.armMaxMs) { armed = false; ev("arm expired (15 min without a launch)"); }

    bool run = running();
    if (!curOk) {                                     // no reading this tick: timers only, current checks wait for the next
      if (paused && now - pulseT >= 150) { endPause(); pulseT = now; }   // never hold a worm paused longer than 150 ms
      // a step timer that ends now is a normal step end: the motor stops and the sequence moves on at the next good
      // read; only the kick's limits are faults (as with a good reading)
      for (int m = 0; m < NMOT; m++) if (dir[m] && (int32_t)(now - until[m]) >= 0) {
        if (m == KICK && (seq == RT_LEG_BACK || seq == R_KICK)) { setFault(F_KICK_TIMEOUT, "leg time limit (no current reading)", now); return; }
        drive(m, 0, 0, now);
      }
      if (seqRunning() && now - seqStart > (anchoring() ? tu.autoMaxMs : tu.releaseMaxMs)) setFault(F_SEQ_TIMEOUT, "sequence time limit", now);
      return;
    }
    if (heldT(run && ma > tu.tripMa, tripOn, tripT, tu.tripHoldMs, now)) { setFault(F_OVERCURRENT, "TRIP: over current, all stopped", now); return; }
    if (heldT(run && v >= 0.f && v < tu.lowRailV, lowOn, lowT, tu.lowRailMs, now)) { setFault(F_LOW_RAIL, "LOW RAIL: motor power under 5.6 V (flat or off), all stopped", now); return; }

    for (int m = 0; m < NMOT; m++) if (dir[m] && (int32_t)(now - until[m]) >= 0) {
      if (m == KICK && seq == RT_LEG_BACK) { setFault(F_KICK_TIMEOUT, "auto: leg did not reach its fold stop", now); return; }
      if (m == KICK && seq == R_KICK) { setFault(F_KICK_TIMEOUT, "release: leg did not reach its fold stop", now); return; }
      if (!seqRunning() && now - heldStart[m] >= (inaOk ? tu.manualMaxMs : tu.manualMaxNoInaMs)) { stallLock[m] = dir[m]; capHit[m] = true; }   // hold cap reached: off until released
      drive(m, 0, 0, now);
    }

    if (seqRunning()) {
      uint32_t lim = anchoring() ? tu.autoMaxMs : tu.releaseMaxMs;
      if ((int32_t)(now - seqStart) > (int32_t)lim) { setFault(F_SEQ_TIMEOUT, "sequence time limit", now); return; }
    } else if (running()) {                           // manual: stop on stall
      int nrun = 0, ms[NMOT]; bool settled = true;
      for (int m = 0; m < NMOT; m++) if (dir[m]) { ms[nrun++] = m; if (now - motT0[m] < tu.surgeIgnoreMs) settled = false; }
      int stopMask = 0;
      if (nrun == 1) {
        if (heldT(settled && fMa > stallLim(ms[0]), manOn, manT, tu.stallHoldMs, now)) stopMask = 1 << ms[0];
      } else if (nrun == 2) {                         // pair check: pause the worm (drills are the only non-worm)
        int a = ms[0], b = ms[1], main = (a == DRILLS) ? b : a, other = (main == a) ? b : a;
        if (pairKey != main * 8 + other) { pairKey = main * 8 + other; pairReset(now); }
        needRise = false;                             // manual: often pressed straight into an end stop
        int r = pairCheck(main, other, stallLim(main), stallLim(other), now);
        if (r & 1) stopMask |= 1 << main;
        if (r & 2) stopMask |= 1 << other;
      } else {                                        // 3 or 4 at once: one stalled while the others work normally
        float sumLoad = 0, l = 1e9f;
        for (int k = 0; k < nrun; k++) sumLoad += tu.loadMa[ms[k]];
        for (int k = 0; k < nrun; k++) { float x = tu.stallMa[ms[k]] + sumLoad - tu.loadMa[ms[k]]; if (x < l) l = x; }
        if (heldT(settled && fMa > lim(l), manOn, manT, tu.stallHoldMs, now)) for (int k = 0; k < nrun; k++) stopMask |= 1 << ms[k];
      }
      if (nrun != 2 && pairKey >= 0) { pairKey = -1; endPause(); }
      if (stopMask) {
        bool kickRawOut = dir[KICK] > 0;
        // pods held up by hand until they stop by themselves: folded, whatever was counted before (also the way out of a PODS_JAM)
        if (nrun == 1 && dir[DEPLOY] < 0) { deployPos = 0 - podsPlay; deployKnown = true; podsAssumed = false; armsOnStops = 0; armsHand = false; }
        // the leg folded by hand until it stops, but the count says it is still out (it ran too far while the leg lifted the dart): the
        // count is dropped. The next AUTO or RELEASE drives it to its stop first, else KICK_JAM would come back for ever
        if (nrun == 1 && dir[KICK] < 0 && !legFolded()) kickKnown = false;
        char b[64]; int n = snprintf(b, sizeof b, "stalled:");
        for (int m = 0; m < NMOT; m++) if (stopMask & (1 << m)) { n += snprintf(b + n, sizeof b - n, " %s", motorName(m)); stallLock[m] = dir[m]; capHit[m] = false; drive(m, 0, 0, now); }
        snprintf(b + n, sizeof b - n, " at %.0f mA, stopped", ma); ev(b); manOn = false;
        if ((stopMask & (1 << KICK)) && kickRawOut && kickKnown) {   // BENCH_TEST step 5 reads kickSwingMs from this
          char t[64]; snprintf(t, sizeof t, "leg travel from folded %.0f ms (at 8.0 V)", kickRaw); ev(t);
        }
      }
    } else { manOn = false; if (pairKey >= 0) { pairKey = -1; endPause(); } }

    // a single motor drawing well under its free current: open wire, or a short that the driver's own over-current
    // protection keeps chopping (the INA219 average then reads almost nothing)
    {
      int nrun = 0, only = -1; for (int m = 0; m < NMOT; m++) if (dir[m]) { nrun++; only = m; }
      bool low = nrun == 1 && !paused && now - motT0[only] > tu.surgeIgnoreMs && fMa < tu.noCurrentFrac * lim(tu.freeMa[only]);
      if (heldT(low, lowOn2, lowT2, tu.noCurrentMs, now)) {
        char b[64]; snprintf(b, sizeof b, "%s draws no current: wire open or shorted", motorName(only));
        if (seqRunning()) { setFault(F_NO_CURRENT, b, now); return; }
        stallLock[only] = dir[only]; capHit[only] = false; drive(only, 0, 0, now); ev(b);
      }
    }

    // v4.9: the drills' own current while they screw in: how long it was like soil. Read with the pods' motor off (every tick),
    // or from the pair check's reading of the drills alone
    if ((seq == D_DEPLOY || seq == D_AFTER) && dir[DRILLS] > 0 && now - motT0[DRILLS] > tu.surgeIgnoreMs) {
      float ma = -1; uint32_t dt = 0;
      if (seq == D_AFTER || (millPause && !dir[DEPLOY])) { ma = fMa / vScale(); dt = tickDt; }
      else if (lastReadT != soilReadT) { ma = soloMa / vScale(); uint32_t d = lastReadT - soilReadT; dt = d < 600 ? d : 600; }
      soilReadT = lastReadT;
      if (ma > soilPeak) soilPeak = ma;
      if (ma >= tu.soilInMa && ma < tu.drillGuardFrac * tu.drillPairStallMa) soilLoadMs += dt;
    }

    uint32_t t = now - seqT0;
    switch (seq) {
      // ---- v4.3 righting (dart v34), see Tuning. Each step ends with its motor stopped; RT_SETTLE then reads the tilt.
      case RT_LEG_OUT: {   // leg out over the nose: the dart goes over end to end (sim leg flip)
        bool tk = tiltKnown(now);
        if (!overT && tk && tiltDeg() < tu.legOverDeg) { overT = now ? now : 1; ev("righting: going over"); }
        // a stall is its far stop (in air once the dart is over: normal) or a dart it cannot lift: either way fold it
        bool st = soloStalled(KICK, now, tu.legStallMs);
        if (st || !dir[KICK] || (overT && now - overT >= tu.legOverMs)) {
          if (!st && !overT && tk) kickKnown = false;   // time over, not lifted (a weak motor just under the stall line): the count is no travel, its first stall is the fold stop
          startLegFold(now, st ? "righting: leg stalled (its far stop or a load), folding" : "righting: leg folding");
        }
        break;
      }
      case RT_LEG_BACK:    // leg back to its fold stop (the groove floor): stall = folded
        if (soloStalled(KICK, now)) {
          // the real travel back must cover most of the travel out, else it jammed part way (it looks like the fold stop)
          if (kickKnown && kickBackOk < 0.6f * kickBackStart) { setFault(F_KICK_JAM, "auto: leg stalled before it was folded (jammed)", now); return; }
          drive(KICK, 0, 0, now); kickPos = 0; kickRaw = 0; kickKnown = kickHome = true; legAssumed = false;
          seq = RT_SETTLE; seqT0 = now; pairReset(now); ev("righting: leg folded");
        }
        break;
      case RT_PODS: {      // both pods out, drills off: the low pod rolls the dart onto its belly (sim pod roll)
        // v4.8: belly down, on a slope too (see slopeMaxDeg)
        float lim = turnedDeg(gRoll) > tu.rollTurnDeg ? tu.slopeMaxDeg : rollT0 < tu.rightAcceptDeg ? rollT0 + tu.rollRiseDeg : tu.rollLevelDeg;
        bool down = heldT(tiltKnown(now) && rollRun >= loadedMs(tu.rollHalf, true) && tiltDeg() < lim, rollOn, rollT, tu.rollHoldMs, now);
        rollUp = down && lim > tu.rollLevelDeg ? lim + 2 : 0;
        if (down || soloStalled(DEPLOY, now, tu.rollStallMs) || !dir[DEPLOY]) {
          drive(DEPLOY, 0, 0, now); rollOut = true;   // held where they are (the worm self-locks)
          seq = RT_SETTLE; seqT0 = now; pairReset(now); ev("righting: pods stopped, settling");
        }
        break;
      }
      case RT_PODS_BACK:   // a pod roll did not right it: pods back to their folded stop before the next move
        if (soloStalled(DEPLOY, now) || !dir[DEPLOY]) {
          // a stall after most of the estimated way back is the folded stop; a stall short of that, or the time limit,
          // leaves the position unknown (the next anchor then takes the first stall as the stop, as after a reset)
          bool sure = dir[DEPLOY] && (!deployKnown || deployBackOk >= 0.6f * deployBackStart);
          drive(DEPLOY, 0, 0, now); rollOut = false;
          if (sure) podsFolded(true); else deployKnown = false;
          seq = RT_SETTLE; seqT0 = now; pairReset(now); ev(sure ? "righting: pods folded" : "righting: pods stopped short (position unknown)");
        }
        break;
      case RT_SETTLE:      // still a moment, then read the tilt again (a fresh still reading, at most rightSettleMaxMs)
        if (t < tu.rightSettleMs) break;
        // still shaking or sliding: the tilt is from before that, and the filter needs about 0.3 s after it
        if ((!tiltKnown(now) || (shakeSeen && now - shakeT < tu.stillMs)) && t < tu.rightSettleMaxMs) break;
        assess(now);
        break;
      case D_DEPLOY: {  // pods swing down while the augers cut
        if (podLead) {                                // first 300 ms: deploy worm alone (open wire? already down?)
          bool low = fMa < tu.noCurrentFrac * lim(tu.freeMa[DEPLOY]);   // judged over the last 100 ms+, not one sample
          if (t < 100 || !low) leadLowOn = false; else if (!leadLowOn) { leadLowOn = true; leadLowT = now; }
          uint32_t lead = (uint32_t)(0.3f * tu.podsTravelMs);   // never as far as the tips touching the ground
          if (t < (lead < tu.podLeadMs ? lead : tu.podLeadMs)) break;
          podLead = false;
          if (leadLowOn && now - leadLowT >= 100) { setFault(F_NO_CURRENT, "deploy draws no current: wire open or shorted", now); return; }
          // no "already down" shortcut here: augers touching soil without spinning could fake it; the pair check decides
          // the pods wait where they are (tips still in the air) until the drills are at full speed
          drive(DEPLOY, 0, 0, now); drive(DRILLS, +1, tu.deployMaxMs + tu.drillAfterMaxMs, now); millPause = true; millUntil = now + tu.drillSpinMs; guardOn = false;
          pairReset(now); progT = now; progPos = deployPos;
          break;
        }
        if (deployPos - progPos >= 0.02f * tu.podsTravelMs) { progPos = deployPos; progT = now; }
        bool stuck = now - progT >= tu.millNoProgressMs;
        if (millPause) {                              // deploy held off (milling): the drills run alone, read every tick
          if (dir[DRILLS] && heldT(fMa > guardMa(), guardOn, guardT, tu.stallHoldMs, now) && now - motT0[DRILLS] > tu.surgeIgnoreMs) { depthLimit(now); break; }
          if (dir[DRILLS] && soloStalled(DRILLS, now)) { drive(DRILLS, 0, 0, now); warn |= W_DRILL_STALL; drillsStalled = true; ev("auto: drills stalled (stone?), pods carry on"); }
          if ((int32_t)(now - millUntil) < 0) break;
          millPause = false; int32_t left = (int32_t)tu.deployMaxMs - (int32_t)t;
          if (left > 0 && !stuck) { drive(DEPLOY, +1, (uint32_t)left, now); pairReset(now); break; }
          bool down = stuck && deployOutOk >= loadedMs(tu.podsStuckDownFrac, podsLoaded);
          podsDone(down, false, now);
          ev(down ? "auto: pods down (no more progress), drills finishing" : stuck ? "auto: pods stuck for 5 s (firm soil), drills finishing" : "auto: deploy time limit, drills finishing");
          break;
        }
        int r = stallPair(DEPLOY, DRILLS, now);
        if (t < tu.podsMinMs) r &= ~1;
        if (lastReadT == now && dir[DRILLS] && !deployOverPair && (bothMa - soloMa) / vScale() > tu.podsLoadedMa) podsLoaded = true;
        // deploy guard: two readings of the drills alone in a row over drillGuardFrac of their stall (dart-physics v32)
        if (dir[DRILLS] && lastReadT == now) guardHits = soloMa > guardMa() ? guardHits + 1 : 0;
        if (guardHits >= 2) { depthLimit(now); break; }
        if (r & 2) { drive(DRILLS, 0, 0, now); warn |= W_DRILL_STALL; drillsStalled = true; ev("auto: drills stalled (stone?), pods carry on"); }
        bool st = r & 1;
        // a deploy stall before most of the travel is soil, not the end stop: mill (dart-physics 7 Nov). Travel unknown
        // (after a reset): the first stall is the stop, as before
        if (st && deployKnown && deployEst < loadedMs(tu.podsDownFrac, podsLoaded) && !stuck) {
          drive(DEPLOY, 0, 0, now); millPause = true; millUntil = now + tu.millOffMs; guardOn = false;
          if (!milled) { milled = true; ev("auto: pods in soil, milling (deploy pulses, drills cutting)"); }
          break;
        }
        if (!milled && t >= plainMs()) { drive(DEPLOY, 0, 0, now); st = false; }   // no soil seen: the old 6 s limit
        if (st || !dir[DEPLOY] || stuck) {
          bool down = st || (stuck && deployOutOk >= loadedMs(tu.podsStuckDownFrac, podsLoaded));
          podsDone(down, st, now);
          ev(st ? "auto: pods down, drills finishing" : down ? "auto: pods down (no more progress), drills finishing" : stuck ? "auto: pods stuck for 5 s (firm soil), drills finishing" : "auto: deploy time limit (down or stalled), drills finishing");
        }
        break;
      }
      // ---- v5.0: the arms are on their stops; the leg swings out in front and presses the nose up, the drills get more weight
      case D_LEG_OUT: {
        if (t < tu.legWaitMs) break;
        if (!legMoved) {
          if (!tiltKnown(now)) { legBack(now, true, "leg: no tilt reading, not used"); break; }
          for (int i = 0; i < 3; i++) gL1[i] = gF[i];
          legMoved = true; drive(KICK, +1, tu.legFrontOutMs, now); ev("leg out in front: swinging"); break;
        }
        bool st = dir[KICK] && now - motT0[KICK] > tu.surgeIgnoreMs && held(fMa > stallLim(KICK), tu.legFrontStallMs, now);
        if (!st && dir[KICK]) break;
        drive(KICK, 0, 0, now); condT = 0;
        if (st && kickPos < tu.legMinTravel * tu.kickSwingMs) { warn |= W_LEG_BLOCKED; legBack(now, true, "leg blocked on the way: back"); break; }
        seq = D_LEG_SET; seqT0 = now; pairReset(now);
        break;
      }
      case D_LEG_SET: {   // at rest on the leg: how far did it turn the dart?
        if (t < tu.legWaitMs || (!tiltKnown(now) && t < tu.legSetMaxMs)) break;
        if (!tiltKnown(now)) { legBack(now, true, "leg: no tilt reading, back"); break; }
        float turned = turnedDeg(gL1);
        if (turned > tu.legTipDeg) { legBack(now, true, "leg tips the dart: back"); break; }
        if (turned < tu.legNoGroundDeg) { legBack(now, true, "leg found no ground: back"); break; }
        for (int i = 0; i < 3; i++) gL2[i] = gF[i];
        legTilt2 = legPeak = tiltDeg(); legSunkOn = false; seq = D_LEG_DRILL; seqT0 = now; pairReset(now); guardOn = false;
        drive(DRILLS, +1, tu.legDrillMs, now); ev("leg stands: drilling");
        break;
      }
      case D_LEG_DRILL: {
        if (dir[DRILLS] && heldT(fMa > guardMa(), guardOn, guardT, tu.stallHoldMs, now)) { warn |= W_DEPTH_LIMIT; legBack(now, false, "drills at the depth limit: leg back"); break; }
        if (soloStalled(DRILLS, now)) { warn |= W_DRILL_STALL; drillsStalled = true; legBack(now, false, "drills stalled: leg back"); break; }
        if (!tiltKnown(now)) { legBack(now, true, "no tilt reading: leg back first"); break; }
        float tilt = tiltDeg(), turned = turnedDeg(gL2); if (tilt > legPeak) legPeak = tilt;
        if (turned > tu.legTipDeg || tailDown(now)) { legBack(now, true, "tail down or tipping: leg back"); break; }
        bool fell = legPeak - legTilt2 >= tu.legRiseDeg && legPeak - tilt >= tu.legFallDeg;
        if (heldT((turned >= tu.legSinkDeg && tilt < legTilt2) || fell, legSunkOn, legSunkT, 500, now)) { legBack(now, true, "tail has sunk: leg back"); break; }
        if (!dir[DRILLS]) { warn |= W_LEG_NO_SINK; legBack(now, false, "time over, tail not sunk: leg back"); }
        break;
      }
      case D_LEG_BACK:    // as RT_LEG_BACK, but a jam is a warning, not a fault: the drills finish all the same
        if (soloStalled(KICK, now)) {
          if (kickBackStart > 0 && kickBackOk < 0.6f * kickBackStart) { warn |= W_LEG_JAM; kickKnown = false; ev("leg jammed on the way back"); }
          else { kickPos = 0; kickRaw = 0; kickKnown = kickHome = true; legAssumed = false; }
          legIsBack(now);
        } else if (!dir[KICK]) { warn |= W_LEG_JAM; kickKnown = false; ev("leg did not reach its fold stop"); legIsBack(now); }
        break;
      case D_AFTER:   // the pods are down; the screws pull the tail back down onto the ground (tilt), then stop
        if (dir[DRILLS] && heldT(fMa > guardMa(), guardOn, guardT, tu.stallHoldMs, now)) { depthLimit(now); break; }   // the same guard as while the pods went down
        if (soloStalled(DRILLS, now)) { drive(DRILLS, 0, 0, now); warn |= W_DRILL_STALL; ev("auto: drills stalled (full depth or stone)"); }
        if (dir[DRILLS] && heldT(tailDown(now), tailOn, tailT, tu.tailHoldMs, now) && t >= tu.drillAfterMs) drive(DRILLS, 0, 0, now);
        if (!dir[DRILLS]) anchored(now, "auto: anchored, holding (worms self-lock)");
        break;
      // release = the anchor sequence backwards: drills unscrew, pods lift with drills still unscrewing (then the leg to
      // its fold stop, only if it is not known folded)
      case R_DRILL:
        // drills that stall unscrewing are rocked: in for rockInMs, then out again (unscrewing needs about 1.3 x the
        // install torque, dart-physics 7 Nov); DRILL_JAM after rockMax rocks
        if (rocking) { if (!dir[DRILLS]) { rocking = false; condT = 0; drive(DRILLS, -1, tu.drillLeadMs, now); } break; }
        if (soloStalled(DRILLS, now)) {
          if (rocks >= tu.rockMax) { setFault(F_DRILL_JAM, "release: drills jammed (rocked 5 times)", now); return; }
          rocks++; rocking = true; condT = 0; drive(DRILLS, +1, tu.rockInMs, now);
          if (rocks == 1) ev("release: drills stuck, rocking them (in 0.3 s, out again)");
          break;
        }
        // the augers may still be threaded in soil: the drills keep unscrewing while the pods lift (no deploy-alone lead)
        if (!dir[DRILLS]) { drive(DRILLS, -1, tu.deployMaxMs, now); drive(DEPLOY, -1, tu.deployMaxMs, now); seq = R_PODS; seqT0 = now; pairReset(now); settlePods(); deployBackStart = deployPos; deployBackDone = deployBackOk = 0; progT = now; progPos = 0; milled = false; ev("release: pods up, drills still out"); }
        break;
      case R_PODS: {
        bool sure = deployKnown && !podsAssumed;      // else (after any restart) the way back is not known: the whole swing at most
        if (deployBackOk - progPos >= 0.02f * tu.podsTravelMs) { progPos = deployBackOk; progT = now; }
        bool stuck = now - progT >= tu.millNoProgressMs;
        if (millPause) {                              // milling up: deploy paused while the drills unscrew a little
          if ((int32_t)(now - millUntil) < 0) break;
          millPause = false;
          if (stuck && sure && !mostlyBack(sure)) { setFault(F_PODS_JAM, "release: pods made no progress for 5 s (jammed)", now); return; }
          if (stuck) { warn |= W_PODS_LIMIT; drive(DRILLS, 0, 0, now); releaseLeg(now, "release: pods stopped, up or stuck (look)"); break; }
          int32_t left = (int32_t)tu.deployMaxMs - (int32_t)t;
          if (left > 0) { drive(DEPLOY, -1, (uint32_t)left, now); pairReset(now); break; }
          warn |= W_PODS_LIMIT; drive(DRILLS, 0, 0, now); releaseLeg(now, "release: pods time limit (stowed or stalled)");
          break;
        }
        // the drills keep unscrewing for the first second, then stop: the pods finish alone, read every tick, so their
        // travel and their stop are exact (a jam part way up is told from the stowed stop)
        if (dir[DRILLS] && t >= tu.podsWithDrillsMs && hitsOther == 0) { drive(DRILLS, 0, 0, now); pairReset(now); }   // not while a drill jam reading is pending
        int r = stallPair(DEPLOY, DRILLS, now);
        if (t < tu.podsMinMs) r &= ~1;
        if (r & 2) { setFault(F_DRILL_JAM, "release: drills jammed", now); return; }
        if ((r & 1) || !dir[DEPLOY]) {
          bool st = r & 1; if (!st) warn |= W_PODS_LIMIT;
          // a stall before the pods came most of the way back: the soil still holds the augers (mill them up), and a
          // jam once no progress is made for millNoProgressMs
          if (st && deployBackOk < 0.6f * (sure ? deployBackStart : (float)tu.podsTravelMs)) {
            if (stuck && (!sure || mostlyBack(sure))) { warn |= W_PODS_LIMIT; drive(DEPLOY, 0, 0, now); drive(DRILLS, 0, 0, now); releaseLeg(now, "release: pods stopped, up or stuck (look)"); break; }
            if (stuck) { setFault(F_PODS_JAM, "release: pods stalled before they were up (jammed)", now); return; }
            drive(DEPLOY, 0, 0, now); drive(DRILLS, -1, tu.millOffMs, now); millPause = true; millUntil = now + tu.millOffMs;
            podsExact = false;                        // (the way back is not a clean measurement any more)
            if (!milled) { milled = true; ev("release: pods held in soil, milling up (drills unscrew)"); }
            break;
          }
          drive(DEPLOY, 0, 0, now); drive(DRILLS, 0, 0, now); releaseLeg(now, st ? "release: pods up" : "release: pods time limit (stowed or stalled)");
        }
        break;
      }
      case R_KICK:         // the leg was not known folded: back to its fold stop (the anchor always leaves it folded)
        if (t >= tu.kickBackMinMs && soloStalled(KICK, now)) {
          // the real travel back must cover most of the travel out, else it jammed part way (it looks like the fold stop)
          if (kickKnown && kickBackStart > 0.2f * tu.kickSwingMs && kickBackOk < 0.6f * kickBackStart) { setFault(F_KICK_JAM, "release: leg stalled before it was folded (jammed)", now); return; }
          stopAll(now); kickPos = 0; kickRaw = 0; kickKnown = kickHome = true; legAssumed = false; released(now);
        }
        break;
      default: break;
    }
  }

  int status(char* buf, int n, float roll, float pitch, uint32_t now, float railV = -1, const char* reset = "") const {
    char tl[16] = "null", td[16] = "null";
    if (flight.launched) snprintf(tl, sizeof tl, "%lu", (unsigned long)flight.tLaunch);
    if (flight.st == Flight::LANDED) snprintf(td, sizeof td, "%lu", (unsigned long)flight.tLand);
    char wl[160] = ""; int k = 0;
    for (int b = 0; b < W_NBITS; b++) if (warn & (1 << b)) k += snprintf(wl + k, sizeof wl - k, "%s\"%s\"", k ? "," : "", warnName(b));
    float rg = 0, pg = 0; if (noseKnown() && orient(now) != O_UNKNOWN) rollPitch(rg, pg);   // body roll / pitch from gravity
    return snprintf(buf, n, "{\"fw\":\"%s\",\"t_ms\":%lu,\"phase\":\"%s\",\"fault\":%s%s%s,\"rail_V\":%.2f,\"current_mA\":%.0f,\"peak_mA\":%.0f,\"speed\":%d,"
                    "\"motors\":{\"deploy\":%d,\"kick\":%d,\"drills\":%d,\"foot\":%d},\"seq\":\"%s\",\"armed\":%s,\"auto_on_landing\":%s,\"landed\":%s,"
                    "\"roll\":%.1f,\"pitch\":%.1f,\"accel_g\":%.2f,\"peak_g\":%.2f,\"ina_ok\":%s,\"imu_ok\":%s,\"t_launch_ms\":%s,\"t_land_ms\":%s,\"log_frozen\":%s,"
                    "\"reset\":\"%s\",\"arms_on_stops\":%s,\"warnings\":[%s],\"video\":%s,\"batt\":\"%s\",\"batt_V\":%.2f,\"orient\":\"%s\",\"tilt_deg\":%.0f,\"roll_g\":%.0f,\"pitch_g\":%.0f,\"soil_mA\":%.0f,\"moving\":%s,\"ground\":%s,\"ground_why\":\"%s\",\"leg_front\":%s,\"rest_s\":%lu,\"restarted_in_flight\":%s,\"link_stopped\":%s%s%s,\"event\":\"%s\"}",
                    FW_VERSION, (unsigned long)now, phaseName(phase()), fault ? "\"" : "", fault ? faultName(fault) : "null", fault ? "\"" : "",
                    fin(railV >= 0 ? railV : (io.rail_V ? io.rail_V() : -1.f)), fin(lastMa), fin(peakMa), spd, dir[0], dir[1], dir[2], dir[3], seqName(seq),
                    armed ? "true" : "false", autoOnLanding ? "true" : "false", landed ? "true" : "false", fin(roll), fin(pitch), fin(accG), fin(peakG),
                    inaOk ? "true" : "false", imuOk ? "true" : "false", tl, td, log.frozen ? "true" : "false", reset, armsOnStops < 0 ? "null" : armsOnStops ? "true" : "false", wl,
                    video ? "true" : "false", battName(batt), fin(battV), orientName(orient(now)), orient(now) == O_UNKNOWN ? 0.f : fin(tiltDeg()), fin(rg), fin(pg), fin(soilMa), moving ? "true" : "false",
                    groundName(seq == DONE ? ground : G_NONE), seq == DONE ? groundWhy : "",
                    tu.legFront ? "true" : "false", (unsigned long)((restLeftMs + 999) / 1000), restartedInFlight ? "true" : "false",
                    linkStopped ? "\"" : "", linkStopped ? linkStopped : "null", linkStopped ? "\"" : "", lastEvent);
  }
};

}  // namespace kedge
