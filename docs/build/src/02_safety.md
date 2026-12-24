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
  LiPo bag or metal box, away from heat (never in a hot car). **Hot, hissing, smelling, smoking or getting bigger: do not touch it, do not carry it, everybody out, door closed, 000.** Only a pack
  that is found puffed or dented **and cold** goes outside on concrete, then to battery recycling. Never puncture or short one.
- 18350 cells: never let both cells touch metal at the same time. Charge out of the dart in the XTAR MC2, or through
  the tail balance socket with the loop plug out: on the B6 choose Li-ion (LiIo) 2S balance, 1.0 A or less (not the
  LiPo 3S program). Step by step: `docs/build/ELECTRONICS_BUILD.pdf` section 4.10, and the `BATTERY_CARD.pdf` in `docs/safety`. Check each cell's
  direction against the marks in the cell bay and meter the pack before the loop plug goes in: **7.4 to 8.4 V. Under 7.4 V: charge first.** (All battery numbers: one table, section 4.1 there.) Look the cells over after a hard landing; a dented cell is scrapped.
- The dart's loop plug (2 pins) never goes into the charge socket (3 pins): that shorts a bare cell, and no fuse is in that path. Use it only in its
  printed key. With the key out, a cap sits on the charge socket.
- Setting a buck on the live LiPo (dart step 3, base WIRING Part A): use clip leads or insulate every free lead end
  first, so nothing loose can touch.
- The dart's DRV8833 motor supply (VM) never goes to the rover LiPo.
- The dart VTX must have its antenna on before it is powered.

## Mechanical

- The wiper motor is strong and holds by itself when it is off. Hands out of the gears, the winch and the rail
  while the battery is plugged in. The main shaft, the hand crank end and the winch gears turn whenever the motor turns and have no
  guard: keep fingers and loose clothing away, and take the hand crank off before the battery goes in.
- **Stopping (the same everywhere), in this order:**
  1. Send `estop` or `stop` (both stop the motor).
  2. Anything still moves: pull lead #2's XT60. The wiper loses power, the Jetson stays up. Keep that plug within arm's reach whenever the
     base is powered: it is the physical kill switch.
  3. Only then the main battery plug.
- **Cutting power freezes stored energy, it does not release it.** The wiper worm self-locks and the big gear has a
  backstop, so a drawn spring and a line under tension stay loaded with the power off. The dart has its own battery.
- **A drawn launcher cannot be let down again.** A one-way bearing stops the big gear turning back, so it is emptied only by
  firing it, tether tied on, area clear. Count it as loaded from the moment `cock` is sent, and as able to go off by itself while
  it is being drawn: a wrong setting or a worn part could let go early. So clear the area before `cock`, not before `fire`. If the firmware cannot fire (a fault you cannot clear): yellow plug out (the gears
  hold the springs where they are), nobody touches anything, then with the adult the steps in section 5 under **"It is drawn and the motor does not
  run any more"** (they are on the sheet of base stage 5 too). They say when the red bar goes in, when the bits of filament come out and when the crank may be used. Never take a spring off a drawn launcher.
- **Before you walk up to the base or the dart** (to measure a range, fetch the dart, or touch anything): `stop`;
  lead #2 out; telemetry shows `phase` `REST` and `H` (SW_HOME) closed in `sw`; the line is slack (no tension); the
  dart reads IDLE on the operator page, or its loop plug is out.
  A look at the line of a drawn launcher: from 2 m away, at the side and behind the front end, or with the zoom of a phone.
- The launch springs store energy. Cocked carriage = loaded. Never put a hand in front of the rail or the carriage.
  There is no guard over the springs: the free zone is 20 m long and 10 m wide (15 m only in front of a solid end, see the test day card), and nobody is in it while the launcher is drawn, except the one person at the hand crank, with a thick board between the springs and the face, look at the loops of all springs every
  session, draw only as part of a shot. The springs are pulled close to their rated load at full draw (34 N of 38 N): a spring that stays
  longer than the others is thrown away. **`stop` and the yellow plug (lead #2) out, then the red safety bar in, only then a hand comes near a drawn sled.** It goes in from
  the left through both walls of the rail, into the window just in front of the sled's cross piece (there are two windows: never one behind it).
  No window is free in front of it: nobody goes near. Out again before `fire`. Nobody in front, also not with the bar in: it stops the sled, not the dart.
- **Never shoot an empty launcher with springs on.** Without a dart the rubber bumpers at the front would have to take 530 to 870 N; they are made for
  559 N. The base refuses it, but look yourself: dart or dummy in, tied to the line.
- **Line under tension:** the motor's gearbox holds the line, also with the power off. During any pull (hand test or tow) stand beside or behind the rover, never in line
  with the dart, glasses on. To slacken it, release the dart or drive the rover toward the dart.
  Calibrate the pull (firmware/base/CALIBRATION.md section 4) before any tow. The first real pull is on a strong post with the luggage scale in the rope, never on the dart, nobody in line with the rope: only the program keeps the pull low, the motor could pull several times as hard.
- Chock or brake the rover during every shot and every pull test. When the rover itself is to be pulled: wheels free and turning slowly, tipping test done before (`docs/rover/MOUNTING_SHEET.pdf`), one person watches the rear wheels. Strap the LiPo down under a cover on the rover.
- **Picking up a landed dart:** send dart STOP, check it reads IDLE (an armed dart can start anchoring when moved),
  then pull its loop plug before you touch it.
- The dart is about 255 g and leaves the rail at about 7 m/s with three springs. The safety papers reckon with 8 m/s, to be on the safe side: about 8 J, with sharp
  augers: enough to blind an eye. Safety glasses are for splinters, they do not stop the dart. Only distance does. From the first spring test on: safety glasses on, nobody in front of the rail or within 5 m to either side of the flight path,
  and the area in front clear for 20 m (15 m only in front of a solid end; it flies about 5 m, at most 7, and can bounce on).
- Before every shot: look along the rail, call "firing" out loud, keep hands off the rail and carriage.
- Treat the base as LOADED unless telemetry shows `phase` `REST` AND `H` (SW_HOME) closed in `sw`. Unknown
  (`cock_deg` null while not at rest) counts as loaded.
- **Never fire with the motor without the tether tied on**, dummy or real. The tether keeps it nose first; without it the
  dart can tumble or come down tail first. The only shots without it are the dummy shots with the hand crank (base stage 4).
- The drills are sharp and turn with force. Hold the dart by the body, never near an arm or the leg.
- Soldering: iron on its stand, fan on for fumes, 3 s at most per joint near PLA. Heat gun on low, no lighter near PLA.
