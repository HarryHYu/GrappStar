# The page for the morning

[`today.html`](today.html): one phone page, everything inside, works offline and without storage. What can I do with ten minutes, two hours, a whole day? What do I print next? What must wait? What is due when? Something broke?

**Never change today.html by hand.** `python3 make.py` makes it again. A copy that lies somewhere else needs full links to the sheets: `python3 make.py --base URL OUT.html`, URL = the address of the top folder of this repository.

| File | What |
|---|---|
| `facts.py` | the sentences, each with the exact words of its paper. The program stops when a paper no longer says them |
| `dates.json` | the ends of the two competitions. **The only facts typed by hand:** the clock times stand in no paper of the repository, they come from the project's calendar page. The days are compared with `FILMING_PLAN_2.md` |
| `make.py` | reads names, minutes, grams and pictures of the prints from `print_these_next`, sheet numbers from `docs/student`, short answers from `docs/build/fix_it` |
| `template.html` | the page itself |
| `test_today_page.py` | fails when a fact, a print, a sheet number, a picture or the help page is newer than the page |
| `test_page.js` | the page in a browser: 390 and 320 px, dark and light, contrast, ticks, dates, every answer of the short help |

Chosen here, not from a paper: which job counts as ten minutes, two hours or a day, and the order inside. "Late" means a print that would end after 10 pm: the safety sheet wants somebody awake. The page warns when it is more than two days old. The answer of the drill test changes which jobs and prints are shown.
