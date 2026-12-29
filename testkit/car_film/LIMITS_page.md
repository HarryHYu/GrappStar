# Page against program: limits, written before the first run (29 December 2026)

Same drawn films (seeds 200 to 259, turned into H.264 so that a browser can open them), `car_film.py` and `car_film.html`.
A line (every 0.1 s) agrees when both know the value and they differ by at most: wheel rim speed 10 mm/s or 8 %, car speed
10 mm/s or 8 %, way 4 mm, sinkage 2 mm.

The page passes if: at least 95 % of the lines that both know agree, for each of the four; its share of "not sure" lines is at
most 5 points above the program's, for each; and "stop now" is the same (both none, or within 0.3 s) in at least 57 of 60.

## Result (29 December 2026, `KEEP=somewhere python page_trial.py 60 200`): PASSED

| | agree | "not sure": program | "not sure": page |
|---|---|---|---|
| wheel rim speed | 97.0 % of 2900 lines | 2.0 % | 2.1 % |
| car speed | 100.0 % of 2808 | 4.5 % | 5.4 % |
| way | 100.0 % of 2800 | 3.0 % | 6.6 % |
| sinkage | 99.9 % of 2800 | 3.0 % | 6.6 % |

"stop now" the same in 58 of 60 films. In 5 of the 60 the computer was busy enough that the page read 15 pictures a second.
This compares the page with the program, not with the truth; how often the program is right: [README.md](README.md).
Not tried: a real phone, a real film, the share button (copying is the fallback), an iPhone.
