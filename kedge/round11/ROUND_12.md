# Round 12: what we would change now that we know

24 December 2026. A list, no drawing. **Nothing of round 11 has been printed or tested. Everything here is CALCULATED or SIMULATED, GUESSED where it says so.** The third column decides: no line starts before its measurement is there.

**Short answer: no new shape is needed now. The next step for the hold is in the programs, not in the plastic.** Five small things are worth doing when the files are opened anyway for the five sizes.

## Do it together with the five sizes

| Change | Why | Measure first | Cost |
|---|---|---|---|
| Put in the five sizes; `leg_hex` never over 0.10 | in the rehearsal with a fat printer the leg fell from 1.61 to 1.23 times strong enough at its hole | the five sizes, then the leg's small black print by hand | one full run of all checks |
| Upper tray gets its own size number | today only the lower tray and the covers can be corrected; an upper tray that jams has no number to change | does the plastic upper tray slide in? | small, tray only |
| Marks: L and R on the drills, "11" on drills and arms, an arrow to the nose on the trays, DUMMY on the dummy | the left drill fits the right arm (0.0 mm3 in the way) and then turns itself out; old and new parts look alike | nothing. A pen does it until then | no weight, letters 0.3 to 0.45 deep. On a drill: check the strength again, a letter is a notch |
| Hole of the soft collar and of the soft rings | they were drawn for a cell's button and rim that nobody measured | width of the button, width of the minus rim, width of the spring's thin end (must be under 5.6 mm), thickness of the contact plate | minutes in soft plastic |
| Soft bridge longer or shorter | it needs 0.3 of its 1.0 mm squeeze; the rest is for errors of print and cell | both cells in the body: how far does the bridge still give? | minutes in soft plastic |

## Only if a test asks for it

| Change | Why | Measure first | Cost |
|---|---|---|---|
| Arms stop at 60 degrees, not 50 | 22 % more hold when fully in, 7 g more push at the start (sums of the garden team) | the drill test: does a drill go in at all? Then two pulls each at 50 and 60 degrees with the hand pieces | **the largest change here:** stops, arms, body, launcher, landing and strength all again; it tips back at 1.6 N of rope, not 2.0 |
| Leg printed on its side **and** its curved foot 8.7 instead of 4.35 mm long, grown towards the nose. Never one without the other | when the small six-sided piece (0.1 g) gives, the leg's ring (5 g) sees 7 to 8 MPa between its layers, not 17. A badly dried roll holds 12 (GUESSED). On its side the short foot would see 21 to 23 MPa, the long one about 11. Sums: [LEG_ROUND_12](LEG_ROUND_12.md), [LEG_LONG_FOOT](leg_long/LEG_LONG_FOOT.md) | the peel test on the black plastic card. Good layers: leave it. Until then: dry the roll, print a spare leg | 0.3 g more. Leg 56 instead of 38 minutes, 7.7 instead of 5.1 g with supports. Its hollow in body and top cover goes 4.35 mm further, so both are printed again. Launcher check FITS, gets up in 120 of 120 simulated throws. Still to do: draw it, check all parts |
| Rounder end on the arm's neck, inside the drill | the drill's sleeve breaks there first, 17 mm from its open end. Rounding may spread the load (GUESSED, no sum yet) | the bucket test: where do white lines come? | small, arms only. First a sum |
| Motor holder printed lying down | tall walls 2 to 3 times stronger, no support, 7 minutes less | one trial print, push the motor in: the round pocket may sag 0.1 to 0.3 mm (GUESSED) | four flat faces in the pocket, one trial print |
| Collar as part of the black body | one loose part less | is the collar ever lost or put in wrongly? | hard edge instead of a soft one beside a cell. Rather not |
| A lip against earth over the mouth of the drill's sleeve | earth that gets into the gap makes the drill turn hard | the 10 minute test of `docs/review/attack_dart/ATTACK_DART_2.md`: wet earth on the mouth, 50 turns by hand, once with vaseline and once without. Under 3 mm of earth inside: leave it | drills only, but thin plastic that can snap. Vaseline and a brush first |

## Leave it as it is

| Idea | Why not |
|---|---|
| Thicker sleeve on the drill | 0.6 to 0.9 mm brings 3 to 8 %. The drill's sleeve is the fuse, it costs 5 g, as long as the rope stays at 40 N or less and people stand to the side |
| Heavier nose | 100 g more in the nose take 4 g **away** from the drills at the start. The hold later grows only 3 to 9 %, and it flies less far |
| 100 g more at the tail | 24 g more push, but the arm motor is then at its limit (0.20 of a guessed 0.21 N m). The leg out in front gives nearly the same for nothing |
| Camera lens 3 mm back | the camera would run into the insert that holds the leg motor. The soft dummy takes the first throws |
| TEST mark on more parts | it is on the tail cover of the small plate, the one with the key's slot. The colour says the rest |

## What brings more than any new shape

**Leg out in front of the nose, rope loose, while the drills start: 47 g on each drill instead of 26, by programs only** (sums of the garden team: [MORE_PUSH](../../docs/next_version/drill_bite/MORE_PUSH.md)).

**With 1 N on the rope as well it would be 87 g, but not by programs only.** The winch can not hold 1 N: one step pulls until the dart slides. It needs something springy in the rope. The idea is a household rubber band beside a loop of rope (GUESSED, nobody has tried it).

**Rules for the leg, all calculated:**
- Leg back when the tail has sunk 5 degrees since the leg went out (on level ground from 21 to 16), always before the tail is down. The change also holds on a slope, a fixed 16 does not. If the tail comes down on a leg that is still out, the drills screw the dart onto the leg's foot and can break it ([LEG_LONG_FOOT](leg_long/LEG_LONG_FOOT.md)).
- Never 3 N on the rope at 2 cm: 2.2 N already tips the dart back.
- With the rope slack or at 1 N the leg's six-sided piece is about 5 times strong enough, its ring 3.4 times, also with bad layers.

**First 15 minutes with a kitchen scale and the plastic dart,** no soil, no motor (the garden team's sheet TABLE_CHECK, today still on its branch `helper/anchor-tests`): a bag of 130 g on its back stands in for motors and battery, arms tied down, both points on the scale: about 95 g. With the leg out about 180 g. At least 1.5 times as much: go on. Under 1.2 times: forget the leg.

## Order

1. Drill test in the garden. It can end this list: if the drills do not go in, the anchor changes and not round 12.
2. Kitchen scale, 15 minutes.
3. Plastic dart: five sizes, cells, spring, upper tray.
4. Peel test of the black layers, bucket test of a black drill, then the first real pull with the stick (`kedge/DART_PULLTEST.md`).
5. Then open the files once, for everything above that a measurement asked for.
