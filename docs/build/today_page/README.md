# The page for the morning

[`today.html`](today.html): one phone page, everything inside, works offline and without storage, under 0.4 MB. It asks one thing: how much time do you have? Then it shows **one job**, with what to take, what to do, when to stop, what to write down and where. Below it: the next print, the dates, what must wait, what is done.

**Never change today.html by hand.** `python3 make.py` makes it again. A copy that lies somewhere else needs full links to the sheets: `python3 make.py --base URL FILE`, URL = the address of the top folder of this repository.

| File | What |
|---|---|
| `facts.py` | the sentences (`TASKS` = the jobs, `CARDS` = take, stop, write down, adult), each with the exact words of its paper. The program stops when a paper no longer says them |
| `dates.json` | the ends of the two competitions. **The only facts typed by hand:** the clock times stand in no paper of the repository, they come from the project's calendar page. The days are compared with `FILMING_PLAN_2.md` |
| `make.py` | reads names, minutes, grams and pictures of the prints from `print_these_next`, sheet numbers from `docs/student`, short answers from `docs/build/fix_it` |
| `template.html` | the page itself |
| `test_today_page.py` | fails when a fact, a print, a sheet number, a picture or the help page is newer than the page |
| `test_page.js` | the page in a browser: 390 and 320 px, dark and light, contrast, ticks, dates, every answer of the short help |

**Links of a copy online.** A phone shows only the source text of a page on GitHub. So give the links of the published pages: `--help-page LINK`, `--pull-page LINK` (Garden pull test), `--measure-page LINK` (Garden tests, `testkit/enter.html`). Without the second one the page says "the link is in your calendar page", without the third one it only names the paper sheet.

**What decides which job comes.** The size, then the clock (garden and sand mornings only from 4 to 8, other outside jobs from 6 to 10 and 16 to 20, a drill in a bucket of soil always), then the button "only inside". A job that needs an adult the whole time shows no steps before somebody says "Yes, and stays". After Conrad the Diamond film comes first; only a garden or sand morning goes before it, and not in the last three days.

Chosen here, not from a paper: which job counts as ten minutes, two hours or a day, and the order inside. "Late" means a print that would end after 10 pm: the safety sheet wants somebody awake. The page warns when it is more than two days old. The answer of the drill test changes which jobs and prints are shown.

## Does a stranger start the right job? (24 December 2026)

Fresh helpers (language programs, no people) played the student with only this page on a simulated phone. The days and the right answers were written down before anybody walked. Time = all words on the screen at 4 words a second, plus 1.5 s for each tap. Five days: 26 December with 20 minutes, 28 December 5:45 with a friend but no adult, 31 December tired, 2 January rain, 9 January after Conrad.

| | Before | After repair 1, same days | After repair 1, five new days | After repair 2, same days |
|---|---|---|---|---|
| Right job | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| **Decided within 30 s** | **0 of 5** | **0 of 5** | **0 of 5** | **0 of 5** |
| Decided after, middle value | 148 s | 69 s | 138 s | 161 s |
| Right job on the screen after the first tap or before it | 3 of 5 | 4 of 5 | 3 of 5 | 4 of 5 |

**The 30 seconds are not reached.** After the first tap the job and its whole first screen are read in about 40 to 50 s; many then look at other jobs before they decide. The 161 s hold two students who did or read other small jobs first. What did get better: 14 of 15 could say what to take, when to stop and where the result goes, for the job they chose (the one with a print found nothing to write down). Before, one of five could.

Five students for each number is little, and a person reads differently. **No student has tried it.** Changes after the last walk (red button always in view, new names of the time buttons, the dart's three photos) were not walked again.
