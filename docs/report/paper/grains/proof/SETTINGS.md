# Settings for the grain simulations

29 December 2026. **Third version, same settings, now checked: see [RESULT.md](RESULT.md). Simulated, not measured. Heap and buried plate fit, except medium sand at 2 widths deep (33 % too high). A plate dragged sideways comes out up to 1.8 times too strong: do not trust dragging forces.**

| | Dry sand, all states |
|---|---|
| Friction grain on grain | **0.5** |
| Rolling resistance (sds) | **0.25**, stiffness of the rolling spring `kr = 5 * E * d / 60`, damping 0.25 * sqrt(m * kr) |
| Twisting | marshall |
| Contact | Hertz `hertz/material`, E = 1e7 Pa (softened), nu 0.25, bounce 0.3 (`damping coeff_restitution`), Mindlin sideways |
| Grain | 2650 kg/m3, sizes evenly from 0.8 to 1.2 d, no stickiness |
| Friction grain on tool | 0.4 (GUESSED for plastic) |
| Time step | 0.18 of the Rayleigh time of the smallest grain (`grains.py`) |

**The packing decides more than the friction.** It is set by the friction during the settling only (then switch to 0.5). No rolling resistance while settling, except for loose:

| State | Friction while settling | Solid share reached | Friction angle in a squeeze test at 3 kPa, peak / late |
|---|---|---|---|
| Loose | 0.5 (with rolling 0.25) | 0.54 to 0.56 | 25 / 25 degrees |
| Medium | 0.3 | 0.59 | 29 / 27 |
| Dense | 0.1 to 0.2 | 0.61 to 0.63 | 34 to 35 / 28 |

Why these: a flat plate of 50.8 mm, buried 2 plate widths deep and pulled up, 8 grains across the plate. Breakout number N = force / (weight of the sand column above it):

| Depth | Packing | Simulated | Measured by others (Fadl 1981, 76 mm plate) |
|---|---|---|---|
| 1 plate width | loose | 2.8 | 2.5 |
| 1 | dense (0.2) | 3.5 | 3.8 (medium 3.2) |
| 2 | loose | 3.2 | 3.8 |
| 2 | medium (0.3) | 6.9 | 5.2 |
| 2 | dense (0.2) | 8.4 | 8.3 |
| 2 | very dense (0.1) | 10.0 | none, denser than any test |

## Moist soils

Same grains, plus a constant pull at every contact that breaks when the grains part (`dmt`). Stickiness **k** = pull / grain diameter^2, so finer grains keep the same soil: `cohesion of LAMMPS = k * d / pi`. Damping here `viscoelastic` with `1 * sqrt(E / rho) / d^2` (6 times more makes the soil too weak, tsuji and coeff_restitution are refused). Settle with k = 0, then switch it on.

| Ground | k (Pa) | Friction while settling | Gives cohesion | Friction angle | Goal, from kedge/soil/SOIL_CHECK.md |
|---|---|---|---|---|---|
| Damp sand | **1300** (700 to 2700) | 0.3 | 1.0 kPa (0.6 to 1.8) | 30 | 0.5 to 2 kPa. Moist sand measured by others: 0.6 kPa from 3 % water on (Richefeu 2006) |
| Dug bed | **3000** (1300 to 5000) | 0.5 | about 2 kPa (1 to 3) | 30 (settled looser, not tested yet) | 1 to 3 kPa, 25 to 31 degrees |
| Settled moist garden soil | **9000** (5000 to 15000) | 0.3 | 5 kPa (3 to 8) | 32 | 3 to 8 kPa, 27 to 33 degrees |
| The same, by the Danish fields | **21000** | 0.3 | 11 kPa | 33 | 9.7 to 16.8 kPa |

From 8 squeeze tests at 3 and 9 kPa (`element.csv`, 2000 grains, one run each): k 1000 / 3000 / 8000 / 20000 gives 0.8 / 1.9 / 4.5 / 10.5 kPa. **Checked only in the squeeze test, not on a tool.** The model knows no water, no roots, no crumbs, no crust, and soil once broken sticks again when the grains touch: that is kind to the hold.

**Known faults**
- Only right for **about 8 grains across the tool** (the drill of 16 mm: grains of 2 mm). Finer or coarser grains change the answer; at the plate 12 instead of 8 across gave 7 to 8 % less pull.
- The friction angles are 4 to 8 degrees lower than those of the real sand in these tests (33.6 loose, 41.5 dense). Coarse grains seem to make up for it at the plate.
- The peak comes after 8 mm of pull, in real sand after 1 to 3 mm (GUESSED from usual curves). **Do not use the way, only the force.**
- Do not use friction 0.7 with rolling 0.6: right angle, but the plate holds 2 to 3 times too much.

Program: LAMMPS from pip (`pip install lammps mpich`, `LD_LIBRARY_PATH=<venv>/lib`). `grains.py` law and sand, `tools.py` tools in a box, `element.py` squeeze test.
