# The DART on the table: the first hour, one part at a time

**Before you start.** The program is on the small board (XIAO). Arduino IDE: Serial Monitor, **115200**, "No line ending"; type the letter, press Enter. **Type only `h z b i 3 # s c C`.** Never `a A r`: they can start motors by themselves. **USB cable out and motor power off before you move any wire.** The XIAO is fed by USB only. Glasses on, hair tied, sleeves up. **Battery rule: no motor on a battery until both competitions are handed in** (only Diamond: until Diamond is). Motor power is a bench supply, **8.0 V, limit 0.5 A**. No supply: stop after stage 3. A battery cell never goes into the plastic dart.

## 1. The board alone (USB only)
**Add:** nothing. **Type:** `h`, then `z`.
**Right:** `KEDGE v5.2 (v37) ready.` and two lines of keys (a higher number is fine). Then `0 device(s). Expect 0x40 (INA219) and 0x4a or 0x4b (BNO085).` and `stop`. Every few seconds `I2C bus stuck: recovered (9 clocks, Wire restart)`: **right here**, it looks for its two chips.

| Wrong | It means |
|---|---|
| nothing at all | wrong port, or the program is not on it |
| a lower version number | an old program: flash again |

**Stop here if** it says nothing, or the board is too hot to touch after one minute.

## 2. Compass chip (BNO085)
**Add:** VIN to 3V3, GND to GND, SDA to **D4**, SCL to **D5**. USB in. **Type:** `z`, then `b`.
**Right:** `I2C device at 0x4a` (or `0x4b`), `1 device(s). …`. Then `roll 0.0  pitch 0.0  |a| 1.00 g`: flat on the table both near 0; on its side roll near 90.

| Wrong | It means |
|---|---|
| `0 device(s). …` and `BNO085 not found or silent` | 3V3, GND, or SDA and SCL swapped. It is only looked for when USB goes in |
| `BNO085 silent for 1 s` | it was there, then a wire came loose (`BNO085 data back` when it returns) |

**Stop here if** `b` does not change when you tilt the chip.

## 3. Current sensor (INA219)
**Add:** VCC to 3V3, GND to GND, SDA to D4, SCL to D5. Supply **+** to **VIN+**, supply **−** to GND. Nothing on VIN− yet. USB in, supply on. **Type:** `z`, then `i`.
**Right:** `I2C device at 0x40`, the chip of stage 2, `2 device(s). …`. Then `rail 8.00 V  0 mA  peak 0 mA since the last i` (7.9 to 8.1 is fine). It may also say `battery ok (8.00 V at rest)`: it means your supply.

| Wrong | It means |
|---|---|
| `rail -1.00 V … (no current sensor)` and `1 device(s). …` | the sensor is not found: its VCC, GND, SDA, SCL |
| `rail 0.00 V`, or `no battery (under 3 V: motor power off or plug out?)` | sensor found, no 8 V on VIN+: supply off, or its wires |

**Stop here if** the rail is over 8.5 V. (`battery critical …` = your supply is set too low.)

## 4. Motor driver (DRV8833), no motor
**Add:** VIN− of the sensor to driver **VIN** (VM), GND to GND, **SLP** to 3V3, **AIN1** to **D8**, **AIN2** to **D9**. Meter first, all off: SLP to VIN is 10 kΩ or more, or OL. **Type:** `3`.
**Right:** within a second `drills draws no current: wire open or shorted`. There is no motor, so this is the good answer. It does **not** show that D8, D9 or SLP are right.

| Wrong | It means |
|---|---|
| `LOW RAIL: motor power under 5.6 V (flat or off), all stopped` | the supply is off. Switch on, type `s`, then `3` |
| nothing | something takes current with no motor: a solder bridge or a wrong wire |

**Stop here if** you get nothing, or anything warms or smells.

## 5. One drill motor, in a hand clamp
**Add:** the motor in a clamp on the table, **nothing on its shaft**, its two wires on **AOUT1** and **AOUT2**. Hands away. **Type:** `3`, after one second `3` again (it runs about 2.5 s and stops by itself). Then `i`. `#` turns it the other way.
**Right:** the shaft turns; `3` prints nothing; `i` shows a peak of about `35 mA` (30 to 40). Write it down.

| Wrong | It means |
|---|---|
| `drills draws no current: …`, shaft still | a motor wire, AOUT, SLP, D8 or D9 |
| `drills draws no current: …`, but it turned | VIN+ and VIN− are swapped (or the motor takes under 28 mA: write it down) |

**Know this:** one motor **held still is not stopped by the current**; only the time stops it. Never hold the shaft. `TRIP: over current, all stopped` = a short.
**Stop here, supply off, if** TRIP, a smell, or it runs on after 3 seconds.

## 6. Both drill motors, turning against each other
**Add:** the second motor in its own clamp, on the **same** AOUT1 and AOUT2, its two wires **the other way round**. **Type:** `3`, then `3` after one second, then `i`.
**Right:** one turns left, one right; `3` prints nothing; peak about `70 mA` (60 to 70).

| Wrong | It means |
|---|---|
| both turn the same way (the program says nothing) | swap the two wires of one motor |
| `stalled: drills at 700 mA, stopped`, or `LOW RAIL: …` | both are blocked (the supply's 0.5 A may give way first). Free them, type `s`, wait 3 s. Sooner: `refused: stalled: release the key first` |

**`3` says nothing about one dead motor.** So when both turn right, type `C` once: `drill check: good value stored, 70 mA`. Before any later drilling, drills in air, type `c`: `…looks right`, or `WARNING drills 35 mA, good 70: one motor dead?`, or `… one blocked?`. It only warns, and its limits come from a model: still look at both.
**Stop here if** one does not turn, or either gets warm in one run.

*The program's answers on this page were asked of the program itself on a computer with pretended parts (`firmware/dart/sim/bench_first_hour.py`); the mA are our earlier figures, not measured on your motors. Not shown that way: silence, an old version, turning direction, and what a wrong wire on the driver looks like beyond "no current".*
