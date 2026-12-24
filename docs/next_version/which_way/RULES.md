# The sum behind "which way", in words only

So that anybody can write it again without seeing our program. No results here. All numbers are guesses or calculated unless marked. "Scatter s" means: multiply by e to the power of (s times a normal random number).

**Imagine 100,000 places. In each one:**

1. **Drag of the dug-in rover**, as a share of its weight. First draw the push its own turning wheels give: 0.09 to 0.35, all equally likely. Then draw the drag: equally likely between the larger of 0.12 and that push, and 0.97. **Pull needed with turning wheels = drag minus push.** (Limits measured by others: `WHEELS_MEASURED.md`.)
2. **Screw.** Pick one row of `places_main.csv` (settled garden soil, calculated by `places.py`; each column is the hold in N at the depth reached). Everything about the screw in this place uses this one row. A 2 kg rover presses with 0.6 kg, a 3 kg rover with 0.9, heavier ones with 1.5 kg.
3. **Scoop, 104 g.** In 15 of 100 places it holds 3 N. Else 30 N with scatter 0.40.
4. **Letter:** yes in half of the places.

**The tests, in this order:**

1. **Small screw by hand.** Column "short, hand" for the press of this rover. Three pulls, each the hold with scatter 0.30, cut off at 60 N. Passed if 2 of 3 reach 25 N. If not: the same with the column "long". Remember which point passed (long if none).
2. **Sand day, wheels.** The door is 25 N / 1.5 / 9.81 / (rover + 0.45 kg), as a share of the weight: 0.49 for 3 kg. Two numbers are measured: *free* = the drag, *turned* = the pull needed with turning wheels. Each gets a scatter of 0.20 (one sand against another) and one of 0.30 / root 8 (eight pulls), drawn afresh. On *turned* add the helper's error: 0.05 times a normal random number. **If both are over the door: "no machine", stop.**
3. **Sand day, scoop.** The 140 g scoop holds 1.7 times the 104 g one. Middle of five pulls, scatter 0.30 each, then one scatter of 0.20 for the sand. Passed from 43 N.
4. **Ten screws with the motor,** only if test 1 was passed, with the point that passed. Column: "motor 1.6 kg" for rovers from 5 kg, for 2 and 3 kg the same "hand" column as in test 1. Ten pulls, scatter 0.30, cut off at 60 N. If 8 of 10 reach 25 N: **"screw", stop.**
5. If the scoop passed: letter yes = **"thrown scoop"**, letter no = **"scoop laid out by hand"**. Else **"no machine"**.

**Strong enough in truth:** the pull needed times 9.81 times (rover + top) is not more than the hold and not more than the winch. Screw: column "rover" of its own weight, same point as above, top 0.45 kg, winch 21 N. Scoop: its hold from step 3, top 0.87 kg, winch 30 N.
