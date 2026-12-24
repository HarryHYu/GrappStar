# 13. Troubleshooting

First move for any problem: send `stop` (or `estop`, the same thing). If anything still moves, pull the fused motor plug (lead #2;
section 2, Stopping). Then read `fault` in telemetry and `why` in `status`. All fault texts and refusals:
`firmware/base/PROTOCOL.md` sections 2 and 6.

## Base

| Symptom | Likely cause | Fix |
|---|---|---|
| No reply from the base on the Jetson | charge-only USB cable; cable in the socket marked UART; wrong serial device | data cable in the socket marked USB. On the Jetson `ls -l /dev/grappstar-base` must show a link to ttyACM0 (section 9.4) |
| Everything refused with `NO_POWER` | battery out, fuse blown, or the divider at pin 2 | meter at B+ and B-, then `vbat` in telemetry |
| Everything refused with `CURRENT_SENSOR` | `amps` shows over 2.5 A while the motor stands: the wire or the resistors at pin 1 | WIRING.md section 4, then `cal current` |
| ESP32 restarts when the motor starts | ground or USB power dip | the GND wire between ESP32 and BTS7960; short USB cable; look for `BROWNOUT` |
| Motor does nothing, no fault or `CURRENT_SENSOR` "motor on but no current" | R_EN / L_EN not wired, a motor wire off, 20 A fuse blown | battery unplugged, check the fuse, the two enable wires, M+ and M- |
| Motor turns one way only | RPWM or LPWM loose | push the jumper back on |
| Motor turns the wrong way (FORWARD winds line) | motor wires swapped | battery unplugged, swap the two wires at M+ and M- |
| 20 A fuse blows | stall into a hard stop, or a short in the motor wires | the launcher counts as loaded: hands off the crank. `firmware/base/BENCH_TEST.md`, "When something binds". Never fit a bigger fuse |
| Motor runs but nothing turns, after a jam | the filament pins broke: they are the fuse of the machine | battery unplugged. Carriage not at the front: it is loaded and nothing but the one-way bearing holds it. Empty it by hand first (section 5, "It is drawn and the motor does not run any more"). Then find the jam, push the pieces out with new plain filament, 1.75 mm. Two new bits, 40 mm long, so that pliers can always pull them out again; the gear has three pairs of holes, use the two pairs nearest the teeth. Never a metal pin |
| `STALL` or `OVERCURRENT` in a draw | something binds, or springs stronger than planned | the launcher is loaded: **hands off the hand crank**, a small turn can let it go. `firmware/base/BENCH_TEST.md`, "When something binds". Do not raise the limit |
| "no spring felt" in a draw | `springs` not set for what is fitted (rubber bands 0, one spring 1), a broken pin, a loose wire at pin 1; or a motor that is new to the board (its speed is not known yet) | look, `set springs 1` (your number), `clear`, `cock`. All in order? `clear` and `cock` again, up to three times |
| "line stays loose: cal free, or line caught" | the base winds and winds but the loose line does not get less: friction it has not been taught, or a loop caught somewhere | battery unplugged, look at the line from the drum to the dart. Free? CALIBRATION.md section 3b, `clear`, `cock` |
| "spring felt, SW_HOME still closed (or cal free)" | the motor works hard but the right lever says the carriage has not moved: friction it has not been taught, or that contact is stuck closed | look at the carriage. It has moved: bend the lever free. It has not: CALIBRATION.md section 3b |
| After `fire` no shot is seen: "no release seen", "fire cycle took too long", or "wiper over 5.0 A" | the shot went and the front lever did not tell it; or it is still drawn; or **the sled hangs on the tight line**, about 20 cm back, because the winch's collar is jammed | **No `clear`, no `cock`: after them the program can say READY while the sled hangs there.** Everybody back, nobody in front, yellow plug out. Look from 2 m, from behind. Is the line between drum and rail hard like a guitar string? Then no button, no filament, no crank: one adult, glasses on, behind the board, cuts the line between drum and rail from behind with side cutters. **It shoots at that moment.** Line soft and the dart still in: it is drawn, `clear`, `cock`, `cal seated`, `arm`, `fire`. Sled at the front: `cal rest`, `clear`. The console asks what you saw before it lets you go on |
| `ANGLE_SENSOR` | the lever on the gear stand does not follow the bumps of the main gear | battery unplugged, USB in: press the lever, `I` must come and go with it, else bend or clean the contact. It does: battery in, `clear`, and step A5 of `firmware/base/BENCH_TEST.md` part 2: `I` must come and go while the winch turns |
| `SWITCH_DISAGREE` | `SW_HOME` (right lever) does not agree with the count | look at the carriage. Really at the front: `cal rest`, `clear`. Drawn: repair the contact, `clear` |
| `cock` refused `NOT_SEATED` | the dart does not press the left lever | push the dart right home, look for `S` in `sw`. Only with rubber bands instead of springs may the launcher stay empty: `set springs 0` and `set require_seated false` |
| `cock` or `arm` refused `SPRINGS_NEED_DART` | no dart in the launcher, `require_seated` switched off, but springs are set. An empty shot would break the bumpers at the front | dart or dummy in, tied to the line. Rubber bands: `set springs 0` |
| `arm` refused `NOT_SEATED` | the base did not see the dart at the start of this draw (a restart, or the dart was taken out), or the left lever is stuck closed | look from 2 m away: dart in and tied on? `cal seated`, `arm`. Bend a stuck lever free after the shot |
| `arm` refused `NOT_READY` | the draw was stopped half way | send `cock` again, it carries on |
| `LIMIT` with "carriage pushed off its stop" in a tow | the dart is close: the line turns over the front of the launcher and pushes the carriage back | tow with a lower `max_n`, or drive the rover closer first |
| The shot comes only after half a minute | after a power cut or with one spring the base looks for the release step by step | normal |
| The drum does not wind | the collar does not screw in | launcher empty, battery out, the two bits of filament out of the small gear, hand crank clockwise: the collar must walk into the drum's teeth within a fifth to a quarter of a turn of the crank. If not: the rubbing finger on the collar has no grip, or the coarse thread is stiff |
| Loose loops at the drum after a shot | the drum's rubbing finger has no grip | set it again; the line should pull off the free drum with about the weight of 50 g |
| The launcher is drawn and must be emptied | there is no way back, only a shot | line tied on, area clear: `cock`, look at the dart from 2 m away, `cal seated`, red safety bar out if it was in, `arm`, `fire`. If it cannot fire: the steps in section 5, "It is drawn and the motor does not run any more". Never let the carriage go by hand |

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
| A motor turns the wrong way | Leads reversed | Loop plug out, swap that motor's two wires at its driver (section 6: "Drill direction check", and the table of keys in the dart bench tests); if just one drill is wrong, swap only that drill's two wires |
| Current trip during anchoring | Stall on a stone, or the trip set too low | Measure the stall currents again (firmware/dart/BENCH_TEST.md) and set them in `kedge_logic.h` |
| A pod hangs a little low although it is folded | its printed coupler slipped on the motor shaft in a hard landing | hold `!` until the pods stop; still low: print `coupler_L` / `coupler_R` again (they are in `round11_black_1_leg_and_small_pieces_PPA-CF`). It can still anchor like that |
| INA219 or BNO085 not found | I2C wiring | `z` key scans; SDA and SCL must not be swapped |
