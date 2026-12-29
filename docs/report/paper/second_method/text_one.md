# Forecast for the first real pull: one drill, turned in by hand

29 December 2026. **Everything here is CALCULATED or SIMULATED. Nobody has pulled this drill yet.** Written before the pull, so that the pull can prove us wrong. Sheet to print and fill in: [FORECAST_ONE_DRILL.pdf](FORECAST_ONE_DRILL.pdf).

**Forecast: in settled garden soil, 5 cm in along the drill and leaning about 50 degrees, one drill holds 3 to 5.5 N, that is 300 to 560 g on the luggage scale. Anything from 110 g to 2.5 kg would still fit one of these two sums.**

The test: cord round the drill at the ground, slow level pull toward the side the point looks to ([PULL_IT_THERE](../../../next_version/drill_bite/PULL_IT_THERE.md)). Middle soil in bold, in brackets weak to strong soil of the same kind. Cut, never rounded up.

| Ground | In, along the drill | B: soil program | C: old sum | A: force theory |
|---|---|---|---|---|
@ROWS@

## How sure

- **Not very.** The three differ by 2 to 5 times. B and C count more than A: A had to be scaled to published tests, and its part for sticky soil is our own addition.
- **Deeper holds more, and dry sand holds almost nothing.** In that the three agree.
- B stands in unhurt soil. With the stickiness halved within 5 mm of the drill it gives about 2.6 instead of 3.0 N, with a finer grid about a quarter more. At half the speed of pull it stays the same. Its upper end is multiplied by 1.3, because published leaning blades lie up to that much above it.
- C: weak soil has 2 cm of loose top, middle 1 cm, strong none. PULL_IT_THERE uses the same sum with other, on average stronger garden soil and 45 degrees, so its numbers are higher.
- Soils, weak / middle / strong, cohesion in kPa: dry sand 0 / 0 / 0.3, damp sand 0.5 / 1.25 / 2, dug bed 1 / 2 / 3, settled 3 / 5 / 8. Lawn and dry hard ground are not in here, nor roots, stones, a crust or jerks.
- **One drill is not half a dart.** Alone it tilts out of the ground. In the same program the whole dart holds 28 N in settled soil, this one drill 4.4 N, both all the way in. Do not double the number.

## What result proves it wrong

Middle one of three pulls, settled garden soil, 5 cm in:

| The scale shows | Then |
|---|---|
| under 110 g | **all three are wrong,** too kind. Then the 28 N for the dart are in doubt too |
| 110 to 200 g | A and B are wrong, C can stay |
| 200 to 430 g | A is wrong, B and C can stay |
| 430 to 610 g | nothing is decided |
| over 610 g, or still in at 1.5 kg (write "1.5+") | **B is wrong,** too weak. A and C can stay |
| over 2.5 kg, only with a steel nail in the drill | B and C are wrong, too weak. Good news for the dart |

**Stop at 1.5 kg. Only a drill with a steel nail inside may go to 3 kg** (`docs/safety/SMALL_TESTS_CARD.md`).

Other ground or depth: compare with the brackets in its row. Outside the bracket means: that sum is wrong there.

**First name the ground, before the pull.** Squeeze a handful from 5 cm deep: runs through the fingers = dry sand, gritty and damp = damp sand, a lump = dug bed or settled soil. Then ask: was it dug in the last month? In a game with 40,000 imagined spots this hand print narrowed the forecast most (strongest to weakest hold 3.4 times instead of 13.9). Stick: 4.7, jar test: 5.4. **How often a hand print is right is guessed.** If it is much worse than we think, the stick wins. Both together: 2.2.

Files: `one_drill.csv`, `runs_one.json` (all runs of B). Programs: `mpm.cpp` (`kind=2`), `runs_one.py`, `collect_one.py`, `one_ab.py`, `which_measure.py`, `make_forecast.py` (with `text_one.md`, `sheet.html`), `print_pdf.js`.
