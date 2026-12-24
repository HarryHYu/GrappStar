# One piece of the launcher, not the whole plate

- **[LAUNCHER_PIECES.pdf](LAUNCHER_PIECES.pdf)**, 3 pages: every piece with a picture, what it does, minutes, and what to do when it broke. Page 3: the print stopped, what is whole, what to print again.
- **`base/tools/print_only.py`** makes a ready file for any piece: `cd base; python -m tools.print_only "winch shaft" collar -o NAME`. Settings, turning, rim and plastic are those of its plate. `--black` takes the strong one.
- **`ready/`**: five files made with it.

- **`not_on_a_plate/two_stick_shoes_PLA.3mf`**: two flat shoes for the sticks under the rover, 1 h 41, 61 g. Not part of the launcher: [LOW_ROPE.md](../../../rover/LOW_ROPE.md).

| Ready file | Why this one | Alone |
|---|---|---|
| `winch_shaft` | tallest on a small foot: 144 mm high, 5 N push it over with its rim (next: main shaft 6 N, all other tall pieces 12 N or more) | 2 h 08 |
| `yoke` | its two arms give way most while it prints (0.11 mm), thinnest place 54 mm² | 3 h 40 |
| `hand_crank` | the handle breaks first when the winch falls (from the help page) | 2 h 07 |
| `main_shaft` | 97 mm high on a small foot | 82 min |
| `small_ones_that_get_lost` | 2 loose keys, 4 spring pins, 2 square blocks: tiny. Pins and blocks print without a rim, 2 N push them over | 42 min |

All of it is CALCULATED from the shapes and the sliced files (the push as in [PRINT_RISKS](../risks/PRINT_RISKS.md), good only for comparing). Nothing was printed. What to do with a broken piece (`BROKEN` in `make.py`) is a judgement: whatever holds a rope, a spring, the sled, a gear or the motor is printed again.

Again: `make.py` slices 24 plates and 51 pieces, about 9 minutes. `docs/build/test_print_only.py` goes red when a plate is newer than the page, or when a piece can not be made or has another shape than on its plate.
