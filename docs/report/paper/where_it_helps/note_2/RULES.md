# Rules for the second version of the paper, written before the first run

29 December 2026. Everything here is calculated from guesses. Four critical readers asked for these points. The rules of `system/RULES.md` and `why_back/WHY_BACK.md` stay, except for what follows.

**The crowd and the count** as in the first version: rovers of 5, 7 and 10 kg that need more than reversing; one thrown anchor; kit 1 kg; winch 80 N; two thirds of the tipping pull may be used.

## 1. Height of the line against strength of the anchor

Anchor holds 27.5, 55, 110 or 220 N (middle value), sits in 60 of 100 throws. Line at 55, 45, 35, 28, 22, 18, 14, 11 and 8 cm. For every height we compare **twice the strength** with **lowering the line to 8 cm**.
We will write "strength gives nothing" only for heights where twice the strength saves less than 0.5 more of 100 in all three sets.

## 2. Climbing costs more than rolling (set 3 only)

The published formula is for a wheel that rolls steadily at one depth. A critical reader says that climbing out of a hole costs 1.3 times as much at 0.4 wheel radii and 1.8 times at the axle. We have not checked where these two numbers come from. We multiply the drag by a factor on a straight line through these two points, 1.13 at 0.2 and never above 1.8, forward and back, each at its own depth. The rovers are sorted out again with the new drag. As a harder case we also run 1.8 at every depth.

## 3. The line slopes down to the anchor

- The anchor lies at the distance *q* in front of the front axle: 3 m x (0.7 to 1.1) minus what it drags (middle 0.6 m) minus 0.5 m, as in the old rules. Its shank is 5 cm under the sand (guess).
- The line leaves the rover above the front axle (main case), or half a wheelbase behind it, or 10 cm in front of it.
- Height over the sand: *g* = height of the exit minus the sinking of the wheels, not under 0. Angle: tan *t* = (*g* + 5 cm) / (*q* + distance of the exit behind the front axle).
- **Tipping:** the line pulls with the lever *l* = (*g* + 0.6 x sinking) cos *t* - (distance of the exit behind the front axle) sin *t*. If *l* is 1 cm or less, we take 1 cm.
- **Needed pull:** the line also presses the rover into the sand. With *N* the needed pull for a level line and *x* the drag minus push as a share of the load, the line must pull *N* / (cos *t* - *x* sin *t*). If the bracket is 0.05 or less, the rover does not come free. The wheels do not sink deeper through this load (too kind).
- **Anchor:** a line that pulls upwards holds less. We do not know how much. Main case: no loss. Harder case: the hold falls on a straight line to one half at 20 degrees and to zero at 40 (guess).

## 4. What would change the claim

If with rules 2 or 3 in any set the best height is not the lowest or second lowest, or the line at 55 cm saves more than at 18 cm, the paper must say that the main result does not stand.

---

**Added after the first run, 05:40 UTC.** The main chat told us where 1.3 and 1.8 come from: a critical reader's own simple sum, no source. We did it again (`climb.py`, `climb.txt`): 1.2 to 1.3 at 0.4 radii and 1.6 to 1.9 at the axle, depending on how the pressure in the sand grows with depth. So the numbers of rule 2 stay as they are. A third of the wheelbase becomes 2/3 x 0.5 / (1.8 - 0.325) = 0.23 of it. The pull falls again as the wheel rises; that is not in the rules (too strict).

**Added after the second program, 05:45 UTC.** Its author agreed on the numbers (110 new values, see `build.py`) but attacked the tipping rule: the sand pushes on a turning wheel through its axle. So a rover with turning wheels tips over the front **axle**, with the lever *height minus wheel radius*. Our rule (a point 0.6 of the sinking under the surface) fits blocked wheels and is too hard on high lines. We run this as another case (part 3b), not instead of the old one. We claim "strength gives almost nothing" only for heights where it is under 0.5 with **both** pivots.
**Nose** (added 05:50 UTC, from `testkit/drive_back/NOSE.md`, simulation of the 2 kg toy car with axles 22 cm apart): up to 10 cm of nose in front of the front axle the high line takes the car over, from 15 cm on it leans on the nose and is dragged out. 10 of 22 is about half of the wheelbase, 15 of 22 two thirds. Our rovers have no nose that carries.

Also from there (the second program's author): the angle is taken only at the start and grows as the rover comes nearer (kind to high lines); a line at 8 cm touches the sand, and no cost is counted (kind to low lines); if the wall of the hole were as hard as a kerb, climbing would cost far more than 1.8 times, so our numbers for climbing are no upper limit.

**Alarm** (added 06:05 UTC). The helper who runs the alarm study counted again: of the 18 recorded cases our rule spoke before the robot stood in 13, but at least 1 s before in only 6. The 60 of 100 in our rules came from the 13. New case, part 5: in time in 33 of 100 (6 of 18). No second program for it.

**Outlines of real rovers** (added 06:10 UTC, from `testkit/drive_back/ROVERS.md`, commit f1d03080 on film/render15, simulated). That file gives a rule without reserve for wheels that roll on level sand: safe if the line is no higher than 1.8 times the distance from the balance point to the front axle, or to the tip of a low nose. For a balance point in the middle this is 0.9 of the wheelbase. Our "third of the wheelbase" is stricter for two reasons: it keeps a reserve of one third, and it takes a needed pull of 1.0 of the weight (there about 0.75, and no slope). We do not put the rover table into the paper: half of the outlines are assumed, and four of its sources were not opened.

## Added after the first run, 06:12 UTC, written before these new runs (list of repairs, `REPAIRS.md`)

- **Weak anchors.** Hold 6, 8, 10, 12, 15, 20, 27.5 and 55 N, sits in 60 of 100, line at 55 cm. We compare twice the strength (line stays at 55 cm) with the line at 8 cm (strength stays). "First the line" is true for a hold if lowering saves more in all three sets, for **both** tipping rules (point under the sand; axle).
- **Counting the tippers.** Of all rovers that need more than reversing and are not out by alarm and reversing: how many need more than the pull that may be used (two thirds of the tipping pull), and how many more than all of it. Jammed lines and short throws are not taken out first.
- **Pulling back.** The anchor lies behind the rover, thrown the same way. Needed pull = drag on the way back minus push, minus the help of an uphill slope; tipping over the rear axle's side, uphill the lever is shorter by the height of the balance point; the anchor loses hold where the rover stands downhill. As `rear` in `system/chain.py`, but with the thrown anchor.
- **Today's launcher with alarm and reversing:** the row "today + alarm + back out" of `system/chain.py`.
- **The one real machine** [1]: a rover that just climbs 15 degrees alone needs W x (sin 17 - tan 15 x cos 17) more at 17 degrees. An anchor on that slope keeps 1 - tan 17 / tan 35 of its level hold, as in all our rules.

**What the second program and its author said (06:20 UTC).** Weak anchors: same answer, line first at 20 N, strength first at 10 N and less, 15 N undecided. Doubtful: the needed pull is never under a tenth of the weight, which is 6 to 11 N, just where weak anchors work; so the border is safer than the numbers at 6 N. Pulling back needs a line and a launcher that work to the rear, and the rover is then back where it came from. The count of tippers is of all that need more than reversing, with those whom the alarm lets reverse still in the crowd.
