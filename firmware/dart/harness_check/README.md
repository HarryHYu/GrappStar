# The wire check, before the first battery

A small program of its own for the dart's XIAO. Power only from the Mac's USB cable, **ON plug out, no bench battery.** It tests what it can reach of the 48 wires and says in plain words where to look. Print [HARNESS_CHECK.pdf](HARNESS_CHECK.pdf).

**Never on a real dart yet.** Compiled for the XIAO ESP32S3 without warnings (9 % of its memory). Tried on a pretended dart: a network of resistors, capacitors and diodes made from the round 11 wire list, with 49 kinds of planted faults on 6 different darts each.

| Can see | Wires |
|---|---|
| missing, touching another one, touching ground or 3V3, on the motor supply | 33 to 38 (motor orders) |
| missing, swapped, touching | 25, 27, 29, 31 (current sensor), 26, 28, 30, 32 (tilt sensor; sometimes only "one of these four") |
| missing ground | 13, 14, 17 |
| 3V3 on the motor supply, battery on, diode wrong way round (often) | 10, 23, 24, 15, 16 |

**Can not see:** two motor orders exchanged, an order on a motor pad (OUT), all wires of battery, video, motors and capacitor, the converter's volts, a joint that holds today and breaks tomorrow. The page has the meter test for each.

## Why it can harm nothing

- No pin is ever driven HIGH. Lines are moved only by the pin's own weak pull, about 45 kilohm: 0.07 mA, also into a dead short ([ESP32-S3 data sheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf), table of DC characteristics). An unpowered [INA219](https://www.ti.com/lit/ds/symlink/ina219.pdf) stands 5 mA into a pin.
- The driver's inputs have 150 kilohm to ground inside ([DRV8833](https://www.ti.com/lit/ds/symlink/drv8833.pdf)). That is how a good wire differs from a missing one.
- The motor orders are touched only after the current sensor has answered and read under 3.0 V on the motor supply. Normal is a trickle of about 2 to 2.6 V (calculated): 3.3 V through 47 kilohm on each driver board ([Pololu's drawing](https://www.pololu.com/product/2130)), 0.14 mA at most. The driver needs 1.7 mA and is locked under 2.6 V: no motor turns.
- An order is up for a few thousandths of a second. With three wrong wires at once a motor could get a push of up to 8.4 ms in our tests, too short to turn a gear.
- **What it cannot prevent:** a fault that is already there when USB goes in, like the 5 V pad touching a pin. So the page starts with four meter tests.

`make_wires.py` makes `wires.h` from the newest wire list. `test/run_tests.sh` runs the tests, `run_tests.sh break` also breaks 14 rules on purpose.

**Not sure until a real board says so:** that the weak pulls stay on while a pin measures (the program checks this on the empty pad D10 and refuses to judge if not), and the real volts of the trickle.
