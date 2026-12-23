# 3. Parts

Nothing has to be bought. Everything below is in the box already; section 14 group C lists the few things to look for or count.

## Base and rover

| Part | How many | What it looks like, what it is for |
|---|---|---|
| Car wiper motor, 12 V | 1 | silver round gearbox with a black can on its side. It is opened: only the white wheel inside is used, a printed cover replaces the steel one |
| Pull springs (Century C-243) | 1 to 3 | 165 mm long, 16 mm thick, a loop at each end. They throw the dart. The base works with one, two or three |
| One-way bearings CSK20PP | 2 | heavy steel rings, 47 mm outside, 20 mm hole. They turn freely one way and grip the other way |
| Rope: Dyneema braid, 1 mm | 9 m, and 1 m for the loops through the springs | thin and very strong (150 lb). Not more than 9 m on the drum: a loose loop would climb over its rim |
| M3 x 8 screws | 57 | the only screw in the base (3 more if the old screws of the motor's cover are gone) |
| Brass inserts M3 x 4 x 5 | 20, or 27 | small brass rings with a thread inside, melted into the plastic. 20 when you pull 7 of them out of the PLA test parts and use them again |
| Computer board ESP32-S3 DevKitC-1 | 1 | the base's small computer, on the USB cable to the Jetson |
| Motor driver BTS7960 | 1 | the board with the big black heat sink: drives the wiper motor both ways |
| Resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF capacitor | 1 set | on a piece of hole board, 55 x 31 mm (`firmware/base/WIRING.md`) |
| 3S battery 5200 mAh, charger iMax B6 | 1 | runs the whole rover |
| Lead with a yellow XT60 plug and a 20 A fuse | 1 | motor driver. Pulling this plug is the emergency stop |
| Lead with a yellow XT60 plug and a 10 A fuse, round plug 5.5 x 2.5 mm | 1 | Jetson |
| Jetson Orin Nano Super | 1 | the rover's computer |
| Camera Razer Kiyo X | 1 | looks forward from the rover |
| Video receiver RC832, USB video stick, yellow video cable | 1 each | picture from the dart |
| Wires 14, 18, 22 and 26 AWG, heat shrink, jumper wires | | |

Not used any more, keep them: the small motor of the old drum with its driver board, the load cell with its amplifier, the angle sensor with its
magnet, the 8 mm steel rod, the small ball bearings of the old launcher.

## Dart (KEDGE)

The full list with quantities is in the dart's run sheet, section 2. In short: XIAO ESP32S3, two DRV8833, INA219, BNO085, one MP1584 set to 5.04 V, OTOTEC
2S battery board, two 18350 cells, two right-angle motors, two drill motors, Caddx Ant camera, Zeus video transmitter with its antenna, sockets, one
Schottky diode, one capacitor, 5 screws M3 x 8 and 7 inserts (6 more for its fit test).

## Tools

Soldering iron (with a tip for the inserts if there is one), solder, flux, multimeter, wire strippers, side cutters, pliers, heat gun, caliper, the key or
screwdriver for the M3 screws, tweezers, kitchen scale, luggage scale, tape measure, a thick glove, vaseline, cable ties. Safety glasses for everybody in the
room. For the holes in the rover: a drill with a 2.5 mm bit for a plastic plate (the screws cut their own thread) or a 3.4 mm bit for thin metal (nut below). The base's deck is its own drill guide. How to fix it and where: `docs/rover/MOUNTING_SHEET.pdf`.

## Every printed part and every screw of the base

The test stages print some more pieces that are not in the finished machine (the measuring card, the fit test, the test arm, the dummy dart, the crank, and the PLA
sets that are tried before the PPA-CF ones). They are in section 4.

@include base/out/d51/BOM.md
