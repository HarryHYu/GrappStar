# Four people open the project for the first time

Read: the GitHub front page (`README.md`, dart-v1 commit of 24 December) and what they would click, and the website's first screens
(from local files: it is not online). Imagined readers, not real people. Page lengths and links checked; all links on the README lead somewhere.

## First: three things that are worse than any sentence (the owner must act, nothing done here)

1. **A visitor does not get this README.** GitHub shows `main`: a design of 6 November, 1,523 commits old, "A rover fires an anchor dart", links to
   claude.ai pages, launcher that no longer exists. Every reader below is misled before reading a word. Fix: bring the newest version to `main`.
2. **The student's own chat log is public**, on `main` too: the folder `knowledge/` (everything typed and pasted into the AI sessions, and the AI's memory
   notes). `kedge/setup.log` and `kedge/out30/_shots.json` show a computer user name and installed programs; many files name the student.
   Removing the files is not enough, they stay in the history. Decide before showing the address to anybody.
3. **The website is not online** (GitHub Pages off), and the README calls it "still being made". A visitor sees only source files.

## What each one takes away (from dart-v1's README, before the repair below)

| Who | After 10 seconds | After 1 minute | After 5 minutes | Gets lost | May believe, not true |
|---|---|---|---|---|---|
| Stranger | a rover that pulls itself out | how the five steps go | numbers in a table, then folders and commands | at "The numbers" and the folder table | that it has been done: present tense, real-looking picture |
| Judge | the same, and "nothing tested" if they read the box under the picture | wants: who needs it, what was learned, a film | finds "demonstrator"; the report says "build none of our machines" | no short way to the findings | that 38 N is what the dart will hold |
| Professor's assistant | a mechanism idea | 34 degrees, one motor | looks for the weak point; the hold row hides it | 5 long pages: report 10,000 words, V37_PROGRESS 16,500 | that the drills reach full depth |
| Parent | a launcher | "not a toy" | wants a page for parents: it exists and is not linked | build section | that building it may go ahead (licence and law say otherwise) |

## Sentences: what was done on this branch in README.md (two or more stumbled)

| Before | Now | Who |
|---|---|---|
| "a design for a rover that can pull itself out" | "a student's design for a rover that is meant to pull itself out" | stranger, judge |
| the honest state below the picture; "fired or tested in soil" | above the picture; "nothing has been thrown, drilled or pulled yet" | all four |
| (missing) | "What our own sums say today: the present machine cannot free a small rover from sand..." | judge, professor |
| (missing) | "Short of time?" with the report and the page for a parent | stranger, judge, parent |
| "## How it works" | "## How it should work. None of these five steps has been done with real parts." | stranger, professor |
| no films on the front page | d_righting2 and e_drills2, said to be computer pictures | stranger, judge |
| 38 N, "only if the drills get in" | adds "only with the drills all the way in. At the depth they are expected to reach: 2 or 10 N" | judge, professor |
| Build it starts with the parts list | first: no licence yet, law not settled | parent, team |
| links into `knowledge`, `review`, `originals` | named, not linked (the files are still public, see 2) | judge, professor |

## Still open, not repaired (worst first, with the better sentence)

1. `docs/report/after_the_drill_test/PLAN_YES.md`, `PLAN_HALF.md`, `PLAN_NO.md`: ready-made lines "The story. Conrad: ..." for the student to say.
   A judge who finds them doubts whose words they hear. Better: remove from the public project, or head them "Notes, to be said in my own words". (judge, parent)
2. Website first screen: "So our robot throws a dart that screws itself into the ground" reads as fact, "That is the plan" comes late.
   Better: "So our plan is a robot that throws a dart that screws itself into the ground." (stranger, parent)
3. Website first screen: "Nothing has been fired yet." Better: "Nothing has been thrown, drilled or pulled yet." (judge, parent)
4. `docs/report/short/SHORT_REPORT.pdf` still has empty "THE STUDENT WRITES THIS PART" boxes; not linked from the README for that reason.
5. `README.md`, "git clone ... <address of this page>": a placeholder. Better: the real address. (team)
6. `README.md` is about 2,500 words; "Run the tests", "About the numbers in the names" could move to a file for builders. (stranger, parent)
