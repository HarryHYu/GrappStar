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

You need: a toy car of about 300 g with a wheelbase of about 10 cm, cardboard, tape, string, a spring scale or luggage scale.

1. Tape a stiff cardboard mast upright near the front axle. Make holes 3, 6 and 12 cm above the table. Tape a thin strip to the table in front of the front wheels.
2. Balance the car on a pencil. From the pencil to the front axle is a.
3. Forecast in grams: **weight x a / height.** For 300 g and a = 5 cm: 500, 250 and 125 g.
4. Pull level and slowly until the rear wheels just lift. Three times at each height. Write it down.
5. Tape 100 g over the front wheels, then over the rear wheels. Pull again at 6 cm.

- **The rule holds** if pull x height is the same at all three heights within about 20 %, and the weight at the rear needs more pull than the weight in front.
- **It fails** if twice as high does not need about half the pull. First check: is the string level, is the mast stiff, does the car climb over the strip?
- It shows tipping on a hard table. It does not show what pull sand needs.

## Checks

- The project's own older sum (`jetson_smart/smart_rover/pull.py`), today's launcher on a 5 kg rover, rope 55 cm up: 27.2 N level, 38.7 N at 20 degrees. The formula with the angle of the rope gives the same.
- Two rovers from their makers' files: [Husky](https://github.com/husky/husky/blob/noetic-devel/husky_description/urdf/husky.urdf.xacro), 46 kg, wheelbase 51 cm: a third is 17 cm. [Jackal](https://github.com/jackal/jackal/blob/noetic-devel/jackal_description/urdf/jackal.urdf.xacro), 18 kg, wheelbase 26 cm: a third is 9 cm, just below its axle, so there the rope would have to run under the frame. This shows only that the formula can be used. We found no measured tipping pull for either.
- Making this page showed a mistake in our big sum: it had forgotten that the rope exit sinks with the rover ([RESULT](../system/RESULT.md)).

All numbers: `rope_rule.txt`, program `rope_rule.py`.
