# The light launcher, round 2: from study to drawing

24 December 2026, **first state: list and drawing stand. Strength, print hours and the one hour test come next.** Everything is calculated or guessed. Nothing was printed, weighed or thrown.

> **No spring goes in before the police registry has answered, and an adult is there.** Printing and moving the parts without the spring is fine.

<img src="img/whole.png" width="80%" alt="The whole launcher, drawn">

## The answer first

- **All of it can be printed and moved by hand with what you own.** One steel spring, a cord to draw it, a crank to wind.
- **It cannot tow by itself yet.** For that one motor is missing, about US$32. Do not buy it now.
- **0.70 kg with the 93 g scoop, 0.67 kg with the 61 g one**, worked by hand. With the motor and a guessed 20 g driver: **0.77 kg. The goal of 0.8 kg is only just met, and only if the battery counts as part of the rover.** A holder for the motor is not drawn and not counted.

## 1. What you own, what is missing

| Needed | Own it? | One honest line |
|---|---|---|
| Throwing | yes | one of your three steel springs, about 53 g |
| Line, cords for the hooks | yes | your 1 mm Dyneema |
| Screws, inserts | yes | only M3 x 8 and M3 x 4 x 5 |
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

<img src="img/hooks.png" width="49%" alt="The two hooks"> <img src="img/winch.png" width="49%" alt="The winch, right side plate left out">

1. **Red bar into the rear holes.** Pull the sled back with the T handle, from behind, 34 N. Both hooks go into the sled.
2. **Red bar into the front holes**, then lay the scoop on the sled. The bar now stands in front of the scoop. The scoop hits it after 3 mm (93 g) or 13 mm (61 g), so the sled is blocked too.
3. **Line:** loose in the tray, through the notch on the right, back to the scoop. Red bar and its handle are on the left, all cords go to the rear.
4. **Two separate actions:** each hook has its own cord. Each hook alone holds the sled.
5. The sled stops on two soft rings, the scoop flies on, blunt end first.
6. **Crank the line in.** The pawl keeps it. Press through the hole in the tray to let go.

**Different from the task: the rail does not lie down.** It stays up at 27 degrees. Instead the line leaves from a winch at the front edge of the rover, 37 mm above the deck. So there is no hinge that can jam, and no "barrel stays up" that tips the rover. The price is a tall front leg (100 g). **The deck must be 41 cm long, and its top at most 8 cm above the sand,** or the line is higher than 12 cm.

## Checked in the drawing

`check.py` cuts the shapes with each other. **No clash** of the standing parts, of sled, spring and scoop (both sizes) over the whole draw and shot, with the fall of the scoop as it leaves, of the red bar in both holes, or of the crank in 12 positions. Each hook alone stops the sled after 0.75 mm. The pawl blocks the pull of the line and clears every tooth when lifted.

**Not checked:** the path of the loose line. It is the part I trust least: it can catch on a ring or on the scoop's own corner. Also not yet: strength, tipping, if a finger and a screwdriver reach everywhere.

## Mass so far

Volume times density of PLA, solid, not from the slicer yet.

| | g |
|---|---|
| Rail, two halves and two joining plates | 191 |
| Front leg, rear foot | 118 |
| Sled, pusher, two soft rings | 60 |
| Hooks, their block, spring pin | 26 |
| Winch with crank, pawl and tray | 124 |
| Spring (not weighed) and screws (guess, 35 g) | 88 |
| Scoop | 61 or 93 |
| **On the rover, by hand** | **669 or 701** |
| Not on the rover: red bar, T handle | 47 |

**Files:** `parts.step` (all together, in place), `stl/` (one file per part), `parts.py` (drawing), `check.py`, `render.py`.
