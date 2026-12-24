# 16. Glossary

| Word | Meaning here |
|---|---|
| 3S, 2S | Battery cells in series: 3S LiPo = 3 cells, 9.9 to 12.6 V in use; 2S 18350 = the dart's 2 cells, 7.4 to 8.4 V before use (under 7.4 V: charge first; all numbers in the electronics guide, section 4.1) |
| AF | Across flats: the spanner size of a nut or hex (M3 nut 5.5 AF) |
| AWG | Wire size: smaller number = thicker wire. 14 AWG for the wiper, 22 to 28 AWG for signals |
| Backlash | The small free play between two gears in mesh |
| Backstop | The one-way bearing in the big gear: that gear can only turn forward, so a drawn sled stays drawn while the drum winds |
| BASE_SPEC, params.py | The base design description and the file with every shared number (`base/spec/`) |
| BTS7960 | The big motor driver board that runs the wiper motor in both directions |
| Cock | Draw the launch springs. A drawn launcher cannot be let down again, only shot |
| Collar | The winch's coupling: a ring on a coarse screw. A soft finger rubs on it, so motor backward walks it into the drum's teeth, forward walks it out |
| CSK20PP, one-way bearing | A steel ring that turns freely one way and grips the other way |
| Deadman | A move that stops by itself unless the same command is sent again in time (the `jog` command) |
| Decision D51, D53 ... | Numbered design decisions in `base/spec/DECISIONS.md`; the higher number wins |
| Drum | Winds the rope, behind the rail; free (only lightly braked) when the collar is out |
| estop | Emergency stop command: motor off |
| Fuse filament | Two bits of plain 1.75 mm PLA filament, 40 mm long, through the small gear on the motor: they break before a gear or shaft does |
| Fuse | Thin link that melts and cuts the power if the current is far too high |
| Heat-set insert | Brass M3 thread pressed into a printed hole with a hot soldering iron |
| Hole compensation | Bambu Studio setting that makes printed holes slightly bigger or smaller |
| IS | The BTS7960's current-sense output, read by the ESP32 to know the wiper current |
| Jam nut | A second nut tightened against the first so a screw cannot turn |
| JSON line | One command or reply as text in curly brackets, for example `{"cmd":"ping"}` |
| Module (m1.5, m2) | Gear tooth size: pitch diameter = module x number of teeth |
| N20 | Small 12 mm motor with gearbox (the dart's four motors) |
| Play (lost motion) | The 36 degrees the main shaft turns before the launcher moves: in that time the winch lets go of the drum |
| Pods, righting leg | The dart's two arms with the drills; the leg that turns it upright |
| PPA-CF | Strong carbon-filled nylon filament, for loaded gears and keyed shafts |
| Printed contact | A switch made of a green printed lever and two M3 screw heads that touch |
| pty | A pretend serial port on the Jetson, used by the fake base for tests |
| Pull-down / pull-up | A resistor that holds a pin low (or high) when nothing else drives it |
| Self-cutting | An M3 screw that cuts its own thread into a 2.6 mm hole in plastic |
| Sled, yoke | The strip with teeth that the springs pull along the rail, and the wide fork on it that pushes the dart |
| SW_INDEX | The contact lever at the main gear's six bumps: the program counts them to know the angle |
| Take-up | The short backward run after each of the 24 steps of a draw: winds in the slack, so the rope never hangs in loops |
| Telemetry | The status line the base sends 10 times a second (`tel`) |
| Tether, line, rope | The braided Dyneema line between base and dart |
| VTX | The dart's video transmitter (5.8 GHz). Never power it without its antenna |
| White wheel | The nylon gear in the open wiper motor. It is the only thing of the motor that turns now |
| XT60 | The yellow battery plug used on the LiPo and its leads |
