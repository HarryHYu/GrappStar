# Page check of docs/build/*.pdf (without GrappStar_Build_Guide.pdf)

All 48 pages of 9 files were looked at as pictures (90 dpi). Nothing was repaired. Page = PDF page number.
No long dash was found. The wire totals on ELECTRONICS_BUILD page 3 match the cut list.

One line per fault: file | page | what is wrong | how sure | say it better. Worst first within each file.

## ELECTRONICS_BUILD.pdf

- ELECTRONICS_BUILD.pdf | 18 | D16 is headed "POWER OFF, plug OUT", but step 1 says to press key 1 or 2 (needs power) and never says to put the plug in; only "Loop plug out" comes after. | sure | "1. Plug IN, hands clear of the motors. Key 1 or ! ... Then plug OUT."
- ELECTRONICS_BUILD.pdf | 6, 17, 18 | Pack must read "6.8 to 8.4 V", yet "under 7.4 V: charge first"; BEFORE_THE_FIRST_BATTERY line 12 says 7.4 to 8.4. | sure | "7.4 to 8.4 V. Lower: charge first."
- ELECTRONICS_BUILD.pdf | 14, 17 | One cell may read 3.0 to 4.2 (D1), 3.4 to 4.2 (D12), 3.7 to 4.2 (card BEFORE_THE_FIRST_BATTERY, lines 10 and 11). | sure | Before building: 3.7 to 4.2 everywhere; keep 3.0 only for "as you find it, before charging".
- ELECTRONICS_BUILD.pdf | 13 | The wiring picture says firmware v4.7; the text, dart_v37.svg and the cheat sheet say v4.8. The picture in the PDF is old. | sure | Build the PDF again from the new picture.
- ELECTRONICS_BUILD.pdf | 33 | J5 says the longest shot is about 6 m with three springs; START_HERE page 3 says 4.8 m. | sure they differ | Use one number.
- ELECTRONICS_BUILD.pdf | 13, 26, 31 | The three wiring diagrams are turned on their side and the text is very small on paper. | fairly sure | One diagram per landscape page, filling it.
- ELECTRONICS_BUILD.pdf | 7 | DRV8833 pad table: columns so narrow that "BOUT1", "AOUT2" break into "BOUT / 1". | sure | Make columns 3 to 6 wider.
- ELECTRONICS_BUILD.pdf | 12, 25, 30 | Headings "Wiring diagram" (4.5, 5.5, 6.4) stand alone at a page end; the picture is overleaf, page 12 and 25 mostly empty. | sure | Start a new page before the heading.
- ELECTRONICS_BUILD.pdf | 6 | "You need the helper converter at 8.0 V": this name is used before anything explains it; D3 calls it BUCK 8V. | fairly sure | "the second small voltage board (BUCK 8V, step D3)".
- ELECTRONICS_BUILD.pdf | 8 | "pointing down and aft", "along the flanks". | fairly sure | "down and toward the tail", "along the sides".

## Commands_Cheat_Sheet.pdf

- Commands_Cheat_Sheet.pdf | 1 | "sled" and "yoke" are not explained; other pages call the moving part "carriage". "H closed" means nothing to a beginner. | sure | "the carriage (the part that slides)"; "the front contact reads closed (H)".

## START_HERE.pdf

- START_HERE.pdf | 1 | "All files in the folder ready open the same way", row 3 is measuring_card.3mf, which is not in that folder (it is in base/stages/0_measuring_card). | sure | Name its folder in row 3.
- START_HERE.pdf | 4 | Nine rows say "open it": on paper nothing opens, and only four of them have a code square below. | sure | Give every "open it" row a code square or a short address.
- START_HERE.pdf | 1 | "Read only TODAY.pdf ... all sheets lie in docs/student": there it is called 2_TODAY.pdf, after 0_OPEN_THIS_FIRST.pdf. | sure | "Open docs/student/1_NOW_the_first_week, sheet 0."

## TODAY.pdf and TODAY_2.pdf

- TODAY.pdf | 1 | Labels inside the pictures of jobs 2 and 3 (the printed test pieces, the five things) are too small to read. | sure | Bigger pictures or bigger labels.
- TODAY_2.pdf | 1 | Labels inside the picture of job 3 (parts of the big plate) are too small to read. | sure | Bigger picture, or leave the labels out.
- TODAY.pdf | 1 | "two dents: right, one dent: left" does not say what the dents are or what to do with them. | fairly sure | Say where to look for the dents and which way to turn.

## BEFORE_THE_FIRST_BATTERY.pdf

- BEFORE_THE_FIRST_BATTERY.pdf | 1 | Line 8 "red clip, black clip": no clips are named on this card or in its picture. | fairly sure | "the two clips of the 8 V supply".

## MEASURE_RESULTS.pdf

- MEASURE_RESULTS.pdf | 2 | Row G4 is cut off: "with one, two and three ..." (the word "springs" is missing). | sure | Let the row wrap.
- MEASURE_RESULTS.pdf | 1 | Photos are to be named from originals/measure_2026-11/, a folder that does not exist. | sure it is missing | Create it, or "the file name of your photo".

## Wiring_Cheat_Sheet_Base.pdf, Wiring_Cheat_Sheet_Dart.pdf

No fault found.
