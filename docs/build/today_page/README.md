# The page for the morning

[`today.html`](today.html): one phone page, everything inside, works offline and without storage, under 0.4 MB. The first question, once: **Conrad too, or only Diamond?** (kept, can be changed under "What is due when"). Then: how much time do you have? Then **one job**: what to take and to do. At the foot, always in view: one red line when to stop, one line what to write down and where, and Done. The long rules stand behind two taps. Below it: the next print, the dates, what must wait, what is done.

**Never change today.html by hand.** `python3 make.py` makes it again. A copy that lies somewhere else needs full links to the sheets: `python3 make.py --base URL FILE`, URL = the address of the top folder of this repository.

| File | What |
|---|---|
| `facts.py` | the sentences (`TASKS` = the jobs, `CARDS` = take, stop, write down, adult), each with the exact words of its paper. The program stops when a paper no longer says them |
| `dates.json` | the days of both ways (`plan`), each with the words of the thin folder (page 1) or of `ONLY_DIAMOND.pdf` (23 January stands on the page Only Diamond, second sand morning), and the ends of the two competitions. **The only facts typed by hand:** the clock times stand in no paper of the repository, they come from the project's calendar page. The days are compared with `FILMING_PLAN_2.md` |
| `news.json` | "New since you were here", by hand: date, one sentence, a sheet. At most the three newest are shown, nothing on the first visit, gone after "Seen" |
| `make.py` | reads names, minutes, grams and pictures of the prints from `print_these_next`, sheet numbers from `docs/student`, short answers from `docs/build/fix_it` |
| `template.html` | the page itself |
| `remember.js` | what the page does when the phone has forgotten everything; `make.py` puts it in |
| `lose_test.js` | tab closed, site data gone, two tabs, inside another page, newer page, two phones, a code in pieces |
| `test_today_page.py` | fails when a fact, a print, a sheet number, a picture or the help page is newer than the page |
| `test_page.js` | the page in a browser: 390 and 320 px, dark and light, contrast, ticks, dates, every answer of the short help |

**Links of a copy online.** A phone shows only the source text of a page on GitHub. So give the links of the published pages: `--help-page LINK`, `--pull-page LINK` (Garden pull test), `--measure-page LINK` (Garden tests, `testkit/enter.html`). Without the second one the page says "the link is in your calendar page", without the third one it only names the paper sheet.

**What decides which job comes.** The size, then the clock (garden and sand mornings only from 4 to 8, other outside jobs from 6 to 10 and 16 to 20, a drill in a bucket of soil always), then the button "only inside". A job that needs an adult the whole time shows no steps before somebody says "Yes, and stays". Then the day in `dates.json`: the job of today comes first. With Conrad the mail to the organiser is the first job until it is ticked (a small box above longer jobs). In the last three days Diamond comes before everything.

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

### Both ways (24 December, later): ten more strangers

Days 24, 27, 30 December, 2 and 9 January, five with "only Diamond", five with Conrad. The right answers were written down before.

| | Only Diamond | Conrad too |
|---|---|---|
| Right job | 5 of 5 | 5 of 5 |
| Knew the stop number and where the result goes | 5 of 5 | 5 of 5 |
| Decided after, middle value | 107 s | 93 s |

Several of them sent some taps without reading in between, so the times are too short rather than too long. They found: the drill job opened the help of the garden pieces (cord, screwdriver, turn right), the printer button and the print list named two prints, nobody was told how to do the ten drill tries, the printed cart needs two days before the sand and stood behind a fold. All repaired, **not walked again.** No student has tried the page.

### The drill job to the end (24 December, later)

Fifteen fresh strangers got a story, pages 2, 4, 5 and 6 of the thin folder and made up results. The right answers were fixed before.

| | Three buttons (10 strangers) | Questions of page 5, one at a time (5 new ones, only the hard cases) |
|---|---|---|
| Right answer at "Finished?" | 8 of 10. One corrected itself, one kept "it did not go in" although the loose soil was missing | 5 of 5 |
| Knew what to send and where | 8 of 10 (photo of page 4 and the film, into the chat; two did not know about the film) | 5 of 5 |
| Read on the phone that nothing is lost | 0 of the 5 with "it did not go in" | 5 of 5 |

Repaired on the way: "stop at 5 cm without cable plans" stood behind a tap; the nail was sent into a bucket; for "the wrong way round went as deep" the page named the wrong next test. `FIN` in `facts.py` holds the questions, `test_page.js` checks every way against the rule of page 5, written there a second time. The last small repairs (go on now, door names, pressed tries) were not walked. No student has tried the page.

### What falls away, and a job done at another hour (24 December, later)

- `facts.ASK`: after "Done" at the ten drops and at the first sand morning the page asks for the result. No line with 8 Y, or turned wheels that needed more than 2.9 kg: the scoop, its prints and the scoop part of the second sand morning go, the ribs stay. 2.1 to 2.9 kg is too close to call, nothing goes. The answer can be changed under What have I done.
- "I did a job. Tell the page": a list of all open jobs, today's first. Five of five fresh readers had found no way to report a sand morning after 8 o'clock; two of two did afterwards. See the README of `fix_it`.
- Before 15 January there is no second sand morning without the scoop: the ribs come after the hand-in.

### The day of a NO (24 December, later)

`facts.NO`: three lines and a button, alone on the page, before the question for the time. Tired fresh readers (language programs, no people) opened the page the day after. **Round 1, card behind the time question: 1 of 3 saw it, after about 4 minutes; the other two did not know what happens now. Round 2, card first: 3 of 3 said after 64 to 79 seconds "the project is not dead" and named what never to do.** They also found that the button led back to the time question: repaired. **Round 3: 2 of 2, after about 150 seconds with the next job opened.** They asked: "what if I turned it the wrong way?" Now the page says that nothing is decided then (not walked again). Still open for all: "page 4" and "Conrad: go or no go" mean little to somebody who has no paper beside the phone.

"Something broke" now also has: The drill did not go in, It broke when I took the supports off, The camera is not seen. The box "First: print 01a" is hidden while it is open. Every print card says where the file is and that it is opened on the computer.

### Six days with only this page (24 December, evening)

One fresh reader (a language program, no person) had nothing but the phone page and lived from Thursday 24 to Tuesday 29 December, then the same days with one accident a day. **Ten changes, no more words on the page than before:** 1 "request sent" and "plans are here" are two ticks (one tick had opened the garden without plans), the letter to the police stands alone with its reason. 2 The evening before names its sheet, with a link. 3 "Page is old": no answer, go on. 4 Prints can be told under "I did a job or a print". 5 Done can be taken back. 6 A result says "What now?" instead of a door. 7 What a yes is stands before the drill test. 8 The four drill points begin with the push of the own answer. 9, 10 "The scale is broken" and "The adult has to go" have a page.

Not repaired: "page 4" and "sheet 10" need paper, the reader had none; "Rain" is far down; the salt drops ask for a print the day before.

**25 to 28 December, one more fresh reader** (a program): drill test in ground like stone, phone closed after two questions, rain on Monday. It ended rightly with "too dry to say", but found: the half finished questions were kept and not shown on the first screen; the drill test was offered again the next day although the spot needs two evenings of water; on Monday at 5:45 the open drill test stood **before the garden**; after the rain nobody said when the garden comes. All repaired: "Half finished" on the first screen, "I watered it today" gives the day of the next try, the garden of today is always first, a missed garden morning is offered for the next one (until 3 January), the rain button is in view on such a morning. "Soil like powder?" now stands before the first try. Not walked again.

### 25 December to 3 January: heat, no adult, no cable plans (24 December, night)

A new fresh reader (a program) opened the page 20 times. Nothing outside was offered in the heat. Found: under "No garden today" the first job was outside, with its depth limit hidden; after "no adult" the next job wanted one; four evenings the page said "The cable plans have come"; the ten drops came four times without sand or scoop; two garden mornings on one day; motor photos before the Conrad film. Repaired by rules, not by more text: "No adult today" and "Not yet" (plans) hold until midnight; the sand question is asked once and kept; inside jobs first when the garden falls out; the film counts for one to two hours too; one line "Tomorrow" in the evening; "Tonight: the kilos" after a garden morning.

`node test_page.js days` (about six minutes, not in the GitHub test) reads every offer of these ten days (three hours, three sizes, five kinds of days, about 3700 offers) and checks that nothing forbidden, nothing done and nothing twice is there. That is the program's check, no reader has walked the repaired page.

### An impatient reader, only Diamond, two days away (24 December, night)

A fresh reader (a program) who reads two lines, "don't wanna measure", is away for two days and has a parent only at weekends. After the choice Conrad was named only in the closed list of dates. Worst finds: four lazy "Yes" gave "It went in", because an honest "I did not measure" was missing; the page had ticked the safety page by itself; on 13 January "10 to 20 minutes" said "look for screws". Now: "I did not measure that" and "Not sent yet" are answers, no tick that nobody made, **what counts today stands above the question for the time** (on the day of handing in: "TODAY, nothing else counts"), two or more days away are said once without blame, the depth without cable plans stands in the red line, "Another job" stays in view, the film card begins with "Say only what you did and measured". Not walked again. A false "Yes" is still possible: the photo of page 4 is the only check.


### One big line first, and a start after New Year (24 December, night)

**First screen.** Old: four things in one box above the question Conrad or Diamond. New: one big line with one button, the rest behind "Then". Both were photographed at 390 x 760. Kept: the new one, because the only job that nobody can make up for later (the plans take days) can be read alone. The order: the cable request, the print (after 7 pm print 02), the mail to Conrad, then what counts today. The next one comes when the button is tapped.

**Late start.** Only Diamond, opened on 31 December or later, nothing done: the page says that starting late is fine, what the film needs (drill test, dart, film) and what falls away (sand, scoop, small red screw, second garden morning, all prints but 01a). The garden stays until 10 January if the plans come. "Show me everything" and the way back are there. `LATE` in `facts.py`.

**Two fresh readers** (programs, no people), 14 openings each: an impatient one from 24 December, and one who opened it first on 2 January with nothing done. The late one knew the first job after one tap (80 to 90 seconds of reading) and had by 13 January a drill result, the dart and garden numbers: an honest film is possible, not proved. The impatient one had a film without numbers. Their worst finds, all repaired: "the garden falls away" after a garden morning that was done; the plans were asked for only behind the time buttons; "STOP: Only 5 cm deep. Push 1 kg" read as "push"; the empty lines of the drill stood before the film until 12 January; the dart did not say glasses; the print of yesterday came as new; "Diamond ends in 2 days" where the hand-in is today.

**The late start once more, after the repairs** (a fresh program): an honest entry came out, handed in on 12 January, with the drill numbers, the dart and the garden kilos. It still found: no word on the phone what the five shots are (now listed), "films you already have" when there are none, the drill offered again although only "Sent" was not tapped, the big line below the text about the late start (now on top). These last repairs were not walked.

**Where Diamond is handed in.** From the session that leads the project, 24 December 2026, not from a paper and not checked here: online, in the organiser's own application portal, in a team account. "Manage Collaborators" adds the others one by one, every part must be filled, and the status must read SUBMITTED, not "In Progress". The film card says it; from 4 January there is a job "open the team's account".

**Size.** The page shows the picture of a job at most 150 px high; the files were up to 520 px high. Now at most 320: sharp on a phone with twice the dots.

**The late start once more, after the repairs** (a fresh program): an honest entry came out, handed in on 12 January, with the drill numbers, the dart and the garden kilos. It still found: no word on the phone what the five shots are (now listed), "films you already have" when there are none, the drill offered again although only "Sent" was not tapped, the big line below the text about the late start (now on top). These last repairs were not walked. Open: the page does not name the place where Diamond is handed in, because no paper here does.

### When the phone has forgotten everything (24 December, night)

Inside another page (the Claude app, a chat) an iPhone throws the ticks away when the app is closed; tried with WebKitGTK, not on an iPhone. A forgotten page looked like the first day: it offered print 01a and the drill test again and asked for the request a second time. Now, from 25 December: **no tick at all here? Then one question first, "What is done already?"**, and nothing else is offered before the answer. Three ways: nothing yet; a list, the last days first (a tick takes along what it needs: the second garden morning also ticks the first, its print and the cable plans); **the code**, one line with all ticks that a person can read too: `TODAY PAGE 2026-12-29: way both; drill half hand; done adult plans; printed ...; end e6u`. The last three signs show if a piece is missing. The answer of the drill test asks to be copied until it is. Two phones: the ticks are put together, two different answers of the drill test are asked. Not kept: which news was seen, the half pages of the help. No student has tried it.
