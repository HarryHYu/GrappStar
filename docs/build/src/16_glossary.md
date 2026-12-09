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
