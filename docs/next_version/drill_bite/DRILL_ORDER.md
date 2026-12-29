# The order of drilling: slanted, stand up a little, stand up almost, towing does the rest

The student's idea, 29 December 2026. State: an idea with angles worked out from the drawing. Not in the dart's program yet.

**Why:** a drill that is already in the ground cannot be swung round in an arc. The rope may only turn the dart while little of the drill is in the soil. In between, the drills go straight along their own line.

| Step | What turns, what pulls | Drill to the ground | Tip below the ground |
|---|---|---|---|
| 1. Bite | Arms push down, the nose stays on the ground, drills turn. The rope is slack | 23 to 27 degrees | 0 to about 1 cm |
| 2. First lift | Drills nearly stop. The rope pulls a little, the dart stands up slightly | 27 to 35 degrees | stays |
| 3. Drill straight | The rope only holds, the drills go in along their line | 35 degrees | to 2.5 cm |
| 4. Second lift | Deep enough not to slide: the rope pulls more | 35 to 45 degrees | stays |
| 5. Drill straight | The rope holds, drills go in until the nose is down | 45 degrees | to about 4.5 cm |
| 6. Towing | The pull presses the soil in front of the drills together, the arms reach their hard stops | 45 to 50 degrees | 4.6 cm |

- **Who decides:** the dart's tilt sensor measures how far the body leans. The dart's small computer sends that angle to the rover, and the rover winds rope in or lets it hold. Next step only when the angle of this step is reached.
- **50 degrees is the end:** the arms have hard stops there. Steeper needs other arms.
- **If the angle grows without rope being wound in,** or the rope comes in and the angle does not grow: the dart slides. Stop pulling, drill on, try again.
- **What a first test must show:** how deep the tips must sit before the first and before the second lift, so that the dart stands up and does not come out. 2.5 cm is a guess. Try 1, 2 and 3 cm by hand with the printed drills.

The angles are the ones of the film's drilling scene (`docs/media/src/toons/drill_pose.py`).
