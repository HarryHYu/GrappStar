# Set before the crossing: the machine

24 December 2026, first drawing, sums corrected the same day. **Everything is calculated or guessed. Nothing was printed or tried.**

**The short truth:** pressed with the 0.9 kg a 3 kg rover can give, the screw stops about 4 cm deep in settled garden soil (3 to 4.5 in half of the cases) and holds what the rover needs in about 23 of 100. My older "46 of 100 all the way in" was wrong. In damp sand it works, in a dug bed about every second time. **What would change it most is a 6 mm hole made first** (section 6, on paper only). The first hour tests both. It asks for 2.5 kg, not 1.5: that is enough up to a wheel share of 0.5, and at 0.9 kg push only about 11 of 100 reach it.

> **The garden test of the screw comes first** ([TEST_SHEET.md](../TEST_SHEET.md)). How well it holds was checked with pulls that others measured, how deep it gets was not. If the screw does not hold there, nobody needs this machine. Before the big parts there is also [FIRST_HOUR.md](FIRST_HOUR.md), one small print of about an hour.

![Ready, screw in the ground, winding back](img/three_moments.png)

## 1. The honest question: does the rover hold against its own motor?

**Turning: yes, easily.** The motor is stopped at 0.13 N m. Standing still it could give about 0.25, at most 0.32 (calculated from its label). I counted with 0.36, on the safe side. The wheels hold 1.0 (2 kg rover), 1.6 (3 kg) and 3.2 N m (5 kg). It will not turn on the spot.

**Pushing: mostly no.** The screw stands 6 cm behind the rear wheels. Push too hard and the rear wheels lift.

| Rover, with 0.45 kg of machine | Lifts itself at | I use two thirds | Dug bed: all the way in | Settled garden soil: all the way in | Settled soil, middle depth |
|---|---|---|---|---|---|
| **2 kg** | 9 N | 6 N | 26 of 100 | **1 of 100**, lifts itself first in 99 | 3 cm |
| **3 kg** | 14 N | 9 N | 52 of 100 | **2 of 100**, lifts itself first in 96 | 4 cm |
| **5 kg** | 22 N | 15 N | 78 of 100 | **5 of 100**, lifts itself first in 69 | 5 cm |

**Nose 15 degrees down it lifts earlier:** 7, 11 and 19 N.

**So: no in settled garden soil.** The rover lifts itself before the screw is in. A 3 kg rover gets it about 4 cm deep, and that holds enough only 23 times of 100. In damp sand it works. In a dug bed about every second time.

**My first numbers were too kind** (46 of 100 all the way in, 3 kg). One of my three ways of counting let the push shrink to almost nothing by turning. Tests that others measured say: half of it stays, 45 to 64 % (`docs/next_version/drill_bite/turning/TURNING.md`, branch helper/attack-dart). The system team found this, and counts the same with its own program.

**What would help** (3 kg rover, settled soil, `holds.txt` part 5):

- **A person sets it:** pressing with 4 kg brings it all the way in about 9 times of 10, and then it holds.
- Soft or moist ground, a dug bed. A stronger motor does not help, the rover is too light.

Turning twice as hard changes little: the rover lifts first anyway.

**Does it hold then?** Share of cases that hold 1.5 times what the rover needs, wheel share 0.3 (pull divided by weight, **not measured yet**). Second number: the middle hold. **At the careful 0.6** (two numbers of others, [PULL_TO_WEIGHT](../../../report/PULL_TO_WEIGHT.md)) a 3 kg rover has 8 of 100 in settled soil and not 23, 37 in a dug bed and not 56, 69 in damp sand and not 94 ([careful.txt](../../which_ground/careful.txt)).

| | Settled soil | Dug bed | Damp sand | Lawn | Dry sand |
|---|---|---|---|---|---|
| 2 kg | 10 of 100, 3 N | 40, 7 N | 92, 41 N | 6, 3 N | **0**, 4 N |
| 3 kg | 23, 7 N | 56, 20 N | 94, 45 N | 18, 7 N | **0**, 5 N |
| 5 kg | 43, 19 N | 66, 33 N | 86, 48 N | 43, 20 N | **0**, 6 N |

The system team checked the formula with 66 pulls that others measured (`../hold_checked`, helper/attack-dart 0f54c6e7). Our second, much lower formula did not fit them, so all holds here use the high one. **Later the same day a test was found that fits only the low one.** With it no screw of a 3 kg rover passes ([both ends](../../anchor_tests/LOW_END.md)). They found no measured pull of a small screw with a thread in garden soil. **Above 49 N the plastic can break first.**

**Important: half way in is much worse than it looks,** and half way in is the usual case. The line then pulls above the ground and levers the screw out. Left of the hold: 92 % all the way in, 67 % at 8 cm, **46 % at 6 cm, 28 % at 4 cm.** So under 8 cm: screw it out and try another spot.

## 2. How one motor does everything

![The head lets go sideways](img/lets_go.png)

1. **Ready.** The ground screw hangs in the slot of the spindle. The nut round it keeps the slot shut.
2. **Screw in:** motor turns right. The spindle is itself a coarse screw in a fixed nut, with the **same step, 8 mm a turn**, as the ground screw. So it pushes exactly as fast as the screw bites. About 14 turns, 15 to 30 seconds. Turns counted = how far the spindle went down. **That is the depth only if the rover did not lift.** Nothing on the machine notices a lift yet.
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
| Needed at the careful 0.6 | 14 N | 20 N | 32 N |
| Rover tips backward at | 16 N | 27 N | 52 N |

**So it is a machine for a rover of 2 to 3 kg** on the level, with the wheels helping. At the careful 0.6 the 14 N are just enough for 2 kg, without line on the drum, and not for 3 kg. 5 kg is too much for this motor. Blocked wheels: no. The drum holds 4 m of line, so **4 m of crossing at most.**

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
- **Not decided: the driver board.** The spare small one takes 10.8 V at most, a full rover battery gives 12.6. The motor must be stopped at 0.13 N m. **At which current that is, nobody has measured.** The electronics team counts 0.19 A at 8 V, which is 0.09 to 0.16 N m.
- **Not drawn yet: room for the electronics,** about 20 to 30 g, and for a turn counter: a round part of about 15 mm that turns with the motor, with two thin wires that touch it.
- **Nothing is held by a tight fit alone.** Spindle on the shaft: two screws. Drum: caught between spindle and motor box. Ground screw: T head in the slot.

**Put it together:** drum on the spindle, motor box over it, motor in, two screws on the shaft (inserts first), lid, finger. Slide this into the tower from above. Base from below, turn the spindle into the nut by hand. Four screws. Rollers, line, rubber band over the two pegs on top of the tower and through the ears of the lid. Turn the spindle down two turns by hand, slide the red screw in with its loop of line, turn back up.

## 4. Checked

- **`check.py`: no clash** on the way down and up (12 places), while it winds (8 angles), with screw heads. The head slides out on the open side and on no other. In the ready place it cannot fall out. The drum's teeth bite to the left and slip to the right.
- **`sums.py`, weakest places:** neck of the ground screw if it stopped 4 cm too early and 25 N pull, factor 1.9. The two screws on the motor's shaft 2.0: they slip before anything breaks. Journal of the drum 2.3.
- **Known fault:** as drawn, the screws clamp the two rollers so that they do not turn. They need a little tube inside.
- **Not checked:** the line in motion, the rubber band, dirt in thread and slot, wear, how the motor heats up, the program.

## 5. What could kill the idea

1. **The rover is too light to push the screw in.** In settled soil the sums say so already. The first hour shows if they are right. **Or the screw does not hold** in the garden test: under 1 kg in half of the pulls.
2. **The loop of line grips the turning neck** and winds itself round the spindle. The first hour shows it.
3. **Soil jams the slot,** or the leaning screw does not let go. The first hour shows it too.
4. **It is 35 cm tall.** On a 2 to 3 kg rover that is a mast: it can tip on a slope, and it hangs 1 cm above the ground when ready. A step or stone hits the point. Shorter means a shorter screw.
5. **Nobody tells it when.** The rover must see the soft place *before* it, and must know if the screw held. Neither is solved here.
6. **Dry sand all around.** The screw holds 5 N there. Then this machine is useless.

**If 1, 2, 3 or 4 kill it:** a person sets the same screw with the hand key, pressing with about 4 kg, and hooks the line in. Then only drum, motor box and a short tower stay. That is half the print, and the winding back is the same.

## 6. What would make it go deeper? On paper only

One change at a time, settled garden soil, 480 calculated cases each (`deeper.py`). Middle depth, and how many of 100 hold 1.5 kg. A turning core keeps about half of its push, as others measured.

| Change | 0.6 kg push | **0.9 kg** | 1.5 kg | The catch |
|---|---|---|---|---|
| As drawn: core 8.4, thread 11.5 mm | 2.4 cm, 5 | **3.6 cm, 23** | 5.2 cm, 59 | |
| Core 7 mm | 3.2 cm, 23 | 4.6 cm, 48 | 10 cm, 79 | stopped half way, the plastic breaks at about 2 kg |
| Core 6 mm | 4.2 cm, 41 | 6.6 cm, 69 | 10 cm, 92 | the same, at 1.2 to 1.9 kg |
| Point tapered over all 10 cm | 3.6 cm, 32 | 5.4 cm, 60 | 8.4 cm, 89 | a new print, else free |
| Core 6 mm and that point | 10 cm, 75 | 10 cm, 90 | 10 cm, 100 | both catches |
| Wider thread, 15 mm | 2.6 cm, 14 | 3.7 cm, 34 | 5.6 cm, 70 | little gain |
| Step 5 mm, not 8 | 2.8 cm, 13 | 4.0 cm, 34 | 6.0 cm, 70 | little gain |
| Hole of 4 mm made first | 5.4 cm, 66 | 6.2 cm, 80 | 10 cm, 96 | somebody must make it |
| **Hole of 6 mm made first** | 10 cm, 98 | **10 cm, 100** | 10 cm, 100 | the same |
| Two screws turning against each other | 1.2 cm, 0 | **1.8 cm, 4** | 3.0 cm, 31 | **worse** |

- **Two screws do not pull each other in.** They only cancel the twist, and the twist was never the problem. Each gets half of the push.
- **The hole wins because the core is what costs the push.** The rod has already moved that soil aside. The thread still bites into fresh soil round it.
- **A person makes the hole** with 4 to 8 blows of a 0.5 kg hammer (3 to 6 J).
- **Not counted:** the soil next to the hole gets firmer or crumbles, a crooked hole, stones, roots. So "100 of 100" is too good. The system team took half of the stickiness and the top 1 cm away: 83 of 100 still hold 1.5 kg, 73 hold 2.5 kg. In a dug bed only 48 and 20 (`hold_checked/hole_attack.py`, branch helper/attack-dart). **So: a help in settled soil, not in a dug bed.**

**Worth a second row in the first hour: the 6 mm hole.** It needs no print, only a steel rod or an old screwdriver. The long point is the next one.

**Sums and drawing:** `holds.py` (section 1), `deeper.py` (section 6), `parts.py`, `check.py`, `sums.py`, `slice.py`, `render.py`.
