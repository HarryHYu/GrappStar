# System test report (24 Dec 2026)

## Dart programs 5.0 and 4.9 against 4.7

**5.0 (its new switch "leg out in front" is off): 23 of 23, and all missions went as with 4.9**, apart from the chance in `dart_drags20` below. With the switch on
no whole mission was run here. The table [results/COMPARED.md](results/COMPARED.md) is 4.7 against 5.0. What follows was found with 4.9.

Both ran on 24 December on one computer, each with the launcher's and rover's program of its own day: the rover's program of today refuses a
full pull with an older dart, so the two must be loaded together. **23 of 23 passed with 4.9, twice, and 23 of 23 with 4.7. No mission became worse.**
All of it is simulated. Where they differ, and why, read from the logs:

| Mission | Different | Why | Real or chance |
|---|---|---|---|
| `power_fire` | the mission now ends locked, with the spring still drawn. Before it shot again | the rover's program, on purpose: nobody saw the shot, so a person looks. The test was rewritten with it | a decision, not better or worse |
| `dart_never_anchors` | jammed drills: before, the test pull found it. Now the dart says "not sure" and nobody pulls until the second shot | dart 4.9 and the rover's program. The test was rewritten with it | better |
| `dart_silent_drilling` | one shot instead of two, 2 minutes shorter | 4.7 ended with "the arms may have stopped half way", 4.9 with "arms down". The test freezes the pretend dart for 6 s, and a real dart that loses its radio goes on working. So this may be the test and not the dart | every run: 3 with 4.7, 4 with 4.9 |
| `power_creep`, `power_tow` | half a minute longer | the rover's program makes weak pulls in many small steps now | the program, not the dart |
| `usb_unplug_tow` | 40 N instead of 14 N | the moment when the cable comes out: when the winch was turning, the launcher forgets how much rope is out and pulls weakly | chance: 4.7 came to 40 N in 1 of 3 runs, 4.9 in 4 of 4 |
| `dart_drags20` | one more "TOW failed" | see below | chance: 1 of 3 runs with 4.7, 2 of 4 with 4.9 |
| `power_hold` | the launcher reports one stop less | the pulls are the same | not looked into |

**Three weak places in both versions. The missions pass all the same.** Now each has a mission of its own that may fail, with the number it would have to
be: [results/KNOWN_GAPS.md](results/KNOWN_GAPS.md), made by `known_gaps.py`. For the student: [docs/learn/NOT_YET.md](../docs/learn/NOT_YET.md).

- **A dart that is dragged through the ground at 20 N is noticed only after 150 seconds,** when it has slid 2.4 m. *Corrected on 24 December: here stood
  "two minutes". That was the clock of the test, in which the launcher runs at double speed.* The message does not say that the dart is coming.
- **"Passed" does not mean "pulled hard".** After a power cut while the winch turns, the pull on the dart stays at 11 N or less, because nobody knows how much
  rope is out (`power_creep`, `power_tow`). The dart comes home, a stuck rover may stay where it is.
- **`brownout_tow` does not do what its name says:** the pretend person presses "Release the dart", not "Retry". Played with "Retry" in `known_sag`, the tow
  goes on with 40 N. So the test is weak here, not the machine.

## The same 23 with the launcher at its true speed

The 23 missions run the launcher twice as fast as the dart and the rover, to save time. So a waiting time that is too short does not show. All 23 were played
once more at true speed with dart program 5.0 (`python3 systest/again.py --real-time -n 4`, 40 minutes): **21 of 23 passed**
([table](results/COMPARED_REAL_TIME.md)).

- **The two that failed did so through clocks of the test, not of the machine.** `snag_retrieve`: the pretend person frees the rope after 8
  seconds, and the launcher notices the snag after 8.4. Freed after 16 seconds it passes. `nogo_reshoot`: two shots need 650 seconds, the test stops after 600.
  With more time it passes. Both were played again with only that number changed. The missions themselves were left as they are.
- **One real find:** after a power cut in the wind-in the rover's program waits 60 seconds for a tight rope. At true speed that is too short for about 1 m of
  loose rope. The person reads "the dart is not holding" although it holds. "Retry" helps (`power_creep`).

What follows is the report of 23 December, with dart program 4.7.

What it is: a whole GrappStar mission on a PC, without any hardware. The three programs are the real ones and talk over their
real kind of link; only the machines around them are models. Older reports (D50 base, dart v34) are in git history.

| Part | What runs | Link |
|---|---|---|
| Base | the firmware logic that is compiled into the board (`firmware/base/grappstar_base/base_logic.h`, base-3.0.8) with a model of motor, springs, line and contacts (`firmware/base/test/sim.h`) | a serial line, like the USB cable |
| Dart | the unchanged dart firmware (`firmware/dart/kedge_dart`, v4.7) with a model of its motors, battery and motion sensor | HTTP, like over WiFi |
| Jetson | the real mission program (`jetson/grappstar`), the camera pictures and the flight video are drawn by the computer | |

`harness.py` plays the outside world: the flight, the ground, the rover that drives toward the dart, a person who answers
every question of the operator page, and the faults. After each run it compares what the programs say with what the models really
did (for example the pull on the line, the state of the launcher, whether anything was shot by accident).

## Run it

```bash
cd grappstar
sh systest/batch.sh 2                                  # everything, two at a time, 40 to 50 minutes
python3 systest/harness.py --scenario nominal          # one scenario
python3 systest/harness.py --list                      # their names
sh systest/stop_all.sh                                 # stop a running batch
```

It needs a C++ compiler, Python with numpy, opencv and pyserial. Results: `systest/runs/<scenario>/` (`summary.json`, `timeline.jsonl`,
the logs of the three programs).

## Results

**23 of 23 passed** on the first run (23 Dec 2026, 16:26 to 17:12 UTC, base-3.0.8 and dart v4.7, all in one run, two at a time, on a
4-core computer with no other heavy work). Each mission was judged by the harness. Nothing in the harness or in the programs was
changed for this run, and no mission had to be run again. Python 3.13 with numpy 2.5 (the Jetson itself keeps numpy below 2, so
that combination was not what ran here). In every one with a power cut, a drawn launcher starts again as drawn, never moves by
itself, and a person confirms by eye that the dart is seated.

The base firmware's own tests (`sh firmware/base/test/run_tests.sh`), run afterwards on their own, also passed: parameter generator
21 of 21, logic checks 616 of 616 with each of the three motor shafts, and the four random-input (fuzz) runs found no rule broken by
the firmware itself. The fuzz runs also list hazard cases (dry fire, loose line) for information, which they do not count as failures.

| Scenario | What happens | Result |
|---|---|---|
| `nominal` | whole mission: cock, fire, land, anchor with the gentle wind-in, check, tow, release, retrieve, seated | passed |
| `no_drag_in` | whole mission with the gentle wind-in switched off: the dart anchors without it | passed |
| `nominal_uncal` | whole mission with the pull not calibrated (CALIBRATION.md not done): the Jetson must refuse the tow and bring the dart home | passed |
| `tow_stiff` | short stiff tow: about 3 m of 1 mm Dyneema (EA 20 kN, about 7 kN/m): does the tow stop within 18 N of the limit? | passed |
| `stall_cock` | the motor stalls while cocking (STALL), load removed, Retry: the cock finishes, no dry fire | passed |
| `power_cock` | power loss early in the cock, restart, the mission goes on | passed |
| `power_cock_late` | power loss late in the cock (spring over half drawn), restart, the mission goes on | passed |
| `power_fire` | power loss between the fire command and the shot, restart, the mission goes on | passed |
| `power_creep` | power loss in the gentle wind-in, restart, the mission goes on | passed |
| `power_tow` | power loss in the check pull, restart, the mission goes on | passed |
| `power_hold` | power loss while the tow holds, restart, the mission goes on | passed |
| `power_retrieve` | power loss in the retrieve, restart, the mission goes on | passed |
| `dart_never_anchors` | the dart's drills are jammed: /auto still says ANCHORED (stall = stone), the dart does not hold; the check pull must catch it, release (jammed: operator frees it) and bring it home | passed |
| `dart_drags20` | the dart drags at 20 N (above the 15 N check pull): the check passes, the tow must find the dart coming in at 20 N and never claim the rover is held | passed |
| `snag_retrieve` | line snags while reeling in: DART_STUCK over the 20 N approach limit, operator frees it, Retry | passed |
| `usb_unplug_tow` | USB unplugged for 3 s while the base holds the tow (board loses power), replugged | passed |
| `usb_glitch_retrieve` | USB re-enumerates (no reset) while retrieving: the link recovers | passed |
| `serial_garbage` | malformed and wrong lines on the serial link (boot text, bad JSON, a stale reply, split, bad UTF-8, unknown event, 300 bytes) during COCK and TOW | passed |
| `nogo_reshoot` | first landing on water (NO GO): retrieve the free dart and reshoot, second lands on hard ground | passed |
| `dart_wifi_drop` | the dart's WiFi station drops right after landing | passed |
| `dart_silent_drilling` | the dart stops answering for 6 s while its drills go in: the gentle wind-in ends within about 2 s, is not started again, and the mission goes on when the dart answers | passed |
| `brownout_tow` | battery sags under 9.9 V while towing: BROWNOUT, the worm holds the line, battery back, Retry | passed |
| `coast_40ms` | the motor coasts 40 ms after every stop (inertia): the count still holds | passed |

## What earlier rounds found

The run of 23 Dec with base-3.0.8 found nothing new in the missions. From earlier rounds:

- After a tow the mission sends stop and the next tow in one moment. The base then said "holding at 40 N" from the memory of the
  last pull, without turning the motor, although the rover had driven closer and the line was loose. Fixed in the firmware.
- The line length that the Jetson tells the base after a landing left out the metre of line that the drum gives off after the
  landing. A tow was limited more than needed, and a retrieve could stop with "no SW_SEATED" before the dart was home. Fixed.
- A shot that lands much shorter than the physics says was estimated about 28 percent too short a second time. Fixed.
- With a very short, stiff line a check pull of 15 N peaked near 40 N, because the line went tight at full speed. The loose line now
  comes in slower toward a low limit and near the base.

- 23 Dec, base-3.0.3: two of the 23 failed the first time, on a computer that was busy with other heavy work. `no_drag_in`: the Jetson program was
  quiet for 2.56 s and the base stopped by itself after its 2.5 s limit, as it should (the mission went on after a Retry; run alone the longest
  silence is 0.8 s). `dart_silent_drilling`: the radio silence hit right at the start of the wind-in, 0.047 m wound where the check wants
  0.05; the silence now starts one second in. Both passed when run again. No program was changed.

## What it does not show

The models are not the machine. The motor, the friction, the springs, the stiffness of the line and the ground are guesses, and the line
in the model has no knots and does not snag by itself. Radio range, electrical noise, broken wires inside a board and real video are
not in it. On a very short, stiff line (under about 3 m) the real pull can be up to 18 N more than the limit.
