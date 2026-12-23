# The four tables

Put them in one folder, for example `data/`. Then: `python3 analyse.py data results` and `../paper/make_paper.sh ../experiment/results`.

**plan.csv** is made by `draw.py`. The person who pulls has it. It lists 14 strips. If only 10 are done, leave the last lines empty. After strip 5: `python3 analyse.py spread data`. Fill in, beside the hole:

| Column | What to write |
|---|---|
| date | 2027-01-23 |
| stopped_by | `let go`, `limit` or `never went in` |
| left_out | empty, or `yes` |
| why_left_out | only one of: `stone or root`, `pin broke`, `film unreadable`, `wrong pin or depth` |
| round_side | pegs: given by the lot. Screws: write the direction in which the round side points |
| note | anything |

Pull again after a pull was left out: copy its line to the end, new number, spare spot, new film code of three letters. Add the code to reader.csv too.

**reader.csv** is made by `draw.py`. The person who reads the films gets only this table and the films. `peak_kg`: the highest number before the pin lets go. `reader`: A or B. A film that two people read gets two lines.

**soil.csv**, one line for each half strip, copy `soil_empty.csv`. `state`: `dug` or `left`. `tin_ml` water that fills the tin, `tin_g` empty tin, `wet_g` and `dry_g` tin with soil before and after the oven, `rod1_mm` to `rod3_mm` depth of the dropped rod, `thumb` letter from sheet T7 of the test kit.

**scale.csv**, copy `scale_empty.csv`: 12 lines, true weight and what the scale shows (sheet T0 of the test kit).

File names that start with `INVENTED_` are made by `simulate.py`. The program marks every figure and number made from them. It stops if real and invented files lie together.
