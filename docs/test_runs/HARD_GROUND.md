# Hard ground: what the programs do when the drills do not get in

**24 December 2026: most of what is below "Short answers" has been fixed.** Part 2 says what changed, gives the drill cases before
and after, and lists what is still open. Part 1 is the report as it was, with dart program 4.7.

## Part 2: ANCHORED has to be earned (dart 4.9)

Simulation only. Every current limit and every holding force is a **guess** until a drill has turned in real soil.

### What changed

- **Dart 4.9** (`firmware/dart/`): `ANCHORED` still means "the sequence ended, the arms may be out". A new status field says the rest:
  `ground` is `in`, `not_sure` or `not_in`, with `ground_why` in plain words. `in` needs all of: tail down, drills under a load like
  soil (250 mA up to the depth guard) for 1.5 s, arms on their stops, no stall, no depth limit, not moved since. New warning
  `drills_free`. The motion sensor cannot see a tip that slides over flat ground, so the drill current is the proof against that.
- **Added later the same day, from the rough ground simulation (`kedge/sim_righting/ground_check`):** not sure also when the dart
  turned by more than 15 degrees while drilling. `in` now reads "arms down, not pulled yet". Arms pushed out by hand and not folded
  again are not taken for surely down. The drills stop for "tail down" only after 2 s of it, not 0.5 s: a dart that tips onto its
  tail reads flat for about 0.6 s on the way, and 4.8 would have called that anchored.
- **Rover program** (`jetson/`): `not_in` is never pulled (shoot again, or "Use a hand anchor"). `not_sure`, and any dart program
  older than 4.9, gets 5 N at most. "Tow anyway" is gone. A check counts only if the pull was really felt and the line stands still.
  At 12 N or less the base winds in gently (`creep`) and does not tow. "Retry" after a failed check lets go, anchors and checks again.
  A moving anchor offers only "shoot again". After two failures the page names the ground. A mission that never held ends
  ABORTED, not DONE, and "Release and reshoot" at the check now really shoots again.

### The drill cases, before and after (dart alone, no righting roll)

| Ground in the model | Before (4.7, 4.8) | After (4.9) | Why (4.9) |
|---|---|---|---|
| normal soil | ANCHORED | **in** | |
| (a) drills turn, tail lifted | ANCHORED, tail_up | **not_in** | the drills turned freely |
| (a) tips slide, tail down | ANCHORED, no warning | **not_in**, drills_free | the drills turned freely |
| (b) stall at 4 mm | ANCHORED, depth_limited, tail_up | **not_in** | tail still up |
| (b) stall at 10 mm | ANCHORED, depth_limited, tail_up | **not_in** | tail still up |
| (b) stops at 4 mm, keeps turning | ANCHORED, tail_up | **not_in** | tail still up |
| (c) one in, the other turns | ANCHORED, tail_up | **not_in** | tail still up |
| (c) one in, the other stalls at 4 mm | ANCHORED, depth_limited, tail_up | **not_in** | tail still up |
| (d) both 20 mm, keep turning | ANCHORED, pods_time_limit, tail_up | **not_in** | tail still up |
| (d) both 20 mm, stall | ANCHORED, depth_limited, tail_up | **not_in** | tail still up |
| both 30 mm or 38 mm, keep turning | ANCHORED, tail_up | **not_in** | tail still up |
| both 42 mm, keep turning | ANCHORED | **in** | tail down (within 5 degrees) |

### Whole missions, before and after

"Hurried" takes the way forward: pull gently, hand anchor, Retry. The dart often rolls itself onto its belly after a flight. Then a
raised tail can also mean a slope, so some cases say `not_sure` here and `not_in` in the table above.

| Name | Before | After |
|---|---|---|
| `a_spin`, `a_skid` | check failed, ended DONE | not_in, no pull, dart home, ABORTED |
| `b_stall4`, `b_stall10` | "held" at 5 N on a slack line, DONE | not_in, no pull, ABORTED |
| `b_spin4` | tow anyway, check failed, DONE | not_sure, check: line never got tight. Retry: not_in, ABORTED |
| `c_one_spin` | dragged, "held", DONE | not_sure, line really tight at 5 N, towed at 5 N, DONE |
| `c_one_stall`, `d_half_stall` | "held" at 5 N on a slack line, DONE | not_in, no pull, ABORTED |
| `d_half_spin` | 40 N command, dragged, DONE | not_sure, 5 N on a tight line, DONE |
| `f_deep` (44 mm, new) | | not_sure, 5 N on a tight line (4.9 to 5.5 N in the model), DONE |
| `f_deep_drags` (new) | | not_sure, check failed every time, never DONE |
| `e_slip8` | check or tow caught it | check caught it every time, 4 shots, never DONE |
| `e_slip25` | dragged, asked at the end, DONE | **the same: still open** |
| `e_slip25_tilts` | tow stopped, Retry useless | tow stopped, shot again, then as `e_slip25` |
| `a_spin_careful`, `b_stall4_careful` | 4 shots, no word about the ground | 4 shots, not_in each time, the ground named after the second, ABORTED |

### What is still open

1. **A dart that is "in" but slides at 25 N** is dragged while the line is truly tight. Neither program can tell that from a rover that
   drives, until the line is short and the student is asked. The student must watch the dart, not only the wheels.
2. **After a righting roll, drills that keep turning half way** give `not_sure`, not `not_in` (the slope rule of 4.8).
3. **The mission ends DONE after a 5 N tow** if the pretend rover says it is free. 5 N moves almost no rover. The page should say so.
4. The limits `soilInMa` 250 mA and `soilInMs` 1.5 s are guesses (`firmware/dart/BENCH_TEST.md` says how to measure them).
5. `tail down` counts from about 41 of 49 mm in the model. Nobody knows how much a 41 mm drill holds.

6. **"Arms on their stops" can still be wrong.** The dart counts motor time. With a low battery, a cold or weak motor the count runs
   ahead of the arms; then a stone under one drill, met late in the count, reads as the stop. The turn rule and the tail test catch
   part of this. No sensor sees the arms. Not fixed.
7. The 15 degree turn rule was simulated with a slack line. A winch that pulls while drilling may turn the dart too. Test it with
   the pull before trusting it.

### Proposals from the other studies, not built (all calculated, nothing tried)

They change how the dart drills or how the rover pulls. Somebody has to decide, best after a first try by hand.

Since dart program 5.0: the leg out in front is built as a switch that is off, and the battery limits and the restart note are
built. See `LEG_OUT_SWITCH.md`.

| Proposal | Where |
|---|---|
| Rope 1 N steady while drilling, 2 N only later; give up a hole after 45 s without progress; cap 90 s; drag 10 cm and try again | `helper/anchor-b`, `docs/next_version/drill_bite/` |
| Leg out in front after the arms, for more push on the drills; fold it back before "tail down" counts | `helper/anchor-tests`, `MORE_PUSH.md`; `helper/anchor-a` |
| Nose up over 35 degrees: rope loose at once, drills go on | same |
| Heading test under the first pull: "one drill may hold alone" (report only) | `helper/dart11`, `kedge/round11/ONE_DRILL_ALONE.md` |
| Battery limits for arm, `/auto` and video a little higher (needs a measured cell) | `firmware/dart/power/POWER.md` |
| After a restart in flight, only say so; never arm again by itself | same |

The same wiring study asks what the rover does after fault `CURRENT_SENSOR` during an anchor: it tells the operator and offers
Retry, which sends `/auto` again. It does not send it by itself.

### What the launcher's program would need (not changed)

1. `tow` with a low `max_n` must not be reached by the motor's own start: take up the loose line first, and judge a low limit only when
   the line is tight (`base_logic.h:1124-1150`). Then the rover program would not need `creep` for gentle pulls.
2. `LIMIT` should say how much line the pull wound in, and whether the line was ever tight. Then a hold could be proven, not inferred.
3. A live "line tight" flag in the telemetry, so that a line going slack during a hold is seen.
4. A gentle pull today takes up slack in steps of 0.15 m (`creepM`), up to 12 runs. A longer step, or a "take up" command, would be
   quicker.

### Things that came in from `dart-v1` while this was done

The new "no shot seen" lock is a file in `jetson/`. The whole-mission tests shared it: `power_fire` left it locked and every later
mission refused to start. `power_fire` also failed on GitHub for the same reason, and because the pretend operator did not know the new
question: not a slow machine, and no fault in the launcher program. The harness now gives each run its own file, its operator answers "did you look?" with what the model
really shows, and `power_fire` now expects the new, deliberate end: locked, spring drawn, nothing moves.

`dart-v1` also asks "is everybody 2 m away from the rope?" before every pull; that question is kept. It found that with friction in
the winch even an 8 N tow can say "holds" on a loose line, so here the gentle wind-in is used for every pull of 12 N or less.

### Tests

- Rover program, fast and slow tests together, after merging `dart-v1` again: 740 passed (one test was corrected
  and its file run again).
- Dart program: 430 logic checks, the random tests, 19 simulator tests, 10 client tests and 13 web page checks passed.
- Whole missions (`systest/batch.sh 2`) after the added rules: 23 of 23 passed, rover tests 740 passed, dart logic checks 430. The
  hard-ground missions above ran before those rules; the dart-alone verdicts were run again after them and are the same.
- `jetson/tests/test_ground.py` has one test or more for each of the six findings. 10 of its 12 fail on the old rover program; the
  other two are the normal-ground controls. The dart's verdict has 10 checks in `firmware/dart/test/test_logic.cpp`.
- Expected results changed on purpose in some older tests and in the missions `power_fire` and `dart_never_anchors`, because the
  behaviour they described is gone ("Tow anyway", DONE without ever holding).

## Part 1: the report before the fix (23 December 2026, dart 4.7)

Simulation only. No hardware. Run on 23 December 2026 with dart program v4.7, launcher program and rover program as on `dart-v1`
(commit `1c3e29a`; the missions themselves ran on `410cf03`, the programs are the same). The dart is changing to 4.8 elsewhere, so
line numbers in `firmware/dart/` may move.

### Short answers

- **Does the dart report ANCHORED in (a) to (d)? Yes, in every case.** It never ends in a fault and never says "not anchored".
- It usually adds the warning `tail_up`. In one case it adds nothing at all (tips sliding, tail stays down).
- **Does the rover pull?** Yes, if the student chooses to. Up to 40 N when only `tail_up` is shown. 5 N at most when the arms stopped early.
- **Does it try again?** The dart tries once. The rover program never tries again by itself. A student who takes "Release and
  reshoot" every time gets 4 shots (about 10 minutes), then the mission ends.
- **Safe and clear ending?** Nothing dangerous happened in the simulation. The endings are often not clear (see the findings).

### Findings, worst first

### 1. At 5 N the check and the tow run on a loose line, and the mission says DONE

In all four cases where the arms stopped early, the student chose "Pull gently". The base then answered "limit reached, holding,
4.8 N" almost at once. The real pull in the model was 0.0 N. About 0.8 m of line was still loose and less than 1 cm was
wound in. The check passed. Three tow rounds "held". The mission ended DONE.
The likely cause: at a 5 N limit the motor's own start reads as much as the limit. The rover program already knows this for the
gentle wind-in (`jetson/grappstar/mission.py`, comment above `RUN_UP_N`: "reads like 6 to 7 N").

- Where: `firmware/base/grappstar_base/base_logic.h:1124-1130` (limit test), `:1141-1150` (tow start).
  `jetson/grappstar/mission.py` `anchored_check` notes `line_in_m` but does not use it.
- Not special to hard ground. It can happen whenever the cap of 5 N is on.
- Should do: the base first takes up the loose line, and judges a low limit only after that (as the wind-in does with its larger
  number at the start). The rover program should not call a check "held" when almost no line came in and the line was loose.
- Not repaired: the right fix is in the launcher program and needs a bench measurement.

### 2. The dart says ANCHORED although its drills are not in

`anchored()` always sets the state to done. `tail_up` is only a warning next to it.

| Ground in the model | Phase | Warnings | Arms on stops | Time |
|---|---|---|---|---|
| normal ground (control) | ANCHORED | none | yes | 10 s |
| (a) drills turn, not in, tail lifted | ANCHORED | tail_up | yes | 30 s |
| (a) drills turn, tips slide away, tail down | ANCHORED | **none** | yes | 8 s |
| (b) stall at 4 mm | ANCHORED | depth_limited, tail_up | no | 3 s |
| (b) stall at 10 mm | ANCHORED | depth_limited, tail_up | no | 4 s |
| (b) stops at 4 mm, keeps turning | ANCHORED | tail_up | yes | 30 s |
| (c) one in, the other turns | ANCHORED | tail_up | yes | 30 s |
| (c) one in, the other stalls at 4 mm | ANCHORED | depth_limited, tail_up | no | 3 s |
| (d) both 20 mm, keep turning | ANCHORED | pods_time_limit, tail_up | no | 31 s |
| (d) both 20 mm, stall | ANCHORED | depth_limited, tail_up | no | 5 s |
| both 30 mm / 38 mm, keep turning | ANCHORED | tail_up | yes | 30 s |
| both 42 mm, keep turning | ANCHORED | none | yes | 10 s |

The release worked in every one of these. This table is the dart alone. In the whole mission for (d) "keep turning" the arms came out
as on their stops and only `tail_up` was shown, so that case can go either way.

- Where: `firmware/dart/kedge_dart/kedge_logic.h:715-719` (`anchored`), `:769-777` (`depthLimit`), `:1124-1129` (`D_AFTER`).
- Should do: report something else than ANCHORED (for example `NOT_IN`) when the tail is up at the end, or when the depth limit hits
  before the arms are down. The rover program could then offer only "move and shoot again".

### 3. Tips that slide give a clean ANCHORED

If the tips skate sideways, the tail is not lifted. Then nothing warns. The student gets no question and the program goes on to the
check pull. Only that 15 N check stands between this and a tow (here it caught it, because the model's holding force was 3 N).

- Where: `kedge_logic.h:534` (`tailDown`) is the only test for "are the drills in".
- Should do: also look at the drill current. In the model the dart's own `soil_mA` was 211 with drills not in and 442 in soil. The
  numbers are made up, but the dart already sends the value and the rover program does not read it. Measure it in the real tests.

### 4. "Tow anyway" leads to a 40 N tow on an anchor that is not in

With `tail_up` and the arms on their stops, the choices are "Tow anyway", "Release and reshoot", "Abort". If the dart slides at
less than 15 N, the check usually catches it (see finding 5). If it holds 20 N, the check passes, the tow command goes to 40 N, the dart is dragged along,
and the program says it "holds". Only when 0.6 m of line or less is left does it ask "did the rover drive to the dart, or did the
dart slide?". With "Rover came to the dart" the mission ends DONE.

- Where: `jetson/grappstar/mission.py:1372-1380` (the question), `:1456-1461` (check counts as held), `:1551-1560` (short line).
- Should do: with `tail_up`, put "Release and reshoot" first and cap the pull, or do not offer the tow.

### 5. "Retry" after a failed check can turn a dragging dart into a passed check

The first check ran 120 s without reaching 15 N ("the dart may be dragging"). Retry is the first choice. In one case (dart slides
at 12 N) the second try reported 18 N on the now short line and passed. In three others (3 to 4 N) Retry simply dragged the dart home.

- Where: `jetson/grappstar/mission.py:1442-1443`.
- Should do: offer "Release and reshoot" first here, or no Retry after a timeout.

### 6. After the reshoot limit the student is not told why, or what to do

The last message is "dart retrieved; reshoot limit (3) reached". Between the shots it says "set the new target if needed". Nothing
says that the ground may be too hard, or to aim at another spot or loosen the soil.

- Where: `jetson/grappstar/mission.py:1670-1684`.
- Should do: after two anchors with `tail_up`, say: "The drills do not get into this ground. Aim at a softer spot, or stop."

### 7. A failed check ends as DONE

After "Release and reshoot" at the check, the dart comes home, and the mission state is DONE with the error "CHECK failed" still set.
The explanation is only a log line ("start a new mission to shoot again").

- Where: `jetson/grappstar/mission.py:678-684`.

### 8. Small

- `depth_limited` is explained as "not as deep as normal". At 4 mm the drills are hardly in at all (`mission.py:86`).
- Anchor moving: the program stopped the tow every time. Good. Each "Retry" stopped at once again. The text says "with a lower tow
  limit", but the question has no way to set one.

### Repaired here

The question about arms that stopped early began with "The dart holds", also when the same text said that the drills are probably
not in the ground. With `tail_up` it now begins "The dart says ANCHORED, but it may not hold, and". One test was added
(`jetson/tests/test_arms_halfway.py`). Nothing else in `jetson/` changed. The fast tests after the change: 580 passed.

### Whole missions

"Hurried" takes the way forward each time. "Careful" takes "Release and reshoot" each time it is offered. The ground stays the same
for every shot.

| Name | Model holds | What happened |
|---|---|---|
| `a_spin` | 3 N | Tow anyway. Check failed, Retry dragged the dart home. Ended DONE with "CHECK failed" |
| `a_skid` | 3 N | No warning. Check failed, Retry dragged the dart home. Same ending |
| `b_stall4` | 5 N | Pull gently. Finding 1: loose line, DONE |
| `b_stall10` | 10 N | The same |
| `b_spin4` | 4 N | Tow anyway. Check failed, dart came home. DONE with "CHECK failed" |
| `c_one_spin` | 12 N | Tow anyway. Check failed, then passed on Retry (finding 5). Dragged to 0.4 m, asked, DONE |
| `c_one_stall` | 12 N | Pull gently. Finding 1, DONE |
| `d_half_spin` | 20 N | Tow anyway. 40 N command, dragged to 0.5 m, asked, DONE |
| `d_half_stall` | 20 N | Pull gently. Finding 1, DONE |
| `e_slip8` | 8 N | No warning. Check failed, then the tow saw the dart come home: "the anchor pulled out". Good |
| `e_slip25` | 25 N | No warning. Dragged while the base said "holding". Asked at 0.3 m, DONE |
| `e_slip25_tilts` | 25 N | Dart reports moving, tow stopped every time. Good. Ended by Abort, dart still out |
| `a_spin_careful` | 3 N | 4 shots, no tow, reshoot limit |
| `b_stall4_careful` | 5 N | 4 shots, no tow, reshoot limit |
| `d_half_spin_careful` | 20 N | 4 shots, no tow, reshoot limit |

### How this was tested, and how far to trust it

- `systest/hard_ground_sim.py` builds a copy of the dart simulator with limits per drill. The dart program is the one in
  `firmware/dart/`, unchanged. `systest/hard_ground.py` runs the dart alone (`--dart`) and the missions (`all`). It is not part of
  `batch.sh`, because it observes and does not pass or fail.
- **Made up, never measured:** every holding force, every drill current for "not in" and "stopped", how one drill rolls the dart,
  and whether tips slide on real hard ground.
- The rover in the harness is pretend. After 3 tow rounds it says it is free, whether it moved or not.
- Each mission was run once.
- The drill push worked out in `kedge/entry37.py` also says the tips go in very little without a pull (0.6 mm in moist loam, 4 to 6 mm
  with 2 to 5 N), so these cases are worth taking seriously.
