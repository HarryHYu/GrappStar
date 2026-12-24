# Which launcher parts must be black? The launcher side's answer

24 December 2026, to the proposal `WHICH_BLACK.md` on helper/faster-print (c1a57cd3c). Everything is CALCULATED from the drawings, nothing was printed or loaded. Shaft sections are measured in the print meshes: [`evidence/shaft_twist.py`](evidence/shaft_twist.py).

| Part | Grams | Answer |
|---|---|---|
| Winch shaft | 63 | **No, stays black** |
| Winch gear | 31 | **No, stays black** |
| Winch collar | 27 | **No, stays black** |
| Motor shaft, drive disc, loose ring, cover | 146 | strong enough on paper. **Plain only after a heat test, see (b). No test: black** |
| Main shaft, small motor gear | 61 | black, as proposed |

## (a) Does any of the seven carry the drawn springs while somebody is near? Yes, all seven

In a normal draw the one-way bearing in the big gear holds the springs. That part was read rightly. But there is a known fault: the collar sticks in the drum, the shot is let go, and **the sled falls into the line and hangs there** ([ATTACK_LAUNCHER_2](ATTACK_LAUNCHER_2.md), part 1). Then the springs pull through line, drum, collar, winch shaft, winch gear, the row gears, main gear, small motor gear and motor shaft, back to the worm. In that state the emergency list sends one adult to the launcher, to feel the line and to cut it. If one of these parts breaks then, the sled shoots without warning.

| | Needed 1.5 | Plain | Black |
|---|---|---|---|
| Winch shaft, six sided end, filament breaks | twist | **1.04** | 2.1 |
| Winch gear, filament breaks | tooth | 1.5, just at the limit | 2.3 |
| Winch gear, three springs hang quietly on the line (91 N) | tooth | 1.6 | 2.6 |

- **The proposal's 1.7 for the winch shaft is too good.** It takes the round part, 19.8 mm. Its weakest long piece is the six sided end, 16.8 mm across: it takes 944 mm³ instead of 1524. Our own paper made the same mistake (D51.md, part 7: factor 4). For black it is still enough.
- The fall of the sled would pull with 370 to 740 N (machine's give GUESSED). The filament lets go at about 250 N. So in this fault the parts really see the load at which the filament breaks, and the filament must be the only weak place.
- Not in any of these sums: the blow, screw holes and corners, and plain plastic that slowly gives way when a load stays on it.
- The collar is strong enough on paper (2.7). It stays black because it is the part whose sticking starts this fault, and nobody knows yet how plain teeth wear there.
- Honest: the three row gears and the main gear are plain already and lie in the same path (1.7 and more). The proposal would not add the first plain part, but weaker ones.
- One rule for people: "no S on the piece, never with springs". Plain pieces in a loaded launcher would break this rule.

## (b) How warm does the wiper gearbox get? No number exists

The motor sheet only asks "cold, warm, too hot to touch" after five shots. A thermometer **after the motor evening is too early**: the motor runs there for seconds.

A rough upper limit, CALCULATED with GUESSED numbers: one draw is about 60 s of motor time at up to 5 A and 12 V, at most 3.6 kJ. If all of it stayed in about 1 kg of metal: up to 7 degrees for each draw. Five draws in a row could be 35 degrees above the air. So 45 degrees is possible on a warm day.

**Test:** with rubber bands or no load, no spring, the plain parts of file 4 on. Five full draws one after the other, plug out, thermometer on the gearbox beside the cover, and again after 5 minutes. Subtract the air, add 35 (no launcher day is hotter). Under 45: plain is fine. Else, or no thermometer: these four black. With springs the motor works harder, so repeat it after the first five shots with one spring, plug out and sled at the front.

## (c) The main shaft as a round bar of 22 mm: right

Checked in the mesh: its six sided body takes 2069 to 2113 mm³, the round bar 2091. Factors plain 3.4 in use and 1.5 when the filament breaks. A book formula for a six sided bar gives 4 % less, that is under 1.5. So it is right to keep it black.

## What this does to the roll

With the three winch parts black: 582 + 121 + 3 = about 706 g of the 740 g that a 750 g roll gives. About 34 g are left: not enough for a new sled (59 g). If the four motor parts must be black too (152 g), one 750 g roll is too small, by about 118 g. So: weigh the roll, do the heat test before the last black print, and print the three winch parts before anything that is only a reserve.
