# Attack on the claims

24 December 2026 (Sydney). Read as a judge would. **Nothing of this project has been fired, pulled or drilled into soil, and nothing here changes that.** All 174 claims are in `claims.csv`: 33 must be corrected. My own sums are in `sums.py`. New relatives are in `PRIOR_ART_ADD.md`.

**State, later the same day:** points 1 and 3 to 10 are corrected on this branch, point 2 by another helper. The line numbers and the wrong sentences below are those of the texts before that. The shop prices are still without an open source; the texts now say so.

**In short.** The sums hold up: I worked out 50 numbers again, and only a few differ in a way that matters (points 5, 7 and 9). The worst faults are elsewhere. The planned test against the plough is unfair to the plough. A bad result of the project's own simulation is missing on the front pages. The choice of the next version does not survive the weight of its own drawing.

## 1. What must be corrected, worst first

**1. The plough test stops where the rivals began to measure.** I read their paper. They first dragged the plough 60 cm to bury it. Then they pulled for up to 60 cm more and wrote down the highest force. Our test ends at 60 cm. And the main question counts only the first 5 cm. That rule nearly decides the result before the first pull, in favour of our drills. A judge who knows the paper sees it at once.

| Where | Wrong | Right |
|---|---|---|
| `testkit/protocols/T2_pull_out.md:27`, also 26 and 34 | "Stop at 60 cm" | Plough: drag it 60 cm, then measure over the next 60 cm. Stop at 120 cm. Dart: until it lets go |
| `testkit/README.md:59` | "until it had moved 60 cm" | "until it had moved 120 cm" |
| `testkit/README.md:69` | "The one main question ... number 1 in settled moist soil" | Main question: the highest pull of each anchor, used the way it is meant to be used. Say beside it how much line that costs. The 5 cm number is a side result |
| `docs/next_version/tests/WEEKEND_TEST.md:77` | "Pull slowly for 1 metre" | 1.2 metres, and mark 60 cm |
| `site/src/pages/proof.html:28` | "before 5 cm and up to 60 cm" | the same two numbers as in the new rule |
| `site/src/pages/next.html:32` | "holds more in every soil, the drills go" | Name one soil and one rule before the test. With four soils one lucky win would save the drills |

Change it now, before the first pull, and write the date and the reason beside it.

**2. "Stands up in all of 125 landings" leaves out our own newer, worse result.** `kedge/sim_righting/ground_check/REPORT.md` has 11,560 more runs. Smooth ground up to 6 degrees: 1440 of 1440. Slopes of 10 to 15 degrees: 204 of 400. Bumps of 20 mm, like a dug bed: 52 of 100 upright and drilled in. A leg motor 30 % weaker: 0 of 30. The machine is meant for slopes and rough ground.

| Where | Wrong | Right |
|---|---|---|
| `README.md:38`, `index.html:42`, `proof.html:24`, `GrappStar_Report.md:26` | "all of 125 different landings" | "In the simulation: all landings on smooth ground up to 5 degrees, about half on slopes of 10 to 15 degrees or on bumps of 20 mm" |
| `site/src/pages/dart.html:69` | "Stones, grass and slopes were left out" | No longer true. Give the numbers above |
| `KNOW_YOUR_MACHINE.md:102`, `T3_righting.md:30` | "170 of 170" | 125 different landings, and the sentence above |

The test page T3 asks for a gentle slope of about 10 degrees. Write the prediction beside it first.

**3. The letter to the police says something untrue.** `docs/safety/LETTER_FIREARMS_REGISTRY.md:19`: "the parts are being 3D printed". `README.md:10` says the launcher is not printed. Right: "A plastic print of an earlier anchor exists, the next one is being printed. No part of the launcher is printed." Check the state again on the day it is sent.

**4. "15 m is right on grass" stands beside "stops at about 16 m".** `docs/safety/HAZARD_ANALYSIS.md:109`, also `build.html:58`, `TEST_DAY_CARD`, `RISK_ASSESSMENT.md:15`. 15 m covers 999 of 1000 simulated throws, but not the file's own worst case. The spreads in that simulation are guesses. Right: 20 m on every ground, or say plainly that 15 m leaves out the worst case. `docs/report/FILMING_PLAN.md:12` to 17 has other rules (30 m long, only 1 m to the side, dummy never without a rope). It is for an old launcher: mark it as old.

**5. The next version wins with a weight it does not have.** `NEXT_VERSION.md:11` and `next.html:68`: 79 points for the screw, 73 for the plough. The 79 use a set of 1.24 kg. The project's drawing says 1.6 kg (`CONCEPT.md:61`, and `next.html:63` on the same page).

| Screw first | Points | Plough |
|---|---|---|
| as printed, 1.24 kg | 79 | 73 |
| with 1.6 kg | 77 | 73 |
| with 1.6 kg and the one screw that is drawn (73, 109, 95, 221 N) | **72** | 73 |

The plough's points are soft too: they count 165 N in settled soil, where the text says "nobody knows". If it only skates there, it gets 67. Right: "On paper the two are level. The weekend tests decide." Also `NEXT_VERSION.md:8`: 1.6 kg, not 1.2. Its title says 150 N, but its line 141 says that no idea reaches 150 N in all four soils.

**6. "75 N at best" makes the rival look weaker.** `site/src/pages/why.html:79`. Their figure 9 shows five level pulls of about 58 to 90 N, and 75 is the average. Right: "75 N on average, 58 to 90". One more thing nobody mentions: at a line angle of 30 degrees it fell to about 25 N. Our line leaves 55 cm up and rises 15 degrees at 2 m. So a plough on our launcher would hold clearly less than 75 N.

**7. A film has the wrong speed.** `docs/media/README.md:43`: the rover rolls with "the calculated speed of about 11 cm a second". The winch does at most 7 cm/s running free, about 5 at 50 N (`launcher.html:104`, my sum the same). Right: "about twice as fast as calculated".

**8. Which gives way first, soil or nose?** `GrappStar_Report.md:269`: "The nose tips up first. In every soil". The second calculation says the opposite (`docs/review/second_sums.md:133`). In my sum the tipping moment is 0.8 of what holds the nose down, which is too close to call. Right: "Our two calculations disagree. The film of the pull will show it."

**9. Old and double numbers**

| Where | Wrong | Right |
|---|---|---|
| `KNOW_YOUR_MACHINE.md:19` | throw of 6 m | 4.8 m |
| `KNOW_YOUR_MACHINE.md:375` | 6.2 kg with dart and battery | 6.6 kg (motor 1.28, not 1.1) |
| `KNOW_YOUR_MACHINE.md:158`, 535 | 28 N against 8 N | 27 against 7.1 |
| `KNOW_YOUR_MACHINE.md:94`, `story.html:37` | sweeping needs 2.8 / 3.8 N m | one of the two, with its source |
| `KNOW_YOUR_MACHINE.md:360`, `ROVER_FIT.md:228` | battery 1.8 h / 2.4 h | 25 W is the most, 19 W the average: say so |
| `GrappStar_Report.md:170` | fuse 2.2 times the draw | 2.6 times |
| `GrappStar_Report.md:306`, 308 | dart program 4.6, 364 checks; missions with 3.0.6 | 4.7, 392 checks (I ran them); missions with 3.0.8 |
| `README.md:140` | programs "have changed since then" | the missions ran with 3.0.8 and 4.7, the versions in the folders today |
| `GrappStar_Report.md:310` | dart: parts touch "none" | the turning drills touch a corner in 9 of 18 positions (`proof.html:95`) |
| `site/src/facts.txt:34`, 35; report 200 | 3.3 + 0.64 kg; 4.4 + 0.62 kg | the 15 plates use 4.3 kg PLA and 0.58 kg nylon |
| `T8_springs.md:29` | spring stays closed below 0.7 kg | 0.4 kg (that is 4 N) |
| `T1:32`, `T3:29` against `proof.html:32` | 10 of 10 means 72 % / 69 % | one formula everywhere. The exact one gives 69 |
| `why.html:86`, report 74 | root anchor holds 120 N | add "pulled upward, with roots 45 cm deep" |

**10. Sources a reader cannot open.** `GrappStar_Report.md:577` says "every number here has a source". Many point to `docs/competitions`, which is not in the repository: costs, prior art, what is real, Moon soil. Right: publish these files, or put the sources into the report. The A$2,420 has no open source at all. Also look at the file names in `knowledge/`: one contains a person's name.

## 2. The strongest honest argument that the idea is useless

1. **It eats its own pull.** Launcher, battery and dart weigh 6.6 kg. With freely rolling wheels they need 44 N for themselves on 30 degrees, and settled soil gives 38. The set uses up the whole hold from 24 degrees on, in a dug bed from 4 degrees, in dry sand already on the level. Beyond that the rover is better off without it.
2. **It holds where rovers do not get stuck.** Firm moist soil gives 38 N, and there wheels work. Loose dry sand gives 6 N, and there wheels fail.
3. **The window is narrow.** A 5 kg rover may be pulled with about 18 N before it tips (two thirds of the limit). That is 0.17 of its weight with the launcher. If the wheels lack more than that, the anchor cannot help. If they lack nothing, the rover drives out alone.
4. **Something simpler nearly always wins.**

| Instead | Why it is better | Where it fails |
|---|---|---|
| Drive back | free, the ground behind already carried you, downhill helps | wheels are dug in |
| Lift it by hand | 10 % of a task's points at the contest | nobody may or can walk there |
| Plank or boards | cheap, no battery | needs a person, or an arm |
| Rope tied to a tree before | no throw, no soil doubt | no tree; must be planned |
| Wheels that crawl like an inchworm | NASA measured 37 % of the weight against 27 % rolling. For a 50 kg rover that is 49 N more, over our 38 N, with no anchor | needs a rover that can change its length |
| Second robot | can also look, push and carry | costs a second robot |
| The 2025 plough | 0.8 kg, measured, works | gained only 2 degrees of slope; firm soil unknown |

**Is there an honest answer? A small one.** One case is left: the rover is already stuck, nobody may walk there, nothing to tie to, firmer ground within 4 m ahead, and the wheels lack only a little. Nobody has counted how often that happens. **As a rescue product the present machine has no good answer. As an experiment it has one:** I found no published pulls of a small self drilling anchor against a plough of the same mass in soil that sticks together. That table would be useful to others whichever anchor wins. But only with a fair test (point 1).

## 3. What is really new

| Part | Known since |
|---|---|
| Rover throws an anchor, winches, takes it back, throws again | 2025, measured |
| Thrown anchor rights itself, the vehicle winches itself out | patent 1974, expired |
| Thrown anchor stands up and drills itself in | patent application 2017, abandoned |
| Two drills that turn against each other | patent 1965 |
| Arms that the pull drives deeper, and a push lifts out | spikes on a hinge, 2022, measured in sand |
| Anchor that sets itself without a person beside it | patent 1995 |
| Projectile with a line whose arms swing out | German patent of 1923 |

What I did not find in one machine: drills in, test pull, drills out, wound home, thrown again. That is a combination, not a new principle, and it exists only as a drawing. "To our knowledge" in the report is fair. The self releasing gear with a gap and one motor for three jobs is neat, but I did not search for it.

## 4. What a judge catches in the first five minutes

1. "Show me one number you measured on this machine." There is none. Three tests need no machine and could be done today: T0, T7, T9. T8 needs only the springs.
2. "Six kilos to pull four?" The site says it itself. Good. Keep it at the top.
3. "Why not throw the plough?" Today's honest answer is: perhaps we should.
4. "It drills with 20 grams of push?" The biggest doubt, and still untested, although one drill in the hand answers it in five minutes.
5. "616 checks, 23 missions, 37,036 positions." Big numbers about programs, next to an empty table. The same tool wrote program and checks. Do not lead with them.
6. "What did you do yourself?" The report still has an open gap there (line 579). Only the student can fill it.
7. "Is it legal?" No answer from the police yet.

## 5. What must be tested first

| Order | Test | Changes the project if |
|---|---|---|
| 1 | One drill in the hand, 20, 150 and 300 g of push (T1 part A) | no bite at 300 g in a dug bed: new tip before anything else is printed |
| 2 | Scale, soil and stick (T0, T7, T9) | settled soil under 20 N: all holding sums are wrong |
| 3 | Springs with water bottles (T8) | off by 10 %: every throw moves |
| 4 | Plough of dart mass and of 500 g, 60 cm of digging in, then 60 cm of measuring | over 60 N in garden soil: the drills have lost |
| 5 | Dart on a doormat ramp, 5 and 10 degrees, nose downhill | the simulation says 10 of 10, then about 4 of 10 |
| 6 | Weigh the wiper motor and hang a scale on it | far from 1.3 kg or 6 N m: weight and draw are wrong |
| 7 | Cart with slow wheels, on and off, same slope | shows if the narrow window of part 2 exists at all |

None of these needs a spring on the launcher, so none waits for the police.

## 6. Checked and found right, and not checked

**Right (my sum within a few percent):** spring energy 14.8 J, 7.2 m/s, 4.8 m, 6.7 J in the dart, tipping at 22, 27, 40 and 53 N, 40 N for 6 kg on 30 degrees, winch current 4.5 A, draw 3.9 N m, print time 142 h, shop total A$1,211, eye energy 75 kJ/m². Contest rules (10 %, 40 %) and the 40 teams: opened, right. **Holding force by my own simpler sum:** 45, 19, 17 and 9 N against the project's 38, 17, 14 and 6. Inside its ranges, but it is the same kind of formula, so it is no proof. **Weak spot of my sums:** the speed with one spring (3.4 against 3.8 m/s) hangs on my own guess of the friction. **Run by me:** launcher logic 616 of 616, dart logic 392 of 392, testkit 44 passed and 1 skipped.

**Not checked:** the 23 whole missions, the tests of the rover's computer, the collision runs, strength sums, the shop prices, the 148 teams (only 40 seen), rover weights of 27 to 60 kg, the Utah rules, the Mars dates. PDFs were not compared with their texts.
