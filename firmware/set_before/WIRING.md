# Wires of the screw motor

Everything on this page is calculated or read in data sheets. **Nothing was wired or tried.** Evening D ([EVENING_D.pdf](EVENING_D.pdf)) builds it on the table.

![Wires](wiring.png)

| # | From | To | Colour | Wire | About |
|---|---|---|---|---|---|
| 1 | converter OUT+ | driver VIN | red | 22 AWG | 10 cm. End E of evening C |
| 2 | converter OUT- | driver GND | black | 22 AWG | 10 cm. End F of evening C |
| 3 | XIAO D8 | driver AIN1 | purple | 28 AWG | 10 cm |
| 4 | XIAO D9 | driver AIN2 | grey | 28 AWG | 10 cm |
| 5 | XIAO GND | driver GND | black | 28 AWG | 10 cm |
| 6 | driver AOUT1 | motor tab 1 | red | 26 AWG | 20 cm |
| 7 | driver AOUT2 | motor tab 2 | black | 26 AWG | 20 cm |
| 8 | driver AISEN | driver GND, the second pad | green | 28 AWG | **3.76 m, in one piece.** Any colour |
| 9 | XIAO D0 | driver AISEN (through a 10 k resistor) | blue | 28 AWG | 10 cm |
| 10 | XIAO D1 | spring wire 1 | yellow | 28 AWG | 20 cm |
| 11 | XIAO GND | spring wire 2 | black | 28 AWG | 20 cm |

**Empty, always:** XIAO 5V and 3V3. Driver SLP, FLT, VMM, BISEN, the B side.

**One cut on the driver board.** On its back, AISEN is joined to GND by a thin copper bridge at the break points. Cut the one of AISEN with a knife. Before: AISEN to GND beeps. After: silent (OL). If it is forgotten, the board stops the motor after half a second with NO_CURRENT.

## Which supply

| Supply | Volts | The driver allows 10.8 V, it can die above 11.8 V | Verdict |
|---|---|---|---|
| 3S straight | 9.9 to 12.6 | 1.8 V **over** the limit when full, 0.8 V over the point of damage | **no** |
| 2S (the dart's two cells) | 6.0 to 8.4 | 2.4 V below | possible, but they belong to the dart, and the motor changes speed as they empty |
| **3S through the converter at 8.0 V** | 8.0 | **2.8 V below** | **yes.** The converter is the helper "BUCK 8V" of evening C |

- The small computer gets its power only from the USB cable of the Jetson (or the Mac). Battery plus never reaches it. Only the black wire 5 joins the two sides. USB unplugged: both orders fall to zero, the motor is free.
- While the converter is on the rover, the bench has no 8 V helper for the dart. Its screw must still say 8.0 V: meter before every first use.

## Two limits for the current

1. **The chip itself.** It cuts at 0.2 V (0.16 to 0.24) on wire 8. With 0.8 ohm that is **0.25 A (0.20 to 0.30)**. This works even if the program hangs.
2. **The program** reads the same volts and stops the motor at **0.19 A** after 0.15 s. Set it with `set limit`, 0.05 to 0.24.

Wire 8 is the "sensor": copper of 28 AWG has 0.213 ohm a metre. Fold it in the middle, then wind both halves together round a pencil, so it makes no magnet. **Shorter piece?** 2.8 m is 0.6 ohm: then type `set ohm 0.60`, the program stays right, the chip cuts later (0.33 A). Less than 2 m: do not use it.

The 10 k in wire 9 protects the small computer if wire 8 comes off. It is **one of the two 10 k of the launcher's set**: lend it, give it back, or use any other 10 k from the drawer.

## Counting the turns: a contact

| Way | How wrong after 14 turns | |
|---|---|---|
| Time | 14 turns take 13 s with no load and 26 s near the limit: **up to 7 turns wrong** | no |
| Ripple of the current | about 6 small waves for each turn of the motor's own shaft, perhaps 1 to 4 thousandths of a volt on wire 8 (guessed). The board's own noise is about as big, and the waves are lost when the chip cuts | no |
| **Contact** | two bare wires across the round part, half a turn apart, touch two spring wires. 28 counts. **At most half a turn: 4 mm of depth** | **yes** |

Two counts closer than 0.25 s are taken as one (free, half a turn takes 0.45 s). No count for 2 s: stop. So a dirty contact stops the machine, it does not make it go on. It counts turns, not depth: if the rover lifts itself, the number is wrong.

## What the limit means in turning force

Two of these motors together take 60 to 70 mA free and about 700 mA standing at 8 V (measured). So **one takes about 33 mA free**, not 60 to 70, and 0.35 A standing.

| | |
|---|---|
| Free speed at 8 V | 66 turns a minute, if the label "100 at 12 V" is right |
| Turning force for each ampere above the free 33 mA | **never more than 1.0 N m**, else it would give more than it takes. With a quarter lost in the gears about 0.8 |
| At 0.19 A | **about 0.13 N m** (0.09 to 0.16) at about 32 turns a minute |
| Standing at 8 V | at most 0.32, likely 0.25 N m. **0.36 N m, as in the drawing's paper, is not possible at 8 V** if the label is right |

Evening D measures it: the heaviest water bottle that the motor lifts with a string on a bottle cap. A steady lift is needed: the program judges the current only after 0.45 s. A stick on a scale would read too little (it stops before the scale has settled), a weight on a stick too much (it swings past level before the judging starts).
