# How we worked with an AI

> **Draft of 24 December 2026, written by the AI tool from the project's files. It belongs to the students: correct it, cut it, say it in your own words. Do not hand it in as it is.** Only you can fill the boxes marked [student writes]. Delete this frame when the page is yours.

**In three sentences.** An AI tool (Claude) made most of the drawings, programs, sums and texts of this project. A student set the goals, measured the real parts, printed the first plastic dart and tried how its parts fit, and refused some of the tool's ideas. Nothing has been thrown, no drill has been in soil, and no anchor has been pulled, so almost every number we show is calculated or guessed.

## Who did what

| Work | Who | How we know |
|---|---|---|
| Goals, rules, choice between designs | student | dated notes, some with the student's words |
| Measuring motors and boards with a caliper | student | a file of caliper photos |
| Printing the first full size dart, trying how its parts fit, finding its faults | student | notes of 20 December. **No photo is in the files yet** |
| Wiring, running motors on the table | student, with a test program and steps from the tool | notes and measured currents |
| Drawings, programs, simulations, sums | AI tool, after the student's wishes | the files |
| Looking for faults in all that | further runs of the same tool, and the student | dated reports |
| First drafts of nearly all texts, this one too | AI tool | the files |

**A weak point of this table:** the notes about the student's work were mostly written by the tool as well, and it saved the files. So the files alone do not prove who did what. Photos, the folio and people who were there can.

[student writes: Who is in the team, and who did what? What can each of you explain without help?]

## Decisions that came from the student

| Date | What the student said, in short | What changed |
|---|---|---|
| 3&nbsp;November | Refused a launcher that the tool had drawn alone, against the plan | thrown away, drawn again |
| 8&nbsp;December | Too many parts. It only has to throw and wind in | 197 different printed parts became 55 |
| 16&nbsp;December | Why should the pull go through the drills? | it goes into hard stops in the frame |
| 20&nbsp;December | The drill tip is too blunt | sharp tip. **This overruled an AI review** that had asked for a round one |
| 20&nbsp;December | The rope pulls on a cap. It should hold on the body | the rope goes round a post in the frame |
| 22&nbsp;December | The 20 cm gear is too big and will wobble | three gears of 7 cm |
| 23&nbsp;December | Nothing that must stay may be held only by a tight fit | a rule for the whole machine |

[student writes: Which of these do you remember differently? Which one are you proud of? When was the tool right and you were not?]

## How the sums were checked

"Second program" means: another run of the **same kind of AI tool** did the sum again. That finds slips. It does not find a wrong idea that both runs share.

| Sum | How it was checked | What came out |
|---|---|---|
| Springs, throw, landing, hold | a second set of sums, saved before it looked at the first programs. It had already read the first results | formulas agree, but the springs were counted too strong |
| Which machine is worth building | a second program, written from the rules in words, without seeing the first program or its results | same shares within 1 of 100. Both use the same guesses |
| Does the drill get into the soil | two sums, then compared with 17 measurements by others | one sum was far too kind. They still disagree: 9 and 21 of 100 settled, moist garden soils. A third sum, made on its own, says 17 to 33 there, and in dry ground hardly ever |
| Hold of the small screw | compared with 66 pulls that others had measured | our high formula fits (1.1 times), our low one gave only a quarter. Then a test was found that fits only the low one. So both ends are given now |
| Our texts | 174 claims read as a judge would | 33 had to be corrected |

**Only two of these rows meet the real world,** and there the measurements are other people's.

## Mistakes, and who found them

| The mistake | Found by |
|---|---|
| "The dart holds 49 N in garden soil." The number had been typed in, not worked out. Now 38 N (20 to 60), and 6 N in dry sand, both calculated and only with the drills all the way in | AI tool, checking its own work |
| Two motors drawn a quarter turn wrong. By the drawing they would not have fitted, and several AI checks had missed it | AI tool, **in the student's caliper photos** |
| Loose motor box, wobbling tray, snapped tabs, a nose that nothing held, a rope on a cap | **student, with the plastic in the hand** |
| Springs counted with 18.1 joules. The maker's own numbers give 14.8, and a throw of 4.8 m, not 5.8 | second sums |
| The launcher program could shoot without an order when one contact stuck: 112 of 610 simulated draws. After the repair 0 of 2,440 | a second model of the machine |
| "Three small gears pull 11 % harder." By our sums they pull about 9 % less | AI tool, checking its own claim |
| "Set a screw first" was the best machine on 23 December (41 of 100 imagined places). A day later it is last (10), and no machine at all is the likeliest answer (58) | AI tool, with measurements by others and a second program |

[student writes: Did you find mistakes that are not in this list? How did you notice them?]

**What we learned from it:** the tool states a wrong number as calmly as a right one. The plastic print and the caliper photos found things that many checks on the screen had not.

## What we do not know

- **If any of it works.** No throw, no drill in soil, no pull. The launcher is not printed.
- **If the guesses are right.** Nobody we found has measured how hard a small rover, sunk to its axles, is to pull.
- **What the springs and the wiper motor really give.** They are not measured yet.
- **How the second plastic dart turned out.** The files say it was printed, not what fits.
- **What was tried by hand from May to October.** Much of it is not in the files. There is no entry at all from 12 November to 7 December.
- **If somebody outside agrees.** No teacher or expert has checked the sums, as far as the files show.

[student writes: What did you try by hand in these months, and what did it show? Who else helped, and with what? Write what they did, not their names.]

## What each number should carry

**Measured** (by us or by others), **calculated**, or **guessed**. After the first test in the garden, the measured numbers come first and the calculated ones behind them.

*Where the facts come from: `docs/report/logbook/history.py`, `docs/report/HOW_IT_GOT_HERE.md`, `kedge/V36_TEST_NOTES.md`, `kedge/CLAUDE.md` section 2, `base/spec/DECISIONS.md`, `docs/review/second_sums.md`, `docs/review/firmware_base.md`, `docs/review/attack_claims/ATTACK_CLAIMS.md`, and in `docs/next_version`: `which_way/BREAK_IT.md`, `drill_bite/turning/TURNING.md`, `set_before/hold_checked/README.md`.*
