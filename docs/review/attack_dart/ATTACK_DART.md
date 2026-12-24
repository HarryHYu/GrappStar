# Attack on the dart, round 10

23 December 2026. A sceptical outsider tried to show that the dart will not work. **Everything here is calculated or measured in the drawing (`kedge/out38`). No dart was thrown, nothing was printed.** Words used: MEASURED = read from the drawing, CALCULATED = a sum or simulation, GUESSED = nobody knows yet.

## The answer

I could not show that it must fail. I found **one attack that can kill the dart at every landing**, one that eats about 40 % of the hold, and one test in our own sheet that can break the body.

| | Attack | Sure? | |
|---|---|---|---|
| 1 | The landing throws the battery cells off their contact, and they may stay off | opens: 90 %. Stays off: 50 % | **MUST** |
| 2 | Our own rope test (15 kg) can crack the body | 40 % that it does harm | **MUST** (one number) |
| 3 | The rope pulls from the side: at 30 degrees 57 to 65 % of the hold is left | 75 % | **SHOULD** |
| 4 | The thin ring of the PLA drill cracks after some hard pulls | 45 % | **SHOULD** |
| 5 | The points do not bite in a normal lawn | 65 % | **SHOULD** (known) |
| 6 | The camera looks out of an open hole and hits the ground first | 85 % | **SHOULD** |
| 7 | A flat landing twists the arms on their motor | 50 % for a flat landing | **SHOULD** |
| 8 | Small things | | NICE |

The percentages are my own judgement.

## 1 MUST. The cells leave the rear contact, and may not come back

**What happens.** Only the front spring presses the cells to the rear plate. When the nose hits, both cells (54 g, GUESSED) want to fly on to the nose and squeeze that spring.

- The contact opens at a braking of 13 to 43 g. CALCULATED from the spring (3 to 8 N, GUESSED) and the rubbing of the soft clamps.
- The simulated landings brake with 68 to 88 g (dug bed), 147 to 185 g (lawn), 208 to 369 g (firm lawn). `fig1_cells.png`. By hand: 7.3 m/s stopped in 15 mm is 181 g.

A short gap is known and planned for: the capacitor bridges a little, and the program starts again. **New is this:** the clamps that stop the rattling also hold the cells where the landing has pushed them. The spring must push both cells back against the rubbing:

| Clamp force a cell | rubbing 0.3 | 0.4 | 0.6 |
|---|---|---|---|
| 3 N (print error) | 3.8 N | 5.0 N | 7.5 N |
| 6 N (as designed) | 7.4 N | 9.8 N | 14.7 N |

Nobody has measured the spring. If it is weaker than the number in the table, the dart lies dead on the lawn and must be opened. In 20 of the 30 simulated landings with the weak spring the gap was still over 0.5 mm at the end; that count hangs on the guessed forces, so do not quote it.

Also: our wiring sheet says the battery board sleeps after cells go in and needs a resistor to wake. A landing is the same event. The bench test for this (`firmware/dart/BENCH_TEST.md`, step 1.5) lifts the cell by hand and lets it go. It does not test whether the cell **stays** off.

**Smallest repair.** Print a soft ring for the space round the front spring (MEASURED: 3.6 mm of room). Middle open for the spring, three feet of 2.5 x 2.5 mm, 4.0 mm high. Squeezed by 0.4 mm they push with about 49 N (CALCULATED, soft plastic 26 MPa, may be twice that). That beats the rubbing 3 to 1, and holds the cells still up to about 90 g plus the rubbing. Above that the contact opens a little, but the cells come back. Try the ring by hand first: it must not bend the thin front wall.

**10 minute test.** Cells, clamps and spring in the open body, loop plug out, meter on volts at the white 3-pin socket (pins 1 and 3). With a plastic stick push the rear cell 2 mm to the nose, **let go**. Ten times.
- Voltage back each time by itself: I am wrong about "stays off".
- 0 V once: build the ring first.

Then plug in and drop the dart nose first from 1 m onto a folded towel, five times. Page still there: good.

## 2 MUST. The rope test in the run sheet is harder than the part is allowed to be

The run sheet (section 9, step 6) asks for **150 N (15 kg)** on the black body. The rope sits round a small printed post. The team's own sum gives at 75 N between 7.9 and 12.1 MPa across the layers, with 20 allowed. At 150 N that is **15.8 to 24.2 MPa** (CALCULATED, twice the team's number). So the test can start a crack that you cannot see, in the biggest part (48 g, 3.4 hours). Black nylon that has taken up water is weaker still.

The program stops the winch at 50 N at most. *Corrected on 24 December: here stood "the winch stalls at about 75 N". Wrong: 75 N is what its parts are drawn for. By the motor guess it could pull about 170 N; two bits of filament in its small gear cut at about 100 to 200 N.*

**Smallest repair.** Write **80 N (8 kg)** instead of 150 N in `kedge/runsheet37.py:290` and `kedge/DART_PULLTEST.md:83`. That is over everything the program allows, and only 8.4 to 12.9 MPa.

**10 minute test.** Print only the tail 15 mm of the body in black nylon, thread the rope, pull with the luggage scale until it breaks. Over 25 kg: I am wrong.

## 3 SHOULD. The rope rarely pulls straight back

The dart falls, tumbles and rolls upright. Nothing turns its tail to the rover. The team's soil sum only knows a pull straight back. I made the same sum in 3D (`pull_angle.py`, same soils).

| Rope to the side | 0 | 15 | 30 | 45 | 60 | 90 degrees |
|---|---|---|---|---|---|---|
| Hold left, loam | 100 % | 89 % | **57 %** | 42 % | 35 % | 28 % |
| Dug bed | 100 % | 89 % | 58 % | 43 % | 36 % | 29 % |
| Dry sand | 100 % | 89 % | 65 % | 47 % | 39 % | 33 % |

Picture: `fig2_side_pull.png`.

So the 38 N in loam becomes about 22 N at 30 degrees. The two drills stand only 46 mm apart: one is pushed in, one is pulled out. Use the percentages, not my absolute numbers: straight back my 3D sum gives 53 N in loam where the team's plane sum gives 43 for the same soil. A dart that turns slowly in soft soil may gain some of this back. The mission program has no word about this angle (I searched it).

**Smallest repair.** No part. After standing up and before drilling, look at the dart: is the tail within 20 degrees of the rover? If not, let go and throw again, or drive the rover until it is in line. Write that into the test sheet and as a question into the mission program.

**10 minute test.** Garden bed, drills in, scale pulls straight back; new spot, pull 30 degrees to the side. Three times each. Same force: I am wrong.

## 4 SHOULD. The thin ring at the root of the PLA drill

The drill sits on the arm's tube with a sleeve of PLA. MEASURED: wall 1.2 mm, **0.6 mm over the groove for the paperclip**, 0.2 mm of play a side. A side pull presses this sleeve oval at two short places. The old check only looked at the solid part of the drill (7.2 MPa at 75 N) and never at the sleeve.

Picture: `fig3_drill_ring.png`.

| Pull on the rope | Round the ring | Across the layers |
|---|---|---|
| 40 N | 26 MPa | 15 MPa |
| 50 N | 30 MPa | 18 MPa |
| 75 N (what the parts are drawn for) | 40 MPa | 24 MPa |
| PLA takes about | 40 | 15 |

CALCULATED with a 3D finite element model (`hub_ring.py`; a finer mesh changes it by under 5 %; the force pair agrees with a hand sum). What it does not have: the hole for the paperclip and shocks (worse), and the steel motor shaft, which touches the inside of the drill and takes maybe a third of the load (better). So the true margin is about 1 to 1.5, not the 3.8 in the old table. If the play prints as 0.35 instead of 0.2 the stress grows by a quarter. If it prints as 0.1 it falls by a fifth.

**Smallest repair.** Print the two drills in the black nylon too (about 14 g, 1 hour). It is about twice as strong across the layers, and it does not go soft in a hot car, which PLA does from about 55 C. Until then: PLA drills only up to 40 N, and look for white lines after each session, 17 mm from the sleeve's open end first, then at the ring.

**10 minute test.** One PLA drill on its arm, arm in a vice, a bucket on a string 78 mm from the hinge. 2 kg is a 40 N pull, 3.8 kg a 75 N pull. Ten times each. No crack at 3.8 kg: I am wrong.

## 5 SHOULD. The first 10 mm in a lawn (known, and not solved)

The team says it itself (`kedge/soil/SOIL_CHECK.md` 4.3), and my sum agrees. The dart weighs 2.5 N, both points together carry about 1.1 N of it. A moist lawn wants 0.9 to 5 N for each point. So with a loose rope most lawn throws end with drills that scratch. With a 2 to 3 N pull after standing up, about half bite. Before standing up more than 1 N of pull stops the righting, so the order matters.

**Smallest repair.** First yard day: dug bed only, or a lawn watered an hour before. Pull gently only after the dart stands.
**10 minute test.** The drill bite test in the run sheet (section 9, step 7), on the real lawn, before the black parts are printed.

## 6 SHOULD. The lens hits first

MEASURED: the hole in the soft nose is open right through, the lens stands 1.2 mm behind the front (`fig4_lens.png`). The nose digs in several mm at each landing, so earth is pressed onto the lens, and on a stone the glass takes the blow and passes it to the camera board. After the first landing the picture is probably gone, and the program wants you to look at the video.

**Smallest repair.** First throws without a camera (the sheet allows this for its wires; leave the camera itself out too, with a printed dummy or a rolled strip of the soft plastic in its place). Later: a round window cut from clear packaging, taped behind the hole, and the lens 3 mm further back.
**10 minute test.** Drop a nose with an old lens or a glass bead in it from 2.7 m into damp earth. Clean after five drops: I am wrong.

## 7 SHOULD. The arms' drive in a flat landing

The two thick round shafts are pressed on the small motor shaft. Each holds 0.47 N m without friction, about 0.98 with (team's sum). The motor's gear holds about 0.6 N m **for both arms together**: that is GUESSED by the team from shop pages. So the gear, which you cannot print again, may give first, not the plastic.

- Normal throw (body 48 to 78 degrees nose down): 0.1 to 0.9 N m an arm, median 0.3. That is just at the guessed gear limit. My sum and the team's (0.3 to 0.5 on a lawn) agree.
- Flat landing (low rail, or thrown by hand; body 22 to 32 degrees down) on a lawn: 1.4 to 2.4 N m an arm. The arm turns 4 to 12 degrees on its shaft at 0.47 N m. The dart can still drill in, as the team says, but not fold up neatly.

**Smallest repair.** No flat throws: rail at 34 degrees, never by hand. After every landing: do the arms still lie at the body? Take spare round shafts along (1.5 g each).
**10 minute test.** Bench test step 3b exists and is right. Do it **before** the first throw, and again after the fifth landing.

## 8 NICE

- **Lower edge of the drill's sleeve.** MEASURED: its hole has no bevel on the bed side. A first layer squashed 0.2 mm inwards uses up all the play exactly at the shoulder: the drill rubs or sticks. Repair: take the inner edge off with a knife, 0.5 mm. Test: it spins by hand.
- **Blunt points.** Points of 0.6 mm PLA break on the first stone and wear in sand (I have no wear number I trust). One spare pair in the bag.
- **Very long drilling.** At the program's limit (150 s) all the heat of a drill motor would warm it by up to 45 K. On a hot day the PLA sleeve gets soft. The 60 s rest in the program helps. Normal drilling of 15 s: 4 K, no problem.

## Attacks that did not succeed

| Attack | Why it failed |
|---|---|
| Rope pulls upward to a high launcher | Up to 25 degrees upward costs only about 8 to 12 % of the hold (`pull_angle.txt`) |
| Small six-sided pieces on the leg motor slip while the dart is lifted | Lifting needs 0.14 to 0.15 N m in all, one piece alone holds 0.18 to 0.38. The 0.78 in the round 10 table belongs to a much larger, rare load |
| The nuts on the drills unscrew while drilling in | I followed both threads: drilling in turns each nut against its insert |
| The full pull lands on the arm motor if the drills stop early, or after a restart | Already stopped in the mission program: 5 N at most unless the dart says its arms are down |
| New drills hit the body on the way out | The team's test with the turning drill (0 of 18) covers it. I did not repeat it |
| Motor heat melts PLA in normal use | 4 K in 15 s, 24 K in 90 s with no cooling at all |
| Tail screws tear out of the thin 1.3 mm wall | They carry no rope pull. A crooked insert there looks bad but holds the cover |
| Drill points stab the ground when it lands on its tail | They end 3.4 mm before the tail end, and the flight sum always gives nose first at 34 degrees |

## What I could not check

Clay and sand, warping, crooked inserts and cold were looked at afterwards: `ATTACK_DART_2.md`.

- **The battery spring, the arm motor's gear and the weight of the cells.** The first two decide attacks 1 and 7. Measure them first.
- Real hands and real wires: I read all steps, but did not redo the wire paths.
- Warped black nylon, sagging holes and crooked inserts: only the fit test and the first plastic dart show them.
- Wet clay and sand inside the hinges and the drill's 0.2 mm gap.
- Cold batteries.
- The landing model is rough: the ground is one hardness number, the rope is missing, and after the first blow the tumbling is only a sketch. Trust the braking at the first hit to a factor of 2.

## Files

`evidence/`, run from the top folder with the packages of `kedge/requirements.txt`: `landing.py` (flat landings) and `landing_real.py` (normal throw), `pull_angle.py`, `hub_ring.py`, `sums.py` (small sums and measurements), `figures.py`. The `.txt` and `.json` beside them are the results. Each takes under a minute.
