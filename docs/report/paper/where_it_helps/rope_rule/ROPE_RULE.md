# The rope rule: no higher than a third of the wheelbase

29 December 2026. **Calculated, not tested.** For a rover that is pulled out of sand by its own winch, forward, over its front wheels.

**The place where the rope leaves the rover should not be higher above the floor than a third of the distance between the front and the rear axle.** Otherwise the rover may tip over its front wheels before it comes free.

## The formula

Put the rover on a table. Measure:

- **a** = from the front axle back to the balance point. With two kitchen scales: a = wheelbase x weight on the rear wheels / whole weight.
- **z** = height of the balance point above the table.
- **x** = the pull it needs on level ground, as a share of its weight. Nobody has measured it for a small dug in rover. For the simple rule we take x = 1.
- **b** = the slope, uphill.

**Level: H = 2/3 x a / x.** **Uphill: H = 2/3 x (a cos b + z sin b) / (x cos b + sin b).**

H is the highest allowed place of the rope. The 2/3 is a reserve. With x = 1 and the balance point in the middle, H is a third of the wheelbase. **The weight drops out.** The kit counts only through where it sits: 1 kg over the front wheels of a 5 kg rover makes a 17 % shorter, over the rear wheels 17 % longer.

If you know the strongest pull F of your winch: **H = 2/3 x weight x a / F** (weight and F both in newtons). Then it does not tip on level ground, however deep it sits. On this page x is only a guess, so this second way is the surer one.

## The table, in cm

| Rover | Wheelbase | **A third** | With our guessed pull, level / 10 / 20 degrees up | With the pull of the grain simulation | Axle | Deck | Winch of at most 60 N |
|---|---|---|---|---|---|---|---|
| 3 kg | 25 | **8** | 20 / 16 / 14 | 8 / 8 / 8 | 5 | 13 | 6 |
| 5 kg | 30 | **10** | 23 / 19 / 16 | 11 / 11 / 10 | 6 | 15 | 10 |
| 7 kg | 34 | **11** | 26 / 21 / 18 | 13 / 13 / 12 | 7 | 17 | 15 |
| 10 kg | 38 | **13** | 29 / 24 / 20 | 16 / 15 / 14 | 7 | 19 | 23 |
| 20 kg | 48 | **16** | 37 / 30 / 25 | 28 / 24 / 21 | 9 | 24 | 55 |
| 30 kg | 55 | **18** | 42 / 34 / 29 | 39 / 32 / 28 | 10 | 27 | 92 |

Wheels in to the axles and turning, kit of 1 kg in the middle of the deck. Wheelbase, axle and deck belong to an imagined rover: use your own. The 3 kg row stretches the simulation beyond its data.

- **So the rope leaves below the deck and above the axle.**
- **"Never" does not exist.** At a third of the wheelbase about 1 of 100 (our guesses) or 0 to 8 of 100 (simulation) would still tip. **With blocked wheels 12 to 43, or 42 to 100 of 100.** So let the wheels turn slowly, and give the winch a limit.
- **From 55 cm down to about 12 cm is the big step.** Of 100 rovers that need more than reversing, the anchor saves 9 or 5 with the rope 55 cm up, 19 or 17 at 12 cm, and the same at 8 cm.

## Further back, or under the belly?

- If the rope runs level, it does not matter how far back it is fixed. Only its height counts, at the **last guide it touches**.
- It helps only if the rope runs down. Exit 30 cm high, anchor 1 m away: 10 cm behind the front axle the lever is 25 cm, 10 cm ahead of it 32 cm. With the anchor 4 m away it is 29 and 31.
- Under the belly the rope is lowest: 6 instead of 18 cm allows three times the pull. But a sunk rover sits near the sand there. The rope drags, collects sand and can catch a wheel. A smooth guide in the middle of the front, between axle and deck, is better.

## Ten minutes on the kitchen table

*Repaired on 29 December: the first version had a thin strip and free wheels. A free wheel climbs a thin strip before the car tips.*

You need: a toy car of about 300 g with a wheelbase of about 10 cm, cardboard, sticky tape, a pencil, string, a spring scale or luggage scale.

1. **Tape all four wheels so that they cannot turn.** Tape a pencil flat to the table, across, and put the car with its front wheels against it.
2. Tape a stiff cardboard mast upright near the front axle. Make holes 3, 6 and 12 cm above the table.
3. Balance the car on another pencil and mark that place. The car will turn over **the place where the front wheel touches the pencil**, not over the table. So measure from there: **a** = back to the balance point, **h** = up to the string.
4. Forecast in grams: **weight x a / h.** Example: 300 g, wheels 24 mm across, balance point 5 cm behind the front axle, round pencil 7 mm thick. The wheel touches it 5 mm above the table and 10 mm in front of the axle. Then a = 6.0 cm and h = 2.5, 5.5 and 11.5 cm: about **735, 330 and 155 g**. (An earlier version said 795, 345 and 160: that was for a square strip.)
5. Pull level and slowly until the rear wheels just lift. Three times at each height. Write it down.
6. Tape 100 g over the front wheels, then over the rear wheels. Pull again at 6 cm.

- **The rule holds** if pull x h is the same at all three heights within about 20 %, and the weight at the rear needs more pull than the weight in front.
- **It fails** if twice the h does not need about half the pull. First check:
  - **Does a front wheel climb over the strip? Then you measure climbing, not tipping.** A free wheel of 12 mm radius climbs a 2 mm strip at about 0.7 of the car's weight, but at 3 cm height the car tips only at about 1.7. So the wheels must be taped, and the strip must be a pencil.
  - Is the string level, and is the mast stiff?
- It shows tipping on a hard table. It does not show what pull sand needs.

**How far off may a good test be?** We played the test in a physics program (`table_test.py`, simulated, not tested). It gives 737, 336 and 161 g, so the forecast by hand is right within 3 %. With all the small errors of a careful person at once (string up to 5 degrees off, 2 mm wrong at a and h, 10 g at the scale, mast bending up to 5 degrees), 90 of 100 readings lie in these spans:

| Hole | Forecast | A good test reads |
|---|---|---|
| 3 cm | 735 g | **670 to 815 g** |
| 6 cm | 330 g | **310 to 350 g** |
| 12 cm | 155 g | **145 to 170 g** |

| One thing wrong | 3 cm | 6 cm | 12 cm |
|---|---|---|---|
| String 5 degrees down / up | 780 / 700 | 345 / 330 | 165 / 160 |
| Mast a bit soft (bends 5 to 17 degrees) | 735 | 340 | 165 |
| **Mast very soft (bends 16 to 52 degrees)** | 740 | **395** | **235** |
| **Wheels not taped** | **325, it climbs over the pencil** | 320 | 145 |
| **Pencil comes loose** | the pencil slides away, nothing tips | the same | depends on the tape |
| Balance point 5 mm further back / front | 795 / 680 | 365 / 310 | 175 / 145 |

So watch three things: tape the wheels, tape the pencil well (it must hold the whole pull, up to about 800 g), and make the mast stiff. A soft mast makes the high hole look too good.

## Is this rule new? No

- **Tractor people have long known it.** Their rule: hitch only to the drawbar. A load that hangs higher can turn the tractor over backwards ([Penn State fact sheet](https://ecosystems.psu.edu/research/centers/private-forests/outreach/pa-forests-web-seminar-center/archive/forestry-series/2013/farm-tractor-safety-in-woods-and-woodlots/tractor-overturn-hazards-fact-sheet/@@download/file/E34.pdf); [University of Tennessee](http://grandvalleytractor.com/Useful%20Stuff/files/Tractor%20Safety.pdf)).
- **It was measured.** With the hitch raised from 26 to 68 cm and 3000 kg of payload, the front axle of a tractor on one unpaved test road carried 24.6 and then only 17.5 % of the weight ([Tapang 2022, doctoral thesis](https://airs.org.in/wp-content/uploads/2024/08/Agriculture-Engineer-Tage-Tapang.pdf)).
- **Even the kitchen table test is old:** a [lesson of Purdue University](https://www.asec.purdue.edu/tractor/Teaching%20aids/Lesson%204%20-%20The%20drawbar%20is%20the%20place%20to%20hitch.pdf) pulls a toy tractor over with a rubber band.
- **For a robot on a line:** Polzin and Hughes 2023, [tethered robots on slopes](https://doi.org/10.1080/01691864.2023.2229901): the greatest pull before tipping falls as the line is mounted higher. Only a summary seen, the paper would not open.

What might be new is only the comparison with the strength of the anchor, for a small rover stuck in sand ([paper](../note/paper.pdf)).

## Checks

- The project's own older sum (`jetson_smart/smart_rover/pull.py`), today's launcher on a 5 kg rover, rope 55 cm up: 27.2 N level, 38.7 N at 20 degrees. The formula with the angle of the rope gives the same.
- Two rovers from their makers' files: [Husky](https://github.com/husky/husky/blob/noetic-devel/husky_description/urdf/husky.urdf.xacro), 46 kg, wheelbase 51 cm: a third is 17 cm. [Jackal](https://github.com/jackal/jackal/blob/noetic-devel/jackal_description/urdf/jackal.urdf.xacro), 18 kg, wheelbase 26 cm: a third is 9 cm, just below its axle, so there the rope would have to run under the frame. This shows only that the formula can be used. We found no measured tipping pull for either.
- Making this page showed a mistake in our big sum: it had forgotten that the rope exit sinks with the rover ([RESULT](../system/RESULT.md)).

All numbers: `rope_rule.txt`, program `rope_rule.py`.
