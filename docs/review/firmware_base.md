# Review of the base program, base-3.0.6

Independent safety review, 23 December 2026, of commit 8c41037. Everything here comes from the program itself (`firmware/base/grappstar_base`), compiled on a PC against
a model of the machine written new from `base/spec/D51.md` (`firmware_base_tests/plant.h`). **Nothing was tried on a real board or a real launcher.** Times and angles
are the model's; with the real motor they will differ.

Run it again: `bash docs/review/firmware_base_tests/run.sh` (about a minute). Line numbers without a file name are in `base_logic.h`. "Gear" is the angle of the big gear:
0 at rest, full draw 424.8, the shot at 431.9.

## Findings

| No. | Severity | Where | What happens, step by step | Effect | Fix |
|---|---|---|---|---|---|
| 1 | **HURTS** | 1051, 1070 | One spring, a normal draw. 53.1 s `fire`. 54.1 s the wire of `SW_HOME` is pinched and reads closed. 54.12 s the base says `FIRED`, runs on, 55.28 s `RESET ok:true`, `IDLE`, `REST`. The gear stands at 411, the dart is in, 21 degrees before the shot. 44 of 120 tries (`t15`) | The base reports an empty launcher and it is loaded. BENCH_TEST says "wait for `RESET` before anyone goes near". With 2 or 3 springs it also says `FIRED`, but then stops with a fault | `11_false_fired` |
| 2 | **HURTS** | 978, 986 | One spring (or rubber bands), first draw after a first start or after `cal rest`. The lever of `SW_HOME` sticks and lets go only at gear 132 to 188. 0.2 s `cock`; the count starts at 13.5 there, far behind the truth; 56.1 s **the shot, in the middle of `cock`** (`t1`: 112 of 610 tries) | A shot without `arm` and `fire`, while people still walk about. The random search found it too, 3 times | `1_sticky_home` |
| 3 | **HURTS** | 852 to 859, 541 | One spring, `SW_HOME` wire broken. 53.1 s `fire`, 82.5 s the dart flies, no `FIRED`, the base goes on drawing. 142.5 s `stop`, then `cock`: `READY`, `"seated":true`. `arm` and `fire` are accepted: **a shot with an empty launcher**, 15 of 15 when `stop` comes 40 s or more after the shot (`t14`). When `stop` comes earlier, the second `fire` is accepted too and draws the empty launcher again | PROTOCOL.md section 10 and HAZARD_ANALYSIS.md say this was closed in 3.0.5. It is closed only when the fault comes first, not after `stop`, and `stop` is what BENCH_TEST part B step 4 tells people to press | `4_stop_in_a_fire` |
| 4 | **HURTS** | 1090 to 1133 (only a tow looks at `SW_HOME`, 1107) | The two motor wires put back the wrong way round (after CALIBRATION section 2). CALIBRATION 3b: `reel` duty 1, `max_n` 50. BACKWARD now draws the launcher: **empty shot after 5.5 s with one spring, 6.0 s with two** (`t5`). Three springs: `LIMIT` at gear 138, the base says `IDLE`, `REST`; the sheet says "once more": 288, 303, 316, 327, 336. `retrieve` and `jog` -1 draw it too (`t4`) | A shot from a winding command; a drawn launcher reported as at rest | `5_motor_wires` |
| 5 | **HURTS** | 762, 810 | 2 s after `fire` a person types `stop` (or `"STOP"`, a missing `}`, curly quotes, or the host died in the middle of a line and the next `stop` is glued to the rest). Answer `BAD_JSON` or `UNKNOWN_CMD`, **the dart flies 11 s later**, 6 of 6 (`t10`) | "stop: never refused" is not true for a hurried person. On the Jetson console a bare `stop` is right, so people learn it | `8_stop_as_typed` |
| 6 | **HURTS** | 988, 669 | `SW_HOME` closed for good. (a) One spring: first `cock` ends after 4.8 s with "carriage **not drawn**", phase `REST`, and the gear is at 191 (about 11 cm drawn). (b) If `SW_SEATED` is closed too (both stand-in jumpers of BENCH_TEST part 1 left on): `clear`, `cock` twice more: the shot, in a `cock`. (c) `require_seated` false and `jog` 1, 800 ms, as for freeing the drum: empty shot after 13, 14, 17 jogs with 1, 2, 3 springs, no fault (`t2`) | The message sends a hand to a loaded launcher. PROTOCOL.md 233: "A `jog` never draws the launcher" is false with this contact | `2_home_stuck_closed` |
| 7 | **BREAKS** | 1059 | Two or three springs, power cut in the draw, `SW_HOME` broken. `cock`, `cal seated`, `arm`, `fire`: the dart flies after 12 to 15 s, then the base **draws the empty launcher again up to gear 397**, until 120 s are over. 38 of 120 tries (`t3`) | A second draw nobody expects, 35 degrees before an empty shot. No second shot in 360 tries. (One spring does it always; BENCH_TEST warns of that. This patch does not cure one spring) | `3_second_draw` |
| 8 | **BREAKS** | config.h:50, 461, 497 | The current wire comes off (reads 0). `tow max_n 10`, line 5 m: the motor pulls until it stalls, **52 N**, fault after 26 s. `retrieve` in the last 1.5 m: 41 N instead of 20. The check "motor on but no current" only works from duty 110, these pulls run at 70 to 89. A constant 50 mV at the pin (0.6 A) is accepted at rest: `retrieve` pulls **146 N** (`t7`) | Pull over the limit of 50 N, with the dart held; the winch is reckoned for 75 N | `7_current_reading` (a constant 10 mV still gets through: 52 to 68 N) |
| 9 | **BREAKS** | 1012 | Healthy machine, power cut in the draw, `cock` to `READY`, then `stop` and `cock`: the tight line is wound tighter, 37 N instead of 8 (`t12`), in one search run over 55 N. With a dead `SW_INDEX` it ends in "wiper over 5.0 A" at every `cock`, and `READY` never comes (4 search runs) | Dart, line and yoke pulled against each other; a drawn launcher that cannot be made ready | `10_tight_line` |
| 10 | **STUCK** | 863 to 869, 296, 316, 353 | **First day.** BENCH_TEST part 1 step 7 brings "SW_INDEX edge overdue", as it should. Step 8: touch the wire, `clear`, jog. If the touch comes more than about 0.3 s after the stop it is ignored: **every jog the same way faults again after 10 ms**, for ever. CALIBRATION section 2 step 2 hits the same wall. In the finished base, dart out on the line, after two tries with a loose plug and the plug back on: `retrieve`, `tow`, `creep` fault after 10 ms, `jog` 1 and `cock` are refused (`t13`) | The sheet's own way on does not work. Way out today: the RST button, or a jog the other way | `6_clear_edge_overdue` |
| 11 | **STUCK** | 513, 590 | `SW_SEATED` sticks closed after a shot. `retrieve` answers `SEATED` at once and sets `line_m` 0 with the dart 5 m away. `cock` is accepted: 79 s later three springs are drawn with no dart, `arm` says `NOT_SEATED` (`t8`) | A loaded, empty launcher that only a shot can empty: somebody must put a dart into it, or shoot it empty | `9_seated_stuck` |
| 12 | **STUCK** | CALIBRATION.md:70, 670 | "Free the drum" (`jog` 1, 800 ms, "once more with 300") before each pull of CALIBRATION section 4. Each one also moves the big gear on. With the motor as in the params the first tooth takes the sled at the 3rd time (800 + 300), with a 20 % faster one at the 2nd; with 800 alone from the 4th (faster motor) to never (`t6`). Section 4 asks for about 6 | Springs on, dart out, launcher drawn a little: `tow`, `retrieve`, `cal rest` are refused. Only a full draw and a shot ends it | `optional_jog_by_angle`: stops when the drum is free. It changes what ten project checks expect of a jog |
| 13 | **STUCK** | 512, 471 | `stop` just after the first tooth while the lever of `SW_HOME` still sticks; it lets go 5 s later. `cock`, `cal rest`, `jog` 1: `SWITCH_DISAGREE`; `cal seated`, `arm`: `NOT_COCKED` (`t19`) | No command gets out of it. Pulling the USB plug does: then `cock`, `cal seated`, `arm`, `fire` | One line in PROTOCOL.md, table of `cock`: "`SWITCH_DISAGREE` at rest and the carriage is a little drawn: USB plug out and in" |
| 14 | SMALL | 1092 | `SW_SEATED` touches for 25 ms in a `retrieve`, dart 3 m away: `SEATED`, `line_m` 0. The next `retrieve` gives up after 85 s, 1.4 m away (`t8`) | False "dart is home" | Ask for 150 ms closed |
| 15 | SMALL | 54 | `faultWhy` holds 47 letters: `status` shows "carriage not drawn (SW_HOME still closed): rack" | Cut text | `char faultWhy[64]` |
| 16 | SMALL | D51.md:137, PROTOCOL.md:215 | Both say `SW_HOME` opens at about 9 degrees, params and program say 13.5. `get params` answers 1.10.0-D51, the papers say 1.11.0 | Confusing | Correct the two lines; raise the version in `params.py` |
| 17 | SMALL | WIRING.md section 2 | The sheet allows 680 R and says the driver sends up to 7 mA in a fault: 7 mA x 680 R = 4.8 V at a 3.3 V pin. The 1 k in the same path does not lower that (the driver pushes a current) | Pin over its rating while the driver is in fault | 470 R (3.3 V) and `amps_per_volt` 18.1 |

## The patches

Files in `firmware_base_tests/patches/`; from the repository folder `git apply docs/review/firmware_base_tests/patches/NAME.patch`. Each was built and run alone: the finding is gone in my test (except where
the table says otherwise) and the project's own 612 checks pass, with two exceptions:

- `4_stop_in_a_fire`: 605 of 612. Seven checks expect that a fire stopped near full draw may go on without anybody looking. With the patch it needs `cal seated` first. That is the point of it.
- `optional_jog_by_angle`: 602 of 612, see No. 12.

Numbers 1 to 11 also apply one after the other: 605 of 612 (the same seven). Together with the optional one the project's fuzz (60 seeds) finds nothing the firmware does wrong, and the sketch compiles.
A side effect of `9_seated_stuck`: a dart put in while the lever was stuck must be taken out and put in once more.

`1_sticky_home`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -977,3 +977,3 @@
       if (cockKnown && fabsf(at - c.homeOpenDeg) > c.homeWinDeg) { cockKnown = false; phase = PH_COCKED; raise(F_SWITCH_DISAGREE, "SW_HOME opened at the wrong angle"); return true; }
-      m.setCock(c.homeOpenDeg + since); cockKnown = true; zeroFresh = true; phase = PH_COCKING; segCock0 = 0; dirty = true;
+      m.setCock(c.homeOpenDeg + since + (!cockKnown && weak() && at > 100 ? at : 0)); cockKnown = true; zeroFresh = true; phase = PH_COCKING; segCock0 = 0; dirty = true;
       return true;
```

`2_home_stuck_closed`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -987,2 +987,4 @@
                           : m.cock - segCock0 > c.cycleDeg - c.releaseDeg + c.homeOpenDeg + c.homeWinDeg + c.notDrawnExtraDeg;
+    if (state == S_JOG && m.cock > 60) late = true;                        // jogs only free the drum
+    if (late && (weak() || state == S_JOG)) { phase = PH_COCKED; cockKnown = false; slackUnknown(); raise(F_SWITCH_DISAGREE, "SW_HOME never opened: may be DRAWN, look"); return true; }
     if (late) { raise(F_BAD_STATE, "carriage not drawn (SW_HOME still closed): rack not engaged"); return true; }
```

`3_second_draw`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -565,3 +565,3 @@
     if (weak()) cockKnown = false;                            // full draw cannot be felt: step by step until the carriage flies
-    phase = PH_FIRING; homeReopenT = 0; steps = 0; resetEnd = false; lostT = 0;
+    phase = PH_FIRING; homeReopenT = 0; steps = noLoadN = 0; resetEnd = false; lostT = 0;
     plateau = cockKnown && m.cock >= c.fireStopDeg - 1; plateauFelt = false;
@@ -1046,2 +1046,3 @@
   // than one cock step of loose line, and each is wound in, until SW_HOME says the carriage flew
+  int noLoadN = 0;                                           // fire: steps in a row without the spring
   bool resetEnd = false, plateauFelt = false; uint32_t lostT = 0, loadT = 0;
@@ -1058,3 +1059,4 @@
       // a whole step past full draw without feeling the spring: it has let go. SW_HOME should say so any moment
-      if (step && isnan(feltAt) && (plateauFelt || (cockKnown && m.cock > c.releaseDeg))) { w.halt(now, io.wiper); if (!lostT) lostT = now; return; }
+      if (!isnan(feltAt)) noLoadN = 0; else if (step && !weak()) noLoadN++;
+      if (step && isnan(feltAt) && (noLoadN >= 4 || plateauFelt || (cockKnown && m.cock > c.releaseDeg))) { w.halt(now, io.wiper); if (!lostT) lostT = now; return; }
       if (loadDrop) { plateau = plateauFelt = true; w.halt(now, io.wiper); m.setCock(c.fireStopDeg); cockKnown = true; }   // full draw, felt
```

`4_stop_in_a_fire`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -855,2 +855,3 @@
     if (state != S_FAULT) {
+      if (phase == PH_FIRING && (plateauFelt || m.cock >= c.fullDrawDeg)) seatedAtCock = false;   // it may have flown unseen: look, then "cal seated"
       if (was != S_IDLE) evAborted(STATE_NAME[was], estop ? "estop" : "stop");
```

`5_motor_wires`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -476,2 +476,5 @@
     }
+    // the carriage leaves its stop while the motor should only wind: the motor wires are swapped, it draws the launcher
+    if (phase == PH_REST && w.running() && w.outDir == c.reelDir && fitted(SW_HOME) && !closed(SW_HOME) && (state == S_REEL || state == S_RETRIEVE || state == S_JOG)) {
+      phase = PH_COCKED; cockKnown = false; slackUnknown(); raise(F_SWITCH_DISAGREE, "SW_HOME opened while winding: motor wires?"); return; }
     // SW_HOME closing while the count says drawn and no fire runs: the spring cannot let go by itself (worm and
```

`6_clear_edge_overdue`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -867,2 +867,3 @@
     if (fault == F_SWITCH_DISAGREE && (phase == PH_COCKING || phase == PH_COCKED) && closed(SW_HOME)) return "STILL_PRESENT";   // cal rest after checking by eye
+    if (fault == F_ANGLE_SENSOR) { predDeg = modelDeg = loadDeg = 0; blindRuns = 0; idxOverdue = false; }   // the next run starts counting anew
     w.clearLatches(); fault = F_NONE; faultWhy[0] = 0; state = S_IDLE; stT = now;
```

`7_current_reading`

```diff
--- a/firmware/base/grappstar_base/config.h
+++ b/firmware/base/grappstar_base/config.h
@@ -49,3 +49,3 @@
   // the current wire: a stopped motor that "draws" current, or a running one that draws none, means the reading is wrong
-  float idleMaxA = 2.5f, runMinA = 0.25f; uint32_t runMinMs = 400; int runMinDuty = 110;
+  float idleMaxA = 0.5f, runMinA = 0.25f; uint32_t runMinMs = 400; int runMinDuty = 60;
```

`8_stop_as_typed`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -760,2 +760,5 @@
     JObj o;
+    bool good = len <= JSON_MAX_LINE && jsonParse(line, len, &o); const char* w0 = nullptr;
+    if (!good || (o.str("cmd", &w0) && (w0[0] == 'S' || w0[0] == 's'))) for (int i = 0; i + 4 <= len; i++)   // a "stop" that is not perfect still stops
+      if ((line[i] | 32) == 's' && (line[i + 1] | 32) == 't' && (line[i + 2] | 32) == 'o' && (line[i + 3] | 32) == 'p') { if (!good || strcmp(w0, "set")) cmdStop(false); break; }
     if (len > JSON_MAX_LINE) { snprintf(rep, cap, "{\"id\":null,\"ok\":false,\"err\":\"TOO_LONG\"}"); return; }
```

`9_seated_stuck`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -59,2 +59,3 @@
   bool takenUp = false, taut = false;             // READY: the slack is wound in (taut: the take-up felt the line)
+  bool seatFree = true;                            // SW_SEATED was open since the last shot
   bool seatedAtCock = false;                       // SW_SEATED was closed when this cock started (it only reads at HOME)
@@ -467,2 +468,3 @@
     } else lowRun = false;
+    if (!closed(SW_SEATED)) seatFree = true;
     if (tokenLive && now - tokenT > c.armMs) { tokenLive = false; tokenExpired = true; }
@@ -512,3 +514,3 @@
       if (!home) return "SWITCH_DISAGREE";                    // at rest the carriage is home
-      if (!closed(SW_SEATED)) if (const char* e = noDart()) return e;
+      if (!closed(SW_SEATED) || !seatFree) if (const char* e = noDart()) return e;   // (closed ever since the shot: the lever is stuck)
       seatedAtCock = closed(SW_SEATED); m.setSlack(0); lostMm = 0; if (weak()) applySprings();
@@ -589,2 +591,3 @@
       if (!closed(SW_HOME)) return "NOT_AT_REST";             // the dart seats into the carriage at HOME only
+      if (closed(SW_SEATED) && lineKnown && lineM > c.seatSlowM) return "SWITCH_DISAGREE";   // the line is out: a stuck lever (or set line_m 0)
       if (closed(SW_SEATED)) { if (state == S_HOLD) state = S_IDLE; evSeated(); return nullptr; }
@@ -1084,3 +1087,3 @@
     float since = m.dir == c.cockDir ? sinceEdge(SW_HOME, c.cockDir) : 0, at = m.cock - since; bool known = cockKnown;
-    releaseT = now; phase = PH_RESETTING; lineKnown = false; takenUp = false; taut = false; seatedAtCock = false;
+    seatFree = false; releaseT = now; phase = PH_RESETTING; lineKnown = false; takenUp = false; taut = false; seatedAtCock = false;
     m.setCock(c.releaseDeg + since); m.setSlack(0); cockKnown = true; zeroFresh = true;
```

`10_tight_line`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -1011,3 +1011,3 @@
     w.halt(now, io.wiper); taut = tight;
-    float rest = fmaxf(m.slack0 - mm, 0); m.slackMm = tight ? fminf(rest, 5.f) : 0;   // tight early: the rest may still hang somewhere, the next take-up looks for it
+    float rest = fmaxf(m.slack0 - mm, 0); m.slackMm = tight && slackSure ? fminf(rest, 5.f) : 0;   // tight early: the rest may still hang somewhere, the next take-up looks for it
     if (tight && slackSure) lostMm += rubs && hardN < 2 ? m.slack0 : rest - m.slackMm;   // (something rubs hard: that "tight" says nothing)
```

`11_false_fired`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -564,2 +564,3 @@
     if (const char* e = fireCheck()) return e;
+    fireKnown = cockKnown;
     if (weak()) cockKnown = false;                            // full draw cannot be felt: step by step until the carriage flies
@@ -1047,2 +1048,3 @@
   bool resetEnd = false, plateauFelt = false; uint32_t lostT = 0, loadT = 0;
+  bool fireKnown = false;                                    // the count was known when the fire began
   void tickFire() {
@@ -1050,2 +1052,4 @@
     if (phase == PH_FIRING) {
+      // the count runs ahead of the truth: before it has reached the release nothing can have flown, the contact lies
+      if (rose(SW_HOME) && fireKnown && m.cock < c.releaseDeg - 5) { raise(F_SWITCH_DISAGREE, "SW_HOME closed while cocked"); return; }
       if (rose(SW_HOME)) { released(); return; }                // the last tooth let the rack go: carriage home = shot
@@ -1069,3 +1073,3 @@
       // after a shot the big gear turns freely: a motor that still pulls means SW_HOME closed without a shot
-      if (w.running() && now - releaseT > 100 && w.amps - inertA - freeFwd > c.resetLoadA) {
+      if (w.running() && now - releaseT > 100 && w.amps - inertA - freeFwd > (weak() ? 0.6f : c.resetLoadA)) {
         if (!loadT) loadT = now; else if (now - loadT >= 100) { raise(F_SWITCH_DISAGREE, "SW_HOME closed but the spring still pulls"); return; }
```

`optional_jog_by_angle`

```diff
--- a/firmware/base/grappstar_base/base_logic.h
+++ b/firmware/base/grappstar_base/base_logic.h
@@ -1162,2 +1162,4 @@
       w.want(c.cockDir, forwardDuty(false));
+      // the drum is free once the play is used up: stop there, or every jog moves the big gear on, towards the first tooth
+      if (segRuns() && phase == PH_REST && m.leadKnown && m.lead + coast() >= m.play) jogUntil = now;
       if (segRuns() && fromRest()) {
```

## What I tried and could not break

| Tried | How often | Result |
|---|---|---|
| `stop` at every moment of a draw and a fire, 1 to 3 springs, half of them with the 49 day clock rolling over (`t9`) | 3750 stops | motor off at the next tick every time, shaft runs on 2.8 degrees at most, no dart flew after the stop |
| `cock`, `arm`, `fire` after such a stop | 484 | one clean shot each, none in the `cock`, none empty |
| Board restarts at every moment of draw and fire, every 250 ms (`t18`) | 1020 | never moves by itself, never says `REST` while drawn, the way out of PROTOCOL.md section 9 works every time |
| Garbled command lines at a launcher that is `READY` (`t16`), also with the address and undefined behaviour checkers | 600,000, twice | no fire, no shot, no broken reply, no memory error |
| `fire` twice, repeated after a stop, 3.1 s after `arm` | each once | `NOT_ARMED`, `NOT_ARMED`, `TOKEN_EXPIRED` |
| Sticky `SW_HOME` with 2 or 3 springs, or with the angle known | 1830 draws | no shot in a draw |
| Pull with a right current reading, 10 to 40 N, soft and stiff lines (`t7`) | 48 tows | at most 0.8 N over the order; `retrieve` against a jammed dart 24.7 N at most (order 20) |
| Swapped or inverted contacts from the first start (`t17`) | 15 machines | no shot outside `fire`; swapped `SW_HOME` and `SW_SEATED`: it shoots and does not see it (as No. 3 and 7) |
| Random search: random machines, one broken thing, honest person, power cuts (`t11`) | 960 runs, 57,600 commands, 347 hours, 2667 fires, 1569 shots, 2255 power cuts | besides the findings above: 1 shot outside `fire`, which was an ordered one: my power cut came 0.1 s after the release |

**The Arduino file** against the wiring sheet, the ESP32-S3 datasheet and the built program (esp32 core 4.0.0, no warnings; the README asks for 3.3.x, not tried):

- Pins 1, 2, 4, 5, 6, 7, 21, 40, 41 agree with WIRING.md. None is a strapping pin (0, 3, 45, 46). At power-up pins 1 to 7 have a 60 us **low** glitch only (datasheet table 2-2), so the driver stays off; the 10 k pull-downs hold both enables low until `setup()`.
- PWM 20 kHz, 8 bit. Both enables go low 0.5 s after a stop.
- Watchdog 600 ms with a panic. The function that switches the enables off is linked in, lies in RAM and writes the two registers directly. The brown-out detector is on.

## Doubts (not made to happen)

- **Three seconds for the token.** BENCH_TEST part B step 4 by hand: send `arm`, find the six digits between ten telemetry lines a second, type them and send, in 3 s. The program refuses at 3.1 s (tried). Whether a person can do it in the Arduino Serial Monitor, which has one input line, I could not try. If not, the first launcher stands drawn on the first shooting day. `python3 -m grappstar base` has a command that does it in one go; the sheet could name it.
- The current scale of the driver board before CALIBRATION section 2: if it reads 60 % of the truth, a 25 N tow pulls 58 N in my model. The sheet orders the calibration before any spring; the program does not check that it was done.
- A crash while the flash is being written: the handler that calls `onPanic` lies in flash. The motor stands still at those moments, so I see no way for it to matter.
- My model guesses how stiff the line is in the launcher (4 N per mm). The newtons of No. 9 hang on that, the fact does not.
- Not checked: the Jetson program, a real ESP32, the BTS7960's own datasheet.
