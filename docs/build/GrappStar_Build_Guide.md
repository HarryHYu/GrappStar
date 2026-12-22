# GrappStar build guide

One guide from parts to first mission: print, wire, flash, calibrate, test. Every hands-on step is in order. Every
wiring step starts with the battery unplugged.


Built 2026-12-23 04:26 Sydney time from commit `483eba5`.


How to use it: read section 1 and 2 first, then work through the "Order of work" list in section 1. Where a section
says "From `some/file.md`", that text comes straight from the repo, so it is always the latest version. Re-build the
guide after any change, from the repo folder: `kedge/.venv/bin/python docs/build/make_guide.py`.



*From `docs/build/START_HERE.md`:*

## Start here

State of 22 December 2026. The dart is finished and ready for its test prints. The base is split into six small stages (0 to 5), each with its own
files and its own sheet with pictures. Nothing has to be bought.

### 1. Print these now, in this order

Everything at 0.2 mm layers and 100 % infill. While one prints, do something from section 2.

| | File | Material | Time | What it is for |
|---|---|---|---|---|
| 1 | `plate_0_PLA_fit_coupon.3mf` (dart) | PLA, tree supports, build plate only | 3 h 30 | the dart's fit test: which gaps your printer needs, and whether the motors fit |
| 2 | `measuring_card.3mf` (base, stage 0) | PLA, light colour | 1 h | you lay the open wiper motor in it and take photos, that measures it |
| 3 | `plate_E_PLA_augers.3mf` (dart) | PLA, tree supports, 5 mm brim | 1 h 20 | the two drills, for the garden test: does the tip bite? |
| 4 | `1a_fit_test_PLA.3mf` (base, stage 1) | PLA | 3 h 50 | the base's fit test |
| 5 | `plate_0b_TPU_fit_coupon_rings.3mf` (dart) | TPU | 20 min | the soft half of the dart's fit test |
| 6 | `2a_shaft_and_arm.3mf`, `2b_motor_plate.3mf` (base, stage 2) | PLA | 4 h, 5 h | the motor test; these two do not depend on the photos |

Then the dart itself in PLA: `plate_T` (6 h 40), `plate_U` (2 h 30), and `plate_D` in TPU (40 min). **If "two notches" was fine in every row of the dart's
fit test, print them straight away.** If not, send your answers first: the files are then made again to fit your printer.

### 2. Do these, in this order

1. **Dart fit test**, sheet `KEDGE_v37_fit_test_sheet.pdf`. Start with letter L: does the right-angle motor drop into the blue tower? Fill in the table on its last page.
2. **Wiper motor photos**, sheet `0_measuring_card.pdf`. Two parts of the motor drive (2c, 2d) wait for them.
3. **Springs**, safety glasses on: count them. Measure one from hook to hook, then hang 1, 2 and 3 kg of water bottles on it and measure each time.
4. **Garden test**: one drill motor with its printed drill in your hand, as in `kedge/DART_PULLTEST.md` test 1a (the nut and the insert that hold the drill
   on: run sheet step 4.19, with tools 1 to 3 from the fit test plate).
5. **Base fit test**, sheet `1_fit_test.pdf`.
6. **Count your M3 x 8 screws.** The base needs 40, the dart 5. Inserts are fine: 16 for the base, 7 for the dart, 6 for its fit test; you have 40.
7. If there is time, flash both small boards on the USB cable, no battery: `firmware/dart/README.md` and `firmware/base/README.md`, parts A to C.
   The dart's board got very hot on USB last time: if it gets too hot to touch within a minute with nothing connected, unplug it and use the spare.

**Send back:** the two filled-in tables, the motor photos, the spring lengths, a video of the garden test, the number of screws.

### 3. Not yet

- No PPA-CF for the big parts before the fit tests are worked in. (`1b_fit_test_PPACF` is the first thing to print in it.)
- 2c, 2d and 2e wait for the photos. Stages 3, 4 and 5 come after stage 2.
- No launch springs on anything before stage 4 says so. Nothing is ever fired without the line tied on.
- Battery unplugged before you touch, add or move a wire. On the dart: the plug in the tail out, and never in together with the USB cable.

### 4. What changed that you should know

- **The dart you printed in PLA could not have held its two right-angle motors.** They were drawn turned by a quarter turn, with the shaft 2 mm off. I found
  it by measuring your photos again. The new frame is built round their true shape, and letter L of the fit test proves it before the long print.
- The drills are held on by a bent paperclip, the rope runs round a printed post in the frame, the nose clicks on, there is no glue. Five screws in the whole dart.
- The drills cannot be pushed into the ground by the dart itself, it is too light. A gentle pull on the rope (200 to 300 g) makes the tips dig in, so the
  base winds in slowly while the dart drills.
- The base uses only the white wheel of your wiper motor: a printed cover replaces the steel one, a disc sits on the wheel. One motor does it all: one way
  it draws and fires the springs, the other way it winds the rope.

### 5. The guesses that matter most

I guessed these because nobody has measured them. If one is wrong, only the parts named here are made again.

| Guess | What I used | If it is wrong | How you find out |
|---|---|---|---|
| Shape of the right-angle motors | read from your photos | the dart's frame and holder | fit test, letter L |
| Size of the wiper motor's gearbox and white wheel | 71.4 mm across, wheel 7 mm deep | parts 2c, 2d, 2e | the photos |
| Strength of the wiper motor | 6 N m | below 3.5: two springs instead of three | stage 2 |
| Number and strength of the springs | 2 or 3, 12.5 N per 10 cm | distance only: about 2, 4.4 or 6 m with 1, 2 or 3 springs | section 2, step 3 |
| The drill tip bites in your soil at 150 g | worked out by hand | only the two drills | garden test |
| Size of the dart's small battery board | 40.8 x 8 x 2.1 mm, from the shop's page | its pocket in the frame | hold a ruler to it |
| Where the thread stops on the drill motors | within 2.5 mm of the box | the nut's place | run sheet step 4.19 |
| Plus and minus on the small 5 V board | drawn the usual way | nothing to print: follow the labels on the board | read them |
| Free place on the rover | 24 x 28 cm, flat | the base's bottom plate | tape measure |

All the base's guesses: `base/spec/ASSUMPTIONS.md`. All the dart's: the end of `kedge/V37_PROGRESS.md`.

### 6. Where everything is

| What | Where |
|---|---|
| Dart: print files, fit test sheet, run sheet (build it step by step) | `kedge/pack_v37` |
| Base: print files and sheets, one folder for each stage | `base/stages` |
| Wiring, with every wire's length and a picture of the pads | `docs/build/ELECTRONICS_BUILD.pdf` |
| Dart in 3D: turn it, take it apart, cut it open | https://claude.ai/artifact/Sqt8tF67veTYfxQjUFTZ5f |
| Garden and pull tests of the dart | `kedge/DART_PULLTEST.md` |
| First power, bench tests | `firmware/dart/BENCH_TEST.md`, `firmware/base/BENCH_TEST.md` |


# 1. What the system is

GrappStar is a rover that can pull itself out of trouble. A launcher on the rover fires a small dart (KEDGE) on a
Dyneema tether. The dart lands, screws itself into the soil, and the rover winches against it. Then the dart lets go
and is reeled home.

Three parts:

- **Rover.** Jetson Orin Nano Super on the rover's 3S LiPo. It runs the mission, the operator web page, and the
  vision (rover camera Razer Kiyo X, and the dart's video through an RC832 receiver and a DIGITNOW USB capture).
- **Base station, D51 MVP** (on the rover; `base/spec/D51.md`). ONE 12 V wiper motor drives everything and nothing
  shifts: the motor's direction picks the job.
  - FORWARD: a one-way bearing (sprag #1) in the drive gear turns the big gear, whose rack draws the spring carriage
    back 241 mm against three launch springs (two beside the rail, the third on the centreline just over the dart,
    decision D51i). The firmware stops at the cock stop (COCKED). Running on, the big gear lets go of the rack (the shot)
    and turns on to its rest.
  - BACKWARD: sprag #1 freewheels and a second one-way bearing (the backstop in the big gear hub) holds the big gear,
    so a cocked carriage stays cocked. The winch drum winds the line in.
  - The WINCH DRUM (decision D52) hangs behind the rail's rear end, its shaft parallel to the motor shaft, so three
    plain spur gears drive it (30, 76 and 16 teeth). The line leaves the TOP of the drum straight along the rail,
    through the carriage's pusher hole, to the dart's tail: no pulley, no bend. The drum clutches itself: a collar on
    a coarse screw on the drum shaft is held back by a light finger, so running BACKWARD screws it into the drum's
    teeth (the drum winds) and running FORWARD screws it out (the drum is free). The launch sleeve has 36 degrees of
    play on its shaft, so every forward run frees the drum before the launcher moves. At the shot the line is tight
    and the free drum spins up with the dart; a light drag pad on its rim stops it after the landing.
  - The rail is fixed at 34 degrees by the end block (one plate that also carries the launch sleeve's outer end).
    Range about 6.8 m (physics, below).
  - Stopped: the self-locking worm of the wiper holds the cock and the tow. There is no de-cock: a cocked launcher
    is emptied only by firing it with the tether tied on.
  - Protection: current trips in the firmware and a printed torque limiter (about 7 N m) in the wiper coupler.
  - Brain: an ESP32-S3 DevKitC on USB from the Jetson, a BTS7960 for the wiper, and three printed contact switches
    (an M3 screw head touching an M3 nut): SW_HOME (carriage home), SW_SEATED (dart in the carriage) and SW_INDEX (a
    6-bump cam on the coupler: the wiper angle).
- **Dart (KEDGE v37).** 42 mm x 160 mm, about 255 g, its own XIAO ESP32S3, 2S 18350 pack, WiFi access point. After
  landing a leg swings over the nose and rolls it upright, then two drill pods swing down, tips raked back toward the
  rover, and screw in. The line is tied to the frame at the tail. A nose camera sends analog video at 5.8 GHz.

How they talk: the Jetson talks to the base over USB serial (JSON lines, `firmware/base/PROTOCOL.md`) and to the dart
over WiFi (HTTP at 192.168.4.1, `firmware/dart/API.md`). Video is analog 5.8 GHz into the USB capture.

A mission (D51, D52 winch): `cock` (the carriage is drawn back in 24 steps of about 17 degrees, each followed by a
short take-up that winds in the slack that step made, so the line is never more than 10 mm loose; READY at the cock
stop); `arm` and `fire` on your confirmation (the fire draws to full draw, takes up the last slack, then lets go, and
the big gear resets); the dart flies, lands and
anchors; `tow` winds the line to the tension limit (40 N default, 50 N cap) and the worm holds it; the dart lets go;
`retrieve` reels it in and pulls it tail first up the rail into the carriage until SW_SEATED; `cock` again.

Range today (D51 with the D52 winch drum, from `base/out/d51/physics/d51_physics.json`, rail fixed at 34 degrees, measured from the ground point under the rail pivot): about 6.0 m with the 0.5 N drag pad on the winch drum (0.36 N of line drag), leaving the rail at about 8.2 m/s; about 5.2 m with a 1 N pad. These numbers change after the spring, wiper and drum drag measurements; rebuild the guide.

The drag pad's force (section 14) refits it; the full note is in section 12.

## Order of work

0. Get the repo onto the Mac (Terminal; if macOS asks to install the command line developer tools for `git`,
   say Install and run the command again): `cd ~ && GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/HarryHYu/GrappStar.git`
   (skips the 145 MB photo PDF). `git pull` updates it later.
1. Measure the wiper motor shaft, mount and housing (section 14, group A), the springs (group B), and the parts in
   group H. Put the numbers in `base/spec/params.py` and re-run the D51 base pipeline and the physics (section 14,
   "After you measure"). The base parts that touch the motor depend on them.
2. Confirm the parts box (section 14, group C). Nothing to buy: the winch drum (D52) is printed, with no bearings.
3. Print the base fit coupon and the parts of the risk coupon plates that D51 still uses, and test them (section 4,
   test stage 0). The dart plates (section 4) do not wait for the base coupons or the measurements.
4. Flash the dart and build it (sections 6 and 8, and the dart run sheet: print it separately).
5. Set up the Jetson on its own wall supply (section 9, steps 0 to 3 only; its step 4 comes at the end of step 7).
6. Flash the base ESP32 from the Mac (section 8.1). Battery out is enough: any wiring already on the board can stay.
7. Wire the base electronics on the bench, wiper motor clamped in a vice (section 7.2, firmware/base/WIRING.md), then
   bench test them (section 11.1) and do the bench calibration (section 10). At the end: battery out, Jetson still on
   its wall supply, plug the ESP32 into the Jetson and do Jetson section 9 step 4 (it creates `/dev/grappstar-base`,
   which every later `base` command uses).
8. Print the base (section 4, after the coupons pass and the measurements are in) and assemble it (section 5, the
   D51 build sheet attached at the end of this guide).
9. Put the base on the rover and wire the rover (section 7.1), then do the first power-on of everything together
   (7.1, its part 4). Then finish the Jetson setup (section 9, steps 5 to 7: cameras, dart WiFi, rover camera calibration).
10. Calibrate on the rover (section 10). Commands go to the base from the Jetson from now on.
11. Run the staged tests from stage 4 on (section 12; stages 0 to 3 were done in steps 3, 7 and 9).

# 2. Safety

Read this before any hands-on step.

## Electrical

- **Battery unplugged before you touch, add or move any wire.** On the dart that means the power loop plug out. The
  first XIAO died from wiring with the battery live.
- Order for every power-up: USB cables in first, battery last. Power-down: battery out first. The base ESP32 may stay on
  the Mac's USB while the battery goes in (firmware/base/WIRING.md Part C does this), but never plug the USB in
  while the battery is in. The dart: never USB and the power loop plug in at the same time.
- Check for shorts with the meter on beep before the first power-on of anything you wired: red to black must not beep.
- The 3S LiPo can deliver over 100 A into a short. Keep the 20 A and 10 A fuses in their leads. Never bypass them.
- LiPo care: charge on the iMax B6 in balance mode at 1C (5.2 A) or less, on a non-flammable surface (tile,
  concrete, a LiPo bag), never unattended and never overnight. Recharge when the pack reads 3.6 V per cell at rest
  (10.8 V); never run it below 3.3 V per cell under load (9.9 V).
- LiPo storage: if it will sit for more than a few days, use the B6 "storage" mode (3.8 V per cell), keep it in a
  LiPo bag or metal box, away from heat (never in a hot car). A puffed, dented or hot pack: stop, put it outside on
  concrete, then to battery recycling. Never puncture or short one.
- 18350 cells: never let both cells touch metal at the same time. Charge out of the dart in the XTAR MC2, or through
  the tail balance socket with the loop plug out: on the B6 choose Li-ion (LiIo) 2S balance, 1.0 A or less (not the
  LiPo 3S program). Check each cell's direction against the marks in the cell bay and meter the pack (7.2 to 8.4 V)
  before the loop plug goes in. Look the cells over after a hard landing; a dented cell is scrapped.
- Setting a buck on the live LiPo (dart step 3, base WIRING Part A): use clip leads or insulate every free lead end
  first, so nothing loose can touch.
- The dart's DRV8833 motor supply (VM) never goes to the rover LiPo. The D51 base has no DRV8833 and no buck.
- The dart VTX must have its antenna on before it is powered.

## Mechanical

- The wiper motor is strong (about 15 N m) and self-locking. Hands out of the gears, the winch and the rail
  while the battery is plugged in. The main shaft, the hand crank end and the winch gears turn whenever the motor turns and have no
  guard: keep fingers and loose clothing away, and take the hand crank off before the battery goes in.
- **Stopping (the same everywhere):** 1. send `estop` or `stop` (both stop the motor).
  2. If anything still moves, pull lead #2's XT60: the wiper loses power, the Jetson stays up. Keep that plug within
  arm's reach whenever the base is powered; it is the physical kill switch. 3. Only then the main battery plug.
- **Cutting power freezes stored energy, it does not release it.** The wiper worm self-locks and the big gear has a
  backstop, so a drawn spring and a line under tension stay loaded with the power off. The dart has its own battery.
- **A drawn launcher cannot be let down again.** A one-way bearing stops the big gear turning back, so it is emptied only by
  firing it, tether tied on, area clear. Count it as loaded from the moment `cock` is sent, and as able to go off by itself while
  it is being drawn: a wrong setting or a worn part could let go early. So clear the area before `cock`, not before `fire`. If the firmware cannot fire (a fault you cannot clear), unload by hand:
  battery out (the worm and the backstop hold the spring where it is), safety glasses on, stand to the side, and
  unhook ONE spring at a time from its anchor pin with a hook tool (a bent coat-hanger wire or a long screwdriver
  through the hook), never with fingers in the hook. Then the carriage is slack and safe.
- **Before you walk up to the base or the dart** (to measure a range, fetch the dart, or touch anything): `stop`;
  lead #2 out; telemetry shows `phase` `REST` and `H` (SW_HOME) closed in `sw`; the line is slack (no tension); the
  dart reads IDLE on the operator page, or its loop plug is out.
- The launch springs store energy. Cocked carriage = loaded. Never put a hand in front of the rail or the carriage.
  No spring guard in the MVP (decision D51c): nobody within 1 m beside the rail while it is cocked, check all six spring
  hooks every session, cock only as part of a shot. The spring hooks have little margin at full draw (about 40 N
  each against the 38.4 N rating of the Century C-243, decision D30): stand beside the base, not behind or in front
  of the springs.
- **Line under tension:** the motor's gearbox holds the line, also with the power off. During any pull (hand test or tow) stand beside or behind the rover, never in line
  with the dart, glasses on. To slacken it, release the dart or drive the rover toward the dart.
  Calibrate the pull (firmware/base/CALIBRATION.md section 4) before any tow.
- Chock or brake the rover during every shot and every tow. Strap the LiPo down under a cover on the rover.
- **Picking up a landed dart:** send dart STOP, check it reads IDLE (an armed dart can start anchoring when moved),
  then pull its loop plug before you touch it.
- The dart is about 250 g leaving the rail at about 8 m/s: about 8 J, like a hard-thrown cricket ball, with sharp
  augers. From the first spring test on: safety glasses on, nobody in front of the rail or within 2 m to either side,
  and the area in front clear for 30 m.
- Before every shot: look along the rail, call "firing" out loud, keep hands off the rail and carriage.
- Treat the base as LOADED unless telemetry shows `phase` `REST` AND `H` (SW_HOME) closed in `sw`. Unknown
  (`cock_deg` null while not at rest) counts as loaded.
- **Never fire a dart, dummy or real, without the tether tied on.** The tether keeps it nose first; without it the
  dart can tumble or come down tail first.
- Augers and drills are sharp and turn with force. Hold the dart by the hull, never near a pod or the foot.
- Soldering: iron on its stand, fan on for fumes, 3 s at most per joint near PLA. Heat gun on low, no lighter near PLA.

# 3. Parts

Everything below is already in hand: nothing to buy. Section 14 group C lists the items to confirm by looking in
the box. The compact reel (decision D51h) runs its stub in plain printed bushings, so the 608 bearing of the first
D51 reel is not needed any more.

Three launch springs, all the same Century C-243 (decision D51i). The drive train is not rated for four (D38).

## Base station and rover

| Part | Qty | Note |
|---|---|---|
| 12 V wiper motor, self-locking worm | 1 | Rebuilt to 2 wires, park linkage removed. Measure it first (section 14 A) |
| BTS7960 motor driver module | 1 | Drives the wiper both ways |
| ESP32-S3 DevKitC-1 | 1 | Base brain, USB to the Jetson |
| CSK20PP one-way bearings (20 x 47 x 14) | 2 | #1 in the drive gear (cock and fire), #2 the big gear backstop |
| 693ZZ bearings (3 x 8 x 4) | 2 | Lip roller on the carriage, the reel idler (the dart uses 5 F693ZZ; count what is left, section 14 C20) |
| Century 16 x 165.1 x 1.4 mm extension springs | 3 | Launch springs (Bunnings 0487961): two beside the rail, one on the centreline over the dart. Measure them (section 14 B) |
| 8 mm steel rod | about 190 mm | 2 spring anchor pins (45 long), the spring bridge pin (14 long), the reel stub (49 long) and the cluster shaft (33 long), each shaft with two 0.5 mm flats filed (the yoke pegs are printed) |
| Dyneema braid 150 lb, 1 mm | 12 m | Tether (the rover winches about 4 m) |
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


> NOT IN THE REPO YET: `base/out/d51/BOM.md` (written by cad-infra (assembly pipeline)). Re-run `python3 docs/build/make_guide.py` after it lands and this section fills in.


# 4. Printing

Printer: Bambu X2D (bed 256 x 256 x 260 mm). PLA for everything except loaded gears and keyed shafts, which are
PPA-CF (the print list says which). The dart's frame, leg and small load parts are PPA-CF, its covers PETG, its nose
and clamps TPU, its drills PLA.

Print settings (the 3MF files carry geometry only: set material and settings in Bambu Studio for each plate):

| Plate | Material | Layer | Walls | Infill | Top / bottom | Hole compensation |
|---|---|---|---|---|---|---|
| Dart, every plate (0, 0b, T, U, A to E) | by plate | 0.2 mm | 4 | **100 %** | solid | 0; the fit coupon tells which notch fits (run sheet section 1) |
| Base fit coupon, risk plate 1 | PLA | 0.2 mm | 4 | 40% gyroid | 5 / 5 | 0 ("print as exported") |
| Risk plate 2 | PPA-CF | 0.2 mm | 6 | 60% gyroid | 6 / 6 | 0 |
| Base plates, PLA | PLA | 0.2 mm | 4 | 40% gyroid | 5 / 5 | 0, unless the coupons showed a fit off |
| Base plates, PPA-CF | PPA-CF | 0.2 mm | 6 | 60% gyroid | 6 / 6 | 0, unless the coupons showed a fit off |

Supports: dart plates as the run sheet's print table says (tree, build plate only, under the frame and the leg; none on
the coupons). The base plates do need them: the D51 print sheet
(`base/out/d51/pack/PRINT_SHEET.pdf`) lists the parts that need supports; turn supports on in Bambu Studio for
those (type tree, "On build plate only"). The two carriage stop flexures, the gears and every winch part printed in
PPA-CF (the drum shaft with its screw, the collar, the drum, the dog ring, the idler pin, the finger, the bushing)
need 100 % infill and 5 walls, set on those objects; the print sheet marks them. The drum shaft stands on its far
end with an 8 mm brim (the 45 degree screw needs no support). The print sheet has the final word for each part.

Hole compensation is a process setting in Bambu Studio, "X-Y hole compensation" (Process, Quality tab; the name may
move between versions). It is saved with each project, so check it on every plate.

PPA-CF (risk plate 2 and the loaded base parts): hardened steel nozzle only (CF wears a brass nozzle quickly).
Dry the spool first (about 80 C for 8 hours in a filament dryer, or the printer's own drying if it has one; it
absorbs water and prints weak and stringy otherwise). Use the Bambu PPA-CF profile for temperatures. Print with the
room ventilated, and wear a dust mask when sanding or trimming CF parts.

Order: dart fit coupon first (about 3 hours, checks every fit and the motor pocket), then the base fit coupon
(`base/pack/fit_coupon/coupon_plate_1.3mf`, PLA) and the two base risk coupon plates (below, test stage 0), then the dart plates, then the base once the coupons pass and the wiper and spring numbers
are in (section 1, order of work).

## Day-one risk coupons (print before any big part)

Two plates from the base print pack with small test pieces of the riskiest features. They were made for the D50
base; D51 still uses these features: printed contact, bearing seats (693ZZ, CSK20PP; the 608 seat is no longer used), heat-set inserts and nut
traps, key rib, gear meshes, shear pin. Skip the swing splitter, dog clutch and slip clutch tests (D51 has none of
those parts). Do not print the big base parts until the coupons D51 uses pass.

Plates: `base/pack/coupons/risk_plate_1_PLA.3mf` (PLA, 24 pieces) and `risk_plate_2_PPA-CF.3mf` (PPA-CF, 26 pieces). Each
piece is also there on its own (`base/pack/coupons/rcN_*.stl`) for a reprint. A printable copy of the test sheet is
`base/pack/coupons/COUPON_TEST.pdf`. The coupons need a few bought parts (MEASURE_LIST C21): M3 screws and a jam
nut, heat-set inserts, one each of F693ZZ and 693ZZ, a CSK20PP (no 608: skip its seat).
Take the CSK20PP and bearings back out of the coupons after testing: they go into the base.

If a coupon fails: write down which test and what you saw, and do not change the CAD yourself. The sheet names the
design numbers to change; give the result to a Claude Code session in the repo and ask it to change them and re-run
the coupons (in `base/`: `../kedge/.venv/bin/python -m tools.risk_coupon`, after `bash kedge/setup_mac.sh` once from the repo
root).
Then reprint only that piece from its `rcN_*.stl`.


![Risk coupon plate (risk_plate_1_PLA.png)](../../base/pack/coupons/risk_plate_1_PLA.png)

![Risk coupon plate (risk_plate_2_PPA-CF.png)](../../base/pack/coupons/risk_plate_2_PPA-CF.png)



*From `base/pack/coupons/COUPON_TEST.md`:*

### Day-one risk coupons: test sheet

Print these before the big parts. Each coupon is made from the same geometry functions and numbers as the real part, so a pass here is a pass there. Let parts cool 10 minutes before testing. The fit coupon (tolerance tiles A to H, base/pack/fit_coupon/COUPON.md) is printed alongside.

#### Settings

PLA: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40 % gyroid infill unless noted, 5 top and 5 bottom layers, hole and XY compensation 0, no supports. PPA-CF: hardened steel nozzle (never brass), filament dried (80 C, 8 h) and fed from a dry box, 0.2 mm layers, 6 walls, 60 % gyroid infill, 6 top and 6 bottom layers, hole and XY compensation 0, no supports. The 3MF files carry geometry only: set the material and these settings in Bambu Studio.

#### If a coupon fails

To change a number: on the Mac, after bash kedge/setup_mac.sh (from the repo root), cd base and run ../kedge/.venv/bin/python -m tools.risk_coupon (it rewrites base/pack/coupons and base/pack/fit_coupon). Easier: give the failing result to a Claude session and let it change the numbers. Change one number at a time and reprint only that coupon.

#### Plates

| plate | material | objects |
|---|---|---|
| risk_plate_1_PLA.3mf | PLA | 24 |
| risk_plate_2_PPA-CF.3mf | PPA-CF | 26 |

#### Tests

##### 1. Swing-arm direction splitter

- Parts: rc1_plate, rc1_sleeve, rc1_sun, rc1_arm, rc1_drag_pad, rc1_drag_shim, rc1_idler_clip, rc1_idler, rc1_output, rc1_crank, rc1_stop, rc1_stop_e
- Bought: 4 x M3x16 (two stop fingers); everything else printed
- Do: Push the drag pad root block and the shim into the arm hub pocket (finger in its recess). On the plate: sleeve on the centre pin, sun on its rib, arm on the sleeve above the sun with its pin down through the idler, printed C clip into the pin groove, output on its pin, crank on top, the two stop fingers on their columns (2 x M3x16 each). Turn the crank 10 turns each way.
- Pass: Clockwise seen from above: the arm swings the idler into the output at once and comes to rest on the engaged stop finger, the output turns, no skipped teeth. Brake the output lightly with a finger and keep turning: the arm stays on that finger (the idler is held at full depth, never pulled in deeper) and the crank still turns smoothly, no binding. Anticlockwise: the arm swings out to the other finger within about 20 deg of crank, the idler runs free and the output stays still. No jam at engagement. The pad drags the arm reliably both ways and the clip stays on.
- If it fails, change: launch_aim.py: FIT (pin and bore play), DRAG_INT and DRAG_SHIM_ADJ (drag: or print a thicker shim), clips.py for the C clip, A() alpha_d = alpha_e + 20 (swing out), _stop_post_xy (swung-out stop), _stop_post_e_xy (engaged stop: binding with the output braked means it lets the idler in too deep); launch_gears.py center_distance extra / spur backlash (mesh).
- Made from: launch_aim.sun_solid, arm_solid, idler_solid (m1.5 z30/18/30, face 12, FIT 0.35), launch_gears.spur for the output, launch_aim.A: centre distances 36.10 / 36.10, output at (11.7, 68.4), engaged arm 96.2 deg on the engaged stop (launch_aim._stop_post_e_xy), swung out 116.2 deg on the other stop (launch_aim._stop_post_xy), sleeve rib launch.RIB_W 5.8 / RIB_R 12.6; drag_pad_solid, drag_shim_solid (DRAG_INT 0.45, shim up to +0.25), pin_clip_solid

##### 2. Printed contact switch

- Parts: rc2_switch_base, rc2_switch_lever
- Bought: M3x10 SHCS ISO 4762 + M3 jam nut, M3 nut, 2x M3x10 self tapping (pan or SHCS) through the lever root into the pad, at most M3x11.7, 2 wires, multimeter
- Do: Nut into the pillar trap (drop of glue), lever clamped with 2 M3 self tappers, contact screw head down through the lever, set the head 0.9 mm above the nut (0.5 mm per turn), lock the jam nut. Meter on beep between screw and nut. Press the lever tip 100 times.
- Pass: Measure the tip travel with calipers (depth rod from the lever tip down to the base top, note the reading at rest, press until it beeps, read again): beep within 0.8 to 1.4 mm of tip travel (design 1.14), silent when let go, tip stops on the hard stop without cracking, lever back flat, same after 100 presses.
- If it fails, change: cad/lib/switch.py contact_switch args travel, overtravel, t, b; STRAIN_LIMIT, NUT_PRESS (loose nut), SCREW_LENGTHS.
- Made from: cad.lib.switch.contact_switch(lever_len=36) with the library defaults (travel 0.8, overtravel 0.6, beam t 1.6): gap 0.91, pretravel at the tip 1.14, close force 0.83 N, strain 0.0061

##### 3. Dog clutch and compliant fork

- Parts: rc3_base, rc3_reel_face, rc3_collar, rc3_fork, rc3_dog_post, rc3_rail
- Bought: M3 nut (yoke tab), 2 x M3x12 (SW_DOG screws in the post), 1 x M3 (post clamp), multimeter
- Do: Press the rail into the base. REEL face on the journal (dogs up), collar on the hex (dogs down), fork pads in the collar groove and its sleeve on the rail, dog post clamped on the rail below the fork, SW_DOG screws in the post set 0.5 mm short of the tab nut at full engagement. Push the fork 7 mm down with the dogs tip to tip, then turn the REEL face until they drop in. Turn the face hard both ways, then pull the fork back. Meter on beep between the lower screw and the tab nut.
- Pass: Yoke flexes when tip to tip (no jam, roofs slide off), dogs drop in within a quarter turn, under hand torque the dogs pull in, never walk out, a light pull on the fork releases them, the yoke springs back flat; the meter beeps only with the dogs fully in, never tip to tip.
- If it fails, change: _drum_kin.py DEFAULTS dog_backcut, dog_roof, dog_deg, dog_gap, fork_k; drum.py GEOM fork_t, yoke_r, groove, dog_touch, dogpost_s; fits.py SHAFT_IN_BORE (collar on the hex, face on the journal), HOLE_SLIDE (fork on the rail).
- Made from: drum.dog_teeth (dog_n 4, dog_h 5, dog_deg 36, backcut 4, roof 1.2, r 18..26), drum.fork, drum.dog_post (dog_touch 0.5), drum.rail, drum.hexprism, GEOM journal d33, groove (82.0, 88.0), stroke 7, neutral gap 2.5

##### 4. Face slip clutch with the flexure spring

- Parts: rc4_hub_plate, rc4_friction_disc, rc4_pressure_plate, rc4_flexure, rc4_adjuster_plate
- Bought: 3 x M3x20 SHCS, 3 x M3 nut, string, coins in a small bag, kitchen scale
- Do: Stack on the key stub: hub plate (counterbores down), friction disc, pressure plate (pads up), flexure (beam down, tabs on the screws), adjuster plate (traps up); 3 screws from below, nuts on top. Run the nuts down until the flexure just touches (zero), then turn all 3 nuts the same, 1/4 turn (0.125 mm) at a time. Clamp the stub level in a vice, tie a string to a disc lug (r 28.5 mm), lay it over the rim and hang a bag of coins weighed on a kitchen scale. Add or take coins to find the hold and slip weights at each setting.
- Pass: At each setting the lower weight must not pull the disc round and the higher one must (smooth steady slip, no judder); same result 3 times; the flexure never bottoms before 1 turn. Bands: 1/4 turn: 35 g holds, 60 g slips (design 48 g, 0.013 N m); 1/2 turn: 70 g holds, 120 g slips (design 95 g, 0.027 N m); 3/4 turn: 105 g holds, 180 g slips (design 143 g, 0.040 N m); 1 turn: 140 g holds, 240 g slips (design 190 g, 0.053 N m).
- If it fails, change: cad/lib/clutch.py: slip_clutch args flex_t, flex_gap, flex_ro, r_in, r_out, n_grooves; MU_PLA_PLA, E_PLA, SIGMA_FLEX_PLA_SUSTAINED (creep: if the torque falls overnight).
- Made from: cad.lib.clutch.slip_clutch() defaults (reel does not use it: its clutch is the spool face plus the PETG rocker): shaft d20 key 6, friction r 18.5..27, mu 0.3, flexure t 0.8 gap 0.5, 0.106 N m per mm, travel 0.50; on the shared keyed stub of coupon 7

##### 5. Bearing seats

- Parts: rc5_seats_608_693, rc5_csk20_seat
- Bought: 608ZZ, F693ZZ, 693ZZ, CSK20PP
- Do: Press each bearing in square with a flat block or a vice (tile left to right: 608, F693ZZ, 693ZZ); CSK20PP into the round boss with its outer keyway on the printed key.
- Pass: Firm press, seated flat on the lip, stays in when tapped upside down, spins as freely as before; the CSK20PP key slides in without force, it still freewheels one way and locks the other.
- If it fails, change: fits.py BRG_RIB_INTERF, BRG_RIB_BORE (all seats); bearings.py CSK20_KEY_RCLEAR, CSK20_OKEY_W (key), KEY_CLEAR in fits.py. If the 608 is off, print tile A of the fit coupon (base/pack/fit_coupon, COUPON.md).
- Made from: cad.lib.bearings.seat_608(bottom lip, lip_d 14) as reel, seat_f693(), seat_693(), seat_csk20(key_deg 90) as the reel capstan block (wall 4); fits BRG_RIB_INTERF 0.15, BRG_RIB_BORE 0.3, CSK20_KEY_RCLEAR 0.2

##### 6. M3 holes

- Parts: rc6_m3_tile
- Bought: M3x4x5 heat-set insert, M3 nut, 2 x M3x10
- Do: Left to right: heat-set the insert (220 C), press the nut in, push a screw through, self-tap a screw in.
- Pass: Insert flush and does not spin when the screw is tightened; nut presses in and holds; screw drops through the clearance hole; the tap hole cuts a thread and holds a hard pull without splitting.
- If it fails, change: fits.py M3_INSERT_D, M3_NUT_AF, M3_CLEAR_D, M3_TAP_D (tiles C, D, E of the fit coupon in base/pack/fit_coupon bracket them).
- Made from: cad.lib.fasteners.m3_insert (d 4.0), m3_nut_trap (AF 5.8), m3_clear (d 3.4), m3_tap (d 2.6)

##### 7. Key rib and spigot

- Parts: rc7_key_stub, rc7_key_bore, rc7_spigot, rc7_bushing
- Bought: CSK20PP from coupon 5 (inner keyway)
- Do: Slide the key stub into the keyed tile and into the CSK20PP inner race (the real interface). Push the spigot into the sleeve slice and turn it.
- Pass: Stub slides in by hand, key in the keyway, no visible rock. Play: clamp the tile, tape a ruler to the stub end, mark the ruler 60 mm from the axis, rock the stub both ways: the mark moves under 1 mm (about 1 deg). The spigot turns freely; rocked at its free end it moves under 0.5 mm.
- If it fails, change: fits.py KEY_CLEAR, SHAFT_IN_BORE; shafts.py KEY20_H, SHAFT_PRINT_UNDERSIZE; launch.py SPIGOT_BORE (now 12.35); drum.py GEOM spig_d.
- Made from: cad.lib.shafts.keyed_shaft(d 20, key_w 6, key_h 2.6) and keyed_bore (clear 0.3); drum.main_shaft (spig_d 12); launch.sleeve_solid (SPIGOT_BORE 12.35)

##### 8. Gear meshes m1.25, m1.5, m2, m2.5

- Parts: rc8_m125_plate, rc8_m125_seg, rc8_m125_pinion, rc8_m15_plate, rc8_m15_z42, rc8_m15_z24, rc8_m2_plate, rc8_m2_z50, rc8_m2_z22, rc8_m25_plate, rc8_m25_big, rc8_m25_drive
- Bought: none
- Do: Each pair on its plate (label = module), flat faces down; turn or rock through every tooth.
- Pass: Smooth, no tight spot, a little play when rocked; m2.5: the tall tooth and the cut-down last tooth pass without catching, then the mesh lets go at the gap.
- If it fails, change: fits.py GEAR_BACKLASH, GEAR_CENTER_EXTRA (m1.25, m1.5, m2); launch_gears.py center_distance extra, spur backlash, sector_gear_2d tall_factor (m2.5); _drum_kin.py pin_x (m1.25 pinion).
- Made from: m1.25: gears.spur_gear z60 sector / z10 shift 0.4 tip_short 0.08 (drum.tip_short_for), cd 44.33 (drum.a_seg); m1.5: gears.spur_gear z42 sector / z24, cd 49.60; m2: gears.spur_gear z50 sector (drum GEOM out_m, out_z) / z22 (reel Z_CAPG), cd 72.10; m2.5: launch_gears.sector_gear_2d z40 (n_present 27, last 6 + gap) / launch_gears.spur z26, cd 82.60 (launch L); coupon face 6, fits GEAR_BACKLASH 0.15, GEAR_CENTER_EXTRA 0.1

##### 9. Shear-pin torque limiter

- Parts: rc9_hub_lever, rc9_outer_lever, rc9_shear_pin x3
- Bought: string or a strap, luggage scale
- Do: Print the pins lying down on their flat, as exported (D44: shear plane across the layers; never stand them up). Hub slice into the outer slice, pin through both holes (head outside). Clamp the hub lever, hang the luggage scale on the outer lever hole (r 60 mm) at right angles and pull slowly until the pin shears. Break all 3 pins. Torque = kg x 9.81 x 0.06 N m.
- Pass: Each pin shears cleanly between 5.9 and 10.2 kg on the scale (3.5 to 6 N m, drum_NOTES; design 4.9 N m = 8.3 kg), the 3 pins within 20 percent of each other, both slices undamaged (holes still round); a fresh pin goes in by hand.
- If it fails, change: drum.py GEOM shear_d (torque goes with d squared), hub_od (radius), shear_s; fits for the hole: drum.coupler shear hole (shear_d + 0.1) and shear_pin (shear_d - 0.04). Spec D8 / D26 limit 5 N m.
- Made from: drum.coupler_hub and drum.coupler (sliced s 4.5..20), drum.shear_pin: d4 PLA in single shear at r 13 (shear_s 9); 4.9 N m at 30 MPa

##### 10. AS5600 magnet cap (bench test)

- Parts: rc10_magnet_cap
- Bought: magnet: not included with the board, see MEASURE_LIST C13 (any small neodymium disc edge-on, or 6 x 2.5 diametric), M3x6, superglue
- Do: Glue the magnet into the end pocket (flush, any way round), push the cap on the shaft end (flat to the flat), M3x6 onto the flat. It fits the d12 main shaft spigot of the base (for the bare-motor bench test, tape the magnet to the wiper shaft end instead). AS5600 chip on the shaft axis, 1 to 2 mm from the magnet face.
- Pass: Cap does not wobble or slip on the shaft; the AS5600 angle follows the shaft smoothly through full turns (no jumps), magnet status OK (not too weak, not too strong) at 1 to 2 mm.
- If it fails, change: drum.py GEOM cap_s, spig_d; magnet_holder pocket d6.2 x 2.6 (magnet loose or tight); fits.py HOLE_SLIDE (cap on the spigot).
- Made from: drum.magnet_holder (spig_d 12 with its flat, cap_s (195.0, 201.5), magnet pocket d6.2 x 2.6), printed as drum prints it

#### Parts

| part | material | qty | print bbox mm | what |
|---|---|---|---|---|
| rc1_plate | PLA | 1 | 110.1 x 82.2 x 33.1 | Splitter base: centre pin d8, output pin d8, two stop finger columns (2 x M3 tap each) |
| rc1_sleeve | PPA-CF | 1 | 26.0 x 26.0 x 29.3 | Sleeve stub d20 with the integral key rib (launch.RIB_W, RIB_R) under the sun and the crank |
| rc1_sun | PPA-CF | 1 | 47.8 x 48.0 x 12.0 | launch_aim.sun_solid: sun m1.5 z30 as built |
| rc1_arm | PPA-CF | 1 | 61.4 x 41.0 x 19.3 | launch_aim.arm_solid: swing arm as built (drag pad pocket, d8 pin, clip groove) |
| rc1_drag_pad | PLA | 1 | 24.6 x 8.7 x 4.0 | launch_aim.drag_pad_solid: printed flexure drag pad as built |
| rc1_drag_shim | PLA | 1 | 9.4 x 3.0 x 4.0 | launch_aim.drag_shim_solid: nominal preload shim as built |
| rc1_idler_clip | PLA | 1 | 10.8 x 10.0 x 1.5 | launch_aim.pin_clip_solid: printed C clip for the d8 idler pin |
| rc1_idler | PPA-CF | 1 | 30.0 x 29.7 x 12.0 | launch_aim.idler_solid: idler m1.5 z18 as built |
| rc1_output | PPA-CF | 1 | 47.8 x 48.0 x 12.0 | Output m1.5 z30 (launch_gears.spur, face 12) on a d8 pin |
| rc1_crank | PPA-CF | 1 | 48.2 x 30.3 x 20.0 | Hand crank, keyed on the sleeve rib like the sun |
| rc1_stop | PLA | 1 | 47.1 x 10.0 x 6.4 | Stop finger: rounded end at the as-built swung-out stop post position |
| rc1_stop_e | PLA | 1 | 64.4 x 10.0 x 6.4 | Engaged stop finger: rounded end at the as-built engaged stop post position (launch_aim._stop_post_e_xy) |
| rc2_switch_base | PLA | 1 | 54.0 x 35.0 x 11.5 | contact_switch base: pad, nut pillar, hard stop, wire channel |
| rc2_switch_lever | PLA | 1 | 50.0 x 5.0 x 8.0 | contact_switch lever, printed on its side (Y up) |
| rc3_base | PLA | 1 | 40.0 x 91.5 x 97.5 | Base: d30 journal (REEL sleeve) and hex 22 AF (main shaft), rail hole (press) |
| rc3_reel_face | PPA-CF | 1 | 61.6 x 54.0 x 9.5 | REEL gear dog face (drum.dog_teeth, phase 45) with a handle |
| rc3_collar | PPA-CF | 1 | 60.0 x 60.0 x 18.0 | Collar lower half: drum.dog_teeth facing down, fork groove, hex bore |
| rc3_fork | PLA | 1 | 87.1 x 94.1 x 83.0 | drum.fork as built: compliant yoke, rail sleeve, follower pin, M3 nut in the tab |
| rc3_dog_post | PLA | 1 | 20.0 x 75.9 x 41.7 | drum.dog_post as built: SW_DOG_L / SW_DOG_R screw bosses, clamps on the rail |
| rc3_rail | PPA-CF | 1 | 110.0 x 10.0 x 9.0 | drum.rail profile d10 with the print flat, cut to 110 long |
| rc4_hub_plate | PLA | 1 | 54.0 x 54.0 x 6.0 | clutch.slip_clutch hub_plate (library defaults) |
| rc4_friction_disc | PLA | 1 | 57.0 x 55.0 x 3.0 | clutch.slip_clutch friction_disc (library defaults) |
| rc4_pressure_plate | PLA | 1 | 54.0 x 54.0 x 3.5 | clutch.slip_clutch pressure_plate (library defaults) |
| rc4_flexure | PLA | 1 | 50.0 x 50.0 x 1.7 | clutch.slip_clutch flexure (library defaults) |
| rc4_adjuster_plate | PLA | 1 | 54.0 x 54.0 x 4.0 | clutch.slip_clutch adjuster_plate (library defaults) |
| rc5_seats_608_693 | PLA | 1 | 60.0 x 28.0 x 9.6 | 608 (reel spool seat), F693ZZ and 693ZZ crush-rib seats |
| rc5_csk20_seat | PLA | 1 | 55.3 x 55.3 x 16.0 | CSK20PP seat with the printed key (reel capstan block, key_deg 90) |
| rc6_m3_tile | PLA | 1 | 54.0 x 18.0 x 8.6 | M3 heat-set hole, nut trap, clearance and tap holes (fits.py values) |
| rc7_key_stub | PPA-CF | 1 | 21.2 x 20.0 x 31.0 | shafts.keyed_shaft d20 key 6 (reel capstan tube numbers), 31 long, also the coupon 4 clutch shaft |
| rc7_key_bore | PPA-CF | 1 | 36.0 x 36.0 x 8.6 | shafts.keyed_bore d20 key 6, 8 long (keyed hubs on the sleeve rib are PPA-CF) |
| rc7_spigot | PPA-CF | 1 | 28.0 x 25.4 x 22.0 | drum.main_shaft slice: hex 8 long + d12 spigot 20 long, on a hex flat |
| rc7_bushing | PPA-CF | 1 | 32.0 x 32.0 x 16.0 | launch.sleeve_solid slice 16 long: spigot bore d12.35 |
| rc8_m125_plate | PPA-CF | 1 | 62.3 x 18.0 x 11.0 | Pins at 44.33 |
| rc8_m125_seg | PLA | 1 | 38.1 x 46.7 x 6.0 | drum segment gear m1.25 z60 sector |
| rc8_m125_pinion | PPA-CF | 1 | 15.8 x 15.2 x 6.0 | drum wrap pinion m1.25 z10 x0.4 tip_short 0.08 |
| rc8_m15_plate | PPA-CF | 1 | 67.6 x 18.0 x 11.0 | Pins at 49.60 |
| rc8_m15_z42 | PPA-CF | 1 | 41.0 x 29.6 x 6.0 | drum wrap idler output m1.5 z42 sector |
| rc8_m15_z24 | PPA-CF | 1 | 38.9 x 38.9 x 6.0 | reel cup ring gear m1.5 z24 |
| rc8_m2_plate | PPA-CF | 1 | 90.1 x 18.0 x 11.0 | Pins at 72.10 |
| rc8_m2_z50 | PPA-CF | 1 | 61.0 x 39.3 x 6.0 | drum REEL output m2 z50 sector |
| rc8_m2_z22 | PPA-CF | 1 | 48.0 x 47.7 x 6.0 | reel capstan gear m2 z22 |
| rc8_m25_plate | PPA-CF | 1 | 100.6 x 18.0 x 11.0 | Pins at 82.60 |
| rc8_m25_big | PPA-CF | 1 | 61.5 x 49.0 x 6.0 | launch big gear m2.5 z40 sector: teeth 21..26 (tall, relieved) |
| rc8_m25_drive | PPA-CF | 1 | 42.5 x 44.0 x 6.0 | launch drive gear m2.5 z26 sector |
| rc9_hub_lever | PPA-CF | 1 | 79.0 x 26.0 x 15.5 | drum.coupler_hub slice (shear pin hole) with a lever, string hole at r 60 |
| rc9_outer_lever | PPA-CF | 1 | 86.0 x 40.0 x 9.5 | drum.coupler slice (shear pin hole) with a lever, string hole at r 60 |
| rc9_shear_pin | PLA | 3 | 12.1 x 5.0 x 4.1 | drum.shear_pin as built (d4 PLA), printed LYING on its 0.4 mm flat as drum prints it (D44): the shear plane runs across the layers |
| rc10_magnet_cap | PLA | 1 | 20.0 x 20.0 x 6.5 | drum.magnet_holder as built: AS5600 magnet cap on the d12 spigot end |


### Base fit coupon


![Base fit coupon plate (coupon_plate_1.png)](../../base/pack/fit_coupon/coupon_plate_1.png)



*From `base/pack/fit_coupon/COUPON.md`:*

#### Fit coupon

Print this set FIRST, before any real part. Each tile tells you one number in `base/cad/lib/fits.py`.
Print everything in PLA with your normal profile (0.4 nozzle, 0.2 layers, 4 walls), flat as exported, no
supports. Let the parts cool fully (10 minutes) before testing. The first character of every label is the
tile letter below; the rest is the value that tile was made with.

How to change a fit: open `base/cad/lib/fits.py`, change the one number named in the step, save, then rerun
`../kedge/.venv/bin/python -m tools.risk_coupon` from `base/` (on the Mac after `bash kedge/setup_mac.sh`;
it rewrites this fit coupon in base/pack/fit_coupon and the risk coupons in base/pack/coupons), then the
audit of your subsystem. Change one number at a time.
If none of the variants is right, pick the closest one, move the number one more step in that direction
and print only that tile again.

##### Parts

| part | qty | print bbox mm | what |
|---|---|---|---|
| coupon_a1_608_rib | 1 | 34.0 x 40.0 x 9.6 | 608 crush-rib seat, rib interference 0.10 mm radial |
| coupon_a2_608_rib | 1 | 34.0 x 40.0 x 9.6 | 608 crush-rib seat, rib interference 0.15 mm radial |
| coupon_a3_608_rib | 1 | 34.0 x 40.0 x 9.6 | 608 crush-rib seat, rib interference 0.20 mm radial |
| coupon_b1_key_bore | 1 | 36.0 x 40.0 x 8.6 | 20 mm keyed bore, clearance 0.20 mm diametral |
| coupon_b2_key_bore | 1 | 36.0 x 40.0 x 8.6 | 20 mm keyed bore, clearance 0.30 mm diametral |
| coupon_b3_key_bore | 1 | 36.0 x 40.0 x 8.6 | 20 mm keyed bore, clearance 0.40 mm diametral |
| coupon_b_key_shaft | 1 | 22.6 x 19.9 x 16.0 | Keyed shaft stub d 20, 16 long, prints upright |
| coupon_c_m3_insert | 1 | 50.0 x 22.0 x 8.6 | M3 heat-set insert holes 3.8 / 4.0 / 4.2 |
| coupon_d_m3_nut | 1 | 52.0 x 22.0 x 6.6 | M3 nut traps AF 5.6 / 5.8 / 6.0 |
| coupon_e_m3_holes | 1 | 58.0 x 20.0 x 6.6 | M3 tap and clearance holes 2.5 / 2.6 / 2.7 / 3.2 / 3.4 |
| coupon_f_pin_host | 1 | 36.0 x 36.0 x 4.6 | Host plate for the d 6 pins: snap row on top, clip row below |
| coupon_f_snap_pin_1 | 1 | 9.0 x 9.0 x 9.2 | Snap pin d 6, fit 0.25 (1 notch) |
| coupon_f_clip_pin_1 | 1 | 9.0 x 9.0 x 8.4 | Clip pin d 6, fit 0.25 (1 notch) |
| coupon_f_snap_pin_2 | 1 | 9.0 x 9.0 x 9.2 | Snap pin d 6, fit 0.35 (2 notches) |
| coupon_f_clip_pin_2 | 1 | 9.0 x 9.0 x 8.4 | Clip pin d 6, fit 0.35 (2 notches) |
| coupon_f_c_clip | 2 | 8.4 x 7.8 x 1.5 | C clip for the d 6 clip pin |
| coupon_g_eye | 1 | 44.0 x 22.0 x 5.6 | Dyneema eye (v7) in 3 mm and 5 mm plates |
| coupon_h_gear_plate | 1 | 50.1 x 30.0 x 9.0 | Gear plate: pins d 5 at centre distance 27.10 |
| coupon_h_gear_z12 | 1 | 21.0 x 21.0 x 5.0 | Spur gear m1.5 z12, backlash 0.15 |
| coupon_h_gear_z24 | 1 | 39.0 x 39.0 x 5.0 | Spur gear m1.5 z24, backlash 0.15 |

##### A. 608 bearing seat (labels A .10 / .15 / .20: rib interference, mm)

You need: three 608 bearings (or one, pressed in and out).
1. Press a 608 into each tile with your thumb or a vice. Use a flat block, keep it square.
2. Good: it goes in with a firm push, sits flat on the lip, and does not fall out when you turn the tile
   over and tap it. The outer race must not be pinched: spin the bearing, it should spin as freely as
   before.
3. Too tight (needs a hammer, tile cracks, bearing feels rough): pick a smaller value.
   Too loose (falls out, wobbles): pick a bigger value.
4. In fits.py set `BRG_RIB_INTERF` to the value printed on the best tile (now 0.15).

##### B. 20 mm keyed bore (labels B .20 / .30 / .40: bore clearance, mm diametral)

1. Push the printed keyed shaft stub (coupon_b_key_shaft) into each tile, key in the keyway.
2. Good for a running fit: it slides in by hand with no force, turns by the key only, and has no visible
   wobble when you rock it.
3. Too tight: needs force or files: bigger value. Too loose: rocks or clicks: smaller value.
4. In fits.py set `SHAFT_IN_BORE` to the best value (now 0.3).
5. If the key binds but the round part is fine, raise `KEY_CLEAR` by 0.05 (now 0.2); if the
   key rattles while the bore is good, lower it by 0.05.

##### C. M3 heat-set inserts (labels 3.8 / 4.0 / 4.2: hole diameter)

You need: three M3x4x5 heat-set inserts, soldering iron with an insert tip.
1. Set the iron to about 220 C. Press an insert into each hole, straight, until flush.
2. Good: it goes in with light pressure, a small ring of plastic rises round it, and an M3 screw tightened
   firmly does not spin the insert or pull it out.
3. Spins or pulls out: smaller hole. Needs a lot of force, or plastic bulges a lot: bigger hole.
4. In fits.py set `M3_INSERT_D` to the best hole (now 4.0).

##### D. M3 nut traps (labels 5.6 / 5.8 / 6.0: across flats)

1. Drop an M3 nut into each hex pocket.
2. Good: it presses in with a finger, stays put when you turn the tile over, and does not turn when you
   drive a screw in from below.
3. Will not go in: bigger. Falls out: smaller (a nut that just drops in is fine if a screw holds it).
4. In fits.py set `M3_NUT_AF` to the best value (now 5.80).

##### E. M3 holes (labels 2.5 / 2.6 / 2.7 / 3.2 / 3.4: hole diameter)

1. Drive an M3 screw into each of 2.5, 2.6, 2.7 (self tapping into plastic) and push one through 3.2
   and 3.4.
2. Tap hole good: the screw cuts its thread with moderate force and holds when you pull hard, the plastic
   does not split. Set `M3_TAP_D` to the best one (now 2.6).
3. Close hole good: the screw passes with a little drag, no play.
   Set `M3_CLOSE_D` to it (now 3.2).
4. Clearance hole good: the screw drops through freely.
   Set `M3_CLEAR_D` to it (now 3.4). If 3.2 is already loose, it can come down too.
5. These holes print vertical. Holes printed lying down come out smaller: that extra is
   `HOLE_HORIZ_EXTRA` (now 0.15), leave it unless a horizontal hole is tight.

##### F. d 6 snap pin and clip pin (1 notch = fit .25, 2 notches = fit .35)

The fit is taken off the pin shank: shank d = 6 minus the fit.
The host plate has 6 mm holes: top row for the snap pins, bottom row for the clip pins (the labels 1 and 2
only say which pin to try there). Print two C clips.
1. Push each snap pin through a top hole until the barbs click past the far face.
2. Put each clip pin through a bottom hole and push a C clip onto the groove from the side.
3. Good: the pin turns freely in the hole with very little side play, the snap pin needs a firm push and
   does not fall out, the clip snaps on with a click and stays.
4. If the 1 notch pins (fit .25) are best for sliding, keep `HOLE_SLIDE` = 0.25. If they bind and
   the 2 notch pins (fit .35) are right,
   set `HOLE_SLIDE` to about .30 to .35.
   If the 2 notch pins rattle, `HOLE_CLEAR` (now 0.35) can come down by 0.05 to 0.1.
5. If a prong snaps off or the clip cracks, tell the CAD side (clips.py proportions), not fits.py.

##### G. Dyneema eye (labels G 3 and 5: plate thickness, mm)

1. Thread 1 mm Dyneema through both eyes and saw it back and forth under load for a minute.
2. Good: the line runs smoothly, no fuzz on the line, no sharp edge you can feel with a fingernail at
   either face.
3. If the eye is rough, sand the cones; if the throat is too tight to thread, raise `line.EYE_THROAT_D`
   (now 4.4); this one is in line.py, not fits.py.

##### H. Gear mesh m1.5 z12 / z24 (label H 1.5), centre distance 27.10 mm

1. Drop both gears onto the pins of the gear plate and turn the big gear by hand through several turns.
2. Good: smooth, no tight spot, a tiny bit of play you can just feel when you rock one gear while holding
   the other.
3. Tight or notchy: raise `GEAR_CENTER_EXTRA` (now 0.1) by 0.05 or `GEAR_BACKLASH`
   (now 0.15) by 0.05. Lots of play (clacks when reversing): lower one of them by 0.05.
4. If a gear is tight on its pin but the mesh is fine, raise `SHAFT_IN_BORE` (now 0.3);
   check tile B first, it tests the same number.

##### Record

Write the numbers you chose and the date at the top of fits.py as a comment, for example
`# coupon 2026-11-10: BRG_RIB_INTERF 0.15, SHAFT_IN_BORE 0.30, ...`, then commit.


## Dart prints

Dart plates (in `kedge/pack_v37/`). Order: 0 and 0b (fit coupons), T, U and D (PLA fit test), then A to E:

- `kedge/pack_v37/plate_0_PLA_fit_coupon.3mf`
- `kedge/pack_v37/plate_0b_TPU_fit_coupon_rings.3mf`
- `kedge/pack_v37/plate_A_PPA-CF_frame_leg.3mf`
- `kedge/pack_v37/plate_B_PPA-CF_parts.3mf`
- `kedge/pack_v37/plate_C_PETG_case.3mf`
- `kedge/pack_v37/plate_D_TPU_nose_clamps_plugs.3mf`
- `kedge/pack_v37/plate_E_PLA_augers.3mf`
- `kedge/pack_v37/plate_T_PLA_fit_test.3mf`
- `kedge/pack_v37/plate_U_PLA_fit_test.3mf`

| Dart part | Material | Size on bed mm | Grams | Supports |
|---|---|---|---|---|
| frame | PPA-CF | 141 x 53 x 42 | 49.5 | tree supports, BUILD PLATE ONLY, under 2051 mm2; inside: 1407 mm2 of short bridges and ledges the printer spans; NOTHING REACHES 31 mm2 inside |
| tail_plate | PPA-CF | 40 x 42 x 4 | 4.4 | none |
| cover_top | PETG | 8 x 26 x 94 | 6.8 | none (prismatic, standing on its tail end); 8 mm brim: tall and 1.2 thick |
| hatch | PETG | 25 x 22 x 2 | 0.7 | tree supports, BUILD PLATE ONLY, under 80 mm2 |
| cover_belly | PETG | 8 x 26 x 136 | 8.2 | none (prismatic, standing on its tail end); 8 mm brim: tall and 1.2 thick |
| nose | TPU | 36 x 41 x 20 | 6.5 | none; inside: 2 mm2 of short bridges and ledges the printer spans |
| cap_L | PPA-CF | 24 x 13 x 5 | 0.8 | none |
| cap_R | PPA-CF | 24 x 13 x 5 | 0.8 | none |
| leg_carrier | PPA-CF | 19 x 15 x 26 | 2.7 | none |
| deck | PPA-CF | 101 x 22 x 1 | 3.1 | none |
| cell_pad_1 | TPU | 20 x 5 x 3 | 0.2 | none |
| cell_pad_2 | TPU | 20 x 5 x 3 | 0.2 | none |
| deck2 | PPA-CF | 99 x 22 x 1 | 2.9 | none |
| righting_leg | PPA-CF | 130 x 36 x 12 | 4.9 | tree supports, BUILD PLATE ONLY, under 268 mm2; inside: 10 mm2 of short bridges and ledges the printer spans |
| leg_coupler_L | PPA-CF | 6 x 6 x 6 | 0.1 | none; inside: 13 mm2 of short bridges and ledges the printer spans |
| leg_coupler_R | PPA-CF | 6 x 6 x 6 | 0.1 | none; inside: 13 mm2 of short bridges and ledges the printer spans |
| leg_plug_L | TPU | 6 x 6 x 6 | 0.1 | none |
| leg_plug_R | TPU | 6 x 6 x 6 | 0.1 | none |
| drill_leg_L | PPA-CF | 34 x 27 x 19 | 4.5 | tree supports, BUILD PLATE ONLY, under 210 mm2; inside: 162 mm2 of short bridges and ledges the printer spans |
| drill_leg_L_auger | PLA | 19 x 19 x 94 | 8.5 | tree supports, BUILD PLATE ONLY, under 55 mm2; inside: 29 mm2 of short bridges and ledges the printer spans |
| drill_leg_R | PPA-CF | 34 x 27 x 19 | 4.5 | tree supports, BUILD PLATE ONLY, under 210 mm2; inside: 162 mm2 of short bridges and ledges the printer spans |
| drill_leg_R_auger | PLA | 19 x 19 x 94 | 8.5 | tree supports, BUILD PLATE ONLY, under 55 mm2; inside: 29 mm2 of short bridges and ledges the printer spans |
| coupler_L | PPA-CF | 9 x 22 x 8 | 1.5 | none; inside: 22 mm2 of short bridges and ledges the printer spans |
| coupler_R | PPA-CF | 9 x 22 x 8 | 1.5 | none; inside: 22 mm2 of short bridges and ledges the printer spans |

Settings and print poses: run sheet sections 1 and 2. Everything at 100 % infill.


## Base prints

The D51 print pack comes from the base pipeline (`base/out/d51/pack`: PRINT_SHEET.pdf, the plates in
`plates/plate_<n>_<material>.3mf`, print_report.json, and `grappstar_d51_print_pack.zip` with every STL by
material). It holds every part already in print orientation, the plates as 3MF, and the material for each part.

### Print sheet

Generated 2026-11-06 03:45. Bed 256 x 256 x 260 mm (Bambu X2D). Masses and times are rough estimates: walls and infill per material from the settings below, volume at a typical print rate plus 5 s per 0.2 mm layer, the layer time counted once per plate.

#### Warnings

- frame_deck_ext: print bbox 246.5 x 208.0 fits the bed but not inside the 5 mm margin; printed alone, centred on its own plate
- launch_guard_l_a: print bbox 250.0 x 49.0 fits the bed but not inside the 5 mm margin; printed alone, centred on its own plate
- launch_guard_r_a: print bbox 250.0 x 49.0 fits the bed but not inside the 5 mm margin; printed alone, centred on its own plate

#### Parts

| part | material | qty | print bbox mm | volume cm3 | mass g (each) | time h (each, alone) | overhang mm2 | supports |
|---|---|---|---|---|---|---|---|---|
| frame_deck_ext | PLA | 1 | 246.5 x 208.0 x 8.0 | 405.4 | 340.5 | 8.53 | 0 | no |
| frame_deck_3 | PLA | 1 | 228.9 x 211.3 x 8.0 | 358.7 | 302.3 | 7.58 | 0 | no |
| frame_deck_1 | PLA | 1 | 219.9 x 211.3 x 8.0 | 344.8 | 290.3 | 7.28 | 0 | no |
| frame_deck_4 | PLA | 1 | 228.9 x 169.3 x 8.0 | 295.6 | 249.9 | 6.28 | 0 | no |
| reel_wall | PLA | 1 | 201.3 x 82.0 x 213.0 | 294.2 | 291.1 | 8.72 | 1757 | yes, tree supports from the plate (1757 mm2 over 45 deg) |
| frame_deck_2 | PLA | 1 | 219.9 x 169.3 x 8.0 | 284.8 | 241.0 | 6.06 | 0 | no |
| frame_camera_mount | PLA | 1 | 58.0 x 72.0 x 236.4 | 236.8 | 166.5 | 5.79 | 672 | yes, tree supports from the plate (672 mm2 over 45 deg) |
| frame_cheek_r | PLA | 1 | 215.0 x 220.0 x 30.0 | 234.7 | 197.7 | 5.13 | 5118 | yes, tree supports from the plate (5118 mm2 over 45 deg) |
| launch_aim_housing | PLA | 1 | 176.5 x 59.0 x 183.0 | 212.8 | 185.4 | 5.89 | 761 | yes, tree supports from the plate (761 mm2 over 45 deg) |
| launch_rail_mid | PLA | 1 | 92.5 x 68.0 x 170.0 | 201.1 | 178.6 | 5.63 | 2315 | yes, tree supports from the plate (2315 mm2 over 45 deg) |
| drum_drum_a | PLA | 1 | 97.1 x 97.1 x 75.0 | 195.6 | 146.5 | 4.17 | 732 | yes, tree supports from the plate (732 mm2 over 45 deg) |
| frame_motor_leg | PLA | 1 | 49.0 x 69.0 x 187.0 | 159.9 | 117.3 | 4.22 | 222 | yes, tree supports from the plate (222 mm2 over 45 deg) |
| launch_rail_rear | PLA | 1 | 180.9 x 68.0 x 76.1 | 150.0 | 135.9 | 3.91 | 4407 | yes, tree supports from the plate (4407 mm2 over 45 deg) |
| launch_rail_front | PLA | 1 | 131.5 x 128.0 x 48.5 | 146.5 | 137.7 | 3.76 | 7890 | yes, tree supports from the plate (7890 mm2 over 45 deg) |
| frame_ebay | PLA | 1 | 124.0 x 124.0 x 58.0 | 141.3 | 175.3 | 4.77 | 879 | yes, tree supports from the plate (879 mm2 over 45 deg) |
| reel_cheek_i | PLA | 1 | 63.5 x 225.5 x 22.0 | 115.9 | 102.1 | 2.70 | 13980 | yes, tree supports from the plate (13980 mm2 over 45 deg) |
| reel_cheek_o | PLA | 1 | 63.5 x 225.5 x 22.0 | 115.9 | 102.1 | 2.70 | 375 | yes, tree supports from the plate (375 mm2 over 45 deg) |
| drum_drum_b | PLA | 1 | 60.0 x 60.0 x 58.4 | 109.1 | 79.0 | 2.37 | 1818 | yes, tree supports from the plate (1818 mm2 over 45 deg) |
| launch_stop_spring_l | PLA | 1 | 154.9 x 51.5 x 14.0 | 65.8 | 81.6 | 2.13 | 57 | no |
| launch_stop_spring_r | PLA | 1 | 154.9 x 51.5 x 14.0 | 65.8 | 81.6 | 2.13 | 57 | no |
| reel_t_bracket | PLA | 1 | 48.0 x 195.5 x 20.0 | 58.6 | 58.3 | 1.59 | 27 | no |
| frame_ebay_lid | PLA | 1 | 124.0 x 124.0 x 7.0 | 57.6 | 71.4 | 1.83 | 80 | no |
| launch_guard_l_a | PLA | 1 | 250.0 x 49.0 x 40.0 | 52.4 | 65.0 | 1.90 | 93 | no |
| launch_guard_r_a | PLA | 1 | 250.0 x 49.0 x 40.0 | 52.4 | 65.0 | 1.90 | 93 | no |
| launch_carriage | PLA | 1 | 205.2 x 240.2 x 43.0 | 48.0 | 59.6 | 1.78 | 6453 | yes, tree supports from the plate (6453 mm2 over 45 deg) |
| drum_bracket_a | PLA | 1 | 104.9 x 117.0 x 6.7 | 37.5 | 37.7 | 0.99 | 32 | no |
| frame_guard_front | PLA | 1 | 155.0 x 104.0 x 16.4 | 37.1 | 46.0 | 1.26 | 40 | no |
| reel_spool | PLA | 1 | 62.0 x 62.0 x 38.0 | 36.1 | 36.1 | 1.16 | 4580 | yes, tree supports from the plate (4580 mm2 over 45 deg) |
| frame_can_stay | PLA | 1 | 55.0 x 55.0 x 71.0 | 31.0 | 28.4 | 1.20 | 906 | yes, tree supports from the plate (906 mm2 over 45 deg) |
| reel_p1_leg | PLA | 1 | 26.0 x 36.0 x 125.0 | 30.2 | 30.8 | 1.64 | 43 | no |
| launch_stop_frame_l | PLA | 1 | 174.6 x 53.0 x 55.1 | 26.3 | 32.7 | 1.20 | 541 | yes, tree supports from the plate (541 mm2 over 45 deg) |
| launch_stop_frame_r | PLA | 1 | 174.6 x 53.0 x 55.1 | 26.3 | 32.7 | 1.20 | 541 | yes, tree supports from the plate (541 mm2 over 45 deg) |
| drum_bracket_b | PLA | 1 | 79.0 x 117.0 x 6.0 | 22.0 | 23.4 | 0.62 | 32 | no |
| reel_p2_leg | PLA | 1 | 26.0 x 26.0 x 125.0 | 21.7 | 22.8 | 1.44 | 43 | no |
| frame_guard_hood | PLA | 1 | 122.0 x 60.0 x 14.4 | 21.1 | 26.2 | 0.75 | 84 | no |
| drum_fork | PLA | 1 | 87.1 x 94.1 x 83.0 | 21.0 | 25.9 | 1.22 | 1302 | yes, tree supports from the plate (1302 mm2 over 45 deg) |
| launch_carriage_yoke | PLA | 1 | 43.3 x 126.6 x 28.0 | 18.9 | 23.5 | 0.78 | 1406 | yes, tree supports from the plate (1406 mm2 over 45 deg) |
| reel_sw_bracket | PLA | 1 | 39.5 x 63.0 x 57.9 | 18.6 | 20.6 | 0.92 | 334 | yes, tree supports from the plate (334 mm2 over 45 deg) |
| frame_rc832_holder | PLA | 1 | 97.0 x 21.6 x 40.0 | 18.4 | 22.8 | 0.84 | 0 | no |
| drum_switch_block | PLA | 1 | 26.0 x 51.0 x 24.0 | 18.1 | 16.6 | 0.58 | 216 | yes, tree supports from the plate (216 mm2 over 45 deg) |
| launch_guard_r_b2 | PLA | 1 | 145.3 x 32.5 x 40.0 | 17.6 | 21.8 | 0.82 | 56 | no |
| sensors_sw_rail_low_bracket | PLA | 1 | 31.0 x 48.0 x 74.0 | 16.1 | 17.8 | 0.96 | 65 | no |
| launch_guard_l_b2 | PLA | 1 | 145.3 x 32.5 x 40.0 | 14.4 | 17.9 | 0.72 | 33 | no |
| drum_bracket_idler2 | PLA | 1 | 50.1 x 141.0 x 6.0 | 13.9 | 16.2 | 0.44 | 32 | no |
| sensors_as5600_carrier | PLA | 1 | 34.0 x 67.5 x 11.0 | 12.4 | 12.7 | 0.39 | 90 | no |
| drum_bracket_idler | PLA | 1 | 52.0 x 71.1 x 7.0 | 11.8 | 12.5 | 0.36 | 32 | no |
| reel_post_t | PLA | 1 | 26.0 x 14.0 x 119.8 | 11.0 | 12.8 | 1.15 | 43 | no |
| reel_cup | PLA | 1 | 48.0 x 53.4 x 18.0 | 10.2 | 12.7 | 0.44 | 1210 | yes, tree supports from the plate (1210 mm2 over 45 deg) |
| drum_n20_cradle | PLA | 1 | 32.0 x 53.5 x 19.0 | 9.6 | 11.9 | 0.43 | 108 | yes, tree supports from the plate (108 mm2 over 45 deg) |
| sensors_sw_gap | PLA | 1 | 63.5 x 43.3 x 11.5 | 8.0 | 9.9 | 0.33 | 64 | no |
| drum_index_block | PLA | 1 | 14.0 x 68.0 x 8.0 | 7.3 | 8.1 | 0.26 | 61 | no |
| sensors_sw_rail_low | PLA | 1 | 48.0 x 35.0 x 11.5 | 5.9 | 7.3 | 0.26 | 22 | no |
| reel_sw_base | PLA | 1 | 46.0 x 35.0 x 11.6 | 5.7 | 7.0 | 0.26 | 22 | no |
| reel_tab_c | PLA | 1 | 16.0 x 26.0 x 34.5 | 5.4 | 6.6 | 0.40 | 58 | no |
| drum_dog_post | PLA | 1 | 36.8 x 71.0 x 41.7 | 4.8 | 6.0 | 0.44 | 476 | yes, tree supports from the plate (476 mm2 over 45 deg) |
| reel_tab_k | PLA | 1 | 16.0 x 20.0 x 36.5 | 4.6 | 5.6 | 0.39 | 36 | no |
| launch_aim_cap | PLA | 1 | 45.5 x 14.0 x 19.4 | 4.2 | 5.2 | 0.27 | 0 | no |
| launch_guard_l_c | PLA | 1 | 32.0 x 54.5 x 26.0 | 3.8 | 4.8 | 0.30 | 3 | no |
| launch_guard_r_c | PLA | 1 | 32.0 x 54.5 x 26.0 | 3.8 | 4.8 | 0.30 | 3 | no |
| launch_guard_l_b1 | PLA | 1 | 11.7 x 49.0 x 40.0 | 3.6 | 4.5 | 0.39 | 22 | no |
| launch_guard_r_b1 | PLA | 1 | 11.7 x 49.0 x 40.0 | 3.6 | 4.5 | 0.39 | 22 | no |
| frame_cable_anchor_1 | PLA | 1 | 16.0 x 24.0 x 10.0 | 3.2 | 4.0 | 0.17 | 141 | yes, tree supports from the plate (141 mm2 over 45 deg) |
| frame_cable_anchor_2 | PLA | 1 | 24.0 x 16.0 x 10.0 | 3.2 | 4.0 | 0.17 | 141 | yes, tree supports from the plate (141 mm2 over 45 deg) |
| drum_hand_lever | PLA | 1 | 46.0 x 24.0 x 6.5 | 3.2 | 4.0 | 0.14 | 0 | no |
| reel_spacer_1 | PLA | 1 | 10.0 x 10.0 x 33.5 | 2.3 | 2.9 | 0.30 | 0 | no |
| reel_spacer_2 | PLA | 1 | 10.0 x 10.0 x 33.5 | 2.3 | 2.9 | 0.30 | 0 | no |
| reel_spacer_3 | PLA | 1 | 10.0 x 10.0 x 33.5 | 2.3 | 2.9 | 0.30 | 0 | no |
| drum_n20_strap | PLA | 1 | 17.9 x 53.5 x 3.0 | 2.2 | 2.7 | 0.09 | 0 | no |
| drum_magnet_cap | PLA | 1 | 20.0 x 20.0 x 6.5 | 1.5 | 1.9 | 0.09 | 40 | no |
| reel_t | PLA | 1 | 26.0 x 26.0 x 5.0 | 1.3 | 1.7 | 0.08 | 0 | no |
| frame_ebay_esp_clamp | PLA | 1 | 43.4 x 8.0 x 4.0 | 1.3 | 1.6 | 0.07 | 0 | no |
| sensors_sw_gap_lever | PLA | 1 | 40.0 x 9.0 x 8.0 | 1.1 | 1.4 | 0.09 | 32 | no |
| sensors_sw_rail_low_lever | PLA | 1 | 44.0 x 5.0 x 8.0 | 1.1 | 1.3 | 0.09 | 32 | no |
| reel_sw_lever | PLA | 1 | 42.0 x 5.0 x 8.0 | 1.0 | 1.3 | 0.09 | 32 | no |
| reel_bar_cap_1 | PLA | 1 | 10.0 x 20.0 x 4.6 | 0.8 | 1.0 | 0.06 | 0 | no |
| reel_bar_cap_2 | PLA | 1 | 10.0 x 20.0 x 4.6 | 0.8 | 1.0 | 0.06 | 0 | no |
| reel_sleeve_clip | PLA | 1 | 26.9 x 24.9 x 3.1 | 0.8 | 1.0 | 0.05 | 0 | no |
| reel_c_clip | PLA | 1 | 26.9 x 24.9 x 3.1 | 0.8 | 1.0 | 0.05 | 0 | no |
| drum_sw_lever_0 | PLA | 1 | 13.7 x 47.5 x 6.0 | 0.8 | 1.0 | 0.07 | 97 | no |
| drum_sw_lever_1 | PLA | 1 | 13.7 x 47.5 x 6.0 | 0.8 | 1.0 | 0.07 | 97 | no |
| drum_sw_lever_2 | PLA | 1 | 13.7 x 47.5 x 6.0 | 0.8 | 1.0 | 0.07 | 97 | no |
| sensors_as5600_strip_top | PLA | 1 | 25.4 x 11.8 x 3.1 | 0.8 | 1.0 | 0.05 | 0 | no |
| sensors_as5600_strip_bot | PLA | 1 | 25.4 x 11.8 x 3.1 | 0.8 | 1.0 | 0.05 | 0 | no |
| drum_index_lever | PLA | 1 | 12.9 x 47.5 x 6.0 | 0.7 | 0.9 | 0.06 | 94 | no |
| launch_sw_seated | PLA | 1 | 41.5 x 8.4 x 6.0 | 0.7 | 0.8 | 0.06 | 24 | no |
| launch_sw_home | PLA | 1 | 41.5 x 8.4 x 6.0 | 0.7 | 0.8 | 0.06 | 24 | no |
| launch_muzzle_roller | PLA | 1 | 14.0 x 14.0 x 5.0 | 0.4 | 0.5 | 0.05 | 64 | no |
| launch_pulley_top | PLA | 1 | 14.0 x 14.0 x 5.0 | 0.4 | 0.5 | 0.05 | 64 | no |
| reel_cs_clip | PLA | 1 | 21.6 x 19.9 x 2.5 | 0.4 | 0.5 | 0.03 | 0 | no |
| launch_gear_washer | PLA | 1 | 18.0 x 18.0 x 2.3 | 0.4 | 0.5 | 0.03 | 0 | no |
| launch_aim_drag_pad | PLA | 1 | 8.8 x 24.5 x 4.0 | 0.3 | 0.4 | 0.04 | 0 | no |
| launch_gear_clip | PLA | 1 | 17.3 x 18.0 x 1.4 | 0.2 | 0.3 | 0.02 | 0 | no |
| reel_cup_clip | PLA | 1 | 14.0 x 13.7 x 2.0 | 0.2 | 0.3 | 0.02 | 0 | no |
| launch_rail_splice_l | PLA | 1 | 22.0 x 5.0 x 3.0 | 0.2 | 0.3 | 0.03 | 0 | no |
| launch_rail_splice_r | PLA | 1 | 22.0 x 5.0 x 3.0 | 0.2 | 0.3 | 0.03 | 0 | no |
| launch_drive_washer | PLA | 1 | 32.0 x 32.0 x 0.7 | 0.2 | 0.2 | 0.01 | 0 | no |
| drum_shear_pin | PLA | 6 | 12.1 x 5.0 x 4.1 | 0.1 | 0.2 | 0.03 | 0 | no |
| reel_k_clip | PLA | 1 | 13.5 x 12.5 x 1.5 | 0.1 | 0.1 | 0.01 | 0 | no |
| reel_k_clip2 | PLA | 1 | 13.5 x 12.5 x 1.5 | 0.1 | 0.1 | 0.01 | 0 | no |
| reel_kc_clip | PLA | 1 | 13.5 x 12.5 x 1.5 | 0.1 | 0.1 | 0.01 | 0 | no |
| launch_aim_drag_shim | PLA | 1 | 8.6 x 7.0 x 4.0 | 0.1 | 0.1 | 0.03 | 0 | no |
| launch_pulley_top_washer_l | PLA | 1 | 8.8 x 8.8 x 1.5 | 0.1 | 0.1 | 0.01 | 0 | no |
| launch_pulley_top_washer_r | PLA | 1 | 8.8 x 8.8 x 1.5 | 0.1 | 0.1 | 0.01 | 0 | no |
| launch_aim_idler_clip | PLA | 1 | 10.8 x 10.0 x 1.4 | 0.1 | 0.1 | 0.01 | 0 | no |
| launch_aim_crankpin_clip | PLA | 1 | 10.8 x 10.0 x 1.4 | 0.1 | 0.1 | 0.01 | 0 | no |
| launch_aim_lugpin_clip | PLA | 1 | 10.8 x 10.0 x 1.4 | 0.1 | 0.1 | 0.01 | 0 | no |
| reel_s_clip | PLA | 1 | 10.8 x 10.0 x 1.4 | 0.1 | 0.1 | 0.01 | 0 | no |
| launch_seat_clip | PLA | 1 | 5.6 x 5.6 x 2.4 | 0.1 | 0.1 | 0.02 | 0 | no |
| launch_muzzle_washer_l | PLA | 1 | 6.2 x 6.2 x 0.9 | 0.0 | 0.0 | 0.01 | 0 | no |
| launch_muzzle_washer_r | PLA | 1 | 6.2 x 6.2 x 0.9 | 0.0 | 0.0 | 0.01 | 0 | no |
| frame_motor_adapter | PPA-CF | 1 | 194.0 x 194.0 x 16.0 | 277.9 | 299.3 | 13.41 | 6735 | yes, tree supports from the plate (6735 mm2 over 45 deg) |
| launch_big_gear | PPA-CF | 1 | 105.0 x 105.0 x 27.3 | 184.2 | 177.6 | 8.09 | 639 | yes, tree supports from the plate (639 mm2 over 45 deg) |
| reel_p1 | PPA-CF | 1 | 161.0 x 185.0 x 14.0 | 89.5 | 111.9 | 5.07 | 0 | no |
| drum_gear_reel | PPA-CF | 1 | 104.0 x 103.9 x 19.0 | 87.9 | 95.9 | 4.39 | 0 | no |
| drum_coupler | PPA-CF | 1 | 78.0 x 77.9 x 61.5 | 79.6 | 89.3 | 4.40 | 1998 | yes, tree supports from the plate (1998 mm2 over 45 deg) |
| reel_icr | PPA-CF | 1 | 120.0 x 119.9 x 14.0 | 73.9 | 89.2 | 4.06 | 8349 | yes, tree supports from the plate (8349 mm2 over 45 deg) |
| reel_p2 | PPA-CF | 1 | 154.8 x 148.3 x 6.0 | 68.8 | 86.0 | 3.87 | 0 | no |
| reel_ic | PPA-CF | 1 | 85.9 x 86.0 x 12.0 | 62.1 | 67.6 | 3.09 | 0 | no |
| reel_ikr | PPA-CF | 1 | 117.0 x 117.0 x 5.0 | 50.5 | 63.1 | 2.84 | 0 | no |
| drum_shaft | PPA-CF | 1 | 170.3 x 25.4 x 22.0 | 42.7 | 45.2 | 2.16 | 922 | yes, tree supports from the plate (922 mm2 over 45 deg) |
| reel_drum | PPA-CF | 1 | 46.0 x 46.0 x 43.0 | 41.0 | 44.5 | 2.27 | 251 | yes, tree supports from the plate (251 mm2 over 45 deg) |
| launch_sleeve | PPA-CF | 1 | 64.0 x 64.0 x 85.0 | 39.4 | 49.3 | 2.78 | 2907 | yes, tree supports from the plate (2907 mm2 over 45 deg) |
| drum_collar | PPA-CF | 1 | 60.0 x 60.0 x 26.0 | 38.5 | 44.0 | 2.14 | 2694 | yes, tree supports from the plate (2694 mm2 over 45 deg) |
| launch_aim_crank | PPA-CF | 1 | 62.3 x 59.6 x 38.0 | 28.9 | 35.3 | 1.83 | 985 | yes, tree supports from the plate (985 mm2 over 45 deg) |
| launch_drive_gear | PPA-CF | 1 | 70.0 x 69.7 x 28.8 | 23.9 | 29.9 | 1.53 | 2457 | yes, tree supports from the plate (2457 mm2 over 45 deg) |
| drum_idler_gear | PPA-CF | 1 | 66.0 x 65.9 x 9.3 | 22.0 | 27.5 | 1.29 | 0 | no |
| launch_aim_output | PPA-CF | 1 | 48.0 x 47.8 x 59.5 | 21.8 | 26.2 | 1.58 | 0 | no |
| reel_bus | PPA-CF | 1 | 72.0 x 71.9 x 9.5 | 21.0 | 26.3 | 1.23 | 0 | no |
| reel_lane_c | PPA-CF | 1 | 12.0 x 12.0 x 161.2 | 18.0 | 21.5 | 2.08 | 33 | no |
| launch_aim_worm | PPA-CF | 1 | 28.0 x 28.0 x 54.5 | 17.1 | 21.3 | 1.33 | 2779 | yes, tree supports from the plate (2779 mm2 over 45 deg) |
| reel_c | PPA-CF | 1 | 28.0 x 28.0 x 65.4 | 15.8 | 19.8 | 1.33 | 391 | yes, tree supports from the plate (391 mm2 over 45 deg) |
| reel_gc | PPA-CF | 1 | 48.0 x 47.9 x 12.0 | 15.5 | 19.4 | 0.95 | 0 | no |
| drum_dogring_launch | PPA-CF | 1 | 62.0 x 62.0 x 10.5 | 15.2 | 19.0 | 0.92 | 123 | yes, tree supports from the plate (123 mm2 over 45 deg) |
| launch_aim_sun | PPA-CF | 1 | 48.0 x 47.8 x 12.0 | 14.6 | 18.3 | 0.89 | 0 | no |
| launch_aim_lug | PPA-CF | 1 | 30.0 x 58.0 x 27.8 | 13.6 | 16.9 | 0.95 | 995 | yes, tree supports from the plate (995 mm2 over 45 deg) |
| reel_ti | PPA-CF | 1 | 54.0 x 53.9 x 6.0 | 11.8 | 14.7 | 0.70 | 0 | no |
| drum_coupler_hub | PPA-CF | 1 | 26.0 x 26.0 x 32.5 | 11.7 | 14.6 | 0.88 | 37 | no |
| reel_lane_k | PPA-CF | 1 | 8.0 x 8.0 x 233.5 | 11.6 | 14.5 | 2.27 | 18 | no |
| launch_aim_conrod | PPA-CF | 1 | 173.0 x 17.0 x 6.0 | 11.3 | 14.2 | 0.67 | 0 | no |
| reel_s | PPA-CF | 1 | 62.0 x 62.0 x 48.3 | 11.3 | 14.1 | 0.96 | 11 | no |
| reel_hub | PPA-CF | 1 | 45.0 x 45.0 x 16.9 | 10.5 | 13.1 | 0.70 | 778 | yes, tree supports from the plate (778 mm2 over 45 deg) |
| drum_axle | PPA-CF | 1 | 141.0 x 10.0 x 9.0 | 10.5 | 13.1 | 0.64 | 0 | no |
| drum_rail | PPA-CF | 1 | 141.0 x 10.0 x 9.0 | 10.5 | 13.1 | 0.64 | 0 | no |
| reel_icr_axle | PPA-CF | 1 | 26.0 x 26.0 x 33.1 | 10.4 | 11.9 | 0.76 | 355 | yes, tree supports from the plate (355 mm2 over 45 deg) |
| reel_lane_t | PPA-CF | 1 | 8.0 x 8.0 x 202.6 | 10.1 | 12.6 | 1.97 | 4 | no |
| reel_ik1 | PPA-CF | 1 | 54.0 x 53.9 x 5.0 | 9.8 | 12.3 | 0.58 | 0 | no |
| reel_gk | PPA-CF | 1 | 38.9 x 38.9 x 23.3 | 9.5 | 11.9 | 0.69 | 668 | yes, tree supports from the plate (668 mm2 over 45 deg) |
| reel_gi | PPA-CF | 1 | 48.0 x 47.8 x 6.0 | 9.1 | 11.3 | 0.55 | 0 | no |
| reel_ga | PPA-CF | 1 | 44.0 x 44.0 x 8.0 | 8.9 | 11.2 | 0.55 | 0 | no |
| reel_cs | PPA-CF | 1 | 16.0 x 16.0 x 42.5 | 8.2 | 9.3 | 0.71 | 10 | no |
| reel_gt2 | PPA-CF | 1 | 44.9 x 44.9 x 6.0 | 7.9 | 9.8 | 0.48 | 0 | no |
| reel_ss | PPA-CF | 1 | 8.0 x 8.0 x 157.1 | 7.7 | 9.6 | 1.52 | 4 | no |
| reel_kc | PPA-CF | 1 | 10.0 x 10.0 x 103.2 | 7.7 | 9.6 | 1.14 | 36 | no |
| reel_gk2 | PPA-CF | 1 | 48.0 x 47.9 x 5.0 | 7.6 | 9.5 | 0.46 | 0 | no |
| reel_ik2 | PPA-CF | 1 | 48.0 x 47.8 x 5.0 | 7.6 | 9.4 | 0.45 | 0 | no |
| reel_gk1 | PPA-CF | 1 | 48.0 x 47.8 x 5.0 | 7.4 | 9.3 | 0.45 | 0 | no |
| reel_gc2 | PPA-CF | 1 | 43.8 x 43.8 x 8.0 | 7.4 | 9.2 | 0.47 | 0 | no |
| launch_aim_bevel30 | PPA-CF | 1 | 52.6 x 52.4 x 9.7 | 7.0 | 8.8 | 0.46 | 590 | yes, tree supports from the plate (590 mm2 over 45 deg) |
| reel_sleeve | PPA-CF | 1 | 34.0 x 34.0 x 23.7 | 6.7 | 8.4 | 0.54 | 87 | no |
| reel_bcx | PPA-CF | 1 | 44.0 x 44.0 x 7.7 | 6.4 | 8.0 | 0.41 | 337 | yes, tree supports from the plate (337 mm2 over 45 deg) |
| reel_bar | PPA-CF | 1 | 153.5 x 18.6 x 15.8 | 6.3 | 7.9 | 0.46 | 0 | no |
| drum_idler | PPA-CF | 1 | 22.0 x 21.7 x 46.0 | 6.0 | 7.6 | 0.66 | 331 | yes, tree supports from the plate (331 mm2 over 45 deg) |
| reel_bc | PPA-CF | 1 | 44.0 x 44.0 x 8.2 | 6.0 | 7.5 | 0.39 | 337 | yes, tree supports from the plate (337 mm2 over 45 deg) |
| launch_aim_idler | PPA-CF | 1 | 30.0 x 29.7 x 12.0 | 6.0 | 7.5 | 0.42 | 0 | no |
| launch_aim_arm | PPA-CF | 1 | 63.6 x 41.0 x 19.3 | 5.3 | 6.6 | 0.43 | 14 | no |
| reel_rocker | PPA-CF | 1 | 29.0 x 91.7 x 6.0 | 4.9 | 6.1 | 0.31 | 27 | no |
| reel_hub_flange | PPA-CF | 1 | 62.0 x 62.0 x 1.9 | 4.8 | 6.0 | 0.28 | 71 | no |
| reel_k | PPA-CF | 1 | 10.0 x 10.0 x 58.7 | 4.4 | 5.5 | 0.65 | 40 | no |
| reel_swing_arm | PPA-CF | 1 | 84.1 x 38.0 x 8.6 | 4.4 | 5.5 | 0.30 | 0 | no |
| launch_gear_pin | PPA-CF | 1 | 53.0 x 16.0 x 12.5 | 4.3 | 5.4 | 0.33 | 68 | no |
| reel_gr | PPA-CF | 1 | 33.0 x 33.0 x 6.4 | 3.7 | 4.7 | 0.25 | 0 | no |
| reel_ga2 | PPA-CF | 1 | 33.0 x 33.0 x 5.0 | 3.2 | 4.0 | 0.21 | 0 | no |
| reel_gkc | PPA-CF | 1 | 33.0 x 33.0 x 5.0 | 3.1 | 3.8 | 0.20 | 0 | no |
| reel_bk2 | PPA-CF | 1 | 30.0 x 29.7 x 7.5 | 2.7 | 3.3 | 0.20 | 166 | yes, tree supports from the plate (166 mm2 over 45 deg) |
| reel_bkx | PPA-CF | 1 | 30.0 x 29.7 x 7.0 | 2.5 | 3.1 | 0.19 | 166 | yes, tree supports from the plate (166 mm2 over 45 deg) |
| reel_gt3 | PPA-CF | 1 | 27.0 x 27.0 x 6.0 | 2.3 | 2.9 | 0.17 | 0 | no |
| reel_gs | PPA-CF | 1 | 27.0 x 27.0 x 6.0 | 2.3 | 2.9 | 0.17 | 0 | no |
| reel_t2 | PPA-CF | 1 | 8.0 x 8.0 x 39.0 | 1.9 | 2.4 | 0.38 | 18 | no |
| reel_crank | PPA-CF | 1 | 21.1 x 28.0 x 12.4 | 1.7 | 2.1 | 0.18 | 0 | no |
| reel_ic_axle | PPA-CF | 1 | 12.0 x 12.0 x 30.8 | 1.6 | 2.0 | 0.30 | 0 | no |
| reel_k2 | PPA-CF | 1 | 8.0 x 8.0 x 33.2 | 1.6 | 2.0 | 0.32 | 18 | no |
| reel_bt2 | PPA-CF | 1 | 22.0 x 22.0 x 6.8 | 1.2 | 1.5 | 0.11 | 81 | no |
| reel_btx | PPA-CF | 1 | 22.0 x 22.0 x 6.3 | 1.1 | 1.4 | 0.10 | 81 | no |
| reel_bt3x | PPA-CF | 1 | 22.0 x 22.0 x 6.3 | 1.1 | 1.4 | 0.10 | 81 | no |
| reel_bt3 | PPA-CF | 1 | 22.0 x 22.0 x 5.8 | 1.0 | 1.3 | 0.10 | 81 | no |
| reel_ik1_axle | PPA-CF | 1 | 12.0 x 12.0 x 17.8 | 1.0 | 1.2 | 0.18 | 63 | no |
| reel_ik2_axle | PPA-CF | 1 | 12.0 x 12.0 x 17.8 | 1.0 | 1.2 | 0.18 | 63 | no |
| reel_t3 | PPA-CF | 1 | 8.0 x 8.0 x 20.5 | 1.0 | 1.2 | 0.20 | 0 | no |
| launch_yoke_peg_l | PPA-CF | 1 | 20.0 x 8.0 x 7.4 | 1.0 | 1.2 | 0.11 | 0 | no |
| launch_yoke_peg_r | PPA-CF | 1 | 20.0 x 8.0 x 7.4 | 1.0 | 1.2 | 0.11 | 0 | no |
| reel_ti_axle | PPA-CF | 1 | 12.0 x 12.0 x 14.8 | 0.8 | 1.0 | 0.15 | 63 | no |
| launch_seat_plunger | PPA-CF | 1 | 29.5 x 15.0 x 19.6 | 0.8 | 1.0 | 0.18 | 0 | no |
| drum_reel_washer | PPA-CF | 1 | 35.1 x 35.1 x 1.4 | 0.8 | 0.9 | 0.05 | 0 | no |
| reel_ikr_axle | PPA-CF | 1 | 12.0 x 12.0 x 7.8 | 0.5 | 0.6 | 0.08 | 63 | no |
| drum_n20_pinion | PPA-CF | 1 | 9.8 x 9.5 x 8.0 | 0.4 | 0.5 | 0.08 | 0 | no |
| launch_seat_pushrod | PPA-CF | 1 | 16.0 x 4.8 x 3.6 | 0.1 | 0.2 | 0.03 | 0 | no |
| reel_crank_washer | PPA-CF | 1 | 12.0 x 12.0 x 1.2 | 0.1 | 0.2 | 0.02 | 0 | no |

- **frame_deck_ext**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 8 x M3 rover holes (it is its own drill template)
- **frame_deck_3**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 7 x M3 rover holes (it is its own drill template)
- **frame_deck_1**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 9 x M3 rover holes (it is its own drill template)
- **frame_deck_4**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 11 x M3 rover holes (it is its own drill template)
- **reel_wall**: Rotated: the part's +y axis points up. Reel wall: foot, take-off bosses (C, K2, T2, idlers), rocker ears, stop pins, brake guides and crank boss. Print on its foot
- **frame_deck_2**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 8 x M3 rover holes (it is its own drill template)
- **frame_camera_mount**: As modelled, bottom face on the bed. Kiyo X mount: its own clip grips the 16 mm edge plate (or a 1/4-20 screw), 4 x M3 x 10 into the deck
- **frame_cheek_r**: Rotated: the part's -y axis points up. motor plate (y -10..0, front face = the spec's y 0): window for the puck adapter, 8 rim holes (M3 x 12 from the front into the puck lip), bridge to the motor leg (2 x M3 x 12), can stay and hood inserts; carved round the other subsystems
- **launch_aim_housing**: As modelled, bottom face on the bed. Aim housing on the deck (4 x M3 x 10 from the top through its counterbored foot flanges into the deck inserts): sleeve end bushing, countershaft bushings, worm saddles, M8 wheel bolt (head on the outer boss, nut in the inner face hex pocket), engaged and swung-out swing arm stop posts
- **launch_rail_mid**: Rotated: the part's -x axis points up. Rail mid piece: shoe track, cheeks on the sleeve, big gear pin bosses, lever seats, SW_GAP bracket pilots
- **drum_drum_a**: As modelled, bottom face on the bed. Drum A: N20 gear 120T m0.8, brake cam, wrap segment gear + locking arc, hex spigot
- **frame_motor_leg**: As modelled, bottom face on the bed. motor support leg (prints upright): 4 x M3 x 10 into the deck, 2 x M3 x 12 along y into the bridge behind the motor plate
- **launch_rail_rear**: As modelled, bottom face on the bed. Rail rear piece: shoe track, walls, tether fork and two pulleys behind the rear end
- **launch_rail_front**: As modelled, bottom face on the bed. Rail front piece: shoe track end, spring anchor posts with straps, muzzle tie
- **frame_ebay**: As modelled, bottom face on the bed. electronics bay: ESP32-S3 cradle (USB slot), BTS7960 on standoffs with vents, DRV8833, MP1584, HX711 pockets, fuse cradle, wire exits with tie anchors
- **reel_cheek_i**: Rotated: the part's +y axis points up. Inboard cheek: spool shaft 608, P2 bolts to its front edge. Print flat
- **reel_cheek_o**: Rotated: the part's +y axis points up. Outboard cheek: spool shaft 608, P2 bolts to its front edge. Print flat
- **drum_drum_b**: As modelled, bottom face on the bed. Drum B: shift groove barrel, Gray code bands A B C, hand lever hex boss
- **launch_stop_spring_l**: Rotated: the part's -z axis points up. Carriage stop flexure: 16 loops (31 tapered leaves t 3.15/1.0 x 14), print upside down on the flat w 83.5 face, 100% infill / all perimeters; preload 6.6 mm by 2 x M3x20 draw screws through the frame front wall
- **launch_stop_spring_r**: Rotated: the part's -z axis points up. Carriage stop flexure: 16 loops (31 tapered leaves t 3.15/1.0 x 14), print upside down on the flat w 83.5 face, 100% infill / all perimeters; preload 6.6 mm by 2 x M3x20 draw screws through the frame front wall
- **reel_t_bracket**: Rotated: the part's +y axis points up. T bracket: bushings for T3 and the spool shaft behind the 45T pair. Print flat
- **frame_ebay_lid**: Rotated: the part's -z axis points up. bay lid: grille over the BTS7960, 4 x M3 into the corner bosses
- **launch_guard_l_a**: Rotated: the part's -y axis points up. Spring guard left rear (end wall, top cover) (D33): 2 mm side plate outside both spring pairs, 4 wall brackets (M3x12 self tap into the rail wall); fit by moving it inward
- **launch_guard_r_a**: Rotated: the part's +y axis points up. Spring guard right rear (end wall, top cover) (D33): 2 mm side plate outside both spring pairs, 4 wall brackets (M3x12 self tap into the rail wall); fit by moving it inward
- **launch_carriage**: Rotated: the part's +y axis points up. Carriage: rack, shoes, dart cradle, pusher with tether hole, spring arms and pegs, SW feet
- **drum_bracket_a**: As modelled, bottom face on the bed. Drum bracket A: axle, shift rail, N20 ear, 2 x M3 to the deck
- **frame_guard_front**: Rotated: the part's -x axis points up. front gear guard between the drum gears and the bay, M3 x 10 into the deck
- **reel_spool**: Rotated: the part's -z axis points up. Free storage spool: 20 m of 1 mm Dyneema on a dia 40 core, d62 flanges, keyed on the spool shaft
- **frame_can_stay**: Rotated: the part's -y axis points up. can stay: post on the motor plate (2 x M3 x 12 into plate inserts), cable tie or hose clamp round the can through the cradle slots; reprint with the adapter
- **reel_p1_leg**: As modelled, bottom face on the bed. P1 leg: from the deck up to P1; lane T runs through its bushing. Print on its side
- **launch_stop_frame_l**: Rotated: the part's -y axis points up. Stop frame (print outboard face down): outboard preload ledge, anchor seat, rear foot (2 x M3x12 into the rail wall), front foot (2 x M3x16 into the rail front plate, hex key through the d6.5 holes in the front wall). Fit before the spring guards and the main springs
- **launch_stop_frame_r**: Rotated: the part's +y axis points up. Stop frame (print outboard face down): outboard preload ledge, anchor seat, rear foot (2 x M3x12 into the rail wall), front foot (2 x M3x16 into the rail front plate, hex key through the d6.5 holes in the front wall). Fit before the spring guards and the main springs
- **drum_bracket_b**: As modelled, bottom face on the bed. Drum bracket B: axle, shift rail, 2 x M3 to the deck
- **reel_p2_leg**: As modelled, bottom face on the bed. P2 leg: from the deck up to P2; lane T runs through its bushing. Print on its side
- **frame_guard_hood**: Rotated: the part's -z axis points up. gear hood over the reel and bus gears, M3 x 10 through its lugs into the motor plate
- **drum_fork**: As modelled, bottom face on the bed. Compliant shift fork: thin yoke is the spring (about 1.5 N/mm), follower pin in groove 1, contact tab
- **launch_carriage_yoke**: As modelled, bottom face on the bed. Bolted yoke: both spring arms (hit the stop, d8.1 holes for the 8 mm steel rod spring pegs, D5 holes at y +-56 empty), cross bar, keys, SW_SEATED block, rigid SW_HOME foot. Prints on the peg boss bottoms and key plates (w 62)
- **reel_sw_bracket**: As modelled, bottom face on the bed. SW_ARM bracket: screwed to the wall below the gears. Print flat
- **frame_rc832_holder**: As modelled, bottom face on the bed. RC832 holder: receiver stands antenna-end up in the slot, leads out low, 2 x M3 x 10
- **drum_switch_block**: As modelled, bottom face on the bed. Code switch block: 3 lever feet, 3 M3 nut contacts (SW_DRUM_A, B, C)
- **launch_guard_r_b2**: Rotated: the part's +y axis points up. Spring guard right mid under the stop spring (D33): 2 mm side plate outside both spring pairs, 2 wall brackets (M3x12 self tap into the rail wall) and a foot on the front plate (M3x10 self tap down); fit by moving it inward
- **sensors_sw_rail_low_bracket**: As modelled, bottom face on the bed. SW_RAIL_LOW bracket on the aim housing foot extension: an M3x10 into the extension and its own deck screw, an M3x16 from the top through the counterbored foot and the extension into a deck insert
- **launch_guard_l_b2**: Rotated: the part's -y axis points up. Spring guard left mid under the stop spring (D33): 2 mm side plate outside both spring pairs, 1 wall bracket (M3x12 self tap into the rail wall) and a foot on the front plate (M3x10 self tap down); fit by moving it inward
- **drum_bracket_idler2**: As modelled, bottom face on the bed. Wrap idler second journal post (motor end), 2 x M3 to the deck
- **sensors_as5600_carrier**: Rotated: the part's -y axis points up. AS5600 carrier: plate with 4 pegs through the board holes, column screwed to the aim housing spine
- **drum_bracket_idler**: As modelled, bottom face on the bed. Wrap idler journal post, 2 x M3 to the deck
- **reel_post_t**: As modelled, bottom face on the bed. Lane T front post on the deck extension. Print on its foot
- **reel_cup**: As modelled, bottom face on the bed. Wrap cup (you v7, ring hole turned axial): ring at the bottom at home, the line passes straight through it. Print open end down
- **drum_n20_cradle**: As modelled, bottom face on the bed. N20 cradle on the bracket A ear: pivot + swing screw (hand fallback), SW_N20 contact
- **sensors_sw_gap**: As modelled, bottom face on the bed. SW_GAP printed contact base (cad.lib.switch, coupon 2 geometry): with its arm screwed to the right rail cheek outer face below the big gear, closed by the big gear cam bump (gear in its gap)
- **drum_index_block**: As modelled, bottom face on the bed. SW_INDEX block: 2 x M3 x 12 through the idler post 2 strut, M3 nut contact
- **sensors_sw_rail_low**: As modelled, bottom face on the bed. SW_RAIL_LOW printed contact base (cad.lib.switch, coupon 2 geometry): on its bracket on the aim housing foot, closed by the crank cam at the LOW dead point
- **reel_sw_base**: As modelled, bottom face on the bed. SW_ARM contact base (printed switch, M3 head on M3 nut)
- **reel_tab_c**: Rotated: the part's -y axis points up. Lane C bushing tab: screwed to the wall front. Print on its flange
- **drum_dog_post**: Rotated: the part's -z axis points up. Dog contact post on the shift rail: SW_DOG_R and SW_DOG_L screws (collar fully engaged)
- **reel_tab_k**: Rotated: the part's -y axis points up. Lane K bushing tab: screwed to the wall front. Print on its flange
- **launch_aim_cap**: Rotated: the part's -z axis points up. Worm shaft saddle cap, 4 x M3x30 through the legs into 13 deep pilots in the saddles
- **launch_guard_l_c**: Rotated: the part's -y axis points up. Spring guard left front (top cover) (D33): 2 mm side plate outside both spring pairs, 2 bosses on the front plate edge (M3x12 self tap along y); fit by moving it inward
- **launch_guard_r_c**: Rotated: the part's +y axis points up. Spring guard right front (top cover) (D33): 2 mm side plate outside both spring pairs, 2 bosses on the front plate edge (M3x12 self tap along y); fit by moving it inward
- **launch_guard_l_b1**: Rotated: the part's -y axis points up. Spring guard left mid front of the stop frame (D33): 2 mm side plate outside both spring pairs, 1 wall bracket (M3x12 self tap into the rail wall); fit by moving it inward
- **launch_guard_r_b1**: Rotated: the part's +y axis points up. Spring guard right mid front of the stop frame (D33): 2 mm side plate outside both spring pairs, 1 wall bracket (M3x12 self tap into the rail wall); fit by moving it inward
- **frame_cable_anchor_1**: As modelled, bottom face on the bed. cable-tie anchor (strain relief), 1 x M3 x 12 into the deck
- **frame_cable_anchor_2**: As modelled, bottom face on the bed. cable-tie anchor (strain relief), 1 x M3 x 12 into the deck
- **drum_hand_lever**: As modelled, bottom face on the bed. Hand lever on the drum hex boss (fallback: swing the N20 out first)
- **reel_spacer_1**: Rotated: the part's -x axis points up. Spacer tube between P1 and P2 (M3 through)
- **reel_spacer_2**: Rotated: the part's -x axis points up. Spacer tube between P1 and P2 (M3 through)
- **reel_spacer_3**: Rotated: the part's -x axis points up. Spacer tube between P1 and P2 (M3 through)
- **drum_n20_strap**: As modelled, bottom face on the bed. End plate closing the N20 cradle, 2 x M3 x 8
- **drum_magnet_cap**: Rotated: the part's -z axis points up. AS5600 magnet cap on the spigot end (6 x 2.5 diametric or edge-on disc), M3 x 6 onto the flat
- **reel_t**: As modelled, bottom face on the bed. Thrust ring: the rocker pushes it onto the rear 608 inner race
- **frame_ebay_esp_clamp**: As modelled, bottom face on the bed. ESP32 hold-down over the module end, 2 x M3 x 8 into the cradle posts
- **sensors_sw_gap_lever**: Rotated: the part's +y axis points up. SW_GAP lever, t 1.4 mm, print on its side so layers run along the beam
- **sensors_sw_rail_low_lever**: Rotated: the part's +y axis points up. SW_RAIL_LOW lever, t 1.4 mm, print on its side so layers run along the beam
- **reel_sw_lever**: Rotated: the part's +y axis points up. SW_ARM lever: rides the cup gear's raised track (contact closed) and drops into its home notch (open). Print on its side
- **reel_bar_cap_1**: Rotated: the part's -y axis points up. Bar guide cap: closes the U guide over the bar. Print flat
- **reel_bar_cap_2**: Rotated: the part's -y axis points up. Bar guide cap: closes the U guide over the bar. Print flat
- **reel_sleeve_clip**: As modelled, bottom face on the bed. C-clip on the sleeve behind the bus gear hub
- **reel_c_clip**: As modelled, bottom face on the bed. C-clip behind G_c
- **drum_sw_lever_0**: As modelled, bottom face on the bed. Code switch lever A: flexure, round nub, M3 x 6 contact screw
- **drum_sw_lever_1**: As modelled, bottom face on the bed. Code switch lever B: flexure, round nub, M3 x 6 contact screw
- **drum_sw_lever_2**: As modelled, bottom face on the bed. Code switch lever C: flexure, round nub, M3 x 6 contact screw
- **sensors_as5600_strip_top**: Rotated: the part's +y axis points up. AS5600 clamp strip on the board edge over the pegs, M3 from the strip front into a nut in the carrier back
- **sensors_as5600_strip_bot**: Rotated: the part's +y axis points up. AS5600 clamp strip on the board edge over the pegs, M3 from the strip front into a nut in the carrier back
- **drum_index_lever**: As modelled, bottom face on the bed. SW_INDEX lever on the 6-bump coupler cam (D12 fallback encoder)
- **launch_sw_seated**: Rotated: the part's +y axis points up. SW_SEATED printed flex lever on the left rail lip, at rest (prints on its side): beam 0.8 thick, contact gap 0.50 (one screw turn), pad pretravel 0.70 + overtravel 0.25, peak strain 0.10 % (limit 0.8 %)
- **launch_sw_home**: Rotated: the part's +y axis points up. SW_HOME printed flex lever on the right rail lip, at rest (prints on its side): beam 0.8 thick, contact gap 0.50 (one screw turn), pad pretravel 0.70 + overtravel 0.25, peak strain 0.10 % (limit 0.8 %)
- **launch_muzzle_roller**: As modelled, bottom face on the bed. Lip roller at the carriage front: the tether bends down over it in tow and retrieval (groove r 6 for the 1 mm line), 693ZZ inside
- **launch_pulley_top**: As modelled, bottom face on the bed. Rail-rear tether pulley (D50, the line runs under it), groove r 6, 693ZZ inside
- **reel_cs_clip**: As modelled, bottom face on the bed. C-clip behind the C gear
- **launch_gear_washer**: As modelled, bottom face on the bed. Spacer washer: big gear hub to the left cheek
- **launch_aim_drag_pad**: As modelled, bottom face on the bed. Flexure drag pad: cantilever finger t 2, tip bump 0.45 into the sleeve d20 (strain 0.43 %, about 2.3 N), root block pushed axially into the arm hub pocket
- **launch_gear_clip**: As modelled, bottom face on the bed. C clip on the big gear pin groove
- **reel_cup_clip**: As modelled, bottom face on the bed. your v7 C-clip on the cup shaft neck in front of the cup
- **launch_rail_splice_l**: As modelled, bottom face on the bed. Top splice strap over the front rail joint (4 x M3 x 10 self tap)
- **launch_rail_splice_r**: As modelled, bottom face on the bed. Top splice strap over the front rail joint (4 x M3 x 10 self tap)
- **launch_drive_washer**: As modelled, bottom face on the bed. Spacer washer: drive gear hub to the left cheek
- **drum_shear_pin**: Rotated: the part's -z axis points up. Torque limiter shear pin d4 (about 5 N m), prints lying; print 6, 5 are spares
- **reel_k_clip**: As modelled, bottom face on the bed. C-clip holding the cup gear on the cup shaft
- **reel_k_clip2**: As modelled, bottom face on the bed. C-clip in front of the riser gear
- **reel_kc_clip**: As modelled, bottom face on the bed. C-clip behind P2
- **launch_aim_drag_shim**: As modelled, bottom face on the bed. Preload shim behind the drag pad root block (nominal; print up to 0.25 thicker for more drag, strain stays under 0.7 %)
- **launch_pulley_top_washer_l**: Rotated: the part's -z axis points up. Printed top-hat thrust washer between fork plate and 693ZZ inner race
- **launch_pulley_top_washer_r**: Rotated: the part's -z axis points up. Printed top-hat thrust washer between fork plate and 693ZZ inner race
- **launch_aim_idler_clip**: As modelled, bottom face on the bed. Printed C clip on the arm pin, holds the idler
- **launch_aim_crankpin_clip**: As modelled, bottom face on the bed. Printed C clip on the crank pin, inboard of the conrod
- **launch_aim_lugpin_clip**: As modelled, bottom face on the bed. Printed C clip on the lug pin, outboard of the conrod
- **reel_s_clip**: As modelled, bottom face on the bed. C-clip holding the reel gear
- **launch_seat_clip**: Rotated: the part's -z axis points up. Head cap on the plunger pin (rests on the yoke block)
- **launch_muzzle_washer_l**: Rotated: the part's -z axis points up. Lip roller thrust washer (0.9 thick, flange on the cheek side) between the bearing inner race and the cheek: put both in the roller bore, then drop roller and washers into the fork slot
- **launch_muzzle_washer_r**: Rotated: the part's -z axis points up. Lip roller thrust washer (0.9 thick, flange on the cheek side) between the bearing inner race and the cheek: put both in the roller bore, then drop roller and washers into the fork slot
- **frame_motor_adapter**: Rotated: the part's -z axis points up. puck adapter: slotted M6 holes (+-4 mm) for the motor bosses, rear lip with 8 M3 inserts for the rim screws; reprint when the motor is measured
- **launch_big_gear**: Rotated: the part's -z axis points up. Big gear m2.5: sector layer 27 of 40 teeth (rack, v10 release teeth) + full 40T layer (drive), SW_GAP cam bump, on the rail pin
- **reel_p1**: Rotated: the part's -x axis points up. Reel unit front plate P1 with the sprag #2 seat and the capstan bushing. Print front face down
- **drum_gear_reel**: As modelled, bottom face on the bed. REEL output gear m2 50T face 12 (D20), free on its sleeve, dog face toward the collar
- **drum_coupler**: As modelled, bottom face on the bed. Coupler: 5 N m shear pin limiter (D8), bus gear 50T m1.5 (D25), SW_INDEX cam, REEL journal, hex socket; prints hub end down, tree support under the bus gear ring
- **reel_icr**: Rotated: the part's -z axis points up. I_c m2 z58: idler from lane C to the capstan, sprag #2 pressed in its hub
- **reel_p2**: Rotated: the part's -x axis points up. Reel unit rear plate P2: cup shaft and lane K journals, I_k axle. Print flat
- **reel_ic**: As modelled, bottom face on the bed. REEL idler m2 z41: from the REEL gear to the C gear
- **reel_ikr**: As modelled, bottom face on the bed. I_k m1.5 z76: idler from lane K to the cup shaft
- **drum_shaft**: Rotated: the part's +y axis points up. Main shaft: hex 22 AF, d12 spigot into the launch sleeve; prints on a hex flat (support under the spigot)
- **reel_drum**: As modelled, bottom face on the bed. Capstan drum dia 40 x 40 (you v7), keyed on the tube. Print flange down
- **launch_sleeve**: Rotated: the part's -z axis points up. Launch sleeve d20: dog ring flange, integral key ribs (sprag #1, splitter sun), journals
- **drum_collar**: As modelled, bottom face on the bed. Dog collar: hex bore, 4 back-cut roofed dogs each face, fork groove (bridges over the lower dogs)
- **launch_aim_crank**: As modelled, bottom face on the bed. Worm wheel m2 z20 face 16 = crank gear, crank arm r30 and d8 crank pin in one part, two 608 inside
- **launch_drive_gear**: As modelled, bottom face on the bed. Drive gear m2.5 26T, sprag #1 inside on an integral key rib
- **drum_idler_gear**: As modelled, bottom face on the bed. Wrap idler output gear 42T m1.5 (D bore) to the cad-reel cup ring 24T: 7 cup turns
- **launch_aim_output**: As modelled, bottom face on the bed. Splitter output m1.5 z30 face 12 with its d8 countershaft (D flat)
- **reel_bus**: Rotated: the part's -z axis points up. Bus gear m1.5 z46 (free on the sleeve): driven by the drum's bus gear, drives the swing idler. Print face down
- **reel_lane_c**: As modelled, bottom face on the bed. Lane C (PPA-CF d12): the capstan drive along the deck to the reel unit. Print standing
- **launch_aim_worm**: As modelled, bottom face on the bed. Worm m2 pd24 single start (lead angle 4.8 deg, self-locking) + d8 shaft + bevel z15
- **reel_c**: As modelled, bottom face on the bed. Capstan tube C: key rib in the sprag and the drum, D flat for G_c. Print standing
- **reel_gc**: As modelled, bottom face on the bed. C gear m2 z22: driven by the REEL gear (50T) through the 41T idler
- **drum_dogring_launch**: Rotated: the part's -z axis points up. LAUNCH dog ring: 3 slots for the launch sleeve lugs, 3 x M3 from the sleeve side
- **launch_aim_sun**: As modelled, bottom face on the bed. Splitter sun m1.5 z30 face 12, keyed on the launch sleeve
- **launch_aim_lug**: Rotated: the part's +y axis points up. Lug bracket (PPA-CF), 2 x M3 into the rail wall, d8 lug pin at (u 115.2, w 0)
- **reel_ti**: As modelled, bottom face on the bed. Take-up idler m1.5 z34
- **drum_coupler_hub**: As modelled, bottom face on the bed. Coupler hub on the wiper shaft (bore parametric: WIPER), M8 nut inside, shear pin hole
- **reel_lane_k**: As modelled, bottom face on the bed. Lane K (PPA-CF d8): the cup drive along the deck to the reel unit. Print standing
- **launch_aim_conrod**: Rotated: the part's +y axis points up. Conrod 156 between pin centres (PPA-CF), printed C clips on both pins
- **reel_s**: Rotated: the part's -z axis points up. Reel shaft: 608 journals, head = clutch disk, D flat for the reel gear. Print head down
- **reel_hub**: As modelled, bottom face on the bed. Clutch hub: two 608s on the reel shaft, 40T teeth drive T2 (and the spool 1:1). Print rear face down
- **drum_axle**: Rotated: the part's -x axis points up. Fixed drum axle d10, pressed into brackets A and B
- **drum_rail**: Rotated: the part's -x axis points up. Shift rail d10, pressed into brackets A and B
- **reel_icr_axle**: As modelled, bottom face on the bed. I_c axle (PPA-CF d20, keyed): fixed in P1 (D flat), carries sprag #2's inner race
- **reel_lane_t**: As modelled, bottom face on the bed. Lane T (PPA-CF d8): the take-up drive along the deck to the spool. Print standing
- **reel_ik1**: As modelled, bottom face on the bed. Cup riser idler m1.5 z34 on its axle pin in the wall
- **reel_gk**: As modelled, bottom face on the bed. Cup gear m1.5 z24: driven by the drum's wrap idler; the raised track on its back holds SW_ARM closed, the notch at home lets it open
- **reel_gi**: As modelled, bottom face on the bed. Swing idler m1.5 z30: meshes the reel gear only on forward wiper turns
- **reel_ga**: As modelled, bottom face on the bed. G_a m2 z20 on lane C
- **reel_cs**: Rotated: the part's -z axis points up. Countershaft C (PPA-CF d16): bevel in front of the wall, wall bushing, 22T gear behind
- **reel_gt2**: As modelled, bottom face on the bed. T2 gear m1.5 z28: meshes the clutch hub 1:1
- **reel_ss**: As modelled, bottom face on the bed. Spool shaft (PPA-CF d8): 45T gear, bushing in the T bracket, 608s in both cheeks, the spool on its flat
- **reel_kc**: As modelled, bottom face on the bed. Rear cup shaft K': cup in front, G_k behind, journal in P2. Print standing
- **reel_gk2**: As modelled, bottom face on the bed. K2 riser gear m1.5 z30
- **reel_ik2**: As modelled, bottom face on the bed. Cup riser idler m1.5 z30 on its axle pin in the wall
- **reel_gk1**: As modelled, bottom face on the bed. Cup riser gear m1.5 z30 on the cup shaft in front of the wall (1:1 riser to K2)
- **reel_gc2**: As modelled, bottom face on the bed. G_c m2 z20 on the capstan tube
- **launch_aim_bevel30**: As modelled, bottom face on the bed. Bevel m1.5 z30 on the countershaft D flat, drives the z15 2:1
- **reel_sleeve**: Rotated: the part's -z axis points up. Stationary sleeve at the old capstan axis: c1 turns on it, the cup shaft inside. Print flange down
- **reel_bcx**: As modelled, bottom face on the bed. Lane C bevel m2 z20 (meshes the C bevel)
- **reel_bar**: As modelled, bottom face on the bed. Brake bar: cad-drum's track 2 cam pushes its nose, its left end turns the crank. Print flat
- **drum_idler**: As modelled, bottom face on the bed. Wrap idler shaft: pinion 10T m1.25 (locked at home by the drum lock arc), lock cam, two journals
- **reel_bc**: As modelled, bottom face on the bed. C bevel m2 z20 (1:1 into lane C)
- **launch_aim_idler**: As modelled, bottom face on the bed. Splitter idler m1.5 z18 face 12 on the arm pin
- **launch_aim_arm**: Rotated: the part's -z axis points up. Swing arm on the sleeve, dragged by the printed PLA flexure pad in its hub; printed idler pin with a printed C clip groove
- **reel_rocker**: As modelled, bottom face on the bed. Brake rocker: flexible PPA-CF lever = clutch spring, pushed by the crank. Print flat
- **reel_hub_flange**: As modelled, bottom face on the bed. Friction disc: keeps the front 608 in, carries the clutch friction ring. Print flat
- **reel_k**: Rotated: the part's -z axis points up. Cup shaft K: through the sleeve, cup gear behind the wall, riser gear in front. Print standing
- **reel_swing_arm**: As modelled, bottom face on the bed. Swing arm: rides on the bus gear hub, carries the idler into mesh on forward wiper turns. Print flat
- **launch_gear_pin**: Rotated: the part's -x axis points up. Snap pin d10 for the big gear, C clip; prints lying on its flat
- **reel_gr**: As modelled, bottom face on the bed. Reel gear m1.5 z20: turns the clutch disk 2.5 x wiper speed
- **reel_ga2**: As modelled, bottom face on the bed. G_a' m1.5 z20 on lane K
- **reel_gkc**: As modelled, bottom face on the bed. G_k m1.5 z20 on the cup shaft K'
- **reel_bk2**: As modelled, bottom face on the bed. K bevel m1.5 z18 on K2 (1:1 into lane K)
- **reel_bkx**: As modelled, bottom face on the bed. Lane K bevel m1.5 z18 (meshes the K2 bevel)
- **reel_gt3**: As modelled, bottom face on the bed. T3 gear m1.5 z16
- **reel_gs**: As modelled, bottom face on the bed. Spool shaft gear m1.5 z16
- **reel_t2**: Rotated: the part's -z axis points up. T2 stub (PPA-CF d8): wall bushing, 40T gear and the T bevel
- **reel_crank**: Rotated: the part's -y axis points up. Brake bell crank: the bar turns it, arm B pushes the rocker leg. Print on its flat side
- **reel_ic_axle**: As modelled, bottom face on the bed. REEL idler axle pin (PPA-CF d8): pressed into the wall from behind, head behind the idler
- **reel_k2**: Rotated: the part's -z axis points up. K2 stub (PPA-CF d8): wall bushing, riser gear and the K bevel
- **reel_bt2**: As modelled, bottom face on the bed. T bevel m1 z20 on T2 (1:1 into lane T)
- **reel_btx**: As modelled, bottom face on the bed. Lane T front bevel m1 z20 (meshes the T2 bevel)
- **reel_bt3x**: As modelled, bottom face on the bed. Lane T rear bevel m1 z20 (meshes T3 in front of its axis)
- **reel_bt3**: As modelled, bottom face on the bed. T3 bevel m1 z20
- **reel_ik1_axle**: As modelled, bottom face on the bed. Idler axle pin (PPA-CF d8): pressed into the wall from the front, head in front of the idler
- **reel_ik2_axle**: As modelled, bottom face on the bed. Idler axle pin (PPA-CF d8): pressed into the wall from the front, head in front of the idler
- **reel_t3**: As modelled, bottom face on the bed. T3 stub (PPA-CF d8): rear T bevel and the 45T gear
- **launch_yoke_peg_l**: Rotated: the part's +x axis points up. Spring peg on the yoke arm (printed PPA-CF lying down, or 8 mm steel rod 20 long): pressed into the blind d8.1 hole from below up to its end (a drop of CA if it is loose), the spring hook sits on the 6 mm below the boss (held at w 60 by the spring line); ends deburred
- **launch_yoke_peg_r**: Rotated: the part's +x axis points up. Spring peg on the yoke arm (printed PPA-CF lying down, or 8 mm steel rod 20 long): pressed into the blind d8.1 hole from below up to its end (a drop of CA if it is loose), the spring hook sits on the 6 mm below the boss (held at w 60 by the spring line); ends deburred
- **reel_ti_axle**: As modelled, bottom face on the bed. Take-up idler axle pin (PPA-CF d8): pressed into the T bracket, head on the inboard side of the idler
- **launch_seat_plunger**: As modelled, bottom face on the bed. SW_SEATED plunger: foot pad + stem with a 45 deg chamfer, clip groove on top
- **drum_reel_washer**: As modelled, bottom face on the bed. REEL gear retaining washer on the coupler journal end, 2 x M3 x 6
- **reel_ikr_axle**: As modelled, bottom face on the bed. I_k axle pin (PPA-CF d8): pressed into P2, head in front of the idler
- **drum_n20_pinion**: As modelled, bottom face on the bed. N20 pinion 10T m0.8, D bore pressed on the N20 shaft
- **launch_seat_pushrod**: Rotated: the part's -z axis points up. SW_SEATED pushrod d3.2 with the stem slot
- **reel_crank_washer**: As modelled, bottom face on the bed. Printed washer: keeps the crank on its boss

#### Plates

| plate | material | objects | mass g | time h |
|---|---|---|---|---|
| plate_1_PLA.3mf | PLA | 3: launch_carriage, launch_guard_r_b2, sensors_as5600_carrier | 94 | 2.6 |
| plate_2_PLA.3mf | PLA | 4: frame_deck_3, launch_guard_l_b1, launch_guard_r_b1, sensors_as5600_strip_bot | 312 | 8.1 |
| plate_3_PLA.3mf | PLA | 15: drum_magnet_cap, drum_switch_block, frame_cheek_r, launch_gear_clip, launch_gear_washer, launch_muzzle_roller, launch_pulley_top, reel_c_clip, reel_cup_clip, reel_p1_leg, reel_p2_leg, reel_post_t, reel_t, reel_tab_c, reel_tab_k | 300 | 8.3 |
| plate_4_PLA.3mf | PLA | 1: frame_deck_1 | 290 | 7.3 |
| plate_5_PLA.3mf | PLA | 3: drum_sw_lever_2, frame_deck_4, reel_cheek_i | 353 | 8.9 |
| plate_6_PLA.3mf | PLA | 2: frame_deck_2, reel_cheek_o | 343 | 8.7 |
| plate_7_PLA.3mf | PLA | 13: drum_dog_post, drum_drum_a, frame_rc832_holder, launch_aim_crankpin_clip, launch_aim_idler_clip, launch_aim_lugpin_clip, launch_rail_front, launch_rail_splice_l, launch_rail_splice_r, reel_cs_clip, reel_s_clip, reel_sw_bracket, reel_wall | 626 | 17.1 |
| plate_8_PLA.3mf | PLA | 19: drum_index_lever, drum_n20_cradle, drum_shear_pin__c1, drum_shear_pin__c2, drum_shear_pin__c3, drum_shear_pin__c4, drum_shear_pin__c5, drum_shear_pin__c6, frame_camera_mount, frame_ebay, frame_ebay_esp_clamp, frame_guard_front, launch_muzzle_washer_l, launch_muzzle_washer_r, launch_rail_rear, launch_seat_clip, reel_k_clip, reel_k_clip2, reel_kc_clip | 540 | 15.1 |
| plate_9_PLA.3mf | PLA | 8: drum_bracket_a, drum_sw_lever_0, drum_sw_lever_1, frame_ebay_lid, launch_aim_housing, launch_carriage_yoke, reel_t_bracket, sensors_as5600_strip_top | 379 | 10.7 |
| plate_10_PLA.3mf | PLA | 10: drum_bracket_b, drum_fork, drum_hand_lever, launch_stop_frame_l, launch_stop_frame_r, launch_stop_spring_l, launch_sw_home, launch_sw_seated, reel_sleeve_clip, reel_spool | 239 | 6.5 |
| plate_11_PLA.3mf | PLA | 23: drum_bracket_idler, drum_bracket_idler2, drum_drum_b, drum_index_block, frame_cable_anchor_1, frame_cable_anchor_2, frame_guard_hood, frame_motor_leg, launch_aim_drag_pad, launch_aim_drag_shim, launch_guard_l_b2, launch_pulley_top_washer_l, launch_pulley_top_washer_r, launch_rail_mid, launch_stop_spring_r, reel_bar_cap_1, reel_bar_cap_2, reel_spacer_1, reel_spacer_2, reel_spacer_3, reel_sw_lever, sensors_sw_gap_lever, sensors_sw_rail_low_lever | 561 | 15.3 |
| plate_12_PLA.3mf | PLA | 11: drum_n20_strap, frame_can_stay, launch_aim_cap, launch_drive_washer, launch_guard_l_c, launch_guard_r_c, reel_cup, reel_sw_base, sensors_sw_gap, sensors_sw_rail_low, sensors_sw_rail_low_bracket | 101 | 3.0 |
| plate_13_PLA.3mf | PLA | 1: frame_deck_ext | 340 | 8.5 |
| plate_14_PLA.3mf | PLA | 1: launch_guard_l_a | 65 | 1.9 |
| plate_15_PLA.3mf | PLA | 1: launch_guard_r_a | 65 | 1.9 |
| plate_16_PPA-CF.3mf | PPA-CF | 8: drum_shaft, frame_motor_adapter, launch_aim_arm, launch_gear_pin, reel_drum, reel_gk, reel_gt2, reel_hub | 436 | 19.7 |
| plate_17_PPA-CF.3mf | PPA-CF | 7: drum_coupler, drum_reel_washer, launch_drive_gear, reel_bus, reel_ik1, reel_p1, reel_ti | 285 | 13.1 |
| plate_18_PPA-CF.3mf | PPA-CF | 16: drum_dogring_launch, drum_idler_gear, launch_aim_conrod, launch_aim_lug, launch_seat_plunger, launch_sleeve, launch_yoke_peg_l, launch_yoke_peg_r, reel_crank_washer, reel_ic, reel_lane_k, reel_lane_t, reel_p2, reel_s, reel_ss, reel_t2 | 337 | 16.6 |
| plate_19_PPA-CF.3mf | PPA-CF | 11: drum_axle, drum_gear_reel, launch_big_gear, reel_ic_axle, reel_icr, reel_ik1_axle, reel_ik2_axle, reel_ikr, reel_ikr_axle, reel_lane_c, reel_ti_axle | 466 | 21.9 |
| plate_20_PPA-CF.3mf | PPA-CF | 17: drum_collar, drum_rail, launch_aim_bevel30, launch_aim_crank, launch_aim_output, launch_aim_sun, reel_bar, reel_bcx, reel_ga, reel_gc, reel_gi, reel_gk1, reel_gk2, reel_hub_flange, reel_ik2, reel_rocker, reel_swing_arm | 249 | 11.5 |
| plate_21_PPA-CF.3mf | PPA-CF | 28: drum_coupler_hub, drum_idler, drum_n20_pinion, launch_aim_idler, launch_aim_worm, launch_seat_pushrod, reel_bc, reel_bk2, reel_bkx, reel_bt2, reel_bt3, reel_bt3x, reel_btx, reel_c, reel_crank, reel_cs, reel_ga2, reel_gc2, reel_gkc, reel_gr, reel_gs, reel_gt3, reel_icr_axle, reel_k, reel_k2, reel_kc, reel_sleeve, reel_t3 | 168 | 8.2 |

#### Totals on the plates

- PLA: 115 objects on 15 plates, 4609 g, about 1545.2 m of 1.75 mm filament, 123.9 h
- PPA-CF: 87 objects on 6 plates, 1943 g, about 646.1 m of 1.75 mm filament, 90.9 h

#### Recommended settings

##### PLA
- 0.4 mm nozzle, 0.2 mm layers
- 4 walls, 5 top and 5 bottom layers
- 40 % gyroid infill
- Nozzle 220 C, bed 55 to 60 C, textured PEI plate
- Door open or top vented

##### PPA-CF
- Hardened steel nozzle (0.4 or 0.6 mm), never a brass nozzle
- 0.2 mm layers
- 6 walls, 6 top and 6 bottom layers
- 60 % gyroid infill
- Dry the filament first (80 C for 8 h or more) and print from a dry box
- Enclosure closed, chamber heated if the printer can
- Nozzle 290 to 320 C, bed 100 to 110 C (check the spool label)


Base plates:

- `base/out/base/pack/plates/plate_10_PLA.3mf`
- `base/out/base/pack/plates/plate_11_PLA.3mf`
- `base/out/base/pack/plates/plate_12_PLA.3mf`
- `base/out/base/pack/plates/plate_13_PLA.3mf`
- `base/out/base/pack/plates/plate_14_PLA.3mf`
- `base/out/base/pack/plates/plate_15_PLA.3mf`
- `base/out/base/pack/plates/plate_16_PPA-CF.3mf`
- `base/out/base/pack/plates/plate_17_PPA-CF.3mf`
- `base/out/base/pack/plates/plate_18_PPA-CF.3mf`
- `base/out/base/pack/plates/plate_19_PPA-CF.3mf`
- `base/out/base/pack/plates/plate_1_PLA.3mf`
- `base/out/base/pack/plates/plate_20_PPA-CF.3mf`
- `base/out/base/pack/plates/plate_21_PPA-CF.3mf`
- `base/out/base/pack/plates/plate_2_PLA.3mf`
- `base/out/base/pack/plates/plate_3_PLA.3mf`
- `base/out/base/pack/plates/plate_4_PLA.3mf`
- `base/out/base/pack/plates/plate_5_PLA.3mf`
- `base/out/base/pack/plates/plate_6_PLA.3mf`
- `base/out/base/pack/plates/plate_7_PLA.3mf`
- `base/out/base/pack/plates/plate_8_PLA.3mf`
- `base/out/base/pack/plates/plate_9_PLA.3mf`


Before printing the base:

1. The wiper and spring numbers are in params.py, and the D51 base pipeline (`bash run_all.sh d51 out/d51` in
   `base/`) and the physics were re-run (section 14, "After you measure"); the audit reads CLEAN.
2. Print one test part from the pack in PPA-CF and check the 693ZZ drops into the reel idler's seat with a firm thumb press, and an
   M3 heat-set insert sets straight. Keep hole compensation at 0 for base parts: base fits are
   tuned in the CAD through the coupons, not in the slicer.
3. PPA-CF: as in the PPA-CF paragraph and the settings table at the top of this section.

# 5. Base assembly

The D51 assembly steps come from the base pipeline: every step is generated from the same model that passed the
collision audit, with a picture per step. They are in the D51 build sheet `base/out/d51/guide.pdf` (attached as an
appendix at the end of this guide), which also has the parts list, the print list and a labelled page on how the
reel works.


> NOT IN THE REPO YET: `base/out/d51/guide.pdf` (written by cad-infra (assembly pipeline)). Re-run `python3 docs/build/make_guide.py` after it lands and this section fills in.


General rules for the base:

- Heat-set inserts: soldering iron with the insert tip, about 220 C in PLA and about 280 C in the PPA-CF motor
  puck; press straight in, let it cool before loading.
- Bearings: press in square with a flat block, never hammer on the inner race.
- Keyed shafts: check the key slides in the sprag (CSK20PP) keyway by hand before final assembly. Check each sprag's
  free direction before it goes in (the build sheet says which way).
- Flats on the 8 mm rods: file a 0.5 mm flat as long as the build sheet says; the printed gears' D bores slide onto
  it. A drop of thin CA on the flat fixes a gear.
- Turn every train by hand (battery unplugged) after each step: it must turn without binding before the next step.
- Leave the springs off until test stage 5 (section 12).
- Motor puck: bolt the wiper motor to the puck adapter on the bench first (M6 bolts through the puck slots), then
  feed the puck into the motor plate window from behind and fit M3 x 12 from the front into the lip inserts.
- Coupler: coupler hub onto the wiper shaft (flats in line), the M8 nut on the thread, then the outer coupler over
  the hub and a printed shear pin through both.
- The winch goes in a fixed order (the build sheet steps): the idler on its pin in the drive bracket first; the drum
  frame on the rail's rear block; the drum and the collar held between the cheeks while the shaft is pushed in from
  the far side (turn the shaft so the collar screws on); the bushing ring and the finger; the drum gear last, once the
  rail is on the base, in mesh with the idler. Check by hand: backward the collar walks into the drum's teeth and the
  drum winds; forward it walks out and the drum stands.
- The line: tie it through the drum core before the drum goes in. On the rail it runs straight from the top of the
  drum through the yoke post hole and the pusher hole to the tail tie: nothing to thread round.
- Wires: leave a 150 mm loop at the rail for SW_SEATED and SW_HOME. Never route a wire across a moving part (the lane
  and the winch gears turn whenever the wiper turns).
- Contacts: set each gap by turning the screw (MEASURE_LIST G12).

# 6. Dart build

The dart is the KEDGE v37. It is built from three documents:

- **KEDGE v37 run sheet** (`kedge/pack_v37/KEDGE_v37_run_sheet.pdf`, a separate PDF: print it alongside this guide): the fit
  coupon, printing, every assembly step in order, taking it apart, the wire cut list, first power-up, motor direction
  test.
- **`docs/build/ELECTRONICS_BUILD.md`** (also as PDF): soldering skills, the pad to pad wiring table, a meter check
  after every group of wires, flashing, first power-on, bench tests with pass numbers, charging, troubleshooting. Its
  section 4 is the dart.
- **`firmware/dart/BENCH_TEST.md`** (below): the bench checks for the firmware.

LEFT is your left when the dart's NOSE POINTS AT YOU. "Seen from the LEFT" means the nose is on your right.

## Order of work

1. Print the two coupon plates (0 in PLA, 0b in TPU) and find your notch numbers (run sheet section 1). The motor gauge
   first: it says whether the two right-angle motors fit.
2. PLA fit test (plates T and U, plate D in TPU): put the whole dart together once without electronics.
3. Flash the bare XIAO (section 8.2 of this guide), set the MP1584 to 5.04 V, prepare the motors.
4. Wire both decks on the bench as one piece (electronics guide, steps D6 to D10), with the meter checks.
5. The frame: inserts, contacts, motors, cells, sockets (run sheet section 4), then both decks slide in from the tail and the
   last joints are made.
6. First power-up and the motor direction test, with nothing on the motor shafts.
7. Couplers, pods, leg, covers, line, nose (run sheet section 4).
8. `BENCH_TEST.md` (below), then the pull test of the line and the drill bite test (run sheet section 9).

Power loop plug OUT before any wire moves, before USB goes in, and whenever the dart is not being tested.

## Dart wiring (pin map)


*From `firmware/dart/WIRING.md`:*

### KEDGE dart wiring (firmware v4.5, dart v37)

This sheet is the pin map and the checks. The soldering itself, joint by joint with a picture of every pad, is in
`docs/build/ELECTRONICS_BUILD.md` section 4. The wire list is `kedge/pack_v37/wire_cut_list.csv` (48 wires); the wire
numbers below are its numbers.

**LEFT is your left when the NOSE POINTS AT YOU.** "Seen from the LEFT" = the nose is on your right.

#### Rules for every step

1. **Battery unplugged.** Pull the power loop plug (the ON switch in the tail) before you touch any wire, and leave it
   out until the step says so. The first XIAO died from wiring with the battery live.
2. USB unplugged while you solder. Never have USB and the power loop plug in at the same time.
3. Heat shrink on before you solder, not after. Keep the iron off the PLA.
4. After each solder joint, tug the wire gently. It must not move.

#### Pins

Pin map (firmware v4.5, dart v37):

| XIAO pin | Goes to | What it drives |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 (wires 33, 34) | deploy motor: swings both drill pods |
| D2 / D3 | DRV#1 BIN1 / BIN2 (35, 36) | righting leg motor (the web page and the code still call this channel "kick") |
| D8 / D9 | DRV#2 AIN1 / AIN2 (37, 38) | both drill motors together |
| D6 / D7 | nothing | (no foot on this dart; DRV#2 B stays empty) |
| D4 / D5 | INA219 + BNO085 SDA / SCL (29 to 32) | the two sensors |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN (23 to 26) | logic power |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

What the boards are: XIAO = the thumbnail-sized board with the USB-C socket (the computer). DRV#1 and DRV#2 = the two
small motor driver boards (DRV8833). INA219 = the current sensor, the board with one large resistor. BNO085 = the tilt
and motion sensor. MP1584 = the small 5 V supply board with a tiny brass screw. VTX = the video transmitter.

Motors to drivers:

| Driver pad | Wire | Goes to |
|---|---|---|
| DRV#1 AOUT1 / AOUT2 | 39 / 40 | deploy motor red / black |
| DRV#1 BOUT1 / BOUT2 | 41 / 42 | leg motor red / black |
| DRV#2 AOUT1 | 43 and 45 | RIGHT drill red **and** LEFT drill black |
| DRV#2 AOUT2 | 44 and 46 | RIGHT drill black **and** LEFT drill red |

- **The LEFT drill is swapped on purpose**, so the two screws turn opposite ways.
- **Pad names on the driver boards** (Pololu 2130 layout, parts side up, counted from the end with the two SQUARE pads):
  logic row GND, VMM, BIN1, BIN2, AIN2, AIN1, SLP, FLT; motor row GND, **VIN**, BOUT1, BOUT2, AOUT2, AOUT1, AISEN, BISEN.
  **VIN is the motor supply** (these sheets call it VM). In the dart the square end points to the tail and the logic row
  is on the left. A purple generic board prints other names: VCC = VM, EEP = SLP, IN1 to IN4 = AIN1, AIN2, BIN1, BIN2,
  OUT1 to OUT4 = AOUT1, AOUT2, BOUT1, BOUT2.
- FLT (or ULT) and VMM stay empty. On the BNO085 only VIN, GND, SDA and SCL are used.

#### Power path

- Cells and BMS, then the power loop plug (2-pin socket at the tail face, left: the ON switch), then the MP1584 IN+ pad
  and the INA219 VIN+ pad (wires 8, 9), INA219 VIN- to DRV#1 VM (10) and on to DRV#2 VM (11). The INA219 therefore reads
  motor current only.
- MP1584 set to **5.04 V before anything is connected to it**. Its OUT+ goes through the Schottky diode (stripe toward
  the XIAO) to the XIAO 5V pad (15, 16).
- **The capacitor (470 to 1000 uF) sits on the XIAO's side of the diode**, XIAO 5V to GND (47, 48; the striped leg is
  minus), not across the MP1584 output: it keeps the XIAO running through a short break in the battery contact.
- 3-pin charge socket at the tail face, right: bench only, its pins are the bare cells.
- **INA219 marking.** The large resistor must read **R100** (0.1 ohm). R010 or R050 makes every current read 10 or 2
  times too low, and the motor stops would never trip: do not fit such a board.

**Step B6. Battery unplugged. Find the SLP pad** (before wires 23 and 24). On each motor driver find the pad named SLP,
nSLEEP or EEP. Meter on **ohms** (beep mode only catches a dead short): that pad to VM. **Under 50 ohms means it is tied
to the motor supply on this board: do not connect 3V3 to it.** On the Pololu layout the board pulls SLP up through a
large resistor, which is fine; there wires 23 and 24 may also be left out. On a generic board with a solder bridge from
SLP to VCC, open the bridge first.

#### Meter checks before the first power

Battery unplugged, USB unplugged. Meter on beep:

- DRV#2 AOUT1 beeps to the RIGHT drill red and to the LEFT drill black. AOUT2 to the RIGHT drill black and LEFT drill red.
- DRV#1 AOUT1 / AOUT2 beep to the deploy motor red / black, BOUT1 / BOUT2 to the leg motor red / black.
- No beep between any AOUT pad and any BOUT pad. No beep between XIAO pins next to each other.
- DRV#2 BOUT1, BOUT2 and XIAO D6, D7 beep to nothing.
- DRV#1 GND beeps to DRV#2 GND and to the MP1584 IN- pad. DRV#1 VM beeps to DRV#2 VM.
- VM to GND, 5V to GND, 3V3 to GND: a short chirp is a capacitor charging and is fine. A steady beep is a short: find it
  before power.
- Meter on ohms: AOUT1 to AOUT2 and BOUT1 to BOUT2 read a few ohms or more (the motor), never 0.0.

#### Optional: video power switch (firmware v4.1, skip it on the first build)

Camera and VTX use about two thirds of the battery while the dart waits. With this switch the Jetson (or the web page
buttons `video on` / `video off`) can turn them off between shots; the firmware also turns them off when the battery
is critical and back on when the dart is armed. Without the switch nothing changes: the video is always on and the
firmware's D10 output drives nothing.

Parts: one AO3400A N-channel MOSFET (SOT-23; on a small SOT-23 adapter board it is much easier to solder), one 100 ohm
and one 100 k resistor (1/8 W or 0603), heat shrink.

**Step V1. Battery unplugged, USB unplugged.** Find wire 19 (MP1584 OUT- to VTX GND). Cut it about 30 mm from the VTX.
**Step V2. Battery unplugged.** Solder the MP1584 end of wire 19 to the MOSFET **S** (source) pin, the VTX end to the
**D** (drain) pin. Solder the 100 k resistor from **G** (gate) to **S**.
**Step V3. Battery unplugged.** Cut a white wire (28 AWG, 120 mm). Solder the 100 ohm resistor to the gate, the wire
to the other end of that resistor, and the wire's far end to **XIAO D10**. Heat shrink over everything, nothing bare.
Tape the heat-shrunk MOSFET beside the VTX. No place is modelled for it.

**Step V4. Battery unplugged. Meter on beep:** VTX GND must **not** beep to XIAO GND (the switch is the only path);
MOSFET S must beep to XIAO GND. If VTX GND beeps to XIAO GND, something else (a screw, a shield, the camera ground) joins
them: find it, or the switch does nothing (no harm, just always on).
**Step V5.** Antenna on the VTX, then power on: the page shows `video on` and the RC832 shows a picture. Press
`video off`: the picture goes. Press `video on`: it comes back within about 2 s.

#### Power-on check

1. **Battery unplugged.** Nothing on the motor shafts yet, or everything free to turn and nothing touching the drills.
2. USB only, power loop plug out: flash the firmware (README.md). Serial Monitor at 115200. Type `z`: expect `0x40` and
   `0x4a` (or `0x4b`).
3. Antenna on the VTX (it can burn out without one). Unplug USB. Insert the power loop plug. Nothing moves, nothing gets
   warm. Join WiFi `KEDGE`.
4. Open `http://192.168.4.1`. The status must show `IDLE`, `INA219 ok`, `BNO085 ok`, rail about 7 to 8.4 V, and
   `battery ok` (charge the cells if it says `low` or `critical`).
5. Go on with BENCH_TEST.md.

#### Drill direction check

(BENCH_TEST.md step 4.) Hold "drills in" (key `3`) and look at each screw from its motor end toward its tip: the **LEFT
screw turns anticlockwise, the RIGHT screw clockwise**. Then both pull themselves into the ground. Each motor drives its
screw directly, so the screw turns the way its motor does.

- Both wrong: battery unplugged, swap the two thin wires at DRV#2 AIN1 and AIN2 (37, 38). Check again.
- Only one wrong: battery unplugged, swap that drill's own two wires at AOUT1 / AOUT2.

The other two motors, seen from the LEFT: key `1` turns the deploy stub **anticlockwise** (the drills swing down), key
`2` turns the leg stub **clockwise** (the leg lifts off the tail and goes over the nose). Wrong way round: battery
unplugged, swap that motor's two wires at its driver (39 / 40, or 41 / 42). Always fix a direction in the wiring, never by
changing a sign in the firmware.

#### Why these pins (for whoever changes them)

- D0 to D3, D8, D9 (GPIO1 to 4, 7, 8) float at reset and the DRV8833 inputs have their own pull-downs, so the motors stay
  off while the XIAO boots or is being flashed.
- D6 / D7 are GPIO43 / 44, the chip's own serial port: it prints its boot text there for about 25 ms after every reset.
  Nothing is wired there. It is also why the sketch refuses to compile with "USB CDC On Boot" disabled.
- D10 (GPIO9) is quiet at boot.



![Dart wiring (numbers match the cut list). To zoom in, open docs/build/electronics/dart_v37.svg on a screen.](electronics/dart_v37.png)


### Dart wire cut list


*From `kedge/pack_v37/wire_cut_list.csv`:*

| # | from | to | colour | gauge | cut length mm | note | route |
|---|---|---|---|---|---|---|---|
| 1 | Front spring (B-, cell 1 base) | BMS B- | black | 22 AWG | 35 | solder to the spring tab before the cells go in; out the front bulkhead's left window to the BMS's front end | sprg > win_fL > bms_f |
| 2 | BM strip tab (between the cells) | BMS BM | white | 26 AWG | 40 | solder before the cells go in; the tab sits 0.4 under the cell tops | mid > mid_s > bms_r |
| 3 | Rear plate (B+, cell 2 button) | BMS B+ | red | 22 AWG | 70 | out the rear bulkhead's left window, forward beside cell 2 | plate > win_rL > bms_r |
| 4 | BMS B- | Charge socket pin 1 (JST-XH 3-pin, right, tail face) | black | 26 AWG | 155 | balance charge; behind the rear bulkhead to the right header | bms_r > win_rL > sockR |
| 5 | BMS BM | Charge socket pin 2 (JST-XH 3-pin, right, tail face) | white | 26 AWG | 90 |  | bms_r > win_rL > sockR |
| 6 | BMS B+ | Charge socket pin 3 (JST-XH 3-pin, right, tail face) | red | 26 AWG | 90 |  | bms_r > win_rL > sockR |
| 7 | BMS P+ | Power loop socket pin 1 (JST-XH 2-pin, left, tail face) | red | 22 AWG | 80 | the shorting plug is the ON switch | bms_r > win_rL > sockL |
| 8 | Power loop socket pin 2 | MP1584 IN+ | red | 22 AWG | 175 | round behind the rear bulkhead to the right, forward beside the cells, up over the front bulkhead | sockL > corR_r > corR_f > over_bh_R > mp |
| 9 | MP1584 IN+ (same pad) | INA219 VIN+ | red | 22 AWG | 120 | the buck taps before the shunt | mp > win_dL > ina |
| 10 | INA219 VIN- | DRV#1 VM (marked VIN) | red | 22 AWG | 65 | motor rail 6.0 to 8.4 V | ina > win_dL > drv1 |
| 11 | DRV#1 VM (marked VIN) | DRV#2 VM (marked VIN) | red | 22 AWG | 55 | deck 2 neighbours | drv1 > drv2 |
| 12 | BMS P- | MP1584 IN- | black | 22 AWG | 70 | main ground | bms_f > win_fL > over_bh_L > mp |
| 13 | MP1584 IN- (same pad) | DRV#1 GND | black | 22 AWG | 100 |  | mp > drv1 |
| 14 | DRV#1 GND | DRV#2 GND | black | 22 AWG | 50 |  | drv1 > drv2 |
| 15 | MP1584 OUT+ (5.04 V) | Schottky anode (diode stripe toward the XIAO) | orange | 24 AWG | 120 | set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink, at the XIAO end | mp > xiao_5v |
| 16 | Schottky cathode (stripe) | XIAO 5V | orange | 24 AWG | 30 | keep it short: the diode sits on the XIAO's 5V pad | xiao_5v > xiao_5v |
| 17 | MP1584 OUT- | XIAO GND | black | 24 AWG | 140 |  | mp > xiao_5v |
| 18 | MP1584 OUT+ | VTX 5V in | orange | 26 AWG | 90 | down through deck 2's left window | mp > win_dL > vtx |
| 19 | MP1584 OUT- | VTX GND | black | 26 AWG | 80 |  | mp > win_dL > vtx |
| 20 | VTX 5V in (same pad) | Camera + (red) | orange | 28 AWG | 115 | optional for the MVP: fit the camera, do not wire it yet; forward through the front bulkhead's right window, beside the carrier, through the camera hole | vtx > win_fR > side_fb_R > cam |
| 21 | VTX GND (same pad) | Camera - (black) | black | 28 AWG | 125 |  | vtx > win_fR > side_fb_R > cam |
| 22 | Camera video (yellow) | VTX video in | yellow | 28 AWG | 130 |  | vtx > win_fR > side_fb_R > cam |
| 23 | XIAO 3V3 | DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN) | red/white | 28 AWG | 105 | wakes the driver; meter check first (WIRING.md step B6) | xiao > drv1 |
| 24 | DRV#1 SLP | DRV#2 SLP | red/white | 28 AWG | 50 |  | drv1 > drv2 |
| 25 | XIAO 3V3 | INA219 VCC | red/white | 28 AWG | 90 |  | xiao > d2r_R > ina |
| 26 | INA219 VCC | BNO085 VIN | red/white | 28 AWG | 55 | deck 1 neighbours | ina > bno |
| 27 | XIAO GND | INA219 GND | black | 28 AWG | 75 |  | xiao > d2r_R > ina |
| 28 | INA219 GND | BNO085 GND | black | 28 AWG | 60 |  | ina > bno |
| 29 | XIAO D4 | INA219 SDA | blue | 28 AWG | 60 | I2C SDA | xiao > d2r_L > ina |
| 30 | INA219 SDA | BNO085 SDA | blue | 28 AWG | 55 |  | ina > bno |
| 31 | XIAO D5 | INA219 SCL | green | 28 AWG | 55 | I2C SCL | xiao > d2r_L > ina |
| 32 | INA219 SCL | BNO085 SCL | green | 28 AWG | 60 |  | ina > bno |
| 33 | XIAO D0 | DRV#1 AIN1 | purple | 28 AWG | 105 | deploy (along deck 2's left edge) | xiao > drv1 |
| 34 | XIAO D1 | DRV#1 AIN2 | grey | 28 AWG | 95 | deploy (along deck 2's left edge) | xiao > drv1 |
| 35 | XIAO D2 | DRV#1 BIN1 | purple | 28 AWG | 80 | righting leg (along deck 2's left edge) | xiao > drv1 |
| 36 | XIAO D3 | DRV#1 BIN2 | grey | 28 AWG | 90 | righting leg (along deck 2's left edge) | xiao > drv1 |
| 37 | XIAO D8 | DRV#2 AIN1 (only AIN1: NO bridge to BIN1) | purple | 28 AWG | 65 | drills | xiao > drv2 |
| 38 | XIAO D9 | DRV#2 AIN2 (only AIN2: NO bridge to BIN2) | grey | 28 AWG | 75 | drills | xiao > drv2 |
| 39 | DRV#1 AOUT1 | Deploy N20 + (red) | red | 28 AWG | 120 | v37: over the front bulkhead, down the right channel, across and down the lead passage behind the holder, forward under the cradle's front wall to the end-cap tabs (never across the belly hooks) | drv1 > edge_fR > over_bh_R > chan_R > pass_x > pass_dn > deploy_tabs |
| 40 | DRV#1 AOUT2 | Deploy N20 - (black) | black | 28 AWG | 150 |  | drv1 > edge_fR > over_bh_R > chan_R > pass_x > pass_dn > deploy_tabs |
| 41 | DRV#1 BOUT1 | Leg N20 + (red) | red | 28 AWG | 170 | v37: down the right channel, across and down the lead passage, in at the back of the holder's slot to the end-cap tabs (solder before the holder goes in; 40 mm slack) | drv1 > edge_fR > over_bh_R > chan_R > pass_x > carrier_slot > leg_tabs |
| 42 | DRV#1 BOUT2 | Leg N20 - (black) | black | 28 AWG | 195 |  | drv1 > edge_fR > over_bh_R > chan_R > pass_x > carrier_slot > leg_tabs |
| 43 | DRV#2 AOUT1 | Drill motor RIGHT + (red) | red | 26 AWG | 160 | deck 2's right edge forward, a service loop aft beside the boards (35 mm), out of the right rail's lead slot (x 60.5 to 61.5, z 13.5 to 15.9), into the arm's lead hole on the shoulder's top (silicone wire) | drv2 > run_R > loopa_R > loopb_R > slot_R > armx_R > term_R |
| 44 | DRV#2 AOUT2 | Drill motor RIGHT - (black) | black | 26 AWG | 225 |  | drv2 > run_R > loopa_R > loopb_R > slot_R > armx_R > term_R |
| 45 | DRV#2 AOUT1 (same pad as the RIGHT red) | Drill motor LEFT - (black)  SWAPPED | black | 26 AWG | 175 | reversed on purpose: the pair counter-rotates (left pod = left-hand auger, as v35) | drv2 > run_L > loopa_L > loopb_L > slot_L > armx_L > term_L |
| 46 | DRV#2 AOUT2 (same pad as the RIGHT black) | Drill motor LEFT + (red)  SWAPPED | red | 26 AWG | 180 |  | drv2 > run_L > loopa_L > loopb_L > slot_L > armx_L > term_L |
| 47 | Capacitor + (long leg, 470 to 1000 uF) | XIAO 5V (the Schottky's cathode side) | orange | 24 AWG | 145 | v36: on the XIAO side of the Schottky, so it holds the XIAO up through a cell-contact bounce; the can stands in the tail bay | cap > corR_r > win_dR > xiao_5v |
| 48 | Capacitor - (striped leg) | XIAO GND | black | 24 AWG | 155 |  | cap > corR_r > win_dR > xiao_5v |


## Dart bench tests


*From `firmware/dart/BENCH_TEST.md`:*

### KEDGE dart bench test (firmware v4.5, dart v37)

Goal: every motor turns the right way and stops on its own, both sensors work, the current limits are real numbers, the
dart rights itself from its back and its sides, and one full anchor and release runs on soil. About 1 hour.

The dart has three motor channels: the pods (they swing both drills down), the righting leg, and the two drills. Every
direction is set by the wiring, never in the firmware. LEFT is your left when the nose points at you; "seen from the
left" means the nose is on your right.

**First flash and first look: README.md "First flash", then come back here.**

When to run each part:

| Steps | When |
|---|---|
| 0 to 2, and the direction + free current parts of 3 to 6 | motors wired but nothing on their shafts (bench supply) |
| stall at the end stops in 3 to 6, the holding check 3b, then 7 to 10 | assembled: hull closed, leg and pods fitted (run sheet done) |
| 11, and 12 step 4 (camera picture) | after the Jetson, RC832 and capture card are set up (rover section) |

You need: charged 18350 cells (XTAR MC2), multimeter, phone or laptop on WiFi `KEDGE`, a stopwatch, a tray or bucket
of damp soil at least 10 cm deep, a folded towel, and this sheet to write numbers on.

Directions used below (firmware convention, +1 in `/status` `motors`):

| Key | Motor | Must do |
|---|---|---|
| `1` | pods (deploy) | the pods swing the drills **DOWN**, from lying back along the sides to pointing down and back, like tent pegs. Seen from the left the deploy stub turns **anticlockwise** |
| `2` | righting leg | the leg **lifts off the tail** (its pad leaves the tail top) and swings up **over the nose**. Seen from the left the leg stub turns **clockwise** |
| `3` | drills | the screws turn to **screw in**, seen from the motor end looking toward the tip: **left anticlockwise, right clockwise**. The motor drives the screw directly, so the screw turns the way its motor does |
| `4` / `$` | (none) | refused: `no foot on this dart`, nothing turns |

If a motor turns the wrong way: **battery unplugged**, swap that motor's two leads at its driver (pods: DRV#1 AOUT1 /
AOUT2, wires 39 / 40; leg: DRV#1 BOUT1 / BOUT2, wires 41 / 42; drills: see WIRING.md "Drill direction check"). Swapping
its two thin input wires (DRV#1 AIN1 / AIN2 or BIN1 / BIN2) does the same. Then check again. Never fix a direction by
changing a sign in the firmware.

**Before loading the dart into the launcher, and before every power-on with the battery:** drive the pods with `!`
until they stall at their fold stop, and the leg with `@` until it stalls in its groove (STOP after each). The firmware
counts the pods' and the leg's travel from where they are at power-on and takes that as folded. (Holding `!` until the
pods stop by themselves also tells it that they are folded.)

#### Power: bench supply or battery

The loose-motor steps (0 to 2, and the direction and free-current parts of 3 to 6) usually run before the cells and the
power loop socket are fitted. Then power comes from the **bench supply**: the spare MP1584 (#2) set to **8.0 V**, fed
by the 3S LiPo on XT60 lead #1 (10 A fuse), as in run sheet step 7.5.

- Connect it with the LiPo unplugged and the power loop plug out: bench MP1584 OUT+ to the dart's **MP1584 IN+** pad
  (the same point as INA219 VIN+), bench MP1584 OUT- to the dart's **MP1584 IN-** pad (the main ground). Use small clip
  leads, or two temporary wires soldered to those pads. Check the polarity twice: red to IN+, black to IN-.
- "Insert the power loop plug" below then means: plug the LiPo into the bench MP1584. "Pull the plug" means: unplug
  the LiPo. "The battery voltage" means: the bench supply voltage, metered at INA219 VIN+ to ground (about 8.0 V).
- **USB out** while the bench supply is connected, exactly as with the battery.
- The assembled steps (end-stop stalls in 3 to 6, then 7 to 10) use the real cells and the power loop plug.
- **Before the cells go in: LiPo unplugged, remove the bench leads** (unclip, or desolder the two temporary wires). Nothing of the bench supply may stay inside the hull.

#### Step 0. Set up

1. **Battery unplugged.** Wiring done and meter-checked (WIRING.md). Firmware flashed (README.md).
2. Loose motors on the bench, or the assembled dart (hull closed, run sheet done) with the leg and the pods free to
   swing, folded. Nothing near the augers. Fingers clear.
3. The u.FL antenna must be clicked onto the VTX before any power (a VTX without its antenna can burn out). Unplug USB.
   Then insert the power loop plug. Nothing moves, nothing gets warm in 30 s. If anything heats: pull the plug.
4. Join `KEDGE`, open `http://192.168.4.1`. The status line must show `IDLE`, `INA219 ok`, `BNO085 ok`, and on the
   third line `battery ok` (on the bench supply at 8.0 V too). `battery low` or `critical`: charge the cells first.

#### Step 1. Power and current sensor

0. **Shunt marking** (once, before the INA219 board goes in): the large resistor on the board must read **R100**
   (0.1 ohm, what the firmware assumes). R010 or R050 makes every current read 10 or 2 times too low: replace the board.
   With the board fitted you can also check it in step 4: the drill pair free current must read about 60 to 70 mA, not
   about 6 or 30.
1. Meter the supply: the battery at the power loop socket, or the bench supply at INA219 VIN+ to ground. Compare with
   `rail` on the page: within 0.15 V (the INA219 reads after its shunt, so `rail` can be a few tens of mV lower). Write
   both down.
2. With nothing running, `current` reads 0 to 5 mA (the INA219 sees the motor rail only).
   When a motor runs (step 3) the current must read **positive**. A negative current means INA219 VIN+ and VIN- are
   swapped: the firmware then treats the sensor as failed (`INA219 MISSING`). Battery unplugged and swap them.
3. Press `i` on the page: it prints rail, current, and the peak since the last `i`.
4. Battery state : the third status line shows `battery ok 7.xx V`. That number is the resting voltage
   with no motor running; it should match the meter within 0.15 V.

Pass: INA219 ok, rail agrees with the meter. If `INA219 MISSING`: battery unplugged, check D4/D5 and 3V3/GND to the
INA219. Then, with the power off (plug out or LiPo unplugged), plug in USB: Serial Monitor `z` must list 0x40.

#### Step 2. BNO085 and attitude

1. Press `b`: roll, pitch and |a| about 1.00 g with the dart still.
2. Status `IDLE`, no key pressed, hands off the legs. Tilt the dart nose up: roll or pitch changes by about 90 (which
   one depends on how the chip sits; step 7 maps the axes). Roll it on its side: the other one changes by about 90.
3. Orientation: dart flat on its belly, the third status line says `upright` and `tilt` under 15.
   Lay it on its side: `side` (tilt about 90). On its back: `inverted`. If belly down reads `inverted`, the BNO085 board
   sits upside down in the hull: set `imuUpAxis = -3` in step 10. If belly down reads `side`, the board stands on edge:
   find the up axis in step 7 and set `imuUpAxis` to it. This matters: `/auto` rights the dart first whenever the
   tilt is 15 deg or more, so a wrong axis makes it try to right a dart that already lies on its belly.
4. If `BNO085 MISSING`: battery unplugged, check wires. Then, plug still out, plug in USB: Serial `z` must list 0x4a (or 0x4b).
   If the Serial Monitor stays blank: right port, 115200 baud, tap R on the XIAO.

If a motor in steps 3 to 6 does not stop by itself at the end within 8 s (the hold cap), the default stall threshold
is above its real stall current. So press `i` once BEFORE each hold (it resets the peak), then hold, release, and
press `i` again: the peak it prints is the stall current.

Also check once, battery unplugged, meter on ohms: each DRV8833 SLP pad to VM. Under 50 ohms means the pad is tied to
the motor supply on that board: do not connect 3V3 to it (WIRING step B6).

#### Step 3. Pods (DRV#1 A)

1. Hold `pods down` (key `1`) for 1 s. The pods swing the drills **down** (the deploy stub turns anticlockwise seen from
   the left). Wrong way: battery unplugged, swap wires 39 / 40 at DRV#1 AOUT1 / AOUT2, never the firmware.
   Lift the dart off the table for this: on a table the tips push the tail up and the numbers below come out wrong.
2. Hold it until the pods reach the end. They stop by themselves (event `stalled: deploy at ... mA, stopped`).
   Write down that mA: **deploy stall = ____ mA**. While moving freely, `current` reads **deploy free = ____ mA**.
3. Hold `pods up` (`!`) until they fold and stop by themselves.
4. **Pods travel time.** Speed 255. Pods stowed. Hold `1` and time with the stopwatch from the start until the pods hit
   the down stop: **pods travel = ____ ms** (default 1400). This goes into `podsTravelMs` (step 10). The firmware uses
   it to tell a stall in soil (keep milling) from the down stop, so measure it carefully: repeat three times, take the
   middle value. Bring the pods back up with `!`.

#### Step 3b. Stopped deploy worm: holding check (assembled, battery unplugged)

Why: in the landing simulation an impact puts up to **2.1 N m** (median 0.88 N m) through the stopped deploy
worm, while the deploy N20 drives with only about 0.21 N m at stall. How much a stopped worm holds has never been
measured. Both pods load the same worm through the stiff coupler axle, so loading one pod tests the whole worm.

1. **Battery unplugged** (the worm must hold with no power, as at the landing). Pods folded with `!` before.
2. Lay the dart on its side on the bench edge, the hull clamped or taped down on a folded towel, so that one pod arm
   sticks out roughly level beyond the edge. Hang the load from a loop of string round the DRILL MOTOR CAN right at
   the arm (never on the auger flights, never on the leads), hanging straight down, 5 cm above a towel on the floor.
3. Measure **R** = the distance from the pod pivot axis (the centre of the coupler) to the string, in metres. The mass
   for a torque T is m = T / (9.81 x R). For 2.1 N m: R 0.05 m = 4.3 kg, 0.06 m = 3.6 kg, 0.08 m = 2.7 kg,
   0.10 m = 2.1 kg. Water bottles in a bag are fine; weigh them on a kitchen scale.
4. Start with the mass for 0.9 N m, then add in steps of 0.5 kg up to the 2.1 N m mass, 10 s at each step. Mark the
   arm and the hull with a pen line first: the pod must not creep away from the line, and nothing may click or crack.
5. Do it again in the other direction (turn the dart over so the same load pushes the pod the other way).

Pass figure: **holds 2.1 N m for 10 s in both directions**, the pod back on its pen line within about 2 deg when
unloaded, no click, no crack: **holding = ____ N m (direction 1), ____ N m (direction 2)**.
- Slips between 0.9 and 2.1 N m: the median landing is held but the hardest landings can turn the pods. Write the slip
  torque down. No field shots yet: the deploy may need a positive lock or a stiffer coupler. Bench and soil tests may
  go on.
- Slips below 0.9 N m, or the coupler turns on the stub or in the arm: not ready to fly. Check the coupler press fits
  (CA on the stub and in the arm head) and the worm gearbox, then test again.
- Afterwards drive the pods with `!` to their fold stop again (a slip moves them away from the firmware's count).

#### Step 4. Drills (DRV#2 A, both motors)

1. Pods down first (step 3), the tips off the table. Hold `drills in` (`3`) for 2 s. Check the screw directions in the table (left
   anticlockwise, right clockwise, from the motor end to the tip). Wrong: WIRING.md "Drill direction check".
2. **Drill pair free = ____ mA** (expect 60 to 70). Press a printed stick or a
   pencil end lightly against one auger flight (never a cloth or fingers: cloth winds in and pulls fingers with it):
   current rises.
   Do not stall both for long (two sticks, never hands). Stalling both reads **drill pair stall = ____ mA** (expect about 700 at 8 V).
   Write it into BOTH `stallMa[DRILLS]` (85 % of it) and `drillPairStallMa` (the number itself) in step 10: the
   deploy guard stops the pods when the drills read 67 % of it, so the augers never go deeper than they can be backed out.
3. Hold `drills out` (`#`): they reverse.

#### Step 5. Righting leg (DRV#1 B)

1. Hold `leg out` (`2`) for 1 s: the leg **lifts off the tail** and swings up **over the nose**. Wrong way: battery
   unplugged, swap wires 41 / 42 at DRV#1 BOUT1 / BOUT2. Check again.
2. Assembled (leg fitted). **Battery unplugged.** Dart belly down, leg folded in its groove, pods folded. Plug in
   (power on with them folded: the firmware counts the leg's travel from here). Speed 255. Hold `leg out` (`2`) until
   the leg stops by itself on its bed in the nose top (0 to 178 deg; a hold is capped at 8 s: if it is not there yet,
   release and hold again). While it swings, read `current` on the status line: **leg free = ____ mA**. When it stops,
   the event line says `leg travel from folded NNNN ms (at 8.0 V)`: **leg swing = ____ ms** (expect about 3800).
   This goes into `kickSwingMs` (step 10). The firmware measures it, so no stopwatch is needed.
3. Hold `leg back` (`@`) until it lies in its groove and stops by itself: **leg stall = ____ mA** (the
   `stalled: leg at ...` event). Repeat steps 2 and 3 twice more and use the middle value of the three swings.
   Reaching the nose-top bed in air is normal (it is where the leg ends when the dart is already upright); the
   righting folds it back from there.

#### Step 6. The unused key

1. Press `4`: the page log says `refused: no foot on this dart` and nothing turns. Same for `$`.

#### Step 7. BNO085 axes (for the Jetson flight analysis)

This step needs power for the IMU while you turn the dart by hand: status `IDLE` (not armed), nobody else on the
page or the Jetson, no key pressed, hands off the legs and augers.

1. Lay the dart flat, belly down. Open `http://192.168.4.1/flightlog` and look at the last sample: `ax, ay, az`.
   The axis reading about +9.8 points **up**.
2. Stand the dart on its tail, nose up: the axis reading about +9.8 points to the **nose**.
3. Lay it on its right side: the axis reading +9.8 points **left**.
4. Write: **nose = ___ (e.g. +x), left = ___, up = ___**. The Jetson flight analysis needs this mapping.
5. In the hull the BNO085 lies flat on deck 1, parts up (up = +z), with its printed arrow to the nose. If that arrow is Y, the nose is +y (`imuNoseAxis = 2`); if it is X, the nose is +x (`imuNoseAxis = 1`).
   The check in this step decides, not the arrow.
6. The firmware needs two of them too (step 10): `imuUpAxis` = the up axis, `imuNoseAxis` = the nose axis, coded
   1 = x, 2 = y, 3 = z, with a minus sign for a minus axis (up = -z means `imuUpAxis = -3`). With `imuNoseAxis` set the
   firmware works out roll and pitch: after the upload, lay the dart flat: status `upright`, `roll_g` and `pitch_g` near
   0. Tilt the nose up by about 20 deg (a book under the nose): `nose_up`, `pitch_g` about +20. If it reads -20 the nose
   axis sign is wrong.

#### Step 8. Flight log (safe, log only)

1. Open `http://192.168.4.1/arm?on=1&auto=0` (arm, log only: no motors will run). Status shows `ARMED`.
2. Hold the dart over the towel on the floor. Jerk it sharply upwards and let go about 40 cm above the towel.
3. Status should go `FLIGHT` then `LANDED` (or stay `ARMED` if the jerk was under 4 g: jerk harder).
4. Wait until the status shows `LANDED`, then 4 s more (if the towel landing ends as `timeout` that is about 19 s after the jerk, and the log is already frozen by then; `/flightlog` is refused while armed or in flight). Open `http://192.168.4.1/flightlog`: `frozen: true`, `t_launch_ms` and `t_land_ms` set, a few hundred
   samples. Save it. The towel drop usually reads `landing: "timeout"` or `"still"` (soft), which is correct.
5. Open `http://192.168.4.1/stop` to disarm.

**Safe to touch, after any arm or auto test:** press STOP, check the status is not `ARMED`, `FLIGHT`, `ANCHORING` or
`RELEASING` (`IDLE`, `LANDED` or `ANCHORED` is fine), pull the power loop plug (or unplug the bench LiPo), and only then pick the dart up or touch a leg. An
armed dart can start the auto sequence by itself after a knock.

#### Step 8b. Optional video switch (only if you fitted it, WIRING.md "Optional: video power switch")

1. RC832 on, picture visible. Press `video off` on the page: the picture goes within 1 s. Press `video on`: it comes back.
2. Press `arm / disarm` with the video off: arming switches it back on. Press it again to disarm.

#### Step 9. Anchor and release on soil (assembled, hull closed)

1. **Battery unplugged.** Leg and pods folded. Lay the dart on the damp soil, belly down, nose clear of the tray wall. Plug in.
2. Page: press `AUTO anchor`. This is what you should see:
   - `auto: upright (tilt N deg)` (no righting). The pods start to swing down and stop for a moment at about 10 deg while
     the drills come up to speed.
   - **The tail lifts off the ground, up to about 24 deg.** That is normal: the pods stand the dart up on its drill tips.
     `current` rises by about 110 mA. Write that rise down: **pods carrying the tail = ____ mA**.
   - `drills finishing`: the screws pull themselves in, the tail comes back down and the dart slides back about 10 cm.
     This takes 5 to 25 s. Then `ANCHORED`.
   - A **gentle** pull on the line by hand (about the weight of a mug, 2 to 3 N) helps the screws to bite. A strong pull
     (over 5 N) drags the dart out of its holes instead.
   - `auto: anchored, but the tail is up` (warning `tail_up`): the screws did not go in. Release and try again on softer
     or damper soil, with the gentle pull.
   - In firm soil you may see `pods in soil, milling` and the pods go down in pulses (up to 150 s).
   Write down how long each step took and the `soil_mA` value from the status. Take the times from the event lines on the
   web page (not the Serial Monitor: no USB while the battery is in). Note the working currents for `loadMa`.
3. Pull the tether by hand, slowly harder: the dart should hold. The full pull test is `kedge/DART_PULLTEST.md`.
4. Press `RELEASE`: the drills unscrew for about 6 s, the pods go up, `released`. The pods end folded, the leg was never moved. Before lifting the
   dart out of the soil: STOP, status `IDLE`, plug out (the "safe to touch" rule in step 8).
5. If it stops with `FAULT`: write down the fault and the last event, press STOP, and fix the threshold (step 10).
6. Righting from its back. STOP, **battery unplugged**. Leg and pods folded (`@`, `!` to their stops). Lay the
   dart on its back on the soil, nothing within reach of the leg (it sweeps about 115 mm over the nose) or the augers.
   Plug in. Press `AUTO anchor`: `righting 1: leg flip`, the leg pushes the dart end over end over its nose (`going
   over`), folds back into its groove (`leg folded`); if it lands on a flank, `righting 2: pods roll it, drills off`:
   the pods swing down with the drills OFF and roll it onto its belly; then `upright after N righting moves`, deploy +
   drills, `ANCHORED`. Write down the moves and the time. Then `RELEASE`, STOP, battery unplugged.
7. Righting from each flank. Same as 6 with the dart on its left flank, then its right flank (leaning on a pod):
   one `pods roll it` move, then the anchor. If it ends `FAULT` `NOT_UPRIGHT` (`not upright after 6 righting moves`),
   write down the tilt in the event and what the dart did; `RELEASE` folds the pods.

#### Step 10. Write the real thresholds

In `firmware/dart/kedge_dart/kedge_logic.h`, `struct Tuning`, set (all at full speed 255, battery fully charged).
The four-motor arrays are in the order {deploy, leg (the `KICK` channel), drills, foot (not fitted, leave it)}:
`stallMa[0]` is the pods, `stallMa[1]` the leg, `stallMa[2]` the drills. `impactG` is the one exception: it is in
`struct Flight`, not `Tuning`.

| Setting | Rule | Default |
|---|---|---|
| `stallMa[DEPLOY]` | 80 % of pods stall (step 3.2) | 150 |
| `podsDownStallMa` | 90 % of pods stall. It must also be at least 30 mA above "pods carrying the tail" (step 9.2): if it is not, write it down and stop here: the motor is too weak for the tail and the design needs a look | 160 |
| `podsLoadedMa` | half way between pods free and "pods carrying the tail" | 80 |
| `stallMa[KICK]` | 80 % of leg stall (step 5.3) | 150 |
| `stallMa[DRILLS]` | 85 % of drill pair stall | 600 |
| `freeMa[...]` | measured free currents (steps 3 to 5) | 30, 30, 70, (45) |
| `loadMa[...]` | typical working current in soil (step 9) | 40, 70, 420, 130 |
| `podsTravelMs` | pods travel stowed to down at full speed (step 3.4, the middle of three timings, in the air) | 1400 |
| `kickSwingMs` | leg swing from step 5 (the firmware's own `leg travel` number), in ms | 3800 |
| `impactG` | under the `peak_g` of a real landing (step 8 and the first shots), over 2 g | 3.5 |
| `kickMaxMs` | leg fold time limit: 2 x leg swing time, at least 8000 | 15000 |
| `rightedMaxDeg`, `rightTries` | righting (from the study sim): leave unless step 9.6 / 9.7 shows otherwise | 15, 6 |
| `drillPairStallMa` | the drill pair stall itself (step 4.2); the deploy guard is 67 % of it (`drillGuardFrac`) | 700 |
| `imuUpAxis`, `imuNoseAxis` | from step 7 (1 = x, 2 = y, 3 = z, minus for a minus axis) | 3, 0 (0 = nose not known: tilt check only) |
| `battLowV`, `battCritV` | leave unless the BMS cuts out earlier than 6.4 V at rest | 6.8, 6.4 |

The PC tests use a motor model with the old bench stall currents (pods and leg 185 mA, drills 700: `Plant` in
`test/test_logic.cpp`, and the `kStall`, `dStall`, `drStall` ranges in `test/fuzz_logic.cpp`). If a stall you
measured is higher, raise the model's number to your measured stall first, or `run_tests.sh` fails (for example
`stallMa[2]` over 700 fails "drill stall threshold below it"). The drill pair stall must stay under 1200 mA (one
DRV8833 channel).

Re-run `test/run_tests.sh`, upload, repeat steps 3 and 5 and step 9 once to see the stops still work.

#### Step 11. Jetson link (after the Jetson is set up)

From the Jetson on `KEDGE`: `python3 -m grappstar dart status` (the jetson package).
Phase `IDLE`, fields present. Or simply `curl http://192.168.4.1/status`.

#### Step 12. Re-check the wiring inside the closed hull

The run sheet (8e) closes the hull before the legs go on. This step is a re-check after all the tests.
1. **Battery unplugged.**
2. Check the routing (the route column of `kedge/pack_v37/wire_cut_list.csv`): drill wires with a loop at each side for
   the pod swing; the leg pair clear of the leg; nothing crossing a hinge; nothing pinched. DRV#2 B stays empty.
3. Insert the plug and repeat steps 3 and 5 (one swing each way) to make sure no wire catches. Then fold the pods
   (`!`) and the leg (`@`) to their stops.
4. Camera (after the RC832 is set up): switch on the RC832 and check the picture.

Bring back: the numbers from steps 1 to 5, 7 and 9. They go into `Tuning` and the REPORT.


# 7. Electronics and wiring (base and rover)

Battery unplugged for every step in this section. Two documents, used in this order:

1. **Base electronics bay, on the bench** (7.2, `firmware/base/WIRING.md`): wire the ESP32, the BTS7960, the
   battery divider and the three contacts, run the meter checks, first power with the ESP32 on the Mac's USB. Then
   the first page of `firmware/base/README.md` and `firmware/base/BENCH_TEST.md` part 1.
2. **The whole rover** (7.1, the system page): the XT60 Y harness, the fuses, the Jetson and video, and the first
   power-on of everything together (its part 4). Do this once the base is assembled and on the rover (order of
   work step 9), and again after any rewiring.

One-page printable pin sheets for the bench: `docs/build/Wiring_Cheat_Sheet_Base.pdf` (base ESP32-S3) and
`docs/build/Wiring_Cheat_Sheet_Dart.pdf` (dart XIAO).

Where the two differ, the system page adds the rover parts (Y harness, tap fuses, Jetson, RC832); the ESP32 pins
always come from WIRING.md.

## 7.1 The whole system


*From `docs/build/SYSTEM_ELECTRICAL.md`:*

### GrappStar system electrical (rover, base and dart)

Diagram: `system_electrical.svg` / `system_electrical.png` (source `system_electrical.dot`). The ESP32 pin
table is owned by `firmware/base/WIRING.md` and `firmware/base/grappstar_base/pins.h`; this page shows how the
whole rover is powered and connected. If this page and WIRING.md ever disagree on a pin, WIRING.md wins. The base has
one wiper motor on one BTS7960 motor driver and three printed contacts (firmware `base-3.0.0`).

#### 1. What is on the rover

| Block | Part | Powered from |
|---|---|---|
| Battery | Zeee 3S LiPo 5200 mAh, XT60 (9.9 V empty in use, 11.1 V nominal, 12.6 V full) | |
| Wiper branch | XT60 lead #2 with the 20 A fuse, BTS7960 module, 12 V wiper motor (red and black only; never wire the green park wire, it may switch +12 V: tape it off). FORWARD draws and fires, BACKWARD winds line in | LiPo |
| Base brain | ESP32-S3 DevKitC-1 (any variant) | Jetson USB (the port marked USB, not UART) |
| Sensors on the ESP32 | three printed contacts (green levers, two screws that touch when pressed): SW_HOME, SW_SEATED on the rail, SW_INDEX on the gear stand (the six bumps of the main gear: the angle count); the battery divider | ESP32 internal pull-ups |
| Jetson | Orin Nano Super dev kit | XT60 lead #1 (10 A fuse) to a 5.5 x 2.5 mm barrel pigtail |
| Video in | Lockmaner RC832 5.8 GHz receiver, AV (yellow RCA) out to the DIGITNOW USB capture, which plugs into the Jetson | XT60 lead #1 branch (12 V class input) |
| Rover camera | Razer Kiyo X | Jetson USB |
| Dart | KEDGE: XIAO ESP32S3, 2 x DRV8833, INA219, BNO085, Caddx Ant, Zeus VTX | its own 2S 18350 pack. No wire to the rover: the tether is Dyneema and carries no power |

#### 2. Power tree

```
3S LiPo (XT60)
  -> XT60 Y harness (one male in, two female out; made from your spare XT60s, 14 AWG)
       -> lead #2, 20 A fuse, 14 AWG -> BTS7960 B+ / B-  -> wiper motor (BTS7960 M+ / M-, 14 AWG)
       -> lead #1, 10 A fuse, 18 AWG -> barrel pigtail -> Jetson DC jack
                                   \-> 1 A inline fuse, 22 AWG -> RC832 power in
Jetson USB -> ESP32-S3 DevKitC (5 V from USB; the board makes its own 3V3)
                ESP32 3V3 -> BTS7960 VCC
Jetson USB -> DIGITNOW capture <- RC832 AV out
Jetson USB -> Kiyo X
```

Why it is laid out this way:
- The wiper branch sits behind the 20 A fuse and the Jetson branch stays separate. A wiper stall that blows the 20 A
  fuse does not reboot the Jetson.
- The thin RC832 tap gets its own 1 A inline fuse right at the tap. A 22 AWG wire behind only the 10 A fuse would burn
  before that fuse blew if it shorted.
- The ESP32 takes power only from USB. It never connects to the LiPo directly. Its ground meets battery minus
  through the BTS7960 GND wire (needed so the logic signals have a reference). There is a second
  ground path through USB, the Jetson and its barrel lead, so if the BTS7960 B- screw came loose the wiper current
  would try to return through the thin GND jumper and the USB cable. Keep the B- screw tight (tug test) and never
  run the wiper with B- disconnected.
- The wiper and the Jetson share the pack. A wiper stall (about 18 A) makes the pack voltage sag; with a low pack
  that sag can brown out the Jetson. Charge the pack when it reads 3.6 V per cell at rest (10.8 V).

#### 3. Wires and connectors

| Run | From | To | Gauge | Connector | Note |
|---|---|---|---|---|---|
| P1 | LiPo | Y harness | 14 AWG | XT60 | Make the Y from spare XT60s; solder, heat shrink each joint. This short run is the only unfused part: keep the Y's legs under 10 cm so both fuses sit right at the split, sleeve it, and strap it so it cannot rub |
| P2 | Y harness | BTS7960 B+ / B- | 14 AWG | XT60 lead #2 (20 A fuse), screw terminals at the BTS7960 | Red to B+, black to B-. 10 A blew on wiper inrush before: keep 20 A |
| P3 | BTS7960 M+ / M- | wiper motor | 14 AWG | screw terminals; spade or solder at the motor | Red wire (+) and black (-) of the rebuilt 2-wire motor |
| P7 | Y harness | Jetson DC jack | 18 AWG | XT60 lead #1 (10 A fuse), 5.5 x 2.5 mm barrel plug (same as the plug on the Jetson supply), centre positive | Check polarity with the meter before the first plug-in |
| P8 | lead #1 (after the fuse) | RC832 power in | 22 AWG | the RC832 power lead, 1 A inline fuse in the + wire at the tap | Read the RC832 label for its input range first (see MEASURE_LIST) |
| S1 | Jetson USB-A | ESP32-S3 USB port (native, marked USB) | | USB-C or micro-USB cable to suit the board | Data cable, not charge-only |
| S2 | Jetson USB-A | DIGITNOW capture | | its own USB plug | |
| S3 | RC832 AV out | DIGITNOW video in | | yellow RCA | Video only; audio not used |
| S4 | Jetson USB-A | Kiyo X | | its own USB plug | |
| L1 | ESP32 pins | BTS7960 RPWM, LPWM, R_EN, L_EN, IS, VCC, GND | 26 to 28 AWG | Dupont jumpers | Pins in firmware/base/WIRING.md (GPIO 4, 5, 6, 7, IS on 1) |
| L4 | ESP32 pins | SW_HOME (GPIO21), SW_SEATED (GPIO41), SW_INDEX (GPIO40) | 26 AWG twisted pair | Dupont at the ESP32, M3 ring or solder at the contact | One wire to the pin, the other to GND |
| L6 | BTS7960 B+ | ESP32 battery pin through the 100 k / 22 k divider | 26 AWG | solder the 100 k resistor right at the B+ screw (in heat shrink), so the long wire only carries the divided voltage; the 22 k goes from the pin to GND at the ESP32 | 12.6 V reads 2.27 V at the pin |

Gauges assume runs under 0.5 m. 14 AWG carries the 18 A wiper stall; 18 AWG is fine for the Jetson (about 2.5 A at
10 V); 22 AWG is fine for the RC832 (about 0.2 A).

#### 4. First power-on sequence (do it in this order, once, after any rewiring)

Before you start: the pull-down and divider resistors are fitted as in firmware/base/WIRING.md (10 k from R_EN to
GND, 10 k from L_EN to GND, the IS divider, the battery divider). The wiper motor is
disconnected from the BTS7960 for this first power-on. If the base electronics already passed firmware/base/WIRING.md
Part C on the bench (the normal order of work), the motor may stay connected (nothing moves without a command): skip
step 10. If the Jetson is still on its wall supply: in step 7 skip the barrel plug (plug only the ESP32 USB into the
Jetson, battery out), and in step 8 expect only the RC832 and ESP32 LEDs. Multimeter ready.

1. Battery unplugged. Jetson barrel plug and ESP32 USB cable unplugged. Pull both fuses (20 A and 10 A) and the
   small inline fuse.
2. Battery unplugged. Meter on beep, check for shorts: the two pins of the Y harness male XT60; red to black at the
   BTS7960 B+ / B-; at the barrel plug; at the RC832 lead. Nothing may
   beep steadily. A short chirp that stops is a capacitor charging, not a short. A steady beep is a short: find it
   before going on.
3. Battery unplugged. Look at the wiring: no wire from B+, B-, M+ or M- goes to the ESP32; the only battery-side wire
   to the ESP32 is the divider (100 k at the B+ screw).
4. Battery unplugged. Meter on DC volts on the LiPo balance lead: each cell 3.7 to 4.2 V. Then check the bare
   leads before anything is on them: unscrew lead #2 from the BTS7960 (or check before you first screw it on), plug
   the battery into the Y harness with the fuses in only for this check (free lead ends kept apart, bare ends
   taped over, uncover just enough to touch the probes), meter the free ends of lead #2 and lead #1:
   red probe on red, battery voltage, POSITIVE. Negative or zero: unplug and fix the harness. Unplug the battery,
   pull the fuses again, and connect lead #2 to the BTS7960 (red to B+). Then add one load at a time as below.
5. Battery unplugged. Fit the 20 A fuse. Plug the battery in. Meter on DC volts:
   - BTS7960 B+ (red probe) to B- (black probe): battery voltage, positive. Negative means reversed: unplug at once.
6. Unplug the battery.
7. Battery unplugged. Fit the 10 A fuse and the 1 A inline fuse. Plug the battery in. Meter on the barrel plug
   (not in the Jetson yet): centre pin positive, battery voltage. Unplug the battery. Push the barrel into the
   Jetson and plug the ESP32 USB cable into the Jetson (USB cables in first, battery last).
8. Plug the battery in: the Jetson boots (green LED), the RC832 lights, and the ESP32 power LED lights once the
   Jetson is up.
9. On the Jetson, in `~/GrappStar/jetson`: `python3 -m grappstar base ping` (expect `"ok": true`), then
   `python3 -m grappstar base monitor`. Check `vbat` in telemetry matches the meter within 0.3 V.
10. Unplug the battery. Connect the wiper motor to BTS7960 M+ / M-. Check the B- screw is tight. Plug the battery in.
    Nothing moves until a command is sent.

Emergency stop: send `estop`. If that does not stop it, pull lead #2's XT60 (or its 20 A fuse): that kills the
motor and leaves the Jetson running. A drawn launcher stays drawn until a shot, also with the power off. Pull the main battery plug
only if that is not enough.

Shut-down order (every time): `estop`, then `sudo shutdown now` on the Jetson and wait for its LED to go off, then
unplug the battery.

#### 5. Rules

- Battery unplugged before you touch, add or move any wire, or fit a fuse. This killed the first XIAO.
- Battery unplugged before you plug the ESP32 into the Mac. Flash from the Mac; battery out is enough, the
  wiring can stay on the board (firmware/base/README.md).
- Charge the LiPo at 3.6 V per cell at rest (10.8 V). Never run it below 3.3 V per cell under load (9.9 V); the
  firmware reports `vbat`.
- On the dart, never put 3V3 on a DRV8833 pad called VIN, VCC or VM: on these carriers that is the motor supply.
- Dart: power loop plug out whenever a wire moves or USB is plugged in (the dart run sheet rule).
- The VTX on the dart must have its antenna on before it is powered.


![Whole system electrical diagram (bold = battery power, dashed = signal, dotted = radio)](system_electrical.png)

## 7.2 Base ESP32 wiring (pin by pin)


*From `firmware/base/WIRING.md`:*

### Base station wiring

For firmware `base-3.0.0`. Board: ESP32-S3 DevKitC (any variant), the black board with two USB sockets side by side. Motor driver:
BTS7960, the board with a big black finned heat sink and four big screw terminals. The pin numbers are the ones in
`grappstar_base/pins.h`. This wiring has not been tested on a real base yet: check every step with the multimeter.

**The rule: battery unplugged whenever a wire or plug moves. Plug the battery in last, after the checks. Never pull a
plug while the battery is in.** The one exception: the fused plug in the motor's battery wire (lead #2) is the motor's emergency
switch and may be pulled at any time.

There are few parts: one motor driver, five resistors for measuring and safety, one capacitor and three printed contacts.

#### 1. Pin table

| GPIO | Name in pins.h | Connects to | Note |
|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | motor FORWARD (`dir` 1): draw, fire |
| 5 | `PIN_LPWM` | BTS7960 LPWM | motor BACKWARD (`dir` -1): wind line in |
| 6 | `PIN_REN` | BTS7960 R_EN | plus 10 k from R_EN to GND |
| 7 | `PIN_LEN` | BTS7960 L_EN | plus 10 k from L_EN to GND |
| 1 | `PIN_WIPER_IS` | BTS7960 R_IS + L_IS through 1 k | plus 680 R and a 1 uF capacitor from GPIO1 to GND (the IS divider and filter) |
| 2 | `PIN_VBAT` | battery divider middle | 100 k from 3S + (at the BTS7960 B+ screw) to GPIO2, 22 k from GPIO2 to GND |
| 21 | `PIN_SW_HOME` | contact `SW_HOME` | right green lever on the rail: the carriage is at the front |
| 41 | `PIN_SW_SEATED` | contact `SW_SEATED` | left green lever on the rail: the dart is in the launcher (readable only with the carriage at the front) |
| 40 | `PIN_SW_INDEX` | contact `SW_INDEX` | green lever on the gear stand: the six bumps on the main gear, the angle count |
| 3V3 | | BTS7960 VCC | logic supply |
| GND | | common ground (section 3) | |

Pins the firmware avoids on purpose: 0, 3, 45, 46 (boot strapping), 19 and 20 (the USB port), 26 to 32 (flash),
35 to 37 (octal PSRAM on R8 modules), 43 and 44 (UART), 38 and 48 (the RGB LED).

#### 2. Resistors and fuses: what goes where

| Part | From | To | Why | If you do not have it |
|---|---|---|---|---|
| 10 k | BTS7960 R_EN | GND (BTS7960 header) | keeps the bridge off while the ESP32 resets or is flashed | any value from 4.7 k to 47 k |
| 10 k | BTS7960 L_EN | GND (BTS7960 header) | same | any value from 4.7 k to 47 k |
| 1 k | R_IS + L_IS (tied) | GPIO1 | series protection for the pin | any value from 1 k to 4.7 k |
| 680 R | GPIO1 | GND | turns the IS current into a voltage (`amps_per_volt` = 8500 / 680 = 12.5) | any value from 470 R to 1 k, then `set amps_per_volt` to 8500 / your value (1 k: 8.5) |
| 1 uF capacitor (strongly recommended) | GPIO1 (at the ESP32 end of the IS wire) | GND | smooths the IS pulses (the sketch already averages 16 reads across the PWM period) | 1 uF to 2.2 uF, ceramic best. The pull on the line is worked out from this reading: fit it |
| 100 k | BTS7960 B+ screw (soldered right at the screw) | the long wire to GPIO2 | battery divider top: the long wire carries only the divided voltage | leave the divider out (both resistors) and send `{"id":1,"cmd":"set","key":"vbat_wired","val":false}` after every start-up: no `vbat`, no battery checks |
| 22 k | GPIO2 | GND | battery divider bottom (12.6 V reads 2.27 V) | as above: the firmware assumes exactly 100 k / 22 k |
| 20 A fuse | battery + (XT60 lead #2) | BTS7960 B+ | main fuse | none: never run without it |

Optional: 100 nF from GPIO2 to GND (steadies `vbat`).

#### 3. Power

```
3S battery + --> 20 A fuse (XT60 lead #2) --> BTS7960 B+ screw --+--> 100 k (at the screw) --> long wire --> GPIO2 --> 22 k --> GND
3S battery - -----------------------------------------------> BTS7960 B-

BTS7960 M+ / M-  --> wiper motor red / black (never the green park switch wire)
ESP32 power: USB from the Jetson (from the Mac on the bench)
```

- **Motor:** battery, then the 20 A fuse, then BTS7960 B+ and B-. Use thick wire (14 AWG) on B+, B-, M+ and M-.
  Never connect the motor's green wire (a park switch): tape its end off.
- **ESP32:** powered over USB from the Jetson (on the bench: from the Mac). Never connect the battery to the ESP32
  5V or 3V3 pins.
- **Common ground:** ESP32 GND and the BTS7960 logic GND must be joined.
- **Battery divider:** it feeds `vbat` in telemetry, the battery checks (`NO_POWER` under 6 V, `BROWNOUT` under
  9.9 V while the motor runs) and the motor model behind the angle count (the speed at a duty depends on the battery).
  With the battery unplugged `vbat` reads about 0.

#### 4. BTS7960 details

- **10 k pull-downs on R_EN and L_EN.** While the ESP32 resets or is being flashed its pins float, and a floating
  enable pin can let the motor twitch. Solder each resistor between the EN pin and a GND pin on the BTS7960 header. BENCH_TEST.md step 10 checks them.
- **VCC** to ESP32 3V3, **GND** to ESP32 GND.
- **IS divider:** tie R_IS and L_IS together, a 1 k resistor to GPIO1, a 680 R resistor from GPIO1 to GND. The IS pin
  gives motor amps divided by 8500: at 20 A that is 2.35 mA, about 1.6 V at GPIO1. So `amps_per_volt` = 12.5 (the
  default).
- **Check for an onboard IS resistor first.** Unpowered, R_IS and L_IS tied, meter (ohms) from that point to GND. Open
  means no onboard resistor: 12.5 is right. A resistance Rb changes the scale:
  `Rx = 1680 in parallel with Rb`, then `amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5).
  Set it with `{"id":1,"cmd":"set","key":"amps_per_volt","val":54.5}` (your number), then calibrate it
  (CALIBRATION.md).
- **Which way is FORWARD.** FORWARD must turn the hand crank end (left side of the launcher) counter-clockwise. The motor sits
  behind a pair of gears, so its own shaft then turns clockwise. You see it in BENCH_TEST.md part 2, A4. If it is the other way
  round: battery unplugged, swap the two motor wires at M+ and M-.

#### 5. Contact switches

Each contact is a printed green lever with two screws: when the lever is pressed, the two screw heads touch. A wire end sits
under each head.

- One wire of each contact goes to its pin, the other to GND. All the GND wires may share one GND pin.
- No resistors needed. Telemetry `sw` shows only the closed ones.

| Contact | Pin | Letter in `sw` | Closed means |
|---|---|---|---|
| `SW_HOME`, right lever on the rail | 21 | `H` | the carriage is at the front. Opens after the first 4 mm of a draw, closes again at the shot |
| `SW_SEATED`, left lever on the rail | 41 | `S` | the dart's left motor pod presses it. It is read as the draw begins; while the launcher is drawn it is open |
| `SW_INDEX`, lever on the gear stand | 40 | `I` | it sits on one of the six bumps of the main gear (24 of every 60 degrees) |

A broken wire looks like an open contact, and an open `SW_HOME` counts as a drawn launcher: the safe side.

#### 6. Build order, step by step

You need: multimeter, the 20 A fuse lead (XT60 lead #2), resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF to 2.2 uF capacitor.

##### Part A: build

1. Battery unplugged. Solder the two 10 k pull-downs: R_EN to GND and L_EN to GND on the BTS7960 header.
2. Battery unplugged. Check the BTS7960 for an onboard IS resistor (section 4). Write the number down.
3. Battery unplugged. Wire the IS divider: R_IS and L_IS tied, 1 k to GPIO1, 680 R from GPIO1 to GND, and the 1 uF
   capacitor from GPIO1 to GND at the ESP32 end.
4. Battery unplugged. BTS7960 logic: RPWM GPIO4, LPWM GPIO5, R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND.
5. Battery unplugged. Battery divider: solder the 100 k right at the BTS7960 B+ screw, run the long wire from its
   other end to GPIO2, 22 k from GPIO2 to GND. Optional 100 nF from GPIO2 to GND.
6. Battery unplugged. Contacts: one wire to the pin from section 5, the other to GND. Launcher not built yet: a wire from pin
   21 to GND and one from pin 41 to GND instead.
7. Battery unplugged. USB check with no power wiring yet: plug USB into the port labelled USB, do "First look" in
   README.md, close each contact and watch `sw`. Now `vbat` and `amps` must read about 0. Unplug USB.
8. Battery unplugged. Power: fused XT60 lead + to BTS7960 B+, - to B-. Use 14 AWG. The 20 A fuse in the + lead.
9. Battery unplugged. Motor to M+ and M- (red to M+, black to M-).
10. Battery unplugged. Ground: check ESP32 GND and BTS7960 GND are joined.

##### Part B: checks with the multimeter (still unplugged)

11. Beep mode: **B+ to B- must NOT beep.** A very short chirp is fine (capacitors charging from the meter). A steady
    beep is a short: stop and find it.
12. Beep mode: ESP32 GND to BTS7960 GND must beep (common ground). ESP32 3V3 to GND must not beep; 3V3 must not beep
    to B+.
13. Ohms: GPIO2 to GND about 22 k (a bit less is fine). R_EN to GND and L_EN to GND about 10 k.
14. Every motor and power screw terminal tight, no bare strand touching its neighbour.

##### Part C: first power

15. Battery unplugged. Plug USB in first. The Serial Monitor shows telemetry with `"state":"IDLE"`.
16. Hands clear of the motor. Plug the battery in, last. Nothing should move. Compare the battery voltage at the XT60
    with `vbat` in telemetry. If anything is hot, smells or the motor moves on its own: unplug the battery at once.
17. Go on with BENCH_TEST.md.


# 8. Flashing both ESP32s

Rules for both boards: battery unplugged (dart: power loop plug out) before the USB cable goes in. Use a data USB
cable. Flash the dart XIAO before it is soldered in.

## 8.1 Base: ESP32-S3 DevKitC-1-N8


*From `firmware/base/README.md`:*

### GrappStar base station firmware (base-3.0.0)

This is the program for the computer board in the base (ESP32-S3 DevKitC: a black board as long as a finger, with two USB
sockets side by side). It runs the one wiper motor that draws the launcher, fires it and winds the line in, and it reads the
three printed contacts, the motor current and the battery voltage. It fits the one-motor base (`base/spec/D51.md`, printed
parts D54). It has passed its tests on a computer; it has not run a real base yet, so go one step at a time.

#### First flash and first look (one page, about 30 minutes)

**The rule: battery unplugged whenever a wire or a plug moves. For this page the battery stays away altogether.**

**A. Once, on the Mac** (skip it if you did it for the dart)

1. Install Arduino IDE 2 (arduino.cc).
2. Arduino IDE > Settings > Additional boards manager URLs, paste:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x). No extra library is needed.

**B. Flash**

1. USB cable (one that carries data) into the socket marked **USB**, not the one marked UART.
2. File > Open `firmware/base/grappstar_base/grappstar_base.ino`. The `.h` files open as tabs next to it.
3. Tools > Board > esp32 > **ESP32S3 Dev Module**. Tools > **USB CDC On Boot: Enabled**. Tools > Port: the one that appeared
   (`/dev/cu.usbmodem...`). Change nothing else.
4. Click the arrow (Upload). You should see `Hard resetting via RTS pin`. No port, or an error: hold the BOOT button, tap RST,
   let go of BOOT, upload again, then tap RST once.

**C. First look, USB only.** Two short jumper wires stand in for the contacts: pin **21 to GND** (carriage at the front) and pin
**41 to GND** (dart in the launcher). Pull the USB cable while you put them on.

| Do | You should see | If not |
|---|---|---|
| Tools > Serial Monitor, line ending "Newline", tap RST | a line with `"evt":"BOOT"`, `"fw":"base-3.0.0"`, `"phase":"REST"`, then lines starting `{"tel":` running by ten times a second | nothing at all: wrong socket, or "USB CDC On Boot" was not Enabled. `"phase":"COCKED"`: the wire on pin 21 is off; the base takes that for a drawn launcher, on purpose |
| type `{"id":1,"cmd":"ping"}`, Enter | `{"id":1,"ok":true,"fw":"base-3.0.0",...}` between the other lines (untick Autoscroll to read) | line ending is not "Newline". `BAD_JSON`: a typing mistake, use straight quotes |
| look at `"sw"` | `{"H":1,"S":1}`: both contacts closed | |
| pull the wire off pin 21, put it back | `H` goes away and comes back | wrong pin: count again from the print on the board |
| the same with pin 41 | `S` goes and comes back | the same |
| touch a wire from GND to pin 40 | `I` appears while it touches | the same |

`vbat` and `amps` show nonsense on a bare board (about 9 and 8 were seen): those two pins hang in the air until the resistors of
WIRING.md are fitted. Send no motor command to a board without those resistors.

**D. Next:** wire it (WIRING.md, all with the battery unplugged), then BENCH_TEST.md: first power, which way the motor turns, stop,
and the fault checks, with what you should see at each step. The numbers of your own motor come after that (CALIBRATION.md).

#### Flashing again later

Battery unplugged, USB cable from the board to the Mac, Upload. The wiring can stay on. Your bench settings stay in the board.
From a terminal: `arduino-cli compile -u -p <port> --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc firmware/base/grappstar_base`.

#### What it does

| Motor | What turns | Jobs |
|---|---|---|
| FORWARD (`dir` 1) | the big gear, through a one-way bearing | draw the launcher (`cock`), let it go (`fire`), back to rest |
| BACKWARD (`dir` -1) | the line drum, through a screw collar; a second one-way bearing holds the big gear | wind line in: between the draw steps, the tow, bringing the dart home |

A shot: `cock` draws the carriage in about 25 small steps and winds the loose line in after each one (about a minute), then
`READY`. `arm` gives a six-digit token that lives 3 seconds, `fire` with that token winds the line tight once more and lets go:
the shot comes about 10 s after the command. After the landing: a gentle wind-in while the dart drills (`creep`), `tow` to
pull the rover, `stop`, and `retrieve` to bring the dart home into the launcher.

There is no way to let a drawn launcher down again: only a shot empties it. Treat it as loaded from the moment you send `cock`.

There is no force sensor. The pull on the line is worked out from the motor current, so it has to be calibrated once with a
luggage scale (CALIBRATION.md). The operator page warns until that is done and refuses a tow.

#### Commands by hand

In the Serial Monitor, one line each. The `id` is any whole number; the answer carries the same one.

```
{"id":2,"cmd":"status"}
{"id":3,"cmd":"jog","dir":-1,"ms":500}
{"id":4,"cmd":"stop"}
{"id":5,"cmd":"set","key":"springs","val":1}
{"id":6,"cmd":"clear"}
```

`"ok":false` with an `"err"` means refused, nothing moved. A `FAULT` line says why the base stopped; fix the cause, then `clear`.
Everything is in PROTOCOL.md. On the Jetson the same goes through `python3 -m grappstar base console` (stop the service first:
`sudo systemctl stop grappstar`).

#### Files

| File | What |
|---|---|
| `grappstar_base/grappstar_base.ino` | the sketch: pins, USB, PWM, analog inputs, flash. Open this one |
| `grappstar_base/base_logic.h` | all the logic: commands, the steps of the draw, the shot, winding, faults |
| `grappstar_base/config.h` | the default numbers, each with a word on where it comes from |
| `grappstar_base/mech.h` | the angle count and the play of the collar |
| `grappstar_base/drives.h`, `sensors.h`, `persist.h`, `pins.h`, `json_lite.h` | motor output and current trip, contacts, flash records, pin numbers, JSON |
| `grappstar_base/params_gen.h` | GENERATED from `base/spec/params.py`: do not edit |
| `PROTOCOL.md` | every command, answer, event, setting and fault |
| `WIRING.md`, `BENCH_TEST.md`, `CALIBRATION.md` | build it, test it, teach it your motor: in this order |
| `REPORT.md` | how it was tested, what is a guess, what is still open |

#### When base/spec/params.py changes

One command, from the repository folder, then upload again:

```
python3 firmware/base/tools/gen_params.py
```

It rewrites `params_gen.h`, checks the numbers against each other and says `ERROR` if they cannot be right. A `WARNING` that the
motor is not measured is normal until stage 2 of the base build (`base/stages/2_motor`) has given its numbers.

#### Tests on the computer

```
sh firmware/base/test/run_tests.sh
```

Two to three minutes. It runs the real logic against a simulated base: the whole mission, every refusal and fault, a power cut
at every point, and random commands with broken contacts and wrong gears. Look for `ALL PASS` and
`no invariant violated by the firmware itself`. On a Mac `xcode-select --install` once gives the compiler.

#### Safety in short

- No shot without all of these: dart seen in the launcher when the draw began, line wound in, a fresh token, the `fire` command.
- Any doubt about the launcher counts as "drawn". After a power cut nothing moves by itself.
- The motor stops when: the current is too high, the shaft stands still, a contact does not come when it must, the battery sags,
  the Jetson has been silent for 2.5 s, or the board itself hangs.
- The 20 A fuse plug in the motor's battery wire is the real emergency switch: pull it and the motor is dead while the computers
  stay on. It is the only plug you may pull with the battery in.
- The pull is limited: 50 N at most, less when the dart is close (PROTOCOL.md section 2).


## 8.2 Dart: XIAO ESP32S3

Arduino IDE: board XIAO_ESP32S3, Tools > USB CDC On Boot: Enabled (the sketch refuses to compile otherwise).
Library: Adafruit BNO08x (the INA219 library is no longer needed). Open `firmware/dart/kedge_dart/kedge_dart.ino`. After the first USB
upload you can upload over WiFi (port "kedge"). On a bare XIAO the `z` scan finds nothing: 0x40 and 0x4a only
appear once the INA219 and BNO085 are wired.


*From `firmware/dart/README.md`:*

### KEDGE dart firmware v4.5 (dart v37, also runs v35 and v36)

This is the program for the small computer in the dart (a Seeed XIAO ESP32S3, the thumbnail-sized board with the USB-C
socket). After landing it turns the dart onto its belly if needed, drills it in, holds, lets go again when asked, records
the flight, and takes commands over WiFi.

#### First flash and first look (one page, about 30 minutes)

**The rule: the power loop plug (the ON switch in the dart's tail) is OUT whenever the USB cable is in.** Never both.

**A. Once, on the Mac**

1. Install Arduino IDE 2 (arduino.cc).
2. File > Preferences (Mac: Settings) > Additional boards manager URLs, paste:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x).
4. Tools > Manage Libraries: install **Adafruit BNO08x** and say yes to its extra libraries.

**B. Flash**

1. Plug OUT. USB-C cable (one that carries data) from the Mac to the XIAO.
2. File > Open `firmware/dart/kedge_dart/kedge_dart.ino`. A second tab, `kedge_logic.h`, opens with it.
3. Tools > Board > esp32 > **XIAO_ESP32S3**. Tools > Port: the one that appeared (`/dev/cu.usbmodem...`). Change nothing
   else.
4. Click the arrow (Upload). You should see: `Done uploading` or `Hard resetting via RTS pin`.
   No port, or an error: hold the tiny **B** button on the XIAO, tap **R**, let go of B, upload again, then tap R once.

**C. First look, still on USB**

| Do | You should see | If not |
|---|---|---|
| Tools > Serial Monitor, 115200 baud, "No line ending", tap R | `KEDGE v4.5 (v37) ready. 1/! pods down/up  2/@ leg out/back  3/# drills in/out` | wrong port, or not 115200 |
| type `z`, Enter | bare board: `0 device(s). Expect ...`. Wired dart: `I2C device at 0x40` (current sensor) and `0x4a` or `0x4b` (tilt sensor) | plug and USB out, check wires 25 to 32 |
| type `b`, Enter (wired dart) | roll, pitch and about `1.00 g` when still | as above |
| type `4`, Enter | `refused: no foot on this dart` | |

Nothing can move on USB alone: the motors get power only from the battery side.

**D. First look on its own power** (wired and meter-checked, WIRING.md)

1. Pull the USB cable. Video antenna clicked on. Hands away from the drills. Put the power loop plug in.
   You should see: nothing moves, nothing gets warm in 30 seconds. Anything hot or smelling: plug out at once.
2. On the phone or Mac join WiFi `KEDGE`, password `grappstar` ("no internet" is normal). Open `http://192.168.4.1`.
   You should see: `IDLE`, `INA219 ok`, `BNO085 ok`, a rail of 7 to 8.4 V, `battery ok`.
3. Hold a button on the page: that motor runs. Let go: it stops at once. The big STOP button stops everything.
4. Go on with BENCH_TEST.md, step 1. It says which way every motor must turn and which numbers to write down.

The board gets warm after a while with its WiFi on. That is normal; pull the plug when you are not using it.

#### Flashing again later over WiFi

USB unplugged, power loop plug in, Mac on WiFi `KEDGE`. Tools > Port > network port `kedge`, Upload. All motors stop and
the dart disarms when the upload starts.

#### Files

| File | What |
|---|---|
| `kedge_dart/kedge_dart.ino` | the sketch (hardware: pins, PWM, I2C, WiFi, web page, HTTP API) |
| `kedge_dart/kedge_logic.h` | all control logic (sequences, safety, flight detection, flight log), plain C++ |
| `WIRING.md` | pin map, meter checks, motor directions |
| `BENCH_TEST.md` | how to check every motor and sensor, and the numbers to write into the firmware |
| `API.md` | the HTTP interface the Jetson uses (contract C2), every status field and fault |
| `FAILURE_MODES.md` | what can go wrong and what the firmware does about it |
| `test/` | PC tests of the logic (motor model, synthetic flights) and a random-operation test |
| `sim/` | the real sketch compiled on Linux against simulated hardware, serving the real web page |
| `tools/sync_kedge_fw.sh` | copies this firmware into `kedge/fw/` (run it after every change; run_tests.sh checks it) |

#### For arduino-cli users

```
arduino-cli core install esp32:esp32 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli lib install "Adafruit BNO08x"
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3 --warnings all firmware/dart/kedge_dart
```

v4.5, 22 Dec 2026: esp32 core 3.3.12, Adafruit BNO08x 1.2.7: no warnings from the sketch, 1,026,295 B flash (30 %),
70,900 B RAM (21 %). On this board `CDCOnBoot=default` means Enabled and `CDCOnBoot=cdc` means Disabled (the sketch then
refuses to compile, on purpose).

#### Driving it

- Web page: join `KEDGE`, open `http://192.168.4.1`. Hold a button or key to run, release to stop.
- Serial Monitor: type a key and press Enter, each press runs 1.5 s.
- Page buttons `video on` / `video off` (optional switch, WIRING.md); third status line: battery, orientation, video.
- Keys: `1`/`!` pods down/up, `2`/`@` righting leg out (over the nose)/back (fold), `3`/`#` drills in/out (`4`/`$`
  refused: no foot), space or `s` STOP,
  `a` auto-anchor, `r` release, `A` arm/disarm (auto-anchor on landing), `+`/`-` speed, `i` current, `b` attitude,
  `p` status, `f` flight log summary, `z` I2C scan, `h` help.
- Jetson: see `API.md`.

#### Safety built in

- All motors are off from the first lines of `setup()`. If the chip resets, the DRV8833 inputs fall low and the
  motors coast.
- Every manual run has a deadman (350 ms on WiFi, 1.5 s per Serial key) and a total hold cap (8 s, 2 s without the
  INA219). A motor driven into an end stop stops on stall.
- WiFi client gone: manual motors stop at once. A running anchor or release sequence carries on (it is autonomous and
  has its own limits).
- Over-current trip 2000 mA, low rail (under 5.6 V while driving), sequence time limits, jam detection in release.
- All safety runs in its own task every 5 ms with a 2 s watchdog; a stuck web client or Serial port cannot block it.
- After a brownout or watchdog reset the dart boots with motors off and reports `FAULT` until `/stop`, `/auto`, `/release` or `/arm`.
- INA219 missing: manual keys only (on timers), auto and release refused. BNO085 missing: no arming, no flight log.
- A stuck I2C bus is recovered (9 clocks and a Wire restart). If the web loop hangs for 30 s while nothing moves, the
  dart is not armed or in flight, and no OTA upload runs, it restarts itself.
- `/auto` refuses when the battery is critical (6.4 V at rest; `/release` always runs). In soil the pods are
  milled down in pulses (up to 150 s; loam about 90 s). Released drills that stick are rocked before `DRILL_JAM`.
- A dart on its side or back is righted first (one motor at a time, drills off, 6 moves at most, then fault
  `NOT_UPRIGHT`); the leg's far stop in air is normal; the pods never deploy with the leg out.
- The deploy guard stops the pods when the drill pair reaches 67 % of its stall (`depth_limited`): the main safeguard
  that the drills can still be backed out in firmer loam.
- v4.5: the drills are at full speed before their tips touch the ground, they run on until the tail is back down, and an
  anchor with the tail still up says so (`tail_up`).
- **Power on with the leg and the pods folded** (drive them to stall toward fold with `@` and `!` before loading the
  dart). The firmware counts their travel from power-on to tell a jam from the fold stop.

#### Tuning

The current limits and travel times in `kedge_logic.h` (`struct Tuning`) are guesses from motor data and older bench
numbers at 8 V. Measure the real ones with BENCH_TEST.md steps 3 to 5 and 9 and write them in at step 10. Then run the PC
tests, `tools/sync_kedge_fw.sh`, and upload.

#### PC tests

```
cd firmware/dart/test && ./run_tests.sh
```

Needs g++ and python3 (Mac: run `xcode-select --install` once for g++). Prints every check and `ALL PASS`, runs the
fuzz test, then checks the JSON files the tests wrote (into `test/out/`).

If `make` is found it also runs the whole simulator suite below (about 2 minutes). That part needs Linux, make,
node 18 or newer and Playwright with Chromium (`npm i playwright && npx playwright install chromium`). Without node the
browser check is skipped; node without Playwright makes the run fail. `./run_tests.sh --quick` runs only the logic
and fuzz checks (seconds, any OS).

#### Simulator (Linux, optional)

Needs Linux, g++, make, pthread, python3, and for the page check node 18+ with Playwright and Chromium
(`npm i playwright && npx playwright install chromium`).

```
cd firmware/dart/sim && make && python3 test_sim.py      # 16 HTTP tests against the real sketch
python3 test_jetson_client.py                            # 10 tests: the Jetson's own dart client against the real sketch (C2)
node test_page.js                                        # 12 checks of the web page in headless Chromium (one logged 409 is expected)
./kedge_sim --port 8790                                  # then open http://localhost:8790 (the real web page)
```

`/sim/launch`, `/sim/state` and `/sim/set?k=v` drive the simulated hardware (see `sim/sim_main.cpp`).


# 9. Jetson setup

The Jetson already runs JetPack 6.2 (Ubuntu 22.04, Python 3.10) from the SD card with WiFi and SSH. Keep numpy
below 2 and do not pip install opencv-python (both broke things in August).


*From `jetson/README.md`:*

## GrappStar rover software (Jetson)

This folder is the software that runs on the rover's Jetson Orin Nano. It talks to the base station (USB serial),
the KEDGE dart (WiFi), and two cameras, and it serves the operator page in a web browser.

Run everything from this folder (`jetson/`) with `python3 -m grappstar <command>`.
Every command has `--help`, for example `python3 -m grappstar serve --help`. If this README and `--help`
disagree, `--help` is right (and please fix this README).

Marked **NOT VERIFIED** below: things nobody has checked on the real hardware yet.

**Checked on the real Jetson (11 Dec 2026, JetPack 6.2 L4T R36.4.7, Python 3.10, numpy 1.26):** install,
`check_env` (no problems), `selftest` ALL PASS, fast tests (15 min), operator page in sim from a laptop to DONE, the desk window with the real Kiyo X, Kiyo X
intrinsics (`calib/intrinsics.json`). Found there:

- An old `pip install opencv-python` in `~/.local` hides NVIDIA's OpenCV (no GStreamer). Fix:
  `python3 -m pip uninstall opencv-python`; `check_env` must then show OpenCV 4.8.0 with GStreamer YES.
- Firefox on JetPack 6.2 is a snap and does not start. On the Jetson's own screen use `python3 -m grappstar desk`
  (a desktop window, no browser); phones and laptops still use the web page.
- Kiyo X USB ID is 1532:0e06 (the rule now has it). 1280x720 MJPG gives about 50 fps in room light, 1080p 30.
- The lens calibration (`calib/intrinsics.json`) is used from 12 Dec on; before that the app ignored it until
  `calibrate mount` was done. Ranges stay marked rough until the camera is mounted and `calibrate mount` is run.
- Base board (12 Dec, bare ESP32-S3 on USB, the older firmware base-2.0.0): ping, status, STOP and restart
  work; 10 min of ping + status, about 22,000 commands, 0 errors, ping median 1.8 ms, max 8.1 ms. Not tested: motors,
  switches, battery sense, unplugging USB while the app runs.
- Dart board (12 Dec, bare XIAO on USB, the older firmware v4.4): boots, KEDGE WiFi, status (127 reads, 0 errors) and stop.
  It was reported very hot after about 40 min. Warm is normal with the WiFi on; if you cannot keep a finger on it, unplug
  it and look for a short before powering it again (firmware/dart/README.md).
- Joining KEDGE on the built-in WiFi takes the Jetson off the home network, and it did not rejoin by itself afterwards
  (about 20 min offline). Plug in Ethernet before a dart test.
- Capture dongle (13 Dec, no receiver): USB 534d:0021, YUYV 720x480 at 30 fps, 30 s with 0 failed reads, black frames.
  Fixed names installed: /dev/grappstar-base and /dev/grappstar-dartcam work. The first base command right after
  plugging in can come back BAD_JSON (board still booting); retry.
- The calibration board can be a laptop screen: show a 10 x 7 square board full screen, measure a square
  (it was 21 mm on the laptop used) and pass it as `--square`.

### Contents

0. What you need
1. Get the code
2. Install
3. Test with no hardware
4. Plug in the base
5. Cameras
6. Dart WiFi (and how the operator connects)
7. Calibrate the rover camera (7b: the dart camera)
8. Operator page tour and a full dry mission in sim
9. First real mission checklist
10. Troubleshooting
11. File map
12. Re-learn on your own footage
13. How well the dart vision works (synthetic tests)

Command summary:

| Command | What it does |
|---|---|
| `python3 -m grappstar desk` | desktop window on the Jetson's monitor: both cameras, STOP (Esc), mission, prompts, target, base, dart, log. Starts the server itself and stops it (and the cameras) when the window closes. `desk --sim` for the simulator |
| `python3 -m grappstar serve` | operator page at `http://<jetson>:8080`. Options: `--sim`, `--port 8080`, `--base /dev/grappstar-base`, `--dart 192.168.4.1`, `--rover-cam /dev/grappstar-rovercam`, `--dart-cam /dev/grappstar-dartcam`, `--fourcc YUYV` or `MJPG` |
| `python3 -m grappstar cameras` | list cameras and the formats they offer |
| `python3 -m grappstar base status` / `ping` / `monitor` | talk to the base. `monitor` prints telemetry live (Ctrl+C stops). Only one program can hold the base port at a time (serve, monitor, console, cmd): a second one says "port busy" |
| `python3 -m grappstar base cock` / `fire` / `tow --max-n 40` / `reel` / `retrieve` | one base action. The command stays until the action has ended (the base stops its motor when nobody talks to it), Ctrl+C stops it. `fire` asks you to type FIRE. `base stop` lets a held tow go |
| `python3 -m grappstar base cmd '<json>'` | send one raw command, e.g. `'{"cmd": "status"}'` |
| `python3 -m grappstar base console` | one connection that prints telemetry (twice a second) and every event, and sends what you type: a word (`stop`, `estop`, `status`), a word with `key=value` pairs (`reel duty=0.3 max_n=20 until=stop`) or a JSON line. `quit` ends. Use it for calibration (watch the tension, type `stop`) |
| `python3 -m grappstar dart status` | one dart status reading |
| `python3 -m grappstar dart key <c> --hold <s>` | hold a dart motor key for s seconds |
| `python3 -m grappstar dart auto` / `release` / `flightlog` | auto anchor, release sequence, download the flight log |
| `python3 -m grappstar mockbase --pty` | fake base for testing; prints a pty path to use as `--base` |
| `python3 -m grappstar calibrate intrinsics` / `mount` | rover camera calibration (step 7) |
| `python3 -m grappstar.vision.calibrate dart --images ...` | dart camera (fisheye) calibration (step 7b) |
| `python3 -m grappstar replay <logdir>` | re-run the vision on a recorded mission |
| `python3 -m grappstar learn extract` / `latency` / `flight` / `terrain` | re-learn the vision numbers on your own footage (section 12) |
| `python3 -m grappstar selftest` | run checks that need no hardware |

---

### 0. What you need

- Jetson Orin Nano Super with JetPack 6.2 on its SD card (already done in August: hostname `GrappStar`).
- Internet for the Jetson during install (home WiFi or Ethernet).
- A way to type on it: monitor and keyboard, or SSH from the Mac: `ssh <your user>@GrappStar.local`
  (or the IP address, which was 192.168.0.249 on home WiFi in August).
- For later steps: the base station (ESP32-S3 DevKitC-1) and a USB cable, the Razer Kiyo X, the RC832 receiver and
  the DIGITNOW USB capture dongle, the KEDGE dart, a phone or laptop for the operator page.
- A printed checkerboard for step 7.

Two things learned in August that this kit works around:

- snap is broken on JetPack 6.2. Use `apt` for everything, never `snap`.
- numpy must stay below 2. pip once upgraded it to 2.x and broke system packages. The install keeps it at 1.x.

### 1. Get the code

On the Jetson:

```bash
cd ~
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/HarryHYu/GrappStar.git
cd GrappStar
git checkout dart-v1
cd jetson
```

- `GIT_LFS_SKIP_SMUDGE=1` skips the big caliper photo PDF (145 MB). The Jetson does not need it.
- To update later: `cd ~/GrappStar && git pull`.

### 2. Install

```bash
cd ~/GrappStar/jetson
bash setup/install.sh
```

It asks for your password (sudo). What it does, in order:

1. apt installs `python3-numpy python3-serial python3-pytest python3-pip v4l-utils network-manager`.
2. OpenCV: JetPack normally already has OpenCV for Python (NVIDIA's build, with GStreamer). If `import cv2` already
   works the script leaves it alone. Only if it is missing does it run `apt install python3-opencv`.
   Why not `pip install opencv-python`? The pip version has no GStreamer, carries its own JPEG and video libraries
   (August's JPEG mismatch was exactly this kind of clash), and can drag numpy up to 2.x.
3. `pip install --user -r requirements.txt` for anything apt did not provide. The file pins `numpy>=1.21,<2`.
4. Adds you to the groups `dialout` (serial ports) and `video` (cameras).
5. Installs `setup/99-grappstar.rules` so the devices get fixed names:
   `/dev/grappstar-base`, `/dev/grappstar-base-uart`, `/dev/grappstar-rovercam`, `/dev/grappstar-dartcam`.
   `/dev/grappstar-base` needs the base's USB serial number: step 4 sets it. Until then that name is missing.
6. Runs `setup/check_env.py` and prints a report.

Then **log out and back in** (or `sudo reboot`) so the new groups work.

Check any time with:

```bash
python3 setup/check_env.py
```

Look for: numpy 1.x, cv2 with `V4L2 YES` (and `GStreamer YES` on the Jetson), pyserial, groups dialout and video yes.

Optional: start the operator page automatically at boot (do this after step 3 works):

```bash
bash setup/install.sh --service
systemctl status grappstar          # should say "active (running)"
journalctl -u grappstar -f          # live log, Ctrl+C to leave
```

The service runs `python3 -m grappstar serve --port 8080` as your user from this folder, and restarts it if it
crashes. While the service runs, do not also start `serve` by hand (both want port 8080). Stop it with
`sudo systemctl stop grappstar`, remove it from boot with `sudo systemctl disable --now grappstar`.

Optional: onnxruntime-gpu for a GPU terrain model. Not needed to run anything. See the note at the bottom of
`requirements.txt` (Jetson AI Lab wheel, NOT VERIFIED).

Optional: maximum performance mode (already set in August): `sudo nvpmodel -q` shows the mode. `jtop` shows load.

### 3. Test with no hardware

Nothing needs to be plugged in for this step. It also works on a PC.

```bash
cd ~/GrappStar/jetson
python3 -m pytest                  # all tests; ends with "N passed"
python3 -m grappstar selftest      # quick checks, prints PASS or FAIL per check
python3 -m grappstar serve --sim   # operator page with a simulated base, dart and cameras
```

With `serve --sim` running, open the page:

- on the Jetson itself: `http://localhost:8080`
- from the Mac or phone on the same network: `http://GrappStar.local:8080` or `http://<jetson IP>:8080`
  (find the IP with `hostname -I`).

You should see both camera views moving (simulated) and base and dart status updating. Ctrl+C in the terminal
stops the server. Step 8 walks through a whole simulated mission.

Test the real base client against a fake base (two terminals):

```bash
python3 -m grappstar mockbase --pty           # terminal 1: prints a path like /dev/pts/5
python3 -m grappstar base ping --base /dev/pts/5    # terminal 2, using the path it printed
```


### 4. Plug in the base

**Battery unplugged.** For this step the base runs from USB only: the Jetson's USB powers the DevKitC. Do not connect
the big battery or the motor yet (if you are following the build guide, they are already wired: battery
unplugged, just check the USB port). Any time you change wiring, unplug the battery first.

Why this step matters: the base (ESP32-S3 DevKitC) and the dart (XIAO ESP32S3) show up on USB with the same ID,
303a:1001. To tell them apart, the Jetson remembers the base's own USB serial number (each board has a different
one, it looks like `F4:12:FA:12:34:56`). Then `/dev/grappstar-base` only ever points at the base.

1. Battery unplugged. Unplug the dart's USB cable from the Jetson if it is plugged in. Only the base may be plugged
   in by USB for this step.
2. Plug a USB cable from the Jetson into the DevKitC port marked **USB** (the ESP32-S3 native port), not the one
   marked UART or COM. Check it is seen:

   ```bash
   lsusb                              # expect a line with 303a:1001 (Espressif)
   ls /dev/ttyACM*                    # expect /dev/ttyACM0
   ```

3. Save the base's serial number:

   ```bash
   bash setup/install.sh --no-apt
   ```

   It prints `ESP32-S3 board on /dev/ttyACM0, serial ...` and asks "Is only the base plugged in?". Answer `y`.
   It writes the serial into the installed rule and prints `base serial ...`.
   If it says more than one board is plugged in, unplug the dart and run it again.
   By hand instead: `udevadm info -q property -n /dev/ttyACM0 | grep ID_SERIAL_SHORT`, then
   `bash setup/install.sh --no-apt --base-serial <that value>`. Running install.sh again later keeps the saved
   serial. New base board? Run it again with `--base-serial <new value>`.
4. Unplug the base's USB cable and plug it back in. Check the name appeared:

   ```bash
   ls -l /dev/grappstar-base
   ```

   `/dev/grappstar-base -> ttyACM0` means it worked. If you used the UART port instead you get
   `/dev/grappstar-base-uart`; move the cable to the USB port.
5. Talk to it:

   ```bash
   sudo systemctl stop grappstar       # only if you installed the service: it holds the port and the cameras
   python3 -m grappstar base ping      # expect a reply with "ok": true
   python3 -m grappstar base status
   python3 -m grappstar base monitor   # telemetry lines about 10 per second, Ctrl+C stops
   ```

6. Only after this works, and following the base build guide: battery unplugged, wire the power side, then
   connect the battery last.

Now the dart may be plugged into the Jetson by USB too: it never gets the base's name. As a second guard, the
software only treats a port as the base once a valid base reply (a C1 JSON line) arrives, so it never sends base
commands to the dart.

The base firmware must use the native USB CDC (Arduino IDE: "USB CDC On Boot: Enabled", "USB Mode: Hardware CDC and
JTAG"). The base talks JSON lines (contract C1, `firmware/base/PROTOCOL.md`).

### 5. Cameras

**Battery unplugged** before connecting the RC832 receiver's power. Always screw the antennas onto the RC832 and onto
the dart's Caddx Ant VTX before powering them: a VTX powered without an antenna can burn out.

1. Plug in the Kiyo X and the DIGITNOW capture dongle (USB). Connect the RC832 video out (yellow) to the dongle's
   video in. Battery unplugged while you wire the RC832 power; power it as its label says (NOT VERIFIED which
   supply on the rover).
2. If the boot service is installed, stop it first (it holds the cameras): `sudo systemctl stop grappstar`.
   List the cameras:

   ```bash
   python3 -m grappstar cameras
   ls -l /dev/grappstar-rovercam /dev/grappstar-dartcam
   ```

   If a name is missing, run `lsusb`, find the camera's `ID vvvv:pppp`, and fix the line in
   `setup/99-grappstar.rules` (both IDs verified: Kiyo X 1532:0e06, dongle 534d:0021). Then rerun
   `bash setup/install.sh --no-apt` and replug.
3. See exactly which formats each camera offers:

   ```bash
   v4l2-ctl -d /dev/grappstar-rovercam --list-formats-ext
   v4l2-ctl -d /dev/grappstar-dartcam --list-formats-ext
   ```

   Look for `YUYV` and `MJPG` and the sizes listed under each.
4. Pick the format. The software always asks for a format explicitly, because on JetPack the default path through
   NVIDIA's JPEG library failed in August (Cheese crashed). Default is YUYV:

   ```bash
   python3 -m grappstar serve --fourcc YUYV     # safe, works at lower resolutions
   python3 -m grappstar serve --fourcc MJPG     # needed for 1920x1080 on the Kiyo X
   ```

   If the picture is black or you see JPEG errors with one, try the other.
5. Dart video: power the dart (its VTX transmits). On the RC832, press the button to step through channels until
   the picture is clean. The RC832 must be on the same band and channel as the Caddx Ant VTX (the VTX shows its
   channel with its LED or button; see its manual). Snow means wrong channel, no antenna, or too far.
6. Start `serve` and check both views on the page. The dart view is analog: some snow and dropouts are normal,
   and the software marks bad frames and skips them for vision.
7. The dart camera is a fisheye: calibrate it once (section 7b). The analysis works on the interlaced frames as
   they come (`--deinterlace none`, the default; it was tested that way). Its video reaches the Jetson a little late
   (the capture delay, 0.06 s assumed): measure it after the first shots (section 12, step 1).

### 6. Dart WiFi (and how the operator connects)

The dart is a WiFi access point: name **KEDGE**, password **grappstar**, address **192.168.4.1**. The Jetson must
join it to control the dart. At the same time the operator's phone or laptop must reach the Jetson's page.

#### The plan

- The Jetson's built-in WiFi joins KEDGE. Always.
- The operator connects in one of three ways. **Start with A** (nothing extra to buy). Move to B or C for real
  missions if A is slow or drops.

| Option | Operator connects to | Page address | Good | Bad |
|---|---|---|---|---|
| A | KEDGE too | `http://<Jetson KEDGE IP>:8080` | nothing extra, simplest | all video goes through the dart's small ESP32 radio, which also carries the dart's own commands. NOT VERIFIED how well it copes |
| B | Jetson hotspot GRAPPSTAR-ROVER on a USB WiFi adapter | `http://10.42.0.1:8080` | separate radio for video | needs a USB WiFi adapter with Linux AP mode support |
| C | travel router plugged into the Jetson's Ethernet | Jetson's address on the router | most reliable | one more box to power |

The ESP32 access point allows only a few clients at once (4 by default), so with option A keep it to the Jetson and
one operator device.

#### Join KEDGE from the Jetson

Do the install (step 2) first: once the built-in WiFi is on KEDGE, the Jetson has no internet through it.

Power the dart, then on the Jetson:

```bash
nmcli device                                  # find the WiFi interface, usually wlP1p1s0
nmcli device wifi list                        # KEDGE should be listed
sudo nmcli device wifi connect KEDGE password grappstar ifname wlP1p1s0 name kedge
# KEDGE has no internet: never use it as the default route
# keep retrying when the dart is off, and prefer it over home WiFi
sudo nmcli connection modify kedge ipv4.never-default yes ipv6.method ignore \
    connection.autoconnect yes connection.autoconnect-priority 10 connection.autoconnect-retries 0
ping -c 3 192.168.4.1
python3 -m grappstar dart status
```

Replace `wlP1p1s0` if `nmcli device` shows a different name. Back to home WiFi for updates:
`nmcli connection up <home wifi name>` (list names with `nmcli connection show`).
Note: with priority 10, the Jetson picks KEDGE whenever the dart is on.

Dart commands:

```bash
python3 -m grappstar dart status            # phase, battery, motors
python3 -m grappstar dart key 2 --hold 1.0  # hold "leg out" (the righting leg) for 1 s
python3 -m grappstar dart auto              # auto anchor sequence (righting first if the dart is not belly down)
python3 -m grappstar dart release           # release sequence
python3 -m grappstar dart flightlog         # download the last flight log
```

Dart keys (firmware v4.5): `1` pods down, `!` pods up, `2` righting leg out (over the nose), `@` leg back (fold), `3` drills in,
`#` drills out. Quote the symbols in the shell, e.g. `dart key '!' --hold 1.0`. `4` and `$` do nothing: `no foot on this dart`.

#### Tell the Jetson how the IMU sits in the dart

The dart's flight log is in the BNO085 chip's own axes. The bench test in `firmware/dart/BENCH_TEST.md` (step 7)
finds how the chip sits in the hull. Write it as three entries: which chip axis points along the nose (body x),
which points left (body y) and which points up when the dart lies level (body z), with a minus sign where the chip
axis points the other way. Examples: `x,y,z` (chip matches the dart), `y,-x,z` (chip turned 90 degrees). Put it in
`settings.json` (below) as `"imu_axes": "y,-x,z"`, or pass `--imu-axes y,-x,z` to `serve`. A mirrored entry (for
example `y,x,z`) is refused: one sign is wrong.

#### Settings file

Copy `settings.example.json` to `settings.json` in this folder and edit it once. `serve` (and the boot service)
read it, so you do not have to type options. Options typed on the command line still win. Keys: `base`, `dart`,
`rover_cam`, `dart_cam`, `fourcc`, `rover_fourcc`, `rover_size`, `dart_size`, `tow_limit`, `range_m` (measured landing distance,
0 = computed), `no_drag_in` (true switches the gentle wind-in off), `imu_axes`, `deck_height`, `dart_cam_calib` (section 7b), `dart_hfov_deg` (lens guess without a calibration, default 135),
`dart_aspect` (`4:3` or `16:9`), `dart_video_latency_s` (capture delay, section 12, default 0.06).

#### Quick switch: `setup/field.sh` (option A, no sudo)

```bash
bash setup/field.sh field    # dart on first: joins KEDGE, checks the dart answers, prints the phone address
bash setup/field.sh home     # back to the home WiFi (remembers which one; retries for about 3 min)
bash setup/field.sh status   # which network, and the page address
```

Its connection `grappstar-kedge` never starts by itself, so at home the Jetson does not jump to the dart when the
dart is switched on (the `kedge` connection below, priority 10, does). The desk window also shows the phone address
at the bottom right.

#### Option A: the operator joins KEDGE too

1. On the Jetson, find its KEDGE address:

   ```bash
   ip -4 addr show wlP1p1s0         # look for "inet 192.168.4.x"
   ```

2. Phone or laptop: join WiFi KEDGE (password grappstar). It will say "no internet": choose to stay connected
   (Android asks; turn off "switch to mobile data" if it keeps leaving).
3. Open `http://192.168.4.x:8080` (the x from step 1). `http://GrappStar.local:8080` may also work (mDNS works on
   iPhone and Mac, not on every Android).

#### Option B: hotspot on a USB WiFi adapter

1. Plug in the USB WiFi adapter. `bash setup/hotspot.sh list` shows it (a name like `wlx...`).
2. Start the hotspot (it also starts at every boot from now on):

   ```bash
   bash setup/hotspot.sh up                 # picks the USB WiFi adapter
   bash setup/hotspot.sh up wlx00c0ca123456 # or name it
   ```

   It only ever uses a USB adapter. It refuses the built-in WiFi and the interface the `kedge` connection uses,
   and says "No USB WiFi adapter found" if none is plugged in.

   This runs `nmcli device wifi hotspot ifname <adapter> con-name grappstar-hotspot ssid GRAPPSTAR-ROVER
   password grappstar`.
3. Operator: join **GRAPPSTAR-ROVER** (password grappstar), open `http://10.42.0.1:8080`.
4. Stop it: `bash setup/hotspot.sh down`. Status: `bash setup/hotspot.sh status`.

Do not run the hotspot on the built-in WiFi: that radio is on KEDGE.

#### Option C: travel router on Ethernet

1. Set up the travel router as a normal WiFi router (its own WiFi name and password, DHCP on). Plug a cable from
   one of its LAN ports to the Jetson's Ethernet port.
2. On the Jetson:

   ```bash
   nmcli device                                    # find the Ethernet name, usually eth0 or enP8p1s0
   sudo nmcli connection add type ethernet ifname eth0 con-name rover-lan ipv4.method auto \
       connection.autoconnect yes
   ip -4 addr show eth0                            # the Jetson's address on the router
   ```

   Replace `eth0` with the name `nmcli device` showed.

3. Operator: join the router's WiFi and open `http://<that address>:8080`. In the router's admin page you can
   reserve that address so it never changes.

### 7. Calibrate the rover camera

The rover aims the base at things it sees, so it must know how its camera maps pixels to angles (intrinsics) and
how the camera sits on the rover (mount: height and tilt).

You need: the rover camera plugged in (`/dev/grappstar-rovercam`, step 5) and a printed checkerboard.
Run every command from this folder (`jetson/`). Files go into `calib/`. Every command has `--help`.

#### Print the checkerboard

- **9 by 6 inner corners** (that is 10 by 7 squares), **25 mm squares**. A generator such as calib.io
  ("Checkerboard", 10 columns, 7 rows of squares, 25 mm) or OpenCV's `pattern.png` works.
- Print at 100 percent ("actual size", no "fit to page"). Measure a square with calipers.
- `--square` is in **metres**: 25 mm is `--square 0.025`. If you measured 25.3 mm, type `--square 0.0253`
  (not 25.3: that would be 1000 times too big).
- Tape it flat on something stiff (cardboard, a clipboard). A bent board gives bad results.

#### Intrinsics

1. Stop the operator page if it is running (it holds the camera): `sudo systemctl stop grappstar`.
2. Take 20 pictures of the board:

   ```bash
   python3 -m grappstar snap --n 20
   ```

   Before each picture, hold the board in a new place: near and far, left, right, top, bottom corners, and
   tilted. Keep it still, avoid glare, then press Enter. The pictures are saved as `calib/images/snap_00.png`
   to `snap_19.png`.
3. Work out the intrinsics from them:

   ```bash
   python3 -m grappstar calibrate intrinsics --images calib/images/*.png --square 0.025
   ```

4. It prints the result and saves `calib/intrinsics.json`. Check `rms` (the error in pixels): under 0.5 is good,
   over 1 means take the pictures again. `n_used` is how many pictures it could use.

#### Mount

1. Fix the camera in its final position on the rover. If it moves later, redo this part.
2. Rover on flat ground. Lay the board flat on the ground in front of it, all of it in view.
3. Take one picture, then work out the mount:

   ```bash
   python3 -m grappstar snap --n 1 --out calib/ground
   python3 -m grappstar calibrate mount --image calib/ground/snap_00.png --square 0.025
   ```

   It uses `calib/intrinsics.json` from the step above automatically (it prints "using intrinsics"). If it
   prints a WARNING about an uncalibrated camera instead, do the Intrinsics part first.
4. It saves camera height, pitch and roll to `calib/rovercam.json`. Check the height against a tape measure.
5. Check: put an orange object at a distance you measured with a tape (for example 5.0 m) from the ground point
   under the front of the rail, click it on the page, and compare the range the page shows
   (it adds the camera offset by itself). Within about 5 percent is good.

### 7b. Calibrate the dart camera (fisheye)

The Caddx Ant in the dart nose is a fisheye: it bends straight lines, and the 720x480 capture squeezes a 4:3
picture, so its pixels are not square. The software turns every dart frame into a plain 100 degree view before it
looks for the horizon, the landing ground or the aerial map. For that it must know the lens. Until you calibrate it
uses a guess (an even fisheye with a 135 degree horizontal view, from the "165 degree" on the box). The guess is
fine for the landing verdict, but the aerial map and the horizon near the picture edges get better with a measured
lens. It takes about 10 minutes and you do it once.

You need: the same printed checkerboard as in section 7 (9 by 6 inner corners, 25 mm squares, taped flat on
cardboard), the dart powered with its VTX on, the RC832 on the right channel, and the dart view working on the
page (section 5). Good, even light (daylight indoors, no sun glare on the board).

1. Stop the page if it runs: `sudo systemctl stop grappstar`.
2. Take 60 pictures, one per second, while you move the board in front of the dart nose:

   ```bash
   python3 -m grappstar snap --dev /dev/grappstar-dartcam --fourcc YUYV --size 720x480 --fps 30 --n 60 --interval 1 --out calib/dartboard
   ```

   During that minute hold the board 15 to 40 cm from the nose and move it slowly through the whole picture:
   centre, then each of the four corners and each edge (the corners matter most: that is where the fisheye bends),
   near and far, and tilted up to about 45 degrees. Hold still for a moment at each place. Some pictures will have
   snow; that is fine.
3. Work out the lens:

   ```bash
   python3 -m grappstar.vision.calibrate dart --images calib/dartboard/*.png --square 0.025
   ```

   It prints the horizontal field of view and the error in pixels (`rms`). Under 1 px is good. If it says the
   board reached less than 60 percent of the picture, record again and go further into the corners. It saves
   `calib/dartcam.json`.
4. Put it in `settings.json` (it is already the default path): `"dart_cam_calib": "calib/dartcam.json"`. The page
   writes "dart lens: calibrated" in the system log at start (`runs/system.jsonl`).

Tested on synthetic pictures (`tests/test_lens.py`): 24 noisy board pictures through a 145 degree fisheye give the
field of view back within 0.1 degree and every pixel's direction within half a degree.

If you change the camera's picture shape in its menu (4:3 or 16:9), calibrate again (or set `"dart_aspect"`).

### 8. Operator page tour and a full dry mission in sim

Start the simulator and open the page (step 3):

```bash
python3 -m grappstar serve --sim
```

What is on the page (layout may differ a little from this list):

- **Camera views**: rover camera and dart camera, live. Tap (or click) the rover view to mark a target, or press
  **Auto target**.
- **Base** telemetry: state, launcher (REST or LOADED, or NOT KNOWN SAFE when the link is down), how far it is drawn, line out, pull on
  the line (worked out from the motor current), current, battery, contacts, fault.
- **Dart** telemetry: link, phase (IDLE, ARMED, FLIGHT, LANDED, ANCHORING, ANCHORED, RELEASING, FAULT), battery, warnings.
- **Mission**: current step, history, **Preflight**, **Start mission**, **Abort**, and the **prompt** card.
  The mission stops and asks you before each big move. The confirmations, in order: **Base may move**, **Rover in
  place**, **Cock**, **Fire** then **FIRE NOW** (two presses), and the landing verdict (**Anchor** or **Retrieve and
  reshoot**). After "Base may move" the base is LIVE: it also moves between prompts.
- **LAUNCHER LOADED** (red banner at the top): the launcher is drawn or being drawn. Hands off the rail. It cannot be let down
  again: only a shot into a clear area, line tied to the dart, empties it.
- **Recover dart**: when a mission was aborted while the dart is still out or the launcher was left drawn. It releases the dart if
  needed, offers the shot into a clear area for a drawn launcher, and reels the dart home. Keep clear of the line.
- **Target and settings**: distance and direction of the target. The rail is fixed at 34 degrees, so the dart always lands at about the
  same distance (computed: 6.0 m with three springs, 4.4 m with two, 2.0 m with one; the base tells the page how many are set). The page
  tells you how far to turn and drive the rover so that the target sits there. A typed distance is measured from the ground under the
  front of the rail; a tapped target gets the camera offset by itself. After the first shots measure the real landing distance with
  a tape and enter it under **Landing distance m, measured**: from then on that number counts.
- **Tow limit** at the dart (1 to 50 N).
- **Wind the line in gently while the dart drills in** (on by default): while the dart reports that it is drilling, the base takes in the
  loose line and then a centimetre at a time, so that the drills are pressed into the ground a little. Switched off, the dart
  anchors without it.
- **Landing zone**, **Mosaic**, **Flight**: the verdict (GO, NO_GO or UNSURE with reasons), the aerial map from the dart video, the
  flight analysis.
- **Manual**: **Cock**, **Retrieve**, **Clear fault**, **Recover dart**, record on or off; hold-to-run jogs of the motor
  (back = wind line in, stops by itself at 10 N; forward = only as far as the first tooth); the dart keys (1 ! pods, 2 @ righting
  leg, 3 # drills).
- **STOP** and **ESTOP** (both: motor off now). Always visible at the top. Keyboard: **Esc** is STOP from anywhere
  on the page (Space too, when you are not typing). Holding STOP for 1 s is ESTOP. Know where they are before you
  press anything else.

Security note: the page needs no setup. The server puts a fresh session token into the page each time it
starts, and every button press must carry it, so another web site cannot press buttons for you. After a server
restart the page reloads itself to get the new token. Anyone on the same WiFi can still open the page, so for a
password add `--token SOMEPASSWORD` to `serve` and open `http://<jetson>:8080/?token=SOMEPASSWORD` once on each
phone or laptop (it remembers it). This is plain HTTP, not encryption. STOP and ESTOP always work from the page,
with or without a token.

The mission steps, in order (the page highlights the current one; `base/spec/D51.md` section 6):

| Step | What happens | You do |
|---|---|---|
| PREFLIGHT | links, faults, dart seated, battery, videos, a target set | fix what it lists, then Retry; then confirm "Base may move" |
| AIM | the rail is fixed at 34 degrees; the page says how far to turn the rover and how far to drive it so the target is at the landing range | turn and place the rover, press Rover in place |
| COCK | the base draws the launcher in about 25 small steps and winds the loose line in after each one, about a minute | confirm Cock |
| ARM | the dart's landing detector is armed (it only records; you decide on anchoring) | |
| FIRE | two confirmations; the base winds the line tight once more, and about 10 seconds later the dart flies | Fire, then FIRE NOW |
| FLIGHT | waits for the dart to say LANDED (or the dart video to go still) | |
| LANDING_ZONE | landing report, map, verdict; the base is told how much line is out | Anchor, or Retrieve and reshoot |
| ANCHOR | the dart rights itself if it is not belly down (righting leg from its back, pods from a flank), then the pods go down with the drills turning while the base winds the line in gently | if it reports warnings (for example `tail_up`: the drills are not all the way in), choose Tow anyway or Release and reshoot; if it cannot right itself (NOT_UPRIGHT), Release and reshoot or Force anchor from the camera picture |
| CHECK | a gentle test pull (15 N) must reach the check tension and hold it | |
| TOW | wind in up to the tow limit and hold; with the dart close the base lowers the limit, because the line then pushes the carriage back (40 N only from 2.3 m, 50 N from 4 m; with one spring half of that) | drive the rover gently, then Take up slack or Rover free |
| RELEASE | base stops (the gearbox holds the line), then the dart unscrews and folds | |
| RETRIEVE | the base reels the dart home at full speed down to 1.5 m, then slowly until it seats tail first in the carriage | |
| DONE | mission over; the log folder is shown | |

A NO GO verdict comes before the anchor: the dart is not anchored, so it comes straight home by RETRIEVE, and the
next shot starts at AIM.

If you abort after COCK and before FIRE, the launcher stays drawn and the red **LAUNCHER LOADED** banner shows. Press
**Recover dart** and fire into a clear area with the tether on, or Start a new mission.

Dry mission in sim, step by step:

1. Set the target first: tap it on the rover view, or press **Auto target**. Check the range and the advice.
2. Press **Preflight**. Everything should go green (base link, dart link, cameras, target). If it lists a
   problem, fix it and press Preflight again.
3. Press **Start mission**. Answer each prompt: Base may move, Rover in place, Cock, Fire, then FIRE NOW.
4. Watch the dart view: the simulated flight, impact and landing.
5. Read the landing verdict and look at the map. Press Anchor (or Retrieve and reshoot).
6. Follow the prompts through anchoring, the check pull, the tow, release and the retrieve.
7. Try **STOP** (or press Esc) and **ESTOP** in the middle of a second run and check the mission stops and says
   why. If the dart is still out or the launcher is loaded, press **Recover dart**.
8. Replay the recorded mission's vision:

   ```bash
   python3 -m grappstar replay <logdir>
   ```

   where `<logdir>` is the mission log folder (its path is printed in the terminal and shown on the page when
   the mission ends).

### 9. First real mission checklist

Before the first real launch:

- [ ] Steps 3 to 8 all worked. `python3 -m pytest` passes on the Jetson.
- [ ] Clear area: nobody in front of the launcher or anywhere along the flight path or the line. Check behind the
      target too. Everyone knows the shout for stop.
- [ ] Line tied to the dart tail and running straight from the drum through the hole in the carriage, laid so it cannot snag on the
      rover, feet or wires.
- [ ] Tow limit set, and you know what it is. The rule: the dart's hand-pull holding force (TEST_PLAN) minus 10 N;
      firmware cap 50 N at the dart, and lower with the dart close (the base caps it by the line out). Set it in two
      places: the base (`python3 -m grappstar base cmd '{"cmd": "set", "key": "limit_n", "val": 40}'`) and the Jetson
      (`settings.json` key `tow_limit`, or `serve --tow-limit <N>`, or the page's "Tow limit N at the dart" field).
      The default 40 N is only a start.
- [ ] Know the stop rule (the same in every GrappStar document):
      1. ESTOP or the page's STOP button.
      2. Pull lead #2's XT60 (motor off, the Jetson stays up).
      3. The main battery.
      Cutting power FREEZES a drawn launcher and a taut line; it does not release them. Treat both as live. A drawn launcher is emptied only by a shot.
- [ ] The base is live from the "Base may move" confirmation until DONE.
- [ ] Battery charged (3S full is 12.6 V), 20 A fuse fitted. Battery unplugged while you check any wiring.
- [ ] Antennas on the VTX and RC832 before power. Dart view clean on the page.
- [ ] Dart status OK (`python3 -m grappstar dart status`), base ping OK, preflight all green.
- [ ] Recording on, so you can replay it.
- [ ] Number of springs set on the base (`base cmd '{"cmd": "set", "key": "springs", "val": 2}'`): the page shows it with the
      computed distance.
- [ ] HARD PREREQUISITE before any tow: the pull calibrated with the luggage scale (firmware/base/CALIBRATION.md section 4). There is no
      force sensor, the limit is worked out from the motor current. The mission refuses the TOW step until the base says it is
      calibrated (`get tension_cal`).
- [ ] The line looked at once in the drawn launcher: straight, no loops.
- [ ] The landing distance is fixed by the launcher: place the rover for it, do not expect it to reach a far target.

### 10. Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| No `/dev/grappstar-base` | base serial not saved yet, rules not installed, cable in the UART port, charge-only cable, or a different USB ID | `ls /dev/ttyACM* /dev/ttyUSB*`, `lsusb` (expect 303a:1001). Use the DevKitC port marked USB and a data cable. With only the base plugged in, rerun `bash setup/install.sh --no-apt`, answer `y`, and replug (step 4). If lsusb shows another ID, edit `setup/99-grappstar.rules` |
| Only `/dev/grappstar-base-uart` | cable in the UART/COM port | move it to the port marked USB |
| `/dev/ttyUSB0` appears then vanishes (CH340) | brltty grabs it | `bash setup/install.sh --remove-brltty` |
| `Permission denied` on the serial port or camera | not in groups dialout or video yet | `groups` should list both. If not, `bash setup/install.sh --no-apt`, then log out and in (or reboot) |
| Base motion stops after 2.5 s with `HOST` "host silent" | nobody talks to the base any more: the program was closed or hangs | normal. Use `base console`, `serve` or the single commands, not a script that sends one line and exits |
| Base ping times out | wrong firmware USB mode, or another program has the port | check the firmware is built with "USB CDC On Boot: Enabled". Stop the service (`sudo systemctl stop grappstar`) or other `serve` before using `base` commands |
| Camera black, or JPEG errors like "Corrupt JPEG data" | format mismatch with NVIDIA's JPEG library (seen in August) | set the format explicitly: `--fourcc YUYV`, or `--fourcc MJPG` if YUYV does not offer the size. Check sizes with `v4l2-ctl --list-formats-ext` |
| Camera "busy" or will not open | another program has it (Cheese, a second `serve`, the service, calibrate) | close it. `sudo fuser /dev/video*` shows who holds it |
| Dart view is snow | RC832 channel does not match the VTX, antenna missing, dart off or too far | step the RC832 channel, check both antennas, move closer |
| Dart view stuck or blue screen | RC832 has no signal, dongle not getting video | check the yellow video cable and RC832 power |
| Dart unreachable (`dart status` fails, no ping to 192.168.4.1) | Jetson not on KEDGE, dart off, or out of range | `nmcli device` (is the WiFi on `kedge`?), `nmcli connection up kedge`, power the dart, move closer |
| Page unreachable from the phone | phone on a different network, wrong address, or serve not running | phone must be on KEDGE (A), GRAPPSTAR-ROVER (B) or the router (C). Find the address with `hostname -I`. On the Jetson, `curl -I http://localhost:8080` checks serve is up. `systemctl status grappstar` if using the service |
| Phone keeps leaving KEDGE | it wants internet | tell it to stay connected; turn off mobile data switching; or use option B |
| `numpy.core.multiarray failed to import`, "compiled using NumPy 1.x cannot be run in NumPy 2" | numpy 2 got installed by pip | `python3 -m pip install --user 'numpy>=1.21,<2'`, then `python3 setup/check_env.py` |
| Two OpenCVs (`cv2` version or GStreamer NO in check_env on the Jetson) | `pip install opencv-python` was run | `python3 -m pip uninstall opencv-python opencv-python-headless`, keep the apt one |
| A program wants `snap install` | snap is broken on JetPack 6.2 | use apt (or the project's apt or pip instructions) instead |
| Port 8080 already in use | the service is running, or an old `serve` | `sudo systemctl stop grappstar`, or close the other terminal. Or use `--port 8081` |

### 11. File map

```
jetson/
  README.md              this guide
  INTERFACES.md          how the modules fit together (for programmers)
  requirements.txt       Python packages (numpy below 2, pyserial, pytest; OpenCV from apt)
  pytest.ini             test settings (tests/ folder)
  setup/
    install.sh           installs everything (step 2)
    check_env.py         prints what is installed and plugged in
    99-grappstar.rules   udev rules: /dev/grappstar-base, -base-uart, -rovercam, -dartcam
    grappstar.service    systemd unit to start the page at boot
    hotspot.sh           optional operator hotspot on a USB WiFi adapter (option B)
  grappstar/
    __main__.py, cli.py  the command line (python3 -m grappstar ...)
    app.py               owns the base, dart, cameras and mission; what the page talks to
    mission.py           the mission steps and operator prompts
    rover.py             rover side helpers
                         (defaults: mission.MissionConfig, app.AppConfig, cli.py)
    jlog.py              mission logs
    ballistics.py        where the dart lands: the shot table from base/out/d51/physics
    comms/               base.py (serial), dart.py (HTTP), mock_base.py, mock_dart.py
    video/               camera capture, discovery, frame quality, recording, replay
    learn.py             re-learn the vision numbers on your own footage (section 12)
    vision/              flight.py, mosaic.py (aerial map), terrain.py (landing verdict), target.py (aiming),
                         lens.py (dart fisheye model), calibrate.py (rover and dart camera calibration)
    sim/                 simulated dart flight video (flight_video.py; profile "caddx" = realistic fisheye and
                         analog link from analog.py), terrain textures, checkerboard pictures
    ui/                  operator web page
  calib/                 your measurements: rovercam.json, dartcam.json, flight_tuning.json, terrain_prototypes.json
  tests/                 one test file per module, run with python3 -m pytest; eval_realistic.py measures the
                         dart vision on realistic synthetic flights (section 13)
```

### 12. Re-learn on your own footage

Every number the dart vision uses was set on synthetic flights (section 13 says how realistic they are). Real
footage will be different. After your first real shots, re-learn four things. Each command reads the run folders
the missions wrote (`runs/<date-time>/`: `dart_shot0.avi`, its time stamps, `flightlog_shot0.json` and
`mission.jsonl`) and writes a file the software reads at the next start. Run them on the Jetson or on a PC with a
copy of `runs/`.

1. **Capture delay** (the dart video arrives a little late; the flight log has to be lined up with it). Do 3 or
   more shots, then:

   ```bash
   python3 -m grappstar learn latency runs/2026*
   ```

   It prints a line per shot and the median, for example `capture delay 72 ms ... Set "dart_video_latency_s":
   0.072`. Put that in `settings.json`.

2. **Range against the tape** (is the real launcher as strong as the physics table?). For each shot measure with a
   tape from the ground under the front of the rail to the mark where the dart first hit the ground.
   Write one line per shot into a text file `shots.csv`:

   ```
   run_folder,shot,range_m
   runs/20261115-101500,0,3.42
   runs/20261115-103000,0,4.10
   ```

   Then:

   ```bash
   python3 -m grappstar learn flight shots.csv
   ```

   It compares the tape with the physics table and with the analysis (with and without the flight log), measures how late the
   video sees the impact, and writes `calib/flight_tuning.json`: `table_scale` (real distance / computed distance: the page and the
   range estimate both use it), `VID_T_LATE` and `VID_IMPACT_LATE_TYP` (video timing). Use 5 or more shots. If `table_scale` is far
   from 1 (more than 10 percent), check the springs, the rubbing finger on the drum and the `springs` setting. `--dry` prints
   without writing.

3. **Landing ground types** (the GO / NO GO classifier). First pull the landing pictures out of your runs:

   ```bash
   python3 -m grappstar learn extract runs/2026*
   ```

   This saves the sharpest pictures of each landing into `labelled/_unsorted/` and makes one folder per ground type
   in `labelled/`: `bedrock`, `hard_ground`, `loose_soil`, `sand_dust`, `vegetation`, `water_void`. Look at each
   picture (and at where the dart really landed) and move it into the right folder; delete unclear ones. You can
   also add your own pictures of ground taken with the dart lying on it (png or jpg, or short avi clips). Aim for
   10 or more per type you have. Then:

   ```bash
   python3 -m grappstar learn terrain labelled
   ```

   It learns again from the synthetic set plus your pictures (each counted 3 times), prints how many of your
   pictures it gets right before and after, and writes `calib/terrain_prototypes.json` (about 15 minutes on 4
   cores; `--quick` takes a minute but is less robust). Delete that file to go back to the built-in classifier.
   Check it on a shot it has not seen: `python3 -m grappstar replay runs/<folder>` and look at `landing.png`.

4. **Resting pose of the dart** (the landing tilt). The tilt penalty compares how the dart lies after landing with
   the poses it takes on flat ground: lying on its belly (0 degrees nose up) or stuck nose down (-60 degrees).
   Look at the `rest_tilt` line in `runs/<folder>/replay_shot0/flight.json` (or the mission log) for landings on
   flat ground. If they are not near 0 or -60, edit `REST_POSES_DEG` at the top of `grappstar/analysis.py`.

The dart lens (section 7b) and the IMU axes (section 6) are measured once on the bench.

### 13. How well the dart vision works (synthetic tests)

The dart vision was tuned and checked on synthetic flights made to look like the real ones
(`grappstar/sim/flight_video.py`, profile `caddx`): the real launcher (8.2 m/s from the base physics table with 3
percent scatter, rail angles from 8 to 46 degrees, landing 3.4 to 7.1 m out), dart-physics' flight and landing (the nose swings 4 to 16 degrees about
the flight path, the dart skids 0.1 to 1 m and leans about 42 degrees on a flank on hard ground), the Caddx Ant
fisheye with an unknown field of view (125 to 150 degrees, analysed with the uncalibrated 135 degree guess), a 4:3
picture in 720x480, auto exposure lag, motion blur, sensor and radio noise, sparkles, interlacing, colour smear, the
capture dongle, 60 ms capture delay, repeated, torn, snow and no-signal frames, in daylight, overcast, low light and
with a weak link. `python3 tests/eval_realistic.py --n 48` runs the whole analysis on 48 such flights the way the
mission calls it; `tests/test_realistic_flight.py` re-checks a smaller set every test run.

| What | 48 flights at 360x240 (seeds 0-47) | 24 flights at 720x480 (seeds 100-123) |
|---|---|---|
| Range with the dart's flight log (normal case) | median 1.2 %, 90 % of shots within 2.1 %, worst 5.2 % | median 1.5 %, 90 % within 3.0 %, worst 10 % |
| Range from the video only (log missing, rail angle known) | median 5.8 %, 90 % within 21 %, worst 78 % (a missed landing) | median 6.9 %, 90 % within 20 %, worst 76 % |
| Aerial map landing marker against the true impact point | median 0.06 m, 90 % within 0.26 m | median 0.05 m, 90 % within 0.16 m |
| Landing verdict as expected (GO on hard ground and loose soil, NO GO on sand, rock, water, UNSURE on grass) | 90 % | 92 % |
| GO given on sand, rock or water (unsafe) | 0 of 24 | 0 of 12 |
| GO on hard ground and loose soil | 16 of 16 | 7 of 8 (1 UNSURE) |

Other checks: the camera's link check on 4 realistic flights (daylight, overcast, low light, weak link) caught every
snow, no-signal and torn frame and threw away no clean one (`tests/test_realistic_flight.py`); the dart lens calibration gets the field of view back within 0.1 degree from 24 noisy synthetic board
pictures (`tests/test_lens.py`); rover camera targeting is within 4 percent at 3 to 4.75 m, 6 percent at 6 to
6.8 m, and 1 degree (`tests/test_targeting_realistic.py`); a 2 cm deck height error moves a
4 m target under 6 percent.

What this does NOT prove: the textures, the radio noise, the dart's real attitude in flight and the landing are
models. Real footage will be worse in ways nobody has simulated. That is what section 12 is for: after the first
real shots, re-learn the capture delay, the range factor and the ground types on your own footage. The software
writes every number it decides from into `runs/<date-time>/` so `python3 -m grappstar replay` can check it again.


# 10. Calibration (base)

Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set key=limit_n val=40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in. On the rover, where CALIBRATION.md says "battery unplugged" only so
you can touch a contact while reading `sw`, pull the fused motor plug instead (lead #2: motor dead, ESP32 and Jetson
still powered).

Sections 1 to 3 are done on the bench with the bare motor, right after the bench test (section 11.1). The pull on the line
(section 4) needs the assembled base with two or three springs and a luggage scale, and it must be done before the first tow. The
limit of the draw (section 5) and the look at the shot (section 6) go with test stages 5 and 6. The values stay in the ESP32.
Until the pull is calibrated the base uses a guess from the physics model and the operator page refuses to tow.


*From `firmware/base/CALIBRATION.md`:*

## Base station calibration

Firmware `base-3.0.0`. Teach the base its real motor and springs. Do BENCH_TEST.md part 1 first. Sections 1 to 3 are done with the bare
motor, the rest in the assembled base. In this order, because each one uses the ones before.

- Commands go into the Arduino Serial Monitor (line ending "Newline"), or on the Jetson into `python3 -m grappstar base console`
  (after `sudo systemctl stop grappstar`).
- Whatever you `set` or `cal` here stays in the board, also after a new upload (`set line_m` too, until the next shot). Read a value
  with `{"id":1,"cmd":"get","key":"free_a"}`. `{"id":1,"cmd":"cal","what":"factory"}` puts all of it back.
- After a `FAULT`: read `why`, fix the cause, `{"id":1,"cmd":"clear"}`.
- Battery unplugged before you move any wire, plug or the meter leads.

### 1. Current zero

Battery in, motor standing still for a second: `{"id":1,"cmd":"cal","what":"current"}`. `amps` reads 0. `OUT_OF_RANGE` means more than
5 A at rest: the wiring at pin 1 is wrong (WIRING.md section 4).

### 2. Current scale (multimeter with a 10 A socket)

The driver board's current output differs a lot from board to board, so compare it once with the meter. Only with the bare motor or a
loose line, never against a stop: a stalled motor would blow the meter's fuse.

1. Battery unplugged. Meter on 10 A DC, red lead in the 10 A socket, in the MOTOR wire: M+ screw, meter, red motor wire.
2. Battery in. `{"id":2,"cmd":"jog","dir":-1,"ms":1500}`, and read the meter and `amps` at the same moment (film both). The bare motor
   stops after 100 degrees (BENCH_TEST.md step 7): touch the pin 40 wire to GND, `clear`, again.
3. New value = old value x meter / shown. Example: meter 1.8 A, shown 1.5 A, old value 12.5: 15.0.
   `{"id":3,"cmd":"set","key":"amps_per_volt","val":15.0}`
4. Once more: both agree within 0.1 A. Battery unplugged, meter out, motor wire back on its screw.

### 3. Motor numbers for the design

The three weights and the turns in 30 seconds from the motor test (`base/stages/2_motor`) go into `base/spec/params.py`. Send them; after
they are in, `python3 firmware/base/tools/gen_params.py` and a new upload. The firmware then knows the real speed, strength and
current limits, and the warning "motor not measured" is gone.

### 4. The pull on the line (before the first tow)

There is no force sensor. The base works out the pull from the motor current:

```
pull at the dart = k_n_per_a x (29 / radius of the line on the drum in mm) x (amps - free_a) + tension_offset_n
```

The operator page refuses a tow until this is calibrated. You need a luggage scale, a solid post (a tree, a fence post) about 5 m in front
of the launcher, two or three springs fitted, launcher empty with the carriage at the front.

1. **Free current.** Line loose on the ground, nothing pulling: `{"id":1,"cmd":"reel","duty":1.0}`, count to two,
   `{"id":2,"cmd":"cal","what":"free"}`, `{"id":3,"cmd":"stop"}`. `get free_a` shows about 1.5.
2. Free the drum (`set require_seated false`, `{"id":4,"cmd":"jog","dir":1,"ms":800}`), pull about 5 m of line out, tie the end to the scale and
   the scale to the post. A little slack is fine. Measure from the front of the launcher to the scale, for example 4.8 m:
   `{"id":5,"cmd":"set","key":"line_m","val":4.8}`.
3. Stand beside the line, never in line with it. `{"id":6,"cmd":"tow","max_n":10}`. Wait for `LIMIT`. Write down its `tension_n` (E1) and the
   scale, in newtons (S1: kilograms x 9.81). The gearbox holds the line, so there is time.
4. From there `{"id":7,"cmd":"tow","max_n":25}`: E2 and S2 (25 N is about 2.5 kg).
5. Work it out:
   - a = (S2 - S1) / (E2 - E1), b = S1 - a x E1
   - new `k_n_per_a` = a x old, new `tension_offset_n` = a x old + b

   Example: E1 10.2, S1 8.6, E2 25.3, S2 23.9: a = 1.013, b = -1.73. Old 17.0 and -1.5 become 17.2 and -3.25.
6. `stop`, then `{"id":8,"cmd":"set","key":"k_n_per_a","val":17.2}` and `{"id":9,"cmd":"set","key":"tension_offset_n","val":-3.25}`.
7. Check: free the drum as in step 2 (hold the line: it lets go with a jerk), then `{"id":10,"cmd":"tow","max_n":20}`. The scale
   should show 18 to 22 N (1.8 to 2.2 kg). More than 3 N off: do steps 3 to 6 again.
8. `stop`, free the drum, untie the scale.

### 5. Current limit of the draw

After the first good draw with ALL the springs you will use: `{"id":1,"cmd":"status"}` shows `peak_a`, the highest current of that draw. Set
the limit to 1.35 times that number, but not under 4 and not over 8: `{"id":2,"cmd":"set","key":"cock_trip_a","val":7}`. So a jam stops the
motor early. With one spring more, put it back to 8 first.

### 6. The draw and the shot

- `COCKED` shows `cock_deg` about 411. Look at the carriage: drawn back about 23 cm, the rack still well in the big gear's teeth. The real
  position may be up to 70 degrees less than the count, never more. If it looks too close to letting go, lower the stop:
  `{"id":1,"cmd":"set","key":"cock_stop_deg","val":395}`.
- `READY` should say `"taut":true` when a dart is tied on. False: the line was still loose, look at it, then `cock` once more.
- `FIRED` shows `cock_deg` between about 430 and 500. Write down a few.

### A contact that says the wrong thing

`SW_HOME` open at the start means "drawn", whatever you see. Look at the carriage. Is it really at the front? Then the contact does not
touch: battery unplugged, clean or bend it, start again. `{"id":1,"cmd":"cal","what":"rest","force":true}` declares the launcher empty by your
own eyes. **Never guess here:** done on a drawn launcher, the next `cock` can fire it.


# 11. Bench tests

## 11.1 Base

This runs on the bench before the base is assembled (order of work step 7): wiper motor clamped in a vice. Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set key=limit_n val=40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in.



*From `firmware/base/BENCH_TEST.md`:*

### Base station bench test

Firmware `base-3.0.0`. First do the page "First flash and first look" in README.md, then wire the box (WIRING.md, with its meter
checks). This page is in two parts: **Part 1** the electronics with the bare motor, before the launcher is built; **Part 2** the
assembled base, from rubber bands to three springs. The geometry and the safety distances for Part 2 are in
`docs/build/TEST_PLAN.md`.

**Rules for all of it**

- Battery unplugged whenever a wire or plug moves. The one exception is the 20 A fuse plug in the motor's battery wire: it is
  the emergency switch, pull it at any time.
- The motor does not stop for a finger. Nothing near a turning shaft, no hand on it, sleeves and hair tied back.
- Keep `{"id":9,"cmd":"stop"}` ready to paste.

Commands go into the Arduino Serial Monitor (line ending "Newline"), one line each. On the Jetson: `sudo systemctl stop grappstar`,
then `python3 -m grappstar base console`, where `jog dir=-1 ms=500` or a bare `stop` is enough.

#### Part 1: electronics and bare motor

Set-up, battery unplugged: the motor on its board as in stage 2 of the base build (`base/stages/2_motor`, without the arm) or
clamped to the bench. Three wires with a bare end stand in for the contacts: pin **21 to GND** and pin **41 to GND** joined all the
time (carriage at the front, dart in place), a wire on pin **40** loose, to touch to GND by hand.

| Step | Do | You should see | If not |
|---|---|---|---|
| 1 | USB in, battery still out | telemetry with `"state":"IDLE"`, `"phase":"REST"`, `"sw":{"H":1,"S":1}`, `vbat` about 0, `amps` about 0 | `amps` of several A: the two resistors at pin 1 are missing or loose (WIRING.md section 4) |
| 2 | `{"id":1,"cmd":"jog","dir":-1,"ms":500}` | refused: `"err":"NO_POWER"` | answered `ok`: the battery divider at pin 2 is wrong |
| 3 | hands off, battery in, last | nothing moves; `vbat` within 0.3 V of the meter at the battery plug | moves, smells, gets hot: battery out at once |
| 4 | `{"id":2,"cmd":"cal","what":"current"}` | `ok`, and `amps` 0 | `OUT_OF_RANGE`: over 5 A at rest, wiring of pin 1 |
| 5 | the jog of step 2 again | the shaft turns for half a second; `wiper_deg` goes DOWN by about 30; `amps` about 1.5 to 3 while it turns. Note which way it turned | no movement: meter between M+ and M- during a jog. Fault `CURRENT_SENSOR`: motor wire open, or the wire to pin 1 |
| 6 | the same with `"dir":1` | the shaft turns the other way, a little less far; `wiper_deg` goes UP | |
| 7 | step 5 three or four times more | the base stops with `FAULT`, `ANGLE_SENSOR`, "SW_INDEX edge overdue". **That is right:** it has turned 100 degrees and no bump has pressed the contact on pin 40 | it never stops: battery out, report it |
| 8 | touch the pin 40 wire to GND once, then `{"id":3,"cmd":"clear"}`, then step 5 | it runs again (every touch is good for another 100 degrees) | `I` must show in `sw` while you touch |
| 9 | `{"id":4,"cmd":"jog","dir":-1,"ms":1500}` and at once `{"id":9,"cmd":"stop"}` | stops at once, `ABORTED`, `"why":"stop"` | battery out, report it |
| 10 | the long jog again, and while it runs press the RST button on the board | the motor stops at once, stays off, and the board starts again with a `BOOT` line | the two 10 k resistors at R_EN and L_EN are missing: battery out |
| 11 | battery out. Take one motor wire off its screw. Battery in, long jog | `FAULT` `CURRENT_SENSOR`, "motor on but no current" within half a second | battery out, report it |
| 12 | battery out, motor wire back on | | |

After every fault: `clear`. Write down: the `amps` of step 5, which way `dir` -1 turned, and how warm the driver board got.

#### Part 2: the assembled base

Do them in this order. Before every `cock`: line tied to the dart (or no dart at all, in B and the first draws of C), safety glasses on, the
area in front clear, nobody within 2 m beside the launcher. **From the moment you send `cock` the launcher counts as loaded, and only a
shot empties it.**

##### A. No springs, no line

| Step | Do | You should see | If not |
|---|---|---|---|
| 1 | Press each green lever by hand (battery out, USB in) | right lever on the rail: `H`; left lever: `S`; lever on the gear stand: `I`. With the carriage at the front `H` is on by itself | bend or clean the contact; the screws must part again by themselves |
| 2 | Turn the hand crank (left end) counter-clockwise by one tooth or two and look at `I` | it comes and goes with the bumps of the main gear, 6 times per turn | the lever does not reach the bumps |
| 3 | Turn on until the carriage is let go once and sits at the front again (`H` on). Pull the USB cable and plug it in again | `"phase":"REST"` | `COCKED`: `H` is not closed |
| 4 | battery in, `{"id":1,"cmd":"set","key":"require_seated","val":false}`, then `{"id":2,"cmd":"jog","dir":1,"ms":500}` | the hand crank end turns **counter-clockwise** (seen from the left). That is FORWARD | it turns clockwise: battery out, swap the two motor wires at M+ and M- |
| 5 | `{"id":3,"cmd":"jog","dir":-1,"ms":1000}` | after about a tenth of a turn the drum turns and would wind line; the big gear stands still | the big gear turns back: its one-way bearing sits the wrong way round |

##### B. Rubber bands instead of springs, no dart, no line

Two strong rubber bands from the anchors to the carriage, just enough to pull it to the front by themselves.

1. `{"id":1,"cmd":"set","key":"springs","val":0}`. The base then counts the angle and does not wait to feel a spring. (The setting
   stays in the board. Forget it and the draw stops with "no spring felt": harmless, `set` it, `clear`, `cock` again.)
2. `{"id":2,"cmd":"set","key":"require_seated","val":false}` (it goes back to true at every restart).
3. `{"id":3,"cmd":"cock"}`. About 25 small steps forward and back, 80 seconds; `step` counts. At the end `COCKED` and `READY`
   (`"taut":false`, there is no line).
4. `{"id":4,"cmd":"arm"}` gives a `token`. Within 3 seconds: `{"id":5,"cmd":"fire","token":123456}` with your number (type it all but
   the number beforehand). Up to a minute later the carriage flies to the front: `FIRED`, then `RESET`.
5. Do it five times. Look at the gear teeth and the rack after each.
6. Test the stop: `cock`, and in the middle `stop`. It stops; `cock` again carries on to `READY`. Then fire it empty.
7. Test the power cut: in the middle of a `cock` pull the 20 A fuse plug AND the USB cable. Nothing may move. USB in, fuse in: `BOOT` with
   `"phase":"COCKED"`, `"cock_known":false`. `cock` (it now only winds line), `cal seated`, `arm`, `fire`: it takes up to a minute
   and empties the launcher.

##### C. One spring, then two, then three

For each: battery out, launcher empty, fit the spring, battery in, `set springs` 1, then 2, then 3, and `set require_seated false` while no
dart is used.

| Springs | draw | highest `amps` in the draw (`peak_a` in `status`) | shot after `fire` | how far (dart on the line) |
|---|---|---|---|---|
| 1 | about 60 s, 80 s without a line | about 3.5 | up to 30 s | 2 m |
| 2 | about 60 s | about 4.5 | about 11 s | 4.4 m |
| 3 | about 60 s | about 6 | about 11 s | 6 m |

These numbers come from the simulation with a guessed motor: write your own beside them. Stop and send them if `peak_a` is
over 7 with three springs, if the motor gets too hot to touch, or if anything creaks. A `FAULT` `OVERCURRENT` "wiper over 8.0 A"
in a draw means something binds or the springs are stronger than planned: do not raise the limit.

After the first draw with a dart and line, look before you `arm`: the line from the drum to the dart must lie straight, not in loops.
A loop at the shot can catch the dart.

##### D. Winding in

| Step | Do | You should see |
|---|---|---|
| 1 | after a shot: `{"id":1,"cmd":"set","key":"line_m","val":5}` (your distance along the ground) | `ok` |
| 2 | `{"id":2,"cmd":"creep","slack_m":0.5}` | the line comes in for a second and a half, then the base stops by itself: `CREEP`, `"why":"host silent"`. That is right: only the Jetson, which asks again all the time, keeps it going |
| 3 | `{"id":3,"cmd":"retrieve"}`, walk beside the dart and keep it on its belly | it comes in, slows down for the last 1.5 m, slides into the launcher: `SEATED` |
| 4 | the pull: CALIBRATION.md section 4, before the first tow | |

To pull line out by hand the drum must be free. It is free after a shot. After winding it is locked: `set require_seated false`, then
`{"id":4,"cmd":"jog","dir":1,"ms":800}` frees it (still stiff: once more with `"ms":300`; not more, or the first tooth takes the carriage).


## 11.2 Dart

The dart bench tests are in section 6 (`firmware/dart/BENCH_TEST.md` and the dart's order of work, steps 6 and 8).
Foot check: key 4 turns the foot auger clockwise seen from the motor end, looking toward the tip.

# 12. First tests, bench to field


*From `docs/build/TEST_PLAN.md`:*

## First tests: bench to field (D51 MVP base)

D51 (base/spec/D51.md): one wiper motor. FORWARD cocks and fires, BACKWARD reels (the D52 winch drum). The rail is fixed
at 34 deg. There is no aim, no wrap, no drum and no de-cock: a cocked launcher is emptied only by firing it with the
tether tied on. The D50 plan (aim, wrap, drum) is on branch archive/d50-final.

Do the stages in order. Do not skip ahead when a stage fails: fix it, then repeat the stage. Write the date and the
result of each stage in a notebook (or `docs/build/test_log.md`).

Commands: the base firmware's D51 command set (firmware/base/PROTOCOL.md): `cock` (cock to 395 deg, then the
take-up), `arm` and `fire` (with the token), `reel` (with `max_n` for a tow, or until `stop`), `stop`, `retrieve`
(final approach until SW_SEATED), `set` (for example `line_m`), `cal`, `estop`. Send them from the Jetson console
(`python3 -m grappstar base console`); fire with `python3 -m grappstar base fire` (it types the token for you).

Safety for every stage:
- Battery unplugged before you touch any wire.
- Hands out of the gears, the reel and the rail whenever the battery is plugged in.
- From stage 5 on: nobody in front of or beside the rail within 1 m while it is cocked, safety glasses on, the
  launch area clear for 30 m. D51 has no spring guard (decision D51c): look at both spring hooks before each
  session and replace a spring with an opened or marked hook.
- Never fire a dart (dummy or real) without the tether tied on.
- A cocked launcher cannot be de-cocked. If a cock is interrupted, finish it (`cock`) and fire into the clear area
  with the tether on. Cutting power does not release a drawn spring or a taut line.

### Stage 0. Fit checks (before the big prints)

Print the winch collar, the drum shaft and the gear stub first. Check: the collar screws along the shaft's screw by
hand with no tight spot and no more than about 0.5 mm of rock; the stub's rib enters a CSK20PP inner keyway and its D
flat fits the left cheek's D hole (print the rail mid piece's cheek region first if unsure). Break three spare shear pins on a torque arm (MEASURE_LIST G14).

Pass: every fit as described. If it fails: tell a Claude session which fit and by how much; reprint only that part.

### Stage 1. Power-on (motor disconnected)

SYSTEM_ELECTRICAL.md section 4, the first power-on sequence, without the N20, DRV8833 #3 and MP1584 #2 steps (D51
has none). Wiper leads disconnected from the BTS7960.

Pass: no beeps on the short check, the Jetson boots, `ping` replies, `vbat` within 0.3 V of the meter, no fault.

### Stage 2. The wiper alone, out of the base

Battery unplugged. Wiper on BTS7960 M+ / M-, clamped to the bench. Battery in.

1. Jog FORWARD (RPWM) for 300 ms, then BACKWARD. Mark with a pen arrow which way the shaft turns FORWARD. Once
   assembled, a short forward jog must draw the carriage BACK (cock); if it moves the wrong way, swap the wiper
   leads at M+ / M- (battery unplugged).
2. Current-sense calibration (MEASURE_LIST G1), then watch `amps` in a 1.5 s jog: about 1 to 2 A free.

Pass: the wiper turns both ways and stops when the jog ends.

### Stage 3. Contacts alone

Touch SW_HOME, SW_SEATED and SW_INDEX closed with a finger: each entry in `sw` changes and changes back. On the
built base, turn the wiper one turn with short jogs: SW_INDEX closes 6 times (MEASURE_LIST G12).

### Stage 4. Base assembled, dry cycles, NO springs, no line

Springs off, no line, no dart. With no dart `cock` refuses (no SW_SEATED): for this stage the firmware's bench
setting `require_seated false` (again after every power-up; it returns to true at start-up).

1. Winch by hand first: turn the wiper shaft backward: the collar walks into the drum's teeth and the drum winds;
   forward: it walks out and the drum stands (MEASURE_LIST G16).
2. Jog BACKWARD 2 s: the drum winds, the launch train does not move (sprag #1 freewheels, the backstop holds the big
   gear). Jog FORWARD 1 s: the collar walks out and the drum stops; the launch sleeve only starts after the play.
3. Cock and fire with stand-in springs: two strong rubber bands from the anchor pins to the carriage pegs (enough to
   pull the carriage home, far too weak to throw anything). `cock`: the carriage draws back and stops before the
   release (SW_HOME opens near 9 wiper deg; MEASURE_LIST G17); the take-up runs briefly backward and the carriage
   stays back (the backstop). Fire: the carriage releases, the bands pull it home, the big gear runs on to rest.
   10 cycles.
4. `estop` in the middle of each kind of move once: the wiper stops at once and holds.

Pass: all cycles with no fault, no clicking or skipped teeth, the carriage never creeps forward while the motor
runs backward. If the carriage creeps forward on a backward run: the backstop is in the wrong way round (assembly
step "Rail bench 2"): estop, fire to empty it, turn the sprag over.

### Stage 5. Springs on, no dart

Fit all three springs (the centre one over the dart path last). Rail pointing at a clear area. The firmware's `require_seated false` for this stage only.

1. Cock and fire once. Look at every part of the launch train after the shot.
2. Five more shots. Check the stop flexures, the carriage, the rack teeth and the big gear's last tooth each time.
3. Watch `amps` while cocking: the physics expects about 6.3 A at the cock stop (trip 8 A).

Pass: nothing cracks or loosens over 6 shots, the cock current peaks under 8 A. If it fails: cracks at the stops:
stop and report. STALL while cocking: the springs are stronger than planned (MEASURE_LIST B2) or something binds.
Then set `require_seated` true again (or power-cycle) before stage 6.

### Stage 6. Dummy dart WITH the tether, first shots

Never fire without the tether. Make the dummy: a v37 PLA fit-test dart (plates T and U)
with the covers taped shut, filled with sand or nuts to 255 g. Thread the line round the post in its tail as in the run
sheet and tie it. Measure the
drum drag first (MEASURE_LIST G15).

1. Load the dummy (SW_SEATED closed), `cock` (cock and take-up), fire. Walk out only after the approach checklist
   (build guide section 2).
2. Film it side-on in slow motion with a tape in view (G5). Measure the range from the ground point under the rail
   pivot (G6): the physics says about 6.8 m with the 1.5 N drag pad (7.3 m at 1 N).
3. Check the line paid out with no loops: the line tight at the shot (the fire's take-up at full draw), the drum
   spinning up with the dart and stopping within about 0.6 m of loose line after the landing (no loops round the drum).

Pass: clean exit, nose first, clean payout, range within 30 percent of the physics.

### Stage 7. Reel and reload with the dummy

| Step | Send | Wait for |
|---|---|---|
| after the shot | `set` line_m to the measured distance | reply |
| reel in | `reel` until stop, then `stop` when line_m reads about 1.5 | stopped |
| final approach | `retrieve` (slow, BACKWARD) | `SEATED`: the dummy came over the lip roller, onto the cradle, tail first to the pusher |
| next shot | `cock`, then fire | `FIRED` |

Pass: 5 full cycles: the pin catches the line every time, the line lays on the spool without falling off the rear
flange, the dummy seats, the next shot pays out cleanly. If it fails: `DART_STUCK`: the dummy snagged (clear it by
hand after the approach checklist). The line falls behind the spool: check the skirt over the front flange.

### Stage 7b. Bench tow (before the first field tow)

Rover chocked, the line end tied to the luggage scale on a post at least 5 m away; everyone beside the line,
glasses on. Free current and tension calibrated (MEASURE_LIST G9).

1. First pull: `reel` with `max_n` 30, then the real one with `max_n` 40 (the first-tows limit).
2. Read the scale when the base holds: 35 to 45 N. Feel the cover eye after the pull: warm is fine, soft or marked
   is not (the line turns 39 deg in the eye inside the reel; outside it runs straight, D51g).
3. Watch the carriage: it must stay on its stop (the line over the lip roller pushes it back by about 12 to 15 N,
   the springs hold it with 19.9 N).

Pass: holds at 35 to 45 N, the carriage stays home, the eye is unmarked. To slacken: the worm holds the line;
`retrieve` and `reel` only wind in, so walk the scale end slowly toward the base, standing beside the line.

### Stage 8. The anchor in soil

The real dart (v37), built and tested to its run sheet. Moist loam.

1. Place the dart on the soil by hand, tether tied, line slack. Send `/auto` from the operator page.
2. When ANCHORED: standing beside the line, pull by hand with the luggage scale up to 50 N or until it moves (G7).
3. Tow limit: the hand result minus 10 N, never above 40 N for the first field tows (firmware cap 50 N). Rover
   chocked, everyone beside the line: `reel` with your `max_n`.
4. `stop`, then release the dart (operator page): drills out, pods up. Then reel in and `retrieve` as stage 7.

Pass: anchors, holds at least 20 N in loam, the base stops at its limit, the dart releases and comes home seated.

### Stage 9. Full mission

From the operator page: preflight, point the rover at the target (the rail is fixed at 34 deg: range is set by the
rover's distance, about 4 m), confirm the fire prompt (the base cocks, takes up the slack and fires), flight video,
landing verdict, anchor, tow, release, reel home and seat.

Pass: the whole sequence runs with only the expected confirmations, the dart lands within 2 m of the target,
anchors, the rover is pulled toward it, the dart releases and is reeled home seated. If it fails: note the step and
the fault code (`mission.jsonl`), then repeat the stage where that step was first tested.


## Expected numbers (physics model)

Compare your test results with these (D51, `base/physics/d51.py`). They are recomputed from params.py, so after
you enter the measured spring and wiper numbers and re-run the physics, they update.


*From `base/out/d51/physics/RANGE_NOTE.md`:*

Range, motor and strength note of the base (physics, base/physics/d51.py), state D55

Dart KEDGE v37, 254.8 g. Moving parts of the launcher 146 g, drum 41 g (all from the CAD).

| Springs | energy (J) | speed (m/s) | range (m) | flight (s) | highest point (m) | same speed by hand formula |
|---|---|---|---|---|---|---|
| 3 | 18.09 | 8.16 | 5.95 | 0.97 | 1.46 | 8.06 |
| 2 | 12.06 | 6.83 | 4.37 | 0.85 | 1.17 | 6.83 |
| 1 | 6.03 | 4.24 | 1.99 | 0.61 | 0.74 | 4.21 |

Rail at 34 deg, level ground, measured from under the main shaft. The finger on the drum pushes with 0.5 N, which is 0.42 N of drag on the line. More or less push (three springs, 34 deg):
0.25 N: 6.38 m, 2.16 m of loose line after landing; 0.5 N: 5.95 m, 1.00 m of loose line after landing; 1 N: 5.19 m, 0.35 m of loose line after landing; 1.5 N: 4.53 m, 0.14 m of loose line after landing.

Cocking 3 springs: 4.6 N m at the main shaft, 2.33 N m at the motor's white wheel (2.75 without grease): 39 percent of the guessed 6 N m, about 5.57 A (trip 8 A). The filament pins break at 10.16 N m at the main shaft (2.21 times).
Stopping the carriage, 3 springs: 5.47 J into the two TPU bumpers: 27.5 mm and 442 N if the TPU is soft, 19.6 mm and 559 N if hard (40 mm is all there is).
Cocking 2 springs: 3.07 N m at the main shaft, 1.55 N m at the motor's white wheel (1.83 without grease): 26 percent of the guessed 6 N m, about 4.21 A (trip 8 A). The filament pins break at 10.16 N m at the main shaft (3.32 times).
Stopping the carriage, 2 springs: 3.81 J into the two TPU bumpers: 23.1 mm and 330 N if the TPU is soft, 16.3 mm and 466 N if hard (40 mm is all there is).
The dart is pushed with up to 25.4 g (50.2 ms stroke). The line is taut at the shot and pulls the drum round with at most 7.7 N.

Winch: line 6.4 to 9.3 cm/s at free speed. A 50 N tow needs 0.48 N m at the white wheel (2.33 A) with a full drum. The most the drive can pull before the pins break or the motor stops: 153 N (full drum) to 222 N (empty).
Tension law for the firmware: T_dart = 17.0 x (29 / r_pack) x (I - I_free) - 1.5 N (from the motor guess: calibrate with the luggage scale).
A strong pull with the dart close and low pushes the carriage back off its place: keep it under 40 N inside 2.0 m and under 50 N inside 3.6 m (two springs).

Strength of the winch (allowed: PPA-CF 80 MPa along the layers, 30 across, gear teeth 25; PLA 40 and 15, gear teeth 15, once 40):
- 50 N tow and half as much again: drum torque 2.18 N m (line 75 N, full drum). Dogs 1.76 MPa (factor 17.0), screw 0.97 MPa (30.9), shaft 2.9 MPa (10.3), 16 teeth gear 11.9 MPa (2.1), 30 teeth ring 9.3 MPa (1.6), post of the big gear 2.65 MPa (5.7).
- the pins break: drum torque 5.42 N m (line 187 N, full drum). Dogs 4.38 MPa (factor 6.8), screw 2.43 MPa (12.3), shaft 7.23 MPa (4.1), 16 teeth gear 29.6 MPa (2.0), 30 teeth ring 23.3 MPa (1.7), post of the big gear 6.61 MPa (2.3).
- Launch sleeve's hex cup when the pins break: 5.2 MPa. Winch frame: its two screws pull with 133 N each at the tow, 331 N when the pins break (an M3 insert holds about 600 N or more in PLA); its walls 4.4 MPa.


# 13. Troubleshooting

First move for any problem: send `stop` (or `estop`, the same thing). If anything still moves, pull the fused motor plug (lead #2;
section 2, Stopping). Then read `fault` in telemetry and `why` in `status`. All fault texts and refusals:
`firmware/base/PROTOCOL.md` sections 2 and 6.

## Base

| Symptom | Likely cause | Fix |
|---|---|---|
| No reply from the base on the Jetson | charge-only USB cable; cable in the socket marked UART; wrong serial device | data cable in the socket marked USB. On the Jetson `ls -l /dev/grappstar-base` must show a link to ttyACM0 (jetson/README.md section 4) |
| Everything refused with `NO_POWER` | battery out, fuse blown, or the divider at pin 2 | meter at B+ and B-, then `vbat` in telemetry |
| Everything refused with `CURRENT_SENSOR` | `amps` shows over 2.5 A while the motor stands: the wire or the resistors at pin 1 | WIRING.md section 4, then `cal current` |
| ESP32 restarts when the motor starts | ground or USB power dip | the GND wire between ESP32 and BTS7960; short USB cable; look for `BROWNOUT` |
| Motor does nothing, no fault or `CURRENT_SENSOR` "motor on but no current" | R_EN / L_EN not wired, a motor wire off, 20 A fuse blown | battery unplugged, check the fuse, the two enable wires, M+ and M- |
| Motor turns one way only | RPWM or LPWM loose | push the jumper back on |
| Motor turns the wrong way (FORWARD winds line) | motor wires swapped | battery unplugged, swap the two wires at M+ and M- |
| 20 A fuse blows | stall into a hard stop, or a short in the motor wires | find what binds by turning the hand crank; never fit a bigger fuse |
| Motor runs but nothing turns, after a jam | the filament pins broke: they are the fuse of the machine | battery unplugged. Clear the jam first. Push the pieces out with new filament, 1.75 mm. Never a metal pin |
| `STALL` or `OVERCURRENT` in a draw | something binds, or springs stronger than planned | battery unplugged, turn the hand crank and feel for the tight spot. Do not raise the limit |
| "no spring felt" in a draw | `springs` not set for what is fitted (rubber bands 0, one spring 1), a broken pin, a loose wire at pin 1; or a motor that is new to the board (its speed is not known yet) | look, `set springs`, `clear`, `cock`. All in order? `clear` and `cock` again, up to three times |
| `ANGLE_SENSOR` | the lever on the gear stand does not follow the bumps of the main gear | battery unplugged, USB in: turn the hand crank, `I` must come and go 6 times per turn; bend or clean the contact |
| `SWITCH_DISAGREE` | `SW_HOME` (right lever) does not agree with the count | look at the carriage. Really at the front: `cal rest`, `clear`. Drawn: repair the contact, `clear` |
| `cock` refused `NOT_SEATED` | the dart does not press the left lever | push the dart right home, look for `S` in `sw`; on the bench only: `set require_seated false` |
| `arm` refused `NOT_READY` | the draw was stopped half way | send `cock` again, it carries on |
| `LIMIT` with "carriage pushed off its stop" in a tow | the dart is close: the line turns over the front of the launcher and pushes the carriage back | tow with a lower `max_n`, or drive the rover closer first |
| The shot comes only after half a minute | after a power cut or with one spring the base looks for the release step by step | normal |
| The drum does not wind | the collar does not screw in | turn the winch gear by hand: the collar must walk into the drum's teeth within a seventh of a turn. If not: the rubbing finger on the collar has no grip, or the coarse thread is stiff |
| Loose loops at the drum after a shot | the drum's rubbing finger has no grip | set it again; the line should pull off the free drum with about the weight of 50 g |
| The launcher is drawn and must be emptied | there is no way back, only a shot | line tied on, area clear: `cock`, look at the dart, `cal seated`, `arm`, `fire`. If it cannot fire: the manual unload in section 2. Never let the carriage go by hand |

## Rover and video

| Symptom | Likely cause | Fix |
|---|---|---|
| Jetson turns off under load | Battery low, or voltage dip | Charge the LiPo; check the barrel plug is tight; check `vbat` |
| No dart video | VTX and RC832 on different channels; RC832 not powered | Set the RC832 to the VTX channel (scan button); check its LED and the RCA lead |
| Dart video is snow | Range, antenna off, bad channel | Antenna on both ends; try another channel |
| Kiyo X shows nothing or errors | JPEG library mismatch on JetPack | The software forces YUYV or MJPEG (jetson/README.md); unplug and replug |

## Dart

| Symptom | Likely cause | Fix |
|---|---|---|
| Serial Monitor blank | Wrong port, monitor not at 115200, or the board needs a reset | Check Tools > Port, 115200 baud, press the XIAO reset button once (the sketch will not even compile with USB CDC On Boot disabled) |
| No KEDGE WiFi | XIAO not powered or crashed | Loop plug in? 5 V at the XIAO? Press reset |
| Warning `tail_up` after the anchor | the drills are not all the way in, so the tail still stands up | release, choose softer ground, anchor again; no pull on the line |
| A motor turns the wrong way | Leads reversed | Loop plug out, swap that motor's two thin input wires at its driver (section 6, "Reverse a motor"); only if just one drill is wrong, swap that drill's motor leads |
| Current trip during anchoring | Stall on a stone, or the trip set too low | Re-measure the stall currents (firmware/dart/BENCH_TEST.md) and set them in `kedge_logic.h` |
| INA219 or BNO085 not found | I2C wiring | `z` key scans; SDA and SCL must not be swapped |

# 14. Measure list


*From `docs/build/MEASURE_LIST.md`:*

## What to measure or confirm (D51 MVP base)

D51 (8 Dec 2026) is the fire-and-reel MVP: one wiper motor, the direction picks cock or reel, a self-clutching winch
drum (D52, 11 Dec 2026), the rail fixed at 34 deg (base/spec/D51.md). Everything that only the old selector drum, aim train, capstan reel, AS5600
or N20 needed is gone from this list (the D50 list is on branch archive/d50-final).

Before printing the base, do A1 to A5, A8, group B, H3 and H4 (caliper and hang tests, no electronics needed): the
parts that depend on them should not be printed until those numbers are in `base/spec/params.py` and the D51
pipeline and the physics have been re-run (see "After you measure"). Tools: caliper, multimeter, kitchen scale,
luggage scale, phone camera, tape measure.

Photo rule: for every caliper reading, take a photo with the caliper on the part and the reading visible. Put the
photos in `originals/measure_2026-11/` so the numbers can be checked later.

### A. Wiper motor (params.py `WIPER`, set `measured=True` when done)

| Item | How | Changes | Reprint |
|---|---|---|---|
| A1 Output shaft diameter | Caliper across the round part of the shaft, 3 places, take the smallest | `WIPER.shaft_d` | Coupler hub |
| A2 Shaft flats or spline | Flats: caliper across the flats (`shaft_flat`). Spline: count the teeth, caliper the outside and root diameter, photo end-on | `WIPER.shaft_flat` | Coupler hub |
| A3 Shaft end thread and length | Thread a nut you know (M6, M8) onto it. Caliper the shaft length from the housing face to the tip | `WIPER.shaft_thread`, `WIPER.shaft_len` | Coupler hub |
| A4 Mount hole pattern | Lay the motor face down on paper, press so the holes mark it. Caliper each hole centre from the shaft centre along two square directions and each hole diameter. Photo of the paper with a ruler | `WIPER.mount_holes` | `frame_motor_adapter`, `frame_can_stay` |
| A5 Housing size | Caliper the gearbox box and the motor can (diameter, length), and how far the shaft sits from each edge | `WIPER.body_box` | Motor plate if it clashes (the audit says) |
| A6 Free speed and free current | After the current scale (G1). Motor clamped, nothing on the shaft (or the base built: the free run then includes the reel drag). Jog it for about 10 s and read `rpm` (SW_INDEX count), `amps` and `vbat`; check rpm by eye too (tape flag, turns in 10 s x 6) | `WIPER.n0_rpm`, `WIPER.free_a` | Nothing; re-run physics |
| A7 Stall torque (optional) | 300 mm bar on the shaft, luggage scale at 90 degrees, jog until the trip and read the peak: N m = kg x 9.81 x 0.30 | `WIPER.stall_nm` as a lower bound | Nothing |
| A8 Mounting boss and hub details | Caliper the boss round the output shaft (`boss_d`, `boss_h`), the hub (`hub_d`, `hub_h`), the threaded length (`thread_len`), where the can starts (`can_x0`), and the bolt and nut sizes (M6 assumed) | `WIPER` boss and hub fields | `frame_motor_adapter`, `frame_can_stay`, coupler hub |

### B. Launch springs (params.py `SPRING`, set `measured=True` when done)

The springs have initial tension, so use three loads. Every range number scales with the energy they store.

| Item | How | Changes | Reprint |
|---|---|---|---|
| B1 Free length L0 | Steel rule, hook to hook (inside of the hooks), no load | `SPRING.free_len` | Nothing |
| B2 Rate k and initial tension F0 | Water bottles in a bag, weighed: about 1, 2 and 3 kg. Hang each from ONE spring and measure hook to hook (L1, L2, L3). Or let the computer fit it: `python3 base/physics/calib.py spring L0 W1:L1 W2:L2 W3:L3` (kg:mm). Never more than 3.5 kg, never longer than L0 + 250 mm. Do all three springs; enter the mean, the strongest one decides B4 | `SPRING.k_n_per_mm`, `SPRING.F0_n` | Nothing; re-run physics |
| B3 Wire and outside diameter | Caliper | `SPRING.wire`, `SPRING.od` | Spring anchors only if OD differs by more than 0.5 mm |
| B4 Which preload hole | D30: Century C-243, rated 38.4 N. Full cock 265 mm (about 40 N each); the fallback hole set F (8.5 mm rearward) gives 256.5 mm. If the STRONGEST spring is over 38.4 N at full cock (`calib.py spring` prints it), use set F for all three (the centre spring: the bridge's rear hole). D51 has no spring guard: check all six hooks before each session | spring anchor holes | Nothing |

### C. Parts box: confirm you have these (nothing to buy)

| Item | How | Needed for | If not |
|---|---|---|---|
| C1 (no 608 any more) | | The compact reel runs its stub in plain bushings (D51h) | |
| C2 Two CSK20PP one-way bearings | Parts box (they were sprag #1 and #2 in D50) | Sprag #1 in the drive gear (cock and fire), sprag #2 as the big gear backstop | Tell the coordinator: without the backstop the base can still fire and reel, but never reel while cocked, so the cock slack stays in the line at the shot |
| C3 Two 693ZZ | Parts box (count what is left after the dart) | Lip roller on the carriage, the reel idler (D51g: no line pulleys) | If only 1: the idler runs on its M3 screw axle in a plain printed bore (PPA-CF), slower wear check |
| C4 8 mm steel rod, about 190 mm | Parts box | 2 spring anchor pins (45 long), the spring bridge pin (14 long), reel stub (49 long) and cluster shaft (33 long), each with two 0.5 mm flats filed | Printed PPA-CF pins work for the pegs; the stub must be steel |
| C5 Resistors: 2 x 10 k, 1 x 1 k, 1 x 680 R, 1 x 100 k, 1 x 22 k | Parts box | BTS7960 enable pull-downs, IS divider, battery divider | |
| C6 M3 screws (6, 8, 10, 12, 16, 20 mm; 25 for the rover), M3 nuts and nylocs, M3 x 4 x 5 heat-set inserts, M6 bolts for the motor | Parts box | Every joint | |
| C7 Dyneema 1 mm, 12 m | Parts box | Tether (the compact spool takes 12 m; the rover winches about 4 m) | |
| C8 USB data cable for the DevKitC, XT60 leads with the 20 A fuse | Parts box | Base ESP32, power | |

### D. Labels to read

| Item | How | Changes |
|---|---|---|
| D4 DevKitC board version | Printed on the back (v1.0 or v1.1); the firmware avoids both RGB LED pins | Nothing |
| H5 DevKitC USB socket | Micro-USB or USB-C: the slot fits both, have the right cable | Nothing |

### E. Rover

| Item | How | Changes |
|---|---|---|
| E1 Deck size and mounting holes | Tape the free deck area: the D51 deck is two tiles, about 245 x 305 mm | Deck tiles (drill template) |
| E4 Base launch height | Ground to the main shaft axis when mounted | Physics (range from the pivot) |

### G. Bench and field numbers (TEST_PLAN stages)

| Item | How | Changes |
|---|---|---|
| G1 BTS7960 current sense scale | firmware/base/CALIBRATION.md (meter in series at low duty, compare with `amps`) | firmware (stored on the ESP32) |
| G2 Battery voltage reading | Meter on the LiPo vs `vbat` | firmware |
| G12 Contact gaps | SW_HOME and SW_SEATED: screw head to the nut, back one full turn (0.5 mm). SW_INDEX about 1.5 mm on a low part of the cam: telemetry must show 6 closures per wiper turn | nothing |
| G14 Shear pin (before the first powered cock, D44) | Break THREE spare pins on a torque arm (hub in a vice, 300 mm bar, luggage scale at 90 degrees): about 2.0 to 2.8 kg (7 N m, the d4.8 pin of D51i), within 20 percent of each other | pin diameter if outside 5.5 to 8.5 N m |
| G15 Drum drag (D52) | Drum full, collar OUT (last wiper run FORWARD). Pull the line slowly off the top of the drum with the luggage scale: note the steady pull (the drag pad plus the hub). The range model uses 0.54 N (6.8 m at 34 deg, pad 1.5 N); 0.3 N of line drag gives about 7.6 m but about 2 m of loose line after the landing | finger shim or reprint, physics (range note) |
| G16 Collar action (D52) | By hand, springs off: turn the wiper shaft BACKWARD: within about 30 deg the collar walks 5.5 mm into the drum's teeth and the drum winds; FORWARD: the collar walks back to the mid cheek within about 30 deg and the drum stands; the launch sleeve only starts after about 36 deg. The collar must never turn with the shaft while it walks (if it does, the finger leaf is too light: shim its base 0.2 mm) | finger shim or reprint |
| G17 Cock and fire angles (new, D51) | No springs, by hand then powered: SW_HOME must open about 9 wiper deg after the start (1.5 index bumps), the release must come at about 432.7 deg (7.2 bumps), the rest at 553.8. Report the counts | firmware `D51.shot` |
| G9 Line tension per amp (D51) | Line end tied to a luggage scale on a post, about 2 m out. Reel (BACKWARD) at low duty, stop at about 10, 20 and 30 N, read `amps`; also note the drum fill (line out). Fit `k_n_per_a` and `offset_n` of T = k x (29 / r_pack) x (I - I_free) + offset. Start values 14.8 and -1.5 (D52 winch drum) | firmware `D51.tension` |
| G10 Tow limit | Default 40 N, cap 50 N at the dart. The lip-roller push on the carriage stays under the 19.9 N spring preload (0.8 margin) only beyond 1.6 m at 40 N and 2.4 m at 50 N (params tension.tow_cap_m). Keep the first tows at 40 N and short; check the cover eye for wear after each tow (the line turns 39 deg in it, inside the reel) | firmware |
| G5 Muzzle speed | Phone slow-motion video side-on, tape measure in the flight line: frames for 0.5 m | physics |
| G6 Range at 34 deg | Tape from the ground point under the rail pivot to the first touch-down, three shots, tether on | physics refit (`calib.py range`) |
| G7 Soil holding force | Dart anchored, luggage scale on the tether, pull slowly to 50 N | tow limit |
| G8 Rail friction | Rail on a board, dart in the cradle, tilt until it slides: friction = tan(angle) | physics |

### H. Other parts the CAD assumed

| Item | How | Changes | Reprint |
|---|---|---|---|
| H3 CSK20PP keyway depths | Caliper the inner keyway (2.8 assumed) and outer keyway (1.5 assumed) | sleeve rib, stub rib, drive gear and big gear seats | those parts |
| H4 BTS7960 module | Heatsink height (22 assumed) and the mounting hole spacing (40 x 40 assumed) | `frame_ebay` standoffs | electronics bay |

### After you measure

1. Fill in `docs/build/MEASURE_RESULTS.md` and put the photos in `originals/measure_2026-11/`.
2. Easy way: ask a Claude Code session in the repo to enter the results into `base/spec/params.py` and re-run.
3. By hand, in Terminal on the Mac:

   ```
   cd ~/GrappStar
   bash kedge/setup_mac.sh                                   # once: builds kedge/.venv
   # edit base/spec/params.py: WIPER and SPRING (measured=True), the D51 block for G9 / G15 / G17
   bash base/run_all.sh d51                                   # D51 assembly, audit (must say CLEAN), pack, pages
   cd base/physics && GRAPPSTAR_BUILD=D51 ../../kedge/.venv/bin/python d51.py   # range and motor note
   ```

   If `base/out/d51/audit.txt` does not say CLEAN, do not print: give the file to a Claude session.
4. Reprint only the parts named in the "Reprint" column.


## Numbers still assumed in params.py right now


params.py version: `1.5.0`.

| params.py name | State | Who fixes it |
|---|---|---|
| WIPER | assumed, not measured yet | MEASURE_LIST |
| SPRING | assumed, not measured yet | MEASURE_LIST |
| MOTOR | assumed, not measured yet | MEASURE_LIST |


# 15. Sources and appendices

This guide is built by `docs/build/make_guide.py` from the files below. A "NOT YET" row is a section that still
shows a placeholder; re-run the script after it lands.


| Source | Written by | In the repo |
|---|---|---|
| `base/spec/BASE_SPEC.md` | coordinator | yes |
| `base/pack` | cad-infra (print pack) | yes |
| `base/out` | cad-infra (assembly pipeline) | yes |
| `base/spec/D51.md` | coordinator (D51 MVP spec) | yes |
| `base/out/d51/guide.pdf` | cad (D51 build sheet) | NOT YET |
| `base/out/d51/pack/PRINT_SHEET.md` | cad (D51 print sheet) | NOT YET |
| `base/out/d51/BOM.md` | cad (D51 bill of materials) | NOT YET |
| `base/out/d51/physics/d51_physics.json` | physics (D51) | yes |
| `base/pack/fit_coupon/COUPON.md` | cad-infra (base fit coupon) | yes |
| `base/pack/coupons/COUPON_TEST.md` | cad-infra (risk coupons) | yes |
| `kedge/pack_v37/KEDGE_v37_run_sheet.pdf` | dart v37 pack | yes |
| `firmware/base/WIRING.md` | fw-base | yes |
| `firmware/base/README.md` | fw-base | yes |
| `firmware/base/CALIBRATION.md` | fw-base | yes |
| `firmware/base/BENCH_TEST.md` | fw-base | yes |
| `firmware/base/PROTOCOL.md` | fw-base | yes |
| `firmware/dart/WIRING.md` | fw-dart | yes |
| `firmware/dart/README.md` | fw-dart | yes |
| `firmware/dart/API.md` | fw-dart | yes |
| `firmware/dart/BENCH_TEST.md` | fw-dart | yes |
| `jetson/README.md` | jetson | yes |


Appendix attached after this page (when present): the D51 build sheet `base/out/d51/guide.pdf`. Print separately:
the dart run sheet (`kedge/pack_v37/KEDGE_v37_run_sheet.pdf`) and the electronics guide `docs/build/ELECTRONICS_BUILD.pdf`.

Printable one-pagers next to this guide: `docs/build/START_HERE.md`, `Wiring_Cheat_Sheet_Base.pdf`,
`Wiring_Cheat_Sheet_Dart.pdf`, `Commands_Cheat_Sheet.pdf`, `MEASURE_RESULTS.pdf` (fill-in).

Other documents in the repo: `kedge/V37_PROGRESS.md` (dart design, loads and checks),
`base/spec/D51.md`, `base/spec/BASE_SPEC.md` and `base/spec/DECISIONS.md` (base design and the decisions behind it), `firmware/base/PROTOCOL.md` (base serial protocol), `firmware/dart/API.md`
(dart HTTP API), `jetson/INTERFACES.md` (Jetson software).

# 16. Glossary

| Word | Meaning here |
|---|---|
| 3S, 2S | Battery cells in series: 3S LiPo = 3 cells, 9.9 to 12.6 V in use; 2S 18350 = 2 cells, 6.0 to 8.4 V |
| AF | Across flats: the spanner size of a nut or hex (M3 nut 5.5 AF) |
| AWG | Wire size: smaller number = thicker wire. 14 AWG for the wiper, 22 to 28 AWG for signals |
| Backlash | The small free play between two gears in mesh |
| BASE_SPEC, params.py | The base design description and the file with every shared number (`base/spec/`) |
| BTS7960 | The big motor driver board that runs the wiper motor in both directions |
| Backstop | The second one-way bearing, in the big gear hub: the big gear can only turn forward, so a cocked carriage stays cocked while the reel winds (and there is no de-cock) |
| Bevel pair | Two cone-shaped gears at 90 degrees: in D51 they turn the drive from the wiper shaft onto the lane beside the rail |
| Cock | Draw the launch springs back to the cock stop. D51 cannot let them back down: a cocked launcher is emptied by firing it |
| Crush rib | A thin printed rib that squashes to hold a bearing firmly in its seat |
| CSK20PP, sprag | One-way bearing: turns freely one way, locks the other |
| D9, D12, D27 ... | Numbered design decisions in `base/spec/DECISIONS.md`; they override older notes |
| Deadman | A move that stops by itself unless the same command is sent again in time (the `jog` command) |
| E-clip | A small spring-steel clip that snaps into a groove on a pin to stop it sliding out |
| estop | Emergency stop command: wiper off (the same as `stop` in D51) |
| Dog teeth | Square teeth on the face of the winch collar and of the drum that lock together to drive the drum |
| In line | The D51 line layout: the line runs straight from the top of the winch drum to the dart (decisions D51g, D52) |
| Fuse | Thin link that melts and cuts the power if the current is far too high |
| Heat-set insert | Brass M3 thread pressed into a printed hole with a hot soldering iron |
| Hole compensation | Bambu Studio setting that makes printed holes slightly bigger or smaller |
| IS | The BTS7960's current-sense output, read by the ESP32 to know the wiper current |
| Jam nut | A second nut tightened against the first so a screw cannot turn |
| JSON line | One command or reply as text in curly brackets, for example `{"cmd":"ping"}` |
| Module (m1.5, m2) | Gear tooth size: pitch diameter = module x number of teeth |
| N20 | Small 12 mm gearmotor (the dart's motors; the D51 base has none) |
| Play (lost motion) | The 36 degrees the motor turns before the launch sleeve moves on a forward run: it lets the winch collar screw out first |
| PPA-CF | Strong carbon-filled nylon filament, for loaded gears and keyed shafts |
| Printed contact | A switch made from an M3 screw head touching an M3 nut |
| pty | A pretend serial port on the Jetson, used by the fake base for tests |
| Pull-down / pull-up | A resistor that holds a pin low (or high) when nothing else drives it |
| Self-tapper | A screw that cuts its own thread into plastic |
| SHCS | Socket head cap screw (hex key head), ISO 4762 |
| Shear pin | A printed pin that breaks on purpose to protect the gears from the wiper's full torque |
| Screw collar | The winch's clutch: a collar on a coarse screw on the drum shaft; a light finger holds it back, so motor backward screws it into the drum's teeth and forward screws it out |
| Winch drum | The D52 reel: a drum behind the rail that winds the line; free (only a light drag pad) when the collar is out |
| SW_INDEX | The printed contact on the coupler's 6-bump cam: the firmware counts its edges for the wiper angle |
| Take-up | The short backward run after each cock step that winds in the slack that step made (the cock is 24 steps of about 17 deg, decisions D51j, D52), and once more at full draw in the fire, so the line is never more than 10 mm loose and tight at the shot |
| Telemetry | The status line the base sends 10 times a second (`tel`) |
| Tether | The Dyneema line between the base and the dart |
| VTX | The dart's video transmitter (5.8 GHz). Never power it without its antenna |
| XT60 | The yellow battery plug used on the LiPo and its leads |
