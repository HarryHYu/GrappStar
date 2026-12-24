# The landing with bad black layers: which part goes first?

Everything is CALCULATED, nothing was printed or thrown. Bad layers hold 12 MPa (GUESSED), good ones about 30.
Already there and not done again: the battery cells, the arms' drive (`docs/review/attack_dart`), a jerk on the rope (`attack_dart11`).
New here: the whole black body, flank, tail, belly and back, a stone, the first drops.

**Short answer: nose first into a dug bed the black body holds at every speed, even with bad layers. Flat on the side is not, even from half a metre. A stone breaks good parts too.**
**The first part that goes is the black body itself**, at the corners beside the arm motor, and its side wall where the drill leans on it.

![Where to look](look.png)

## How far, how hard

Speed INTO the ground: 3.1 m/s = a fall from 0.5 m, 5 = a throw of 7 m/s coming in at 45 degrees, 8 = the most.
Ground hardness GUESSED: dug bed 0.15 MPa, lawn 0.5, settled soil 1.0. A flat side feels less than a thin probe, so a range from a third to all of it.

| Lands on | Ground | At 5 m/s: stops in, force | Body, MPa between layers | At 8 m/s, MPa | Bad layers | Good layers |
|---|---|---|---|---|---|---|
| **Nose** | dug bed | 25 mm, 190 N | 3 to 5 | 4 to 8 | hold | hold |
| | lawn | 11 mm, 410 N | 6 to 11 | 10 to 17 | just hold, crack when faster | hold |
| | settled soil | 7 mm, 610 N | 10 to 17 | 14 to 25 | probably crack | hold |
| **Tail** | dug bed | 17 to 44 mm, 80 to 230 N | 2 to 8 | 2 to 9 | hold | hold |
| | lawn | 6 to 15 mm, 250 to 640 N | 5 to 23 | 5 to 26 | perhaps crack | hold |
| **Belly** | dug bed | 7 to 16 mm, 250 to 620 N | 4 to 17 | 7 to 19 | perhaps crack | hold |
| | lawn | 3 to 6 mm, 680 to 1540 N | 11 to 41 | 13 to 53 | probably crack | perhaps |
| **Back** | dug bed | 7 to 13 mm, 380 to 900 N | 9 to 30 | 10 to 37 | probably crack | perhaps |
| | lawn | 4 to 6 mm, 960 to 1800 N | 23 to 61 | 29 to 93 | crack | probably crack |
| **Flank** | dug bed | 16 to 25 mm, 300 to 370 N | 5 to 31 | 5 to 32 | probably crack | right at the edge |
| | lawn | 8 to 15 mm, 390 to 780 N | 18 to 93 | 18 to 101 | crack | probably crack |
| **Stone**, nose first | path | nose squeezed 4 mm, 1500 N | 23 to 41 | 37 to 65 | crack | probably crack |
| **Stone**, any other side | path | 1400 to 4400 N | far too much | | break | break |

The body feels a flat landing on the flank a little more since the drills got their stronger sockets (258 instead of 253 g, drills 1.2 mm further out on each side).

First MPa number: whole body, 0.1 % left out. Second: worst corner. Full list: `rank.txt`.
Settled soil for tail, belly, back and flank is worse than lawn. On a stone even a fall from 0.5 m gives 15 to 25 MPa.

## Ranking: who goes first when the layers are bad

1. **Black body, corners beside the arm motor** (55 mm from the nose tip), and **the side wall behind the arm's hinge.** On the flank the drill has only 0.5 mm to the wall, then it leans on it: 7 to 13 MPa for each 100 N.
2. **Drill, where the thick part gets thin**, flank landing only: about 26 MPa in a dug bed. Less if it finds the wall first. Good layers just hold.
3. **The leg's two rings**, any landing in which the dart tumbles: over 12 MPa in about 20 of 100 simulated landings, 17 at most, because then the small six-sided piece slips. The simulated ground was hard, so rather fewer.
4. **The arms' thick round shafts**: up to 7 MPa of shear in a flat landing, bad layers take about 7. They slip on the motor first.
5. **The rope's post** feels nothing of a landing. Only a rope that goes tight in flight reaches it.

A normal throw comes nose first (body 48 to 78 degrees down) and then tumbles. So the nose rows are the first hit, and the flat rows are what may follow, slower. Toppling over from standing (1.5 m/s) in a dug bed: flank up to 13 MPa, the rest under about 12.

## The first drops

Half a page for the bench: `docs/build/first_drops/FIRST_DROPS.pdf`. No other paper had this order. Nose down from its own rope: 0.5 m, then 1 m into a dug bed, then 1 m on a watered lawn, then the launcher.
A dart without wires and cells is lighter and lands softer: passing is a good sign, not a proof. The same drops once more when wires and cells are in are worth the ten minutes.

**One old line to look at:** the run sheet drops the finished dart nose first from 1 m on a folded towel, five times. On a hard floor with a thin towel that is about as hard as a lawn or settled soil (9 to 15 MPa, the towel GUESSED). Better over the dug bed, or the towel at least 3 cm thick. Not changed here.

## The plastic dart that is already printed

**Do not drop it: nose first from 0.5 or 1 m into a dug bed it would very likely survive (2 to 4 MPa), so the test shows nothing; on its side it can crack from 0.5 m (5 to 27 MPa, plastic takes about 15); and what holds in plastic says nothing about black layers.**
It is needed whole for fitting and for the one motor test.

## What these sums can not say

- All the speed goes into one hit, and the body does not bounce: too hard rather than too soft. Tumbling and ringing after the hit are not in it.
- The body is one material with the same stiffness in all directions, on a grid of 0.8 and 0.65 mm. Its thinnest walls are 1.2 mm, so the corner numbers can be off by a third. Both grids find the same places.
- The masses press on simple patches, the trays are simple bars, and the hardness of the ground is a guess. Trust the order of the places more than the numbers.

Run again: `ground.py`, `flank.py`, `frame_fe.py 0.8`, `frame_fe.py 0.65` (needs `pypardiso`), `rank.py`, `pic.py`.
