# Numbers that no program of scripts/run_all_checks.sh makes again

Made by scripts/reproduce/ledger.py. S and R marks: appendix D and E of the report. Dates, headings, names of versions and numbers of sections are left out.


## docs/report/GrappStar_Report.md

| Section | Numbers | Source | Where it stands |
|---|---|---|---|
| Summary | 3 | weights chosen for the sum; the answer is checked (S51, S53) | For a rover of 3 kg we put all our guesses into one sum. |
| Summary | 160 | DRAWING: S3, S11, S37 | The anchor, a dart of 160 mm, should turn itself upright, screw two drills into the ground, and later unscrew itself and come home. |
| Summary | 15 | the slope, load or size put into the sum; the answer is checked | Does it turn upright? / on smooth ground, level or sloping by up to 15 degrees, in soil that lets the drills in: after 1409 of 1410 simulated landings / in the same simul |
| Summary | 4 11, 0 1 | GUESS written down before the test (S54) or the plan of the test | Do the drills get in? / mostly not: past 2 cm in roughly 10 to 30 of 100 places in settled, moist garden soil by three sums (three separate calculations), in lawns in 4 t |
| Summary | 75 | MEASURED by others: R1 (the 75 N); 3 to 14 N is a widened range, judged in S30 | How hard in dry sand? / about 6 N, 3 to 14 N is likely, calculated, only if the drills get in / a plough of the same mass was measured at 75 N by others |
| Summary | 55 | DRAWING: S3, S11, S37 | Does the rover stay on its wheels? / a 5 kg rover would tip onto its nose at 27 N / the line would leave 55 cm above the ground |
| Summary | 6 | R28 | As drawn, the present machine would weigh about 6 kg and pull from too high up. |
| Summary | 14 23 243 | MEASURED by others: docs/report/paper/anchors_table.csv | A plain tent stake of 14 g, set by hand 23 cm deep, held 243 N in loam in a test by others [R28]. |
| Summary | 20 | GUESS written down before the test (S54) or the plan of the test | One drill of the dart turned into the garden by hand, 20 minutes. |
| Summary | 5 | GUESS written down before the test (S54) or the plan of the test | A stuck cart of 5 kg in dry sand on two more, then the scoop and ribs on the wheels. |
| 1. What we wanted | 25 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | Too late, after most of the design was done, we read 25 public reports of robots that got stuck [S36]. |
| 1. What we wanted | 9 5 3 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | But 9 were caught on hard things such as rails and pipes, 5 were in mud, and only 3 in loose soil. |
| 1. What we wanted | 40, 104 470 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | Those three weigh 40, 104 and 470 kg, too heavy for our anchor. |
| 1. What we wanted | 1 8 0 8 | MADE by jetson_smart/tools/real_slip.py out of 45 km of recordings by others, not in the project (S55) | With the real pictures the warning came in time in 1 of 8 cases when the wheel speed was known, and in 0 of 8 with the webcam alone. |
| 1. What we wanted | 2.6 | MADE by jetson_smart/tools/real_slip.py out of 45 km of recordings by others, not in the project (S55) | Half of the dig-ins took under 2.6 seconds [S55]. |
| 2. What others did | 250 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | A spring launcher on a rover of half a metre throws a 250 g plough on a line. |
| 2. What others did | 17 15 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | With the anchor the rover climbed a 17 degree slope of artificial Moon soil, without it 15 degrees. |
| 2. What others did | 4 | MEASURED by others: R1; the dart from its drawing (S3) | Anchor / plough, no motor, no battery / two drills, 4 small motors, battery, electronics |
| 2. What others did | 543 6 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | Mass of launcher and winch / 543 g / about 6 kg |
| 2. What others did | 75 58 90 6 3 14 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | Hold in dry sand / 75 N on average, 58 to 90 N / about 6 N, 3 to 14 N |
| 2. What others did | 60 60 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | How that number was made / five level pulls: dragged 60 cm to bury it, then the highest force in up to 60 cm more / calculated pull at which the dart starts to move |
| 2. What others did | 1974, | MEASURED OR WRITTEN by others: R4, R25 | A rocket thrown anchor that rights itself, so that an armoured vehicle can winch itself out: 1974, expired [R25]. |
| 2. What others did | 120 | MEASURED OR WRITTEN by others: R4, R25 | A root-like device that pushes itself into the soil and holds about 120 N upward: 2025 [R4]. |
| 3. How it is drawn to work, step | 24 | DRAWING: S3, S11, S37 | The motor should turn forward and pull a sled (the slider that carries the dart) back against one to three springs, in 24 small steps. |
| 3. How it is drawn to work, step | 40 50 | A LIMIT chosen for the program or the test, see base/spec/D51.md and docs/safety | The program stops at 40 N and never allows more than 50 N. |
| 4. The dart | 50 | DRAWING: S3, S11, S37 | They swing down by 50 degrees, and the tips point back toward the rover. |
| 4. The dart | 75 | the slope, load or size put into the sum; the answer is checked | At 75 N each stop would take about 197 to 199 N. |
| 4. The dart | 10 | A LIMIT chosen for the program or the test, see base/spec/D51.md and docs/safety | If the drills stop early in hard ground, a pull of about 10 N could already be too much for the small motor. |
| 4. The dart | 16 | DRAWING: S3, S11, S37 | The drills are printed screws with a motor inside, 16 mm wide, with a sharp point. |
| 4. The dart | 46.5 | DRAWING, or a depth chosen for the sum (S3, S52) | They are drawn to reach 46.5 mm deep. |
| 5. The launcher | 34 | DRAWING: S3, S11, S37 | The rail stands at 34 degrees, always.](fig/fig02_launcher.jpg "88 mm") |
| 5. The launcher | 2.9 6 | S37 | It would also cost about 2.9 of the 6 kg [S37]. |
| 5. The launcher | 55 | DRAWING: S3, S11, S37 | The line would leave 55 cm above the ground, because the barrel stands on top of the gears. |
| 6. Where we were proved wrong | 23 | A DATE | On 23 and 24 December several further runs of the AI tool were told to attack the work. |
| 6. Where we were proved wrong | 18.1 5.8 | OLD number, withdrawn or shown only as history; see the project's history (git log) | Three springs store 18.1 J, the dart flies 5.8 m / 14.8 J and 4.8 m / second sums from the start: our spring law did not fit the maker's own two limits [S38] / check an i |
| 6. Where we were proved wrong | 49 17 25 7 | OLD number, withdrawn or shown only as history; see the project's history (git log) | The dart holds 49 N in loam and 17 N in dry sand. Older papers and films may still say so / 38 N and 6 N, with wide ranges, and only with the drills all the way in / some |
| 6. Where we were proved wrong | 0 50 2 5 2 | OLD number, withdrawn or shown only as history; see the project's history (git log) | The drills go in / open, mostly no in settled soil: past 2 cm in roughly 10 to 30 of 100 places in settled, moist garden soil by three sums, with the leg out in front and |
| 6. Where we were proved wrong | 170 10 15 414 880, | OLD number, withdrawn or shown only as history; see the project's history (git log) | It turns upright in all 170 runs / on slopes of 10 to 15 degrees only 414 of 880, with program 4.7 / a simulation with the dart's real program on slopes and rough ground  |
| 6. Where we were proved wrong | 5.5 9 15 12 7.4 | OLD number, withdrawn or shown only as history; see the project's history (git log) | The drills need 5.5 s / 9 to 15 s, a careful guess / the motor's speed was the one at 12 V, the dart has 7.4 V [S38] |
| 6. Where we were proved wrong | 10 56 30 | OLD number, withdrawn or shown only as history; see the project's history (git log) | A stuck 10 kg rover needs 56 N / about 118 N with locked wheels, about 30 N if they turn slowly / two teams found the same mistake: the old number came from one car pulle |
| 6. Where we were proved wrong | 40 | OLD number, withdrawn or shown only as history; see the project's history (git log) | Turning wheels save 40 % / withdrawn / the source says it for tracks and says that it does not hold for wheels / read the sentence after the one you like |
| 6. Where we were proved wrong | 60 120 60 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | Our drills are tested against a plough, stop at 60 cm / both up to 120 cm, best pull of each / the rivals began to measure only after 60 cm [R1] [S39] / our rule had near |
| 6. Where we were proved wrong | 112 610 | MADE once with the old launcher program 1.11, which is no longer in the folder; the same test with the program of today runs here (S40) | The launcher's program passed all its tests / with one sticking contact 112 of 610 draws ended in a shot nobody had ordered. None in 2,440 after the repair / a reviewer w |
| 6. Where we were proved wrong | 55 30 55 25 38 | OLD number, withdrawn or shown only as history; see the project's history (git log) | A light launcher with a scoop holds 55 N in dry sand / about 30 N. 55 N belongs to a bigger scoop that this launcher cannot throw / two sums for the small one give 25 and |
| 6. Where we were proved wrong | 2 100 | MADE by docs/next_version/drill_bite (timeline, turning, hold_there) and docs/review/attack_dart, they run here, some only with the word more; taken out of their tables by hand (S33, S49, S50) | To get the drills in, let them turn longer: number one on our list of free tricks / at most 2 more soils in 100. The steady pull on the line helps more / the same team fo |
| 7.1 Throw | 0.25 1.5 0.5 | GUESS or data sheet, an input of the sums (S12, S30) | The bars show what happens when the soft finger brakes the drum less (0.25 N) or more (1.5 N) than the assumed 0.5 N.](fig/fig09_range.png "118 mm") |
| 7.2 Turning upright | 25 | DRAWING, or a depth chosen for the sum (S3, S52) | Simulated landings after which the dart stood upright with both drills at least 25 mm deep, on the same ground with the old and the new dart program. |
| 7.2 Turning upright | 4.7 | see S35; the count itself is checked above | Program 4.7 compared its tilt with level ground. |
| 7.2 Turning upright | 4.8 | see S35; the count itself is checked above | Program 4.8 looks at how far the dart has turned. |
| 7.2 Turning upright | 15 | see S35; the count itself is checked above | Now smooth slopes of up to 15 degrees work in the simulation. |
| 7.2 Turning upright | 4.8 56 580 2 | MADE by kedge/sim_righting/ground_check/run_ground.mjs with program 4.7 and on all rough ground, over an hour, not run here (S35) | There 4.8 also takes a crooked dart for upright more often: 56 of 580 landings on rough ground, before 2 (the figure shows three of the seven kinds). |
| 7.2 Turning upright | 2 | MADE by the same landing simulation, not run here (S35) | The line must lie loose: with 2 N of pull it fails. |
| 7.3 Do the drills bite? | 0.2 20 | MADE by docs/next_version/drill_bite (timeline, turning, hold_there) and docs/review/attack_dart, they run here, some only with the word more; taken out of their tables by hand (S33, S49, S50) | Only the weight of the dart pushes a drill, along the drill about 0.2 N, the weight of 20 g. |
| 7.3 Do the drills bite? | 1 0.2 0.6 3 1.3 1.8 | MADE by docs/next_version/drill_bite (timeline, turning, hold_there) and docs/review/attack_dart, they run here, some only with the word more; taken out of their tables by hand (S33, S49, S50) | With 1 N on the line it is 0.2 to 0.6 N, with 3 N 1.3 to 1.8 N. |
| 7.3 Do the drills bite? | 1 | S50 | But more than about 1 N at the start is not useful, because the dart then slides away. |
| 7.3 Do the drills bite? | 17 | MEASURED by others: S50 and S53 | On 24 December both sums were corrected with 17 measurements by others of how much turning helps [S50]. |
| 7.3 Do the drills bite? | 90 1 2 | MADE by docs/next_version/drill_bite (timeline, turning, hold_there) and docs/review/attack_dart, they run here, some only with the word more; taken out of their tables by hand (S33, S49, S50) | Now they say, for 90 seconds with 1 N, later 2 N, on the line: |
| 7.3 Do the drills bite? | 2 2 | the slope, load or size put into the sum; the answer is checked | Ground / First sum: past 2 cm / all the way in / Second sum: past 2 cm / all the way in |
| 7.3 Do the drills bite? | 38 | repeated from section 7.4, checked there | The 38 N are for drills all the way in. |
| 7.3 Do the drills bite? | 1 2 2 | MADE by docs/next_version/drill_bite (timeline, turning, hold_there) and docs/review/attack_dart, they run here, some only with the word more; taken out of their tables by hand (S33, S49, S50) | One change of the program is worth trying, by our sums: a steady pull on the line instead of pulses. 1 N as soon as the arms are down, 2 N only when the drills are 2 cm i |
| 7.4 How hard does the dart hold? | 200 | A NUMBER CHOSEN for the sum (S30) | Then the whole dart is balanced: weight, belly, tail, both drills and the line, for 200 random soils of each kind [S30]. |
| 7.4 How hard does the dart hold? | 28 4 26 3 61 8 | MADE by kedge/soil/dart_hold.py (runs here) with other values put in by hand, or by the landing simulation (S30, S56) | In garden soil nearly all of the hold is stickiness: with 28 degrees of friction our sum gives 4 N without any, 26 N with 3 kPa and 61 N with 8. |
| 7.4 How hard does the dart hold? | 6 | MADE by kedge/soil/dart_hold.py (runs here) with other values put in by hand, or by the landing simulation (S30, S56) | The line is taken as rising by 6 degrees. |
| 7.4 How hard does the dart hold? | 28 1 6 | MADE by kedge/soil/dart_hold.py (runs here) with other values put in by hand, or by the landing simulation (S30, S56) | At 28 degrees, with the rover 1 m away, the hold falls by only 6 %. |
| 7.4 How hard does the dart hold? | 60 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | The plough was measured by others (R1), as the highest force after 60 cm of dragging, so the two are not made in the same way.](fig/fig11_soil.png "112 mm") |
| 7.4 How hard does the dart hold? | 3 5 | MADE by kedge/soil/dart_hold.py (runs here) with other values put in by hand, or by the landing simulation (S30, S56) | In the simulated tow the dart may also slide 3 to 5 cm once, with a jerk, before it holds [S56]. |
| 7.5 How our guesses compare with | 126 12 96 9 | COUNTED while reading: S57 (docs/report/is_it_normal/pulls_of_others.csv) | We read 126 pulls of small things out of 12 open sources: sticks, pipes, blades, spikes, augers, root models. 96 of them, from 9 sources, can stand on one scale: force di |
| 7.5 How our guesses compare with | 2.3 0.3 16.5 0.2 | GUESS, the team's judgement (S34, S43) | Without it, our thick test stick falls from 2.3 to 0.3 kg in damp sand and from 16.5 to 0.2 kg in lawn, by our sum. |
| 7.6 Does the rover stay on its w | 55 | DRAWING: S3, S11, S37 | The line would leave 55 cm above the ground and levers the rover onto its nose. |
| 7.6 Does the rover stay on its w | 30 | MADE by docs/rover/sums, runs here (S31), or a length chosen for the sum | With 30 cm between the axles the rear wheels lift at 22 N (3 kg rover), 27 N (5 kg), 40 N (10 kg) and 53 N (15 kg) [S31]. |
| 8. How much pull does a stuck ro | 0.84 0.97 | MEASURED by others: R26 | One locked wheel, dragged through dry sand in a laboratory, needed 0.84 to 0.97 times its weight, measured by others [R26]. |
| 8. How much pull does a stuck ro | 0.3 | GUESS, the team's judgement (S34, S43) | For wheels that turn slowly while the winch pulls we use 0.3 times the weight. |
| 8. How much pull does a stuck ro | 0 0.8 | GUESS, the team's judgement (S34, S43) | That number is our judgement (0 to 0.8). |
| 8. How much pull does a stuck ro | 2 10 | the slope, load or size put into the sum; the answer is checked | Pull in N, rover dug in to the axles, level dry sand / 2 kg / 10 kg |
| 8. How much pull does a stuck ro | 6 3, 5 10 0.25 | MADE by docs/next_version/system_sum and docs/next_version/which_ground/careful.py, they run here, some only with the word more; taken out of their tables by hand (S31, S43) | With its 6 kg on top, rovers of 3, 5 and 10 kg tip first, unless turning wheels need less than 0.25 of the weight. |
| 8. How much pull does a stuck ro | 0.8 5 12 | JUDGEMENT drawn from the sums (S43) | The next machine must be light and pull low: at most 0.8 kg for a rover of up to 5 kg, the line 12 cm above the sand or lower. |
| 8. How much pull does a stuck ro | 0.3 | GUESS, the team's judgement (S34, S43) | All of this hangs on the judged 0.3. |
| 8. How much pull does a stuck ro | 104 3.0 | MADE by docs/next_version/light_launcher/round2 and docs/next_version/which_way, they run here, some only with the word more; rounded by hand (S41, S51) | - A light launcher [S41] throws a scoop of 104 g for 3.0 m with one steel spring. |
| 8. How much pull does a stuck ro | 30 55, | MADE by docs/next_version/light_launcher/round2 and docs/next_version/which_way, they run here, some only with the word more; rounded by hand (S41, S51) | The scoop holds about 30 N by our sums, not 55, if it digs in. |
| 8. How much pull does a stuck ro | 0.32 | GUESS, the team's judgement (S34, S43) | Whether so light a blade digs in is open: by our strictest sum it slides in 77 of 100 dry sands with an edge of 0.5 mm and in 10 with the new one of 0.32 mm. |
| 8. How much pull does a stuck ro | 15 | MADE by docs/next_version/which_way and wheels_first, they run here, some only with the word more; taken out of their tables by hand (S51, S58, S59) | We count 15. |
| 8. How much pull does a stuck ro | 12 17 100 | S41 S58 | Thrown it is worse: the same simulation, now in sand, lets it hold after only 12 to 17 of 100 throws. |
| 8. How much pull does a stuck ro | 10 100 100, 85 | S41 S58 | Laid down by hand the heavier one holds in 10 to 100 of 100, we plan with 85. |
| 8. How much pull does a stuck ro | 100 10 | S41 S58 | Of 100 missions with the launcher about 10 would work, not half as we first wrote. |
| 8. How much pull does a stuck ro | 2, 3 5 | weights chosen for the sum (S41, S43) | If it holds, it frees a rover of 2, 3 or 5 kg on the level only if turning wheels need less than 0.72, 0.53 or 0.35 of the weight, with half as much hold again in reserve |
| 8. How much pull does a stuck ro | 15 | weights chosen for the sum (S41, S43) | On a slope of 15 degrees it is not enough. |
| 8. How much pull does a stuck ro | 3 | weights chosen for the sum; the answer is checked (S51, S53) | We put our guesses for a rover of 3 kg into one sum. |
| 8. How much pull does a stuck ro | 32 | S51 S58 | Until 24 December we counted half of the 32 for a thrown scoop. |
| 8. How much pull does a stuck ro | 40 74 | MADE by docs/next_version/which_way and wheels_first, they run here, some only with the word more; taken out of their tables by hand (S51, S58, S59) | If one guess changes, "none" lies between 40 and 74. |
| 8. How much pull does a stuck ro | 30 17 32 | MADE by docs/next_version/which_way and wheels_first, they run here, some only with the word more; taken out of their tables by hand (S51, S58, S59) | If the scoop holds 30 % less, only 17 of its 32 are left. |
| 8. How much pull does a stuck ro | 41, | OLD number, withdrawn or shown only as history; see the project's history (git log) | One day earlier the screw was in front with 41, until measurements by others showed that turning helps it less than we had thought. |
| 8. How much pull does a stuck ro | 18 3 15 5 | MEASURED by others: S50 and S53 | By a sum that fits 18 measurements by others, a rover of 3 kg on ribbed wheels 15 cm high and 5 cm wide would need help in at most about 1 of 100 gentle crossings, on the |
| 8. How much pull does a stuck ro | 8 8 46 | MADE by docs/next_version/which_way and wheels_first, they run here, some only with the word more; taken out of their tables by hand (S51, S58, S59) | A printed ring of ribs would bring the narrow wheel to about 8 (8 to 46). |
| 8. How much pull does a stuck ro | 12 84 6 75 24 34 | MEASURED by others: S59 | It must have many ribs: on a slope of 12 degrees a smooth wheel lost 84 % of its way, with 6 low ribs 75 %, with 24 ribs 34 %, measured by others [S59]. |
| 8. How much pull does a stuck ro | 15 | S53 S59 | Over 15 degrees of loose sand no wheel here is safe. |
| 8. How much pull does a stuck ro | 0.4 | SUM TO DO BY HAND: 0.25 kg x 1.62 m/s2 | The dart would weigh 0.4 N there, and nothing would push its drills in. |
| 9. The programs | 112 610 | MADE once with the old launcher program 1.11, which is no longer in the folder; the same test with the program of today runs here (S40) | The same against a second model of the machine, with sticking contacts, power cuts and swapped wires / no shot nobody ordered in 2,440 draws, before the repair 112 in 610 |
| 9. The programs | 2 300 | MADE once by the random search in firmware/base/test, settings changed by hand (firmware/base/REPORT.md) | When the program was told the wrong number of springs, 2 of 300 simulated launchers let go during the draw. |
| 10. What was really built and me | 8 20 27 180 | MEASURED by the student: S23 | Current of a worm motor at 8 V / 20 to 27 mA free, about 180 mA stalled / [S23] |
| 10. What was really built and me | 8 60 70 700 | MEASURED by the student: S23 | Current of the pair of drill motors at 8 V / 60 to 70 mA free, about 700 mA stalled / [S23] |
| 10. What was really built and me | 0.32 73 | MEASURED by the student: S22 | Rover camera calibrated / error 0.32 pixels, field of view 73 degrees / [S22] |
| 10. What was really built and me | 10 22,000 0 | MEASURED by the student: S22 | Launcher board and rover computer joined by USB, 10 minutes / about 22,000 orders, 0 errors (bare board, older program) / [S22] |
| 10. What was really built and me | 40 127 0 40 | MEASURED by the student: S22 | Dart board over WiFi, 40 s / 127 answers, 0 errors (bare board, older program). The board was very hot after 40 minutes, cause unknown / [S22] |
| 11. What comes first | 1 150 300 1 20 150 26 50 150 2 2 3 50 | GUESS written down before the test (S54) or the plan of the test | 1 / One printed drill, turned into the garden by hand with 150 g, 300 g and 1 kg of push [S45] / 20 minutes / if the drills are out. 150 g is more than the dart has: at t |
| 11. What comes first | 0.9 3 2.5 2 3 8 10 80 100 39 | PLAN of a test (S45, S47) | 1b / The small screw, turned in by hand, pressed with 0.9 kg like a rover of 3 kg can, then pulled where it stopped / one hour / if the screw stays in the race: it must h |
| 11. What comes first | 2 12 36 5 100 | PLAN of a test (S60) | 2 / Garden pulls. A printed thick stick, a long screw and a middle stick as thick as the screw's core, 12 rounds, 36 pulls [S60] / two mornings / if a thread holds more t |
| 11. What comes first | 3 185 5 1 2 0.7 1.4 | PLAN of a test (S45, S47) | 3 / The wheel test [S47]. A small cart of 185 g in salt on the kitchen table, dug in, pulled with locked and with free wheels. Then 5 kg in dry sand: morning 1 the wheels |
| 11. What comes first | 4 10 | PLAN of a test (S45, S47) | 4 / Finish the plastic dart, weigh it, let it stand up on a slope of 10 degrees / some days / the simulation of section 7.2 |
| 11. What comes first | 5 1 | PLAN of a test (S45, S47) | 5 / Weigh the springs and the wiper motor / 1 hour / the two largest guesses in the launcher |
| 11. What comes first | 6 | PLAN of a test (S45, S47) | 6 / Dart against plough against scoop, one rule for all / two days / the main question below |
| 11. What comes first | 1, 120 | A RULE OR A NAME, no result | Main question 1, fixed before the first pull: which anchor, dart or plough, reaches the higher pull in settled, moist garden soil, when it may move up to 120 cm? |
| 11. What comes first | 2 | A RULE OR A NAME, no result | Main question 2: the same in loose dry sand, with the scoop as well. |
| 11. What comes first | 30 2 | MADE by testkit (the 28 %) and docs/review/peer_review/sums/power.py | With ten pulls each and a scatter of 30 % (a guess), a factor of 2 between two anchors is found nearly always, a factor of 1.5 in 77 % of cases, 25 % more in only 30 %. |
| 11. What comes first | 15 | A CHOICE, or a word about how to read the report | So do 15. |
| 11. What comes first | 4 39 | A LIMIT chosen for the program or the test, see base/spec/D51.md and docs/safety | The frame in plain plastic (PLA) may be pulled with 4 kg, about 39 N, and the strong black dart too, because the sleeve of its drills is thin. |
| 11. What comes first | 90 100 | MADE by docs/next_version/drill_bite/hold_there/hold.py, runs here: 8 and 6 of 100 hold 38 N, so more than 90 do not | At the depth the drills reach by themselves, that is enough in more than 90 of 100 soils. |
| 11. What comes first | 39 | A LIMIT chosen for the program or the test, see base/spec/D51.md and docs/safety | Pressed in all the way, about half of all gardens would show only "at least 39 N". |
| 11. What comes first | 39 | A RULE of the test: the limit of the plastic frame | We report it like that: how many of the ten held 39 N, and the middle one only if more than half let go before. |
| 11. What comes first | 2 3 0.31 5 | GUESS, the team's judgement (S34, S43) | If turned wheels still need more than half of the weight (rover of 2 or 3 kg) or 0.31 (5 kg), no light anchor of ours is enough in sand [S51], and we say so. |
| 12. What is untested, and known  | 6 4.5 12 | GUESS or data sheet, an input of the sums (S12, S30) | Six numbers matter most: if the drills bite, how sticky the soil is, the drag of turning wheels, the strength of the springs, that of the wiper motor (guessed 6 N m, 4.5  |
| 12. What is untested, and known  | 100 | A CHOICE, or a word about how to read the report | Our shares "of 100" are guesses pushed through a sum. |
| 12. What is untested, and known  | 5 | JUDGEMENT drawn from the sums (S43) | It needs good ground within 5 m. |
| 12. What is untested, and known  | 50 50 | A LIMIT chosen for the program or the test, see base/spec/D51.md and docs/safety | The pull limit of 50 N is far below what a 50 kg rover needs. |
| 12. What is untested, and known  | 80 150 50 150 | the limits: base/spec/D51.md and S56; the factors are checked | Line post in the tail / factor 1.65 to 2.5 at 75 N. The allowed stress of the printed nylon is taken from data sheets with a cut for the layers. Our rope test will pull 8 |
| 12. What is untested, and known  | 0.78 | MADE by the strength sums of the dart (S4, kedge/phys37), needs drawing programs, not run here | Small socket between leg motor and leg / gives first at the hardest push, factor 0.78 without friction. Made to be replaced |
| 12. What is untested, and known  | 0.14 0.21 15 30 | MADE by the strength sums of the dart (S4, kedge/phys37), needs drawing programs, not run here | Leg on its back / needs up to 0.14 of the motor's 0.21 N m. On a 15 degree slope a motor 30 % weaker fails |
| 12. What is untested, and known  | 1 4 | MADE by the strength sums of the dart (S4, kedge/phys37), needs drawing programs, not run here | Earth on the arm stops / 1 mm leaves an arm 4 degrees short. The stops must be brushed after every throw |
| 13. Safety | 8.5 | A SAFETY RULE: docs/safety | (The safety papers use a careful 8.5 J on purpose.) That can take out an eye. |
| 13. Safety | 10 | A SAFETY RULE: docs/safety | The launcher counts as loaded from the moment the draw begins, for at most 10 minutes, never in the hot sun. |
| 13. Safety | 20 10 | A SAFETY RULE: docs/safety | The free zone is 20 m long and 10 m wide. |
| 13. Safety | 1 3 15 | A SAFETY RULE: docs/safety | Only the 1 mm line of the project is used for pulls: 3 m of nylon cord at 15 kg would store more energy than the dart carries. |
| Appendix A. Size, mass, print ti | 160 64.7 43 239 279 | DRAWING: S3, S11, S37 | Size / 160 mm long, 64.7 mm wide, 43 mm high when folded / floor plate 239 x 279 mm / [S3] [S11] |
| Appendix A. Size, mass, print ti | 252 6 5.5 6.4 | MADE by the drawing programs (S2), needs CAD; the sum of the second mass runs here | Mass, from the drawing / 252 g (round 11); 255 g for the version that was printed in plastic and used in the throw sums / about 6 kg with the motor, without a battery (5. |
| Appendix A. Size, mass, print ti | 8, 5 7 57 20 | COUNTED in the drawing: S10, S11 | Screws M3 x 8, brass inserts / 5 and 7 / 57 and 20 / [S10] [S11] |
| Appendix A. Size, mass, print ti | 10 143 | MADE by the slicing program for each plate (S10, S15), not run here | Print time / about 10 h / about 143 h / [S10] [S15] |
| Appendix A. Size, mass, print ti | 140 5.1 | MADE by the slicing program for each plate (S10, S15), not run here | Plastic / about 140 g with supports / about 5.1 kg / [S10] [S15] |
| Appendix A. Size, mass, print ti | 956 | a list of the team: S29 | Shop price of all parts together / about A$956 used, no labour, no postage. The team's own list, no open source / / [S29] |
| Appendix A. Size, mass, print ti | 202 197 213 | MADE by the slicing program for each plate (S10, S15), not run here | Launcher D50 / aims up and down / 202 printed pieces (197 different parts), 213 hours of printing |
| Appendix B. The models, and sums | 0.30 | GUESS or data sheet, an input of the sums (S12) | Throw [S12] / spring force, friction, sled, drum that spins up, gravity, air, drag and weight of the line / spring from a data sheet; friction 0.30; brake on the drum; wi |
| Appendix B. The models, and sums | 4.0 0.114 24 265 | DATA SHEET of the spring maker, and the law fitted to it (S38) | F = 4.0 N + 0.114 N for each mm, from 24 to 265 mm: |
| Appendix B. The models, and sums | 6.7 34.2 2 0.241 4.9 | SUM TO DO BY HAND, written out in the report; 9 to 15 s is a guess | (6.7 + 34.2) / 2 x 0.241 m = 4.9 J. |
| Appendix B. The models, and sums | 0.92 | SUM TO DO BY HAND, written out in the report; 9 to 15 s is a guess | Without line and air the dart flies 5.5 m in 0.92 s. |
| Appendix B. The models, and sums | 0.46 0.255 1.8 5.5 1.8 0.92 0.92 2 4.7 | SUM TO DO BY HAND, written out in the report | The brake on the drum pulls at the line with 0.46 N: 0.46 / 0.255 = 1.8 m/s for each second. 5.5 - 1.8 x 0.92 x 0.92 / 2 = 4.7 m. |
| Appendix B. The models, and sums | 61 12 5.1 | SUM TO DO BY HAND, written out in the report; 9 to 15 s is a guess | The drill is 61 mm long in the soil, one turn is 12 mm, so 5.1 turns. |
| Appendix B. The models, and sums | 7.4 60 5.1 | SUM TO DO BY HAND, written out in the report; 9 to 15 s is a guess | At 7.4 V the free motor makes about 60 turns a minute: 5.1 s if every turn bites and nothing slows it. |
| Appendix B. The models, and sums | 9 15 | SUM TO DO BY HAND, written out in the report; 9 to 15 s is a guess | We write 9 to 15 s. |
| Appendix B. The models, and sums | 14.7 | SUM TO DO BY HAND, written out in the report; 9 to 15 s is a guess | The finger sits 14.7 mm from the axle: 2.89 / 0.0147 = 197 to 199 N. |
| Appendix B. The models, and sums | 6 12 1.5 | GUESS or data sheet, an input of the sums (S12, S30) | The winch motor is taken as 6 N m and 12 A when held, 1.5 A when free. |
| Appendix B. The models, and sums | 1977, | A FORMULA out of a book | Wedge of soil in front of one drill (after McKyes and Ali 1977, written from memory by the tool and compared with published curves): |
| Appendix B. The models, and sums | 2 3 | A FORMULA out of a book | W = g z r/2 (w + 2s/3) weight of the wedge |
| Appendix B. The models, and sums | 1 | A FORMULA out of a book | C = c z (1 + cot b cot(b + f)) (w + s) stickiness on its base |
| Appendix B. The models, and sums | 2 | A FORMULA out of a book | r = z (cot a + cot b) s = z root(cot2 b + 2 cot a cot b) |
| Appendix B. The models, and sums | 46 16 50 0 3 8 27 33 | GUESS or data sheet, an input of the sums (S12, S30) | z depth 46 mm, w width 16 mm, a lean 50 degrees, d friction on the drill (taken as 0), b the slip angle that gives the smallest H, c stickiness 3 to 8 kPa, f friction ang |
| Appendix B. The models, and sums | 46 | DRAWING, an input of kedge/soil/dart_hold.py | The drills stand 46 mm apart, and where one shared wedge is weaker than two, it counts. |
| Appendix B. The models, and sums | 18 | DRAWING, an input of kedge/soil/dart_hold.py | The nose then tips up before both drills reach H, because the line pulls 18 mm above the ground and the drills hold below it. |
| Appendix B. The models, and sums | 5 28 | the slope, load or size put into the sum; the answer is checked | For c 5 kPa and f 28 degrees it gives 30 to 41 N for the whole dart. |
| Appendix C. Tables for the tests | 0 11 | PLAN of the tests, or repeated from section 7 | The numbers 0 to 11 are those of the test kit (`testkit`). "Model says" was filled in before the tests. |
| Appendix C. Tables for the tests | 0 3 252 255 | MADE by the drawing programs (S2), needs CAD; the sum of the second mass runs here | 0 / Mass of the dart as flown / kitchen scale / 3 / 252 to 255 g |
| Appendix C. Tables for the tests | 6 3 3 | PLAN of the tests, or repeated from section 7 | 1a / Spring force against stretch / hang known weights, 6 points / 3 springs, 3 runs each / 9.9 J for 2 springs |
| Appendix C. Tables for the tests | 1, 2, 3 240 10 | PLAN of the tests, or repeated from section 7 | 1b to 1d / Speed with 1, 2, 3 springs / phone at 240 pictures a second, ruler in the picture / 10 each / 3.8, 6.0, 7.2 m/s |
| Appendix C. Tables for the tests | 1, 2, 3 10 0.1 | PLAN of the tests, or repeated from section 7 | 1e to 1g / Distance with 1, 2, 3 springs / tape, line on / 10 each / 1.7, 3.5, 4.8 m; from the floor about 0.1 m less |
| Appendix C. Tables for the tests | 10 30 | PLAN of the tests, or repeated from section 7 | 2a, 2b / Turns upright, loam and sand / from real landings, also on a slope of 10 degrees / 30 / nearly always on smooth ground |
| Appendix C. Tables for the tests | 8.8 | MADE by the same landing simulation, not read again here (S35) | 2c / Time to turn upright / video / same shots / median 8.8 s, simulation only |
| Appendix C. Tables for the tests | 15 | PLAN of the tests, or repeated from section 7 | 3a / Drills go in, slack line, loam / depth with a ruler, seconds / 15 / may skate |
| Appendix C. Tables for the tests | 300 100 200 15 100, 200 300 | PLAN of the tests, or repeated from section 7 | 3b / Drills go in, 300 g pull, loam / same, also with 100 g, then 200 g / 15 / with 100, then 200 g past 2 cm: 15 and 24 %. With 300 g it may slide |
| Appendix C. Tables for the tests | 15 15 | PLAN of the tests, or repeated from section 7 | 3c / 3a and 3b in sand / same / 15 and 15 / mostly yes |
| Appendix C. Tables for the tests | 5 120 10 5 | PLAN of the tests, or repeated from section 7 | 4a / Pull in the first 5 cm and highest up to 120 cm, settled moist loam / luggage scale, fresh spot each time, write down the depth / 10 / first 5 cm: 2 or 10 N at the d |
| Appendix C. Tables for the tests | 10 | PLAN of the tests, or repeated from section 7 | 4b / The same, dry sand / same, plastic frame is enough / 10 / 6 N, likely 3 to 14 N |
| Appendix C. Tables for the tests | 120 10 75 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | 5a, 5b / Printed plough of the same mass, loam and sand / same day, in pairs with the dart, up to 120 cm / 10 / no model; about 75 N in sand in [R1] |
| Appendix C. Tables for the tests | 6 | PLAN of the tests, or repeated from section 7 | 6 / Unscrews and comes free / after each pull / all / should work |
| Appendix C. Tables for the tests | 7 5 40 50 | A LIMIT chosen for the program or the test, see base/spec/D51.md and docs/safety | 7 / Tow: time and distance / rover on soil, wheels rolling freely, then turning slowly / 5 each / limit 40 to 50 N |
| Appendix C. Tables for the tests | 8 5 | PLAN of the tests, or repeated from section 7 | 8 / Steepest slope with and without the anchor / a bank / 5 each / no model |
| Appendix C. Tables for the tests | 9 6 5 | PLAN of the tests, or repeated from section 7 | 9 / Line force from the motor current / against the scale, 6 loads / 5 each / 16.6 N per ampere |
| Appendix C. Tables for the tests | 10 20 | PLAN of the tests, or repeated from section 7 | 10 / Whole cycle without a hand on it / full mission / 20 in a row / 23 of 23 in software |
| Appendix C. Tables for the tests | 11 20 | PLAN of the tests, or repeated from section 7 | 11 / Damage / look at every printed part / after 20 cycles / unknown |
| Appendix C. Tables for the tests | 95 | PLAN of the tests, or repeated from section 7 | No. / Mean or count / Standard deviation / 95 % interval / Failures / Date, video |
| Appendix C. Tables for the tests | 100 | PLAN of the tests, or repeated from section 7 | Water in percent is the lost mass divided by the dry mass, times 100. |

## docs/report/short/SHORT_REPORT.md

| Section | Numbers | Source | Where it stands |
|---|---|---|---|
| What we drew | 16 | DRAWING: S3, S11, S37 | The anchor looks like a small torpedo, 16 centimetres long, about as long as a pencil. |
| What we drew | 5 8 | A RULE OR A NAME, no result | (5 to 8 sentences) |
| Three times we were wrong | 49 | OLD number, withdrawn or shown only as history; see the project's history (git log) | For weeks a computer model said that the dart holds 49 N in garden soil. |
| Three times we were wrong | 49 | OLD number, withdrawn or shown only as history; see the project's history (git log) | Then somebody asked where the 49 came from. |
| Three times we were wrong | 25 | OLD number, withdrawn or shown only as history; see the project's history (git log) | There it was: a line that said that each drill can hold 25 N. |
| Three times we were wrong | 50 | OLD number, shown only as history | Two drills make 50 N, a little less because the body drags on the ground. |
| Three times we were wrong | 302 38.4 | DATA SHEET of the spring maker, and the law fitted to it (S38) | The maker of our springs gives two limits: pull no further than 302 millimetres, and no harder than 38.4 N. |
| Three times we were wrong | 18.1 5.8 | OLD number, withdrawn or shown only as history; see the project's history (git log) | With the right rule the three springs should store 14.8 joules, not 18.1, and the dart should fly 4.8 metres, not 5.8. |
| Three times we were wrong | 170 170 | OLD number, withdrawn or shown only as history; see the project's history (git log) | There the dart got up after 170 of 170 landings. |
| Three times we were wrong | 414 880 | MADE by kedge/sim_righting/ground_check/run_ground.mjs with program 4.7 and on all rough ground, over an hour, not run here (S35) | On slopes like a steep garden path it got up only after 414 of 880 landings. |
| Three times we were wrong | 5 8 | A RULE OR A NAME, no result | (5 to 8 sentences) |
| Who gets stuck at all? | 25 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | We read 25 public reports. |
| Who gets stuck at all? | 3 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | Only 3 of those robots were in loose soil. |
| Who gets stuck at all? | 25 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | Our anchor would have helped none of the 25. |
| Who gets stuck at all? | 40 | COUNTED while reading: S36 (25 reports), S34 (22 cases) | Even the three in loose soil were too heavy for it: 40 kilograms and more. |
| What others measured, and what w | 5 | GUESS written down before the test (S54) or the plan of the test | ![Needed: our test cart of 5 kilograms, sunk to its axles in level dry sand. |
| What others measured, and what w | 75 | MEASURED by others: R1 (docs/report/paper/anchors_table.csv) | In dry beach sand it held 75 N on average. |
| What others measured, and what w | 14 108 243 | MEASURED by others: docs/report/paper/anchors_table.csv | - A plain tent stake of 14 grams, set by hand, held 108 N in sandy soil and 243 N in firmer garden soil. |
| What others measured, and what w | 96 | COUNTED while reading: S57 (docs/report/is_it_normal/pulls_of_others.csv) | - We put our guesses for sticks and screws beside 96 pulls that others measured. |
| What others measured, and what w | 0.84 0.97 | MEASURED by others: R26 | - Others measured that a wheel which is locked and dragged through dry sand needs nearly its whole weight as pull: 0.84 to 0.97 of it. |
| So what gets it out? | 3 15 5 1 100 | weights chosen for the sum; the answer is checked (S51, S53) | By our sums a robot of 3 kilograms on ribbed wheels, 15 centimetres high and 5 wide, needs help in at most about 1 of 100 crossings of dry sand. |
| So what gets it out? | 6 24 | MEASURED by others: S59 | Ribs do much of it, but it takes many: tests by others show that 6 bring little and 24 a lot. |
| So what gets it out? | 1 8 | MADE by jetson_smart/tools/real_slip.py out of 45 km of recordings by others, not in the project (S55) | We tried our camera warning on other people's films: it came in time in 1 of 8 cases at best. |
| So what gets it out? | 1 7 | MADE by docs/next_version/scoop_tips and light_launcher, not in the standard run (word: more), taken out of their tables by hand (S41, S58) | Thrown, by our sums, it holds only about 1 time in 7. |
| So what gets it out? | 30 | MADE by docs/next_version/scoop_tips and light_launcher, not in the standard run (word: more), taken out of their tables by hand (S41, S58) | When it digs in, it should hold about 30 N. |
| So what gets it out? | 3 2 4 | DRAWING, or a depth chosen for the sum (S3, S52) | By our sums a robot of 3 kilograms gets it only 2 to 4 centimetres deep. |
| So what gets it out? | 6 | DRAWING: S3, S11, S37 | As drawn it would weigh about 6 kilograms, and its line would pull so high up that a small robot would tip over. |
| So what gets it out? | 3 | weights chosen for the sum; the answer is checked (S51, S53) | We put all our guesses for a robot of 3 kilograms into one sum. |
| So what gets it out? | 30 17 32 | MADE by docs/next_version/which_way and wheels_first, they run here, some only with the word more; taken out of their tables by hand (S51, S58, S59) | These are guesses: if the scoop holds 30 percent less, only 17 of its 32 are left. |
| What will be measured in January | 4.3 | GUESS written down before the test (S54) or the plan of the test | If the heavier scoop holds less than 4.3 kilograms, scoops are out. |
| What will be measured in January | 2.5 | PLAN of a test (S45, S47) | If the screw does not hold 2.5 kilograms where it stops, the screw is out. |
| What will be measured in January | 150 0 3 3 | GUESS written down before the test (S54) | One drill of the dart, turned into the garden by hand, pushed with 150 grams. Does it pull itself in? / 0 to 3 of 3 tries / ____ of ____ |
| What will be measured in January | 3 0.9 2 4 | GUESS written down before the test (S54) | The small screw, turned in by hand, pushed like a 3 kilogram robot can, 0.9 kilograms. What does it hold then? How deep? / 2 to 4 cm / ____ cm ____ kg |
| What will be measured in January | 2.5 8 12 6.1 | GUESS written down before the test (S54) | A printed stick, 2.5 cm thick, 8 cm deep in garden soil. Pull it out sideways, middle of 12 tries / 6.1 kilograms / ____ kg |
| What will be measured in January | 5 5.0 49 | GUESS written down before the test (S54) | A cart of 5 kilograms, sunk in dry sand. Pull with locked wheels / 5.0 kilograms (49 N) / ____ kg |
| What will be measured in January | 2.8 | GUESS written down before the test (S54) | The same cart, wheels free / 2.8 kilograms / ____ kg |
| What will be measured in January | 1.7 | GUESS written down before the test (S54) | The same cart, a helper turns the wheels / 1.7 kilograms / ____ kg |
| What will be measured in January | 140 5.5 | GUESS written down before the test (S54) | A heavier scoop, 140 grams, laid out by hand in the same sand / 5.5 kilograms / ____ kg |

## docs/report/paper/paper/paper.tex

| Section | Numbers | Source | Where it stands |
|---|---|---|---|
| top | 16 24 75 | PLAN of the test, fixed before it | Write them in the past only if it was really done like this} In one garden, screws of 16 and 24 mm width will be pulled level beside plain pegs of the same outside width  |
| top | 0.8 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | A classic formula, with guessed soil values, gives the thin peg about 0.8 of the pull of the full peg, so the test is sized for a difference of that kind. |
| top | 95 95 | PLAN of the test, fixed before it | We will report the two ratios, screw to full peg and screw to thin peg, each with a 95 % range, whatever they are. \iffilled{} The screw held \resRatio{} times the pull o |
| What others measured | 250 58 90 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | A launched plough of 250 g held 75 N on average in dry beach sand (five level pulls of about 58 to 90 N, read off their figure). |
| What others measured | 60 60 300 120 45 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Each value is the highest force during up to 60 cm of pulling, after a first 60 cm of dragging , and a root-like device of 300 g held about 120 N upward from 45 cm depth  |
| What others measured | 32 207 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{Screw against bare shaft.} Model screws in clay held more than a bare shaft , and fins raised the level strength of model piles in sand by 32 to 207 % . |
| What others measured | 1.5 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Pressed down, a threaded pile breaks the soil along a surface wider than its thread , and small threaded model piles carried about 1.5 times as much as plain ones of the  |
| What others measured | 46 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | The nearest study we know pulled 46 steel piles with a welded thread level at three sites . |
| What others measured | 19 34 16 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | A formula without the thread came within $-19$, $+34$ and $-16 %$ of the measured strength on average, and the author calls the effect of the thread minimal. |
| What others measured | 5 24 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | But there was no plain pile beside them, the errors are as large as the effect we look for, and the thread began only 5 to 24 pile widths below the ground, where a level  |
| What others measured | 50 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | A 50 mm plate in sand kept a rather high strength after repeated pulls . |
| What others measured | 20 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Extra plates near the surface made piles in dense sand about 20 % stiffer . |
| What others measured | 2 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Leaning spikes were pulled in dry and moist beach sand with up to 2 kN . |
| What others measured | 15 25 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | A web article pulled two lengths of tent pegs six times each, with a standard error of 15 to 25 % . |
| What others measured | 130 17 500 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | The force for each kilogram runs from about 130 to 17 500 N. |
| What others measured | 2.3 30 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | One stake held 2.3 times more in loam than in sandy soil, and boat anchors in two sand tests differ by up to about 30 times for each kilogram. |
| What others measured | 10 000 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | The three upper points above 10 000 N for each kilogram were pushed, drilled or hammered into firm ground, by a hand or machine whose mass is not counted. |
| What others measured | 23 17 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Of the 23 devices 17 are boat anchors, and eight of these were partly stopped at a limit while they still held, so their means are lower bounds. |
| Our sums, and where they were wr | 0.82 | see the long report, sections 7.4 and 7.5 | If (B) is right, it holds as much as the thin peg, by one classic formula about 0.82 of the full one. |
| Our sums, and where they were wr | 3 9 | see the long report, sections 7.4 and 7.5 | We call it Broms for short: p = \left[3K_p\gamma z + \min\!\left(3+\tfrac{z}{2w}, 9\right)c\right]w, and Brinch Hansen : p = \left[K_q \gamma z + K_c c\right]w . |
| Our sums, and where they were wr | 2 45 2 | see the long report, sections 7.4 and 7.5 | Here $w$ is the width, $z$ the depth, $\gamma$ the weight of the soil, $c$ its cohesion, $K_p=\tan^2(45^\circ+\varphi/2)$, and $K_q$, $K_c$ depend on $\varphi$ and $z/w$. |
| Our sums, and where they were wr | 1 3 25 31 3 8 27 33 | see the long report, sections 7.4 and 7.5 | For dug soil we took $c$ from 1 to 3 kPa and $\varphi$ from 25 to 31$^\circ$, for settled loam 3 to 8 kPa and 27 to 33$^\circ$. |
| Our sums, and where they were wr | 0.82 0.84 0.79 0.75 | see the long report, sections 7.4 and 7.5 | First, a peg as thin as the core holds 0.82 of the full peg (0.84 for the small size, 0.79 for the big one, Brinch Hansen), or 0.75 (Broms). |
| Our sums, and where they were wr | 0.60 0.84 | see the long report, sections 7.4 and 7.5 | Second, the pull grows with the width to the power 0.60 or 0.84. |
| The test planned | 16 24 12 16 12, 16 24 | PLAN of the test, fixed before it | \textbf{Pins.} Five pins are printed in PLA, lying on a flat side, full inside: screws of 16 and 24 mm outside width with cores of 12 and 16 mm, and plain pegs of 12, 16  |
| The test planned | 16 | PLAN of the test, fixed before it | The 16 mm peg does both jobs. |
| The test planned | 75 | PLAN of the test, fixed before it | All stand 75 mm deep. |
| The test planned | 8 12 | PLAN of the test, fixed before it | One turn of the thread is 8 and 12 mm. \gap{real widths of each pin} Pegs are tapped in, screws are turned in by hand to a mark. |
| The test planned | 3.2 0.8 | PLAN of the test, fixed before it | \textbf{Ground.} The strips are 3.2 by 0.8 m and lie in one garden. |
| The test planned | 20 | PLAN of the test, fixed before it | A coin decides which half of each strip is dug over, 20 cm deep, seven days before the test. |
| The test planned | 10 | PLAN of the test, fixed before it | All get 10 L of water per square metre on the evening before. \gap{kind of soil, days since rain, place in general terms} |
| The test planned | 105 | PLAN of the test, fixed before it | \textbf{Soil state.} In each half we measure the water (weigh, dry at 105 $^\circ$C, weigh), the dry density (a tin of known volume) and the depth to which a dropped stee |
| The test planned | 16 16 | PLAN of the test, fixed before it | The half that is left alone also gets the 16 mm peg and the 16 mm screw pulled straight up. |
| The test planned | 10 2 | PLAN of the test, fixed before it | That makes 10 level and 2 upward pulls for each strip. |
| The test planned | 0.4 | PLAN of the test, fixed before it | Places are 0.4 m apart. |
| The test planned | 0.09 | PLAN of the test, fixed before it | The calculated wedge of soil reaches about 0.09 m. |
| The test planned | 6 | PLAN of the test, fixed before it | A cord 6 mm above the ground pulls level toward the round side of the pin, peg and screw alike, about half a kilogram more each second. |
| The test planned | 10 12 16 15 | PLAN of the test, fixed before it | Pulls stop at 10 kg (12 mm peg, 16 mm screw) and 15 kg (the others). |
| The test planned | 1 | PLAN of the test, fixed before it | By our sums less than 1 % of the pulls get that far. |
| The test planned | 25 5 25 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | \textbf{Number of strips.} Two numbers are guessed: single pulls scatter by 25 %, and the advantage of the screw itself changes from strip to strip by 5 to 25 %. |
| The test planned | 0.21 10 120 14 168 | PLAN of the test, fixed before it | If it is at most 0.21, we do 10 strips in all (120 pulls), else 14 (168 pulls). |
| The test planned | 89 5 78 15 59 25 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | If only the core counts, this plan sees that the screw holds less than the full peg with a chance of 89 % (change of 5 %), 78 % (15 %) or 59 % (25 %), and the same chance |
| The test planned | 6 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | The look at the spread does not raise the rate of false alarms above 6 % (invented experiments). \gap{spread after five strips} |
| The test planned | 5 | PLAN of the test, fixed before it | Each average gets a two sided one sample $t$ test over the strips at 5 %. |
| The test planned | 5 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | (A) and (B) cannot both be true, so the chance to throw out the true one stays at 5 % without a correction. |
| The test planned | 5 1 | PLAN of the test, fixed before it | If that happens in more than 5 % of the level pulls, we say that the ratios lean toward 1. |
| Results | 16 2 2 3 | A SIZE OF A PICTURE OR TABLE | The 16 mm peg stands in two columns.} \small { \toprule Soil & \multicolumn{2}{c}{Screw (mm)} & \multicolumn{2}{c}{Calculated} & \multicolumn{3}{c}{Measured}\\ & outside  |
| Results | 95 | PLAN of the test, fixed before it | \textbf{Main question.} Pulled level, the screw held \resRatio{} times the pull of the full peg (95 % range \resCI, $p=$ \resP; sign flip test $p=$ \resFlip) and \resCore |
| Results | 16 | PLAN of the test, fixed before it | For each gram of pin, the 16 mm peg and screw held \resGram N in soil left alone. |
| Limits | 20 40 | PLAN of the test, fixed before it | On a slope the soil can hold less: in loose sand tilted by 20$^\circ$ the sideways force on a robot's legs was about 40 % of that on level sand . |
| Limits | 27 46 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | A result that fits (A) or (B) does not rule out a true value between the pegs: if the truth lies half way, the plan names each of them in about 27 % of cases and decides  |

## docs/report/paper/cart_paper/cart_paper.tex

| Section | Numbers | Source | Where it stands |
|---|---|---|---|
| top | 185 5 | PLAN of the test, fixed before it | Two small carts, one of 185 g in table salt and one of 5 kg in dry sand, will be sunk to the middle of their axles and pulled out level, with the wheels locked and with t |
| top | 28 | PLAN of the test, fixed before it | There will be eight rounds at the table and six outside, each with one locked and one free pull, 28 pulls in all. |
| top | 95 | PLAN of the test, fixed before it | We will report the highest pull as a share of the weight of the cart, and the ratio between locked and free, each with a 95 % range. |
| What others measured | 0.17 0.35 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{Locked wheels.} Single locked wheels of 0.17 to 0.35 m were dragged through dry sand in a laboratory. |
| What others measured | 94, 2021, 10.1016 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Terramech. 94, 2021, doi:10.1016/j.jterra.2020.11.004. |
| What others measured | 5 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{Free wheels.} A cart on four rolling wheels was towed over prepared sand with at most about 5 % of its weight . |
| What others measured | 187 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{Both, on the surface.} Vehicle tyres under loads of 187 N and more were tested braked, towed and driven on dry sand , and one equation was fitted to all three . |
| What others measured | 67 670 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Older single wheel tests on dry desert sand, with loads of 67 to 670 N, went from braked to driven in one run . \todo{the older army reports on braked and towed wheels mu |
| Our sums, and where they were wr | 5 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | For the narrow wheels of the 5 kg cart in very soft sand the sum sees no difference at all between locked and free. |
| Our sums, and where they were wr | 5 12 5 4 12 3 185 4 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | \textbf{Why a small cart can stand for a bigger one.} In dry grains the push grows with depth times area, so forces grow with the third power of size. 5 kg on wheels of 1 |
| Our sums, and where they were wr | 5 9.5 1.4 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | Our 5 kg cart has other wheels (9.5 by 1.4 cm, smooth) than this rule wants. |
| Our sums, and where they were wr | 5 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | Drawing to scale for the 5 kg cart, no data.} |
| The test | 185 4 1.8 | PLAN of the test, fixed before it | \textbf{Carts.} Table: 185 g, wheels 4 by 1.8 cm with ribs. |
| The test | 5 9.5 1.4 19.6 | PLAN of the test, fixed before it | Outside: 5 kg with load, wheels 9.5 by 1.4 cm, smooth, axles 19.6 cm apart. |
| The test | 4.5 30 14 18 | PLAN of the test, fixed before it | \textbf{Ground.} Table salt, 4.5 cm deep in a tin of at least 30 by 14 cm, and dry loose sand at least 18 cm deep. |
| The test | 4 | PLAN of the test, fixed before it | The table cart is pulled by a thread over a guide, by salt poured into a cup, until it has moved 4 cm. |
| The test | 1.3 5 1 40 | PLAN of the test, fixed before it | The weight of the cup is divided by the loss at the guide. \gap{this loss, guessed 1.3} The 5 kg cart is pulled level by hand, 1 cm a second for 40 cm, with a luggage sca |
| The test | 650 15 | PLAN of the test, fixed before it | Pulls stop at 650 g in the cup and at 15 kg. |
| The test | 30 1.6 63 1.3 21 1.6 42 1.3 14 2.5 5 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | \textbf{What the rounds can show.} Eight rounds see a true factor of 2 in 93 % of cases if equal pulls scatter by 30 %, a factor of 1.6 in 63 %, and 1.3 in only 21 %. \te |
| The test | 95 2.365 2.571 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | From the mean $m$ and the standard deviation $s$ of the $n$ values, the ratio is $e^{m}$ and its 95 % range $e^{m\pm t s/\sqrt n}$, with $t=2.365$ for eight rounds and $2 |
| The test | 5 | PLAN of the test, fixed before it | A paired $t$ test at 5 % over both carts, with the correction of Holm, decides if locked and free differ. |
| Results | 95 | A SIZE OF A PICTURE OR TABLE | Measured: geometric mean (95 % range).} \small { lll@{}}\toprule & Our guess & Measured\\\midrule Table, 185 g, locked & 1.4 (0.9 to 2.5) & \rBlkT\\ Table, 185 g, free &  |
| Results | 95 | PLAN of the test, fixed before it | Filled marks: geometric mean and its 95 % range.} \centering \caption{Locked divided by free. |
| Results | 95 | PLAN of the test, fixed before it | Filled: geometric mean and 95 % range. |
| Results | 5 40 95 | PLAN of the test, fixed before it | Dashed: no difference.} \centering \caption{5 kg cart: the highest pull and the pull at the end of 40 cm, with 95 % ranges.} |
| Results | 40 | PLAN of the test, fixed before it | At the end of the 40 cm the shares were \rEndB{} locked and \rEndF{} free (Fig. ). |
| Limits | 5 8 | PLAN of the test, fixed before it | The thread at the table climbs by 5 to 8 degrees and lifts the cart a little, more when locked. |

## docs/report/paper/garden_pulls/garden_pulls.tex

| Section | Numbers | Source | Where it stands |
|---|---|---|---|
| top | 25 18 25 18 80 | PLAN of the test, fixed before it | A screw 25 mm wide with a core of 18 mm will be pulled level beside a plain stick 25 mm wide and a plain stick 18 mm wide, all 80 mm deep. |
| top | 0.83 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | A classic formula gives the narrow stick about 0.83 of the pull of the wide one. |
| top | 97 | PLAN of the test, fixed before it | We will report both ratios with their 97 % ranges, whatever they are. \iffilled{} The screw, turned in, held \rThick{} times the pull of the wide stick (\cThick, \nThick{ |
| The question | 25 3 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Of 25 public reports of stuck robots that we read, only 3 were in loose soil . |
| What others measured | 33 13.8 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{More metal, more hold.} Model screws with 33 mm plates on a 13.8 mm shaft held more level pull in clay than the bare shaft . |
| What others measured | 32 207 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Fins added 32 to 207 % to model piles in sand . |
| What others measured | 1.5 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{Whole width or core?} Pressed \emph{down}, a threaded pile breaks the soil outside its thread , and a small one carried about 1.5 times as much as a plain pile of |
| What others measured | 46 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | The nearest study pulled 46 threaded steel piles level at three sites and calls the effect of the thread minimal, but no plain pile stood beside them . |
| What others measured | 33 42 75 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | \textbf{Pulls scatter.} The same stakes, pulled up at a slant, scattered by 33 to 42 % in five of six groups, and by 75 % in the sixth. |
| What others measured | 28 | MEASURED by others, cited in the same sentence of the paper; the points of the figure: docs/report/paper/anchors_table.csv | Road posts pulled twice in prepared soil differed by about 28 %, by our own sum from the printed pairs . |
| Our sums, made before the test | 6.1 5.0 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | With guessed values for settled garden soil it gives the wide stick 6.1 kg and the narrow stick 5.0 kg. |
| Our sums, made before the test | 66 1.5 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | Set against 66 pulls that others measured, the first one fits within about 1.5 times, and the second gives far too little in garden soil. |
| Our sums, made before the test | 1.5 11 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | But the soil values are guesses, so the range is wide: 1.5 to 11 kg for the wide stick. |
| Our sums, made before the test | 0.83 0.66 0.96 | MADE by docs/next_version/anchor_tests/predict.py, docs/next_version/wheel_test/predict.py or docs/report/paper/experiment/predict.py, they run here; rounded by hand | The ratio is a sharper one, because strong or weak soil cancels out: narrow through wide 0.83 (0.66 to 0.96). |
| Our sums, made before the test | 49 | see the long report, sections 7.4 and 7.5 | \textbf{Our sums have been wrong before.} For weeks a computer model of this project gave 49 N for another anchor. |
| Our sums, made before the test | 38 | see the long report, sections 7.4 and 7.5 | Worked out from the soil it is 38 N, and that is not tested either. |
| The test | 100 0.28 4 25 25 18 10 18 | PLAN of the test, fixed before it | \textbf{Pieces.} Three pieces are printed in PLA, 100 % full, 0.28 mm layers, 4 walls: the thick stick (25 mm), the long screw (25 mm outside, 18 mm core, one turn every  |
| The test | 80 18 | PLAN of the test, fixed before it | All stand 80 mm deep, the last 18 mm is the point. \gap{real widths, with a caliper} |
| The test | 5 | PLAN of the test, fixed before it | A loop of cord lies in the groove 5 mm above the ground. |
| The test | 1 2 | PLAN of the test, fixed before it | A luggage scale is pulled level along a board, 1 cm every 2 seconds. |
| The test | 5 | PLAN of the test, fixed before it | The result is the highest number in the first 5 cm. |
| The test | 15 | PLAN of the test, fixed before it | We stop at 15 kg. |
| The test | 1 6 7 12 | PLAN of the test, fixed before it | Rounds 1 to 6 are pulled on day one, 7 to 12 on day two. |
| The test | 1 41 48 | PLAN of the test, fixed before it | If step 1 of the analysis does not decide but comes at least half way, rounds 41 to 48 are pulled on one more day, on fresh ground beside the first, by the same rules. |
| The test | 11 12 | PLAN of the test, fixed before it | In rounds 11 and 12 the thick stick is also pulled once out of a hole that the screw has made. |
| The test | 2.0 | PLAN of the test, fixed before it | \textbf{Scale.} Two litres of water must show about 2.0 kg before, between and after. \gap{the three readings} |
| The analysis, fixed in advance | 97 2.491 12 2.346 20 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | From the mean $m$ and the standard deviation $s$ of $n$ rounds, the ratio is $e^{m}$ and its 97 % range $e^{m\pm t s/\sqrt n}$, with $t=2.491$ for 12 rounds and $2.346$ f |
| The analysis, fixed in advance | 5 | PLAN of the test, fixed before it | Under 5 rounds there is no verdict. |
| The analysis, fixed in advance | 15 1, 1 | PLAN of the test, fixed before it | A round in which one of the two pieces reached 15 kg is not in that ratio, but it is counted aloud. ``Clearly more'' means that the whole range lies above 1, ``clearly le |
| The analysis, fixed in advance | 1, 12 | PLAN of the test, fixed before it | \textbf{Step 1,} after 12 rounds: is the answer yes, no or between? |
| The analysis, fixed in advance | 1 1 2, 20 | PLAN of the test, fixed before it | The first is 1 or more, or the second is 1 or less: the test came at least \textbf{half way}. \textbf{Under half way after round 12 = stop, answer: no clear difference in |
| The analysis, fixed in advance | 95 8 100 | PLAN of the test, fixed before it | With 95 % ranges two equal pieces would look different in 8 of 100 gardens. |
| The analysis, fixed in advance | 97 5 2 3, 2 3 | PLAN of the test, fixed before it | With 97 % it is at most 5: a wrong yes in 2 or 3, a wrong no in 2 or 3. |
| The analysis, fixed in advance | 2 | PLAN of the test, fixed before it | The thread adds something to the core. \item \textbf{Clear no:} it holds clearly less than the thick stick, and not clearly more than the middle one. \item \textbf{Betwee |
| The analysis, fixed in advance | 1 | PLAN of the test, fixed before it | Under half way after step 1 it is called ``no clear difference in this ground''. |
| The analysis, fixed in advance | 2.5 | PLAN of the test, fixed before it | If the answer hangs on one number that lies 2.5 times above or below its neighbours, it counts as not decided. |
| The analysis, fixed in advance | 28 40 7 10 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | \textbf{What the two steps can show.} Table comes from invented gardens. \textbf{If one pull scatters by 28 %, half of the gardens still end undecided,} and at 40 % about |
| The analysis, fixed in advance | 20 60 | PLAN of the test, fixed before it | We stop at 20 rounds all the same: 60 pulls are what two people can do well on three mornings. |
| The analysis, fixed in advance | 100 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | \centering\caption{Of 100 invented gardens, both steps together. |
| The analysis, fixed in advance | 1.21 20 28 40 74 46 25 24 52 73 2 42 48 43 80 100 1.23 1.33 1.51 20 1.16 1.23 1.35 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | (A) or (B) is true, with our calculated difference of 1.21.} \small lccc@{}}\toprule Scatter of one pull & 20 % & 28 % & 40 %\\\midrule Right answer & 74 & 46 & 25\\ Not  |
| Results | 15 | PLAN of the test, fixed before it | Stopped at 15 kg: \nLim. |
| Results | 2 | A SIZE OF A PICTURE OR TABLE | Guess: calculated before the test, for settled soil.} \small lcccc@{}}\toprule Piece & Our guess & Day one & Day two & Step 2\\\midrule \tabmiddle\bottomrule |
| Results | 15 1 1 1 | A SIZE OF A PICTURE OR TABLE | L = stopped at 15 kg, x = left out.} \small lp{1.5cm}p{1.5cm}p{1.6cm}@{}}\toprule Round & Thick stick & Long screw & Middle stick\\\midrule \tabrounds\bottomrule |
| Results | 97 | PLAN of the test, fixed before it | Right: the long screw against the two sticks, with the 97 % range. |
| Results | 97 | PLAN of the test, fixed before it | \textbf{Screw and thick stick.} The long screw, turned in, held \rThick{} times as much as the thick stick, hammered in (97 % range \cThick, \nThick{} rounds): \sThick. |
| What it means | 6 100 2 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | Eight more rounds would have decided in only 6 of 100 such gardens, by our sums.} \branch{muddle}{If not decided after step 2.}{We could not tell the screw from one of th |
| What it means | 1.5 40 | MADE by docs/report/paper/experiment/power.py, garden_pulls/two_steps.py or cart_paper/cart.py, they run here | A screw that holds 1.5 times as much as the thick stick would have shown itself in nearly every such garden, if one pull scatters by 40 % or less. |
| What it means | 20 | PLAN of the test, fixed before it | Table says how large a difference our 20 rounds could find. |
| Safety and ethics | 5 | PLAN of the test, fixed before it | An adult is there for pulls over 5 kg and has asked about cables and pipes. |
