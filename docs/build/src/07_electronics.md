# 7. Electronics and wiring (base and rover)

Battery unplugged for every step in this section. New to soldering? `docs/build/ELECTRONICS_BUILD.pdf` has the same wiring joint by joint, with
the solder skills, a picture and a meter check after every group of wires (its section 5 is the base, section 6 the rover).

1. **Base electronics, on the table** (7.2, `firmware/base/WIRING.md`): wire the ESP32, the BTS7960 and the small board with the
   resistors, run the meter checks, first power with the ESP32 on the Mac's USB. Then `firmware/base/BENCH_TEST.md` part 1. The boards go
   into the printed box, and the three contacts get their wires, in base stage 5.
2. **The whole rover** (7.1, the system page): the XT60 Y harness, the fuses, the Jetson and video, and the first
   power-on of everything together (its part 4). Do this when the Jetson joins (order of work step 8), and again after any rewiring.

One page to print for the bench: `docs/build/Wiring_Cheat_Sheet_Base.pdf`. Where 7.1 and 7.2 differ, the ESP32 pins always come from 7.2.

## 7.1 The whole system

@include docs/build/SYSTEM_ELECTRICAL.md

The rover's side in three parts. The whole system on one sheet, to zoom in on a screen: `docs/build/system_electrical.svg`.

@image docs/build/electronics/rover_a.png Part A: power

@image docs/build/electronics/rover_b.png Part B: cables

@image docs/build/electronics/rover_c.png Part C: radio and WiFi

## 7.2 Base ESP32 wiring (pin by pin)

@include firmware/base/WIRING.md
