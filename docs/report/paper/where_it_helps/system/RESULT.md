# The whole rescue as one chain: alarm, back out, anchor

29 December 2026. **Calculated from guesses. Nothing was tested, by us or by this sum.** Rovers of 5, 7 and 10 kg in loose dry sand that would be stuck for good if nobody did anything. 40,000 imagined rovers for each machine.

![100 stuck rovers going in, where each one gets out or is lost, for four machines and two sets of inputs](chain.png)

**Corrected 29 December: tipping was counted too hard.** The rover sinks with its wheels, and the rope with it; the sum had forgotten that. Old, now (set 1): light launcher that cocks itself 43, now 46; cocked by hand 42, now 44; arm 42, now 44. Set 2: 26, now 29; 25, now 27; 30, now 33. Backing out and the alarm do not change.

**How often an anchor sits: three numbers, three cases.** Thrown as today it sits in about 15 of 100. Here a new blade with a heavy nose is thrown, 60 of 100, or an arm sets it, also 60. The first study ([map](../RESULT.md)) and the calculator on the rescue page use 85, for an anchor that a person lays down with care. All three are calculated or guessed.

## The answer

1. **Warn early and drive straight back out. That is the cheapest rescue: 0 grams if the rover already has a camera and measures its wheel speed, about 30 hours of work, 29 of 100 (our guesses) or 12 of 100 (grain simulation).**
   *Added after a referee read it:* 15 (set 1) or 6 (set 2) of these only had to reverse and needed no alarm. Of 100 rovers that need **more** help, the alarm saves 16 or 6 and a thrown anchor after it 17 or 15 (`../note/fair.txt`). So the alarm is the cheapest part, not surely the strongest.
2. **An anchor with a winch gets 14 to 23 more of 100 out, and only if the wheels turn slowly in the pull.** With standing wheels it is 0 to 3.
3. **Light launcher or arm: no winner.** They change places when one guess changes. It depends on whether the arm set its anchor before exactly this hole.
4. **Today's launcher is a test bench, too heavy for a rover of 5 to 10 kg** (about 6.6 kg ready to shoot, our limit is a third of the rover). In the sum its dart frees 0 to 1 of 100. With alarm and backing out it is 30, and 29 of these come from the alarm and the wheels.
5. **Many rovers stay stuck with every machine:** light launcher 54 or 71 of 100, arm 38 or 49 (it keeps another 18 out of the hole).

## Two sets of inputs, side by side, never mixed

Set 1 = our guesses for the needed pull. Set 2 = a simulation of sand grains by another helper, first rough numbers. Neither is measured. Middle pull on level ground as a share of the weight:

| Rover, wheels in | Blocked, set 1 | set 2 | | Turning slowly, set 1 | set 2 | |
|---|---|---|---|---|---|---|
| 5 kg, 30 mm (0.4 of the radius) | 0.75 | 1.13 | x 1.5 | drives on by itself | 0.26 | |
| 5 kg, to the axles | 1.30 | 2.38 | x 1.8 | 0.43 | 0.90 | x 2.1 |
| 10 kg, 30 mm | 0.74 | 1.05 | x 1.4 | drives on by itself | 0.12 | |
| 10 kg, to the axles | 1.17 | 1.69 | x 1.4 | 0.43 | 0.77 | x 1.8 |
| 30 kg, to the axles | 0.99 | 1.42 | x 1.4 | 0.43 | 0.46 | x 1.1 |

(Set 2 with a little belly drag on top.) **So our guess was too kind by about 1.5 times with blocked wheels and about 2 times with turning wheels, if the grains are right.** At 30 kg the two agree for turning wheels. With shallow wheels they disagree in kind: we said the rover drives on, the grains say it is stuck.

**The sweet spot with both** (rules of the [first study](../RESULT.md): anchor laid well, rope low, one try, no alarm; level ground; of 100 stuck rovers free only because of the anchor):

| | Set 1 | Set 2 |
|---|---|---|
| 5 kg, 75 N (40 N the same in set 1, 27 in set 2) | 44 | 32 |
| 7 kg, 75 N | **54** | **38** |
| 10 kg, 75 N | 45 | 30 |
| 15 kg, 200 N (nobody here has that anchor) | 61 | 51 |

It stays at about 7 kg with 75 N and shrinks by a third in set 2. 5 and 10 kg are close behind. (Before the correction 5 kg had dropped out in set 2; it no longer does if the anchor holds 75 N.)

## The chain, of 100 stuck rovers

| Machine (set on the rover) | Out, set 1 | of these by the anchor | Stays out | Out, set 2 | by the anchor | Stays out |
|---|---|---|---|---|---|---|
| Today's launcher, a test bench, too heavy to carry (6.6 kg) | 1 | 1 | | 0 | 0 | |
| Today with alarm and backing out | 30 | 1 | | 13 | 1 | |
| No anchor, alarm and backing out only | 29 | | | 12 | | |
| Light launcher, blade as our scoop | 34 | 5 | | 17 | 5 | |
| **Light launcher, heavy nosed blade, cocked by hand, 1 throw** (1.1 kg) | 44 | 14 | | 27 | 14 | |
| **The same, cocks itself, test and up to 3 throws** | **46** | 17 | | **29** | 17 | |
| **Arm, sets every 4 m** (1.7 kg) | **44** | 20 | 18 | **33** | 23 | 18 |
| Arm, a camera chooses where to set | 35 | 8 | 7 | 20 | 9 | 7 |
| Simple lever, sets every 4 m (1.0 kg) | 45 | 20 | 18 | 33 | 23 | 18 |
| Person lays it | 56 | 31 | 17 | 45 | 35 | 18 |

The lever counts as able to lift its blade and lay it again, up to 3 times. With one try its anchor frees only about 12 instead of 20.

"Stays out": no anchor passed the test, so the rover did not drive in. Safe, but not across.

- **What stops the light launcher:** 35 (set 2: 43) break or jam, 15 (23) would tip over (19 and 27 before the correction).
- **The rope must leave low.** Light launcher that **cocks itself**, set 1: 3 cm over the deck 46, 9 cm 43, 55 cm over the ground 38, at a third of the wheelbase, below the deck, 48. **Cocked by hand**: 44, 42 and 37 for the first three. For the arm 45, 42, 35 and 46. The rule: [ROPE_RULE](../rope_rule/ROPE_RULE.md).
- **Pull test:** of 100 pulls that neither tip nor break, 51 fail without a test because the anchor gives way, 23 with a light test (5 N for each kg of rover), 6 with a hard one (1.5 times the need). But each failed test costs a throw, and a throw can jam: it adds only 1 to 3 rovers. **With an anchor set before the hole it is worth more: it keeps 17 to 18 rovers out.** The "33 to 2" of another helper is for anchors that creep. Ours do not, so this sum cannot confirm it.
- **Weights:** today's set is more than a third of every rover here; the arm is at the limit at 5 kg (1.67 kg allowed). Weight itself costs little in this sum, because it also helps against tipping. A real heavy rover digs in more often. That is not in it.

## What gives most

Rovers lost if the part is taken out of the light launcher that cocks itself. Hours are work hours of one student, guessed, plus or minus half, without printing.

| Part | Set 1 | Set 2 | Grams | Hours | Rovers per hour, set 1 / 2 | Rovers per 100 g |
|---|---|---|---|---|---|---|
| 1. Back straight out | 19 | 9 | 0 | 11 | 1.7 / 0.8 | no weight |
| 2. Wheels turn slowly in the pull | 13 | 17 | 0 | 12 | 1.1 / 1.4 | no weight |
| 3. Heavy nosed blade, not the dart | 14 | 15 | 250 | 14 | 1.0 / 1.1 | 6 |
| 4. Alarm "half of the way is lost" | 14 | 11 | 0 | 18 | 0.8 / 0.6 | no weight |
| 5. Rope 3 cm over the deck, not 55 cm up | 8 | 11 | 30 | 13 | 0.6 / 0.9 | 27 to 38 |
| 6. Rope at a third of the wheelbase (on top) | 2 | 3 | 40 | 13 | 0.2 / 0.2 | 6 to 7 |
| 7. Winch 80 N, not 40 | 2 | 2 | 100 | 8 | 0.2 / 0.2 | 2 |
| 8. Pull test and new throws | 2 | 2 | 0 | 22 | 0.1 / 0.1 | no weight |
| 9. Launcher 0.85 kg, not 6 | 3 | 4 | saves 5400 | 90 | 0.04 / 0.05 | |

Parts help each other, so the lines do not add up. **Whole kits against "alarm and backing out only":**

| Kit | More rovers out, set 1 / 2 | Grams | Hours | Per hour | Per 100 g |
|---|---|---|---|---|---|
| Light launcher cocked by hand | 15 / 14 | 1100 | 61 | 0.24 / 0.23 | 1.3 |
| Light launcher, cocks itself | 17 / 17 | 1100 | 138 | 0.12 / 0.12 | 1.5 |
| Lever, sets every 4 m | 16 / 21 | 1000 | 85 | 0.18 / 0.25 | 1.6 to 2.1 |
| Bought arm, sets every 4 m | 15 / 21 | 1700 | 102 | 0.15 / 0.20 | 0.9 to 1.2 |
| Bought arm, camera chooses | 6 / 8 | 1700 | 102 | 0.06 / 0.08 | 0.3 to 0.5 |

**In this order, then: back out, alarm, wheels turning, blade, low rope.** The alarm goes second because it helps without any anchor. With these five on today's launcher, one throw, the sum gives 39 (set 1) or 20 (set 2), against 44 and 27 with a light launcher cocked by hand (`five.txt`). But 29 and 12 of these come from the alarm and the way back. Today's launcher is a test bench: it weighs about 6.6 kg, far over the limit of a third, and the sum hardly punishes weight. Nobody has checked that the blade fits it. A launcher that cocks itself is hardly worth its hours over one cocked by hand.

**What no number here shows:** before anybody builds a launcher: read the box at the top of [LIGHT_LAUNCHER](../../../../next_version/light_launcher/LIGHT_LAUNCHER.md). The arm that sets every 4 m sets 14 to 25 times for one stuck rover, and the blade must come home each time. An anchor behind brings the rover back, not across.

## Three measurements that would move the answer most

| Measure | Light launcher, out of 100, set 1 | set 2 |
|---|---|---|
| **1. The pull on a dug in 5 kg rover with turning wheels**, forward and back in its own track. Luggage scale, sand box | 38 to 52 | **12 to 46** |
| **2. The alarm on the real rover:** 20 dig-ins, how often in time, and how deep it stands then | 40 to 52 | 24 to 34 |
| **3. Does the blade sit, and what does it hold?** 20 times laid and dragged, on a scale | 40 to 49 | 22 to 32 |

**Of the first one, the pull BACK is the part that matters most:** it alone brings the two sets from 17 apart to 4 ([FIRST_TESTS](../first_tests/FIRST_TESTS.md)). The first one also decides between the two sets, and it needs no launcher and no anchor. Three more things move the answer as much but are not for the sand box: how many slopes go uphill (36 to 53), how often motors are dead (37 to 52), and how often the arm's anchor was set in time (arm 35 to 46).

## How sure is this?

- **The sum: good.** A second program, written by another helper from the rules alone, agrees within 2 of 100 for the rovers the launcher, arm and lever pull out, within 2 to 4 for the person and for those that stay out. It shares our rules, so it checks the sum and not the guesses. **It had the tipping mistake too, for exactly that reason.**
- **The guesses: weak.** The first run gave 67 to 68 of 100 for launcher and arm. After the attack on the rules 42 to 43, after the tipping correction 44 to 46. The drop comes from slopes that also go down, a later and rarer alarm, and blades that sit less often. The first run is kept in `first_run_*`, the attack in [ATTACK.md](ATTACK.md), all changes at the end of [RULES.md](RULES.md) and [RULES2.md](RULES2.md).
- **Set 2 may still be too kind:** its wheels push hard, because they were simulated on a rope. With the push of set 1 the numbers fall to 20 (launcher), 25 (arm) and 4 (no anchor).
- **Not in it:** rocking, the battery, the time, a rope that catches the wheels, falling in again on the far side (about 15 of 100, a guess), false alarms (about 20 an hour on a big robot in snow, mud and a quarry).

## Files

[RULES.md](RULES.md), [RULES2.md](RULES2.md) rules and ranges, written before each run. `chain.py` the sum, `parts.py` parts and unknowns, `two_sets.py` both sets, `picture.py`, `hours.json` hours and grams, `second_program.py` the independent one. Tables: `numbers.txt`, `parts.txt`, `two_sets.txt` and the `.csv` files.
