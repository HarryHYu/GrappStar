# Have it?

![Everything for the small tests on one table: cart, white card with the motor, forms, glasses, plastic dart, three garden pieces, small screw, scoop in a tray, luggage scale](../../media/what_is_in_the_box.jpg)
*Computer picture, not a photograph. What the small tests by hand need, at true size.*

`HAVE_IT.pdf`, two sides, made by `make_page.py`: 21 things that no paper of the project calls certain. Drawings in true size. The student looks for them, puts them beside the page and sends one photo. When the photo is there, write the answer here and take the thing off the page.

**Counted as certain, so not on the page:** motors, small boards, converters, cells, chargers, big battery and its two fused wires, 1 mm line, 40 inserts, camera and video sender (`kedge/CLAUDE.md` part 3, `base/spec/D51.md` part 8, `docs/LOG.md`). The inserts are drawn only because their width is not known.

**The small screws, added up:** 57 launcher + 5 dart = 62, and 11 for the launcher on the rover's plastic plate (`docs/rover/MOUNTING_SHEET.pdf`, point 3; metal under 4 mm: the same 11, with a nut) = **73**. The 11 were missing until 24 December 2026. Three more if the old screws of the motor's cover are gone.

**Why some doubt:** screws "not counted yet", springs "2 for certain, a 3rd perhaps" (`base/spec/ASSUMPTIONS.md`); battery board, video receiver and video stick only "ordered" (`kedge/CLAUDE.md`); soft plastic "no TPU in hand" in an early decision (D26), later files need it; the black roll "nobody told us your roll" (`BLACK_PLASTIC.md`). The bearings are "in hand" in one paper and "not there yet?" in another. All others: no paper says anything.

**Sheets of folders 1 to 3 that assumed a thing without saying so,** repaired at their source on 24 December 2026:

| Sheet | Assumed | Now says |
|---|---|---|
| 1, TODAY | all five things for the photo | one is missing: photo without it |
| 1, Pull it before you take it out | luggage scale | do the drill test without this page |
| 2, How hard is the ground | 8 or 4 mm rod, luggage scale | needle or peg, any thickness from 3 to 8 mm with its sum; leave the pull out |
| 3, The dart in one evening | 5 brass inserts | or tape |
| 3, Small dart plate | battery spring, metal plate | torch spring, card. Only for the try with the dummy |
| 3, Try the keys | steel bearing | stop and tell us, nothing replaces it |

Looked at and fine, they name a way out themselves: drill test, garden test, garden day, four drill ends, salt test, sand test, sand days, BOOK_1. The small screw and the garden test need the luggage scale and can not do without it.

**The replacements are judged, not tried.**

## Without a luggage scale

`PULL_WITHOUT_A_SCALE.pdf`, one side, made by `make_stick.py`: a round wooden stick, held at both ends, bends when the middle is pulled. The student marks it with water bottles, so nobody has to know his wood. Sums: `stick_scale.py`, checked by a second way in `stick_check.py`. **Nobody has built it.**

| Way | Up to | How wrong, by the sum | Why not, or why |
|---|---|---|---|
| **round stick, marked with bottles** | 15 kg, a thin one 3 kg | about 1.2 kg at 15, 0.8 at 5; thin stick 0.3 at 3, 0.2 at 1 | **chosen:** moves along with a long pull, the film keeps the highest pull, bad wood is found with 17 kg before |
| lever 1 to 4 on the kitchen scale | 15 kg | 2 to 3 % from the arm lengths | its foot must hold 11 kg sideways in loose soil, and 1 cm of way turns it 6 degrees. Not for ploughs, cart or scoop |
| bucket, cord over one round edge | 15 kg | 17 to 73 % (rubbing 0.10 to 0.35) | the pull is not level, the bucket falls |
| bucket over a low post and a branch | 15 kg | 37 to 200 % | the same |
| printed spring | not calculated | plastic creeps under load, and breaks without a warning | not tried |
| the launcher's own springs | 3.5 kg each | good | not before the police have answered |

It bends wood to 23 to 34 N/mm2 at 15 kg. A poor stick breaks at about 55, a good one at 110 (guessed): so no knot, tape round the middle, and the test with 17 kg.

**What the second way found.** The first page had a paper rider that the thread pushes along. **That was wrong:** a rider rubs with 0.05 to 0.3 N, the thread is only 2 to 5 N tight (both guessed), so the rider holds it back by 2.5 to 38 mm, and 1.6 mm are 1 kg. Now the phone films the thread. Also changed: marks within 10 seconds (wood goes on bending under the bottles, 2 to 5 %), and the check before going out with 10 kg instead of 5 (it finds damp wood twice as well). Small enough to leave: big bend and triangle +1.8 % at 15 kg, middle loop 2 cm beside the middle 0.3 %, crooked stick 1.3 %, tape 0 % because the marks are made with it. **Ten degrees beside:** the stick turns by itself into the line of the pull when only the hand stick is held; held by force it shows 1.5 % too little.
