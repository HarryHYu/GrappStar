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
| The line catches or frays at the pusher hole | A rough hole mouth, or a knot near the drum | Smooth the hole mouths with fine paper; no knots between the drum and the dart tail |
| The drum does not wind when reeling | The collar does not screw in: the finger leaf too loose, or the collar binds on the screw | Turn the shaft backward by hand: the collar must walk 5.5 mm into the drum's teeth. A loose finger: shim its base or reprint it; a stiff collar: ease the thread with fine paper |
| The drum turns during a cock step, or loose loops at the drum after a shot | The drag pad leaf too light | Shim the finger base 0.2 mm; about 1.5 N at the rim (luggage scale on the line: about 0.5 N to pull line off the free drum) |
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
