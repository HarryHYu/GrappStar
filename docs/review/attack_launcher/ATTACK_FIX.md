# Attack on the new keys and the brake (branch helper/launcher-fix, commit 4ac7bcd6)

24 December 2026. Nothing is printed or loaded. MEASURED = in the new shapes, grown or shrunk layer by layer; CALCULATED = own model, written without the team's formula; GUESSED as marked. Programs: `evidence/fix/`, results: `evidence/out/fix_*.txt`.

## MUST, first

**The shapes can be printed. Both MUST points are about what the student does. Neither needs a new part.**

**M1. Never let go of the crank while springs are drawn: with three springs the brake may not survive it.** Letting go gives a hit of about 3 times the springs' pull (2.4 to 3.8), with badly printed parts up to about 5. The weakest place, the low rib of the axle, then has a factor of only **1.4 as drawn and 1.0 when printed 0.2 mm too thin**. The goal was 1.5. Sentence for the shot page:
> "At the bottom of each push do not let go. **Bring the handle up slowly until it turns light.** Now the brake holds."

Second sentence, for the case that the brake is bad:
> "The handle does not turn light? The brake does not hold. **Keep holding, do not bring it up. Push on, over the top and right round, until it shoots.**" (For this the crate must stand on the board: over the top the crank lifts the launcher.)

If the handle slipped once: finish this shot with slow hands, then springs off and look at the axle's rib, the keys and the gear teeth. (Proposed by the fix team, I agree. Also that nobody stands by with the red bar: that would put hands beside the yoke.)

And: **no third spring** until 20 good shots with two.

**M2. The grip test by hand does not prove that the key is in.** Without the key a bearing in a tight seat still grips by friction. CALCULATED: 0.05 mm of squeeze can hold more than 10 N m, a hand gives 1 to 2 and three springs 5. Plastic creeps, the friction goes, the sled flies. The key weighs half a gram and is easily forgotten. Two repairs, both free:
> 1. "Look with a torch into the slot of the steel ring, from the open side: **plastic must fill it from side to side.** Empty, or half empty: bearing out again."
> 2. **Pull test before the first spring**, with the black parts, on the deck, on its board with the crate: "Crank the sled half way back, no spring. Hook the luggage scale to the yoke and pull forward along the rail: **5 kg before the first spring, 10 kg before the second, 15 kg before the third**, ten seconds each. The sled moves a few millimetres and then stands."

The pull test is one and a half times the springs' pull, it also tests rib, axle, gear teeth and plate, and **if something breaks, nothing flies**. It should come before the 10 minute test. It does not replace the rule in M1: it is a steady pull, not a hit.

## 1. The loose key

| Attack | Result |
|---|---|
| Wide nose into a 3 mm slot | impossible, 14 to 50 mm3 in the way at every printing error (MEASURED) |
| **Narrow nose into a 6 mm slot** | **goes in and feels right.** The sheet forbids it, but nothing shows it. Play 11 mm of sled instead of 5, the hit grows to about 4 times (3 to 5). The torch look in M2 finds it: the slot is only half full |
| No key at all | goes in and may feel right: M2 |
| Falls into the gears | no. The pocket is closed at both ends, the lip leaves only 0.8 mm beside the steel ring (MEASURED: r 24.3 against 23.5). It comes out only when the bearing comes out |
| Printed 0.2 mm too thin on every face | still held, the nose stays in the slot. More play: 9 mm of sled |
| Printed too fat | goes in at 0.10 (only the two small bumps are squashed). **At 0.15 it does not go in**: the pocket has 0.2 on each side and both parts grow. The same limit as everywhere in the launcher; plate 1 shows it |
| Bearing 0.1 mm bigger outside (47.1) | goes in up to 0.10 fat, not at 0.15 |

SHOULD: say in the sheet what to do with a tight key: "File the two broad sides of the key a little, never the nose."

## 2. The brake when the hand lets go

**My model:** sled, springs and gears are one body. The dart only lies against the yoke, so it does not push on when the sled stops. The crank is dragged back through the first bearing and runs on by itself when the gears stop: seen at the teeth it weighs 478 g, more than sled and dart together (404 g), so it takes a large part of the energy. The team counts neither; it uses one mass and 4.8 times. The way before the brake grips: 4.8 mm as drawn (key, pocket, rib, and 1 degree for the bearing, GUESSED), 9.2 mm when printed 0.2 too thin.

| Hit, in times the springs' pull | soft 100 | middle 190 | hard 400 N/mm (GUESSED range) |
|---|---|---|---|
| as drawn, crank on, dart in | 2.4 | **2.9** | 3.8 |
| 0.2 too thin, crank on, dart in | 2.9 | **3.7** | 4.9 |
| 0.2 too thin, crank came off, no dart | 4.5 | 5.8 | 8.0 |
| the team's sum | | 4.8 | |

So their 4.8 is on the careful side for the normal case, and too low for the worst.

**Factor until the weakest place breaks** (their strength table, 426 N as drawn, 369 N when too thin; middle stiffness):

| | 1 spring | 2 springs | 3 springs |
|---|---|---|---|
| as drawn | 3.3 | 1.9 | **1.4** |
| printed 0.2 too thin | 2.2 | **1.3** | **1.0** |

**What breaks first:** the 1.35 mm rib of the gear axle: the edge of the steel slot crushes it. Next the key's seat in the big gear and that gear's PLA teeth, which see 25 to 32 of about 35 to 40 MPa in the same hit.

**What then moves:** nothing holds the sled any more, it shoots with everything on it. The dart leaves with about 5 m/s instead of 7 (one spring: 3), because the crank is dragged along. **The crank handle whips round backwards with up to about 16 m/s (one spring 10)**, beside the hand that has just let go. No steel piece flies, the springs stay on their pins.

**Simplest changes, best first, nothing to buy:**
1. The rule in M1. Bringing the handle back slowly makes the hit small (the team's 1.6 times at one turn a second).
2. Two springs as the normal case.
3. SHOULD: take the play out. One or two layers of packing tape on the two flanks of the axle's rib and of the nose, until the bearing goes on with a firm push. At 2.5 mm of play the hit is 2.4 times, the factor 1.7.
4. NOT advised: a soft layer. It lets the sled fall further, creeps, and then nobody knows how much play there is. A second ratchet on the crank would work but needs a new plate.

## 3. The rib, 1.35 mm tall

**Holds the steady pull, also in the real layers.** The axle prints standing, so every layer contains the whole rib and the bearing pushes along the layers, not across them. The rib is thinner than the four outer lines of the print (about 1.7 mm), so it is made of closed lines that run round it: no filling, no weak seam at its root. CALCULATED by the team and checked here: 31 MPa pressure, 13 MPa shear with every face 0.2 too thin, factor 3.2 to real strength, 1.9 to the careful one.

Three limits:
- **An hour under load:** factor 1.0 by their own table. The 10 minute limit is needed, keep it.
- **The hit:** see part 2.
- **The student must not scrape it.** 0.3 mm off the top takes away about a fifth of what touches the steel. Sentence: "The rib does not go into the bearing: scrape its two sides, never its top."

## What did not succeed
Key into the gears; wide nose in a narrow slot; a bearing 0.1 bigger; prints 0.2 too thin under a steady pull; layers of the rib.

## What I could not check
The new print plates (not finished). The real slots, the stiffness, how far a one-way bearing turns before it grips, and how brittle the black plastic is in a blow: that alone can take a third off my factors.
