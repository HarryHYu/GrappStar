# Your rover stuck in sand: how hard must one pull? Measure it

**Why:** nobody we found has measured this on a small rover dug into sand. **For** a rover of 1 to 7 kg on four or six wheels. **You need** two people, a luggage scale, 2 m of cord that does not stretch (no nylon, it snaps back), cord to tie the wheels, a spade, a ruler, a phone. **Time,** guessed: 20 minutes to prepare, 6 pulls of about 8 minutes with the digging, 15 to tidy up. **Only half an hour?** Then do one round. It says little, but today there is no number at all. Nobody has tried this page yet.

![Rover in the sand up to the middle of its wheels, cord level at the frame, scale, ruler](measure_it/sketch.svg)

**At home:** weigh the rover with everything on it. Make a mark on one wheel rim and try the slowest speed: the rim should run about **10 cm in 4 seconds**. Your motors can not? Take the slowest, and write it down. **Sand ruins motors and gears:** use a rover that may get dirty.

**At the sand:** dry sand, 20 cm deep. Ask who owns the place, look for glass, an adult is there. Glasses on, nobody in line with the cord, never wrap it round a hand, a small towel over its middle. Hang 2 litres of water on the scale: about 2 kg. Lift the water a little: the number must fall. It stays? Switch off the hold function.

**Three rounds of two pulls.** Toss a coin in every round for which one comes first. Film every pull from the side, ruler in the picture, no people.

1. **The same bed every time.** Loosen the sand 20 cm deep, as long as the rover and 50 cm more, smooth it. Do that again before every pull. Tie the cord low to the **frame**, not to a wheel. Battery off, wheels tied to the frame. Press and wiggle the rover down until the sand reaches **the middle of every wheel**. Its belly stays free. Push loose sand back against the wheels, smooth it, take a photo.
2. **Wheels do not turn:** they stay tied. Pull level, 1 cm a second, 40 cm far. Write down the **highest** kg, and the kg **at the end** while it still moves.
3. **Wheels turn:** dig in with tied wheels in the same way. Battery off, untie **all** wheels, hands away, then battery on. The motors turn the wheels slowly forward while you pull **4 cm in 4 seconds**. Write down the **highest** kg. It comes out alone: write 0. No hands at the wheels.
4. **Stop** at 3 times the weight of the rover, never over 15 kg, or when its rear wheels lift: write the number and "limit". A stone, or something broke: the whole round again. After round 3 stop, good or bad. Fill the holes.

| Kg on the scale | Round 1 | Round 2 | Round 3 | Middle one | Divided by the rover's kg |
|---|---|---|---|---|---|
| Not turning, highest | | | | | |
| Not turning, at the end | | | | | |
| How it ended: out, limit, stone, broke | | | | | |
| Turning, highest | | | | | |
| How it ended | | | | | |
| Which pull came first? | | | | | |

**Write down too:** rover ____ kg. Wheels: how many ____, ____ cm high, ____ cm wide, ribs yes / no. Rim ____ cm in 4 seconds. Belly free yes / no. Sand dry / damp, dry down to ____ cm, one litre of the loose sand weighs ____ kg. Year ____.

**Our guess for wheels that do not turn,** four wheels, pull divided by weight, made before any pull: 2 kg on 10 cm wheels 1.6 (0.9 to 3), 5 kg on 12 cm wheels 1.3 (0.8 to 2.3), 10 kg on 15 cm wheels 1.2 (0.8 to 2.1). Bigger wheels or six wheels: more. **Wheels that turn:** 0.3 (0 to 0.8), careful 0.6. Three rounds can tell 0.3 from 0.6 in your sand, if two equal pulls differ by about 30 % (a guess). They can not tell 0.3 from 0.4. A result that proves us wrong is a good result.

**The table for the computer:** `club.csv` and `club.py` come with this page. Six lines, then `python3 club.py club.csv`. In the table `kg_first_5cm` is the **highest** kg and `kg_60_to_120cm` the kg **at the end**: old names from our own [sand test](../next_version/which_ground/SAND_DAY.pdf), so both can be laid side by side. There a helper turns the wheels of a 5 kg cart with sticks, in six rounds. Compare only pull divided by weight. No names and no address in the table or the picture. Whether and where you share it is up to you.
