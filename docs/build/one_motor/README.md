# One motor, one cable

[ONE_MOTOR.pdf](ONE_MOTOR.pdf), one page. **Can the leg alone turn the plastic dart from its back to its belly, fed by two thin wires, no cell, no board? By the sums yes. Nobody has tried it.**

| What | Number | Kind |
|---|---|---|
| Weight of the plastic dart with the leg motor and drills | 131 g | CALCULATED |
| Torque needed: hand sum / simulation | 0.066 / 0.057 to 0.063 N m | CALCULATED |
| Torque of the motor at 8 V | 0.21 N m | **GUESSED**, an old working value, never measured |
| Weakest motor that still does it | 0.08 N m. At 0.06 the leg stands still | CALCULATED |
| Time on its back to on its belly, 8.0 V | 4.2 to 4.7 s | CALCULATED |
| Current free / blocked | 20 to 27 / about 180 mA | MEASURED |
| Current while lifting | about 70 mA, up to 117 with a weak motor | CALCULATED |
| Let go at | 120 mA for one second, or the leg stands still for one second | chosen from the row above |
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

**Contradiction, still open:** `ELECTRONICS_BUILD.md` 4.0 A says for this body "nothing on the motor shafts: no arms, no leg". This sheet is an exception to that line. The owner of that guide has to add it.

`python flip.py` (simulation), `python strength.py` (what breaks first), `python cable.py` (the wires), `python page.py` (pictures and page).
