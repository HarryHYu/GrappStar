# Every place where a motor runs straight from a battery

24 December 2026. Read as an electronics person who hands the page to a beginner. **Repaired the same day** (DIG_IN.md by its own team): they now point to one sheet, [MOTOR_LEAD.pdf](../../build/MOTOR_LEAD.pdf), or to the board of evening D. The "flat sides up" sentence of the dart now takes one AA battery (1.5 V), with the converter if that is too weak (page check team). The table shows what they said before. Nothing was tried. The question for each: which fuse, where is the switch, which way round, how are the wires joined, how long may the motor stand still?

**The fuse does not protect the motor.** A drill motor that stands still takes about 0.35 A at 8 V and 0.52 A at 12 V (calculated from a measured pair). A 10 A fuse never notices that. At 12 V it gets about 1 degree hotter every second. The fuse is there for one thing: two bare wires that touch.

## Worst first

| File | What is missing | The sentence |
|---|---|---|
| `kedge/pack_v38/img/KEDGE_round10_build_in_pictures.md` line 82, `kedge/pack_v37/img/KEDGE_v37_build_in_pictures.md` line 76, and the student's `1_Build_the_dart.pdf` ("Flat sides up") | **A bare round cell, two loose wires held by hand, no fuse.** If they touch, the wire glows. ELECTRONICS_BUILD 4.0 A does the same job with the fused converter | "Clip the two tabs to the helper converter (8.0 volts, on the battery wire with the 10 A fuse). Battery in for less than a second, out, again and again, until the flat side looks up. **Never straight from a battery cell.**" |
| `jetson_smart/DIG_IN.md` | Which fuse, how the wires are joined, where the switch is, which way it turns, how long it may stand still. Step 6 swaps wires in the middle of a try | New text sent to that team: the board of evening D, `wheel`. No swapping: hold "back" |
| `docs/next_version/set_before/TEST_SHEET.md` part 2, step 2 | "Switch off at 0.25 A" by eye, on 12 V, with one hand on the bottle. No switch is named, nor the fuse, nor the joints | "Use the board of evening D (`firmware/set_before`): press *table*, hold *right*. It stops by itself at 0.19 A. A second person holds the button." |
| `base/stages/2_motor/img/2_motor.md`, tests 1 and 2 (also `HOW_TO_BUILD_2_motor_side.pdf`) | How the wires are joined, and which fuse. This big motor can take 12 A or more when it stands still (guess): **thin clip leads get hot** | "Use the battery wire with the **20 A** fuse. Twist 2 cm of bare wire together, tape round each joint by itself (no screw terminals are on the parts list). No thin clip leads. The yellow plug is the switch: one person holds it and does nothing else." |
| `testkit/protocols/T1_drill_bite.md`, step 3 (also `5_One_drill_in_the_soil.pdf`) | "Let it go on until it stops by itself" leaves the motor standing under power | "It stands still? **Battery out within 2 seconds**, then measure how deep it is." And: "The battery plug is the switch. A second person holds it." |
| `docs/safety/SMALL_TESTS_CARD.md`, line 41 | How long it may stand still | "Motor: battery only through a fuse. **It stands still: plug out within 2 seconds.** Plug out before a hand goes to the screw." |
| `docs/next_version/set_before/KIT.md`, lines 50 and 51 | "0.13 N m, that is about 0.25 A": the same current can mean 0.11 to 0.2 N m (calculated), nobody has measured it | "Evening D measures it: the heaviest water bottle it can lift." |

## Fine as they are

- `docs/build/ELECTRONICS_BUILD.md` 4.0 A and D5, `docs/build/ELECTRONICS_BENCH.pdf` evening C, the wire guide: 8.0 V converter, 10 A fuse, one second, plug as switch.
- `firmware/base/BENCH_TEST.md` and ELECTRONICS_BUILD B10 to B12: 20 A fuse, polarity measured first, one hand on the yellow plug.
- `testkit/protocols/T6_winch.md`: the motor runs through the launcher's program and its STOP.
- `docs/next_version/wheel_test/WHEEL_TEST.md`, the first hour, BITE_TEST, the winch by hand: no motor at all.

**Searched:** the building, test, safety and student papers, for motor together with battery, clip, fuse, volts or seconds. Not searched: old packs (`dist_*`) and the reviews of others. A page that says it only in a picture would have been missed.
