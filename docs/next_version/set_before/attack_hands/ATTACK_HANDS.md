# Can a student build and repair the machine? Round 1

24 December 2026. Checked in the shapes of the first drawing (`../machine/parts.py`, commit 9d52987f). **Nothing was printed or put together.** The designers are changing the layout now: the long spindle, its nut, the drum's teeth and the soft finger go. This round therefore repairs only **what stays**. Round 2 follows on the new drawing, with the building pictures.

**Answer so far: it can be built, but not as drawn.** One roller can not be screwed on, and the machine can not come off the rover without taking it apart. All repairs below go in the shapes. They are proposals, not yet in the drawing.

## 1. Step by step

Every part, screw, screwdriver (blade 60 mm, handle 20 mm) and soldering iron came along a straight way past all parts already there. Lists: `build.txt`, `repairs.txt`.

| Step | Result | Repair |
|---|---|---|
| Inserts in spindle, base sides, upper roller, motor box | goes | |
| Insert for the **lower roller** | **does not go**: the tray's wall is in the way of the iron | window 20 mm wide in that wall, from 4 mm above the floor. Tried: goes |
| Drum, motor box, motor, shaft screws, lid | goes | |
| Soft finger | touches the drum, as wanted | |
| Tower to the rover, lower 2 screws | goes, **only while the tower is empty** | write it as step 1 |
| Tower to the rover, upper 2 screws | **does not go straight**: the guide lips are 1 mm in the way | lips start 50 mm above the foot, not 22. The motor box never goes below 62. Tried: goes |
| Whole unit into the tower, base from below, 4 screws | goes | |
| Upper roller and screw | goes | |
| **Lower roller** and its screw | **does not go** | the window, and the low block beside it 7 mm lower. Tried: goes |
| Red screw into the slot | goes | |
| Rubber band pegs | goes | |
| Repair: motor out | goes: lid off, 2 shaft screws from the front, motor up. **With the motor box all the way down one screw is hidden,** from 30 mm up both are free | say so in the text |
| Repair: machine off the rover | **does not go when built**: tray and spindle stand in front of the 4 screws | base off first, unit out upward |

**Turning by hand.** The text lets the student turn the spindle while it already sits on the motor. Then the hand turns the gears backward. Whether the motor stands that is not known. Better: tighten the two shaft screws last, or let the motor turn.

## 2. Play

What is left on each side when the printer takes u from the gap. "Jams" means less than 0.05 mm.

| | Drawn | u 0.2 | u 0.3 | u 0.4 | Better |
|---|---|---|---|---|---|
| Motor in its box | 0.20 | **jams** | jams | jams | 0.35 |
| T head in its slot | 0.25 | 0.05 | **jams** | jams | 0.45. It must fall out by itself |
| Journal in the motor box, and drum | 0.25 | 0.05 | **jams** | jams | 0.40 |
| Shaft in its hole | 0.25 | 0.05 | **jams** | jams | leave it, drill 3.3 mm |
| Base blocks in the tower | 0.25 | 0.05 | **jams** | jams | 0.40, the screws hold it |
| Motor box in the tower | 0.35 | 0.15 | 0.05 | **jams** | 0.50 |

- The first dart parts of this printer were already "barely fitting", so u of 0.2 to 0.3 is not far fetched.
- **Tower 1 degree crooked:** its screw holes allow up to 1.3 degrees, because the foot hangs 0.2 mm above the plate. Let it stand on the plate: 0 instead of 0.2.
- In the old layout the nut took 1.6 degrees as drawn and 0.4 with 0.1 mm of play left. So a crooked tower was fine only with a good print.

## 3. Sand and wet soil (judgement, no numbers)

- **The slot** opens to the side and below, so soil falls out. It can be brushed with a toothbrush when it hangs two turns below the plate, without taking anything apart.
- Its flat ceiling is the bad place: wet soil sticks there and the head no longer goes all the way in. **A hole of 4 mm through the ceiling to the side** lets a paperclip push it out.
- Play of 0.25 mm is as wide as a grain of middle sand. That is one more reason for 0.45.
- The coarse thread could be brushed too, but it goes. The new small nut in the shelf stays behind in the ground, so it must be clean only once.

## 4. Nothing by a tight fit alone, nothing small that breaks off

- **Lower and upper roller: fault.** An M3 x 8 pressed home clamps the roller, and it stands still. Left loose, it turns itself out. **Repair:** roller 3.2 mm wide, on a printed tube 3.5 mm long with a washer 0.8 mm. The screw clamps the tube, the roller turns. 3.7 mm of screw in the insert. Cost: the roller loses 13 % of the pull instead of 8 %, two rollers about 10 % together.
- Motor: held by the lid with 2 screws. Good. Rest: screws and inserts only.
- Supports: only on the red screw. No small parts hang on them.
- **One rubber band** carries the motor box. If it breaks, the box sinks. Use two.

## 5. What breaks first

Calculated roughly; the hold of an M3 insert (600 N) is GUESSED.

| | Gives way at |
|---|---|
| Rover drives against the screw in the ground: wheels slip | 17 N, nothing breaks |
| Stone at 0.3 m/s: the jerk | 80 to 120 N |
| **Neck of the red screw when it stands 4 cm out** | **47 N: breaks first** |
| Tower's 4 screws at the rover, only 13 mm apart | 104 N |
| Neck, screw all the way in | 154 N |

- **Falling over is worse than the stone.** The motor sits high. About 220 N at the top give about 1,500 N on each upper screw at the rover: they pull out. **Repair:** two more rover screws 40 mm higher (then about 330 N). Tried: they go in. The rover needs a wall there. Without one: a string from the tower's top to the front of the rover.
- A tower of 28 cm instead of 35 helps, but not enough by itself.

## 6. The cable

As drawn it leaves the lid upward inside the tower and has nowhere to put 11 cm of slack. It can fall out of the open front, where the line and the upper roller are.

**Repair, tried at 8 heights, it touches nothing:** lead it out of the lid round the front edge to the **outside of the tower wall without the roller arm**. A paperclip through a 2 mm hole holds it there at half way (157 mm above the foot). Free piece between lid and paperclip: **11 cm**. Slack 10 to 64 mm. The hanging arc is a guess of how a soft wire lies.

## Files

`build.py` (the steps), `repairs.py` (the proposed changes), `plays.py` (play, crooked tower, loads) and what they print.
