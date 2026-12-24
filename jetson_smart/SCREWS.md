# Who fetches the screws, and how many go along?

State 24 December 2026, for a rover of 3 kg and 20 m of ground. **Nothing was built or tried.** All results are from a simulation, and most of its inputs are guesses.

## The advice

**A person walks along with 5 screws in a pocket, each with its own 4 m of line.** The rover carries one. Every 4 m of unknown ground the person puts the next one in, and collects all of them at the end with the hand key. This needs nothing new on the rover.

**The rover never fetches a screw itself.** The machine can't grip a screw head again (its designer says so). And going back means crossing the bad ground twice more, the last time without any screw.

## The table

The same 100 courses as in `WHEN_TO_SET.md`, each played 20 times. First number smooth wheels, second ribbed.

| | Evenings of 100 with a rescue | Minutes lost | Battery, Wh | Screws needed | Who fetches |
|---|---|---|---|---|---|
| Never set a screw | 21 / 36 | 1.5 / 2.4 | 0.3 / 0.5 | 0 | |
| One screw, the rover goes back for it (**impossible now**) | 11 / 21 | 8.5 / 14.4 | 2.0 / 3.2 | 1, often lost | the rover |
| One screw, a person takes it out and brings it, every 4 m | 5 / 9 | 13.3 / 13.6 | 2.8 / 2.9 | 1 | a person, 5 times |
| **Five screws, one every 4 m, left in the ground** | **5 / 9** | 9.9 / 10.3 | 2.2 / 2.2 | **5** | a person at the end, 3 to 4 min more |
| One screw at the start, 20 m of line | 12 / 23 | **2.4 / 3.1** | 0.5 / 0.7 | 1 | a person at the end, 1 min |
| Only when the person presses | 13 / 24 | 4.1 / 4.8 | 0.9 / 1.0 | 2, take 4 along | a person at the end, 1 to 2 min |

"Rescue" = the rover sits fast and a person must lift it out. Minutes include 5 for each rescue. Battery: only what is lost, mostly the Jetson running while it waits.

## Why not one long line?

It is the quickest and the lightest, so it is the best idea **for later**. Today three things are in the way:

1. **The winch is too weak when the drum is full.** Near the screw most of the line is still on the drum. Calculated with the sums of the first machine: the small drum with 20 m on it pulls 4.5 N, a drum 4 times as wide 8 N. A 3 kg rover needs 10 N. The table already has the wide drum. With the small one: 20 / 34, hardly better than no screw.
2. **The line can catch,** in the wheels or wedged behind a stone. I guessed 1 time in 5. No formula covers it.
3. **One screw carries the whole evening.**

If the winch were strong enough everywhere it would be 6 / 11. If the line also never caught, 2 / 3: the best of all.

**Corners don't hurt much,** as long as the drum rides on the rover: the line then lies still, and the rover keeps the full pull ([rope paper](../docs/next_version/rope_from_the_start/README.md)). With the drum at the start each corner costs nearly half.

**Cheap test:** 20 m of line behind a cart round two corners, ten times. Does it catch more than once?

## What the result hangs on

| If this is different | Five screws | Long line | Person presses |
|---|---|---|---|
| As in the table | 5 / 9 | 12 / 23 | 13 / 24 |
| Every screw holds | 3 / 4 | 12 / 22 | 11 / 21 |
| Only one screw in three holds | 10 / 18 | 15 / 26 | 14 / 26 |
| All bad patches look like the rest | 5 / 8 | 13 / 23 | **20 / 35** |

- **Five screws stay the safest in all of them.** Long line and button are about equal. Differences of 1 are chance.
- **In lawn and in dry sand the screw may not hold at all.** The two formulas disagree. The garden test comes first.
- **Better than "always" in `WHEN_TO_SET.md`** (10 / 18), because here the rover tests each screw with a pull and tries another spot when it slips. There it didn't.

## Where the numbers come from

- **From the machine's designer, 24 December (calculated and guessed):** about 1 minute to set one, one screw on board, 22 g stay behind each time, machine 310 g without driver and battery, 4 m of crossing for each. Five screws weigh 110 g, in the pocket.
- **Calculated by others:** slip limits of the wheels, pull of the first drum.
- **My guesses:** a screw holds in 67 of 100 (between the two formulas), the test pull misses 1 bad screw in 5, loading 20 s, a person fetches one in 45 s, 12 W for the electronics, on its own track the rover digs in 1 time in 5.
- **Also:** `smart_rover/sim/screws.py`, all results in `results/screws.json`. Again: `python3 -m smart_rover.sim.screws`
