# The line pulls to the side: is the ruler rule still right?

29 December 2026. **A computer simulation; nothing is built or tested.** MuJoCo moves a rigid car with four wheels; the sand is our own force law (not grains), and its sideways part is rougher than the rest: friction plus the wall of sand the wheel has sunk behind. Code: [sim/side.py](sim/side.py).

**The rule tried:** pulled at an angle psi from straight ahead, the rover is safe if H ≤ 1.8 × the smaller of *reach ÷ cos psi* and *half the track width ÷ sin psi* (reach as in [ROVERS.md](ROVERS.md)).

**Answer: with 1.8 it fails to the risky side. Sideways, use 1.2 instead of 1.8.**

| Line pulled | rovers | with 1.8: wrong (of which "safe" but tips) | with 1.2: wrong (of which "safe" but tips) |
|---|---|---|---|
| straight ahead | 100 | 4 (0) | 26 (0) |
| 30 degrees | 100 | **17 (17)** | 10 (1) |
| 60 degrees | 100 | **19 (17)** | 4 (1) |

So on the 200 new sideways rovers the rule with 1.8 is wrong 36 times, 34 of them on the risky side. With 1.2 it is wrong 14 times, 2 on the risky side. **1.2 was chosen on these same rovers and has not been checked on fresh ones.**

Why, as far as the simulation shows: a wheel slides sideways much harder than it rolls, so the line must pull more before the rover gives way, and it tips first.

Trust least: the sideways sand force is the least checked part of everything here; no measurement was compared with it.
