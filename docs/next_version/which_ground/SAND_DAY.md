# One morning on sand

**The question:** does our anchor hold more than a stuck cart needs, in the same sand? **Everything so far is calculated. Nobody has pulled any of this.** The prediction below was written down first. A result that proves it wrong is a good result. The page to take along: [SAND_DAY.pdf](SAND_DAY.pdf).

![Prediction](img/prediction.png)

## 1. Print at home (about 5 hours, 200 g PLA, nothing to buy)

| File | Settings | Time |
|---|---|---|
| `../anchor_c/middle_plate_PLA.3mf`, the light scoop | as it is | 1.7 h, 59 g |
| `stl/sand_day_plate.stl`: two cart sides and the flat plough | PLA, 0.28 mm layers, 3 walls, 10 % grid, brim 3 mm, no supports. Do not turn it | about 3.3 h, 142 g |

Times are from slicing programs. The second is scaled from another program, at worst 4.4 h. File the two front edges of the scoop thin, and tape 11 g of coins on top near its nose.

**The cart:** lay a board or a flat box (about 25 x 30 cm) on the two sides, 20 cm apart. Tie cord through the three holes in each beam and round the board, tight. The wheels are fixed on purpose: a stuck rover with its motors off does not roll. ![The cart](img/cart.png)

Tie one cord from both low front holes to one point 50 cm ahead: there the scale hooks in. Load with water bottles until **cart and load together** weigh 2, 5 and 10 kg. A very heavy board: leave out the 2 kg.

**Take along:** luggage scale, phone, 5 m of strong cord that does not stretch, ruler, stick with marks at 5, 60 and 120 cm, small spade, water bottles, tape, slips of paper and a cup, pen, the page, glasses and closed shoes for both, hat, sun cream, drinking water.

## 2. Which place

- **A beach above the tide line** (best: loose and firm sand lie side by side), **a sand volleyball court** or **a big sandpit**. Dry sand at least 18 cm deep: dig one hole and look.
- **Ask who owns it, and ask for a yes.** Not in dunes with plants, not where animals nest, not where others play or lie. Early in the morning is empty and cool.
- Rake through every lane with a stick first: **no glass, no wire.** Fill every hole and pick up every piece of plastic at the end.
- Not in rain, storm or strong wind. Stay away from the water. Shade and a drink after every round.

**Two kinds of sand:** *loose* = dry, runs through the fingers. Loosen each lane 20 cm deep by hand and smooth it. *Firm* = the trodden, damp or crusted sand right beside it. Leave that as it is. On a court: tread one strip firm, three times heel to toe. Write down which it was and take a photo.

## 3. One round = 7 pulls. Five rounds = 35 pulls, about 3 hours

Draw the order from the cup, new for each round. Every pull gets fresh or freshly loosened sand, 40 cm from the last one.

1. **Cart with 2, 5 and 10 kg, loose sand (3 pulls).** Press and wiggle it down until the sand reaches the line through the wheels. If it will not go: dig two slots, set it in, push the sand back. Always the same way. Pull level and slowly, 1 cm a second, until it has moved 5 cm. Write the **highest** number.
2. **Scoop and flat plough, loose sand (2 pulls).** Lay it on the sand, nose toward you, cord at least 2 m and low. Pull 120 cm, 1 cm a second, never jerk. Write two numbers: the highest in the first 5 cm, and the highest between 60 and 120 cm. **It skates on top? The second number is 0,** and write "skated".
3. **The same two on firm sand (2 pulls).**

Film the scale and the marks, take the numbers from the film. Before the first pull hang 2 litres of water on the scale: about 2.0 kg.

## 4. Stop rules

- **Safety, one pull:** stop at **15 kg** for the cart, **10 kg** for the scoop, **3 kg** for the flat plough, or when plastic cracks. Write "limit" or "broke". Glasses on. Nobody in line with the cord, never wrap it round a hand, one foot back. The adult is there all the time.
- **The day:** stop after round 5, **also if the result looks bad or nearly good.** Never add pulls to make it nicer. Never leave one out. Stone or something broke: do the **whole round** again with a new round number.
- **Early end:** the scoop skates in all of the first 3 rounds in loose sand. Then this scoop is dead for today: finish only the cart pulls, they count for every anchor.
- Under 5 complete rounds: no verdict.

## 5. The prediction, made on 24 December 2026, before any pull

In kg on the scale, loose dry sand: best guess (likely range).

| Cart 2 kg | Cart 5 kg | Cart 10 kg | Light scoop | Flat plough |
|---|---|---|---|---|
| 1.5 (0.6 to 3) | 3.2 (1.5 to 6) | 6.2 (3 to 11) | 3.4 (2 to 6.5) | 0.4 (0 to 1) |

**Anchor divided by cart. Over 1 the anchor wins.**

| | Cart 2 kg | Cart 5 kg | Cart 10 kg |
|---|---|---|---|
| **Light scoop, 59 g** | **2.3** (0.7 to 11) | **1.1** (0.3 to 4) | **0.6** (0.2 to 2) |
| Flat plough, 14 to 17 g | 0.3 (0 to 1.6) | 0.1 (0 to 0.7) | 0.1 (0 to 0.3) |

- **So we expect:** the scoop frees the 2 kg cart, about ties with 5 kg and loses against 10 kg. The small plough loses everywhere.
- **Firm sand: no number.** The sums say it either bites or skates. If it skates there in 3 of 5 rounds, the anchor needs a chosen landing place.
- **It counts as a yes** if the scoop wins in all 5 rounds and the middle ratio is 1.5 or more. **No** if it wins in 2 or fewer. In between: just about, not enough to rely on.
- **Our sums are wrong** if the middle of 5 pulls lies outside its range.

Cart: two ways. The one car ever measured gives 0.57 kg for each kg; sand friction plus the sand in front of four narrow wheels gives 1.8, 3.6 and 6.6 kg. The best guess lies between. The scoop and plough numbers are the ones of their own teams.

## 6. After the morning

- Type the page into a table with the columns of the garden test: `soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note`. Soils: `dry sand` (loose) and `firm sand`. Pieces: `cart 2 kg`, `cart 5 kg`, `cart 10 kg`, `light scoop`, `flat plough`. For the cart the second number stays empty. End: `out`, `limit`, `broke`, `stone`.
- `python3 sand_day.py sand_day.csv` puts your dots into the picture above and says yes, no or just about. **That is the picture for the judges.**
- **Call the file `sand_day.csv` and keep it apart.** The garden test's phone page and `analyse.py` do not know the cart or the firm sand: one such line stops the whole table. Its owner was asked and leaves it so for now. Only the lines of scoop and plough in `dry sand` may be copied there, with new round numbers.
- Came out or skated: type 0 for the second number, never leave it empty. A round with "limit" is counted and named, but not in the ratio. **The cart did not move at 15 kg?** Then the anchor holds *at most* so much of what is needed. Say it in those words.

**What it does not show:** a rover whose wheels turn, a real landing, a slope, Mars. The scoop is laid down by hand here, nose first. One place, one day.

## 7. The sentence for the judges

Only true until the test is done. After it, put your numbers in.

- **10 words:** Sand has trapped Mars rovers. Our anchor is for sand.
- **25 words:** Loose sand trapped Spirit for good and held Opportunity for five weeks. Our anchor is made for such sand, and it has not been tested.
- **50 words:** On Mars, loose sand trapped Spirit for good and held Opportunity for over five weeks. Our anchor is made for such ground. By our sums it does not hold in a firm lawn, and the ground beside a sand trap may be too firm. We have not tested it yet.
