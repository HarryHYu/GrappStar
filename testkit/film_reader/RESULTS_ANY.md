# How often does `any_film.py` (no printed board) read right?

29 December 2026. **Only films that a computer drew. No real film, no real scale, no pull.** It says that the program can work,
not that it works in your garden. No real photo of a luggage scale display with a free licence was tried either: the two
picture searches asked turned us away.

## 60 short films without the board (90 pictures each)

`python made_any_films.py --films 60 --write` (noise, blur, tilt, shake, glare, phone compression; half of them hard).

| Films | pictures | right | wrong | not sure |
|---|---|---|---|---|
| all (60) | 5400 | 40.0 % | 0.39 % | 59.6 % |
| normal (30) | 2700 | 57.9 % | 0.00 % | 42.1 % |
| hard (30) | 2700 | 22.1 % | 0.78 % | 77.1 % |

| Highest value of a film | films |
|---|---|
| right | 26 |
| too low, and the program said so | 13 |
| wrong | 0 |
| no number | 21 |

- kg or lb: 55 right, 5 not sure, 0 wrong.
- All wrong pictures are in one hard film. Its highest value was too low and carried a warning.
- 22 films gave not one number. Glare across the digits is the main reason, blur the next.

The reader with the board (`read_film.py`) gives nothing on these films: it needs the marks of the board. That is by design.

## Both readers on the same films with the board

`python compare.py 4 3000`: 60 films of 4 displays from [made_films.py](made_films.py) that were **not** looked at while
changing the reader.

| Highest value of a film | `read_film.py` (board, learning film) | `any_film.py` (only the film) |
|---|---|---|
| right | 18 | 35 |
| too low, and the program said so | 0 | 23 |
| too low, not said | 0 | 0 |
| a number the display never showed | 0 | 0 |
| no number | 42 | 2 |

- `any_film.py`, picture by picture (18192 pictures): right 51.3 %, **wrong 0.00 %**, not sure 48.7 %.
- The two are not the same question. `read_film.py` gives the highest of the first 5 cm and refuses films with a fault on
  purpose (hold, pounds, display off, started late). `any_film.py` gives the highest number of the whole film. So 35 against
  18 does **not** mean it is the better one for the pulls: it knows nothing about centimetres.
- The other set, used while improving (`compare.py 4 2000`): highest value right went from 10 to 29 of 60, no number from 16
  to 1, wrong pictures stayed at 0. What helped: scale upside down, digits whose bars stand apart, a 6 without its top bar.

## What nobody knows yet

A real phone, a real scale, real sun. Film a real scale with a known weight hanging on it (a 2 litre bottle) and see what it says,
before you trust any number.
