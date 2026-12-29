# Read the scale from a film

You pull an anchor out of the ground with a digital luggage scale and film the display with a phone. These programs read the
numbers from the film.

**Both have only been tried on films drawn by a computer, never on a real one. Look at the highest value with your own eyes.**
By eye stays the rule until 10 real films were compared (see [RESULTS.md](RESULTS.md), "The rule").

## Which one?

| | `read_film.py` (first choice for the pulls of the project) | `any_film.py` |
|---|---|---|
| You need | the printed board and slips ([FILM_BOARD.pdf](FILM_BOARD.pdf), page 2: how to) and a learning film | only a film |
| You get | highest value in the first 5 cm, centimetres moved | whole curve, highest value, value after slipping, picture of that moment |
| When it is unsure | "READ IT YOURSELF" | "not sure", and you can type the numbers in a browser page |
| Drawn films | 600 films: 0 wrong numbers ([RESULTS.md](RESULTS.md)) | fewer checks; its highest value is sometimes too low (it warns) ([RESULTS_ANY.md](RESULTS_ANY.md)) |

## Without the board: one command

```
pip install -r requirements.txt          (once)
python any_film.py myfilm.mp4
```

Then open the folder `myfilm_result`:

| File | What it is |
|---|---|
| `summary.txt` | highest value, value after slipping, how much it could read |
| `curve.png` | kilograms over time. **Orange ticks: not sure there** |
| `peak.jpg` | the picture of the highest moment. **Look at it** |
| `table.csv` | every picture of the film |
| `review.html` | open in a browser: the doubtful pictures, you type what you see |

It would rather say **not sure** than guess. After typing in `review.html`, put `corrections.json` next to the film and run:

```
python any_film.py myfilm.mp4 --corrections corrections.json
```

## A whole morning of films: one command

```
python any_film.py FOLDER_WITH_THE_FILMS
```

**Expect most lines to say "read it by eye":** on drawn films it was sure enough of the highest value in only 0 to 2 of 60.
It reads every film and writes `CHECK_FIRST_T2_pull_out.csv` into that folder, with the columns of the pull test
([COLUMNS.md](../templates/COLUMNS.md)). `peak_kg` is filled only where nothing speaks against the number; else the note says
"read it by eye". Look at each `..._result/peak.jpg`, fill the columns the program cannot know (date, soil, anchor, ...), then
copy the table into `testkit/data`. A film you corrected in `review.html`: put `corrections.json` into its `..._result` folder
and run again.

## How to film

**On the phone: [FILM_CARD.png](FILM_CARD.png), five pictures.**

- The scale may be upside down in the picture, as long as kg or lb can be seen.
- Phone **upright over the display or straight in front**, display big: at least a quarter of the width of the picture.
- **No shiny spot** on the display. Turn your back to the sun, or shade it. This matters most.
- Good light, hold still, 1080p. Keep the whole display in the picture, with its frame.
- If the scale shakes so much that you cannot read it on the phone yourself, the program cannot either.
- Switch the scale's **hold** function off (it freezes the number).

## If it goes wrong

| What you see | What to do |
|---|---|
| "kg or lb? not sure" | `python any_film.py myfilm.mp4 --unit kg` |
| almost everything is not sure | `python any_film.py myfilm.mp4 --mark`, open the page it names, click the 4 corners of the display, run the command it shows |
| still nothing | use `review.html`, or read the film by eye |

## No digital scale: spring or rubber band

Two dots of tape, **red** at the top end, **green** at the bottom. Hang known weights on it at the start of the film (2 litres of
water = 2 kg), then pull. `--cal 1.0=0` means: at second 1.0 nothing hung on it.

```
python spring.py myfilm.mp4 --cal 1.0=0 --cal 4.0=2
```

Beyond your biggest weight it is a guess, and it says so. A rubber band stretches unevenly and creeps: weigh before **and**
after, use three weights, and trust it less than a spring.

## How `any_film.py` reads (for the curious)

1. Looks for the lit panel (or a clump of bright digits), straightens it, and follows it as your hand shakes.
2. Cuts out each digit. **Two readers** look at it: a tiny network (trained on digits this program draws itself, `digits.py`)
   and a check of the seven bars. They must agree.
3. Says "not sure" if there is glare, a half lit bar, ink where nothing belongs, or a digit near the edge.
4. A number counts only if a picture next to it says the same. A lost first digit (12.35 -> 2.35) is looked for.

## Try them yourself

- `python made_any_films.py` draws films without a board with known numbers, and counts.
- `python compare.py` runs both readers on the same films with the board.
- Tests: `python -m unittest test_any_film` and `python -m pytest test_film_reader.py` (need ffmpeg).
