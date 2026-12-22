# First tests: bench to field (D51 MVP base)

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

## Stage 0. Fit checks (before the big prints)

Print the winch collar, the drum shaft and the gear stub first. Check: the collar screws along the shaft's screw by
hand with no tight spot and no more than about 0.5 mm of rock; the stub's rib enters a CSK20PP inner keyway and its D
flat fits the left cheek's D hole (print the rail mid piece's cheek region first if unsure). Break three spare shear pins on a torque arm (MEASURE_LIST G14).

Pass: every fit as described. If it fails: tell a Claude session which fit and by how much; reprint only that part.

## Stage 1. Power-on (motor disconnected)

SYSTEM_ELECTRICAL.md section 4, the first power-on sequence, without the N20, DRV8833 #3 and MP1584 #2 steps (D51
has none). Wiper leads disconnected from the BTS7960.

Pass: no beeps on the short check, the Jetson boots, `ping` replies, `vbat` within 0.3 V of the meter, no fault.

## Stage 2. The wiper alone, out of the base

Battery unplugged. Wiper on BTS7960 M+ / M-, clamped to the bench. Battery in.

1. Jog FORWARD (RPWM) for 300 ms, then BACKWARD. Mark with a pen arrow which way the shaft turns FORWARD. Once
   assembled, a short forward jog must draw the carriage BACK (cock); if it moves the wrong way, swap the wiper
   leads at M+ / M- (battery unplugged).
2. Current-sense calibration (MEASURE_LIST G1), then watch `amps` in a 1.5 s jog: about 1 to 2 A free.

Pass: the wiper turns both ways and stops when the jog ends.

## Stage 3. Contacts alone

Touch SW_HOME, SW_SEATED and SW_INDEX closed with a finger: each entry in `sw` changes and changes back. On the
built base, turn the wiper one turn with short jogs: SW_INDEX closes 6 times (MEASURE_LIST G12).

## Stage 4. Base assembled, dry cycles, NO springs, no line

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

## Stage 5. Springs on, no dart

Fit all three springs (the centre one over the dart path last). Rail pointing at a clear area. The firmware's `require_seated false` for this stage only.

1. Cock and fire once. Look at every part of the launch train after the shot.
2. Five more shots. Check the stop flexures, the carriage, the rack teeth and the big gear's last tooth each time.
3. Watch `amps` while cocking: the physics expects about 6.3 A at the cock stop (trip 8 A).

Pass: nothing cracks or loosens over 6 shots, the cock current peaks under 8 A. If it fails: cracks at the stops:
stop and report. STALL while cocking: the springs are stronger than planned (MEASURE_LIST B2) or something binds.
Then set `require_seated` true again (or power-cycle) before stage 6.

## Stage 6. Dummy dart WITH the tether, first shots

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

## Stage 7. Reel and reload with the dummy

| Step | Send | Wait for |
|---|---|---|
| after the shot | `set` line_m to the measured distance | reply |
| reel in | `reel` until stop, then `stop` when line_m reads about 1.5 | stopped |
| final approach | `retrieve` (slow, BACKWARD) | `SEATED`: the dummy came over the lip roller, onto the cradle, tail first to the pusher |
| next shot | `cock`, then fire | `FIRED` |

Pass: 5 full cycles: the pin catches the line every time, the line lays on the spool without falling off the rear
flange, the dummy seats, the next shot pays out cleanly. If it fails: `DART_STUCK`: the dummy snagged (clear it by
hand after the approach checklist). The line falls behind the spool: check the skirt over the front flange.

## Stage 7b. Bench tow (before the first field tow)

Rover chocked, the line end tied to the luggage scale on a post at least 5 m away; everyone beside the line,
glasses on. Free current and tension calibrated (MEASURE_LIST G9).

1. First pull: `reel` with `max_n` 30, then the real one with `max_n` 40 (the first-tows limit).
2. Read the scale when the base holds: 35 to 45 N. Feel the cover eye after the pull: warm is fine, soft or marked
   is not (the line turns 39 deg in the eye inside the reel; outside it runs straight, D51g).
3. Watch the carriage: it must stay on its stop (the line over the lip roller pushes it back by about 12 to 15 N,
   the springs hold it with 19.9 N).

Pass: holds at 35 to 45 N, the carriage stays home, the eye is unmarked. To slacken: the worm holds the line;
`retrieve` and `reel` only wind in, so walk the scale end slowly toward the base, standing beside the line.

## Stage 8. The anchor in soil

The real dart (v37), built and tested to its run sheet. Moist loam.

1. Place the dart on the soil by hand, tether tied, line slack. Send `/auto` from the operator page.
2. When ANCHORED: standing beside the line, pull by hand with the luggage scale up to 50 N or until it moves (G7).
3. Tow limit: the hand result minus 10 N, never above 40 N for the first field tows (firmware cap 50 N). Rover
   chocked, everyone beside the line: `reel` with your `max_n`.
4. `stop`, then release the dart (operator page): drills out, pods up. Then reel in and `retrieve` as stage 7.

Pass: anchors, holds at least 20 N in loam, the base stops at its limit, the dart releases and comes home seated.

## Stage 9. Full mission

From the operator page: preflight, point the rover at the target (the rail is fixed at 34 deg: range is set by the
rover's distance, about 4 m), confirm the fire prompt (the base cocks, takes up the slack and fires), flight video,
landing verdict, anchor, tow, release, reel home and seat.

Pass: the whole sequence runs with only the expected confirmations, the dart lands within 2 m of the target,
anchors, the rover is pulled toward it, the dart releases and is reeled home seated. If it fails: note the step and
the fault code (`mission.jsonl`), then repeat the stage where that step was first tested.
