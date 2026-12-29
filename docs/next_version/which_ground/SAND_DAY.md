# Sand test

![One finger holds the line end of the scoop down in the sand, the other hand draws the line](../../../docs/media/finger_on_line_end.jpg)
*Computer picture, not a photograph. The second morning: one finger on the line end until the scoop moves. The scoop is not printed yet.*

**Do the short one, on two mornings:** [SAND_DAY.pdf](SAND_DAY.pdf), page 1 the first morning (cart), page 2 what the answers mean, page 3 how to turn the wheels by hand, page 4 boxes for sums and spare rounds, page 5 the second morning (scoop). Little time at the beach, about 50 minutes: [SAND_40_MINUTES.pdf](SAND_40_MINUTES.pdf). The long test is on no calendar: [LONG_TEST.pdf](LONG_TEST.pdf). Everything so far is calculated, nobody has pulled any of this.

# Page one: 8 pulls with the cart, 10 with the scoop, on two mornings

| | What | Pulls | Time, guessed |
|---|---|---|---|
| **Morning 1** | only the cart: turned | 6 rounds of 1 = 6, and locked as the first and the last pull | about 3 hours, no new round after 9:30, at 10 finish the round and stop. Still fresh: one pull with a plain wooden stick |
| **Morning 2** | the scoop, and the locked cart once in every round as yardstick. Then the ribs, if the rings are printed | 5 rounds of 2 = 10, then 5 pairs of short drives | up to 4.5 hours |

> **Changed on 24 December 2026, before any pull:** one morning became two. **Why the locked cart comes again on morning 2:** the scoop is compared with the cart round by round, in the same sand. Another day has other sand.

> **Changed a fourth time on 24 December 2026, before any pull: one trench of dry sand, 12 cm deep, for all pulls of the cart** (120 x 50 cm, 72 litres, filled with the dry top sand from around it, stirred and levelled before every pull). Until then: dry sand 18 cm deep, a fresh lane for every pull. Why: on an open beach in January sand is seldom dry that deep ([IS_THE_SAND_DRY](IS_THE_SAND_DRY.md)). The sand gives way about 9 cm deep under the printed cart, 10 to 13 under a toy with 2 to 3 cm wide wheels ([how_deep.txt](how_deep.txt), calculated). It is the better test too: every pull has the same sand, and far less digging. **What such a morning may say: "12 cm of dry sand over damp sand", never "deep dry sand".** The damp floor is firmer, so the cart comes out a bit easier, if at all (a guess): a "none" is worth more than a "possible". A toy with 3 cm wide wheels feels the floor most. **18 cm stays for the scoop. No scoop in shallow sand.**

> **Changed a third time on 24 December 2026, before any pull: only "turned" stands in the rounds.** Only the turned pulls decide about the machine, "locked" and "free" add nothing to that answer ([sum](four_rounds.txt)). Locked stays as the first and the last pull: it shows if the sand changed. The sticks stay on. By our guessed clock nearly every morning now gets all six rounds done, and 94 of 100 when the helper comes an hour late (before: 31 and 0). **Lost:** a yes or no to "do free wheels help?" and "how many times easier". That needs a morning of its own with six rounds of locked and free. **The extra pull at the end is a plain wooden stick** (step 9): it tells more than three free pulls ([what each test is worth](../../report/WHAT_IS_EACH_TEST_WORTH.md)).

> **Changed once more on 24 December 2026, before any pull: 6 rounds of 3 kinds instead of 5 rounds of 4.** "Half speed" waits for another day, and one round of the six may go the other way. Of 100 mornings on which our guess is true, the old rule missed the yes for "locked or free" in 45, the new one in 22, for the price of 1 wrong yes in 100 ([morning_design.py](morning_design.py)). Most of that comes from the one round that may fail, not from the sixth round. Seven rounds would take almost 4 hours and are not better.

> **Nothing printed yet? Start today.** A pram or a toy truck with four wheels, a school bag with water bottles, 5 kg together. Do morning 1, 8 pulls. By our guesses this answers the first question nearly as well as the printed cart (right side of the door in 84 instead of 89 of 100 cases, `../which_way/tree.py`).
> **What you lose:** the second question (the scoop) completely, and that is most of the answer to "which machine". Also: tied wheels instead of pins, and wheels of another size than in our sums, so write their size down.

> **Added on 23 December 2026, before any pull: wheels TURNED by a helper.** A rover drives its wheels. Freely turning ones judge it too hard: they put it on the right side of the door in only 63 of 100 cases, turned ones in 89 (our guesses).

**The plan of the day** (packing list, times, who does what): [SAND_DAY_PLAN.pdf](../test_days/SAND_DAY_PLAN.pdf). This page explains the test. **One plan since 24 December:** page 2 of the wheel test (blocked and turning, 8 rounds, the same 5 kg cart) asked the same as these pulls and is gone. On morning 2, after the scoop, come [ribs on the wheels](../wheels_first/rib_ring/RIB_RING.pdf), also when no scoop is printed. They took the place of the [hand winch](../winch_rescue/WINCH_RESCUE.pdf) on 24 December, before any pull. The winch is for another day.

**Two questions, in loose dry sand:**
1. **How much easier does a stuck 5 kg cart come out when its wheels can turn?** This is the most useful question of the morning.
2. Does our scoop hold more than the cart needs?

> **Corrected on 24 December, before any pull.** The first version said that the cart needs 3.1 / 4.1 / 6.6 kg (wheels of 5 / 10 / 15 cm). **Withdrawn:** it rested on one car pulled out with a jerk. A laboratory dragged one locked wheel through dry sand and needed 0.84 to 0.97 times its weight [measured, paper](https://link.springer.com/article/10.1186/s40648-020-00183-0). So a cart with locked wheels needs more than I said, and it must be dragged further than 5 cm.
>
> **Corrected once more on 24 December, before any pull and before anybody signed:** two other laboratories needed less for a locked wheel, 0.71 to 0.82 and 0.51 to 0.68 ([table](../../report/pull_to_weight/README.md), lines 9 to 11). So our guess for the locked cart goes from 5.0 (4 to 11.5) to **4.3 (2.5 to 11.5) kg**. A low locked pull is a result, not a mistake ([result](locked_from_half.txt), [sum](locked_from_half.py)).

**First the small one: `../scoop_edge/small_scoop_sharp_PLA.3mf`, 42 minutes. Ten drops from 30 cm into salt or dry sand, [one page](../which_way/DOES_IT_DIG_IN.pdf). 8 of 10 bite, or as that page says: then the big one.**

**The big one:** `../scoop_edge/middle_scoop_sharp_PLA.3mf`, 4.4 hours, **118 g**, about 260 g with all coins: 10 g near the nose, 5 g on each side of the line end, **and 120 g on top of the blade, 60 g on each side of the arm, the same coins left and right, in stacks of two, right against the bar at the rear edge, one long strip of tape over both heaps** ([picture](../scoop_tips/COINS.md)). No tape at the front edges. A heap comes off: lift the scoop, the round again. In all five rounds, never changed between them. (New on 24 December, before any pull: by our 3D sum the coins make up for a front edge that comes out too thick. The pull changes by at most 6 %, so we guess the same with all coins: **5.5 kg (3 to 7)**. 4.3 kg and the stop stay too.) Its edge should come out thin enough, about 0.32 mm: only pull off loose threads and blobs with scissors or tweezers. No filing, no sandpaper, no finger along the edge. Check: about as thick as [three sheets of paper](../scoop_edge/EDGE.md). Do not make the middle rib thinner: it carries the nose. (Changed on 24 December: before, this was the file `middle_scoop_PLA.3mf`, and you had to file.) Tape on 10 g of coins near the nose and 5 g on each side of the line end. **Does Bambu Studio say about 71 g? Then it is the old file. Do not print it:** its arm breaks when the cord pulls from the side (calculated by its team). The strong one is the file in that folder now. The `quick_scoop` (27 g) is only for the question how a scoop lands, not for this.

**The cart comes from the house:**

| Thing | Good? |
|---|---|
| Your own rover chassis | **best**, but only the bare chassis without motors: sand ruins motors and gears, and a gear motor does not let the wheel turn freely |
| Toy pram, toy truck with four wheels | **good**, tie a box on top |
| Box tied on a skateboard | works, but the wheels are small |
| Flower pot trolley | works if the wheels cannot swivel: tape them straight |
| Bin or shopping bag on two wheels | **no**, it tips over, and two wheels are not four |

**Rule:** four wheels that turn easily, about **10 cm** high (8 to 12). Cart and load together 5 kg, weighed on the same scale. For "locked" push in the four pins of the printed cart, or tie every wheel of another cart to the frame with cord. Dug in to the axles, its belly must still be free of the sand. Ask before you take it, sand gets everywhere. **No cart at home? [Print this one](../test_cart/README.md).**

**Prediction in kg, 5 kg cart, dug in to the axles, before any pull:**

| | Highest pull | At the end of the way |
|---|---|---|
| Wheels **locked**, printed cart (wheels 9.5 cm high, 1.4 cm wide) | **4.3 (2.5 to 11.5)** | 3.8 (2.5 to 6) |
| Wheels **locked**, cart from the house, wheels 10 cm high, 3 cm wide | 5.0 (2.5 to 11.5) | 3.8 (2.5 to 6) |
| Wheels **free** | **2.8 (1.3 to 5.5)** | 2 (0.5 to 4) |
| Scoop, 60 to 120 cm | **5.5 (3 to 7)** | |

- **Why two numbers** (24 December, before any pull): for 3 cm wide wheels we say 5.0 kg. The printed cart has 1.4 cm wide wheels and pushes less sand, so the guess is about 4.3 kg (2.5 to 11.5). Until the correction above it was 5.7 and 5.0. The old number stays beside it. For free wheels we first said 2.5 (1 to 5), at the end 1 (0.3 to 2.5), for wheels 10 cm high. The newer sum was made for the printed cart itself and gives 2.8 and 2 (`../wheel_test/predict.txt`). Since 24 December both sheets say that, still before any pull.
- Locked with 5 cm wheels 4.0, with 15 cm wheels 7.5: a wheel dug in to its axle pushes a wall of sand, and a bigger one stands deeper. In the laboratory, where each wheel sank only as deep as it wanted, a bigger wheel needed a little *less*. So wheel size is not settled. Measure yours and write it down.
- The end value for locked wheels comes from the measured wheels, 0.5 to 0.97 of the weight in three laboratories. **The numbers for free wheels are only my judgement.** Nobody we know has measured it.
- **We expect** with the printed cart: free wheels need about two thirds (locked divided by free 1.5). The scoop is a little better than locked wheels (1.3) and wins with free wheels (2.0).

**On the sand:** the place, safety and care rules are the ones of the long version (sections 2 and 4). In short: ask the owner. **No pipe, no cable where we dig: the plans (byda.com.au) say so. No answer yet: no pulls.** Look for glass, an adult is there, glasses on, nobody in line with the cord.

**Printed pieces lie in the shade under a light towel, never on the sand, never in a closed bag. Before each pull hold the piece in your hand: it feels warm? Back into the shade until it does not. In every break take the bottles off the cart. No new round after 9:30, at 10 finish the round and stop.** Nothing printed, no battery in a closed car. Why: at 40 degrees printed PLA has lost 25 to 40 % of its strength (measured by others), and a dark piece on dry sand gets there between 9 and 11 (calculated, paper PLA_IN_THE_SUN, folder faster_print/sun).

**Small towel over the middle of the cord, in every pull of both mornings.** It slows the cord if something lets go.

1. Hang 2 litres of water on the scale: about 2.0 kg. **The number must fall again when you lift the water a little.** It stays? That is the hold function: switch it off, or you cannot read the pull at the end. Lay the scale flat and set it to zero. Fill the trench (scoop morning: loosen a lane 20 cm deep), smooth it.
2. **Morning 1: the printed order.** L locked, T turned. Round 1: L, T. Round 2: T. Round 3: T. Round 4: T. Round 5: T. Round 6: T, L. The sticks stay on all morning. You stop earlier? One locked pull is the last pull all the same. **Was it stuck? Before every pull the sand reaches the axles, the film with the ruler shows it. Not so: this pull again.** A low locked pull is a result, not a mistake (a limit of 2.1 kg stood here for an hour, before any pull: by our sums it threw away 10 to 15 of 100 good mornings). (Changed on 24 December, before any pull: before, a cup of slips decided.) **Morning 2, printed too, no coin:** S scoop, C cart. Round 7: S, C. Round 8: C, S. Round 9: C, S. Round 10: S, C. Round 11: S, C.
3. **Cart, wheels locked** (pins in, levers up): tie the cord on first, then wiggle it in to the axles, or dig slots and push the sand back. Pull level and slowly, 1 cm a second, **at least 40 cm far**. Two numbers: the **highest**, and the one **at the end** while it still moves. Stop at 15 kg.
4. **Cart, wheels free: not on morning 1, only on a day of its own, six rounds with locked, sticks off.** Turn each wheel once by hand to shake the sand out. **Put all four pins in, dig it in just as deep, and only then pull the pins out.** So both kinds get the same bed (24 December, taken over from the wheel test. Before, this page said pins out first). The same two numbers.
5. **Scoop:** set it down on its nose and its line end, nose toward you, **straight: both sides equally high.** **It falls back when you let go. So keep one finger on top of the line end, never in a loop of the cord or in front of the nose, and with the other hand draw the cord slowly 10 cm, half a metre in front of the scoop. Now it stays down: walk to the end of the cord and pull.** Do not press the nose in. These 10 cm belong to the 120, the same way in every round. (The coins at the rear bar make it tip back, calculated: [FALL_BACK](../scoop_grains/FALL_BACK.md).) It tips onto one side while you pull: write T beside the number ([why](../scoop_tips/TIPS.md)). Cord 2 m: **your 1 mm line, or a cord of which 2 m get less than 2 cm longer at 5 kg. No nylon,** it snaps back. **Lay the scoop straight in line with the cord, and keep your hand low: 2 m away, not more than 15 cm above the ground.** Kneel or walk bent, beside the cord. A hand 36 cm up already costs about a third of the pull, 55 cm half, and a cord 10 degrees from the side makes it slide far more often (calculated, [COINS_ATTACK](../scoop_tips/COINS_ATTACK.md)). Hand higher, or cord from the side: write it down, the round again. Pull 120 cm, 1 cm a second. Highest kg between 60 and 120 cm. It only slides on top: write 0. **Stop at 7 kg.** Lay it down by hand, never drop or throw it: its nose can break (calculated).
6. **Cart, wheels turned:** see "Wheels turned by hand" below. This is the round of morning 1, six times. **Sticks back to 10 o'clock before the pins go in and you dig in.** For locked they stand at 11, pins in their holes. Off only for the free pulls at the end.
7. **A dog, a child or a stranger within 10 steps: no pull. In a pull: Stop, cord slack, wait, then only this pull again.** Also when a pin was forgotten and somebody sees it before the next pull, never because the number looks odd. Cross the old number out with one line and write why. The trench counts again and again when it is stirred down to its floor, and a cut with the ruler, down to the floor where the wheels will stand, runs flat at once. A step stands: that sand out, dry sand in, cut again. On the scoop morning a lane used before counts again when it is turned over 20 cm deep (added 24 December, before any pull). Morning 1 six rounds, morning 2 five. Freshly stirred sand each time. Then stop, good or bad. Fill the holes.
8. **Morning 2, after round 11, only if the scoop held 4.3 kg or more in at least 4 of 5 rounds: one extra scoop pull without the 120 g of coins.** The small coins stay. Only to learn, it judges nothing and does not go into the table. We guess **5.5 kg (0 to 7)**: the pull is about the same when it digs in, 0 when it slides.
9. **One pull with a plain stick, under 5 minutes: the last pull of morning 1, if you are still fresh. Not done? After the scoop on morning 2.** Straight wooden stick, 2 cm thick, 40 cm long, upright beside the trench (scoop morning: in fresh loosened sand), 20 cm deep, hammer on soft wood. Loop of the cord right at the sand. Pull level, 1 cm a second, 5 cm far. Stop at **6 kg.** Write the highest kg on the line "stick 20 cm" on page 4, not into the table. We guess **2.4 kg (1.1 to 6.6)**. 3 kg or more: it holds what a careful person asks for this cart with turning wheels. One pull is a hint, no result. Why: by our sum such a stick may hold nearly as much as the light scoop in dry sand, and more in damp sand and soil ([STAKE](../../report/STAKE.md)).

| Kg | 1 | 2 | 3 | 4 | 5 | 6 | our guess |
|---|---|---|---|---|---|---|---|
| **order, morning 1** | L, T | T | T | T | T | T, L | |
| locked, highest / end | / | - | - | - | - | / | 4.3 / 3.8 (printed cart; from the house, wheels 3 cm wide: 5.0) |
| plain stick 20 cm, one pull at the end | | - | - | - | - | - | 2.4 |
| free, highest / end (another day) | / | / | / | / | / | / | 2.8 / 2 |
| turned, highest on the scale | | | | | | | 1.0 (0 to 3.5) |
| morning 2 (rounds 7 to 11): scoop | | | | | | - | 5.5 |
| morning 2: locked, highest / end | / | / | / | / | / | - | 5 / 4.5 |
| each pull: how it ended: out, limit, broke, stone | | | | | | | |

## Wheels turned by hand

![Sticks](img/turned.png)

- **Never by the top of the wheel.** Who pushes there pushes the cart with the same force, about 4 kg for four wheels (calculated, `../wheel_test/turned.py`). The scale does not see it.
- **So with sticks:** 32 cm long, one on every wheel: first all pins into their holes, then tie the stick along the two thin spokes that stand in one line, like a clock hand at 11 (along the thick spoke the pins miss their holes when the stick leans back, and a thin spoke can break). Locking pins out before you turn, never push a stick while a pin is in, free end 28 cm above the axle and 4 cm below it, a cross stick joins the two of each side. One helper turns all four. The hands need only a sixth: about 0.7 kg.
- **Which way, how fast:** top end forward, from 10 to 2 o'clock in 4 seconds, while the cart is pulled 4 cm. **Turn the wheels a little faster than you pull:** the rim then runs 10 cm, 2.5 times as fast as the cart. Slower than the cart, and the wheels brake. One number: the highest. It rolls out by itself: 0. **Stop at 6 kg,** because the helper is near.
- **Dry run on a smooth floor, the evening before.** D = kg to drag the cart with locked wheels. S = kg on a scale tied *behind* the cart while the helper turns the wheels and they slip on the spot. **Helper's push in the sand = 4 x (S - D) / D.** We guess 0.7 kg. Over 1.3: the helper pushes, practise again. **Then go half way to our guess: that is add 0.7 and divide by 2.** The table on the sheet has done this already: look the number up, write it down, nobody halves it again. No dry run: write 0.7 and "guess", never leave it out, else the answer is wrong in about 10 of 100, nearly always too hopeful (calculated, `push_needed.py`). S smaller than D: measure again. (New on 24 December, before any pull. The factor 4 is a sum, the true one may be 1.5 to 5.5: [TURNED_DECIDES](TURNED_DECIDES.md).)
- **Prediction:** on the scale 1.0 kg (0 to 3.5), with the push added **1.7 kg (0.7 to 4.2)**. The middle one of six (the two in the middle, halved) **under 2.5 kg = the door to a machine for a 3 kg rover stays open** (`../which_way/`). Between 2.1 and 2.9 it is too close to call. **Over 2.9 it is a none only if every cut with the ruler ran flat before its pull** (a cut that was mended and then ran flat counts). Not flat, or nobody looked: too close to call. Added on 24 December, before any pull, after a second look: a trace of damp in the sand makes both kinds of pulls about 0.5 to 1 kg too heavy (calculated, input guessed).
- **What it does not show:** only the first 4 cm, not the whole way out.

**Half speed: for another day, not in the 8 pulls** (guesses of 24 December 2026, before any pull). The same cart and sticks, pins out. The tops go only **from 11 to 1 o'clock, while the cart is pulled 10 cm in 10 seconds.** The rim runs 5 cm: half as fast as the cart. This is what happens when a rover's wheels turn too slowly for its winch.
- **Two numbers, both from the film:** the highest up to 4 cm, and the highest up to 10 cm. **Only the first is compared with "turned",** because that one also ends at 4 cm. A pull still rises on longer ways.
- **The hand holds back here.** The sand wants to turn the wheels faster than the helper lets them. So the scale shows too much, by about 0.3 kg (0 to 0.5, calculated once, `../which_way/wheels_while.py`). The dry run does not measure this: there the hand pushes. The program takes off 0.5, the careful side.
- **Our guess, on the scale:** up to 4 cm **3.5 kg (2 to 7)**, up to 10 cm **4.5 kg (2.5 to 8)**. Stop at 6 kg: write 6 and "limit".
- **What it can show:** too slow is much worse than fast enough. **What it cannot show:** whether half speed is better than locked. 4.5 and 4.3 look the same.
- Not the same as the mark "slow": that is a *turned* pull that went wrong.

**What the numbers decide** (highest pulls, divided round by round). **The two rules with "free" count only where free was pulled in four rounds or more. Morning 1 does not plan that any more:**
- **Locked divided by free:** over 1 in at least 5 of 6 rounds and 1.5 or more in the middle one = turning wheels help as much as an anchor half as strong again. Then "let the wheels turn" becomes the first rule of every rescue. 2 or more: as much as one twice as strong. (The mark was 2 until 24 December, before any pull. Our own guess was 1.8, and today's rule calls that a yes in 78 of 100 mornings. It is 1.5 now: then only in 50.) Over 1 in 2 rounds or fewer = it does not help, and we were wrong.
- **Free divided by turned** (the helper's push added): the same rule. Yes = wheels that a motor turns slowly come out easier than wheels that only roll. We expect 1.6 (0.8 to 3.2), a judgement, and see it in only about 61 of 100 mornings.
- **No, with only four rounds: over 1 in 1 or fewer,** not 2 (added 24 December, before any pull: 2 of 4 would be a wrong no too often).
- **Only 4 or 5 rounds can be divided** (one ended at the limit: it counts as pulled)? Then all of them must be over 1.
- **Cart: Six are planned. Four count if the morning ended before the sixth** (10 o'clock, rain, something broke), never because it already looks clear. Three or fewer: no answer, the rounds are kept. **Scoop: all five.** (Made clear on 24 December, before any pull. **Changed the same day, still before any pull: four, not five.** Three readers got 5, 4 and 4 rounds done on paper. By our sums four rounds judge the machine as well as six, and a wrong yes for free wheels comes in 2 of 100 mornings, not 1: [four_rounds.txt](four_rounds.txt).)
- **Scoop divided by locked, both on morning 2:** yes = over 1 in all 5 and 1.5 or more in the middle one. No = over 1 in 2 or fewer. In between: just about.
- **Half speed divided by turned, on that other day, 5 rounds** (both up to 4 cm, corrected for the hands): over 1 in all 5 and 1.5 or more in the middle one = the wheels must run faster than the line comes in. Over 1 in 2 or fewer = it does not matter. We expect 1.8, and with that five rounds say a clear yes in only 5 to 8 of 10 cases.
- **End value of the locked cart under 0.5 times its weight** (2.5 kg): then none of the three laboratories fits your sand.

**Free is not the same as driven.** A rover turns its wheels with motors. That should help more than free wheels if they turn slowly, and it can dig the rover deeper if they spin. That is why the wheels are also turned by hand here, but only for the first 4 cm.

**Time, guessed again on 24 December:** morning 1: 45 minutes to look for glass, check the scale and practise, 7 to 11 for each of 8 pulls, 10 for a break, 20 to tidy up: about 2 hours 10 to 2 hours 45. At 10 o'clock finish the round and stop, because of the sun. Missing rounds: the next dry morning. The first version said 50 minutes for 15 pulls. That forgot the digging: about 60 to 90 litres of sand are loosened for every pull.

**What a good scoop on morning 2 means.** A yes counts for this scoop with all its coins, laid down by hand, in loosened dry sand. It says nothing about a thrown one: by our sums a thrown one holds in only 9 to 20 of 100 ([THROWN](../scoop_tips/THROWN.md)). The next test after a yes is the same scoop in sand that was not loosened. (Changed on 24 December, before any pull. Before, the 104 g scoop came next. With the coins that a hand-laid 104 g scoop needs, it is heavier than the big one without: [COINS](../scoop_tips/COINS.md).)

**What is lost against the long version:** you learn nothing about firm sand beside the trap, nothing about lighter or heavier carts, and you have no second anchor to compare with.

**The film, in one sentence:** *Put the ruler upright beside a front wheel for 3 seconds, so that one can read how deep it sits, then film every pull from before the cord gets tight until the sand lies still, in one go without a cut, with a slip showing the date, the round and "locked" or "turned", the scale's display, the ruler beside the lane, and the smooth sand before and the hole after it in the picture.* The adult walks beside it with the phone, never in line with the cord.

**Take home one closed jar of the loosened sand** (at least a litre): weighed, dried and weighed again it says how damp and how tightly packed the sand was.

**The evening of morning 1:** [SAND_EVENING.pdf](SAND_EVENING.pdf), five steps, 25 minutes (a guess). **What the answers mean and what to do the next day, with three invented examples:** page 2, the same as [SAND_ANSWERS.pdf](SAND_ANSWERS.pdf). What somebody from field robotics would ask afterwards: [ASKED_BACK.md](ASKED_BACK.md).

**At home, if you type it in yourself:** 18 lines into `sand_short.csv`, and the stick as a line above the table: `# plain stick 20 cm deep, kg: 2.4`, columns as in section 8. Rounds of morning 2 get the numbers 7 to 11. Pieces: `cart locked`, `cart free`, `cart turned` (one number only), `cart half speed` (only on another day; first number up to 4 cm, second up to 10 cm), `one scoop`. Above the table one line with the helper's push: `# helper_push_kg=0.7`. For the cart the first number is the highest and the second the end value. Then `python3 sand_short.py sand_short.csv` for the printed cart, or `python3 sand_short.py sand_short.csv 10` for a cart from the house (10 = its wheel in cm). It draws the picture and answers the questions. **The paper form counts.** You may type it in on the phone page [ENTER_PULLS.html](../anchor_tests/results/ENTER_PULLS.html), under "sand test". It asks for the same things and saves `sand_short.csv`.

---

# Page two, for a second day: One morning on sand

**The question:** does our anchor hold more than a stuck cart needs, in the same sand? **Everything so far is calculated. Nobody has pulled any of this.** The prediction below was written down first. A result that proves it wrong is a good result. The page to take along is [LONG_TEST.pdf](LONG_TEST.pdf). It uses the same scoop and a printed cart.

![Prediction](img/prediction.png)

## 1. Print at home (about 8 hours, 260 g PLA, nothing to buy)

| File | Settings | Time |
|---|---|---|
| `../scoop_edge/middle_scoop_sharp_PLA.3mf`, the one scoop, the same as on page one | as it is, no supports | 4.4 h, 118 g |
| `stl/sand_day_plate.stl`: two cart sides and the flat plough | PLA, 0.28 mm layers, 3 walls, 10 % grid, brim 3 mm, no supports. Do not turn it | about 3.3 h, 142 g |

Times are from slicing programs. The second is scaled from another program, at worst 4.4 h. Pull threads and blobs off the scoop's front edges, no filing. Tape on 10 g of coins near the nose and 5 g on each side of the line end.

**The cart:** lay a board or a flat box (about 25 x 30 cm) on the two sides, 20 cm apart. Tie cord through the three holes in each beam and round the board, tight. The wheels are fixed on purpose: a stuck rover with its motors off does not roll. ![The cart](img/cart.png)

Tie one cord from both low front holes to one point 50 cm ahead: there the scale hooks in. Load with water bottles until **cart and load together** weigh 2, 5 and 10 kg. A very heavy board: leave out the 2 kg.

**Take along:** luggage scale (none: PULL_WITHOUT_A_SCALE, folder docs/build/HAVE_IT), phone, 5 m of cord (your 1 mm line, or one of which 2 m get less than 2 cm longer at 5 kg, no nylon), ruler, stick with marks at 5, 60 and 120 cm, small spade, water bottles, tape, pen, slips of paper with the round and the kind for the film, the page, glasses and closed shoes for both, hat, sun cream, drinking water.

## 2. Which place

- **A beach above the tide line** (best: loose and firm sand lie side by side), **a sand volleyball court** or **a big sandpit**. Dry sand at least 18 cm deep: dig one hole and look.
- **Ask who owns it, and ask for a yes. No pipe, no cable where we dig: the plans (byda.com.au) say so. No answer yet: no pulls.** Not in dunes with plants, not where animals nest, not where others play or lie. Early in the morning is empty and cool.
- Rake through every lane with a stick first: **no glass, no wire.** Fill every hole and pick up every piece of plastic at the end.
- Not in rain, storm or strong wind. Stay away from the water. Shade and a drink after every round.

**Two kinds of sand:** *loose* = dry, runs through the fingers. Loosen each lane 20 cm deep by hand and smooth it. *Firm* = the trodden, damp or crusted sand right beside it. Leave that as it is. On a court: tread one strip firm, three times heel to toe. Write down which it was and take a photo.

## 3. One round = 7 pulls. Five rounds = 35 pulls, about 3 hours

**Long test only:** draw the order of the seven from a cup, new for each round. (Morning 1 has its printed order.) Every pull gets fresh or freshly loosened sand, 40 cm from the last one.

1. **Cart with 2, 5 and 10 kg, loose sand (3 pulls).** Press and wiggle it down until the sand reaches the line through the wheels. If it will not go: dig two slots, set it in, push the sand back. Always the same way. Pull level and slowly, 1 cm a second, **at least 40 cm**. Write the **highest** number. (Corrected 24 December: 5 cm was too short, a locked wheel needs about 20 cm until the pull stops rising.)
2. **Scoop and flat plough, loose sand (2 pulls).** Lay it down by hand, the scoop on its nose and line end, nose toward you. Never drop or throw it. Keep the cord at least 2 m and low. Pull 120 cm, 1 cm a second, never jerk. Write two numbers: the highest in the first 5 cm, and the highest between 60 and 120 cm. **It skates on top? The second number is 0,** and write "skated".
3. **The same two on firm sand (2 pulls).**

Film the scale and the marks, take the numbers from the film. Before the first pull hang 2 litres of water on the scale: about 2.0 kg.

## 4. Stop rules

- **Safety, one pull:** stop at **15 kg** for the cart (6 kg for the 2 kg cart, it can tip), **7 kg** for the scoop (its nose can break if it catches on a stone), **3 kg** for the flat plough, or when plastic cracks. Write "limit" or "broke". Glasses on. Nobody in line with the cord, never wrap it round a hand, one foot back. The adult is there all the time.
- **The day:** stop after round 5, **also if the result looks bad or nearly good.** Never add pulls to make it nicer. Never leave one out. Stone or something broke: do the **whole round** again with a new round number.
- **Early end:** the scoop skates in all of the first 3 rounds in loose sand. Then this scoop is dead for today: finish only the cart pulls, they count for every anchor.
- Under 5 complete rounds: no verdict.

## 5. The prediction, made on 24 December 2026, before any pull

In kg on the scale, loose dry sand: best guess (likely range).

| Cart 2 kg | Cart 5 kg | Cart 10 kg | One scoop | Flat plough |
|---|---|---|---|---|
| 1.8 (1 to 6) | 4.1 (2.5 to 11.5) | 7.9 (5 to 21) | 5.5 (3 to 7) | 0.4 (0 to 1) |

*Withdrawn on 24 December, before any pull: 1.5, 3.2 and 6.2 kg for the cart. They were too low for wheels that do not turn.*

**Anchor divided by cart. Over 1 the anchor wins.**

| | Cart 2 kg | Cart 5 kg | Cart 10 kg |
|---|---|---|---|
| **One scoop, 119 g** | **3.1** (0.5 to 7) | **1.3** (0.3 to 2.8) | **0.7** (0.1 to 1.4) |
| Flat plough, 14 to 17 g | 0.2 (0 to 1) | 0.1 (0 to 0.4) | 0.1 (0 to 0.2) |

- **So we expect:** the scoop frees the 2 kg cart, about ties with 5 kg and loses against 10 kg, because the wheels of this cart never turn. The 10 kg cart may reach the 15 kg stop: write "limit". The small plough loses everywhere.
- **Firm sand: no number.** The sums say it either bites or skates. If it skates there in 3 of 5 rounds, the anchor needs a chosen landing place.
- **It counts as a yes** if the scoop wins in all 5 rounds and the middle ratio is 1.5 or more. **No** if it wins in 2 or fewer. In between: just about, not enough to rely on.
- **Our sums are wrong** if the middle of 5 pulls lies outside its range.

With wheels that do not turn, a small rover in dry sand needs roughly 0.5 to 1.2 times its weight. One wheel alone was measured at 0.9, 0.77 and 0.6 in three laboratories. A whole small rover: nobody, as far as we found. Cart: 0.76 kg for each kg (the mean of the three, wheels that had sunk 2 to 4.5 cm) plus half of the extra wall of sand in front of four narrow wheels dug in to the axle. The range is the one of [PULL_SECOND_OPINION.md](PULL_SECOND_OPINION.md), its low end taken down to 0.5 of the weight. The scoop and plough numbers are the ones of their own teams. The scoop was changed on 24 December, before any pull: the new one-piece scoop instead of the older two-part one (3.4 kg, 0.6 to 5). Its stop is 7 kg.

## 6. If there is time: the same track pull (10 pulls, about 30 minutes)

**Question:** does a rear wheel that does not turn need less pull, because it runs in the track of the front wheel? I did not find a measurement of this. That does not mean that there is none.

1. Take the printed cart with 5 kg, its wheels never turn. Set it on **fresh, loosened, smooth sand. Do not dig it in.** Pull level, 1 cm a second, 60 cm far. Write the pull at 50 cm, while it moves.
2. Lift it straight up. **Do not smooth.** Put it back into its own tracks at the start. Pull again, the same way. Write the pull at 50 cm: before it reaches the heap at the end of the track.
3. Five times, each time in a new place.

| Kg at 50 cm | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| fresh sand | | | | | |
| own track | | | | | |

Divide second by first, five times, and take the middle one. **Near 1:** the track does not help. **Near 0.5:** in a track a wheel costs half. **Our guess, before any pull: 0.8 (0.5 to 1.1).** For the fresh sand 4.5 kg (3.5 to 6). It is only like a rear wheel, not the same: here all four wheels run in tracks, and the cart was lifted in between. Keep these numbers out of `sand_day.csv`. Say "I did not find it published", never "I am the first".

**Cord, on both days:** your 1 mm line, or a cord of which 2 m get less than 2 cm longer at 5 kg. No nylon, no elastic: they store the pull and fly when something lets go.

## 7. Five minutes on the kitchen floor, the day before

1. Load the cart, tie the cord, film **one whole pull** over the floor or a carpet. Then watch the film. Three things go wrong on a first pull:
2. **The number cannot be read.** Glare, a dark display, too far away. Hold the phone 50 cm from the scale and walk with it. Can you read every number in the film? If not, tape a paper shade over the display.
3. **The cord is too high.** Your hand comes up and lifts the cart. Hook the cord at the height of the axles, keep the scale just above the floor, use 2 m of cord.
4. **The box tips or slides off.** Put the bottles low and in the middle, and tie them. Pull once with a small jerk: does everything stay?
5. Do the film check with the slip as well: date, round, "locked" or "free" in the picture.
6. The floor's number means nothing for the sand. Do not write it down as a result.

## 8. After the morning

- Type the page into a table with the columns of the garden test: `soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note`. Soils: `dry sand` (loose) and `firm sand`. Pieces: `cart 2 kg`, `cart 5 kg`, `cart 10 kg`, `one scoop`, `flat plough`. For the cart the second number stays empty. End: `out`, `limit`, `broke`, `stone`.
- `python3 sand_day.py sand_day.csv` puts your dots into the picture above and says yes, no or just about. **That is the picture for the judges.**
- **Call the file `sand_day.csv` and keep it apart.** The phone page knows only the short test of page one. It and `analyse.py` do not know the three cart weights or the firm sand: one such line stops the whole table. Its owner was asked and leaves it so for now. Only the lines of scoop and plough in `dry sand` may be copied there, with new round numbers.
- Came out or skated: type 0 for the second number, never leave it empty. A round with "limit" is counted and named, but not in the ratio. **The cart did not move at 15 kg?** Then the anchor holds *at most* so much of what is needed. Say it in those words.

**What it does not show:** a rover whose wheels turn, a real landing, a slope, Mars. The scoop is laid down by hand here, nose first. One place, one day.

## 9. The sentence for the judges

Only true until the test is done. After it, put your numbers in.

- **10 words:** Sand has trapped Mars rovers. Our anchor is for sand.
- **25 words:** Loose sand trapped Spirit for good and held Opportunity for almost six weeks. Our anchor is made for such sand, and it has not been tested.
- **50 words:** On Mars, loose sand trapped Spirit for good and held Opportunity for over five weeks. Our anchor is made for such ground. By our sums it does not hold in a firm lawn, and the ground beside a sand trap may be too firm. We have not tested it yet.
