# Hazard analysis: launcher, rope and dart, from the printer to the shelf

For an engineer, a parent, a teacher or an ethics board. State of 24 December 2026: launcher D65, base program 3.0.8, dart v37. **Every number is calculated or simulated. Nothing of this version has been fired, pulled or tested on soil.** The one page papers for the day itself are `RISK_ASSESSMENT`, `TEST_DAY_CARD_HAND`, `TEST_DAY_CARD_MOTOR`, `EMERGENCY_CARD` and `BATTERY_CARD`. For the small tests without springs: `SMALL_TESTS_CARD` and part 3b.

## 1. What must be done before the first spring goes on

Points 1 to 4 and 7 stand in the building sheets since 23 December. Doing them is still open.

1. **MUST. A string on the yellow plug (XT60) in the motor's battery wire, 3 m or longer.** (Older papers call it the fuse plug, because the 20 A fuse is in the same wire. The fuse itself sits inside the box.) One fault in the motor driver or its wire turns the motor forward, and a drawn launcher then shoots in about 1 to 2 seconds. The program cannot stop that (part 4). Tie the half that comes from the battery to the deck, tie the string to the other half, leave that wire a little loose. Pull once with the springs off: the motor must stop.
2. **MUST. The 10 minute brake test.** In the launcher worked by hand only one one-way bearing holds the springs. `base/spec/REVIEW_D58.md` (line 238) calls its seat safety critical and asks for this test. One spring, dummy in, drawn to the first line, red bar in, everybody back, 10 minutes: the sled moves less than 1 mm.
3. **MUST. A board between the springs and the person at the crank.** The guard was left out (DECISIONS D51c, with "nobody within 1 m" as the reason), but the person at the hand crank sits within an arm's length, and the second spring is on that side. The springs are pulled to about 34 N each, the maker allows 38 N.
4. **MUST. The free zone.** The free zone is 20 m long and 10 m wide, on every ground. 15 m is enough only if a solid end closes it over the whole width: a brick wall, an earth bank or a closed wooden fence, at least 2 m high, with no window and nobody behind it. See part 5. (Until 24 December 2026 it said 15 m on grass. An older building sheet said 4 m of width.)
5. **MUST. The emergency card is filled in and printed.** Before this file no paper for the test day had an emergency number, first aid, a fire plan, or a rule for "it did not fly".
6. **MUST. Program base-3.0.8 or newer on the launcher's computer board**, and two rules for people: after any shot that the program did not report, STOP, plug out, go and look from behind before any new command; and nobody works alone at a drawn launcher. In base-3.0.4 one flickering or dead contact at the front could lead to an unwanted or an empty shot, and a second reviewer found more such ways in base-3.0.6 (part 4).
7. **SHOULD. A time limit and shade.** Nothing said how long it may stay drawn. PLA gets soft from about 55 to 60 C, a dark part in summer sun comes near that. Limit: 10 minutes, in the shade.
8. **DONE in the program (base-3.0.5, 23 December), still to be tested on the board: motor driver off when nothing runs.** Both enable wires go low 0.5 s after each stop and high again only for a run (BENCH_TEST step 10c). So one stuck input alone can no longer fire it; a driver that is broken inside still can, that is why the string stays a MUST. Still to do: measure the ohms from RPWM to GND and from LPWM to GND at the driver: open means fit 10 k there as well.

## 2. How much energy, and what it does to an eye

**These sums use springs that are too strong, on purpose.** On 23 December an independent check found that the springs should be weaker than the project thought: 14.8 J for three, not 18.1 J, and 7.3 m/s, not 8.2. But nobody has weighed them. So this file keeps the stronger ones, and the free zone stays as it is.

<!-- widths 26 30 44 -->
| What | Energy | Compared with |
|---|---|---|
| Three springs, drawn | 18.1 J (6.0 J each) | the dart gets about half, the rest goes into the sled, the drum and friction |
| Dart in the air, 255 g | 2.3 J, 5.9 J, 8.5 J with 1, 2, 3 springs (4.2, 6.8, 8.2 m/s) | hard toy darts: 0.08 J at most without a soft tip (ISO 8124-1). So even ONE spring is 28 times that |
| The same on a small spot, 12 mm across | 20, 52, 75 kJ for each square metre | half of all eyes hurt at: scratched cornea 1.5, blood inside the eye 20, burst eye 24 (Duma 2005). On its whole soft front the dart brings only 0.8 to 3. The drill tips are sharp: for them no blunt value holds |
| Test of safety glasses | medium (I or F) 0.9 J, high (V or B) 6.4 J: a 6 mm steel ball at 45 and 120 m/s | **less than the dart's 8.5 J, and with a ball, not a drill tip.** Glasses are for splinters and bits of spring |
| Sled at the front stop | 1.3, 3.4, 4.9 J | with a dart in: 209 to 561 N on the bumpers. Empty with 3 springs: up to 870 N, they are made for 559 N |
| Red bar, yoke 3 to 31 mm behind it | 0.4 to 3.7 J when the gears let go | the bar stops the sled, the dart still leaves with 1.2 to 3.9 m/s and lands 0.3 to 1.9 m ahead |
| Rope, 9 m of 1 mm braid, 50 N | about 0.6 J | the dart comes back with about 2 m/s when it lets go, sharp tips and all. At 200 N (only the filament pins stop it): about 10 J, as fast as a shot |

An older text compared the dart with a hard-thrown cricket ball. That was wrong and made it sound harmless: a 160 g ball with 8 J flies at only 10 m/s. The right words are "enough to blind an eye".

## 3. Step by step

L = how likely, B = how bad, both 1 to 5, scale as in `RISK_ASSESSMENT`. "Now" is with today's papers, "then" with the last column done. The scores are judgement, not measurement.

<!-- widths 9 23 7 27 26 7 -->
| Step | What can hurt whom | Now L x B | What prevents it today (file) | Missing, and what to do | Then L x B |
|---|---|---|---|---|---|
| Print | hot bed and nozzle, splinters when the brim comes off, fumes in a small room, dust when PPA-CF is filed (carbon fibre): the builder | 3 x 2 = 6 | fresh air, dust mask when sanding (`04_printing.md` line 20) | glasses for brims, plate cold first (SHOULD) | 2 x 2 = 4 |
| Solder, inserts | 350 C iron, fumes, clipped wire in the eye | 4 x 2 = 8 | stand, fan, 3 s rule, glasses when clipping (`ELECTRONICS_BUILD` 112) | burn rule: 20 minutes of water. Wash hands after leaded solder (SHOULD) | 2 x 2 = 4 |
| Build, springs off | screwdriver slip, gears squeeze a finger, sled slides back by itself | 3 x 2 = 6 | battery out, tape or second person holds the sled | nothing | 3 x 2 = 6 |
| Springs on and off | spring slips out of the pliers, hits an eye | 3 x 3 = 9 | only with the sled at the front, glasses, glove, screwed pins, line loop | adult beside, everybody else 2 m away (SHOULD) | 2 x 3 = 6 |
| Charge | fire, poisonous smoke: everybody in the house | 2 x 4 = 8 | balance program, tile, never alone, never at night (`02_safety`) | not in the way out, smoke alarm, "do not fight it, 000": `BATTERY_CARD` (MUST) | 1 x 4 = 4 |
| Battery in | short: wire burns, over 100 A | 3 x 3 = 9 | fuses 20 A and 10 A, beep check, order of plugs | rings and watch off, tape on loose ends (SHOULD) | 2 x 2 = 4 |
| Draw by hand | brake slips or a tooth goes: sled and dart fly while a hand is at the crank | 3 x 4 = 12 | first line and red bar, front clear, crank only pushed down | 10 minute brake test; board; one spring first (MUST) | 1 x 4 = 4 |
| Draw by hand | spring breaks beside the person at the crank | 3 x 3 = 9 | line loop in each spring, glasses | board or box side between them (MUST) | 2 x 3 = 6 |
| Draw by motor | lets go during the draw: wrong spring number or wrong current value set | 2 x 4 = 8 | front clear before `cock`; 24 small steps, limits, watchdog | say "it may go off by itself" on the card. Set and read back the spring number each session (MUST) | 1 x 4 = 4 |
| Brake test finds a bad brake | the sled has crept onto the red bar and only the bar holds the springs. Calculated: 18, 37 or 55 N of pull on the bar are enough (1, 2, 3 springs), then it flies with a hand beside it | 3 x 4 = 12 | nothing until 24 December: the sheet said "shoot the dummy", so the bar came out first | "never pull the bar out first": push the crank until the yoke comes off the bar, keep pushing, then the bar out (BOOK_3, hand card) (MUST) | 1 x 4 = 4 |
| No shot, the sled hangs on the line | the winch collar is jammed (dry or sandy grease), the drum does not let go of the line. The screen can say `READY`. The next hand at the filament or the crank releases it | 3 x 4 = 12 | drum check with a jog of 800 ms before the first draw and after every pull | no button any more. One adult, finger on the line from behind. Hard: red bar out first (the yoke leans on it: never pull it, never cut, ask for help), then cut the line from behind, it shoots at that moment (motor sheet, emergency card box 4 B). The program must refuse `cock` after a shot it has not seen (open) (MUST) | 1 x 4 = 4 |
| Emergency shot by hand crank, motor side on | the drum is still coupled in 53 to 74 of 100 stops, the line then throws gears and crank round: fingers of the adult | 3 x 3 = 9 | nothing until 24 December | small gear a quarter turn first, never past its stop, then never bring the handle up again (motor sheet, steps 6 to 9) (MUST) | 1 x 3 = 3 |
| Loaded, waiting | motor driver fault turns it forward: shot in 1 to 2 s | 2 x 4 = 8 | yellow plug, "treat as loaded" | string on the plug; plug out BEFORE anybody walks up; driver off at rest (MUST) | 1 x 4 = 4 |
| Loaded, waiting | plastic creeps in the sun, brake seat gives | 2 x 4 = 8 | nothing in the papers | 10 minutes at most, shade (SHOULD) | 1 x 4 = 4 |
| Many shots one after the other | the motor gets hot: 5 shots about 33 degrees warmer, 10 without a rest up to about 70 (calculated, the motor is guessed). Plastic beside it gets soft, the motor burns out | 3 x 2 = 6 | "too hot to touch: stop" | after 5 shots with springs 30 minutes of rest, plug out (SHOULD) | 1 x 2 = 2 |
| Shot | somebody in the zone is hit | 2 x 4 = 8 | nobody in front, 20 m clear, adult | 10 m wide, a watcher at the way in, 3 m behind (MUST) | 1 x 4 = 4 |
| Shot | launcher jumps: rear 20, 47, 85 mm without weight | 3 x 2 = 6 | 2, 4, 6 kg on the deck or screws | nothing | 2 x 2 = 4 |
| It flew, the program does not say so | the front contact is dead: the next command could draw or shoot again, now empty | 2 x 4 = 8 | closed in base-3.0.5; `PROTOCOL` part 6 says "go and look" | STOP, plug out, look from behind, repair the contact, only then a new command. Two people (MUST) | 1 x 4 = 4 |
| No shot after "fire" | somebody walks up, then it flies: the shot comes 10 s, with one spring up to 2 minutes after the click | 3 x 4 = 12 | protocol says so (`PROTOCOL` 115), no paper for people does | nobody moves for 2 minutes, then STOP and plug out (MUST) | 1 x 4 = 4 |
| Shot without dart | front stop breaks, pieces fly | 2 x 3 = 6 | program refuses, papers say never | left contact lever free before each shot (is in the sheet) | 1 x 3 = 3 |
| Flight | dart tumbles, goes sideways, slides on a hard floor | 3 x 4 = 12 | rope keeps it straight (motor side only) | hand shots fly without a rope: 20 m on a hard floor, blanket box behind the target (MUST) | 1 x 4 = 4 |
| Landing | dart starts its drills when somebody lifts it | 3 x 3 = 9 | stop, then plug out, hold the body (`02_safety`) | nothing | 1 x 3 = 3 |
| Drilling | finger or hair at a drill or under the leg (sweeps 115 mm) | 3 x 3 = 9 | hold the body, stick to load a drill | hair back, glasses, never on a lap (SHOULD) | 1 x 3 = 3 |
| Pull | the anchor lets go without warning, dart and rope fly back. It can happen at ANY pull: calculated 20 to 60 N in settled moist loam only if the drills get in (open question), 3 to 14 N in dry sand, never tested. "Anchored" on the screen proves nothing | 4 x 3 = 12 | limit 40 N (only the program keeps it, worked out from the motor's current: the winch itself can reach about 150 N), beside or behind the rover, glasses | behind the rover is in line with it: stand 3 m to the SIDE of the rope. Pull slowly, first with the least pull (MUST) | 1 x 3 = 3 |
| Pull on a slope | the anchor lets go and the rover with the launcher (about 6 kg plus the rover) rolls back down on somebody | 3 x 3 = 9 | nothing in the papers | nobody below the rover, never a foot as a chock; first pulls on flat ground (MUST) | 1 x 3 = 3 |
| Pull by hand with a scale | rope cuts the hand, person falls back when it lets go | 3 x 2 = 6 | glove in the tool list | rope to the hook of the scale, never round a hand, feet apart (SHOULD) | 2 x 2 = 4 |
| Wind home | finger, hair, scarf or a loop of rope goes round the drum: the motor does not stop | 3 x 3 = 9 | hands out while the battery is in, loop check on the drum | hair, scarf and hood strings; 1 m away; string on the plug (MUST) | 1 x 3 = 3 |
| Store | child or visitor plays with it; springs stretch, bumpers creep | 2 x 4 = 8 | springs off "before you put the launcher away" | springs in another room, battery out, parts locked away while the registry has not answered (MUST) | 1 x 2 = 2 |
| Transport | goes off in a bag or a car; battery hit; people take it for a weapon | 2 x 4 = 8 | nothing in the papers | springs off, drills covered, battery in its bag, letter of the registry with it (MUST) | 1 x 3 = 3 |
| Evening, rain | trips over the rope, cannot see who is in front | 3 x 3 = 9 | nothing in the papers | daylight and dry only (MUST) | 1 x 2 = 2 |

## 3b. The small tests: hands, soil, sand and kitchen table

Added on 24 December 2026. None of these tests was in this file before. They need no springs and no launcher, and most are as harmless as gardening. **Three things are not small: pulls with 15 kg, digging where a cable may lie, and hours in the January sun.** Energies are calculated with guessed stretch of the cord (`docs/review/attack_small_tests`). The stop kilos stand only in `SMALL_TESTS_CARD`, where a program reads them out of the test sheets.

<!-- widths 11 28 7 21 26 7 -->
| Test | What can hurt whom | Now L x B | What prevents it today (sheet) | Missing, and what to do | Then L x B |
|---|---|---|---|---|---|
| Drill by hand (`drill_bite`) | the sharp point goes into the other hand, dirty. Sore fingers: up to 960 turns | 3 x 2 = 6 | other hand out of its way, 1 kg of push at most | glove on the other hand, two afternoons (SHOULD). Point in the skin: doctor about tetanus | 2 x 2 = 4 |
| Garden pulls (`anchor_tests`) | piece, cord or scale flies at a face. 3 m of cord at 15 kg hold 1.7 J in our 1 mm line, about 7 J in ordinary cord and 22 J in nylon. The dart brings 2.3 J with one spring | 2 x 4 = 8 | glasses, nobody in line, "not elastic, not fishing line" | nylon is not named. Our own line or a cord that passes the stretch test, towel over the cord, an adult for pulls over 5 kg (MUST) | 1 x 4 = 4 |
| Garden pulls | the piece lets go at 15 kg and the person falls backwards | 3 x 2 = 6 | feet apart, nothing behind, pull with the arms | do not lean, tools away (is in the sheet) | 2 x 2 = 4 |
| Garden, hammer and spade | thumb (3 to 5 J of a small hammer), foot | 3 x 2 = 6 | wood on top, closed shoes | hold the stick low, first taps gentle | 2 x 2 = 4 |
| Everything that goes into the ground, 4 to 20 cm deep | a wire to a shed or garden light, a gas or water pipe: the person who digs | 2 x 4 = 8 | "not where cables or pipes lie", but no sheet says how to find out | an adult gets the free plans first and shows the spot. Plans may leave out the lines inside the garden: 1 m away from any line between meter, house, shed, tap, lights (MUST) | 1 x 4 = 4 |
| Ten centimetre screw (`set_before`) | a snapped piece brings only about 0.1 J. Hair or a finger at the motor, bottle of 1.5 litres from 33 cm onto a foot (5 J) | 3 x 2 = 6 | glasses, stop kilos, fingers and hair away, a hand at the bottle | adult when the motor runs, closed shoes | 2 x 2 = 4 |
| Ten centimetre screw, 12 V | short in a lithium battery: burnt hand, fire | 2 x 3 = 6 | nothing: the sheet says only "12 V" | only through a fuse, plug out before a hand goes to the screw (MUST) | 1 x 3 = 3 |
| Sand, stuck cart (`which_ground`) | 15 kg on a cord, as in the garden, 5 to 15 times | 2 x 4 = 8 | adult, glasses, nobody in line, cord never round a hand | the same cord rule and towel (MUST) | 1 x 4 = 4 |
| Sand, the place | glass, needles, somebody falls into a hole | 2 x 2 = 4 | rake first, fill every hole, ask the owner | gloves. Beach: ask the council, keep away from the water | 1 x 2 = 2 |
| Garden and sand, sun and heat | sunburn, heatstroke. Garden plan: about 3 hours of pulling, sand 1 to 3 hours | 3 x 3 = 9 | sand sheet: hat, water, shade. Garden sheet: nothing | before 10 or after 4, a drink every half hour, stop when dizzy, confused: 000 (MUST) | 1 x 3 = 3 |
| Kitchen table (`table_test`) | salt in the eyes, sharp small edges | 2 x 1 = 2 | both are in the sheet | nothing | 2 x 1 = 2 |
| Hand winch on a cart (`winch_rescue`) | no ratchet: the crank comes back at 3 to 10 m/s when a hand lets go, 0.1 to 1 J, a hard knock on the knuckles. The 3 kg cart tips at 6 kg | 3 x 2 = 6 | "never let go", glove, face away from the line, 7 kg | stop at 5 kg. The pencil is only for parking, up to 3 kg, never to catch a running crank. Glasses, a second person reads the scale (MUST) | 2 x 2 = 4 |

## 4. Can one single fault fire it?

**Yes, a few can: broken hardware or a wrong setting.** In base-3.0.4 the program had three ways as well; they are closed in base-3.0.5 (DECISIONS D59j) and marked below. A second, independent review of base-3.0.6 with its own model found further ones (`docs/review/firmware_base.md`); they are closed in base-3.0.8. The logic of the base program was read and run on a PC against its own model of the machine (model in `firmware/base/test/sim.h`, no real hardware).

<!-- widths 30 17 53 -->
| One fault, launcher drawn | Does it fire? | How it was found, and what to do |
|---|---|---|
| Motor driver breaks, or its FORWARD wire stays at 3.3 V | **YES** | A stuck wire alone: closed since 23 December, the program now switches the driver off at rest. While it runs, or with a driver that is broken inside, it still fires. Simulated with a driver that stays on: shot 1.9, 1.0, 1.2 s after the fault with 1, 2, 3 springs. From rest: 6.5 s, then again and again. The 20 A fuse does not blow at 3 to 6 A. String on the plug, plug out before walking up |
| Brake bearing slips or its seat breaks, launcher worked by hand | **YES** | nothing else holds it there. With the motor fitted the motor's gearbox holds as well, unless the filament pins are out. 10 minute test, red bar |
| Tooth, gear axle, sled or yoke breaks | **YES** | safety factor 2.1 on the weakest gear teeth (by the project's sums), 5.5 on the front ear, 15.9 on the axle hole. Look for white lines after every shot, red bar |
| Wrong spring number or current value set (a wrong setting, not a broken part) | **sometimes, during the draw** | Simulated 40 draws each: 1 spring fitted but 2 or 3 set: 1 in 40 let go. Current value 40 % off with 1 spring: 7 in 40. The zone is empty from the first step, that is the protection |
| Front contact flickers shut during `fire`, then somebody sends `stop` and `cock` | 3.0.4 **YES**, 3.0.5 no | base-3.0.4 took the drawn launcher for one at rest. Rebuilt here: up to 105 of 119 tries went off at the next `cock` with 1 spring, 48 of 109 with 3. base-3.0.5: 0 of about 120 for each case |
| Front contact dead, the shot is not seen, then `clear` and a second `fire` | 3.0.4 **YES, empty**, 3.0.5 no | an empty shot puts up to 870 N on bumpers made for 559 N. Rebuilt here: 40 of 40 empty shots in base-3.0.4. In base-3.0.5 the second `fire` is refused, 40 of 40 (`NOT_SEATED`). Do not answer that with `cal seated` before you have looked |
| Program hangs while the motor runs | 3.0.4 **sometimes**, 3.0.5 no | in 3.0.4 the motor stayed on until the restart was over, 1 to 2 s: at 2.1 s 22 of 180 draws with 3 springs went off. 3.0.5 switches the driver off after 0.6 s; up to 1.0 s none went off. Do step 10b of `BENCH_TEST`, only that proves it on the real board |
| Front contact sticks and lets go late, first draw after a new start, one spring | 3.0.6 **YES, during the draw**, 3.0.8 no | the count of the angle began far too late. 112 of 610 tries went off in base-3.0.6, 0 of 2,440 in base-3.0.8. Press the lever by hand before every test day: it must click back by itself |
| Front contact closes too early during `fire`, one spring | 3.0.6 no shot, but the program **said it was empty** | 44 of 120 tries reported a finished shot with the launcher still loaded. base-3.0.8: 0 of 360. `FIRED` alone proves nothing, only `RESET` with `ok` |
| Motor wires put back the wrong way round | 3.0.6 **YES, from a winding command**, 3.0.8 no | winding line in drew the launcher instead: an empty shot after 6 s. base-3.0.8 stops as soon as the sled leaves its place |
| Any other single contact stuck closed, stuck open or chattering while it is drawn or being drawn | no | 9 faults, each with 60 s of waiting, all ordinary commands except fire, a power cut and a new start, and 60 random moments of a draw: 0 shots |
| Front contact and dart contact plugged in the wrong way round | not during a draw | the program does not notice it before the first shot. Test each lever by hand: `H` and `S` in the telemetry |
| Current wire off, floating or noisy; battery reading 0 V or low | no | the same tests: 0 shots |
| Power cut, or the computer lost | no | worm gear and brake hold it. It stays loaded |
| Winch collar does not let go of the drum | **not at once** | Simulated with a collar that stays in: the draw looks normal and ends with `READY`, the sled falls 25 to 27 mm (one spring 67) into the line and hangs there. The line gets 1.8 to 2.6 J, the two filament pins hold about 0.4 to 1.6 J (guessed): often they break and a weak shot follows. No button brought the sled down (`docs/review/attack_launcher/ATTACK_LAUNCHER_2.md`). A jog of 800 ms and 10 cm of line pulled by hand show it before the draw |
| Rope pulled by a stuck BACKWARD wire | not in the model | the model shows 150 N on the rope and no shot. By reasoning the sled could then hang on the rope alone and fly when the pins break. Same cure: plug out |

To fire on purpose the program asks for two commands, a number that is valid for 3 seconds, and on the operator page two confirmations. That is good.

**Faults that leave it drawn with a hand near it:** every stop, jam, dead battery or lost computer after the first step of a draw. There is no way to let the springs down. So the rule is always the same: plug out, red bar in, only then a hand. Before 169 mm of the draw no window is free for the bar: then no hand at all, ask for help. One exception: the adult's finger on the line from behind, and the cut there when the sled hangs on it.

## 5. The free zone

A simple sum: ballistics without air drag and without the rope (the case that goes furthest), then bouncing and sliding. 200,000 throws each, spring energy spread 15 %, angle 34 +- 6 degrees, aim +- 6 degrees. The spreads are guesses. Friction 0.5 to 0.8 on grass and 0.25 to 0.5 on a hard floor.

<!-- widths 16 16 17 17 17 17 -->
| Springs | Should land (rope on, no rope) | First touch, 999 of 1000 | Stops on grass, 999 of 1000 | Stops on a hard floor, 999 of 1000 | To the side, 999 of 1000 |
|---|---|---|---|---|---|
| 1 | 2.0 m, 2.2 m | 2.9 m | 4.0 m | 5.7 m | 1.3 m |
| 2 | 4.4 m, 4.9 m | 7.0 m | 10.0 m | 14.2 m | 3.3 m |
| 3 | 5.9 m, 6.7 m | 9.9 m | 14.1 m | 20.3 m | 4.6 m |

With the weaker springs of the maker's list one spring should land at 1.6 m (rope on) or 1.8 m (no rope), as test sheet T4 says. Three springs should land at 4.8 m (rope on) or 5.5 m (no rope), and 999 of 1000 stop within 11.3 m on grass and 16.2 m on a hard floor. The zone is not made smaller for that.

**The free zone is 20 m long and 10 m wide, on every ground. 15 m is enough only if a solid end closes it over the whole width: a brick wall, an earth bank or a closed wooden fence, at least 2 m high, with no window and nobody behind it.** On grass 15 m would cover 999 of 1000 throws of this sum, but not our own worst case below, and the spreads are guesses. The sides need 5 m each. With 4 m of width, 4 of 100 throws with 3 springs end outside on grass and 11 of 100 on a hard floor. With the rope tied to the drum it cannot go beyond its 9 m. Worst case by hand (25 % more speed, 47 degrees): lands at 10.9 m, stops at about 16 m.

## 6. What the papers already do well

Glasses from the first spring on, nobody in front, an adult for every shot, one spring first with a dummy, no shot with an empty launcher (the program refuses too), a line through every spring, the red bar with a clear rule for its two windows, "loaded from the first step on", waiting for the police registry before the springs, the charging and storage values for the batteries, the dart switched off before it is picked up. In the simulation the contacts, the current limit and the watchdog do what they should.

## 7. Smaller mistakes that were found and corrected on 23 December

- `TEST_PLAN.md` and `02_safety.md` said that nothing is ever shot without the rope, but the building sheet for the hand crank shoots the dummy without one. Both now name this exception.
- The papers asked for 2 m, 1 m and 4 m of distance in different places. Now everywhere: 5 m to each side of the flight path, 3 m behind.

## 8. Sources, and what could not be checked

- Holding force of the anchor: the soil calculation of 23 December 2026, a calculation too. It replaces the older 49 N.
- Energies, speeds, ranges, forces: `base/out/d51/physics/d51_physics.json`. Strength: `docs/report/GrappStar_Report.md`. Springs: maker's list, not measured.
- Eye: Duma and others, 2005, Journal of Trauma 59 (pubmed.ncbi.nlm.nih.gov/16374288), values read in a summary, not in the paper itself. The values are for blunt things.
- Glasses: ball size and speeds from a seller's table of the marks in AS/NZS 1337.1 (workarma.com.au), the standard itself was not read. Toys: ISO 8124-1, the 0.08 J read in extracts.
- First aid and battery fire: St John Ambulance Australia, Healthdirect, Fire and Rescue NSW, read in extracts. An adult with a first aid course should read the emergency card once.
- Small tests: tetanus, healthdirect.gov.au/tetanus: see a doctor for deep or puncture wounds and wounds with dirt. Heatstroke, healthdirect.gov.au/heatstroke: an emergency, 000. Soil and compost dust, NSW Health fact sheet on Legionnaires' disease: gloves, no dust, wash hands. Sun, SafeWork NSW: UV index 3 or above on at least 10 months of the year. That the service of byda.com.au is free for homeowners and meant for any depth was read only in search extracts, its pages refused to open. No rule of a council was found that names small holes: so ask. The 1 m and the hours "before 10 or after 4" are judgement.
- Not checked, because no hardware exists yet: the real springs, the brake, the driver board, the pull of the yellow plug, the heat, any real shot.
