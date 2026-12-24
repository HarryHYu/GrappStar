# How often does the film reader read right?

24 December 2026. **Only films that a computer drew. No real film, no real scale, no pull.** Every number here is CALCULATED from made-up films ([made_films.py](made_films.py)). It says that the program can work, not that it works in your garden. How to use it: page 2 of [FILM_BOARD.pdf](FILM_BOARD.pdf).

## The answer

1. **600 films of 40 different displays. The program gave a number 236 times. 0 of these were wrong** (more than 0.05 kg away, or the wrong slip).
2. **364 times it said "READ IT YOURSELF"** and gave the reason. For 200 films that is the only right answer: hold function on, pounds, display off, no slip, film started too late. It refused all 200.
3. **Of the 400 films that a person could try to read, it read 236, that is 6 of 10.** The other 4 you read by eye, as before.
4. It could not learn 2 of the 40 displays. It says so at step 2, before the first pull. Then read all films by eye.

| Kind of film | Films | Right | "Read it yourself" | Wrong and not said |
|---|---|---|---|---|
| clean | 40 | 34 | 6 | 0 |
| sun | 40 | 27 | 13 | 0 |
| shake | 40 | 35 | 5 | 0 |
| dim | 40 | 33 | 7 | 0 |
| flicker | 40 | 21 | 19 | 0 |
| slow digits | 40 | 37 | 3 | 0 |
| glove | 40 | 4 | 36 | 0 |
| hold | 40 | 0 | 40 | 0 |
| blur | 40 | 29 | 11 | 0 |
| all at once | 40 | 6 | 34 | 0 |
| late start | 40 | 0 | 40 | 0 |
| pounds | 40 | 0 | 40 | 0 |
| sun on one bar | 40 | 10 | 30 | 0 |
| display off | 40 | 0 | 40 | 0 |
| no slip | 40 | 0 | 40 | 0 |
| all together | 600 | 236 | 364 | 0 |

Every line of the 600: [trial.csv](trial.csv). Again with `python3 trial.py 40 1000` (about 40 minutes).

- **What 0 wrong means:** with 236 numbers it could still be up to 1.3 % (95 of 100), if every film counts alone. They come from 38 displays only, so the true limit is higher.
- **Clean films were refused 6 times in 40.** Two are the displays that were not learned. In the other four the number was still changing a lot just at 5 cm.
- **A glove over the display: 36 of 40 refused.** Keep the hand away.

## What went wrong while we built it

An earlier version was wrong without saying so in 3 of 32 films with a reflection on one single bar of a digit. The start of the pull was hidden, and the 5 cm were counted from the wrong place. That is repaired. The table above comes from new displays and new films, which the program had never seen while we changed it.

## What nobody knows yet

- **A real phone, a real scale, real sun.** The films are drawn by us, with the troubles that we thought of. A real one has others.
- **A bar of the display that is dead or always covered,** already in the learning film, may turn an 8 into a 6 each time. That is why every number has its picture, and why somebody looks at each.
- It reads only the first 5 cm. It does not see a stone, a jerk or a broken piece. That stays in your form.

## The rule

**By eye stays the rule until 10 real films were compared.** Somebody reads them by eye first and writes the numbers down, before anybody sees the program's numbers. Then `--compare`. It may be used only when it was sure in 8 of 10 and no sure number was more than 0.05 kg away. **One wrong number, and all films are read by eye again.** Until then the table is called NOT_YET_my_pulls.csv.
