# The light launcher, round 2: from study to drawing

24 December 2026. Everything is calculated or guessed. **Nothing was printed, weighed or thrown.**

> **No spring goes in before the police registry has answered, and an adult is there.** Printing and moving the parts without the spring is fine.

<img src="img/whole.png" width="80%" alt="The whole launcher, drawn">

## Does it fit my rover?

| | Short, slow one (drawn here) | Long, faster one |
|---|---|---|
| Throws at, 104 g scoop | **5.0 m/s** | 6.8 m/s |
| Lands, line on (range if my guesses are off) | **2.1 m** (1.7 to 2.5) | 3.6 m (2.8 to 4.2) |
| **Deck must be** | **36 cm long** | 42 cm long |
| **Top of the deck above the sand** | **at most 8 cm** | at most 8 cm |
| Clear space in front | the winch stands 7 cm out | the same |

**Deck higher than 8 cm?** Then the line is higher and the rover tips earlier. With the deck at 12 cm: 3 kg rover at 28 N, 5 kg at 47 N, level line. At 16 cm: 22 and 37 N. Up to 12 cm it still works for the pull that is needed (13 and 22 N). Above that hang the winch lower, on a plate in front of the rover. That plate is not drawn.

## The answer first

- **All of it can be printed and moved by hand with what you own.** One steel spring, a cord to draw it, a crank to wind.
- **It cannot tow by itself yet.** For that one motor is missing, about US$32. Do not buy it now.
- **0.70 kg with the 104 g scoop, 0.66 kg with the 69 g one**, worked by hand. With the motor and a guessed 20 g driver: **0.77 and 0.73 kg. That meets 0.8 kg only if the battery counts as part of the rover.** A holder for the motor is not drawn and not counted.
- **Take the short one first.** The scoop breaks on its own landing sooner than anything else here. Slow costs 1.5 m of throw.
- **Is 2.1 m of throw enough? In the middle case yes, in the bad case no** (section 3, the way that is left).
- **Loose dry sand only.** In firm sand or on a stone the scoop may break at either speed (`../../one_scoop/NOSE.md`).

## 1. What you own, what is missing

| Needed | Own it? | One honest line |
|---|---|---|
| Throwing | yes | one of your three steel springs, about 53 g |
| Line, cords for the hooks | yes | your 1 mm Dyneema |
| Screws, inserts | yes, but not for both launchers | 39 screws M3 x 8 and 28 inserts, deck included. You have 40 inserts and the present launcher uses 20 to 27 of them |
| All 20 kinds of printed parts | yes | PLA, the two soft rings TPU |
| Scoop | yes | `../../one_scoop/`, 69 g (3 kg rover) or 104 g (5 kg rover) with coins, thick keel |
| Rubber band | from the kitchen | one, round both hooks. Look at it before every use, they age |
| Winding by hand | yes | the crank: about 11 N on the handle for 30 N on the line |
| **Winding by motor** | **no** | needs one gear motor of 47 g, about [US$32](https://www.pololu.com/product/3485). On this drum its gears allow about 40 N when the drum is full |
| Your spare drill motor instead | too weak | 7 to 14 N on this drum, 30 N are needed |
| Your wiper motor instead | too heavy | 1.1 to 1.3 kg, more than the whole launcher |
| **Driver with a current limit** | **not sure** | without a limit the motor breaks its own gears. I did not check if your spare small driver can do it |
| Holder and joint between motor and drum | not drawn | print parts, but only sensible with the motor in the hand |
| Letting go by motor | not needed now | two cords by hand. Later two small servos |

## 2. How it works

<img src="img/hooks.png" width="49%" alt="The two hooks"> <img src="img/winch.png" width="49%" alt="The winch, right side plate and tray left out">

**Getting ready.** An adult is there. Glasses on, everybody behind the launcher. Block the rover's wheels, or it rolls when you pull.

1. **The sled is still in front, the spring almost loose.** Lay the scoop on the sled, blunt end forward. Lay the line: loose in the tray, up over the front end of the rail, then **straight over the peak of the scoop** to its line end. No slack between scoop and front end, all loose line lies in the tray. **Never through the triangle under a strut, never beside or under the rail.** From now on nobody goes in front.
2. **Pull sled and scoop back together** with the T handle, standing behind, 25 N. The sled lifts both hooks by itself and they fall in.
3. **Do not let go yet.** Look at both noses: down in their windows? The other hand, or better the adult, puts the **red bar into its holes in front of the scoop**, coming from the left, under the line. Now let the sled forward very slowly until the hooks hold.
4. **Safety cord:** lead it as a tight **ring** through the hole at the rear end of the rail and the hole in the pusher, and tie its two ends **to each other** with a bow: one end 5 cm, the other 3 m. Tie nothing to the rail. Then take the cord of the T handle out.

**The throw.** Red bar out: lift it 2 cm, then to the left, under the line. Arm never in front of the scoop. Everybody 3 m behind, glasses on, behind a board. Then **three pulls:** first the long end of the safety cord, **until the whole cord lies at your feet**. A cord that is still in the pusher would stop the sled in your hand. Only then hook one, then hook two. Each hook has its own cord, and each hook alone holds the sled. Before that all cords lie slack.

**Not throwing after all?** Red bar in. T handle's cord on, one person holds it. **Bar out while hooks and safety cord still hold.** Safety cord out, all of it. The other person lifts both hooks and keeps them up until the sled has moved 2 cm. Let it forward slowly, 25 N.

The sled stops on two soft rings, the scoop flies on, blunt end first. **A line that catches brings the scoop back,** that is why you stand 3 m away.

**Crank the line in.** The pawl keeps it. To let go: turn the crank a little further, push the tab above the tray forward, then let the crank turn back slowly. Do not let go of it.

**The rail does not lie down for the pull.** It stays up at 27 degrees. Instead the line leaves from a winch at the front edge of the rover, 37 mm above the deck. So there is no hinge that can jam, and no raised rail that tips the rover. The price is a tall front leg.

**A soft landing?** Not by hand: the last 50 cm of the flight take 0.1 s, a hand needs 0.2 s only to react. But the line can do it alone, if its last 50 cm run through something that rubs, for example a fold of cloth. In the sums 4 N of rubbing (0.4 kg on the scale) brings the landing from 4.6 to 2.9 m/s (long one: 5.7 to 3.6) and costs 30 cm. What is left is the fall itself. More than 4 N gains little and may jerk. Not drawn, try it with the one hour test.

## 3. Checked

The attack team looked twice ([second look](../../../review/attack_light/SECOND_LOOK.md)). The six points of the second look are changed in this version. Nobody has checked these last changes a third time.

**In the drawing** (`check.py`), both lengths: no clash of the standing parts and their screw heads, of sled, spring and both scoops over the whole draw and shot, with the fall of the scoop as it leaves, of the red bar, or of the crank in 12 positions. Each hook alone stops the sled after 0.75 mm.

**An attack by another team** ([ATTACK.md](../../../review/attack_light/ATTACK.md)) found real faults. Mended in this drawing, each one tried again in `check.py` or `sums.py`:

| Was | Now |
|---|---|
| Hooks did not snap in, they stopped the sled | a ramp under the nose. The sled lifts them 7 of 14 degrees and they fall in |
| Only a hair of weight kept them shut, a cord could hold them open | a rubber band in a groove, round both hooks and the rail. Even a weak one (0.5 N) closes with 9 N mm, 3 m of cord pull with 0.7 |
| The empty drawn sled stood there held by the hooks alone | scoop first, then draw. The red bar goes in once, while the hand still holds. The rear holes are gone |
| Between "bar out" and the throw only the hooks held | safety cord as a ring, pulled out completely from 3 m |
| Each hook hung on one short screw that could turn out | one printed 5.6 mm pin through everything, kept by a screw |
| The blow could break two screw holes at the rear foot | the rail pushes against a step of the foot. The joint has two keys |
| Loops could hang on screw heads and the pawl's tab in the tray | heads sunk in low cones, the wall beside the tab is as high as the rim |

Before that I had found two myself: the spring pushed the hooks *open*, and the line pushed the pawl *out*. Both are pushed shut now.

**The loose line** (`line_path.py`): a chain of small links that is pushed out of all parts, 12 to 24 slightly different layings each.

| Way | Hangs on something |
|---|---|
| My first idea: a notch beside the rail | **caught** on stops, rings and leg in 2 or 3 of 12. Thrown out |
| Hanging down beside the rail | **caught** in 17 of 24 |
| **Straight over the top of scoop and bar** | **0 of 24** (long one: 0 of 8) |
| The same, but the line has slipped over the edge of the rail | **caught** in 5 of 20 (attack team) |

This sum knows no rubbing and no knots, and it does not see the line pinched between the sled and a ring. So it can only say no, never a sure yes. The one hour test is still needed.

<img src="img/line.png" width="60%" alt="Five moments of the throw, from above">

**Strength** (`sums.py`), solid PLA, 25 MPa allowed across the layers and 40 along them (guessed, careful). The weakest places:

| Place | Load | Factor |
|---|---|---|
| Rear foot behind its step, at the foot plate | blow of **1000 N**, the bad case | 1.7 |
| Ear of the rail under a soft ring | blow of **1000 N**, the bad case | 1.8 |
| Keys in the joint of the rail | the same | 1.9 |
| Joint of the rail | someone leans on it with 5 kg | 2.1 |
| Six sided end of the drum | crank with 30 N, almost three times what is needed | 2.8 |
| Tongue of the winch | 40 N on the line | 4.8 |

One hook alone with the full spring: 7 or more. **The blow is the shaky number.** I expect about 210 N (long one 400), if the rings give 11 mm. The attack team says 1000 N if they give only 5 mm. So I took that as the bad case for both. **First test:** press one printed ring on the kitchen scale. It should give about 1 mm for 0.6 to 1 kg.

**Never let the sled go without a scoop.** It hits twice as hard.

**30 N for long:** by strength yes. PLA creeps, so do not leave it pulling for hours or in the sun. With the motor it takes 0.36 of the 0.49 N m its gears may see.

**Tipping,** line 12 cm high, weight 15 cm behind the front axle (guessed):

| Rover | Line level | 10 degrees down | 20 degrees | 30 degrees |
|---|---|---|---|---|
| 3 kg | 38 N | 30 N | 26 N | 24 N |
| 5 kg | 63 N | 51 N | 44 N | 39 N |

Needed with wheels turning: 13 N and 22 N. So it does not tip in normal use. **A 3 kg rover must not be pulled with the full 30 N** when the anchor is nearer than about 70 cm.

**The way that is left to pull the rover out** (`way.py`), with 2.1 m of throw:

| | Expected throw, 2.1 m | Short throw, 1.7 m |
|---|---|---|
| Line lying out in front of the winch | 1.96 m | 1.52 m |
| Scoop digs in: 20 to 40 cm in the sums, so 40 | - 0.40 | - 0.40 |
| Stop 80 cm before it, the line gets steep and lifts it | - 0.80 | - 0.80 |
| **Way for the rover** | **0.76 m** | **0.32 m** |

- **Needed: about 0.5 to 0.6 m** for a 50 cm rover, 3 or 5 kg: the front wheels out of their holes, then the rear wheels through the same holes (axles 30 cm apart, wheels 10 cm, guessed).
- **So: enough if all goes as expected, not enough after a short throw.** Pulling to 40 cm before the scoop gives 40 cm more, but there it holds only about two thirds.
- **Smallest throw that is enough: 1.9 to 2.0 m. With 20 % in hand: about 2.4 m.** That means 18 mm more draw (5.5 m/s instead of 5.0). It costs almost nothing in weight. I would do it, after the scoop has survived its drop test.
- The scoop never holds in about 10 to 20 of 100 simulated sands, 36 of 100 in the harder sum for 5 kg. A longer throw does not help there.
- 60 cm of digging, the older rule, would leave 0.56 m and 0.12 m.

**Not checked:** the ring's stiffness, the rubber band, the safety cord in motion, knots in the loose line, if a finger and a screwdriver reach everywhere, wear, sand in the slot, the real spring.

## 4. Mass and print time

Grams and hours from PrusaSlicer, 0.2 mm layers, 100 % full. Its hours run high, so I took 0.74 of them, the ratio seen on one scoop in Bambu Studio.

| | g | hours |
|---|---|---|
| Rail, two halves and two joining plates | 166 | 5.3 |
| Front leg, rear foot | 111 | 3.9 |
| Sled, pusher, two soft rings (TPU) | 63 | 3.2 |
| Two hooks, their block and pin, spring pin | 29 | 1.7 |
| Winch: box, side, drum, crank, pawl, tray | 137 | 5.5 |
| Spring (from its size, not weighed) | 53 | |
| Screws and inserts (guess) | 35 | |
| Scoop, with coins | 69 or 104 | 2.8 or 3.6 |
| **On the rover, by hand** | **663 or 698** | **about 23** |
| Motor (maker), driver (guess) | 67 | |
| Not on the rover: red bar, T handle | 46 | 1.5 |

The long one is 33 g heavier and 1 hour more. Only the front rail half and the front leg differ (`print_long/`).

- **Calculated:** grams, hours, speed, strength, tipping. **Guessed:** screws, driver, allowed stresses, how far the rings give, 15 % loss, the rover's sizes.
- **Supports only for the drum and the pusher.** The files in `print/` are already turned the right way up.
- Largest part 25 cm: rail halves lie top side down, **without a brim**, it would not fit.
- Order: slide the sled on at the joint **before** the two halves are screwed together. It does not go on from either end. The two soft rings go on **before** the front leg, later no screwdriver reaches them.
- Rubber band, about 15 cm round: put it over the rear rail half **before the sled**. It sits in the two notches and goes under the rail in front of the rear foot. If it breaks later, lead a cut band under the rail and knot it.
- The joint plates go in by hand. Too tight? File the keys, do not hammer.
- **Before any spring:** hang 5 kg on the ring of the safety cord for a minute, then open it from 3 m, ten times out of ten. The line is slippery, some bows slide open or lock.

## 5. What to do first

**The one hour test, no spring:** [FIRST_HOUR.md](FIRST_HOUR.md). It asks if the loose line runs out.

**After that:** print both hooks, the hook block and the rear rail half with the sled (about 6 hours). Pull the sled by hand with the luggage scale to 2.6 kg against **one** hook, then against the other. Neither may open by itself, and both must snap in without a finger.

**Files:** `parts.step` (all together, in place), `print/` (turned for printing), `stl/` (as drawn), `parts.py` (drawing), `check.py`, `line_path.py`, `slice.py`, `sums.py`, `throw.py`, `way.py`, `render.py`. For the long one put `STROKE=241` in front of the command.
