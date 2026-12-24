# The two evenings on which somebody can be hurt

24 December 2026. BOOK_3 (springs, first shot), the card for the hand shot, the emergency card, and the paper for the first pull of the winch (`firmware/base/CALIBRATION.md`, part 4). Read as a tired 17 year old with one helper too few. **MEASURED** = in the drawing, **CALCULATED** = own or project sum, chances are **GUESSED**. Nothing was built, drawn or fired.

**Answer.** Two sentences were wrong, not only missing: the pull test that must come before the first spring stood after it, and the line that catches a broken spring was too short. Both are repaired. No guard has to be printed: the board in front of the face, the line in the spring and the red bar are enough, if they come at the right step.

## Springs and first shot: chance x damage

| | What lets go | Which way, and who is there | Chance | Damage | Cure, now in BOOK_3 |
|---|---|---|---|---|---|
| 1 | **The brake was never tried without a spring.** "First a pull test without springs" stood on page 4, the spring goes on on page 3. A tired reader pulls 5 kg on the yoke with the spring on | sled and dart forward, 4 m/s with one spring (CALCULATED); a hand is at the yoke | high | hand, eye | the pull test is now step 1 of "The first spring": no spring is on, not even one |
| 2 | **The catching line stops the draw.** "Loop of 60 cm round both pins": tied as a ring it ends at 26 cm. The pins stand 19 cm apart at rest and **43 cm drawn (MEASURED)** | it pulls tight after about 7 cm. He pushes harder; pin, fork or knot gives way beside his arm | high | eye, broken yoke | 70 cm piece, a small loop at each end, 48 cm from loop to loop, made on the table before the spring goes on |
| 3 | **Somebody walks in front** in the minute of drawing, or in the 10 minutes of the brake test | dart forward, 1.8 to 5.4 m, up to 7 m | medium | eye: one spring gives 28 times what a hard toy dart may have | one person watches the front all the time; look once more before the bar comes out |
| 4 | **Something else fails while it is drawn, by hand:** crank off, dummy fell out, gears locked by sand. The emergency card spoke only of the motor | forward. A hand reaches into the rail | medium | hand, eye | emergency card, box 4: four lines for the launcher without a motor |
| 5 | **Two people for three jobs** (crank, adult, watcher) | | high | makes 3 and 4 likely | "One is missing: no spring goes on" |
| 6 | **The evening itself.** The spring goes on at the kitchen table, the shot is tomorrow | the first test needs 20 m of free space; until then it lies loaded in a room | medium | hand, eye | put it on at the marked place, in daylight, not the evening before |
| 7 | **He draws before he has read how.** The 10 minute test says "draw", the rules for the crank stand on the next page | handle comes back when the brake is bad, at the face or the wrist | medium | bruise, tooth | "Nobody draws yet": read "A shot" aloud first |
| 8 | **Spring slips out of the pliers** | the loop snaps to the front, the hand with the pliers to the rear, both near the face. About 7 N at rest, 10 N while pulling | medium | eye | face beside the launcher, never over the spring or in front |
| 9 | **Taking the springs off** had no steps at all | pin out: the loop snaps forward | medium | finger, eye | five short steps at the end of page 6 |
| 10 | **Finger in the window** while the red bar goes in | the yoke comes forward onto the bar | low | crushed or cut finger | brake first (handle light), bar only by its handle |

**Said in time already:** glasses (page 1), adult (page 1, a condition for opening the book), nobody in front (page 1), board before the face (before the first push), "never let go of the crank" (at the push), only one way back to "unloaded and safe": shoot the dummy (page 5, step 4), brake is bad (page 4), sled test cord off (the card). **Said too late until today:** pull test, line in the spring, how to draw, the watcher.

## Winch evening: chance x damage

| | What | Cure, now in CALIBRATION.md part 4 |
|---|---|---|
| 1 | **The first pull was done with two or three springs on.** They only had to hold the sled at the front. A wrong command, or a jog that lasts too long, and the launcher is loaded with somebody beside the rope | no springs: strong cord where they would sit, as in the tipping test. Afterwards two people say "cord off" |
| 2 | **Hand at the drum or the line while the motor can start** (the line is pulled loose three times) | `stop` and yellow plug out before a hand goes there, every time |
| 3 | **Line, scale or knot lets go.** The rubber holds about 2 J at 25 N (CALCULATED), as much as a shot with one spring | towel over the line, 3 m to the side, nobody in line on either end |
| 4 | **40 N at once** | was right already: 10, then 25 N, on a post, never on the dart |
| 5 | **Bottle test, crank slips** | towel under the bottle, let it spin (BOOK_1, page 7, since this morning) |

## The card "It is loaded, what now?"

It exists: `EMERGENCY_CARD`, box 4, and the first two lines under "After every shot" on both test day cards. Tried against the list above: bad brake, yoke leaning on the bar, sled hanging on the line, no free window, broken spring were there. **Missing were the cases by hand** (number 4). They are in box 4 now; the letters became 7 % smaller for it, still one page. "One spring: shoot it empty" is CALCULATED: about 500 N on the stop, made for 559. With two it would be about 710: so no.

## The slack line after the shot (sum: `springs/springs.py`, CALCULATED)

**It can get caught between two turns, and that does no harm.** The line is 48 cm long, the pins stand 43 cm apart drawn and 19 cm with the sled at the front: 29 cm of slack. That fits inside the spring, lying round about 11 times against the inner wall. Drawn, the turns stand 2.7 mm apart, so the 1 mm line can slip between them. When the spring closes the gaps go down to 0.24 mm: the caught line is squeezed with about 8 N, it breaks at 667. It lets go again in the next draw, as soon as the spring is longer than 26 cm. The real danger is a loop that hangs **out** at an end: on the left the crank turns there. So one sentence stands after every shot: look at the line, sled at the front, pull it straight and push it back in.

## How strong are his springs?

**Nothing in the student's papers asked.** The hang test (1, 2, 3 kg) stood only in papers for us. It is now step 1 before any spring, and a box on the hand card.

| 3 kg on one spring | Stronger than counted by | What then |
|---|---|---|
| 39 cm long | 0 | go on |
| 36 cm | 12 % | still go on: the brake, which has a factor of only 1.4 against a let go crank with three springs, keeps about 1.25 |
| **35 cm** | 15 % | **nobody draws**, send the number |
| 30 cm | 50 % | another spring. Two of them are like three of ours, three are beyond the front stop (made for 559 N) and the brake |
| over 42 cm | 11 % weaker | worn: not used |

## Two fresh readers (24 December, after the repair)

- **The student** stalled at the pull test: the luggage scale was not on the list, and nothing said how the sled gets to the front again. Also: our new line on the emergency card forgot the yoke that leans on the bar; the shield had nothing to lean on; a third hand was missing for the line's loop. All repaired.
- **The adult** did not know their job: the card said only "an adult is there", the book once put them at the crank, and "nobody touches anything" fought with "never let go of the crank". Now one paragraph on the hand card: the adult watches, says "Clear" and "Stop", and takes the crank only when something went wrong. After "Stop" the hand at the crank holds on.

## Not checked

Real friction, real springs, how a pin behaves when a line pulls at it. The program was not touched.
