# A stronger socket for the dart's drills

**FINISHED as a drawing.** 24 December 2026. **CALCULATED, nothing printed, nothing pulled.** Drawn in `kedge/kedge_v37.py`, sums in `socket_fe.py` and `socket_fe.txt`. The strong black parts are **not to be printed yet**: they wait for the five sizes.

**Answer: yes, it works without a bigger case. One drill alone at 40 N of rope now has 2.1 to 2.7 times (before: 0.8 to 1.1). Both drills: 3 to 3.8 times, damp 2.4, at 50 degrees 2.1. The dart weighs 258 g instead of 253 g.**

![Before and after](socket.png)

## Where did it break?
**Hand sum.** One drill alone at 40 N of rope is pushed sideways with 40 to 52 N, 78 to 85 mm from the hinge. The drill's thin sleeve sits on the arm's round neck like a cap on a pen. So it levers: about 160 to 240 N press at the neck's end, from inside, on a wall of 1.2 mm.
- As a plain tube: 40 N x (78 - 26) mm = 2080 N mm, divided by 319 mm3 = 6.5 MPa. That would be nothing.
- **But the neck's end presses the thin wall outward in one spot. This bends the wall, and that makes 27 to 37 MPa,** across the layers, 26 mm from the hinge, 17 mm from the open end. Good black layers hold about 30.
- Not at the paperclip's groove (10 to 15), not at the nut or the pin, and not at the root where the drill gets thin.

## What changed
1. **Two long tongues on the arm,** above and below the motor's gearbox. They carry the drill 8 mm further in, along the long fibres. The motor sits a quarter turn further, so that its flat sides leave room for them.
2. **The sleeve is 1.8 mm thick, not 1.2.** The drill stands 0.6 mm further out and up on its arm, so the case stays as it is. Only the first 4 mm at the open end are 1.4 mm thick: the motor's wires pass there and must not rub.
3. **The inside roof is round** (radius 2.5 mm), and the outside stays thick 4.6 mm longer.

Each alone is not enough: only tongues 20 to 29 MPa, only thicker 16 to 21. Rounding the neck's end made it worse (34 and more), because it then presses on a smaller spot. Printing the drill lying down was no way out: its open end is pulled round the ring with 49 to 67 MPa, and lying down that would go across the layers.

## How strong is it now? (rope 40 N, layers 30 MPa)

| | Both drills hold | One drill alone |
|---|---|---|
| Between the layers, before | 13 to 20 MPa | 27 to 37 |
| **Between the layers, now** | **8 to 10** | **11 to 14** |
| Times, dry | 3.0 to 3.8 | **2.1 to 2.7** |
| Damp (80 % left) | 2.4 to 3.0 | 1.7 to 2.2 |
| 50 degrees (70 % left) | 2.1 to 2.6 | 1.5 to 1.9 |
| Damp and 50 degrees (50 % left, GUESSED) | 1.5 to 1.9 | 1.1 to 1.4 |
| Open end of the drill, round the ring, along the layers | 18 to 23 MPa | 31 to 44, of 110: 2.5 times |
| Arm's tongues, along the layers | 29 to 34 MPa | 40 to 50, of 110: 2.2 times |

**What can make it worse** (one drill alone, dry):
- the drill is stiffer than we think: 13 to 16 MPa, 1.9 times at the worst;
- the pull comes from the side, where there are no tongues: 14 to 19 MPa, 1.6 to 2.1 times (before 27 to 37). Between those two directions we have no clean sum, a rough one gives 17 to 21;
- a badly dried roll (12 MPa, GUESSED): 0.9 to 1.1 times. Then one drill alone breaks. The bucket test finds that.

Left out, on the safe side: the motor's steel shaft helps to carry. Left out, on the bad side: jerks, and dirt in the gap.

**The pull limit stays 4 kg, warm or damp 2 kg.** By this sum 4 kg would also do when it is only damp or only warm. We keep the 2 until somebody has measured the black layers.

## Does it still fit?

All checked in the drawing, with the chain of round 11 (`run_all39.sh`).

| | Before | Now |
|---|---|---|
| Weight | 253 g | **258 g** (arms 1.4 g and drills 3.7 g more, both sides together) |
| Balance point, folded | 81.7 mm from the nose | 81.7 mm |
| Width, folded | 64.7 mm | 67.1 mm |
| Points of the drills under the belly | 49.6 mm | 49.2 mm |
| Case, hinge caps, round shafts, leg, rope, screws | | not touched |

- **Arms out, every degree from 0 to 49.75:** nothing touches anything, also not on the way in while building (CHECK CLEAN).
- **Drill turned while the arm swings out:** no touch in 18 of 18 turns, left and right.
- **Launcher:** the dart fits in all its positions (FITS), the drills still go through the opening.
- **The motor's wires** pass the turning drill with 0.51 mm (before 0.34).
- **Simulated:** it rights itself in 170 of 170 landings, and flies nose first at the 34 degree rail.
- Landing flat on the side: the body feels about 5 % more ([LANDING_BLACK](../landing/LANDING_BLACK.md)).

## Must a plastic test part be printed again?
**No.** Case, hinge caps, round shafts, leg and covers are the same. The new drill has the same hole, so it also fits the plastic arm, and the plastic drill fits the new arm. Only the arm and the drill of the black dart are new shapes. If you want to try the tongues first: one new arm in plain plastic, about a quarter of an hour, not needed.

## What else would there have been?
- **Even stronger:** for 2 times also with one drill alone, damp **and** hot, the sleeve would need about 2.7 mm. Every 0.6 mm of wall makes the dart 1.2 mm wider on each side. It would then be about 4 mm wider than now, and the launcher's slot has to be looked at again (rough hand sum from the two sums above).
- **3 kg instead of 4 with the old drill:** 20 to 28 MPa for one alone, still only 1.1 to 1.5 times. It would not have reached 2 and would have cost a quarter of the pull.

## New bucket test for black drills: 5 kg, not 3
5 kg at 78 mm put 12 MPa between the layers (15 if the drill is stiffer). That is what one drill alone sees at 40 N. Plain plastic drills stay at 2 kg. How: [PROOF_LOAD](../checks/PROOF_LOAD.md).
