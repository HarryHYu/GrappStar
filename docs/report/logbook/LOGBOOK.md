# Project logbook

*An anchor that a stuck rover throws, that plants itself, and that the rover pulls itself out on.*

- **This history is a draft written by an AI tool from the project's files.** Before it goes to any judge the student reads it, corrects it and writes it again in their own words. The NSW Young Scientist rules say that text should be in the student's own words and that any use of generative AI must be described ([academic integrity](https://youngscientist.au/academic-integrity/)).
- **State: 24 December 2026.** No complete machine exists. Nothing has been thrown by the full size launcher. No drill has been in soil.
- **Dates** are those of the project files (UTC). In Sydney it can be one day later. Dates before November come from older notes and file dates, so they are less sure.
- **Who.** **Student**: decided, printed, tested, measured or found it. **AI tool**: drew, calculated or wrote it. **Both**: the line says who did what. Q1 to Q10: the files do not say, the student must answer (separate page of questions).
- **How we know.** **Real**: seen on a real part or read off it. **Calculated**: a sum or a simulation, not tried. **Drawing**: only drawn. **Choice**: a decision, no test behind it.

The blank pages for the coming tests are in [LOGBOOK.pdf](LOGBOOK.pdf). Questions for the student: [QUESTIONS.md](QUESTIONS.md).

## What the NSW Young Scientist Awards ask for

Read in December 2026. The rules for 2027 may differ.

| They ask | Page | Where it is here |
|---|---|---|
| When research and when experiments began, and how earlier work influenced the project. Only work after 1 September of the year before is judged | [rules](https://youngscientist.au/rules/) | Dates in the history. August and before is earlier work, entries 1 to 3 |
| Risk management in the logbook | [rules](https://youngscientist.au/rules/) | Page "Risks" |
| All help and support written down. Any use of generative AI described | [support](https://youngscientist.au/providing-support/), [integrity](https://youngscientist.au/academic-integrity/) | Column "Who", page "Help" |
| Write the date each time, notes on the spot, raw data | [secondary guide](https://youngscientist.au/wp-content/uploads/2025/06/Secondary-guide.pdf) | The filled forms, each behind its evening page |
| The stages of the design, from first ideas through prototypes to the product (technology entries) | [marking table, years 7 to 10](https://youngscientist.au/wp-content/uploads/2025/05/Technological-Innovations-7-10.pdf) | The history |
| No names of student, school or teacher. PDF | [how to enter](https://youngscientist.au/how-to-enter/) | None in here. Check photos too |

## The history

### Before the project files begin: May to October 2026

| No. | Date | We tried | What went wrong or was found | What changed | Who | How we know, proof |
|---|---|---|---|---|---|---|
| 1 | May to June | Hand experiments: line wound round a post, line pulled off the end of a spool, a weight on a line thrown by hand. | Not in the project files. | To be filled in. | **Student.** Tried by hand (Q1). | Not checked. Named in the project report, section 10; the folio itself was not seen |
| 2 | 2 to 9 Aug | Parts chosen and ordered: motors, boards, sensors. The rover computer was set up, a web camera connected, and a ready made program found objects in its picture. | The first system download was cut short, and the file size gave it away. New system, old programs: many did not fit together. Only a few pictures a second. | Second download worked. Old programs replaced one by one. | **Student.** Bought, set up, looked for the faults. Help by an AI tool: Q2. | Not checked. Private notes of August, not in this project's files |
| 3 | 6 Aug | A dart to hold in the hand, 55 % of full size, no electronics: body, two drill legs, one long leg that swings over the nose, snap pins. | Files say only that the hinges had to sit higher and wider so that the dart stands better. | Hinge places moved. | **Both.** Student probably printed it (a print file is dated 6 Aug). Drawn with help: Q2. | Real, probably. originals/kedge_poc_print/README.txt; file dates |
| 4 | 16 Sep | First written overview: dart, launcher, winch, camera. | Nothing of the machine was built yet. The winch was the least clear part. | Winch first. | **Both.** Student set the plan, the AI tool wrote the page. | Choice. docs/README_sep2026.md |
| 5 | 18 to 21 Sep | Small hand winch, then a full size one. A turning cup lays the line round the drum, so the line grips. | A flat disc beside the drum left a gap, and the line found it. | The cup now goes over the drum. All eyes are plain round holes. | **Both.** Student checked the moving picture and found shapes that were wrong. AI tool drew. Was the small one printed? Q3. | Drawing. originals/reel-handover.md of 2 Nov says of the full size one: nothing printed yet |
| 6 | 11 to 23 Oct | Launcher for the table, 30 % of full size, one motor. Then a version of 21 pieces turned by hand. | With the big gear on the frame, drawing the springs lifted the nose, and no one way bearing could stop it. Later: the foot stood half beside its base, and an axle did not fit through its hole. | Big gear moved onto the rail. Frame drawn again. | **Both.** Student asked for the hand version. AI tool drew. Printed and put together? Q3. | Not checked. originals/handover_launcher_v10.md: files ready to print, no word about how it ran |
| 7 | October | Every bought motor and board measured with a caliper, each with a photo. | Nothing wrong then. On 22 Dec these photos uncovered a drawing fault (entry 28). | The drawings use these sizes. | **Student.** Measured and photographed. | Real. kedge/CLAUDE.md, section 2 |
| 8 | October | Five dart motors, two motor boards and a current sensor on a breadboard. | A board died: wires were changed while the battery was connected. A 10 A fuse blew when the winch motor started. The attitude sensor gave no answer. | Battery out before any wire is touched. 20 A fuse for the winch motor. New, simpler board, camera on its own radio. | **Both.** Student wired, ran, read the currents. AI tool wrote the test program and explained the steps. Days: Q4. | Real. kedge/HANDOVER_v26_original.md, sections 4 and 5 |
| 9 | October | The winch motor comes from a car wiper. | It moved, then stuck on its old wiper linkage. | Gearbox opened, linkage taken out, two wires instead of three. In December the launcher was redrawn to be driven from the white wheel inside. | **Student.** Opened and rebuilt it. | Real. the same, section 5 |
| 10 | by 2 Nov | Line stored on a spool that turns with its axle. | The line came off with far too much resistance. Sum: the spool must reach about 4,000 turns a minute in a twentieth of a second, and then throws loose loops. | Line should slip off without turning a heavy spool. | **Both.** Student noticed it (on the print or on the screen: Q3). AI tool did the sum. | Found, then sum. originals/reel-handover.md, open problem |

### November 2026: many drawings, no throw

| No. | Date | We tried | What went wrong or was found | What changed | Who | How we know, proof |
|---|---|---|---|---|---|---|
| 11 | 2 to 3 Nov | The AI tool drew a launcher alone, overnight. | It had ignored the plan: another kind of winch, a fixed angle, no change between the two jobs, extra parts to buy. | Thrown away. The student explained the machine again: one motor, two jobs, a drum that grips the line. A full drawing of about 230 parts followed the same day. | **Both.** Student refused it and gave the idea. AI tool made the fault and drew again. | Choice. knowledge/SYSTEM_PLAN_2026-11-03.md; docs/LOG.md, 3 Nov |
| 12 | 5 to 6 Nov | Winch moved onto the launcher's rail. | Given up again within two days. | Winch behind the launcher. Still about 200 printed pieces. | **AI tool.** Drew both. | Drawing. base/spec/DECISIONS.md D49, D50 |
| 13 | 7 Nov | Drills on arms that swing down into the ground. | Sum: the swing needs 0.56 N m in dry sand and 3.8 in moist soil. The motor gives 0.21. | Student's new layout: each motor sits inside its drill, the leg is on the middle line. | **Both.** Student gave the layout. AI tool did the sum and drew. | Calculated. kedge/DART_V31_NOTES.md; commit 9f9e2703 |
| 14 | 7 Nov | Those drills, thick as the motor inside. | Estimate: they need more force to unscrew than the motor has (0.78 of it). | Student asked for tapered, pointed drills. Estimate: 2.2 times enough. | **Both.** Student asked for the shape. AI tool estimated and drew. | Calculated. kedge/CLAUDE.md, section 5; 7e353bfb |
| 15 | 8 to 9 Nov | The dart may land on its back. | Simulation of the landing: it needs help to turn over. | One leg on top turns it over. Student: no latch, keep it simple, rope through two plain holes in the tail. | **Both.** Student set the rules. AI tool simulated and drew. | Calculated. kedge/V34_PROGRESS.md; 7c55243f, 2626c5b9 |
| 16 | 10 Nov | A show model of the launcher, about 670 g, turned by hand. | Not in the files. | To be filled in. | **AI tool.** Drew it. Printed or shown: Q6. | Drawing. docs/LOG.md, 10 Nov |
| 17 | 11 Nov | Drill tips pointing forward. | Sum: the rope pulls the arms off their stops and onto a small motor. About 0.9 N m, the motor gives 0.21. | Drills turned round, points back toward the rope like a tent peg. The arms now press on solid plastic. | **AI tool.** Did the sum and drew. | Calculated. kedge/V35_PROGRESS.md; 34cfac8d |
| 18 | 12 Nov to 7 Dec | Nothing in the files. |  | To be filled in. | **Not known.** Q6. | No record. No commit between 11 Nov and 8 Dec |

### December 2026: simpler, then real plastic

| No. | Date | We tried | What went wrong or was found | What changed | Who | How we know, proof |
|---|---|---|---|---|---|---|
| 19 | 8 Dec | Launcher of 197 different printed parts (202 pieces). | Too much to build. | Only two jobs left: throw it and wind it in. Fixed angle, one motor, its direction picks the job. 55 printed parts. The rope must run straight, without a bend. | **Both.** Student decided. AI tool drew. | Choice. base/spec/DECISIONS.md D51, D51g |
| 20 | 10 to 11 Dec | A reel like a fishing reel behind the rail. | 19 more parts than a plain drum, and the line does not leave it as straight. | A plain winch drum, held by a clutch that screws itself in and out. | **Both.** The drum with its own clutch is the student's idea, says the file. AI tool worked it out and drew. | Choice. D52; 39f84b35 |
| 21 | 11 to 13 Dec | First programs on the real boards: rover computer, launcher board, dart board, video receiver. No motors connected. | Launcher board: about 22,000 orders in 10 minutes, 0 errors. Dart board: 127 answers, 0 errors, but very hot after about 40 minutes. A page with buttons did nothing. The home network kept dropping. | Page and network repaired. **Why the board got hot is still unknown.** | **Both.** Student connected and watched the boards. AI tool wrote and repaired the programs. | Real measurement. docs/LOG.md, 11 to 13 Dec |
| 22 | 16 to 17 Dec | Dart as a shell of two halves that carries the pull. | Student wanted one strong frame that carries every load, with covers that only cover. | New dart: one frame, clear covers slide on, slimmer. | **Both.** Student gave the idea and chose length and covers. AI tool drew. | Drawing. kedge/V36_PROGRESS.md |
| 23 | 16 Dec | A layout for the next dart in which the arms swing the other way. | Student asked why the pull should go through the drills. It would then rest on the drills and the leg motor. | Rejected. The pull goes into hard stops, the strong frame and the axle. | **Both.** Student found it and decided. AI tool drew. | Choice. Told by the session that worked with the student, not in a file |
| 24 | 19 to 20 Dec | **First full size dart, printed in plain plastic, its parts tried together.** | The box for the leg motor printed badly inside, sat loose and almost fell out. The lower board tray wobbled. Joints barely fitted. Small tabs snapped. Nothing held the nose. The rope pulled on a cap. Hard to take apart. | Student's rule: change nothing yet, first collect every fault, then repair all at once. The next dart has more play, screws where clicks were, the rope on the frame. | **Both.** Student printed it, tried it, found all of it. AI tool drew the repairs. How far was it put together? Q7. | Real plastic. kedge/V36_TEST_NOTES.md; 4128dcc7 |
| 25 | 20 Dec | Round drill tips. An AI review had asked for them, so that they do not catch. | In the hand the tip was clearly too blunt, and the thread began too far up. Getting into the ground is the main problem. | Sharp point, 0.6 mm. Thread down to 1.2 mm from the tip. Not yet tried in soil. | **Both.** Student found it and overruled the review. AI tool drew. | Real plastic. kedge/V36_PROGRESS.md; 45ae92f0 |
| 26 | 20 to 21 Dec | Drills held on their motors by friction and thread. | Review: once a drill bites, it can pull itself off its arm. | A bent paperclip locks each drill. Student's rule: nothing may be bought. | **Both.** AI tool found and drew it. Student set the rule. | Calculated. kedge/V37_PROGRESS.md; 2d159633 |
| 27 | 20 to 22 Dec | Rope tied round a bar inside the frame. | It could not be threaded. The AI tool's next idea was a steel screw. The student asked why a rope needs a screw, when strong plastic can be printed. The second bar could not be threaded either. | Third try: a smooth post with a curved tunnel, printed in the frame. A paperclip leads the rope round. | **Both.** Student refused the screw, asked for a smooth shape. AI tool drew three tries. | Drawing. kedge/V36_TEST_NOTES.md, finding 6 |
| 28 | 22 Dec | Pockets for the two motors with a side shaft. | The student's caliper photos showed: both motors were drawn a quarter turn wrong, shaft 2 mm off. Neither would have fitted. Several AI checks had missed it. | Motors and pockets drawn again. A small gauge to try first. | **Both.** AI tool made the fault and later found it, in the student's photos. | Real measurement. kedge/V37_PROGRESS.md, round 6 |
| 29 | 22 to 23 Dec | A gear 20 cm wide between launcher and winch. | Student saw it in the drawing: far too big, it will wobble and break. | Three equal gears of 7 cm. The AI tool first wrote that this pulls 11 % harder. Its own review: about 9 % less. | **Both.** Student found it. AI tool drew, made a wrong claim and corrected it. | Choice, then sum. DECISIONS.md D57, D58 |
| 30 | 23 Dec | Soft plugs that hold the leg by a tight fit. | Student: they will fall out. No print is perfect. | Rule: nothing that must stay is held only by a tight fit. A screw or a trapped shape holds it. The launcher was checked by the same rule: 57 screws instead of 40. | **Both.** Student found it and made the rule. AI tool applied it. | Choice. kedge/V37_PROGRESS.md, round 9; D59 |
| 31 | 23 Dec | Springs counted with 18.1 J, throw 5.8 m. | A second set of sums: the maker's own two numbers do not agree. | 14.8 J and 4.8 m. The springs are still not measured. | **AI tool.** Made both sums. | Calculated. docs/review/second_sums.md; D61 |
| 32 | 23 Dec | Launcher program that passed its own tests. | Second model of the machine, one contact sticking: 112 of 610 draws ended in a shot nobody had ordered. | Eleven weak places closed. The same fault again: 0 of 2,440. | **AI tool.** Wrote, attacked and repaired it. | Calculated. docs/review/firmware_base.md; D66 |
| 33 | 23 Dec | Dart checked with its drills standing still. | With turning drills the thread touches the body's rear corners in 9 of 18 turns. | File a slope on both corners. The next drawing has room: 0 of 18. | **AI tool.** Found and drew it. | Calculated. kedge/drillturn37.py; docs/test_runs/2026-12-23_dart_round10.md |
| 34 | 23 Dec | Hold in garden soil given as 49 N. | That number had been put in, not worked out. New sum: 38 N in settled soil (20 to 60), 6 N in dry sand. And real garden soil is harder than guessed: by one sum today's drills stop after about 4 mm, by another they often get in. | Lower numbers everywhere. **Only the drill test can decide** (blank pages). | **AI tool.** Made the first number and corrected it. | Calculated. kedge/soil/SOIL_CHECK.md; docs/next_version/soil_hardness |
| 35 | 23 Dec | The whole new dart on one plate, in plain plastic. | Not yet written down. | Student left out the small fit test and started the big print at once. On 24 Dec the files call it printed. | **Student.** Decided and printed. Result: Q8. | Real plastic. kedge/V37_PROGRESS.md, last lines; docs/build/START_HERE.md |
| 36 | 23 Dec | Ideas for the next anchor: scoop, fork, plough, a lighter launcher. | First sums were wrong in places. One simulation began with the scoop already 6 cm in the ground. A cart with locked wheels needs about twice the pull first written. | Old numbers marked as withdrawn, before any pull. Test pages for garden and sand. | **AI tool.** Calculated and corrected. | Calculated. docs/next_version/anchor_c; which_ground/SAND_DAY.md |
| 37 | 24 Dec | How much slow turning helps a drill, guessed in two sums: 0 and 50 of 100 settled garden soils. | 17 measurements by others: a turning cone keeps 10 to 50 % of its push. One of our sums had let it shrink towards zero. | New: 15 and 24 of 100 get past 2 cm, 1 to 8 of 100 get 5 cm deep. Later that day 9 and 21, because the winch cannot hold so gentle a pull. Predictions written down before the drill test. | **AI tool.** Searched, made the sums, found its own mistake. | Calculated. docs/next_version/drill_bite/turning/TURNING.md |

37 entries: 5 student alone, 9 AI tool alone, 22 both, 1 not known. In 9 a real part was in the hand, or probably was.

## What the student brought in

Found or decided by the student, not by a program.

| Finding or decision | Date | What it changed |
|---|---|---|
| The box for the leg motor printed badly inside, sat loose and nearly fell out | 20 Dec | It is now held by a screw, in a filled block |
| The drill tip is too blunt and the thread starts too high. Make it sharp | 20 Dec | 0.6 mm point. This overruled an AI review |
| The rope pulls on a cap. It should hold on the body | 20 Dec | The rope goes round a post in the frame |
| A rope needs no screw. Print it in strong plastic, smooth | 21 Dec | No steel part for the rope |
| Nothing that must stay may be held only by a tight fit | 23 Dec | Rule for the dart and for the launcher |
| The 20 cm gear is too big and will wobble | 22 Dec | Three gears of 7 cm |
| Too many parts. It only has to throw and wind in | 8 Dec | 197 different printed parts became 55 |
| Why would the pull go through the drills? It belongs on hard stops | 16 Dec | The arms keep pressing on stops in the frame |
| One strong frame carries everything, covers only cover | 16 Dec | The present build of the dart |
| The motors go inside the drills, and the drills are tapered | 7 Nov | The present drills |
| The line comes off the spool far too hard | by 2 Nov | The reel was thought through again. Today: a light drum that runs free at the throw |
| Collect all faults first, then repair them together | 20 Dec | One new version instead of many |

## Help

| Who | What |
|---|---|
| The student | Goals, rules and choices. Buying, measuring, wiring, printing, putting together. Finding the faults of the first printed dart. The tests in soil and sand, when they are done. |
| An AI tool (Claude) | Most drawings, all long programs, simulations and sums, most checks, and the first draft of this history. It made mistakes: entries 11, 28, 29, 34 and 36. |
| Other people | To be filled in by the student (Q10): what they did, not their names. |

## Risks

Full forms: `docs/safety/RISK_ASSESSMENT.pdf`, `docs/safety/THROWN_POINTS.pdf`. An adult checks and signs them.

| What | What could happen | What we do |
|---|---|---|
| Turning drill | Winds in hair, sleeves, gloves | By hand first, no motor. With a motor: no gloves, hair tied, battery out before touching |
| Sharp points | Cuts, a point through a foot | Cork on the point when carried. Closed shoes. Other hand out of the way |
| Cord or plastic lets go under pull | Flies back into a face | Glasses for everyone. Nobody in line with the cord. Never wrap it round a hand. Stop at the number of the piece |
| Things in the ground, sand | Cable, pipe, glass | Ask the owner. Rake the lane first. Fill the holes |
| Throwing with springs | Can blind or worse. The law may count it as a weapon | Not part of these pages. Not before an adult has settled it in writing and signed the risk form |
