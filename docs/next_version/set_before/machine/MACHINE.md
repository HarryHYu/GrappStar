# Set before the crossing: the machine

**A lower version is being worked on.**

24 December 2026, first drawing, sums corrected the same day. **Everything is calculated or guessed. Nothing was printed or tried.**

> **The garden test of the screw comes first** ([TEST_SHEET.md](../TEST_SHEET.md)). How well it holds was checked with pulls that others measured, how deep it gets was not. If the screw does not hold there, nobody needs this machine. Before the big parts there is also [FIRST_HOUR.md](FIRST_HOUR.md), one small print of about an hour.

![Ready, screw in the ground, winding back](img/three_moments.png)

## 1. The honest question: does the rover hold against its own motor?

**Turning: yes, easily.** The motor gives 0.13 N m, 0.36 when it stands still. The wheels hold 1.0 (2 kg rover), 1.6 (3 kg) and 3.2 N m (5 kg). It will not turn on the spot.

**Pushing: just.** The screw stands 6 cm behind the rear wheels. Push too hard and the rear wheels lift.

| Rover, with 0.45 kg of machine | Lifts itself at | I use two thirds | Dug bed: all the way in | Settled garden soil: all the way in | Settled soil, middle depth |
|---|---|---|---|---|---|
| **2 kg** | 9 N | 6 N | 78 of 100 | 36 of 100, **lifts itself first in 53** | 6 cm (3 to 10) |
| **3 kg** | 14 N | 9 N | 89 | 46, lifts in 38 | 9 cm (5 to 10) |
| **5 kg** | 22 N | 15 N | 96 | 51, lifts in 17 | 10 cm (6 to 10) |

**Nose 15 degrees down it lifts earlier:** 7, 11 and 19 N.

**The biggest doubt: how hard does the soil turn?** Another team thinks up to twice as hard as I count. Then the screw gets all the way in far less often. The first hour measures it.

**So: yes for 3 and 5 kg. For 2 kg only in soft ground.** That is why I drew the whole machine and not only the winding back.

**Does it hold then?** Share of cases that hold 1.5 times what the rover needs, wheel share 0.3 (pull divided by weight, **not measured yet**). Second number: the middle hold.

| | Settled soil | Dug bed | Damp sand | Lawn | Dry sand |
|---|---|---|---|---|---|
| 2 kg | 66 of 100, 41 N | 84, 30 N | 98, 45 N | 61, 32 N | **0**, 5 N |
| 3 kg | 77, 80 N | 88, 33 N | 95, 45 N | 80, 99 N | **0**, 5 N |
| 5 kg | 85, 83 N | 82, 35 N | 89, 47 N | 89, 106 N | **0**, 6 N |

The system team checked the formula with 66 pulls that others measured (`../hold_checked`, helper/attack-dart 0f54c6e7). Our second, much lower formula did not fit and is gone. They found no measured pull of a small screw with a thread in garden soil. **Above 49 N the plastic can break first.**

**Important: half way in is much worse than it looks.** The line then pulls above the ground and levers the screw out. Left of the hold: 92 % all the way in, 67 % at 8 cm, **46 % at 6 cm, 28 % at 4 cm.** So under 8 cm: screw it out and try another spot.

## 2. How one motor does everything

![The head lets go sideways](img/lets_go.png)

1. **Ready.** The ground screw hangs in the slot of the spindle. The nut round it keeps the slot shut.
2. **Screw in:** motor turns right. The spindle is itself a coarse screw in a fixed nut, with the **same step, 8 mm a turn**, as the ground screw. So it pushes exactly as fast as the screw bites. About 14 turns, 15 seconds. Turns counted = depth.
3. **Test it:** motor stands still, the rover drives forward gently. The closed side of the slot pulls at the screw. Wheels slip and the screw stays: good. With 3.5 kg on hard ground that is about 17 N (friction 0.5, guessed).
4. **Let go:** the motor turns slowly while the rover keeps pulling gently. When the open side of the slot looks back, the head slides out by itself.
5. **Lift:** motor turns left, the spindle climbs up again and leaves the nut. A rubber band holds it up there.
6. **Drive across.** The line runs out loose from the tray. No motor needed.
7. **Stuck?** Motor turns left. The drum's teeth bite, it winds the line up and the rover comes back. While it screws in (right) the teeth slip, and a soft finger keeps the drum still.

**How strong is the winding?** Motor stopped at 0.13 N m, a third lost in rollers and bearings:

| Already wound up | 0 | 1.1 m | 2.4 m | 4.1 m |
|---|---|---|---|---|
| Pull | **14 N** | 11 N | 9 N | 8 N |

| | 2 kg | 3 kg | 5 kg |
|---|---|---|---|
| Needed at wheel share 0.3 / 0.5 | 7 / 12 N | 10 / 17 N | 16 / 27 N |
| Rover tips backward at | 16 N | 27 N | 52 N |

**So it is a machine for a rover of 2 to 3 kg** on the level, with the wheels helping. 5 kg is too much for this motor. Blocked wheels: no. The drum holds 4 m of line, so **4 m of crossing at most.**

## 3. The parts

| Part | g | hours | Lies in the printer |
|---|---|---|---|
| Ground screw, long point, stays in the soil | 8 | 0.5 | on its flat side, with supports |
| Spindle and drum | 69 | 3.5 | standing |
| Base with nut and tray, two rollers | 59 | 1.9 | flat |
| Tower | 120 | 3.9 | on its back |
| Motor box, lid, soft finger (TPU) | 28 | 1.5 | flat |
| **Printed, on the rover** | **284** | **11.3** | |
| Motor, screws, line, band (guess) | 45 | | |
| **All, without driver and battery** | **about 330 g** | | |
| Hand key | 14 | 0.5 | flat |

- PLA, 100 % full, from PrusaSlicer, its hours times 0.74 as with the launcher. **Files:** `print/`, turned the right way. `stl/` as drawn.
- **Only 17 screws M3 x 8 and 9 inserts.** One of your motors: the spare drill motor. A rubber band from the kitchen. Nothing to buy.
- **Not decided: the driver board.** The spare small one takes 10.8 V at most, a full rover battery gives 12.6. The motor must be stopped at 0.13 N m. **At which current that is, nobody knows:** 0.25 A is not the same, it may already be 0.18 to 0.25 N m.
- **Nothing is held by a tight fit alone.** Spindle on the shaft: two screws. Drum: caught between spindle and motor box. Ground screw: T head in the slot.

**Put it together:** drum on the spindle, motor box over it, motor in, two screws on the shaft (inserts first), lid, finger. Slide this into the tower from above. Base from below, turn the spindle into the nut by hand. Four screws. Rollers, line, rubber band over the two pegs on top of the tower and through the ears of the lid. Turn the spindle down two turns by hand, slide the red screw in with its loop of line, turn back up.

## 4. Checked

- **`check.py`: no clash** on the way down and up (12 places), while it winds (8 angles), with screw heads. The head slides out on the open side and on no other. In the ready place it cannot fall out. The drum's teeth bite to the left and slip to the right.
- **`sums.py`, weakest places:** neck of the ground screw if it stopped 4 cm too early and 25 N pull, factor 1.9. The two screws on the motor's shaft 2.0: they slip before anything breaks. Journal of the drum 2.3.
- **Known fault:** as drawn, the screws clamp the two rollers so that they do not turn. They need a little tube inside.
- **Not checked:** the line in motion, the rubber band, dirt in thread and slot, wear, how the motor heats up, the program.

## 5. What could kill the idea

1. **The screw does not hold** in the garden test: under 1 kg in half of the pulls.
2. **The loop of line grips the turning neck** and winds itself round the spindle. The first hour shows it.
3. **Soil jams the slot,** or the leaning screw does not let go. The first hour shows it too.
4. **It is 35 cm tall.** On a 2 to 3 kg rover that is a mast: it can tip on a slope, and it hangs 1 cm above the ground when ready. A step or stone hits the point. Shorter means a shorter screw.
5. **Nobody tells it when.** The rover must see the soft place *before* it, and must know if the screw held. Neither is solved here.
6. **Dry sand all around.** The screw holds 5 N there. Then this machine is useless.

**If 2, 3 or 4 kill it:** a person sets the same screw with the hand key and hooks the line in. Then only drum, motor box and a short tower stay. That is half the print, and the winding back is the same.

**Sums and drawing:** `holds.py` (section 1), `parts.py`, `check.py`, `sums.py`, `slice.py`, `render.py`.
