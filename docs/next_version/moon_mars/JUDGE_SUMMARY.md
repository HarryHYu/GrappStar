# One page for a judge: an anchor for small Moon rovers

**The problem.** Rovers get stuck and nobody can tow them. Spirit broke through a crust into soft sand on Mars in 2009 and never left. In 2016 Opportunity turned its wheels for 20 m on a 32 degree slope and moved 9 cm. Craters that scientists want to enter have walls of about 30 degrees.

**The idea.** The rover throws a small anchor on a line, pulls it into the ground and winds itself out.

**What I found when I did the sums**

- My present dart is **wrong** for the Moon. It would hold about 5 N. A 20 kg rover needs 20 N on a soft slope while its wheels turn slowly, and about 32 N dug in with wheels that do not turn (guessed shares of its weight).
- The idea can still work, for a reason I did not expect. On the Moon the rover is six times lighter, but the soil's stickiness is not. A 500 g plough could hold about 90 N if it digs 20 cm deep, but only about 20 N at half that depth.
- It fits one job: a small rover on a soft slope of 15 to 25 degrees. For cliffs a rope fixed at the top is right. On level soft ground "inching" is better (pushing and pulling the wheels in turn, like a caterpillar), and careful driving always comes first.

![Hold against need](img/hold.png)

**What is not mine.** A university and a NASA centre published a launched plough in 2025. It held 75 N on average in beach sand (58 to 90 N) and helped their rover from 15 to 17 degrees on simulated Moon soil. I use their number to check mine.

**What nobody has shown yet, as far as I found:** does a light plough dig in where the soil is sticky and gravity is low?

**How I can test it at home.** A model six times smaller, in a powder with the right stickiness (damp fine sand or flour, chosen with a simple test), behaves on Earth like the big one on the Moon. The plough is then 17 mm wide and should weigh 2.3 g (the printed one weighs 0.7 g, so its first bite is harder). My prediction, written down before the test: **about 2.2 N** on the scale in sand if it digs in fully, **0.6 N** if it stops half way. If it digs in fewer than 7 of 10 pulls, I drop the throwing and let the rover set a deep screw first.

![The small model](img/model.png)

**Honest state.** Everything about my anchor is calculated. Nothing has been built for the Moon, thrown or pulled. The soil values are published ones, and two different methods were used for each holding force. The scripts are in `src/`.
