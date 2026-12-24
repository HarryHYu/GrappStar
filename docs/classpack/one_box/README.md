# The one box

24 December 2026. **Nobody has tried it. Nobody was asked.** Times, weights and spreads are guesses, kilos are calculated.

| Page | For |
|---|---|
| [LID_CARD.pdf](LID_CARD.pdf), A5 | in the lid: eight pictures, four lines |
| [ONE_BOX.pdf](ONE_BOX.pdf), A4 | the teacher: what is in it, 25 minutes, what to say, what to do when everything is "=" |
| [BOARD.pdf](BOARD.pdf), A4, better copied to A3 | the table of 12 pairs, filled by two or three classes |
| [ONCE_AT_SCHOOL.pdf](ONCE_AT_SCHOOL.pdf), A4 | the student: once in the own school, three numbers with their limits |
| `one_box_PLA.3mf` | 2 sticks, 2 ploughs: 1 h 58, 59 g (calculated by Bambu Studio, shapes of `../print`, not changed) |

## Six pairs in one lesson was wrong

The first idea was six pairs in 25 minutes and "6 of 6 is clear". Played 1000 times by a computer, no class was there ([play.txt](play.txt)):

| | 6 of 6 for the plough, of 1000 |
|---|---|
| as calculated, single pulls spread 20 / 30 / 50 % | 778 / **441** / 166 |
| one volunteer jerks / two jerk | 416 / 343 |
| the scale freezes once / every time | 368 / 185 |
| sand too dry, scale with fine steps / steps of 0.2 kg | 821 / 639 |
| no difference at all | 2, and 6 for the stick |

- So by this sum even a true "almost twice as strong" is seen clearly in fewer than half of the lessons. **A jerk or one frozen reading costs little. A scale that always freezes costs most.** Dry sand does not hide the winner, but its kilos are tiny (0.07 and 0.3), and a real scale may show nothing at all. The sum does not know that.
- **"=" six times never came up in these sums.** If it happens, it is the scale or the sand, or our numbers are wrong.
- **And six pairs do not fit.** With 3.2 minutes a pair, 17 minutes hold six in 53 of 1000 lessons, four or five in 825. With the 4 minutes of a cold reader: three or fewer in 628.

**Now: 12 pairs over two or three classes, one table, judged only at the end.** By the same sum clear in 917 of 1000 (spread 30 %) or 471 (spread 50 %). With no difference at all in 18. Pairs count as independent here, which they are only roughly.

## Compared with three free lessons

Found by search and read on 24 December 2026, all on pages whose robots.txt allows it.

| Lesson | What it is | Better than ours |
|---|---|---|
| [Shallow and deep foundations](https://www.teachengineering.org/activities/cub_brid_lesson03_activity1), TeachEngineering | grades 6 to 8, 50 minutes, groups of 4, a cardboard box with pebbles, soil and sand. Pupils press a wooden block and a long rod into the ground | worksheets **with answers**, everybody has hands on it, nothing to print. The nearest relative of ours |
| [Friction](https://assets.new.siemens.com/siemens/assets/api/uuid:6a804ebc-5132-4450-94eb-a26225a6a3f8/Friction-teachers-notes.pdf), teacher's notes of a company | pull a board with a force meter, add 100 g at a time, draw the line, three levels | a clear rule comes out, dry, school things only, better for teaching friction |
| [Can we make sand strong?](https://cmes.utah.edu/outreach/williamson-lessons_fieldtrips_activities/rocks_geological_process-reinforced-soil.php), a university | grades 6 to 8, layers of paper or cloth in damp sand, then load it | pupils design something themselves, cups instead of 14 kg. No numbers. The full guide only by e-mail |

The education department of New South Wales has its own Stage 4 unit on forces. **Its page refused our program, so we did not read it.** By the search result it has a surface friction investigation. A teacher will know it, and it comes first.

**What does ours have that they do not?** For friction or forces: **nothing, they are better and cheaper.** One thing is different: a rule, written down before, for when a class must say "we cannot tell", and a question whose answer we do not know either. That is a lesson about evidence, not about forces. Whoever offers the box should say exactly that.

## The readers

Two new helpers without any knowledge of the project (language programs, not people): a relief teacher with five minutes, and a student in the last school year.

- **Both said no to the first version.** Repaired: six pairs became "as many as fit"; pictures 3 and 6 nobody could read; glasses first; tape marks instead of measuring; jobs for the rows that only watch; the puller stood in line with the cord although the page forbade it; "6 of 6 =" counted as clear; a sentence for the stick winning.
- **The question about learning gave itself away.** Slip 2 now comes before the talk, and only those who were wrong on slip 1 count.
- **6 hours for the student became 10.** The reader would do it only with a teacher who already said yes and a box packed by somebody else.
- After this nobody read the pages again.

`python play.py`, `python pages.py`, `python plate.py`.
