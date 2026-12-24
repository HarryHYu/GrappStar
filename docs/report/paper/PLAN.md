# Your plan: 120 to 168 pulls, about ten days

**Too much for now? Do ONE_MORNING.md first: 30 pulls in 3 to 4 hours.** It also replaces day 3.

Question: **pulled level, does a printed screw hold like a full peg of its outside width, or only like a thin peg of its core?** Nobody has tested these pins yet. All times are guesses. Read PREREGISTRATION.md once before you start.

## What you need

- Printer, about 220 g of PLA. Nothing has to be bought if you have the rest at home.
- Luggage scale, kitchen scale, cord, hammer with a wooden block, spade, ruler, watering can, phone with a small stand, cards for the film codes
- For the soil: jar with lid, food tin, oven, steel rod with a full 500 mL bottle (sheet T7 of the test kit)
- Glasses for everybody, gloves, closed shoes
- 14 strips of ground, each 3.2 by 0.8 m (the last 4 may stay unused). They may lie apart. Ask who owns the garden, and ask about cables and pipes.
- **Two helpers.** One films. The other one reads the films later and must not watch the pulls. An adult for the digging and the oven.

## How many pulls

| | Level | Upward | Together |
|---|---|---|---|
| One strip | 10 | 2 | 12 |
| **10 strips** | **100** | **20** | **120** |
| 14 strips, if they scatter much | 140 | 28 | 168 |
| Before that, trying out | 8 | | 8 |

After strip 5 the program tells you: 10 or 14.

## Day by day

**Day 0, half an hour. Teacher.** Show the question. Ask what use of AI is allowed. Start a logbook today, on paper, with dates.

**Day 1. Print.** `experiment/pins/ALL_FIVE_PINS_plate_PLA.3mf`, all lying the right way. PLA, layers 0.2 mm, 100 % infill, 6 walls, brim 4 mm, supports from the bed only, for places flatter than 35 degrees. About 7.3 hours and 104 g a plate (Bambu Studio): over 4 hours, so start at 7 in the morning. Print it twice, on two days. File the points clean. Print the handle from `docs/next_version/tests/handle.stl` too: the six sided end of every pin is made for it. Measure the width of every pin and write it down. Nobody has printed these pins yet, so print one and look at it before you print all.

**Day 2, 3 hours. Tools and a broken pin.**

- Check the luggage scale with 12 known loads (sheet T0). Under 1 kg it may be coarse. Write down the smallest step it shows.
- Break one 16 mm screw on purpose: clamp the thick part, pull at the neck, a blanket over it, glasses on. New limit = two thirds of that number, but never over 10 kg. By our sums it breaks between 15 and 20 kg.
- Start the jar with soil. It stands 2 days.

**Day 3, 2 hours. Trial.** 8 pulls with the 16 mm peg, 75 mm deep, in soil left alone, not in your strips. Practise filming. Work out the scatter: `python3 -c "import statistics as s,math; print(s.stdev(math.log(x) for x in [your 8 numbers]))"`. Over 0.40: find out why and try again.

**Day 4, 2 hours. Fix the rules, draw the lot, dig.**

- Write the plan in your own words, throw a die six times: `python3 draw.py 3 5 1 6 2 2` with your own numbers (it lists 14 strips). Print `plan.csv`. Give `reader.csv` to the reader.
- Date the plan, sign it, teacher signs it. **From now on nothing changes.**
- Mark the strips. Dig over the halves on the list, 20 cm deep, break the lumps, do not step on them. Wait 7 days.

**Days 5 to 7 (a week later). Three or four strips a day, each about an hour and a half.** The evening before: 13 L of water on each half. **After strip 5 stop:** the reader reads those films, then `python3 analyse.py spread data` says 10 or 14 strips. It does not show who is ahead. Do not work that out.

1. Each half: fill the tin, weigh it, drop the rod 3 times beside the spots.
2. The first pin on the list: in, card into the picture, pull slowly, stop when it lets go or at the limit.
3. **At once:** look into the hole, write what ended it, stone or root yes or no. Then the next pin. Never swap the order.
4. Fill the holes. Tins into the oven at 105 °C, 3 hours. Copy films and photos of the lists to two places.

**Day 8, 3 hours. Reading.** The reader notes the highest number of each film. A second person reads every fifth one. You are not in the room. Check the scale again with the 12 loads.

**Day 9, half a day. Sums.**

- First do one strip by hand with a calculator: 4 times ln(screw / full peg), then the mean. The same with the thin peg. The program must give the same.
- `python3 analyse.py data results`, then, in the same folder, the program `docs/report/paper/paper/make_paper.sh` with `../experiment/results` behind it. That fills the gaps in the pattern.
- Now write **your** paper on an empty page. Read every source before you cite it. Say what the AI did.

## Safety

- Glasses on. Nobody stands in line with the cord. Stand with one foot behind the other: a pin lets go suddenly.
- Never over the limit. White lines or a crack in a pin: throw it away.
- No drill machine on the handle.

## When is it a good result?

Always, if you kept to the plan. "Like the full peg", "like the thin peg", "between" and "not decided" are all worth writing down. **Look at the upward pulls first:** if the screw does not clearly win there, something went wrong with setting the pins.

## If time is short

Do fewer strips, not fewer pins in a strip, and decide it **before** day 4. With 10 strips the chance is 46 to 83 of 100, depending on how much your ground changes. With fewer it is mostly luck. Say so in the paper.
