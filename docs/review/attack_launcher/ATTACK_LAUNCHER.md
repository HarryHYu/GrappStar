# Attack on the launcher and its winch

24 December 2026, launcher D65 and later, program base-3.0.8. Nothing is printed, nothing was fired. Every number is marked MEASURED (in the print meshes, by me), CALCULATED or GUESSED. Programs and their output: `evidence/`.

**Corrected by `ATTACK_LAUNCHER_2.md`:** in attack 4 the way out with `clear` and `fire` does not work (tried with the real program). For attack 3 there is a better way than cutting the line.

## What may go on the printer today

**First, one minute with a ruler:** take one of the two steel one-way bearings. How wide is the slot on its **outside** (3 or 6 mm)? How deep is the slot in its **hole** (1.6 or 2.8 mm)? See attack 1.

| Plate | Verdict |
|---|---|
| by hand 1 of 7 (winch) | **Print it, but delete the drive gear first** (the only gear on the plate). The six winch parts passed every attack. This plate also shows whether your printer is exact enough for the rest (attack 5): do its checks before the next plate |
| soft parts TPU | safe |
| by hand 3, 4, 5, 7 of 7 | safe **after** the checks of plate 1 are good, and after one screw head and one brass insert are measured |
| by hand 2 of 7 (big deck tile) | better **WAIT**: the rim for the Jetson is exactly as long as the Jetson and must be cut open with a knife as it is |
| by hand 6 of 7 (big gear, axle, sleeve, sled) | **WAIT**: three wrong ribs. The sled and the crank extension on it are fine |
| motor side 1 to 4 | no fault found, but measure the computer board and the motor driver before number 4 (their box). No hurry, they come after the hand tests |
| black plastic, file 5 | **WAIT**: axle and sleeve have the same wrong rib |
| after motor photos, and black file 6 | wait, as the sheets already say |
| fit test 1a, 1b (if you print it) | **WAIT**: it has the same wrong ribs |

If the ruler says 6 and 2.8, the ribs are right and plate 6, black file 5 and the fit test need not wait.

Other sizes that nobody has measured, and the Jetson rim on hand plate 2 that has no clearance: see `UNMEASURED.md`. Plates 2 and 6 are both waiting for one common rebuild.

## The attacks that succeeded, worst first

### 1. MUST: the steel bearings do not go onto their ribs
*Plates: hand 1 (drive gear), hand 6 (big gear, axle, sleeve), black 5 (axle, sleeve), fit test.*

![Rib and slot, to scale](img/1_bearing_ribs.png)

The slots of the bearing were assumed (`base/cad/lib/bearings.py`, lines 34 and 35; the outer depth is even marked "assumed, measure").

| | Rib in our parts, MEASURED | Slot in the bearing | |
|---|---|---|---|
| outside: drive gear, big gear | 5.60 mm wide | 3 mm wide, 1.5 deep: [maker's catalogue, page 17](https://assets.ctfassets.net/qp8rp917jhxs/EwTGKsR6MMAjZTsYYQ25x/d4891ce7bb824479eac1ef871686e1f4/Stieber_catalogue_2018.pdf) and [maker's fitting sheet](https://www.ahrinternational.com/PDF_catalogues/Stieber/CSKPP-manual-en.pdf) | 2.6 too wide |
| in the hole: axle, sleeve | 2.60 mm tall | 6 wide, 1.6 deep: [a seller's table](https://www.wychbearings.co.uk/CSK20PP.html). The maker only names the standard (DIN 6885 sheet 3) | 1.0 too tall |

**What would happen.** The student finds it at check 5 of plate 1, is told to "scrape where the bearing goes in", and may cut the rib away. That rib is the brake: without it the ring turns in the gear and the drawn sled flies.

**How sure.** Our parts: certain. The bearing: nearly certain outside (maker, two papers), likely inside (one seller). Another brand can differ: hence the ruler.

**Smallest repair.** Three numbers: `CSK20_OKEY_W` 6.0 to 3.0, `CSK20_IKEY_D` 2.8 to 1.6, and `RIB_R` in `launch_d54.py` 12.6 to 11.4. Then make the four files again.

**Is the smaller rib strong enough?** CALCULATED for three springs, 5.1 N m on the brake: outer rib in PLA 14 MPa side pressure (the same as before) and 6 MPa shear (was 3). Inner rib in black plastic 28 MPa side pressure (was 14), against about 60 once and a GUESSED 30 for minutes. Good for one and two springs. With three it is close to what I would allow for minutes, so the 10 minute brake test should be done again with each spring that is added, not only with the first.

**Already printed?** Gear: cut the rib down to 2.6 mm with a knife, the same on both sides. Axle and sleeve: file the top of the rib down by 1.2 mm. Never remove it.

### 2. MUST: when the brake test finds a bad brake, the sheet leads the hand to a loaded bar
*No plate. One sentence in sheet 1, "The 10 minute test", and on the test day card.*

If the brake slips, the sled creeps onto the red bar and the bar alone holds the springs. The sheet then says "do not draw it again, shoot the dummy", which means pulling out the bar. CALCULATED: it takes only about 18, 37 or 55 N of pull (1, 2, 3 springs, friction 0.3 GUESSED), and then the sled flies at once. The bar's grip starts only 13 mm beside the path of the yoke (MEASURED).

**How sure:** certain that the text is missing.
**Repair, one sentence:** "The yoke rests against the bar? Push the crank down until it comes off the bar, **keep pushing**, pull the bar out with the other hand, push on: it shoots." (The crank holds the sled through the other bearing.)

### 3. MUST: the emergency shot with the hand crank also spins the winch, and the crank with it
*No plate. Sheet 2, "It is drawn and the motor does not run any more", and emergency card box 4.*

![One push of the crank](img/3_emergency_push.png)

The motor makes a last move so that the drum is free at the shot. The hand cannot do that. After the handle was brought up, the main shaft first stands still for 36 degrees, then the collar needs 29 more. From the READY position the shot comes after 21. Even if the crank is put on without turning it back, the collar's teeth still overlap by about 0.6 mm. For an arbitrary stop, about 7 shots in 10 come too early (CALCULATED).

Then the line pulls on the drum, the winch gears, the main gear and the main shaft, which weigh as much for the line as 300 g instead of 24 g. The filament pins are out, so nothing holds them. CALCULATED: the dart flies about 20 % slower, and the gears take up to 1.7, 3.3 or 5.0 J (1, 2, 3 springs). After the free play of the cup (40 degrees, MEASURED) they take the crank along: the handle can reach about 5 to 9 m/s (rough). The adult's hand is on it. Bruised or broken fingers are possible.

**How sure:** 80 % that the drum is still coupled, 50 % on the speed.
**Repair:** a new step before "Bar out": "**Bar in. From behind, touch the line between drum and rail with a finger. It gives way easily: cut it there** with side cutters. It is stretched tight: hands off, see below." The dart then flies without a line, as in every hand shot of sheet 1, in the same free zone.

### 4. MUST: the sled can hang on the line, and the sheet then says to pull the pins that hold it
*No plate. Sheet 2 (the same page), test day card, emergency card.*

After a hard pull the collar can jam against the ring at the end of its screw. CALCULATED: it comes off by itself up to a friction of about 0.23, and jams above about 0.25. Fresh vaseline is about 0.1 to 0.15 (GUESSED), dry or sandy plastic 0.3 and more. The sheet says to grease it and tests it ten times with a clean winch, but nothing repeats that after a day in the garden.

If it is jammed at the next shot, the gear lets go of the sled and the drum does not let go of the line. The sled now hangs on the line with 34, 68 or 102 N, held only by motor, winch gears and the two bits of filament. The motor runs on and lowers it by up to 86 mm, so perhaps no window is free for the red bar. The screen says that no shot was seen. The student waits 2 minutes, pulls the plug, finds a drawn sled, and may well turn to the step "take the two bits of filament out". That is the shot, with fingers in the gears.

The team's own hazard analysis mentions a sled hanging on the rope, but only for a broken wire and "by reasoning". No sheet warns of it.

**How sure:** 90 % that this follows once the collar jams; how often it jams can only be tested.
**Repairs, no parts:**

- Before the steps with the filament: "**Is the line between drum and yoke stretched tight like a string? Then the sled hangs on it. Nobody touches filament, gears or crank.** Motor still works: everybody back, zone empty, `clear`, then `fire` once more: turning forward lowers the sled step by step to the front." (A forward `jog` does not help: the program refuses it while drawn, READ in `base_logic.h`, line 672.) "Motor dead: everybody out, ask for help." I have only read the program for this, not run it: try it first with rubber bands and a collar held in on purpose.
- On the card, before the first draw of a day and after every pull: "Dart in, jog forward a little, then pull 10 cm of line off the drum by hand. It must run off easily. If not: no shot, grease the screw."

### 5. SHOULD: 0.10 mm fat is fine, 0.15 mm is not, and it hits everything at once
*All plates. Plate 1 shows it.*

![How fat may it print](img/2_how_fat_may_it_print.png)

I made every part "fat", layer by layer as it lies on the printer, and put the machine together again (MEASURED in the meshes, d on each face).

- **d = 0.05 and 0.10:** every pair I tried still goes together: sled, rails, side plates, axle, sleeve, winch, five gear pairs. 
- **d = 0.15:** almost all of them bind.

Errors of 0.2 mm on a diameter are therefore survived, and 0.3 to 0.4 mm are not. The team's rule "stop and send a photo" is right, but costs days.

**Repair without new files:** if plate 1 is tight *everywhere*, set "X-Y contour compensation" in the slicer to -0.05 mm and "X-Y hole compensation" to +0.05, print only the small round bearing plate again (8 g) and try it. Use the same values for all other plates. This must not be combined with changed drawings.

### 6. SHOULD: with three springs the side plates are the first to crack
*Plates: hand 3 and 4 (no new print needed).*

The hottest point is the inner corner above the rear foot, when the sled hits the bumpers. CALCULATED from the team's own stress model (35 MPa once for PLA, about half of that for many shots, GUESSED):

| Case | Stress | Factor for one shot |
|---|---|---|
| two springs | 16 MPa | 2.2 |
| three springs, expected rubber | 20 MPa | 1.8 |
| three springs, hard rubber | 25 to 28 MPa | 1.2 to 1.4 |
| three springs, **no dart in it** | 39 MPa | **0.9: it breaks** |

The pieces are not the danger: the sled stays tied to its springs and the plate cracks after the dart has gone. The danger is the next draw on a cracked plate.
**Repair:** two springs are the normal case (3.5 m), three only for a counted series of 5 to 10 shots. Add "the inner corner above each rear foot" to the list of places to look at after every shot: it is not there today.

### 7. SHOULD: so many rules that the five important ones drown
*No plate.*

COUNTED by program (roughly): 35 sentences with a ban or a must in sheet 1, 40 in sheet 2, 41 in the hazard analysis, 42 on the three cards, and 15 boxes on the test day card. "If one box stays empty, no shot today", but three of the 15 boxes are for the motor and can never be ticked on a hand crank day. The student learns on day one that empty boxes are normal.

**Repair:** two cards, one for hand and one for motor, and on top of each only these five, in large letters:

1. Nobody in front, from the first push until the sled is seen at the front. An adult is there.
2. Glasses on. A board between springs and faces.
3. Never shoot it empty.
4. Red bar in before a hand comes near. No window free: no hand.
5. Nothing happens? Nobody moves for 2 minutes. Then the plug, from behind.

Everything else is work for the evening before, not for the moment of the shot.

### 8. SHOULD: no paper says that the launcher must not stay in a hot car
*All PLA parts.*

The battery card forbids it for batteries, the test day card forbids sun only for a *drawn* launcher. PLA softens at 55 to 60 degrees, and a closed car in summer gets there. Rails, side plates and gears then warp by more than the 0.1 to 0.2 mm that the fits allow, without looking broken. **Repair:** one line on the card: "Never leave it in a car in the sun. If it happened: springs stay off, and all tests without springs again."

### 9. NICE: small things
- **The knot in the drum.** Its pocket is 4.4 mm wide and 3.4 deep (MEASURED). "A figure of eight, twice" in 1 mm line is likely thicker (GUESSED) and then rubs on the shaft. Say: one figure of eight, pulled tight, then the shaft must turn freely. *Plate 1, no new print.*
- **The board for the winch test** must be at least 12 cm wide: its two screws are 89 mm apart (MEASURED). The sheet names only thickness and length.

## Attacks that did NOT succeed

| Attack | Why it failed |
|---|---|
| Six winch parts on plate 1: do they go together, does the collar free itself? | Yes with d up to 0.10; collar works with vaseline at 5, 20 and 50 N. Only dry or dirty it jams (attack 4) |
| Gears bind | 0.61 to 0.63 mm of play as drawn, 0.17 to 0.21 left at d = 0.10. With axes 0.2 mm too close as well, one pair has no play left at d = 0.10, the others little |
| Bearing put in the wrong way round | By reasoning both mistakes are harmless: the big gear then locks against drawing, the drive gear slips. The sled cannot be drawn |
| Gear teeth in PLA creep while drawn | about 9 MPa on one tooth with three springs, 10 minutes: fine in the shade |
| Springs too long or hooks too small | 34 N each, maker allows 38 N; the loop (about 13 mm) goes over the 8 mm pin. A hook cannot slip off: the pin is closed and screwed |
| Emergency cranking winds the line tight | an up stroke winds about 17 mm, the push before gave about 50 mm of slack |
| Crank handle hits the yoke | the handle is in the lower half when it shoots, the crank runs beside the yoke |
| Filament pins as fuse | break at 10.2 N m, three springs need 3.9; by the project's table the weakest teeth, the three equal gears, still have a factor of 1.7 at that load |
| 50 N on the winch for minutes, white plastic wheel | about 1.7 to 2.2 N m against a GUESSED stall of 6. Not proven, but test 2 of the motor sheet finds out before anything is mounted. Heat: the 10 minute pause in the rover paper is needed |
| Rover tips over | true, but known, and the mounting sheet asks for the tipping test before any pull |
| Screws working loose | the lugs carry the load, not the screws. The two screws of the axle flange stop only sideways movement |

## What I could not check
The real bearings, springs, motor and rubber. Friction of real greased parts. Shocks in PLA (all stress values are for slow loads). What fails first during a *draw* I could only take from the project's own table: the PLA teeth, factor about 2. The electronics and the program were not attacked. The motor side was checked for gear play and the emergency only, not step by step.
