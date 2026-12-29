# How often does `any_film.py` (no printed board) read right?

29 December 2026. **Only films that a computer drew. No real film, no real scale, no pull.** It says that the program can work,
not that it works in your garden. No real photo of a luggage scale display with a free licence was tried either: the two
picture searches asked turned us away.

## 60 short films without the board (90 pictures each)

`python made_any_films.py --films 60 --write` (noise, blur, tilt, shake, glare, phone compression; half of them hard).

| Films | pictures | right | wrong | not sure |
|---|---|---|---|---|
| all (60) | 5400 | 41.1 % | 0.41 % | 58.5 % |
| normal (30) | 2700 | 60.7 % | 0.00 % | 39.3 % |
| hard (30) | 2700 | 21.6 % | 0.81 % | 77.6 % |

| Highest value of a film | films |
|---|---|
| right | 26 |
| too low, and the program said so | 15 |
| wrong | 0 |
| no number | 19 |

- kg or lb: 55 right, 5 not sure, 0 wrong.
- All 22 wrong pictures are in one hard film. Its highest value was too low and carried a warning.
- 20 films gave not one number. Glare across the digits is the main reason, blur the next.

The reader with the board (`read_film.py`) gives nothing on these films: it needs the marks of the board. That is by design.

## Both readers on the same films with the board

`python compare.py 4 2000`: 60 films of 4 displays from [made_films.py](made_films.py).

| Highest value of a film | `read_film.py` (board, learning film) | `any_film.py` (only the film) |
|---|---|---|
| right | 24 | 10 |
| too low, and the program said so | 0 | 34 |
| too low, not said | 0 | 0 |
| a number the display never showed | 0 | 0 |
| no number | 36 | 16 |

- `any_film.py`, picture by picture (17822 pictures): right 15.5 %, **wrong 0.00 %**, not sure 84.5 %.
- So on these films it reads little. They are long, the display is small in the picture and there are many troubles.
  Where it shows a too low highest value, it warns. **For a highest value you want to use, take the board.**
- The two are not quite the same question: `read_film.py` gives the highest of the first 5 cm, `any_film.py` of the whole film.

## What nobody knows yet

A real phone, a real scale, real sun. Film a real scale with a known weight hanging on it (a 2 litre bottle) and see what it says,
before you trust any number.
