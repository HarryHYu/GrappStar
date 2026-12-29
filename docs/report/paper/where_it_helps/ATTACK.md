*Written by a helper who only attacked the first inputs. It speaks about the FIRST version of INPUTS.md; what was changed because of it stands at the end of that page.*

# Attack on the inputs of "where it helps"

29 December 2026. MEASURED = the source measured it. RATING = a maker's number. RULE = rule of thumb. MINE = my judgement or sum.
Every linked page was opened today. Nothing in the repository was changed.
To see what matters I rebuilt the balance from the text of INPUTS.md (400 000 draws a box, one change at a time). It is a quick copy, **not** the yard and not your program. "Points" = of 100 stuck rovers, how many more the anchor frees than the wheels.

## The short answer

1. **The big anchors are too light on paper.** 1000 N for 4 kg is rosy, most of all in mud. This moves the 10 to 30 kg boxes most.
2. **"Wheels only" hangs on one invented number, k.** It decides who needs no anchor, in every box. No source gives it for a dug-in rover.
3. **Tipping rules the small boxes, and its formula disagrees with the yard's own code.** One error is harsh, one missing piece is kind. Together: a little too kind.
4. Mud and loosened garden soil stay nearly blind for a small stuck rover. The rows should say so on the map.

## Table: input by input

| Input now | Verdict | Why, source | Kind |
|---|---|---|---|
| d0, rolling drag 0.05 to 0.20 | **keep** | A 290 kg model tractor in tilled, then rolled clay loam: 0.10 to 0.18 ([1], figure 6) | MEASURED, read off by me |
| s1 moist 1.0, garden 0.9 | **keep the range, mark "blind"** | Found nothing, for any small vehicle. Raising s1 by half costs the anchor only 0 to 4 points, so it is not worth more search | nothing found |
| s1 mud 1.0 (0.5 to 2) | **keep, mark "blind"** | Only the army rule. Nothing small found | RULE |
| d1 moist, garden, mud | **keep, mark "blind"** | Nothing found for a vehicle in to its axles. Half as much again or a third less changes the added share by at most 7 points, but the wheels-only share by about 10 | nothing found |
| T moist sand 0.14 to 0.30 | **0.14 to 0.45** | Army laboratory, sand with 1.4 % water, wheels under 67 to 670 N, 20 % slip: 0.27 to 0.60 ([2], page 107). But they hardly sank, a dug-in wheel has less | MEASURED |
| T garden 0.15 to 0.40 | **0.10 to 0.40** | The model tractor: 0.10 at 6 % slip, 0.37 at 23 %, 0.43 on the second pass ([1], figure 4). That soil had been rolled and the tyres were big, so this is an upper end | MEASURED |
| T mud 0.05 to 0.25 | **0 to 0.40** | A bladed paddy wheel in tilled soil with 37 % water pulled more than its load: 93 N under 59 N, 118 N under 107 N ([3]). That is a special wheel. It shows that ribs matter, not that rovers do this. A smooth wheel in real slop can have nearly 0 (MINE) | MEASURED, does not carry over |
| k, back out, 0.5 to 1.0 | **0.6 to 1.1, and run 0.3 to 0.8 and 0.7 to 1.1 as second looks** | The one number found: the second pass rolls with 15 % less drag, k = 0.85 ([1]). Not dug in. Thrown-up sand behind the wheel can make it over 1 (MINE) | MEASURED, does not carry over |
| Depth 0.3 to 1.5, flat | **keep, say it is invented** | Nothing found. It puts about 46 of 100 stuck rovers over the axles | nothing found |
| Motors dead, 15 of 100 | **keep, write "drawn"** | Dead ones are never thrown away, so among the *stuck* it becomes 15 to 18, by my copy. Small effect | MINE |
| 75 N for 0.8 to 2.0 kg | **keep in dry sand; mud 1.0 to 2.5** | The 0.79 kg set ([4]) is real, but only in dry beach sand and after 60 cm of dragging. In soft mud a 1.1 kg scoop anchor held 156 N ([5]) | MEASURED |
| 200 N for 1.5 to 4 kg | **keep in sand; mud 2 to 5** | Anchor alone: 0.7 kg plough in dry sand, 1.2 to 1.5 kg scoop in mud (sums below) | MINE from MEASURED |
| **1000 N for 4 to 10 kg** | **5 to 12; mud 6 to 14** | Anchor alone: 3.3 kg plough in dry sand, 6 to 7 kg scoop in mud, then the winch | MINE from MEASURED |
| Scatter of the hold, 0.4 z | **0.55 z** | Repeated pulls of the same big anchor at the same place: middle spread 0.54, from 0.13 to 1.04 (12 anchors, [6] [7]). Small ones: "often 50 percent or more" ([5]) | MEASURED, spread is my sum |
| Sits in 85 of 100 | **70 (50 to 95); dry sand 85 is fair** | See section 3 | mixed |
| Rover carries at most half | **main case a third; half as second look** | See section 4 | RATING |
| Rope 0.15 to 0.5 L up, tipping | **repair the formula first** | See section 2 | MINE |
| Slope, half flat and half 2 to 20 | keep | Did not search | - |

## 1. Hold divided by weight, small anchors

| Anchor | Ground | Hold per kg of anchor | Kind |
|---|---|---|---|
| Plough 0.25 kg | dry beach sand | 300 N | MEASURED [4] |
| Soft inflated roots, 0.30 kg, pulled **up** | loose Mars test soil | 400 N, three pulls. Its power was outside | MEASURED [8] |
| Scoop anchor 1.1 kg | soft mud | **137 N** | MEASURED [5] |
| The same make, 20 kg | soft mud | 164 N | MEASURED [5] |
| Claw / plough / light fluke, 9 to 21 kg | San Francisco mud | 60 / 92 / 405 N | MEASURED, table in [7] |
| The same claw and fluke | sandy bottom, Miami | 400 / 3900 N | MEASURED [6] (paid for by the maker of the fluke anchor) |
| Driven plate 0.028 kg | "normal soil", hammered in 0.5 m deep | 1330 N from one piece | RATING [9], needs a hammer and a steel rod |

- **Hold grows about in step with weight** (power 0.92 to 1.0, makers' consensus; the magazine's own pulls agreed within 20 % [5]). So sizes may be scaled.
- **The same metal holds a small part in mud of what it holds in good sand**: claw a seventh, fluke a tenth. All of these lay under water.
- **1000 N in mud, sum:** 1000/137 to 1000/164 = 6 to 7 kg of scoop. A light fluke would be 2.5 kg, but it is large, and the 0.9 kg one was "occasionally fussy" in soft mud ([10]).
- **Winch for 1000 to 1250 N:** I found no product page in this class. The nearest ones: 6.7 kg for 907 kg of pull ([11]), 11 kg for 450 kg ([12]). 2 to 4 kg is my guess. The 543 g launcher and winch of [4]: the paper does not say how hard the winch can pull.
- **Not one measured number** for a 0.1 to 3 kg anchor in moist (not wet) sand, nor in loosened garden soil. The magazine measured firm sand too, but the page shows no figures.
- **Missing input: the drag-in.** Small anchors needed 1.2 to 3 m to reach full hold ([5]), the 0.25 kg plough was dragged 0.6 m first ([4]). With an anchor 4 to 5 m away that can use up half the rope before the rover moves. Suggest 0.5 to 3 m, and no help if less than about 1 m is left.

## 2. Tipping: look at this before the run

- INPUTS: (0.5 L cos b **minus** 0.35 L sin b). The rope pulls uphill and forward, the rover turns over its **front** wheels, and the slope then moves the weight *back*. So it must be **plus**. The yard's own `tipping_pull` in `jetson_smart/smart_rover/pull.py` gives plus. Too harsh on slopes: 0 to 5 points.
- Missing on the other side: the sand holds the wheels **under** the surface, so the lever is rope height plus that depth. Too kind. With a depth of 0.6 of the sinkage and the right sign: 2 to 6 points less at 200 N for 5 and 10 kg.
- Why it matters: at 200 N tipping is the limit in about 8 of 10 cases at 5 kg and 7 of 10 at 10 kg. A stronger anchor buys nothing there, a lower rope does.

## 3. Does it set?

- Laid and dragged in dry beach sand: 20 of 20 dug in ([4]). MEASURED. This supports 85 or more **there**.
- Big anchors, dropped or thrown from a boat, sandy bottom: 1 of about 50 did not set in Miami ([6]). In Puget Sound one model failed 10 of 10, the others about 5 of 43 ([7]). MEASURED.
- A 1 kg claw thrown from a dinghy "set no matter how casually we tossed it", but it held little ([10]). An opinion after a season, not a count. Setting and holding are two things.
- **Thrown on dry land by a machine, in mud or garden soil: found nothing.** Keep our own 12 to 17 of 100 beside it as a second look. The result falls nearly in step with this number.
- "Laid by a person": that person could also lift out a 2 to 20 kg rover. Say on the map that it shows the anchor, not a rescue without people.

## 4. What small rovers carry (RATINGS, whole payload)

| Rover | Own weight | Payload on rough ground | Share |
|---|---|---|---|
| Husky [13] | 50 kg | 20 kg (75 on easy ground) | 0.40 |
| Scout Mini [14] | 20 kg | 10 kg (its sheet does not say which ground) | 0.50 |
| Jackal [15] | 17 kg | 10 kg | 0.59 |
| Leo Rover [16] | 6.5 kg | 5 kg (its sheet does not say which ground) | 0.77 |

So a half is about the **whole** payload. Nobody buys a rover to carry only its rescue. A third leaves something for the real job (MINE). "No limit" should not be shown to the reader as a real choice.

## 5. How often do they get out alone?

- **No rate found** for wheeled rovers in sand, mud or soil, after three searches.
- A tracked robot in a snowy forest: 62 partial stops, back-and-forth driving was needed each time to go on ([17]). No total is given of stops that did not end that way. MEASURED count, wrong ground, tracks.
- A 400 kg rover, wheels nearly in to the hubs: inching (wheel base made longer and shorter) brought it out ([18]). MEASURED, but it was not fully stuck.
- INPUTS lets the rover back out **once**. Rocking, steering and trying again are missing. That is kind to anchors. It also gives the anchor only one try, which is harsh. If the anchor gets a second try, give it to the wheels too.

## 6. The three inputs that turn the answer

| | Direction today | Size in my copy (points added by the anchor) |
|---|---|---|
| **1. Weight of the 200 and 1000 N sets, with the carrying limit** | **too kind** | 1000 N, 20 kg rover in mud: 46 now, 23 with 6 to 14 kg, 21 with a third as limit, 4 with both. 30 kg: 46 to 23 with both. 200 N, 5 kg rover: 17 to 0. From 45 kg up: no change |
| **2. k and the single try of the wheels** | **open.** The one number (0.85) says a bit too harsh, the missing rocking says too kind | k 0.3 to 0.8: wheels alone free 51 of 100 in garden soil, not 38, and 200 N at 10 kg falls from 36 to 26. k 0.7 to 1.1: 30 of 100, and 43 |
| **3. Does it sit and how far the hold scatters** | **too kind outside dry sand** | 70 of 100 and 0.55 z: 200 N at 10 kg in garden soil 36 to 29. At 15 of 100: 9 |

Tipping (section 2) is a close fourth and the only one that you can repair without a source.

**All changes together** (k 0.6 to 1.1): 1000 N in garden soil gives 8 (was 40) at 20 kg, 23 (39) at 30 kg, 32 (39) at 45 kg. 200 N at 10 kg gives 22 (was 36). **40 and 75 N hardly move above 5 kg.** So "a strong anchor for 45 to 60 kg" and "a light anchor for about 5 to 10 kg" survive my attack. "1000 N for 10 to 20 kg" does not.

**One check with a real machine:** the 75 N set of [4] brought its light rover from 15 to only 17 degrees, then the ground under the anchor gave way. Let your sum play that case. If it promises much more, it is too kind.

## Could not open, not used
Two army reports on small tyres in sand and clay, a study of 119 pulled tent anchors, a patent with auger pulls (pictures only), the paper with the pull of four field robots.

## Sources
[1] [model tractor](https://library.csbe-scgab.ca/docs/journal/31/31_2_125_ocr.pdf) [2] [wheels for Moon cars, 1970](https://ntrs.nasa.gov/api/citations/19700020218/downloads/19700020218.pdf) [3] [paddy wheel](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9680438/fullTextXML) [4] [launched plough](https://aschepelmann.github.io/papers/ICRA2025.pdf) [5] [small and large anchors](https://www.practical-sailor.com/sails-rigging-deckgear/small-versus-large-anchors) [6] [Miami 1990](https://www.ussailing.org/wp-content/uploads/2018/03/Sand_Anchor_Test_1990.pdf) [7] [Puget Sound, with the San Francisco table](https://www.ussailing.org/wp-content/uploads/2018/04/anchor-study.pdf) [8] [soft root anchor](https://arxiv.org/pdf/2511.10901) [9] [driven plates](https://cdn11.bigcommerce.com/s-11cqjpjngs/content/files/DuckbillCatalog.pdf) [10] [dinghy anchors](https://www.practical-sailor.com/issues/37_60/features/Dinghy-Anchors-Big-Anchor-Tech-Scaled-Down_11881-1.html) [11] [winch 907 kg](https://www.karkkainen.com/en/moment-2000-wr-907-kg-winch-with-wireless-remote-control) [12] [winch 450 kg](https://www.sealey.co.uk/geared-winch-with-brake-450kg-line-pull-12v-ph12545/) [13] [Husky](https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/husky/a200/user_manual_husky) [14] [Scout Mini](https://www.generationrobots.com/media/agilex/Scout-Mini-product-sheet-EN.pdf) [15] [Jackal](https://www.generationrobots.com/media/Jackal_mobile_robot_DataSheet_Sept2020.pdf) [16] [Leo Rover](https://2e51457b.fictionlab-docs.pages.dev/leo-rover/1.8/documentation/specification) [17] [forest robot](https://arxiv.org/pdf/2608.27628) [18] [inching](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf)
