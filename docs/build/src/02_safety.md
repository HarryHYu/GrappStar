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
