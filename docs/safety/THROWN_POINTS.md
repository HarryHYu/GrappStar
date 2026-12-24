# Thrown things with a point: rules, injuries, and our dart

23 December 2026. **This is no legal advice. An adult asks the authority, in writing, before anything with a point is thrown.** Energies are calculated from planned speeds, nothing was thrown.

## 1. The short answer

- **Our newer ideas look like the banned lawn dart.** The US rule describes it as: a long thin tip, made to hit the ground tip first, about 30 cm long, 113 to 227 g, front shaft about 6 mm thick [1]. The scoop (121 g), the fork (133 g, 27 cm, two 4 mm rods) and a dart with a spike in front (255 g) are close to that or heavier.
- **Today's dart is less like it:** soft nose first, drill points folded back. But if it tumbles, a drill point can hit first.
- **No soft cap makes 6.6 J harmless.** That is 255 g falling on a head from 2.65 m. Only one thing protects people: **nobody is there.**

## 2. What the rules say

| Where | Rule | How I know |
|---|---|---|
| USA | Every lawn dart is a banned product (16 CFR 1306). Reason: they can go through a child's skull, "during reasonably foreseeable use or misuse" | **opened** [1] |
| Canada | "Lawn darts with elongated tips are banned", because of skull puncture | **opened** [2] |
| Australia, lawn darts | **Not found.** One garden website says they are banned, without a source. The product safety site refuses automatic access. **An adult should look there and ask** | not confirmed |
| Australia, toys that shoot | There is a mandatory standard for projectile toys (2020, changed 2021). A warning is needed above 0.08 J | **opened**, a test company's summary [5], not the standard |
| New South Wales, weapons | The police list names a dart thrower "and similar devices designed to project a dart". **This may matter to us.** Page and law site do not allow automatic access | search result only |
| USA, toys | At most 2500 J/m2 (0.25 J/cm2) for projectiles over 0.08 J | **opened** [3] |

We build no toy and sell nothing, so the product rules may not apply. They still show what experts call dangerous. The weapons question is a different one: it goes to the Firearms Registry (letter draft in this folder).

**Injuries, USA, before the ban [1]:** about 670 a year in hospital emergency rooms. About 40 % were puncture wounds. About 57 % hit head, face, eye or ear. Three children died, aged 4, 7 and 13.

## 3. Our things in numbers

| What hits first | Weight, speed | Energy | Area that hits | Energy per area | Against the toy limit |
|---|---|---|---|---|---|
| Today's dart, soft nose | 255 g, 7.2 m/s | 6.6 J | 4.2 cm2 (from the drawing) | 1.6 J/cm2 | 6 times over |
| Today's dart, tumbling, one drill point | same | 6.6 J | about 0.01 (guess) | about 660 | far over |
| Fork, two points | 133 g, 8 m/s | 4.3 J | about 0.02 (guess) | about 210 | far over |
| Scoop, tip as printed | 121 g, 7 m/s | 3.0 J | 0.02 (the group that drew the scoop) | about 150 | far over |
| Scoop, tip filed sharp | same | 3.0 J | 0.008 (the same group) | about 370 | far over |
| Spike with a wedge edge (drop test) | 255 g, 7.2 m/s | 6.6 J | 0.10 | 66 | far over |
| The same with a flat soft cap, 40 mm | same | 6.6 J | 12.6 | 0.5 | 2 times over |

**For scale:** in tests on bodies, rubber rounds went through skin from about 33 J/cm2 on average at the weakest place [4]. Every point above is over that, the soft nose is far under. A sharp point probably needs less than a rubber round. I found no such number for the skull or the eye. **Under 33 does not mean safe:** a blunt blow can still break bone or an eye.

## 4. Three rules for the design

1. **No bare point in front in flight.** Points stay folded back or behind a soft, wide nose. If a point must lead (fork, scoop, spike), it wears a soft cap of at least 40 mm for every throw that does not test digging. A cap that the ground pushes back would also be pushed back by a body, so it is no protection for people.
2. **The least energy that does the job.** Start with one spring. Example, calculated by the group that drew the fork: one spring instead of two gives 2.9 J instead of 4.3 J, and it still lands 27 mm deep in settled loam instead of 32. Lighter before faster. No new idea with more than 6.8 J (two springs, likely sum) without a new risk form. The form for today's dart goes up to 8.5 J, the careful sum for three springs.
3. **It must fly nose first or not at all.** Show it with a capped or blunt dummy of the same weight, 10 throws of 10, before the first throw with a bare point.

## 5. Three rules for the test day, besides the 20 x 10 m zone

1. **Nobody in front, on any side of the line of flight, until it lies still.** All stand behind the launcher and behind a board. One adult only watches for people and animals and can stop everything. No small children on the ground at all.
2. **Caps on until the last moment.** The cap comes off only when the thrower is aimed, with springs relaxed. It goes back on before anybody carries the dart. Nobody catches, throws or drops it by hand.
3. **Glasses for all, and first aid ready.** Something stuck in a person stays in: call 000. Count the pointed parts before you leave.

## 6. Not checked

The full Australian standards, the NSW list itself, the current toy standards (the 2500 J/m2 is from the 2016 edition), and school rules. **To ask:** the Firearms Registry (does "projects a dart" cover this?), and the product safety authority (is there a ban on lawn darts, and does it cover a thing one builds oneself?).

**Sources, all opened:** [1] [US rule, 16 CFR 1306](https://www.govinfo.gov/content/pkg/CFR-2022-title16-vol2/pdf/CFR-2022-title16-vol2-part1306.pdf). [2] [Canada, recall 2020](https://recalls-rappels.canada.ca/en/alert-recall/crown-darts-uk-lawn-dart-sets-recalled-due-prohibition-sale-importation-and). [3] [Letter that quotes the US toy standard, 2017](https://www.cpsc.gov/s3fs-public/TIA_projectile%20toys_let_3.31.17.pdf). [4] [Skin and rubber rounds](https://www.ojp.gov/ncjrs/virtual-library/abstracts/skin-penetration-assessment-less-lethal-kinetic-energy-munitions). [5] [Australian projectile toys, 2021](https://www.sgs.com/en-hk/news/2021/08/20210819-sgs-aus-amends-safety-standard-for-projectile-toys). Sums: `thrown_points.py`.
