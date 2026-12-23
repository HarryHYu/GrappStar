# Plan for the attack on dart round 11

**This is a plan, not a report. Nothing below is a finding.** Written from the unfinished state 71ce038e of `helper/dart11`, whose own report says "NOT FINISHED". The attack starts when that session says the state is final. Then every number here is read again from the final files.

Parts come from `kedge/out39` (dart coordinates) and from the final print plates, not only from the drawings.

| # | Place | What could hurt it | How I will measure it |
|---|---|---|---|
| 1 | Squeeze of the soft bridge (drawn 1.0 mm, the design needs 0.3) | Plate 0.3 to 0.8 mm, strip, cell length and two printed walls add up; soft plastic stays squashed after weeks, stiffer in cold | Add up the worst case and the likely case; run the team's own landing model at the ends; both directions: contact opens, or the cell can not go in |
| 2 | Way in of spring, bridge, plate and both cells | 0.2 to 0.4 mm fat walls, clamp stops only 0.7 mm further out | Grow the parts, sweep the cells in from above; force on the clamps; same again in the order of a field change |
| 3 | Soft ring on the button (hole 8.0, 0.4 thick, button 0.72 proud) | Button wider than drawn, ring printed 0.2 thicker, ring forgotten or folded | Height left over the ring for each error; does a forgotten ring show before power is on |
| 4 | Hard seat and spring pocket (3.5 deep) | Spring longer when flat than the pocket: the cell never touches the wall | Free depth against flat spring length; load on the wall if only an edge touches |
| 5 | Key of the ON plug and its slot (0.3 round the finger) | Slot closes in print; plug turned over at the charge socket; finger (1.2 thick) snaps and the stop is gone | Grow by 0.10 to 0.40; repeat the wrong-socket test with thin and shifted parts; bending of the finger under a hand push |
| 6 | Drill sleeve ring over the paperclip groove (0.75) | Pull across the layers, real width of two or fewer lines, a clip thicker than 1.0 | Own hand sum beside the team's; ring and groove with 0.2 mm error; layers in the final slice |
| 7 | Rope post and tie block (test 80 N) | Load across the layers, hollow spots, a jerk instead of a steady pull | Own sum at 80 N and with a jerk; what the test can and can not show |
| 8 | Arm couplers, gear and stops, flat landing | Landing load goes through a press fit; earth on a stop | Moment at the shaft from the landing model; angle lost for 0.5 and 1 mm of earth |
| 9 | Leg, its couplers and the slotted cheek | Landing far over, on a stone, load across the layers | Point load on the leg pad, sum for the thinnest section, compared with the team's limit |
| 10 | Nose, camera hole or dummy, tail cover, belly cover | A stone in the opening; dirt or a bent hook at the third battery change; warped body | Stone balls of 5 to 20 mm against the nose; covers on and off with 0.2 to 0.4 mm error; count of loose parts and tools for a change in the field |

## Also to do
- Write down the attacks that fail, with the same care.
- Final print files: closed bodies, right way up, right plastic, loose islands, the same shapes as in the drawings.
- Sheets against shapes: each new sentence read as a student would do it, in order.
- Texts outside `kedge/` that still describe round 10 (the team's report lists them itself): check that none leads to a wrong battery or plug step.

## Will not be claimed
Nothing of the dart in round 11 has been printed or fired. Spring, plate and button width were never measured by the team, so places 1, 3 and 4 can only end in a range and a test.
