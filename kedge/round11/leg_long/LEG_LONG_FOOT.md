# The leg's foot twice as long: does the dart still work?

For print round 12. A sum and a sketch, **no print file changed**. Everything is CALCULATED or simulated. Nothing has been printed or tested.

**Short answer: yes.** It folds, fits the launcher and gets up as before. It does not give the drills more push.
**The trick "leg out in front plus 1 N of rope" is safe for the leg. At 5 N, or with the tail already down, it is not.**

![The long foot](long_foot.png)

## 1. Folded and in the launcher (`fold.txt`)

- The foot grows only towards the nose: from 4.35 to 8.7 mm along the dart. That is 0.3 g more.
- It needs its hollow cut 4.35 mm further into the frame (44 mm3) and the top cover (55 mm3). No board, wire holder or cell lies under it.
- While the leg swings, the new part stays more than 9 mm away from everything else.
- Launcher: the check over 767 positions says FITS. The end the pusher touches is unchanged.

## 2. Getting up (`sums.txt`)

60 throws on loam and 60 on dry sand, the same throws for each foot. The simulated ground is hard and flat, so it does not show sinking.

| Foot | Gets up | Middle time |
|---|---|---|
| Simple bar, as in all runs so far | 120 of 120 | 6.1 s |
| Simple bar, twice as long | 120 of 120 | 5.2 s |
| Real curved foot | 120 of 120 | 6.1 s |
| Real curved foot, twice as long | 120 of 120 | 5.5 s |

The leg was needed in about half of the throws. The small differences in time are chance, not a gain.

## 3. The side push on the leg

While the dart gets up, the foot feels at most 3.5 N down and 3.5 N sideways (the sideways number is rather too high).

- The long thin part feels it most: about 12 MPa along the layers, 80 allowed.
- The ring gets about 4 MPa between its layers, together with the leg motor's full push about 9 of 12.
- The small six-sided piece feels nothing of it.

## 4. Leg out in front while the drills push

| Case | Turning force at the leg, N m | Small piece (0.1 g) | Ring, bad layers of 12 MPa |
|---|---|---|---|
| Rope slack or 1 N | at most 0.11 | 5 times safe | 3.4 times safe |
| 5 N by mistake, points hold, winch at its real speed | up to 0.60 | 0.9: may break | 1.5 times over |
| 5 N that never eases (worst case) | up to 1.4 | breaks | breaks |

At 2 N and more the nose can lift. The harm comes when it drops back onto the leg.
If the winch pulls on for 4 s, the dart ends up sitting on its tail, nose about 50 degrees up.

**A second danger, bigger than the rope: the tail comes down while the leg is still out.**
Then the drills screw the dart down onto the foot. The foot carries about 16 % of their pull. Bad layers reach their limit at about 9 N of pull at each drill, the small piece at about 14 N.
A drill can pull about 34 N. Before the tail touches, only the dart's weight loads the leg.

## 5. Does the trick get better with a long foot?

Hardly. The foot reaches just as far as before, so the push stays the same: 47 g alone, 87 g with 1 N.
Only the sinking gets less: in a dug bed 0.1 instead of 0.3 mm, in very loose soil about 1.4 instead of 5.5 mm (soil strengths GUESSED).

## 6. Rule for the dart's program

**Leg in front only with 1 N of rope or less; fold it back at a tilt of 16 degrees nose down (it starts at 21, so the tail has sunk by 5) and always before the tail is down; nose rises: rope slack, slowly, and leg back.**

Why 16: with the leg out the dart stands at 21 degrees nose down. At 17 to 15 degrees (points 15 to 20 mm deep) the nose touches the ground again, from there the leg carries nothing and only waits to be crushed (CALCULATED, `sit.py` of `docs/next_version/drill_bite/tricks`, level ground). On a slope the tilt sensor also counts the slope: then "always before the tail is down" is the rule that must hold.

Run it again: `fold.py`, `leg_sim.mjs` (needs `npm ci` in `sim_righting/v37_check`), `sums.py`, `pic.py`. `fast.py` is the ring sum with a faster solver (`pip install pypardiso`).
