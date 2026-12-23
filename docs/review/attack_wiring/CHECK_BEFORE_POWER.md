# Check before power

One page for the dart, one for the launcher. You need only a multimeter. Each step takes about 15 minutes. Do it **right after** you soldered that part. One wrong line: stop, repair, start the step again.

**Your meter, every time**
- Red lead in the socket marked **V**, never in the one marked 10 A.
- Heat shrink on both probe tips. Leave only 2 mm of metal.
- **Beep** and **ohms**: only when nothing has power. **Volts**: the only test on live parts.
- A short chirp that stops is fine. "No beep" below means no steady beep.

**Stop at once** if something is warm, smells, or moves by itself. Pull the ON plug (dart) or the yellow plug (launcher).
A cell that gets hot: do not touch it with bare hands. Outside, on concrete, away from everything.

---

## The dart

LEFT is your left when the nose points at you.

**Step 1. The battery cells, still loose**
- [ ] The plastic skin has no cut. Only the button and the flat bottom are bare metal.
- [ ] Two rings of brown heat proof tape lie round each button (fix sheet, page 1). They cover the whole rim. **The rim is minus, the button is plus. A thin metal strip that touches both burns.**
- [ ] The same tape is on the thin strip's tab, on the side that looks at the front cell.
- [ ] Volts, red on the button: each cell 3.7 to 4.2, both nearly the same (within 0.05).

Put both cells away. They come back in step 5.

**Step 2. The frame's wires. No cells!**
- [ ] The ON plug sits in its printed key (fix sheet, page 2). Try to push it into the **wide** white socket (3 pins), also turned over. It must stop before it goes in. If it goes in: no cells, ask.
- [ ] Paint the ON plug and the narrow socket (2 pins) the same colour.
- [ ] Beep: front spring to pin 1 of the wide socket. Thin strip to pin 2. Rear plate to pin 3.
- [ ] No beep between pins 1, 2 and 3.
- [ ] Narrow socket, pin to pin: no beep. With the ON plug in: beep. Take the plug out again.
- [ ] The capacitor's **striped** leg has the **black** wire.
- [ ] Tug every wire. Put a cap or tape over the wide socket. It stays on, always, except for charging and measuring.

**Step 3. The small 5 volt board, alone**
- [ ] No beep from plus to minus, on both ends of the board.
- [ ] Its two minus pads beep to each other.
- [ ] Battery to the end marked IN. Volts at the end marked OUT: turn the tiny screw to **5.04**, no minus sign. Battery off.
- [ ] A drop of nail varnish on the screw. Measure once more when it is dry.
- [ ] Diode test on the loose diode: red on the plain end, black on the stripe: 0.15 to 0.45. The other way: `OL`. The stripe goes to the small computer.

**Step 4. Both decks, on the table, no power**
- [ ] The two small motor boards: the end with two **square** pads points to the tail.
- [ ] All minus points beep to each other: 5 volt board, both motor boards, small computer.
- [ ] No beep from minus to: battery plus (IN+), 5V, 3V3, the pad VIN on both motor boards.
- [ ] No beep from 3V3 to VIN. **This one kills the small computer.**
- [ ] No beep between any two pins side by side on the small computer.
- [ ] The current sensor's large resistor says **R100**.
- [ ] The video sender's antenna is clicked on.

Now the first power from the bench supply (8.0 volts), as the guide says. Set the video sender to its lowest power now. Later you cannot reach its button.

**Step 5. Cells in. From now on the battery side is always live**
- [ ] ON plug out, USB out, bench supply away.
- [ ] Front cell: flat bottom to the spring. Rear cell: button to the rear plate.
- [ ] Volts at the wide socket, one probe at a time: pin 2 to 1 and pin 3 to 2: each 3.7 to 4.2. Pin 3 to 1: 7.4 to 8.4. **A minus sign or about 0: a cell is the wrong way round. Take it out.**
- [ ] Cap back on the wide socket. Tape over the battery board's pads.
- [ ] Wait 5 minutes. Both cells are still cold.
- [ ] Tape over the wires that lie on the cells. No sharp solder point under the lower deck. Slide the decks in, never push hard.
- [ ] Measure pin 3 to 1 again: the same number. Cells still cold.

**Step 6. After the last joints, before the ON plug**
- [ ] USB out. Volts, black probe on the 5 volt board's IN minus. Red on pin 1 of the narrow socket: 7.4 to 8.4. About 0: the battery board sleeps, the guide says how to wake it.
- [ ] Red on pin 2 of the narrow socket: 0.
- [ ] Beep: pin 2 to IN plus. Orange capacitor wire to 5V. Black capacitor wire to GND.
- [ ] Ohms across each small motor's two pads: about 20 to 60. Never 0.
- [ ] The thick wires are taped down close to their joints.
- [ ] Look twice: ON plug into the **narrow** socket, the painted one.

Then plug in. Nothing moves, nothing gets warm in 30 seconds. The meter cannot tell which way a motor turns. The key test in the guide does.

**When the radio link breaks while it drills:** the dart goes on by itself. Hands off. Stand back until it has been still for one minute.

---

## The launcher box

Battery out, yellow plug out, USB out, unless a line says otherwise.

**Step 7. The motor driver, alone**
- [ ] You see the driver from **below**: everything is mirrored. Find GND first: the only small joint that beeps to the screw B-.
- [ ] Ohms R_EN to GND and L_EN to GND: about 10 000 each.
- [ ] R_IS beeps to L_IS. R_EN does **not** beep to L_EN. VCC does **not** beep to GND.
- [ ] No beep: B+ to B-, M+ to M-.

**Step 8. The small computer and the hole board**
- [ ] Ohms: pin 1 to GND about 680 (or 470). Pin 2 to GND about 22 000. Screw B+ to pin 2 about 100 000.
- [ ] 3V3 does not beep to GND, 5V or B+.
- [ ] Each of the six plug wires beeps from the name on one board to the name on the other.
- [ ] Each lever: pressed it beeps to GND, let go it does not.

**Step 9. The motor, alone**
- [ ] Ohms between its two wires: a few ohms or less.
- [ ] Each wire to the motor's bare metal: `OL`. Any number: stop and ask.

**Step 10. The battery lead, alone. The most important test here**
- [ ] The fuse says **20**.
- [ ] The two bare ends are far apart and touch nothing. Battery in. Volts, red probe on the red wire: 11.1 to 12.6, **no minus sign**. Battery out. **The wrong way round burns the driver before the fuse blows.**
- [ ] Red to B+, black to B-. Turn the screws tight. Pull each wire hard.
- [ ] No beep B+ to B-. **USB is out**: B- beeps to the minus contact in the open yellow plug. (With USB in the rover this test lies.)

**Step 11. First power**
- [ ] The motor's two wires are **off** the driver. USB in first, battery last.
- [ ] Volts B+ to B-: 11.1 to 12.6. Pin 2 to GND: about 2.0 to 2.3. The screen shows nearly the battery's voltage.
- [ ] Nothing is warm after 2 minutes. Battery out. Motor on. Everything once more.
- [ ] First short turn, one hand on the yellow plug. Volts from screw B- to battery minus while it turns: under 0.1. More: a bad screw or plug. Stop.

**Every day, at the end:** ON plug out. Cap on the wide socket. Big battery unplugged and in its safe place.
