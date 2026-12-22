# First session back: what to do, in order

One afternoon. Nothing has to be bought. The printer does the waiting: start a print, do the next thing, come back.

## 1. Read (10 minutes)

- Build guide sections 1 (what the system is) and 2 (safety).
- The one rule for everything with wires: **battery unplugged before you touch, add or move a wire.** On the dart: the power loop plug
  (the ON switch in the tail) out, and never in together with the USB cable.

## 2. Start the first two prints (white or light PLA)

| Print | Time | What for |
|---|---|---|
| `base/stages/0_measuring_card/measuring_card.3mf` | about 1 hour | measures the open wiper gearbox from photos |
| `kedge/pack_v37/plate_0_PLA_fit_coupon.3mf` | about 2 hours | finds the right clearances for the dart on your printer |

Next in the queue: `base/stages/1_fit_test/1a_fit_test_PLA.3mf` (3 hours, the same for the base), then
`kedge/pack_v37/plate_0b_TPU_fit_coupon_rings.3mf` (TPU, half an hour).

## 3. While it prints: flash both boards (1 hour, USB cable only)

No battery anywhere. Each page has a table with what you should see at every step.

1. The dart's board (thumbnail size, USB-C): `firmware/dart/README.md`, "First flash and first look", parts A to C.
2. The base's board (finger length, two USB sockets): `firmware/base/README.md`, "First flash and first look", parts A to C.

If something does not look like the table: write down what you see, exactly, and send it. That is worth more than guessing.

## 4. The measuring photos (15 minutes)

`base/stages/0_measuring_card/0_measuring_card.pdf`: open the wiper motor, lay it in the printed card, take four photos, send them.
Two printed parts of the motor drive wait for these photos.

## 5. The springs (15 minutes, safety glasses on)

For each launch spring: its length from hook to hook with a ruler, unloaded (L0). Then hang it from a strong hook and hang about 1, 2 and 3 kg of
water bottles on it, one after the other (weigh each load), and measure hook to hook each time. Send the numbers. Say how many
springs you have: the base works with two, three shoot further.

## 6. The fit tests (30 minutes, when the prints are done)

- Dart: `kedge/pack_v37/KEDGE_v37_run_sheet.pdf` section 0. For every row write down the number of notches that fits best.
- Base: `base/stages/1_fit_test/1_fit_test.pdf`. For every test write down one, two or three dots.

Send both lists. The big parts are then made to fit your printer. Do not file anything: too tight is a result too.

## 7. If there is time: the motor test

Print `base/stages/2_motor/2a_shaft_and_arm.3mf` and `2b_motor_plate.3mf` (they do not depend on the photos) and read
`base/stages/2_motor/2_motor.pdf`. The test itself needs parts 2c and 2d, which wait for the photos.

## 8. Do NOT do yet

- Do not print the big parts of the base or the dart in the expensive filament before the fit lists are worked in.
- Do not connect the big battery to anything new. That comes with `firmware/base/WIRING.md` and its meter checks.
- Do not fit the launch springs. The first draws are done with rubber bands (`firmware/base/BENCH_TEST.md` part 2).
- Do not fire anything. When the time comes: never without the line tied on.

## What comes after

| Then | Where |
|---|---|
| Wire the base electronics, first power, bare motor | `firmware/base/WIRING.md`, `firmware/base/BENCH_TEST.md` part 1 |
| Wire the dart, first power, each motor | `docs/build/ELECTRONICS_BUILD.md` section 4, `firmware/dart/BENCH_TEST.md` |
| Teach the base its motor and the pull on the line | `firmware/base/CALIBRATION.md` |
| Rubber bands, one spring, two, three; then the field | `firmware/base/BENCH_TEST.md` part 2, `docs/build/TEST_PLAN.md` |
| How hard the dart holds in the lawn | `kedge/DART_PULLTEST.md` |
