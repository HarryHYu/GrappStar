# First tests, from the table to the garden

Every single part has its own test sheet: the base stages in `base/stages` (0 to 5), the dart in its fit test sheet, its run sheet and
`firmware/dart/BENCH_TEST.md`. This page says in which order they come and what follows when both machines work: the tests of both together.

Do them in order. When one fails, stop there, write down what happened, send a photo or a film, and do not try the next one.

**For every test:** battery unplugged before you touch a wire or a gear. From the first spring on: safety glasses for everybody, nobody in front, nobody
within 5 m beside the flight path, an adult with you, the two cards `docs/safety/TEST_DAY_CARD_HAND.pdf` (or `TEST_DAY_CARD_MOTOR.pdf`) and `EMERGENCY_CARD.pdf` printed. The real dart is never shot without
the rope tied on; only the dummy shots with the hand crank (A6) fly without it.

## A. Each machine alone

| Step | What | Sheet | Go on when |
|---|---|---|---|
| A1 | Dart: do the parts fit | `KEDGE_v37_after_the_print.pdf` (the small fit test was skipped) | the dry build goes together, the right-angle motor hangs on its shaft |
| A2 | Base: do the parts fit | `base/stages/1_fit_test` | the table is filled in |
| A3 | Base: how strong is the motor | `base/stages/2_motor` | the scale shows 2.2 kg or more for three springs, 1.5 kg or more for two |
| A4 | Base: the winch by hand | `base/stages/3_winch_by_hand` | the drum couples in and out thirty times without a miss, and is free again after each of ten lifts |
| A5 | Dart: built and wired, all motors turn the right way | run sheet (first power at its step 4.11, before the lid and the covers go on), then `firmware/dart/BENCH_TEST.md` steps 0 to 7 | every step passed |
| A6 | Base: the launcher by hand: first without springs, then with the strong black parts and one spring, then two or three, dummy dart | `base/stages/4_launcher` | five shots each in the range of the table, nothing cracked |
| A7 | Base: with motor and electronics, dummy dart | `base/stages/5_all_together`, `firmware/base/BENCH_TEST.md` | all six tests passed |
| A8 | Base: how hard it pulls | `firmware/base/CALIBRATION.md` section 4 | scale and screen agree within 3 N |

A1, A5 and part B belong to the dart, the others to the base. Neither waits for the other.

## B. The dart in the garden, by hand

| Step | What | Sheet | Go on when |
|---|---|---|---|
| B1 | One drill in your hand | `testkit/protocols/T1_drill_bite.pdf`, part A | past 2 cm and still going within 40 s, at 150 g in soft soil |
| B2 | It turns itself upright and drills in | `BENCH_TEST.md` step 9 | upright from its back and both sides, `ANCHORED`, comes out again after `RELEASE` |
| B3 | How hard can you pull | `kedge/DART_PULLTEST.md` test 2 | you know the lowest pull that moved it, for each soil |

Write the lowest number of B3 here: ____ N. The base's limit is 80 % of it, never over 40 N for the first pulls. On the rover a second limit comes on top: the tipping test (part E).

## C. Both together, on the ground

The base on its board on the grass with a heavy crate on it, not on the rover yet. Dart batteries charged. **Every time you change the springs, tell
the base how many are in** (`set springs 1`, 2 or 3): with the wrong number it can stop half way, or let go by itself.

Every shot the same way: dart in, tied to the rope (never an empty launcher with springs on, the bumpers would break); draw; look
from 2 m away that the rope lies straight (closer only with the **red safety bar in**, in the window just in front of the sled's cross piece); **red safety bar out**; everybody
behind the launcher; fire. Nobody in front, also not with the bar in: it stops the sled, not the dart.

| Step | Do | Good when |
|---|---|---|
| C1 | Dart with its plug OUT (no power), one spring, on the rope, over soft grass. Film from the side. 3 shots | flies nose first, the rope runs out without loops, about 1.6 m, nothing broken: look at nose, leg, arms, tail cover, rope |
| C2 | The same with two springs, 3 shots | about 3.4 m, nothing broken. This is the normal shot. The third spring for more distance and for a strong pull (the program allows 27 N at 2 m with two springs, 41 N with three) |
| C3 | Dart with power, only recording (`arm`, log only), two springs, 2 shots | after the landing it says `LANDED`, the flight log can be loaded. All motors still turn (keys 1, 2, 3 and back). Arms and leg fully folded again |
| C4 | Dart with power, `arm` with auto, two springs. The base winds gently while the dart drills (`creep`, or by hand 200 to 300 g on the rope) | turns upright by itself, drills in, `ANCHORED`. Try it 5 times and count |
| C5 | Pull: `tow` 15 N, then 25 N, then your limit from B3. Stand beside the rope, never in line with it | the dart holds, the base stops at the limit |
| C6 | `RELEASE`, then `retrieve`. Walk beside it the first times and keep it on its belly | drills out, comes home tail first, slides in, `SEATED` |
| C7 | C4 to C6 in one go, three times | nobody touches anything between the shot and `SEATED` |

C6 has never been tried on a real machine: the last 30 cm into the launcher are the most likely to go wrong. If it gets stuck, `stop`, battery out,
lay it in by hand and send a film.

## D. With the Jetson

1. First without any machine: `cd jetson && python3 -m grappstar serve --sim`, open http://localhost:8080 and run a whole mission on the screen.
2. Then base and dart connected, on the ground as in C, from the web page: C4 to C7 again.

## E. On the rover

The sheet for this part is `docs/rover/MOUNTING_SHEET.pdf` (where the launcher goes, how it is fixed, the balance point).

1. The rover screws first, the electronics box after: 4 of the 11 holes are under it. The LiPo strapped down. Wheels blocked. One shot with one spring, plug out: does the rover stay where it is?
2. Two springs, as C2.
3. **Tipping test, before the winch ever pulls.** The rope leaves the launcher about 55 cm above the ground, so a light rover falls onto its nose before the rope reaches full pull (calculated: a 5 kg rover at about 27 N), and the program does not notice it. Pull the rope by hand with the luggage scale until the rear wheels just lift: ____ N. **The limit is two thirds of that, or 80 % of B3, whichever is lower.**
4. Wheels free, on grass: anchor, `tow` with 10 N, 15 N, then up to your limit. First with the wheels only rolling, then the same spot with the wheels turning slowly, not faster than the rope comes in: how much less pull does it need? Nobody knows that number yet, write it down. One person watches only the rear wheels, with a finger on STOP. Does the rover roll toward the dart?
5. The whole mission from the web page.

**Passed** when the rover pulls itself 1 m toward the dart, the dart lets go, and comes home.

## Write down for every shot

| Date | Springs | Distance (m) | Dart ok? | Upright by itself? | `ANCHORED` after (s) | Pull that moved it (N) | What went wrong |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
