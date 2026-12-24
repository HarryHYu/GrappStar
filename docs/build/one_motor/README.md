# One motor, one cable

[ONE_MOTOR.pdf](ONE_MOTOR.pdf), one sheet: front = step 0, the motor alone; back = the dart and the film. **Can the leg alone turn the plastic dart from its back to its belly, fed by two thin wires, no cell, no board? By the sums yes. Nobody has tried it.**

| What | Number | Kind |
|---|---|---|
| Weight of the plastic dart with the leg motor and drills | 131 g | CALCULATED |
| Torque needed: hand sum / simulation | 0.066 / 0.057 to 0.063 N m | CALCULATED |
| Torque of the motor at 8 V | 0.21 N m | **GUESSED**, an old working value, never measured |
| Weakest motor that still does it | 0.08 N m. At 0.06 the leg stands still | CALCULATED |
| Time on its back to on its belly, 8.0 V | 4.2 to 4.7 s | CALCULATED |
| Current free / blocked | 20 to 27 / about 180 mA | MEASURED |
| Current while lifting | about 70 mA, up to 117 with a weak motor | CALCULATED |
| Let go at | the mA of step 0 at 82 g (without it 120 mA) for one second, or the leg stands still for one second | chosen |
| What gives first | the six-sided piece on the motor shaft: 0.09 N m without rubbing, 0.19 with, all load on one side | CALCULATED |
| Reserve of that piece while lifting / motor blocked | 2.1 to 6.3 / **0.6 to 1.8** | CALCULATED. So never let it stand blocked |
| Pull of the cable | 20 g is fine, 41 g fails 1 of 2 | CALCULATED |
| Lying on its side | gets up 1 time in 3 | CALCULATED |
| Tries before something wears | about 20 | **GUESSED** |
| Building time | 3 to 4 hours | **GUESSED** |

**Ground:** smooth, wood, carpet, rough mat, soft grass and 5 to 10 degrees of slope all work in the simulation. The carpet is advised because the dart falls over softly there.

**The way of the wires:** from the holder's slot through the empty battery bay, along the right wall, out of the empty square hole at the tail. A ball of 1.7 mm gets through, and two wires of 1.3 mm fit side by side (`cable.py`). Belly cover and tail cover stay on.

**The tail goes over the nose** and lands on the other side, so the loose cable lies beside the dart, not under the leg.

**Not covered by the sums:** the cable's stiffness, a cable that gets under the leg, layers of the print that split, a six-sided piece that sits loose, play in the motor's gears.

**Contradiction:** `ELECTRONICS_BUILD.md` 4.0 A says for this body "nothing on the motor shafts: no arms, no leg". This sheet is an exception to that line. The dart team adds it.

## Step 0: is the motor strong enough? (`arm.py`, `arm.txt`)

Before anything is cut: a balanced arm on the uncut shaft lifts a bag at 10 cm. Print `step0_arm_PLA.3mf`: 35 minutes, 17 g (slicer). The hole in the arm carries 0.22 N m without rubbing (CALCULATED).

| Bag at 10 cm | Force | mA with a motor of 0.21 / 0.10 N m, CALCULATED |
|---|---|---|
| 60 g | 0.06 N m, what the dart needs | 67 / 115 |
| **82 g** | **0.08 N m, the go line:** a motor that is blocked at 0.08 still turns the dart over in the simulation, in 6 s | 83 / 149 |
| 150 g | 0.15 N m | 133 / stands |
| 214 g | 0.21 N m, the old working value. If that is where it is blocked, the bag just does not go up | about 180 / stands |

From that current also follows the unknown strength: 12.6 / (mA - 23) N m (CALCULATED, straight line between the measured free and blocked current). The mA are read in a film where the arm is level: there the force is the full 0.08 N m, and the first jump is only the starting current. From 60 degrees below to level takes about 2 seconds with a motor of 0.21 N m, longer with a weaker one (CALCULATED).

The mA at 82 g are the student's own stop number for the dart. It replaces the 120 mA above. At that current the six-sided pieces carry 0.08 N m, under the 0.09 that one of them holds alone without rubbing.

**The board of evening D** can switch instead of the hand: word `wheel` (hold to run, own limit 0.05 to 0.15 A). On 24 December that word is only on branch helper/attack-wiring, 766b2c99.

## Can the shaft stay uncut? No (`uncut.py`, `uncut.txt`, checked against the CAD)

Uncut it is 30 mm long, 10 mm on each side of the gear box. In its place it would only touch the two caps (3 mm) and the bottom of the six-sided pieces. **But it does not get there:** from below the body is in the way on both sides, and the leg does not come down over the long shaft either. Tilting does not help, the gap is 19.8 mm. It would need a notch 3.5 mm wide, 5.4 deep and 27 mm high in each inner wall of the body, a 3 mm hole in both caps, and open six-sided pieces. That cannot be undone either, and it spoils the body, of which there is only one. The cut shaft is needed anyway in rounds 9, 10 and 11. So: cut, but only after the GO.

## Sand (`soft.py`, `soft.txt`)

Only imitated by a softer floor. Middle soft: upright in 4.3 s. Very soft: it does **not** get over. Grains can get into the open gears, so sand comes last, pressed flat.

## The same film with one drill? No (`one_drill.py`, `one_drill.txt`)

It would look like more than it is. The plastic dart weighs about 150 g with a drill motor and stands on a strip 9 mm wide. **25 g at the drill's point already tip it over,** the hand test asks for 150 g. A drill that needs only 0.02 N m rolls the dart. And the motor that lowers the arms is missing, so a hand would have to hold the arm down, or the dart. Then the film shows a hand that drills, dressed up as a dart. **What is true and can be filmed:** one drill with its motor in the hand, over soil, with the push on the scale first (T1 part A, shot 2).

`python flip.py` (simulation), `soft.py`, `strength.py` (what breaks first), `cable.py` (the wires), `arm.py print` (arm and print file), `uncut.py`, `one_drill.py`, `page.py` (pictures and sheet).
