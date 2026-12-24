# Dry, hard garden ground in January: what now?

24 December 2026. **CALCULATED and read from published tables. Nobody has tried any of it in this garden.** For the owners of the garden pages and the drill form: the words to copy are in the boxes. None of their papers was changed here.

**Short answer.** In dry ground the garden plan stops at the first stick. Watering is allowed, but the 10 litres a square metre in our papers wet garden soil only 4 to 8 cm deep, and the pieces go down 8. It takes **30 litres, two evenings before.** A watered spot is **its own ground**, never "moist garden soil".

## 1. What happens in dry ground, and what our papers say

| Test | In dry, hard ground (calculated) | What the paper says today |
|---|---|---|
| Thick and middle stick, long screw, 8 cm | the thick stick needs 30 to 80 kg for its first cm: it does not stand by hand. The hammer needs about three times as many blows. Once in, most pulls end at the 15 kg limit: **no answer** | GARDEN_PULL_TEST: "only a fingernail marks it: do not test here". Thin folder: another place. Fix-it page: another corner, or water. WAY_OUT: water. **GARDEN_DAY: do the thumb test and write it down, not what to do when only a fingernail marks it** |
| Small red screw | hardly past its point with 0.9 kg | FIRST_HOUR: write moist or dry. A stick that fails counts. No word about water |
| One drill by hand | under 1 cm, about 1 of 100 for the dart | BITE_TEST: write moist or dry. No word about water |
| Rod on the scale | over 4.5 kg at 3 cm: stop | NAIL_TEST: do it again after rain or a dry week |

**Not the same everywhere.** The water also has two amounts of time: GARDEN_DAY and the thin folder say the evening before. That is too short and too little.

**The worst trap: the door NO.** "Under 1 cm even with 1 kg" in bone dry ground, and in a dry bed, would close the dart's road because of the weather. **A no in dry ground is a no for dry ground only.** Before door NO the drill gets its tries in moist or watered ground too.

### The rule, decided on 24 December. The same words in five places

> **NO counts only if the drill was also tried in moist or watered ground.**
> **Too dry to say. Water one spot (one can, two evenings before) and try again.**

- **For whom:** all six tries with 1 kg stayed under 1 cm (three in ordinary ground, three in the bed or bucket). At least one of the two lines must have been moist, wet or watered. Both dry: no door, the second sentence.
- **Nobody wrote if it was dry or moist?** No door either: ask first. A yes, and the plan HALF, need nothing new.
- **A yes on a watered spot** is a yes for watered ground, and the word stays in the sentence.
- **The five places:** drill form (`BITE_TEST`, `THREE_DOORS`), thin folder page 5, `scripts/after_a_test.py`, the phone page (`today_page`), the test kit page (`enter.html` and `analyse.py`). `check_five.py` compares them.

## 2. Water: how much, how long, how deep

| Soil | 10 litres on a square metre reach | 30 litres reach | Goes in, once the top is wet |
|---|---|---|---|
| Sand | 7 to 31 cm | 20 cm and more | 20 to 30 mm an hour |
| **Garden soil (loam)** | **4 to 8 cm** | **11 to 23 cm** | 10 to 20 mm an hour |
| Clay | 3 to 4 cm | 8 to 13 cm | 1 to 5 mm an hour |

1 litre on a square metre is 1 mm of rain. Speeds and stored water: FAO ([infiltration](https://www.fao.org/4/s8684e/s8684e0a.htm), [water in soil](https://www.fao.org/4/r4082e/r4082e03.htm)). The depths are my sum (`water.py`), with a guess for how much drier than "empty" a January surface is. Dry soil takes the first water faster. Sand has drained after a few hours, clay after 2 to 3 days.

For 15 cm of wet soil: 30 litres for loam, up to 55 for clay. The pull field, 32 places with 20 cm of edge, is about 5 square metres: 16 cans, better a hose, about a quarter of an hour of water. One drill spot of 50 x 50 cm: one can.

> **Is the ground dry? Water it two evenings before, not one.** 30 litres on each square metre, in three goes of 10, one hour apart. It stands or runs off? Wait, then go on. One can of 10 litres is enough for a drill spot of 50 x 50 cm. Lay an old sheet over it against the sun. An adult looks up the local water rules first.
> **The spade decides, not the litres.** Before the test cut one hole beside the field: dark and moist down to 15 cm? Go. Lighter and hard below? Once more 10 litres, and wait another day.
> **Shiny or sticky at 8 cm? Too wet.** Wait a day.

## 3. One rule, so that nothing gets mixed

> **One table, one ground, one kind of water.** Ground without water, ground after rain and ground that you watered are three grounds. Each gets its own sheet, also in the same garden. Start a new sheet when the word changes.
> In every sentence with a number the word stands too: "settled soil, **watered**, 2.1 kg". Never write "moist garden soil" for a spot that you watered.
> **Two mornings of one garden test:** both without water or both watered, the same litres, the same wait. Rain between them? Go on when nothing shines or sticks at 8 cm: the pieces are compared inside each round, and by our sum rain makes all of them weaker alike ([sums](../../report/paper/garden_pulls/swap_and_rain.txt)). The kilos of the two days stay apart.

Why its own ground: watered soil is wet above and dry below, and nobody knows if it is as firm as after weeks of rain. The rover will not water its ground either: a yes on a watered spot is no yes for a dry field.

**The ground line for every form** (one line, 7 mm):

> Ground: settled / bed / lawn / sand &nbsp; **At 8 cm: dry / moist / wet** &nbsp; **Water: none / rain ____ days ago / I watered ____ litres a square metre, ____ hours ago**

- PULL_FORM has only "last rain" today: the two bold parts are missing. BITE_TEST and FIRST_HOUR have moist or dry and days since rain: only "I watered" is missing.
- Typed in: the drill table of the test kit has the column `wet` (dry, moist, soaked), but no watered. The phone page for the pulls has only five soil names. Until that changes: the word **watered** as the first word of every note.

## 4. Dry, moist or wet? Two minutes, no tool

> Dig 8 cm deep with a trowel or a spoon. No cable plans yet: only 5 cm. Take a handful from the bottom of the hole.
> **1. Squeeze it** hard for 5 seconds. Open your hand, poke the lump once.
> **2. One drop of water** beside it, on the same soil.
>
> | | The lump | The drop | Write |
> |---|---|---|---|
> | Powder, or hard crumbs. No lump | falls apart at once | makes a clearly darker spot | **dry** |
> | A lump that holds, hand only a bit dirty | breaks into a few pieces | hardly darker | **moist** |
> | A lump that shines, or water on your hand | bends or smears | stays on top | **wet** |
>
> The two do not agree? The drop counts: sand makes no good lump even when it is moist.
> **With a jar:** put the handful in, close it, shake ten times. Dust on the glass: dry. Clean crumbs: moist. Smears that stick: wet.

The lump follows the table that farmers use ([soil moisture by feel](https://extension.umn.edu/natural-resources/conservation/agricultural-soil-and-water/irrigation/estimating-soil-moisture-by-feel-and-appearance-method): loam at its driest is powdery, at its fullest it leaves a wet outline on the hand). **The drop and the shaken jar are my own idea, GUESSED.** Try all three once on dry soil from the path and once on soil just watered, before the first test. This is not the jar test with washing-up liquid: that one says how much sand is in the soil.

## 5. What to do on a dry day, in this order

1. **Drill first, as it is, dry:** three tries with 150 g. We expect three times no. That is a true answer for dry ground, on its own sheet.
2. **Water one spot,** wait two nights, the same three tries on a second sheet. That shows what water does, for one can.
3. **Pull test:** only on moist or watered ground. Only a fingernail marks it on the morning? No hammering, no pulls. Water, and take the morning after next.
