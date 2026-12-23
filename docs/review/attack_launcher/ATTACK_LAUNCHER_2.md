# Second attack on the launcher: motor side, jammed winch, hand shot, a day in the garden

24 December 2026. Nothing is printed, nothing was fired. SIMULATED = the real launcher program (base-3.0.8, unchanged) in the repository's own simulation; for the jam I added a collar that does not let go to the simulated machine. MEASURED = in the print meshes. CALCULATED, GUESSED as usual. `evidence/README.md` says which program belongs to what.

## The three things to change first

| | What | Where |
|---|---|---|
| **MUST A** | **I was wrong in the first report: `clear`, then `fire` does NOT bring a hanging sled down.** Nothing on the screen does. Take that sentence out of the sheets if it is already in | sheet 2, cards |
| **MUST B** | After a shot that failed, one press on `cock` makes the program say **READY, ok** while the sled hangs on the line | program |
| **MUST C** | The emergency shot by hand can be made safe **without cutting the line**: a quarter turn at the small gear first, and never turn the crank backwards. This replaces my first proposal | sheet 2, emergency card |

No new finding touches a print plate.

## 1. The jammed collar and the real program (A and B)

SIMULATED with 1, 2 and 3 springs, collar jammed from an old pull, or jammed at the last take-up.

**What happens.** The draw looks normal and ends with `READY`, `"taut":true`. At the shot the gear lets go, and the sled falls 25 to 27 mm (one spring: 67 mm) into the line. There it hangs, still about 20 cm drawn.

| The screen says | The student presses | What happens |
|---|---|---|
| 3 springs: `no release seen (SW_HOME did not close)`. 2 springs: `wiper over 5.0 A`. 1 spring: `fire cycle took too long`, after 2 minutes | `clear`, `fire` | refused: `NOT_SEATED` or `NOT_READY`. The sled stays |
| | `clear`, `cock` | 1 and 3 springs: **`COCKED ok`, `READY ok`**, but the sled hangs. 2 springs: over 5 A again, with one more jog also `READY` |
| | jog forward, reel | refused: `WOULD_FIRE`, `NOT_AT_REST` |
| | jog backward | stops by itself: `tension limit` |
| | `clear`, "I looked, the dart is in" (`cal seated`), `cock`, `fire` | only with 3 springs something moves: 206 to 158 to 118 mm. Then the big gear's teeth come round and meet the hanging sled |

None of these buttons fired it in the simulation. With one spring trust only the first line: there the program keeps turning for 2 minutes, the big gear's teeth come round to the hanging sled, and from then on my simple model is no longer right.

**No change of the program can lower it all the way.** From the shot to the next meeting with the teeth the motor pays out only about 86 mm of line (CALCULATED), and 206 are needed.

**A correction of attack 4.** The fall hits the line with 1.8 to 2.6 J. The two filament pins can take only about 0.4 to 1.6 J, depending on how much the machine gives (GUESSED: 20 to 80 N for each mm). So in many cases the pins break at once and a weak shot follows, while everybody still stands back. That is the harmless outcome. The hanging sled is the other one. I cannot say which is more frequent.

**What people should do then (replaces my old text):**
> Is the line between drum and yoke hard like a guitar string? (At READY it is only just straight and gives way 1 cm under one finger.) Then the sled hangs on it. No button, no filament, no crank. Everybody back, front clear, plug out. One adult, glasses on, behind the board, cuts the line **between drum and rail from behind** with side cutters. **It shoots at that moment.**

This is the one exception from "never cut a tight rope" on the emergency card, so that card must say so.

**Smallest changes of the program, in words:**
1. After a `fire` that ended without a seen release: refuse `cock`, `arm` and `fire` until somebody confirms with a new, separate button "I looked: the sled is at the front / still on the gear". Text on the screen: "NO SHOT SEEN. The sled may hang on the line. Look at the line, touch nothing." *This is MUST B.*
2. Notice the jam while drawing. A drum that does not come free also pays line out, so each take-up winds more than the draw made loose: SIMULATED 9 to 15 mm more, with a free collar mostly 0 to 2, now and then 8. A rule "five take-ups in a row on average over 8 mm more, within the first nine steps: stop, *the drum does not come free*" caught **120 of 120** jammed draws, with **5 false alarms in 120** good ones. It needs tuning. At that point the sled is drawn by less than half. *SHOULD.*

**And without any program: the drum check** from the first report (dart in, jog forward a little, pull 10 cm off the drum by hand). It stays the best protection.

## 2. The emergency shot by hand, without cutting (C)

I followed sleeve, main shaft and collar degree by degree, from the places where the program really stops. SIMULATED over 40 draws each: READY leaves 112 to 229 degrees to the shot with one spring, 44 to 129 with two, 31 to 96 with three. By the drawing it is 21.

| Way | Drum still locked at the shot, 1 / 2 / 3 springs | From any place at all | With only 21 degrees left |
|---|---|---|---|
| as the sheet says today | 74 / 64 / 53 % | 70 % | locked |
| crank put on pointing to the front, then as the sheet says | 74 / 45 / 9 % | 62 % | locked |
| crank never turned back: pulled off and put on again | 0 / 0 / 0 % | 5 % | locked |
| **small gear a quarter turn first, then crank never turned back** | **0 / 0 / 0 %** | **0 %** | **free** |

So **no stop is safe with the present text**, and **every stop is safe** with the last way. Steps for the sheet, after the two bits of filament are out:

> 1. Line hard like a string? Stop, see above.
> 2. Turn the **small gear** by hand a quarter turn, so that the top of the big main gear moves to the front, until it stops. Pull lightly at the line between drum and rail: the drum must turn. It does not: the drum is stuck, treat it like the hard line.
> 3. Extension on, screwed. Crank on, handle to the front, **without its screw**. Bar out, everybody behind. Push down.
> 4. Not shot yet? **Never bring the handle up again.** Pull the crank off, put it on again with the handle to the front, push down.

The small gear is low and in front, far from the springs, and the hands are there anyway for the filament. **How sure:** 90 % on the angles; nobody has tried whether the gears turn easily enough by hand.

## 3. The motor side sheet, step by step

I ran the team's build check again on the present shapes: 233 checks, no fault (every way in, every screw with a normal key). Then I looked for what it does not ask.

| Class | Step | What I found | Repair |
|---|---|---|---|
| SHOULD | contact levers | The six thin wires get no fixing anywhere, only the words "down the side plate and over the deck" in the wiring paper. The right pair passes next to one or two springs that move 24 cm in 0.1 s, the third pair next to the main gear. A torn wire is a dead front contact | tape at three places: below the lever, at the foot of the side plate, at the box. Pull each wire: nothing may reach a spring or a gear |
| NICE | the row of gears | The sheet lets you feel each pair once and says that the rail's right-hand screws cannot be reached later. One turn does not show a gear that runs out of true | turn the row ten full turns before the motor goes in |
| NICE | motor on the table, cover | Three screws no finger can reach. The sheet says so. Take the key with the screw stuck on it, motor lying flat, never standing | none |
| NICE | motor unit alone | falls over until its 2 screws are in. The sheet says so | none |

**What if the motor differs from the guess?** MEASURED, one full turn of disc, ring and shaft:

| White wheel sits | Result |
|---|---|
| 0.5, 1.0, 1.5 mm aside | turns freely |
| 2 mm aside | ring and disc touch |
| 0.5 mm too high | turns freely |
| 1 mm too high | jams, the cover does not close. Step 7 of the sheet finds it ("must lie on the edge without being pressed") |
| 0.5 to 2 mm too low | turns, only more play up and down. The thin rings take up 1.2 mm of it |

So 0.5 mm in any direction does no harm. The guessed sizes that really decide are the three ear holes, and the check sheet finds those.

**What if the motor turns the other way round?** SIMULATED with swapped wires, 20 tries for each command, from rest and drawn: **no shot**. From rest the first `cock` stops at 8 A or finds nothing to draw, and winding in stops with "SW_HOME opened while winding: motor wires?". Test 2 of the sheet finds it before the springs go on. One gap: with swapped wires a *drawn* launcher still accepts "jog backward", and each press then draws a little further. I pressed three times. Rule: nobody touches the motor wires while it is drawn.

## 4. A day in the garden

| Class | Attack | What it does | Repair without shopping |
|---|---|---|---|
| **MUST** | **One person alone** | A rule on a card does not stop anybody. It has to be impossible | The adult keeps the **four spring pins** at home or in a pocket. No pins, no springs, no shot. With the motor the adult also holds the **string of the yellow plug** and connects the plug |
| SHOULD | **Sand** | The gears are open and greased. The play is about 0.6 mm (MEASURED), garden sand is 0.1 to 2 mm: one grain can lock a pair, then the filament breaks. In the collar's screw sand raises the friction, and above about 0.25 the collar jams (first report, attack 4) | Launcher on its board, never on bare soil. Before every draw: look at the gears, drum check. After the day: brush, wipe the old grease off the coarse screw, new grease |
| SHOULD | **Grass** | The winch hangs behind the deck, its frame 48 mm above the ground and the drum 57 mm (MEASURED, deck flat on the ground). Uncut grass gets into drum and line | Board under it (18 mm), cut the grass or lay a cardboard behind the board |
| SHOULD | **Wet line** | The line brings water and mud into the drum and to the soft fingers. I cannot say if they then grip more or less | Wind in through a dry cloth held with a glove, only by the motor's slow `creep`; not near the drum. No shot with a wet line before the 30 g and 120 g test is done again |
| SHOULD | **Rain** | Electronics box has air slots, motor and driver are open | First drop: shoot or do not draw; plug out, sheet over it. A **drawn** launcher is never covered or carried |
| SHOULD | **Transport** | Shocks loosen screws in plain plastic, line falls off the drum | Springs and crank off, tape on line and gears. On arrival: all 8 side plate screws, both axle screws, test 1 without springs |
| NICE | **Left handed** | The crank is on the left. Who looks forward has the right hand at it. A left handed person will reach across or turn round, with the face nearer to rail and springs. 12 to 36 N at the handle is easy for either hand | "Everybody uses the right hand at the crank." Try ten draws without springs |
| NICE | **Uneven ground** | Hardly changes the distance: CALCULATED without line 4.9 m at 24 degrees, 5.7 at 34, 5.9 at 44. The zone still fits. The danger is falling over | Board must not rock when you press each corner. Weight on it as in the sheet |

**What nobody can do alone, and is not said so today:** the first spring by hand (one holds the yoke), taking the red bar out of a loaded launcher, looking after the zone while drawing, the emergency shot, and cutting a tight line.

## 5. The new ribs of the fix team
Not done. The branch `helper/launcher-fix` was not on the server when I looked last. The test (0.10 and 0.15 mm fat, both kinds of bearing) is ready to run.

## Attacks that did not succeed
Buttons that fire a hanging sled (none of eight tried); swapped motor wires that shoot (none in 720 tries of three presses each); a motor wheel 0.5 mm off; order of the motor side (possible); slope of the ground (distance hardly changes).

## What I could not check
How often a real collar jams. Whether the pins break or the sled hangs. Real wet or sandy grease. The simulated machine with a jam is mine and simple: it does not know breaking pins, and it ends when the teeth meet a hanging sled. Fingers and strength of real hands.
