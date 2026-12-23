# A gentle pull while the dart drills

State 24 December 2026. **Calculated from guesses, nothing tested.** Sums: `tools/gentle_pull.py`, numbers: `results/gentle_pull.json`.

## The answer

**A small sack that hangs on the rope over something round.** Gravity pulls the same whether the dart moves or not. First 100 g, then 300 g. It costs nothing, but a person has to hang it on. The winch alone can't do it, not even in small steps: the rope is far too stiff.

![Sketch of the sack over a jar on a stool, and four curves of the pull over time](pictures/5_gentle_pull.png)

## What is needed

- The points of the drills get 0.2 N each with a loose rope and 1.3 to 1.8 N at 3 N on the rope (`docs/review/attack_dart/SOIL_SECOND_OPINION.md`).
- **While it stands up: under 1 N.** With 2 N it failed every time in the simulation.
- **While it drills: 2 to 3 N** for 10 to 60 s. Over 3 N the nose may lift, over about 5 N the points may skate.
- **While the arms swing down, before the points bite: also little.** The dart weighs 2.5 N and slides on its belly at about 1 to 2 N (guessed friction 0.4 to 0.8). With 300 g from the first moment, it was simply dragged away in most of my simulated tries.
- **The dart comes toward the rover**, by up to about 11 cm (`docs/report/GrappStar_Report.md`, 7.4; `kedge/DART_PULLTEST.md`). So the rope does not get tighter, **it goes loose**. That is the real problem. In case it ever goes the other way, that is in the table too.

## Why the rope is no spring

At 2.5 N a rope of 3.5 m hangs only 4 mm lower in the middle. Pay out **0.07 mm** and the pull drops from 2.5 to 1 N. Its own stretch gives 0.2 to 7 mm (guess). The winch moves the rope 10 mm in one step. So the pull is nothing, or a jerk, or the dart slides.

**Friction on grass:** a tight rope touches the lawn only in the last 20 to 50 cm. The rope weighs 0.007 N per metre, so rubbing is nearly nothing. Blades that hook it: 0 to 0.5 N (guess). A loose rope in long grass can catch much more: lift it free first.

## The four ways

"Right pull" means 1.5 to 3.5 N, averaged over 400 simulated drillings, from the moment the points bite.

| | 1 Sack over a round bar | 2 Winch + rubber band | 3 Winch alone (today) | 4 Rover creeps back |
|---|---|---|---|---|
| Right pull | **73 %** of the time | 45 % | 4 % | 11 % |
| Loose, under 0.5 N | 8 % | 38 % | 81 % | 40 % |
| Tries with a jerk over 5 N | none | none | 81 % | 95 % |
| Pull on the dart | 1.5 to 2.5 N with 300 g, after rubbing on the bar and in the grass | rises 0.15 to 0.6 N with each winch step | 0, then 5 N and more | jerks |
| Dart comes 1 to 11 cm closer | **no change**, the sack sinks | falls by 0.2 N or down to nothing, the next steps win it back | loose after a few mm | loose |
| Dart moves 1 to 3 cm away | 3.4 to 4.9 N | up 0.2 to 1.8 N | jerk, or it slides | jerk |
| Needs from you | a stool, a jar, sand, a clothes peg, and you beside the rope | a band and two knots in the rope | nothing | a rover that can drive |
| How it fails | hung on too early: it drags the dart until the sack touches the ground. Forgotten: the winch winds it in | knots must pass the launcher's nose, the band flies along and tears; the winch may still be taking in loose rope when the drills are done | see the row above | **a stuck rover can't creep back** |

**Order: 1, 2, 3, 4.** The sack for every test by hand. The rubber band is the only one that could work without a person, so it is worth a try later, with the winch and without a throw.

## The 15 minute test of the sack

You need: 4 m of the rope, luggage scale (one that shows 10 g steps), stool about 45 cm high, a smooth round jar, tape, a zip bag, sand, a clothes peg, a tape measure. No dart, no rover, no battery.

1. Tape the jar on its side to the edge of the stool. Fill the bag to **300 g**. Hang it straight on the scale and write down what the scale shows. If it doesn't show 280 to 320 g, use another scale.
2. Stool on the lawn. Lay the rope over the jar. Wind it 4 times round the neck of the bag, peg on top. **No knot.** The bag hangs 25 cm above the ground.
3. Put the scale on the other end, 3.5 m away, 2 cm above the grass. Hold it still. Read it.
4. Move the scale 10 cm **toward** the stool, slowly, in 20 s. Read it while it moves. Then 3 cm away. Five times.
5. The same with 400 g, and with a second place in longer grass.

| Bag | | Try 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 300 g | toward, g | | | | | |
| 300 g | away, g | | | | | |
| 400 g | toward, g | | | | | |

**I predict** for 300 g: 150 to 260 g toward the stool, 350 to 500 g away. **Good:** 200 to 300 g toward. Too little: take the bag that gives it. **Dead** if the reading jumps by more than 100 g within one pull.

## Then with the real dart, still without the launcher

Test sheet T1, part B, with the sack in place of your hand: belly down, rope loose, stool behind the tail, within 30 degrees of straight. Press AUTO. When the arms begin to swing, let 100 g hang. After 8 s add 200 g (a second bag, second peg). The dart slides more than 5 cm? Lift the sack, wait, let it down again. Ten tries with the sack, ten without. **That is the number the project needs.**

## Before anybody does this with the winch connected

- **Danger, seen in the present program:** when the dart says "anchored" and its arms are down, `jetson/grappstar/mission.py` starts the check pull (15 N) **by itself**, straight away. Hands or a sack on the rope would be pulled in. So for now: **never the sack in a real mission.**
- What the mission would need: the gentle wind-in switched off (the switch is there: `drag_in`), a prompt "Dart is drilling: let the sack hang", and before the check pull "Sack off? Hands away from the rope?" with a button.
- The person stands beside the rope, never in front of the launcher. The launcher is empty, no spring drawn.

## What I could not find out

How far the dart really moves, when the points bite, and how stretchy this rope is under so small a pull. If the points bite at the first touch, 300 g from the start is fine, and even simpler.
