# Base station calibration

Firmware `base-3.0.1`. Teach the base its real motor and springs. Do BENCH_TEST.md part 1 first. Sections 1 to 3 are done with the bare
motor, the rest in the assembled base. In this order, because each one uses the ones before.

- Commands go into the Arduino Serial Monitor (line ending "Newline"), or on the Jetson into `python3 -m grappstar base console`
  (after `sudo systemctl stop grappstar`).
- Whatever you `set` or `cal` here stays in the board, also after a new upload (`set line_m` too, until the next shot). Read a value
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

If the reel ends by itself with `LIMIT`, it rubs a lot: look for it. Nothing found: `set free_a` 2.5 and once more from step 3.

All of it counts at once and stays in the board. Do it again after every change of gears, bearings or drum, and whenever a draw stops with
"line stays loose", "SW_INDEX edge overdue" or "spring felt, SW_HOME still closed (or cal free)" although nothing is caught.

## 4. The pull on the line (before the first tow)

There is no force sensor. The base works out the pull from the motor current:

```
pull at the dart = k_n_per_a x (29 / radius of the line on the drum in mm) x (amps - free_a) + tension_offset_n
```

The operator page refuses a tow until this is calibrated. You need a luggage scale, a solid post (a tree, a fence post) about 5 m in front
of the launcher, two or three springs fitted, launcher empty with the carriage at the front.

1. **Free current.** Section 3b once more, now that everything has run in.
2. Free the drum (`set require_seated false`, `{"id":4,"cmd":"jog","dir":1,"ms":800}`), pull about 5 m of line out, tie the end to the scale and
   the scale to the post. A little slack is fine. Measure from the front of the launcher to the scale, for example 4.8 m:
   `{"id":5,"cmd":"set","key":"line_m","val":4.8}`.
3. Stand beside the line, never in line with it. `{"id":6,"cmd":"tow","max_n":10}`. Wait for `LIMIT`. Write down its `tension_n` (E1) and the
   scale, in newtons (S1: kilograms x 9.81). The gearbox holds the line, so there is time.
4. From there `{"id":7,"cmd":"tow","max_n":25}`: E2 and S2 (25 N is about 2.5 kg).
5. Work it out:
   - a = (S2 - S1) / (E2 - E1), b = S1 - a x E1
   - new `k_n_per_a` = a x old, new `tension_offset_n` = a x old + b

   Example: E1 10.2, S1 8.6, E2 25.3, S2 23.9: a = 1.013, b = -1.73. Old 17.0 and -1.5 become 17.2 and -3.25.
6. `stop`, then `{"id":8,"cmd":"set","key":"k_n_per_a","val":17.2}` and `{"id":9,"cmd":"set","key":"tension_offset_n","val":-3.25}`.
7. Check: free the drum as in step 2 (hold the line: it lets go with a jerk), then `{"id":10,"cmd":"tow","max_n":20}`. The scale
   should show 18 to 22 N (1.8 to 2.2 kg). More than 3 N off: do steps 3 to 6 again.
8. `stop`, free the drum, untie the scale.

## 5. Current limit of the draw

After the first good draw with ALL the springs you will use: `{"id":1,"cmd":"status"}` shows `peak_a`, the highest current of that draw. Set
the limit to 1.35 times that number, but not under 4 and not over 8: `{"id":2,"cmd":"set","key":"cock_trip_a","val":7}`. So a jam stops the
motor early. With one spring more, put it back to 8 first.

## 6. The draw and the shot

- `COCKED` shows `cock_deg` about 411 (394 with one spring). Look at the carriage: drawn back about 23 cm, the rack still well in the big gear's teeth. The real
  position may be up to 70 degrees less than the count, never more. If it looks too close to letting go, lower the stop:
  `{"id":1,"cmd":"set","key":"cock_stop_deg","val":395}`.
- `READY` should say `"taut":true` when a dart is tied on. False: the line was still loose, look at it, then `cock` once more.
- `FIRED` shows `cock_deg` between about 430 and 500. Write down a few.

## A contact that says the wrong thing

`SW_HOME` open at the start means "drawn", whatever you see. Look at the carriage. Is it really at the front? Then the contact does not
touch: battery unplugged, clean or bend it, start again. `{"id":1,"cmd":"cal","what":"rest","force":true}` declares the launcher empty by your
own eyes. **Never guess here:** done on a drawn launcher, the next `cock` can fire it.
