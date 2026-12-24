# What is wrong? The help page for the first tests

Open **`fix_it.html`** in the browser. **On an iPhone open it from a website, or use a laptop:** the preview of saved files there runs no programs (read, not tried by us). One file, works without internet, remembers the place.

| File | What |
|---|---|
| `fix_it.html` | the page. Made by `build.py`, do not edit |
| `tree_a.py`, `tree_b.py`, `tree_c.py` (small tests), `tree_d.py` (the plastic dart in one evening, small screw, tonight's print), `tree_e.py` (electronics evenings), `tree_f.py` (hand winch on the cart, two sand mornings), `tree_g.py` (one motor on a cable, print doctor), `tree_h.py` (small pieces of dart round 11), `tree_i.py` (wire check, first battery minutes, driving webcam) | the questions and answers, each with its source |
| `tree_l.py` | the student begins later: nine lines, words from `../started_late` |
| `tree_m.py` | five sheets of 24 December: one hour, press after a yes, somebody holds the dart, leg on the table, first ten seconds with power |
| `tree_k.py` | what three hurried readers did not find: pounds, zip, white page, lost numbers, neighbour |
| `page.html` | look and buttons |
| `build.py` | `python3 build.py` makes page and `SOURCES.md`; `--pics` draws the pictures again (needs Pillow, pdftotext, pdfimages, node with Playwright, and the branch `helper/brief` fetched) |
| `test_tree.js` | `node test_tree.js` walks every way: no dead ends, no circles, pictures there, a red page before every danger |
| `test_slow.js` | how long a slow phone on a slow line waits until **Danger now** works |
| `test_nojs.js` | where no program runs (file preview of an iPhone): the danger words and "This copy may not work here" are visible |
| `test_page.js` | `node test_page.js 360` presses every button in a phone sized browser |
| `find_words.py` | other words for the faults ("thing snapped"), for the search box |
| `search_cases.json`, `test_search.js` | `node test_search.js --list`: 214 sentences as somebody would type them, is a right page among the first three hits? `fresh`, `fresh2`, `fresh3`, `fresh4` were written by helpers who had not seen our words. Right before the repair: 34 of 40, 13 of 24 (then came the groups of equal words), 33 of 40, 24 of 30 |
| `SOURCES.md` | file and line for every answer, and which words are our own |
| `NO_ANSWER.md` | faults without an answer in our papers |
| `shots/` | sixteen photos of the page |

## Can a stranger find it? (24 December 2026)

Six fresh helpers (language programs, no people) got 60 faults described like a photo, without our words. They saw only the page in front of them and tapped. The 60 right end pages were drawn by chance before.

| | Before the repair (faults 1 to 30) | After it (faults 31 to 60, other faults) |
|---|---|---|
| Reached the intended page | 28 of 30 | 30 of 30 |
| Ended on another page | 2 | 0 |
| Gave up, dead end | 0 | 0 |
| Went back at least once | 12 of 30 | 2 of 30 |
| Taps, middle value | 5 | 4 |

**Read it with care.** The two groups had different faults. The first helpers often sent many taps in one go, without reading each page; the second ones did it less. So a part of the 12 may be their haste and not our menus. One of the 2 was missing in the automatic count and was found by reading the helper's report. A person with cold hands and a fault in front of them will do worse. **No student has tried it yet.**

The most important find of round one: "the lid does not go down" said "turn it by hand" without asking if a motor is inside. Now it asks. Of round two: a loaded launcher with loose loops on its drum was sent to "empty it with one shot". No sheet says that this is safe. Now: nobody touches it, ask for help. The repairs after round two are in `tree_j.py` and **no walk has tested them.**

### Ten everyday questions (24 December, later)

Five fresh helpers (language programs, no people) got ten questions, seven for this page and three for `today_page`. Then the worst places were repaired and two new ones got the same ten.

| Question | Before, 5 readers | After, 2 readers |
|---|---|---|
| Back from the sand morning, where do I tell the number? (today page) | **0 of 5**, gave up after 5 to 9 taps | 2 of 2, 3 taps |
| Two parts look the same, does it matter? | **0 of 5** | partly, 2 of 2: page found, not sure that it means their parts |
| The drill went 14 mm deep, is that good? | 3 of 5, after 8 or 9 taps | 2 of 2, 1 and 4 taps |
| The printer stopped in the night | 5 of 5 only partly, 3 to 5 taps | 2 of 2, 0 and 2 taps |
| A piece snapped, does the pull count? | page found, no yes or no | 2 of 2 |
| Scoop slides, drills screw out, warm cell, after a NO, after the ten drops | found by all | found by all |

Part of the look-alike result is our question: it said "blue boards", and no paper names a colour. Two readers are few. Repaired after the second walk and not walked again: on the today page the print of the garden pieces now stands before the job, also after a NO. Still hard: the job after a NO is a wall of text, and "warm cell" starts with a red page.

## How long until the first tap works? (`test_slow.js`, a simulated phone, not a real one)

| Reception | Danger now | What to do in a fire | Small tests | All pictures |
|---|---|---|---|---|
| 1.6 Mbit/s | 0.7 s | 0.9 s | 2.7 s | 8 s |
| 0.4 Mbit/s | 1.5 s | 1.6 s | 10 s | later |

**1.48 MB** since 24 December, night (before: 4.66, then 2.85). The pictures weighed the most, 2.4 MB of it. 59 of the 162 are drawings of boards: every board is now in the file once as a drawing (`boards.svg.json`), a picture names its board and its pins. All of them together weigh 80 kB and stay sharp at every size. The photos are 540 px wide; the words in eight of the hardest ones were compared by eye and can still be read. No picture and no answer was taken out. A very old phone without WebP (iPhone before iOS 14) shows the words and no pictures; that was not tried. Before, everything waited 24 s at 1.6 Mbit/s. **No reception:** a page that is already open keeps working. Loading it again fails (both tried in a simulated phone). Keep the tab open before you go into the garden, or take a laptop with the file.

## Cold hands: three hurried readers, five mishaps each (24 December, night)

Three fresh programs, no people, played a student in a hurry. **Before the repair 9 of 15 ended with a sentence that helps, after 2 to 5 taps and 83 to 144 seconds (reading speed is guessed). 6 of 15 gave up after 2 to 10 taps and 104 to 235 seconds, because no answer was there:** the zip will not open, the today page is white, the scale shows lb, a neighbour asks, the film does not show the scale, the typed numbers are gone. All six have a page now (`tree_k.py`), also half a piece left in the soil.

Answers that began with the wrong line, turned round: the drill does not go in (first the direction, not "This is a NO"), a broken point (first the sharp piece), a tipping cart, support plastic (cut before you pull). "Our papers have no further answer" no longer says only "battery out" to somebody with a cord in the hand.

**A fourth fresh reader, after the repair, ten mishaps** (the six without an answer, the half piece, the turning drill, the broken point, the lifting corner): 10 of 10 found, 1 to 8 taps, 60 to 148 seconds. Repaired after it and **not walked again:** the most important word now stands in the heading (33 lb, glove on, 3 m away), "Let the plate get cold", on a red page the button stands before the picture, and a drill that only turns in the lawn is sent to bare soil. Still long: the red pages before every garden question.
