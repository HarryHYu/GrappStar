# What a reviewer would attack first

29 December 2026, for the paper "Pull low and let the wheels turn". **All of it is calculated, nothing was tested.** Numbers: `paper_numbers.txt`, three sets in the order our guesses, grain simulation, published drag.

## 1. "Your main result is a school book formula. You did not need 40,000 rovers."

**True in part.** The tipping rule is old. Tractor drivers learn it, a thesis measured it, a paper of 2023 has it for a robot on a line on slopes, and a university lesson shows it with a toy tractor. The paper says so in its first part. The part that might be new is smaller: how much it costs compared with everything else, and that this does not depend on which of our three sets for the sand is right. With the line at 55 cm, twice the strength of the anchor gives nothing (9.5, 5.4, 5.2 becomes 9.6, 5.5, 5.2 of 100). We had spent weeks on the strength of the anchor. The big sum showed us that we looked at the wrong part.

**What is weak in the answer:** our search was short, and the paper of 2023, the nearest one, would not open. The student must read it before saying "new". Also, the rule "a third of the wheelbase" holds for a needed pull equal to the weight. That is our choice, not a measurement.

## 2. "Nothing is measured, and the crowd of rovers is invented. What is '29 of 100' worth?"

**Alone, almost nothing.** It is no prediction. We use it only to compare one change with another. The comparison stays when we change the crowd: all slopes up 7, 3, 2 against 21, 20, 20; all slopes down 20, 13, 12 against 37, 34, 36; no reserve in tipping 17, 13, 13 against 29, 27, 28.

**What is weak in the answer:** all these looks use the same model. If the model misses something, all of them miss it. Two examples we know: a line at 8 cm can end up under the sand, and a real wheel may ride up on the sand when it is pulled. Only a pull in a sand box answers this point.

## 3. "Your two programs and your three sets are not independent."

**Right.** One kind of AI tool wrote both programs from the same rules. Once both had the same mistake, and they agreed perfectly. The three sets differ in the drag and the push of the wheels, but share the slopes, the depths, the dead motors, the anchor and the rule for tipping. Set 3 is called "published drag", but the push of its wheels and the depth of its track are our guesses, and the published points come from one wheel of 1.2 m.

**So the agreement shows two things only:** few typing mistakes (27 values, largest difference 1.2 of 100), and that the drag in sand does not change the main result. It does not show that the main result is true.

## The one sentence to keep ready

"We do not know how many rovers it saves. We know that in our calculation a high line spoils every anchor of 20 N or more, and we can test the tipping part with a toy car in ten minutes."

---

# An older review: ten hard questions

*Written for an earlier version of the paper, which had the alarm as its main result. Its numbers are older than the paper. The questions still help to practise.*

**Corrected 29 December: tipping was counted too hard.** This review was written before that. Its questions still hold. Numbers in it that changed, old and now: thrown anchor of 100 that need more help 15 / 13, now 17 / 15; anchor alone 16 / 10, now 19 / 12; arm 42 and 30, now 44 and 33; launcher 42 and 25, now 44 and 27; anchor range 6 to 19, now 8 to 22; map at 7 kg 47 and 32, now 54 and 38. Alarm and reversing do not change.

29 December 2026. **Everything here is about a calculation. Nothing was tested.** Numbers marked (R) are new small runs of `system/chain.py` with 40,000 rovers for this review; all others are in the files of this folder.

**What happened after this review:** it speaks about the first draft. Points 1 to 9 of part 3 are worked into the paper now (numbers in `fair.txt`; the thrown anchor with no alarm is counted there too). Point 10, a measurement of our own, is open, and so is the student's own part in question 10. Reasons 2 and 5 of the verdict still stand.

## Verdict

**Reject as a result, invite again as a short "what should be measured first" paper.** The sums are clean and the limits are written down openly, but the headline comes from how the crowd was chosen and in which order the steps are counted.

Reasons, strongest first:

1. **The headline does not answer the question.** The question is about rovers "that would stay stuck for good". But the crowd is made of rovers that cannot go on **forward**. 15 of the 29 (set 1) and 6 of the 12 (set 2) drive back out without any alarm: they only had to try reverse. Take them away, and of 100 rovers that really need help the alarm saves 16 and the thrown anchor 15 in set 1, and 6 against 13 in set 2 (R). So "alarm first" is a tie in one set and wrong in the other. It stays cheaper, not better.
2. **The crowd is invented.** Depth, slope, dead motors: all guessed, nobody counted real stuck rovers. "29 of 100" is a share of our own guesses. With all slopes up, alarm and backing out give 43, with all down 12 (R).
3. **"Adds 13 in both sets" is chance.** In set 1 the anchor saves 13 of the 71 that are left, in set 2 it saves 13 of 88. More rovers reach it, and it helps fewer of them. Change one guess and 13 becomes 6 to 19 (R).
4. **The map and the chain are two different models.** At 7 kg the map says 47, the chain about 12. The map has level ground, a stronger anchor that sits more often, nothing that jams, and a **much lower rope**. The paper does not say the last two.
5. **There is no measurement of our own.** The one number that decides could be measured in an afternoon with a sand box, and the paper says so itself.

## Ten hard questions, with honest answers

**1. If a rover can simply drive back out, why do you call it stuck for good?**
That wording is wrong. Our rule is "cannot drive on forward". 15 of 100 in set 1 and 6 in set 2 get out by reverse alone, without the alarm. We should show them as their own group.

**2. So which part helps most?**
It depends on the set. Without the rovers that can just reverse, alarm and thrown anchor are about equal in set 1 (16 and 15 of 100), and the anchor is ahead in set 2 (13 against 6). What we can defend is this: try reverse and the alarm first, because they add almost no mass.

**3. Does the order of the steps decide who gets the credit?**
Partly, yes. The anchor comes last, so it only gets the rovers that are left. With no alarm and no backing out at all, the thrown anchor alone frees 16 in set 1 and 10 in set 2, not 13 (R). We should print both ways of counting.

**4. Where does your crowd of 100 rovers come from?**
We made it up. The computer draws depth, slope and dead motors, and keeps the rovers that cannot go forward. We do not know how real stuck rovers are spread. So the percentages are not predictions; at best they show which guess matters.

**5. Then what is a percentage of an invented crowd worth?**
On its own, very little. It is useful for comparing: a dart that holds 6 N frees 0 to 1 of 100 in both sets, and standing wheels make the anchor nearly useless in both. It also shows what to measure first. It does not tell anybody how many real rovers would be saved.

**6. The anchor adds 13 in both sets. Is that a law or luck?**
Luck. In set 2 more rovers reach the anchor (88 instead of 71), but a smaller part of them comes out. The two effects happen to cancel. With other slopes or drag the number runs from about 6 to 19.

**7. Your map says 47, your chain says 13. Which one is right?**
They answer different questions. The map is a kind case: level ground, 75 N, sits in 85 of 100, no jam, no broken blade. Its rope is also only about 5 to 17 cm above the ground at 7 kg; in the chain it is about 20 cm. If we put these things into the chain one by one, we get 47 and 33 against 47 and 32 in the map, so the two fit (R). We do not know which case is closer to real sand.

**8. Two programs agree within 1. Does that show that you are right?**
No. Both follow the same rules, and both came from the same kind of tool. They would share a wrong rule, and in the first run they did: both said 67. The agreement only shows that few typing mistakes are left. And it holds only for the light pull test; with the hard test, which is not in the paper, the arm differs by up to 4.

**9. Will a luggage scale really decide between your two sets?**
Not with one pull. The middle values are 21 N and 44 N. But 90 of 100 rovers lie between about 3 and 48 N in set 1 and between about 23 and 72 N in set 2 (R), so they overlap. We need many pulls, in the same sand, at a known depth, and we must report the scatter.

**10. What did you do yourself, if tools wrote the programs, the attack and the first draft?**
The paper says so openly, and that must stay. *The student must add in own words what was his or her part: the question, the choices, what was checked by hand.* I can explain the formula N = W (x cos b + sin b) and work out one rover on paper. If I cannot explain a line, I say "I do not know" and take it out.

## What had to change before it is sent anywhere

1. **Change the question** to "rovers that cannot drive on forward", also in the box at the top. Show "only had to reverse" (15 and 6) and "saved by the alarm" (14 and 6) as two numbers, everywhere.
2. **Take "the anchor again adds 13" out of the box,** or say beside it that it is chance and runs from 6 to 19.
3. **Count in both orders:** each part alone, and each part added last.
4. **Give the group that goes in:** in set 1, 18 of 100 have dead motors (not 15) and 56 of 100 stand uphill (R). In set 2 it is 15 and 52. So the two sets do not have the same rovers. Say it.
5. **Caption of the map:** add the rope height, "nothing jams or breaks", and "not to be compared with Figure 1". With the rope height of the chain, the 47 is about 34 and the 32 about 22 (R).
6. **Compare the arm fairly.** It gets 17 and 20 with the anchor, but fewer drive back out, because some never go in. In all it is 42 against 42 in set 1 and 30 against 25 in set 2.
7. **Show today's machine with alarm and backing out as well:** 30 and 13. The jump from 1 to 42 is mostly the alarm and reverse, not the new launcher.
8. **"The largest unknown is one force"** is true for set 2 only. In set 1 the slope moves more (33 to 51) than the drag (36 to 50).
9. **"Every unknown number drawn from a range"** is not true. Dead motors, alarm, line, blade and arm are fixed chances; their ranges are used only in Figure 3.
10. **Best of all: make the first measurement.** Even ten pulls on a dug in 5 kg weight with wheels, in one sand box, are worth more than another 40,000 imagined rovers. Without them, call it a plan for a measurement and not a result.

What is good and should stay: the table of what went wrong, the two sets side by side, "no winner" between launcher and arm, the open note on tools, and the limits.
