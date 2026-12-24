# Leg out in front first: the switch in dart program 5.0

24 December 2026. **Simulation only. No hardware. Every ground here is made up.** Built after
`docs/next_version/drill_bite/LEG_OUT_PROGRAM.md` and `kedge/round11/LEG_HOLD.md`. **The switch is off as delivered.**

## What it does when it is on

Arms down as before. Drills off. The leg swings out in front and presses the nose up. Drills on, rope loose, 90 s at most.
The leg goes back when the tail has sunk 5 degrees, or has risen and come down 2 degrees again, or the time is over, or
anything is doubtful. Then the drills finish as before. The dart does not say "in" when the tail never sank with the leg out.

## Before the switch is set

1. The 10 minute table test in `LEG_HOLD.md`: does the leg's worm creep back while the drills shake it?
2. A yes in `docs/next_version/drill_bite/TABLE_CHECK.md` (kitchen scale).

Then `#define KEDGE_LEG_FRONT 1` in `firmware/dart/kedge_dart/kedge_logic.h`, run the tests, load. The dart's page says
`drills: LEG OUT IN FRONT first`. Set it back to 0 the same way.

## Is 90 seconds allowed for the drill motors?

**Once, on a cool day, on the black dart: yes. Again at once: no.** All of it is calculated or guessed; no motor was measured.

- The pair of drill motors was measured standing still on the bench: 0.70 A at 8 V. Heat is counted from currents like that.
- Standing the whole 90 s: up to 27 degrees warmer (`LEG_HOLD.md`). Another study says more: at 435 mA the pair, just under
  the program's stop, the motor case gets 18 degrees warmer and the turning part 54 (`timeline/LIFE_OF_THE_HOLE.md`).
- Plain plastic (PLA) goes soft at 45 to 60 degrees. On a warm day one try can be near the edge. Touch the arm after a try.
- The program: after a long try it refuses `/auto` for **10 minutes** (GUESSED cooling time) and shows the seconds left. The
  count is kept over a restart. Time with the power off does not count.
- The program does **not** count tries. On the plain dart: at most three in a row, then wait half an hour.
- `RELEASE` always works.

## The dart alone, switch on (`systest/leg_out.py --dart`)

How deep a drill gets in each ground is chosen by us. The runs show what the program does, not what soil does.

| Ground in the model | Said | Leg | Time | Note |
|---|---|---|---|---|
| dug bed, bites after 8 s | in | out, drilled, back | 25 s | |
| moist soil, bites after 20 s | in | out, drilled, back | 37 s | |
| damp sand, bites after 1 s | in | out, drilled, back | 20 s | tail had already sunk far when the leg stood |
| moist soil, stops at 4 mm | not in | drilled 90 s, back | 104 s | warnings `tail_up`, `leg_no_sink`; rest 10 min |
| lawn, stops at 4 mm | not in | drilled 90 s, back | 104 s | the same |
| leg on a stone 2 cm high | in | out, drilled, back | 25 s | |
| leg on a stone, too high | in | out, back at once | 25 s | then as with the switch off |
| hole under the leg | in | out, back at once | 25 s | "found no ground" |
| swing blocked half way | in | back | 20 s | warning `leg_blocked` |
| leg creeps back, tail sinks after 30 s | in | out, drilled, back | 47 s | rest 10 min |
| leg creeps back, tail never sinks | not in | drilled 90 s, back | 104 s | no false "sunk" from the creeping |
| lawn, then AUTO again at once | | | | refused: `motors hot ... wait 595 s` |

The tail was never down while the leg was out (lowest: 17 mm of 49 above the ground, damp sand).

## Whole missions, switch on (`systest/leg_out.py all`)

| Mission | Ended | Note |
|---|---|---|
| moist soil, all the way in | DONE | |
| leg on a stone 2 cm | DONE | |
| damp sand | DONE after one Retry | see "the tow limit" below |
| leg creeps back | DONE after one Retry | the same |
| lawn | dart home, "aim somewhere else or use a hand anchor" | right |
| lawn, careful operator, four shots | ended at the reshoot limit | shots 2 to 4 refused for hot motors, with the seconds left |

The rover program does not wind the rope in while the switch is on. It waits, then pulls as before.
A small thing: it still offers "Release and reshoot" while the motors rest. The next try is then refused until the time is over.

## The tow limit (not caused by the switch)

A dart that drags at 20 N is pulled home over 5 m. That takes 119 to 122 s in the simulation. The launcher stops a tow after
120 s. So the mission sometimes says `TOW failed` and a Retry finishes it. A damp sand mission with the switch **off** passed
by about 1 s. The launcher's program was not changed. To decide after a real pull: a longer tow limit, or a shorter first tow.

## Two small things built with 5.0

| What | Before | Now |
|---|---|---|
| Arming with anchor on landing is refused under | 6.6 V | 7.0 V |
| `/auto` is refused under | 6.4 V | 6.6 V |
| The video goes off under | 6.4 V | 6.8 V |
| Restart while a flight was noted | nothing said | `restarted_in_flight` in `/status`, a line on the page. No motor moves |

The three voltages hang on a guessed discharge curve (`firmware/dart/power/POWER.md`).

## Not built: the order of events over time

From `docs/next_version/drill_bite/timeline/LIFE_OF_THE_HOLE.md`, for later. Calculated, nothing tried.

| When | Proposal | Program today (5.0, switch off / on) |
|---|---|---|
| 0 to 3.4 s | arms down, drills turning, rope loose | the same |
| from 4 s | rope 1 N, steady | gentle wind-in / rope loose |
| tail sunk 5 degrees and still for 5 s | rope 2 N | not done / leg goes back at 5 degrees |
| tail sunk 11 degrees | still 2 N, never over 2.5 | not done |
| tail down for 2 s | drills off, rope loose, pull test | the same |
| 45 s without 1 degree more | give up this hole | not done: 25 s / 90 s at most |
| 90 s | drills off | the same with the switch on |
| over 350 mA for 45 s in total | drills off | not done |
| nose up over 35 degrees | rope loose at once | not done |
| after giving up | rest 60 s, drag 10 cm, again, 3 tries | not done: a person decides |

The heading test ("one drill may hold alone") was not built either.

## Tests of 5.0, switch off as delivered

- Dart program: 456 logic checks, random tests, 19 simulator tests, 10 client tests, 13 page checks: passed.
- Random tests with the switch on: seeds 7 and 99 passed. Seed 1 fails one episode of 8000 (a release ends in `PODS_JAM`).
  **Version 4.9 fails the same episode in the same way**, and so does 5.0 with the switch off: not from the leg, not new.
  `run_tests.sh` uses other seeds and does not see it. To repeat: `./fuzz_logic 1 1653 1652`. Not repaired here.
- Rover program, fast and slow: 746 passed.
- Whole missions (`systest/batch.sh 2`): 23 of 23 passed.
- Paper tests (`docs/build`, `kedge/round11`): 555 passed, 1 failed because this machine lacks the package `trimesh`.

After the last merge of `dart-v1` (rover program changes there): rover tests 767 passed, dart tests passed, and six of the whole
missions run again, all passed. The paper tests have the one `trimesh` failure left.
