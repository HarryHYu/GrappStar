# Who sets the screws, who fetches them, and how many go along?

State 24 December 2026, for a rover of 3 kg and 20 m of ground. **Nothing was built or tried.** All results are from a simulation, and most of its inputs are guesses.

**Corrected the same day.** My first version said that a screw set by the rover holds in 67 of 100 cases. The machine's designer has corrected that sum: in settled garden soil it is **23 of 100**, because the light rover lifts itself before the screw is deep. This turned my advice round.

## The advice

**A person walks along with 5 screws in a pocket, each with its own 4 m of line, and screws them in by hand.** One every 4 m of unknown ground, hook the line in, pull once, go on. Collect them at the end with the hand key.

- **In settled soil don't let the rover set them.** It would save hardly anybody a rescue.
- **The rover never fetches a screw either.** The machine can't grip a screw head again (its designer says so), and going back means crossing the bad ground twice more, the last time without any screw.
- **In damp sand the rover can do it itself.** There it is as good as a person.

## The table, settled garden soil

The same 100 courses as in `WHEN_TO_SET.md`, each played 20 times. First number smooth wheels, second ribbed.

| | Evenings of 100 with a rescue | Minutes lost | Battery, Wh | Screws to take along | Who fetches |
|---|---|---|---|---|---|
| Never set a screw | 20 / 35 | 1.4 / 2.3 | 0.3 / 0.5 | 0 | |
| **A person screws one in every 4 m** | **5 / 11** | 6.1 / 6.5 | 1.2 / 1.3 | **5** | a person at the end, 3 min more |
| The rover sets one every 4 m, a person loads it | 15 / 28 | 6.6 / 7.4 | 1.4 / 1.6 | 5 | a person at the end |
| One screw, a person takes it out and brings it | 15 / 28 | 7.8 / 8.6 | 1.7 / 1.8 | 1 | a person, each time |
| One screw, the rover goes back for it (**impossible now**) | 16 / 31 | 6.2 / 9.5 | 1.4 / 2.1 | 1, often lost | the rover |
| One screw set by the rover, 20 m of line | 17 / 31 | 3.4 / 4.2 | 0.7 / 0.9 | 1 | a person at the end |
| The rover sets one when the person presses | 17 / 31 | 4.3 / 5.1 | 0.9 / 1.1 | 3 | a person at the end |

"Rescue" = the rover sits fast and a person must lift it out. Minutes include 5 for each rescue. Battery: only what is lost, mostly the Jetson running while it waits. Three tries without a hold, and nobody goes on trying that evening.

## Other ground

| | A person screws in | The rover sets, every 4 m | One long line | Person presses |
|---|---|---|---|---|
| Settled soil | **5 / 11** | 15 / 28 | 17 / 31 | 17 / 31 |
| Dug bed | **4 / 10** | 11 / 21 | 15 / 29 | 14 / 27 |
| Damp sand | 4 / 9 | 4 / 10 | 12 / 23 | 11 / 21 |
| Settled soil, but by hand it holds in only half of the soils | 12 / 23 | 15 / 28 | 17 / 31 | 17 / 31 |

Differences of 1 or 2 are chance. **In dry sand no screw holds (0 of 100, by the same sums).** There nothing in this table helps.

## Why not one long line?

It is quick and light, so it stays a good idea **for later**. Today three things are in the way:

1. **The winch is too weak when the drum is full.** Near the screw most of the line is still on the drum. Calculated with the sums of the first machine: the small drum with 20 m on it pulls 4.5 N, a drum 4 times as wide 8 N. A 3 kg rover needs 10 N. The table already has the wide drum.
2. **The line can catch,** in the wheels or behind a stone. I guessed 1 time in 5. No formula covers it.
3. **One screw carries the whole evening.** So at least a person should set that one.

**Corners don't hurt much,** as long as the drum rides on the rover: the line then lies still, and the rover keeps the full pull ([rope paper](../docs/next_version/rope_from_the_start/README.md)). With the drum at the start each corner costs nearly half.

**Cheap test:** 20 m of line behind a cart round two corners, ten times. Does it catch more than once?

## Where the numbers come from

- **Calculated by the machine's designer, corrected 24 December:** set by a 3 kg rover the screw holds in 23 of 100 settled soils, 56 dug beds, 94 damp sands. Pressed by a person with 4 kg it goes all the way in 89 times of 100 in settled soil, and then it holds. Not merged when I wrote this: branch `helper/light-launcher`, commit af6d25a1, `docs/next_version/set_before/machine/holds.txt`.
- **From the designer too (calculated and guessed):** about 1 minute to set one, one screw on board, 22 g stay behind each time. Five weigh 110 g, in the pocket.
- **Calculated by others:** slip limits of the wheels, pull of the first drum.
- **My guesses:** a person sets one in 60 s and fetches one in 45 s, loading 20 s, by hand it holds in 95 of 100 dug beds and 98 damp sands, the test pull misses 1 bad screw in 5, 12 W for the electronics, on its own track the rover digs in 1 time in 5. Another spot in the same soil is no new chance.
- **Also:** `smart_rover/sim/screws.py`, all results in `results/screws.json`. Again: `python3 -m smart_rover.sim.screws`

**The garden test decides all of this.** If the screw does not hold when a person sets it, forget the screws.
