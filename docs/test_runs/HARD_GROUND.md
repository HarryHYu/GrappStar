# Hard ground: what the programs do when the drills do not get in

Simulation only. No hardware. Run on 23 December 2026 with dart program v4.7, launcher program and rover program as on `dart-v1`
(commit `1c3e29a`; the missions themselves ran on `410cf03`, the programs are the same). The dart is changing to 4.8 elsewhere, so
line numbers in `firmware/dart/` may move.

## Short answers

- **Does the dart report ANCHORED in (a) to (d)? Yes, in every case.** It never ends in a fault and never says "not anchored".
- It usually adds the warning `tail_up`. In one case it adds nothing at all (tips sliding, tail stays down).
- **Does the rover pull?** Yes, if the student chooses to. Up to 40 N when only `tail_up` is shown. 5 N at most when the arms stopped early.
- **Does it try again?** The dart tries once. The rover program never tries again by itself. A student who takes "Release and
  reshoot" every time gets 4 shots (about 10 minutes), then the mission ends.
- **Safe and clear ending?** Nothing dangerous happened in the simulation. The endings are often not clear (see the findings).

## Findings, worst first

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

## Whole missions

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

## How this was tested, and how far to trust it

- `systest/hard_ground_sim.py` builds a copy of the dart simulator with limits per drill. The dart program is the one in
  `firmware/dart/`, unchanged. `systest/hard_ground.py` runs the dart alone (`--dart`) and the missions (`all`). It is not part of
  `batch.sh`, because it observes and does not pass or fail.
- **Made up, never measured:** every holding force, every drill current for "not in" and "stopped", how one drill rolls the dart,
  and whether tips slide on real hard ground.
- The rover in the harness is pretend. After 3 tow rounds it says it is free, whether it moved or not.
- Each mission was run once.
- The drill push worked out in `kedge/entry37.py` also says the tips go in very little without a pull (0.6 mm in moist loam, 4 to 6 mm
  with 2 to 5 N), so these cases are worth taking seriously.
