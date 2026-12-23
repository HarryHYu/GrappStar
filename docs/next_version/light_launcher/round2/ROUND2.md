# The light launcher, round 2: from study to drawing

24 December 2026. Everything is calculated or guessed. **Nothing was printed, weighed or thrown.**

> **No spring goes in before the police registry has answered, and an adult is there.** Printing and moving the parts without the spring is fine.

<img src="img/whole.png" width="80%" alt="The whole launcher, drawn">

## The answer first

- **All of it can be printed and moved by hand with what you own.** One steel spring, a cord to draw it, a crank to wind.
- **It cannot tow by itself yet.** For that one motor is missing, about US$32. Do not buy it now.
- **0.70 kg with the 93 g scoop, 0.67 kg with the 61 g one**, worked by hand. With the motor and a guessed 20 g driver: **0.77 and 0.74 kg. The goal of 0.8 kg is only just met, and only if the battery counts as part of the rover.** A holder for the motor is not drawn and not counted.
- **The throw:** 93 g leave at about 7.1 m/s with 2.4 J and fly 3.4 to 4.0 m. 61 g: 7.9 m/s, 1.9 J, 3.6 to 4.1 m. So 3.7 m is about the middle, not a promise.
- **The weakest idea is not a part, it is the loose line.** Test that first, one hour, no spring (section 5).

## 1. What you own, what is missing

| Needed | Own it? | One honest line |
|---|---|---|
| Throwing | yes | one of your three steel springs, about 53 g |
| Line, cords for the hooks | yes | your 1 mm Dyneema |
| Screws, inserts | yes, but not for both launchers | 40 screws M3 x 8 and 29 inserts, deck included. You have 40 inserts and the present launcher uses 20 to 27 of them |
| All 19 kinds of printed parts | yes | PLA, the two soft rings TPU |
| Scoop | yes | `../../one_scoop/`, 61 or 93 g with coins |
| Winding by hand | yes | the crank: about 11 N on the handle for 30 N on the line |
| **Winding by motor** | **no** | needs one gear motor of 47 g, about [US$32](https://www.pololu.com/product/3485). On this drum its gears allow about 40 N when the drum is full |
| Your spare drill motor instead | too weak | 7 to 14 N on this drum, 30 N are needed |
| Your wiper motor instead | too heavy | 1.1 to 1.3 kg, more than the whole launcher |
| **Driver with a current limit** | **not sure** | without a limit the motor breaks its own gears. I did not check if your spare small driver can do it |
| Holder and joint between motor and drum | not drawn | print parts, but only sensible with the motor in the hand |
| Letting go by motor | not needed now | two cords by hand. Later two small servos |

## 2. How it works

<img src="img/hooks.png" width="49%" alt="The two hooks"> <img src="img/winch.png" width="49%" alt="The winch, right side plate and tray left out">

1. Nobody in front. Pull the sled back with the T handle, standing behind it, 34 N. Both hooks go into the sled. **Red bar into the rear holes at once.**
2. **Red bar over into the front holes.** For this moment only the two hooks hold, so reach in from the side. Then lay the scoop on the sled. The bar now stands in front of the scoop. The scoop hits it after 3 mm (93 g) or 13 mm (61 g), so the sled is blocked too.
3. **Line:** loose in the tray, through the notch on the right, back to the scoop. Red bar and its handle are on the left, all cords go to the rear.
4. **Two separate actions:** each hook has its own cord. Each hook alone holds the sled.
5. The sled stops on two soft rings, the scoop flies on, blunt end first.
6. **Crank the line in.** The pawl keeps it. To let go: turn the crank a little further, push the tab above the tray forward, then let the crank turn back slowly. Do not let go of it.

**Different from the task: the rail does not lie down.** It stays up at 27 degrees. Instead the line leaves from a winch at the front edge of the rover, 37 mm above the deck. So there is no hinge that can jam, and no "barrel stays up" that tips the rover. The price is a tall front leg (75 g). **The deck must be 42 cm long, and its top at most 8 cm above the sand,** or the line is higher than 12 cm.

## 3. Checked

**In the drawing** (`check.py`): no clash of the standing parts and their screw heads, of sled, spring and both scoops over the whole draw and shot, with the fall of the scoop as it leaves, of the red bar in both holes, or of the crank in 12 positions. Each hook alone stops the sled after 0.75 mm.

**Two mistakes found and mended on the way.** In my first drawing the spring pushed the hooks *open*, and the line pushed the pawl *out* of its teeth. Only rubbing would have held them. Now both are pushed shut. `check.py` tests this too.

**Strength** (`sums.py`), solid PLA, 25 MPa allowed across the layers and 40 along them (guessed, careful). The five weakest places:

| Place | Load | Factor |
|---|---|---|
| Joint of the rail | someone leans on it with 5 kg | 2.1 |
| Screw holes at the rear foot | sled hits the rings, about 380 N for a moment | 2.2 |
| Six sided end of the drum | crank with 30 N, almost three times what is needed | 2.8 |
| Joint of the rail | the same blow | 3.8 |
| Rear foot | the same blow | 4.4 |

One hook alone with the full spring: 7 or more. Winch at 40 N: 4.8 or more. **The blow is the shaky number:** I guessed that the rings give 11 mm.

**Never let the sled go without a scoop.** It would be 10.7 m/s fast and hit twice as hard. The screw holes would then have a factor of about 1.1.

**30 N for long:** by strength yes. PLA creeps, so do not leave it pulling for hours or in the sun. With the motor it takes 0.36 of the 0.49 N m its gears may see.

**Tipping,** line 12 cm high, weight 15 cm behind the front axle (guessed):

| Rover | Line level | 10 degrees down | 20 degrees | 30 degrees |
|---|---|---|---|---|
| 3 kg | 37 N | 30 N | 26 N | 23 N |
| 5 kg | 61 N | 50 N | 43 N | 39 N |

Needed with wheels turning: 13 N and 22 N. So it does not tip in normal use. **A 3 kg rover must not be pulled with the full 30 N** when the anchor is nearer than about 70 cm.

**Not checked:** the path of the loose line, if a finger and a screwdriver reach everywhere, wear, sand in the slot, the real spring.

## 4. Mass and print time

Grams and hours from PrusaSlicer, 0.2 mm layers, 100 % full. Its hours run high, so I took 0.74 of them, the ratio seen on one scoop in Bambu Studio.

| | g | hours |
|---|---|---|
| Rail, two halves and two joining plates | 198 | 5.9 |
| Front leg, rear foot | 100 | 3.6 |
| Sled, pusher, two soft rings (TPU) | 63 | 3.2 |
| Two hooks, their block, spring pin | 28 | 1.6 |
| Winch: box, side, drum, crank, pawl, tray | 134 | 5.4 |
| Spring (from its size, not weighed) | 53 | |
| Screws and inserts (guess) | 35 | |
| Scoop | 61 or 93 | 2.6 or 3.4 |
| **On the rover, by hand** | **672 or 704** | **about 23** |
| Motor (maker), driver (guess) | 67 | |
| Not on the rover: red bar, T handle | 49 | 1.7 |

- **Calculated:** grams, hours, speed, strength, tipping. **Guessed:** screws, driver, allowed stresses, how far the rings give, 15 % loss, the rover's sizes.
- **Supports only for the drum and the pusher.** The files in `print/` are already turned the right way up.
- Largest part 25 cm: rail halves lie across the plate, top side down.
- Order: slide the sled on at the joint **before** the two halves are screwed together. It does not go on from either end.

## 5. The one hour test: does the loose line run out?

If the line catches, the scoop stops short or jerks back. No sum can tell. **No spring, no launcher. An adult is there, glasses on, nobody within 6 m in front.**

1. Print `print/line_tray.stl` (about 40 minutes, 25 g).
2. Tape it to the edge of a table or box, 10 cm above the ground, low side forward. Tape over its holes.
3. Tie 4.5 m of the 1 mm line to a sock with **90 g of coins**. Fix the other end under the tray. Lay the line in the tray in loose zigzags, the sock's end last, on top.
4. Next to it, a strip of cardboard 5 cm wide and 45 cm long, one end 20 cm higher. Tape two bottle caps to its sides, 10 cm before the high end. They stand for the rings. Lead the line along the right side, outside the caps, to the sock at the low end.
5. Throw the sock underarm along the strip, about 3.5 m. **20 times.** Write down each time: free, caught on a cap, or knot.

| Caught or knotted, of 20 | What it says |
|---|---|
| 0 or 1 | go on. Even 0 of 20 can still hide a failure in 1 of 7 |
| 2 to 4 | lay it wider, or lead it further outside. Again 20 |
| 5 or more | this line path is wrong. I draw a standing spool, the line slips off its end |

A hand throws slower than the spring (about 6 instead of 7 to 8 m/s, guessed), so a pass is only a first sign.

**After that:** print one hook, the hook block and the rear rail half with the sled (about 5.5 hours). Pull the sled by hand with the luggage scale to 3.4 kg against **one** hook, then against the other. Neither may open by itself.

**Files:** `parts.step` (all together, in place), `print/` (turned for printing), `stl/` (as drawn), `parts.py` (drawing), `check.py`, `slice.py`, `sums.py`, `render.py`.
