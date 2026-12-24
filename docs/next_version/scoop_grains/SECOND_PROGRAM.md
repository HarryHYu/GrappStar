# The same plate in a second program

## Written before the first run, 24 December 2026, 04:05 UTC

The same balls at the same places, the same friction (0.10 between balls, 0.27 against the plate), the same speed, in LIGGGHTS 3.8.0. That program is not ours and uses a different contact law (Hertz instead of a straight spring).

| What we see | What it means |
|---|---|
| LIGGGHTS within 15 % of our program, pushing and dragging | Our program is right. The miss comes from the box, the way the bed was packed, or from the model of round balls |
| LIGGGHTS within 30 % of the **measured** forces, ours not | Our program has a mistake. Find it, and only then go to the scoop |
| Both differ from the measurement and from each other | The contact law or a mistake in one of them. No scoop |
| A box as wide and deep as in the experiment (24 x 22 x 15 cm) brings pushing up by more than 20 % | The small box was the reason |
| Three other packings differ by more than 20 % | One run was not enough to judge anything |
| A finer picture of the plate edge (0.5 instead of 1 mm grid) changes the force by more than 10 % | Our picture of the plate was too coarse |

**The size of the balls cannot be the reason:** the experiment had the same 3.2 mm balls.

**My guess:** LIGGGHTS agrees with our program within 15 %, and pushing stays 35 to 55 % too low.

## What came out, 24 December 2026, 08:00 UTC

- **Pushing down 0.159 (ours 0.157), dragging upright 0.073 (0.076), nose down 0.043 back (0.044) and 0.020 down (0.021).** So line 1 of the table: our program is right, my guess was right too.
- Packings differ by 1 %, the finer plate changes 2 %, the wide box 7 %, the deep one 4 %. Wide and deep were run one after the other, not together. Both together would have to bring 87 % to reach the measured force.
- **So the model of round balls misses it, and the scoop stays uncalculated.** More in [SCOOP_GRAINS.md](SCOOP_GRAINS.md).
