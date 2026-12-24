# After the findings: is there a business here?

**No. The best business answer is "none". Put the findings online as open science, give the teaching kit away free, and sell nothing now.**

24 December 2026. One page to print: [AFTER_THE_FINDINGS.pdf](AFTER_THE_FINDINGS.pdf).

**Read this first.** Nothing was tested in soil and nothing was fired. The forces and shares below are calculated or guessed. The prices are from public pages, each with its date in section 7. (g) = my guess. Nobody was contacted. An AI tool wrote this page. An older, longer business case was written when the machine still looked useful. Where the two differ, this page counts.

## 1. What is dead as a product, and why

| Dead | The numbers |
|---|---|
| **The launcher with the dart, as a rescue machine** | It puts 6.6 kg on a 3 kg rover, which then needs 35 N in dry sand. The dart holds 6 N there. In settled soil it holds 38 N, but gets deep enough in only 1 to 8 of 100 cases. For no pulling job we looked at is it the best answer ([WHERE_THE_DART](../next_version/which_way/WHERE_THE_DART.md)) |
| **Any rescue machine for robots of 10 kg and more** | Our sum says "no machine" in 88 of 100 imagined places at 10 kg and 94 at 20 kg ([which way](../next_version/which_way/README.md)). Those are the robots that cost real money |
| **The light scoop and the small screw, as things to sell** | For a 3 kg rover: no machine 58, scoop 32, screw 10 of 100. In 25 real cases the scoop is "likely" or "maybe" a help in none (4 cannot be judged), the screw "maybe" in 5 ([what would help](../next_version/who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md)) |
| **"Robots get stuck in loose soil, so there is a market"** | 3 of 25 public cases were in loose soil, and those robots weigh 40, 104 and 470 kg. 9 hung on hard things, 5 sat in mud ([cases](../next_version/who_gets_stuck/CASES.md)) |

**Be fair to the machine.** The 58 does not say that a machine cannot work. In 38 of those 58 places one would have been just strong enough, nearly always the scoop. Our test rule is strict on purpose. And the 25 cases are a collection, not a survey. So the scoop is dead as a **product**, not as a **question**. "Just strong enough, perhaps" is a good reason for a sand day and a bad reason to take money.

## 2. What is left, and who pays today for something like it

| What | What people buy or use today | Price | My verdict |
|---|---|---|---|
| **A. Warning: "you are beginning to dig in"** | [Tractor radar](https://marketplace.koenigequipment.com/products/aa41337-true-ground-speed-radar-ii-sensor) that shows wheel slip. [A mower with four driven wheels](https://au.mammotion.com/products/luba-mini-awd-robot-lawn-mower), sold with the words "Never Stuck". [A free program](https://github.com/UMich-CURLY/slip_detection_DOB) that finds slip, shown on a research robot | US$1,127. A$2,499. Free | **Not a product.** It comes inside the machine or for nothing. See below |
| **B. Boards under the wheels** | [Boards for cars](https://www.bcf.com.au/p/maxtrax-mkii-recovery-boards/592031.html). We found none for small robots | A$250 | **No.** A person has to lay them, and that person can lift a 3 kg rover |
| **C. Winch, with a person at the firm end** | [Small 12 V winch](https://www.arb.com.au/product/w92000-warn-2000dc-2000lb-electric-winch-with-steel-cable). [Pull line on a reel](https://www.eod-gear.com/250-foot-remote-pull-line-with-reel/) | A$309. US$330 | **No.** It exists, and the A$309 one is stronger and cheaper than our parts (A$956) |
| **D. Farm robots** | [A small weeding robot](https://futurefarming.com/naio-oz-mechanical-weeding-robot-and-farmhand) | €30,000 without tools | **No.** The trouble we read about is wet soil and mud. The maker must solve it, and answers for it |
| **E. Inspection robots** | [An 80 kg robot for outdoor research](https://www.generationrobots.com/en/286-husky-a200-ugv-mobile-base). [Crawlers for pipes](https://www.jiutaiendoscope.com/news/cctv-pipe-crawler-system-price-guide-2026-cost-range-key-factors/) | from €22,500 before tax. US$6,000 to 60,000 | **No.** Pipes, rails and rubble. Nothing to dig into |
| **F. Army ground robots** | [A supply robot](https://www.kyivpost.com/post/65742). One country ordered [over 22,000](https://mod.gov.ua/en/news/over-22-000-ug-vs-contracted-since-the-start-of-2026-nearly-double-the-total-for-all-of-last-year) by July 2026 | about US$22,000 | **No, and do not ask.** There is money here, and robots do get stuck. But it is mud, hundreds of kilos and war. Not a school project |
| **G. Robots in mines** | A tracked robot sold for mapping mines | €52,936 to 60,241, seen only in a search extract | **No.** Hard floor, water, rails. We cannot test there |
| **H. Teaching** | [Robot kit with open drawings](https://www.sparkfun.com/experiential-robotics-platform-xrp-kit.html). [Pocket tool for soil strength](https://www.instrumentchoice.com.au/pocket-soil-penetrometer-0-6kg-cm2-ic-pp-100). [Robot day for children](https://events.humanitix.com/robotics-and-coding-holiday-course). [Free soil lesson](https://www.teachengineering.org/activities/view/uof-2461-soil-mechanics-science-activity) | US$120. A$549 with tax. A$50 for half a day. Free | **The best of a weak list, and free.** It needs no rescue, no springs and no battery |
| **I. The findings themselves** | [A journal for research software](https://joss.theoj.org/about) takes no fee. It wants an open licence | free | **Yes.** Few people measure small wheels and small anchors in sand and publish it openly (g) |

**Why the warning (A) is not the way out, although it helps most.** Noticing slip early would likely have helped in 6 of the 25 cases, maybe in 5 more. That is the best score of nine ideas. But look at who the six are: five are research teams, and such teams mostly write their own programs (g). The sixth is the owner of a yard robot. It still gets stuck every day, but [that owner says](https://forum.yarbo.com/t/clearance-issues-self-recovery-unstuck-mechanism/1895) it now stops when it slips, after an update from the maker. So the trouble is real, and of the six we see nobody who would pay us. Our own program is also not ready ([numbers](../../jetson_smart/WEBCAM_ALONE.md), simulated):

- When the rover digs in slowly (4 to 8 s), it warned 2 s ahead in 58 of 66 runs. When it digs in fast (1 to 2 s), in **0 of 71**.
- On rough ground it gives about 5 false alarms in 10 minutes.
- It does not see soft ground ahead. It notices it when the wheels are in it.
- It has never met a rover that was really stuck.

## 3. The cheapest test that shows nobody wants it

**Not seven rounds of talks. Two lists of ten people, and one evening at a desk.** Ask what happened, never "would you buy it". Do not show or explain our thing before the last question. An adult knows about every talk. Many people are away until the middle of January and schools are closed until about the end of it: count the two weeks from the day when people answer.

**List 1: ten people who drive robots on soft ground,** from three places or more (labs, yards, farms). It tests A, B, C and D together.

1. When did your robot last spin its wheels on soft ground? What happened, step by step?
2. How did you notice? Would two seconds earlier have changed anything?
3. What on your robot tells you today that a wheel slips? Have you ever switched it off? Why?
4. What did you pull it out with? What do you own for that, and what did it cost?
5. What did that day cost you, in hours or money?

**List 2: ten science teachers.** It tests H.

1. When did your class last pull or push something and measure it? What did you use?
2. How long did you prepare? Who paid, and how much?
3. Which free lesson from the internet did you really use this year? Why that one?
4. Here is one printed kit, free. On which day will you use it?

| What | Drop it if |
|---|---|
| **A. Warning** | fewer than 3 of 10 had a real case in the last 12 months where two seconds would have helped, **or** 5 of 10 already have a warning, **or** nobody can name a cost |
| **B, C. Boards, winch** | 7 of 10 used their hands, a rope or a winch they own, and were content |
| **D. Farm robots** | desk: read ten public owner reports. Fewer than 3 in loose dry soil |
| **E. Inspection** | that test is already done: 9 of 25 cases hung on hard things. **Dropped** |
| **F, G. Army, mines** | no test, no talks. We drop them because of what they are, not because nobody pays |
| **H. Teaching kit** | fewer than 3 of 10 name a **date**. "Nice idea" counts as no |
| **I. Open findings** | give the test sheet to three people who have never seen it. If none can do the test without your help, it is not ready to publish |

These numbers are my proposal. Change them if you like, but **write them down and sign them before the first talk.** The rule from [the 25 cases](../next_version/who_gets_stuck/CASES.md), section 6, stays: fewer than 3 of 10 with a real case in loose soil where nobody could walk over, and the machine is finished as a product.

## 4. How big is it for a school team?

Hours are guesses (g), beside school, for the whole team.

| Way | Hours | Dollars | What the law wants |
|---|---|---|---|
| **1. Publish the findings** | 25 to 40, of them about 8 for three tests that are planned anyway (first hour, turn test, sand day) | about A$10 of plastic, no fee | a licence, and a yes for each name and face |
| **2. Teaching kit, free, and one afternoon in a club** | 20 to 30 | A$8.40 of plastic for five kits, 12.6 h of printing. Scales are extra | the adult who runs it needs a check to work with children. Use a club that has a room and insurance |
| 3. Sell the kit | 60 to 100 before the first sale | insurance about A$1,380 a year. If A$20 is left from each kit, **69 kits a year only pay the insurance** | all of the list below |
| 4. Sell the warning | 200 and more, then answering strangers for years | a robot with wheels, and sand | the same. It must do what you say it does |
| 5. Sell the launcher | 76 h of printing and about 15 h of work for the hand version alone | parts A$956 for each whole set | the same, and the police question. **Do not** |

**The law, in plain words. This is not legal advice. "Ask" means that we do not know.**

- **Selling and warranty.** The [consumer law](https://business.gov.au/legal/fair-trading/australian-consumer-law-and-your-business) holds for every business that sells here, also a tiny one. Things must be safe, work, and do what you said. A "no refunds" sign does not take this away. A serious injury must be reported within 2 days. So one sold kit is a promise that somebody has to keep after you finish school.
- **Under 18.** In New South Wales a contract [can bind a young person if it is to their benefit](https://www.nsw.gov.au/legal-and-justice/consumer-rights-and-protection/guarantees-contracts-and-warranties/contracts), and firms often want an adult to stand in. Plan it as if the adult is the seller. Ask about tax and the business number.
- **Lithium batteries.** [The post](https://auspost.com.au/business/shipping/check-sending-guidelines/dangerous-prohibited-items) takes them inside Australia by air only when they are built into the device: two batteries or four cells at most, 100 watt hours for each battery. Never alone and never beside the device. So anything we send goes without a battery. That page says nothing about the road: ask.
- **Launcher and weapon law: only ask.** The [letter to the police registry](../safety/LETTER_FIREARMS_REGISTRY.md) asks if it may be made, kept, carried and shown. **It does not ask yet if it may be sold, lent or given away, or if its drawings and print files may be published.** Add that question. Until the answer is here, leave the launcher out of any licence and any sale.
- **No licence, no open science.** The project has no licence yet. That means [nobody may use, change or share it](https://choosealicense.com/no-permission/), even if they can see it. The student chooses one, with an adult. Without that, "we published it" is not true.

**What an adult must sign (our advice):**

| For | The adult signs |
|---|---|
| Publishing | the choice of the licence, and a yes for every name, face and voice of a young person |
| A test in soil or sand | the [risk form](../safety/RISK_ASSESSMENT.md) or the school's own |
| An afternoon with children | the risk form, the club's insurance, the check to work with children, photos yes or no |
| Any sale | everything: contract, insurance, refunds, tax. The adult is the seller |
| Anything with springs | first the police answer in writing, then the risk form. Without the answer: nothing |

## 5. For a competition: questions, not a concept

**Most of this came from an AI helper:** the warning program, the class pack, the scoop, the screw, and this page. If a contest asks for the team's own concept, none of it is yours as it stands. It is not enough to change the words. Read the rule, and ask the organiser in writing. Only they decide.

| Could it honestly be yours? | |
|---|---|
| The rover that throws an anchor | it is your project. Then say it all: calculated, never fired, no customer, and by our sums not the best for any pulling job we found |
| Warning, teaching kit, scoop, screw | not as they stand. Only if **you** choose the question, do the tests and can say what you threw away and why |
| Army, mines | no |

Questions for the team. Answer them without this folder open:

1. Which of the 25 stories stays in your head? Why that one?
2. Whom do you know who has this trouble? When was the last time?
3. What have you seen with your own eyes that no paper here says?
4. What would you make if this folder did not exist?
5. Which part can you explain for five minutes without notes?
6. Which number did you measure yourself?
7. Which result would make you stop? Is it written down, with a date?
8. If somebody copies your work tomorrow for nothing, are you glad or angry?
9. Do you want to earn money with this, or do you want to be right about the ground?
10. Does this contest want a customer or a finding? Which of the two do you have?
11. What would you say to a judge if all ten people say "no, I do not need that"?

## 6. What would change my mind

- **3 of 10 people** tell a real case with a date and a cost, and one of them lets you test on their ground.
- **The screw holds 2.5 kg** at the depth it reaches in 8 of 10 pulls, or the scoop beats a stuck cart on a sand day. Then a machine is a real question again. It is still not a business.
- **Somebody writes to you** and asks to use the warning or the kit, without being asked. One such letter is worth more than ten times "great idea".

**Weak points of this page.** One round of searching, in English. Not finding a product does not prove that there is none. All hours and all limits in section 3 are my guesses. The verdicts lean on 25 cases that somebody chose to publish.

## 7. Sources

**Opened for this page on 24 December 2026:** tractor radar (US$1,126.67, to order, page says it gives "real-time percent wheel slip data"), mower (A$2,499), free slip program (MIT licence, motion sensor and wheel sensors, shown on a wheeled robot on soft ground), small winch, weeding robot (price with the exchange rate of 2 February 2026), research robot, supply robot (article of 7 December 2025, "around $22,000"), army orders (20 July 2026), robot kit (US$119.95), pocket tool (A$499 + GST), free soil lesson, forum of the yard robot (July 2025), journal for research software, no licence, consumer law, contracts under 18, post.

**Opened on 24 December by the team of the 25 cases,** not again by me: boards for cars (the shop refused my program), pull line on a reel, crawlers for pipes (a seller's own guide).

**Opened on 23 December 2026:** robot day for children (a day in July 2026), [insurance for makers, about A$110 a month](https://www.bizcover.com.au/insurance-for-manufacturers/) (2023 to 2024; I count A$115), [who needs a check to work with children](https://ocg.nsw.gov.au/working-children-check/who-needs-check).

**Seen only in a search extract, check before you quote it:** the [tracked robot for mines](https://movesea.nl/products/unmanned-ground-vehicle-onyx-deep-trekker). The page did not open.

**From our own papers:** A$956 for all parts and 76 h of printing ([for a parent](../safety/FOR_A_PARENT.md)); A$8.40, that is A$5.20 + 3.20, and 7 h 50 min + 4 h 45 min for five kits ([class pack](../classpack/README.md)).
