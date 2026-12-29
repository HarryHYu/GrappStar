# Can one current sensor see one dead or blocked drill motor of the two?

**Yes, with the drills in air and a stored "good" value from the same two motors; no, not while they are in soil.** The dart's program now has this check on two bench keys: `C` stores, `c` compares. It only warns.

## The three ways asked about

| Way | Works? |
|---|---|
| Start the motors 150 ms apart and compare the steps in current | **No.** Both motors hang on one driver channel (AOUT1 / AOUT2): they can only start together |
| Run each alone for 200 ms | **No**, for the same reason. It would need the second motor on the spare channel (D6 / D7): new wiring and new program |
| Compare with a stored good value | **Yes**, in air |

## Numbers (a model, not your motors)

Healthy, stored and later measured: warned for nothing; one dead or one blocked: found. 20 % spread between motors, battery 7.0 to 8.4 V.
"Drift" is what changes between storing and checking (cold, grease, wear). **Nobody has measured it.**

| Drift | False warnings | Dead motor found | Blocked motor found |
|---|---|---|---|
| 10 % | under 0.1 % | 99.4 to 99.9 % | 100 % |
| 20 % | 0.0 to 0.6 % | 98.1 to 99.3 % | 100 % |
| 30 % | 2.8 to 4.8 % | 95.7 to 97.2 % | 100 % |

So it meets "over 95 found, under 2 false" up to 20 % drift, **not at 30 %**. It warns under 0.70 times the good value (dead) and over 1.5 times (blocked).

## How to use it

Drills in air, full speed, not armed. Once, after you have **seen both turn**: `C` (`drill check: good value stored, 70 mA`). Before drilling: `c`.
The motors run 1.5 s. A warning blocks nothing: look at the motors. After changing a motor or a screw: `C` again.
`C` refuses a value under 45 or over 250 mA, but it cannot know that both motors turned when you stored it.

Reproduce: `sim/drill_check_model.py` (the table), `sim/bench_first_hour.py` (the program's answers), `test/test_logic.cpp` (section "bench drill check").
In soil one motor takes anything from about 35 to 250 mA (a guess), which hides the difference.
