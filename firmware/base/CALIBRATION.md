# Base station calibration

Firmware `base-3.0.8`. Teach the base its real motor and springs. Do BENCH_TEST.md part 1 first. Sections 1 to 3 are done with the bare
motor, the rest in the assembled base. In this order, because each one uses the ones before.

- Commands go into the Arduino Serial Monitor (line ending "Newline"), or on the Jetson into `python3 -m grappstar base console`
  (after `sudo systemctl stop grappstar`). Short ones like `set free_a 2.5` work only in that console; the Serial Monitor needs the long
  line `{"id":1,"cmd":"set","key":"free_a","val":2.5}`.
- Whatever you `set` or `cal` here stays in the board, also after a new upload (`line_m` too, until the next shot). Read a value
  with `{"id":1,"cmd":"get","key":"free_a"}`. `{"id":1,"cmd":"cal","what":"factory"}` puts all of it back.
- After a `FAULT`: read `why`, fix the cause, `{"id":1,"cmd":"clear"}`.
- Battery unplugged before you move any wire, plug or the meter leads.

## 1. Current zero

Battery in, motor standing still for a second: `{"id":1,"cmd":"cal","what":"current"}`. `amps` reads 0. `OUT_OF_RANGE` means more than
5 A at rest: the wiring at pin 1 is wrong (WIRING.md section 4).

## 2. Current scale (multimeter with a 10 A socket)

The driver board's current output differs a lot from board to board, so compare it once with the meter. Only with the bare motor or a
loose line, never against a stop: a stalled motor would blow the meter's fuse.

1. Battery unplugged. Meter on 10 A DC, red lead in the 10 A socket, in the MOTOR wire: M+ screw, meter, red motor wire.
2. Battery in. `{"id":2,"cmd":"jog","dir":-1,"ms":1500}`, and read the meter and `amps` at the same moment (film both). The bare motor
   stops after 100 degrees (BENCH_TEST.md step 7): touch the pin 40 wire to GND, `clear`, again.
3. New value = old value x meter / shown. Example: meter 1.8 A, shown 1.5 A, old value 12.5: 15.0.
   `{"id":3,"cmd":"set","key":"amps_per_volt","val":15.0}`
4. Once more: both agree within 0.1 A. Battery unplugged, meter out, motor wire back on its screw.

## 3. Motor numbers for the design

The three weights and the turns in 30 seconds from the motor test (`base/stages/2_motor`) go into `base/spec/params.py`. Send them; after
they are in, `python3 firmware/base/tools/gen_params.py` and a new upload. The firmware then knows the real speed, strength and
current limits, and the warning "motor not measured" is gone.

## 3b. Friction and cam of the assembled base (before the first draw)

Gears, bearings and the drum rub, so the motor in the finished base draws more than the bare one. The base must know how much, because
it feels a tight line and the springs by the current above that. In the same run it learns how fast the shaft really turns and how
wide the printed bumps really press the `SW_INDEX` lever. No springs needed. Carriage at the front, no dart.

1. Two metres of line loose on the ground, nothing tied to its end, nobody near the drum. Battery in.
2. `{"id":1,"cmd":"set","key":"line_m","val":6}` (only so that the pull limit does not end the run early).
3. `{"id":2,"cmd":"reel","duty":1.0,"max_n":50}`. The line comes in, 9 cm a second: you have about 20 seconds. Count to three,
   `{"id":3,"cmd":"cal","what":"free"}`, count to three again, `{"id":4,"cmd":"stop"}`. Stop before the end of the line reaches the launcher.
4. `{"id":5,"cmd":"get","key":"free_a"}`: 1.5 to 2.5 is fine. Over 3: something rubs. Look for it before you go on (BENCH_TEST.md,
   "When something binds", steps 3 and 4).
5. Pull the line out again (BENCH_TEST.md, end of part 2) and set `line_m` back to 0.

If the reel ends by itself with `LIMIT`, it rubs a lot: look for it. Nothing found: `set free_a 2.5` and once more from step 3.

All of it counts at once and stays in the board. Do it again after every change of gears, bearings or drum, and whenever a draw stops with
"line stays loose", "SW_INDEX edge overdue" or "spring felt, SW_HOME still closed (or cal free)" although nothing is caught.

## 4. The pull on the line (before the first tow)

There is no force sensor. The base works out the pull from the motor current:

```
pull at the dart = k_n_per_a x (27 / radius of the line on the drum in mm) x (amps - free_a) + tension_offset_n
```

The operator page refuses a tow until this is calibrated. You need: a luggage scale; a solid post (a tree, a fence post) about 5 m in front of
the launcher; **something springy** that gives 5 to 15 cm when you pull it with 2.5 kg (a bungee cord, or strong rubber bands side by side:
try it by hand first); **no springs:** strong cord tied tight from the front spring pins to the pins on the fork, where the springs would sit (as in `docs/rover/MOUNTING_SHEET.pdf`, step 4), it
holds the carriage at the front and nothing is loaded; launcher empty; a towel to lay over the line; safety glasses. Without the springy part the line
goes tight with a jerk, and the numbers come out wrong. Do it with the launcher on its board and a heavy crate on it. Already on the rover?
Then one person holds the rover from behind: 25 N at the rope can tip a small rover onto its nose.

1. **Free current.** Section 3b once more, now that everything has run in.
2. Free the drum: `set require_seated false`, `{"id":4,"cmd":"jog","dir":1,"ms":800}`, one time each time the drum has to be freed, never twice in a row.
   Look at the carriage after every jog: it must stand at the front against the soft bumpers. It has moved: no more jog, the launcher counts as
   loaded, BENCH_TEST.md "When something binds". **`stop` and yellow plug out before a hand goes to the line or the drum.** Pull about 5 m of line out. In a row: line, scale, springy part, post. Leave the line about 30 cm loose. Measure from the front of the launcher to the scale, for
   example 4.8 m: `{"id":5,"cmd":"set","key":"line_m","val":4.8}`.
3. Towel over the line, 3 m to the side of it, nobody in line with it on either end: if something lets go, scale and rubber fly. Yellow plug in. First a gentle one: `{"id":6,"cmd":"tow","max_n":10}`, wait for `LIMIT`. The scale should show about
   1 kg. Over 2 kg the motor is much stronger than planned: `stop`, and send the numbers before you go on.
4. Now the pull that counts. `stop`, free the drum, yellow plug out, pull the line 30 cm loose again (hold it: it lets go with a jerk), set `line_m` again, then
   `{"id":7,"cmd":"tow","max_n":25}`. At `LIMIT` write down its `tension_n` and what the scale shows. The gearbox holds the line, so there is time.
5. Step 4 three times, always from a loose line. Each time work out: scale in kg x 9.81 / `tension_n`. Take the middle one of the three.
6. New value = old value x that number. Example: the scale shows 2.31 kg, `tension_n` 25.4: 2.31 x 9.81 / 25.4 = 0.89, and 16.6 x 0.89 = 14.8. `stop`, then
   `{"id":8,"cmd":"set","key":"k_n_per_a","val":14.8}` (your number, not this one).
7. Check, again from a loose line: `{"id":9,"cmd":"tow","max_n":20}`. The scale should show 1.6 to 2.4 kg. If not: steps 4 to 6 once more.
8. `stop`, free the drum, yellow plug out, untie the scale, `set require_seated true`. **Take the cord off.** Two people look and say "cord off".

`tension_offset_n` stays as it is.

## 5. Current limit of the draw

After the first good draw with ALL the springs you will use: `{"id":1,"cmd":"status"}` shows `peak_a`, the highest current of that draw. Set
the limit to 1.35 times that number, but not under 4 and not over 8: `{"id":2,"cmd":"set","key":"cock_trip_a","val":7}`. So a jam stops the
motor early. With one spring more, put it back to 8 first.

## 6. The draw and the shot

- `COCKED` shows `cock_deg` about 411 (394 with one spring). Look at the carriage: drawn back about 23 cm, the rack still well in the big gear's teeth. The real
  position may be up to 70 degrees less than the count (with one spring or rubber bands up to 90), never more. If it looks too close to letting go, lower the stop:
  `{"id":1,"cmd":"set","key":"cock_stop_deg","val":395}`.
- `READY` should say `"taut":true` when a dart is tied on. False: the line was still loose, look at it, then `cock` once more.
- `FIRED` shows `cock_deg` between about 430 and 500. Write down a few.

## A contact that says the wrong thing

`SW_HOME` open at the start means "drawn", whatever you see. Look at the carriage. Is it really at the front? Then the contact does not
touch: battery unplugged, clean or bend it, start again. `{"id":1,"cmd":"cal","what":"rest","force":true}` declares the launcher empty by your
own eyes. **Never guess here:** done on a drawn launcher, the next `cock` can fire it.
