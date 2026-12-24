# Where every number of WHEELS_IN_SAND.pdf comes from

For us, not for the reader. 24 December 2026. MEASURED = by others. CALCULATED = `sums.py`, output [sums.txt](sums.txt). GUESSED = nobody checked. **Nothing was tested by us.** Make the page again: edit `text.html`, then `python sheet.py`. `WHEELS_IN_SAND.html` is the same page for a browser.

| On the page | Kind | From |
|---|---|---|
| Table of slopes, colours | CALCULATED | `sums.py` part 2, the lower of the two forms (root, logarithm) fitted to all 18 wheels, rounded to 5 degrees. Red under 2.5, green over 7.5 degrees |
| Framed fields | our choice | wheel 10 cm or higher, 1.5 kg or more on it, number L inside the tested range |
| 0.9 / 2.7 and 6.5 / 11, "over 7.5 nobody has tested" | CALCULATED | `sums.py` part 1 |
| Ribs: 10 to 15 and 11 to 17 degrees | push MEASURED, degrees CALCULATED from it | push 0.18 to 0.27, [Tohoku 2012](https://www.jstage.jst.go.jp/article/jsmermd/2012/0/2012__1A2-L06_1/_article/-char/en); 0.19 to 0.31, [Harbin 2013](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf). `sums.py` part 3 |
| Height and width | push MEASURED, degrees CALCULATED | nine wheels, [Tohoku 2010](https://k-nagatani.org/pdf/2010-iSAIRAS-STO-online.pdf). The ribs grew with the wheel (5 and 9 mm). `sums.py` part 3 |
| 16, 25, 41, 66 of 100 cm | MEASURED | Tohoku 2012, figure 5a at 12 degrees: slip 84, 75, 59, 34 %, read off again on 24 December. 48 ribs: 39 % |
| 24 ribs are enough | MEASURED twice | the same, and [Skonieczny 2012](https://publications.ri.cmu.edu/storage/publications/pub_files/2012/10/SkoniecznyIROS2012.pdf), figure 11: 24 enough for 10 and 13 mm ribs, **not for 6 mm ones on a 23 cm wheel (under 3 %), there 48 were better** |
| 5 % high, cord half as much | GUESSED | [RIBS.md](../RIBS.md), [rib_ring](../rib_ring/README.md) |
| 28 and 18 mm deep | MEASURED | Harbin 2013, figure 5a, at 60 % slip, read off |
| Before one full turn | CALCULATED | with ribs 0.1 to 0.2 turns, smooth 1 to 1.5, from under 0.1 to 6: [POINT_OF_NO_RETURN](../../who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md). Our two sums disagree, up to a few turns |
| 26, 23, 3 turns, 0.7 turns | COUNTED by us in open recordings | [HOW_LONG_SPIN](../../../../jetson_smart/HOW_LONG_SPIN.md). Before: "18 times, 17 back, 15 over half a metre". That count missed the case that never got out |
| Over 0.13, 0.04 to 0.13 | CALCULATED | tangent of 7.5 and 2.5 degrees. Pull on the level = slope is only nearly the same: on a slope the weight moves to the rear wheels |
| 3.5 degrees wrong at most | CALCULATED | largest error 0.060 on the wheels it was fitted to |
| Earlier version wrong | our own | [WHERE_89](../WHERE_89.md) |

## Three fresh readers (language programs, no people), first version

| | Said | Changed |
|---|---|---|
| All three | the test does not fit into 20 minutes, no stop rule, the scale jumps, string height missing | first number in 20 minutes, the rest an afternoon; stop at half a turn's way; film it; a drawing |
| All three | "lost 84 % of its way", "two sums: a tenth to a few turns", "?" and "one colour worse", "8 to 15 degrees" not understood | said in centimetres; "do not count"; the lower form in place of "?"; "from 8 to 15" |
| Judge, team leader | single degrees are too exact, yellow said 10 degrees, most fields are not tested | rounded to 5, colour and number fit, tested fields framed |
| Judge | the table gives ribs more than the tests | said on the page: count on 5 |
| Farmer | soft tyres are missing | named as not in it. No measurement looked for |

**Second version, one fresh reader** (a language program playing a member of a school team, rover 2 kg, wheels 8 x 3 cm): found the right field in under a minute (5 degrees, with ribs 10) and knew the steps for tomorrow. Did not believe "a tenth of a turn": now "before one full turn". Changed too: a worked example (invented numbers), the stop rule in wheel heights, the board for 2 kg as well, "count on 5" says 5 more. The third version was not read by anybody fresh.

## The calculator

`WHEELS_IN_SAND_calculator.html`: one file, no internet. Made by `calculator.py` from `sums.py` and `calculator.template.html`. `test_calculator.py` compares it with all 48 fields of the sheet, and opens it 320 wide. "Could be anything from .. to ..": lowest and highest of four fits (with and without the narrow wheels), plus the largest error on the measured wheels.
