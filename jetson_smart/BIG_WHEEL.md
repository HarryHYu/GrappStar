# A study: one printed wheel, 15 cm high and 5 cm wide

**Do not print this yet.** By the corrected sum (`WHICH_WHEEL.md`) ribs and 5 cm of width already do most of it, at 9.5 cm height. So first `WHEEL_CHECK.md`, then a ribbed ring for the wheels you have ([RIBS.md](../docs/next_version/wheels_first/RIBS.md)). This big one is only for steeper sand, and one number is missing. So there is no print file here. 24 December 2026. Drawn and sliced on the computer, nothing printed.

**The one number to measure: how thick is the rover's axle, in millimetres, where the wheel sits?** We know nothing about it, not even if it is round. If it has a flat side, draw it.

| One wheel | |
|---|---|
| Size | 150 mm over the ribs, 50 mm wide, 24 ribs, 5 mm high, one closed side |
| Plastic | **122 g** PLA (slicer) |
| Printing | **about 4.1 hours,** 0.28 mm layers (slicer, times 0.73 as measured against the cart's wheels in Bambu Studio) |
| **Four wheels** | **about 490 g and 16 to 17 hours** |
| Supports | none, it lies on its closed side |
| Strength, 5 kg rover, bumps of 3 times its weight | ribs and rim 2 to 3 MPa, PLA holds 25 or more (rough sum) |

**What it costs the rover**

- **Weight:** half a kilogram more, minus the old wheels. A 3 kg rover becomes 3.5 kg. By our rule that changes nothing in sand (still under 1 of 100 crossings with help). In a loose garden bed about 6 in place of 4.
- **Turning force:** each motor must give up to **0.33 N m** (3 kg rover) or **0.54 N m** (5 kg). That is 1.6 times as much as with 9.5 cm wheels. **If the motor can't, it stands still and gets hot.** Nobody knows the rover's motors yet.
- **Speed:** with the same motor 1.6 times as fast as on 9.5 cm wheels. On sand that is a disadvantage: drive slower.
- **Room:** 15 cm of height and 5 cm of width at each wheel, also when it steers. The rover stands higher and tips more easily.

**What is still open after the axle:** how the wheel is held on it (screw, flat side, pin), and that is what breaks first in printed wheels. Then motor and room.

Again: `tools/big_wheel.py`, results in `results/big_wheel.json`.
