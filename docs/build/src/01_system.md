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

@ballistics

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
