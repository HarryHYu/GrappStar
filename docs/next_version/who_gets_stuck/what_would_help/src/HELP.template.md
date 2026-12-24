# What would have helped the 25 stuck robots?

24 December 2026. Nobody was contacted. The 25 cases are the ones in [CASES.md](../CASES.md). For each I asked: what simple thing could have worked, with what stood there? **The table is my judgement, not a test.** The page for the student is [START_AGAIN.pdf](START_AGAIN.pdf), page 1. Pages 2 to 4 are the physics.

**These are findings and questions, not a concept.** What to build, if anything, is the student's own choice.

## 1. The answer in short

- **The best single help costs almost nothing: notice early that the wheels slip, stop, and drive back.** Likely in {{BY}} of 25 cases, maybe in {{BM}} more.
- **Second: another robot with a rope.** Likely in {{RY}}, where it really happened (once with a rope, once by a lucky bump), and maybe in {{RM}} more. That "maybe" is wide: often I only know that a pull might help, not that a helper could get there or pull hard enough.
- **Third: a rope with a person at the firm end,** laid before or set afterwards. Likely in {{PY}}, maybe in {{PM}} more.
- **A scoop like ours is likely or maybe in none.** This one line rests on our own sums (mass and ground), not on the sources.
- **In {{NN}} cases none of the nine ideas helps, as far as the source tells** (cases {{NONE}}): a broken or lost track, a moved borehole, a jammed cable, gaps and deposits in a reactor.
- The first two ideas together are likely in {{TOP}} of 25. All nine together reach only {{ALL}}.

**So the cheapest help comes before the robot is stuck, not after.** That turns the question from "how do we pull it out?" to "how does it know in time?"

## 2. How I judged

- **Likely:** the source itself shows it. The thing was done and it worked, or the source describes the moment when it would have worked.
- **Maybe:** it fits the ground and the mass, but the source does not show it.
- **No:** it does not fit what the source says.
- **?:** can not be judged from the source.
- "Notice slipping" is "likely" only where the source tells of wheels that spun or dug **before** the machine was stuck, or that backing out worked.
- For the scoop and the screw I also used the sums of [which ground](../../which_ground/WHICH_GROUND.md).
- I read "tail float" as a light flat piece behind the robot that keeps it from tipping back or sinking. Hardly any source says enough to judge it.

**Weak points.** One person judged, once. Another reader would move some "maybe". The six "likely" for noticing early include case 12, where it is true for part of 69 stops. The cases are a collection, not a survey.

## 3. Counts, uncertain ones apart

{{TOTALS}}
**By ground** (first number likely, second number maybe):

{{GROUND}}
**By mass in kg** (likely + maybe):

{{MASS}}
- **Noticing early works where the ground gives way slowly:** all 3 cases in loose soil. It does nothing for rails, pipes and rubble, except perhaps for one caught foot.
- **Mass does not matter for noticing.** It matters a lot for every kind of pulling.
- For the 12 machines without a stated mass, any "maybe" for pulling is weak.

## 4. The three best, with their physics

All forces are **calculated** unless marked. Low, best and high values in brackets.

### 4.1 Notice slipping early, stop, back off

{{P1}}
- **Why early is better:** a wheel that has just begun to slip needs a small pull. Dug in, it needs several times more. The first line is a guess (0.05 to 0.2 of the weight), the others are the ranges of [which ground](../../which_ground/WHICH_GROUND.md).
- **What the wheels can give:** on loose test soil a rover pushed itself with 25 to 27 % of its weight ([measured](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf), by a space laboratory). So by our numbers it can back out at the start, and perhaps not any more when dug in.
- **How much time is there?** A research team made a warning for a 90 kg robot on snow. In 17 field events it warned **2.9 seconds and 1.8 m before the stop on average, but only 1.0 second and 0.4 m in the worst ones** ([measured, page 16](https://par.nsf.gov/servlets/purl/10387711)).
- **Our own detector is not that.** The program in `jetson_smart` says "stuck" usually after 3.6 seconds, a simpler rule after 2.2 (simulated). At 0.3 m/s the wheels rub {{S2}} m or {{S1}} m of ground away in that time (calculated). It is made to say "stuck", not "beginning to slip". A wheel that loses half its way still counts as moving.
- **Mars rovers do this.** Curiosity's drives were [stopped automatically](https://www-robotics.jpl.nasa.gov/media/documents/lpsc_2016_arvidson_ripple_crossing.pdf) when the pictures showed too much slip.
- **Line length:** none. **Mass on the robot:** 0 g if camera and computer are there anyway.
- **What fails:** false alarms (the snow team fought with them, mostly in turns), a blind camera, ground that is just as soft behind, a drop or a gap, a broken track. And on our rover **a person drives, not the computer**: it can only warn, and the person's reaction costs time too.

**What could test it:** the webcam and the desk demo in `jetson_smart/DESK_PLAN.md`; then any toy or bare chassis in a sandpit, filmed from the side with a ruler beside the wheel. Question: how many wheel turns pass between "it slips" and "it can not back out"? We found no page that gives this number for a small rover in sand. Sums and a 30 minute test: [point of no return](../point_of_no_return/POINT_OF_NO_RETURN.md).

### 4.2 A second small robot with a hook or rope

**How heavy must the helper be, compared with the stuck one?** (1 means equal. Calculated from the pull of a 10 kg rover on level sand.)

{{P2}}
- **The helper is held only by its own weight and grip.** If the stuck robot can still turn its wheels, an equal helper on firm ground may do. If its wheels are dead, the helper must be 2 to 6 times as heavy, or it slides.
- **This has been built.** A university team made a pair of rovers, one frees the other with a claw. It noticed the trap in all 5 trials (10 to 20 seconds) and freed the other in [4 of 5](https://mrsdprojects.ri.cmu.edu/2017teami/project/system-performance). The trap was a rock under the belly, not sand. Their own conclusion: one robot ["generally can't generate enough force to free another robot of similar mass"](https://mrsd.ri.cmu.edu/wp-content/uploads/2018/08/2018TeamI_Poster.pdf). That fits our table.
- **Finding the hook was the hard part,** not the pull: their report tells of trouble with aiming the claw.
- **Line length:** longer than the soft place, so that the helper stays on firm ground. 2 to 5 m is a guess for a small rover.
- **Mass on the stuck robot:** a ring that is easy to catch, some 20 to 50 g (guess). The helper is a whole second robot.
- **What fails:** the helper gets stuck too, the hook misses, the rope goes under a wheel, the two are equally heavy.

**What could test it:** the [printed cart](../../test_cart/README.md) as the stuck one, a luggage scale, and a second toy vehicle with bottles as load. Question: at what load does the helper stop sliding and start pulling?

### 4.3 A rope with a person at the firm end

- **Two forms:** a rope tied on before the robot goes in, or a winch on the robot whose hook a person carries to a post, tree or stake.
- **The pull** is the one in the table of 4.1. A rope that is tight from the start works with the first line, a rope that comes later with the second or third.
- **Case 2 shows it.** For 40 kg on 28 degrees, the steepest part in that report: about {{E1}} N at the start of slipping, {{E2}} N dug in with turning wheels, {{E3}} N dug in with dead wheels. Their winch held 500 N in the workshop. By these sums it was strong enough early, and at its limit once the wheels no longer helped. How deep the wheels were and how steep it was at that spot is not told, so this is only a fit, not a proof.
- **Corners eat the pull.** Friction 0.3 (0.2 to 0.5, guessed):

{{P3}}
- **Line length:** the whole way in. Straight ways of some tens of metres are fine. In a wood, a street or a mine with turns it catches (cases 12 to 14, 24, 25).
- **Mass:** a ring on the robot if the person pulls. The volcano winch weighed 4 kg on a 40 kg rover, a tenth.
- **Pull low.** A 5 kg rover with 30 cm between its axles tips forward at about {{TIPH}} N if the rope leaves 55 cm above the ground, and only at about {{TIPL}} N if it leaves at 5 cm (calculated, wheels held). Our launcher pulls at 55 cm ([rover fit](../../../rover/ROVER_FIT.md), which gets 27 N because the heavy launcher sits on the rover).
- **What fails:** slack rope, rope under a wheel, the rope breaks (case 17), the rope or cable is the trap itself (case 18), nobody can walk to the firm end.

**What could test it:** the cart, a rope and the luggage scale, with the plan of [SAND_DAY](../../which_ground/SAND_DAY.md). One change is enough: pull once with the rope tight **before** the cart digs in, and once after.

**Safety for all pulling:** nobody in line with the rope, glasses on, an adult is there, stop at 15 kg on the scale.

## 5. What one can already buy

Prices are from pages I opened on 24 December 2026.

| Idea | What exists | Price | Note |
|---|---|---|---|
| Notice slipping, back off | Robot mowers: one maker says that its mower [detects resistance and does recovery moves by itself](https://service.eufy.com/article-description/Why-Does-My-Robot-Lawn-Mower-C15-Get-Stuck) | not opened | Built in, not sold alone. The owner in case 9 says an update helped, but it still got stuck every day |
| | The [warning method for snow robots](https://par.nsf.gov/servlets/purl/10387711) | free to read | Needs wheel motor and motion sensors. I found no ready box to buy |
| Second robot | Tracked robot with arm, [about 55 to 65 pounds](https://www.superdroidrobots.com/shop/item.aspx/lt2-treaded-surveillance-robot-with-4-axis-arm/1144) | US$18,371 | Not sold for rescue |
| | The university pair of rovers | about [US$11,440](https://mrsd.ri.cmu.edu/wp-content/uploads/2018/08/TeamI_FinalReport.pdf) spent in the project | Not for sale |
| Rope laid before | [Pull line with reel, 250 feet](https://www.eod-gear.com/250-foot-remote-pull-line-with-reel/), for bomb teams | US$329.97 | Closest thing for sale. Pulled by hand |
| | [Cable spool for a robot](https://www.superdroidrobots.com/shop/item.aspx/tether-spool/2054) | US$1,740 | For data. Not made for pulling out |
| Winch on the robot | [Winch kit for a slope mower](https://www.rcmowersusa.com/mowers/reaper/), 4,500 pounds | not on the page | Far too big for a small rover |
| | [Winch for 1:10 model cars](https://hobbyking.com/en_us/electric-winch-for-1-10-scale-land-rover-defender.html) | not on the page | The seller warns: for a vehicle that rolls freely |
| Board under the wheels | [Recovery boards for cars](https://www.bcf.com.au/p/maxtrax-mkii-recovery-boards/592031.html) | A$249.99 | A person must lay them. I found none for small robots |

**Do not reinvent:** the winch, the pull line, the warning method on paper, the rover that tows a rover. **What I did not find for sale:** a small, cheap warning for a small robot that says "you are beginning to dig in". Not finding it in a few searches does not prove that it does not exist.

## 6. Questions for the student

1. Which of the 25 stories do you find the most interesting, and why?
2. Is your robot driven by a person who sees it, or is it alone? This changes which idea makes sense.
3. If you could know one number about digging in, which would it be? How would you measure it with a ruler and a phone?
4. What would show you after one afternoon that your idea is wrong?
5. What do you want to keep from the anchor, even if the question changes?

## 7. All 25 cases

"yes" = likely. "?" = can not be judged.

{{MATRIX}}
