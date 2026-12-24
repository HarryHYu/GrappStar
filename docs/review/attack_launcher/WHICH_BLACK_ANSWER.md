# Which launcher parts must be black? The launcher side's answer

24 December 2026, to the proposal `WHICH_BLACK.md` on helper/faster-print (c1a57cd3c). Everything is CALCULATED from the drawings, nothing was printed or loaded. Rules D52d and D53 stay as they are.

**Answer: no, all seven stay black.** Strength in a normal pull is not the reason: there every part is strong enough in plain plastic. The reasons are one known fault, and heat.

The numbers say how many times stronger the plain part is than it must be. We ask 1.5. Calculated with PLA 15 MPa on teeth and across the layers, 7.5 for shear between layers, 35 along.

| Part | Black, g | Pull 4 kg | Pull 5 kg | Three springs hang on the line | Filament breaks | Plain? |
|---|---|---|---|---|---|---|
| Winch shaft | 63 | 6.0 | 4.8 | 2.9 | **1.04** | **No** |
| Winch gear | 31 | 3.3 | 2.6 | 1.6 | **1.5, at the limit** | **No** |
| Winch collar | 27 | 16 | 13 | 7.6 | 2.7 | **No**, not for strength: see 1 |
| Motor shaft | 28 | 5.9 | 4.7 | | 1.8 | **No, heat** |
| Drive disc | 18 | 10 | 8 | | 3.0 | **No, heat** |
| Loose ring | 12 | 29 | 23 | | 8.6 | **No, heat** |
| Cover | 88 | 23 | 18 | | 6.8 | **No, heat** |

## 1. The fault: the sled hangs on the line

In a normal draw the one-way bearing in the big gear holds the springs. That was read rightly. But when the collar sticks in the drum, the sled falls into the line at the shot and hangs there ([ATTACK_LAUNCHER_2](ATTACK_LAUNCHER_2.md), part 1). Then the springs pull through line, drum, collar, winch shaft, winch gear, the row gears and the motor side, back to the worm: through all seven parts. In that state the emergency list sends one adult to the launcher, to feel the line and to cut it. If a part breaks then, it shoots without warning.

- **The proposal's 1.7 for the winch shaft is too good.** It takes the round part, 19.8 mm. The weakest long piece is the six sided end, 16.8 mm across: MEASURED in the print mesh it takes 944 mm³ instead of 1524 ([`evidence/shaft_twist.py`](evidence/shaft_twist.py)). Our own paper made the same mistake (D51.md, part 7, said 4; corrected on 24 December). Black it is 2.1, enough.
- The fall would pull with 370 to 740 N (machine's give GUESSED). The filament lets go at about 250 N. So here the parts really see the load of the last column, and the filament must be the only weak place.
- The collar is the part whose sticking starts the fault. Nobody knows how plain teeth wear there.
- The three row gears and the main gear are plain already and lie in the same path (1.7 and more). The proposal would add weaker ones.
- One rule for people: "no S on the piece, never with springs".

## 2. A load that stays

After a pull the worm holds the load without current. Printed PLA that had to carry 15 MPa all the time at 25 degrees **broke after 1.2 to 2.3 hours**, in all 39 tries, filled 10 to 100 % [1]. Tough PLA, 70 % full, crept clearly from 7.5 to 10 MPa in its weaker directions within one hour [2]. The 15 MPa of our table is therefore good for moments, not for hours.

| Plain winch gear, tooth | MPa | |
|---|---|---|
| 4 kg stays on | 4.6 | under both papers |
| 5 kg stays on | 5.8 | under both papers |
| three springs hang on the line | 9.5 | **in the range where it creeps** |

Both papers are at room temperature. At 35 degrees it is worse, by how much we found in no paper that we could open. Black plastic: no creep number found either. So for every plastic: never leave a pull on, slack rope at the end.

## 3. Wear

Not decisive. A full rope is about 53 turns of the drum, slowly and with grease. But black winch gear on plain row gear is what we have now. A plain winch gear would run plain on plain. No measured number for either pair was found.

## 4. Heat of the wiper motor

Nobody has measured it. CALCULATED with the rover paper's model and its guessed motor ([`evidence/pull_heat.py`](evidence/pull_heat.py)), good to about half. It gives the whole motor one temperature; the gearbox itself may stay cooler.

| Pull at 4 to 5 kg | Warmer by | In a shed of 35 degrees |
|---|---|---|
| 3 minutes: all 9 m of rope | 11 to 27 | 46 to 62 |
| 10 minutes: more than the rope is long, so three pulls without a pause | 32 to 82 | **67 to 117** |
| one mission after the other, 10 minutes pause (rover paper) | 22 to 27 | 57 to 62 |

Ordinary plastic turns soft from about 45 degrees (Bambu Studio's own profile) and is soft at 55 to 60. So these four parts are too warm on a summer day, whatever their strength. **The motor plate they are screwed to is plain too.** With 10 minutes pause it is at its limit on a hot day. That question is open and ours.

**Corrected:** the first version of this page said that no number for the heat exists, allowed the four motor parts after a test of five draws, and guessed 35 degrees for that. The rover paper had a number, five draws give only about 5 to 7 degrees, and it is the pull that heats.

The plain set stays useful as it is: all tests by hand and without springs, and short runs on the table.

## 5. The main shaft as a round bar of 22 mm: right

The mesh says 2069 to 2113 mm³, the bar 2091. Plain 3.4 in use and 1.5 when the filament breaks, a book formula gives 4 % less. So black, as proposed.

## 6. One test before each black part carries load

| Parts | Kilos and minutes | Look at |
|---|---|---|
| Winch shaft, gear, collar (one test) | No springs, no dart. Pencil line across shaft end, gear and frame. Rope to a post with the luggage scale. Wind in to 5 kg, STOP, plug out, 10 minutes. Glasses on, stand at the side, nobody in line | Scale after 10 minutes: not more than 0.5 kg less (GUESSED). Slack: pencil line still straight, no crack, no pale line, no bent tooth. The drum runs free again: 10 cm of rope off by hand |
| Motor shaft, disc, ring, cover (one test) | On the table: test 2 of the motor sheet, three times 2 seconds against the scale, 2.2 kg | No crack at the three pairs of holes and at the screws, the cover lies flat, the shaft still wobbles 0.3 to 1 mm |
| The same four, first day with the rope | After the first full pull at 4 kg: plug out, thermometer on the cover, again after 5 minutes. Write the air too | Over 60 degrees: stop for the day, tell us. Then we know the number that everybody guesses now |

## 7. How many grams then?

| | Grams | All together |
|---|---|---|
| The proposal's list: dart with reprints, fit test, sled and small parts, yoke and sleeve, main shaft and small gear | 582 | 582 |
| Winch shaft, gear, collar | 124 | 706 |
| Motor shaft, disc, ring, cover | 152 | **858** |

A 750 g roll gives about 740 g. **It is about 118 g short.** But the order helps: everything up to 706 g fits on it, and only the four motor parts wait. They are needed last, for shots and pulls with the motor. So start with one roll, and buy the second only when the police have said yes and the launcher works by hand. The starts and the end of the roll are guessed, and nothing is left for a failed big print (a new yoke is 74 g).

## Sources, both opened

[1] Waseem and others, Polymers 2020, 12, 2962, printed PLA, 15 MPa, 25 degrees, table 3: [PDF](https://publications.aston.ac.uk/id/eprint/43316/1/polymers_12_02962_v2.pdf). [2] Gebrehiwot and others, Journal of Materials Engineering and Performance 2023, tough PLA, one hour: [PDF](https://acris.aalto.fi/ws/portalfiles/portal/128779050/s11665-023-08278-6.pdf). Two more papers, on heat and on gears, refused to be read by a program: not used.
