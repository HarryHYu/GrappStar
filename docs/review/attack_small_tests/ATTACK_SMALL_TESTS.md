# Attack on the small tests: who can get hurt, what can spoil a result

24 December 2026. Drill by hand, garden pulls, ten centimetre screw, sand day, kitchen table, hand winch on a cart. **Nobody has done any of them.** Energies are CALCULATED with GUESSED stretch of the cord (`evidence/energies.py`, `energies.txt`). Scores are judgement.

**In short.** Most of these tests are as harmless as gardening. **Three things are not:** pulls with 15 kg on the wrong cord, digging where a cable may lie, and hours in the January sun. The printed pieces that snap are *not* the danger, the cord is. New: `docs/safety/SMALL_TESTS_CARD.pdf`, part 3b in the hazard analysis, page 2 of the risk assessment.

## 1. What flies, snaps, slips or cuts

| What | Energy | Honest verdict |
|---|---|---|
| 3 m of our 1 mm line at 5, 10, 15 kg | 0.2, 0.8, 1.7 J | a light thing at 3 to 9 m/s. Eye: yes. Else: harmless |
| 3 m of ordinary polyester or cotton cord | 0.7, 2.9, 6.6 J | at 15 kg not small |
| **3 m of nylon** | 2.5, 9.8, **22 J** | **more than the dart with three springs (8.5 J).** The garden sheet says "does not stretch", but not "no nylon" |
| Elastic cord at 5 kg | 15 J | never |
| Printed screw that snaps at its stop | 0.02 to 0.15 J, thick stick at 15 kg 0.4 J | splinters at a few m/s: glasses, that is all |
| Scale of 150 g torn out of the hand at 15 kg | 1 J with our line, 11 J with nylon | hold the scale, not the hook |
| Person at 15 kg | backwards with about 0.5 m/s | a fall on the back if you lean. Nothing behind you |
| Hammer, 300 g | 2.4 to 5.4 J | a blue thumb |
| Bottle from the screw's slide; cart with 5 kg from a table | 5 J; 37 J | closed shoes. Load the cart on the floor |
| 1 kg of push on a drill point 0.6 mm wide | 35 MPa | goes into a hand easily. Small but dirty: tetanus question |

For comparison: a hard toy may have 0.08 J, the dart with one spring brings 2.3 J.

## 2. The ground

- The tests go **4 to 20 cm** deep (drill 4 to 10, sticks 8, screw 10, fork screws 15, sand lanes 20). Rare that a cable lies there, but a wire to a shed or garden light can, and that is the one event here that can kill. All soil sheets say "not where cables lie". **None says how to find out.**
- Australia has a free service for plans, byda.com.au. That it is free for homeowners and meant for any depth I read only in search extracts, its pages refused to open. Whether the plans show the lines inside a garden I could not check. So the card asks for both: plans, and 1 m away from every likely line (judgement).
- **Park or beach:** I found no council rule that names small holes. One Sydney council lists under section 632 of the Local Government Act what is forbidden in its parks; damaging plants is there, digging is not named. Surf Life Saving NSW calls large holes on beaches a hazard ([Region](https://region.com.au/?p=838649)). So: ask first, small holes, fill them.
- Soil: [NSW Health](https://www.health.nsw.gov.au/Infectious/factsheets/Pages/legionnaires_disease.aspx) advises gloves, little dust and washed hands. Dirty puncture: [see a doctor](https://www.healthdirect.gov.au/tetanus).

## 3. Sun and heat

The garden plan has 24 pulls in the morning and 40 in the afternoon, at its own guess of 3 minutes: **3.2 hours of pulling in January**, and the sheet has no word about hat, water or shade. The sand sheet has. [Heatstroke](https://www.healthdirect.gov.au/heatstroke) is an emergency, 000.

## 4. Findings for the teams

| | Test | Finding | Repair, only words |
|---|---|---|---|
| G1 | Garden | **MUST.** Nylon passes for "strong cord" | "Your 1 mm line, or a cord of which 2 m get less than 2 cm longer at 5 kg. No nylon" |
| G2 | Garden | **MUST.** "Not where pipes lie" without a way to know; no adult is named | the adult gets the plans and shows the spot; adult there above 5 kg |
| G3 | Garden | **MUST.** 3.2 hours in January sun, nothing about it. Drying soil and tired arms also spoil the afternoon's numbers | rounds 1 to 12 before 10 in the morning, rounds 16 to 25 on another day |
| B1 | Drill | **SHOULD, spoils the result.** 8 lines x 3 tries x 40 turns = **up to 960 turns**. That is 16 minutes of pure turning, so not 20 minutes in all, more like one to one and a half hours (GUESSED). The order is always bed first, 1 kg last: tired fingers and an unsteady push fall on "ordinary ground", the line that decides | ordinary ground first, order of the pushes drawn from a cup, bed on another day |
| K1 | Short screw | **MUST.** "12 V" with no word about the source. A lithium battery without a fuse can burn a hand | "only through a fuse", plug out before a hand goes to the screw, adult when the motor runs |
| C1 | Printed cart | **SHOULD.** The page says stop at 15 kg for every load. By the team's own sums on hard ground the rear wheels lift at 3.9 kg (2 kg cart), 5.9 (3 kg), 9.8 (5 kg), and dug in the 2 kg cart at about 7 kg: bottles fall, the number is spoiled | stop at 3.5, 5.5 and 9 kg on hard ground; 6 kg for the 2 kg cart in sand; load it on the floor |
| S1 | Sand | **SHOULD.** Page one names no cord; the long page says "does not stretch" | the same cord sentence as G1 |
| T | Kitchen table | nothing found. A good test | |

**Hand winch on a cart** has no sheet yet. What it must say before anybody turns the crank: stop kilos and how one sees them, what happens when the hand lets go of the crank, fingers away from the drum while the line is tight, nobody in line, who holds the cart, what fails first and how much energy is in it then. Until then the card says "do not do it".

## 5. How the card works

`docs/safety/small_tests.py` reads every stop number out of the test sheets and writes the table, `make_safety.py` calls it. Changes a sheet its number, the card follows; changes a sheet its sentence, the program stops instead of printing an old number. The row of the printed cart comes by itself when its folder is merged. The words about dangers are typed.

**Not checked:** real stretch of any cord, council rules of a certain place, the cable plans themselves, any test in real life.
