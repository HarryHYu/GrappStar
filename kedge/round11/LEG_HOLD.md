# The leg out in front, 90 seconds, twenty times: does it last?

24 December 2026. **CALCULATED, nothing tried.** Sums: `leg_hold.py`, results in `checks/leg_hold.txt`. The idea: the leg stands in front of the nose while the drills start, so each drill gets 47 g of push instead of 26 (`docs/next_version/drill_bite/MORE_PUSH.md`).

**Answer: the leg, its two rings and its motor last, with 2 to 5 times to spare. The drill motors do not: 90 seconds twenty times in a row would overheat them. Ten minutes of pause between two tries.** And one mistake breaks the leg: the tail comes down while the leg is still out.

## The leg

The foot carries 0.66 N, as much as a small egg weighs. That turns at the hinge with 0.08 N m, for a moment 0.11 while the leg swings out.

| Part | Holds | For a moment, or with 1 N of rope | Shaken, load swings to twice (GUESSED) |
|---|---|---|---|
| Rings of the leg, badly dried black roll (12 MPa, GUESSED) | 4.8 times | 3.6 | **2.4** |
| The same, good layers (30) | 12 | 9 | 6 |
| Six-sided piece on the motor's steel shaft | 4.1 | 3.1 | **2.1** |
| Six-sided piece, twisted | 11 | 8 | 5 |
| Rings in plain plastic | 6 | 4.5 | 3 |

70 % of the load is taken on one side. Always over the 1.5 that we ask.

- **Time:** twenty times 90 seconds are 30 minutes of load. The rings see 2.5 MPa. Plain plastic began to creep at 7.5 to 10 MPa within an hour (papers in `docs/review/attack_launcher/WHICH_BLACK_ANSWER.md`). For our black plastic we have no number.
- **Shaking:** about 3000 shakes. At a sixth to a fifth of what bad layers hold we expect no crack. A judgement, no sum.

## The leg's motor

- **Holding costs no current.** It is a worm motor: it stands still by itself. It holds 39 to 52 % of what it can turn (0.21 N m, GUESSED from its current).
- **Heat:** out and back about 1 degree. No problem.
- **What no sum tells:** whether the worm creeps backwards when the drills shake it. Then the leg gives way slowly and the push is gone. Nothing breaks. **Test it first, see below.**

## The drill motors are the weak place

At most 45 degrees warmer in 150 seconds (`docs/review/attack_dart/ATTACK_DART.md`), so up to 27 in 90.

| Pause between two tries | After twenty tries, warmer by up to |
|---|---|
| none | 184 degrees: burnt long before |
| 1 minute, as the program asks today | 121: too hot |
| 5 minutes | 56 |
| **10 minutes** | **40** |

A drill that turns easily stays much cooler. How fast the motor cools (10 minutes) is GUESSED. **Rule until somebody has measured: hold a finger on the arm after each try. Too warm to keep it there: wait.** The plain dart gets soft from 45 degrees, so there at most three tries in a row, then half an hour.

## What breaks it

- **Tail down, leg still out.** The drills then screw the dart onto the foot with up to 11 N. Bad layers break at 3 N. So the leg goes back when the tail has sunk 5 degrees since it went out, always before the tail is down. The program must not count on one sign alone: no answer from the motion sensor means leg back first.
- **5 N of rope by mistake:** up to 0.6 N m, the six-sided piece may slip (`leg_long/LEG_LONG_FOOT.md`).

## Test before the program gets it, 10 minutes, no soil

Dart on the table edge, leg out by its motor, power off. **70 g on a thread at the end of the leg, 90 seconds, both drills turning in the air.** Pen mark at the leg's hinge.

- The mark has not moved, and the leg has not sunk by 2 mm: good.
- It sinks: the worm creeps. Then the program has to push the leg out again every 10 seconds, or the idea is dead.

The check with the 250 ml bottle (run sheet, section 9) loads the leg more than three times as much, but standing still.
