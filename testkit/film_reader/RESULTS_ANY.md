# How often does `any_film.py` (no printed board) read right?

29 December 2026. **Only films that a computer drew. No real film, no real scale, no pull.** It says that the program can work,
not that it works in your garden. No real photo of a luggage scale display with a free licence was tried either: the two
picture searches asked turned us away.

## 60 short films without the board (90 pictures each)

`python made_any_films.py --films 60 --write` (noise, blur, tilt, shake, glare, phone compression; half of them hard).

| Films | pictures | right | wrong | not sure | highest value: right / too low and said / wrong / none |
|---|---|---|---|---|---|
| the 60 used while building | 5400 | 41.4 % | 0.00 % | 58.6 % | 26 / 15 / 0 / 19 |
| **60 new ones, never used before** | 5400 | 29.6 % | **0.00 %** | 70.4 % | 15 / 21 / 0 / 24 |

- The first line is too kind: the last two faults (a lost digit: 0.53 read as 0.5, and 11.83 read as 1.83) were found in
  these films and repaired. The second line is the honest one.
- kg or lb: 55 right, 5 not sure, 0 wrong, in both sets.
- Glare across the digits is the main reason for "not sure", blur the next.

The reader with the board (`read_film.py`) gives nothing on these films: it needs the marks of the board. That is by design.

## Both readers on the same films with the board

`python compare.py 4 3000` and `python compare.py 4 2000`: two sets of 60 films from [made_films.py](made_films.py). The
second set was looked at while improving `any_film.py`, the first was not.

| Highest value of a film | board reader, set 3000 | no-board, set 3000 | board reader, set 2000 | no-board, set 2000 |
|---|---|---|---|---|
| right | 18 | 33 | 24 | 27 |
| too low, and the program said so | 0 | 25 | 0 | 32 |
| no number | 42 | 2 | 36 | 1 |
| wrong and not said | 0 | 0 | 0 | 0 |

- `any_film.py`, picture by picture: **no wrong picture** in either set; right 49.5 % and 27.2 %.
- **The folder command is very careful:** it puts a number into the table only if no picture near the highest one is in
  doubt. That was 2 of 60 films in set 3000 (both right) and 0 of 60 in set 2000. All other lines say "read it by eye",
  with "at least ... kg".
- The two readers do not answer the same question. `read_film.py` gives the highest of the first 5 cm and refuses films with a
  fault on purpose (hold, pounds, display off, started late). `any_film.py` knows nothing about centimetres.

## What nobody knows yet

A real phone, a real scale, real sun. Film a real scale with a known weight hanging on it (a 2 litre bottle) and see what it says,
before you trust any number.
