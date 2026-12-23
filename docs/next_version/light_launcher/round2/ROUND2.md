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
- **0.67 kg with the 104 g scoop, 0.63 kg with the 69 g one**, worked by hand. With the motor and a guessed 20 g driver: **0.74 and 0.70 kg. That meets 0.8 kg only if the battery counts as part of the rover.** A holder for the motor is not drawn and not counted.
- **Take the short one first.** The scoop breaks on its own landing sooner than anything else here. Slow costs 1.5 m of throw.
- **Loose dry sand only.** In firm sand or on a stone the scoop may break at either speed (`../../one_scoop/NOSE.md`).

## 1. What you own, what is missing

| Needed | Own it? | One honest line |
|---|---|---|
| Throwing | yes | one of your three steel springs, about 53 g |
| Line, cords for the hooks | yes | your 1 mm Dyneema |
| Screws, inserts | yes, but not for both launchers | 40 screws M3 x 8 and 29 inserts, deck included. You have 40 inserts and the present launcher uses 20 to 27 of them |
| All 19 kinds of printed parts | yes | PLA, the two soft rings TPU |
| Scoop | yes | `../../one_scoop/`, 69 g (3 kg rover) or 104 g (5 kg rover) with coins, thick keel |
| Winding by hand | yes | the crank: about 11 N on the handle for 30 N on the line |
| **Winding by motor** | **no** | needs one gear motor of 47 g, about [US$32](https://www.pololu.com/product/3485). On this drum its gears allow about 40 N when the drum is full |
| Your spare drill motor instead | too weak | 7 to 14 N on this drum, 30 N are needed |
| Your wiper motor instead | too heavy | 1.1 to 1.3 kg, more than the whole launcher |
| **Driver with a current limit** | **not sure** | without a limit the motor breaks its own gears. I did not check if your spare small driver can do it |
| Holder and joint between motor and drum | not drawn | print parts, but only sensible with the motor in the hand |
| Letting go by motor | not needed now | two cords by hand. Later two small servos |

## 2. How it works

<img src="img/hooks.png" width="49%" alt="The two hooks"> <img src="img/winch.png" width="49%" alt="The winch, right side plate and tray left out">

1. Nobody in front. Pull the sled back with the T handle, standing behind it, 25 N. Both hooks go into the sled. **Red bar into the rear holes at once.**
2. **Red bar over into the front holes.** For this moment only the two hooks hold, so reach in from the side. Then lay the scoop on the sled. The bar now stands in front of the scoop. The scoop hits it after 1 mm (104 g) or 15 mm (69 g), so the sled is blocked too.
3. **Line:** loose in the tray, up over the front end of the rail, along its top, past the **right** side of the red bar, over the top of the scoop to its line end. Never beside or under the rail. The red bar's handle is on the left, all cords go to the rear.
4. **Two separate actions:** each hook has its own cord. Each hook alone holds the sled.
5. The sled stops on two soft rings, the scoop flies on, blunt end first.
6. **Crank the line in.** The pawl keeps it. To let go: turn the crank a little further, push the tab above the tray forward, then let the crank turn back slowly. Do not let go of it.

**The rail does not lie down for the pull.** It stays up at 27 degrees. Instead the line leaves from a winch at the front edge of the rover, 37 mm above the deck. So there is no hinge that can jam, and no raised rail that tips the rover. The price is a tall front leg.

**A soft landing?** Not by hand: the last 50 cm of the flight take 0.1 s, a hand needs 0.2 s only to react. But the line can do it alone, if its last 50 cm run through something that rubs, for example a fold of cloth. In the sums 4 N of rubbing (0.4 kg on the scale) brings the landing from 4.6 to 2.9 m/s (long one: 5.7 to 3.6) and costs 30 cm. What is left is the fall itself. More than 4 N gains little and may jerk. Not drawn, try it with the test in section 5.

## 3. Checked

**In the drawing** (`check.py`), both lengths: no clash of the standing parts and their screw heads, of sled, spring and both scoops over the whole draw and shot, with the fall of the scoop as it leaves, of the red bar in both holes, or of the crank in 12 positions. Each hook alone stops the sled after 0.75 mm.

**Two mistakes found and mended on the way.** In my first drawing the spring pushed the hooks *open*, and the line pushed the pawl *out* of its teeth. Only rubbing would have held them. Now both are pushed shut. `check.py` tests this too.

**The loose line** (`line_path.py`): a chain of small links that is pushed out of all parts, 12 slightly different layings each.

| Way | Hangs on something |
|---|---|
| My first idea: a notch beside the rail, on the right | **caught** on stops, rings and leg in 2 or 3 of 12. Thrown out |
| Hanging down beside the rail | **caught** in some |
| **Over the top, right of the red bar** | **0 of 12, both lengths** |

This sum knows no rubbing and no knots, and it does not see the line pinched between the sled and a ring. So it can only say no, never a sure yes. The test in section 5 is still needed.

<img src="img/line.png" width="60%" alt="Five moments of the throw, from above">

**Strength** (`sums.py`), solid PLA, 25 MPa allowed across the layers and 40 along them (guessed, careful). The weakest places:

| Place | Load | Factor, short | long |
|---|---|---|---|
| Joint of the rail | someone leans on it with 5 kg | 2.1 | 2.1 |
| Six sided end of the drum | crank with 30 N, almost three times what is needed | 2.8 | 2.8 |
| Screw holes at the rear foot | sled hits the rings, about 210 N (long: 400 N) for a moment | 4.0 | 2.1 |
| Tongue of the winch | 40 N on the line | 4.8 | 4.8 |

One hook alone with the full spring: 7 or more. **The blow is the shaky number:** I guessed that the rings give 11 mm.

**Never let the sled go without a scoop.** It hits twice as hard. On the long one the screw holes then have a factor of only about 1.1.

**30 N for long:** by strength yes. PLA creeps, so do not leave it pulling for hours or in the sun. With the motor it takes 0.36 of the 0.49 N m its gears may see.

**Tipping,** line 12 cm high, weight 15 cm behind the front axle (guessed):

| Rover | Line level | 10 degrees down | 20 degrees | 30 degrees |
|---|---|---|---|---|
| 3 kg | 38 N | 30 N | 26 N | 24 N |
| 5 kg | 63 N | 51 N | 44 N | 39 N |

Needed with wheels turning: 13 N and 22 N. So it does not tip in normal use. **A 3 kg rover must not be pulled with the full 30 N** when the anchor is nearer than about 70 cm.

**Not checked:** knots in the loose line, if a finger and a screwdriver reach everywhere, wear, sand in the slot, the real spring.

## 4. Mass and print time

Grams and hours from PrusaSlicer, 0.2 mm layers, 100 % full. Its hours run high, so I took 0.74 of them, the ratio seen on one scoop in Bambu Studio.

| | g | hours |
|---|---|---|
| Rail, two halves and two joining plates | 169 | 5.3 |
| Front leg, rear foot | 84 | 3.1 |
| Sled, pusher, two soft rings (TPU) | 63 | 3.2 |
| Two hooks, their block, spring pin | 28 | 1.6 |
| Winch: box, side, drum, crank, pawl, tray | 134 | 5.4 |
| Spring (from its size, not weighed) | 53 | |
| Screws and inserts (guess) | 35 | |
| Scoop, with coins | 69 or 104 | 2.8 or 3.6 |
| **On the rover, by hand** | **634 or 669** | **about 22** |
| Motor (maker), driver (guess) | 67 | |
| Not on the rover: red bar, T handle | 49 | 1.7 |

The long one is 33 g heavier and 1 hour more. Only the front rail half and the front leg differ (`print_long/`).

- **Calculated:** grams, hours, speed, strength, tipping. **Guessed:** screws, driver, allowed stresses, how far the rings give, 15 % loss, the rover's sizes.
- **Supports only for the drum and the pusher.** The files in `print/` are already turned the right way up.
- Largest part 25 cm: rail halves lie across the plate, top side down.
- Order: slide the sled on at the joint **before** the two halves are screwed together. It does not go on from either end.

## 5. The one hour test: does the loose line run out?

If the line catches, the scoop stops short or jerks back. No sum can tell. **No spring, no launcher. An adult is there, glasses on, nobody within 6 m in front.**

1. Print `print/line_tray.stl` (about 40 minutes, 25 g).
2. Tape it to the edge of a table or box, 10 cm above the ground, low side forward. Tape over its holes.
3. Tie 4.5 m of the 1 mm line to a sock with **90 g of coins**. Fix the other end under the tray. Lay the line in the tray in loose zigzags, the sock's end last, on top.
4. Behind the tray, a strip of cardboard 5 cm wide and 42 cm long, its front end 20 cm higher. Tape two bottle caps to its sides, 10 cm before the front end. They stand for the rings. Lead the line from the tray over the front end, along the top of the strip, to the sock at the low end.
5. Throw the sock underarm along the strip, about 2 to 3 m. **20 times.** Write down each time: free, caught, or knot.

| Caught or knotted, of 20 | What it says |
|---|---|
| 0 or 1 | go on. Even 0 of 20 can still hide a failure in 1 of 7 |
| 2 to 4 | lay it wider and looser. Again 20 |
| 5 or more | this line path is wrong. I draw a standing spool, the line slips off its end |

A hand throws slower or faster than the spring as it likes, and a sock has no corners. So a pass is only a first sign. If it passes, do 5 more with the last 50 cm of line under a folded cloth: does the sock land softer, without a jerk?

**After that:** print both hooks, the hook block and the rear rail half with the sled (about 6 hours). Pull the sled by hand with the luggage scale to 2.6 kg against **one** hook, then against the other. Neither may open by itself.

**Files:** `parts.step` (all together, in place), `print/` (turned for printing), `stl/` (as drawn), `parts.py` (drawing), `check.py`, `line_path.py`, `slice.py`, `sums.py`, `throw.py`, `render.py`. For the long one put `STROKE=241` in front of the command.
