# KEDGE dart: what can go wrong (firmware v5.2, dart v37)

What can break, what the dart notices, what it does by itself, and what you or the Jetson should do. Limits are from
`kedge_dart/kedge_logic.h` (`struct Tuning`, `struct Flight`); currents are at 8.0 V. "Tested" says where:
`logic` = `test/test_logic.cpp`, `fuzz` = `test/fuzz_logic.cpp`, `sim` = the real sketch in `sim/`, `code` = read only,
`no` = depends on the part, not tested.

A fault stays on (phase `FAULT`, everything off, disarmed) until `/stop`, `/auto`, `/release` or `/arm`.

## Motors and drivers

| What | The dart notices | The dart does | You do | Tested |
|---|---|---|---|---|
| The motor turns, but its current reads nothing: wire 9 on VIN-, or solder between VIN- and VIN+ of the INA219 | the same rule as the next line, 0.8 s after the start. A bridge of about 0.1 ohm or more (a very thin hair) slips through: a free motor then reads 12 to 20 mA in place of 20 to 30, and a blocked motor is not felt | the same event `... draws no current: wire open or shorted`, although the shaft turned | plug out, look between the two holes. Not a wire of the motor | logic, sim with `harness_check/shunt_bridge.py` |
| A wire to the pods or the leg is open, or shorted | that motor alone draws under 40 % of its free current for 0.5 s (pods: 0.1 s of the first 0.3 s of the anchor) | by hand: motor off, event `... draws no current`; in a sequence: fault `NO_CURRENT` | plug out, check the two wires | logic, sim |
| The wire pair to both drills is open | the drills alone in `drills finishing` | `NO_CURRENT` | as above. The pods are already down | logic |
| **One** drill is dead or turns the wrong way | nothing: both share one wire pair and one reading | goes on; the anchor may end with `tail_up` | watch both screws before the first shot of the day (BENCH_TEST step 4): free current about half | no |
| Pods wired the wrong way round | nothing (a stall at the wrong stop) | `ANCHORED`, warning `pods_time_limit` or `tail_up` | BENCH_TEST step 3 | logic |
| Pods stuck while going down (stone, firm soil) | stall before 85 % of the swing | pushes in pulses while the drills cut; 5 s without progress ends the step with the warning `pods_time_limit`; `arms_on_stops` is then false or null | pull gently: a hard pull loads the small gear of the arm motor, not the printed stops. Better: release and fire again | logic, fuzz, sim |
| A pod slipped on its motor shaft in a hard landing (it hangs up to 16 deg low; the printed coupler's hole is worn on one side) | nothing at once; the way back up then takes longer than the way down did | goes on: the worn side only matters for folding. The count allows for it after the next release | hold `!` until the pods stop. If one stays low: print its coupler again (`coupler_L` / `coupler_R`, plate B) | logic, fuzz |
| Screws do not bite: the tail stays in the air | tilt still over 5 deg when the drills are done | warning `tail_up` | release, damper or softer ground, gentle pull | logic, fuzz, sim |
| Drills loaded over 67 % of their stall | drill pair read alone | stops there: `ANCHORED`, warning `depth_limited` (so they can still come out); `arms_on_stops` false when the arms were still on the way | gentle pull test | logic, fuzz, sim |
| Drills stuck while unscrewing | stall | rocks them in and out up to 5 times, then fault `DRILL_JAM` | one more `/release`, then dig it out | logic, sim |
| Pods held in the soil on the way up | stall before 60 % of the way back | pushes in pulses, 5 s without progress: fault `PODS_JAM` | if they are in fact folded: STOP, hold `!` until they stop by themselves | logic, fuzz |
| Leg jammed | stall before 60 % of the way back | fault `KICK_JAM` | free it, then `@` until it stops | logic, sim |
| Belly up with a low battery or a weak leg motor | the leg lifts slower (about 8 s at 8 V, 16 s at 6.6 V, calculated) or stands still for a moment | waits up to 20 s, and up to 3 s at a stall (v4.8, was 1.5) | charge soon | logic |
| Leg slips and never arrives | 15 s | fault `KICK_TIMEOUT` | as above | logic |
| Lies on a slope | the tilt is never small, although the belly is down | v4.8: after a pod roll the turn of the dart counts, not only the tilt: upright up to 30 deg when it turned by 35 deg or more | above about 20 deg it may slide or roll away: aim at flatter ground | logic (ground simulation) |
| On a slope over 5 deg, after a pod roll | it does not know the slope | drills run the full 25 s, warning `tail_up` even when the tail is down | look at the video | code |
| Held up by a wall or a stone | it turned less than 35 deg | keeps trying, then `NOT_UPRIGHT`. A dart that rests at under 20 deg against something is still taken for upright | reel in, fire again | logic (ground simulation) |
| Cannot be righted | tilt 20 deg or more after 6 moves | fault `NOT_UPRIGHT`, leg and pods folded | reel in, fire again | logic, fuzz |
| All motors shorted or stalled at once | over 2000 mA for 10 ms | fault `OVERCURRENT` | plug out, look for a short | logic |
| A driver chip gets too hot | only a missing current (no wire from its fault pin) | `NO_CURRENT`, or a step that ends early | wait, then try again | no |
| 3V3 wired to an SLP pad that is tied to the battery on that board | nothing: it destroys the XIAO | nothing | the ohm check, WIRING.md "Find the SLP pad" | no |

## Sensors

| What | The dart notices | The dart does | You do | Tested |
|---|---|---|---|---|
| INA219 (current sensor) missing | no answer | `INA219 MISSING`; hand keys only, 2 s at most; `/auto`, `/release` refused | check wires 25, 27, 29, 31 | sim |
| INA219 lost during a sequence | 3 failed reads (15 ms) | fault `CURRENT_SENSOR` | as above | logic, sim |
| INA219 lost its setup after a dip | checked 10 times a second | sets it up again | nothing | sim |
| INA219 VIN+ and VIN- swapped | negative current | treated as missing | swap the two | code |
| INA219 with the wrong resistor (R010, R050) | nothing: all currents read too low, no motor ever "stalls" | nothing | read the marking (WIRING.md) | no |
| BNO085 (tilt sensor) missing at power-on | no answer | `/arm` refused; the rest works; no righting; the drills always run the full 25 s | check wires 26, 28, 30, 32, power on again | sim |
| BNO085 goes silent, or a wire to it opens | 1 s without data | `imu_ok` false, asked again every 2 s (at most 3 tries each time, so the motor checks go on). `/auto` waits up to 4 s for it, then anchors as the dart lies. An armed dart then cannot see its launch or landing | the Jetson does not fire while `imu_ok` is false; after a shot send `/auto` | logic, sim |
| BNO085 sends only the attitude, the accelerometer reports are missing (the request was lost) | 1 s without an accelerometer report | as the line above: `imu_ok` false, no arming, asked again every 2 s | the same | sim |
| BNO085 axes set wrong | nothing | may try to right a dart that lies well | BENCH_TEST steps 2 and 7 | no |
| Sensor bus stuck | both sensors silent for 1 s | clocks the bus free and restarts it, at most every 3 s. The page and STOP go on working | if it stays: plug out, a wire is shorted | code |

## Power

| What | The dart notices | The dart does | You do | Tested |
|---|---|---|---|---|
| Battery low at rest | under 6.8 V `low` (video off), under 6.6 V `critical` | critical: `/auto` refused; under 7.0 V no arming with auto; `/release` always works | charge | logic, sim |
| Battery sags under load, or the motor supply wire is off | rail under 5.6 V for 0.5 s while a motor runs | fault `LOW_RAIL` | charge, check wires 8 to 11 | logic, sim |
| Short power cut (plug or cell contact bounces at the impact) | the reason for the restart | starts with all motors off; `BROWNOUT` or phase `IDLE` with a small `t_ms`; arm, step and flight log are lost, `arms_on_stops` is null | the Jetson treats this after a shot as "landed" and sends `/auto`. The big capacitor bridges short cuts (wires 47, 48) | sim, plug itself no |
| Protection board of the cells cuts off | nothing | everything goes dark, the worm gears hold | charge | no |
| 5 V supply set too high | nothing | can destroy the XIAO, camera and transmitter | set 5.04 V before connecting anything | no |

## Computer, WiFi, people

| What | The dart notices | The dart does | You do | Tested |
|---|---|---|---|---|
| Program crash, or the safety task hangs for 2 s | watchdog | restarts with motors off, fault `WATCHDOG` | `/stop`, look at `reset` | sim |
| Web page part hangs | 30 s without a sign of life, nothing moving, not armed | restarts. Until then key-driven motors stop on their own timer | wait | code |
| WiFi lost while a key is held | station gone, or no repeat for 350 ms | motor stops | connect again | logic, sim |
| WiFi lost during an anchor or release that was started over WiFi | nothing heard for 3 s | **motors off** (v5.1), `seq` `aborted`, `link_stopped` names the step; the worm gears hold leg and arms. Not after the landing by itself or from the USB console: those carry on to the end | connect again, read `/status`, then `/auto` or `/release` | logic, sim |
| A phone or program opens a connection and sends nothing | 1 s without a byte from it | closes that connection, so a STOP waits 1 s for each one at most (it was 5 s, and a running step then stopped for "no WiFi"); current, stall and time limits keep working | send STOP again; one phone on the dart at a time | sim |
| Two people press different things | the last stop wins: a key still held elsewhere is locked until it is let go | `409` | agree who drives | logic |
| Armed and dropped | free fall before the hit | not taken as a launch | still: disarm before carrying it | logic, fuzz |
| Armed and knocked hard | over 4 g for 20 ms | counts as a launch, ends about 2.4 s later as a soft landing: disarmed, **no** drilling | arm again; the Jetson checks `ARMED` before the shot | logic |
| Armed and forgotten | 15 min | disarms | nothing | logic |
| `/auto` sent while it still sits in the launcher | nothing | disarms and starts: the pods swing in the launcher | the Jetson only sends it after its own landing decision; by hand: look first | logic |
| New program uploaded while something moves | upload starts | everything stops, disarmed | nothing | code |

## Flight

| What | The dart notices | The dart does | You do | Tested |
|---|---|---|---|---|
| Launch not seen (very soft push) | nothing | stays `ARMED` | the Jetson waits for its own landing decision, then sends `/auto` | logic |
| Soft landing | still for 2 s after free fall | `LANDED` (`still`), does **not** start by itself | look at the video, `/auto` | logic |
| Landing not seen at all | 15 s after the launch | `LANDED` (`timeout`), does not start by itself | as above | logic |
| Hangs in a bush after a hit | nothing | starts in the air | STOP if the video shows it hanging | no |

## Open points (hardware would be needed)

- One dead or reversed drill cannot be seen from one shared current reading.
- No signal from the pods' down stop: a stall in soil past about 85 % of the swing is taken as the stop.
- No fault wire from the motor drivers, no reading of the single cell voltages.
