# The whole machine on one page

23 December 2026. Dry loose sand, rover sunk to its axles. **Everything is calculated; nothing was built or tested.** My own estimate was fixed (commit 5ad44a3) before I read the light set and light launcher papers.

![system](system_sum/system.png)

**What this page says**

1. **Turn the wheels slowly, or it does not work.** With dead wheels every machine we have or have drawn fails, for every rover size here.
2. **Today's machine cannot free a small rover from sand.** The rope leaves 55 cm up, so a 2 or 3 kg rover tips onto its nose before it comes free. 5 kg is a gamble, and for 10 kg the winch's 40 N are not enough. A better anchor does not change that.
3. **A light machine can, on paper:** 0.7 to 0.85 kg in all, line 12 cm above the sand. Rovers up to 10 kg on the level, up to 3 kg (scoop) or 5 kg (plough) on 15 degrees.
4. **All green boxes rest on one weak number:** turning wheels need a pull of 0.3 times the weight. That is my judgement (0 to 0.8). **The sand test with turning and blocked wheels comes before any new launcher.**

"Yes" means: the anchor holds 1.5 times the need, with a chance of at least 80 % by my ranges, the winch can give the need itself, and the rear wheels stay down at 1.5 times the need. "No" means it already fails without any safety, or by my ranges the chance is under 20 %.

---

## The sums

**Need** = 9.81 x everything that moves x (drag + slope), from `which_ground/PULL_SECOND_OPINION.md`. **Hold:** scoop 55 N (30 to 90, simulated), plough 75 N (58 to 90, measured by its makers). Uphill the anchor is pulled **down** the slope and holds less: at 15 degrees I take 0.65 of it (0.5 to 0.9, GUESSED). Nobody had this in a sum yet.

**How heavy may launcher, winch, battery and anchor be together?** In kg, 1.5 safety, best guesses. In brackets: the bad end of the drag, without extra safety. A minus means: not even with a machine of no weight.

| Rover without launcher | 2 kg | 3 kg | 5 kg | 10 kg |
|---|---|---|---|---|
| Turning, level, scoop | 10.5 (5.0) | 9.5 (4.0) | 7.5 (2.0) | 2.5 (minus) |
| Turning, level, plough | 15 (7.6) | 14 (6.6) | 12 (4.6) | 7 (minus) |
| Turning, 15 degrees, scoop | 2.3 (1.4) | 1.3 (0.4) | minus | minus |
| Turning, 15 degrees, plough | 3.9 (2.7) | 2.9 (1.7) | 0.9 (minus) | minus |
| Dead, level, scoop | 0.4 | minus | minus | minus |
| Dead, level, plough | 1.6 (0.8) | 0.6 (minus) | minus | minus |
| Dead, 15 degrees, both | minus | minus | minus | minus |

**Pull the winch must give** (need x 1.5) with a light set of about 0.65 kg, and **how high the line may leave** above the sand:

| Rover | Turning, level | Turning, 15 degrees | Dead, level |
|---|---|---|---|
| 2 kg | 12 N, 22 cm | 22 N, 12 cm | 59 N, **4 cm** |
| 3 kg | 16 N, 27 cm | 30 N, 14 cm | 75 N, **6 cm** |
| 5 kg | 25 N, 33 cm | 46 N, 17 cm | 106 N, 8 cm |
| 10 kg | 47 N, 44 cm | 87 N, 23 cm | 186 N, 11 cm |

- Height = weight x half the wheelbase / winch pull. Wheelbases of 20, 24, 30 and 40 cm are GUESSED.
- A sunk rover sits half a wheel lower. That helps: a line 12 cm up on firm ground is 6 to 7 cm above the sand then.
- With a **level** line only the height counts, not how far in front of the axles it leaves. The balance point should be midway between the axles or a little behind.
- One dead case could be saved: a 2 kg rover with the plough, a 60 N winch and the line at axle height. Not with what is drawn now.

**Throw** = way the rover must move + drag of the anchor (1.2 m) + 0.5 m rest at the end.

| | Throw | Speed | Energy, scoop / plough |
|---|---|---|---|
| Only out of its own hole (0.6 m) | 2.3 m | 4.9 m/s | 1.1 / 3.0 J |
| Across a soft patch of 2.5 m (as on Mars, `WHICH_GROUND.md`) | 4.2 m | 6.7 m/s | 2.0 / 5.6 J |

Speed is without the line; add about 30 % energy. With turning wheels the scoop needs less drag, because 17 N is enough: it holds 20 N after 15 to 45 cm. A light launcher throws a 100 g anchor 3.7 m, so about 2.0 m are left for the rover.

## The list for the next version

For rovers up to 5 kg on level sand and up to 3 kg at 15 degrees.

| | Must | From | Today | Half way B | Light launcher + scoop | Light set A |
|---|---|---|---|---|---|---|
| 1 | Wheels turn slowly while the winch pulls, rim about 3 times as fast | pull sum | the program has a step "rover drives" while towing; speed not set | the same | the same | the same |
| 2 | Launcher, winch, battery, anchor **0.8 kg at most** | table above, 3 kg at 15 degrees allows 1.3 | **no**, 6.5 | no, 3.4 | **yes**, 0.68 | yes, 0.59 + battery |
| 3 | Anchor holds **50 N** on level dry sand | 30 N / 0.65 | no, drills 6 N | needs the scoop | open, 55 (30 to 90) | open |
| 4 | It holds 25 N after 45 cm, 50 N after 120 cm | throw sum | does not drag | open | open | open |
| 5 | Winch **30 N for long** | 3 kg at 15 degrees | yes, 40 | yes | yes, 43 | yes, 77 for short |
| 6 | Winch stops at two thirds of the tipping pull | tipping sum | the program can do it, **if** the tipping test by hand was done and typed in | the same | the same | the same |
| 7 | Line leaves **12 cm at most** above the sand | 2 kg at 15 degrees | **no**, 55 | nearly, 15 | yes, 12 | not found |
| 8 | Throws **3.7 m or more** | 1.2 + 0.5 + 2.0 | yes, 4.8 | yes | just, 3.7 | 3 to 5 |
| 9 | Anchor 100 g at most, no more than about 3 J in flight | throw sum | no, 252 g, 6.8 J | with the scoop | yes | nearly, 112 or 148 g |
| 10 | Stops the wheels early, before they dig to the axles | see below | not checked | | | |

Every value in the last three columns is from drawings and sums. None of these machines exists.

**My guess and theirs:** I guessed 0.6 to 0.7 kg for a light set before reading. They say 0.51 kg with reserve plus anchor and battery, together 0.68. The rival's measured set weighs 0.79. So 0.8 kg is a fair limit.

## The judge's question: is something else better?

Extra weight and chances are **my guesses**, for a 5 kg rover in dry sand. They are there to compare, not to quote.

| Instead of an anchor | Extra weight | Chance to get free or not get stuck | When it is better |
|---|---|---|---|
| **Notice it early and stop.** A Mars rover was told to drive 10 m and moved 5 cm | 0 | 70 % of cases avoided | **always first** |
| Do not drive there | 0 | near 100 %, if you can see the soft place | whenever there is another way |
| Set the anchor before crossing | 0.6 kg, no thrower | better than throwing | a known bad place |
| Bigger wheels, 20 instead of 12 cm | 0.3 to 0.6 kg | 60 % | when the rover is still being designed. Pressure 2.0 instead of 3.4 kPa |
| Tracks | 0.5 to 1 kg | 70 % | mostly soft ground. Same pressure as the big wheels |
| Move some wheels while the others stand | 0 to 0.5 kg | 60 %. A 400 kg test vehicle freed itself that way | if the wheels can be moved forward and back |
| Boards to drive on | 0.2 kg **and an arm** | 50 % | only if something can put them under the wheels |
| Second rover | 5 kg | 20 % with turning wheels, 0 % with dead ones: it pulls only 5 to 17 N | if it is there anyway |
| **Our light anchor**, if it works as drawn | 0.7 kg | 50 to 60 % | already stuck, nobody near, no arm, wheels still turn |

**An honest answer for the judge:** *"Not getting stuck is better, and bigger wheels or tracks are the better answer if you may still change the rover. A thrown anchor is a last resort for a rover that is already stuck and that nobody can reach. It pays only if it is light, pulls low, and the wheels help. Our present machine is meant to show that the parts work together; by our own sums it is too heavy and pulls too high to free a small rover from sand."*

## What to do next

1. **Sand test:** pull with blocked and with turning wheels (`which_ground/PULL_SECOND_OPINION.md`). If turning wheels still need more than 0.8 times the weight, stop the thrown anchor for sand.
2. **Scoop test:** does it hold 50 N within 1.2 m?
3. Only if both are good: the light launcher. Never put more work into making today's launcher lighter by a few hundred grams; it needs a line at 12 cm and a sixth of the weight.

## How sure

Tipping rules out today's machine: 85 % (plain levers, wheelbase guessed). Dead wheels are hopeless for a light thrown anchor: 80 %. The green boxes on the level: 60 %. On 15 degrees: 45 %, because of the guessed loss on the slope.

**Files** in `system_sum/`: `system.py` (before reading), `compare.py` (after, with tipping and winch), `picture.py`, results in the `.txt` files.
