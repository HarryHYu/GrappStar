# 3. Parts

Everything below is already in hand except one 608 bearing. Section 14 group C lists the items to confirm by looking
in the box.

## The only purchase: one 608 bearing

- Search: "608ZZ bearing 8x22x7" (or "608-2RS", sealed). Skateboard bearings are 608s and fine. Buy a few: the
  coupons borrow one for testing.
- Specs: 8 mm bore, 22 mm outside, 7 mm wide.
- Use: the D51 base uses one, on the reel stub in the reel frame plate.

Not a purchase: a second pair of launch springs. The drive train is not rated for four springs (decision D38).

## Base station and rover

| Part | Qty | Note |
|---|---|---|
| 12 V wiper motor, self-locking worm | 1 | Rebuilt to 2 wires, park linkage removed. Measure it first (section 14 A) |
| BTS7960 motor driver module | 1 | Drives the wiper both ways |
| ESP32-S3 DevKitC-1 | 1 | Base brain, USB to the Jetson |
| CSK20PP one-way bearings (20 x 47 x 14) | 2 | #1 in the drive gear (cock and fire), #2 the big gear backstop |
| 693ZZ bearings (3 x 8 x 4) | 2 | Lip roller on the carriage, the reel idler (the dart uses 5 F693ZZ; count what is left, section 14 C20) |
| 608 bearing | 1 | The purchase: the reel stub |
| Century 16 x 165.1 x 1.4 mm extension springs | 2 | Launch springs (Bunnings 0487961). Measure them (section 14 B) |
| 8 mm steel rod | about 230 mm | 2 spring anchor pins, 2 yoke pegs (20 long), the reel stub (61 long) and the cluster shaft (33 long), each shaft with two 0.5 mm flats filed |
| Dyneema braid 150 lb, 1 mm | 20 m | Tether |
| 3S LiPo 5200 mAh (Zeee), iMax B6 charger | 1 | Rover battery |
| XT60 lead #1 (10 A fuse), lead #2 (20 A fuse), spare XT60s, fuse holder | | Lead #2 feeds the wiper; build the Y harness from spares |
| Barrel plug lead 5.5 x 2.5 mm | 1 | Jetson from the LiPo |
| Jetson Orin Nano Super | 1 | |
| Lockmaner RC832 receiver, DIGITNOW USB capture, RCA lead | 1 each | Dart video in |
| Razer Kiyo X | 1 | Rover camera |
| Resistors 10 k x 2, 1 k, 680 R, 100 k, 22 k | | Pull-downs and dividers (firmware/base/WIRING.md) |
| Perfboard about 55 x 31 mm | 1, optional | Two bay bosses take one (2 x M3 x 10) for the dividers and the 3V3 / GND buses |
| M3 screws, M3 nuts, M3 brass heat-set inserts | | Frame joints and printed contacts (counts: the hardware table in the base BOM below) |
| Dupont jumpers, 14 / 18 / 22 / 26 AWG wire, heat shrink | | |

No longer used by the D51 base (keep them for later): the N20 drum motor, DRV8833 #3, MP1584 #2, the AS5600 and
its magnet (the SW_INDEX cam is the encoder), the load cell and HX711.

## Dart (KEDGE)

The full dart list with quantities is in the dart run sheet, section 2. In short: XIAO ESP32S3, 2 x DRV8833, INA219,
BNO085, MP1584 #1 (5.04 V), OTOTEC 2S BMS, 2 x 18350 cells, worm N20s, drill gearmotors, 5 x F693ZZ, Caddx Ant, Zeus
VTX and antenna, JST-XH sockets, Schottky diode, capacitor, M3 hardware, nose ballast.

## Tools

Drill with 3 mm and 3.4 mm bits and a deburring tool (rover deck holes), an M3 heat-set insert tip for the
soldering iron, a 13 mm socket with a 1/4 inch driver (coupler M8 nut), a fine file (the flats on the 8 mm rods).
Soldering iron and solder, flux, multimeter, wire strippers, flush cutters, heat shrink and heat gun, caliper, hex
keys, tweezers, kitchen scale, luggage scale, tape measure, safety glasses, thin CA glue, threadlocker, zip ties.

## Base bill of materials (from the model)

@include base/out/d51/BOM.md
