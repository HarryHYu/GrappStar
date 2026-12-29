# Who has the problem? 25 robots that got stuck

24 December 2026. Nobody was contacted. All cases are from public pages that I opened. The numbers in the cases were **measured or told** by the people in the source. The counts are mine, made from [cases.csv](cases.csv) by `src/build.py`. Choices and guesses are marked.

## 1. The answer in short

- **Robots do get stuck, and it costs something.** 5 of the 25 machines were lost for good, none of them in soft ground. In 7 cases people had to go to the machine.
- **But most were not stuck in our kind of ground.** Only 3 of 25 were in loose soil. 9 were caught on hard things like rails, pipes and rubble. 5 were in mud.
- **None of the 25 fits our anchor as it is today.** By our own sums it can help in loose sand, up to about 4 kg with dead wheels and about 7 to 19 kg with wheels that turn slowly ([which ground](../which_ground/WHICH_GROUND.md)). The three machines in loose soil weigh 40 kg, 104 kg and 470 kg.
- **Nobody in these pages asks for an anchor that is thrown.** One owner of a yard robot wishes for "a recovery mechanism" and another jokes about a second robot with a winch (case 9). That is a wish for the job, not for our way to do it.
- **The closest case is number 2.** A 40 kg test rover on loose volcanic soil carried its own winch, tied to a second rover. When its wheels had dug in, the winch did not free it. The team blames slack rope at the start. So pull early and keep the rope tight.

**So the sentence "nobody has said that they need it" is still true.** These cases show that the problem exists. They do not show that somebody wants our answer. Only talks can show that.

**What would have helped them?** See [what_would_help](what_would_help/WHAT_WOULD_HELP.md).

**A true sentence for the judges:** *"We read 25 public reports of robots that got stuck. Five were never recovered, none of those in soft ground. Only three were in the loose soil our anchor is made for, and all three were heavier than it can help today. So we now ask people who drive rovers on loose ground before we build more."*

## 2. How the sample was chosen, and what it cannot show

- I searched the web in English for stuck robots in war, farming, mines, pipes, reactors, polar ice, space tests, contests and delivery. I searched for mud, sand and snow by name. **This is a collection, not a survey. The shares are not how often things happen in the world.**
- **War and reactor accidents are over-counted**, because newspapers write about them. Farms, police and pipe firms are under-counted, because they rarely publish it.
- One line can hide many events. Case 12 is 69 stops, case 9 is "at least once per day". Both count as one.
- **Told by: 14 cases by the team or owner (A), 11 by an operator, helper, witness or official quoted by others (B).** B is weaker. In case 5 the reporter could not see what held the robot. Case 13 may be more joke than report.
- The mass is missing in 12 of 25, mostly war, delivery and pipe robots. No page is a police report, and I found no case from an Australian farm.
- Several pages do not say how the robot was freed. I wrote that and did not guess.
- Left out on purpose: Spirit, Opportunity and the other cases of [which ground](../which_ground/WHICH_GROUND.md). Case 1 is the same polar robot as old case 20, but another account, from its camp diary. Case 3 is a robot of the same type as old cases 18 and 19, in another place. Two student rovers in sand were left out because they are old cases 7 and 8.
- Also left out: four robots abandoned in the Pike River mine (the page gives no cause), a delivery robot in Helsinki (third hand), and pages that refused automatic reading.

## 3. Counts

| Ground | Cases of 25 |
|---|---|
| hard things: rubble, rails, pipes, gratings | 9 |
| mud or soft wet soil | 5 |
| loose soil | 3 |
| snow or ice | 3 |
| under water in a field or mine | 2 |
| soft sea floor | 1 |
| forest plants and logs | 1 |
| not stated | 1 |

| Mass in kg | Cases of 25 |
|---|---|
| under 10 | 3 |
| 10 to 60 | 5 |
| over 60 to 100 | 3 |
| over 100 | 2 |
| not stated | 12 |

| How it got free | Cases of 25 |
|---|---|
| people at the machine | 7 |
| own drive | 3 |
| another robot | 2 |
| special equipment or digging | 2 |
| never, machine lost | 5 |
| source does not say | 6 |

| Who tells it | Cases of 25 |
|---|---|
| A: written by the team or owner | 14 |
| B: operator, helper, witness or official quoted by others | 11 |

Case 9 is counted with its mower (104 kg). Case 1 counts as "people at the machine": a group went out and steered it by laptop.

## 4. Three groups that lose the most and already pay

"Lose the most" is my reading of the cases, not a measured rank.

| Group | What they lose | What they already pay for | Would our anchor help? |
|---|---|---|---|
| **1. Rescue, mine and reactor teams** (cases 16 to 20) | The whole machine, 5 of 5 | A lost robot: [US$35,000](https://www.scientificamerican.com/article/robot-assisted-rescuers-s/) (mine, 2007). New robots: a [second one built from spare parts](https://www.fireengineering.com/firefighting/the-use-of-robots-as-a-search-tool/), and at Fukushima [two more after the first was stranded](https://www.neimagazine.com/advanced-reactorsfusion/exploring-inside/) | **No.** Hard floors, pipes, rubble, cables |
| **2. Crews of supply robots in war** (cases 4 to 7) | Robots, and people walk kilometres in danger to fetch them | Robots at about [US$15,800 to 18,400](https://english.nv.ua/nation/ukraine-s-unmanned-ground-vehicles-are-reshaping-the-war-50573852.html) (a maker) or [US$22,000](https://www.kyivpost.com/post/65742) (a unit), and a **second robot with a rope** | **No, by our sums.** Mud, and machines of hundreds of kilograms (a [small supply robot](https://militarnyi.com/en/news/transports-250-kg-of-cargo-armed-forces-of-ukraine-received-murakha-mini-ground-logistics-drones/) of this kind weighs 330 kg; for these four the pages give no mass). Also not a field for a school project |
| **3. Pipe inspectors** (case 21) | A crawler and a dug hole | Crawlers at [US$6,000 to 60,000](https://www.jiutaiendoscope.com/news/cctv-pipe-crawler-system-price-guide-2026-cost-range-key-factors/) (a seller's guide), a second firm to find it, and [insurance for camera systems](https://www.wexfordins.com/post/plumbing-contractor-tools-insurance) (no price given) | **No.** Smooth pipe, nothing to dig into |

**Two smaller groups that fit us better, but lose less:**
- **Owners of yard and slope machines.** The yard robot of case 9 costs [US$4,999](https://www.consumerreports.org/home-garden/yarbo-modular-robot-review-a1192484202/) without tools. Makers of remote controlled slope mowers already sell winches: one offers a [winch kit with up to 4,500 pounds of pull "built for recovery"](https://www.rcmowersusa.com/mowers/reaper/), another a [stabilizing winch for mowers of US$36,998 to 38,998](https://www.spidermowerusa.com/spider-2sgs). So people pay for a winch. They tie it to something by hand. I found no price for the winch alone.
- **Teams that test rovers on loose ground** (case 2). They built their own 4 kg winch. This is the group closest to our ground. It is small, and each team builds its own things.

**This is the uncomfortable result:** the groups that lose the most are not the groups we can help, and the group we can help is small.

## 5. Eight open questions for a 15 minute talk

Do not show the anchor and do not say what it does until the last question is answered. Ask about the past, not about wishes. Write down the exact words.

1. What machine do you drive, and on what kind of ground?
2. Tell me about the last time it could not go on. What happened, step by step?
3. What did you do then? Who went there, and how long did it take?
4. What did that day cost you, in time, money or lost work?
5. How often has something like this happened in the last 12 months?
6. What do you carry or do today for such a case? What did it cost?
7. What have you tried that did not work well, and why?
8. What else about this work gives you more trouble than that?

Good people to ask: rover teams and field robot groups at universities, owners of remote controlled slope mowers, a drain inspection firm. A teacher or parent should know about each talk. Do not record without asking.

**Watch out:** "That is a great idea" is not an answer. A date, a number of hours or a bill is.

## 6. What answer would make us stop

Fix this **before** the first talk. The numbers are my proposal, not from a source.

Talk to **10 people** who drive small machines on loose ground, from at least 3 different places.

- **Stop the project as a product** if fewer than 3 of the 10 can name a real event in the last 12 months where the machine was stuck in **loose** soil **and** nobody could simply walk over and lift or pull it out.
- **Also stop** if those who had such an event say that a winch, a rope or a second robot they already own solves it well enough.
- **Change it, do not stop,** if the events are real but the ground is mud, or the machine is over 20 kg. Then the need is real and our anchor is the wrong size or shape.
- **Go on** if 3 or more tell such an event with a date and a cost, and at least one lets us test on their ground.

If we stop, it is still a good science project: it answers how a light anchor holds in sand. Then we must say so, and not claim a customer.

## 7. The 25 cases

"Told by": A = the team or owner, B = quoted by others. "Not stated" means: not in the source.

| | Who | When | Mass, kg | Ground | What happened | What it cost | How it got free | Told by | Place in the source |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Polar research robot at a camp on the Greenland ice | July 2011 | 81 (from another paper, link 2) | deep snow | Stopped about 500 m from camp and dug itself in | a snowmobile trip with a group of students | a student steered it by laptop while the group followed; tyre pressure was lowered afterwards | A | [post 'Days 4-5', paragraph Day 5](http://yetibot.blogspot.com/), [link 2](https://norlab.ulaval.ca/pdf/Baril2022.pdf) |
| 2 | German space agency, small Moon test rover on the volcano Etna | June or July 2022 | about 40 | loose volcanic soil, steep crater wall | On the way up the rope was slack for some seconds; the wheels dug in | the first try at the crater | a person freed the wheels and pushed it onto firmer gravel. Its own 4 kg winch had not been enough (tested to 500 N; how hard it pulled is not said) | A | [PDF pages 10 to 11 (event), 3 (mass)](https://elib.dlr.de/204330/1/20240517_paper_winch_experiment_ELIB_copyright.pdf) |
| 3 | Canadian university, large four wheel research robot | paper of 2025 | 470 | mixed sand and dirt, turned loose by its own wheels | Turning on the spot dug the wheels in until the belly carried part of the weight | one stop in a test of 300 steps | the next straight drive command | A | [PDF page 16 (event), 1 (mass)](https://arxiv.org/pdf/2506.16593) |
| 4 | Ukrainian 33rd Mechanized Brigade, supply robot on tracks | March 2026 | not stated | mud | Bogged down; the crew moved it two metres at a time while cleaning it | soldiers must walk several kilometres under drone attack in such cases | soldiers cleaned the mud away | B | [operator quoted beside the photos of 4 March 2026](https://frontliner.ua/en/supply-shortages-and-drone-threats-how-the-33rd-mechanized-brigades-unmanned-ground-vehicle-crew-operates/) |
| 5 | Ukrainian 3rd Assault Brigade, supply robot on tracks | reported December 2025 | not stated | black mud road; what held it was not clear on the screen | Tracks spun and threw mud | a short delay | the operators drove it out | B | [reporter in the control room, paragraph 'gets stuck on something'](https://www.kyivpost.com/post/65742) |
| 6 | Ukrainian 71st Airmobile Brigade, ground robot | reported 25 November 2026 | not stated | muddy puddle | Stuck near the border | two passing cyclists and one soldier | pulled out by hand with a rope | B | [first paragraphs, statement and film of the brigade](https://euromaidanpress.com/2026/11/25/ukrainian-combat-robot-gets-stuck-in-mud-near-russian-border-two-locals-on-bikes-stop-grab-rope-and-haul-it-back-to-work/) |
| 7 | Ukrainian unit, supply robot with ammunition on tracks | reported August 2026 | not stated | a trench; soil not said | Stuck at night; sending people was judged too dangerous | a second robot and its crew | second robot pulled it out with a rope | B | [first five paragraphs, planning officer quoted](https://www.aljazeera.com/news/2026/8/10/like-the-movies-how-ukraines-ground-robots-are-changing-rules-of-war) |
| 8 | Archaeologists in Mexico, tunnel robot under a temple | reported April 2013 | 35 (77 pounds) | mud 20 to 30 cm deep | Tyres got stuck in the mud of the tunnel | not stated | not stated | B | [paragraph 'exploring the ruins was a tough job'](https://www.huffpost.com/entry/robot-teotihuacan-temple-archaeology_n_3155757) |
| 9 | Private owner of a yard robot on tracks (mower) | May to July 2025 | 104 with mower, 61 without (link 2) | loose loamy soil, hills | Belly touches, then the tracks dig in; 'at least once per day' | the owner runs out each time | lifted out by hand; after an update sometimes driven out | A | [posts 1, 8 and 20](https://forum.yarbo.com/t/clearance-issues-self-recovery-unstuck-mechanism/1895), [link 2](https://www.consumerreports.org/home-garden/yarbo-modular-robot-review-a1192484202/) |
| 10 | Chinese researchers, small model of an orchard robot | paper of July 2025 | 1.5 | orchard soil with about 35 % water | In some trials the wheels sank into the mud | speed fell to 0.38 m/s | not stated | A | [section 3.1.3, group G5](https://www.mdpi.com/2075-1702/13/7/572) |
| 11 | Japanese researchers, small weeding robot for rice fields | paper of 2026 | 3.45 | flooded rice field, rode up on a ridge under water | Could not go forward or back; driving on made it worse | not stated | not stated | A | [section 2.1 and Fig. 1](https://www.fujipress.jp/jrm/rb/robot003800020439/?full=1) |
| 12 | British university, four legged robot in a wood | paper of June 2026 | about 15 (maker, link 2) | vines, logs, some soft and wet soil | 69 stops in about 1.7 km | an operator beside it all the time | backed out by remote control, or lifted by the operator; some runs ended | A | [PDF page 1 (number), 4 to 5 (levels of help)](https://arxiv.org/pdf/2606.19675), [link 2](https://www.unitree.com/go2) |
| 13 | Delivery robot in Tallinn, seen by police | December 2021 | not stated | snow at a street crossing | Could not go forward or back | a police patrol stopped the traffic | worked itself free as the officer got out | B | [police post quoted in paragraph 2](https://estonianworld.com/?p=57148) |
| 14 | Delivery robot in Cambridge, England | reported 19 December 2022 | not stated | icy kerb | Wheels were spinning | one passer-by | helped on by the passer-by | B | [radio text, helper's post quoted](https://www.wlrn.org/2022-12-19/icy-weather-in-cambridge-england-interferes-with-delivery-robots-path) |
| 15 | German polar institute, sea floor crawler at 2,435 m | January to August 2017 | not stated | soft sea floor | A track broke; it dug itself deeper for weeks | the second half of the mission in one spot; a ship to fetch it | dropped its ballast, floated up, lifted by crane | A | [press text of the institute, paragraphs 1, 2 and 'Because of the broken tread'](https://www.eurekalert.org/news-releases/853726) |
| 16 | Mine rescue team, crawler at Crandall Canyon, USA | August 2007 | not stated | borehole that had shifted | Could not come back up the hole | the robot, US$35,000 | never; a 400 pound chisel did not free it | B | [paragraph 'permanently trapped 52 feet below the surface'](https://www.scientificamerican.com/article/robot-assisted-rescuers-s/) |
| 17 | Rescue robot team, World Trade Center | 17 September 2001 | not stated | steel bars in rubble | Caught in a hollow; a fire kept people away | the robot; a new one was built from spare parts | never; the rope broke | A | [paragraph 'On September 17'](https://www.fireengineering.com/firefighting/the-use-of-robots-as-a-search-tool/) |
| 18 | Japanese universities, reactor robot, Fukushima unit 2 | 20 October 2011 | about 50 as changed for the job | pipes in a building | Its cable caught on pipes and jammed in the reel | the robot; 138 minutes of mission were done | not fetched when the paper was written | A | [PDF page 29, section 7.5 and following page](https://k-nagatani.org/pdf/2013-JFR-Quince-online.pdf) |
| 19 | Power company, shape changing robot, Fukushima unit 1 | April 2015 | not stated | gap at a floor grating (thought by the company) | Stopped after about 5 hours | the robot | never, left inside | B | [paragraphs 1 and 4](https://spectrum.ieee.org/robot-stranded-inside-fukushima-nuclear-reactor) |
| 20 | Power company, small robot, Fukushima unit 2 | 16 February 2017 | about 5 | rail with deposits inside the reactor vessel | One track jammed 3 m before the goal | the robot; the goal was not reached | never, cable cut off and left | B | [paragraph 'one of its crawler belts became stuck'](https://world-nuclear-news.org/Articles/Robot-surveys-Fukushima-Daiichi-containment-vessel) |
| 21 | County worker's sewer crawler, Colorado | published February 2024 | not stated | storm water pipe | Tipped over at the step between two pipes | a second firm with a second crawler | buried manhole found and dug open | B | [paragraphs 'flipped over' and 'dig down'](https://www.gp-radar.com/article/how-gprs-locates-stranded-sewer-crawler-for-colorado-neighborhood) |
| 22 | Czech university team in a robot contest, wheeled robot | February 2020 | 75 (another paper, link 2) | beam on the floor of a power station | Belly on the beam, wheels free | the helper robot lost its map and got lost | a tracked robot bumped it off | A | [PDF page 36](https://arxiv.org/pdf/2110.05911), [link 2](https://arxiv.org/pdf/2506.16593) |
| 23 | Same Czech team, tracked robot in a mine | August 2019 | not stated | small water hole it could not sense | Stuck in the water | not stated | not stated | A | [PDF page 34; date in link 2](https://arxiv.org/pdf/2110.05911), [link 2](https://arxiv.org/pdf/2302.13230) |
| 24 | Winning team of a robot contest, four legged robot | September 2021 | 55 | railway track | A foot got caught, the motors drew too much current | the robot shut down | not stated | A | [PDF page 37](https://arxiv.org/pdf/2207.04914) |
| 25 | Australian research agency, tracked robot in the same contest | 23 September 2021 | 90 (light version) | rail of a mine track | Lost its track on an unsafe turn | out for the rest of a 60 minute run, after 28 minutes | not stated | A | [PDF page 43](https://arxiv.org/pdf/2302.13230) |

