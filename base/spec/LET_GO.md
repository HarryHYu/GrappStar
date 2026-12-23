# The hand lets go of the drawn crank: can a part take over from the rule?

Paper study, 24 December 2026. Sums: `python -m physics.let_go`. Everything is CALCULATED, the stiffness (190 N/mm) and the bearing's drag are GUESSED. Nothing is printed or loaded. No released plate changes.

**Answer.** No part made from what is in the drawer makes letting go harmless. The cheapest real help is packing tape on the free side of the axle's rib. The rule stays.

## What happens
While the crank draws, the play of the brake is open: 1.1 degrees at the key's nose, 0.9 in its pocket, 2.5 at the axle's rib. When the hand lets go, the springs push the sled back 3.9 mm (the crank turns back 6.9 degrees), then the brake grips with a knock. Even without any play a load that is let go suddenly counts about twice.

| Idea | Hit with 3 springs | Axle's rib, as drawn / 0.2 thin | Parts, print time | New danger |
|---|---|---|---|---|
| As built | 311 N, 3.1 times | 1.4 / 1.2 | none | |
| **Tape on the free side of the axle's rib** | 262 N, 2.6 times | **1.6 / 1.4** | packing tape | none seen: on the wrong side it only does nothing |
| Rib, nose and pocket all without play | 204 N, 2.0 times | 2.1 / 1.8 | tape in three places | the key gets hard to push in |
| Friction brake of 1 N m on the crank | 283 N, 2.8 times | 1.5 / 1.3 | clamp, 1 h (guess) | every push needs about a third more force; it wears, and nobody sees it |
| Ratchet with 24 teeth on the crank | 311 N, no change | 1.4 / 1.2 | wheel, pawl, bracket, 3 h (guess) | see below |

With two springs the rib has 1.9 / 1.6 as built and 2.3 / 2.0 with tape; with one spring 3.2 / 2.8. A part printed thin also has more play, so its real factor is lower than here (the attack team: 1.0 with three springs).

## Why not a ratchet
- It must catch before the brake does, within 6.9 degrees of the crank. That needs more than 52 teeth, for real help more than 100. Printed teeth that fine (about 2 mm on a 70 mm wheel) would carry the whole pull of the springs.
- The crank IS moved back after every push. A ratchet on the sleeve would forbid that, so it would have to sit between crank and sleeve, and then it does not hold the sleeve.
- A pawl on the sled itself could hang on during a shot. That is worse than the fault it cures.

## The tape, if he wants it
1. Bearing on the axle. Push the gear the way the springs push it. The side of the rib that now touches the steel stays bare. With the rib to the front, as sheet 4 says, that is its top side (worked out from the drawing); the free side is underneath. The axle also fits turned by half a turn, then it is the other way round.
2. Axle out. Strips of packing tape (about 0.05 mm each) on the OTHER side of the rib, one by one, until the axle just still goes in by hand. Never by force.
3. Check: hold the axle and rock the gear. It should move clearly less at the teeth than before. From 4.0 to about 1.8 mm is what the drawing says.

The springs push on the bare side, so the tape carries nothing and cannot creep away under the load. It works only as long as it is stiffer than the drag of the bearing: not known, so repeat the check after ten draws.

## What makes the case rare
With the motor nobody holds a crank: the worm lets the sled back slowly (about 1.2 times the pull). It concerns only the shots by hand.
