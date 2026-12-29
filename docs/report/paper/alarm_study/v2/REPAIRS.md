# Repairs for the warning study (alarm_study)

29 December 2026, for the maker of the paper. I read the four readers and then checked every point again on the recordings with programs of my own. Nothing in the project was changed.

**The answer first: the arithmetic is right. The words around it still say more than 12 events can carry. No repair needs new driving. Do 1 to 8 before anybody sees the paper.**

**Two versions.** The job was version 1 (`paper.pdf`). While I worked, a version 2 came into the project and changed three times. "Old" is the text of version 1. Each repair says what is left in version 2, **as it stood at 06:08 UTC (commit 5bb420d2a)**. Repair version 2 (`v2/paper2.py`), leave version 1 as it is.

| In version 2 | Repairs |
|---|---|
| **new text that is wrong** | **2** (another team's result misquoted), **3** (explains the wrong old count) |
| half done | 1, 4, 5, 9, 12 |
| still open, same words as before | 6, 7, 8, 10, 11, 15 |
| done | 13, 14 |

---

## 1. The headline
**Place:** the box, whole.
**Old:** "In short: a simple alarm mostly comes too late." and the rest of the box.
**New, for version 2 too:**
> **In short: an alarm that waits until half of the way is lost leaves about one second, in most events under two.** We timed 12 events in which a robot slipped until at least 85 % of its way was lost: eight of a 1.6 m robot on tracks and three of the same robot on tyres, in a Canadian forest, and one of a six-wheeled rover held by an elastic cord. The middle was 1.1 s (0.6 to 13.7 s). With so few events the true middle may be 0.7 to 2.4 s. **How many events an alarm catches hangs on our own choices.** The rule of the plan called 10 to 1 s ahead in 5 of 12, and 13.5 s ahead in one more. Tried afterwards: a limit of 0.3 in place of 0.5 gave 11, a look back of 0.3 s in place of 1 s gave 10, each with about twice as many calls beside the events. Counted from the moment when the robot really stood, these are 5, 8, and 7 to 9. We did not measure whether one second is enough to stop a robot, and nothing here is about a small rover in dry sand.

**One line in section 1:** "The plan had fixed the headline 'a simple alarm mostly comes too late' for a result like this one. We do not use it: 5 of 12 can mean 15 to 72 of 100, and with 12 other ways to define an event the share in time went from 23 to 83 % and the middle time from 0.6 to 2.2 s."
**Reason:** a changed headline must be told, because the plan named one.
**Version 2:** headline "about one second", good. Left to do: "10 of 12" is counted against our late clock; its own section 4b says 7 of 11 from the real stop, and the box must say both. And two sentences are missing: that the plan had fixed another headline, and that nothing here is about a small rover in dry sand.

## 2. Earlier work, and one number of it is misquoted
**Place:** section 2 and Sources. Nothing about it in version 1.
**Version 2, old:** "report a warning on average 2.9 s and 1.8 m before it was fully stuck. Their method uses models of the robot, ours a single threshold; we have only read their abstract."
**New:** "timed 17 stops: on average 2.9 s and 1.8 m from the start of a stop to zero speed. Their detector called on average 2.2 s and 1.0 m before zero speed in 11 of them (0.7 to 6.6 s), and before the stop had even begun in the other 6. On Mars a slip check with 'more than 50%' as the example stopped several drives before they dug in (Maimone and others 2007), and Curiosity stops by default at 60 % once or 40 % twice in a row [6]."
**Reason:** read in the full text, [Table 3 of Lines and others](https://par.nsf.gov/servlets/purl/10387711): "Stop Time" 2.92 s is the length of the stop, "Time to vx = 0" 2.20 s is the warning. The abstract mixes the two. Also read: [Maimone](https://robotics.jpl.nasa.gov/media/documents/rob-06-0081.R4.pdf), [Rankin](https://robotics.jpl.nasa.gov/media/documents/2020-mobility-trending.pdf).

## 3. Not blind, and the older count
**Place:** section 1; section 2; section 6.
**Old:** "One honest limit: the first recording [1] had been used in this project before. Only the second [2] is a fresh test."
**New:** "We were not blind. By 24 December this project had counted the rule 'half lost' alone on [1], with a looser event and a shorter look back: it came at least 1 s ahead in 11 of 18. So we knew that the stops are fast. The plan fixes how we count; it is no test of a guess. It was saved at 05:01 UTC on 29 December (93bb23441), the results at 05:24 (57f82b31a). [2] gave one event."
**Old:** "a search of one morning" **New:** "a short search on one day"
**Old:** "the same winter and spring drives give 18" **New:** "all 51 drives give 18"
**Version 2, delete:** the paragraph "Why the project once said 11 of 18". It explains another count (`WHEEL_COUNT.md`: with current, wheel speed made 20 % wrong). The count that matters is in `results/real_slip.json`, "half of the way lost, alone": **no current**, 11 of 18 at least 1 s before, 15 of 18 before. So "it counted a call at any time before the stop" and "it asked for motor current too" do not fit it.
**Do this today:** both plan commits (93bb23441, and 7e0e90bb3 for the blind run) are only on the branch `film/render3`. Put a lasting tag on each. They are the only proof that the plans came first.

## 4. What the AI tool did, and what the student did
**Place:** line under the title.
**Old:** "Draft of 29 December 2026, a school project."
**New:** "Draft of 29 December 2026. An AI tool (Claude) wrote the plan, looked for the recordings, wrote and ran the programs, made the tables and figures and wrote this draft. The student: [what, with dates]."
**Reason:** it is so in the saved history. The world final of science fairs calls a plan, abstract, paper or poster first written by AI "never acceptable" ([table](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf)). The Young Scientist awards want "all text in the student's own words" ([rules](https://youngscientist.au/academic-integrity/)). So this paper is background for his own test, not his entry.
**Version 2:** told on the last page. Move it to the first, add the plan, and leave the line for the student empty until he has done something.

## 5. Tracks, not wheels, and no "dig-ins"
**Place:** title, box, sections 1 and 6.
**Old:** "How early can a simple slip alarm warn a wheeled robot? Tested on public records"
**New:** "How early can a simple slip alarm warn a robot that loses its grip? Twelve events in public recordings"
**Section 1, old:** "speed of the wheel rim" **New:** "speed of the wheel rim or the track"
**Reason:** the makers' table says Tracks for January and March, Wheels for November ([paper](https://arxiv.org/abs/2603.08433)). The recordings agree: one turn moves the robot like a wheel of 0.18 m radius in January and March, 0.29 m in November.
**Version 2:** tracks are told, well done. Left: title and section 6 say "digs in", "dig-in". Nobody has looked at the pictures, and T3 came free by itself. Write "loses its grip" and "event".

## 6. NEW: the event A1 stands on a knife's edge, and its "current" is a torque
**Place:** Table 2, line on 0.138 m, Table 4 (ARTEMIS lines), text under Table 6.
**Old:** "The ARTEMIS wheel radius (0.138 m) was taken from its straight drives."
**New:** "The ARTEMIS wheel radius (0.138 m) was taken from its straight drives, as if nothing slipped there. Its makers give soft wheels of 30 cm, so 0.15 m without load. A1 counts as an event only because the robot lost 0.19 for two seconds before, and the limit is 0.2. From a radius of 0.145 m on it is no event."
**Old:** "They agree with the rest: between "half lost" and nearly standing there are about one to three seconds."
**New:** "The rover pulls on an elastic cord, so the pull grows with every step forward. These 0.7 to 3.2 s belong to the cord and the speed as much as to the soil."
**Table 2:** "motor effort" becomes "wheel torque". **Table 4:** in the ARTEMIS lines "motor current" becomes "wheel torque in place of current".
**Reason:** the makers' own files (`specification.zip`, [record](https://doi.org/10.5281/zenodo.12547116)): "6 soft rubber tweels of 30 cm diameter", "effort: Torque of the angular joint, in N.m.", "connected with a bungee cord". 0.138 m is probably close: with it four short runs on firm ground show a loss of 0.00 to 0.02 in the middle. The point is that nobody may call A1 "the fresh test".
**Version 2:** all open. Its one blind event stands with both wheel sizes (checked).

## 7. "It never called without real slip" is built in
**Place:** section 4; Table 4, the two columns "False".
**Old:** "calls often while the robot is slipping hard but gets through (7.44 times in 10 minutes in winter, 1.57 otherwise). It never called without real slip."
**New:** "called about 123 times beside the events in 165 minutes from November to January and about 68 times in 434 minutes from March to November. We do not call these false. In the 5 s after them the driver stopped or went back about 75 times, the robot came along again about 63 times and went on slipping about 30 times; about 25 lay beside a stop that the plan does not count."
**Table 4:** one column "Calls beside the events, in 10 minutes" (both kinds added). For ARTEMIS no rate but "6 calls in 1 minute".
**Reason:** "for nothing" means at most 0.4 lost. A rule that waits for 0.5 can never do that, so its 0.0 is no result.
**Version 2:** the old sentence still stands, and its own part 4c now says the opposite: of 197 calls the robot nearly stood after 47, and the driver stopped the wheels after 53 more. So it did not just "get through".

## 8. Section 5 quotes "23 of 26" for the wrong thing
**Old:** "the drivers, who went back about 1 s after the robot stood, got out at the first try in 23 of 26 places; one time the robot never came out. That says that backing out often works after a standstill"
**New:** "after hard slipping (at least half of the way lost) the drivers got out at the first try in 23 of 26 places. Once, on 15 April on tyres, the robot never came out. That place is **not** among our 12 events, because the driver went back before 85 % was lost: our definition misses the worst case. Backing out often worked"
**Reason:** `HOW_LONG_SPIN.md` counts places with half lost, not standstills; `REAL_SLIP.md` tells of the missing worst case.
**Version 2:** open.

## 9. The sentences that compare current with "half lost"
**Place:** section 1, "Signals"; section 4, last paragraph.
**Old:** "Current alone catches as many in the winter half, but calls for nothing 19 to 29 times in 10 minutes: hills, starts and turns raise the current too. Both together caught nothing in time on the winter drives. Wheels and current up together found little and cried often."
**New:** "**Which rule catches more, these events cannot say:** 'half lost' called in time in five, current in four, and none of them is the same. 'Both' at the same limit can never call before 'half lost' alone; that is logic, not a finding. What ten hours of driving do show is the price: current called 21 to 29 times in 10 minutes beside the events, half lost 1.6 to 7.4 times."
**Old:** "Signals, ten times a second and only from the past" **New:** "Signals, put on ten steps a second, always the last value that had arrived (current came once a second, wheel speed four times, position five or ten times)"
**Version 2:** part 4c says rightly "this study cannot judge motor current". Section 4 still judges it, with the two old texts above.

## 10. What was repaired and left out in the data
**Place:** section 1, after "Signals"; Table 2.
**New:** "The position in [1] was worked out afterwards, from three satellite receivers and later measurements. No small robot has that, so these are best cases. The clocks of robot and satellite were shifted to the best fit for each drive (18 s in both March events, 2.4 s in the drive of T5 to T7) and the wheel size was fitted. Times are good to a few tenths of a second."
**Old:** "yes, 15 + 36 drives" **New:** "yes, 51 of 60 drives (6 have no position, in 3 the clocks do not fit), 15 + 36"
**Old:** "23 runs without it left out" **New:** "28 left out: 23 without RTK, 3 with a missing file, 2 marked invalid by the makers"
**Version 2:** open.

## 11. Section 6: what 12 events can and cannot show
**Old:** "and the plan asked for a lead of more than one event in both halves and in the fresh recordings, which no rule has."
**New:** "and the plan's own test for a better rule could not be passed at all, because the fresh recordings gave only one event."
**Old:** "They say nothing about small rovers, dry sand,"
**New:** "They come from robots of about 90 kg and more, in snow and on farm soil. They are no forecast for a light rover in sand, neither longer nor shorter, and they say nothing about"
**Old:** "five dig-ins would tell more" **New:** "twenty dig-ins would tell more"
**Section 3, old:** "The two events of the spring to autumn drives are slow ones and would flatter any rule. All events of the fastest kind are in the winter half." **New:** "Both events of the second half are from one day, 14 March."
**Reason:** five of five can still mean 48 of 100. To show "more than half" one needs 15 of 20. And with the way measured as a straight line (as the text says; the program of version 1 took the mean of ten short speeds) T7 drops out and a fast event of 0.8 s appears on 10 March, so the deleted sentence is not stable.
**Version 2:** open.

## 12. The limit decides as much as the look back
**Place:** section 4 (version 2: 4b), marked "looked at after the data were seen".
**New table:**

| "Half lost" at a limit of | In time, of 12 (C2 is older, so not in) | At least 1 s before the real stop, of 12 (with C2) | Calls beside the events in 10 minutes: Nov to Jan / Mar to Nov |
|---|---|---|---|
| 0.3 | 11 | 8 | 14.2 / 3.2 |
| 0.4 | 9 | 7 or 8 | 10.0 / 2.0 |
| 0.5 (the plan) | 5 | 5 | 7.4 / 1.6 |
| 0.7 (tuned) | 2 | not counted | 4.0 / 0.6 |

**Old, to delete:** "In these events the ground is often faster than the alarm."
**Reason:** that sentence is true only for the settings of the plan.
**Version 2:** 0.3 is told in one line of 4c (11 of 12, 380 calls in place of 197: my count is the same). Left: that it is 8 of 12 from the real stop, and the old sentence, which its Figure 3 contradicts.

## 13. "Standstill" is not always one, and our clock is late
**Place:** section 1; section 3; below Table 5.
**Old:** "Standstill is the first of those moments."
**New:** "We call the first of those moments **nearly standing**." (then this word everywhere)
**New, section 3:** "Our clock looks back one second, so it is late. With a speed worked out afterwards, 85 % was lost 0.4 to 0.9 s earlier in nine of the eleven events of [1]. Counted from there, the rule of the plan called at that moment or within 0.3 s of it in T1, T2, T7 and T8, and at least 1 s ahead in T3, T5, C1, C2 and A1."
**New, below Table 5:** "T3 came free by itself: under half lost again after 4.4 s, 54 m of way in the next 45 s. C2 crept on at 0.2 m/s. In the nine other events of [1] the driver went back after 0.7 to 2.3 s."
**Reason:** two programs, two ways to find the stop.
**Version 2:** done in part 4c and Table 8. Its numbers and mine agree within 0.1 s, A1 0.3 s late.

## 14. The longest warning is printed as "missed"
**Place:** Table 5, line C2.
**Old:** "missed"
**New:** "on without a break since 13.5 s before (older than the plan's 10 s: scored as missed and as a call beside the event)"
**Reason:** checked: the rule never went off in between. A hole in our scoring, not a miss.
**Version 2:** done, in the caption of Table 5 and a new column.

## 15. Small ones, all checked
| Place | Old | New |
|---|---|---|
| Figure 2, upper part | "middle case", but it is T8 (0.7 s, among the four fastest); the current is cut at 2, the rule calls at 2.2 | T9 (1.0 s). `traces()` finds the right drive, then takes its first event. Axis to 3, line at 2.2 |
| Figure 1, red line | "the 1 s needed to stop" | "1 s, our guess for the time to stop" |
| Table 3, ARTEMIS | "2.3 s (2.3 to 2.3)" | "2.3 s" |
| Table 6, caption | "a little more than 0.2"; "although they end at a standstill" | "0.21 to 0.37"; "although five of the six end at a standstill" |
| Table 4, below | | "All four tuned settings are the quietest ones we offered." |
| `robival.sha256` | the line of `wet-compacted-1-020-...-INVALID/bogie_dispatcher...` is the checksum of an **empty** file, so the loader stops for every stranger | done at 06:08 UTC (c9defc88...). Everything else in this table is still open in version 2 |

---

## Not taken, because
- **"With 0.3 s of averaging 9 of 11 calls come 1 s before the real stop"** (referee, and the briefing). I count 6 to 8 of 11, version 2 counts 7 of 11. The direction is right, the 9 is not safe.
- **"The makers give an error of 2 to 3 mm"** (numbers reader). The makers warn of exactly that: true errors are centimetres in the open and tens of centimetres under trees.
- **"About 123 times when the robot then got through"** (referee). Most did not simply get through, see repair 7.
- **"Too late for a person"** (student's reader). We have no source for a person's time. The student can measure it.
- **"12 of 12 early enough if 0.5 s is enough"** (doubter; "11 of 12" in version 2). True on our late clock only. From the real stop fewer. Say so beside it.
- **A new score or new limits for an event.** The planned score stays as it was fixed; notes tell the rest.
- **Round all times to 0.5 s.** One sentence on "a few tenths" is enough.
- **Chance hits of the current rule.** Two rough counts that differ, and the sentence they were for is gone.
- **"Quiet for 3 s after a start" as a finding.** It was found afterwards, and in the blind run the rule with it did worse.
- **Looking at the pictures of all 11 events.** Right, but 1.9 GB and not done. Until then write "event", never "dig-in".

## How sure
- **Counted by two programs or more:** all 12 events and their times, tracks and tyres, the late clock, the calls by limit, the spread with other definitions, the fate of the calls (two counts differ by up to 4).
- **Counted once, by me:** A1 and the wheel size, the blind event with both sizes.
- **Read at the source:** the quotes of repairs 2, 4 and 6.
- **Not done:** no pictures of the stops were looked at, no maker was asked, no robot was driven.
