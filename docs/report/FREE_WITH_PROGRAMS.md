# For a rover builder: what can programs alone do in sand?

24 December 2026. Your rover sits in dry sand, wheels in, and you can change only the program. **Nobody we found has measured, on a small rover, how often any of these tricks frees one that is already stuck. We have not tried them.** So: teach it first to notice that its wheels slip, to stop them at once and to creep back in its own track. After that comes little. Slow wheels are the best habit on the way, but we know them only as a way not to get stuck. Rocking is worth one short try if the rover still moves a little. Do not turn one wheel after the other on a stiff frame. Take load off the belly or the deep wheels only if your rover has something heavy that it can move.

| Trick | Does it free a small rover? | What we know |
|---|---|---|
| **Slow wheels** | **Unknown.** Yes for *not getting stuck* | MEASURED by others: a [250 g rover with two wheels](https://www.mdpi.com/2226-4310/12/2/115) on moon-like powder, 5 degrees up. At 6 and 10 turns a minute it sank to a steady depth, at 14 it kept sinking and got stuck. Powder, not beach sand |
| **Rocking, forward and back** | **Unknown.** Yes for cars, says a driver | A [car maker's page](https://www.isuzuute.com.au/experience/featured-articles/getting-unstuck-part-1?tabId=1) tells that it worked in the past, by pressing the sand and by swing. No number. A slow small rover has almost no swing, and every slip digs |
| **One wheel at a time** | **No,** on a stiff frame | CALCULATED by us: one wheel pushes with 0.07 of the rover's weight, the three standing ones hold with 0.68 ([sum](../next_version/who_gets_stuck/own_wheels/OWN_WHEELS.md), 3.7). It becomes good only when the wheels can move against each other: a [small rover with extra motors in its legs](https://crablab.gatech.edu/pages/publications/pdf/2020-ScienceRoboticsCombined.pdf) had buried itself by spinning and walked on (MEASURED, poppy seeds). That is not a program alone |
| **Less load on the belly or the deep wheels** | **Unknown** | MEASURED by others: a [75 kg test rover](https://arxiv.org/pdf/2606.06790) that shifts load between its wheels climbed 20 degrees of wet sand where the same rover without it dug in. It has motors for that, and it was not stuck before. CALCULATED by us: with less load on the deep wheels the pull falls by a quarter to a third (the same page, 3.3) |

What to do step by step, and the test for it: [OWN_WHEELS](../next_version/who_gets_stuck/own_wheels/OWN_WHEELS.md), sections 5 and 6. Wheels in to the axles is no job for programs: then a rope, a hand or a spade.

**The first trick as a small program:** [free_with_programs](free_with_programs/README.md): notice slip, stop at once, creep back, give up in time. Tried on made up rovers only.
