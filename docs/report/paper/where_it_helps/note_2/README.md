# The second version of the paper

[paper.pdf](paper.pdf): "First lower the line, then strengthen the anchor". **Calculated from guesses, nothing tested.** The first version in [../note](../note/README.md) is marked as replaced.

**What changed:** the claim "a stronger anchor gives nothing" was too big. It is true only from about 45 cm up, and only for an anchor of about 20 N or more. **At 10 N or less it is the other way round: strength first.** At 18 cm twice the strength is worth at least as much as lowering the line to 8 cm. New: drag for climbing, a line that slopes to the anchor, tipping over the axle, a long nose (from `testkit/drive_back/NOSE.md`, simulated), and the plain statement that all three sets share one tipping rule.

Rules, written before the first run, with dated additions after it: [RULES.md](RULES.md). Results: [new_numbers.txt](new_numbers.txt), [climb.txt](climb.txt). The second program covers parts 1, 2, 3, 3b (three heights), 6 (6, 10, 15, 20 N) and 7; parts 4, 5 and today's launcher with an alarm have none. What the critics asked for: [REPAIRS.md](REPAIRS.md); new sources: [sources.md](sources.md).

Make it again, in this order: `python run.py`, `python climb.py`, `python figures.py`, `python build.py`, `node make.js`. Write only in `paper.src.html`.
