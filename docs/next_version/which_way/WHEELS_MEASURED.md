# How hard must one pull? What others measured on small wheels in sand

24 December 2026. **We measured none of this.** "Share" = pull divided by weight. Minus = the wheel does not need a pull, it pushes by itself.

## The answer

1. **A blocked wheel needs 0.5 to 0.97 of its weight.** Three laboratories, small wheels, quite shallow. (Until the evening of 24 December this page knew only two of them and said 0.7 to 0.9.)
2. **A wheel that turns a little too slowly for the winch needs 0.27 to 0.37.** One that turns faster than the winch pulls needs nothing on level sand, it pushes with up to 0.35.
3. **Nobody we found has pulled a small rover that was sunk to its axles.** Not with driven wheels, not blocked. That number is still a guess.
4. **"No machine" goes from 54 to 58 of 100.** What moves it is what the wheels do while the winch pulls: 89 to 98 if they are blocked, 41 if they turn too slowly, 39 if they help fully.

**The lesson for the test and for the rover: let the wheels turn a little faster than the line comes in.** Between 20 % too slow and 20 % too fast lies about half the weight.

## The table

| What was pulled | Weight on it | State of the wheels | Pull / weight | Source |
|---|---|---|---|---|
| One wheel, 17 cm across, loose silica sand | 24.5 N (2.5 kg) | **blocked**, 33 mm deep | **0.9** (0.8 to 1.0) | [Sensors 2020, figure 20](https://www.mdpi.com/1424-8220/20/16/4434/pdf), read by us on 23 December |
| One wheel, 31 cm, soft dry test soil made of sand | 80 to 85 N (8.5 kg) | **blocked**, 19 to 24 mm deep | **0.71** without ribs, **0.82** with | [Rover wheels, slip and skid, 2013](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf), figure 5 and table V |
| One wheel, 25 cm, soil made like Moon soil | 83 N (8.5 kg) | **blocked**, 28 mm deep | **0.51 to 0.68**, more when dragged faster | [Rover with a faulty wheel, 2024](https://www.mdpi.com/2226-4310/11/10/838), section 2.3 |
| The wheel of 31 cm | the same | turns 20 % too slowly for the pull | **0.27** without ribs, **0.34 to 0.37** with | the same |
| The same wheel | the same | rolls along without a motor, 5 to 7 mm deep | about 0.12 to 0.15 | the same, where the turning force is zero, read off by us |
| The same wheel | the same | driven, 20 to 60 % slip | minus 0.18 to 0.33 | the same |
| One wheel, 17 cm, loose test soil | 44 N (4.5 kg) | driven, 80 % slip, **sunk to half its radius** | **minus 0.35** | [Thesis on a small lunar rover, 2025](https://publications.ri.cmu.edu/storage/publications/2025/12/CMU-RI-TR-25-87_eholand_passive_and_skid_steer_mobility.pdf), figures 3.10 and 3.11 |
| **Whole small rover, 4 wheels**, loose poppy seeds | about 14 N (1.4 kg), our sum from 350 g on one wheel | driven, only spinning | **minus 0.09** | [Science Robotics 2020](https://crablab.gatech.edu/pages/publications/pdf/2020-ScienceRoboticsCombined.pdf), figure 5 |
| The same, moist sand | the same | driven, only spinning | minus 0.14 to 0.21 | the same, figure 6 |
| Whole rover, 300 kg, moist sand | 2940 N | driven, only spinning | minus 0.22 | the same, figure 6 |
| Whole rover, 400 kg, firm test soil | 3900 N | towed / driven | 0.05 / minus 0.25 to 0.27 | [Push-pull driving, 2015](https://ntrs.nasa.gov/citations/20150000897) |

Most values are read off figures: good to about 0.03. The single wheels carry 2.5 to 8.5 kg each, so a rover of 2 to 5 kg presses each wheel into the sand less than that. Two test soils are not beach sand.

**Not used:** a car pulled out of sand with 0.57 of its weight. One jerk, weight guessed.

## What we put in place of the guess

| | Before | Now |
|---|---|---|
| Whole drag of the dug-in rover | 0.55 (0.32 to 0.94), a guess | between rolling along (0.12) and blocked (0.97), all equally likely |
| What turning wheels take off | they need 0.3 to 1.0 of the drag, a guess | their own push, 0.09 to 0.35 |
| **Left for the winch** | 0.34 (0.17 to 0.67) | **0.37 (0.08 to 0.68)** |

**What the third laboratory changes** ([locked_from_half.txt](../which_ground/locked_from_half.txt)): the 58 took 0.97 as the most that a dug-in rover can drag. If a rover sunk to its axles drags no more than a wheel that stands 2 to 4 cm deep, that end lies anywhere from 0.5 to 0.97 and "no machine" falls to **46**. If it drags more the deeper it stands, as our cart sum says (0.5 to 2.3, middle 0.86), it is **58** again. With the guess we had until today (middle 1.0) it would be 64. **So the 58 stays, and an honest range for this one doubt is 46 to 64.** Sand morning 1 measures it: the locked cart.

**Limits are measured, the place between them is not.** That a wheel's own push may simply be taken off the drag is our assumption.

## What happens to the 54

Rover of 3 kg, of 100 imagined places, screw / thrown / laid out / no machine (test sheet of the morning; the one pass rule moves the screw by 1 or 2):

| Wheels | Share left for the winch | Ends |
|---|---|---|
| Old guess | 0.34 | 10 / 18 / 18 / **54** |
| **Measured pieces** | 0.37 | 9 / 16 / 16 / **58** |
| Turned slower than the winch pulls | 0.27 to 0.37 | 13 / 23 / 23 / **41** |
| Turned fast, drag small | 0.02 to 0.18 | 13 / 24 / 24 / **39** |
| Blocked, as we took it first | 0.71 to 0.97 | 0 / 1 / 1 / **98** |
| Blocked, all three laboratories | 0.5 to 0.97 | 3 / 4 / 4 / **89** |

- **It never falls under 39,** however well the wheels help. That part is anchors that do not hold, and strict doors.
- For 10 and 20 kg it falls, from 91 and 98 to 84 and 92: the new range has more easy cases.

## Written down before the run, and what came

- **My expectation** (commit before the run): about 48; blocked over 90; turned too slowly about 35. **The 48 was wrong.**
- **One mistake of mine, seen in the first run (56):** in about one of eight places the wheels pushed harder than the drag. Such a rover is not stuck. Now the drag is always at least the wheels' own push. That made it 58.
