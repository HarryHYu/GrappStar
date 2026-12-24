# The garden mornings, played on paper by two fresh readers

24 December 2026. One careful reader, one lazy one. Both had only pages 1, 2, 7 and 8 of the thin folder and invented numbers. **Nobody was in a garden. All minutes are GUESSED by the readers.**

| | careful | lazy |
|---|---|---|
| evening before day one | 80 min | 60 min |
| day one, from 5:55 | to 9:00 | to 8:50 |
| evening of day one | 75 min (page said 45) | 60 min |
| day two | helper left after round 10 | 12 rounds, to 8:55 |

## Where both tripped, and what is different now

| What went wrong | Now |
|---|---|
| The die was not in the bag. Its number did not say later which order it was. Boxes stood thick, long, middle, the pulls did not: **kilos landed in the wrong box** | No die. The order is printed, and the boxes stand in the order of pulling. The slip numbers are printed too. One source: `docs/next_version/anchor_tests/garden_order.py` |
| "The kilos stay empty" and "your guess first" were read too late | First words over the table, first words of the morning |
| Who holds which phone? Who says what? The helper said the piece aloud, so the film reader knew it | "One pull" is five moves with a name before each: You, Helper. The helper says only the slip number |
| The scale switched itself off before the pull | "Scale on last" |
| Watered once, not before day two. Two different grounds, no box for it | Two evenings before, 30 litres a square metre, day two the same one evening later (sums: `docs/next_version/dry_ground`), and a box for the litres |
| Two fields of 5 x 6 places do not fit into the 3 x 3 m that the adult showed | 4 rows of 8. Day two: 4 rows behind them. Both together 2.8 x 2.8 m (calculated) |
| A round broke off: do its good pulls count? Which order? | Stop at once, the whole round again, same order. Only the new three count. `scripts/after_a_test.py` did it like that already |
| The film reader had no paper and did not know what a jerk is | A strip to cut off, with both words explained |
| Slip 41 and round 41 mixed up | No round 41 on the page. The program says it if it is needed |
| "Shots F and G", "half way": explained nowhere | Gone |

The evening now says about 60 minutes. Still a guess.

## How balanced is the printed order?

Each of the six possible orders comes once a morning. In rounds 1 to 3, and again in 4 to 6, each piece is once first, once second, once third. Day two repeats day one, so one form fits both. A die gives that only by luck. The price: it is not drawn by lot, and a protocol that says "a die" must change its sentence.

## Not solved

- Nobody has played the new pages yet.
- If the helper leaves, the morning ends. The parent can step in, but then somebody else must read the films.
- The person who pulls sees the piece. Only the reading is blind.

## How long is the thin folder?

`docs/build/thin/measure.py`: about 6,200 words, **about 43 minutes for all 12 pages** at 130 words a minute (words CALCULATED, speed GUESSED). The long sheets for the same days: 162 minutes. Page 1 now says which pages to read when: today 1, 2, 4, 10 (about 13 minutes), Sunday 27 December 5 to 8 (14), Tuesday 9 (4), Friday 8 January 11 and 12 (6). Page 3 is for a parent (3 to 4).
