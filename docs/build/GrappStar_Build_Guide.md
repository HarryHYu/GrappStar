# GrappStar build guide

One guide from parts to first mission: print, wire, flash, calibrate, test. Every hands-on step is in order. Every
wiring step starts with the battery unplugged.


Built 2026-12-09 11:13 Sydney time from commit `1492fca`.


How to use it: read section 1 and 2 first, then work through the "Order of work" list in section 1. Where a section
says "From `some/file.md`", that text comes straight from the repo, so it is always the latest version. Re-build the
guide after any change, from the repo folder: `kedge/.venv/bin/python docs/build/make_guide.py`.



*From `docs/build/FIRST_DAY.md`:*

## First session back: what to do, in order

Everything else waits until these are done. The measuring takes an afternoon; nothing has to be bought.

### 1. Read (15 minutes)

- Build guide sections 1 (what the system is) and 2 (safety).
- The rule for every wiring step: battery unplugged first.

### 2. Measure (1 to 2 hours; caliper, kitchen scale, water bottles, phone camera)

Take a photo of every caliper reading and put them in a new folder `originals/measure_2026-11/` (create it).
Write each number into `docs/build/MEASURE_RESULTS.md` (a fill-in sheet; print it).

1. Wiper motor (MEASURE_LIST A1 to A5, A8): output shaft diameter and flats, end thread and length, the mount hole
   pattern (press the motor face onto paper), the housing size, the boss and hub.
2. Launch springs (B1 to B3), safety glasses on while a loaded spring hangs: free length with a steel rule or
   tape (the spring is longer than a caliper), then hang about 1, 2 and 3 kg of water bottles (weigh each load:
   W1, W2, W3 in kg) from ONE spring and measure hook to hook each time (L1, L2, L3 in mm). Both springs.
   `python3 base/physics/calib.py spring L0 W1:L1 W2:L2 W3:L3` gives the rate, the initial tension and the force
   at full cock, for each spring. Enter the mean of the three springs' rate and initial tension; the STRONGEST
   spring's force at full cock decides the spring anchor holes (MEASURE_LIST B4: over 38.4 N, hole set F).
3. Small parts (group H): CSK20PP keyway depths, BTS7960 heatsink height and hole spacing.
4. Count the parts box (group C): 8 mm steel rod (about 190 mm), 693ZZ left after the dart (the D51 base needs 2),
   three Century C-243 springs, two CSK20PP, resistors (2 x 10 k, 1 k, 680 R, 100 k, 22 k), spare XT60s, and the coupon extras
   (MEASURE_LIST C21).
5. Update the design with the numbers (build guide section 14, "After you measure"): the easy way is to open
   Claude Code in the repo, give it MEASURE_RESULTS.md and ask it to enter the numbers in params.py and re-run the
   base pipeline and the physics. By hand: the commands are in that section.

### 3. Buy

- Nothing. The compact reel (D51h) dropped the 608: its stub runs in plain printed bushings.

### 4. Print first (test pieces only)

1. The dart fit coupon (`kedge/pack_v30/fit_coupon.stl`, 20 minutes). Check it against run sheet section 4.
2. The base fit coupon (`base/pack/fit_coupon/coupon_plate_1.3mf`, PLA; checks in its COUPON.md; skip tile A, the 608
   seats) and the two base risk coupon plates (`base/pack/coupons/risk_plate_1_PLA.3mf` PLA, `risk_plate_2_PPA-CF.3mf` PPA-CF: hardened
   nozzle, dry spool) and the test sheet `COUPON_TEST.pdf` (test stage 0). Every check must pass before the big
   base parts. The coupons need a few bought parts (C21) and one each of F693ZZ, 693ZZ and a CSK20PP.
3. The dart plates A and B do not wait for the base coupon or the measurements: start them once the dart fit
   coupon passes.

### 5. Do NOT do yet

- Do not print the big base parts until the coupons pass AND the measurements are in params.py and the pipeline
  has been re-run (the motor adapter, can stay and wiper shaft coupler depend on them).
- Do not connect the LiPo to anything new. No wiring with a battery plugged in, ever.
- Do not fit the launch springs (they go on at test stage 5).
- Do not fire anything. When the time comes: never without the tether tied on.
- Do not plug the dart into the Mac with its power loop plug in.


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
    so a cocked carriage stays cocked. The spincast reel winds the line in.
  - The reel sits IN LINE behind the rail's rear end (decision D51g): its spool does not turn and lies on the line's
    own axis, so the line runs straight from the reel's eye along the rail, through the carriage's pusher hole, to
    the dart's tail. No pulley, no bend. A rotor in front of the spool carries a pickup pin: winding (backward) the pin
    stands out and lays the line on the spool; every forward run pulls it in, so at the shot the line peels off the
    front of the spool with about 0.8 N of drag. One bevel pair and a shaft beside the rail turn the drive round the
    corner to the reel; the line itself never turns a corner.
  - The rail is fixed at 34 degrees by the end block (one plate that also carries the launch sleeve's outer end).
    Range about 6.4 m (physics, below).
  - Stopped: the self-locking worm of the wiper holds the cock and the tow. There is no de-cock: a cocked launcher
    is emptied only by firing it with the tether tied on.
  - Protection: current trips in the firmware and a printed torque limiter (about 7 N m) in the wiper coupler.
  - Brain: an ESP32-S3 DevKitC on USB from the Jetson, a BTS7960 for the wiper, and three printed contact switches
    (an M3 screw head touching an M3 nut): SW_HOME (carriage home), SW_SEATED (dart in the carriage) and SW_INDEX (a
    6-bump cam on the coupler: the wiper angle).
- **Dart (KEDGE).** 42 mm x 152 mm, its own XIAO ESP32S3, 2S 18350 pack, WiFi access point. After landing a kick
  leg swings over the nose and plants a foot auger, then two drill pods swing down and screw in. A nose camera
  sends analog video at 5.8 GHz.

How they talk: the Jetson talks to the base over USB serial (JSON lines, `firmware/base/PROTOCOL.md`) and to the dart
over WiFi (HTTP at 192.168.4.1, `firmware/dart/API.md`). Video is analog 5.8 GHz into the USB capture.

A mission (D51): `cock` (the carriage is drawn back in 16 steps of 25 wiper deg, each followed by a short take-up
that winds in the slack that step made, so the line is never more than 14 mm loose; READY at the cock stop); `arm` and `fire` on your confirmation (the shot, then the big gear resets); the dart flies, lands and
anchors; `tow` winds the line to the tension limit (40 N default, 50 N cap) and the worm holds it; the dart lets go;
`retrieve` reels it in and pulls it tail first up the rail into the carriage until SW_SEATED; `cock` again.

Range today (D51, from `base/out/d51/physics/d51_physics.json`, rail fixed at 34 degrees, measured from the ground point under the rail pivot): about 6.4 m with the 0.8 N spincast peel, leaving the rail at about 9.4 m/s; about 7.2 m if the peel is 0.5 N. These numbers change after the spring, wiper and peel measurements; rebuild the guide.

The bench peel test (section 14) refits it; the full note is in section 12.

## Order of work

0. Get the repo onto the Mac (Terminal; if macOS asks to install the command line developer tools for `git`,
   say Install and run the command again): `cd ~ && GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/HarryHYu/GrappStar.git`
   (skips the 145 MB photo PDF). `git pull` updates it later.
1. Measure the wiper motor shaft, mount and housing (section 14, group A), the springs (group B), and the parts in
   group H. Put the numbers in `base/spec/params.py` and re-run the D51 base pipeline and the physics (section 14,
   "After you measure"). The base parts that touch the motor depend on them.
2. Confirm the parts box (section 14, group C). Nothing to buy: the compact reel (D51h) no longer needs the 608.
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
  the Mac's USB while the battery goes in (firmware/base/WIRING.md Part D does this), but never plug the USB in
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

- The wiper motor is strong (about 15 N m) and self-locking. Hands out of the gears, the reel drive and the rail
  while the battery is plugged in. The reel's lane shaft beside the rail and the three gears behind the reel turn
  whenever the wiper turns: no guard in the MVP, so keep fingers and loose clothing away.
- **Stopping (the same everywhere):** 1. send `estop` or `stop` (D51: both stop the wiper; there is nothing to park).
  2. If anything still moves, pull lead #2's XT60: the wiper loses power, the Jetson stays up. Keep that plug within
  arm's reach whenever the base is powered; it is the physical kill switch. 3. Only then the main battery plug.
- **Cutting power freezes stored energy, it does not release it.** The wiper worm self-locks and the big gear has a
  backstop, so a drawn spring and a line under tension stay loaded with the power off. The dart has its own battery.
- **D51 cannot de-cock.** The backstop stops the big gear turning back, so a cocked carriage is emptied only by
  firing it, tether tied on, area clear. If the firmware cannot fire (a fault you cannot clear), unload by hand:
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
- **Line under tension:** the worm holds the line and nothing at the base lets it off (a forward run would cock the
  launcher, not pay line out). During any pull (hand test or tow) stand beside or behind the rover, never in line
  with the dart, glasses on. To slacken it, release the dart or drive the rover toward the dart. Calibrate the
  current-to-tension number (MEASURE_LIST G9) before any tow.
- Chock or brake the rover during every shot and every tow. Strap the LiPo down under a cover on the rover.
- **Picking up a landed dart:** send dart STOP, check it reads IDLE (an armed dart can start anchoring when moved),
  then pull its loop plug before you touch it.
- The dart is about 250 g leaving the rail at about 7.6 m/s: about 7 J, like a hard-thrown cricket ball, with sharp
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


*From `base/out/d51/BOM.md`:*

### Bill of materials

#### Printed parts

| part | subsystem | material | qty | mass g each | mass g total | notes |
|---|---|---|---|---|---|---|
| drum_index_block | drum | PLA | 1 | 8.1 | 8.1 | SW_INDEX block: 2 x M3 x 20 through the D51 drive bracket bosses, tapped into the block, M3 nut contact |
| drum_index_lever | drum | PLA | 1 | 0.9 | 0.9 | SW_INDEX lever on the 6-bump coupler cam (D12 fallback encoder) |
| drum_magnet_cap | drum | PLA | 1 | 1.9 | 1.9 | Spigot end cap (the D50 magnet cap, no magnet in D51): holds the main shaft endwise against the sleeve end, M3 x 6 onto the flat |
| drum_shear_pin | drum | PLA | 6 | 0.3 | 1.6 | Torque limiter shear pin d4.8 (about 7 N m), prints lying; print 6, 5 are spares |
| frame_can_stay | frame | PLA | 1 | 28.4 | 28.4 | can stay: post on the motor plate (2 x M3 x 12 into plate inserts), cable tie or hose clamp round the can through the cradle slots; reprint with the adapter |
| frame_cheek_r | frame | PLA | 1 | 205.4 | 205.4 | motor plate (y -10..0, front face = the spec's y 0): window for the puck adapter, 8 rim holes (M3 x 12 from the front into the puck lip), bridge to the motor leg (2 x M3 x 12), can stay and hood inserts; carved round the other subsystems |
| frame_deck_1 | frame | PLA | 1 | 138.8 | 138.8 | deck: M3 inserts for every frame foot; 3 x M3 rover holes (it is its own drill template) |
| frame_deck_2 | frame | PLA | 1 | 315.9 | 315.9 | deck: M3 inserts for every frame foot; 12 x M3 rover holes (it is its own drill template) |
| frame_ebay | frame | PLA | 1 | 175.3 | 175.3 | electronics bay: ESP32-S3 cradle (USB slot), BTS7960 on standoffs with vents, DRV8833, MP1584, HX711 pockets, fuse cradle, wire exits with tie anchors |
| frame_ebay_esp_clamp | frame | PLA | 1 | 1.6 | 1.6 | ESP32 hold-down over the module end, 2 x M3 x 8 into the cradle posts |
| frame_ebay_lid | frame | PLA | 1 | 71.4 | 71.4 | bay lid: grille over the BTS7960, 4 x M3 into the corner bosses |
| frame_motor_leg | frame | PLA | 1 | 117.3 | 117.3 | motor support leg (prints upright): 4 x M3 x 10 into the deck, 2 x M3 x 12 along y into the bridge behind the motor plate |
| launch_carriage | launch | PLA | 1 | 59.6 | 59.6 | Carriage: rack, shoes, dart cradle, pusher with tether hole, spring arms and pegs, SW feet |
| launch_carriage_yoke | launch | PLA | 1 | 30.0 | 30.0 | Bolted yoke: both spring arms (hit the stop, d8.1 holes for the 8 mm steel rod spring pegs, D5 holes at y +-56 empty), cross bar, keys, SW_SEATED block, rigid SW_HOME foot. Prints on the peg boss bottoms and key plates (w 62) |
| launch_drive_washer | launch | PLA | 1 | 0.2 | 0.2 | Spacer washer: drive gear hub to the left cheek |
| launch_gear_clip | launch | PLA | 1 | 0.6 | 0.6 | C clip on the stub groove beyond the left cheek |
| launch_gear_washer | launch | PLA | 1 | 0.8 | 0.8 | Spacer washer on the stub: big gear hub to the left cheek |
| launch_muzzle_roller | launch | PLA | 1 | 0.5 | 0.5 | Lip roller at the carriage front: the tether bends down over it in tow and retrieval (groove r 6 for the 1 mm line), 693ZZ inside |
| launch_muzzle_washer_l | launch | PLA | 1 | 0.0 | 0.0 | Lip roller thrust washer (0.9 thick, flange on the cheek side) between the bearing inner race and the cheek: put both in the roller bore, then drop roller and washers into the fork slot |
| launch_muzzle_washer_r | launch | PLA | 1 | 0.0 | 0.0 | Lip roller thrust washer (0.9 thick, flange on the cheek side) between the bearing inner race and the cheek: put both in the roller bore, then drop roller and washers into the fork slot |
| launch_rail_front | launch | PLA | 1 | 137.8 | 137.8 | Rail front piece: shoe track end, spring anchor posts with straps, muzzle tie |
| launch_rail_mid | launch | PLA | 1 | 178.0 | 178.0 | Rail mid piece: shoe track, cheeks on the sleeve, big gear stub bosses (slot right, D hole left), lever seats, strut pilots (the old aim lug holes) |
| launch_rail_rear | launch | PLA | 1 | 126.6 | 126.6 | Rail rear piece: shoe track, walls, the reel mount block behind the rear end (4 x M3 x 20 into the spincast frame flange; no tether pulley: the line runs straight from the reel eye on the axis) |
| launch_rail_splice_l | launch | PLA | 1 | 0.3 | 0.3 | Top splice strap over the front rail joint (4 x M3 x 10 self tap) |
| launch_rail_splice_r | launch | PLA | 1 | 0.3 | 0.3 | Top splice strap over the front rail joint (4 x M3 x 10 self tap) |
| launch_seat_clip | launch | PLA | 1 | 0.1 | 0.1 | Head cap on the plunger pin (rests on the yoke block) |
| launch_spring_bridge | launch | PLA | 1 | 44.8 | 44.8 | Spring bridge: the centre spring's anchor fork over the dart path (10 mm over the dart), legs outside the front anchor posts, 2 x M3 x 12 per leg into the post faces; prints upside down |
| launch_stop_frame_l | launch | PLA | 1 | 32.7 | 32.7 | Stop frame (print outboard face down): outboard preload ledge, anchor seat, rear foot (2 x M3x12 into the rail wall), front foot (2 x M3x16 into the rail front plate, hex key through the d6.5 holes in the front wall). Fit before the spring guards and the main springs |
| launch_stop_frame_r | launch | PLA | 1 | 32.7 | 32.7 | Stop frame (print outboard face down): outboard preload ledge, anchor seat, rear foot (2 x M3x12 into the rail wall), front foot (2 x M3x16 into the rail front plate, hex key through the d6.5 holes in the front wall). Fit before the spring guards and the main springs |
| launch_stop_spring_l | launch | PLA | 1 | 84.6 | 84.6 | Carriage stop flexure: 15 loops (29 tapered leaves t 3.5/1.0 x 14), print upside down on the flat w 83.5 face, 100% infill / all perimeters; preload 4.6 mm by 2 x M3x20 draw screws through the frame front wall |
| launch_stop_spring_r | launch | PLA | 1 | 84.6 | 84.6 | Carriage stop flexure: 15 loops (29 tapered leaves t 3.5/1.0 x 14), print upside down on the flat w 83.5 face, 100% infill / all perimeters; preload 4.6 mm by 2 x M3x20 draw screws through the frame front wall |
| launch_sw_home | launch | PLA | 1 | 0.8 | 0.8 | SW_HOME printed flex lever on the right rail lip, at rest (prints on its side): beam 0.8 thick, contact gap 0.50 (one screw turn), pad pretravel 0.70 + overtravel 0.25, peak strain 0.10 % (limit 0.8 %) |
| launch_sw_seated | launch | PLA | 1 | 0.8 | 0.8 | SW_SEATED printed flex lever on the left rail lip, at rest (prints on its side): beam 0.8 thick, contact gap 0.50 (one screw turn), pad pretravel 0.70 + overtravel 0.25, peak strain 0.10 % (limit 0.8 %) |
| launch_end_block | spincast | PLA | 1 | 150.7 | 150.7 | End block and strut in one plate on the rail's outer wall: the launch sleeve end bushing with the thrust lip, the pad that fixes the rail at 34 deg (2 x M3 x 20 into the old aim lug pilots), 4 x M3 x 10 into deck inserts |
| spincast_bracket | spincast | PLA | 1 | 115.8 | 115.8 | Drive bracket on the deck: the cluster's two bushings (plate and rear arm), the lane's front bushing beyond the bevel apex, the SW_INDEX block bosses, 4 x M3 x 10 into deck inserts |
| spincast_cover | spincast | PLA | 1 | 40.2 | 40.2 | Nose cone with the EYE on the dart axis (rounded mouths): the line leaves straight towards the pusher; 3 rim tabs, M3 x 12 from the front into the frame plate; prints rim down |
| spincast_drag | spincast | PLA | 1 | 4.0 | 4.0 | Drag disc: 3 printed flexure fingers drag on the spool boss (no O-ring), spiral slot moves the pin |
| spincast_frame | spincast | PLA | 1 | 98.7 | 98.7 | Reel frame: rear plate (stub bushing, spool, cover, gear cap, lane bushing and guard socket, idler) and a U keel under the cover to the flange on the rail-rear block (4 x M3 x 20 from the block front); prints on the keel |
| spincast_gear_cap | spincast | PLA | 1 | 34.6 | 34.6 | Gear cap: encloses the lane gear, idler and rotor gear behind the frame plate and holds the idler axle at its outer end; the idler axle and 2 x M3 x 16 into the frame plate |
| spincast_lane_guard | spincast | PLA | 1 | 15.0 | 15.0 | Lane guard tube d16: the lane turns inside it from the reel frame (keyed D socket) to just behind the bevel; prints on its flat |
| spincast_spool | spincast | PLA | 1 | 24.8 | 24.8 | Stationary spool on the line axis: 12 m of 1 mm Dyneema (core d28 tapered, flanges d48 / d46); 3 x M3 x 8 through its tabs into the frame plate; the stub runs in its bore |
| drum_coupler | drum | PPA-CF | 1 | 89.3 | 89.3 | Coupler: 7 N m shear pin limiter (D8), bus gear 50T m1.5 (D25), SW_INDEX cam, REEL journal, hex socket; prints hub end down, tree support under the bus gear ring |
| drum_coupler_hub | drum | PPA-CF | 1 | 14.6 | 14.6 | Coupler hub on the wiper shaft (bore parametric: WIPER), M8 nut inside, shear pin hole |
| drum_shaft | drum | PPA-CF | 1 | 45.1 | 45.1 | Main shaft: hex 22 AF through the D51 sleeve's hex ring, d12 spigot through the launch sleeve, end cap; prints on a hex flat (support under the spigot) |
| frame_motor_adapter | frame | PPA-CF | 1 | 302.7 | 302.7 | puck adapter: slotted M6 holes (+-4 mm) for the motor bosses, rear lip with 8 M3 inserts for the rim screws; reprint when the motor is measured |
| launch_big_gear | launch | PPA-CF | 1 | 163.7 | 163.7 | Big gear m2.5: sector layer 27 of 40 teeth (rack, v10 release teeth) + full 40T layer (drive), SW_GAP cam bump, on the rail pin |
| launch_drive_gear | launch | PPA-CF | 1 | 29.9 | 29.9 | Drive gear m2.5 26T, sprag #1 inside on an integral key rib |
| launch_gear_stub | launch | PPA-CF | 1 | 18.8 | 18.8 | D51 fixed d20 stub for the big gear: head on the right cheek, key rib in sprag #2's inner race, D flat in the left cheek (takes the backstop torque), C clip groove; prints lying on its flat |
| launch_seat_plunger | launch | PPA-CF | 1 | 1.0 | 1.0 | SW_SEATED plunger: foot pad + stem with a 45 deg chamfer, clip groove on top |
| launch_seat_pushrod | launch | PPA-CF | 1 | 0.2 | 0.2 | SW_SEATED pushrod d3.2 with the stem slot |
| launch_sleeve | launch | PPA-CF | 1 | 70.3 | 70.3 | Launch sleeve d20 with its hex ring (slides on the main shaft hex, drives the sleeve both ways; prints ring down), flange, key rib for sprag #1, journals |
| launch_yoke_peg_l | launch | PPA-CF | 1 | 1.2 | 1.2 | Spring peg on the yoke arm (printed PPA-CF lying down, or 8 mm steel rod 20 long): pressed into the blind d8.1 hole from below up to its end (a drop of CA if it is loose), the spring hook sits on the 6 mm below the boss (held at w 60 by the spring line); ends deburred |
| launch_yoke_peg_m | launch | PPA-CF | 1 | 0.8 | 0.8 | Centre spring peg across the yoke post fork (printed PPA-CF lying down, layers along the pin: 40 N in double shear; 1.4 g moving instead of 7 g of steel), pressed in |
| launch_yoke_peg_r | launch | PPA-CF | 1 | 1.2 | 1.2 | Spring peg on the yoke arm (printed PPA-CF lying down, or 8 mm steel rod 20 long): pressed into the blind d8.1 hole from below up to its end (a drop of CA if it is loose), the spring hook sits on the 6 mm below the boss (held at w 60 by the spring line); ends deburred |
| spincast_bevel_a | spincast | PPA-CF | 1 | 3.1 | 3.1 | Bevel 20T m1.5 on the cluster shaft flat (a drop of CA): turns the drive onto the lane |
| spincast_bevel_b | spincast | PPA-CF | 1 | 3.6 | 3.6 | Bevel 20T m1.5 on the lane's front flat: slid along the lane into mesh (towards the apex), a drop of CA |
| spincast_cluster | spincast | PPA-CF | 1 | 10.3 | 10.3 | Cluster spur 25T m1.5: meshes the coupler's 50T bus gear between the drive bracket's rear arm and its plate, on the cluster shaft flat (a drop of CA) |
| spincast_gear | spincast | PPA-CF | 1 | 15.2 | 15.2 | Rotor gear 32T m1.5 on the stub's rear flat (a drop of CA): rotor 1.25 x wiper both ways |
| spincast_idler | spincast | PPA-CF | 1 | 11.5 | 11.5 | Idler 28T m1.5 on a 693ZZ: lane gear to rotor gear (same sense) |
| spincast_lane | spincast | PPA-CF | 1 | 25.9 | 25.9 | Lane shaft d10 along the rail's motor side (rail y -68, w 42): from the reel frame plate bushing to the drive bracket's front bushing beyond the bevel apex; one flat full length (prints on it, diagonal on the bed) |
| spincast_lane_gear | spincast | PPA-CF | 1 | 5.5 | 5.5 | Lane gear 20T m1.5 behind the reel frame plate, on the lane flat (CA) |
| spincast_pin | spincast | PPA-CF | 1 | 0.2 | 0.2 | Pickup pin: slides in the rotor skirt; OUT (3 mm proud) when the rotor winds, IN when it unwinds, moved by the drag disc slot; its peg rides the slot |
| spincast_rotor | spincast | PPA-CF | 1 | 15.2 | 15.2 | Spincast rotor (the ground-station design) about the dart axis: skirt over the spool front, pickup pin guide, D bore on the stub flat (a drop of CA); prints face down |

#### Printed totals

| material | parts | mass g | filament m (1.75 mm) |
|---|---|---|---|
| PLA | 46 | 2366 | 793.3 |
| PPA-CF | 22 | 829 | 275.8 |

#### Bought parts

##### Bearings

| item | count | used by |
|---|---|---|
| 693ZZ 3x8x4 | 2 | launch_muzzle_roller_brg, spincast_idler_brg |
| CSK20PP 20x47x14 sprag #1 | 1 | launch_sprag |
| CSK20PP 20x47x14 sprag #2 (backstop) | 1 | launch_backstop |

##### Fasteners

| item | count | used by |
|---|---|---|
| M3 nut | 2 | launch_sw_seated_nut, launch_sw_home_nut |
| M3 nyloc nut | 1 | launch_muzzle_roller_axle |
| M3x16 SHCS | 2 | launch_muzzle_roller_axle, spincast_idler_axle |
| M3x6 SHCS | 2 | launch_sw_seated_screw, launch_sw_home_screw |

##### Other

| item | count | used by |
|---|---|---|
| (part of the wiper motor) | 1 | frame_wiper_shaft |
| 12 V car wiper motor (self-locking worm), 2-wire rebuild | 1 | frame_wiper_motor |
| 8 mm steel rod, 14 long, ends deburred | 1 | launch_anchor_pin_m |
| 8 mm steel rod, 33 long, two 0.5 mm flats filed (spur 9 long from the rear end + 10, bevel end 6.5) | 1 | spincast_cluster_shaft |
| 8 mm steel rod, 49 long, two 0.5 mm flats filed from the ends (gear end 8.5 long, rotor end 5 long) | 1 | spincast_stub |
| 8 mm steel rod, cut to length (see note), ends deburred | 2 | launch_anchor_pin_l, launch_anchor_pin_r |
| BTS7960 43 A module (IBT-2) | 1 | frame_pcb_bts7960 |
| Century C-243 (5/8 x 6-1/2 in x 0.054 in wire) extension spring | 3 | launch_spring_l_hook_a, launch_spring_r_hook_a, launch_spring_m_hook_a |
| Dyneema braid 1 mm (LINE) | 10 | launch_line_a0, launch_line_a1, launch_line_a2, launch_line_a3, launch_line_a4, launch_line_a5, launch_line_a6, launch_line_a7, launch_line_a8, spincast_line_pack |
| Espressif ESP32-S3-DevKitC-1-N8 | 1 | frame_pcb_esp32 |
| inline ATO fuse holder + 20 A fuse | 1 | frame_fuse_20a |
| KEDGE v35 dart (reference, built separately) | 1 | launch_dart |
| launch_line_p (bought, no bought_ref) | 1 | launch_line_p |
| launch_spring_l_0 (bought, no bought_ref) | 1 | launch_spring_l_0 |
| launch_spring_l_1 (bought, no bought_ref) | 1 | launch_spring_l_1 |
| launch_spring_l_2 (bought, no bought_ref) | 1 | launch_spring_l_2 |
| launch_spring_l_3 (bought, no bought_ref) | 1 | launch_spring_l_3 |
| launch_spring_l_4 (bought, no bought_ref) | 1 | launch_spring_l_4 |
| launch_spring_l_hook_c (bought, no bought_ref) | 1 | launch_spring_l_hook_c |
| launch_spring_m_0 (bought, no bought_ref) | 1 | launch_spring_m_0 |
| launch_spring_m_1 (bought, no bought_ref) | 1 | launch_spring_m_1 |
| launch_spring_m_2 (bought, no bought_ref) | 1 | launch_spring_m_2 |
| launch_spring_m_3 (bought, no bought_ref) | 1 | launch_spring_m_3 |
| launch_spring_m_4 (bought, no bought_ref) | 1 | launch_spring_m_4 |
| launch_spring_m_hook_c (bought, no bought_ref) | 1 | launch_spring_m_hook_c |
| launch_spring_r_0 (bought, no bought_ref) | 1 | launch_spring_r_0 |
| launch_spring_r_1 (bought, no bought_ref) | 1 | launch_spring_r_1 |
| launch_spring_r_2 (bought, no bought_ref) | 1 | launch_spring_r_2 |
| launch_spring_r_3 (bought, no bought_ref) | 1 | launch_spring_r_3 |
| launch_spring_r_4 (bought, no bought_ref) | 1 | launch_spring_r_4 |
| launch_spring_r_hook_c (bought, no bought_ref) | 1 | launch_spring_r_hook_c |
| perfboard 55 x 31 (dividers, pull-downs, 3V3 and GND buses), 2 x M3 x 10 on wall bosses | 1 | frame_perfboard |

Parts that are not printed and have no bought_ref: launch_spring_l_hook_c, launch_spring_l_0, launch_spring_l_1, launch_spring_l_2, launch_spring_l_3, launch_spring_l_4, launch_spring_r_hook_c, launch_spring_r_0, launch_spring_r_1, launch_spring_r_2, launch_spring_r_3, launch_spring_r_4, launch_spring_m_hook_c, launch_spring_m_0, launch_spring_m_1, launch_spring_m_2, launch_spring_m_3, launch_spring_m_4, launch_line_p.


#### D51 hardware (all in hand; counts from the build steps)

| item | count | where |
|---|---|---|
| M3 x 4 x 5 heat-set insert | 36 | deck 16, motor plate 4, puck rim 8, electronics bay 8 |
| M3 x 25 SHCS + washer + nyloc | 15 | deck to the rover plate (drill 3.4 mm) |
| M3 x 6 SHCS | 8 | SW_HOME, SW_SEATED and SW_INDEX contact screws, end cap on the spigot flat, bay lid 4 |
| M3 x 8 SHCS | 5 | spool tabs to the reel frame plate 3, ESP32 clamp 2 |
| M3 x 10 SHCS | 30 | motor leg 4, drive bracket 4, end block 4, bay floor pads 4, yoke 2, contact lever roots 2, splice straps 8, perfboard 2 |
| M3 x 12 SHCS | 23 | leg bridge 2, puck rim 8, can stay 2, reel cover tabs 3, stop frame rear feet 4, spring bridge legs 4 |
| M3 x 16 SHCS | 8 | stop frame front feet 4, lip roller axle 1, reel idler axle 1, gear cap 2 |
| M3 x 20 SHCS | 20 | rail flange pairs 8, stop spring draw screws 4, SW_INDEX block 2, end block pad 2, reel frame to the rail block 4 |
| M3 nut | 11 | rail flanges 8, contacts 3 |
| M3 nyloc | 1 | lip roller axle |
| M6 bolt and nut (motor bosses) | 3 | wiper on the puck (size per MEASURE A4 / A8) |
| Cable ties | 4 | can stay, wire strain relief |


# 4. Printing

Printer: Bambu X2D (bed 256 x 256 x 260 mm). PLA for everything except loaded gears and keyed shafts, which are
PPA-CF (the print list says which).

Print settings (the 3MF files carry geometry only: set material and settings in Bambu Studio for each plate):

| Plate | Material | Layer | Walls | Infill | Top / bottom | Hole compensation |
|---|---|---|---|---|---|---|
| Dart fit coupon, dart plates A and B | PLA | 0.16 mm | 4 | 40% gyroid | 5 / 5 | start at 0; adjust from the dart fit coupon (run sheet section 4) |
| Base fit coupon, risk plate 1 | PLA | 0.2 mm | 4 | 40% gyroid | 5 / 5 | 0 ("print as exported") |
| Risk plate 2 | PPA-CF | 0.2 mm | 6 | 60% gyroid | 6 / 6 | 0 |
| Base plates, PLA | PLA | 0.2 mm | 4 | 40% gyroid | 5 / 5 | 0, unless the coupons showed a fit off |
| Base plates, PPA-CF | PPA-CF | 0.2 mm | 6 | 60% gyroid | 6 / 6 | 0, unless the coupons showed a fit off |

Supports: none on the coupon plates and the dart plates. The base plates do need them: the D51 print sheet
(`base/out/d51/pack/PRINT_SHEET.pdf`) lists the parts that need supports; turn supports on in Bambu Studio for
those (type tree, "On build plate only"). The two carriage stop flexures, the gears, the reel rotor and the pickup
pin need 100 % infill (all perimeters), set on those objects. The lane (the long d10 shaft) lies on its flat,
diagonal on the bed. The print sheet has the final word for each part.

Hole compensation is a process setting in Bambu Studio, "X-Y hole compensation" (Process, Quality tab; the name may
move between versions). It is saved with each project, so check it on every plate.

PPA-CF (risk plate 2 and the loaded base parts): hardened steel nozzle only (CF wears a brass nozzle quickly).
Dry the spool first (about 80 C for 8 hours in a filament dryer, or the printer's own drying if it has one; it
absorbs water and prints weak and stringy otherwise). Use the Bambu PPA-CF profile for temperatures. Print with the
room ventilated, and wear a dust mask when sanding or trimming CF parts.

Order: dart fit coupon first (20 minutes, checks your printer's hole sizes), then the base fit coupon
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

Dart plates (in `kedge/pack_v30/`, also inside `kedge/dist_v30/KEDGE_v30_build_pack.zip` under `print/`):

- `kedge/pack_v30/plate_A_hull.3mf`
- `kedge/pack_v30/plate_B_legs_tray.3mf`
- `kedge/pack_v30/fit_coupon.stl` (print this first, 20 minutes)

| Dart part | Print pose | Size on bed mm | Volume cm3 |
|---|---|---|---|
| hull_top | split face down (on the bed), saddle up | 121 x 50 x 35 | 17.41 |
| hull_bottom | split face down, belly up | 121 x 42 x 21 | 11.5 |
| nose | tip down on the bed (flat Ø22), spigot up | 42 x 42 x 27 | 8.25 |
| tail_cap | end face down, spigot up (no supports) | 42 x 42 x 15 | 7.13 |
| tray | keel down on the bed; discs stand up, decks bridge 26 mm between discs | 109 x 39 x 36 | 15.98 |
| kick_leg | on its side (pole axis horizontal, hub face down) | 119 x 15 x 15 | 8.7 |
| drill_leg_L | upright, motor pocket open to the top (as installed folded) | 46 x 15 x 13 | 3.37 |
| drill_leg_R | upright, motor pocket open to the top (as installed folded) | 46 x 15 x 13 | 3.37 |
| drill_leg_L_auger | base down, nut slot sideways | 17 x 17 x 73 | 5.5 |
| drill_leg_R_auger | base down, nut slot sideways | 17 x 17 x 73 | 5.5 |
| foot_auger | base down | 17 x 17 x 40 | 3.06 |
| coupler_L | standing on its socket end | 7 x 6 x 36 | 1.24 |
| coupler_R | standing on its socket end | 7 x 6 x 27 | 0.9 |

Settings: PLA, 0.4 nozzle, 0.16 mm layers, 4 walls, 40% gyroid infill, 5 top and bottom layers, supports off, brim on for the augers and couplers. Hole compensation from the fit coupon (run sheet section 4).


## Base prints

The D51 print pack comes from the base pipeline (`base/out/d51/pack`: PRINT_SHEET.pdf, the plates in
`plates/plate_<n>_<material>.3mf`, print_report.json, and `grappstar_d51_print_pack.zip` with every STL by
material). It holds every part already in print orientation, the plates as 3MF, and the material for each part.

### Print sheet

Generated 2026-12-08 23:09. Bed 256 x 256 x 260 mm (Bambu X2D). Masses and times are rough estimates: walls and infill per material from the settings below, volume at a typical print rate plus 5 s per 0.2 mm layer, the layer time counted once per plate.

#### Warnings

- frame_deck_2: print bbox 247.8 x 191.8 fits the bed but not inside the 5 mm margin; printed alone, centred on its own plate
- frame_deck_1: print bbox 247.8 x 88.8 fits the bed but not inside the 5 mm margin; printed alone, centred on its own plate

#### Parts

| part | material | qty | print bbox mm | volume cm3 | mass g (each) | time h (each, alone) | overhang mm2 | supports |
|---|---|---|---|---|---|---|---|---|
| frame_deck_2 | PLA | 1 | 247.8 x 191.8 x 8.0 | 375.4 | 315.9 | 7.92 | 0 | no |
| frame_cheek_r | PLA | 1 | 215.0 x 220.0 x 30.0 | 248.5 | 205.4 | 5.32 | 1084 | yes, tree supports from the plate (1084 mm2 over 45 deg) |
| launch_rail_mid | PLA | 1 | 92.5 x 68.0 x 170.0 | 199.5 | 178.0 | 5.61 | 2473 | yes, tree supports from the plate (2473 mm2 over 45 deg) |
| launch_end_block | PLA | 1 | 234.1 x 234.5 x 34.0 | 174.6 | 150.7 | 3.99 | 137 | yes, tree supports from the plate (137 mm2 over 45 deg) |
| frame_deck_1 | PLA | 1 | 247.8 x 88.8 x 8.0 | 161.5 | 138.8 | 3.51 | 0 | no |
| frame_motor_leg | PLA | 1 | 49.0 x 69.0 x 187.0 | 160.0 | 117.3 | 4.22 | 205 | yes, tree supports from the plate (205 mm2 over 45 deg) |
| launch_rail_rear | PLA | 1 | 160.3 x 68.0 x 40.1 | 149.2 | 126.6 | 3.43 | 4242 | yes, tree supports from the plate (4242 mm2 over 45 deg) |
| launch_rail_front | PLA | 1 | 131.5 x 128.0 x 48.5 | 146.4 | 137.8 | 3.77 | 7933 | yes, tree supports from the plate (7933 mm2 over 45 deg) |
| frame_ebay | PLA | 1 | 124.0 x 124.0 x 58.0 | 141.3 | 175.3 | 4.77 | 879 | yes, tree supports from the plate (879 mm2 over 45 deg) |
| spincast_bracket | PLA | 1 | 142.4 x 51.5 x 214.6 | 120.9 | 115.8 | 4.37 | 1617 | yes, tree supports from the plate (1617 mm2 over 45 deg) |
| spincast_frame | PLA | 1 | 91.2 x 130.0 x 102.7 | 98.8 | 98.7 | 3.17 | 749 | yes, tree supports from the plate (749 mm2 over 45 deg) |
| launch_stop_spring_l | PLA | 1 | 157.0 x 51.5 x 14.0 | 68.2 | 84.6 | 2.20 | 57 | no |
| launch_stop_spring_r | PLA | 1 | 157.0 x 51.5 x 14.0 | 68.2 | 84.6 | 2.20 | 57 | no |
| frame_ebay_lid | PLA | 1 | 124.0 x 124.0 x 7.0 | 57.6 | 71.4 | 1.83 | 80 | no |
| launch_carriage | PLA | 1 | 205.2 x 240.2 x 43.0 | 48.0 | 59.6 | 1.78 | 6453 | yes, tree supports from the plate (6453 mm2 over 45 deg) |
| launch_spring_bridge | PLA | 1 | 32.5 x 140.4 x 104.0 | 42.8 | 44.8 | 1.84 | 409 | yes, tree supports from the plate (409 mm2 over 45 deg) |
| spincast_cover | PLA | 1 | 75.0 x 74.0 x 69.0 | 32.4 | 40.2 | 1.48 | 92 | no |
| frame_can_stay | PLA | 1 | 55.0 x 55.0 x 71.0 | 31.0 | 28.4 | 1.20 | 906 | yes, tree supports from the plate (906 mm2 over 45 deg) |
| spincast_gear_cap | PLA | 1 | 92.2 x 118.5 x 12.0 | 27.9 | 34.6 | 0.95 | 0 | no |
| launch_stop_frame_l | PLA | 1 | 174.6 x 53.0 x 55.1 | 26.3 | 32.7 | 1.20 | 541 | yes, tree supports from the plate (541 mm2 over 45 deg) |
| launch_stop_frame_r | PLA | 1 | 174.6 x 53.0 x 55.1 | 26.3 | 32.7 | 1.20 | 541 | yes, tree supports from the plate (541 mm2 over 45 deg) |
| launch_carriage_yoke | PLA | 1 | 43.3 x 126.6 x 72.0 | 24.2 | 30.0 | 1.25 | 1697 | yes, tree supports from the plate (1697 mm2 over 45 deg) |
| spincast_spool | PLA | 1 | 54.1 x 53.1 x 30.5 | 21.1 | 24.8 | 0.83 | 1125 | yes, tree supports from the plate (1125 mm2 over 45 deg) |
| spincast_lane_guard | PLA | 1 | 147.1 x 147.1 x 15.0 | 12.1 | 15.0 | 0.48 | 2764 | yes, tree supports from the plate (2764 mm2 over 45 deg) |
| drum_index_block | PLA | 1 | 14.0 x 68.0 x 8.0 | 7.3 | 8.1 | 0.26 | 61 | no |
| spincast_drag | PLA | 1 | 46.0 x 46.0 x 2.7 | 3.2 | 4.0 | 0.12 | 0 | no |
| drum_magnet_cap | PLA | 1 | 20.0 x 20.0 x 6.5 | 1.5 | 1.9 | 0.09 | 40 | no |
| frame_ebay_esp_clamp | PLA | 1 | 43.4 x 8.0 x 4.0 | 1.3 | 1.6 | 0.07 | 0 | no |
| drum_index_lever | PLA | 1 | 12.9 x 47.5 x 6.0 | 0.7 | 0.9 | 0.06 | 94 | no |
| launch_gear_washer | PLA | 1 | 28.0 x 28.0 x 2.3 | 0.7 | 0.8 | 0.04 | 0 | no |
| launch_sw_seated | PLA | 1 | 41.5 x 8.4 x 6.0 | 0.7 | 0.8 | 0.06 | 24 | no |
| launch_sw_home | PLA | 1 | 41.5 x 8.4 x 6.0 | 0.7 | 0.8 | 0.06 | 24 | no |
| launch_gear_clip | PLA | 1 | 27.2 x 29.0 x 1.4 | 0.5 | 0.6 | 0.02 | 0 | no |
| launch_muzzle_roller | PLA | 1 | 14.0 x 14.0 x 5.0 | 0.4 | 0.5 | 0.05 | 64 | no |
| launch_rail_splice_l | PLA | 1 | 22.0 x 5.0 x 3.0 | 0.2 | 0.3 | 0.03 | 0 | no |
| launch_rail_splice_r | PLA | 1 | 22.0 x 5.0 x 3.0 | 0.2 | 0.3 | 0.03 | 0 | no |
| drum_shear_pin | PLA | 6 | 12.1 x 5.8 x 4.9 | 0.2 | 0.3 | 0.04 | 0 | no |
| launch_drive_washer | PLA | 1 | 32.0 x 32.0 x 0.7 | 0.2 | 0.2 | 0.01 | 0 | no |
| launch_seat_clip | PLA | 1 | 5.6 x 5.6 x 2.4 | 0.1 | 0.1 | 0.02 | 0 | no |
| launch_muzzle_washer_l | PLA | 1 | 6.2 x 6.2 x 0.9 | 0.0 | 0.0 | 0.01 | 0 | no |
| launch_muzzle_washer_r | PLA | 1 | 6.2 x 6.2 x 0.9 | 0.0 | 0.0 | 0.01 | 0 | no |
| frame_motor_adapter | PPA-CF | 1 | 194.0 x 194.0 x 16.0 | 282.4 | 302.7 | 13.57 | 5459 | yes, tree supports from the plate (5459 mm2 over 45 deg) |
| launch_big_gear | PPA-CF | 1 | 105.0 x 105.0 x 27.3 | 162.5 | 163.7 | 7.47 | 639 | yes, tree supports from the plate (639 mm2 over 45 deg) |
| drum_coupler | PPA-CF | 1 | 78.0 x 77.9 x 61.5 | 79.6 | 89.3 | 4.40 | 2002 | yes, tree supports from the plate (2002 mm2 over 45 deg) |
| launch_sleeve | PPA-CF | 1 | 64.0 x 64.0 x 81.5 | 64.3 | 70.3 | 3.69 | 523 | yes, tree supports from the plate (523 mm2 over 45 deg) |
| drum_shaft | PPA-CF | 1 | 160.3 x 25.4 x 22.0 | 43.0 | 45.1 | 2.16 | 784 | yes, tree supports from the plate (784 mm2 over 45 deg) |
| launch_drive_gear | PPA-CF | 1 | 70.0 x 69.7 x 28.8 | 23.9 | 29.9 | 1.53 | 2457 | yes, tree supports from the plate (2457 mm2 over 45 deg) |
| spincast_lane | PPA-CF | 1 | 197.3 x 197.3 x 9.5 | 20.7 | 25.9 | 1.22 | 650 | yes, tree supports from the plate (650 mm2 over 45 deg) |
| launch_gear_stub | PPA-CF | 1 | 26.0 x 26.0 x 53.0 | 17.2 | 18.8 | 1.21 | 98 | no |
| spincast_gear | PPA-CF | 1 | 51.0 x 51.0 x 7.7 | 12.2 | 15.2 | 0.73 | 0 | no |
| spincast_rotor | PPA-CF | 1 | 52.0 x 52.0 x 18.0 | 12.2 | 15.2 | 0.80 | 10 | no |
| drum_coupler_hub | PPA-CF | 1 | 26.0 x 26.0 x 32.5 | 11.7 | 14.6 | 0.87 | 39 | no |
| spincast_idler | PPA-CF | 1 | 45.0 x 45.0 x 7.0 | 9.2 | 11.5 | 0.56 | 10 | no |
| spincast_cluster | PPA-CF | 1 | 40.4 x 40.5 x 8.0 | 8.3 | 10.3 | 0.52 | 0 | no |
| spincast_lane_gear | PPA-CF | 1 | 33.0 x 33.0 x 7.7 | 4.4 | 5.5 | 0.30 | 0 | no |
| spincast_bevel_b | PPA-CF | 1 | 34.3 x 34.3 x 9.6 | 2.9 | 3.6 | 0.23 | 128 | yes, tree supports from the plate (128 mm2 over 45 deg) |
| spincast_bevel_a | PPA-CF | 1 | 34.5 x 34.5 x 6.2 | 2.5 | 3.1 | 0.18 | 128 | yes, tree supports from the plate (128 mm2 over 45 deg) |
| launch_yoke_peg_l | PPA-CF | 1 | 20.0 x 8.0 x 7.4 | 1.0 | 1.2 | 0.11 | 0 | no |
| launch_yoke_peg_r | PPA-CF | 1 | 20.0 x 8.0 x 7.4 | 1.0 | 1.2 | 0.11 | 0 | no |
| launch_seat_plunger | PPA-CF | 1 | 29.5 x 15.0 x 19.6 | 0.8 | 1.0 | 0.18 | 0 | no |
| launch_yoke_peg_m | PPA-CF | 1 | 8.0 x 14.0 x 7.4 | 0.7 | 0.8 | 0.09 | 0 | no |
| spincast_pin | PPA-CF | 1 | 8.9 x 7.7 x 4.3 | 0.2 | 0.2 | 0.04 | 5 | no |
| launch_seat_pushrod | PPA-CF | 1 | 16.0 x 4.8 x 3.6 | 0.1 | 0.2 | 0.03 | 0 | no |

- **frame_deck_2**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 12 x M3 rover holes (it is its own drill template)
- **frame_cheek_r**: Rotated: the part's -y axis points up. motor plate (y -10..0, front face = the spec's y 0): window for the puck adapter, 8 rim holes (M3 x 12 from the front into the puck lip), bridge to the motor leg (2 x M3 x 12), can stay and hood inserts; carved round the other subsystems
- **launch_rail_mid**: Rotated: the part's -x axis points up. Rail mid piece: shoe track, cheeks on the sleeve, big gear stub bosses (slot right, D hole left), lever seats, strut pilots (the old aim lug holes)
- **launch_end_block**: Rotated: the part's -y axis points up. End block and strut in one plate on the rail's outer wall: the launch sleeve end bushing with the thrust lip, the pad that fixes the rail at 34 deg (2 x M3 x 20 into the old aim lug pilots), 4 x M3 x 10 into deck inserts
- **frame_deck_1**: As modelled, bottom face on the bed. deck: M3 inserts for every frame foot; 3 x M3 rover holes (it is its own drill template)
- **frame_motor_leg**: As modelled, bottom face on the bed. motor support leg (prints upright): 4 x M3 x 10 into the deck, 2 x M3 x 12 along y into the bridge behind the motor plate
- **launch_rail_rear**: Rotated: the part's -z axis points up. Rail rear piece: shoe track, walls, the reel mount block behind the rear end (4 x M3 x 20 into the spincast frame flange; no tether pulley: the line runs straight from the reel eye on the axis)
- **launch_rail_front**: As modelled, bottom face on the bed. Rail front piece: shoe track end, spring anchor posts with straps, muzzle tie
- **frame_ebay**: As modelled, bottom face on the bed. electronics bay: ESP32-S3 cradle (USB slot), BTS7960 on standoffs with vents, DRV8833, MP1584, HX711 pockets, fuse cradle, wire exits with tie anchors
- **spincast_bracket**: As modelled, bottom face on the bed. Drive bracket on the deck: the cluster's two bushings (plate and rear arm), the lane's front bushing beyond the bevel apex, the SW_INDEX block bosses, 4 x M3 x 10 into deck inserts
- **spincast_frame**: Rotated: the part's +x axis points up. Reel frame: rear plate (stub bushing, spool, cover, gear cap, lane bushing and guard socket, idler) and a U keel under the cover to the flange on the rail-rear block (4 x M3 x 20 from the block front); prints on the keel
- **launch_stop_spring_l**: Rotated: the part's -z axis points up. Carriage stop flexure: 15 loops (29 tapered leaves t 3.5/1.0 x 14), print upside down on the flat w 83.5 face, 100% infill / all perimeters; preload 4.6 mm by 2 x M3x20 draw screws through the frame front wall
- **launch_stop_spring_r**: Rotated: the part's -z axis points up. Carriage stop flexure: 15 loops (29 tapered leaves t 3.5/1.0 x 14), print upside down on the flat w 83.5 face, 100% infill / all perimeters; preload 4.6 mm by 2 x M3x20 draw screws through the frame front wall
- **frame_ebay_lid**: Rotated: the part's -z axis points up. bay lid: grille over the BTS7960, 4 x M3 into the corner bosses
- **launch_carriage**: Rotated: the part's +y axis points up. Carriage: rack, shoes, dart cradle, pusher with tether hole, spring arms and pegs, SW feet
- **launch_spring_bridge**: Rotated: the part's -z axis points up. Spring bridge: the centre spring's anchor fork over the dart path (10 mm over the dart), legs outside the front anchor posts, 2 x M3 x 12 per leg into the post faces; prints upside down
- **spincast_cover**: As modelled, bottom face on the bed. Nose cone with the EYE on the dart axis (rounded mouths): the line leaves straight towards the pusher; 3 rim tabs, M3 x 12 from the front into the frame plate; prints rim down
- **frame_can_stay**: Rotated: the part's -y axis points up. can stay: post on the motor plate (2 x M3 x 12 into plate inserts), cable tie or hose clamp round the can through the cradle slots; reprint with the adapter
- **spincast_gear_cap**: As modelled, bottom face on the bed. Gear cap: encloses the lane gear, idler and rotor gear behind the frame plate and holds the idler axle at its outer end; the idler axle and 2 x M3 x 16 into the frame plate
- **launch_stop_frame_l**: Rotated: the part's -y axis points up. Stop frame (print outboard face down): outboard preload ledge, anchor seat, rear foot (2 x M3x12 into the rail wall), front foot (2 x M3x16 into the rail front plate, hex key through the d6.5 holes in the front wall). Fit before the spring guards and the main springs
- **launch_stop_frame_r**: Rotated: the part's +y axis points up. Stop frame (print outboard face down): outboard preload ledge, anchor seat, rear foot (2 x M3x12 into the rail wall), front foot (2 x M3x16 into the rail front plate, hex key through the d6.5 holes in the front wall). Fit before the spring guards and the main springs
- **launch_carriage_yoke**: As modelled, bottom face on the bed. Bolted yoke: both spring arms (hit the stop, d8.1 holes for the 8 mm steel rod spring pegs, D5 holes at y +-56 empty), cross bar, keys, SW_SEATED block, rigid SW_HOME foot. Prints on the peg boss bottoms and key plates (w 62)
- **spincast_spool**: As modelled, bottom face on the bed. Stationary spool on the line axis: 12 m of 1 mm Dyneema (core d28 tapered, flanges d48 / d46); 3 x M3 x 8 through its tabs into the frame plate; the stub runs in its bore
- **spincast_lane_guard**: Rotated: the part's +x axis points up. Lane guard tube d16: the lane turns inside it from the reel frame (keyed D socket) to just behind the bevel; prints on its flat
- **drum_index_block**: As modelled, bottom face on the bed. SW_INDEX block: 2 x M3 x 20 through the D51 drive bracket bosses, tapped into the block, M3 nut contact
- **spincast_drag**: As modelled, bottom face on the bed. Drag disc: 3 printed flexure fingers drag on the spool boss (no O-ring), spiral slot moves the pin
- **drum_magnet_cap**: Rotated: the part's -z axis points up. Spigot end cap (the D50 magnet cap, no magnet in D51): holds the main shaft endwise against the sleeve end, M3 x 6 onto the flat
- **frame_ebay_esp_clamp**: As modelled, bottom face on the bed. ESP32 hold-down over the module end, 2 x M3 x 8 into the cradle posts
- **drum_index_lever**: As modelled, bottom face on the bed. SW_INDEX lever on the 6-bump coupler cam (D12 fallback encoder)
- **launch_gear_washer**: Rotated: the part's +y axis points up. Spacer washer on the stub: big gear hub to the left cheek
- **launch_sw_seated**: Rotated: the part's +y axis points up. SW_SEATED printed flex lever on the left rail lip, at rest (prints on its side): beam 0.8 thick, contact gap 0.50 (one screw turn), pad pretravel 0.70 + overtravel 0.25, peak strain 0.10 % (limit 0.8 %)
- **launch_sw_home**: Rotated: the part's +y axis points up. SW_HOME printed flex lever on the right rail lip, at rest (prints on its side): beam 0.8 thick, contact gap 0.50 (one screw turn), pad pretravel 0.70 + overtravel 0.25, peak strain 0.10 % (limit 0.8 %)
- **launch_gear_clip**: Rotated: the part's +y axis points up. C clip on the stub groove beyond the left cheek
- **launch_muzzle_roller**: As modelled, bottom face on the bed. Lip roller at the carriage front: the tether bends down over it in tow and retrieval (groove r 6 for the 1 mm line), 693ZZ inside
- **launch_rail_splice_l**: As modelled, bottom face on the bed. Top splice strap over the front rail joint (4 x M3 x 10 self tap)
- **launch_rail_splice_r**: As modelled, bottom face on the bed. Top splice strap over the front rail joint (4 x M3 x 10 self tap)
- **drum_shear_pin**: Rotated: the part's -z axis points up. Torque limiter shear pin d4.8 (about 7 N m), prints lying; print 6, 5 are spares
- **launch_drive_washer**: As modelled, bottom face on the bed. Spacer washer: drive gear hub to the left cheek
- **launch_seat_clip**: Rotated: the part's -z axis points up. Head cap on the plunger pin (rests on the yoke block)
- **launch_muzzle_washer_l**: Rotated: the part's -z axis points up. Lip roller thrust washer (0.9 thick, flange on the cheek side) between the bearing inner race and the cheek: put both in the roller bore, then drop roller and washers into the fork slot
- **launch_muzzle_washer_r**: Rotated: the part's -z axis points up. Lip roller thrust washer (0.9 thick, flange on the cheek side) between the bearing inner race and the cheek: put both in the roller bore, then drop roller and washers into the fork slot
- **frame_motor_adapter**: Rotated: the part's -z axis points up. puck adapter: slotted M6 holes (+-4 mm) for the motor bosses, rear lip with 8 M3 inserts for the rim screws; reprint when the motor is measured
- **launch_big_gear**: Rotated: the part's -z axis points up. Big gear m2.5: sector layer 27 of 40 teeth (rack, v10 release teeth) + full 40T layer (drive), SW_GAP cam bump, on the rail pin
- **drum_coupler**: As modelled, bottom face on the bed. Coupler: 7 N m shear pin limiter (D8), bus gear 50T m1.5 (D25), SW_INDEX cam, REEL journal, hex socket; prints hub end down, tree support under the bus gear ring
- **launch_sleeve**: As modelled, bottom face on the bed. Launch sleeve d20 with its hex ring (slides on the main shaft hex, drives the sleeve both ways; prints ring down), flange, key rib for sprag #1, journals
- **drum_shaft**: Rotated: the part's +y axis points up. Main shaft: hex 22 AF through the D51 sleeve's hex ring, d12 spigot through the launch sleeve, end cap; prints on a hex flat (support under the spigot)
- **launch_drive_gear**: As modelled, bottom face on the bed. Drive gear m2.5 26T, sprag #1 inside on an integral key rib
- **spincast_lane**: Rotated: the part's -x axis points up. Lane shaft d10 along the rail's motor side (rail y -68, w 42): from the reel frame plate bushing to the drive bracket's front bushing beyond the bevel apex; one flat full length (prints on it, diagonal on the bed)
- **launch_gear_stub**: Rotated: the part's +y axis points up. D51 fixed d20 stub for the big gear: head on the right cheek, key rib in sprag #2's inner race, D flat in the left cheek (takes the backstop torque), C clip groove; prints lying on its flat
- **spincast_gear**: As modelled, bottom face on the bed. Rotor gear 32T m1.5 on the stub's rear flat (a drop of CA): rotor 1.25 x wiper both ways
- **spincast_rotor**: Rotated: the part's -z axis points up. Spincast rotor (the ground-station design) about the dart axis: skirt over the spool front, pickup pin guide, D bore on the stub flat (a drop of CA); prints face down
- **drum_coupler_hub**: As modelled, bottom face on the bed. Coupler hub on the wiper shaft (bore parametric: WIPER), M8 nut inside, shear pin hole
- **spincast_idler**: As modelled, bottom face on the bed. Idler 28T m1.5 on a 693ZZ: lane gear to rotor gear (same sense)
- **spincast_cluster**: As modelled, bottom face on the bed. Cluster spur 25T m1.5: meshes the coupler's 50T bus gear between the drive bracket's rear arm and its plate, on the cluster shaft flat (a drop of CA)
- **spincast_lane_gear**: As modelled, bottom face on the bed. Lane gear 20T m1.5 behind the reel frame plate, on the lane flat (CA)
- **spincast_bevel_b**: Rotated: the part's -z axis points up. Bevel 20T m1.5 on the lane's front flat: slid along the lane into mesh (towards the apex), a drop of CA
- **spincast_bevel_a**: Rotated: the part's -y axis points up. Bevel 20T m1.5 on the cluster shaft flat (a drop of CA): turns the drive onto the lane
- **launch_yoke_peg_l**: Rotated: the part's +x axis points up. Spring peg on the yoke arm (printed PPA-CF lying down, or 8 mm steel rod 20 long): pressed into the blind d8.1 hole from below up to its end (a drop of CA if it is loose), the spring hook sits on the 6 mm below the boss (held at w 60 by the spring line); ends deburred
- **launch_yoke_peg_r**: Rotated: the part's +x axis points up. Spring peg on the yoke arm (printed PPA-CF lying down, or 8 mm steel rod 20 long): pressed into the blind d8.1 hole from below up to its end (a drop of CA if it is loose), the spring hook sits on the 6 mm below the boss (held at w 60 by the spring line); ends deburred
- **launch_seat_plunger**: As modelled, bottom face on the bed. SW_SEATED plunger: foot pad + stem with a 45 deg chamfer, clip groove on top
- **launch_yoke_peg_m**: Rotated: the part's +x axis points up. Centre spring peg across the yoke post fork (printed PPA-CF lying down, layers along the pin: 40 N in double shear; 1.4 g moving instead of 7 g of steel), pressed in
- **spincast_pin**: Rotated: the part's +y axis points up. Pickup pin: slides in the rotor skirt; OUT (3 mm proud) when the rotor winds, IN when it unwinds, moved by the drag disc slot; its peg rides the slot
- **launch_seat_pushrod**: Rotated: the part's -z axis points up. SW_SEATED pushrod d3.2 with the stem slot

#### Plates

| plate | material | objects | mass g | time h |
|---|---|---|---|---|
| plate_1_PLA.3mf | PLA | 6: launch_end_block, launch_muzzle_washer_l, launch_muzzle_washer_r, launch_rail_splice_l, launch_rail_splice_r, launch_seat_clip | 151 | 4.0 |
| plate_2_PLA.3mf | PLA | 2: launch_carriage, launch_spring_bridge | 104 | 3.3 |
| plate_3_PLA.3mf | PLA | 1: frame_cheek_r | 205 | 5.3 |
| plate_4_PLA.3mf | PLA | 8: drum_magnet_cap, launch_drive_washer, launch_gear_washer, launch_muzzle_roller, launch_rail_rear, spincast_cover, spincast_frame, spincast_lane_guard | 284 | 7.8 |
| plate_5_PLA.3mf | PLA | 13: drum_index_lever, drum_shear_pin__c1, drum_shear_pin__c2, drum_shear_pin__c3, drum_shear_pin__c4, drum_shear_pin__c5, drum_shear_pin__c6, frame_motor_leg, launch_rail_front, launch_stop_frame_l, launch_stop_frame_r, spincast_drag, spincast_gear_cap | 362 | 10.3 |
| plate_6_PLA.3mf | PLA | 7: frame_ebay, launch_gear_clip, launch_rail_mid, launch_stop_spring_l, launch_stop_spring_r, launch_sw_home, spincast_bracket | 640 | 17.4 |
| plate_7_PLA.3mf | PLA | 7: drum_index_block, frame_can_stay, frame_ebay_esp_clamp, frame_ebay_lid, launch_carriage_yoke, launch_sw_seated, spincast_spool | 165 | 4.6 |
| plate_8_PLA.3mf | PLA | 1: frame_deck_2 | 316 | 7.9 |
| plate_9_PLA.3mf | PLA | 1: frame_deck_1 | 139 | 3.5 |
| plate_10_PPA-CF.3mf | PPA-CF | 3: spincast_bevel_b, spincast_lane, spincast_lane_gear | 35 | 1.6 |
| plate_11_PPA-CF.3mf | PPA-CF | 2: frame_motor_adapter, spincast_idler | 314 | 14.1 |
| plate_12_PPA-CF.3mf | PPA-CF | 17: drum_coupler, drum_coupler_hub, drum_shaft, launch_big_gear, launch_drive_gear, launch_gear_stub, launch_seat_plunger, launch_seat_pushrod, launch_sleeve, launch_yoke_peg_l, launch_yoke_peg_m, launch_yoke_peg_r, spincast_bevel_a, spincast_cluster, spincast_gear, spincast_pin, spincast_rotor | 480 | 21.9 |

#### Totals on the plates

- PLA: 46 objects on 9 plates, 2366 g, about 793.4 m of 1.75 mm filament, 64.2 h
- PPA-CF: 22 objects on 3 plates, 829 g, about 275.8 m of 1.75 mm filament, 37.6 h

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

- `base/out/d51/pack/plates/plate_10_PPA-CF.3mf`
- `base/out/d51/pack/plates/plate_11_PPA-CF.3mf`
- `base/out/d51/pack/plates/plate_12_PPA-CF.3mf`
- `base/out/d51/pack/plates/plate_1_PLA.3mf`
- `base/out/d51/pack/plates/plate_2_PLA.3mf`
- `base/out/d51/pack/plates/plate_3_PLA.3mf`
- `base/out/d51/pack/plates/plate_4_PLA.3mf`
- `base/out/d51/pack/plates/plate_5_PLA.3mf`
- `base/out/d51/pack/plates/plate_6_PLA.3mf`
- `base/out/d51/pack/plates/plate_7_PLA.3mf`
- `base/out/d51/pack/plates/plate_8_PLA.3mf`
- `base/out/d51/pack/plates/plate_9_PLA.3mf`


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


Present: `base/out/d51/guide.pdf` (attached at the end of this guide).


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
- The reel drive goes in a fixed order (the build sheet steps): the cluster and the first bevel on the drive bracket
  first; the lane goes into the reel frame plate on the rail bench with the second bevel loose on it, and is slid
  forward into the drive bracket's front bushing once the rail is on the base; then the second bevel slides INTO mesh.
  A bevel can only enter its mesh moving towards the gear pair's apex.
- The line: tie it to the spool core and lead it out through the cover eye before the cover goes on. On the rail it
  runs straight from the eye through the pusher hole to the tail tie: nothing to thread round.
- Wires: leave a 150 mm loop at the rail for SW_SEATED and SW_HOME. Never route a wire across a moving part (the lane
  and the gears behind the reel turn whenever the wiper turns).
- Contacts: set each gap by turning the screw (MEASURE_LIST G12).

# 6. Dart build

The dart is built from three documents. This section says which to use for what, and in what order.

- **KEDGE v30 run sheet** (`kedge/pack_v30/KEDGE_v30_run_sheet.pdf`, a separate 10-page PDF from the dart project: print it
  alongside this guide): printing, board
  prep, mechanical assembly, function test. Its own section numbers are used below.
- **`firmware/dart/WIRING.md`** (below): the new wiring. It replaces the run sheet's wiring (its sections 7 and 9 and
  its wiring picture).
- **`firmware/dart/BENCH_TEST.md`** (below): the bench checks for the new firmware.

## What changed from the run sheet

- The dart now uses two DRV8833 boards. DRV#3 goes to the base selector drum; its pocket on the keel stays empty.
- DRV#2 channel A drives BOTH drill motors (right drill leads still swapped), channel B drives the foot.
- No pin bridge on DRV#2 (ignore the bridge in run sheet 7.3).
- To reverse a motor, swap its two thin input wires at the driver instead of the motor leads (run sheet 7.6 and
  10 swap motor leads by v29 number): drills = D8 / D9 at DRV#2 AIN1 / AIN2, foot = D6 / D7 at DRV#2 BIN1 / BIN2,
  deploy = D0 / D1 at DRV#1 AIN1 / AIN2, kick = D2 / D3 at DRV#1 BIN1 / BIN2. Exception: if only ONE drill turns
  the wrong way, swap that drill's motor leads.
- **Wire numbers changed.** The tape flags carry the NEW numbers from the new cut list. Wherever the run sheet names
  a wire number (sections 2 (parts table, "in wire 18"), 6.4, 6.5, 7.1, 7.6, 8b, 8d, 8e, 8f and 10), look it up in
  the table "Run sheet wire numbers" below. The two that matter most: run sheet 6.4 "3V3 wires (25 to 27) go only
  to the SLP pad" means NEW wires 23 and 24; run sheet 6.5 "wire 18 has a Schottky diode" means NEW wire 16.
- The old cut list, `wires.json` and `wiring.png` in `kedge/pack_v30/` are the 53-wire v29 files: replaced by
  `firmware/dart/wiring/` (wire_cut_list.csv, wiring.png).
- Use the firmware in `firmware/dart/`, not the copy inside the v30 pack. Ignore the run sheet's `firmware/reel`
  sketch: `firmware/base/` replaces it. The Adafruit INA219 library is no longer needed (BNO08x still is).
- Run sheet section 10, "Put them in kedge_logic.h (kickContactMa, kickStallMa, deployStallMa)": kickContactMa is
  still there, but kickStallMa and deployStallMa are gone (now `stallMa[]`). Enter the measured currents as
  BENCH_TEST.md says.
- Foot direction: the foot auger is right-hand thread, so it screws in when it turns **clockwise seen from the motor
  end, looking toward the auger tip**. The run sheet's "clockwise, seen from the shaft end" in 7.6 means the same
  only if you stand behind the motor; use the motor-end wording.

## Dart build order (follow this; it merges the three documents)

1. Run sheet section 4: print and check the fit coupon.
2. Run sheet section 5: start plate A, flash the firmware from `firmware/dart/` (section 8.2 of this guide).
3. Run sheet section 6 steps 1 to 3: clip headers, set the buck, cut the wires (cut and flag them from the NEW cut
   list below, not the run sheet's section 9). Set MP1584 #1 to 5.04 V and MP1584 #2 to 8.0 V
   from the 3S LiPo on XT60 lead #1 (run sheet 6.2), before either buck is soldered to anything. (This replaces
   WIRING.md step B2.) MP1584 #2 later becomes the base drum supply at 9.0 V.
   Then fit the one capacitor (470 to 1000 uF, 10 V or more) across MP1584 #1's output: long leg OUT+, striped leg
   OUT- (run sheet 7.1; this is the capacitor WIRING.md B2 fits).
4. Run sheet section 6 step 4: find the SLP pad on DRV#1 and DRV#2 (WIRING.md step B6). Meter on ohms (not beep: beep only catches a dead short): SLP to VM must read over 50 ohms (a Pololu pull-up of
   tens of kilohms is fine). Under 50 ohms means the pad is the motor supply: do not put 3V3 on it.
5. Battery unplugged. Solder the bench harness with WIRING.md Path B, steps B3 to B10 (B2 is replaced by step 3
   above), on the bench, outside the hull, motor leads left free at their far ends. B1 (cells and BMS) and every
   wire end that goes to the BMS (P+, P-) wait for step 9. Heat-shrink or tape every free wire end (wire 9 at its
   socket end, wire 13 at its BMS end): they are live during the bench power-up.
6. Battery unplugged. **Click the u.FL antenna onto the VTX** (never power the VTX without it). Bench power-up: the
   8.0 V MP1584 #2 on the LiPo feeds the INA219 VIN+ pad and main ground, exactly as run sheet 7.5. Check the
   readings there (about 4.7 V at the XIAO 5V pad, VTX LED on; on the KEDGE WiFi page key `z` finds 0x40 and 0x4a). USB unplugged whenever the
   bench supply is connected. BENCH_TEST.md section "Power: bench supply or battery" says how the bench supply
   stands in for the battery.
7. Motor directions on the bench (BENCH_TEST.md, the steps that need only a loose motor; run sheet 7.6 with the
   new wire numbers). Mark each motor lead. Disconnect the bench supply.
8. Start plate B. Run sheet 8a: nose ballast.
9. Battery unplugged. Run sheet 8b: battery contacts and BMS, using the new wire numbers.
10. Run sheet 8c, 8d, 8e, 8f in order (pods, tray, close the hull, kick leg and foot). The run sheet closes the hull
    with the kick and drill leads threaded out through their holes, then solders those motors outside: that is
    intended. Antenna still on before every loop-plug-in.
11. BENCH_TEST.md for everything that needs the legs fitted, then run sheet section 10 (function test in damp soil).
    Steps that use the Jetson (`kedge_client.py`, the RC832) wait until sections 7 and 9 are done: from the Jetson
    use `python3 -m grappstar dart status`.

## Dart wiring (new pin map)


*From `firmware/dart/WIRING.md`:*

### KEDGE dart wiring (firmware v4.4, dart v35)

#### v35: read this first

The v35 dart uses the v34 electronics and pin map (the table under "v34" below) with four differences. Its harness is
`kedge/pack_v35/wire_cut_list.csv`, built with the v35 run sheet `kedge/pack_v35/KEDGE_v35_run_sheet.pdf`.

- **Deploy direction: set in the wiring, not in the firmware.** The v35 pods hinge at the front and fold back, so the
  deploy turns the other way from v34. The firmware is the same (`PINS[DEPLOY].sign` stays +1 in `kedge_logic.h`); the
  deploy N20's two leads are swapped at DRV#1 AOUT1 / AOUT2 compared with v34 (cut list wires 38 and 39). On a harness
  already wired as v34: battery unplugged, swap wires 38 and 39 at DRV#1. Check: seen from the dart's LEFT side (nose
  to your right), key `1` turns the deploy stub **anticlockwise**, the pods swing down and the drills rake back. If it
  turns clockwise: battery unplugged, swap 38 and 39 again. Never change the firmware sign as well (that undoes it).
- **Drills: the LEFT drill's leads are the swapped pair.** The v35 pods are the v34 pods turned round and swapped over:
  the left pod has the left-hand auger. Cut list 44 / 45: the left drill's black on AOUT1 and its red on AOUT2, the
  right drill red on AOUT1 and black on AOUT2. Directions: see "Drill direction check" at the end.
- **Sockets in the flank seats** (there is no tail cap on v34 / v35): the 2-pin power loop socket (the ON plug) in the
  LEFT flank seat behind the pivot block, the 3-pin charge socket (B-, BM, B+) in the RIGHT flank seat (bench only).
- **INA219 shunt: check the marking before fitting the board.** The firmware assumes a 0.1 ohm shunt. The large
  resistor on the INA219 board must read **R100** (0.1 ohm). R010 (0.01 ohm) or R050 (0.05 ohm) would make every
  current read 10 or 2 times too low, so the stall and safety thresholds would never trip: do not fit such a board
  (use one marked R100, or ask for a firmware change first).


#### v34: read this first

The v34 dart (self-righting layout) has **no foot and no kick leg**. Its harness is dart-cad4's routed list
`kedge/pack_v34/wire_cut_list.csv` (45 wires, with the v34 run sheet `kedge/pack_v34/KEDGE_v34_run_sheet.pdf`). The
files in `firmware/dart/wiring/` and the steps further down are the v31 / v32 harness (50 wires + 51), kept for those
builds; where they talk about the foot or the kick, read the v34 notes here instead.

What is different on v34:
- **No foot pair.** Nothing on DRV#2 channel B (BIN1, BIN2, BOUT1, BOUT2 stay empty) and nothing on XIAO D6 / D7. The
  v32 wires 39, 40 (D6 / D7 to DRV#2 BIN1 / BIN2) and 49, 50 (DRV#2 BOUT1 / BOUT2 to the foot) are not fitted. The foot
  N20 is a spare. The firmware never drives D6 / D7 (it holds them low) and refuses keys `4` / `$` (`no foot on v34`).
- **Righting leg on DRV#1 B**, the old kick channel, driven by the old kick N20 (motor pointing down, two couplers):
  XIAO D2 / D3 to DRV#1 BIN1 / BIN2 (v34 wires 34, 35), DRV#1 BOUT1 / BOUT2 to the leg N20 + red / - black (wires 40,
  41, 175 mm).
- Deploy (pods) on DRV#1 A and both drills on DRV#2 A as before (wires 32, 33, 36 to 39, 42 to 45; the right drill's
  leads swapped).
- No series link wire: the cells sit in line and touch through the BM strip (wire 2 is the BM tab).

Pin map (firmware v4.3, dart v34):

| XIAO pin | Goes to | Motor |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 | deploy N20 (pods) |
| D2 / D3 | DRV#1 BIN1 / BIN2 | righting leg N20 (the old kick motor) |
| D8 / D9 | DRV#2 AIN1 / AIN2 | both drill motors |
| D6 / D7 | nothing | (no foot on v34; DRV#2 B empty) |
| D4 / D5 | INA219 + BNO085 SDA / SCL | I2C |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN | logic power |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

v34 meter checks (battery unplugged, meter on beep), in addition to the general ones in step A7 / B10 below:
- DRV#1 BOUT1 beeps to the leg N20 red, BOUT2 to its black. AOUT1 / AOUT2 to the deploy N20 red / black.
- DRV#2 BOUT1 and BOUT2 beep to nothing (no foot). XIAO D6 and D7 beep to nothing.
- Meter on ohms: DRV#1 BOUT1 to BOUT2 reads the leg winding (a few ohms or more), never 0.0.

v34 directions (BENCH_TEST.md has the full table): key `1` swings the drills **down**; key `2` **lifts the leg off the
tail and over the nose** (if it presses into the tail instead: battery unplugged, swap the leg motor's two leads at
DRV#1 BOUT1 / BOUT2); key `3` screws the augers in (drill check at the end of this sheet).

#### v31 / v32 harness (history; v34 differs as listed above)

This replaces Appendix A of `kedge/CLAUDE.md` (the v29 list of 53 wires) and the old 53-wire files in `kedge/pack_v30/`.
The new list has 50 wires, plus wire 51 for the optional video switch: `firmware/dart/wiring/wire_cut_list.csv`. Diagram: `firmware/dart/wiring/wiring.svg` /
`wiring.png`. Changes only: `firmware/dart/wiring/changes_from_v29.csv`.
Regenerate everything with `python3 firmware/dart/tools/wires_v4.py`. v4.1 (7 Nov 2026): the lengths and routes now come
from dart-cad's routed list (`kedge/pack_v32/wire_cut_list.csv` for the v32 build, else `pack_v31`; the `route` column
names the wire passages). What the v31 / v32 hull changes for the harness:
- The **BNO085 sits in the sled** (under the MP1584 shelf, turned 90 deg), so its four wires from the INA219 (26, 28, 30,
  32) are 180 mm and run through the keel channel under the cells. Twist SDA and SCL loosely with the GND wire.
- (v31 / v32 only) The **power loop socket (ON plug) is on top of the tail cap**, the charge socket alone at the
  bottom. v34 and v35 have no tail cap: both sockets sit in the flank seats (see "v35: read this first").
- The XIAO is turned 90 deg with its USB-C at a hull window on the right flank: you can flash it with the hull closed
  (battery unplugged first, as always).

What changed:
- DRV8833 #3 leaves the dart and goes to the base station (selector drum). **The dart geometry does not change.** v30 is
  still the default build; the DRV#3 pocket on the keel in the sled simply stays empty.
- DRV#2 channel A now drives **both** drill motors (wired in parallel on AOUT1 / AOUT2). The pair stalls at about
  0.7 A, inside one channel's 1.2 A. The right drill's leads stay swapped so the augers counter-rotate.
- DRV#2 channel B now drives the **foot** motor (it was on DRV#3).
- The pin bridge on DRV#2 (AIN1 to BIN1, AIN2 to BIN2) is **gone**. Channels A and B now have their own inputs.

Pin map (firmware v4 to v4.2, v31 / v32 dart; v34: see the table at the top):

| XIAO pin | Goes to | Motor |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 | deploy N20 |
| D2 / D3 | DRV#1 BIN1 / BIN2 | kick N20 (v34: the righting leg) |
| D8 / D9 | DRV#2 AIN1 / AIN2 | both drill motors |
| D6 / D7 | DRV#2 BIN1 / BIN2 | foot N20 (these two pins twitch at reset: harmless on the slow worm; v34: not wired) |
| D4 / D5 | INA219 + BNO085 SDA / SCL | I2C |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN | logic power |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

Why these pins (checked against the XIAO ESP32S3 and ESP32-S3 datasheets, 7 Nov 2026):
- D0 to D3, D8, D9 (GPIO1 to 4, 7, 8) float at reset and the DRV8833 inputs have their own pull-downs, so those motors
  stay off while the XIAO boots or is being flashed. D2 is GPIO3, a strapping pin that only matters when a special
  eFuse is burned (it is not on the XIAO); the driver's pull-down holds it low, which is harmless.
- D6 / D7 are GPIO43 / 44, the chip's UART0. For about 25 ms after every reset the chip prints its boot text on D6, so
  the foot could twitch a fraction of a turn (v34: nothing is wired there, so nothing twitches). That is also why the
  firmware refuses to compile with "USB CDC On Boot" disabled (Serial would then use D6/D7).
- D4 / D5 are the XIAO's default I2C pins. Both boards have their own 10 k pull-ups to 3V3.
- D10 (GPIO9) is not a strapping pin and is quiet at boot.

#### Pad names on the boards

Different DRV8833 boards print different names for the same pad. Use this table when a step says VM, SLP or AIN1:

| This sheet says | Pololu DRV8833 board | Purple generic DRV8833 board | What it is |
|---|---|---|---|
| VM | VIN | VCC (or VM) | motor supply from the battery (6.0 to 8.4 V) |
| GND | GND | GND | ground |
| SLP | SLP | EEP (or nSLEEP) | wake input: gets 3V3 from the XIAO (step B6 checks it first) |
| AIN1 / AIN2 / BIN1 / BIN2 | AIN1 / AIN2 / BIN1 / BIN2 | IN1 / IN2 / IN3 / IN4 (or ANI1 / ANI2 / BNI1 / BNI2) | inputs from the XIAO |
| AOUT1 / AOUT2 / BOUT1 / BOUT2 | AOUT1 / AOUT2 / BOUT1 / BOUT2 | OUT1 / OUT2 / OUT3 / OUT4 (or AO1 / AO2 / BO1 / BO2) | to the motors |
| (not used) | FLT | ULT (or nFAULT) | fault output: leave it unconnected |

INA219: VIN+ and VIN- are the two pads (or the screw terminal) for the current path; VCC, GND, SDA, SCL are the
logic side. BNO085 (Adafruit): VIN, GND, SDA, SCL; leave every other pad (INT, RST, PS0, PS1, DI) unconnected.

#### Rules for every step

1. **Battery unplugged.** Pull the power loop plug (the ON switch in the tail) before you touch any wire, and leave it
   out until the step says so. The first XIAO died from wiring with the battery live.
2. USB unplugged while you solder. Never have USB and the power loop plug in at the same time unless a step says so.
3. Heat shrink on before you solder, not after. Keep the iron off the PLA.
4. After each solder joint, tug the wire gently. It must not move.

#### Path A: you already wired the v29 harness (convert it)

Do these steps in order. Wire numbers in brackets are the v29 numbers, then the new numbers.

**Step A1. Battery unplugged.** Pull the power loop plug. Unplug USB. Take the cells out if the hull is open.

**Step A2. Battery unplugged. Remove DRV#3.** Unsolder and remove these three wires completely:
- [13] DRV#2 VM to DRV#3 VM (red, 22 AWG)
- [17] DRV#2 GND to DRV#3 GND (black, 22 AWG)
- [27] DRV#2 SLP to DRV#3 SLP (red/white, 28 AWG)
Wires [13] and [17] share the DRV#2 VM and GND pads with wires [12] and [16] (new 12 and 15): leave those in place and
tug them after.
Also unsolder the foot motor wires [52] [53] from DRV#3, and remove the XIAO D6 / D7 wires [42] [43] completely
(desolder them at the XIAO end too and throw them away). Lift DRV#3 out of the sled and put it in a labelled bag for
the base station. The pocket stays empty.

**Step A3. Battery unplugged. Cut the bridge on DRV#2.** In v29 the D8 wire went to AIN1 *and* BIN1 (bridged), and the
D9 wire to AIN2 *and* BIN2. Desolder the jumper wire or solder blob that joins AIN1 to BIN1 and AIN2 to BIN2
(desoldering braid). The 45 mm D8 and D9 wires stay. After this:
- D8 goes to **AIN1 only** ([40], new wire 37)
- D9 goes to **AIN2 only** ([41], new wire 38)
Check with the meter on beep: AIN1 to BIN1 must NOT beep. AIN2 to BIN2 must NOT beep.

**Step A4. Battery unplugged. Move the right drill to channel A.** Unsolder the right drill wires from BOUT1 / BOUT2 and
solder them to the channel A pads, keeping the swap:
- right drill **black** to **AOUT1** (the same pad as the left drill red) ([50], new wire 47)
- right drill **red** to **AOUT2** (the same pad as the left drill black) ([51], new wire 48)
Two wires in one pad hole, one pad at a time: desolder the left drill red from AOUT1 (braid or pump). Strip 3 mm of
it and of the right drill black, twist the two bare ends together, tin them, push them through the hole, solder. Trim
the ends flush on the far side. Check with a magnifier that no strand touches the next pad. Tug both. Then the same on
AOUT2 with the left drill black and the right drill red.

**Step A5. Battery unplugged. Foot inputs to DRV#2 B.** Cut two new 45 mm 28 AWG wires (purple and grey):
- XIAO D6 to DRV#2 **BIN1** (purple, new wire 39)
- XIAO D7 to DRV#2 **BIN2** (grey, new wire 40)

**Step A6. Battery unplugged. Foot motor to DRV#2 B.** The foot wires are now longer, because DRV#2 sits in the board
bay behind the cells, not in the sled. Cut two new 300 mm silicone 26 AWG wires (red and black). Run them forward
along the top of the hull through the disc notches (with the camera wires), out the skin hole, a 60 mm loop round the
kick hub, then down the pole channel:
- DRV#2 **BOUT1** to foot N20 **+ (red)** ([52], new wire 49)
- DRV#2 **BOUT2** to foot N20 **- (black)** ([53], new wire 50)
If the old 255 mm foot wires are already through the pole channel, you may instead solder an 80 mm extension at the
DRV#2 end: joint inside the hull, heat shrunk, never in the hub loop.

**Step A6b. Battery unplugged. Only if you move to the v31 hull: BNO085 to the sled.** Unsolder the four short wires
from the INA219 to the BNO085 (v29 numbers [29] [31] [33] [35]). Cut four new 180 mm 28 AWG wires (red/white, black,
blue, green: new wires 26, 28, 30, 32), run them through the keel channel, and solder INA219 VCC to BNO085 VIN, GND to
GND, SDA to SDA, SCL to SCL. Twist SDA and SCL loosely with the GND wire. Then BENCH_TEST step 7 again (the board is
turned 90 deg, so its axes changed).

**Step A7. Battery unplugged. Meter checks** (meter on beep, nothing powered):
- DRV#2 AOUT1 beeps to the left drill red AND the right drill black.
- DRV#2 AOUT2 beeps to the left drill black AND the right drill red.
- DRV#2 BOUT1 beeps to the foot red, BOUT2 to the foot black.
- No beep between any AOUT pad and any BOUT pad.
- No beep between XIAO D6, D7, D8, D9 (each pair).
- DRV#2 GND beeps to DRV#1 GND, and DRV#2 VM beeps to DRV#1 VM (the pads reheated in step A2).
- Meter on ohms (not beep): AOUT1 to AOUT2 and BOUT1 to BOUT2 read a few ohms or more (that is the motor winding),
  never 0.0.
- VM to GND: a short chirp is a capacitor charging and is fine; a steady beep is a short: find it before power.
Then go to "Power-on check" below.

#### Path B: fresh build (the whole harness)

Use `firmware/dart/wiring/wire_cut_list.csv` for colours, gauges and cut lengths. Cut every wire 10 mm longer than listed if you are
unsure; trim at the end. Work in this order. Every step starts with the battery unplugged.

**Step B1. Battery unplugged. Cells and BMS** (wires 1 to 8). Solder the plate tabs before the plates go in their
recesses. The series link (wire 2) carries the full current: 22 AWG. Charge socket pins: 1 = B-, 2 = BM, 3 = B+.
Wire 8: BMS P+ to power loop socket pin 1 (red, 22 AWG).

**Step B2. Battery unplugged. Set the buck before it is wired in** (as in the run sheet step 6.2). With the LiPo
unplugged, clip or solder the MP1584 IN+ / IN- to the fused side of XT60 lead #1 (red to IN+, black to IN-), nothing on
the output, free ends insulated. Meter on beep: IN+ to IN- must not beep steadily (a short). Then plug the LiPo in, put the meter on DC volts across OUT+ and OUT-, turn the small
brass screw until it reads **5.04 V**, and unplug the LiPo. Then fit the capacitor across OUT (long leg OUT+, striped
leg OUT-; rated 10 V or more).

**Step B3. Battery unplugged. Motor rail** (wires 9 to 15). Power loop socket pin 2 to INA219 VIN+, the buck IN+ taps
the same VIN+ pad, INA219 VIN- to DRV#1 VM, then DRV#1 VM to DRV#2 VM. Grounds: BMS P- to buck IN-, buck IN- to DRV#1 GND,
DRV#1 GND to DRV#2 GND. **The chain ends at DRV#2.** There is no DRV#3.

**Step B4. Battery unplugged. 5 V** (wires 16 to 21). Click the u.FL antenna onto the VTX now: never power a VTX
without its antenna. Buck OUT+ to XIAO 5V **through the Schottky diode, stripe
towards the XIAO**. Buck OUT- to XIAO GND. Buck OUT to the VTX, VTX pads on to the camera.

**Step B5. Battery unplugged. Camera video** (wire 22): camera yellow to VTX video in, twisted with the camera ground.

**Step B6. Battery unplugged. Find the SLP pad** (before wires 23, 24). On each DRV8833 board find the pad named SLP,
nSLEEP or EEP. Meter on **ohms** (beep mode only catches a dead short): that pad to VM. **Under 50 ohms means it is
tied to the motor supply on this board: do not connect 3V3 to it.** (Pololu boards pull SLP up through a resistor of
tens of kilohms, which is fine; on a generic board with a solder bridge from SLP to VCC, open the bridge first.)
Then: XIAO 3V3 to DRV#1 SLP (wire 23), DRV#1 SLP to DRV#2 SLP (wire 24).

**Step B7. Battery unplugged. Sensors** (wires 25 to 32). 3V3 and GND from the XIAO to the INA219, then on to the
BNO085. SDA (blue): D4 to INA219 SDA to BNO085 SDA. SCL (green): D5 to INA219 SCL to BNO085 SCL.

**Step B8. Battery unplugged. Driver inputs** (wires 33 to 40): D0, D1 to DRV#1 AIN1, AIN2 (deploy). D2, D3 to DRV#1
BIN1, BIN2 (kick; v34: the leg). D8, D9 to DRV#2 AIN1, AIN2 (drills). D6, D7 to DRV#2 BIN1, BIN2 (foot; **v34: leave
out**). **No bridges between pads.**

**Step B9. Battery unplugged. Motors, leave them hanging outside the hull for now** (wires 41 to 50):
- DRV#1 AOUT1 / AOUT2 to deploy red / black.
- DRV#1 BOUT1 / BOUT2 to kick red / black (v34: the leg N20).
- DRV#2 AOUT1 to left drill red **and** right drill black; DRV#2 AOUT2 to left drill black **and** right drill red
  (two wires per pad, twisted and tinned together exactly as in step A4).
- DRV#2 BOUT1 / BOUT2 to foot red / black (330 mm silicone). **v34: leave out (no foot).**

**Step B10. Battery unplugged. Meter checks:** the list in step A7, plus 5V to GND and 3V3 to GND: no steady beep.
The motors are not connected yet on this path, so AOUT1 to AOUT2 and BOUT1 to BOUT2 read open (`OL`): that is correct.

**Optional, if you have them (recommended). Battery unplugged, USB unplugged before you solder them:**
- 470 to 1000 uF, 10 V or more, across the MP1584 output (long leg to OUT+, short leg to OUT-), as in the build guide.
  It keeps the XIAO running through a short power break at impact (the JST plug is the only power path), so the
  flight state survives. Glue or tape the power loop plug so it cannot shake loose.
- 100 uF, 16 V, across DRV#1 VM and GND (long leg to VM): bulk capacitor for the motor rail (TI asks for 10 uF or more).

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
**Step V3. Battery unplugged.** Cut wire 51 (white, 28 AWG, 120 mm). Solder the 100 ohm resistor to the gate, wire 51
to the other end of that resistor, and wire 51's far end to **XIAO D10**. Heat shrink over everything, nothing bare.
Where it goes (dart-cad): tape the heat-shrunk MOSFET in the pocket beside the VTX over the cells (about 5 x 6 mm of
room each side). Nothing else is modelled for it.

**Step V4. Battery unplugged. Meter on beep:** VTX GND must **not** beep to XIAO GND (the switch is the only path);
MOSFET S must beep to XIAO GND. If VTX GND beeps to XIAO GND, something else (a screw, a shield, the camera ground) joins
them: find it, or the switch does nothing (no harm, just always on).
**Step V5.** Antenna on the VTX, then power on: the page shows `video on` and the RC832 shows a picture. Press
`video off`: the picture goes. Press `video on`: it comes back within about 2 s.

#### Power-on check (both paths)

1. **Battery unplugged.** Motors still outside the hull, legs free to turn, nothing touching the augers.
2. USB only, power loop plug out: flash the firmware (README.md). Serial Monitor at 115200. Type `z`: expect `0x40` and `0x4a` (or `0x4b`).
3. Antenna on the VTX. Unplug USB. Insert the power loop plug. Nothing should move, nothing should get warm. Join WiFi `KEDGE`.
4. Open `http://192.168.4.1`. Status line must show `IDLE`, `INA219 ok`, `BNO085 ok`, rail about 7 to 8.4 V, and
   `battery ok` (charge the cells if it says `low` or `critical`).
5. Go through BENCH_TEST.md: steps 0 to 6 (directions, free currents) on the loose motors now, the rest after
   assembly (the table at the top of BENCH_TEST.md says which).

**Drill direction check** (BENCH_TEST.md step 4): hold "drills in" (key `3`) and look at each **sleeve auger** (the
outside, not the motor) from its pivot end, looking toward the tip.
- **v35:** the LEFT sleeve (left-hand flights) must turn **anticlockwise**, the RIGHT sleeve (right-hand flights)
  **clockwise**: then both screw into the ground. The wiring is as listed: the LEFT drill's leads swapped (cut list
  44 / 45), D8 / D9 on AIN1 / AIN2.
- v34 (the mirror): left clockwise, right anticlockwise, the right drill's leads swapped.
Each drill motor drives its sleeve directly through the tip hub, so the sleeve turns the same way as its motor
(`DRILL_SIGN = +1` in `kedge_logic.h`, the default).
- Both wrong: battery unplugged, swap the two thin input wires at DRV#2 AIN1 and AIN2 (D8 and D9). This reverses both
  drills. Check again.
- Then if only one sleeve is wrong: battery unplugged, swap that drill's own two wires on AOUT1 / AOUT2 (on v35 the
  left drill's pair is the swapped one).
- Swapping a motor's two input wires at its driver is the easy way to reverse any motor.

#### Totals (cut from the reel, v32 routes; v34: see kedge/pack_v34/wire_cut_list.csv)

| Wire | mm |
|---|---|
| 22 AWG red | 595 |
| 22 AWG black | 405 |
| 24 AWG orange / black | 195 / 195 |
| 26 AWG silicone red / black (foot pair) | 300 / 300 |
| 26 AWG red / black (other motors) | 865 / 960 |
| 26 AWG white / orange | 145 / 95 |
| 28 AWG red/white, black, blue, green, purple, grey, yellow, orange | 365, 360, 240, 240, 210, 210, 120, 120 |
| 28 AWG white (optional video switch, wire 51) | 115 |



![Dart wiring v4 (numbers match the new cut list). To zoom in, open firmware/dart/wiring/wiring.svg on a screen.](../../firmware/dart/wiring/wiring.png)


### Run sheet wire numbers

When the run sheet names a wire number, use the new number from this table.

| Run sheet wire | New wire | Run sheet says |
|---|---|---|
| 1 | 1 | Rear plate, cell 1 (-) to BMS B- |
| 2 | 2 | Front spring, cell 1 (+) to Front spring, cell 2 (-) |
| 3 | 3 | Front spring pair (cell 1 + / cell 2 -) to BMS BM |
| 4 | 4 | Rear plate, cell 2 (+) to BMS B+ |
| 5 | 5 | BMS B- to Charge socket pin 1 (tail window) |
| 6 | 6 | BMS BM to Charge socket pin 2 |
| 7 | 7 | BMS B+ to Charge socket pin 3 |
| 8 | 8 | BMS P+ to Power loop socket pin 1 (tail window) |
| 9 | 9 | Power loop socket pin 2 to INA219 VIN+ |
| 10 | 10 | INA219 VIN+ (same pad) to MP1584 IN+ |
| 11 | 11 | INA219 VIN- to DRV#1 VM |
| 12 | 12 | DRV#1 VM to DRV#2 VM |
| 13 | REMOVED (no DRV#3) | DRV#2 VM to DRV#3 VM |
| 14 | 13 | BMS P- to MP1584 IN- |
| 15 | 14 | MP1584 IN- (same pad) to DRV#1 GND |
| 16 | 15 | DRV#1 GND to DRV#2 GND |
| 17 | REMOVED (no DRV#3) | DRV#2 GND to DRV#3 GND |
| 18 | 16 | MP1584 OUT+ (5.04 V) to XIAO 5V via a Schottky diode (stripe toward the XIAO) |
| 19 | 17 | MP1584 OUT- to XIAO GND |
| 20 | 18 | MP1584 OUT+ to VTX 5V in |
| 21 | 19 | MP1584 OUT- to VTX GND |
| 22 | 20 | VTX 5V in (same pad) to Camera + (red) |
| 23 | 21 | VTX GND (same pad) to Camera - (black) |
| 24 | 22 | Camera video (yellow) to VTX video in |
| 25 | 23 | XIAO 3V3 to DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN) |
| 26 | 24 | DRV#1 SLP to DRV#2 SLP |
| 27 | REMOVED (no DRV#3) | DRV#2 SLP to DRV#3 SLP |
| 28 | 25 | XIAO 3V3 to INA219 VCC |
| 29 | 26 | INA219 VCC to BNO085 VIN |
| 30 | 27 | XIAO GND to INA219 GND |
| 31 | 28 | INA219 GND to BNO085 GND |
| 32 | 29 | XIAO D4 to INA219 SDA |
| 33 | 30 | INA219 SDA to BNO085 SDA |
| 34 | 31 | XIAO D5 to INA219 SCL |
| 35 | 32 | INA219 SCL to BNO085 SCL |
| 36 | 33 | XIAO D0 to DRV#1 AIN1 |
| 37 | 34 | XIAO D1 to DRV#1 AIN2 |
| 38 | 35 | XIAO D2 to DRV#1 BIN1 |
| 39 | 36 | XIAO D3 to DRV#1 BIN2 |
| 40 | 37 | XIAO D8 to DRV#2 AIN1 + BIN1 (bridge the two pads) |
| 41 | 38 | XIAO D9 to DRV#2 AIN2 + BIN2 (bridge the two pads) |
| 42 | 39 | XIAO D6 to DRV#3 AIN1 |
| 43 | 40 | XIAO D7 to DRV#3 AIN2 |
| 44 | 41 | DRV#1 AOUT1 to Deploy N20 + (red) |
| 45 | 42 | DRV#1 AOUT2 to Deploy N20 - (black) |
| 46 | 43 | DRV#1 BOUT1 to Kick N20 + (red) |
| 47 | 44 | DRV#1 BOUT2 to Kick N20 - (black) |
| 48 | 45 | DRV#2 AOUT1 to Drill motor LEFT + (red) |
| 49 | 46 | DRV#2 AOUT2 to Drill motor LEFT - (black) |
| 50 | 47 | DRV#2 BOUT1 to Drill motor RIGHT - (black)  SWAPPED |
| 51 | 48 | DRV#2 BOUT2 to Drill motor RIGHT + (red)  SWAPPED |
| 52 | 49 | DRV#3 AOUT1 to Foot N20 + (red) |
| 53 | 50 | DRV#3 AOUT2 to Foot N20 - (black) |


### New dart wire cut list (replaces run sheet section 9)


*From `firmware/dart/wiring/wire_cut_list.csv`:*

| # | from | to | colour | gauge | cut length mm | note | v29 # | route (pack_v32 passages) |
|---|---|---|---|---|---|---|---|---|
| 1 | Rear plate, cell 1 (-) | BMS B- | black | 22 AWG | 45 | solder to the plate tab before it goes in its recess | 1 | d4 > bms_r |
| 2 | Front spring, cell 1 (+) | Front spring, cell 2 (-) | red | 22 AWG | 45 | the series link: carries the full battery current; glue both springs in the front recess | 2 |  |
| 3 | Front spring pair (cell 1 + / cell 2 -) | BMS BM | white | 26 AWG | 55 | midpoint sense | 3 | d3 > keel_d2 > bms_f |
| 4 | Rear plate, cell 2 (+) | BMS B+ | red | 22 AWG | 45 |  | 4 | d4 > bms_r |
| 5 | BMS B- | Charge socket pin 1 (tail cap, bottom seat) | black | 26 AWG | 90 | JST-XH 3-pin, balance charge | 5 | bms_r > keel_d3 > keel_d4 > tail_bot |
| 6 | BMS BM | Charge socket pin 2 (tail cap, bottom seat) | white | 26 AWG | 90 |  | 6 | bms_r > keel_d3 > keel_d4 > tail_bot |
| 7 | BMS B+ | Charge socket pin 3 (tail cap, bottom seat) | red | 26 AWG | 90 |  | 7 | bms_r > keel_d3 > keel_d4 > tail_bot |
| 8 | BMS P+ | Power loop socket pin 1 (tail cap, top seat) | red | 22 AWG | 105 | JST-XH 2-pin; the shorting plug is the ON switch | 8 | bms_r > keel_d3 > keel_d4 > tail_top |
| 9 | Power loop socket pin 2 | INA219 VIN+ | red | 22 AWG | 80 | main + after the loop | 9 | tail_top > win_d4 > ina |
| 10 | INA219 VIN+ (same pad) | MP1584 IN+ | red | 22 AWG | 200 | buck taps before the shunt, so INA219 reads motor current only | 10 | ina > chase > keel_d3 > keel_d2 > sled > mp |
| 11 | INA219 VIN- | DRV#1 VM | red | 22 AWG | 50 | motor rail 6.0-8.4 V | 11 | ina > drv1 |
| 12 | DRV#1 VM | DRV#2 VM | red | 22 AWG | 70 | daisy chain ends here (no DRV#3) | 12 | drv1 > drv2 |
| 13 | BMS P- | MP1584 IN- | black | 22 AWG | 90 | main ground | 14 | bms_f > keel_d2 > sled > mp |
| 14 | MP1584 IN- (same pad) | DRV#1 GND | black | 22 AWG | 200 |  | 15 | mp > sled > keel_d2 > keel_d3 > chase > drv1 |
| 15 | DRV#1 GND | DRV#2 GND | black | 22 AWG | 70 |  | 16 | drv1 > drv2 |
| 16 | MP1584 OUT+ (5.04 V) | XIAO 5V via a Schottky diode (stripe toward the XIAO) | orange | 24 AWG | 195 | set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink | 18 | mp > sled > keel_d2 > keel_d3 > chase > xiao_5v |
| 17 | MP1584 OUT- | XIAO GND | black | 24 AWG | 195 |  | 19 | mp > sled > keel_d2 > keel_d3 > chase > xiao_5v |
| 18 | MP1584 OUT+ | VTX 5V in | orange | 26 AWG | 95 |  | 20 | mp > top_d2 > vtx |
| 19 | MP1584 OUT- | VTX GND | black | 26 AWG | 95 |  | 21 | mp > top_d2 > vtx |
| 20 | VTX 5V in (same pad) | Camera + (red) | orange | 28 AWG | 120 | runs forward along the top through the disc notches | 22 | vtx > top_d2 > top_d1 > cam |
| 21 | VTX GND (same pad) | Camera - (black) | black | 28 AWG | 120 |  | 23 | vtx > top_d2 > top_d1 > cam |
| 22 | Camera video (yellow) | VTX video in | yellow | 28 AWG | 120 | twist with the camera ground | 24 | vtx > top_d2 > top_d1 > cam |
| 23 | XIAO 3V3 | DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN) | red/white | 28 AWG | 55 | wakes the driver; meter check first (WIRING.md step B6) | 25 | xiao_pins > drv1 |
| 24 | DRV#1 SLP | DRV#2 SLP | red/white | 28 AWG | 70 |  | 26 | drv1 > drv2 |
| 25 | XIAO 3V3 | INA219 VCC | red/white | 28 AWG | 60 |  | 28 | xiao_pins > ina |
| 26 | INA219 VCC | BNO085 VIN | red/white | 28 AWG | 180 |  | 29 | ina > chase > keel_d3 > keel_d2 > sled > bno |
| 27 | XIAO GND | INA219 GND | black | 28 AWG | 60 |  | 30 | xiao_pins > ina |
| 28 | INA219 GND | BNO085 GND | black | 28 AWG | 180 |  | 31 | ina > chase > keel_d3 > keel_d2 > sled > bno |
| 29 | XIAO D4 | INA219 SDA | blue | 28 AWG | 60 | I2C SDA | 32 | xiao_pins > ina |
| 30 | INA219 SDA | BNO085 SDA | blue | 28 AWG | 180 |  | 33 | ina > chase > keel_d3 > keel_d2 > sled > bno |
| 31 | XIAO D5 | INA219 SCL | green | 28 AWG | 60 | I2C SCL | 34 | xiao_pins > ina |
| 32 | INA219 SCL | BNO085 SCL | green | 28 AWG | 180 |  | 35 | ina > chase > keel_d3 > keel_d2 > sled > bno |
| 33 | XIAO D0 | DRV#1 AIN1 | purple | 28 AWG | 55 | deploy | 36 | xiao_pins > drv1 |
| 34 | XIAO D1 | DRV#1 AIN2 | grey | 28 AWG | 55 | deploy | 37 | xiao_pins > drv1 |
| 35 | XIAO D2 | DRV#1 BIN1 | purple | 28 AWG | 55 | kick | 38 | xiao_pins > drv1 |
| 36 | XIAO D3 | DRV#1 BIN2 | grey | 28 AWG | 55 | kick | 39 | xiao_pins > drv1 |
| 37 | XIAO D8 | DRV#2 AIN1 (only AIN1: NO bridge to BIN1) | purple | 28 AWG | 50 | drills | 40 | xiao_pins > drv2 |
| 38 | XIAO D9 | DRV#2 AIN2 (only AIN2: NO bridge to BIN2) | grey | 28 AWG | 50 | drills | 41 | xiao_pins > drv2 |
| 39 | XIAO D6 | DRV#2 BIN1 | purple | 28 AWG | 50 | foot (slow worm, harmless if it twitches at reset) | 42 | xiao_pins > drv2 |
| 40 | XIAO D7 | DRV#2 BIN2 | grey | 28 AWG | 50 | foot | 43 | xiao_pins > drv2 |
| 41 | DRV#1 AOUT1 | Deploy N20 + (red) | red | 26 AWG | 220 | motor sits in the sled cradle | 44 | drv1 > chase > keel_d3 > keel_d2 > sled > bno > win_d1 > dep |
| 42 | DRV#1 AOUT2 | Deploy N20 - (black) | black | 26 AWG | 220 |  | 45 | drv1 > chase > keel_d3 > keel_d2 > sled > bno > win_d1 > dep |
| 43 | DRV#1 BOUT1 | Kick N20 + (red) | red | 26 AWG | 215 | out through the hole in the saddle floor | 46 | drv1 > chase > keel_d3 > keel_d2 > sled > kick_hole |
| 44 | DRV#1 BOUT2 | Kick N20 - (black) | black | 26 AWG | 215 |  | 47 | drv1 > chase > keel_d3 > keel_d2 > sled > kick_hole |
| 45 | DRV#2 AOUT1 | Drill motor LEFT + (red) | red | 26 AWG | 170 | out the left flank hole, 30 mm loop for the pod swing; v32: the motor drives the sleeve directly, so the sleeve turns with the motor (BENCH_TEST step 4 checks the sleeves) | 48 | drv2 > top_d3 > top_d2 > flankL |
| 46 | DRV#2 AOUT2 | Drill motor LEFT - (black) | black | 26 AWG | 170 |  | 49 | drv2 > top_d3 > top_d2 > flankL |
| 47 | DRV#2 AOUT1 (same pad as the LEFT red) | Drill motor RIGHT - (black)  SWAPPED | black | 26 AWG | 170 | reversed on purpose: the pair counter-rotates; v32: the motor drives the sleeve directly, so the sleeve turns with the motor (BENCH_TEST step 4 checks the sleeves) | 50 | drv2 > top_d3 > top_d2 > flankR |
| 48 | DRV#2 AOUT2 (same pad as the LEFT black) | Drill motor RIGHT + (red)  SWAPPED | red | 26 AWG | 170 |  | 51 | drv2 > top_d3 > top_d2 > flankR |
| 49 | DRV#2 BOUT1 | Foot N20 + (red) | red | 26 AWG | 300 | forward along the top through the disc notches, out the skin hole, 60 mm loop round the hub, through the pole channel | 52 | drv2 > top_d3 > top_d2 > foot_hole |
| 50 | DRV#2 BOUT2 | Foot N20 - (black) | black | 26 AWG | 300 | silicone wire, it flexes every deploy | 53 | drv2 > top_d3 > top_d2 > foot_hole |
| 51 | XIAO D10 | Video MOSFET gate (AO3400A, through a 100 ohm resistor) | white | 28 AWG | 115 | OPTIONAL video switch (WIRING.md): the MOSFET sits in wire 19 near the VTX (source to the MP1584 OUT- side, drain to the VTX GND side), 100 k from gate to source |  |  |


## Dart bench tests


*From `firmware/dart/BENCH_TEST.md`:*

### KEDGE dart bench test (firmware v4.4, dart v35)

Goal: every motor turns the right way and stops on its own, both sensors work, the current thresholds are real
numbers, the dart rights itself from its back and its flanks, and one full anchor + release runs on soil. About 1 hour.

v35 (and v34) have three motor channels: pods (DRV#1 A), the RIGHTING LEG (DRV#1 B, the old kick channel and kick N20)
and the drills (DRV#2 A). There is no foot and no kick leg: DRV#2 B is not wired, and keys `4` / `$` answer
`no foot on v34`. v35 differs from v34 in three directions, all set by the wiring (WIRING.md "v35: read this first"):
the pods hinge at the FRONT and fold BACK along the flanks, the deploy turns the other way (the deploy N20's leads are
swapped at DRV#1 compared with v34; the firmware sign stays +1), and the drills are the mirror of v34 (the LEFT drill's
leads are the swapped pair).

When to run each part:

| Steps | When |
|---|---|
| 0 to 2, and the direction + free current parts of 3 to 6 | loose motors on the bench (bench harness, before routing into the hull) |
| stall at the end stops in 3 to 6, the holding check 3b, then 7 to 10 | assembled: hull closed, leg and pods fitted (run sheet done) |
| 11, and 12 step 4 (camera picture) | after the Jetson, RC832 and capture card are set up (rover section) |

You need: charged 18350 cells (XTAR MC2), multimeter, phone or laptop on WiFi `KEDGE`, a stopwatch, a tray or bucket
of damp soil at least 10 cm deep, a folded towel, and this sheet to write numbers on.

Directions used below (firmware convention, +1 in `/status` `motors`):

| Key | Motor | Must do |
|---|---|---|
| `1` | pods (deploy) | the pods swing the drills **DOWN** (v35: from lying BACK along the flanks to pointing down and back, like tent pegs). Seen from the dart's left side (nose to your right) the deploy stub turns **anticlockwise** (v34 turned the other way) |
| `2` | righting leg | the leg **lifts off the tail** (its pad leaves the tail top) and swings up **over the nose** |
| `3` | drills | augers turn to **screw in**, seen from the pivot end, looking toward the tip: v35 **left anticlockwise, right clockwise** (v34 was the mirror). The motor drives the auger directly, so the auger turns the way its motor does |
| `4` / `$` | (none) | refused: `no foot on v34`, nothing turns |

If a motor turns the wrong way: **battery unplugged**, swap that motor's two leads at its driver (pods: DRV#1 AOUT1 /
AOUT2, the cut list wires 38 / 39; leg: DRV#1 BOUT1 / BOUT2; drills: see WIRING.md "Drill direction check"). Swapping
its two thin input wires (DRV#1 AIN1 / AIN2 or BIN1 / BIN2) does the same. Then check again. Never fix a direction by
changing a sign in the firmware: v35 sets every direction in the wiring and the firmware signs stay as shipped.

**Before loading the dart into the launcher, and before every power-on with the battery:** drive the pods with `!`
until they stall at their fold stop, and the leg with `@` until it stalls in its groove (STOP after each). The firmware
counts the pods' and the leg's travel from where they are at power-on and takes that as folded.

#### Power: bench supply or battery

The loose-motor steps (0 to 2, and the direction and free-current parts of 3 to 6) usually run before the cells and the
power loop socket are fitted. Then power comes from the **bench supply**: the spare MP1584 (#2) set to **8.0 V**, fed
by the 3S LiPo on XT60 lead #1 (10 A fuse), as in run sheet step 7.5.

- Connect it with the LiPo unplugged: bench MP1584 OUT+ to the dart's **INA219 VIN+** pad, bench MP1584 OUT- to the
  dart's **main ground** (the dart MP1584 IN- pad). Use small clip leads, or two temporary wires soldered to those pads.
  Check the polarity twice: red to VIN+, black to ground.
- "Insert the power loop plug" below then means: plug the LiPo into the bench MP1584. "Pull the plug" means: unplug
  the LiPo. "The battery voltage" means: the bench supply voltage, metered at INA219 VIN+ to ground (about 8.0 V).
- **USB out** while the bench supply is connected, exactly as with the battery.
- The assembled steps (end-stop stalls in 3 to 6, then 7 to 10) use the real cells and the power loop plug.
- **Before the cells go in: LiPo unplugged, remove the bench leads** (unclip, or desolder the two temporary wires from
  INA219 VIN+ and the MP1584 IN- pad). Nothing of the bench supply may stay inside the hull.

#### Step 0. Set up

1. **Battery unplugged.** Wiring done and meter-checked (WIRING.md, v35 and v34 sections). Firmware flashed (README.md).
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
4. Battery state (firmware v4.1): the third status line shows `battery ok 7.xx V`. That number is the resting voltage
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
   find the up axis in step 7 and set `imuUpAxis` to it. This matters (v4.3): `/auto` rights the dart first whenever the
   tilt is 15 deg or more, so a wrong axis makes it try to right a dart that already lies on its belly.
4. If `BNO085 MISSING`: battery unplugged, check wires. Then, plug still out, plug in USB: Serial `z` must list 0x4a (or 0x4b).
   If the Serial Monitor stays blank: right port, 115200 baud, tap R on the XIAO.

If a motor in steps 3 to 6 does not stop by itself at the end within 8 s (the hold cap), the default stall threshold
is above its real stall current. So press `i` once BEFORE each hold (it resets the peak), then hold, release, and
press `i` again: the peak it prints is the stall current.

Also check once, battery unplugged, meter on ohms: each DRV8833 SLP pad to VM. Under 50 ohms means the pad is tied to
the motor supply on that board: do not connect 3V3 to it (WIRING step B6).

#### Step 3. Pods (DRV#1 A)

1. Hold `pods down` (key `1`) for 1 s. The pods swing the drills **down** (v35: out of their folded-back position,
   drills raking back; the deploy stub turns anticlockwise seen from the left). Wrong way: battery unplugged, swap the
   deploy leads 38 / 39 at DRV#1 AOUT1 / AOUT2 (on a harness wired as v34 this swap is needed), never the firmware.
2. Hold it until the pods reach the end. They stop by themselves (event `stalled: deploy at ... mA, stopped`).
   Write down that mA: **deploy stall = ____ mA**. While moving freely, `current` reads **deploy free = ____ mA**.
3. Hold `pods up` (`!`) until they fold and stop by themselves.
4. **Pods travel time.** Speed 255. Pods stowed. Hold `1` and time with the stopwatch from the start until the pods hit
   the down stop: **pods travel = ____ ms** (default 1400). This goes into `podsTravelMs` (step 10). Firmware v4.1 uses
   it to tell a stall in soil (keep milling) from the down stop, so measure it carefully: repeat three times, take the
   middle value. Bring the pods back up with `!`.

#### Step 3b. Stopped deploy worm: holding check (assembled, battery unplugged)

Why: in the v35 landing simulation an impact puts up to **2.1 N m** (median 0.88 N m) through the stopped deploy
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
  torque down and send it to the dart owner (the deploy may need a positive lock or a stiffer coupler) before field
  shots; bench and soil tests may go on.
- Slips below 0.9 N m, or the coupler turns on the stub or in the arm: not ready to fly. Check the coupler press fits
  (CA on the stub and in the arm head) and the worm gearbox, then test again.
- Afterwards drive the pods with `!` to their fold stop again (a slip moves them away from the firmware's count).

#### Step 4. Drills (DRV#2 A, both motors)

1. Pods down first (step 3). Hold `drills in` (`3`) for 2 s. Check the SLEEVE directions in the table (v35: left
   anticlockwise, right clockwise, from the pivot end to the tip). Wrong: WIRING.md "Drill direction check".
2. **Drill pair free = ____ mA** (expect 60 to 70). Press a printed stick or a
   pencil end lightly against one auger flight (never a cloth or fingers: cloth winds in and pulls fingers with it):
   current rises.
   Do not stall both for long (two sticks, never hands). Stalling both reads **drill pair stall = ____ mA** (expect about 700 at 8 V).
   Write it into BOTH `stallMa[DRILLS]` (85 % of it) and `drillPairStallMa` (the number itself) in step 10: the v4.2
   deploy guard stops the pods when the drills read 67 % of it, so the augers never go deeper than they can be backed out.
3. Hold `drills out` (`#`): they reverse.

#### Step 5. Righting leg (DRV#1 B, the old kick channel)

1. Hold `leg out` (`2`) for 1 s: the leg **lifts off the tail** and swings up **over the nose**. Wrong way: battery
   unplugged, swap the leg motor's two leads at DRV#1 BOUT1 / BOUT2. Check again.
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

#### Step 6. No foot (v34)

1. Press `4`: the page log says `refused: no foot on v34` and nothing turns. Same for `$`.

#### Step 7. BNO085 axes (for the Jetson flight analysis)

This step needs power for the IMU while you turn the dart by hand: status `IDLE` (not armed), nobody else on the
page or the Jetson, no key pressed, hands off the legs and augers.

1. Lay the dart flat, belly down. Open `http://192.168.4.1/flightlog` and look at the last sample: `ax, ay, az`.
   The axis reading about +9.8 points **up**.
2. Stand the dart on its tail, nose up: the axis reading about +9.8 points to the **nose**.
3. Lay it on its right side: the axis reading +9.8 points **left**.
4. Write: **nose = ___ (e.g. +x), left = ___, up = ___**. The Jetson flight analysis needs this mapping.
5. In the v34 hull the BNO085 lies flat on deck 1, parts up (up = +z), with its silkscreen arrow to the nose
   (dart-cad4). If that arrow is Y, the nose is +y (`imuNoseAxis = 2`); if it is X, the nose is +x (`imuNoseAxis = 1`).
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
2. Page: press `AUTO anchor`. Watch the status: `auto: upright (tilt N deg)` (no righting), deploy + drills, drills
   finishing, `ANCHORED`. The leg stays folded. In firm soil you will see `pods in soil, milling` and the pods go down
   in pulses (this can take up to 150 s, loam about 90 s); write down how long the pods step took and the `soil_mA` value from the status. Write the time of each event from the event lines on the web page
   (not the Serial Monitor: no USB while the battery is in). Note the working currents for `loadMa`.
3. Pull the tether gently by hand: the dart should hold.
4. Press `RELEASE`: drills out, pods up, `released`. The pods end folded, the leg was never moved. Before lifting the
   dart out of the soil: STOP, status `IDLE`, plug out (the "safe to touch" rule in step 8).
5. If it stops with `FAULT`: write down the fault and the last event, press STOP, and fix the threshold (step 10).
6. Righting from its back (v4.3). STOP, **battery unplugged**. Leg and pods folded (`@`, `!` to their stops). Lay the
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
The four-motor arrays are in the order {deploy, leg (the `KICK` channel), drills, foot (not on v34, leave it)}:
`stallMa[0]` is the pods, `stallMa[1]` the leg, `stallMa[2]` the drills. `impactG` is the one exception: it is in
`struct Flight`, not `Tuning`.

| Setting | Rule | Default |
|---|---|---|
| `stallMa[DEPLOY]` | 80 % of pods stall | 150 |
| `stallMa[KICK]` | 80 % of leg stall (step 5.3) | 150 |
| `stallMa[DRILLS]` | 85 % of drill pair stall | 600 |
| `freeMa[...]` | measured free currents (steps 3 to 5) | 30, 30, 70, (45) |
| `loadMa[...]` | typical working current in soil (step 9) | 40, 70, 420, 130 |
| `podsTravelMs` | pods travel stowed to down at full speed (step 3.4, the middle of three timings; v4.1 milling depends on it) | 1400 |
| `kickSwingMs` | leg swing from step 5 (the firmware's own `leg travel` number), in ms | 3800 |
| `impactG` | under the `peak_g` of a real landing (step 8 and the first shots), over 2 g | 3.5 |
| `kickMaxMs` | leg fold time limit: 2 x leg swing time, at least 8000 | 15000 |
| `rightedMaxDeg`, `rightTries` | righting (from the study sim): leave unless step 9.6 / 9.7 shows otherwise | 15, 6 |
| `drillPairStallMa` | the drill pair stall itself (step 4.2); the deploy guard is 67 % of it (`drillGuardFrac`) | 700 |
| `imuUpAxis`, `imuNoseAxis` | from step 7 (1 = x, 2 = y, 3 = z, minus for a minus axis) | 3, 0 (0 = nose not known: tilt check only) |
| `battLowV`, `battCritV` | leave unless the BMS cuts out earlier than 6.4 V at rest | 6.8, 6.4 |

The PC tests use a motor model with the v29 stall currents (pods and leg 185 mA, drills 700: `Plant` in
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
2. Check the routing (pack_v34 routes): drill wires with a loop at each flank hole for the pod swing; the leg pair
   clear of the leg cradle; nothing crossing a hinge; nothing pinched by the hull halves. DRV#2 B stays empty.
3. Insert the plug and repeat steps 3 and 5 (one swing each way) to make sure no wire catches. Then fold the pods
   (`!`) and the leg (`@`) to their stops.
4. Camera (after the RC832 is set up): switch on the RC832 and check the picture.

Bring back: the numbers from steps 1 to 5, 7 and 9. They go into `Tuning` and the REPORT.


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


*From `docs/build/SYSTEM_ELECTRICAL.md`:*

### GrappStar system electrical (rover, base and dart)

Diagram: `system_electrical.svg` / `system_electrical.png` (source `system_electrical.dot`). The ESP32 pin
table is owned by `firmware/base/WIRING.md` and `firmware/base/grappstar_base/pins.h`; this page shows how the
whole rover is powered and connected. If this page and WIRING.md ever disagree on a pin, WIRING.md wins. The base is
the D51 fire-and-reel MVP (firmware `base-2.0.0`): one wiper motor on one BTS7960, three contacts, no drum branch, no
AS5600 and no load cell.

#### 1. What is on the rover

| Block | Part | Powered from |
|---|---|---|
| Battery | Zeee 3S LiPo 5200 mAh, XT60 (9.9 V empty in use, 11.1 V nominal, 12.6 V full) | |
| Wiper branch | XT60 lead #2 with the 20 A fuse, BTS7960 module, 12 V wiper motor (red and black only; never wire the green park wire, it may switch +12 V: tape it off). FORWARD cocks and fires, BACKWARD reels | LiPo |
| Base brain | ESP32-S3 DevKitC-1 (any variant) | Jetson USB (the port marked USB, not UART) |
| Sensors on the ESP32 | three printed contacts (M3 screw head on an M3 nut): SW_HOME, SW_SEATED, SW_INDEX (the 6-land cam on the wiper shaft: the angle count); the battery divider | ESP32 internal pull-ups |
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
motor and leaves the Jetson running. D51 has no de-cock: a cocked launcher stays cocked until a shot. Pull the main battery plug only if that is not enough.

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

### Base station wiring (D51)

Board: ESP32-S3 DevKitC-1 (any variant: N8, N8R8, N16R8). Pins come from `grappstar_base/pins.h` (firmware
`base-2.0.0`, the D51 fire-and-reel MVP, `base/spec/D51.md` section 7). Nothing here has been wired and tested on real
hardware yet: check every step with the multimeter. `docs/build/SYSTEM_ELECTRICAL.md` has the same pins in the
electronics guide.

**The rule: battery unplugged whenever a wire or plug moves. Plug the battery in last, after the checks. Never pull a
plug while the battery is in.** The one exception: lead #2's XT60 is the physical motor kill switch and may be pulled
at any time.

D51 is much smaller than D50: one motor driver, one battery divider and three contacts. There is no drum, no N20, no
DRV8833, no buck, no AS5600 and no load cell.

#### 1. Pin table

| GPIO | Name in pins.h | Connects to | Note |
|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | wiper FORWARD (`dir` 1): cock, fire, reset. PWM 20 kHz |
| 5 | `PIN_LPWM` | BTS7960 LPWM | wiper BACKWARD (`dir` -1): take-up, tow, reel in, retrieve. PWM 20 kHz |
| 6 | `PIN_REN` | BTS7960 R_EN | plus 10 k from R_EN to GND |
| 7 | `PIN_LEN` | BTS7960 L_EN | plus 10 k from L_EN to GND |
| 1 | `PIN_WIPER_IS` | BTS7960 R_IS + L_IS through 1 k | plus 680 R and a 1 uF capacitor from GPIO1 to GND (the IS divider and filter) |
| 2 | `PIN_VBAT` | battery divider middle | 100 k from 3S + (at the BTS7960 B+ screw) to GPIO2, 22 k from GPIO2 to GND |
| 21 | `PIN_SW_HOME` | contact `SW_HOME` | carriage on its front stop (uncocked, or released) |
| 41 | `PIN_SW_SEATED` | contact `SW_SEATED` | dart tail on the pusher (readable only with the carriage home) |
| 40 | `PIN_SW_INDEX` | contact `SW_INDEX` | the 6-land index cam on the wiper shaft: the angle count |
| 3V3 | | BTS7960 VCC | logic supply |
| GND | | common ground (section 3) | |

`SW_INDEX` is on GPIO40, not pin 35 as D51.md first said: on N8R8 and N16R8 modules pins 35 to 37 carry the octal
PSRAM. GPIO40 (JTAG MTDO, free while JTAG runs over USB) is a plain input on every DevKitC-1 variant.

Free now (D50 used them): pins 8 and 9 (the old AS5600 I2C, kept free for a later magnet), 10 to 16, 17 and 18, 39,
42, 47.

Pins the firmware avoids on purpose: 0, 3, 45, 46 (boot strapping), 19 and 20 (the USB port), 26 to 32 (flash),
35 to 37 (octal PSRAM on R8 modules), 43 and 44 (UART), 38 and 48 (the RGB LED).

#### 2. Resistors and fuses: what goes where

| Part | From | To | Why | If you do not have it |
|---|---|---|---|---|
| 10 k | BTS7960 R_EN | GND (BTS7960 header) | keeps the bridge off while the ESP32 resets or is flashed | any value from 4.7 k to 47 k |
| 10 k | BTS7960 L_EN | GND (BTS7960 header) | same | any value from 4.7 k to 47 k |
| 1 k | R_IS + L_IS (tied) | GPIO1 | series protection for the pin | any value from 1 k to 4.7 k |
| 680 R | GPIO1 | GND | turns the IS current into a voltage (`amps_per_volt` = 8500 / 680 = 12.5) | any value from 470 R to 1 k, then `set amps_per_volt` to 8500 / your value (1 k: 8.5) |
| 1 uF capacitor (strongly recommended) | GPIO1 (at the ESP32 end of the IS wire) | GND | smooths the IS pulses (the sketch already averages 16 reads across the PWM period) | 1 uF to 2.2 uF, ceramic best. The tension estimate leans on this reading more than D50 did: fit it |
| 100 k | BTS7960 B+ screw (soldered right at the screw) | the long wire to GPIO2 | battery divider top: the long wire carries only the divided voltage | leave the divider out (both resistors) and send `{"id":1,"cmd":"set","key":"vbat_wired","val":false}` after every start-up: no `vbat`, no battery checks |
| 22 k | GPIO2 | GND | battery divider bottom (12.6 V reads 2.27 V) | as above: the firmware assumes exactly 100 k / 22 k |
| 20 A fuse | battery + (XT60 lead #2) | BTS7960 B+ | main fuse | none: never run without it |

Optional: 100 nF from GPIO2 to GND (steadies `vbat`).

#### 3. Power

```
3S LiPo + --> 20 A fuse (XT60 lead #2) --> BTS7960 B+ screw --+--> 100 k (at the screw) --> long wire --> GPIO2 --> 22 k --> GND
3S LiPo - -----------------------------------------------> BTS7960 B-

BTS7960 M+ / M-  --> wiper motor red / black (never the green park switch wire)
ESP32 power: USB from the Jetson (from the Mac on the bench)
```

- **Wiper:** 3S LiPo, then the 20 A fuse, then BTS7960 B+ and B-. Use thick wire (14 AWG) on B+, B-, M+ and M-.
  Never wire the wiper's green park switch wire.
- **ESP32:** powered over USB from the Jetson (on the bench: from the Mac). Never connect the battery to the ESP32
  5V or 3V3 pins.
- **Common ground:** ESP32 GND and the BTS7960 logic GND must be joined.
- **Battery divider:** it feeds `vbat` in telemetry, the battery checks (`NO_POWER` under 6 V, `BROWNOUT` under
  9.9 V while the motor runs) and the motor model behind the angle count (the speed at a duty depends on the battery).
  With the battery unplugged `vbat` reads about 0.

#### 4. BTS7960 details

- **10 k pull-downs on R_EN and L_EN.** While the ESP32 resets or is being flashed its pins float, and a floating
  enable pin can let the motor twitch. Solder each resistor between the EN pin and a GND pin on the BTS7960 header.
- **VCC** to ESP32 3V3, **GND** to ESP32 GND.
- **IS divider:** tie R_IS and L_IS together, a 1 k resistor to GPIO1, a 680 R resistor from GPIO1 to GND. The IS pin
  gives motor amps divided by 8500: at 20 A that is 2.35 mA, about 1.6 V at GPIO1. So `amps_per_volt` = 12.5 (the
  default).
- **Check for an onboard IS resistor first.** Unpowered, R_IS and L_IS tied, meter (ohms) from that point to GND. Open
  means no onboard resistor: 12.5 is right. A resistance Rb changes the scale:
  `Rx = 1680 in parallel with Rb`, then `amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5).
  Set it with `{"id":1,"cmd":"set","key":"amps_per_volt","val":54.5}` (your number), then calibrate it
  (CALIBRATION.md).
- **Which way is FORWARD.** RPWM high (`dir` 1) must turn the big gear the cocking way (through one-way clutch #1). If
  the first forward jog winds line instead (the rotor turns, the carriage does not move), swap M+ and M- at the
  BTS7960 (battery unplugged). BENCH_TEST.md step 4 checks it.

#### 5. Contact switches

Each printed contact is an M3 screw head touching an M3 nut.

- One side of each contact to its GPIO, the other side to GND.
- The ESP32 uses its internal pull-up. Closed = LOW = shown as closed in telemetry.
- No resistors needed. All the GND sides may share one GND wire.

| Contact | GPIO | Telemetry `sw` key | Closed means |
|---|---|---|---|
| `SW_HOME` | 21 | `H` | the carriage sits on its front stop. It opens when the first rack tooth takes the carriage (9 wiper deg) and closes again at the release |
| `SW_SEATED` | 41 | `S` | the dart tail presses the pusher. The carriage plunger reaches the lever only at HOME, so it is open whenever the carriage is drawn |
| `SW_INDEX` | 40 | `I` | the follower sits on one of the 6 cam lands (24 deg closed, 36 deg open per 60 deg) |

On the bench, before the mechanism is built: a jumper from GPIO21 to GND stands for the carriage at home (needed for
`cock` to start), GPIO41 to GND for a seated dart. `SW_INDEX` must really turn with the wiper for any motion to run
long (a still contact while driving is `ANGLE_SENSOR` within a cam gap).

#### 6. Build order, step by step

You need: multimeter, the 20 A fuse lead (XT60 lead #2), 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF to 2.2 uF capacitor
(strongly recommended), optionally a 100 nF capacitor.

##### Part A: build

1. Battery unplugged. Solder the two 10 k pull-downs: R_EN to GND and L_EN to GND on the BTS7960 header.
2. Battery unplugged. Check the BTS7960 for an onboard IS resistor (section 4). Write the number down.
3. Battery unplugged. Wire the IS divider: R_IS and L_IS tied, 1 k to GPIO1, 680 R from GPIO1 to GND, and the 1 uF
   capacitor from GPIO1 to GND at the ESP32 end.
4. Battery unplugged. BTS7960 logic: RPWM GPIO4, LPWM GPIO5, R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND.
5. Battery unplugged. Battery divider: solder the 100 k right at the BTS7960 B+ screw, run the long wire from its
   other end to GPIO2, 22 k from GPIO2 to GND. Optional 100 nF from GPIO2 to GND.
6. Battery unplugged. Contacts: one side to the GPIO from section 5, other side to GND. Not built yet: the bench
   jumpers (section 5).
7. Battery unplugged. USB check with no power wiring yet: plug USB into the port labelled USB, do "First contact" in
   README.md, close each contact and watch telemetry `sw` (BENCH_TEST.md step 2). Unplug USB.
8. Battery unplugged. Power: fused XT60 lead + to BTS7960 B+, - to B-. Use 14 AWG. The 20 A fuse in the + lead.
9. Battery unplugged. Wiper motor to M+ and M- (red to M+, black to M-). On the bench the motor is clamped with
   nothing attached (BENCH_TEST.md).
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
cable. Flash the dart XIAO before it goes into the hull (run sheet section 5).

## 8.1 Base: ESP32-S3 DevKitC-1-N8


*From `firmware/base/README.md`:*

### GrappStar base station firmware

Firmware `base-2.0.0` for the ESP32-S3 DevKitC-1 in the base station: the D51 fire-and-reel MVP
(`base/spec/D51.md`, params `1.6.0-D51` generated into `params_gen.h`). The D50 drum firmware (`base-1.3.1`) is in git
history only (tag `archive/d50-final`).

Nothing in this folder has run on real hardware yet. The logic passes the PC tests (a simulation). Go slowly the first
time and follow BENCH_TEST.md before the wiper motor goes into the base.

#### What it does

One 12 V wiper motor (BTS7960 driver) does everything, and the direction picks the job. Nothing shifts:

| Wiper direction | What turns | Jobs |
|---|---|---|
| FORWARD (`dir` 1, RPWM) | the big gear, through one-way clutch #1 | cock (draw the carriage to the cock stop), fire (run on to the release), reset (back to rest) |
| BACKWARD (`dir` -1, LPWM) | the spincast rotor (geared 1.25 times the wiper through a bevel pair; the reel sits in line behind the rail, D51g): its pickup pin comes out and winds line onto the stationary spool. The backstop (one-way clutch #2) holds the big gear | take-up after the cock, tow, reel in, retrieve (the dart flies tail first back into the carriage) |

The rail is fixed at 34 deg: the rover is placed so the target is at the landing range (about 4.3 m, physics D51g).
There is no de-cock: once cocked, only a shot empties the launcher.

A shot: `cock` draws the carriage back (about 6 s, `COCKED`), then the take-up winds the loose line in (about 6 s,
`READY`). `arm` gives a token, `fire` runs on to the release (`FIRED`) and resets (`RESET`). After the landing: `tow`
pulls the anchored dart to a tension limit and holds (`LIMIT`, state `HOLD`), `stop`, the dart releases, `retrieve`
reels it home into the carriage (`SEATED`).

Three printed contacts tell the firmware where things are:

- `SW_HOME`: the carriage is on its front stop.
- `SW_SEATED`: the dart tail presses the pusher (readable only with the carriage home).
- `SW_INDEX`: a cam with 6 lands on the wiper shaft. It is the angle count (D51 has no AS5600).

The tension at the dart is estimated from the motor current (there is no load cell):
`T = k_n_per_a x (25.5 / r_pack) x (I - free_a) + tension_offset_n`, with the spool pack radius from the line on the
spool. CALIBRATION.md (f) calibrates it with a luggage scale. The mission refuses a tow until that is done.

#### Files

| File | What |
|---|---|
| `grappstar_base/grappstar_base.ino` | the sketch: hardware glue (pins, USB, PWM, ADC, flash). Open this one in the Arduino IDE |
| `grappstar_base/pins.h` | every GPIO pin |
| `grappstar_base/config.h` | defaults: the shot angles, duties, trips, tension law, timings |
| `grappstar_base/base_logic.h` | all the logic: commands, states, the take-up, the tension estimate, faults, telemetry |
| `grappstar_base/drives.h` | wiper drive (soft start, reverse pause, current trip) |
| `grappstar_base/sensors.h` | contact debounce and chatter, the index cam angle count |
| `grappstar_base/persist.h` | what is saved in flash |
| `grappstar_base/json_lite.h` | small JSON reader and writer |
| `grappstar_base/params_gen.h` | GENERATED from `base/spec/params.py` (its D51 overlay). Do not edit |
| `tools/gen_params.py` | makes `params_gen.h` |
| `test/run_tests.sh` | builds and runs the PC tests |
| `PROTOCOL.md` | every command, reply, event, setting and fault code |
| `WIRING.md` | pin table, power, step by step build |
| `BENCH_TEST.md` | first checks on the bench, before the motor goes into the base |
| `CALIBRATION.md` | direction, current, coast, the take-up and the tension calibration |
| `REPORT.md` | what was decided and why, test results, open questions |

#### Arduino IDE setup (Mac)

1. Install the Arduino IDE 2 from arduino.cc if you do not have it.
2. Arduino IDE > Settings. In "Additional boards manager URLs" add
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json` (skip if it is already there).
3. Tools > Board > Boards Manager. Search `esp32`. Install **esp32 by Espressif Systems**, version **3.3.12**.
   The sketch compiles with this version (checked with arduino-cli 1.1.1). No extra library is needed (D51 has no
   HX711 and no AS5600).
4. File > Open: `firmware/base/grappstar_base/grappstar_base.ino`. All the `.h` files open as tabs next to it.
5. In the Tools menu set exactly these:
   - Board "ESP32S3 Dev Module"
   - "USB CDC On Boot: Enabled" (the sketch refuses to compile otherwise, on purpose)
   - "USB Mode: Hardware CDC and JTAG"
   - Flash Size: 8MB (or the size of your module)
   - Leave the rest at the defaults.
6. Plug a USB cable into the DevKitC port labelled **USB** (the native USB port). This is the same port the Jetson
   uses. Do not use the port labelled UART for this firmware.
7. Tools > Port: pick the one called something like `/dev/cu.usbmodem...`.
8. Click Upload (the arrow). If the upload cannot connect: hold the BOOT button, tap RESET, release BOOT, then Upload
   again. After an upload done this way, tap RESET once.

Coming from the D50 firmware: D51 keeps its records in a new flash namespace (`gsbase51`, records `GSB2` and `GST2`),
so every bench value starts at its default. Calibrate again (CALIBRATION.md).

Command line instead of the IDE (same settings): `arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc
firmware/base/grappstar_base` from the repository folder. It reports about 366 kB of program (27 %) and about 32 kB of
global variables (9 %), with no warnings. A compile only shows the code builds; it says nothing about the hardware.

#### First contact

1. Battery unplugged. USB only. If the contacts are not wired yet, put a jumper from GPIO21 to GND (the carriage at
   home) and one from GPIO41 to GND (a seated dart). WIRING.md section 5.
2. Tools > Serial Monitor. At the bottom right set the line ending to **Newline**. The baud rate does not matter (USB).
3. Tap RESET on the board. You should see a `HELLO` line, then a `BOOT` line, then telemetry lines:

   ```
   {"evt":"HELLO","fw":"base-2.0.0","reset":"POWERON","pwm":true}
   {"evt":"BOOT","t":60,"fw":"base-2.0.0","record":false,"was_moving":false,"phase":"REST","cock_known":false,"ready":false,"home":true,"seated":true}
   {"tel":{"state":"IDLE","phase":"REST","cock_deg":null,"wiper_deg":0,"rpm":0,"amps":0,"line_m":null,"tension_n":null,"sw":{"H":1,"S":1},"fault":null,"vbat":0}}
   ```

   The board waits only a short while for the Serial Monitor at start-up, so you may miss `HELLO`. That is fine.
   With USB only, `vbat` reads about 0: that is normal. Motor commands are refused with `NO_POWER` until the battery
   is in. Without the GPIO21 jumper (`SW_HOME` open) the base boots `COCKED` with the count unknown: it treats an open
   carriage contact as a drawn spring.
4. Type this in the box at the top and press Enter:

   ```
   {"id":1,"cmd":"ping"}
   ```

   You should get `{"id":1,"ok":true,"fw":"base-2.0.0","t":...}` somewhere between the telemetry lines.
5. Telemetry scrolls fast. Untick "Autoscroll" to read a line, tick it again to follow.
6. Also try `{"id":2,"cmd":"status"}`.
7. Telemetry `sw` lists the closed contacts with one letter each: `H` (`SW_HOME`), `S` (`SW_SEATED`), `I`
   (`SW_INDEX`).

In the first 60 ms after a start-up motor commands, `set` and `cal` are refused with `BOOTING`: send again.

On the Jetson the same commands go through the GrappStar program instead of the Serial Monitor. Stop the service
first (`sudo systemctl stop grappstar`), then run `python3 -m grappstar base console`: one connection, telemetry
twice a second plus every event; type a JSON line, `key=value` words (`reel duty=0.3 until=stop`) or a bare `stop`,
`estop` or `status`, and `quit` to end.

Every command is one line of JSON with a `"cmd"`. The `"id"` is any whole number you like; the reply carries the same
id. A few examples (all in PROTOCOL.md):

```
{"id":3,"cmd":"jog","dir":-1,"ms":500}
{"id":4,"cmd":"stop"}
{"id":5,"cmd":"get","key":"amps_per_volt"}
{"id":6,"cmd":"set","key":"limit_n","val":30}
{"id":7,"cmd":"clear"}
```

A refused command replies with `"ok":false` and an `"err"` code, and nothing moves.

#### PC tests

The logic is plain C++ and runs on a computer against a simulated base (`test/sim.h`: the wiper, the launch train, the
spincast reel, the line and the dart, the contacts, faults). On the Mac you need the command line tools once:
`xcode-select --install` (gives `g++` and `python3`). Then, from the repository folder:

```
sh firmware/base/test/run_tests.sh
```

It tests the params generator, then builds `test_base` (the mission and fault tests) and runs it, again with 40 ms of
wiper coast in the plant, then the fuzz test (random commands, faults and plant changes, checking that nothing unsafe
ever happens). Look for `ALL PASS` and `fuzz: no invariant violated by the firmware itself`.

`jetson/tools/basesim` runs the same logic and plant behind a C1 serial port, for the Jetson tests.

#### How spec numbers get into the firmware

The shared numbers live in `base/spec/params.py`. After that file changes, run:

```
python3 firmware/base/tools/gen_params.py
```

It runs `params.py` with its D51 overlay and rewrites `grappstar_base/params_gen.h`. Then upload again. Never edit
`params_gen.h` by hand. If a value is missing, the firmware uses its own default from `config.h`, so the build never
breaks.

Bench values (current scale, current zero, free current, the tension law, the trips, the take-up settings) are not in
`params.py`. You set them over USB with `set` or learn them with `cal` (CALIBRATION.md). They are saved in flash and
kept over a power cycle and over a new upload of the same firmware generation.

#### Safety summary

- No dry fire: `cock` needs the dart seated (`SW_SEATED` closed) at rest, and that reading counts while drawn. If the
  dart is taken out right at the cock command, `arm` refuses (`NOT_SEATED`). After a restart while drawn the reading is
  lost: the operator looks and confirms with `cal seated`.
- Fire needs `READY` (cocked and taken up) and a fresh 6-digit token from `arm`, valid 3 s, used once.
- There is no de-cock. A drawn launcher is emptied only by a shot: point the rover at a clear area at least 6 m long,
  check the tether is tied to the dart, everyone behind the launcher.
- The worm self-locks and the backstop holds the big gear, so the mechanism stays where it stopped when the power goes.
  The position is saved in flash; after a power cut the base never moves by itself and only trusts what its contacts
  can prove (PROTOCOL.md section 9). An open `SW_HOME` at boot counts as a drawn spring.
- Never forward by jog past the cock stop, never forward from `COCKED`. No backward run close to the release
  (`NEAR_RELEASE`): the pickup pin must be in at the shot.
- `SW_HOME` closing while the count says drawn is a lying contact: `FAULT` `SWITCH_DISAGREE`, and nothing cocks or
  fires on it.
- The tow cap at the dart is 50 N, and lower with the dart close: the line's turn over the lip roller pushes the
  carriage back, more the closer the dart (params `tension.tow_cap_m`: 40 N only beyond 1.6 m, 50 N beyond 2.4 m;
  PROTOCOL.md section 2). The tow also stops
  if the carriage is pushed off its stop.
- `stop` and `estop`: the motor off now.
- Soft start: the wiper ramps up over 300 ms. It always stops for 300 ms before it changes direction (the index cam
  cannot tell the direction, so the coast must be over first).
- Current trips per job (each for 30 ms, ignored for 50 ms after a start): cock and fire 6.5 A, take-up 3 A, reel in
  5 A, tow 6.5 A on the 200 ms average (the tension estimate is the real tow limit), the retrieve approach about 3 A,
  jogs 3 A; 17 A at any time. A shaft that stops with current flowing: `STALL`.
- A missing index cam edge while driving: `ANGLE_SENSOR` (or `STALL`).
- Battery below 9.9 V for 300 ms while the motor runs: `BROWNOUT`.
- After a fault, fix the cause, then send `{"id":1,"cmd":"clear"}`.

And the rule that matters most: **battery unplugged whenever a wire or plug moves.** Plug the battery in last, and
never pull a plug while the battery is in. The one exception: lead #2's XT60 is the physical motor kill switch and
may be pulled at any time (motor dead, the ESP32 and the Jetson stay up).


## 8.2 Dart: XIAO ESP32S3

Arduino IDE: board XIAO_ESP32S3, Tools > USB CDC On Boot: Enabled (the sketch refuses to compile otherwise).
Library: Adafruit BNO08x (the INA219 library is no longer needed). Open `firmware/dart/kedge_dart/kedge_dart.ino`. After the first USB
upload you can upload over WiFi (port "kedge"). On a bare XIAO the `z` scan finds nothing: 0x40 and 0x4a only
appear once the INA219 and BNO085 are wired.


*From `firmware/dart/README.md`:*

### KEDGE dart firmware v4.4 (dart v35, also runs v34)

Firmware for the KEDGE dart: Seeed XIAO ESP32S3, two DRV8833 drivers, INA219 current sensor, BNO085 IMU. After
landing it rights the dart if it is not belly down, anchors it, releases it again, records the flight, and takes
commands over WiFi.

v4.4 (8 Dec 2026) is v4.3 for the v35 dart: no behaviour change, only the version string and the v35 notes. The v35
pods hinge at the front and fold back, so their deploy turns the other way from v34. That is set in the WIRING, not in
the firmware: the deploy N20's two leads are swapped at DRV#1 AOUT1 / AOUT2 (cut list wires 38 / 39) and
`PINS[DEPLOY].sign` stays +1. On v35 the LEFT drill's leads are the swapped pair (the left pod has the left-hand auger).
WIRING.md "v35: read this first" and BENCH_TEST.md steps 3, 3b and 4 have the checks.

v4.3 (9 Nov 2026) is for the v34 dart: three motor channels. DRV#1 A = pods (deploy), DRV#1 B = the righting leg (the
old kick channel and N20), DRV#2 A = both drills. No foot and no kick leg: DRV#2 B and D6 / D7 are not wired, keys
`4` / `$` are refused. `/auto`: righting (belly up: the leg flips it end over end; on a flank: both pods roll it with
the drills off; the policy of the study sim, kedge/sim_righting), then pods down with the drills spinning. Details:
API.md "/auto" and "Changes from v4.2 to v4.3".

| File | What |
|---|---|
| `kedge_dart/kedge_dart.ino` | the sketch (hardware: pins, PWM, I2C, WiFi, web page, HTTP API) |
| `kedge_dart/kedge_logic.h` | all control logic (sequences, safety, flight detection, flight log), plain C++ |
| `test/test_logic.cpp`, `test/run_tests.sh` | PC tests of the logic against a motor model and synthetic IMU traces |
| `API.md` | the HTTP API for the Jetson (contract C2) |
| `WIRING.md`, `wiring/` | wire cut list, change list from v29, diagram |
| `BENCH_TEST.md` | how to check every motor and sensor before closing the hull |
| `tools/sync_kedge_fw.sh` | copies this firmware into `kedge/fw/` (that folder is a synced copy; run_tests.sh checks it) |
| `tools/wires_v4.py` | regenerates `wiring/` (run from the repo root; needs python3 with numpy, graphviz `dot`, and `kedge/out30`. Another graphviz version gives harmless image differences) |
| `sim/` | host simulator: the real sketch compiled on Linux with stub Arduino headers, serving the real HTTP API (`make && python3 test_sim.py`) |
| `REPORT.md` | build-day report |

#### Arduino IDE setup (once)

1. Install Arduino IDE 2 (arduino.cc).
2. File > Preferences > Additional boards manager URLs, add:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x tested; 2.0.17 also
   compiles).
4. Sketch > Include Library > Manage Libraries: install **Adafruit BNO08x** (say yes to its dependencies, Adafruit
   BusIO). The INA219 is read directly, so the Adafruit INA219 library is no longer needed (having it installed does no
   harm).
5. Open `firmware/dart/kedge_dart/kedge_dart.ino` (the folder name must stay `kedge_dart`; `kedge_logic.h` sits next to
   it and opens as a second tab).

#### Tested versions (`arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3 --warnings all`)

v4.3, 9 Nov 2026: esp32 core 3.3.12 (XIAO_ESP32S3, USB CDC On Boot Enabled) compiles with no warnings from the sketch:
1,025,367 B flash (30 %), 70,852 B RAM (21 %). v4.1, 7 Nov 2026: esp32 core 3.3.12 and 2.0.17 compile with no warnings
from the sketch (Adafruit BNO08x 1.2.7, arduino-cli 1.5.2-rc.1). The table below is v4 (3 Nov).

| esp32 core | Result | Flash | RAM |
|---|---|---|---|
| 3.3.12 (latest) | OK, no warnings from the sketch | 1,014,379 B (30 %) | 70,500 B (21 %) |
| 3.3.2 | OK, no warnings from the sketch | 1,018,875 B (30 %) | 68,512 B (20 %) |
| 2.0.17 | OK, no warnings from the sketch | 805,405 B (24 %) | 66,968 B (20 %) |

Libraries: Adafruit BNO08x 1.2.7, plus Adafruit BusIO 1.17.4 and Adafruit Unified Sensor 1.1.15 (installed with it).
arduino-cli 1.5.2-rc.1.
Note for arduino-cli users: on this board the menu value for "USB CDC On Boot: Enabled" is `CDCOnBoot=default` and
`CDCOnBoot=cdc` means Disabled (the sketch then refuses to compile, on purpose).

#### Board settings

- Tools > Board > esp32 > **XIAO_ESP32S3**.
- Tools > **USB CDC On Boot: Enabled** (the default for this board). If it is Disabled, the sketch will not compile.
- Leave the rest at the defaults.

#### Upload over USB

1. **Battery unplugged** (power loop plug out). Never have the battery plug and USB in together while you work.
2. Plug the XIAO into the Mac with a USB-C data cable.
3. Tools > Port: pick the one that appears (Mac `/dev/cu.usbmodem...`, Linux `/dev/ttyACM0`, Windows `COM3` or similar).
4. Click Upload (arrow). Wait for "Hard resetting via RTS pin" / "Done uploading".
   If the port does not appear or the upload fails: hold the XIAO's **B** (boot) button, tap **R** (reset), release
   B, then upload again. After such an upload, tap R once.
5. Tools > Serial Monitor, 115200 baud, "No line ending". You should see `KEDGE v4.4 (v35) ready` and the key list.
   Type `z` and press Enter: expect `I2C device at 0x40` (INA219) and `0x4a` (BNO085; some boards answer at `0x4b`, also fine).

#### Upload over WiFi (after the first USB upload)

USB unplugged, power loop plug in. Join WiFi `KEDGE` (password `grappstar`). Tools > Port > network port `kedge`. Upload. Motors stop, any sequence is
aborted and the dart disarms when the upload starts.

#### Driving it

- Web page: join `KEDGE`, open `http://192.168.4.1`. Hold a button or key to run, release to stop.
- Serial Monitor: type a key and press Enter, each press runs 1.5 s.
- v4.1 page buttons `video on` / `video off` (optional switch, WIRING.md); third status line: battery, orientation,
  video.
- Keys: `1`/`!` pods down/up, `2`/`@` righting leg out (over the nose)/back (fold), `3`/`#` drills in/out (`4`/`$`
  refused: no foot on v34), space or `s` STOP,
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
- v4.1: `/auto` refuses when the battery is critical (6.4 V at rest; `/release` always runs). In soil the pods are
  milled down in pulses (up to 150 s; loam about 90 s). Released drills that stick are rocked before `DRILL_JAM`.
- v4.3: a dart on its side or back is righted first (one motor at a time, drills off, 6 moves at most, then fault
  `NOT_UPRIGHT`); the leg's far stop in air is normal; the pods never deploy with the leg out.
- v4.2: the deploy guard stops the pods when the drill pair reaches 67 % of its stall (`depth_limited`): the main
  safeguard that the sleeves can still be backed out in firmer loam. v32 drives the sleeves directly (`DRILL_SIGN` +1).
- **Power on with the leg and the pods folded** (drive them to stall toward fold with `@` and `!` before loading the
  dart). The firmware counts their travel from power-on to tell a jam from the fold stop.

#### Tuning

The current thresholds in `kedge_logic.h` (`struct Tuning`) are from the v29 bench numbers at 8 V. Measure the real
ones with BENCH_TEST.md steps 3 to 5 and write them in at step 10. Then run the PC tests.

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
cd firmware/dart/sim && make && python3 test_sim.py      # 15 HTTP tests against the real sketch
python3 test_jetson_client.py                            # 10 tests: the Jetson's own dart client against the real sketch (C2)
node test_page.js                                        # 12 checks of the web page in headless Chromium (one logged 409 is expected)
./kedge_sim --port 8790                                  # then open http://localhost:8790 (the real web page)
```

`/sim/launch`, `/sim/state` and `/sim/set?k=v` drive the simulated hardware (see `sim/sim_main.cpp`).

#### Compile check without the IDE (optional)

Run from the repo root:

```
arduino-cli core install esp32:esp32 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli lib install "Adafruit BNO08x"
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3 --warnings all firmware/dart/kedge_dart
```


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
| `python3 -m grappstar serve` | operator page at `http://<jetson>:8080`. Options: `--sim`, `--port 8080`, `--base /dev/grappstar-base`, `--dart 192.168.4.1`, `--rover-cam /dev/grappstar-rovercam`, `--dart-cam /dev/grappstar-dartcam`, `--fourcc YUYV` or `MJPG` |
| `python3 -m grappstar cameras` | list cameras and the formats they offer |
| `python3 -m grappstar base status` / `ping` / `monitor` | talk to the base. `monitor` prints telemetry live (Ctrl+C stops). Only one program can hold the base port at a time (serve, monitor, console, cmd): a second one says "port busy" |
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
git checkout main
cd jetson
```

- `GIT_LFS_SKIP_SMUDGE=1` skips the big caliper photo PDF (145 MB). The Jetson does not need it.
- If `main` has no `jetson/` folder yet (before the build day merge), use the integration branch instead:
  `git checkout base-v1`.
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
the 3S LiPo, the BTS7960 or the motors yet (if you are following the build guide, they are already wired: battery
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
   `setup/99-grappstar.rules` (the Kiyo X ID 1532:0e4f and the dongle ID 534d:2109 are NOT VERIFIED). Then rerun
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

Dart keys (firmware v4.3, v34 dart): `1` pods down, `!` pods up, `2` righting leg out (over the nose), `@` leg back
(fold), `3` drills in, `#` drills out. The v34 dart has no foot: `4` and `$` are refused (`no foot on v34`). Quote the
symbols in the shell, e.g. `dart key '!' --hold 1.0`.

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
`rover_cam`, `dart_cam`, `fourcc`, `rover_fourcc`, `rover_size`, `dart_size`, `tow_limit`, `drag`, `imu_axes`,
`deck_height`, `dart_cam_calib` (section 7b), `dart_hfov_deg` (lens guess without a calibration, default 135),
`dart_aspect` (`4:3` or `16:9`), `dart_video_latency_s` (capture delay, section 12, default 0.06).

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
   under the rail pivot (the launcher's main axis, D29), click it on the page, and compare the range the page shows
   (it adds the camera offset to the pivot by itself). Within about 5 percent is good.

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
- **Base panel**: state, launcher (REST or LOADED), shot phase, cock angle, line out, tension (the current estimate
  while the reel winds or holds), current, battery, dart seated, fault.
- **Dart panel**: link, phase (IDLE, ARMED, FLIGHT, LANDED, ANCHORING, ANCHORED, RELEASING, FAULT), battery.
- **Mission panel**: current step, history, **Preflight**, **Start mission**, **Abort**, and the **prompt** box.
  The mission stops and asks you before each big move. The confirmations, in order: **Base may move**, **Rover in
  place**, **Cock**, **Fire** then **FIRE NOW** (two presses), and the landing verdict (**Anchor** or **Retrieve and
  reshoot**). After "Base may move" the base is LIVE: the cock, the take-up and reel turns happen between prompts.
- **Recover dart**: if a mission is aborted while the dart is still out, or the launcher was left drawn, the Mission
  panel shows a **Recover dart** button. It releases the dart if needed, offers a shot into a clear area for a drawn
  launcher (the only way to empty it: there is no de-cock), and reels the dart home into the carriage. Keep clear of
  the line.
- **LAUNCHER LOADED** (red banner at the top): the spring is drawn. Hands off the rail. The base cannot de-cock: the
  only way to empty it is a shot into a clear area at least 6 m long with the tether tied to the dart (Recover dart
  offers it).
- **Target**: range and bearing of the clicked or auto found target. The rail is fixed at 34 degrees, so the shot
  always lands about the physics range (about 4.3 m, `base/out/d51/physics`): the page tells you how far to turn and
  drive the rover so the target sits there. A typed range is measured from the ground point under the rail pivot
  (D29), not from the camera or the rover nose; tapped targets get the camera offset added automatically.
- **Results**: after a flight, the landing zone verdict (GO, NO_GO or UNSURE with reasons), the landing image, the
  aerial map built from the dart video, and the flight analysis.
- **Manual**: **Cock**, **Retrieve**, **Clear fault**, **Recover dart**, record on or off; hold-to-run wiper jogs
  (back = reel in, stops itself at 10 N; forward = draw, refused once cocked and stopped short of the cock stop); the
  dart keys (1 ! pods, 2 @ righting leg, 3 # drills).
- **Settings**: the tow limit at the dart (1 to 50 N) and the drag column for the vision priors.
- **STOP** and **ESTOP** (both: the wiper off now). Always visible at the top. Keyboard: **Esc** is STOP from anywhere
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
| COCK | the base draws the spring to the cock stop (about 6 s), then the take-up winds the loose line in (about 6 s more) | confirm Cock |
| ARM | the dart's landing detector is armed (it only records; you decide on anchoring) | |
| FIRE | two confirmations, then the shot (FIRED, then the launcher RESET) | Fire, then FIRE NOW |
| FLIGHT | waits for the dart to say LANDED (or the dart video to go still) | |
| LANDING_ZONE | landing report, map, verdict; the base is told how much line is out | Anchor, or Retrieve and reshoot |
| ANCHOR | the dart rights itself if it is not belly down (righting leg from its back, pods from a flank), then the pods go down with the drills | if it reports warnings, choose Tow anyway or Release and reshoot; if it cannot right itself (NOT_UPRIGHT), Release and reshoot or Force anchor from the camera picture |
| CHECK | a gentle test pull (15 N) must reach the check tension and hold it | |
| TOW | reel to the tension limit and hold; with the dart close the base lowers the limit so the line's turn over the lip roller never lifts the carriage (40 N only beyond 1.6 m, 50 N beyond 2.4 m) | drive the rover gently, then Take up slack or Rover free |
| RELEASE | base stops (the worm holds the line), then the dart unscrews and folds | |
| RETRIEVE | the base reels the dart home at full speed down to 1.5 m, then slowly until it seats tail first in the carriage | |
| DONE | mission over; the log folder is shown | |

A NO GO verdict comes before the anchor: the dart is not anchored, so it comes straight home by RETRIEVE, and the
next shot starts at AIM.

If you abort after COCK and before FIRE, the spring stays drawn and the red **LAUNCHER LOADED** banner shows. There is
no de-cock: press **Recover dart** and fire into a clear area with the tether on, or Start a new mission.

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
- [ ] Line tied to the dart tail and running from the reel eye through the carriage, laid so it cannot snag on the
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
      Cutting power FREEZES a drawn spring and a taut line (the worm and the backstop hold them); it does not release
      them. Treat a cocked launcher and a loaded line as live. A drawn launcher is emptied only by a shot.
- [ ] The base is live from the "Base may move" confirmation until DONE.
- [ ] Battery charged (3S full is 12.6 V), 20 A fuse fitted. Battery unplugged while you check any wiring.
- [ ] Antennas on the VTX and RC832 before power. Dart view clean on the page.
- [ ] Dart status OK (`python3 -m grappstar dart status`), base ping OK, preflight all green.
- [ ] Recording on, so you can replay it.
- [ ] HARD PREREQUISITE before any tow: `free_a` and the tension law calibrated with the luggage scale
      (firmware/base/CALIBRATION.md (d) free running current and (f) tension) and `limit_n` set. Reason: there is
      no load cell, the tension limit is estimated from the wiper current. The mission refuses the TOW step until the
      base says the tension is calibrated (`get tension_cal`).
- [ ] The take-up checked on the bench (CALIBRATION.md (e)): the line straight at the cock stop.
- [ ] The landing range is fixed by the rail (about 4.3 m): place the rover, do not expect the launcher to reach a
      far target.

### 10. Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| No `/dev/grappstar-base` | base serial not saved yet, rules not installed, cable in the UART port, charge-only cable, or a different USB ID | `ls /dev/ttyACM* /dev/ttyUSB*`, `lsusb` (expect 303a:1001). Use the DevKitC port marked USB and a data cable. With only the base plugged in, rerun `bash setup/install.sh --no-apt`, answer `y`, and replug (step 4). If lsusb shows another ID, edit `setup/99-grappstar.rules` |
| Only `/dev/grappstar-base-uart` | cable in the UART/COM port | move it to the port marked USB |
| `/dev/ttyUSB0` appears then vanishes (CH340) | brltty grabs it | `bash setup/install.sh --remove-brltty` |
| `Permission denied` on the serial port or camera | not in groups dialout or video yet | `groups` should list both. If not, `bash setup/install.sh --no-apt`, then log out and in (or reboot) |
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
    ballistics.py        aim solution from the ballistics table
    data/                placeholder ballistics table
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
   more shots with the rail low (about 10 degrees) so the dart camera sees ground on the rail, then:

   ```bash
   python3 -m grappstar learn latency runs/2026*
   ```

   It prints a line per shot and the median, for example `capture delay 72 ms ... Set "dart_video_latency_s":
   0.072`. Put that in `settings.json`.

2. **Range against the tape** (is the real launcher as strong as the physics table?). For each shot measure with a
   tape from the ground under the launcher pivot (the main axis) to the mark where the dart first hit the ground.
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

   It compares the tape with the physics table at the pitch you fired at and with the analysis (with and without
   the flight log), measures how late the video sees the impact, and writes `calib/flight_tuning.json`:
   `table_scale` (real range / table range: the aim solver and the range estimate both use it, so a launcher that
   shoots 8 percent short is aimed higher), `VID_T_LATE` and `VID_IMPACT_LATE_TYP` (video timing). Use 5 or more
   shots at different pitches. If `table_scale` is far from 1 (more than 10 percent), also check the payout brake
   and the springs, and tell whoever owns the physics model. `--dry` prints without writing.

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
(`grappstar/sim/flight_video.py`, profile `caddx`): the real launcher (about 6.9 m/s from the base physics table,
2.6 to 4.8 m, 2 to 3 percent speed scatter), dart-physics' flight and landing (the nose swings 4 to 16 degrees about
the flight path, the dart skids 0.1 to 1 m and leans about 42 degrees on a flank on hard ground), the Caddx Ant
fisheye with an unknown field of view (125 to 150 degrees, analysed with the uncalibrated 135 degree guess), a 4:3
picture in 720x480, auto exposure lag, motion blur, sensor and radio noise, sparkles, interlacing, colour smear, the
capture dongle, 60 ms capture delay, repeated, torn, snow and no-signal frames, in daylight, overcast, low light and
with a weak link. `python3 tests/eval_realistic.py --n 48` runs the whole analysis on 48 such flights the way the
mission calls it; `tests/test_realistic_flight.py` re-checks a smaller set every test run.

| What | 48 flights at 360x240 (seeds 0-47) | 24 flights at 720x480 (seeds 100-123) |
|---|---|---|
| Range with the dart's flight log (normal case) | median 1.2 %, 90 % of shots within 3.2 %, worst 4.2 % | median 1.1 %, 90 % within 2.2 %, worst 5.5 % |
| Range from the video only (log missing, commanded pitch known) | median 4.4 %, 90 % within 18 %, worst 71 % (a missed landing) | median 4.3 %, 90 % within 19 % |
| Aerial map landing marker against the true impact point | median 0.07 m, 90 % within 0.15 m | median 0.04 m, 90 % within 0.14 m |
| Landing verdict as expected (GO on hard ground and loose soil, NO GO on sand, rock, water, UNSURE on grass) | 90 % | 88 % |
| GO given on sand, rock or water (unsafe) | 0 of 24 | 0 of 12 |
| GO on hard ground and loose soil | 16 of 16 | 6 of 8 (2 UNSURE) |

Other checks: the camera's link check on 4 realistic flights (daylight, overcast, low light, weak link) caught every
snow, no-signal and torn frame and threw away no clean one (`tests/test_realistic_flight.py`); the dart lens calibration gets the field of view back within 0.1 degree from 24 noisy synthetic board
pictures (`tests/test_lens.py`); rover camera targeting at 2.8 to 4.75 m is within 4 percent and 1 degree, and the
aim from it lands within 5 percent by the table (`tests/test_targeting_realistic.py`); a 2 cm deck height error moves a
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
you can touch a contact while reading `sw`, use the motors-safe state: lead #2's XT60 out (wiper dead, ESP32 and
Jetson still powered).

Do it after the base is assembled and wired, springs off, before test stage 4. The bench test (section 11.1) comes
first, on the bench (order of work step 7). The tension calibration with the luggage scale (MEASURE_LIST G9) needs
the line on the reel; the cock checks need the springs (test stage 5). The values are stored on the ESP32. The D51
tension law starts from params (k 14.3 N per A at the full spool, offset -1.5 N) until you calibrate it.


*From `firmware/base/CALIBRATION.md`:*

## Base station calibration (D51)

Firmware `base-2.0.0`. Do BENCH_TEST.md first. Sections (a) to (c) can be done on the bench. The rest needs the base
assembled with the line on the spool and a dart (or a dummy dart of the same weight) tied on. Do them in order: (f)
needs (b) and (d).

- Two ways to send the commands below:
  - on the bench: the Arduino Serial Monitor (line ending "Newline"), as in README.md;
  - on the Jetson: stop the service first (`sudo systemctl stop grappstar`), then run
    `python3 -m grappstar base console`. It keeps one connection, prints telemetry twice a second plus every event,
    and takes a typed JSON line, `key=value` words (for example `reel duty=0.3 until=stop`) or a bare `stop`; `quit`
    ends it.
- Any whole `id` number works.
- Every value you `set` or learn with `cal` is **saved in flash automatically** (once everything has stopped) and is
  kept over a power cycle and over a new upload. Read a value back with `get`, for example
  `{"id":1,"cmd":"get","key":"amps_per_volt"}`. Coming from the D50 firmware: nothing carries over, every value starts
  at its default.
- In the first 60 ms after a start-up commands are refused with `BOOTING`: just send again.
- If something faults, read the `FAULT` line (`code` and `why`), fix the cause, then send `{"id":1,"cmd":"clear"}`.
- `stop` is always there: `{"id":1,"cmd":"stop"}`. Keep it pasted in the box, ready to send.
- **Battery unplugged** before you move any wire, plug, contact or the meter leads. Never pull a plug while the
  battery is in. The one exception: lead #2's XT60 is the physical motor kill switch and may be pulled at any time
  (**motors-safe state**: the motor is dead, the ESP32 and the Jetson stay up).
- **D51 has no de-cock.** Once `cock` has drawn the carriage, only a shot empties the launcher. Every step below that
  cocks says so and ends with a shot into a clear area, tether on.

Nothing here has been tried on the real base yet. Expect to adjust.

### New build

A new build boots `REST` when `SW_HOME` is closed (the carriage on its front stop): there is nothing to declare. If
`SW_HOME` reads open at boot the firmware treats the launcher as drawn (`COCKED`, count unknown). Look at the carriage:
if it really is home, the contact is not touching: fix it (motors-safe), restart. If a contact is known broken and you
have SEEN the carriage on its stop, `{"id":1,"cmd":"cal","what":"rest","force":true}` declares it at rest. A wrong
`force` on a drawn spring makes the next `cock` drive a drawn launcher into its release: never guess.

### (a) Wiper direction

FORWARD (`dir` 1) must turn the big gear the cocking way, through one-way clutch #1. BACKWARD (`dir` -1) must turn
the spincast rotor the winding way while the backstop holds the big gear.

1. Motors on, launcher at rest, the dart seated (or the bench jumpers on), the line slack.
2. `{"id":1,"cmd":"jog","dir":-1,"ms":500}`: the rotor turns and winds a little line. The big gear does not move.
3. `{"id":2,"cmd":"jog","dir":1,"ms":300}`: the big gear turns a little toward the first tooth (the carriage does not
   move yet: the first tooth takes the rack at 9 deg).

If it is the other way round (a forward jog winds line): battery unplugged, swap M+ and M- at the BTS7960. Never
change the firmware for it.

### (b) Wiper current

#### Current zero

1. Motors on, wiper stopped (`"amps"` should be near 0 anyway).
2. Send `{"id":1,"cmd":"cal","what":"current"}`. `amps` now reads 0.0 when stopped. `OUT_OF_RANGE` means the zero
   would be over 5 A: something is wrong with the IS wiring (WIRING.md section 4).

#### Current scale (multimeter with a 10 A range, low duty only)

Fit the 1 uF capacitor from GPIO1 to GND first (WIRING.md section 2). If WIRING.md section 4 found an onboard IS
resistor, set the computed `amps_per_volt` first.

The meter's 10 A range cannot take a start surge or a stall, so this is done at low duty with nothing loading the
shaft: a slack reel in at 30 percent (the dart unhooked or plenty of slack line).

1. Battery unplugged. Put the meter in series with the motor + wire (BTS7960 M+ to the meter 10 A jack, meter COM to
   the motor red wire). In the MOTOR wire, not the battery wire. Meter on the 10 A DC range.
2. Battery in, motors on. `{"id":2,"cmd":"reel","duty":0.3,"until":"stop"}`.
3. Read the meter once it is steady, and `amps` in telemetry at the same moment. `{"id":3,"cmd":"stop"}`.
4. `new value = old value x meter amps / shown amps`. The old value is 12.5 unless you changed it. Example: meter
   1.8 A, shown 1.5 A: 12.5 x 1.8 / 1.5 = 15.0. Send `{"id":4,"cmd":"set","key":"amps_per_volt","val":15.0}`.
5. Reel again and check they now agree. Then battery unplugged, take the meter out, reconnect the motor wire directly.
6. From now on every higher current comes from `amps` in telemetry, never from the meter.

### (c) Coast after a stop

The index cam cannot tell the direction: the firmware counts every edge in the direction it drives, and an edge after
a stop counts in the last direction. So the shaft must be still before the drive reverses (the firmware waits 300 ms)
and a coast must be short (the count allows 120 ms). The worm should stop the shaft almost at once; check it.

1. Motors on, the line slack. Film the wiper shaft with a phone in slow motion (a paint mark on the coupler helps).
2. `{"id":1,"cmd":"jog","dir":-1,"ms":1000}` and let it end by itself.
3. In the video, count the frames from the moment the motor note stops to the moment the mark stops.

Pass: under 50 ms (the PC tests also pass with 40 ms of coast). Over 100 ms: report it before going on (the count could
miss a direction change).

### (d) Free running current

1. Motors on, the line slack (the dart unhooked or lying loose, nothing pulling).
2. `{"id":1,"cmd":"reel","duty":1.0,"until":"stop"}`. Wait 2 s.
3. `{"id":2,"cmd":"cal","what":"free"}` while it runs (`NOT_RUNNING` if sent in the first 0.8 s or after a stop).
4. `{"id":3,"cmd":"stop"}`. `{"id":4,"cmd":"get","key":"free_a"}`: expect about 1.5 A.

### (e) The take-up

The draw takes the dart back with the carriage, so about 0.24 m of line lies loose at the cock stop. The take-up winds
it in: it stops when `takeup_m` (0.26 m) is wound, or earlier when the tension estimate reaches `takeup_n` (3 N).

**This step cocks the launcher. It ends with a shot.**

1. Motors on, the rover pointed at a clear area at least 6 m long, the tether tied to a dart (or a dummy dart of the
   same weight), everyone behind the launcher. Launcher at rest, dart seated (`S` in `sw`).
2. `{"id":1,"cmd":"cock"}`. Wait for `COCKED` (about 6 s, `"seated":true`), then `READY` (about 6 s more).
3. Read `READY`: `by` (`length` or `tension`) and `wound_m`. Look at the line between the reel eye and the dart
   tail: it should be straight, not loose, and the dart should not be pulled against the pusher.
4. If the line is still loose, raise `takeup_m` by the loose length (for example
   `{"id":2,"cmd":"set","key":"takeup_m","val":0.30}`); if the dart is pulled hard into the carriage, lower it. The
   setting applies from the next cock.
5. Empty the launcher: `{"id":3,"cmd":"arm"}`, then within 3 s `{"id":4,"cmd":"fire","token":<the token>}`. `FIRED`,
   then `RESET`. Retrieve the dart (`{"id":5,"cmd":"retrieve"}`) after it lands.

### (f) Tension (must be done before the first tow)

**Do not tow before this is done.** D51 has no load cell: the firmware stops a tow on its tension ESTIMATE from the
motor current. The Jetson refuses a tow while `tension_cal` is false (`{"id":1,"cmd":"get","key":"tension_cal"}` or
`status`). Setting `k_n_per_a` or `tension_offset_n` sets it to true (saved in flash).
`{"id":1,"cmd":"cal","what":"factory"}` puts every bench value back to its default and clears it again.

The estimate (D51.md section 8):

```
T_dart = k_n_per_a x (25.5 / r_pack) x (amps - free_a) + tension_offset_n
```

`r_pack` is the spool pack radius from the line on the spool (18 mm empty, 25.5 mm full with 20 m). So the line out
must be known (`line_m`) while you calibrate: with `line_m` unknown the firmware assumes the empty spool (it reads high
on purpose). Defaults come from params (`tension.k_n_per_a` and `tension.offset_n`, physics D51g): 11.7 and -1.5 in
`1.6.0-D51`; `{"id":1,"cmd":"get","key":"k_n_per_a"}` shows the value in your build.

You need a luggage scale, a solid post about 3 m in front of the launcher, and (b) and (d) done (do not change
`free_a` afterwards). Keep the post at least 2.7 m of line away: closer, the close-tow cap (PROTOCOL.md section 2)
lowers the pulls below the numbers you ask for.

1. Motors-safe state. Launcher at rest. Pull out about 3 m of line by hand from the carriage (the dart out of the
   carriage) and tie the line end to the luggage scale; hook the scale to the post. Measure the line out from the
   carriage to the scale (for example 3.1 m).
2. Motors on. Tell the base the line out: `{"id":2,"cmd":"set","key":"line_m","val":3.1}`.
3. Stand to the side of the line, never in line with it. First pull:

   ```
   {"id":3,"cmd":"tow","max_n":10}
   ```

   Wait for `LIMIT` (`"holding":true`). Write down its `tension_n` (the estimate E1) and the scale reading S1 (the worm
   holds the line, so the scale stays put).
4. Second pull, from the hold: `{"id":4,"cmd":"tow","max_n":25}`. `LIMIT` again: E2 and S2.
5. Fit:
   - a = (S2 - S1) / (E2 - E1)
   - b = S1 - a x E1
   - new `k_n_per_a` = a x old `k_n_per_a`
   - new `tension_offset_n` = a x old `tension_offset_n` + b

   Example: E1 10.2 with S1 8.6 N, E2 25.3 with S2 23.9 N: a = 15.3 / 15.1 = 1.013, b = 8.6 - 10.33 = -1.73.
   With the old k 11.7: k = 1.013 x 11.7 = 11.85, offset = 1.013 x -1.5 - 1.73 = -3.2.
6. Set them: `{"id":5,"cmd":"set","key":"k_n_per_a","val":11.85}` and
   `{"id":6,"cmd":"set","key":"tension_offset_n","val":-3.2}` (your numbers). `stop` first if a tow holds (`BUSY`).
7. Check: `{"id":7,"cmd":"stop"}`, unhook the scale from the post by hand, slowly (25 N is about 2.5 kg: hold it
   firmly), hook it again with the line slack, then `{"id":8,"cmd":"tow","max_n":20}`: the scale should read 20 N
   plus or minus 2 N at `LIMIT`. Over 3 N off: repeat the pulls.
8. `stop`, release the scale as in step 7, untie the line. `retrieve` (or reel in by hand-guided jogs) to bring the
   line home; `SEATED` sets `line_m` to 0.

Keep every load under 40 N during calibration. A `FAULT` `OVERCURRENT` during a pull means the load went too high or
the line jammed: `clear` and use lower loads. The tension constants cannot be set while the motor runs or a tow holds
(`BUSY`).

### (g) Cock and release check

**This step cocks the launcher. It ends with a shot.**

1. As (e) step 1: clear area, tether on, everyone behind.
2. `{"id":1,"cmd":"cock"}`. At `COCKED`: `cock_deg` about 395. Look at the carriage: drawn back about 0.22 m, the
   rack still in the big gear (not at the relieved last tooth). `H` is gone from `sw`.
3. `arm`, `fire`. Read `FIRED`: `cock_deg` is where the firmware saw the release, nominally 432.7. The count only errs
   ahead, so expect 432 to 470. Report anything outside 425 to 470 with the numbers (the firmware itself faults
   `BAD_STATE` "release at the wrong angle" only when it is more than 90 deg off).
4. After `RESET`, `H` is back in `sw` and `phase` is `REST`.
5. If the carriage at the cock stop is closer to the release than you like, lower the stop:
   `{"id":2,"cmd":"set","key":"cock_stop_deg","val":385}` (300 to 402.7: it always stays at least 30 deg short of the
   release, so the pickup pin is pulled in before the shot).


# 11. Bench tests

## 11.1 Base

This runs on the bench before the base is assembled (order of work step 7): wiper motor clamped in a vice. Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set key=limit_n val=40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in.



*From `firmware/base/BENCH_TEST.md`:*

### Base station bench test (D51)

No-load checks BEFORE the wiper motor goes into the base, with firmware `base-2.0.0`. Nothing here has run on real
hardware yet, so this is the first time the firmware meets the parts. Go one step at a time.

Each step says what to type, what you should see, and what to do if not. Keep `{"id":9,"cmd":"stop"}` ready to paste.

Two ways to send the commands:

- On the bench: the Arduino Serial Monitor (line ending "Newline"), as in README.md "First contact".
- On the Jetson: stop the service first (`sudo systemctl stop grappstar`), then run
  `python3 -m grappstar base console`. It keeps one connection, prints telemetry twice a second plus every event, and
  takes a typed JSON line, `key=value` words (for example `jog dir=-1 ms=500`) or a bare `stop`; `quit` ends it.

Two rules for the whole test:

- **Battery unplugged** before you touch any wire, jumper or plug. The one exception: lead #2's XT60 is the physical
  motor kill switch and may be pulled at any time.
- Never hold a turning shaft, and never put a hand near a spinning shaft.

#### Set-up

1. Battery unplugged. Clamp the wiper motor firmly in a vice or to the bench.
2. Battery unplugged. Fit the printed outer coupler with the index cam on the wiper shaft, and the `SW_INDEX` contact
   on its follower next to it (the same parts as in the base). D51 has no angle sensor: the cam is how the firmware
   counts the shaft, and any motion longer than one cam gap stops with `FAULT` `ANGLE_SENSOR` if the contact never
   changes. Nothing else on the shaft. A strip of tape on the coupler as a flag.
3. Battery unplugged. `SW_HOME` and `SW_SEATED` loose on their wires. Put two jumper wires on:
   - GPIO21 (`SW_HOME`) to GND: the carriage at home. Without it the base boots treating the launcher as drawn.
   - GPIO41 (`SW_SEATED`) to GND: a seated dart (forward jogs at rest need it, like `cock`).
4. Battery unplugged. Wired as in WIRING.md, and the Part B multimeter checks done. The 1 uF capacitor from GPIO1 to
   GND fitted.

#### Step 1: USB only

Battery unplugged. Plug USB into the port labelled USB. Open the Serial Monitor.

- Type: `{"id":1,"cmd":"ping"}`
- You should see: `{"id":1,"ok":true,"fw":"base-2.0.0","t":...}`, and telemetry with `"state":"IDLE"`,
  `"phase":"REST"`, `"sw":{"H":1,"S":1}` (plus `"I":1` if the follower sits on a land) and `vbat` about 0.
- If not: no output at all means wrong port or "USB CDC On Boot: Enabled" not set (README.md). Telemetry but no reply
  means the line ending is not "Newline". `BAD_JSON` means a typo (straight quotes only). `BOOTING` means you sent it
  in the first 60 ms after a start-up: send again.
- Type: `{"id":2,"cmd":"status"}`. You should see `"phase":"REST"`, `"seated":true`, `"edges":0`.

#### Step 2: contacts, one at a time

Motors-safe (battery unplugged is fine on the bench, USB stays in).

1. Take the GPIO21 jumper off: `H` disappears from `sw`. Put it back: `H` returns.
2. The same with GPIO41: `S` goes and comes back.
3. Turn the coupler slowly by hand, one full turn: `I` must appear and disappear 6 times (24 deg on, 36 deg off).
   Fewer than 6, or flicker while still: adjust the follower or the contact gap.

Watch for a contact that flickers on its own when touched: printed contacts chatter. A chattering `SW_HOME` faults a
cock, a chattering `SW_INDEX` faults any long motion.

#### Step 3: battery in, current zero

1. Hands clear. Plug the battery in. Nothing moves. `vbat` reads the battery (within 0.2 V of a meter at the XT60).
2. `{"id":3,"cmd":"cal","what":"current"}`. `amps` reads 0.0.

#### Step 4: jog the wiper, and its direction

1. Type: `{"id":4,"cmd":"jog","dir":-1,"ms":500}` (BACKWARD, the winding way).
2. You should see: the shaft turns for half a second, `wiper_deg` in telemetry goes down (negative), `amps` above 0
   while it runs, and `status` `edges` grows. Note which way it turned, seen from the shaft end (CW or CCW): that is
   BACKWARD. In the base it must wind line (CALIBRATION.md (a)).
3. Type: `{"id":5,"cmd":"jog","dir":1,"ms":500}` (FORWARD, the cocking way).
4. You should see: the shaft turns the other way, `wiper_deg` goes up.

Keep forward jogs short on the bench: with `SW_HOME` jumpered closed, the firmware expects the carriage to leave home
within about 220 deg of forward travel, and stops with `FAULT` `BAD_STATE` "carriage not drawn (SW_HOME still closed):
rack not engaged" after that (`clear`). That is correct behaviour.

If the shaft does not turn at all: battery unplugged, check RPWM, LPWM, R_EN, L_EN and the motor wires (WIRING.md
section 4). If it turns but `edges` stays 0: the index cam contact (Step 2).

#### Step 5: coast after a stop

Do CALIBRATION.md (c) here: film a 1 s backward jog in slow motion and count the coast after the motor stops. Pass:
under 50 ms. Write the number down.

#### Step 6: fault test, the index cam

1. Battery unplugged. Hold the `SW_INDEX` follower off the cam with a strip of tape (the contact stays open).
2. Plug the battery in. Type: `{"id":6,"cmd":"jog","dir":-1,"ms":1500}`.
3. You should see: the shaft turns for about one cam gap (well under a second), then stops with
   `{"evt":"FAULT",...,"code":"ANGLE_SENSOR","why":"SW_INDEX edge overdue (index cam or contact)"}`.
4. Battery unplugged, take the tape off, battery in, `{"id":7,"cmd":"clear"}`. The same jog runs the full 1.5 s again.
5. If the motor ran the full 1.5 s in step 3: battery unplugged, do not go on, report it.

#### Step 7: fault test, stall (optional: skip if unsure)

**Never hold the shaft with your hands or fingers.** A wiper motor is strong enough to hurt you. Only do this with a
proper stop. Skip it if you do not have one: the PC tests check stall detection.

1. Battery unplugged. Fix a solid arm to the coupler. Clamp a padded block to the bench so the arm hits it after about
   a quarter turn BACKWARD.
2. Plug the battery in. Stand clear. Type: `{"id":8,"cmd":"jog","dir":-1,"ms":1500}`.
3. You should see: the arm hits the block, and within a fraction of a second the motor stops with
   `FAULT` `OVERCURRENT` "wiper over 3.0 A" (the jog trip), or `STALL` followed by a `{"evt":"STALL",...}` line, or
   `ANGLE_SENSOR` (no cam edge). Any of them is a correct stop.
4. `{"id":9,"cmd":"status"}` shows `peak_a`. Write it down. `{"id":10,"cmd":"clear"}`. Battery unplugged before you
   remove the arm.

#### Step 8: stop and estop

- Type: `{"id":11,"cmd":"jog","dir":-1,"ms":1500}`, then at once `{"id":12,"cmd":"stop"}`.
- You should see: the motor stops at once. `{"evt":"ABORTED",...,"what":"JOG","why":"stop"}`.
- Same again with `{"id":13,"cmd":"estop"}`: `ABORTED` with `"why":"estop"`.
- If the motor keeps running: unplug the battery. Report it.

#### Step 9: brownout (optional)

This needs the battery below 12 V (check `vbat`). It raises the low-battery level for a moment so a normal battery
looks low.

1. Type: `{"id":14,"cmd":"set","key":"vbat_low","val":12}`
2. Type: `{"id":15,"cmd":"jog","dir":-1,"ms":1500}`
3. You should see: after about 0.3 s the motor stops with `FAULT` `BROWNOUT` "battery sagged under load".
4. **Set it back first** (it is saved in flash): `{"id":16,"cmd":"set","key":"vbat_low","val":9.9}`. Check with
   `{"id":17,"cmd":"get","key":"vbat_low"}`.
5. Then `{"id":18,"cmd":"clear"}`. (Clearing before you set it back gives `STILL_PRESENT`.)

#### Done

Battery unplugged. Write down: which way BACKWARD turns (CW or CCW from the shaft end), the coast time, the `peak_a`
values, anything odd. Then build the base and go on with CALIBRATION.md.


## 11.2 Dart

The dart bench tests are in section 6 (`firmware/dart/BENCH_TEST.md` and the dart build order, steps 6, 7 and 11).
Foot check: key 4 turns the foot auger clockwise seen from the motor end, looking toward the tip.

# 12. First tests, bench to field


*From `docs/build/TEST_PLAN.md`:*

## First tests: bench to field (D51 MVP base)

D51 (base/spec/D51.md): one wiper motor. FORWARD cocks and fires, BACKWARD reels (spincast reel). The rail is fixed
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

Print the drag disc, the pickup pin, the rotor and the gear stub first (small). Check: the pin slides freely in the
rotor's radial hole; the drag disc's three fingers grip the spool boss with a light drag (it turns by hand and stays
where it is put); the stub's rib enters a CSK20PP inner keyway and its D flat fits the left cheek's D hole (print
the rail mid piece's cheek region first if unsure). Break three spare shear pins on a torque arm (MEASURE_LIST G14).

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

1. Reel by hand first: turn the rotor in the wind sense: the pickup pin comes out 3 mm; back: it goes flush
   (MEASURE_LIST G16).
2. Jog BACKWARD 2 s: the rotor turns, the pin is out, the launch train does not move (sprag #1 freewheels, the
   backstop holds the big gear). Jog FORWARD 1 s: the pin goes in.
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

Never fire without the tether. Make the dummy: spare v35 hull halves, nose and tail taped shut with sand or nuts to
250 g. Thread the line as in the assembly step "Thread the line" and tie it through the two tail holes. Measure the
peel force first (MEASURE_LIST G15).

1. Load the dummy (SW_SEATED closed), `cock` (cock and take-up), fire. Walk out only after the approach checklist
   (build guide section 2).
2. Film it side-on in slow motion with a tape in view (G5). Measure the range from the ground point under the rail
   pivot (G6): the physics says about 6.4 m with a 0.8 N peel, 7.2 m with 0.5 N.
3. Check the line paid out with no loops and peeled cleanly off the spool front (no tangles at the eye).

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

The real dart (v35), built and tested to its run sheet. Moist loam.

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

D51 range and motor note (physics, base/physics/d51.py)

Dart KEDGE v35, 249.6 g. 3 Century C-243 springs, 18.1 J stored. Muzzle 9.41 m/s at 34 deg with the line taut (take-up) and the 0.8 N spincast peel.

Range (m) from the ground point under the rail pivot, level ground:
pitch | 0.3 N | 0.5 N | 0.8 N | 1 N
26 | 7.18 | 6.74 | 6.13 | 5.76
28 | 7.39 | 6.90 | 6.24 | 5.84
30 | 7.56 | 7.04 | 6.32 | 5.89
32 | 7.71 | 7.14 | 6.37 | 5.91
34 | 7.81 | 7.20 | 6.38 | 5.90
36 | 7.89 | 7.24 | 6.37 | 5.86
38 | 7.92 | 7.24 | 6.33 | 5.80
40 | 7.93 | 7.21 | 6.27 | 5.72
42 | 7.90 | 7.15 | 6.17 | 5.61

Best angle per peel: 0.3 N: 7.93 m at 40 deg; 0.5 N: 7.24 m at 38 deg; 0.8 N: 6.38 m at 34 deg; 1.0 N: 5.91 m at 32 deg.
At the fixed 34 deg: 6.38 m at 0.8 N (flight 1.02 s, apex 1.66 m). The range curve is flat near the best angle: 34 deg is within 1 percent of the best angle for every peel from 0.3 to 1 N. Measure the peel (pull the line off the full spool with the luggage scale) and refit.

Cock: 4.36 N m at the cock stop (395 deg), 4.6 N m at full draw: about 6.29 to 6.56 A (trip 8 A). The coupler shear pin slips at 7 N m (1.52 x the full-draw torque, 9.2 A); the wiper stalls near 15 N m.
Springs: 3 x Century C-243, 18.1 J. The dart accelerates at up to 34.9 g on the carriage (43.7 ms stroke, 120.3 N at full draw). Carriage stop: 3.9 J kinetic (88 g) + 0.61 J spring pull over the travel = 4.5 J of the 5.48 J the stop units take (82 percent; peak 396.7 N, leaves 37.7 MPa).
Reel: rotor 1.25 x wiper, line 0.082 to 0.124 m/s at free speed. A 40 N tow at the dart needs 2.55 N m (4.31 A) with a full spool, 1.7 N m empty. The shear pin (7 N m) slips at 109.8 N (full) to 164.6 N (empty) at the dart.
Tension law for the firmware: T_dart = 14.3 x (21 / r_pack) x (I - I_free) - 1.5 N.

Tow push on the carriage over the lip roller at 34 deg (spring preload 29.9 N): dart 0.5 m: 43.5 N at 50 N, 34.8 N at 40 N, the carriage stays on its stop up to 34.4 N; dart 1 m: 27.7 N at 50 N, 22.1 N at 40 N, the carriage stays on its stop up to 54.0 N; dart 1.5 m: 21.1 N at 50 N, 16.9 N at 40 N, the carriage stays on its stop up to 71.0 N; dart 2 m: 17.7 N at 50 N, 14.2 N at 40 N, the carriage stays on its stop up to 84.4 N; dart 3 m: 14.4 N at 50 N, 11.6 N at 40 N, the carriage stays on its stop up to 103.5 N; dart 4.5 m: 12.4 N at 50 N, 9.9 N at 40 N, the carriage stays on its stop up to 121.0 N. The in-line reel puts no load on the carriage between the eye and the pusher hole; only the line's turn over the lip roller at the carriage front pushes it, which is the fixed rail and the dart on the ground, not the reel. Cap the tow by line out: the stop-holding tension (with a 0.8 margin) falls below 40 N inside 0.9 m and below 50 N inside 1.2 m of dart distance.

Short cock: 20 mm slack goes taut at 3.38 m/s, momentum flux 0.007 N, loop impulse 4.1e-05 N s; 36 mm slack goes taut at 4.47 m/s, momentum flux 0.012 N, loop impulse 9.7e-05 N s; 45 mm slack goes taut at 4.96 m/s, momentum flux 0.015 N, loop impulse 0.000134 N s. The spool does not turn, so the line only starts to peel (0.8 N): no snatch on the line or the dart and no range change. The loop hangs up to about 30 mm under the line between the eye and the cocked yoke, over the rail block, and pulls straight in the first 20 to 45 mm of the shot.


# 13. Troubleshooting

First move for any problem: send `stop` (or `estop`, the same in D51); if anything still moves, pull lead #2's XT60
(section 2, Stopping). Then read the `fault` field in telemetry and `status` (`why`). Fault codes and refusals:
`firmware/base/PROTOCOL.md` section 6.

## Base

| Symptom | Likely cause | Fix |
|---|---|---|
| No reply from the base on the Jetson | Charge-only USB cable; cable in the UART port; wrong serial device | Data cable in the port marked USB. On the Jetson, `ls -l /dev/grappstar-base` must show a link to ttyACM0 (jetson/README.md section 4) |
| ESP32 resets when the wiper starts | Ground or USB power dip | Check the ESP32 GND wire to the BTS7960 GND; short USB cable; report BROWNOUT faults |
| Wiper does nothing, no fault | R_EN / L_EN not wired, 20 A fuse blown | Battery unplugged, check the fuse and the two enable wires |
| Wiper turns one way only | RPWM or LPWM loose | Re-seat the Dupont jumper |
| 20 A fuse blows | Stall into a hard stop, short on the wiper leads | Find the bind by turning by hand; never fit a bigger fuse |
| Wiper runs but nothing turns, after a jam | The coupler shear pin broke (the torque limiter, about 7 N m, decisions D26 and D51i) | Battery unplugged. Find and clear the jam first. Push the pieces of the old pin out of the coupler with a 3 mm rod, push a spare printed pin in until flush, then jog gently. Never replace it with a metal pin: it protects the printed gears |
| Fault STALL or OVERCURRENT | Something binds, springs stronger than planned, a bevel set too deep | Battery unplugged, turn the train by hand, find the tight spot (the bevel pair needs a hair of backlash); redo the spring measurement |
| Fault ANGLE_SENSOR | SW_INDEX does not see the coupler cam (contact gap, loose block) | Battery unplugged, ESP32 on USB only: turn the wiper shaft by hand and watch `I` in `sw` close 6 times per turn; reset the contact gap (MEASURE_LIST G12) |
| Fault SWITCH_DISAGREE | SW_HOME does not match the count (contact gap, the carriage off its stop) | Look at the carriage. At rest and home: `cal` `rest`. Re-set the SW_HOME gap if it chatters |
| `cock` refused NOT_SEATED | The dart tail is not on the pusher, or SW_SEATED gap | Seat the dart; check `S` in `sw`; bench only: `set require_seated false` |
| `fire` refused NOT_READY | The take-up did not finish | Send `cock` again (it only runs what is missing) |
| `LIMIT` with `why` "carriage pushed off its stop" during a close tow | The line turns over the lip roller and pushes the carriage back (the dart is near and low, decision D51d) | Expected inside about 1.6 m at 40 N: tow with a lower `max_n`, or drive the rover closer first |
| The line catches or frays at the eye | A rough eye mouth, or a knot at the eye | Smooth the eye mouths with fine paper; no knots between the spool and the dart tail |
| The pickup pin does not come out when reeling | The drag disc fingers too loose, or the pin binds | Turn the rotor by hand in the wind sense (clockwise seen from the front): the pin must come out 3 mm. A loose disc: reprint it; a stiff pin: ease the guide |
| Base cocked and it must be emptied | D51 cannot de-cock (the backstop) | Fire it, tether tied on, area clear. If it cannot fire, the manual unload in section 2 (battery out, one spring at a time with a hook tool). Never hand-release the carriage |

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
| A motor turns the wrong way | Leads reversed | Loop plug out, swap that motor's two thin input wires at its driver (section 6, "Reverse a motor"); only if just one drill is wrong, swap that drill's motor leads |
| Current trip during anchoring | Stall on a stone, or the trip set too low | Re-measure stall currents (section 14 F3) and update the tuning |
| INA219 or BNO085 not found | I2C wiring | `z` key scans; SDA and SCL must not be swapped |

# 14. Measure list


*From `docs/build/MEASURE_LIST.md`:*

## What to measure or confirm (D51 MVP base)

D51 (8 Dec 2026) is the fire-and-reel MVP: one wiper motor, the direction picks cock or reel, a spincast reel, the
rail fixed at 34 deg (base/spec/D51.md). Everything that only the old selector drum, aim train, capstan reel, AS5600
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
| G15 Spincast peel force (new, D51) | Spool full, pin IN (last wiper run FORWARD). Pull the line straight out of the eye with the luggage scale or hanging weights: note the steady pull. The range model uses 0.8 N (4.3 m at 34 deg); 0.5 N gives about 4.9 m, 0.3 N about 5.3 m | physics (range note), nothing to print |
| G16 Pickup pin action (new, D51) | By hand: turning the rotor in the wind sense the pin comes out 3 mm within about 30 deg; turning back it goes flush. The drag disc must turn with a light drag (if it slips too easily the pin does not move: print the disc again with the finger bump 0.1 mm bigger) | drag disc reprint |
| G17 Cock and fire angles (new, D51) | No springs, by hand then powered: SW_HOME must open about 9 wiper deg after the start (1.5 index bumps), the release must come at about 432.7 deg (7.2 bumps), the rest at 553.8. Report the counts | firmware `D51.shot` |
| G9 Line tension per amp (D51) | Line end tied to a luggage scale on a post, about 2 m out. Reel (BACKWARD) at low duty, stop at about 10, 20 and 30 N, read `amps`; also note the spool fill (line out). Fit `k_n_per_a` and `offset_n` of T = k x (21 / r_pack) x (I - I_free) + offset. Start values 14.3 and -1.5 (compact in-line reel, D51h) | firmware `D51.tension` |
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


params.py version: `1.6.0-D51`.

| params.py name | State | Who fixes it |
|---|---|---|
| WIPER | assumed, not measured yet | MEASURE_LIST |
| SPRING | assumed, not measured yet | MEASURE_LIST |


# 15. Sources and appendices

This guide is built by `docs/build/make_guide.py` from the files below. A "NOT YET" row is a section that still
shows a placeholder; re-run the script after it lands.


| Source | Written by | In the repo |
|---|---|---|
| `base/spec/BASE_SPEC.md` | coordinator | yes |
| `base/pack` | cad-infra (print pack) | yes |
| `base/out` | cad-infra (assembly pipeline) | yes |
| `base/spec/D51.md` | coordinator (D51 MVP spec) | yes |
| `base/out/d51/guide.pdf` | cad (D51 build sheet) | yes |
| `base/out/d51/pack/PRINT_SHEET.md` | cad (D51 print sheet) | yes |
| `base/out/d51/BOM.md` | cad (D51 bill of materials) | yes |
| `base/out/d51/physics/d51_physics.json` | physics (D51) | yes |
| `base/pack/fit_coupon/COUPON.md` | cad-infra (base fit coupon) | yes |
| `base/pack/coupons/COUPON_TEST.md` | cad-infra (risk coupons) | yes |
| `kedge/pack_v30/KEDGE_v30_run_sheet.pdf` | dart v30 pack (done) | yes |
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
the dart run sheet (follow section 6 of this guide for the dart pin map).

Printable one-pagers next to this guide: `docs/build/FIRST_DAY.md`, `Wiring_Cheat_Sheet_Base.pdf`,
`Wiring_Cheat_Sheet_Dart.pdf`, `Commands_Cheat_Sheet.pdf`, `MEASURE_RESULTS.pdf` (fill-in).

Other documents in the repo: `kedge/pack_v30/KEDGE_v30_engineering_report.pdf` (dart physics and loads),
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
| Eye | The hole in the reel's nose cone the line passes through, on the line's own axis |
| In line | The D51 reel layout: the spool's axis is the line's axis, so the line runs straight from the eye to the dart (decision D51g) |
| Lane | The d10 shaft beside the rail that carries the reel drive from the bevel pair to the gears behind the reel |
| Fuse | Thin link that melts and cuts the power if the current is far too high |
| Heat-set insert | Brass M3 thread pressed into a printed hole with a hot soldering iron |
| Hole compensation | Bambu Studio setting that makes printed holes slightly bigger or smaller |
| IS | The BTS7960's current-sense output, read by the ESP32 to know the wiper current |
| Jam nut | A second nut tightened against the first so a screw cannot turn |
| JSON line | One command or reply as text in curly brackets, for example `{"cmd":"ping"}` |
| Module (m1.5, m2) | Gear tooth size: pitch diameter = module x number of teeth |
| N20 | Small 12 mm gearmotor (the dart's motors; the D51 base has none) |
| Pickup pin | The pin on the spincast rotor: out when winding (it carries the line round the spool), in when unwinding (the line peels off freely) |
| PPA-CF | Strong carbon-filled nylon filament, for loaded gears and keyed shafts |
| Printed contact | A switch made from an M3 screw head touching an M3 nut |
| pty | A pretend serial port on the Jetson, used by the fake base for tests |
| Pull-down / pull-up | A resistor that holds a pin low (or high) when nothing else drives it |
| Self-tapper | A screw that cuts its own thread into plastic |
| SHCS | Socket head cap screw (hex key head), ISO 4762 |
| Shear pin | A printed pin that breaks on purpose to protect the gears from the wiper's full torque |
| Spincast reel | A reel whose spool never turns: a rotor with a pickup pin lays the line on, and the line peels off the spool's front end |
| SW_INDEX | The printed contact on the coupler's 6-bump cam: the firmware counts its edges for the wiper angle |
| Take-up | The short backward run after each cock step that winds in the slack that step made (the cock is 16 steps of 25 deg, decision D51j), so the line is never more than 14 mm loose and straight at the shot |
| Telemetry | The status line the base sends 10 times a second (`tel`) |
| Tether | The Dyneema line between the base and the dart |
| VTX | The dart's video transmitter (5.8 GHz). Never power it without its antenna |
| XT60 | The yellow battery plug used on the LiPo and its leads |
