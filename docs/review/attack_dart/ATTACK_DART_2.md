# Second attack on the dart: earth, warping, crooked inserts, cold

23 December 2026, round 10 shapes (`kedge/out38`). These are the points my first report left open. **All calculated or measured in the drawing. Nothing was printed or tested.**

## The answer

| | Attack | Result | |
|---|---|---|---|
| 1 | Wet clay or fine sand in the drill's sleeve and the arm hinge | can stop drill or arm if the gaps are really full; how often that happens is not known | **SHOULD** |
| 2 | Earth on the arm's stops | arm 4 degrees off for each 1 mm of earth | **SHOULD** |
| 3 | Inserts 5 degrees crooked | only the two hinge caps suffer; 3 degrees is fine everywhere | **SHOULD** |
| 4 | Body warped 0.3 to 0.8 mm or twisted 1 degree | **mostly failed**: only the belly cover gets tight | NICE |
| 5 | A morning at 5 C | **mostly failed**; two things to watch | NICE |

No new MUST.

## 1 and 2. Clay and sand

**Which gaps.** The drill's sleeve turns round the arm's tube with 0.2 mm of play and has one ring-shaped mouth, also 0.2 mm (MEASURED). Its other end is closed, so what goes in **does not come out**. Medium sand (0.25 to 0.5 mm) is too big. Fine sand, silt and wet clay fit. The arm hinge is similar. The leg's sides are open and mostly clean themselves.

**Good news.** With the arms fully down on level ground the sleeve's mouth stays about 25 mm **above** the ground (CALCULATED from the shapes). Earth gets there by the landing, by splashes and by folding dirty arms, not by the drilling itself.

**If a gap is full of clay**, the clay must be sheared (moment = stickiness x area x radius; the stickiness is GUESSED):

| | 5 kPa, soft | 10 kPa | 20 kPa, firm | There is |
|---|---|---|---|---|
| Drill sleeve full | 0.04 N m | **0.08** | 0.16 | 0.087 where the program stops the drill |
| Only the first 3 mm full | 0.006 | 0.012 | 0.024 | the same |
| Arm hinge, both sides full | 0.05 | **0.10** | 0.19 | 0.21 from the motor, 0.10 to 0.12 of it already needed |
| Leg hinge full | 0.006 | 0.012 | 0.025 | 0.057 to spare |

So a full sleeve at 10 kPa leaves the drill almost nothing for the soil. One hard sand grain wedged in the sleeve costs 0.03 to 0.10 N m (10 to 30 N on the grain, GUESSED).

**Arm stops.** They sit only 14.6 mm from the hinge. 1 mm of packed earth leaves the arm 3.9 degrees short and the drill point 7 mm off its place. Folded, that dart may not fit back into the launcher. Down, the program may not see the stop and then allows only 5 N of pull.

**Smallest repair.** (a) A thin film of vaseline in the sleeve and on the arm hinge: it fills the gap before the earth does. (b) After every throw: brush the sleeve's mouth and both stops, turn each drill by hand. (c) In wet clay: paperclip out and sleeve cleaned after the session.
For a next round: a small lip that covers the sleeve's mouth, not a smaller gap.

**10 minute test.** One drill on its arm, no motor. Smear wet garden earth on the mouth, turn it 50 times by hand, take it off and look how far in the earth is. Under 3 mm: I am wrong. Do it once with vaseline and once without.

## 3. Crooked inserts

The screw leans with its insert. The part it holds has a hole of 3.4 mm, so 0.2 mm of play a side, plus the part's own play.

| Screw | From the insert to the screw's head | Off at 3 degrees | Off at 5 degrees | Goes in? (mesh check) |
|---|---|---|---|---|
| Hinge caps (2) | 6.2 mm | 0.33 mm | **0.55 mm** | 3: yes. **5: no**, it rubs in the cap |
| Leg motor holder | 4.0 mm | 0.21 | 0.35 | yes, both |
| Tail cover (2) | 3.4 mm | 0.18 | 0.30 | yes, both |

At 5 degrees the hinge cap is pulled aside or its screw is forced and works loose. That cap holds the arm **and** the leg's small six-sided piece, so it matters most. The thin tail wall shrinks from 1.31 to 1.09 mm: no problem.

**Smallest repair.** While the insert is still warm: put the cap on, screw the M3 x 8 in by hand until it just touches, let it cool like that. The cap itself sets the screw straight. Already crooked by 5 degrees: open the cap's hole to 3.8 mm by hand.

**10 minute test.** The fit test bar: melt one insert in crooked on purpose, screw in, look along the screw against a set square. If you cannot get worse than 3 degrees with normal care, I am wrong.

## 4. Warped body

I bent and twisted the body in the mesh and searched the best place for 16 parts (each one stiff, allowed to shift 0.5 mm and tilt 1 degree). Overlap in mm3; 0.3 or less counts as "goes in":

| Body | Belly cover | Tail cover, nose | The other 13 |
|---|---|---|---|
| Ends up 0.3 / 0.5 / 0.8 mm | 0 / 0.9 / **30** | 0 / 0 / 3 to 4 | all go in |
| Ends down 0.5 | 0 | 0 | all go in |
| Sideways 0.3 / 0.5 / 0.8 | 0 | 0 / 0 / 4 to 14 | all go in |
| Twisted 1 degree | 0 | 0 | all go in |
| Ends up 0.3 and the cover 0.1 too fat all round | **7** | not run | the 10 I tried go in |

"Ends up" is the usual way a long print warps, and the belly cover is the longest part. But it is soft: 3 to 6 N in the middle bend it by 0.3 to 0.6 mm (CALCULATED). So it will push on hard rather than not at all.

**Why believe it?** The same program must fail at 4 mm of bend, and it does (24 to 109 mm3 for the four long parts). My first run failed that control, because parts could slip out of their place. That run is thrown away.

**Smallest repair.** Lay the body on a flat table, belly down, before anything goes in. A sheet of paper folded four times (about 0.4 mm) under an end: sand the belly cover's hooks a little. Over 0.8 mm: print again with a bigger brim.

**Not in it:** covers and trays that are warped themselves, a body whose long walls lean in or out, and a bent dart in the launcher's rail.

## 5. A morning at 5 C

- **Motors:** cold copper gives about 8 % **more** force, not less. Unknown is the stiff grease. The leg has 27 % to spare (0.21 against 0.153 N m, both calculated). That is the same limit the ground simulation found.
- **Battery:** even if the cells' resistance grows four times (GUESSED), the leg loses only 0.1 V and the drills at their limit 0.3 V. The program gives up at 5.6 V. A charged pack has plenty.
- **Watch 1:** soft plastic gets stiffer in the cold. The battery clamps then grip harder, and the cells come back to their contact less easily. This makes attack 1 of the first report **worse**. Any repair of the cells must be tried cold.
- **Watch 2:** cold PLA is more brittle. Expect more broken drill points.

**Smallest repair.** Keep the dart indoors or inside a jacket until the first throw, battery full.
**10 minute test.** Dart in the fridge (not the freezer) for an hour in a closed bag. Then: rear cell pushed 2 mm to the nose, does it come back? Dart on its back: does the leg lift it?

## How sure

Warping 75 %. Inserts 80 %. Arm stops 85 % (plain geometry). Clay 40 %: the sum is simple, but the stickiness and how much gets in are guesses. Cold 65 %. These are my own judgement.

## Files

In `evidence/`, run from the top folder: `warp.py`, `warp_fat.py` (fat parts and the control), `sums2.py` (inserts, earth, cold, cover). Results in the `.txt` files. Each takes under a minute.
