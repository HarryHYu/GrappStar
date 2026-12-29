# Settings for the grain simulations

29 December 2026, 04:02 UTC. **FIRST VERSION, dry sand only. Simulated, not measured.** The moist soils follow; please do not guess them.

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

| | Simulated | Measured by others (Fadl 1981, 76 mm plate) |
|---|---|---|
| Loose | 3.2 | 3.8 |
| Dense | 10.0 | 8.3 (medium 5.2) |

**Known faults**
- Only right for **about 8 grains across the tool** (the drill of 16 mm: grains of 2 mm). Finer or coarser grains change the answer; this is being measured now.
- The friction angles are 4 to 8 degrees lower than those of the real sand in these tests (33.6 loose, 41.5 dense). Coarse grains seem to make up for it at the plate.
- The peak comes after 8 mm of pull, in real sand after 1 to 3 mm (GUESSED from usual curves). **Do not use the way, only the force.**
- Do not use friction 0.7 with rolling 0.6: right angle, but the plate holds 2 to 3 times too much.

Program: LAMMPS from pip (`pip install lammps mpich`, `LD_LIBRARY_PATH=<venv>/lib`). `grains.py` law and sand, `tools.py` tools in a box, `element.py` squeeze test.
