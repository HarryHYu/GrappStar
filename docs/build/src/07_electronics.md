# 7. Electronics and wiring (base and rover)

Battery unplugged for every step in this section. Two documents, used in this order:

1. **Base electronics bay, on the bench** (7.2, `firmware/base/WIRING.md`): wire the ESP32, the BTS7960, the
   battery divider and the three contacts, run the meter checks, first power with the ESP32 on the Mac's USB. Then
   `firmware/base/BENCH_TEST.md`. D51 has no drum motor, no DRV8833, no buck and no AS5600.
2. **The whole rover** (7.1, the system page): the XT60 Y harness, the fuses, the Jetson and video, and the first
   power-on of everything together (its part 4). Do this once the base is assembled and on the rover (order of
   work step 9), and again after any rewiring.

One-page printable pin sheets for the bench: `docs/build/Wiring_Cheat_Sheet_Base.pdf` (base ESP32-S3) and
`docs/build/Wiring_Cheat_Sheet_Dart.pdf` (dart XIAO).

Where the two differ, the system page adds the rover parts (Y harness, tap fuses, Jetson, RC832); the ESP32 pins
always come from WIRING.md.

## 7.1 The whole system

@include docs/build/SYSTEM_ELECTRICAL.md

![Whole system electrical diagram (bold = battery power, dashed = signal, dotted = radio)](docs/build/system_electrical.png)

## 7.2 Base ESP32 wiring (pin by pin)

@include firmware/base/WIRING.md
