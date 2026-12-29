# Does the drill pull itself in? (grain simulation, part 2)

29 December 2026, 04:30 UTC, **first rough version, many cases still running. Simulated, not measured.**

- **In loose ground yes, in ground as hard as a real bed only with a pull on the rope.** One drill, true shape, 45 degrees, 100 turns a minute:

| Simulated ground | Hardness (1 cm2 cone at 25 mm, simulated) | 0.25 N push (rope slack) | 1.25 N (about 2 N on the rope) | 2.75 N (about 5 N on the rope) |
|---|---|---|---|---|
| Loose dry sand | 0.01 MPa | all the way in, 6 turns | - | - |
| Moist, very loose (stickiness of a dug bed) | 0.02 | all the way in, 9 turns | all the way in, 4 to 5 turns | - |
| Moist (stickiness of settled soil, but far softer) | 0.03 | - | all the way in, 6 turns | - |
| **Soft dug bed** (harder grains) | **0.12** | **stuck at 7 mm** | past 48 mm after 7 turns, still running | all the way in, 7 turns, but over the motor's stop from about 55 mm |

- **Big doubt:** real beds measured by others have about 0.2 to 1 MPa. Soil with the right stickiness comes out about 10 times too soft in this simulation. So the first three lines are too kind.
- The push for each rope pull is calculated (`docs/next_version/drill_bite/MORE_PUSH.md`), not measured.

Program `drill_dem.cpp`, every case with its settings in `cases.txt` and `summary.csv`, curves in `runs/`.
